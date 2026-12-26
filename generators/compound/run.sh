#!/bin/zsh
# Build the case files, then validate the references, the alternatives and the wrong answers.
# A wrong answer is good when its only problem is "check fails after the reference".
here=${0:A:h}
job=${here:h:h}
cd "$here" && python3 build.py || exit 1
echo "== reference"
python3 "$job/tools/validate_cases.py" "$job/cases/train/compound.jsonl"
echo "== alternative"
python3 "$job/tools/validate_cases.py" "$here/alt.jsonl"
echo "== wrong (lines below are wrong answers that were not caught, or broken)"
python3 "$job/tools/validate_cases.py" "$here/wrong.jsonl" --verbose | grep -v ': check fails after the reference (exit [0-9]*)$'
