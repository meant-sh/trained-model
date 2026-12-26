#!/bin/zsh
# Rebuild, then validate the real file, the wrong-answer file (all must fail) and the alternative file (all must pass).
cd /tmp/scratch/dev-b
V=/path/to/job/tools/validate_cases.py
python3 build.py "$@" || exit 1
echo "== reference"; python3 $V /path/to/job/dev/dev-b.jsonl
echo "== alt (want all ok)"; python3 $V alt.jsonl
echo "== wrong (want none ok; listing those that PASS)"; python3 $V wrong.jsonl --verbose | grep -E ': ok$|ok of'
