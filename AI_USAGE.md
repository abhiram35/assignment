# AI usage

**Tool:** Claude (Anthropic) in two working sessions: 2026-12-21 (code, A2, Part B, Part C, drafts) and 2026-12-24 (FLORES run, A1/A3/A4 numbers, NOTEBOOK 15–17), plus `TODO: anything else you used`.

## What Claude did
- Wrote all the code in `partA/` and `partB/`: the ablation harness, the line-level mechanism checks, the FLORES prep and analysis scripts, and the capacity calculator.
- Ran every experiment in NOTEBOOK entries 1–14 and drafted the write-ups (A2, Part B answers, A1/A3/A4 drafts, Part C memo).
- Found the offline workaround for tokenizers: the GPT-2 ranks file from the openai-whisper package, Llama-3 and Gemma from npm.
- Checked vLLM metric names against the vLLM docs rather than from memory.
- Session 2 (2026-12-24): checked that my own re-run of the offline scripts (via `setup_and_run_windows.bat`) matches `expected_outputs_session1.txt`; it matches exactly, apart from line endings. Re-ran the UDHR and 4-pair checks (also identical). Ran `prep_flores.py` and `analyze.py` on FLORES+ (the Hugging Face login was mine), added MuRIL, and wrote the MuRIL round-trip check and `audit/nfc_flores.py`. Filled A1/A3/A4 with those numbers and drafted NOTEBOOK 15–17.
- The FLORES "predictions" in NOTEBOOK 15 were options Claude laid out (extrapolated from entries 9 and 11) that I picked before the run. They are recorded as such, not as my own forecast.

## Where it was wrong or needed correcting (from the session, verifiable in the notebook)
- Two of its own scripts disagreed on the same quantity (5.74 vs 5.88). This was traced to whitespace handling (entry 9). That was a real inconsistency, not a typo.
- Its first "NFC is correct" demonstration used a string that NFC/NFD leave unchanged, so it proved nothing. It was replaced (entry 6).
- It first wrote that no line index of the starter files pairs a sentence with its translation. Line 3 is a partial translation at the same index. It also attached the bootstrap CI for 5.88 to the raw 5.74 estimate. Both were caught in its own verification pass and fixed.
- Its first draft of `prep_flores.py` had a wrong FLORES config code for Bengali, fixed before running.
- It spent effort on two dead-end data sources (FLORES GitHub history, UDHR line alignment) before settling on running FLORES locally.
- The README and A3 advertised `hf:<repo>` tokenizers, but `transformers` was missing from requirements.txt, so they crashed. Found and fixed in session 2.
- It reported MuRIL's ~1.0× premiums only after checking for `[UNK]` and round-trip loss. That check found MuRIL silently deletes zero-width joiners (NOTEBOOK 16). Without it, the MuRIL row would have been reported at face value.

## What I verified myself
`TODO — be specific and honest; this is what the defense will probe:`
- [x] re-ran `run_original.py`, `ablate.py`, `mechanisms.py`, `capacity.py` on my machine (via the setup script); outputs match session 1 exactly (the comparison was done by Claude)
- [ ] re-derived KV bytes/token (114,688) and the 25-sequence capacity by hand
- [ ] FLORES results: `prep_flores.py` + `analyze.py` were run by Claude on my machine in session 2. `TODO: re-run them yourself and confirm results.md is identical`
- [ ] read every line of `analyze.py` and can explain the bootstrap
- [ ] places I disagreed with Claude or changed its conclusion: …
- [ ] places Claude misled me that I caught: …
