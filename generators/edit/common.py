"""Shared helpers for building the `edit` training cases."""
import os
import re

CASES = []
SAFE = re.compile(r"^[A-Za-z0-9_./:=@%+,-]+$")
STAMP = "find . -exec touch -h -t 202601150900 {} +\n"


def q(text):
    """Quote a string for zsh, using $'...' so newlines, tabs and CRs survive."""
    if SAFE.fullmatch(text):
        return text
    body = text.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n")
    body = body.replace("\t", "\\t").replace("\r", "\\r")
    return "$'" + body + "'"


def write(path, content, base=""):
    """Return a setup line that writes one file with exact contents."""
    full = base + path
    folder = os.path.dirname(path)
    line = ""
    if folder:
        line = f"mkdir -p {dq(base + folder)} && "
    return line + f"printf '%s' {q(content)} > {dq(full)}\n"


def dq(path):
    """Quote a path that may start with $HOME."""
    if path.startswith("$HOME"):
        return '"' + path + '"'
    return q(path)


def changes(cat, request, files, ref, wrong, alt, expect=None, absent=(), setup="", check="", skip=()):
    """Add a case that edits files. `expect` maps path to its content afterwards."""
    expect = expect or {}
    script = "".join(write(p, c) for p, c in files.items()) + setup + STAMP
    script += 'mkdir -p "$HOME/.expected" && cp -Rp . "$HOME/.expected/work"\n'
    script += "".join(write(p, c, "$HOME/.expected/work/") for p, c in expect.items())
    names = [p for p in list(files) + [p for p in expect if p not in files] if p not in skip]
    for p, c in expect.items():
        assert files.get(p) != c, (request, p)
    body = ""
    if names:
        body += "for f in " + " ".join(q(n) for n in names) + "; do\n"
        body += '  cmp -s -- "$f" "$HOME/.expected/work/$f" || exit 1\ndone\n'
    for p in absent:
        body += f"[[ ! -e {q(p)} ]] || exit 1\n"
    body += check + "exit 0\n"
    add(cat, "changes", request, script, ref, wrong, alt, body)


def reports(cat, request, files, ref, wrong, alt, has=(), hasnt=(), check="", setup=""):
    """Add a case that only prints. `has` and `hasnt` are fixed strings in stdout."""
    script = "".join(write(p, c) for p, c in files.items()) + setup + STAMP
    body = 'out="$MEANT_STDOUT"\n[[ -s "$out" ]] || exit 1\n'
    for s in has:
        body += f"grep -qF -- {q(s)} \"$out\" || exit 1\n"
    for s in hasnt:
        body += f"! grep -qF -- {q(s)} \"$out\" || exit 1\n"
    body += check + "exit 0\n"
    add(cat, "reports", request, script, ref, wrong, alt, body)


def add(cat, kind, request, setup, ref, wrong, alt, check):
    """Record one case with its wrong and alternative answers."""
    CASES.append({
        "id": "edit-%04d" % (len(CASES) + 1), "category": cat, "request": request,
        "setup": setup, "reference": ref, "check": check, "kind": kind,
        "_wrong": wrong, "_alt": alt,
    })


def lines(*items):
    """Join lines with a trailing newline."""
    return "\n".join(items) + "\n"
