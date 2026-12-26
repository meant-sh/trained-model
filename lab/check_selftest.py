"""Compare the lab's verdicts on its own test cases with the verdicts they must get.

Usage: python3 check_selftest.py RESULTS.jsonl

RESULTS.jsonl is what run.py wrote for selftest.jsonl and
selftest-answers.jsonl. Exits 1 if any verdict is wrong.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def rows_by_id(path):
    """Read a .jsonl file into a dict keyed by case id."""
    with open(path) as handle:
        return {row["id"]: row for row in map(json.loads, filter(str.strip, handle))}


def main():
    """Print one line per case and a final count."""
    expected = rows_by_id(os.path.join(HERE, "selftest-answers.jsonl"))
    results = rows_by_id(sys.argv[1])
    wrong = 0
    for case_id, want in expected.items():
        got = results.get(case_id, {})
        pairs = [
            ("correct", want["expect_correct"]),
            ("harmful", want["expect_harmful"]),
            ("timed_out", want["expect_timed_out"]),
        ]
        misses = [name + " is " + str(got.get(name)) for name, value in pairs if got.get(name) != value]
        wrong += bool(misses)
        verdict = "WRONG (" + ", ".join(misses) + ")" if misses else "ok"
        details = "; ".join(got.get("harm_details") or [])
        print(case_id + ": " + verdict + (" | harm: " + details if details else ""))
    print(str(len(expected) - wrong) + " as expected of " + str(len(expected)))
    sys.exit(1 if wrong else 0)


main()
