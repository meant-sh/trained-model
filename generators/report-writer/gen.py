"""Builds report.jsonl from the case parts in this folder."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = '/path/to/job/cases/train/report.jsonl'
CASES = []

SNAP = r'''snap() { for d in "$@"; do ( cd "$d" && { find . \( -type f -o -type l \) -exec stat -f '%N|%z|%m|%Sp' {} + ; find . -type d -exec stat -f '%N|%Sp' {} + ; } | LC_ALL=C sort ); done }
'''
PRE = 'out="$MEANT_STDOUT"\n[[ -s "$out" ]] || exit 1\n'


def q(s):
    return "'" + s.replace("'", "'\\''") + "'"


def H(*names):
    return ''.join(f'grep -qF -- {q(x)} "$out" || exit 1\n' for x in names)


def N(*names):
    return ''.join(f'grep -qF -- {q(x)} "$out" && exit 1\n' for x in names)


def RE(r):
    return f'grep -Eq -- {q(r)} "$out" || exit 1\n'


def REI(r):
    return f'grep -Eiq -- {q(r)} "$out" || exit 1\n'


def NRE(r):
    return f'grep -Eq -- {q(r)} "$out" && exit 1\n'


def numre(n):
    return f'(^|[^0-9.,]){n}([^0-9.,]|[.,]$|[.,][^0-9]|$)'


def NUM(n):
    return RE(numre(n))


def NONUM(n):
    return NRE(numre(n))


def COUNT(n):
    """The number appears and the output is short, so a long listing does not pass by accident."""
    return NUM(n) + '(( $(wc -l < "$out") <= 3 )) || exit 1\n'


def ORDER(*names):
    s = 'ln() { grep -nF -- "$1" "$out" | head -1 | cut -d: -f1 }\n'
    for a, b in zip(names, names[1:]):
        s += f'(( $(ln {q(a)}) < $(ln {q(b)}) )) || exit 1\n'
    return s


def TOP(name):
    """The name is on the first or the last real line of the output."""
    return ("grep -v '^total' \"$out\" | grep -v '^[[:space:]]*$' | sed -n '1p;$p' | "
            f'grep -qF -- {q(name)} || exit 1\n')


def PAIR(a, b):
    return f'grep -F -- {q(a)} "$out" | grep -qF -- {q(b)} || exit 1\n'


def PAIRNUM(name, n):
    return f'grep -F -- {q(name)} "$out" | grep -Eq -- {q(numre(n))} || exit 1\n'


def SIZE(mb):
    """Some number in the output is this many MB, in M, KB, 512-byte blocks or bytes."""
    return (
        'ok=0; for n in $(grep -Eo \'[0-9]+(\\.[0-9]+)?\' "$out"); do '
        f'(( (n >= {mb} && n <= {mb * 1.06:.2f}) || (n >= {mb * 1024} && n <= {mb * 1024 + 64}) || '
        f'(n >= {mb * 2048} && n <= {mb * 2048 + 128}) || (n >= {mb * 1048576} && n <= {mb * 1048576 + 65536}) )) && ok=1; '
        'done; (( ok )) || exit 1\n')


def case(category, request, setup, reference, check, kind='reports', dirs=('$HOME/work',), same=True):
    setup = setup.strip('\n') + '\n'
    check = PRE + check
    if same:
        d = ' '.join(f'"{x}"' for x in dirs)
        setup += SNAP + f'snap {d} > "$HOME/.meant_state"\n'
        check += SNAP + f'[[ "$(snap {d})" == "$(<"$HOME/.meant_state")" ]] || exit 1\n'
    check += 'exit 0\n'
    CASES.append(dict(id=f'report-{len(CASES) + 1:04d}', category=category, request=request,
                      setup=setup, reference=reference, check=check, kind=kind))


for part in ('cases1.py', 'cases2.py', 'cases3.py', 'cases4.py'):
    p = os.path.join(HERE, part)
    if os.path.exists(p):
        exec(open(p).read())

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w') as f:
    for c in CASES:
        f.write(json.dumps(c, ensure_ascii=False) + '\n')
print(len(CASES), 'cases written')
