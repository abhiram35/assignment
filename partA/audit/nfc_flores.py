"""A2 follow-up: does NFC change token counts on real data? Uses the raw FLORES+ devtest text
(before prep_flores.py's NFC step) and tokenizes it with and without NFC.
Usage (from partA/):  python audit/nfc_flores.py
"""
import os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import toks
from datasets import load_dataset

for code, cfg in [("hin", "hin_Deva"), ("ben", "ben_Beng")]:
    raw = [re.sub(r"\s+", " ", r["text"].strip())
           for r in sorted(load_dataset("openlanguagedata/flores_plus", cfg, split="devtest"), key=lambda r: int(r["id"]))]
    nfc = [unicodedata.normalize("NFC", s) for s in raw]
    changed = sum(a != b for a, b in zip(raw, nfc))
    for t in ("gpt2", "llama3", "gemma"):
        enc = toks.load(t)
        a, b = sum(len(enc(s)) for s in raw), sum(len(enc(s)) for s in nfc)
        print(f"{code} {t:<7} lines changed by NFC {changed:4d}  tokens raw {a:7d}  NFC {b:7d}  delta {b - a:+6d} ({100 * (b - a) / a:+.2f}%)")
