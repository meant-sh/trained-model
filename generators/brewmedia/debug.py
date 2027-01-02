#!/usr/bin/env python3
"""Make lab probes that show which check line of a case fails.

Usage: python3 debug.py CASES.jsonl OUT.jsonl ID [ID ...]
Each probe runs the reference, then every check line, and prints the number of
each failing line on stderr. It always fails, so the self-check report shows it.
"""
import json
import sys

src, out, ids = sys.argv[1], sys.argv[2], set(sys.argv[3:])
rows = []
for line in open(src):
    c = json.loads(line)
    if c["id"] not in ids:
        continue
    lines = c["check"].split("\n")
    body = []
    for n, l in enumerate(lines, 1):
        if l.rstrip().endswith("|| exit 1"):
            l = l.rstrip()[: -len("|| exit 1")] + f"|| echo FAIL_{n} >&2"
        body.append(l)
    ref = ("{ " + c["reference"] + " ; } > \"$HOME/out.txt\" 2> \"$HOME/err.txt\"; "
           "MEANT_STDOUT=\"$HOME/out.txt\"; MEANT_STDERR=\"$HOME/err.txt\"\n" + "\n".join(body) +
           "\nhead -c 150 \"$HOME/err.txt\" >&2; false")
    c["reference"] = ref
    c["check"] = "true"
    rows.append(c)
with open(out, "w") as f:
    for c in rows:
        f.write(json.dumps(c) + "\n")
