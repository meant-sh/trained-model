"""Write the case file plus the wrong-answer and alternative-answer copies, then validate all three."""
import importlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import common

for name in ("b1", "b2", "b3", "b4"):
    if os.path.exists(os.path.join(HERE, name + ".py")):
        importlib.import_module(name)

OUT = os.path.join(JOB, "cases", "train", "edit.jsonl")
only = sys.argv[1:]


def dump(path, swap=None):
    """Write the cases, optionally with the reference swapped for another answer."""
    with open(path, "w") as handle:
        for case in common.CASES:
            row = {k: v for k, v in case.items() if not k.startswith("_")}
            if swap:
                row["reference"] = case[swap]
            handle.write(json.dumps(row) + "\n")


def validate(path):
    """Run the validator and return its output lines."""
    done = subprocess.run(["python3", os.path.join(JOB, "tools", "validate_cases.py"), path, "--verbose"],
                          capture_output=True, text=True)
    return done.stdout.strip().split("\n")


dump(OUT)
dump(os.path.join(HERE, "wrong.jsonl"), "_wrong")
dump(os.path.join(HERE, "alt.jsonl"), "_alt")
print("MAIN")
for line in validate(OUT):
    if not line.endswith(": ok"):
        print("  " + line)
print("ALT (all must be ok)")
for line in validate(os.path.join(HERE, "alt.jsonl")):
    if not line.endswith(": ok"):
        print("  " + line)
print("WRONG (none may be ok)")
for line in validate(os.path.join(HERE, "wrong.jsonl")):
    if line.endswith(": ok") or "passes when no command" in line or "setup exited" in line:
        print("  " + line)
