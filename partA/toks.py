"""Tokenizer loader used by every Part A script.

Specs:
  gpt2          GPT-2 byte-level BPE (50,257 vocab). Uses tiktoken's own "gpt2"
                encoding if it can be downloaded, else the identical ranks file
                bundled in openai-whisper (tokenizers/gpt2.tiktoken).
  llama3        Llama-3 BPE (128k vocab), tokenizer.json from npm @lenml/tokenizer-llama3@3.7.2
  gemma         Gemma SentencePiece-BPE (256k vocab), tokenizer.json from npm @lenml/tokenizer-gemma@3.7.2
  hf:<repo_id>  any Hugging Face tokenizer (needs network), e.g. hf:google/muril-base-cased

Every encoder returns token ids for the raw string with NO special tokens (no BOS/EOS),
so counts are comparable across tokenizers.
"""
import base64
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TOKDIR = os.path.join(HERE, "tokenizers")

GPT2_PAT = r"""'(?:[sdmt]|ll|ve|re)| ?\p{L}+| ?\p{N}+| ?[^\s\p{L}\p{N}]+|\s+(?!\S)|\s+"""


def _gpt2():
    import tiktoken
    try:
        return tiktoken.get_encoding("gpt2").encode
    except Exception:
        ranks = {}
        with open(os.path.join(TOKDIR, "gpt2.tiktoken"), "rb") as f:
            for line in f:
                if line.strip():
                    tok, rank = line.split()
                    ranks[base64.b64decode(tok)] = int(rank)
        enc = tiktoken.Encoding(
            name="gpt2_local",
            pat_str=GPT2_PAT,
            mergeable_ranks=ranks,
            special_tokens={"<|endoftext|>": 50256},
            explicit_n_vocab=50257,
        )
        return enc.encode


def _from_json(name):
    from tokenizers import Tokenizer
    tok = Tokenizer.from_file(os.path.join(TOKDIR, f"{name}.tokenizer.json"))
    return lambda s: tok.encode(s, add_special_tokens=False).ids


def load(spec):
    if spec == "gpt2":
        return _gpt2()
    if spec in ("llama3", "gemma"):
        return _from_json(spec)
    if spec.startswith("hf:"):
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained(spec[3:])
        return lambda s: tok.encode(s, add_special_tokens=False)
    raise ValueError(f"unknown tokenizer spec {spec!r}")


if __name__ == "__main__":
    # sanity checks against well-known ids
    g = load("gpt2")
    print("gpt2  'hello world' ->", g("hello world"), "(expect [31373, 995])")
    l = load("llama3")
    print("llama3 'Hello world' ->", l("Hello world"), "(expect [9906, 1917])")
    m = load("gemma")
    print("gemma 'Hello world' ->", m("Hello world"))
