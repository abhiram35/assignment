# A2 — Audit of `fertility.py` and REPORT_v0 §1

All commands run from `partA/audit/`. `S=../../starter_kit/corpus_sample`.
GPT-2 = tiktoken's `gpt2` encoding (offline copy: ranks file bundled in `openai-whisper`; verified `"hello world" → [31373, 995]`).

**Step 0: reproduce the report first.** The unmodified script reproduces REPORT_v0 exactly:

```
python run_original.py ../../starter_kit/fertility.py --corpus eng=$S/eng_sample.txt --corpus hin=$S/hin_sample.txt --tokenizer gpt2
eng 1.27 0.226 | hin 7.45 1.579 | hin is 5.89x the fertility of eng
```
Every delta below is measured against this baseline. `ablate.py` re-implements `analyze()` with each suspect behind a switch. Its "original" row matches the script to 3 d.p., and each later row flips **one** switch.

```
python ablate.py --eng $S/eng_sample.txt --hin $S/hin_sample.txt --tokenizer gpt2      # also llama3, gemma
python mechanisms.py $S/eng_sample.txt $S/hin_sample.txt                                # line-level evidence
```

## Code bugs (the code does not compute what it says)

| # | flaw | evidence (GPT-2) | effect on hin/eng fertility ratio |
|---|---|---|---|
| 1 | `line.split(" ")` counts empty strings on repeated spaces (also misses tabs/NBSP) | eng l.7 `'books', '', 'in'` → 8 words vs 7; hin l.10 → 6 vs 5 | 5.887 → 5.922 (**+0.6%**). Inflates word counts, so it **understates** fertility on any line with irregular whitespace. Small here, but it grows with how messy the data is. |
| 2 | `line.lower()` tokenizes text production never sees, and the bias only hits Latin script | GPT-2 English tokens 96 cased → 99 lowercased (`Thursday.`, `NASA`, `GPU` each +1); Hindi 459 → 459 (no case in Devanagari) | eng fertility 1.229 → 1.265; ratio 6.059 → 5.887. Lowercasing **understates** the gap by **2.9%**. It holds on FLORES+ too (`python audit/lower_flores.py`, from `partA/`): lowercasing the 1,012 English sentences adds +3.5% tokens (GPT-2), +1.8% (Llama-3), +1.3% (Gemma). |
| 3 | Mean of per-line ratios instead of total tokens / total words (cost is a ratio of sums) | — | 5.887 → 5.908 (+0.3%) for GPT-2, −0.6% for Llama-3. **Small, and the sign depends on the tokenizer**: right fix, minor impact on this data. |

All three fixed together: 5.887 → 6.114 (+3.8%) for GPT-2, +0.8% for Llama-3, +1.9% for Gemma.
**Conclusion: the code bugs do not explain the headline.** They move it by under 4%, and the bias runs toward *understating* the gap. The large errors are conceptual (below).

## Conceptual problems (the code computes what it says; what it says is the wrong thing)

**C1. Per-whitespace-word is not a content-constant denominator, so tok/word ratios are not cost ratios.** A "word" is a different amount of meaning in each language. Hindi writes postpositions and auxiliaries as separate words (1.15 Hindi words per English word, UDHR). Dravidian languages are agglutinative (Malayalam 0.47, Kannada 0.70, Tamil 0.73).
- On the 4 line pairs that *are* translations (eng 4/5/7/8 ↔ hin 7/6/10/4), GPT-2 gives per-word premium **6.21 vs per-sentence 5.74** (Llama-3 2.04 vs 1.88, Gemma 1.73 vs 1.59).
- On UDHR at document level (`udhr_doclevel.py`, Gemma): Hindi per-word **1.64** vs per-document **1.88** (per-word *understates*). Malayalam per-word **6.48** vs per-document **3.02** (per-word *overstates 2×*).

The bias flips sign between Hindi and Dravidian languages, so per-word fertility cannot rank languages for cost.

