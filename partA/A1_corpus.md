# A1 — Eval corpus

**Source:** FLORES+ (OLDI, the maintained successor of Meta's FLORES-200), **devtest split**, CC BY-SA 4.0. Hugging Face: `openlanguagedata/flores_plus` (gated; accept terms, then `hf auth login`).
- English source sentences are sampled in equal parts from Wikinews, Wikijunior and Wikivoyage, then professionally translated into each language.
- Every language has the same sentence ids, so line *i* is the same content everywhere. That is what makes a per-sentence denominator meaningful.

**Languages (8):**

| code | language | FLORES+ config |
|---|---|---|
| eng | English | `eng_Latn` |
| hin | Hindi | `hin_Deva` |
| kan | Kannada | `kan_Knda` |
| tam | Tamil | `tam_Taml` |
| tel | Telugu | `tel_Telu` |
| mal | Malayalam | `mal_Mlym` |
| ben | Bengali | `ben_Beng` |
| mar | Marathi | `mar_Deva` |

The four Dravidian languages are required by A1. Bengali and Marathi are the remaining Part C languages.

**Size:** 1,012 sentences × 8 languages = 8,096 sentences. Totals after preprocessing (from `results/results.csv`):

| lang | words | graphemes | UTF-8 bytes | words per English word |
|---|---|---|---|---|
| eng | 21,901 | 131,966 | 132,096 | 1.00 |
| hin | 25,643 | 85,950 | 337,433 | 1.17 |
| mar | 19,046 | 80,207 | 355,430 | 0.87 |
| ben | 19,506 | 81,563 | 348,649 | 0.89 |
| kan | 16,100 | 89,994 | 374,964 | 0.74 |
| tam | 16,775 | 99,624 | 421,535 | 0.77 |
| tel | 16,938 | 76,328 | 353,422 | 0.77 |
| mal | 14,930 | 79,346 | 411,670 | 0.68 |

The last column already shows why per-word fertility can't compare these languages. The same 1,012 sentences take 1.17× as many words in Hindi but only 0.68× in Malayalam.

**Build:** `python prep_flores.py --out corpus --split devtest` → `corpus/<lang>.txt` + `corpus/MANIFEST.json`.
- The script asserts identical sentence ids across languages and no empty lines.
- Preprocessing is minimal and *counted* in MANIFEST.json:
  - strip edges
  - collapse whitespace runs to one space (fixes the `split(" ")` trap at the source)
  - NFC
- No lowercasing.
- Lines changed (from `corpus/MANIFEST.json`):

  | | eng | hin | mar | ben | kan | tam | tel | mal |
  |---|---|---|---|---|---|---|---|---|
  | whitespace collapsed | 0 | 6 | 57 | 71 | 208 | 75 | 136 | 54 |
  | NFC changed | 0 | 93 | 0 | **609** | 7 | 2 | 1 | 4 |

- **Finding:** NFC was a no-op on the starter files but rewrites 60% of Bengali lines and 9% of Hindi lines. Real text arrives in mixed Unicode forms. The effect on token counts is small (≤1.5%) and its sign depends on the tokenizer; see A2.
- Zero-width (non-)joiners (U+200C/U+200D) are left in the text because they are meaningful in Indic scripts. Note that MuRIL's tokenizer deletes them (A3).

**Dev/test hygiene:**
- devtest is used for the numbers in A3. dev (997 sentences) is kept for any re-run or tuning.
- I didn't tune anything, so this is belt-and-braces.

**What this corpus cannot tell you.**
- *Domain and register.* FLORES is edited, formal news/encyclopedic/travel prose translated from English. Our traffic is conversational and short, and Indian users code-mix (Hinglish) and often type Indic languages in **Latin script**. Romanized Hindi tokenizes like English-ish text, so the real per-language token premium in production could be far lower than measured here, and its mix can drift.
- *Translationese.* Sentences were translated *from* English by professionals. They follow English structure and are more formal and longer than what a native speaker would write, which biases the premium in a direction I can't sign without native-origin data.
- *Generation vs. prompt.* We measure the cost of *reading* a fixed text. Output cost depends on what the model chooses to say in each language.
- *Sample size.* 1,012 sentences gives tight bootstrap CIs on the *mean* premium (they quantify sentence-sampling noise only). The CIs say nothing about domain shift, and 1,012 sentences cannot characterize rare-token behavior (names, numbers, transliterated brands), which matters for chat.
- *Tokenizer.* The serving model's own tokenizer isn't in the kit (spec: "vocab 128k"). Llama-3 (128k) is a stand-in of the same size, not the same tokenizer.

**Considered and rejected:**
- the starter corpora (not parallel: line *i* is not line *i*'s translation (line 3 is a partial match), only 4 of 10 English lines have a full translation anywhere in the file, and n = 10)
- UDHR (NLTK `udhr2`): genuinely translated, but not line-aligned, legal register, and the Kannada file has OCR damage (spaces inside words) that inflates word counts. Kept only as a whole-document smoke test (`audit/udhr_doclevel.py`).
