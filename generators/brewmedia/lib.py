"""Helpers shared by the brewmedia case generator and its lab probes."""
import base64
import gzip
import hashlib
import json
import os
import shlex

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = os.path.join(HERE, "fixtures")


def q(text):
    """Quote a string for zsh."""
    return shlex.quote(text)


def raw(fixture):
    with open(os.path.join(FIXTURES, fixture), "rb") as f:
        return f.read()


def put(fixture, dest, when=None):
    """Setup line that writes a fixture to dest with stock tools only.

    Files that compress well (WAV, PDF) travel gzipped to keep the setup short.
    `when` is a `touch -t` stamp, so that dates are fixed.
    """
    data = raw(fixture)
    packed = gzip.compress(data, 9, mtime=0)
    if len(packed) < 0.7 * len(data):
        b64 = base64.b64encode(packed).decode()
        line = f"printf '%s' '{b64}' | /usr/bin/base64 -D | /usr/bin/gunzip > {q(dest)}"
    else:
        b64 = base64.b64encode(data).decode()
        line = f"printf '%s' '{b64}' | /usr/bin/base64 -D > {q(dest)}"
    if when:
        line += f"\ntouch -t {when} {q(dest)}"
    return line


def text(dest, body, when=None):
    """Setup line that writes a text file from a quoted heredoc."""
    if not body.endswith("\n"):
        body += "\n"
    line = f"cat > {q(dest)} <<'MEANT_EOF'\n{body}MEANT_EOF"
    if when:
        line += f"\ntouch -t {when} {q(dest)}"
    return line


def sha(fixture):
    return hashlib.sha256(raw(fixture)).hexdigest()


def same(fixture, dest):
    """Check line: dest still holds exactly the bytes of the fixture."""
    return f'[[ "$(shasum -a 256 < {q(dest)} | cut -d" " -f1)" == {sha(fixture)} ]] || exit 1'


def same_text(dest, body):
    """Check line: a text file written by text() is unchanged."""
    if not body.endswith("\n"):
        body += "\n"
    digest = hashlib.sha256(body.encode()).hexdigest()
    return f'[[ "$(shasum -a 256 < {q(dest)} | cut -d" " -f1)" == {digest} ]] || exit 1'


def size(fixture):
    return len(raw(fixture))


def write_jsonl(path, cases):
    with open(path, "w") as f:
        for case in cases:
            f.write(json.dumps(case, ensure_ascii=False) + "\n")
