"""Write the case file and the wrong/alt variant files, then report on all three."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import lib  # noqa: E402

for name in ("b1", "b2", "b3", "b4"):
    if os.path.exists(os.path.join(HERE, name + ".py")):
        __import__(name)

out = os.path.join(JOB, "cases", "train", "pvague.jsonl")
paths = {"reference": out, "wrong": os.path.join(HERE, "wrong.jsonl"), "alt": os.path.join(HERE, "alt.jsonl")}
for which, path in paths.items():
    with open(path, "w") as handle:
        for number, c in enumerate(lib.CASES, 1):
            row = {"id": "pvague-%04d" % number, "category": c["category"], "request": c["request"],
                   "setup": c["setup"], "reference": c[which], "check": c["check"], "kind": c["kind"]}
            handle.write(json.dumps(row) + "\n")

only = sys.argv[1:]  # optional: first and last case number to run
def validate(path):
    """Run the validator and return the set of ids it complains about, with the text."""
    args = ["python3", os.path.join(JOB, "tools", "validate_cases.py"), path]
    text = subprocess.run(args, capture_output=True, text=True).stdout
    return {line.split(":")[0]: line for line in text.splitlines() if line.startswith("pvague-")}

if only:
    lo, hi = int(only[0]), int(only[1])
    for which, path in list(paths.items()):
        part = os.path.join(HERE, "part-" + which + ".jsonl")
        rows = open(path).read().splitlines()[lo - 1:hi]
        open(part, "w").write("\n".join(rows) + "\n")
        paths[which] = part
ids = [json.loads(l)["id"] for l in open(paths["reference"])]
bad = validate(paths["reference"])
for line in bad.values():
    print("REF  ", line)
bad_alt = validate(paths["alt"])
for line in bad_alt.values():
    print("ALT  ", line)
bad_wrong = validate(paths["wrong"])
for i in ids:
    line = bad_wrong.get(i)
    if line is None:
        print("WRONG passes:", i)
    elif "setup exited" in line or "passes when no command" in line:
        print("WRONG", line)
print(len(ids) - len(bad), "of", len(ids), "reference ok")