**C2. The parallel corpus isn't parallel.** `mechanisms.py §4`: line *i* is not the translation of line *i*. Line 1 is an airport sentence vs "I like morning tea". The closest is line 3, a *partial* match: the Hindi drops "from a small shop near MG Road".
- Only 4 English lines have a full Hindi translation anywhere in the file (eng 4/5/7/8 ↔ hin 7/6/10/4).
- So the "6× more per request" claim has no same-content comparison behind it.
- On those 4 real pairs the GPT-2 per-sentence premium is 5.74 raw, or 5.88 once whitespace is normalized (the double space costs one token per language). n = 4: the 95% bootstrap CI is [5.08, 6.91] (`analyze.py --corpus tests/pairs4`).

**C3. "tok/char agrees, so the result is robust" is circular.** Both metrics share the numerator, so at corpus level (t/c ratio) = (t/w ratio) × (w/c ratio) exactly: 7.3862 = 7.3862 (`mechanisms.py §8`). The "char" is a code point, and swapping it for user-perceived graphemes moves the same ratio from 7.00 to **10.86** (`ablate.py`, `chars -> graphemes`). Two arbitrary units agreeing loosely confirms nothing.

**C4. The root cause in the report is false: it is the tokenizer, not the script.**
- The report says "Hindi has more Unicode characters per word". Measured: Hindi has **fewer**, 3.90 code points/word vs 4.86 for English (2.23 graphemes/word). What Hindi has is more UTF-8 *bytes* (11.67 vs 4.86/word: Devanagari is 3 bytes per code point).
- GPT-2 is byte-level BPE with almost no Devanagari merges. It spends **0.601 tokens per byte** on Hindi vs 0.214 on English (near byte fallback: more than 1 token per code point, 1.58).
- The same Hindi text costs **0.204 tok/byte with Llama-3 and 0.152 with Gemma** (English 0.212 / 0.205). A tokenizer with Devanagari merges removes the gap per byte.

**C5. The wrong tokenizer for the decision.** The serving model has a 128k vocab, and GPT-2 (50k, English-centric, 2019) is not it. Same unmodified script, same data:

| tokenizer | hin/eng fertility |
|---|---|
| GPT-2 | 5.89 |
| Llama-3 (128k) | 2.08 |
| Gemma (256k) | 1.58 |

This is by far the largest effect in the audit. The routing decision must be measured with the production tokenizer.

## Looks suspicious, but is fine

**`unicodedata.normalize("NFC", line)`**
- On these files it is a no-op: `NFC(text) == text` for both, and the ablation delta is exactly **0.000** for every tokenizer.
- It is the *correct* thing to do. Canonically-equivalent spellings tokenize differently: 'फ़' precomposed (U+095E) is 2 GPT-2 tokens vs 4 as PHA+NUKTA, and 'दफ़्तर' is 10 vs 12. NFC maps both to one form, so the comparison doesn't depend on which keyboard or IME produced the text.
- Removing it would be the bug.
- **On real data it matters.** FLORES+ arrives partly un-normalized: NFC rewrites 93 Hindi and 609 of 1,012 Bengali lines. Measured with `python audit/nfc_flores.py` (from `partA/`), token totals raw → NFC:

  | | GPT-2 | Llama-3 | Gemma |
  |---|---|---|---|
  | hin | +0.11% | −0.00% | −0.11% |
  | ben | +0.51% | **+1.45%** | −0.60% |

  The effect is small, and its **sign depends on the tokenizer**. So NFC is not "free"; it makes the comparison reproducible. If production users send un-normalized text, the cost should be measured on what they actually send.

(Also harmless: `random.seed(1337)`, since nothing in the script draws a random number, and `.strip()`, which removes only the newline and edge whitespace.)

## Not claimed (checked, insufficient evidence)
- Per-line tokenization drops any cross-line context. That is irrelevant for single-sentence lines.
- Ratio direction depends on `--corpus` order, which is cosmetic.
