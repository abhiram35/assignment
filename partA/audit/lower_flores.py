"""A2 follow-up: does lowercasing inflate English token counts on a real corpus?
Usage (from partA/, after prep_flores.py):  python audit/lower_flores.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import toks

lines = open("corpus/eng.txt", encoding="utf-8").read().splitlines()
for t in ("gpt2", "llama3", "gemma"):
    enc = toks.load(t)
    a, b = sum(len(enc(s)) for s in lines), sum(len(enc(s.lower())) for s in lines)
    print(f"{t:<7} English tokens cased {a}  lowercased {b}  ({100 * (b - a) / a:+.1f}%)")
