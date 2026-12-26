"""Write the case file and the wrong and alternative copies, then validate all three."""
import importlib
import sys
from lib import GEN, JOB, report, write

cases = []
for name in sys.argv[1:] or ["b1", "b2", "b3", "b4"]:
    cases += importlib.import_module(name).CASES
from voice import REWORDED
for number, (old_start, new) in REWORDED.items():
    assert cases[number - 1]["request"].startswith(old_start), number
    cases[number - 1]["request"] = new
out = JOB + "/cases/train/rename.jsonl"
write(cases, "rename", out, GEN + "/wrong.jsonl", GEN + "/alt.jsonl")
report(out, GEN + "/wrong.jsonl", GEN + "/alt.jsonl", len(cases))
levels = {}
cats = {}
for c in cases:
    levels[c["level"]] = levels.get(c["level"], 0) + 1
    cats[c["category"]] = cats.get(c["category"], 0) + 1
print(len(cases), levels, cats)
