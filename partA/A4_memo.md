# A4 — Recommendation memo (tokenizer cost & routing)

**Bottom line:** REPORT_v0's "Hindi costs 6× English, route all Indic traffic separately" does not survive the audit. Its 5.89× comes from an English-only tokenizer that isn't ours (GPT-2) and a per-word metric on a corpus that isn't parallel. The real picture is the reverse in two ways: **Hindi is the cheap Indic language, and the Dravidian languages are the expensive ones.**

**Corrected headline:** token premium vs English for the *same sentence* (FLORES+ devtest, 1,012 parallel sentences, 95% CI ≈ ±1%).

| tokenizer | hin | mar | ben | kan | tam | tel | mal |
|---|---|---|---|---|---|---|---|
| GPT-2 (the report's) | 7.4 | 7.9 | 9.6 | 13.6 | 15.5 | 13.0 | 15.2 |
| **Llama-3 128k (proxy for ours)** | **2.5** | **2.8** | **5.8** | **8.8** | **7.6** | **8.3** | **8.9** |
| Gemma 256k (multilingual) | 1.9 | 2.3 | 2.7 | 3.3 | 2.6 | 2.9 | 3.2 |

**What it means in our serving terms (Part B):** a Kannada request costs ~8.8× the tokens of the same English request. That means 8.8× the prefill and KV memory (112 KiB/token), and a 4,096-token context holds ~8.8× less Kannada content. The ~25 concurrent long sequences per L4 hold far fewer Kannada conversations.

**Recommendation:**
1. **Budget and route per language, not per "Indic" bucket.** With a 128k tokenizer, Hindi/Marathi (~2.5–2.8×) need no special routing. Bengali (~6×) and the Dravidian languages (~8–9×) are where the cost is.
2. **Re-measure with the production tokenizer before committing capacity.** Llama-3 has the same vocab size, but it is a stand-in. Run `python analyze.py --corpus corpus --tokenizers hf:<our-model>` (one line).
3. **For languages above ~4×, the fix is the vocabulary, not a separate model per language.** On identical text Gemma's vocabulary brings Dravidian from ~8.5× to ~3×, and an Indic-specific vocabulary (MuRIL) to ~1.1×. When choosing the next base model, or a vocabulary extension, measure its premium with this same script.

**Biggest caveat:** FLORES is formal prose translated from English. Real users write short, informal messages, code-mix ("Hinglish") and often type Indic languages in **Latin script**, which tokenizes like English. The production premium could be far lower than these numbers, and it will shift as the script mix shifts.

**The one metric to monitor in production:** **realized token premium per language.** Weekly: mean prompt tokens per request for language L ÷ the same for English, split by detected script (native vs Latin). Alert if it drifts more than ±25% from the forecast above. A drift means our traffic doesn't look like FLORES and the routing thresholds must be re-derived on real traffic. (Production requests are not parallel across languages, so this is a drift alarm, not a new premium estimate. The follow-up is to re-run the analysis on a sample of real traffic.)
