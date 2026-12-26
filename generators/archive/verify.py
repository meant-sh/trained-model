"""Run the validator on the real cases and on the wrong and alternative variants.

The real file and alt.jsonl must be all ok. Every case in wrong.jsonl must fail
only because the check rejects the wrong command.
"""

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.dirname(os.path.dirname(HERE))
VALIDATOR = os.path.join(JOB, "tools", "validate_cases.py")
REJECTED = "check fails after the reference"


def validate(path):
    """Return the validator's output lines for one file."""
    done = subprocess.run([sys.executable, VALIDATOR, path, "--verbose"], capture_output=True, text=True)
    return done.stdout.strip().splitlines()


def main():
    for name, path in (("real", os.path.join(JOB, "cases", "train", "archive.jsonl")), ("alt", os.path.join(HERE, "alt.jsonl"))):
        lines = validate(path)
        for line in lines[:-1]:
            if not line.endswith(": ok"):
                print(name, line)
        print(name, lines[-1])
    lines = validate(os.path.join(HERE, "wrong.jsonl"))
    caught = 0
    for line in lines[:-1]:
        case_id, _, verdict = line.partition(": ")
        if verdict.startswith(REJECTED) and ";" not in verdict:
            caught += 1
        else:
            print("wrong", case_id, "->", verdict)
    print("wrong answers caught:", caught, "of", len(lines) - 1)


main()
