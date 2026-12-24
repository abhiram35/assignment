"""Part B: every number in partB/answers.md comes from this script.

Usage: python capacity.py ../starter_kit/bench/bench_log.csv
"""
import csv
import sys

# ---- model_spec.md ----
LAYERS, KV_HEADS, HEAD_DIM, BYTES = 28, 8, 128, 2       # fp16 KV
PARAMS = 4.2e9
GPU_GB, UTIL, OVERHEAD_GB = 24, 0.92, 1.6
BW = 300e9                                               # bytes/s peak
MAX_LEN = 4096


def b1():
    kv_tok = 2 * LAYERS * KV_HEADS * HEAD_DIM * BYTES     # K and V
    print("== B1 ==")
    print(f"KV bytes/token = 2 (K,V) x {LAYERS} layers x {KV_HEADS} kv_heads x {HEAD_DIM} head_dim x {BYTES} B"
          f" = {kv_tok:,} B = {kv_tok / 1024:.0f} KiB")
    print(f"KV bytes per 4096-token sequence = {kv_tok * MAX_LEN:,} B = {kv_tok * MAX_LEN / 2**20:.0f} MiB")
    weights = PARAMS * 2
    for unit, g in (("GB=1e9", 1e9), ("GiB=2^30", 2**30)):
        budget = GPU_GB * g * UTIL - weights - OVERHEAD_GB * g
        toks = budget / kv_tok
        print(f"[{unit}] {GPU_GB}x{UTIL}={GPU_GB * UTIL:.2f} - weights {weights / g:.2f} - overhead {OVERHEAD_GB}"
              f" = KV budget {budget / g:.2f} -> {toks:,.0f} tokens -> {toks / MAX_LEN:.2f} seqs of 4096")
    return kv_tok, (GPU_GB * 1e9 * UTIL - weights - OVERHEAD_GB * 1e9) / kv_tok


def main(path):
    kv_tok, cap_tokens = b1()
    rows = list(csv.DictReader(open(path, newline="")))
    for r in rows:
        for k in r:
            r[k] = float(r[k])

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
        total = n * (p + g) / w
        good = n * g / w
        good2 = r["reported_tok_s"] * g / (p + g)
        itl_rate = r["batch_size"] * 1000 / r["itl_ms_p50"]
        print(f"{r['batch_size']:>4.0f}{p:>7.0f}{r['reported_tok_s']:>9.1f}{total:>13.1f}{good:>10.1f}{good2:>17.1f}"
              f"{itl_rate:>12.1f}{r['e2e_ms_p95'] / 1000 / w:>13.2f}")

    print("\n== B2: decode step lower bound from memory bandwidth (weights + KV read once per step) ==")
    for r in rows:
        if r["prompt_len"] != 3584:
            continue
        running = min(r["batch_size"], r["batch_size"] - r["preempted_seqs"])
        avg_ctx = r["prompt_len"] + r["gen_len"] / 2
        step_bytes = PARAMS * 2 + running * avg_ctx * kv_tok
        print(f"bs {r['batch_size']:>3.0f}: running<={running:>3.0f}  bytes/step {step_bytes / 1e9:5.1f} GB"
              f" -> >= {step_bytes / BW * 1000:5.1f} ms   observed ITL p50 {r['itl_ms_p50']:6.2f} ms")

    long = {int(r["batch_size"]): r for r in rows if r["prompt_len"] == 3584}
    w24, w48 = long[24]["wall_clock_s"], long[48]["wall_clock_s"]
    print(f"\nbatch 48 as two capped waves of 24: 2 x {w24} = {2 * w24:.2f} s vs observed {w48} s "
          f"({(1 - 2 * w24 / w48) * 100:.0f}% less wall clock); goodput {48 * 512 / (2 * w24):.1f} vs "
          f"{48 * 512 / w48:.1f} gen tok/s")
    print(f"naive linear extrapolation of REPORT_v0: 1607.4 x 48/24 = {1607.4 * 2:.0f}; observed batch 48 "
          f"reported_tok_s = {long[48]['reported_tok_s']}")


if __name__ == "__main__":
    main(sys.argv[1])
