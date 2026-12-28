"""Run the validator on the cases and on the two trial copies, and say what is off.

Usage: python3 runall.py [FIRST LAST]   (case numbers, to run only a batch)
"""

import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
VALIDATOR = os.path.join(REPO, "tools", "validate_cases.py")

first, last = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (1, 9999)


def results(path):
    """Run the validator on the chosen cases of a file. Returns {id: "ok" or the problems}."""
    rows = [line for line in open(path) if first <= int(json.loads(line)["id"][-4:]) <= last]
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", dir=HERE, delete=False) as handle:
        handle.writelines(rows)
    try:
        done = subprocess.run([sys.executable, VALIDATOR, handle.name, "--verbose"], capture_output=True, text=True)
    finally:
        os.remove(handle.name)
    found = {}
    for line in done.stdout.splitlines():
        if line.startswith("cget-"):
            ident, _, rest = line.partition(": ")
            found[ident] = rest
    if done.stderr.strip():
        print(done.stderr[-2000:])
    return found


main = results(os.path.join(REPO, "cases", "train", "curlget.jsonl"))
wrong = results(os.path.join(HERE, "wrong.jsonl"))
alt = results(os.path.join(HERE, "alt.jsonl"))
bad = 0
for ident in sorted(main):
    notes = []
    if main[ident] != "ok":
        notes.append("reference: " + main[ident])
    if wrong.get(ident) != "check fails after the reference (exit 1)":
        notes.append("wrong answer: " + str(wrong.get(ident)))
    if alt.get(ident) != "ok":
        notes.append("alternative: " + str(alt.get(ident)))
    if notes:
        bad += 1
        print(ident, "|", " | ".join(notes))
print("%d of %d fully ok" % (len(main) - bad, len(main)))
