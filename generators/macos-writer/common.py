import json, hashlib
CASES = []
BMP = r'''mkbmp() { perl -e 'my($w,$h,$f)=@ARGV; my $row=($w*3+3)&~3; open(F,">",$f) or die; binmode F; print F "BM",pack("VvvV",54+$row*$h,0,0,54),pack("VllvvVVllVV",40,$w,$h,1,24,0,$row*$h,2835,2835,0,0); for my $y(0..$h-1){my $r=""; for my $x(0..$w-1){$r.=pack("CCC",int($x*255/$w),int($y*255/$h),($x*7+$y*3)%256)} $r.="\0"x($row-$w*3); print F $r} close F' "$@"; }
mkimg() { mkbmp "$1" "$2" "$HOME/.src.bmp" && sips -s format "$3" "$HOME/.src.bmp" --out "$4" >/dev/null 2>&1; rm -f "$HOME/.src.bmp"; }
'''
WAV = r'''mkwav() { perl -e 'my($f,$n)=@ARGV; my $d=""; for my $i(0..$n-1){$d.=pack("s<",int(8000*sin($i*0.345)))} open(F,">",$f) or die; binmode F; print F "RIFF",pack("V",36+length($d)),"WAVEfmt ",pack("VvvVVvv",16,1,1,8000,16000,2,16),"data",pack("V",length($d)),$d; close F' "$@"; }
'''
# check-side helpers
DIM = r'''dim() { sips -g pixelWidth -g pixelHeight "$1" 2>/dev/null | awk '/pixel/{printf "%s ", $2}'; }
fmt() { sips -g format "$1" 2>/dev/null | awk '/format:/{print $2}'; }
same() { local t=$(mktemp -d); sips -s format bmp "$1" --out "$t/1.bmp" >/dev/null 2>&1 && sips -s format bmp "$2" --out "$t/2.bmp" >/dev/null 2>&1 && cmp -s "$t/1.bmp" "$t/2.bmp"; local r=$?; rm -rf "$t"; return $r; }
'''
ZL = r'''zl() { unzip -Z1 "$1" 2>/dev/null | sed 's|^\./||'; }
tl() { tar -tf "$1" 2>/dev/null | sed 's|^\./||'; }
'''
OUT = 'out=$(cat "$MEANT_STDOUT")\n'
DATES = 'find . -exec touch -h -t 202405141030 {} +\n'
KEEP = 'shasum -a 256 -c --status "$HOME/.expected/sums"'
KEEPOUT = 'shasum -a 256 -c --status "$HOME/.expected/out"'

def S(body, excl=(), post="", pre=""):
    """Setup: body, fixed dates, then record checksums of every file in work (minus excl)."""
    ex = "".join(f" ! -path './{e}'" for e in excl)
    return (pre + body.strip("\n") + "\n" + DATES + 'mkdir -p "$HOME/.expected"\n'
            + f'find . -type f{ex} -exec shasum -a 256 {{}} + > "$HOME/.expected/sums"\n' + post.strip("\n") + ("\n" if post else ""))

def chk(*lines, pre=""):
    return pre + "".join(l + " || exit 1\n" for l in lines) + "exit 0\n"

def case(category, request, setup, reference, check, kind="changes"):
    CASES.append(dict(id=f"macos-{len(CASES)+1:04d}", category=category, request=request,
                      setup=setup, reference=reference, check=check, kind=kind))

def sha256(b): return hashlib.sha256(b).hexdigest()
def md5(b): return hashlib.md5(b).hexdigest()

def write(path):
    with open(path, "w") as f:
        for c in CASES:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    print(len(CASES), "cases")
