# A3 — Corrected cross-language analysis

```
python prep_flores.py --out corpus --split devtest
python analyze.py --corpus corpus --tokenizers gpt2,llama3,gemma --out results
# optional, needs network: add an Indic-specific tokenizer, e.g. hf:google/muril-base-cased
```

## Method (what changed vs `fertility.py`)
- Parallel corpus (FLORES+ devtest, 1,012 shared sentence ids), so a sentence holds the *content* constant.
- Text is tokenized as-is: NFC, whitespace-collapsed, **not** lowercased, no special tokens (BOS/EOS would add a constant per sentence and bias short sentences).
- Corpus-level ratio of sums, because cost is total tokens.
- Tokenizers:
  - GPT-2 (50k, English-centric; the report's choice)
  - Llama-3 (128k, the same vocab size as the serving model)
  - Gemma (256k, multilingual, strong Indic coverage)
  - MuRIL (`hf:google/muril-base-cased`, 197k WordPiece, trained on Indian languages), an Indic-specific reference point
- Four denominators, computed on exactly the tokenized string: whitespace word, grapheme cluster (`\X`), UTF-8 byte, parallel sentence.
- 95% CI on the per-sentence premium by paired bootstrap over sentence ids (2,000 resamples).

## Results (FLORES+ devtest, 1,012 sentences, `results/results.md` has every raw rate)

```
python analyze.py --corpus corpus --tokenizers gpt2,llama3,gemma,hf:google/muril-base-cased --out results
```

**Token premium vs English per parallel sentence** (95% paired-bootstrap CI ≈ ±1% everywhere, see results.md):

| tokenizer (vocab) | hin | mar | ben | kan | tam | tel | mal |
|---|---|---|---|---|---|---|---|
| GPT-2 (50k, the report's) | 7.42 | 7.85 | 9.60 | 13.57 | 15.53 | 12.96 | 15.16 |
| **Llama-3 (128k, proxy for ours)** | **2.52** | **2.79** | **5.84** | **8.84** | **7.64** | **8.28** | **8.93** |
| Gemma (256k, multilingual) | 1.86 | 2.25 | 2.67 | 3.29 | 2.60 | 2.86 | 3.24 |
| MuRIL (197k, Indic-specific)* | 1.16 | 1.06 | 1.00 | 1.06 | 1.06 | 1.20 | 1.18 |

**The same data under different denominators (Llama-3):**

| lang | per word | per grapheme | per byte | **per sentence** |
|---|---|---|---|---|
| hin | 2.15 | 3.87 | 0.99 | **2.52** |
| mar | 3.21 | 4.60 | 1.04 | **2.79** |
| ben | 6.55 | 9.45 | 2.21 | **5.84** |
| kan | 12.03 | 12.97 | 3.12 | **8.84** |
| tam | 9.98 | 10.12 | 2.40 | **7.64** |
| tel | 10.71 | 14.32 | 3.10 | **8.28** |
| mal | 13.10 | 14.86 | 2.87 | **8.93** |

**What the tables show:**
1. **The tokenizer is the main factor.** Hindi costs 7.42× English under GPT-2, 2.52× under Llama-3, 1.86× under Gemma and 1.16× under MuRIL, for the same sentences. The premium is mostly a property of the vocabulary, not of the language.
2. **"Indic" is not one bucket.** Under Llama-3, the two Devanagari languages cost ~2.5–2.8×, Bengali 5.8× and the Dravidian languages 7.6–8.9×. Bengali is closely related to Hindi but costs 2.3× as much, which points to script coverage in the vocabulary rather than the language.
3. **Per-word is biased in opposite directions.** It *understates* Hindi (2.15 vs 2.52, −15%) and *overstates* Malayalam (13.10 vs 8.93, +47%). This holds for all four tokenizers. Marathi is written in Devanagari but is more agglutinative, and per-word overstates it (3.21 vs 2.79). So the bias follows **morphology, not script**.
4. **Per-byte would hide the problem.** It says Llama-3's Hindi costs the same as English (0.99) while the real per-sentence cost is 2.52×, because Devanagari is 3 UTF-8 bytes per code point.
5. **Sampling noise is not the issue.** With 1,012 sentences the CIs are about ±1%. The remaining uncertainty is about domain (A1), not sample size.

\*MuRIL caveats, measured: its BERT-style tokenizer silently **deletes zero-width (non-)joiners** (U+200C/U+200D). That makes 290 Kannada, 250 Malayalam and 185 Telugu lines fail to round-trip, and undercounts tokens by at most ~1.8%. `[UNK]` is ≤0.4% of tokens (Telugu worst). MuRIL is an encoder-only (BERT) tokenizer, so it shows what an Indic-focused vocabulary *can* achieve; it is not a model we could serve for generation.

**The three expectations listed before the run:**
- (i) Llama-3 ~2× on Hindi but much worse on Dravidian: **holds** (2.52 vs 7.6–8.9).
- (ii) Per-word overstates Dravidian and understates Hindi: **holds** for every tokenizer.
- (iii) Per-byte makes Devanagari look cheaper than English: **only partly.** Gemma, yes (0.73). Llama-3 shows parity (0.99), not cheaper. Either way per-byte hides a 2.5× real cost.

For reference, the same pipeline on the two small genuinely-parallel texts available while building it. These are **pipeline checks, not results**:
- 4 translated starter pairs, Hindi per-sentence premium:

  | tokenizer | premium |
  |---|---|
  | GPT-2 | 5.88 |
  | Llama-3 | 1.91 |
  | Gemma | 1.61 |

- UDHR whole-document premium:

  | tokenizer | hin | kan | tam | mal |
  |---|---|---|---|---|
  | GPT-2 | 8.68 | 14.67 | 19.73 | 15.12 |
  | Llama-3 | 2.83 | 9.44 | 9.74 | 8.65 |
  | Gemma | 1.88 | 3.61 | 3.22 | 3.02 |

  Legal register and OCR noise apply.

How well the small checks predicted FLORES (Llama-3): the 4 starter pairs gave Hindi 1.91 (FLORES 2.52, too low). UDHR was close: kan 9.44 / tam 9.74 / mal 8.65 vs FLORES 8.84 / 7.64 / 8.93. Four sentences are not enough to estimate a premium.

## Which single number should drive routing and cost?

**Tokens per parallel sentence, relative to English, measured with the production tokenizer (the "token premium"), as a ratio of corpus totals.**

The denominator exists to hold constant the thing we pay for: *the same request*. Cost, latency, KV memory (112 KiB/token, Part B) and context-window consumption all scale with tokens **for a given piece of content**. Only a parallel sentence keeps content fixed across languages. The other units measure the writing system, not the message:
- **Per word:** a word carries a different amount of meaning per language. Hindi splits postpositions and auxiliaries into separate words (more words), and Dravidian languages agglutinate (Malayalam has ~0.5 words per English word). Per-word fertility is biased in **opposite directions** for Hindi and Dravidian languages, so it cannot even rank them.
- **Per grapheme / code point:** depends on how a script encodes vowels (matras, viramas), not on content.
- **Per byte:** depends on UTF-8 (1 byte for Latin, 3 for Indic). It is a good diagnostic of *tokenizer* efficiency (how far from byte-fallback), and useless as a cost unit.

The premium multiplies directly into money: cost per request in language L ≈ English cost × premium_L (for input; output also depends on reply length). It is also the right routing threshold, e.g. "route language L to a model whose tokenizer brings premium_L under X".

**Counterfactual to be ready for:** "What if our traffic were romanized Hindi?" Then FLORES's Devanagari premium is the wrong number. You'd need the premium on the script mix users actually send, which is why A4's production metric watches the realized premium.
