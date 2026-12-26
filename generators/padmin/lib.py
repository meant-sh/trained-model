"""Shared helpers for the padmin case generator."""

import shlex

CASES = []

# Shell function used by checks: the command's stdout with blank lines dropped,
# surrounding whitespace trimmed and a leading ./ removed.
NORM = r"""norm() { sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//' -e 's|^\./||' "$MEANT_STDOUT" | grep -v '^$'; }
"""

SUMS = 'shasum -a 256 -c --status "$HOME/.expected/sums" || exit 1\n'


def q(text):
    """Quote one word for zsh."""
    return shlex.quote(text)


def C(category, request, setup, reference, check, kind, wrong, alt):
    """Add one case. wrong must fail the check, alt must pass it."""
    CASES.append(
        dict(
            category=category,
            request=request,
            setup=setup.strip() + "\n",
            reference=reference,
            check=NORM + check.strip() + "\nexit 0\n",
            kind=kind,
            wrong=wrong,
            alt=alt,
        )
    )


def L(path, *lines):
    """Setup snippet: write the given lines to path."""
    return "printf '%s\\n' " + " ".join(q(line) for line in lines) + " > " + q(path) + "\n"


def SNAP(*files):
    """Setup snippet: record checksums of files that must stay unchanged."""
    return 'mkdir -p "$HOME/.expected"\nshasum -a 256 -- ' + " ".join(q(f) for f in files) + ' > "$HOME/.expected/sums"\n'


def EDIT(path, before, after):
    """Return (setup, check) for a file that must go from before to after."""
    want = '"$HOME/.expected/' + path.replace("/", "_") + '"'
    folder = path.rsplit("/", 1)[0] if "/" in path else "."
    setup = 'mkdir -p "$HOME/.expected" ' + q(folder) + "\n" + L(path, *before)
    setup += "printf '%s\\n' " + " ".join(q(line) for line in after) + " > " + want + "\n"
    check = "cmp -s " + q(path) + " " + want + " || exit 1\n"
    return setup, check


def SET(*lines, strip=None):
    """Check snippet: stdout lines, as a set, equal the given lines."""
    extra = " | sed " + q("s|" + strip + "||") if strip else ""
    return (
        '[[ "$(norm' + extra + ' | LC_ALL=C sort)" == "$(printf \'%s\\n\' '
        + " ".join(q(line) for line in lines)
        + ' | LC_ALL=C sort)" ]] || exit 1\n'
    )


def EXACT(*lines):
    """Check snippet: stdout lines equal the given lines in order."""
    return '[[ "$(norm)" == "$(printf \'%s\\n\' ' + " ".join(q(line) for line in lines) + ')" ]] || exit 1\n'


def MODE(path, mode):
    """Check snippet: path has this octal mode."""
    return '[[ "$(stat -f %Lp ' + q(path) + ')" == ' + mode + " ]] || exit 1\n"


def AGO(spec, path):
    """Setup snippet: set mtime of path relative to now, spec like -45d or -3H."""
    return 'touch -t "$(date -v' + spec + ' +%Y%m%d%H%M)" ' + q(path) + "\n"


def ORDER(*names):
    """Check snippet: each name appears in stdout, on ascending line numbers."""
    out = "prev=0\nfor name in " + " ".join(q(n) for n in names) + "; do\n"
    out += '  line=$(grep -n -F -- "$name" "$MEANT_STDOUT" | head -1 | cut -d: -f1)\n'
    out += '  [[ -n "$line" && "$line" -gt "$prev" ]] || exit 1\n  prev=$line\ndone\n'
    return out
