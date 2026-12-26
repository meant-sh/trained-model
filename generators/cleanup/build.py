"""Write the case file plus two temporary copies: one with each alternative answer, one with each wrong answer."""

import importlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(JOB, "cases", "train", "cleanup.jsonl")
VALIDATOR = os.path.join(JOB, "tools", "validate_cases.py")
sys.path.insert(0, HERE)

import lib

for name in sys.argv[1:]:
    importlib.import_module(name)


def write(path, key):
    """Write the cases to path, using the command stored under key as the reference."""
    with open(path, "w") as handle:
        for number, case in enumerate(lib.CASES, 1):
            row = {
                "id": f"cleanup-{number:04d}",
                "category": case["category"],
                "request": case["request"],
                "setup": case["setup"],
                "reference": case[key],
                "check": case["check"],
                "kind": case["kind"],
            }
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def validate(path):
    """Run the validator and return its output."""
    return subprocess.run(["python3", VALIDATOR, path], capture_output=True, text=True).stdout


write(OUT, "reference")
print("REFERENCE:\n" + validate(OUT))
alt_path = os.path.join(HERE, "tmp_alt.jsonl")
write(alt_path, "alt")
print("ALTERNATIVE (all must be ok):\n" + validate(alt_path))
wrong_path = os.path.join(HERE, "tmp_wrong.jsonl")
write(wrong_path, "wrong")
report = validate(wrong_path)
failed = {line.split(":")[0]: line for line in report.splitlines() if line.startswith("cleanup-")}
print("WRONG (every case must fail its check, with setup still fine):")
for number in range(1, len(lib.CASES) + 1):
    ident = f"cleanup-{number:04d}"
    line = failed.get(ident, "")
    if "check fails after the reference" not in line or "setup" in line or "passes when no command" in line:
        print("  PROBLEM", ident, line or "wrong answer passed")
levels = {}
for case in lib.CASES:
    levels[case["level"]] = levels.get(case["level"], 0) + 1
print(len(lib.CASES), "cases", levels)
