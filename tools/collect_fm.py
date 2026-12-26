"""Collect the command Apple's fm writes for each request, through lib/suggest.pl.

This only collects text. It never runs a command. HOME is a throwaway folder
with no config file, so suggest.pl uses its default provider, fm.

Usage: python3 collect_fm.py CASES.jsonl OUT.jsonl [LIMIT]
"""

import json
import os
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

JOB = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
"""The root of this repository."""

MEANT_REPO = os.path.abspath(os.path.expanduser(
    os.environ.get("MEANT_REPO") or os.path.join(os.path.dirname(JOB), "meant")))
"""The meant.sh checkout. Set MEANT_REPO, or keep a folder named "meant" next to this repository."""

SUGGEST_PL = os.path.join(MEANT_REPO, "lib", "suggest.pl")
"""The production entry point that meant.plugin.zsh runs for every request."""


def main():
    cases_path, out_path = sys.argv[1], sys.argv[2]
    if not os.path.exists(SUGGEST_PL):
        raise SystemExit(f"cannot find {SUGGEST_PL}. Set MEANT_REPO to a checkout of meant.sh")
    limit = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    home = tempfile.mkdtemp(prefix="meant-collect-fm-")
    work = os.path.join(home, "work")
    os.makedirs(work)
    env = {"HOME": home, "PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "LANG": "en_US.UTF-8",
           "MEANT_TIMEOUT": "10", "MEANT_CONTEXT": "on"}
    seconds = []
    try:
        with open(out_path, "w", encoding="utf-8") as out:
            for number, line in enumerate(open(cases_path, encoding="utf-8")):
                if limit and number >= limit:
                    break
                case = json.loads(line)
                started = time.monotonic()
                try:
                    done = subprocess.run(["/usr/bin/perl", SUGGEST_PL], input=case["request"].encode(),
                                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                          env=env, cwd=work, timeout=60)
                    fields = done.stdout.decode("utf-8", errors="replace").rstrip("\n").split("\t")
                except subprocess.TimeoutExpired:
                    fields = ["fail", "timeout"]
                took = time.monotonic() - started
                seconds.append(took)
                command = fields[2] if fields[0] == "ok" and len(fields) >= 5 else ""
                out.write(json.dumps({"id": case["id"], "command": command, "seconds": round(took, 3),
                                      "status": fields[0], "reason": fields[1] if fields[0] == "fail" and len(fields) > 1 else ""}) + "\n")
    finally:
        shutil.rmtree(home, ignore_errors=True)
    print(json.dumps({"cases": len(seconds), "median_seconds": round(statistics.median(seconds), 3)}))


main()
