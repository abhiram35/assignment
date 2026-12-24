#!/usr/bin/env bash
# Mac/Linux: run from inside the your-submission folder:  bash setup_and_run.sh
set -e
cd "$(dirname "$0")"
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip -q
pip install -r requirements.txt -q
echo "== 1/4 tokenizer sanity check =="; (cd partA && python toks.py)
echo "== 2/4 re-run A2 audit + Part B (offline) =="
S=../../starter_kit/corpus_sample
(cd partA/audit && python run_original.py ../../starter_kit/fertility.py --corpus eng=$S/eng_sample.txt --corpus hin=$S/hin_sample.txt --tokenizer gpt2 \
  && for t in gpt2 llama3 gemma; do python ablate.py --eng $S/eng_sample.txt --hin $S/hin_sample.txt --tokenizer $t; done \
  && python mechanisms.py $S/eng_sample.txt $S/hin_sample.txt) > my_outputs_A2.txt
(cd partB && python capacity.py ../starter_kit/bench/bench_log.csv) > my_outputs_B.txt
echo "saved my_outputs_A2.txt, my_outputs_B.txt  (compare with expected_outputs_session1.txt)"
echo "== 3/4 Hugging Face login =="
echo "First accept the terms at https://huggingface.co/datasets/openlanguagedata/flores_plus"
echo "Then paste a READ token from https://huggingface.co/settings/tokens when asked."
hf auth login
echo "== 4/4 FLORES+ prep + analysis =="
(cd partA && python prep_flores.py --out corpus --split devtest && python analyze.py --corpus corpus --tokenizers gpt2,llama3,gemma,hf:google/muril-base-cased --out results)
echo "DONE. Results: partA/results/results.md   Corpus log: partA/corpus/MANIFEST.json"
