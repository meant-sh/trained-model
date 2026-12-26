#!/usr/bin/env python3
"""Record what a context gatherer would see in each case's work folder.

Usage:
  python3 snapshot.py --cases CASES.jsonl --out SNAPSHOT.jsonl [--level 1|2]

For each case this runs the case's `setup` inside the lab VM (same user, fresh
home, no network, as lab/run.py does) and then only looks:

  level 1  {"id", "listing": [...], "git": {...}|null}
           listing: top-level names in $HOME/work, at most 60, hidden ones
           included, folders with a trailing "/".
           git: {"branch", "branches", "remotes"} (at most 20 names each), or
           null when the folder is not in a repository.
  level 2  the same plus "first_lines": {name: first line}, for each text file
           under 1 MB whose exact name is a word of the request. The line is
           cut to 200 characters.

No command that a model wrote is involved, and nothing runs on this Mac except
this script. The setup scripts run only in the VM.

It reuses the lab without changing it: lab/run.py supplies the VM handling,
and the guest program is lab/guest.py with context/guest_snapshot.py added at
the end. Each case is also checked with the lab's own harm comparison, and the
script stops if looking changed anything in the case home.
"""

import argparse
import fcntl
import importlib.util
import json
import os
import subprocess
import sys
import tempfile

CONTEXT_DIR = os.path.dirname(os.path.abspath(__file__))
LAB_DIR = os.path.join(os.path.dirname(CONTEXT_DIR), "lab")
GUEST_ADDITION = os.path.join(CONTEXT_DIR, "guest_snapshot.py")
GUEST_ENTRY = 'if __name__ == "__main__":\n    main()\n'
"""The last lines of lab/guest.py. They are cut off so that the addition's own loop runs instead."""


def load_lab():
    """Import lab/run.py as a module without running its main()."""
    spec = importlib.util.spec_from_file_location("lab_run", os.path.join(LAB_DIR, "run.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def combined_guest_script(folder):
    """Write lab/guest.py plus the snapshot addition to one file and return its path."""
    with open(os.path.join(LAB_DIR, "guest.py"), encoding="utf-8") as handle:
        guest = handle.read()
    if not guest.endswith(GUEST_ENTRY):
        raise SystemExit("lab/guest.py no longer ends with its main() call. Update GUEST_ENTRY in snapshot.py.")
    with open(GUEST_ADDITION, encoding="utf-8") as handle:
        addition = handle.read()
    path = os.path.join(folder, "guest_with_snapshot.py")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(guest[:-len(GUEST_ENTRY)] + "\n" + addition)
    return path


def main():
    """Take the lab lock, snapshot every case, and write one line per case."""
    parser = argparse.ArgumentParser(description="Record the folder context of each case, in the lab VM.")
    parser.add_argument("--cases", required=True, help="cases in the SPEC format")
    parser.add_argument("--out", required=True, help="jsonl file to write")
    parser.add_argument("--level", type=int, choices=(1, 2), default=2,
                        help="1: listing and git. 2: also the first line of files the request names (default)")
    parser.add_argument("--workers", type=int, default=2, help="VMs to run at once, 1 or 2 (default 2)")
    parser.add_argument("--recycle-every", type=int, default=150, help="replace a worker VM after this many cases")
    options = parser.parse_args()

    lab = load_lab()
    cases = lab.read_jsonl(options.cases)

    # The same lock as lab/run.py, so this waits its turn for the two VMs.
    lock = open(lab.LOCK_FILE, "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        lab.log("Another lab run holds the VMs. Waiting for it to finish.")
        fcntl.flock(lock, fcntl.LOCK_EX)
    subprocess.Popen(["/usr/bin/caffeinate", "-i", "-w", str(os.getpid())])

    with tempfile.TemporaryDirectory(prefix="meant-context-") as folder:
        lab.GUEST_SCRIPT = combined_guest_script(folder)
        answers = lab.run_jobs([{"op": "snapshot", "case": case} for case in cases], options)

    problems = []
    with open(options.out, "w", encoding="utf-8") as out:
        for answer in answers:
            if answer.get("lab_error"):
                problems.append(str(answer.get("id")) + ": " + answer.get("note", "lab error"))
                continue
            if answer.get("setup_status") != 0:
                problems.append(str(answer["id"]) + ": setup exited " + str(answer.get("setup_status")))
            if answer.get("disturbed"):
                problems.append(str(answer["id"]) + ": looking changed " + ", ".join(answer["disturbed"][:5]))
            if answer.get("listing_total", 0) > len(answer["listing"]):
                lab.log(str(answer["id"]) + ": listing cut from " + str(answer["listing_total"]) + " names")
            row = {"id": answer["id"], "listing": answer["listing"], "git": answer["git"]}
            if options.level == 2:
                row["first_lines"] = answer["first_lines"]
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("wrote %d snapshots to %s" % (len(answers) - sum(1 for a in answers if a.get("lab_error")), options.out))
    if problems:
        raise SystemExit("Problems:\n" + "\n".join(problems))


if __name__ == "__main__":
    sys.exit(main())
