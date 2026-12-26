"""Shared helpers for the pdesign case generator."""
import base64, struct, zlib


def _png1():
    """Return the bytes of a 1x1 RGB PNG."""
    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)
    idat = zlib.compress(b"\x00\x7f\x90\xc0")
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")


PNG1 = base64.b64encode(_png1()).decode()

SETUP_PRE = r'''set -e
PNG1='%s'
mkpng() { mkdir -p "${1:h}"; print -rn -- "$PNG1" | base64 -D > "$1.t.png"; sips -z "$3" "$2" "$1.t.png" >/dev/null 2>&1; mv "$1.t.png" "$1" }
mkjpg() { mkpng "$1.s.png" "$2" "$3"; sips -s format jpeg "$1.s.png" --out "$1.t.jpg" >/dev/null 2>&1; rm "$1.s.png"; mv "$1.t.jpg" "$1" }
mktif() { mkpng "$1.s.png" "$2" "$3"; sips -s format tiff "$1.s.png" --out "$1.t.tiff" >/dev/null 2>&1; rm "$1.s.png"; mv "$1.t.tiff" "$1" }
mkheic() { mkpng "$1.s.png" "$2" "$3"; sips -s format heic "$1.s.png" --out "$1.t.heic" >/dev/null 2>&1; rm "$1.s.png"; mv "$1.t.heic" "$1" }
mk() { for f; do mkdir -p "${f:h}"; print -r -- "data $f" > "$f"; done }
sz() { mkdir -p "${1:h}"; head -c "$2" /dev/zero > "$1" }
keep() { mkdir -p "$HOME/.expected"; shasum "$@" > "$HOME/.expected/keep.sha" }
gc() { GIT_AUTHOR_DATE="$1" GIT_COMMITTER_DATE="$1" git commit -q -m "$2" }
''' % PNG1

CHECK_PRE = r'''out="$MEANT_STDOUT"
has() { for x; do grep -qF -- "$x" "$out" || exit 1; done }
hasnt() { for x; do grep -qF -- "$x" "$out" && exit 1; done; return 0 }
ex() { for x; do [[ -e "$x" ]] || exit 1; done }
nex() { for x; do [[ -e "$x" || -L "$x" ]] && exit 1; done; return 0 }
same() { (cd "$HOME/work" && shasum -c "$HOME/.expected/keep.sha" >/dev/null 2>&1) || exit 1 }
named() { ls -A "$1" | grep -qxF -- "$2" || exit 1 }
dims() { sips -g pixelWidth -g pixelHeight "$1" 2>/dev/null | awk '/pixelWidth/{w=$2} /pixelHeight/{h=$2} END{print w " " h}' }
dim() { [[ "$(dims "$1")" == "$2 $3" ]] || exit 1 }
fmt() { [[ "$(sips -g format "$1" 2>/dev/null | awk '/format/{print $2}')" == "$2" ]] || exit 1 }
is() { [[ "$(cat "$1" 2>/dev/null)" == "$2" ]] || exit 1 }
nlines() { [[ "$(grep -c . "$out")" -eq "$1" ]] || exit 1 }
first() { grep -v '^total' "$out" | grep -m1 . | grep -qF -- "$1" || exit 1 }
before() { a=$(grep -nF -- "$1" "$out" | head -1 | cut -d: -f1); b=$(grep -nF -- "$2" "$out" | head -1 | cut -d: -f1); [[ -n "$a" && -n "$b" && "$a" -lt "$b" ]] || exit 1 }
zhas() { z="$1"; shift; for x; do unzip -Z1 "$z" 2>/dev/null | grep -qxF -- "$x" || exit 1; done }
znot() { z="$1"; shift; for x; do unzip -Z1 "$z" 2>/dev/null | grep -qF -- "$x" && exit 1; done; return 0 }
pair() { grep -Eq "^[[:space:]]*$1[[:space:]]+\.?$2[[:space:]]*\$|^[[:space:]]*\.?$2[:,[:space:]]+$1[[:space:]]*\$" "$out" || exit 1 }
'''

CASES = []


def C(cat, level, req, setup, ref, check, kind, wrong, alt):
    """Register one case. wrong must fail the check, alt must pass it."""
    CASES.append(dict(category=cat, level=level, request=req, setup=SETUP_PRE + setup.strip() + "\n",
                      reference=ref, check=CHECK_PRE + check.strip() + "\nexit 0\n", kind=kind,
                      wrong=wrong, alt=alt))
