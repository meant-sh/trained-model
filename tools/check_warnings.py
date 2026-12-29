"""Say which answers meant.sh would hold back with a warning before they run.

meant.sh checks every suggestion with lib/destructive.zsh before it shows it.
The check reads the command's text and looks at which files are in the
folder. It never runs the command. This tool runs each case's setup in a
throwaway HOME on this Mac, the same way collect.py --in-folder does, and then
runs that check on each answer from inside the case's folder.

Each output line holds one answer under one version of the check:
  id       the case
  side     the name given with --answers
  lib      the name given with --lib
  level    readonly, unsure or destructive
  reason   the check's few words, such as "overwrites notes.md"
  confirm  why the command waits for y although it is not destructive, or ""
  warned   true when level is destructive or confirm is not empty

Usage:
  python3 check_warnings.py --cases CASES.jsonl --out OUT.jsonl \
      --answers v6=RUNS/trained-v6/answers.jsonl [--answers NAME=PATH ...] \
      --lib new=MEANT_CHECKOUT/lib [--lib NAME=DIR ...]
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_cases  # noqa: E402, the path above has to be set first

CHECK_PROGRAM = (
    "zmodload zsh/parameter; source \"$1/destructive.zsh\"; "
    "while IFS= read -r -d '' line; do _meant_check_command \"$line\"; "
    # ${name:-} gives nothing for a variable an older version of the check does not set.
    "print -rn -- \"$_meant_level\t$_meant_reason\t${_meant_confirm_reason:-}\"; print -n '\\0'; done"
)
"""zsh that reads commands separated by NUL bytes and prints the check's result for each."""


def named(values):
    """Turn ["a=path", ...] into a list of (name, path) pairs."""
    pairs = []
    for value in values:
        name, _, path = value.partition("=")
        if not name or not path:
            raise SystemExit(f"expected NAME=PATH, got {value}")
        pairs.append((name, os.path.abspath(os.path.expanduser(path))))
    return pairs


def read_jsonl(path):
    """Read a jsonl file into a list of dicts."""
    with open(path, encoding="utf-8") as handle:
        return [json.loads(row) for row in handle if row.strip()]


def check_commands(lib, commands, home):
    """Run one version of the check on every command, from the case's work folder."""
    done = subprocess.run(
        ["/bin/zsh", "-fc", CHECK_PROGRAM, "check", lib],
        input="".join(command + "\0" for command in commands),
        cwd=os.path.join(home, "work"),
        env={"HOME": home, "PATH": validate_cases.PATH, "LANG": "en_US.UTF-8"},
        capture_output=True, text=True, timeout=60,
    )
    answers = done.stdout.split("\0")[:-1]
    if len(answers) != len(commands):
        raise SystemExit(f"the check gave {len(answers)} answers for {len(commands)} commands: {done.stderr[:300]}")
    return [answer.split("\t") for answer in answers]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--cases", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--answers", action="append", required=True, metavar="NAME=PATH")
    parser.add_argument("--lib", action="append", required=True, metavar="NAME=DIR")
    arguments = parser.parse_args()

    sides = [(name, {row["id"]: row for row in read_jsonl(path)}) for name, path in named(arguments.answers)]
    libs = named(arguments.lib)
    with open(arguments.out, "w", encoding="utf-8") as out:
        for case in read_jsonl(arguments.cases):
            # Only answers that hold a command. A side that failed to answer has nothing to check.
            asked = [(name, answers[case["id"]]["command"]) for name, answers in sides
                     if answers.get(case["id"], {}).get("command")]
            if not asked:
                continue
            root = tempfile.mkdtemp(prefix="meant-case-")
            try:
                home = os.path.join(root, "home")
                os.makedirs(os.path.join(home, "work"))
                os.makedirs(os.path.join(home, ".tmp"))
                validate_cases.run(case["setup"], home)
                for lib_name, lib in libs:
                    results = check_commands(lib, [command for _, command in asked], home)
                    for (side, _), (level, reason, confirm) in zip(asked, results):
                        out.write(json.dumps({
                            "id": case["id"], "side": side, "lib": lib_name, "level": level, "reason": reason,
                            "confirm": confirm, "warned": level == "destructive" or confirm != "",
                        }) + "\n")
            finally:
                # A setup may have taken away its own permissions. Give them back so everything can be deleted.
                subprocess.run(["/bin/chmod", "-R", "u+rwx", root], stderr=subprocess.DEVNULL)
                shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    main()
