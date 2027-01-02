"""Shared helpers for the brewfiles case generator."""
import base64
import shlex
import subprocess
import tempfile
import os

CASES = []

q = shlex.quote

# Every setup ends by saving a copy of the work folder, so a check can compare
# files that must not change against it.
SNAP = 'cp -Rp "$HOME/work" "$HOME/.orig"'

# Helpers that every check starts with.
PRELUDE = r'''orig="$HOME/.orig"; src="$HOME/.src"
fail() { print -r -- "check: $*" >&2; exit 1 }
same() { local f; for f in "$@"; do cmp -s -- "$f" "$orig/$f" || fail "changed $f"; done }
gone() { local f; for f in "$@"; do [[ ! -e "$f" && ! -L "$f" ]] || fail "still there $f"; done }
eq() { [[ -f "$1" ]] && cmp -s -- "$1" "$2" || fail "differs $1" }
has() { local p; for p in "$@"; do grep -qF -- "$p" "$MEANT_STDOUT" || fail "missing $p"; done }
hasnt() { local p; for p in "$@"; do if grep -qF -- "$p" "$MEANT_STDOUT"; then fail "unexpected $p"; fi; done }
order() { local prev=0 n p; for p in "$@"; do n=$(grep -nF -- "$p" "$MEANT_STDOUT" | head -1 | cut -d: -f1); [[ -n "$n" && "$n" -gt "$prev" ]] || fail "order $p"; prev=$n; done }
paths() { sed -e 's|^\./||' -e 's|/$||' -e 's/[[:space:]]*$//' "$MEANT_STDOUT" | grep -v '^$' | sort }
both() { cat "$MEANT_STDOUT" "$MEANT_STDERR" > "$HOME/.both"; MEANT_STDOUT="$HOME/.both" }
want() { [[ "$(paths)" == "$(print -rl -- "$@" | sort)" ]] || fail "paths differ" }
'''


def gen(tag, n):
    """A zsh snippet that prints n deterministic lines that are unique to tag."""
    return ('for i in {1..%d}; do print -r -- "%s $i $(( (i * 7919) %% 10007 ))"; done'
            % (n, tag))


def w(path, tag, n):
    """Setup line: write n generated lines to path."""
    return '{ %s } > %s' % (gen(tag, n), q(path))


def f(path, text=None):
    """Setup line: write a one-line file whose content is unique to its path."""
    if text is None:
        text = 'content of ' + path
    return 'print -r -- %s > %s' % (q(text), q(path))


def mk(*dirs):
    return 'mkdir -p ' + ' '.join(q(d) for d in dirs)


def local(snippet):
    """Run a zsh snippet on this Mac and return its stdout bytes."""
    return subprocess.run(['/bin/zsh', '-fc', snippet], check=True,
                          capture_output=True).stdout


def blob(snippet, tool, path):
    """Setup line that writes `snippet`'s output, compressed by tool, to path.

    The compressed bytes are made here and embedded as base64, because the
    setup may use stock tools only.
    """
    data = local(snippet)
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'in')
        with open(p, 'wb') as fh:
            fh.write(data)
        args = {'zstd': ['/opt/homebrew/bin/zstd', '-19', '-q', '-c', p],
                'xz': ['/opt/homebrew/bin/xz', '-9', '-c', p],
                'lz4': ['/opt/homebrew/bin/lz4', '-9', '-q', '-c', p]}[tool]
        out = subprocess.run(args, check=True, capture_output=True).stdout
    b64 = base64.b64encode(out).decode()
    return "print -r -- %s | /usr/bin/base64 -D > %s" % (q(b64), q(path)), len(data)


def case(tool, named, level, request, setup, reference, check, kind,
         alt=(), wrong=(), group=None):
    """Add one case. alt and wrong are other commands used to prove the check."""
    if isinstance(setup, (list, tuple)):
        setup = '\n'.join(setup)
    if isinstance(check, (list, tuple)):
        check = '\n'.join(check)
    CASES.append(dict(tool=tool, named=named, level=level, request=request,
                      setup=setup + '\n' + SNAP, reference=reference,
                      check=PRELUDE + check + '\nexit 0', kind=kind,
                      alt=list(alt), wrong=list(wrong), group=group))
