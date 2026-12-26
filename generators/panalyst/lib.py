"""Shared helpers for the panalyst case generator."""

CASES = []

# Appended to every setup: record checksums of every file in work (outside .git).
SNAP = r'''
mkdir -p "$HOME/.expected"
(cd "$HOME/work" && find . -type f ! -path './.git/*' -exec shasum {} + | sort -k2) > "$HOME/.expected/sums"
'''

# Prepended to every check.
PRE = r'''O=$MEANT_STDOUT
norm() { sed -e 's/[[:space:]]*$//' -e 's/^[[:space:]]*//' -e 's#^\./##' "$O" | grep -v '^$' }
has() { grep -qF -- "$1" "$O" }
hasnt() { ! grep -qF -- "$1" "$O" }
num() { grep -Eq -- "(^|[^0-9.])$1(\.0+)?([^0-9.]|\.?\$|\.[^0-9])" "$O" }
nlines() { [[ $(norm | wc -l) -eq $1 ]] }
lines_are() { [[ "$(norm | sort)" == "$(print -l -- "$@" | sort)" ]] }
seq_is() { [[ "$(norm)" == "$(print -l -- "$@")" ]] }
rank() { norm | sed -n "$1p" | grep -F -- "$2" | grep -Eq -- "(^|[^0-9.])$3([^0-9.]|\$)" }
sums() { (cd "$HOME/work" && find . -type f ! -path './.git/*' -exec shasum {} + | sort -k2) }
same_except() {
  local cur exp p
  cur=$(sums); exp=$(<"$HOME/.expected/sums")
  for p in "$@"; do
    cur=$(print -r -- "$cur" | awk -v p="$p" '{n=substr($0,43)} p ~ /\/$/ ? index(n,p)!=1 : n!=p')
    exp=$(print -r -- "$exp" | awk -v p="$p" '{n=substr($0,43)} p ~ /\/$/ ? index(n,p)!=1 : n!=p')
  done
  [[ "$cur" == "$exp" ]]
}
pair() { grep -F -- "$1" "$O" | grep -Eq -- "(^|[^0-9.])$2(\\.0+)?([^0-9.]|\$)" }
out_is() { [[ "$(<$O)" == "$(<"$HOME/.expected/$1")" ]] }
base_are() { [[ "$(norm | sed 's#.*/##' | sort)" == "$(print -l -- "$@" | sort)" ]] }
is() { [[ "$(<"$1")" == "$(<"$HOME/.expected/$2")" ]] }
'''

_n = [0]


def f(path, content, base=""):
    """Shell that writes content (newline-terminated) to path, creating its folder."""
    if not content.endswith("\n"):
        content += "\n"
    _n[0] += 1
    tag = f"EOF_{_n[0]}"
    d = path.rsplit("/", 1)[0] if "/" in path else ""
    out = f"mkdir -p '{d}'\n" if d else ""
    return out + f"cat > '{path}' <<'{tag}'\n{content}{tag}\n"


def exp(name, content):
    """Shell that stores expected content under $HOME/.expected/name."""
    if not content.endswith("\n"):
        content += "\n"
    _n[0] += 1
    tag = f"EOF_{_n[0]}"
    return f'mkdir -p "$HOME/.expected"\ncat > "$HOME/.expected/{name}" <<\'{tag}\'\n{content}{tag}\n'


def csv(header, rows):
    return header + "\n" + "\n".join(rows) + "\n"


def case(cat, request, setup, reference, check, kind, wrong, alt):
    CASES.append(dict(category=cat, request=request, setup=setup.strip("\n") + "\n" + SNAP,
                      reference=reference, check=PRE + check.strip("\n") + "\n", kind=kind,
                      wrong=wrong, alt=alt))


# The one fixed form for looking a column up by header name.
H = 'NR==1{for(i=1;i<=NF;i++)c[$i]=i;next}'
HP = 'NR==1{for(i=1;i<=NF;i++)c[$i]=i;print;next}'

GITENV = "export GIT_AUTHOR_DATE='2024-03-04T10:00:00' GIT_COMMITTER_DATE='2024-03-04T10:00:00'\n"


def commit(msg, date, extra=""):
    return f"GIT_AUTHOR_DATE='{date}' GIT_COMMITTER_DATE='{date}' git commit -q {extra} -m '{msg}'\n"
