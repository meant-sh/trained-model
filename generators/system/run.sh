#!/bin/zsh
# Validate the selected parts: reference, alternative (both must be ok) and wrong (every case must fail after the reference).
cd "${0:A:h}"
python3 gen.py "$@" || exit 1
V=../../tools/validate_cases.py
echo "== reference"; python3 $V only.jsonl
echo "== alternative"; python3 $V alt.jsonl
echo "== wrong (cases listed here are GOOD only if they say 'check fails after the reference')"
python3 $V wrong.jsonl --verbose | grep -v 'check fails after the reference (exit [0-9]*)$'
