# A4 — Recommendation memo (tokenizer cost & routing)

**Fill every ⟨…⟩ from `results/results.md` after the FLORES run, then delete this line.**

**Bottom line:** REPORT_v0's "Hindi costs 6× English, route all Indic traffic separately" does not survive the audit. Its 5.89× comes from:
- an English-only 2019 tokenizer (GPT-2) that isn't our serving tokenizer, and
- a per-word metric on a corpus that isn't actually parallel.

**Corrected headline (FLORES+ devtest, 1,012 parallel sentences, token premium vs English = tokens per same sentence):**

| tokenizer | hin | kan | tam | tel | mal |
|---|---|---|---|---|---|
| GPT-2 (report's) | ⟨ ⟩ | ⟨ ⟩ | ⟨ ⟩ | ⟨ ⟩ | ⟨ ⟩ |
| Llama-3 128k (proxy for ours) | ⟨ ⟩ | ⟨ ⟩ | ⟨ ⟩ | ⟨ ⟩ | ⟨ ⟩ |
| Gemma 256k (Indic-aware) | ⟨ ⟩ | ⟨ ⟩ | ⟨ ⟩ | ⟨ ⟩ | ⟨ ⟩ |

**Recommendation:**
1. **Don't treat "Indic" as one bucket.** Make routing and budgets per language, using the per-sentence premium with *our* tokenizer. Expected shape (check against your numbers): Hindi is modest under a 128k tokenizer, while Dravidian languages are several times worse.
2. **Re-measure with the production tokenizer before any capacity decision.** It is a one-line change: `--tokenizers hf:<our-model>`.
3. Where a language's premium on our tokenizer exceeds ⟨threshold, e.g. 2.5×⟩, the cheaper fix may be **a tokenizer with better coverage** (cf. Gemma's ⟨x⟩ for the same text). Otherwise, route those languages to a model that has one.
4. Budget: cost(L) ≈ English cost × premium_L for prompts. Larger premiums also shrink the effective context window and the number of concurrent sequences per GPU (KV cost is per token).

**Biggest caveat:** FLORES is formal, translated-from-English prose. Real users code-mix and often type Hindi in Latin script, which tokenizes very differently. The production premium could be far from these numbers in either direction.

**The one metric to monitor in production:** **realized token premium per language**: mean (prompt + completion) tokens per request for language L ÷ the same for English, weekly. Split by detected script (native vs Latin). Alert if it drifts more than ±25% from the FLORES-based forecast. If it does, the forecast was wrong and the routing thresholds need re-deriving on real traffic.
