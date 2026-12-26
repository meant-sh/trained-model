"""Shared helpers for building the `data` training cases."""

import os
import re

CASES = []

PRE = r'''E="$HOME/.expected"
norm() { tr -d '\r' < "$1" | awk '{sub(/[ \t]+$/,""); a[NR]=$0} END{n=NR; while(n>0 && a[n]=="") n--; for(i=1;i<=n;i++) print a[i]}'; }
out() { norm "$MEANT_STDOUT"; }
setcanon() { sed -E -e 's/^[[:space:]]+//' -e 's/[[:space:]]+$//' -e 's/^\.\///' -e 's/,$//' -e 's/^"(.*)"$/\1/' | grep -v -E '^(\[|\])?$'; }
rowcanon() { sed -E -e 's/"//g' -e 's/[|,[:space:]]+/ /g' -e 's/^ //' -e 's/ $//' | grep -v -E '^[-+ ]*$'; }
csvdump() { local t; t=$(mktemp "$HOME/.tmp/csv.XXXXXX"); tr -d '\r' < "$1" > "$t"; sqlite3 -header :memory: ".import --csv '$t' t" 'select * from t' 2>/dev/null; }
'''


def sq(text):
    """Quote text for the shell with single quotes."""
    return "'" + text.replace("'", "'\\''") + "'"


def T(rows, sep=","):
    """Join rows of fields into delimited text."""
    return "".join(sep.join(str(f) for f in row) + "\n" for row in rows)


def mk(path, content):
    """Setup snippet that writes a file under the work folder."""
    assert content.endswith("\n"), path
    folder = os.path.dirname(path)
    pre = f"mkdir -p {sq(folder)}\n" if folder else ""
    return pre + f"cat > {sq(path)} <<'EOF_DATA'\n{content}EOF_DATA"


def exp(name, content):
    """Setup snippet that stores an expected result under $HOME/.expected."""
    assert content.endswith("\n"), name
    return f'mkdir -p "$HOME/.expected"\ncat > "$HOME/.expected/{name}" <<\'EOF_DATA\'\n{content}EOF_DATA'


def keep(*paths):
    """Setup snippet that records checksums of files that must not change."""
    names = " ".join(sq(p) for p in paths)
    return f'mkdir -p "$HOME/.expected"\nshasum -a 256 -- {names} > "$HOME/.expected/sums"'


def unchanged():
    return '( cd "$HOME/work" && shasum -a 256 -c --status "$E/sums" ) || exit 1'


def same(path, name, strip_quotes=False, tsv_quotes=False):
    extra = " | sed -E 's/^\"(.*)\"$/\\1/'" if strip_quotes else ""
    if tsv_quotes:
        # Accept a tab separated file whose fields are wrapped in double quotes.
        extra = " | sed -E -e 's/(^|\t)\"([^\"\t]*)\"/\\1\\2/g' -e 's/(^|\t)\"([^\"\t]*)\"/\\1\\2/g'"
    return f'[ -f {sq(path)} ] || exit 1\ndiff <(norm {sq(path)}{extra}) <(norm "$E/{name}") >/dev/null || exit 1'


def same_sorted(path, name):
    p = sq(path)
    return (
        f"[ -f {p} ] || exit 1\n"
        f'diff <(norm {p} | head -n 1) <(norm "$E/{name}" | head -n 1) >/dev/null || exit 1\n'
        f'diff <(norm {p} | tail -n +2 | LC_ALL=C sort) <(norm "$E/{name}" | tail -n +2 | LC_ALL=C sort) >/dev/null || exit 1'
    )


def csv_same(path, name):
    p = sq(path)
    return f'[ -s {p} ] || exit 1\ndiff <(csvdump {p}) <(csvdump "$E/{name}") >/dev/null || exit 1'


def json_same(path, name, filt="."):
    p = sq(path)
    return (
        f"[ -s {p} ] || exit 1\njq -e . {p} >/dev/null 2>&1 || exit 1\n"
        f'diff <(jq -S -c {sq(filt)} {p} 2>/dev/null) <(jq -S -c {sq(filt)} "$E/{name}") >/dev/null || exit 1'
    )


def numre(n):
    s = str(n)
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    if "." in s:
        body = re.escape(s) + "0*"
    else:
        body = re.escape(s) + r"(\.0+)?"
    return r"(^|[^0-9.])" + body + r"($|[^0-9.]|\.($|[^0-9]))"


def num(n):
    return f"out | grep -Eq -- {sq(numre(n))} || exit 1"


def maxlines(k):
    return f'[ "$(out | wc -l)" -le {k} ] || exit 1'


def minlines(k):
    return f'[ "$(out | wc -l)" -ge {k} ] || exit 1'


def has(text):
    return f"out | grep -Fq -- {sq(text)} || exit 1"


def hasnt(text):
    return f"out | grep -Fq -- {sq(text)} && exit 1"


def set_eq(lines):
    want = " ".join(sq(x) for x in lines)
    return f"diff <(out | setcanon | LC_ALL=C sort) <(printf '%s\\n' {want} | LC_ALL=C sort) >/dev/null || exit 1"


def seq_eq(lines):
    want = " ".join(sq(x) for x in lines)
    return f"diff <(out | setcanon) <(printf '%s\\n' {want}) >/dev/null || exit 1"


def rows_eq(lines, ordered=False, drop=()):
    want = " ".join(sq(x) for x in lines)
    srt = "" if ordered else " | LC_ALL=C sort"
    dropper = ""
    for d in drop:
        dropper += f" | grep -v -x -F -- \"$(printf '%s\\n' {sq(d)} | rowcanon)\""
    return f"diff <(out | rowcanon{dropper}{srt}) <(printf '%s\\n' {want} | rowcanon{srt}) >/dev/null || exit 1"


def first_nums(nums, ordered=False):
    want = " ".join(sq(str(x)) for x in nums)
    srt = "" if ordered else " | LC_ALL=C sort"
    return f"diff <(out | sed -nE 's/^[^0-9]*([0-9]+).*/\\1/p'{srt}) <(printf '%s\\n' {want}{srt}) >/dev/null || exit 1"


def pair(key, val):
    return f"out | grep -w -F -- {sq(key)} | grep -Eq -- {sq(numre(val))} || exit 1"


def words_seq(alternatives, expected):
    """The listed words must appear in the output in exactly this order."""
    alt = "|".join(alternatives)
    return f"[ \"$(out | grep -oE {sq(alt)} | tr '\\n' ' ')\" = {sq(' '.join(expected) + ' ')} ] || exit 1"


STAMP = 'find "$HOME/work" -exec touch -t 202503101200 {} +'


def case(cat, kind, level, request, setup, ref, check, wrong, alt):
    """Register one case. setup and check are lists of snippets."""
    assert kind in ("changes", "reports") and level in ("easy", "medium", "hard")
    setup = list(setup)
    # Stamp dates before the checksum snippet, which is last when present.
    idx = len(setup)
    for i, s in enumerate(setup):
        if "shasum -a 256" in s:
            idx = i
            break
    setup.insert(idx, STAMP)
    CASES.append(
        {
            "category": cat,
            "kind": kind,
            "level": level,
            "request": request,
            "setup": "\n".join(setup) + "\n",
            "reference": ref,
            "check": PRE + "\n".join(check) + "\nexit 0\n",
            "wrong": wrong,
            "alt": alt,
        }
    )
