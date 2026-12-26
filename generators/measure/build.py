"""Build the measure cases, then validate the reference, a wrong answer and an alternative for each.

Usage: python3 build.py [first last]   (case numbers to validate, default all)
"""

import importlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(JOB, "cases", "train", "measure.jsonl")
VALIDATOR = os.path.join(JOB, "tools", "validate_cases.py")
DEBUG = os.path.join(HERE, "debug")

sys.path.insert(0, HERE)
import lib

for name in ("batch1", "batch2", "batch3", "batch4"):
    if os.path.exists(os.path.join(HERE, name + ".py")):
        importlib.import_module(name)

# Dropped to bring the set to 100: each overlaps a neighbouring case.
SKIP = (
    "list the folders in here from smallest to largest",
    "smallest png in assets",
    "How many megabytes of .mov files",
    "how many files in here are larger than 100 KB",
    "What is the oldest file in archive",
    "list the photos in import that are older",
    "any zero-byte .log files",
    "what is the longest full path",
)
# Harder than their first label: the plain command is not enough for these.
HARD = (
    "list the broken symlinks",
    "how many symlinks under links",
    "which files here I am not allowed to read",
    "total lines in the python files that git tracks",
    "How many files are in each folder here",
)
kept = [c for c in lib.cases if not c["skip"] and not c["req"].startswith(SKIP)]
assert len(lib.cases) - len(kept) == len(SKIP)
for case in kept:
    if case["req"].startswith(HARD):
        case["lvl"] = "hard"
assert len({c["req"] for c in kept}) == len(kept)


def record(case, number, command, debug_tag=None):
    """Return the JSON object for one case with the given command as its reference."""
    ident = f"measure-{number:04d}"
    check = lib.CHECK_PRE + case["check"]
    if debug_tag:
        target = f"{DEBUG}/{ident}-{debug_tag}"
        check = (f'[[ -s "$MEANT_STDOUT" || -s "$MEANT_STDERR" ]] && '
                 f'{{ cp "$MEANT_STDOUT" "{target}.out"; cp "$MEANT_STDERR" "{target}.err"; }}\n') + check
    return dict(id=ident, category=case["cat"], request=case["req"], setup=lib.SETUP_PRE + case["setup"],
                reference=command, check=check, kind="reports")


def write(path, key, debug_tag, first, last):
    with open(path, "w") as handle:
        for number, case in enumerate(kept, 1):
            if first <= number <= last:
                handle.write(json.dumps(record(case, number, case[key], debug_tag)) + "\n")


def validate(path):
    done = subprocess.run([sys.executable, VALIDATOR, path, "--verbose"], capture_output=True, text=True)
    return [line for line in done.stdout.splitlines() if line.startswith("measure-")]


first = int(sys.argv[1]) if len(sys.argv) > 2 else 1
last = int(sys.argv[2]) if len(sys.argv) > 2 else len(kept)

for stale in os.listdir(DEBUG):
    os.remove(os.path.join(DEBUG, stale))

write(OUT, "ref", None, 1, len(kept))
for key in ("ref", "wrong", "alt"):
    path = os.path.join(HERE, key + ".jsonl")
    write(path, key, key, first, last)
    lines = validate(path)
    bad = []
    for line in lines:
        ident, _, verdict = line.partition(": ")
        if key == "wrong":
            good = verdict.startswith("check fails after the reference") and ";" not in verdict
        else:
            good = verdict == "ok"
        if not good:
            bad.append(line)
    print(f"{key}: {len(lines) - len(bad)} as expected of {len(lines)}")
    for line in bad:
        print("   ", line)

levels = {}
for case in kept:
    levels[case["lvl"]] = levels.get(case["lvl"], 0) + 1
print(len(kept), "cases", levels)
