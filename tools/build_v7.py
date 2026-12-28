"""Build the seventh data set: the sixth set plus the cases that use curl.

Usage: python3 build_v7.py cases     (after the lab self-check wrote data/selfcheck-v7.txt: writes data/cases-v7.jsonl)
       python3 build_v7.py snapin    (after pairs exist: writes data/snapshot-input-v7.jsonl)
       python3 build_v7.py snapshot  (after the lab snapshot: writes data/snapshot-v7.jsonl)
"""

import json
import os
import re
import sys

JOB = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
NEW = ["curlget", "curlsend"]

# The same names lib/context.pl treats as likely to hold secrets. The product
# never shows a model the first line of such a file, so training must not either.
# This is a copy of the pattern in build_v6.py, which cannot be imported
# because it runs when loaded.
SECRET_NAME = re.compile(
    r"""\A\.env(?:\..*)?\Z | \.env\Z
      | \.(?:pem|key|p12|pfx|jks|keystore|kdbx|asc|gpg|age|ovpn)\Z
      | \Aid_[a-z0-9]+\Z
      | \A\.(?:netrc|npmrc|pypirc|pgpass|htpasswd|ssh|aws|gnupg)\Z
      | credential | secret | passw | token | private""",
    re.X | re.I,
)


def rows(path):
    """Return the JSON objects of a jsonl file."""
    return [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]


def write_rows(path, items):
    """Write JSON objects to a jsonl file."""
    with open(path, "w", encoding="utf-8") as out:
        for item in items:
            out.write(json.dumps(item, ensure_ascii=False) + "\n")


def failed_ids(report):
    """Return the ids the lab self-check report lists as failing."""
    found = set()
    for line in open(report, encoding="utf-8"):
        match = re.match(r"^([a-z0-9]+-\d{4}):", line)
        if match:
            found.add(match.group(1))
    return found


def build_cases():
    """Keep every case of the sixth set, and the new cases that passed in the lab."""
    failed = failed_ids(f"{JOB}/data/selfcheck-v7.txt")
    kept = rows(f"{JOB}/data/cases-v6.jsonl")
    for slug in NEW:
        kept += [row for row in rows(f"{JOB}/cases/train/{slug}.jsonl") if row["id"] not in failed]
    write_rows(f"{JOB}/data/cases-v7.jsonl", kept)
    print(f"cases-v7: {len(kept)} kept, failed in self-check: {' '.join(sorted(failed)) or 'none'}")


def build_snapshot_input():
    """Write the pairs that have no snapshot yet, as cases the lab can set up."""
    cases = {row["id"]: row for row in rows(f"{JOB}/data/cases-v7.jsonl")}
    done = {row["id"] for row in rows(f"{JOB}/data/snapshot-v6.jsonl")}
    todo = []
    for pair in rows(f"{JOB}/data/pairs-v7.jsonl"):
        if pair["id"] in done:
            continue
        # A reworded pair has the id of its case with -p1 or -p2 added.
        base = pair["id"] if pair["id"] in cases else pair["id"].rsplit("-p", 1)[0]
        todo.append(dict(cases[base], id=pair["id"], request=pair["request"]))
    write_rows(f"{JOB}/data/snapshot-input-v7.jsonl", todo)
    print(f"to snapshot: {len(todo)}")


def looks_secret(path):
    """True if any part of a path has a name that often holds secrets."""
    return any(SECRET_NAME.search(part) for part in path.split("/"))


def build_snapshot():
    """Join old and new snapshots for exactly the pairs in the set, without secret first lines."""
    wanted = {pair["id"] for pair in rows(f"{JOB}/data/pairs-v7.jsonl")}
    merged = {}
    for row in rows(f"{JOB}/data/snapshot-v6.jsonl") + rows(f"{JOB}/data/snapshot-v7-new.jsonl"):
        merged[row["id"]] = row
    dropped = 0
    kept = []
    for pair_id in sorted(wanted):
        row = merged[pair_id]
        lines = row.get("first_lines") or {}
        clean = {name: line for name, line in lines.items() if not looks_secret(name)}
        dropped += len(lines) - len(clean)
        row["first_lines"] = clean
        kept.append(row)
    write_rows(f"{JOB}/data/snapshot-v7.jsonl", kept)
    print(f"snapshot-v7: {len(wanted)} rows, {dropped} secret first lines left out")


{"cases": build_cases, "snapin": build_snapshot_input, "snapshot": build_snapshot}[sys.argv[1]]()
