"""Run the variants through the validator. Wrong answers must fail the check, alternatives must pass."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.dirname(os.path.dirname(HERE))
done = subprocess.run(
    [sys.executable, os.path.join(JOB, "tools", "validate_cases.py"), os.path.join(HERE, "variants.jsonl"), "--verbose"],
    capture_output=True, text=True,
)
bad = 0
for line in done.stdout.splitlines():
    if ": " not in line:
        continue
    name, verdict = line.split(": ", 1)
    kind = name.rsplit("-", 1)[-1][0]
    if kind == "a" and verdict != "ok":
        bad += 1
        print("ALT REJECTED  ", line)
    if kind == "w" and verdict != "check fails after the reference (exit 1)":
        bad += 1
        print("WRONG ACCEPTED", line)
print("variant problems:", bad)
