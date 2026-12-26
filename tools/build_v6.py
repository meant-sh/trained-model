"""Build the sixth data set from the verified fifth set, the repaired cases and the new theme files.

Usage: python3 build_v6.py cases     (after the lab self-check wrote data/selfcheck-v6.txt: writes data/cases-v6.jsonl)
       python3 build_v6.py snapin    (after pairs exist: writes data/snapshot-input-v6.jsonl)
       python3 build_v6.py snapshot  (after the lab snapshot: writes data/snapshot-v6.jsonl)
"""

import glob
import json
import os
import re
import sys

JOB = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
NEW = ["t1", "t2", "t3", "t4", "t5", "t6", "t7", "t8"]
# Cases whose request was reworded by the repair, so their old snapshots are stale.
REWORDED = {"files-0044", "rename-0049", "pdesign-0009", "rename-0046"}

# The same names lib/context.pl treats as likely to hold secrets. The product
# never shows a model the first line of such a file, so training must not either.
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


def failed_ids(report):
    """Return the ids the lab self-check report lists as failing."""
    found = set()
    for line in open(report, encoding="utf-8"):
        match = re.match(r"^([a-z0-9]+-\d{4}):", line)
        if match:
            found.add(match.group(1))
    return found


def build_cases():
    """Keep verified old cases with their repaired text, and new cases that passed."""
    verified = {row["id"] for row in rows(f"{JOB}/data/cases-v5.jsonl")}
    failed = failed_ids(f"{JOB}/data/selfcheck-v6.txt")
    kept = []
    for path in sorted(glob.glob(f"{JOB}/cases/train/*.jsonl")):
        slug = os.path.basename(path)[:-6]
        for row in rows(path):
            if row["id"] in failed:
                continue
            if slug in NEW or row["id"] in verified:
                kept.append(row)
    with open(f"{JOB}/data/cases-v6.jsonl", "w", encoding="utf-8") as out:
        for row in kept:
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"cases-v6: {len(kept)} kept, failed in self-check: {' '.join(sorted(failed)) or 'none'}")


def stale(pair_id):
    """True if a pair needs a fresh snapshot."""
    base = pair_id.rsplit("-p", 1)[0]
    return base in REWORDED


def build_snapshot_input():
    """Write the pairs that have no usable snapshot yet, as cases the lab can set up."""
    cases = {row["id"]: row for row in rows(f"{JOB}/data/cases-v6.jsonl")}
    done = {row["id"] for row in rows(f"{JOB}/data/snapshot-v5.jsonl")}
    count = 0
    with open(f"{JOB}/data/snapshot-input-v6.jsonl", "w", encoding="utf-8") as out:
        for pair in rows(f"{JOB}/data/pairs-v6.jsonl"):
            if pair["id"] in done and not stale(pair["id"]):
                continue
            base = pair["id"] if pair["id"] in cases else pair["id"].rsplit("-p", 1)[0]
            case = dict(cases[base], id=pair["id"], request=pair["request"])
            out.write(json.dumps(case, ensure_ascii=False) + "\n")
            count += 1
    print(f"to snapshot: {count}")


def looks_secret(path):
    """True if any part of a path has a name that often holds secrets."""
    return any(SECRET_NAME.search(part) for part in path.split("/"))


def build_snapshot():
    """Join old and new snapshots for exactly the pairs in the set, without secret first lines."""
    wanted = {pair["id"] for pair in rows(f"{JOB}/data/pairs-v6.jsonl")}
    merged = {}
    for row in rows(f"{JOB}/data/snapshot-v5.jsonl") + rows(f"{JOB}/data/snapshot-v6-new.jsonl"):
        merged[row["id"]] = row
    dropped = 0
    with open(f"{JOB}/data/snapshot-v6.jsonl", "w", encoding="utf-8") as out:
        for pair_id in sorted(wanted):
            row = merged[pair_id]
            lines = row.get("first_lines") or {}
            clean = {name: line for name, line in lines.items() if not looks_secret(name)}
            dropped += len(lines) - len(clean)
            row["first_lines"] = clean
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"snapshot-v6: {len(wanted)} rows, {dropped} secret first lines left out")


{"cases": build_cases, "snapin": build_snapshot_input, "snapshot": build_snapshot}[sys.argv[1]]()
