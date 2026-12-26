"""Shared helpers for the compound case generator."""

import base64
import struct
import zlib

CASES = []

# Shell functions every check can use. O is the command's stdout file.
PRE = r'''O="$MEANT_STDOUT"
pos() { grep -n -F -- "$1" "$2" | head -1 | cut -d: -f1 }
inorder() { local f=$1 prev=0 p n; shift; for n in "$@"; do p=$(pos "$n" "$f"); [[ -n $p && $p -gt $prev ]] || return 1; prev=$p; done; return 0 }
linehas() { grep -F -- "$2" "$1" | grep -qw -- "$3" }
'''

KEEP = 'shasum -s -c "$HOME/.expected/keep.sha"'

GITINIT = 'git init -q -b main . && git config user.name "Sam Tester" && git config user.email sam@example.com'


def q(text):
    """Quote text for the shell."""
    return "'" + text.replace("'", "'\\''") + "'"


def snap(*files):
    """Setup line that records checksums of files that must stay unchanged."""
    return 'mkdir -p "$HOME/.expected" && shasum ' + " ".join(q(f) for f in files) + ' > "$HOME/.expected/keep.sha"'


def has(path, text):
    """Check line: the file holds exactly this text (trailing newlines ignored)."""
    return f'[[ -f {q(path)} && "$(<{q(path)})" == {q(text)} ]]'


def gone(path):
    """Check line: nothing exists at this path."""
    return f'! [[ -e {q(path)} || -L {q(path)} ]]'


def lst(folder, *names):
    """Check line: the folder holds exactly these entries."""
    want = "".join(n + "|" for n in sorted(names))
    return f'[[ "$(ls -A {folder} | LC_ALL=C sort | tr \'\\n\' \'|\')" == {q(want)} ]]'


def commit(message, day, extra=""):
    """Setup line: commit with a fixed date."""
    stamp = f"2026-03-{day:02d}T10:00:00+0000"
    return f'GIT_AUTHOR_DATE={stamp} GIT_COMMITTER_DATE={stamp} git commit -q {extra} -m {q(message)}'


def zeros(path, kilobytes):
    """Setup line: a file of exactly this many KiB."""
    return f'dd if=/dev/zero of={q(path)} bs=1024 count={kilobytes} 2>/dev/null'


def png(width, height, rgb):
    """Base64 of a small solid-colour PNG."""
    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)
    row = b"\x00" + bytes(rgb) * width
    raw = row * height
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    data += chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")
    return base64.b64encode(data).decode()


def S(*parts):
    """Join setup parts into one script that stops at the first failure."""
    return "set -e\n" + "\n".join(p.strip("\n") for p in parts) + "\n"


def K(*lines):
    """Join check lines. Each one must succeed."""
    return PRE + "\n".join("{ " + line + " } || exit 1" for line in lines) + "\nexit 0\n"


def C(category, kind, request, setup, reference, check, wrong, alt):
    """Add one case with a wrong answer and an alternative right answer."""
    CASES.append(dict(category=category, kind=kind, request=request, setup=setup,
                      reference=reference, check=check, wrong=wrong, alt=alt))
