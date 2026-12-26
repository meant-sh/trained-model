"""Run one zsh script the way the validator runs a setup, and show its output.

Usage: python3 probe.py SCRIPT.zsh
"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
source = open(os.path.join(HERE, "..", "..", "tools", "validate_cases.py")).read()
exec(source.rsplit("\nmain()", 1)[0])

root = tempfile.mkdtemp(prefix="meant-probe-")
home = os.path.join(root, "home")
os.makedirs(os.path.join(home, "work"))
os.makedirs(os.path.join(home, ".tmp"))
out, err = os.path.join(root, "o"), os.path.join(root, "e")
status = run(open(sys.argv[1]).read(), home, capture_to=(out, err))
print(open(out, errors="replace").read())
print("--- stderr\n" + open(err, errors="replace").read())
print("--- status", status)
shutil.rmtree(root, ignore_errors=True)
