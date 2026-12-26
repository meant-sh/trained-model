#!/bin/zsh
# Build, then validate the real file, the alternatives (all must be ok) and the wrong answers (none may be ok).
J=/path/to/job
cd $J/generators/gitdo || exit 1
python3 build.py "$@" || exit 1
echo "== main"; python3 $J/tools/validate_cases.py $J/cases/train/gitdo.jsonl
echo "== alt"; python3 $J/tools/validate_cases.py alt.jsonl
echo "== wrong (want 0 ok, only 'check fails after the reference')"; python3 $J/tools/validate_cases.py wrong.jsonl --verbose | grep -v ': check fails after the reference (exit [0-9]*)$'
