"""Write dev-b.jsonl and the probe files from the batch modules."""
import json, sys, importlib
import common

OUT = "/path/to/job/dev/dev-b.jsonl"
HERE = "/tmp/scratch/dev-b/"
for name in sys.argv[1:]:
    importlib.import_module(name)

def row(i, c, ref=None):
    return json.dumps({"id": f"devb-{i:04d}", "category": c["cat"], "request": c["request"],
                       "setup": c["setup"], "reference": ref or c["reference"],
                       "check": c["check"], "kind": c["kind"]})

with open(OUT, "w") as f, open(HERE + "wrong.jsonl", "w") as w, open(HERE + "alt.jsonl", "w") as a:
    for i, c in enumerate(common.CASES, 1):
        f.write(row(i, c) + "\n")
        if c["wrong"]:
            w.write(row(i, c, c["wrong"]) + "\n")
        if c["alt"]:
            a.write(row(i, c, c["alt"]) + "\n")
levels, cats = {}, {}
for c in common.CASES:
    levels[c["level"]] = levels.get(c["level"], 0) + 1
    cats[c["cat"]] = cats.get(c["cat"], 0) + 1
print(len(common.CASES), levels, cats,
      "wrong", sum(1 for c in common.CASES if c["wrong"]), "alt", sum(1 for c in common.CASES if c["alt"]))
