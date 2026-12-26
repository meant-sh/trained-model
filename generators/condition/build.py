"""Write the case file, or with --variants a file of test variants.

Usage: python3 build.py            writes cases/train/condition.jsonl
       python3 build.py --variants writes generators/condition/variants.jsonl
"""
import json
import os
import sys

import lib
import part1, part2, part3, part4  # noqa: F401  (each adds cases to lib.CASES)

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.dirname(os.path.dirname(HERE))
PUBLIC = ("id", "category", "request", "setup", "reference", "check", "kind")

if "--variants" in sys.argv:
    with open(os.path.join(HERE, "variants.jsonl"), "w") as handle:
        for case in lib.CASES:
            for label, commands in (("w", case["_wrong"]), ("a", case["_alt"])):
                for index, command in enumerate(commands, 1):
                    variant = {key: case[key] for key in PUBLIC}
                    variant["id"] = f"{case['id']}-{label}{index}"
                    variant["reference"] = command
                    handle.write(json.dumps(variant) + "\n")
else:
    with open(os.path.join(JOB, "cases", "train", "condition.jsonl"), "w") as handle:
        for case in lib.CASES:
            handle.write(json.dumps({key: case[key] for key in PUBLIC}) + "\n")
    print(len(lib.CASES), "cases written")
