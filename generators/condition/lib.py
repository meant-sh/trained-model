"""Shared helpers for the condition case generator."""

CASES = []

PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="

# mkpng NAME WIDTH HEIGHT: a one-colour PNG of that size.
MKPNG = (
    "mkpng() { echo '" + PNG + "' | base64 -d > \"$1\"; sips -z \"$3\" \"$2\" \"$1\" >/dev/null 2>&1; }\n"
)
# dims FILE prints WIDTHxHEIGHT.
DIMS = (
    "dims() { sips -g pixelWidth -g pixelHeight \"$1\" 2>/dev/null | "
    "awk '/pixelWidth/{w=$2} /pixelHeight/{h=$2} END{print w \"x\" h}'; }\n"
)
# ci DATE MESSAGE: commit with fixed dates.
GIT = (
    "git init -q -b main\n"
    "ci() { GIT_AUTHOR_DATE=\"$1T12:00:00\" GIT_COMMITTER_DATE=\"$1T12:00:00\" git commit -q -m \"$2\"; }\n"
)


def keep(*words):
    """Return (setup, check) snippets that record and verify checksums of files that must not change."""
    names = " ".join(words)
    setup = 'mkdir -p "$HOME/.expected"\nshasum -a 256 ' + names + ' > "$HOME/.expected/keep"\n'
    check = 'shasum -a 256 -c -s "$HOME/.expected/keep" || exit 1\n'
    return setup, check


def case(category, kind, request, setup, reference, check, wrong, alt):
    """Add one case. wrong and alt are lists of commands used only for testing the check."""
    number = len(CASES) + 1
    CASES.append({
        "id": f"condition-{number:04d}",
        "category": category,
        "request": request,
        "setup": "set -e\n" + setup.strip() + "\n",
        "reference": reference,
        "check": 'out="$MEANT_STDOUT"; err="$MEANT_STDERR"\n' + check.strip() + "\nexit 0\n",
        "kind": kind,
        "_wrong": wrong,
        "_alt": alt,
    })
