"""Write the system cases, plus wrong-answer and alternative-answer copies.

Usage: python3 gen.py [part ...]   (default: every part)
"""
import importlib
import json
import os
import sys

import common

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.dirname(os.path.dirname(HERE))
parts = sys.argv[1:] or ["part1", "part2", "part3", "part4", "part5"]
for part in ["part1", "part2", "part3", "part4", "part5"]:
    if os.path.exists(os.path.join(HERE, part + ".py")):
        before = len(common.CASES)
        importlib.import_module(part)
        if part not in parts:
            for case in common.CASES[before:]:
                case["skip"] = True

only_ids = {int(x) for x in os.environ.get("ONLY", "").split(",") if x}
main, wrong, alt = [], [], []
for number, case in enumerate(common.CASES, 1):
    base = {
        "id": f"system-{number:04d}", "category": case["category"], "request": case["request"],
        "setup": case["setup"], "reference": case["reference"], "check": case["check"], "kind": case["kind"],
    }
    main.append(base)
    if only_ids and number not in only_ids:
        case["skip"] = True
    if case.get("skip"):
        continue
    wrong.append(dict(base, reference=case["wrong"]))
    alt.append(dict(base, reference=case["alt"]))


def dump(path, rows):
    with open(path, "w") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


dump(os.path.join(JOB, "cases", "train", "system.jsonl"), main)
dump(os.path.join(HERE, "wrong.jsonl"), wrong)
dump(os.path.join(HERE, "alt.jsonl"), alt)
dump(os.path.join(HERE, "only.jsonl"), [m for m, c in zip(main, common.CASES) if not c.get("skip")])
print(len(main), "cases;", len(wrong), "selected")
