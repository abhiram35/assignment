# Lab notebook

Format: hypothesis → experiment → result → revision. Entries 1–14 are from the first working session (2026-12-21), done with Claude as described in AI_USAGE.md. Entries 15–18 are from a second working session with Claude (2026-12-24), in which the FLORES+ run was done.

---

### 1. Can I reproduce REPORT_v0 at all?
- **Hypothesis:** if the numbers don't reproduce, everything else is moot.
- **Experiment:** `audit/run_original.py` running the unmodified `fertility.py` with GPT-2.
- **Result:** exact match: eng 1.27 / 0.226, hin 7.45 / 1.579, 5.89×. Every later delta is measured from here.

### 2. Dead end: the sandbox can't reach Hugging Face or OpenAI's blob store
- `tiktoken.get_encoding("gpt2")` and `from_pretrained` both fail (proxy 403).
- **Workaround:** the GPT-2 ranks file is bundled in the `openai-whisper` PyPI sdist, and the Llama-3 and Gemma `tokenizer.json` files ship inside npm packages `@lenml/tokenizer-*@3.7.2`.
- **Check:** known ids reproduce: GPT-2 "hello world" → [31373, 995]; Llama-3 "Hello world" → [9906, 1917]. SHA-256 of each file is recorded in `partA/tokenizers/SHA256SUMS`.

### 3. First look at the data
- **Surprise:** the "parallel line-by-line" corpora aren't parallel. Line 1 is an airport sentence in English vs "I like morning tea" in Hindi.
- Only 4 English lines have a full Hindi translation anywhere: eng 4/5/7/8 ↔ hin 7/6/10/4, matched by hand.
- Line 3 is a partial match *at the same index*: the Hindi drops "from a small shop near MG Road". I first wrote "no line index matches", which was wrong; this was caught on re-reading.
- Both files contain a double space (eng l.7, hin l.10).

### 4. Hypothesis: the code bugs explain most of the 5.89×
- **Experiment:** `audit/ablate.py`, one switch at a time.
- **Result: wrong.** `split(" ")` +0.6%, lowercasing +2.9%, mean-of-ratios +0.3%; all three together +3.8% (GPT-2).
- **Revision:** the bugs are real but small, and they bias *toward understating* the gap. The big effects must be conceptual.

### 5. Surprise: lowercasing *adds* English tokens
- The script lowercases "so casing doesn't add noise", i.e. it assumes casing is neutral.
- GPT-2 tokens: `Thursday.`, `NASA`, `GPU` each +1 when lowercased (96 → 99 total). Hindi is unchanged (no case).
- So lowercasing inflates English fertility and shrinks the ratio. It is an asymmetric bias.

### 6. NFC: suspicious-looking, actually fine
- **Hypothesis:** NFC might be altering Devanagari (nukta) and changing counts.
- **Result:** `NFC(text) == text` for both files, and the ablation delta is exactly 0.000.
- My first attempt to show *why* NFC is right used 'पहुँची', which is identical under NFC and NFD, so it demonstrated nothing.
- **Replaced with:** 'फ़' precomposed (U+095E) = 2 GPT-2 tokens vs PHA+NUKTA = 4; 'दफ़्तर' is 10 vs 12. Canonically-equal spellings tokenize differently, so normalizing is correct.

### 7. Is it the script or the tokenizer?
- **Report's claim:** Hindi has more characters per word.
- **Measured:** Hindi has *fewer*: 3.90 vs 4.86 code points/word. It has more *bytes*: 11.67 vs 4.86.
- **Tokens/byte:** GPT-2 hin 0.601 vs eng 0.214; Llama-3 0.204 vs 0.212; Gemma 0.152 vs 0.205.
- **Conclusion:** a tokenizer effect. Same script, Hindi at English-like cost per byte once the vocab has Devanagari merges.

### 8. Tokenizer choice dwarfs everything else
- Same unmodified script: GPT-2 5.89×, Llama-3 2.08×, Gemma 1.58×.

