"""One-factor-at-a-time ablation of fertility.py.

Re-implements analyze() with each suspected flaw behind a switch, asserts that the
all-original configuration gives exactly the same numbers as fertility.py's own
read_lines() + analyze() (imported from --fertility; the script aborts otherwise),
then flips ONE switch at a time (and finally all fixes together) and prints the
effect on eng / hin fertility and on the hin/eng ratio that drives REPORT_v0.

Usage:
  python ablate.py --eng ../../starter_kit/corpus_sample/eng_sample.txt \
                   --hin ../../starter_kit/corpus_sample/hin_sample.txt --tokenizer gpt2
"""
import argparse
import importlib.util
import os
import sys
import unicodedata

import regex

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import toks  # noqa: E402

ORIGINAL = dict(nfc=True, lower=True, split="space", agg="mean_of_ratios", chars="codepoints")
FIXES = {
    "split": "whitespace",      # str.split() instead of str.split(" ")
    "lower": False,             # tokenize text as users send it
    "agg": "ratio_of_sums",     # corpus-level ratio instead of mean of per-line ratios
    "nfc": False,               # suspected decoy: should change nothing
    "chars": "graphemes",       # user-perceived characters instead of code points
}


def read(path, nfc):
    out = []
    with open(path, encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line:
                continue
            if nfc:
                line = unicodedata.normalize("NFC", line)
            out.append(line)
    return out


def metric(lines, encode, cfg):
    per_f, per_c, T, W, C = [], [], 0, 0, 0
    for line in lines:
        if cfg["lower"]:
            line = line.lower()
        t = len(encode(line))
        w = len(line.split(" ")) if cfg["split"] == "space" else len(line.split())
        c = len(line) if cfg["chars"] == "codepoints" else len(regex.findall(r"\X", line))
        per_f.append(t / w)
        per_c.append(t / c)
        T, W, C = T + t, W + w, C + c
    if cfg["agg"] == "mean_of_ratios":
        return sum(per_f) / len(per_f), sum(per_c) / len(per_c)
    return T / W, T / C


def row(name, cfg, eng_path, hin_path, encode):
    e = metric(read(eng_path, cfg["nfc"]), encode, cfg)
    h = metric(read(hin_path, cfg["nfc"]), encode, cfg)
    return name, e[0], h[0], h[0] / e[0], e[1], h[1], h[1] / e[1]


def check_against_original(fertility_path, paths, encode):
    """The 'original' row must equal the intern's own code, or every delta below is meaningless."""
    spec = importlib.util.spec_from_file_location("fertility", fertility_path)
    fert = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fert)
    for p in paths:
        theirs = fert.analyze(fert.read_lines(p), encode)
        ours = metric(read(p, ORIGINAL["nfc"]), encode, ORIGINAL)
        assert all(abs(a - b) < 1e-12 for a, b in zip(theirs, ours)), f"{p}: ablate {ours} != fertility.py {theirs}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--eng", required=True)
    ap.add_argument("--hin", required=True)
    ap.add_argument("--tokenizer", default="gpt2")
    ap.add_argument("--fertility", default=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                        "..", "..", "starter_kit", "fertility.py"))
    a = ap.parse_args()
    enc = toks.load(a.tokenizer)
    check_against_original(a.fertility, (a.eng, a.hin), enc)

    rows = [row("original (reproduces REPORT_v0)", ORIGINAL, a.eng, a.hin, enc)]
    for k, v in FIXES.items():
        cfg = dict(ORIGINAL, **{k: v})
        rows.append(row(f"only {k} -> {v}", cfg, a.eng, a.hin, enc))
    code_fixed = dict(ORIGINAL, split="whitespace", lower=False, agg="ratio_of_sums")
    rows.append(row("all 3 code fixes (split, lower, agg)", code_fixed, a.eng, a.hin, enc))

    print(f"tokenizer: {a.tokenizer}")
    print(f"{'config':<40}{'eng t/w':>9}{'hin t/w':>9}{'hin/eng':>9}{'eng t/c':>9}{'hin t/c':>9}{'hin/eng':>9}")
    base = rows[0]
    for r in rows:
        print(f"{r[0]:<40}{r[1]:>9.3f}{r[2]:>9.3f}{r[3]:>9.3f}{r[4]:>9.3f}{r[5]:>9.3f}{r[6]:>9.3f}")
    print("\ndelta of hin/eng fertility ratio vs original:")
    for r in rows[1:]:
        print(f"  {r[0]:<40}{r[3] - base[3]:+.3f}  ({(r[3] / base[3] - 1) * 100:+.1f}%)")


if __name__ == "__main__":
    main()
