"""Write the compound case file plus the wrong-answer and alternative-answer copies.

Usage: python3 build.py
"""

import json
import os

import common
import b1  # noqa: F401
try:
    import b2  # noqa: F401
    import b3  # noqa: F401
    import b4  # noqa: F401
except ImportError:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.dirname(os.path.dirname(HERE))
KEYS = ("id", "category", "request", "setup", "reference", "check", "kind")


def write(path, swap):
    """Write every case, with the reference replaced by another field when swap is set."""
    with open(path, "w") as out:
        for number, case in enumerate(common.CASES, 1):
            row = dict(case, id=f"compound-{number:04d}")
            if swap:
                row["reference"] = case[swap]
            out.write(json.dumps({key: row[key] for key in KEYS}) + "\n")


write(os.path.join(JOB, "cases", "train", "compound.jsonl"), None)
write(os.path.join(HERE, "wrong.jsonl"), "wrong")
write(os.path.join(HERE, "alt.jsonl"), "alt")
kinds = [case["kind"] for case in common.CASES]
print(len(common.CASES), "cases,", kinds.count("changes"), "changes,", kinds.count("reports"), "reports")
