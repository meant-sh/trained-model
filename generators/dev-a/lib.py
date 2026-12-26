"""Helpers for writing dev-a cases. Each case is built from Python so JSON escaping is right."""
import base64, os, shlex, struct, zlib

CASES = []
O = '"$MEANT_STDOUT"'
GIT = ("export GIT_AUTHOR_DATE='2026-03-02T10:00:00+0000' GIT_COMMITTER_DATE='2026-03-02T10:00:00+0000'\n"
       "git init -q -b main\ngit config user.name 'Sam Tester'\ngit config user.email sam@example.com\n")


def q(s):
    return shlex.quote(s)


def P(p):
    """Quote a path. A leading ~/ becomes "$HOME/..."."""
    return '"$HOME/%s"' % p[2:] if p.startswith('~/') else q(p)


def mk(files):
    """Setup lines that create the given files (path -> content)."""
    lines = []
    dirs = sorted({os.path.dirname(p) for p in files if os.path.dirname(p)})
    if dirs:
        lines.append('mkdir -p ' + ' '.join(P(d) for d in dirs))
    for p, c in files.items():
        lines.append("printf '%%s' %s > %s" % (q(c), P(p)))
    return '\n'.join(lines) + '\n'


def has(path, content):
    return '[[ -f %s && "$(<%s)" == %s ]]' % (P(path), P(path), q(content.rstrip('\n')))


def keep(files, *paths):
    """Check conditions: these files still hold their setup content."""
    return [has(p, files[p]) for p in (paths or files.keys())]


def gone(*paths):
    return ['[[ ! -e %s && ! -L %s ]]' % (P(p), P(p)) for p in paths]


def num(n):
    """Stdout holds the number n as its own token (4, 4.0, not 14 or 4.5)."""
    return "grep -Eq '(^|[^0-9.,])%s(\\.0+)?([^0-9.]|\\.?$|\\.[^0-9])' %s" % (n, O)


def oh(s):
    return 'grep -qF -- %s %s' % (q(s), O)


def on(s):
    return '! grep -qF -- %s %s' % (q(s), O)


def png(w, h, gray=128):
    """Bytes of a solid gray PNG of the given size."""
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    raw = (b'\x00' + bytes([gray]) * w) * h
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 0, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


def b64file(path, data):
    return "printf '%%s' %s | base64 -d > %s\n" % (base64.b64encode(data).decode(), P(path))


def commit(msg, extra=''):
    return "git add -A && git commit -q %s -m %s\n" % (extra, q(msg))


def case(cat, diff, kind, req, setup, ref, check, wrong=None, alt=None):
    CASES.append(dict(cat=cat, diff=diff, kind=kind, req=req, setup=setup, ref=ref,
                      check='\n'.join(c + ' || exit 1' for c in check) + '\nexit 0\n', wrong=wrong, alt=alt))
