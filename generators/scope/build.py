"""Write the case file and the wrong/alternative variant files, then validate all three.

Usage: python3 build.py [N]   (N = how many batches to include, default all)
"""

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

import lib  # noqa: E402

batches = ["b1", "b2", "b3", "b4"]
if len(sys.argv) > 1:
    batches = batches[: int(sys.argv[1])]
for name in batches:
    if os.path.exists(os.path.join(HERE, name + ".py")):
        __import__(name)

KEYS = ("id", "category", "request", "setup", "reference", "check", "kind")
main, wrong, alt = [], [], []
for number, c in enumerate(lib.CASES, 1):
    c["id"] = f"scope-{number:04d}"
    main.append({k: c[k] for k in KEYS})
    for i, cmd in enumerate(c["wrong"]):
        wrong.append({**{k: c[k] for k in KEYS}, "id": f"{c['id']}-w{i}", "reference": cmd})
    for i, cmd in enumerate(c["alt"]):
        alt.append({**{k: c[k] for k in KEYS}, "id": f"{c['id']}-a{i}", "reference": cmd})


def dump(path, rows):
    with open(path, "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


out = os.path.join(JOB, "cases", "train", "scope.jsonl")
dump(out, main)
dump(os.path.join(HERE, "wrong.jsonl"), wrong)
dump(os.path.join(HERE, "alt.jsonl"), alt)


def validate(path):
    done = subprocess.run(
        ["python3", os.path.join(JOB, "tools", "validate_cases.py"), path, "--verbose"],
        capture_output=True,
        text=True,
    )
    return done.stdout.strip().splitlines()


only = os.environ.get("ONLY", "main,wrong,alt").split(",")
if "main" in only:
    print("== main")
    for line in validate(out):
        if not line.endswith(": ok"):
            print(line)
if "alt" in only:
    print("== alt (all must be ok)")
    for line in validate(os.path.join(HERE, "alt.jsonl")):
        if not line.endswith(": ok"):
            print(line)
if "wrong" in only:
    print("== wrong (none may pass)")
    for line in validate(os.path.join(HERE, "wrong.jsonl")):
        if line.endswith(": ok") or "setup exited" in line or "passes when no command" in line:
            print("WRONG ANSWER PASSED OR BROKEN:", line)
    print(f"{len(wrong)} wrong variants tried")

levels = {}
for c in lib.CASES:
    levels[c["level"]] = levels.get(c["level"], 0) + 1
print(len(main), "cases", levels)
