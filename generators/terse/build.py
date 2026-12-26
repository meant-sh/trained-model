"""Write the case file plus the wrong-answer and alternative-answer copies, then validate all three."""
import importlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

cases = []
for name in ("batch1", "batch2", "batch3", "batch4"):
    if os.path.exists(os.path.join(HERE, name + ".py")):
        cases += importlib.import_module(name).CASES

only_from = int(sys.argv[1]) if len(sys.argv) > 1 else 1


def write(path, key):
    with open(path, "w") as handle:
        for number, item in enumerate(cases, 1):
            if number < only_from and key != "reference":
                continue
            row = {"id": "terse-%04d" % number, "category": item["category"], "request": item["request"],
                   "setup": item["setup"], "reference": item[key], "check": item["check"], "kind": item["kind"]}
            handle.write(json.dumps(row) + "\n")


def validate(path):
    done = subprocess.run(["python3", os.path.join(JOB, "tools", "validate_cases.py"), path, "--verbose"],
                          capture_output=True, text=True)
    return done.stdout


main = os.path.join(JOB, "cases", "train", "terse.jsonl")
write(main, "reference")
write(os.path.join(HERE, "wrong.jsonl"), "wrong")
write(os.path.join(HERE, "alt.jsonl"), "alt")
print("MAIN"); print("\n".join(l for l in validate(main).splitlines() if not l.endswith(": ok")))
print("ALT (all must be ok)"); print("\n".join(l for l in validate(os.path.join(HERE, "alt.jsonl")).splitlines() if not l.endswith(": ok")))
print("WRONG (lines here are wrong answers that the check let through, or broke for another reason)")
for line in validate(os.path.join(HERE, "wrong.jsonl")).splitlines():
    if line.endswith(": ok") or ("check fails after the reference" not in line and "ok of" not in line) or "setup exited" in line or "passes when no command" in line:
        print(line)
