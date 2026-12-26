"""Build contrast.jsonl plus the wrong-answer and alternative-answer copies, then validate all three."""
import json, os, subprocess, sys, importlib
HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import lib
for name in ("b1", "b2", "b3", "b4"):
    if os.path.exists(os.path.join(HERE, name + ".py")):
        importlib.import_module(name)
OUT = os.path.join(JOB, "cases", "train", "contrast.jsonl")
KEYS = ("id", "category", "request", "setup", "reference", "check", "kind")
files = {"main": OUT, "alt": os.path.join(HERE, "alt.jsonl"), "wrong": os.path.join(HERE, "wrong.jsonl")}
handles = {k: open(v, "w") for k, v in files.items()}
for i, case in enumerate(lib.CASES, 1):
    case["id"] = "contrast-%04d" % i
    for which in handles:
        row = {k: case[k] for k in KEYS}
        if which != "main":
            row["reference"] = case[which]
        handles[which].write(json.dumps(row) + "\n")
for h in handles.values():
    h.close()
print(len(lib.CASES), "cases")
V = os.path.join(JOB, "tools", "validate_cases.py")
extra = sys.argv[1:]
for which in ("main", "alt"):
    r = subprocess.run(["python3", V, files[which]] + extra, capture_output=True, text=True)
    print("==", which); print(r.stdout.strip())
r = subprocess.run(["python3", V, files["wrong"], "--verbose"] + extra, capture_output=True, text=True)
print("== wrong (each must fail after the reference)")
bad = 0
for line in r.stdout.splitlines():
    if line.startswith("contrast-") and "check fails after the reference" not in line or "setup exited" in line or "passes when no" in line:
        bad += 1; print("  NOT CAUGHT:", line)
print("  uncaught:", bad)