### 9. Per-word vs per-sentence on the 4 real pairs
- GPT-2: 6.21 (per word) vs 5.74 (per sentence). Per-word overstates Hindi here.
- **Inconsistency:** `analyze.py` gave 5.88 for the same pairs.
- **Cause:** analyze.py collapses whitespace, and the double space costs +1 GPT-2 token in each language. On a 33-token English denominator that alone moves the ratio 3%.
- **Lesson:** n = 4 ratios are fragile; report CIs.

### 10. Dead end: getting FLORES from GitHub
- `openlanguagedata/flores` is archived. A commit called "wipe files" removed everything, and the history never contained the data (it was shipped as release zips, which have now been deleted).
- FLORES+ is HF-only (gated), so the prep script must run on my machine.

### 11. Dead end-ish: UDHR as a stand-in
- NLTK `udhr2` from GitHub has eng/hin/kan/tam/mal/ben/mar (no Telugu).
- It isn't line-aligned (Hindi has a translator's preface), and the Kannada file has OCR damage ("ಪ್ರಪಂಚ ದಲ್ಲಿ", spaces inside words).
- Usable only at whole-document level.
- **Result anyway:** Llama-3 is ~2.8× on Hindi but ~8.7–9.7× on kan/tam/mal; Gemma ~1.9× and ~3.0–3.6×.
- Per-word vs per-document: Malayalam (Gemma) 6.48 vs 3.02, but Hindi 1.64 vs 1.88. **The per-word bias flips sign between Hindi and Dravidian languages.**

### 12. Part B: GB or GiB?
- The spec says "24 GB". Decimal → 25.7 sequences; binary → 28.9.
- **Test:** predicted KV util for every un-preempted row. Decimal matches all 11 to 2 d.p.; binary would give 0.83 for the batch-24 long row vs 0.93 logged. Decimal it is.
- **Confirmation:** batch − preempted = 25 for both overloaded rows.

### 13. Part B: `reported_tok_s` includes prompt tokens
- n × (prompt + gen) / wall matches every row within 0.2 tok/s.
- Real goodput at batch 24 long: 200.9 tok/s by two routes.

### 14. Unexplained: `e2e_ms_p95` > `wall_clock_s` in 12/13 rows
- The ratio is 1.03–1.18. That is impossible if all requests start at t=0 within the wall clock, so I don't use the column. Flagged as an open question.

---

