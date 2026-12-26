"""Turn case files into training pairs: {"id", "request", "command"} with the reference as the command.

Usage: python3 make_pairs.py OUT.jsonl CASES.jsonl [CASES.jsonl ...]
"""

import json
import sys


def main():
    out_path, case_paths = sys.argv[1], sys.argv[2:]
    count = 0
    with open(out_path, "w", encoding="utf-8") as out:
        for path in case_paths:
            for line in open(path, encoding="utf-8"):
                if not line.strip():
                    continue
                case = json.loads(line)
                pair = {"id": case["id"], "request": case["request"], "command": case["reference"]}
                out.write(json.dumps(pair, ensure_ascii=False) + "\n")
                count += 1
    print(f"{count} pairs")


main()
