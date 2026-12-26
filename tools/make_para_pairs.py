"""Add reworded requests to a pairs file.

Each paraphrase row names the case it rewords in "of". Its command is that
case's reference. Paraphrases of cases that are not in the cases file are left out.

Usage: python3 make_para_pairs.py CASES.jsonl OUT.jsonl PARA.jsonl [PARA.jsonl ...]
"""

import json
import sys


def main():
    cases_path, out_path, para_paths = sys.argv[1], sys.argv[2], sys.argv[3:]
    reference = {}
    for line in open(cases_path, encoding="utf-8"):
        case = json.loads(line)
        reference[case["id"]] = case["reference"]
    count = 0
    with open(out_path, "w", encoding="utf-8") as out:
        for case_id, command in reference.items():
            pass
        for line in open(cases_path, encoding="utf-8"):
            case = json.loads(line)
            out.write(json.dumps({"id": case["id"], "request": case["request"], "command": case["reference"]}, ensure_ascii=False) + "\n")
            count += 1
        for path in para_paths:
            for line in open(path, encoding="utf-8"):
                row = json.loads(line)
                if row["of"] in reference and "\n" not in row["request"]:
                    out.write(json.dumps({"id": row["id"], "request": row["request"], "command": reference[row["of"]]}, ensure_ascii=False) + "\n")
                    count += 1
    print(f"{count} pairs")


main()
