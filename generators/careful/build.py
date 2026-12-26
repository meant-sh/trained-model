"""Build the `careful` case file and test every case three ways.

Usage: python3 build.py [N_BATCHES]

Writes $JOB/cases/train/careful.jsonl, then wrong.jsonl and alt.jsonl beside
this script. Runs the validator on all three and prints what needs fixing:
the real file and alt.jsonl must be all ok, and every case in wrong.jsonl must
fail its check after the swapped-in command.
"""

import importlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

import lib  # noqa: E402

batches = int(sys.argv[1]) if len(sys.argv) > 1 else 4
for number in range(1, batches + 1):
    importlib.import_module(f"b{number}")


def write(path, answer_key):
    """Write the cases to path, using case[answer_key] as the reference."""
    with open(path, "w") as out:
        for index, case in enumerate(lib.CASES, 1):
            row = {
                "id": f"careful-{index:04d}",
                "category": case["category"],
                "request": case["request"],
                "setup": case["setup"],
                "reference": case[answer_key],
                "check": case["check"],
                "kind": case["kind"],
            }
            out.write(json.dumps(row, ensure_ascii=False) + "\n")


def validate(path):
    """Run the validator with --verbose and return {id: message}."""
    done = subprocess.run(
        ["python3", os.path.join(JOB, "tools", "validate_cases.py"), path, "--verbose"],
        capture_output=True,
        text=True,
    )
    results = {}
    for line in done.stdout.splitlines():
        if line.startswith("careful-"):
            case_id, message = line.split(": ", 1)
            results[case_id] = message
    return results


main_path = os.path.join(JOB, "cases", "train", "careful.jsonl")
wrong_path = os.path.join(HERE, "wrong.jsonl")
alt_path = os.path.join(HERE, "alt.jsonl")
write(main_path, "reference")
write(wrong_path, "wrong")
write(alt_path, "alt")

print(f"{len(lib.CASES)} cases")
bad = 0
main_results = validate(main_path)
alt_results = validate(alt_path)
wrong_results = validate(wrong_path)
for case_id in sorted(main_results):
    notes = []
    if main_results[case_id] != "ok":
        notes.append("REF " + main_results[case_id])
    if alt_results.get(case_id) != "ok":
        notes.append("ALT " + str(alt_results.get(case_id)))
    if "check fails after the reference" not in wrong_results.get(case_id, ""):
        notes.append("WRONG passes the check")
    if notes:
        bad += 1
        print(case_id, "|", " | ".join(notes))
print(f"{len(main_results) - bad} fully ok of {len(main_results)}")
