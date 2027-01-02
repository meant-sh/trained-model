#!/usr/bin/env python3
"""Build the training data of round v10, which tests training on manual excerpts.

Round v10 adds cases about Homebrew tools and trains two models from version
2's adapter (round v9, first pass). Both see the same pairs in the same order:

  control    each new pair twice, with no manual excerpt
  candidate  each new pair once with no manual excerpt, and once with the
             excerpt tools/manual_excerpt.py picks for it

The excerpt of a training row is picked from a draft command, the way the
second question of a test run picks it from the first answer. Half the rows
use version 2's own answer to the request as the draft, so the model also
learns to correct a wrong first answer. The other half use the reference.

A tenth of the new cases is held back as development cases and is in no pair.

Usage: python3 build_v10.py hold      (after the lab self-check wrote data/selfcheck-v10.txt: writes dev/dev-brew-seen.jsonl)
       python3 build_v10.py pairs     (writes data/pairs-v10-new.jsonl and data/snapshot-input-v10.jsonl)
       python3 build_v10.py arms      (after the drafts and the lab snapshot: writes the two pair files and data/snapshot-v10.jsonl)
"""

import json
import os
import random
import sys

JOB = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
"""The root of this repository."""

sys.path.insert(0, os.path.join(JOB, "tools"))
import manual_excerpt  # noqa: E402
from build_v9 import failed_ids, looks_secret, rows, write_rows  # noqa: E402

NEW = ("brewmedia", "brewtext", "brewdata", "brewfiles")
"""Slugs of the case files this round adds."""

HELD_SHARE = 0.1
"""Share of the new cases held back as development cases."""

OLD_PAIRS_PER_NEW_PAIR = 4
"""How many pairs version 2 already saw go in for each new pair. Each new pair is in the data twice, so this is 2 old rows per new row."""

SEED = 10
"""Seed of every choice this script makes."""

DRAFTS = f"{JOB}/data/draft-v10/answers.jsonl"
"""Version 2's answers to the new pairs, from training/collect.py."""


def passing_cases():
    """Return the new cases that passed in the lab, in file order."""
    failed = failed_ids(f"{JOB}/data/selfcheck-v10.txt")
    found = [row for slug in NEW for row in rows(f"{JOB}/cases/train/{slug}.jsonl")]
    print(f"new cases: {len(found)}, failed in self-check: {' '.join(sorted(failed)) or 'none'}")
    return [row for row in found if row["id"] not in failed]


def hold_back():
    """Write a seeded tenth of the passing cases to dev/dev-brew-seen.jsonl."""
    cases = passing_cases()
    held = random.Random(SEED).sample(cases, round(len(cases) * HELD_SHARE))
    held_ids = {row["id"] for row in held}
    write_rows(f"{JOB}/dev/dev-brew-seen.jsonl", [row for row in cases if row["id"] in held_ids])
    print(f"held back as development cases: {len(held)}")


def training_cases():
    """Return the passing cases that are not held back, by id."""
    held = {row["id"] for row in rows(f"{JOB}/dev/dev-brew-seen.jsonl")}
    return {row["id"]: row for row in passing_cases() if row["id"] not in held}


def build_pairs():
    """Write the new pairs, and the same pairs as cases the lab and the collector can set up."""
    cases = training_cases()
    pairs = [{"id": row["id"], "request": row["request"], "command": row["reference"]} for row in cases.values()]
    as_cases = list(cases.values())
    for slug in NEW:
        for row in rows(f"{JOB}/cases/para/{slug}.jsonl"):
            if row["of"] in cases and "\n" not in row["request"]:
                pairs.append({"id": row["id"], "request": row["request"], "command": cases[row["of"]]["reference"]})
                as_cases.append(dict(cases[row["of"]], id=row["id"], request=row["request"]))
    write_rows(f"{JOB}/data/pairs-v10-new.jsonl", pairs)
    write_rows(f"{JOB}/data/snapshot-input-v10.jsonl", as_cases)
    print(f"pairs-v10-new: {len(pairs)} pairs from {len(cases)} cases")


def manual_for(pair, draft, chooser):
    """Return the manual excerpt of one training row, or "" if there is none.

    The draft command is version 2's answer or the reference, at random. If
    the chosen one gives no excerpt, the other one is tried.
    """
    choices = [draft, pair["command"]] if chooser.random() < 0.5 else [pair["command"], draft]
    for command in choices:
        block = manual_excerpt.block_for(pair["request"], command) if command else ""
        if block:
            return block
    return ""


def old_pairs():
    """Return every pair version 2 was trained on, once each."""
    seen = {}
    for pair in rows(f"{JOB}/data/pairs-v7.jsonl") + rows(f"{JOB}/data/pairs-v9.jsonl"):
        seen.setdefault(pair["id"], pair)
    return list(seen.values())


def build_arms():
    """Write the pairs of the control and of the candidate, and the snapshot for both."""
    new = rows(f"{JOB}/data/pairs-v10-new.jsonl")
    drafts = {row["id"]: row.get("command", "") for row in rows(DRAFTS)}
    chooser = random.Random(SEED)
    manuals = [manual_for(pair, drafts.get(pair["id"], ""), chooser) for pair in new]
    old = old_pairs()
    sample = random.Random(SEED).sample(old, OLD_PAIRS_PER_NEW_PAIR * len(new))
    # Both files hold the same pairs in the same order, so training/train.py
    # gives the same rows the folder context and shuffles them the same way.
    control = new + new + sample
    candidate = new + [dict(pair, manual=manual) if manual else pair for pair, manual in zip(new, manuals)] + sample
    write_rows(f"{JOB}/data/pairs-v10-control.jsonl", control)
    write_rows(f"{JOB}/data/pairs-v10-candidate.jsonl", candidate)
    with_manual = sum(1 for manual in manuals if manual)
    print(f"each arm: {len(control)} rows, {2 * len(new)} new and {len(sample)} of {len(old)} old")
    print(f"candidate rows with a manual excerpt: {with_manual} of {len(new)} pairs")
    build_snapshot({pair["id"] for pair in control})


def build_snapshot(wanted):
    """Join old and new snapshots for exactly the pairs in the set, without secret first lines."""
    merged = {}
    for name in ("snapshot-v7", "snapshot-v9", "snapshot-v10-new"):
        for row in rows(f"{JOB}/data/{name}.jsonl"):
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
    write_rows(f"{JOB}/data/snapshot-v10.jsonl", kept)
    print(f"snapshot-v10: {len(wanted)} rows, {dropped} secret first lines left out")


if __name__ == "__main__":
    {"hold": hold_back, "pairs": build_pairs, "arms": build_arms}[sys.argv[1]]()
