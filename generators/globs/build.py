"""Build the globs cases and test each one three ways.

Writes cases/train/globs.jsonl, plus two temporary copies in this folder:
wrong.jsonl (reference swapped for a plausible wrong answer, every check must
fail) and alt.jsonl (reference swapped for another right answer, every check
must pass).

Usage: python3 build.py b1 [b2 ...]
"""

import importlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.dirname(os.path.dirname(HERE))
VALIDATOR = os.path.join(JOB, "tools", "validate_cases.py")
OUT = os.path.join(JOB, "cases", "train", "globs.jsonl")

sys.path.insert(0, HERE)
import lib  # noqa: E402

for name in sys.argv[1:]:
    importlib.import_module(name)


def write(path, swap=None):
    """Write the cases to path, optionally replacing the reference with another field."""
    with open(path, "w") as handle:
        for number, case in enumerate(lib.CASES, 1):
            row = {key: value for key, value in case.items() if not key.startswith("_")}
            row["id"] = f"globs-{number:04d}"
            if swap:
                row["reference"] = case[swap]
            ordered = {key: row[key] for key in ("id", "category", "request", "setup", "reference", "check", "kind")}
            handle.write(json.dumps(ordered) + "\n")


def validate(path):
    """Run the validator and return its output lines."""
    done = subprocess.run([sys.executable, VALIDATOR, path], capture_output=True, text=True)
    return done.stdout.strip().splitlines()


write(OUT)
write(os.path.join(HERE, "wrong.jsonl"), "_wrong")
write(os.path.join(HERE, "alt.jsonl"), "_alt")

print("== reference ==")
print("\n".join(validate(OUT)))
print("== alternative right answers (all must be ok) ==")
print("\n".join(validate(os.path.join(HERE, "alt.jsonl"))))
print("== wrong answers that were NOT caught ==")
lines = validate(os.path.join(HERE, "wrong.jsonl"))
caught = {line.split(":")[0] for line in lines if "check fails after the reference" in line}
odd = [line for line in lines[:-1] if "check fails after the reference" not in line or ";" in line]
for number in range(1, len(lib.CASES) + 1):
    if f"globs-{number:04d}" not in caught:
        print(f"globs-{number:04d} wrong answer passed: {lib.CASES[number - 1]['_wrong']}")
print("\n".join(odd))
print(f"{len(lib.CASES)} cases")
