"""Run the intern's fertility.py UNMODIFIED, but serve tiktoken's "gpt2" encoding
from the local ranks file when tiktoken cannot download it (offline sandboxes).
On a machine with internet this wrapper is unnecessary:
    python starter_kit/fertility.py --corpus eng=... --corpus hin=... --tokenizer gpt2

Usage: python run_original.py <path/to/fertility.py> [fertility.py args...]
"""
import os
import runpy
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import tiktoken  # noqa: E402
import toks  # noqa: E402

_orig = tiktoken.get_encoding


class _Enc:
    def __init__(self, f):
        self.encode = f


def _patched(name):
    try:
        return _orig(name)
    except Exception:
        if name == "gpt2":
            return _Enc(toks.load("gpt2"))
        raise


tiktoken.get_encoding = _patched
script = sys.argv[1]
sys.argv = [script] + sys.argv[2:]
runpy.run_path(script, run_name="__main__")
