#!/usr/bin/env python3
"""Pick the training pairs of round v8, which continues round v6 instead of starting again.

Round v8 trains round v6's adapter further on the 600 curl pairs of the
seventh data set, mixed with a sample of the pairs round v6 already saw.
The old pairs are there so that the model keeps what it knew while it
learns curl.

    python3 tools/build_v8.py

It reads data/pairs-v7.jsonl and writes data/pairs-v8.jsonl. The sample is
seeded, so a rerun writes the same file.
"""
import json
import os
import random

JOB_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
"""The root of this repository."""

OLD_PAIRS_PER_CURL_PAIR = 3
"""How many pairs from round v6's data go in for each curl pair."""

SEED = 8
"""Seed of the sample of old pairs."""


def is_curl_pair(pair):
    """True for a pair that comes from cases/train/curlget.jsonl or curlsend.jsonl, or a rewording of one."""
    return pair["id"].startswith(("cget-", "csend-"))


def main():
    """Write the curl pairs followed by the sampled old pairs."""
    with open(os.path.join(JOB_DIR, "data", "pairs-v7.jsonl"), encoding="utf-8") as handle:
        pairs = [json.loads(line) for line in handle if line.strip()]
    curl = [pair for pair in pairs if is_curl_pair(pair)]
    old = [pair for pair in pairs if not is_curl_pair(pair)]
    sample = random.Random(SEED).sample(old, OLD_PAIRS_PER_CURL_PAIR * len(curl))
    with open(os.path.join(JOB_DIR, "data", "pairs-v8.jsonl"), "w", encoding="utf-8") as handle:
        for pair in curl + sample:
            handle.write(json.dumps(pair, ensure_ascii=False) + "\n")
    print(f"pairs-v8: {len(curl)} curl pairs and {len(sample)} of {len(old)} old pairs")


if __name__ == "__main__":
    main()
