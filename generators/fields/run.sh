#!/bin/zsh
# Build, then validate the real file, the alternative answers (all must pass)
# and the wrong answers (none may pass).
cd "${0:A:h}" || exit 1
JOB=${0:A:h:h:h}
python3 build.py || exit 1
echo "== reference"; python3 "$JOB/tools/validate_cases.py" "$JOB/cases/train/fields.jsonl"
echo "== alt (all should be ok)"; python3 "$JOB/tools/validate_cases.py" alt.jsonl
echo "== wrong (every case should be listed as failing after the reference)"
python3 "$JOB/tools/validate_cases.py" wrong.jsonl --verbose | grep -v 'check fails after the reference (exit 1)$'
