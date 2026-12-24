# Part B — Capacity reconciliation

Every number here is printed by `python capacity.py ../starter_kit/bench/bench_log.csv`. Spec values are flags defaulting to `model_spec.md`, so counterfactuals rerun in one line, e.g. `--kv-bytes 1` (fp8 KV → 51.4 sequences), `--gpu-gb 48`, `--kv-heads 24` (no GQA → 8.6).

## B1. KV cache from the spec, checked against the log

**(a) KV bytes per token** = 2 (K and V) × 28 layers × 8 KV heads (GQA) × 128 head_dim × 2 bytes (fp16)
= **114,688 B = 112 KiB per token**. A 4096-token sequence = 469,762,048 B = 448 MiB.
(Q heads, 24, don't enter: GQA caches only the 8 KV heads.)

**(b) Concurrent 4096-token sequences**
- usable = 24 GB × 0.92 = 22.08 GB
- − weights 4.2e9 × 2 B = 8.40 GB
- − non-KV overhead 1.6 GB
- **KV budget = 12.08 GB → 12.08e9 / 114,688 = 105,329 tokens → 25.7 → 25 full sequences.**

(If "24 GB" meant GiB the answer would be 28.9 → 28. The log decides between them, below.)

**Check against the log.** Predicted peak KV util = n × (prompt + gen) / 105,329 matches `kv_cache_util` to 2 d.p. on **all 11 un-preempted rows**, e.g. long-prompt batch 24: 98,304 / 105,329 = 0.933 vs logged 0.93. The GiB reading would predict 0.83. In the two over-capacity rows, `batch − preempted_seqs` = 32 − 7 = **25** and 48 − 23 = **25**: exactly the predicted number of resident full-length sequences.

## B2. The long-context anomaly

Rows with prompt 3584, gen 512:

| batch | wall s | reported_tok_s | **gen tok/s** | TTFT p50 ms | ITL p50 ms | preempted | KV util |
|---|---|---|---|---|---|---|---|
| 16 | 49.97 | 1311.4 | 163.9 | 498 | 77.2 | 0 | 0.62 |
| 24 | 61.16 | **1607.4** | **200.9** | 501 | 96.1 | 0 | 0.93 |
| 32 | 94.71 | 1384.0 | 173.0 | 637 | 101.8 | 7 | 0.97 |
| 48 | 151.41 | 1298.5 | 162.3 | 955 | 100.0 | 23 | 0.97 |

**Anomaly:** throughput peaks at batch 24 and then *falls* as batch grows: reported 1607 → 1384 → 1298, generated 201 → 173 → 162.

**Mechanism: KV-cache exhaustion causes preemption.**
- Each sequence grows to 4096 tokens = 448 MiB of KV. Only ~25 fit (B1).
- At batch 32/48 the cache saturates (0.97) and the scheduler preempts exactly batch − 25 sequences (7, 23). In vLLM V1, preemption frees the victim's KV and later **recomputes** it: a fresh ≥3584-token prefill per victim.
- Two observable consequences:
  1. The running batch stops growing. ITL plateaus at ~100–102 ms; with more sequences decoding it would keep rising, as it does from batch 4 → 24.
  2. Recompute prefills are interleaved and requests queue. TTFT p50 jumps 501 → 637 → 955 ms and wall clock grows super-linearly.

**Why ITL behaves this way (supporting model).** Decode is memory-bandwidth bound: each step reads the weights (8.4 GB) plus every running sequence's KV. The lower bound bytes/300 GB/s is 33.9 / 39.7 / 51.5 / 63.2 ms for batch 4 / 8 / 16 / 24. Observed ITL is consistently **1.5–1.6×** that bound. For batch 32 and 48 the bound stays at 64.7 ms because only ~25 are running, and observed ITL stays flat (~100 ms) accordingly.

**Change:** for the long-context deployment, set `max_num_seqs = 24` (or cap in-flight long requests at 24 at the router), so the scheduler never admits more sequences than the KV cache can finish.

**Predicted effect**, derived from the batch-24 row:
- a 48-request burst runs as two clean waves of 24: 2 × 61.16 = **122.3 s vs 151.4 s observed (−19%)**
- generated throughput **201 vs 162 tok/s (+24%)**
- `preempted_seqs` = 0

Queued requests still wait for a slot, which already happens today, only less efficiently.

*(Secondary option, less certain: fp8 KV cache halves bytes/token to 57,344, giving ~51 resident sequences. By the bandwidth model above, batch 48 would read ≈ the same bytes/step as fp16 batch 24 (~19 GB), so ITL ≈ 96 ms with 2× the sequences, roughly 2× decode throughput. This needs a quality eval for fp8 KV, so I would not lead with it.)*

## B3. The misread column, and goodput

`reported_tok_s` counts **prompt + generated tokens**: n × (prompt + gen) / wall_clock reproduces it within 0.2 tok/s on all 13 rows (e.g. batch 16 long: 16 × 4096 / 49.97 = 1311.5). Long prompts "win" only because 3,584 prompt tokens per request are counted. Prefill processes them in parallel at a fraction of decode's cost per token, but users are waiting on generated tokens.

**Honest goodput, batch 24, prompt 3584** (two independent derivations):
1. From request counts and wall clock: 24 × 512 / 61.16 s = **200.9 generated tok/s**
2. From the harness counter and the token mix: 1607.4 × 512 / (3584 + 512) = **200.9 tok/s**

Cross-check from the latency columns: 24 × 1000 / 96.07 ms = 249.8 tok/s. This is the steady-state decode rate, an upper bound because it excludes prefill and the tail.

Both report conclusions invert:
- **Longer prompts give *lower* goodput.** At batch 16: 294.5 gen tok/s (prompt 512) vs 163.9 (prompt 3584), −44%.
- **Batch 48 does not give 3200.** 3200 is 1607.4 × 2, a linear extrapolation of the inflated counter past the KV limit. Measured batch 48: 1298.5 reported, **162.3 generated tok/s**. (Even "~1600 tok/s, best observed" is wrong on its own terms: the counter's highest row is 2267.3, at batch 64 with *short* prompts. 1607.4 is only the long-prompt peak.)

**What the report should have said:**
> "On one L4 with 3.5k-token prompts and 512-token replies, generated-token throughput peaks at ~200 tok/s at 24 concurrent requests. Above ~25 concurrent long requests the KV cache is full, requests get preempted, and throughput falls (162 tok/s at 48). Longer prompts reduce generated throughput (164 vs 294 tok/s at batch 16). Plan capacity in generated tokens/s for the expected prompt-length mix, with per-GPU concurrency capped by KV memory (~25 × 4k-token sequences)."

**Data caveat I can't resolve:** `e2e_ms_p95` exceeds the run's own `wall_clock_s` in 12 of 13 rows (ratio 1.03–1.18). That is impossible if all requests start at t=0 and the wall clock spans the run, so the two columns are probably measured on different clocks or definitions. No conclusion above uses `e2e_ms_p95`. I'd ask the harness owner.

## B4. The one metric to pull

**`vllm:num_requests_running`** (gauge), sampled during the batch-32 and batch-48 long-prompt runs.

If the mechanism is right, it **never reaches 32 or 48**:
- it may briefly hit ~29 right after prefill (105,329 / 3,585 tokens per freshly-prefilled sequence)
- it settles at **25** as sequences grow toward 4096
- meanwhile `vllm:kv_cache_usage_perc` ≈ 0.97 and `vllm:num_requests_waiting` > 0

If it showed 32 or 48 running with no preemption, my mechanism is wrong. To also see the recompute cost: if your vLLM version counts recomputed prefill in `vllm:prompt_tokens`, the batch-48 run should show ≥ 48 × 3584 + 23 × 3584 = 254,464 prefill tokens instead of the nominal 172,032.
