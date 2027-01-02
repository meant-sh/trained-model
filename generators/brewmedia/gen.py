#!/usr/bin/env python3
"""Write cases/train/brewmedia.jsonl from the batch files.

Usage: python3 gen.py [OUT.jsonl]
The fixtures must exist first: python3 make_fixtures.py
"""
import collections
import importlib
import os
import sys

from common import CASES
from lib import HERE, write_jsonl

BATCHES = ["b1", "b2", "b3", "b4", "b5"]
DEFAULT_OUT = os.path.join(HERE, "..", "..", "cases", "train", "brewmedia.jsonl")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT
    for name in BATCHES:
        if os.path.exists(os.path.join(HERE, name + ".py")):
            importlib.import_module(name)
    rows = []
    for number, c in enumerate(CASES, 1):
        rows.append({
            "id": f"bm-{number:04d}", "category": "brewmedia", "request": c["request"],
            "setup": c["setup"], "reference": c["reference"], "check": c["check"],
            "kind": c["kind"], "needs": ["homebrew"],
        })
    write_jsonl(out, rows)
    tools = collections.Counter(c["tool"] for c in CASES)
    levels = collections.Counter(c["level"] for c in CASES)
    in_sets = sum(1 for c in CASES if c["cset"])
    named = sum(1 for c in CASES if c["names"])
    print(f"{len(CASES)} cases, {named} name the tool, {in_sets} in contrast sets")
    print("levels:", dict(levels))
    print("tools:", dict(tools))
    print("largest setup:", max(len(r["setup"]) for r in rows), "bytes; file:", os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
