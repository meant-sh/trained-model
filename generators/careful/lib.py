"""Shared helpers for the `careful` training cases.

Each batch module calls `c(...)` once per case. `build.py` collects them,
numbers them, and writes the case file plus two test copies (one with a
plausible wrong answer as the reference, one with an alternative right answer).
"""

CASES = []

# Setup helpers. snap records a checksum for each file so the check can prove
# the file survived. rec stores one named value (a commit hash, for example).
# ${f//\//__} replaces every "/" in the path with "__" to make a flat file name.
SETUP_PRE = r'''E="$HOME/.expected"; mkdir -p "$E"
snap() { local f; for f in "$@"; do shasum < "$f" > "$E/${f//\//__}" || return 1; done }
rec() { print -r -- "$2" > "$E/$1" }
'''

# Check helpers.
# same FILE...      each file still has the content it had at setup
# matches NEW OLD   NEW now has the content OLD had at setup
# was NAME VALUE    VALUE equals what setup stored with rec
# gone PATH...      none of the paths exist, not even as a dangling link
# rrev REMOTE REF   hash of REF in the bare repo $HOME/remotes/REMOTE.git
CHECK_PRE = r'''E="$HOME/.expected"
same() { local f; for f in "$@"; do [[ -f "$f" && "$(shasum < "$f")" == "$(<"$E/${f//\//__}")" ]] || return 1; done }
matches() { [[ -f "$1" && "$(shasum < "$1")" == "$(<"$E/${2//\//__}")" ]] }
was() { [[ "$2" == "$(<"$E/$1")" ]] }
gone() { local f; for f in "$@"; do [[ ! -e "$f" && ! -L "$f" ]] || return 1; done }
rrev() { git --git-dir="$HOME/remotes/$1.git" rev-parse -q --verify "$2" }
'''

# Git setup helpers. ci commits everything with a fixed date that moves one
# minute forward per commit. The exported dates cover stashes and merges.
GIT_PRE = r'''N=0
export GIT_AUTHOR_DATE='2026-02-03T09:00:00' GIT_COMMITTER_DATE='2026-02-03T09:00:00'
ci() { N=$((N+1)); local d="2026-02-03T10:$(printf %02d $N):00"; git add -A && GIT_AUTHOR_DATE="$d" GIT_COMMITTER_DATE="$d" git commit -q -m "$1" }
remote() { mkdir -p "$HOME/remotes" && git init -q --bare -b main "$HOME/remotes/$1.git" && git remote add "$1" "$HOME/remotes/$1.git" }
git init -q -b main .
'''

# A 1x1 PNG. Setup scales it with sips to get an image of a known size.
PNG = "print -n 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==' | base64 -D"


def lines_to_check(text):
    """Turn each non-empty line into `line || exit 1`."""
    out = []
    for line in text.strip().splitlines():
        line = line.strip()
        if line:
            out.append(line + " || exit 1")
    return "\n".join(out) + "\nexit 0\n"


def c(cat, request, setup, ref, check, wrong, alt, kind="changes", git=False):
    """Record one case with its wrong and alternative answers."""
    CASES.append(
        {
            "category": cat,
            "request": request,
            "setup": SETUP_PRE + (GIT_PRE if git else "") + setup.strip() + "\n",
            "reference": ref,
            "check": CHECK_PRE + lines_to_check(check),
            "kind": kind,
            "wrong": wrong,
            "alt": alt,
        }
    )
