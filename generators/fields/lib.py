"""Helpers for building the fields cases: setup snippets, awk references and checks."""

CASES = []


def q(name):
    """Single-quote a file name for zsh."""
    return "'" + name.replace("'", "'\\''") + "'"


def setup_of(files, extra, targets):
    """Write each file with a quoted heredoc, run extra, then record checksums of everything but targets."""
    parts = []
    for name, content in files.items():
        if "/" in name:
            parts.append("mkdir -p " + q(name.rsplit("/", 1)[0]))
        parts.append("cat > " + q(name) + " <<'FIELDS_EOF'\n" + content.rstrip("\n") + "\nFIELDS_EOF")
    if extra:
        parts.append(extra)
    skip = "".join(" ! -name " + q(t) for t in targets)
    parts.append('mkdir -p "$HOME/.expected"')
    parts.append("find . -type f" + skip + ' -exec shasum -a 256 {} + > "$HOME/.expected/sums"')
    return "\n".join(parts) + "\n"


UNCHANGED = '[[ ! -s "$HOME/.expected/sums" ]] || shasum -a 256 -c -s "$HOME/.expected/sums" || exit 1\n'


def norm(line, sep, num):
    """Mirror of the check's normalisation, used to prepare expected lines."""
    import re
    line = line.replace('"', "").strip()
    if sep:
        line = re.sub(r"[,|\s]+", ",", line)
    if num:
        line = re.sub(r"\.0+(,|$)", r"\1", line)
    return line


def pipeline(sep, num, headers, sort):
    """The zsh pipeline that normalises the command's output."""
    p = "tr -d '\\r\"' < \"$MEANT_STDOUT\" | sed -E 's/^[[:space:]]+//;s/[[:space:]]+$//'"
    if sep:
        p += " | sed -E 's/[,|[:space:]]+/,/g'"
    if num:
        p += " | sed -E 's/\\.0+(,|$)/\\1/g'"
    p += " | grep -v '^$'"
    for h in headers:
        p += " | grep -vxF -e " + q(norm(h, sep, num))
    if sort:
        p += " | LC_ALL=C sort"
    return p


def lines(expected, sep=False, num=False, headers=(), sort=False):
    """Check that the output is exactly these lines, after normalising and dropping an optional header."""
    exp = [norm(e, sep, num) for e in expected]
    if sort:
        exp = sorted(exp)
    return ("exp=$(cat <<'FIELDS_EXP'\n" + "\n".join(exp) + "\nFIELDS_EXP\n)\n"
            "got=$(" + pipeline(sep, num, headers, sort) + ")\n"
            '[[ "$got" == "$exp" ]] || exit 1\n')


def pairs(mapping, headers=()):
    """Check key and value pairs in either order and any separator, one pair per line."""
    exp = sorted(",".join(sorted([norm(str(k), True, True), norm(str(v), True, True)])) for k, v in mapping.items())
    p = pipeline(True, True, headers, False)
    # The awk puts the two tokens of a line in string order so "3 west" and "west,3" compare equal.
    p += " | awk -F, 'NF==2{if(($1\"\")<($2\"\"))print $1\",\"$2;else print $2\",\"$1;next}{print}' | LC_ALL=C sort"
    return ("exp=$(cat <<'FIELDS_EXP'\n" + "\n".join(exp) + "\nFIELDS_EXP\n)\n"
            "got=$(" + p + ")\n"
            '[[ "$got" == "$exp" ]] || exit 1\n')


def number(n):
    """Check that the output is at most two lines and holds this number as a whole token."""
    s = str(n)
    if "." in s:
        pat = s.replace(".", "\\.") + "0*"
    else:
        pat = s + "(\\.0+)?"
    return ("o=$(tr -d '\\r' < \"$MEANT_STDOUT\")\n"
            '[[ $(print -r -- "$o" | grep -c .) -le 2 ]] || exit 1\n'
            "print -r -- \"$o\" | grep -Eq '(^|[^0-9.-])" + pat + "([^0-9.]|\\.?$)' || exit 1\n")


def file_is(name, content):
    """Check that a file holds exactly this text, ignoring carriage returns and trailing newlines."""
    return ("exp=$(cat <<'FIELDS_EXP'\n" + content.rstrip("\n") + "\nFIELDS_EXP\n)\n"
            "[[ -f " + q(name) + " ]] || exit 1\n"
            "[[ \"$(tr -d '\\r' < " + q(name) + ")\" == \"$exp\" ]] || exit 1\n")


def H(cols, keep=False, extra=""):
    """The awk header rule: find each named column's index on line 1. cols is [(var, name)]."""
    tail = (";print" if keep else "") + extra + ";next}"
    if len(cols) == 1:
        var, name = cols[0]
        return 'NR==1{for(i=1;i<=NF;i++)if($i=="%s")%s=i%s' % (name, var, tail)
    tests = ";".join('if($i=="%s")%s=i' % (name, var) for var, name in cols)
    return "NR==1{for(i=1;i<=NF;i++){%s}%s" % (tests, tail)


def case(cat, request, files, ref, check, wrong, alt, kind="reports", targets=(), extra=""):
    """Add one case. wrong must fail the check and alt must pass it."""
    CASES.append({
        "category": cat, "request": request, "setup": setup_of(files, extra, targets),
        "reference": ref, "check": check + UNCHANGED, "kind": kind, "wrong": wrong, "alt": alt,
    })


def sq(sql, *imports, mode="csv", pre=()):
    """A sqlite3 command that imports CSV files as tables by header name. imports is (file, table)."""
    cmd = "sqlite3 :memory: -cmd '.mode %s'" % mode
    for p in pre:
        cmd += " -cmd '%s'" % p
    for f, t in imports:
        cmd += " -cmd '.import %s %s'" % (f, t)
    # SQL with a quoted string literal goes inside double quotes so the literal keeps its single quotes.
    if "'" in sql:
        return cmd + ' "' + sql + '"'
    return cmd + " '" + sql + "'"