### 15. FLORES run
- **Predictions, recorded before running `analyze.py`.** These were extrapolated from the small checks in entries 9 and 11 and picked from options Claude laid out. They are not an independent forecast.
  - Llama-3 Hindi per-sentence premium **under 2×** (near the starter pairs' 1.91, on the theory that UDHR's 2.83 was inflated by its legal register).
  - Llama-3 Dravidian **about 4–7×** (same theory: UDHR's 8.7–9.7× inflated by register and OCR noise).
  - Gemma on Dravidian **≈ ⅓ of Llama-3**.
  - Per-word **overstates** Dravidian and **understates** Hindi.
- **Corpus build** (`python prep_flores.py --out corpus --split devtest`):
  - 8 langs × 1,012 sentences, ids identical across languages.
  - Lines changed by whitespace collapse / NFC: eng 0/0, hin 6/93, kan 208/7, tam 75/2, tel 136/1, mal 54/4, ben 71/**609**, mar 57/0.
  - **Surprise:** NFC was a no-op on the starter files, but it rewrites 609 of 1,012 Bengali lines (see entry 17).
- **Run:** `python analyze.py --corpus corpus --tokenizers gpt2,llama3,gemma,hf:google/muril-base-cased --out results`

  | Llama-3 per-sentence premium | hin | mar | ben | kan | tam | tel | mal |
  |---|---|---|---|---|---|---|---|
  | FLORES | 2.52 | 2.79 | 5.84 | 8.84 | 7.64 | 8.28 | 8.93 |
  | UDHR (entry 11) | 2.83 | – | – | 9.44 | 9.74 | – | 8.65 |

- **What didn't match:**
  - Hindi is 2.52, not under 2×. The 4 starter pairs (1.91) were simply too few.
  - Dravidian is 7.6–8.9×, not 4–7×. UDHR was *not* badly inflated: Kannada and Malayalam are within 7% of it. Tamil is the exception (UDHR 9.74 vs FLORES 7.64, −22%), unexplained.
  - **Revision:** the "UDHR is noisy, so discount it" theory was wrong. Document-level UDHR was a decent estimate, while n = 4 sentence pairs was not.
- **What matched:**
  - Gemma/Llama-3 on Dravidian = 0.34–0.37 (kan 3.29/8.84, tam 2.60/7.64, tel 2.86/8.28, mal 3.24/8.93).
  - Per-word direction holds for **every** tokenizer: hin understated (Llama-3 2.15 vs 2.52), Dravidian overstated (mal 13.10 vs 8.93).
- **Surprises:**
  - Marathi is Devanagari like Hindi, yet per-word *overstates* it (3.21 vs 2.79), like the Dravidian languages. So the per-word bias follows morphology (agglutination), not script.
  - Bengali is 2.3× Hindi under Llama-3 (5.84 vs 2.52) despite the related language. This is about vocab coverage of the script.
- **CIs are ±1%.** At n = 1,012, sampling noise is no longer the limiting factor. Domain is.

### 16. MuRIL: too good to be true?
- **Hypothesis:** an Indic-specific vocab should be cheapest. But a premium of ~1.0 for Bengali looks suspicious: maybe WordPiece emits `[UNK]` for unknown characters and undercounts.
- **Experiment:** count `[UNK]` and check that decode(encode(s)) == s (ignoring spaces) on every line.
- **Result:** `[UNK]` is negligible (≤0.4%, Telugu worst). But round-trip **fails** on 290 kan / 250 mal / 185 tel / 28 mar lines. Every failure is explained by MuRIL deleting zero-width non-joiner/joiner (U+200C/U+200D) or by `[UNK]`.
- **Effect:** at most ~1.8% undercount (528 such characters vs 29,382 Kannada tokens). The headline stands: MuRIL is 1.00–1.20× for every language.
- **Revision:** keep MuRIL as a "what an Indic vocab can do" reference, not a serving option. It is an encoder-only BERT tokenizer and is lossy on Indic text.
- **Dead end on the way:** `hf:` tokenizers crashed at first because `transformers` wasn't in requirements.txt. Fixed.

### 17. NFC on real data
- **Hypothesis:** NFC rewrote 609 Bengali lines, so it might change token counts.
- **Experiment:** `python audit/nfc_flores.py`, which tokenizes raw FLORES text with and without NFC.
- **Result:**
  - Bengali tokens: GPT-2 +0.51%, **Llama-3 +1.45%**, Gemma −0.60%.
  - Hindi: within ±0.11%.
- **Revision to A2:** NFC is still the right call (reproducible, one canonical form), but it isn't neutral. The sign depends on the tokenizer, so measure production cost on the text users actually send.

### 18. Reproducibility and hardening for the defense
- **Hypothesis:** if someone re-runs everything from scratch, they get the same numbers.
- **Experiment:**
  - re-ran `analyze.py` on FLORES into a fresh folder
  - re-ran `capacity.py` and `ablate.py` after edits
- **Result:**
  - `results.md`/`results.csv` are byte-identical.
  - `capacity.py` and `ablate.py` default outputs are unchanged vs `expected_outputs_session1.txt`.
- **Two problems found in my own scripts:**
  - **`ablate.py`'s docstring claimed it checked itself against `fertility.py`, but no check existed.** Added a real assertion. It passes for all 3 tokenizers and aborts on a deliberately broken copy.
  - **`capacity.py` hard-coded log values** (3584, 512, 1607.4, the batch-24/48 rows). An edited CSV would have given silently wrong numbers. It now derives them from the CSV, and spec values are flags (e.g. `--kv-bytes 1` → 51.4 seqs).
- **Side finding:** REPORT_v0's "~1600 tok/s best observed" isn't the log's best. The counter peaks at 2267.3 (batch 64, short prompts); 1607.4 is only the long-prompt peak (added to B3).
