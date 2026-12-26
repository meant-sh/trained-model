#!/bin/zsh
# Build the cases, then validate the real file, the alternative answers (all must be ok)
# and the wrong answers (all must fail the check after the swapped reference).
here=${0:A:h}
job=${here:h:h}
python3 "$here/build.py" || exit 1
echo "== reference"; python3 "$job/tools/validate_cases.py" "$job/cases/train/pwriter.jsonl" "$@"
echo "== alternative (want all ok)"; python3 "$job/tools/validate_cases.py" "$here/alt.jsonl" "$@"
echo "== wrong (want none ok)"; python3 "$job/tools/validate_cases.py" "$here/wrong.jsonl" --verbose "$@" | grep -v 'check fails after the reference (exit 1)$'
