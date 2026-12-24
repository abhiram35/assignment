"""Part B: every number in partB/answers.md comes from this script.

Usage: python capacity.py ../starter_kit/bench/bench_log.csv

Every spec value is a flag whose default comes from model_spec.md, so counterfactuals are one flag away:
  python capacity.py ../starter_kit/bench/bench_log.csv --kv-bytes 1      # fp8 KV cache
  python capacity.py ../starter_kit/bench/bench_log.csv --gpu-gb 48       # bigger GPU
  python capacity.py ../starter_kit/bench/bench_log.csv --kv-heads 24     # no GQA
Nothing about the log is hard-coded: the long-prompt sweep, the best row and the largest batch are read from the CSV.
"""
import argparse
import csv
import math


def b1(s):
    kv_tok = 2 * s.layers * s.kv_heads * s.head_dim * s.kv_bytes      # K and V
    kv_tok = int(kv_tok) if kv_tok == int(kv_tok) else kv_tok
    print("== B1 ==")
    print(f"KV bytes/token = 2 (K,V) x {s.layers} layers x {s.kv_heads} kv_heads x {s.head_dim} head_dim x {s.kv_bytes:g} B"
          f" = {kv_tok:,} B = {kv_tok / 1024:.0f} KiB")
    print(f"KV bytes per {s.max_len}-token sequence = {kv_tok * s.max_len:,} B = {kv_tok * s.max_len / 2**20:.0f} MiB")
    weights = s.params * s.weight_bytes
    for unit, g in (("GB=1e9", 1e9), ("GiB=2^30", 2**30)):
        budget = s.gpu_gb * g * s.util - weights - s.overhead_gb * g
        toks = budget / kv_tok
        print(f"[{unit}] {s.gpu_gb:g}x{s.util:g}={s.gpu_gb * s.util:.2f} - weights {weights / g:.2f} - overhead {s.overhead_gb:g}"
              f" = KV budget {budget / g:.2f} -> {toks:,.0f} tokens -> {toks / s.max_len:.2f} seqs of {s.max_len}")
    return kv_tok, (s.gpu_gb * 1e9 * s.util - weights - s.overhead_gb * 1e9) / kv_tok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--layers", type=int, default=28)
    ap.add_argument("--kv-heads", type=int, default=8, help="KV heads (GQA); 24 = plain multi-head attention")
    ap.add_argument("--head-dim", type=int, default=128)
    ap.add_argument("--kv-bytes", type=float, default=2, help="bytes per KV element: 2 = fp16, 1 = fp8")
    ap.add_argument("--params", type=float, default=4.2e9)
    ap.add_argument("--weight-bytes", type=float, default=2, help="bytes per weight: 2 = fp16")
    ap.add_argument("--gpu-gb", type=float, default=24)
    ap.add_argument("--util", type=float, default=0.92, help="gpu_memory_utilization")
    ap.add_argument("--overhead-gb", type=float, default=1.6)
    ap.add_argument("--bw", type=float, default=300e9, help="memory bandwidth, bytes/s")
    ap.add_argument("--max-len", type=int, default=4096, help="max_model_len")
    s = ap.parse_args()

    kv_tok, cap_tokens = b1(s)
    with open(s.csv, newline="") as f:
        rows = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(f)]

    print("\nCheck against log: predicted peak KV util = batch x (prompt+gen) / capacity (GB=1e9 capacity)")
    print(f"{'bs':>4}{'prompt':>7}{'need_tok':>10}{'pred_util':>10}{'log_util':>9}{'preempt':>8}{'bs-preempt':>11}")
    for r in rows:
        need = r["num_requests"] * (r["prompt_len"] + r["gen_len"])
        print(f"{r['batch_size']:>4.0f}{r['prompt_len']:>7.0f}{need:>10,.0f}{need / cap_tokens:>10.3f}"
              f"{r['kv_cache_util']:>9.2f}{r['preempted_seqs']:>8.0f}{r['batch_size'] - r['preempted_seqs']:>11.0f}")

    print("\n== B3: what reported_tok_s counts ==")
    print(f"{'bs':>4}{'prompt':>7}{'reported':>9}{'(p+g)*n/wall':>13}{'g*n/wall':>10}{'reported*g/(p+g)':>17}"
          f"{'bs*1000/itl':>12}{'e2e_p95/wall':>13}")
    for r in rows:
        n, p, g, w = r["num_requests"], r["prompt_len"], r["gen_len"], r["wall_clock_s"]
        total = n * (p + g) / w                          # if the counter includes prompt tokens
        good = n * g / w                                 # goodput, route 1: request counts and wall clock
        good2 = r["reported_tok_s"] * g / (p + g)        # goodput, route 2: harness counter x generated share
        itl_rate = r["batch_size"] * 1000 / r["itl_ms_p50"]
        print(f"{r['batch_size']:>4.0f}{p:>7.0f}{r['reported_tok_s']:>9.1f}{total:>13.1f}{good:>10.1f}{good2:>17.1f}"
              f"{itl_rate:>12.1f}{r['e2e_ms_p95'] / 1000 / w:>13.2f}")

    long_p = max(r["prompt_len"] for r in rows)
    long = [r for r in rows if r["prompt_len"] == long_p]
    print("\n== B2: decode step lower bound from memory bandwidth (weights + KV read once per step) ==")
    for r in long:
        running = r["batch_size"] - r["preempted_seqs"]  # sequences that stay resident
        avg_ctx = r["prompt_len"] + r["gen_len"] / 2     # mean context length during decode
        step_bytes = s.params * s.weight_bytes + running * avg_ctx * kv_tok
        print(f"bs {r['batch_size']:>3.0f}: running<={running:>3.0f}  bytes/step {step_bytes / 1e9:5.1f} GB"
              f" -> >= {step_bytes / s.bw * 1000:5.1f} ms   observed ITL p50 {r['itl_ms_p50']:6.2f} ms")

    # proposed fix: cap concurrency at the largest batch that ran without preemption, run the biggest batch in waves
    cap = max((r for r in long if r["preempted_seqs"] == 0), key=lambda r: r["batch_size"])
    big = max(long, key=lambda r: r["batch_size"])
    k = math.ceil(big["batch_size"] / cap["batch_size"])
    wc, wb = cap["wall_clock_s"], big["wall_clock_s"]
    waves = {2: "two", 3: "three"}.get(k, str(k))
    print(f"\nbatch {big['batch_size']:.0f} as {waves} capped waves of {cap['batch_size']:.0f}: {k} x {wc:g} = {k * wc:.2f} s"
          f" vs observed {wb:g} s ({(1 - k * wc / wb) * 100:.0f}% less wall clock); goodput "
          f"{big['num_requests'] * big['gen_len'] / (k * wc):.1f} vs {big['num_requests'] * big['gen_len'] / wb:.1f} gen tok/s")
    peak = max(long, key=lambda r: r["reported_tok_s"])   # REPORT_v0 doubled the long-sweep peak (1607 @ 24)
    print(f"naive linear extrapolation of REPORT_v0: {peak['reported_tok_s']:g} x {big['batch_size']:.0f}/{peak['batch_size']:.0f}"
          f" = {peak['reported_tok_s'] * big['batch_size'] / peak['batch_size']:.0f}; observed batch {big['batch_size']:.0f} "
          f"reported_tok_s = {big['reported_tok_s']:g}")


if __name__ == "__main__":
    main()
