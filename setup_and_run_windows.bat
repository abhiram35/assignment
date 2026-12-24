@echo off
REM Windows: double-click, or run from inside the your-submission folder:  setup_and_run_windows.bat
cd /d "%~dp0"
python -m venv .venv || goto :err
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip -q
pip install -r requirements.txt -q || goto :err
set PYTHONUTF8=1
echo == 1/4 tokenizer sanity check ==
pushd partA & python toks.py & popd
echo == 2/4 re-run A2 audit + Part B (offline) ==
set S=..\..\starter_kit\corpus_sample
pushd partA\audit
python run_original.py ..\..\starter_kit\fertility.py --corpus eng=%S%\eng_sample.txt --corpus hin=%S%\hin_sample.txt --tokenizer gpt2 > ..\..\my_outputs_A2.txt
for %%t in (gpt2 llama3 gemma) do python ablate.py --eng %S%\eng_sample.txt --hin %S%\hin_sample.txt --tokenizer %%t >> ..\..\my_outputs_A2.txt
python mechanisms.py %S%\eng_sample.txt %S%\hin_sample.txt >> ..\..\my_outputs_A2.txt
popd
pushd partB & python capacity.py ..\starter_kit\bench\bench_log.csv > ..\my_outputs_B.txt & popd
echo saved my_outputs_A2.txt, my_outputs_B.txt (compare with expected_outputs_session1.txt)
echo == 3/4 Hugging Face login ==
echo First accept the terms at https://huggingface.co/datasets/openlanguagedata/flores_plus
echo Then paste a READ token from https://huggingface.co/settings/tokens when asked.
hf auth login
echo == 4/4 FLORES+ prep + analysis ==
pushd partA
python prep_flores.py --out corpus --split devtest || goto :err
python analyze.py --corpus corpus --tokenizers gpt2,llama3,gemma --out results || goto :err
popd
echo DONE. Results: partA\results\results.md   Corpus log: partA\corpus\MANIFEST.json
pause
exit /b 0
:err
echo Something failed above - copy the error and paste it to Claude.
pause
exit /b 1
