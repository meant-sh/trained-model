"""Case builder and check snippets for the brewmedia cases."""
from lib import q

CASES = []


def case(tool, request, setup, reference, check, kind, names, level, cset=None):
    """Record one case.

    tool   the Homebrew formula the case is about
    names  True when the request names the tool
    level  easy, medium or hard
    cset   a label shared by the members of one contrast set
    """
    CASES.append({
        "tool": tool, "names": names, "level": level, "cset": cset,
        "request": request,
        "setup": "\n".join(setup) if isinstance(setup, list) else setup,
        "reference": reference,
        "check": "\n".join(check) if isinstance(check, list) else check,
        "kind": kind,
    })


# ---- check snippets. Each is one line that leaves the check with status 1 on failure.

def dims(path, wxh):
    """The image (its first frame) has exactly this size."""
    return f'[[ "$(magick identify -format "%wx%h" {q(path + "[0]")} 2>/dev/null)" == {wxh} ]] || exit 1'


def kind_is(path, fmt):
    """The file really is of this image format (JPEG, PNG, GIF, WEBP, PDF)."""
    return f'[[ "$(magick identify -format "%m" {q(path + "[0]")} 2>/dev/null)" == {fmt} ]] || exit 1'


def pixel(path, x, y, rgb, slack=0, frame=0):
    """The pixel at x,y of one frame has this color. slack allows for lossy formats."""
    r, g, b = rgb
    if slack == 0:
        return (f'[[ "$(magick {q(path + f"[{frame}]")} -alpha off -format "%[pixel:p{{{x},{y}}}]" info: 2>/dev/null)" '
                f'== "srgb({r},{g},{b})" ]] || exit 1')
    s = slack / 255.0
    cond = "&&".join(
        f"abs(p{{{x},{y}}}.{ch}-{v / 255.0:.4f})<{s:.4f}" for ch, v in zip("rgb", rgb))
    return (f'[[ "$(magick {q(path + f"[{frame}]")} -alpha off -format "%[fx:({cond})?1:0]" info: 2>/dev/null)" '
            f'== 1 ]] || exit 1')


def exists(path):
    return f"[[ -s {q(path)} ]] || exit 1"


def absent(path):
    return f"[[ ! -e {q(path)} ]] || exit 1"


def probe_v(path, entry):
    """ffprobe one field of the first video stream."""
    return (f'$(ffprobe -v error -select_streams v:0 -show_entries stream={entry} '
            f'-of default=noprint_wrappers=1:nokey=1 {q(path)} 2>/dev/null | head -1)')


def probe_a(path, entry):
    """ffprobe one field of the first audio stream."""
    return (f'$(ffprobe -v error -select_streams a:0 -show_entries stream={entry} '
            f'-of default=noprint_wrappers=1:nokey=1 {q(path)} 2>/dev/null | head -1)')


def duration_between(path, low, high):
    return (f'd=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 '
            f'{q(path)} 2>/dev/null | head -1); [[ -n "$d" ]] && (( d > {low} && d < {high} )) || exit 1')


RED, GREEN, BLUE, YELLOW = (220, 30, 30), (30, 170, 60), (30, 60, 210), (240, 210, 40)
PURPLE, ORANGE, TEAL, GREY = (140, 50, 170), (240, 130, 20), (20, 150, 150), (120, 120, 120)


def palette(path):
    """The PNG is stored with a palette: its color type byte, at offset 25, is 3."""
    return f'[[ "$(xxd -s 25 -l 1 -p {q(path)} 2>/dev/null)" == 03 ]] || exit 1'


def frames(path, count):
    """The GIF holds this many frames."""
    return f'[[ "$(magick identify {q(path)} 2>/dev/null | wc -l | tr -d " ")" == {count} ]] || exit 1'


def tag_is(path, tag, value):
    """exiftool reads this value for the tag. An empty value means the tag is gone."""
    return f'[[ "$(exiftool -s3 -{tag} {q(path)} 2>/dev/null)" == {q(value)} ]] || exit 1'
