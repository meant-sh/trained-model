"""Build the archive training cases and their wrong/alternative variants.

Each batch module (b1..b4) holds a CASES list of dicts with the keys
cat, kind, req, setup, ref, check, wrong and alt. This script numbers them,
adds the shared setup and check preludes, and writes three files:

- cases/train/archive.jsonl: the real cases.
- generators/archive/wrong.jsonl: reference swapped for a plausible wrong answer.
- generators/archive/alt.jsonl: reference swapped for another right answer.

Run verify.py afterwards to push all three through the validator.
"""

import importlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.dirname(os.path.dirname(HERE))

SETUP_HEAD = "set -e\n"

# Snapshot of the starting state, so a check can tell what changed.
SETUP_TAIL = '\nmkdir -p "$HOME/.expected"\ncp -Rp "$HOME/work" "$HOME/.expected/orig"\n'

CHECK_HEAD = r'''set -e
O="$HOME/.expected/orig"; OUT="$MEANT_STDOUT"
# Locked files would stop the throwaway folder from being removed.
trap 'chflags -R nouchg "$HOME" 2>/dev/null' EXIT
# same FILE...: each file still has its starting contents.
same() { local f; for f in "$@"; do cmp -s "$f" "$O/$f" || exit 1; done; }
# keep [-x NAME]...: nothing in the folder changed except the excluded names.
keep() { diff -rq "$@" "$O" . >/dev/null 2>&1 || exit 1; }
# has/hasnt TEXT...: the command's output does or does not contain the text.
has() { local p; for p in "$@"; do grep -qF -- "$p" "$OUT" || exit 1; done; }
hasnt() { local p; for p in "$@"; do if grep -qF -- "$p" "$OUT"; then exit 1; fi; done; }
# no CMD...: the command must fail.
no() { if "$@" >/dev/null 2>&1; then exit 1; fi; }
# mode FILE OCTAL: the file has exactly these permission bits.
mode() { [[ "$(stat -f %Lp "$1")" == "$2" ]] || exit 1; }
# zl/tl ARCHIVE: member names of a zip or tarball, without a leading ./
zl() { unzip -Z1 "$1" 2>/dev/null | sed 's|^\./||'; }
tl() { tar -tf "$1" 2>/dev/null | sed 's|^\./||'; }
# ent NAME: the listing in $L has exactly this member. noent REGEX: no member matches.
ent() { local n; for n in "$@"; do print -r -- "$L" | grep -qxF -- "$n" || exit 1; done; }
noent() { local n; for n in "$@"; do if print -r -- "$L" | grep -qE -- "$n"; then exit 1; fi; done; }
# nfiles: how many members of $L are files, not folders.
nfiles() { print -r -- "$L" | grep -v '/$' | grep -c . ; }
'''


def load():
    """Return every case from the batch modules, in order."""
    cases = []
    for name in ("b1", "b2", "b3", "b4"):
        cases += importlib.import_module(name).CASES
    return cases


def record(number, case, command):
    """Return the JSON object for one case with the given command as its reference."""
    return {
        "id": f"archive-{number:04d}",
        "category": case["cat"],
        "request": case["req"],
        "setup": SETUP_HEAD + case["setup"].strip("\n") + SETUP_TAIL,
        "reference": command,
        "check": CHECK_HEAD + case["check"].strip("\n") + "\n",
        "kind": case["kind"],
    }


def write(path, cases, key):
    """Write one jsonl file, using the case's `key` field as the reference."""
    with open(path, "w") as out:
        for number, case in enumerate(cases, 1):
            out.write(json.dumps(record(number, case, case[key])) + "\n")


def main():
    cases = load()
    write(os.path.join(JOB, "cases", "train", "archive.jsonl"), cases, "ref")
    write(os.path.join(HERE, "wrong.jsonl"), cases, "wrong")
    write(os.path.join(HERE, "alt.jsonl"), cases, "alt")
    kinds = [case["kind"] for case in cases]
    print(len(cases), "cases,", kinds.count("changes"), "changes,", kinds.count("reports"), "reports")


main()
