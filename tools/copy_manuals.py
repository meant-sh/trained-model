#!/usr/bin/env python3
"""Copy the Homebrew manual pages out of the lab's tools VM, for tools/manual_excerpt.py.

The Mac that asks a model for commands does not have the lab's Homebrew tools,
so it cannot read their manuals with man. This boots a throwaway copy of the
tools VM, which has no network, and copies four things to the host:

    man1/      the pages of /opt/homebrew/share/man/man1, with links followed
    bin.txt    the names in /opt/homebrew/bin and /opt/homebrew/sbin
    versions.txt   the output of brew list --versions
    formulae.txt   for each formula, the commands and the man1 pages it brings

It runs no command a model wrote. Takes about a minute.

Usage: python3 tools/copy_manuals.py [FOLDER]     (default: MANUALS_DIR, or ~/Models/manuals/homebrew)
"""

import io
import os
import subprocess
import sys
import tarfile

JOB = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
"""The root of this repository."""

sys.path.insert(0, os.path.join(JOB, "lab"))
import run  # noqa: E402  (the lab's host script, for its VM helpers)

COPY_VM = "meant-lab-w-man"
"""Name of the throwaway VM."""


OWNERS_SCRIPT = """
# "commands" is a name zsh uses itself, so the lists have other names.
cd /opt/homebrew/Cellar
for formula in *; do
  # (N) makes a pattern that matches nothing expand to nothing. :t keeps the file name.
  brought=($formula/*/bin/*(N:t) $formula/*/sbin/*(N:t))
  manuals=($formula/*/share/man/man1/*.1(N:t))
  print -r -- "$formula | $brought | $manuals"
done
"""
"""Lists what each formula brings. Runs in the VM's zsh."""


def guest_output(guest, script, limit):
    """Run a fixed script in the VM and return what it printed, as bytes."""
    done = subprocess.run([run.TART, "exec", guest.name, "/bin/zsh", "-c", script], capture_output=True, timeout=limit)
    return done.stdout


def main():
    """Boot the copy, fetch the pages and the two lists, and delete the copy."""
    target = sys.argv[1] if len(sys.argv) > 1 else os.environ.get(
        "MANUALS_DIR", os.path.expanduser("~/Models/manuals/homebrew"))
    os.makedirs(target, exist_ok=True)
    guest = run.Guest(COPY_VM, run.TOOLS_VM)
    guest.destroy()
    run.tart("clone", guest.source, guest.name)
    guest.boot()
    try:
        # -h makes tar store the file a link points to, because Homebrew links every page into share/man.
        pages = guest_output(guest, "cd /opt/homebrew/share/man && /usr/bin/tar -chf - man1 2>/dev/null", 600)
        names = guest_output(guest, "/bin/ls /opt/homebrew/bin /opt/homebrew/sbin | /usr/bin/grep -v ':$' | /usr/bin/sort -u", 60)
        versions = guest_output(guest, run.GUEST_BREW + " list --versions", 120)
        # One line per installed formula: its name, then the commands and the man1 pages it brings.
        owners = guest_output(guest, OWNERS_SCRIPT, 120)
    finally:
        guest.destroy()
    with tarfile.open(fileobj=io.BytesIO(pages)) as archive:
        # Only plain files and folders, and only below the target.
        members = [m for m in archive.getmembers() if (m.isfile() or m.isdir()) and not m.name.startswith(("/", ".."))]
        archive.extractall(target, members=members)
    with open(os.path.join(target, "bin.txt"), "wb") as handle:
        handle.write(names)
    with open(os.path.join(target, "versions.txt"), "wb") as handle:
        handle.write(versions)
    with open(os.path.join(target, "formulae.txt"), "wb") as handle:
        handle.write(owners)
    count = len([name for name in os.listdir(os.path.join(target, "man1")) if name.endswith(".1")])
    print(f"{count} pages and {len(names.split())} command names in {target}")


if __name__ == "__main__":
    main()
