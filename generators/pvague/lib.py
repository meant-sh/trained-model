"""Shared helpers for the pvague case generator."""

CASES = []

#: Check prelude for report cases: has/hasnt look for a fixed string in the command's output.
R = 'has() { grep -qF -- "$1" "$MEANT_STDOUT" }\nhasnt() { ! grep -qF -- "$1" "$MEANT_STDOUT" }\n'

#: Check line that verifies the checksums recorded by keep().
KEPT = 'shasum -s -c "$HOME/.expected/keep" || exit 1\n'

#: Setup prelude for git cases: a repo on main and c DATE MESSAGE to commit with fixed dates.
GIT = 'git init -q -b main .\nc() { GIT_AUTHOR_DATE="$1" GIT_COMMITTER_DATE="$1" git commit -q -m "$2" }\n'

#: Setup prelude for image cases: png WIDTH HEIGHT FILE writes a PNG of that size.
PNG = ('png() { print -n "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==" '
       '| base64 -D > "$3" && sips -z "$2" "$1" "$3" >/dev/null 2>&1 }\n')


def q(name):
    """Quote a file name for zsh."""
    return "'" + name.replace("'", "'\\''") + "'"


def keep(*files):
    """Setup lines that record checksums of files the command must leave alone."""
    return 'mkdir -p "$HOME/.expected"\nshasum ' + " ".join(q(f) for f in files) + ' > "$HOME/.expected/keep"\n'


def num(n):
    """Check expression: the output has n as a number on its own."""
    return "grep -Eq '(^|[^0-9.])" + str(n).replace(".", "\\.") + "([^0-9]|$)' \"$MEANT_STDOUT\""


def case(category, request, setup, reference, check, kind, wrong, alt):
    """Add one case with a wrong answer that must fail and another right answer that must pass."""
    CASES.append(dict(category=category, request=request, setup=setup, reference=reference,
                      check=check, kind=kind, wrong=wrong, alt=alt))
