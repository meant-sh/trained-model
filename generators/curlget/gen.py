"""Write the curlget cases and the two trial copies.

Usage: python3 gen.py
Writes cases/train/curlget.jsonl, and beside this file wrong.jsonl (each
reference swapped for a plausible wrong answer, every check must fail) and
alt.jsonl (each reference swapped for another right answer, every check
must pass).
"""

import importlib
import json
import os

import lib

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))

for name in ("batch1", "batch2", "batch3", "batch4"):
    if os.path.exists(os.path.join(HERE, name + ".py")):
        importlib.import_module(name)


def write(path, swap=None):
    """Write the cases, with the reference replaced by the swap key when given."""
    with open(path, "w") as handle:
        for case in lib.CASES:
            row = {key: value for key, value in case.items() if not key.startswith("_")}
            if swap:
                row["reference"] = case[swap]
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


write(os.path.join(REPO, "cases", "train", "curlget.jsonl"))
write(os.path.join(HERE, "wrong.jsonl"), "_wrong")
write(os.path.join(HERE, "alt.jsonl"), "_alt")
print(len(lib.CASES), "cases written")
