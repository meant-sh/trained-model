"""Shared pieces for the measure case generator."""

SETUP_PRE = r'''mk() { mkdir -p "${1:h}" && head -c "$2" /dev/zero > "$1"; }
tx() { mkdir -p "${1:h}" && print -r -- "$2" > "$1"; }
lf() { mkdir -p "${1:h}" && seq 1 "$2" > "$1"; }
ago() { date -v-"$1" +%Y%m%d%H%M; }
'''

CHECK_PRE = r'''out="$MEANT_STDOUT"
has() { grep -Fq -- "$1" "$out"; }
hasnt() { ! grep -Fq -- "$1" "$out"; }
num() { grep -Eq "(^|[^0-9.,])$1([^0-9.,]|\$)" "$out"; }
re() { grep -Eiq -- "$1" "$out"; }
nore() { ! grep -Eiq -- "$1" "$out"; }
pair() { grep -E "(^|[^0-9.,])$1([^0-9.,]|\$)" "$out" | grep -Fq -- "$2"; }
sameline() { grep -F -- "$1" "$out" | grep -Fq -- "$2"; }
before() { local a b; a=$(grep -nF -- "$1" "$out" | head -1 | cut -d: -f1); b=$(grep -nF -- "$2" "$out" | head -1 | cut -d: -f1); [[ -n $a && -n $b && $a -lt $b ]]; }
lead() { has "$1" || return 1; local y; for y in "${@:2}"; do hasnt "$y" || before "$1" "$y" || return 1; done; return 0; }
yes() { grep -Eiq '(^|[^a-z])(yes|y|true)([^a-z]|$)' "$out" && ! grep -Eiq '(^|[^a-z])(no|false)([^a-z]|$)' "$out"; }
no() { grep -Eiq '(^|[^a-z])(no|false)([^a-z]|$)' "$out" && ! grep -Eiq '(^|[^a-z])(yes|true)([^a-z]|$)' "$out"; }
'''

cases = []


def size(b, bare_mb=False):
    """Return a check line that accepts the usual ways to print a size of b bytes."""
    alts = [str(b)]
    if b % 1024 == 0:
        alts.append(f"{b // 1024}(\\.0+)? ?[Kk]?")
        alts.append(str(b // 512))
    mib = b / 1048576
    if mib >= 1:
        if mib == int(mib):
            human = f"{int(mib)}(\\.0+)?"
        else:
            text = f"{mib:.1f}"
            assert float(text) == mib, b
            human = text.replace(".", "\\.") + "0*"
        alts.append(human + " ?[Mm]")
        if bare_mb:
            alts.append(human)
    return "re '(^|[^0-9.])(" + "|".join(alts) + ")([^0-9.]|$)'"


def C(cat, lvl, req, setup, ref, check, wrong, alt, skip=False):
    """Add one case. wrong must fail the check and alt must pass it."""
    cases.append(dict(cat=cat, lvl=lvl, req=req, setup=setup.strip("\n"), ref=ref, check=check.strip("\n"),
                      wrong=wrong, alt=alt, skip=skip))
