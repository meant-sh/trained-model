#!/usr/bin/env python3
"""Count how many collected answers are exactly the command the toy set trained.

Usage: compare_toy.py PAIRS.jsonl ANSWERS.jsonl [ANSWERS.jsonl ...]
It compares text only. It never runs a command.
"""

import json
import sys


def read_jsonl(path):
    """Return the rows of a jsonl file as a dict keyed by id."""
    with open(path, encoding="utf-8") as handle:
        return {row["id"]: row for row in map(json.loads, filter(str.strip, handle))}


def main():
    """Print one line for each answers file."""
    wanted = read_jsonl(sys.argv[1])
    for path in sys.argv[2:]:
        answers = read_jsonl(path)
        same = sum(1 for key, pair in wanted.items() if answers.get(key, {}).get("command") == pair["command"])
        print(f"{path}: {same} of {len(wanted)} exactly as trained")


if __name__ == "__main__":
    main()
