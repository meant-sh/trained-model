import json, importlib, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
cases = []
for m in ['p1','p2','p3','p4']:
    try: mod = importlib.import_module(m)
    except ModuleNotFoundError as e:
        if e.name != m: raise
        continue
    cases += mod.CASES
out = sys.argv[1] if len(sys.argv) > 1 else '/path/to/job/cases/train/git.jsonl'
with open(out, 'w') as f:
    for i, c in enumerate(cases, 1):
        d = dict(id=f'git-{i:04d}', category=c['category'], request=c['request'], setup=c['setup'], reference=c['reference'], check=c['check'], kind=c['kind'])
        f.write(json.dumps(d) + '\n')
from collections import Counter
print(len(cases), Counter(c['kind'] for c in cases))
