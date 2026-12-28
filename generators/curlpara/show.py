"""Print a chunk of training cases: id, category, request and reference."""
import json
import sys

slug, start, count = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
path = f"/Users/dpetersen/Development/meant-trained-model/cases/train/{slug}.jsonl"
with open(path) as handle:
    cases = [json.loads(line) for line in handle if line.strip()]
for case in cases[start:start + count]:
    print(f"{case['id']} [{case['category']}]")
    print(f"  Q: {case['request']}")
    print(f"  A: {case['reference']}")
