import json, os
from common import CASES
CASES.extend(json.loads(l) for l in open(os.path.join(os.path.dirname(__file__), "b1.jsonl")))
