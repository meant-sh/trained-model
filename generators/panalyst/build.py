"""Build cases/train/panalyst.jsonl and test wrong and alternative answers.

Usage: python3 build.py [N]   (N = how many batches to include, default all)
"""
import json, os, subprocess, sys, importlib

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import lib

only = sys.argv[1] if len(sys.argv) > 1 else None
for name in ("b1", "b2", "b3", "b4"):
    if os.path.exists(os.path.join(HERE, name + ".py")):
        importlib.import_module(name)

rows = []
for i, c in enumerate(lib.CASES, 1):
    c = dict(c)
    c["id"] = f"panalyst-{i:04d}"
    rows.append(c)
KEYS = ("id", "category", "request", "setup", "reference", "check", "kind")


def write(path, rows, swap=None):
    with open(path, "w") as out:
        for c in rows:
            d = {k: c[k] for k in KEYS}
            if swap:
                d["reference"] = c[swap]
            out.write(json.dumps(d, ensure_ascii=False) + "\n")


def validate(path):
    r = subprocess.run(["python3", os.path.join(JOB, "tools/validate_cases.py"), path, "--verbose"],
                       capture_output=True, text=True)
    return r.stdout.strip().splitlines()


main = os.path.join(JOB, "cases/train/panalyst.jsonl")
write(main, rows)
sel = rows
if only:
    lo, hi = only.split("-")
    sel = rows[int(lo) - 1:int(hi)]
tmp = os.path.join(HERE, "tmp_sel.jsonl")
write(tmp, sel)
print("== reference")
for l in validate(tmp):
    if not l.endswith(": ok"):
        print(l)
write(tmp, sel, "alt")
print("== alt (must be ok)")
for l in validate(tmp):
    if not l.endswith(": ok"):
        print(l)
write(tmp, sel, "wrong")
print("== wrong (must fail after reference only)")
for l in validate(tmp):
    if l.endswith(": ok") or "setup exited" in l or "passes when no command" in l:
        print(l)
os.remove(tmp)
print("total cases", len(rows))
