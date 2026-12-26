"""Shared helpers for the pwriter case generator."""

import json
import os
import shlex

q = shlex.quote

DEFAULT_MTIME = "202609011200"

VOCAB = (
    "the river town was quiet when morning came and nobody spoke about harvest "
    "letters from distant cousins arrived late every winter while old lamps burned "
    "through long evenings beside garden walls where children counted small stones"
).split()

CASES = []


def W(count, seed=0):
    """Return filler text with exactly `count` words, about eleven to a line."""
    words = [VOCAB[(i * 7 + seed * 13 + i // 5) % len(VOCAB)] for i in range(count)]
    lines = [" ".join(words[i:i + 11]) for i in range(0, count, 11)]
    return "\n".join(lines) + "\n"


def P(path):
    """Turn a short case path into one relative to HOME. Plain paths live in work/."""
    return path[2:] if path.startswith("~/") else "work/" + path


def stamp(value):
    """Return the touch -t argument for a fixed stamp or a relative one such as -45d."""
    if value.startswith("-"):
        return '"$(date -v' + value + ' +%Y%m%d%H%M)"'
    return value


def setup_of(files, mt, extra):
    """Build the setup script: files, extra steps, fixed dates, then a snapshot."""
    lines = ['cd "$HOME" || exit 1']
    made = set()
    for path, content in files.items():
        home_path = P(path)
        if path.endswith("/"):
            lines.append(f"mkdir -p {q(home_path)}")
            continue
        folder = os.path.dirname(home_path)
        if folder not in made:
            lines.append(f"mkdir -p {q(folder)}")
            made.add(folder)
        if content is None:
            continue
        if isinstance(content, dict):
            lines.append(f"mkfile -n {content['sparse']} {q(home_path)}")
        elif isinstance(content, int):
            lines.append(f"head -c {content} /dev/zero > {q(home_path)}")
        elif isinstance(content, tuple):
            size, char = content
            lines.append(f"head -c {size} /dev/zero | tr '\\0' {q(char)} > {q(home_path)}")
        else:
            lines.append(f"printf '%s' {q(content)} > {q(home_path)}")
    if extra:
        lines.append(extra.strip())
    lines.append('cd "$HOME" || exit 1')
    lines.append(f"find . -not -path './.*' -exec touch -h -t {DEFAULT_MTIME} {{}} +")
    for path, value in (mt or {}).items():
        lines.append(f"touch -h -t {stamp(value)} {q(P(path).rstrip('/'))}")
    lines.append('mkdir -p .expected/orig && for d in *(N/); do cp -Rpc "$d" .expected/orig/ || exit 1; done')
    return "\n".join(lines) + "\n"


CHECK_HEAD = 'cd "$HOME" || exit 1\nO="$HOME/.expected/orig"\n'

UNCHANGED = 'for d in "$O"/*(N/); do diff -rq "$d" "${d:t}" >/dev/null 2>&1 || exit 1; done\n'


def same(files):
    """Map every file of the setup to itself: the tree when nothing changes."""
    return {p: p for p in files if not p.endswith("/")}


def tree(final):
    """Check the exact set of files under HOME, and that mapped files match their originals."""
    names = " ".join(q("./" + P(p)) for p in final)
    out = (
        "got=$(find . -type f -not -path './.*' -not -path './Library/*' -not -name .DS_Store | LC_ALL=C sort)\n"
        f"exp=$(printf '%s\\n' {names} | LC_ALL=C sort)\n"
        '[[ "$got" == "$exp" ]] || exit 1\n'
    )
    for new, old in final.items():
        if old is not None:
            out += f'cmp -s {q(P(new))} "$O"/{q(P(old))} || exit 1\n'
    return out


def has(*texts):
    """Check that each text appears somewhere in the command's output."""
    return "".join(f'grep -qF -- {q(t)} "$MEANT_STDOUT" || exit 1\n' for t in texts)


def lacks(*texts):
    """Check that none of the texts appear in the command's output."""
    return "".join(f'grep -qF -- {q(t)} "$MEANT_STDOUT" && exit 1\n' for t in texts)


def num(number):
    """Check that the number appears in the output as a whole number."""
    return f"grep -Eq '(^|[^0-9.,])'{number}'([^0-9]|$)' \"$MEANT_STDOUT\" || exit 1\n"


def nonum(number):
    """Check that the number does not appear in the output as a whole number."""
    return f"grep -Eq '(^|[^0-9.,])'{number}'([^0-9]|$)' \"$MEANT_STDOUT\" && exit 1\n"


def case(number, category, request, files, ref, check, kind, wrong, alt, mt=None, extra=""):
    """Record one case with its wrong and alternative answers."""
    body = CHECK_HEAD + check
    if kind == "reports":
        body += UNCHANGED
    body += "exit 0\n"
    CASES.append({
        "id": f"pwriter-{number:04d}",
        "category": category,
        "request": request,
        "setup": setup_of(files, mt, extra),
        "reference": ref,
        "check": body,
        "kind": kind,
        "_wrong": wrong,
        "_alt": alt,
    })


def write_all(job):
    """Write the case file plus the swapped copies used to test each check."""
    here = os.path.dirname(os.path.abspath(__file__))
    public = ("id", "category", "request", "setup", "reference", "check", "kind")
    with open(os.path.join(job, "cases/train/pwriter.jsonl"), "w") as out:
        for c in CASES:
            out.write(json.dumps({k: c[k] for k in public}) + "\n")
    for key in ("_wrong", "_alt"):
        with open(os.path.join(here, key[1:] + ".jsonl"), "w") as out:
            for c in CASES:
                row = {k: c[k] for k in public}
                row["reference"] = c[key]
                out.write(json.dumps(row) + "\n")
    print(len(CASES), "cases written")
