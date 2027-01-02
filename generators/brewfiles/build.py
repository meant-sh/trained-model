"""Write the brewfiles cases and the scratch file that proves their checks.

Usage: python3 build.py CASES.jsonl PROOF.jsonl PROOF_MAP.json
"""
import json
import sys

import common
import cases1  # noqa: F401
import cases2  # noqa: F401
try:
    import cases3  # noqa: F401
    import cases4  # noqa: F401
except ImportError:
    pass


def record(c, ident, reference):
    return dict(id=ident, category='brewfiles', request=c['request'], setup=c['setup'],
                reference=reference, check=c['check'], kind=c['kind'], needs=['homebrew'])


def main():
    out, proof, proof_map = sys.argv[1:4]
    expect = {}
    with open(out, 'w') as fh, open(proof, 'w') as ph:
        for n, c in enumerate(common.CASES, 1):
            ident = 'bf-%04d' % n
            fh.write(json.dumps(record(c, ident, c['reference'])) + '\n')
            for k, a in enumerate(c['alt']):
                pid = 'alt%d-%04d' % (k, n)
                expect[pid] = 'ok'
                ph.write(json.dumps(record(c, pid, a)) + '\n')
            for k, a in enumerate(c['wrong']):
                pid = 'bad%d-%04d' % (k, n)
                expect[pid] = 'fail'
                ph.write(json.dumps(record(c, pid, a)) + '\n')
    with open(proof_map, 'w') as fh:
        json.dump(expect, fh)
    tools = {}
    for c in common.CASES:
        tools[c['tool']] = tools.get(c['tool'], 0) + 1
    print(len(common.CASES), 'cases;', sum(c['named'] for c in common.CASES), 'name the tool;',
          sum(1 for c in common.CASES if c['group']), 'in contrast sets')
    print(tools)
    levels = {}
    for c in common.CASES:
        levels[c['level']] = levels.get(c['level'], 0) + 1
    print(levels)


main()
