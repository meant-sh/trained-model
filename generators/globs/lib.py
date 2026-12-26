"""Shared helpers for the globs case generator.

A case is described by its starting files and the files expected afterwards.
The check compares an md5 listing of everything under $HOME with the expected
listing, so any file a command touched by mistake makes the check fail.
"""

import hashlib
import os
import shlex

CASES = []

GIT = "git init -q -b main && git config user.name 'Sam Tester' && git config user.email sam@example.com"


def q(text):
    """Quote a string for zsh."""
    return shlex.quote(text)


def content(path):
    """Default content of a file: unique per path."""
    return f"data:{path}\n"


def F(*names, **_unused):
    """Build a starting state: each name gets its default content."""
    return {name: content(name) for name in names}


def shell_path(path):
    """Shell word for a state path. '~/x' is under HOME, anything else under work."""
    if path.startswith("~/"):
        return '"$HOME"/' + q(path[2:])
    return q("./" + path)


def home_path(path):
    """Path relative to HOME, as find prints it from there."""
    return "./" + (path[2:] if path.startswith("~/") else "work/" + path)


def gone(state, *paths):
    """State with the given files removed."""
    state = dict(state)
    for path in paths:
        del state[path]
    return state


def ren(state, old, new):
    """State with one file renamed."""
    state = dict(state)
    state[new] = state.pop(old)
    return state


def dup(state, old, new):
    """State with one file copied to a new path."""
    state = dict(state)
    state[new] = state[old]
    return state


def into(state, folder, *paths):
    """State with the given files moved into folder, keeping their base names."""
    for path in paths:
        state = ren(state, path, folder + "/" + os.path.basename(path))
    return state


def copied(state, folder, *paths):
    """State with the given files copied into folder, keeping their base names."""
    for path in paths:
        state = dup(state, path, folder + "/" + os.path.basename(path))
    return state


def commit(message, day, author=None):
    """A git commit command with fixed dates."""
    stamp = f"2025-02-{day:02d}T10:00:00+0000"
    extra = f" --author={q(author)}" if author else ""
    return f"GIT_AUTHOR_DATE={stamp} GIT_COMMITTER_DATE={stamp} git commit -q -m {q(message)}{extra}"


def write_files(files):
    """Shell lines that create the given files."""
    lines = []
    for path, text in files.items():
        folder = os.path.dirname(path)
        if folder:
            lines.append(f"mkdir -p -- {shell_path(folder)}")
        lines.append(f"print -rn -- {q(text)} > {shell_path(path)}")
    return lines


def state_check(state, ignore):
    """Shell that fails unless the files under HOME are exactly the expected ones."""
    listing = sorted(
        (f"{hashlib.md5(text.encode()).hexdigest()} {home_path(path)}" for path, text in state.items() if "/.git/" not in path),
        key=lambda line: line.encode(),
    )
    skips = "".join(f" ! -path {q(pattern)}" for pattern in ["./.tmp/*", "*/.git/*"] + ignore)
    return "\n".join(
        [
            'cd "$HOME" || exit 1',
            f"actual=$(find . -type f{skips} -exec md5 -r {{}} + | LC_ALL=C sort)",
            "expected=$(cat <<'EOF_STATE'",
            *listing,
            "EOF_STATE",
            ")",
            '[[ "$actual" == "$expected" ]] || exit 1',
            'cd "$HOME/work" || exit 1',
        ]
    )


def staged(*names):
    """Condition: exactly these paths are staged."""
    want = "\n".join(sorted(names))
    return f'[[ "$(git diff --cached --name-only | LC_ALL=C sort)" == {q(want)} ]]'


def listing(command, has=(), hasnt=()):
    """Conditions on the output of an archive listing command."""
    conds = [f"l=$({command})"]
    conds += [f'print -r -- "$l" | grep -qF -- {q(word)}' for word in has]
    conds += [f'! print -r -- "$l" | grep -qF -- {q(word)}' for word in hasnt]
    return conds


def C(cat, request, files, ref, wrong, alt, expect=None, dirs=(), pre="", later=None, pre2="",
      conds=(), has=(), hasnt=(), num=None, exact=None, ignore=(), kind=None):
    """Add one case.

    files: starting files. later: files written after `pre` (for git work in progress).
    expect: files expected afterwards (default: unchanged). conds: shell
    conditions that must hold. has/hasnt: fixed strings that must or must not be
    in stdout. num: stdout must be this number. exact: stdout must be this text.
    """
    later = later or {}
    start = {**files, **later}
    reports = bool(has or hasnt or num is not None or exact is not None)
    if kind is None:
        kind = "reports" if reports and expect is None else "changes"
    for word in hasnt:
        for good in has:
            assert word not in good, (request, word, good)
    setup = ["set -e"] + [f"mkdir -p -- {shell_path(d)}" for d in dirs] + write_files(files)
    if pre:
        setup.append(pre)
    setup += write_files(later)
    if pre2:
        setup.append(pre2)
    check = [state_check(start if expect is None else expect, list(ignore))]
    conds = list(conds)
    conds += [f'grep -qF -- {q(word)} "$MEANT_STDOUT"' for word in has]
    conds += [f'! grep -qF -- {q(word)} "$MEANT_STDOUT"' for word in hasnt]
    if num is not None:
        conds.append(f'''[[ "$(tr -d '[:space:]' < "$MEANT_STDOUT")" == {num} ]]''')
    if exact is not None:
        conds.append(f'[[ "$(cat "$MEANT_STDOUT")" == {q(exact)} ]]')
    check += [f"{cond} || exit 1" for cond in conds]
    check.append("exit 0")
    assert conds or expect is not None, request
    CASES.append(
        {
            "category": cat,
            "request": request,
            "setup": "\n".join(setup),
            "reference": ref,
            "check": "\n".join(check),
            "kind": kind,
            "_wrong": wrong,
            "_alt": alt,
        }
    )
