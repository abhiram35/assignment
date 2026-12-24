# The Audit — submission

```
NOTEBOOK.md            chronological lab notebook (graded)
AI_USAGE.md
starter_kit/           original kit, unmodified (for reproducibility)
partA/
  toks.py              tokenizer loader: gpt2 | llama3 | gemma | hf:<repo>
  tokenizers/          offline tokenizer files + SHA256SUMS
  audit/               A2 evidence: run_original.py, ablate.py, mechanisms.py, udhr_doclevel.py, nfc_flores.py
  corpus/, results/    FLORES+ devtest corpus (+ MANIFEST.json) and A3 results
  prep_flores.py       A1 corpus builder (FLORES+ devtest from Hugging Face)
  analyze.py           A3 corrected analysis (4 denominators, bootstrap CI)
  tests/pairs4/        4 genuine translation pairs from the starter files (pipeline test)
  A1_corpus.md  A2_audit.md  A3_analysis.md  A4_memo.md
partB/
  capacity.py          every Part B number
  answers.md           B1–B4
partC/memo.md
```

## Reproduce
```bash
pip install -r requirements.txt   # or just run setup_and_run.sh / setup_and_run_windows.bat
# A2 (offline OK)
cd partA/audit
S=../../starter_kit/corpus_sample
python run_original.py ../../starter_kit/fertility.py --corpus eng=$S/eng_sample.txt --corpus hin=$S/hin_sample.txt --tokenizer gpt2
python ablate.py --eng $S/eng_sample.txt --hin $S/hin_sample.txt --tokenizer gpt2   # and llama3, gemma
python mechanisms.py $S/eng_sample.txt $S/hin_sample.txt
# A1 + A3 (needs HF login + accepted FLORES+ terms)
cd .. && python prep_flores.py --out corpus && python analyze.py --corpus corpus --tokenizers gpt2,llama3,gemma,hf:google/muril-base-cased --out results
python audit/nfc_flores.py   # NFC effect on raw FLORES (A2)
# B
cd ../partB && python capacity.py ../starter_kit/bench/bench_log.csv
```
Tokenizer files come from `openai-whisper` (PyPI sdist, `whisper/assets/gpt2.tiktoken`) and npm `@lenml/tokenizer-llama3@3.7.2`, `@lenml/tokenizer-gemma@3.7.2`. On a machine with internet, `gpt2` uses tiktoken's own copy, and the local file is only a fallback.

Licensing note: the Llama-3 and Gemma tokenizer files are redistributed as shipped in those npm packages and remain under their own terms (Llama 3 Community License, Gemma Terms of Use). If you'd rather not include them, delete `partA/tokenizers/*.json` and re-fetch with `npm pack @lenml/tokenizer-llama3@3.7.2`.
