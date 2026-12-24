# AI usage

**Tool:** Claude (Anthropic), in one long working session on 2026-12-21, plus `TODO: anything else you used`.

## What Claude did
- Wrote all the code in `partA/` and `partB/`: the ablation harness, the line-level mechanism checks, the FLORES prep and analysis scripts, and the capacity calculator.
- Ran every experiment in NOTEBOOK entries 1–14 and drafted the write-ups (A2, Part B answers, A1/A3/A4 drafts, Part C memo).
- Found the offline workaround for tokenizers: the GPT-2 ranks file from the openai-whisper package, Llama-3 and Gemma from npm.
- Checked vLLM metric names against the vLLM docs rather than from memory.

## Where it was wrong or needed correcting (from the session, verifiable in the notebook)
- Two of its own scripts disagreed on the same quantity (5.74 vs 5.88). This was traced to whitespace handling (entry 9). That was a real inconsistency, not a typo.
- Its first "NFC is correct" demonstration used a string that NFC/NFD leave unchanged, so it proved nothing. It was replaced (entry 6).
- It first wrote that no line index of the starter files pairs a sentence with its translation. Line 3 is a partial translation at the same index. It also attached the bootstrap CI for 5.88 to the raw 5.74 estimate. Both were caught in its own verification pass and fixed.
- Its first draft of `prep_flores.py` had a wrong FLORES config code for Bengali, fixed before running.
- It spent effort on two dead-end data sources (FLORES GitHub history, UDHR line alignment) before settling on running FLORES locally.

## What I verified myself
`TODO — be specific and honest; this is what the defense will probe:`
- [ ] re-ran `run_original.py`, `ablate.py`, `mechanisms.py`, `capacity.py` and got the same numbers
- [ ] re-derived KV bytes/token (114,688) and the 25-sequence capacity by hand
- [ ] ran `prep_flores.py` + `analyze.py` on FLORES myself; results are from my run
- [ ] read every line of `analyze.py` and can explain the bootstrap
- [ ] places I disagreed with Claude or changed its conclusion: …
- [ ] places Claude misled me that I caught: …
