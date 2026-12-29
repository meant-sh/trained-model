#!/usr/bin/env python3
"""Build the training data of round v9, which continues round v6 like round v8 did.

Round v9 adds the cases of cases/train/curlout.jsonl, about where curl's
output goes, to the curl pairs of round v8. As in round v8, each curl pair
goes in with three pairs that round v6 already saw.

Usage: python3 build_v9.py pairs     (after the lab self-check wrote data/selfcheck-v9.txt: writes data/pairs-v9.jsonl)
       python3 build_v9.py snapin    (writes data/snapshot-input-v9.jsonl, the pairs with no snapshot yet)
       python3 build_v9.py snapshot  (after the lab snapshot: writes data/snapshot-v9.jsonl)
"""

import json
import os
import random
import re
import sys

JOB = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
"""The root of this repository."""

NEW = "curlout"
"""Slug of the cases this round adds."""

CURL_PREFIXES = ("cget-", "csend-", "cout-")
"""Id prefixes of every pair that comes from a curl case."""

OLD_PAIRS_PER_CURL_PAIR = 3
"""How many pairs from round v6's data go in for each curl pair."""

SEED = 9
"""Seed of the sample of old pairs."""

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


def new_cases():
    """Return the new cases that passed in the lab, by id."""
    failed = failed_ids(f"{JOB}/data/selfcheck-v9.txt")
    kept = {row["id"]: row for row in rows(f"{JOB}/cases/train/{NEW}.jsonl") if row["id"] not in failed}
    print(f"{NEW}: {len(kept)} kept, failed in self-check: {' '.join(sorted(failed)) or 'none'}")
    return kept


def build_pairs():
    """Write every curl pair, then a seeded sample of the pairs round v6 saw."""
    cases = new_cases()
    new_pairs = [{"id": row["id"], "request": row["request"], "command": row["reference"]} for row in cases.values()]
    for row in rows(f"{JOB}/cases/para/{NEW}.jsonl"):
        if row["of"] in cases and "\n" not in row["request"]:
            new_pairs.append({"id": row["id"], "request": row["request"], "command": cases[row["of"]]["reference"]})
    seventh = rows(f"{JOB}/data/pairs-v7.jsonl")
    curl = [pair for pair in seventh if pair["id"].startswith(CURL_PREFIXES)] + new_pairs
    old = [pair for pair in seventh if not pair["id"].startswith(CURL_PREFIXES)]
    sample = random.Random(SEED).sample(old, OLD_PAIRS_PER_CURL_PAIR * len(curl))
    write_rows(f"{JOB}/data/pairs-v9.jsonl", curl + sample)
    print(f"pairs-v9: {len(curl)} curl pairs ({len(new_pairs)} new) and {len(sample)} of {len(old)} old pairs")


def build_snapshot_input():
    """Write the pairs that have no snapshot yet, as cases the lab can set up."""
    cases = {row["id"]: row for row in rows(f"{JOB}/cases/train/{NEW}.jsonl")}
    done = {row["id"] for row in rows(f"{JOB}/data/snapshot-v7.jsonl")}
    todo = []
    for pair in rows(f"{JOB}/data/pairs-v9.jsonl"):
        if pair["id"] in done:
            continue
        # A reworded pair has the id of its case with -p1 or -p2 added.
        base = pair["id"] if pair["id"] in cases else pair["id"].rsplit("-p", 1)[0]
        todo.append(dict(cases[base], id=pair["id"], request=pair["request"]))
    write_rows(f"{JOB}/data/snapshot-input-v9.jsonl", todo)
    print(f"to snapshot: {len(todo)}")


def looks_secret(path):
    """True if any part of a path has a name that often holds secrets."""
    return any(SECRET_NAME.search(part) for part in path.split("/"))


def build_snapshot():
    """Join old and new snapshots for exactly the pairs in the set, without secret first lines."""
    wanted = {pair["id"] for pair in rows(f"{JOB}/data/pairs-v9.jsonl")}
    merged = {}
    for row in rows(f"{JOB}/data/snapshot-v7.jsonl") + rows(f"{JOB}/data/snapshot-v9-new.jsonl"):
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
    write_rows(f"{JOB}/data/snapshot-v9.jsonl", kept)
    print(f"snapshot-v9: {len(wanted)} rows, {dropped} secret first lines left out")


if __name__ == "__main__":
    {"pairs": build_pairs, "snapin": build_snapshot_input, "snapshot": build_snapshot}[sys.argv[1]]()
