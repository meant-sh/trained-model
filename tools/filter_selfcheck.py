"""Keep only the cases that passed the lab's self-check.

Usage: python3 filter_selfcheck.py REPORT.txt OUT.jsonl CASES.jsonl [...]
The report lists a failing case as a line that starts with its id and a colon.
"""

import json
import re
import sys


def main():
    report, out_path, case_paths = sys.argv[1], sys.argv[2], sys.argv[3:]
    failed = set()
    for line in open(report, encoding="utf-8"):
        match = re.match(r"^([a-z0-9]+-\d{4}):", line)
        if match:
            failed.add(match.group(1))
    kept = 0
    with open(out_path, "w", encoding="utf-8") as out:
        for path in case_paths:
            for line in open(path, encoding="utf-8"):
                if line.strip() and json.loads(line)["id"] not in failed:
                    out.write(line)
                    kept += 1
    print(f"kept {kept}, dropped {len(failed)}: {' '.join(sorted(failed))}")


main()
