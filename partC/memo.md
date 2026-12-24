# Decision memo — casual register in 6 Indic languages

**Recommendation: (c) prompt-engineering, launched for Hindi + Kannada only.** Tamil, Telugu, Bengali and Marathi stay on the current register until we can measure them. Use the A100 for evaluation, not training. Pivot to a LoRA SFT (a) for hi/kn only if the kill criterion below fires.

**Assumptions**
- The assistant is our own open-weights ~4B model (FLM-4B from Part B) on our infra, so we can change its system prompt or fine-tune it.
- "Casual" means everyday spoken register (short sentences, common English loanwords where speakers use them), not slang. Product must confirm this with 5 example replies per language.
- The reviewer does ~60 blind pairwise judgments per hour on short replies (~1 min each).
- No other native speakers are available. Product will accept launching a subset of languages.

**Back-of-envelope**
- *Reviewer is the binding constraint.* 10 h/wk × 3 wk = **30 h ≈ 1,800 judgments** before launch review, all in hi/kn. Zero judgments are possible for ta/te/bn/mr.
- *(a) SFT data:* 1,000 pairs × 6 langs = 6,000 pairs. QA-ing just the hi+kn pairs at 60/h = **33 h, more than the entire reviewer budget**, and 4,000 pairs could never be checked. The only generator without an API is the model whose outputs are too formal.
- *(a) compute is not the issue:* 6,000 pairs × ~400 tokens = 2.4M tokens/epoch → 6 × 4.2e9 × 2.4e6 ≈ 6e16 FLOPs ≈ **8 min/epoch** at ~125 TFLOPS effective (40% of A100 bf16 peak). Generating the data is ~30 min at ~1k tok/s.
- *(b) rewriter:* needs the same unavailable training pairs, adds a second model to serve, and adds latency. A 1B fp16 model reads ≥2 GB per decode step, ≥6.7 ms/token on an L4, so ≈**2.5 s extra** for a 250-token reply at the 1.5× overhead measured in Part B. A ≤1B model's weak Indic fluency also risks changing meaning.
- *(c) prompt-only:* costs a few hundred extra prompt tokens per request (prefix-cached, so the KV cost is roughly one shared copy), and nothing else. Few-shot examples in Kannada cost several times their English length in tokens (Part A), so cap the in-language examples at 2. It is reversible per language in minutes.

**Success metric (per reviewed language, n = 100 representative prompts)**
- Blind pairwise preference for "sounds like a natural conversation" vs current output **≥ 65%**. At n = 100 the 95% CI is ±9.3 pp, so a pass is distinguishable from 50%.
- **AND** meaning/correctness errors flagged by the reviewer **≤ baseline + 2 pp**.

**Kill criterion**
- **When:** by **end of day 7**.
- **Trigger:** the best prompt variant scores < 60% on either hi or kn, **or** its meaning-error rate exceeds baseline + 2 pp.
- **Then:** abandon (c) and switch to LoRA SFT (a) for hi/kn only in week 2. Seed data: reviewer-corrected casual rewrites from week 1 (~150 pairs, ~3 h), expanded with model-generated pairs that the reviewer spot-checks at a 10% sample.
- **If SFT also misses 65% by day 16**, ship no register change at launch.

**Day-1 experiment**
1. Pull 100 representative prompts each for hi and kn.
2. On the A100, generate the current reply plus 3 variants:
   - V1: English instruction only
   - V2: V1 + 2 casual exemplars the reviewer writes (~30 min)
   - V3: V2 with the instruction in-language
3. Log the token overhead of each variant with the production tokenizer.
4. The reviewer does 50 blind Hindi pairs of baseline vs V2 (~1 h). That gives a first effect size by end of day 1, before any training is considered.
