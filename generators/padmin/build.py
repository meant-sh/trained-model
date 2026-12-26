"""Build the padmin case file plus the wrong-answer and alternative-answer copies, then validate all three.

Usage: python3 build.py [first last]   (case numbers to validate, default all)
"""

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

import lib  # noqa: E402

for part in ("part1", "part2", "part3", "part4"):
    if os.path.exists(os.path.join(HERE, part + ".py")):
        __import__(part)

first, last = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (1, len(lib.CASES))
KEYS = ("id", "category", "request", "setup", "reference", "check", "kind")


def write(path, cases, swap=None):
    """Write cases to path, optionally replacing the reference with another field."""
    with open(path, "w") as out:
        for case in cases:
            row = {key: case[key] for key in KEYS}
            if swap:
                row["reference"] = case[swap]
            out.write(json.dumps(row, ensure_ascii=False) + "\n")


for number, case in enumerate(lib.CASES, 1):
    case["id"] = "padmin-%04d" % number

write(os.path.join(JOB, "cases", "train", "padmin.jsonl"), lib.CASES)
chosen = lib.CASES[first - 1 : last]
main_path = os.path.join(HERE, "subset.jsonl")
wrong_path = os.path.join(HERE, "wrong.jsonl")
alt_path = os.path.join(HERE, "alt.jsonl")
write(main_path, chosen)
write(wrong_path, chosen, "wrong")
write(alt_path, chosen, "alt")
print(len(lib.CASES), "cases written")


def validate(path):
    done = subprocess.run(
        ["python3", os.path.join(JOB, "tools", "validate_cases.py"), path], capture_output=True, text=True
    )
    return done.stdout.strip().splitlines()


print("== reference")
print("\n".join(validate(main_path)))
print("== alternative (all must be ok)")
print("\n".join(validate(alt_path)))
print("== wrong (none may pass)")
lines = validate(wrong_path)
failed = {}
for line in lines[:-1]:
    ident, _, problem = line.partition(": ")
    failed[ident] = problem
for case in chosen:
    problem = failed.get(case["id"])
    if problem is None:
        print(case["id"], "WRONG ANSWER PASSED")
    elif not problem.startswith("check fails after the reference") or ";" in problem:
        print(case["id"], "unexpected:", problem)
print("wrong run:", lines[-1])
