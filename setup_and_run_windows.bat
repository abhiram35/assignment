@echo off
REM Windows: double-click this file (it must sit in the your-submission folder).
setlocal
cd /d "%~dp0"
set PYTHONUTF8=1
set PIP_DISABLE_PIP_VERSION_CHECK=1

echo == 0/4 fresh Python environment ==
if exist .venv rmdir /s /q .venv
python -m venv .venv || goto :err
set "PY=%~dp0.venv\Scripts\python.exe"
"%PY%" -m pip install -r requirements.txt || goto :err
"%PY%" -c "import tiktoken, tokenizers, regex, numpy, datasets, huggingface_hub; print('packages OK')" || goto :err

echo == 1/4 tokenizer sanity check ==
pushd partA
"%PY%" toks.py || goto :err
popd

echo == 2/4 re-run A2 audit + Part B (offline) ==
set "S=..\..\starter_kit\corpus_sample"
pushd partA\audit
"%PY%" run_original.py ..\..\starter_kit\fertility.py --corpus eng=%S%\eng_sample.txt --corpus hin=%S%\hin_sample.txt --tokenizer gpt2 > ..\..\my_outputs_A2.txt || goto :err
for %%t in (gpt2 llama3 gemma) do "%PY%" ablate.py --eng %S%\eng_sample.txt --hin %S%\hin_sample.txt --tokenizer %%t >> ..\..\my_outputs_A2.txt
"%PY%" mechanisms.py %S%\eng_sample.txt %S%\hin_sample.txt >> ..\..\my_outputs_A2.txt || goto :err
popd
pushd partB
"%PY%" capacity.py ..\starter_kit\bench\bench_log.csv > ..\my_outputs_B.txt || goto :err
popd
echo saved my_outputs_A2.txt and my_outputs_B.txt - compare with expected_outputs_session1.txt

echo == 3/4 Hugging Face login ==
echo First accept the terms at https://huggingface.co/datasets/openlanguagedata/flores_plus
echo Then paste a READ token from https://huggingface.co/settings/tokens when asked (it stays invisible while you paste - that is normal).
"%PY%" -c "from huggingface_hub import login; login()" || goto :err

echo == 4/4 FLORES+ prep + analysis ==
pushd partA
"%PY%" prep_flores.py --out corpus --split devtest || goto :err
"%PY%" analyze.py --corpus corpus --tokenizers gpt2,llama3,gemma,hf:google/muril-base-cased --out results || goto :err
popd
echo.
echo DONE. Results: partA\results\results.md    Corpus log: partA\corpus\MANIFEST.json
pause
exit /b 0

:err
echo.
echo Something failed above - copy everything in this window and paste it to Claude.
pause
exit /b 1
