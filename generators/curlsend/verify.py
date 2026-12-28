"""Run the validator on the case file and on the two side files.

The case file and alt.jsonl must be all ok. Every line of wrong.jsonl must
fail in exactly one way: the check fails after the (wrong) reference.

Usage: python3 verify.py [FIRST_ID_NUMBER]   (skip cases numbered below it)
"""

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
VALIDATOR = os.path.join(REPO, "tools", "validate_cases.py")
first = int(sys.argv[1]) if len(sys.argv) > 1 else 1


def results(path):
    """Validate the cases of a file numbered from `first` on. Returns {id: verdict text}."""
    part = os.path.join(HERE, "part.jsonl")
    with open(path) as source, open(part, "w") as target:
        for line in source:
            if int(json.loads(line)["id"].split("-")[1]) >= first:
                target.write(line)
    done = subprocess.run([sys.executable, VALIDATOR, part, "--verbose"], capture_output=True, text=True)
    os.remove(part)
    verdicts = {}
    for line in done.stdout.splitlines():
        if line.startswith("csend-"):
            name, _, verdict = line.partition(": ")
            verdicts[name] = verdict
    return verdicts


bad = 0
for name, expected in (("main", "ok"), ("alt", "ok"), ("wrong", "check fails after the reference")):
    path = os.path.join(REPO, "cases", "train", "curlsend.jsonl") if name == "main" else os.path.join(HERE, name + ".jsonl")
    verdicts = results(path)
    for case_id, verdict in sorted(verdicts.items()):
        # A timeout shows as exit 124 from the check line; a wrong answer must fail on its own, quickly.
        if not (verdict == expected or (name == "wrong" and verdict.startswith(expected) and ";" not in verdict)):
            bad += 1
            print(name, case_id, "->", verdict)
    print(name, len(verdicts), "checked")
print("problems:", bad)
