"""Build cases/train/data.jsonl and run the validator on it and on the wrong and alternative variants.

Usage: python3 gen.py [debug ID wrong|alt|reference]
"""

import importlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(JOB, "cases", "train", "data.jsonl")
VALIDATOR = os.path.join(JOB, "tools", "validate_cases.py")
sys.path.insert(0, HERE)

import common

for name in ("b1", "b2", "b3", "b4"):
    if os.path.exists(os.path.join(HERE, name + ".py")):
        importlib.import_module(name)

KEYS = ("id", "category", "request", "setup", "reference", "check", "kind")


def write(path, variant):
    with open(path, "w") as handle:
        for number, case in enumerate(common.CASES, 1):
            row = dict(case, id=f"data-{number:04d}")
            if variant != "reference":
                row["reference"] = case[variant]
            handle.write(json.dumps({k: row[k] for k in KEYS}) + "\n")


def validate(path, extra=()):
    done = subprocess.run(["python3", VALIDATOR, path, "--verbose", *extra], capture_output=True, text=True)
    return done.stdout


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "debug":
        cid, variant = sys.argv[2], sys.argv[3]
        case = dict(common.CASES[int(cid.split("-")[1]) - 1], id=cid)
        dump = os.path.join(HERE, "debug", cid + "-" + variant)
        import shutil
        shutil.rmtree(dump, ignore_errors=True)
        os.makedirs(dump)
        prelude = (
            f"D={common.sq(dump)}\nif [ ! -e \"$D/stdout\" ]; then "
            f"cp \"$MEANT_STDOUT\" \"$D/stdout\"; cp \"$MEANT_STDERR\" \"$D/stderr\"; echo \"$MEANT_STATUS\" > \"$D/status\"; "
            f"cp -R \"$HOME/work\" \"$D/work\"; exec 2> \"$D/trace\"; set -x; fi\n"
        )
        case["reference"] = case[variant]
        case["check"] = prelude + case["check"]
        path = os.path.join(HERE, "tmp_debug.jsonl")
        with open(path, "w") as handle:
            handle.write(json.dumps({k: case[k] for k in KEYS}) + "\n")
        # The no-command trial runs second and would overwrite the dump, so keep the first one.
        print(validate(path))
        print("dump in", dump)
        return
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    write(OUT, "reference")
    print("REFERENCE\n" + "\n".join(l for l in validate(OUT).splitlines() if not l.endswith(": ok")))
    alt = os.path.join(HERE, "tmp_alt.jsonl")
    write(alt, "alt")
    print("ALTERNATIVE (all must be ok)\n" + "\n".join(l for l in validate(alt).splitlines() if not l.endswith(": ok")))
    wrong = os.path.join(HERE, "tmp_wrong.jsonl")
    write(wrong, "wrong")
    lines = validate(wrong).splitlines()
    print("WRONG (none may be ok)")
    for line in lines[:-1]:
        if "check fails after the reference" not in line or "setup exited" in line or "passes when no command" in line:
            print(line)
    kinds = {}
    for case in common.CASES:
        kinds[case["kind"]] = kinds.get(case["kind"], 0) + 1
    print(len(common.CASES), "cases", kinds)


main()
