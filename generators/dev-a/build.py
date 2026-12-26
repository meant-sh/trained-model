"""Build dev-a.jsonl from the batch files, and test variants or debug one case through the validator."""
import importlib, json, os, subprocess, sys
import lib

JOB = '/path/to/job'
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = JOB + '/dev/dev-a.jsonl'
VALIDATOR = JOB + '/tools/validate_cases.py'

for name in ('b1', 'b2', 'b3', 'b4'):
    if os.path.exists(os.path.join(HERE, name + '.py')):
        importlib.import_module(name)


def record(i, c, ref=None, suffix='', check=None):
    return dict(id='deva-%04d%s' % (i, suffix), category=c['cat'], request=c['req'], setup=c['setup'],
                reference=ref or c['ref'], check=check or c['check'], kind=c['kind'])


def write(path, records):
    with open(path, 'w') as f:
        for r in records:
            f.write(json.dumps(r) + '\n')


def validate(path, *args):
    return subprocess.run(['python3', VALIDATOR, path, *args], capture_output=True, text=True).stdout


cases = list(enumerate(lib.CASES, 1))
mode = sys.argv[1] if len(sys.argv) > 1 else 'build'
if mode == 'build':
    write(OUT, [record(i, c) for i, c in cases])
    json.dump({'deva-%04d' % i: c['diff'] for i, c in cases}, open(HERE + '/difficulty.json', 'w'), indent=0)
    print(validate(OUT))
elif mode == 'variants':
    lo = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    recs = []
    for i, c in cases:
        if i < lo:
            continue
        if c['alt']:
            recs.append(record(i, c, c['alt'], '-alt'))
        if c['wrong']:
            recs.append(record(i, c, c['wrong'], '-wrong'))
    write(HERE + '/variants.jsonl', recs)
    out = validate(HERE + '/variants.jsonl', '--verbose')
    both = sum(1 for i, c in cases if c['alt'] and c['wrong'])
    bad = 0
    for line in out.splitlines()[:-1]:
        cid, _, msg = line.partition(': ')
        want_ok = cid.endswith('-alt')
        good = (msg == 'ok') if want_ok else (msg == 'check fails after the reference (exit 1)')
        if not good:
            bad += 1
            print('UNEXPECTED', line)
    print('variants: %d records, %d unexpected, %d cases with both' % (len(recs), bad, both))
elif mode == 'debug':
    i = int(sys.argv[2])
    c = lib.CASES[i - 1]
    which = sys.argv[3] if len(sys.argv) > 3 else 'ref'
    dbg = HERE + '/dbg.txt'
    open(dbg, 'w').close()
    pre = ('exec >> %s 2>&1; echo "=== status $MEANT_STATUS"; cat "$MEANT_STDOUT"; echo "--- stderr"; '
           'cat "$MEANT_STDERR"; echo "--- check"; set -x\n' % dbg)
    write(HERE + '/debug.jsonl', [record(i, c, c[which], check=pre + c['check'])])
    print(validate(HERE + '/debug.jsonl', '--verbose'))
    print(open(dbg).read()[:6000])
