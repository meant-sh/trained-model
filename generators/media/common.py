"""Shared pieces for the media case parts: the case list, setup and check preludes, file helpers."""
import hashlib
import plistlib

import pnglib

CASES = []

SETUP_HEAD = "E=$HOME/.expected; mkdir -p $E\n"
IMG_HEAD = (
    "print -r -- '%s' | base64 -d > $HOME/.base.png\n" % pnglib.b64(pnglib.base_rgb())
    + 'mk(){ sips -s format ${4:-png} -z $2 $1 $HOME/.base.png --out "$3" >/dev/null 2>&1 }\n'
)
# Record a checksum of every file and keep a copy, so a check can tell what changed.
SETUP_TAIL = "\nfind . -type f -exec shasum {} + > $E/sums\ncp -R . $E/orig\n"

CHECK_HEAD = r'''E=$HOME/.expected
O=$MEANT_STDOUT
dim(){ sips -g pixelWidth -g pixelHeight "$1" 2>/dev/null | awk '/pixelWidth/{w=$2}/pixelHeight/{h=$2}END{print w "x" h}' }
fmt(){ sips -g format "$1" 2>/dev/null | awk '/format:/{print $2}' }
first(){ local f; for f; do [ -e "$f" ] && { print -r -- "$f"; return 0 }; done; return 1 }
kept(){ local line f skip=$'\n'${(F)@}$'\n'; while IFS= read -r line; do f=${line[43,-1]}; [[ $skip == *$'\n'$f$'\n'* ]] && continue; [[ "$(shasum < "$f" 2>/dev/null)" == ${line[1,40]}* ]] || return 1; done < $E/sums; return 0 }
samepix(){ sips -s format bmp "$1" --out $E/a.bmp >/dev/null 2>&1 && sips -s format bmp "$2" --out $E/b.bmp >/dev/null 2>&1 && cmp -s $E/a.bmp $E/b.bmp }
near(){ local a=$(stat -f %z "$1") b=$(stat -f %z "$2"); (( a*100 > b*95 && a*100 < b*105 )) }
ai(){ afinfo "$1" 2>/dev/null }
pj(){ plutil -convert json -r -o - "$1" 2>/dev/null }
txt(){ textutil -convert txt -stdout "$1" 2>/dev/null }
isdocx(){ unzip -l "$1" 2>/dev/null | grep -q 'word/document.xml' }
'''


def chk(*lines):
    """Every line of a check must succeed."""
    return CHECK_HEAD + "".join(line + " || exit 1\n" for line in lines) + "exit 0\n"


def C(category, kind, request, setup, reference, check, wrong, alt, img=False):
    """Add one case. wrong is a likely bad answer, alt another right one."""
    CASES.append({
        "category": category, "kind": kind, "request": request,
        "setup": SETUP_HEAD + (IMG_HEAD if img else "") + setup.strip("\n") + SETUP_TAIL,
        "reference": reference, "check": check, "wrong": wrong, "alt": alt,
    })


def q(text):
    """Quote for zsh."""
    return "'" + text.replace("'", "'\\''") + "'"


def raw(path, data):
    """Setup line that writes exact bytes to path."""
    if isinstance(data, str):
        data = data.encode()
    return "print -rn -- '%s' | base64 -d > %s" % (pnglib.b64(data), path if path.startswith("$") else q(path))


def wav(path, rate, channels, seconds):
    """Setup line that writes a silent 16 bit WAV."""
    size = int(rate * channels * 2 * seconds)
    target = path if path.startswith("$") else q(path)
    return "print -rn -- '%s' | base64 -d > %s; head -c %d /dev/zero >> %s" % (
        pnglib.b64(pnglib.wav_header(rate, channels, 16, size)), target, size, target)


def doc(path, text):
    """Setup line that writes text as a docx, doc, rtf or html file, by the extension of path."""
    kind = path.rsplit(".", 1)[1]
    return raw("$E/t.txt", text) + "; textutil -convert %s $E/t.txt -output %s" % (kind, q(path))


def plist(path, value):
    """Setup line that writes an XML plist."""
    return raw(path, plistlib.dumps(value))


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def md5(data):
    return hashlib.md5(data).hexdigest()
