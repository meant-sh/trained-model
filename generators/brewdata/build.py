"""Assemble the cases into cases/train/brewdata.jsonl. Run: python3 build.py [module ...]"""
import importlib, json, sys, collections
import lib

mods = sys.argv[1:] or ["g1", "g2", "g3", "g4", "g5"]
for m in mods:
    importlib.import_module(m)
out = "/Users/dpetersen/Development/meant-trained-model/cases/train/brewdata.jsonl"
with open(out, "w") as f:
    for i, c in enumerate(lib.CASES):
        d = {"id": "bd-%04d" % (i + 1)}
        d.update({k: v for k, v in c.items() if not k.startswith("_")})
        f.write(json.dumps(d, ensure_ascii=False) + "\n")
tools = collections.Counter(c["category"] for c in lib.CASES)
print(len(lib.CASES), "cases;", dict(tools))
print("named:", sum(1 for c in lib.CASES if c["_named"]), "levels:", dict(collections.Counter(c["_level"] for c in lib.CASES)),
      "in sets:", sum(1 for c in lib.CASES if c["_set"]))
