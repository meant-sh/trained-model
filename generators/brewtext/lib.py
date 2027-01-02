"""Helpers shared by the brewtext case generator.

Every helper returns zsh text. The setup text uses stock macOS tools only,
because it also runs on a Mac that has no Homebrew tools.
"""
import base64
import hashlib
import os

CASES = []
META = {}
WRONG = {}
ALT = {}


def q(text):
    """Quote text for zsh with single quotes."""
    return "'" + text.replace("'", "'\\''") + "'"


def to_bytes(content):
    return content if isinstance(content, bytes) else content.encode("utf-8")


def plain_enough(content):
    """True when a quoted here-document can hold the content unchanged."""
    if isinstance(content, bytes):
        return False
    if not content.endswith("\n") or "\r" in content:
        return False
    return "BT_EOF" not in content


def write_file(path, content):
    """Write one file, through a here-document when the text allows it."""
    lines = []
    folder = os.path.dirname(path)
    if folder:
        lines.append("mkdir -p %s" % q(folder))
    if plain_enough(content):
        lines.append("cat > %s <<'BT_EOF'\n%sBT_EOF" % (q(path), content))
    else:
        encoded = base64.b64encode(to_bytes(content)).decode()
        lines.append("/usr/bin/base64 -D <<< %s > %s" % (q(encoded), q(path)))
    return "\n".join(lines)


def build(files, stamp="202403101200"):
    """Write every file in the dict and give each the same fixed date."""
    parts = [write_file(path, content) for path, content in files.items()]
    if files:
        parts.append("touch -t %s %s" % (stamp, " ".join(q(p) for p in files)))
    return "\n".join(parts) + "\n"


def sha(content):
    return hashlib.sha256(to_bytes(content)).hexdigest()


def same(path, content):
    """Fail the check unless the file holds exactly this content."""
    return "[[ \"$(shasum -a 256 < %s 2>/dev/null | cut -d' ' -f1)\" == %s ]] || exit 1" % (
        q(path),
        sha(content),
    )


def keep(files, *paths):
    """Fail the check if any of these setup files changed."""
    return "\n".join(same(p, files[p]) for p in paths)


# Strips ANSI colour codes and a leading ./ from the command's output.
# The sed pattern matches ESC [ digits-or-semicolons letter.
OUT = (
    "out=$(sed -E $'s/\\x1b\\\\[[0-9;?]*[A-Za-z]//g' \"$MEANT_STDOUT\" | sed 's|^\\./||')"
)
# The same, with the error output added after the standard output.
OUT_BOTH = (
    "out=$(cat \"$MEANT_STDOUT\" \"$MEANT_STDERR\" | sed -E $'s/\\x1b\\\\[[0-9;?]*[A-Za-z]//g')"
)


def has(text, var="out"):
    return 'print -r -- "$%s" | grep -qF -- %s || exit 1' % (var, q(text))


def hasnt(text, var="out"):
    return 'print -r -- "$%s" | grep -qF -- %s && exit 1' % (var, q(text))


def rx(pattern, var="out"):
    return 'print -r -- "$%s" | grep -qE -- %s || exit 1' % (var, q(pattern))


def norx(pattern, var="out"):
    return 'print -r -- "$%s" | grep -qE -- %s && exit 1' % (var, q(pattern))


def seteq(lines, var="out"):
    """The output lines, sorted and without blanks, equal this set."""
    want = " ".join(q(l) for l in lines)
    return (
        "want=$(printf '%%s\\n' %s | LC_ALL=C sort)\n"
        "got=$(print -r -- \"$%s\" | sed -e 's/[[:space:]]*$//' | grep -v '^$' | LC_ALL=C sort -u)\n"
        '[[ "$got" == "$want" ]] || exit 1' % (want, var)
    )


def only_files(names):
    """The folder holds exactly these entries, so no stray backup was left."""
    return "[[ \"$(ls -A | LC_ALL=C sort | tr '\\n' '|')\" == %s ]] || exit 1" % q(
        "".join(n + "|" for n in sorted(names))
    )


def check(*lines):
    return "\n".join(lines) + "\nexit 0\n"


def case(tool, named, level, request, setup, reference, chk, kind, wrong=None, alt=None, group=None):
    """Add one case. tool, named, level and group are kept for the report only."""
    number = len(CASES) + 1
    ident = "bt-%04d" % number
    CASES.append(
        {
            "id": ident,
            "category": "brewtext",
            "request": request,
            "setup": setup,
            "reference": reference,
            "check": chk,
            "kind": kind,
            "needs": ["homebrew"],
        }
    )
    META[ident] = {"tool": tool, "named": named, "level": level, "group": group}
    if wrong:
        WRONG[ident] = wrong
    if alt:
        ALT[ident] = alt
    return ident
