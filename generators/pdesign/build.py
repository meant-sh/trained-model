"""Write the case file plus the wrong-answer and alternative-answer copies, then validate all three."""
import json, os, subprocess, sys
import lib
for name in ("b1", "b2", "b3", "b4"):
    if os.path.exists(os.path.join(os.path.dirname(__file__), name + ".py")):
        __import__(name)

JOB = "/path/to/job"
HERE = os.path.dirname(os.path.abspath(__file__))
KEYS = ("id", "category", "request", "setup", "reference", "check", "kind")
only = sys.argv[1:]


def write(path, swap=None):
    with open(path, "w") as handle:
        for number, case in enumerate(lib.CASES, 1):
            row = dict(case, id="pdesign-%04d" % number)
            if only and row["id"][-4:] not in only:
                if swap:
                    continue
            if swap:
                row["reference"] = row[swap]
            handle.write(json.dumps({key: row[key] for key in KEYS}, ensure_ascii=False) + "\n")


def validate(path):
    done = subprocess.run(["python3", JOB + "/tools/validate_cases.py", path, "--verbose"], capture_output=True, text=True)
    return done.stdout.strip().splitlines()


main = JOB + "/cases/train/pdesign.jsonl"
write(main)
write(HERE + "/wrong.jsonl", "wrong")
write(HERE + "/alt.jsonl", "alt")
print("cases:", len(lib.CASES), {l: sum(c["level"] == l for c in lib.CASES) for l in "emh"})
if "--skip-main" not in only:
    lines = validate(main)
    print("MAIN", lines[-1])
    for line in lines[:-1]:
        if not line.endswith(": ok"):
            print("  ", line)
lines = validate(HERE + "/alt.jsonl")
print("ALT", lines[-1])
for line in lines[:-1]:
    if not line.endswith(": ok"):
        print("  ", line)
lines = validate(HERE + "/wrong.jsonl")
bad = [l for l in lines[:-1] if not l.endswith(": check fails after the reference (exit 1)")]
print("WRONG not failing cleanly:", len(bad))
for line in bad:
    print("  ", line)
