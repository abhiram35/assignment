"""A3: corrected cross-language tokenizer comparison.

Input: a directory of line-parallel files <lang>.txt (line i = same sentence in every file),
as written by prep_flores.py. English must be present (it is the reference).

For every tokenizer x language it reports four denominators computed on exactly the
string that is tokenized (no lowercasing, NFC already applied by prep):
  tok/word      whitespace words, str.split()
  tok/grapheme  extended grapheme clusters (regex \\X), spaces included
  tok/byte      UTF-8 bytes
  tok/sent      tokens per parallel sentence
and, per denominator, the implied "premium vs English" (lang metric / eng metric).
Only the per-parallel-sentence premium holds the *content* constant, so it is the
one that equals the cost multiplier for the same request. Its 95% CI comes from a
paired bootstrap over sentence ids.

Note: the only parallelism check here is equal line counts, which does NOT prove alignment
(the starter files have 10 lines each and are not parallel). Alignment is guaranteed upstream
by prep_flores.py, which asserts identical FLORES sentence ids.

Usage:
  python analyze.py --corpus corpus/ --tokenizers gpt2,llama3,gemma [--out results/]
"""
import argparse
import csv
import os

import numpy as np
import regex

import toks


def count(lines, enc):
    t = np.array([len(enc(s)) for s in lines])
    w = np.array([len(s.split()) for s in lines])
    g = np.array([len(regex.findall(r"\X", s)) for s in lines])
    b = np.array([len(s.encode("utf-8")) for s in lines])
    return t, w, g, b


def boot_ci(num, den, n=2000, seed=0):
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(num), size=(n, len(num)))
    r = num[idx].sum(1) / den[idx].sum(1)
    return np.percentile(r, [2.5, 97.5])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", required=True)
    ap.add_argument("--tokenizers", default="gpt2,llama3,gemma")
    ap.add_argument("--langs", default=None, help="comma list; default = every *.txt in corpus")
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    langs = a.langs.split(",") if a.langs else sorted(
        f[:-4] for f in os.listdir(a.corpus) if f.endswith(".txt"))
    assert "eng" in langs, "eng is the reference language"
    langs = ["eng"] + [l for l in langs if l != "eng"]
    text = {l: open(os.path.join(a.corpus, f"{l}.txt"), encoding="utf-8").read().splitlines() for l in langs}
    n = {len(v) for v in text.values()}
    assert len(n) == 1, f"files are not line-parallel: line counts {[(l, len(v)) for l, v in text.items()]}"
    N = n.pop()

    rows = []
    for tk in a.tokenizers.split(","):
        enc = toks.load(tk)
        c = {l: count(text[l], enc) for l in langs}
        te = c["eng"][0]
        for l in langs:
            t, w, g, b = c[l]
            m = dict(tok_word=t.sum() / w.sum(), tok_graph=t.sum() / g.sum(),
                     tok_byte=t.sum() / b.sum(), tok_sent=t.sum() / N)
            e = c["eng"]
            me = dict(tok_word=te.sum() / e[1].sum(), tok_graph=te.sum() / e[2].sum(),
                      tok_byte=te.sum() / e[3].sum(), tok_sent=te.sum() / N)
            lo, hi = boot_ci(t, te)
            rows.append(dict(tokenizer=tk, lang=l, sentences=N, tokens=int(t.sum()),
                             words=int(w.sum()), graphemes=int(g.sum()), bytes=int(b.sum()),
                             **{k: round(v, 4) for k, v in m.items()},
                             **{f"prem_{k}": round(m[k] / me[k], 3) for k in m},
                             prem_sent_ci_lo=round(lo, 3), prem_sent_ci_hi=round(hi, 3)))

    with open(os.path.join(a.out, "results.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)

    md = [f"Corpus: {a.corpus} ({N} parallel sentences per language)\n",
          "### Raw rates (tokens per unit)\n",
          "| tokenizer | lang | tok/word | tok/grapheme | tok/byte | tok/sentence |",
          "|---|---|---|---|---|---|"]
    md += [f"| {r['tokenizer']} | {r['lang']} | {r['tok_word']:.3f} | {r['tok_graph']:.3f} | "
           f"{r['tok_byte']:.3f} | {r['tok_sent']:.1f} |" for r in rows]
    md += ["\n### Premium vs English implied by each denominator (1.00 = same cost as English)\n",
           "| tokenizer | lang | per word | per grapheme | per byte | **per parallel sentence** [95% CI] |",
           "|---|---|---|---|---|---|"]
    md += [f"| {r['tokenizer']} | {r['lang']} | {r['prem_tok_word']:.2f} | {r['prem_tok_graph']:.2f} | "
           f"{r['prem_tok_byte']:.2f} | **{r['prem_tok_sent']:.2f}** [{r['prem_sent_ci_lo']:.2f}, "
           f"{r['prem_sent_ci_hi']:.2f}] |" for r in rows if r["lang"] != "eng"]
    open(os.path.join(a.out, "results.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
