"""Smoke test on a second, genuinely translated text: the UN Universal Declaration of
Human Rights (NLTK udhr2 corpus). Files are NOT line-aligned, so this compares whole
documents only. Used to (a) check the toolchain on Dravidian scripts and (b) show how far
the per-word "premium" drifts from the per-document one when word lengths differ.

Caveats: legal register; the Kannada file has OCR damage (spaces inside words), which
inflates its word count; Hindi has a 3-paragraph translator's preface that is removed below.

Get the data:  curl -L -o udhr2.zip https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/udhr2.zip && unzip udhr2.zip
Usage: python udhr_doclevel.py path/to/udhr2
"""
import os
import sys
import unicodedata

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import toks  # noqa: E402

LANGS = ["eng", "hin", "kan", "tam", "mal"]


def doc(d, lang):
    lines = open(os.path.join(d, f"{lang}.txt"), encoding="utf-8").read().splitlines()
    if lang == "hin":  # drop translator's preface: keep title, restart at the preamble heading
        k = next(i for i, l in enumerate(lines) if "प्रस्तावना" in l)
        lines = lines[:1] + lines[k:]
    return unicodedata.normalize("NFC", " ".join(" ".join(lines).split()))


def main(d):
    D = {l: doc(d, l) for l in LANGS}
    we = len(D["eng"].split())
    print(f"{'tok':<7}{'lang':<5}{'words/eng-word':>15}{'premium per doc':>17}{'premium per word':>18}")
    for t in ("gpt2", "llama3", "gemma"):
        enc = toks.load(t)
        te = len(enc(D["eng"]))
        for l in LANGS[1:]:
            tl, wl = len(enc(D[l])), len(D[l].split())
            print(f"{t:<7}{l:<5}{wl / we:>15.2f}{tl / te:>17.2f}{(tl / wl) / (te / we):>18.2f}")


if __name__ == "__main__":
    main(sys.argv[1])
