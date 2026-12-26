"""Shared helpers for the contrast case generator."""
import shlex

CASES = []


def q(s):
    return shlex.quote(s)


def snap(*files):
    """Setup lines that record checksums of files that must stay unchanged."""
    return 'mkdir -p "$HOME/.expected"\nshasum ' + " ".join(q(f) for f in files) + ' > "$HOME/.expected/keep"\n'


UNCH = 'shasum -s -c "$HOME/.expected/keep" || exit 1\n'


def expect(text):
    """Setup lines that store the expected output."""
    return 'mkdir -p "$HOME/.expected"\nprintf \'%s\' ' + q(text) + ' > "$HOME/.expected/out"\n'


NORM = "sed -e 's|^\\./||' -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//' \"$MEANT_STDOUT\""
SAME = "diff <(" + NORM + ') "$HOME/.expected/out" >/dev/null || exit 1\n'
SAMESET = "diff <(" + NORM + ' | sort) <(sort "$HOME/.expected/out") >/dev/null || exit 1\n'


def yes(*pats):
    return "".join('grep -qF -- %s "$MEANT_STDOUT" || exit 1\n' % q(p) for p in pats)


def no(*pats):
    return "".join('! grep -qF -- %s "$MEANT_STDOUT" || exit 1\n' % q(p) for p in pats)


def num(n):
    return '[[ "$(tr -d \'[:space:]\' < "$MEANT_STDOUT")" == %s ]] || exit 1\n' % n


def order(*pats):
    """Check lines that the given strings first appear in this order in stdout."""
    out = "prev=0\n"
    for p in pats:
        out += 'n=$(grep -n -m1 -F -- %s "$MEANT_STDOUT" | cut -d: -f1)\n[[ -n "$n" && "$n" -gt "$prev" ]] || exit 1\nprev=$n\n' % q(p)
    return out


GIT = '''git init -q -b main
c() { GIT_AUTHOR_DATE="2026-03-$1T10:00:00+0000" GIT_COMMITTER_DATE="2026-03-$1T10:00:00+0000" git commit -q -m "$2"; }
'''


def C(cat, request, setup, ref, check, kind, wrong, alt):
    CASES.append(dict(category=cat, request=request, setup=setup, reference=ref,
                      check=check + "exit 0\n", kind=kind, wrong=wrong, alt=alt))
