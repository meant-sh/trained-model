"""Write the gitdo case file plus the wrong-answer and alternative-answer copies."""
import json, os, sys
import lib
for m in sys.argv[1:]:
    __import__(m)
JOB = "/path/to/job"
here = os.path.dirname(os.path.abspath(__file__))
main = open(f"{JOB}/cases/train/gitdo.jsonl", "w")
wrong = open(f"{here}/wrong.jsonl", "w")
alt = open(f"{here}/alt.jsonl", "w")
for i, c in enumerate(lib.CASES, 1):
    base = {"id": f"gitdo-{i:04d}", **{k: c[k] for k in ("category", "request", "setup", "reference", "check", "kind")}}
    main.write(json.dumps(base) + "\n")
    wrong.write(json.dumps({**base, "reference": c["wrong"]}) + "\n")
    alt.write(json.dumps({**base, "reference": c["alt"]}) + "\n")
print(len(lib.CASES), "cases")
