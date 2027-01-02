"""Build cases/train/brewtext.jsonl and the scratch files that prove the checks.

Run: python3 generators/brewtext/gen.py [SCRATCH_FOLDER]
With a scratch folder it also writes wrong.jsonl (each reference swapped for a
plausible wrong answer, which the lab should fail) and alt.jsonl (each swapped
for a different right answer, which the lab should pass).
"""
import collections
import importlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib

for name in ("part1", "part2", "part3", "part4", "part5"):
    if os.path.exists(os.path.join(HERE, name + ".py")):
        importlib.import_module(name)


def dump(path, cases):
    with open(path, "w") as handle:
        for one in cases:
            handle.write(json.dumps(one) + "\n")


def swapped(table):
    """Copies of the cases named in the table, with the reference replaced."""
    return [dict(one, reference=table[one["id"]]) for one in lib.CASES if one["id"] in table]


dump(os.path.join(HERE, "..", "..", "cases", "train", "brewtext.jsonl"), lib.CASES)
if len(sys.argv) > 1:
    dump(os.path.join(sys.argv[1], "wrong.jsonl"), swapped(lib.WRONG))
    dump(os.path.join(sys.argv[1], "alt.jsonl"), swapped(lib.ALT))

tools = collections.Counter(m["tool"] for m in lib.META.values())
print(len(lib.CASES), "cases;", sum(m["named"] for m in lib.META.values()), "name the tool")
print(dict(tools))
print(dict(collections.Counter(m["level"] for m in lib.META.values())))
print(sum(1 for m in lib.META.values() if m["group"]), "in contrast sets")
