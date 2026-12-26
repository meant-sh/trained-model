"""Write the media cases, plus copies with a wrong answer and an alternative answer as the reference.

Usage: python3 gen.py
"""
import json
import os

import common
import part_images  # noqa: F401
for name in ("part_docs", "part_audio", "part_plist", "part_encodings"):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")):
        __import__(name)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "cases", "train", "media.jsonl")


def write(path, swap):
    with open(path, "w") as handle:
        for number, case in enumerate(common.CASES, 1):
            row = {"id": "media-%04d" % number, "category": case["category"], "request": case["request"],
                   "setup": case["setup"], "reference": case[swap], "check": case["check"], "kind": case["kind"]}
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


write(OUT, "reference")
write(os.path.join(HERE, "wrong.jsonl"), "wrong")
write(os.path.join(HERE, "alt.jsonl"), "alt")
kinds = [case["kind"] for case in common.CASES]
print(len(kinds), "cases,", kinds.count("changes"), "changes,", kinds.count("reports"), "reports")
