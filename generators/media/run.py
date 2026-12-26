"""Validate the cases, the alternative answers (must pass) and the wrong answers (must fail the check).

Usage: python3 run.py [main|alt|wrong ...]
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.join(HERE, "..", "..")
VALIDATOR = os.path.join(JOB, "tools", "validate_cases.py")
FILES = {"main": os.path.join(JOB, "cases", "train", "media.jsonl"),
         "alt": os.path.join(HERE, "alt.jsonl"), "wrong": os.path.join(HERE, "wrong.jsonl")}

for name in sys.argv[1:] or ["main", "alt", "wrong"]:
    out = subprocess.run(["python3", VALIDATOR, FILES[name], "--verbose"], capture_output=True, text=True).stdout
    lines = out.strip().split("\n")
    if name == "wrong":
        # A wrong answer is caught when the only problem is that the check fails after it.
        bad = [l for l in lines[:-1] if not re.search(r": check fails after the reference \(exit \d+\)$", l)]
        print("wrong: %d not caught" % len(bad))
    else:
        bad = [l for l in lines[:-1] if not l.endswith(": ok")]
        print("%s: %s" % (name, lines[-1]))
    for line in bad:
        print("  " + line)
