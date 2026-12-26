"""Build the case file and the wrong/alt variant files, then validate all three."""
import json, subprocess, sys, importlib
import common

JOB = "/path/to/job"
OUT = f"{JOB}/cases/train/pwebdev.jsonl"
HERE = f"{JOB}/generators/pwebdev"
for name in sys.argv[1:]:
    importlib.import_module(name)

main, wrong, alt = [], [], []
for i, c in enumerate(common.CASES, 1):
    base = {"id": f"pwebdev-{i:04d}", **{k: c[k] for k in ("category", "request", "setup", "reference", "check", "kind")}}
    main.append(base)
    wrong.append({**base, "reference": c["wrong"]})
    alt.append({**base, "reference": c["alt"]})

def dump(path, rows):
    with open(path, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")

dump(OUT, main); dump(f"{HERE}/wrong.jsonl", wrong); dump(f"{HERE}/alt.jsonl", alt)

def val(path):
    return subprocess.run(["python3", f"{JOB}/tools/validate_cases.py", path], capture_output=True, text=True).stdout

print("MAIN\n" + val(OUT))
print("ALT\n" + val(f"{HERE}/alt.jsonl"))
w = val(f"{HERE}/wrong.jsonl")
bad = {l.split(":")[0]: l for l in w.splitlines() if l.startswith("pwebdev-")}
for r in wrong:
    l = bad.get(r["id"])
    if l is None:
        print("WRONG PASSES:", r["id"], r["reference"])
    elif "check fails after the reference" not in l or "setup" in l or "no command" in l:
        print("WRONG odd:", l)
print("wrong done")
