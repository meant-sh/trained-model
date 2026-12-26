"""Collect Apple fm's command for each request, with suggest.pl run inside the case's folder.

The setup of each case runs first in a throwaway HOME, as collect.py --in-folder
does, so fm gets whatever project facts meant.sh would give it there. This only
collects text. It never runs a model-written command.

Usage: python3 collect_fm_infolder.py CASES.jsonl OUT.jsonl
"""

import json
import os
import statistics
import sys

JOB = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
sys.path.insert(0, os.path.join(JOB, "training"))

import collect  # noqa: E402  (the path is set just above)


class FmPath(collect.ProductionPath):
    """The production path with no config file, so suggest.pl uses its default provider, fm."""

    def write_config(self, home):
        """Write nothing: with no config.ini, suggest.pl asks fm."""


def main():
    cases_path, out_path = sys.argv[1], sys.argv[2]
    path = FmPath("unused", 10, with_intent=True, in_folder=True)
    seconds = []
    try:
        with open(out_path, "w", encoding="utf-8") as out:
            for line in open(cases_path, encoding="utf-8"):
                case = json.loads(line)
                result = path.ask(case["request"], case["setup"])
                seconds.append(result["seconds"])
                out.write(json.dumps({"id": case["id"], **result}) + "\n")
    finally:
        path.close()
    print(json.dumps({"cases": len(seconds), "median_seconds": round(statistics.median(seconds), 3)}))


main()
