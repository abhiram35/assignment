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
- Four denominators, computed on exactly the tokenized string: whitespace word, grapheme cluster (`\X`), UTF-8 byte, parallel sentence.
- 95% CI on the per-sentence premium by paired bootstrap over sentence ids (2,000 resamples).

## Results
`TODO:` paste `results/results.md` here (both tables), then write 3–4 sentences on what *you* see.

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

Things to check against those expectations when FLORES numbers arrive:
- (i) Does Llama-3 stay ~2× on Hindi but much worse on Dravidian?
- (ii) Does per-word overstate Dravidian and understate Hindi?
- (iii) Does per-byte make Devanagari look *cheaper* than English (Llama-3 per-byte hin/eng was 0.89 on the 4 starter pairs, 0.96 on the full non-parallel starter files) purely because Devanagari is 3 bytes per code point?

If any of these fails on FLORES, say so. That is a notebook entry.

## Which single number should drive routing and cost?

**Tokens per parallel sentence, relative to English, measured with the production tokenizer (the "token premium"), as a ratio of corpus totals.**

The denominator exists to hold constant the thing we pay for: *the same request*. Cost, latency, KV memory (112 KiB/token, Part B) and context-window consumption all scale with tokens **for a given piece of content**. Only a parallel sentence keeps content fixed across languages. The other units measure the writing system, not the message:
- **Per word:** a word carries a different amount of meaning per language. Hindi splits postpositions and auxiliaries into separate words (more words), and Dravidian languages agglutinate (Malayalam has ~0.5 words per English word). Per-word fertility is biased in **opposite directions** for Hindi and Dravidian languages, so it cannot even rank them.
- **Per grapheme / code point:** depends on how a script encodes vowels (matras, viramas), not on content.
- **Per byte:** depends on UTF-8 (1 byte for Latin, 3 for Indic). It is a good diagnostic of *tokenizer* efficiency (how far from byte-fallback), and useless as a cost unit.

The premium multiplies directly into money: cost per request in language L ≈ English cost × premium_L (for input; output also depends on reply length). It is also the right routing threshold, e.g. "route language L to a model whose tokenizer brings premium_L under X".

**Counterfactual to be ready for:** "What if our traffic were romanized Hindi?" Then FLORES's Devanagari premium is the wrong number. You'd need the premium on the script mix users actually send, which is why A4's production metric watches the realized premium.
