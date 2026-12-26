"""Shared pieces for the terse case generator."""

SNAP = '\nmkdir -p "$HOME/.expected" && cp -Rp "$HOME/work" "$HOME/.expected/orig"\n'

GIT = r'''
ci() { GIT_AUTHOR_DATE="2024-03-$1T09:00:00" GIT_COMMITTER_DATE="2024-03-$1T09:00:00" git commit -q -m "$2"; }
git init -q -b main
'''

HEAD = '\nmkdir -p "$HOME/.expected" && git rev-parse HEAD > "$HOME/.expected/head"\n'

PRE = r'''
O="$HOME/.expected/orig"
out=$(<"$MEANT_STDOUT")
same() { local f; for f in "$@"; do cmp -s -- "$f" "$O/$f" || return 1; done; return 0 }
intact_except() {
  local f p skip
  for f in ${(f)"$(cd "$O" && find . -type f ! -path '*/.git/*' | sed 's|^\./||')"}; do
    skip=0
    for p in "$@"; do [[ $f == ${~p} ]] && skip=1; done
    (( skip )) && continue
    cmp -s -- "$f" "$O/$f" || return 1
  done
  return 0
}
has() { local s; for s in "$@"; do print -r -- "$out" | grep -qF -- "$s" || return 1; done; return 0 }
hasnt() { local s; for s in "$@"; do print -r -- "$out" | grep -qF -- "$s" && return 1; done; return 0 }
leads() {
  local first n s
  first=$(print -r -- "$out" | grep -nF -- "$1" | head -1 | cut -d: -f1)
  [[ -n $first ]] || return 1
  shift
  for s in "$@"; do
    n=$(print -r -- "$out" | grep -nF -- "$s" | head -1 | cut -d: -f1)
    [[ -z $n ]] || (( n > first )) || return 1
  done
  return 0
}
only_number() { [[ "$(print -r -- "$out" | tr -d '[:space:]')" == "$1" ]] }
number() { print -r -- "$out" | grep -qE "(^|[^0-9.])$1([^0-9.]|\$)" }
mode() { stat -f %Lp "$1" }
dims() { sips -g pixelWidth -g pixelHeight "$1" 2>/dev/null | awk '/pixel/{printf "%s ", $2}' }
out_is() { print -r -- "$out" | diff -b - "$HOME/.expected/out" > /dev/null }
want() { cmp -s -- "$1" "$HOME/.expected/want" }
H=""; [[ -f "$HOME/.expected/head" ]] && H=$(<"$HOME/.expected/head")
'''


def chk(*lines):
    """Build a check script where every line must succeed."""
    body = "\n".join("{ %s } || exit 1" % line for line in lines)
    return PRE + body + "\nexit 0\n"


def case(cat, req, setup, ref, check, kind, wrong, alt):
    """One case plus a wrong answer that must fail and another right answer that must pass."""
    return dict(category=cat, request=req, setup=setup.strip() + "\n", reference=ref,
                check=check, kind=kind, wrong=wrong, alt=alt)


def png_b64(width, height):
    """Base64 of a small solid-colour PNG, made here so setup needs no image tool to create one."""
    import base64
    import struct
    import zlib

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    rows = (b"\x00" + b"\x30\x80\xc0" * width) * height
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))
    return base64.b64encode(png).decode()


def png(name, width, height):
    """Setup line that writes a PNG of the given size."""
    return "print -r -- '%s' | base64 -d > '%s'\n" % (png_b64(width, height), name)


BUILD = '\nmkdir -p "$HOME/.build" "$HOME/.expected" && cd "$HOME/.build"\n'
BACK = '\ncd "$HOME/work" && rm -rf "$HOME/.build"\n'
E = 'mkdir -p "$HOME/.expected"\n'
