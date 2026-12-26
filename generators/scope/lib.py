"""Helpers for building the scope training cases.

Each case builds a folder, snapshots it to $HOME/.expected/tree, then applies
hand-written literal operations to the snapshot. The check compares the work
folder with that snapshot, so any command with the right effect passes.
"""

import os
import shlex

q = shlex.quote

CASES = []

TREE = 'diff -r . "$HOME/.expected/tree" >/dev/null 2>&1 || exit 1'
_STAT = "find . -exec stat -f '%Sp %N' {} + 2>/dev/null"
PERM = (
    f'diff <({_STAT} | sort) <(cd "$HOME/.expected/tree" && {_STAT} | sort) >/dev/null 2>&1 || exit 1\n' + TREE
)
# Owner bits only: keeps "chmod +x" and "chmod u+x" both right.
PERMU = (
    f'diff <({_STAT} | cut -c1-4,11- | sort) <(cd "$HOME/.expected/tree" && {_STAT} | cut -c1-4,11- | sort) >/dev/null 2>&1 || exit 1\n'
    + TREE
)


def names(items):
    return " ".join(q(i) for i in items)


def lines(*items):
    """Stdout must be exactly this set of paths, one per line, ./ prefix optional."""
    return (
        "diff <(sed -e 's|^\\./||' -e 's|/$||' \"$MEANT_STDOUT\" | grep -v '^$' | sort) "
        f"<(print -l -- {names(items)} | sort) >/dev/null 2>&1 || exit 1\n" + TREE
    )


def num(n):
    """Stdout must hold the number n and no other number."""
    return f"[[ \"$(grep -Eo '[0-9]+' \"$MEANT_STDOUT\" | sort -u | tr '\\n' ' ')\" == \"{n} \" ]] || exit 1\n" + TREE


def size(regex, tail_only=True):
    """The last non-empty line of stdout must show the size in one of the accepted forms."""
    return f"grep -v '^$' \"$MEANT_STDOUT\" | tail -1 | grep -Eq '(^|[^0-9.])({regex})([^0-9.]|$)' || exit 1\n" + TREE


def mib(n):
    """Accepted spellings of n MiB: human, kilobytes, 512-byte blocks, bytes."""
    return f"{n}\\.0 ?Mi?B?|{n} ?Mi?B?|{n * 1024}|{n * 2048}|{n * 1048576}"


def has(*items):
    return "\n".join(f"grep -qF -- {q(i)} \"$MEANT_STDOUT\" || exit 1" for i in items)


def lacks(*items):
    return "\n".join(f"grep -qF -- {q(i)} \"$MEANT_STDOUT\" && exit 1" for i in items)


def staged(*items):
    return (
        f"diff <(git diff --cached --name-only | sort) <(print -l -- {names(items)} | sort) >/dev/null 2>&1 || exit 1\n"
        '[[ "$(git rev-list --count HEAD)" == 1 ]] || exit 1\n'
        'diff <(git status --porcelain -uall | cut -c4- | sort) "$HOME/.expected/status" >/dev/null 2>&1 || exit 1'
    )


def archive(lister, name, strip, *items):
    """The archive must hold exactly these files. Folder entries are ignored."""
    return (
        f"[[ -f {q(name)} ]] || exit 1\n"
        f"diff <({lister} {q(name)} | grep -v '/$' | sed -e 's|^\\./||' -e 's|^{strip}||' | sort) "
        f"<(print -l -- {names(items)} | sort) >/dev/null 2>&1 || exit 1\n"
        f'diff -r -x {q(name)} . "$HOME/.expected/tree" >/dev/null 2>&1 || exit 1'
    )


def zipped(name, *items, strip=""):
    return archive("zipinfo -1", name, strip, *items)


def tarred(name, *items, strip=""):
    return archive("tar -tzf", name, strip, *items)


def files_sh(files):
    out, made = [], set()
    for f in files:
        if isinstance(f, str):
            if f.endswith("/"):
                out.append(f"mkdir -p {q(f)}")
                continue
            path, content = f, f"contents of {f}\n"
        else:
            path, content = f
        d = os.path.dirname(path)
        if d and d not in made:
            made.add(d)
            out.append(f"mkdir -p {q(d)}")
        out.append(f"printf '%s' {q(content)} > {q(path)}")
    return "\n".join(out)


def big(path, mib_count):
    """Shell to make a file of exactly mib_count MiB."""
    d = os.path.dirname(path)
    pre = f"mkdir -p {q(d)} && " if d else ""
    return f"{pre}dd if=/dev/zero of={q(path)} bs=1048576 count={mib_count} 2>/dev/null"


SNAP = (
    "find . -exec touch -h -t 202601150900 {} +\n"
    'mkdir -p "$HOME/.expected"\n'
    'cp -Rp . "$HOME/.expected/tree"\n'
    'cd "$HOME/.expected/tree"'
)

GITENV = "export GIT_AUTHOR_DATE='2026-01-15T09:00:00' GIT_COMMITTER_DATE='2026-01-15T09:00:00'"


def case(cat, kind, request, files, ref, wrong, alt, exp="", extra="", check=None, snap=True, level="m"):
    """Add one case. wrong and alt are commands tried through the validator, not shipped."""
    parts = [files_sh(files)]
    if extra:
        parts.append(extra.strip())
    if snap:
        parts.append(SNAP)
    if exp:
        parts.append(exp.strip())
    if check is None:
        check = TREE
    CASES.append(
        {
            "category": cat,
            "kind": kind,
            "request": request,
            "setup": "\n".join(p for p in parts if p) + "\n",
            "reference": ref,
            "check": check.strip() + "\nexit 0\n",
            "wrong": [wrong] if isinstance(wrong, str) else list(wrong),
            "alt": [alt] if isinstance(alt, str) else list(alt),
            "level": level,
        }
    )
