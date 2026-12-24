"""Line-level evidence for each finding in the A2 audit.

  1. split(" ") miscounts words on the double-space lines
  2. lowercasing changes English token counts (which words, which direction)
  3. NFC is a no-op on these files (the decoy)
  4. the eng/hin "parallel" files are not parallel
  5. "Hindi has more Unicode characters per word" -- measure it
  6. tokenizer vs script: tokens per UTF-8 byte across tokenizers
  7. per-word ratio vs per-sentence ratio on the 4 pairs that ARE translations
  8. tok/char "agreeing" with tok/word is an identity, not a confirmation

Usage: python mechanisms.py <eng_sample.txt> <hin_sample.txt>
"""
import os
import sys
import unicodedata

import regex

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import toks  # noqa: E402


def lines(p):
    return [l.strip() for l in open(p, encoding="utf-8") if l.strip()]


def main(eng_p, hin_p):
    eng, hin = lines(eng_p), lines(hin_p)
    g = toks.load("gpt2")
    T = {n: toks.load(n) for n in ("gpt2", "llama3", "gemma")}

    print("== 1. split(' ') vs split() ==")
    for lang, L in (("eng", eng), ("hin", hin)):
        for i, l in enumerate(L, 1):
            a, b = len(l.split(" ")), len(l.split())
            if a != b:
                print(f"  {lang} line {i}: split(' ')={a} words, split()={b}  -> {l.split(' ')}")

    print("\n== 2. lowercasing, GPT-2 tokens per English line (orig -> lower) ==")
    for i, l in enumerate(eng, 1):
        a, b = len(g(l)), len(g(l.lower()))
        if a != b:
            words = [w for w in l.split() if len(g(" " + w)) != len(g(" " + w.lower()))]
            print(f"  eng line {i}: {a} -> {b} ({b - a:+d})  words that change: {words}")
    print(f"  total eng tokens: {sum(len(g(l)) for l in eng)} cased vs {sum(len(g(l.lower())) for l in eng)} lowercased")
    print(f"  total hin tokens: {sum(len(g(l)) for l in hin)} cased vs {sum(len(g(l.lower())) for l in hin)} lowercased (Devanagari has no case)")

    print("\n== 3. NFC ==")
    for lang, p in (("eng", eng_p), ("hin", hin_p)):
        raw = open(p, encoding="utf-8").read()
        print(f"  {lang}: NFC(text) == text -> {unicodedata.normalize('NFC', raw) == raw}; "
              f"NFD would change {sum(1 for a, b in zip(raw, unicodedata.normalize('NFD', raw)) if a != b) > 0}")
    # why normalizing is the right call: canonically-equivalent spellings tokenize differently
    pre, dec = "\u095e", "\u092b\u093c"   # FA WITH NUKTA (precomposed) vs PHA + NUKTA (combining)
    print(f"  'फ़' precomposed U+095E -> {len(g(pre))} gpt2 tokens; PHA+NUKTA -> {len(g(dec))} tokens; "
          f"NFC maps both to the same string: {unicodedata.normalize('NFC', pre) == unicodedata.normalize('NFC', dec)}")
    print(f"  in context 'दफ़्तर': {len(g('द' + pre + '्तर'))} vs {len(g('द' + dec + '्तर'))} gpt2 tokens")

    print("\n== 4. are the files parallel? (line i of each, side by side) ==")
    for i, (e, h) in enumerate(zip(eng, hin), 1):
        print(f"  {i:>2} | {e[:45]:<45} | {h}")

    print("\n== 5. code points / graphemes / UTF-8 bytes per whitespace word ==")
    for lang, L in (("eng", eng), ("hin", hin)):
        W = sum(len(l.split()) for l in L)
        cp = sum(len(l.replace(" ", "")) for l in L)
        gr = sum(len(regex.findall(r"\X", l.replace(" ", ""))) for l in L)
        by = sum(len(l.replace(" ", "").encode()) for l in L)
        print(f"  {lang}: {cp / W:.2f} code points/word, {gr / W:.2f} graphemes/word, {by / W:.2f} bytes/word")

    print("\n== 6. tokens per UTF-8 byte (1.0 = no compression at all) ==")
    for n, f in T.items():
        r = []
        for L in (eng, hin):
            r.append(sum(len(f(l)) for l in L) / sum(len(l.encode()) for l in L))
        print(f"  {n:<7} eng {r[0]:.3f}   hin {r[1]:.3f}   hin/eng {r[1] / r[0]:.2f}")

    print("\n== 7. the 4 pairs that are translations: per-word vs per-sentence ratio ==")
    pairs = [(4, 7), (5, 6), (7, 10), (8, 4)]  # (eng line, hin line), 1-indexed, checked by hand
    for n, f in T.items():
        te = sum(len(f(eng[i - 1])) for i, _ in pairs)
        th = sum(len(f(hin[j - 1])) for _, j in pairs)
        we = sum(len(eng[i - 1].split()) for i, _ in pairs)
        wh = sum(len(hin[j - 1].split()) for _, j in pairs)
        print(f"  {n:<7} tokens/sentence hin/eng = {th / te:.2f}   tokens/word hin/eng = {(th / wh) / (te / we):.2f}"
              f"   (words: eng {we}, hin {wh})")

    print("\n== 8. tok/char ratio = tok/word ratio x (words/char ratio) at corpus level ==")
    te, th = sum(len(g(l)) for l in eng), sum(len(g(l)) for l in hin)
    we, wh = sum(len(l.split()) for l in eng), sum(len(l.split()) for l in hin)
    ce, ch = sum(len(l) for l in eng), sum(len(l) for l in hin)
    lhs = (th / ch) / (te / ce)
    rhs = ((th / wh) / (te / we)) * ((wh / ch) / (we / ce))
    print(f"  (t/c)_hin/(t/c)_eng = {lhs:.4f};  fert ratio x (w/c ratio) = {rhs:.4f}  -> same numerator, not independent")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
