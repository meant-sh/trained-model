"""Write the fields cases, plus copies with the wrong and alternative answers swapped in.

Usage: python3 build.py
"""
import importlib, json, os

import lib

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.dirname(os.path.dirname(HERE))

for name in ("b1", "b2", "b3", "b4"):
    if os.path.exists(os.path.join(HERE, name + ".py")):
        importlib.import_module(name)

outs = {"main": open(os.path.join(JOB, "cases/train/fields.jsonl"), "w"),
        "wrong": open(os.path.join(HERE, "wrong.jsonl"), "w"),
        "alt": open(os.path.join(HERE, "alt.jsonl"), "w")}
for n, c in enumerate(lib.CASES, 1):
    base = {"id": "fields-%04d" % n, "category": c["category"], "request": c["request"], "setup": c["setup"],
            "reference": c["reference"], "check": c["check"], "kind": c["kind"]}
    outs["main"].write(json.dumps(base) + "\n")
    for which in ("wrong", "alt"):
        outs[which].write(json.dumps(dict(base, reference=c[which])) + "\n")
print(len(lib.CASES), "cases written")
