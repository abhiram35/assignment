"""A1: build the eval corpus from FLORES+ (devtest split, 1012 sentences per language).

FLORES+ is gated on Hugging Face. One-time setup on your machine:
  1. open https://huggingface.co/datasets/openlanguagedata/flores_plus and accept the terms
  2. pip install datasets && hf auth login   (paste a read token)

Then:
  python prep_flores.py --out corpus/ --split devtest

Writes corpus/<lang>.txt, one sentence per line, line i of every file = the same
FLORES sentence id. Preprocessing is deliberately minimal and logged:
  - strip leading/trailing whitespace
  - collapse internal runs of whitespace to one ASCII space (counted and reported)
  - Unicode NFC (counted and reported: how many lines it actually changed)
Nothing is lowercased; nothing is dropped (the script aborts if any line is empty or ids mismatch).
"""
import argparse
import json
import os
import re
import unicodedata

LANGS = {
    "eng": "eng_Latn",
    "hin": "hin_Deva",
    "kan": "kan_Knda",
    "tam": "tam_Taml",
    "tel": "tel_Telu",
    "mal": "mal_Mlym",
    "ben": "ben_Beng",
    "mar": "mar_Deva",
}


def load(config, split):
    from datasets import load_dataset
    ds = load_dataset("openlanguagedata/flores_plus", config, split=split)
    rows = sorted(ds, key=lambda r: int(r["id"]))
    return [r["id"] for r in rows], [r["text"] for r in rows], (rows[0].get("domain"), rows[0].get("topic"))


def clean(s, stats):
    s0 = s.strip()
    s1 = re.sub(r"\s+", " ", s0)
    if s1 != s0:
        stats["whitespace_collapsed"] += 1
    s2 = unicodedata.normalize("NFC", s1)
    if s2 != s1:
        stats["nfc_changed"] += 1
    return s2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="corpus")
    ap.add_argument("--split", default="devtest", choices=["dev", "devtest"])
    ap.add_argument("--langs", default="eng,hin,kan,tam,tel,mal,ben,mar")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    ref_ids, manifest = None, {"source": "openlanguagedata/flores_plus", "split": a.split, "langs": {}}
    for code in a.langs.split(","):
        ids, texts, _ = load(LANGS[code], a.split)
        if ref_ids is None:
            ref_ids = ids
        assert ids == ref_ids, f"{code}: sentence ids differ from first language -- not parallel"
        stats = {"whitespace_collapsed": 0, "nfc_changed": 0}
        lines = [clean(t, stats) for t in texts]
        assert all(lines), f"{code}: empty line after cleaning"
        with open(os.path.join(a.out, f"{code}.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        manifest["langs"][code] = {"config": LANGS[code], "n": len(lines), **stats}
        print(code, manifest["langs"][code])
    with open(os.path.join(a.out, "MANIFEST.json"), "w") as f:
        json.dump(manifest, f, indent=2)


if __name__ == "__main__":
    main()
