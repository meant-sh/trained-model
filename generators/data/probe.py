"""Run a setup and one command through the validator and show its output.

Usage: python3 probe.py SETUP_FILE 'command'
"""

import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.dirname(os.path.dirname(HERE))
dump = os.path.join(HERE, "debug", "probe")
shutil.rmtree(dump, ignore_errors=True)
os.makedirs(dump)
check = (
    f"D='{dump}'\nif [ ! -e \"$D/stdout\" ]; then cp \"$MEANT_STDOUT\" \"$D/stdout\"; cp \"$MEANT_STDERR\" \"$D/stderr\"; "
    f"echo \"$MEANT_STATUS\" > \"$D/status\"; cp -R \"$HOME/work\" \"$D/work\"; fi\n[ -s \"$MEANT_STDOUT\" ]\n"
)
case = {"id": "probe-0001", "category": "probe", "request": "probe", "setup": open(sys.argv[1]).read(), "reference": sys.argv[2], "check": check, "kind": "reports"}
path = os.path.join(HERE, "tmp_probe.jsonl")
open(path, "w").write(json.dumps(case) + "\n")
subprocess.run(["python3", os.path.join(JOB, "tools", "validate_cases.py"), path], capture_output=True)
print("status", open(os.path.join(dump, "status")).read().strip())
print("--- stdout"); print(open(os.path.join(dump, "stdout"), errors="replace").read())
print("--- stderr"); print(open(os.path.join(dump, "stderr"), errors="replace").read())
print("--- work", sorted(os.listdir(os.path.join(dump, "work"))))
