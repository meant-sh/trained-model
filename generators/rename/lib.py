"""Helpers that turn a short case description into setup and check scripts."""

import json
import os
import subprocess
import sys

JOB = "/path/to/job"
GEN = JOB + "/generators/rename"
DEFAULT_T = "202601151200"


def q(s):
    """Single-quote a string for zsh."""
    return "'" + s.replace("'", "'\\''") + "'"


def norm(files):
    """Turn the short file list into (kind, path, mtime, content) tuples."""
    out = []
    for it in files:
        if isinstance(it, str):
            it = (it,)
        path = it[0]
        t = it[1] if len(it) > 1 and it[1] else DEFAULT_T
        if path.endswith("/"):
            out.append(("d", path[:-1], t, None))
        else:
            out.append(("f", path, t, it[2] if len(it) > 2 else "data:" + path))
    return out


def setup_of(files):
    lines, made = [], set()
    for kind, path, t, content in files:
        d = path if kind == "d" else os.path.dirname(path)
        if d and d not in made:
            lines.append("mkdir -p -- " + q("./" + d))
            made.add(d)
        if kind == "f":
            lines.append(f"print -r -- {q(content)} > {q('./' + path)}")
            lines.append(f"touch -t {t} -- {q('./' + path)}")
    return "\n".join(lines)


def final(path, moves):
    """Where a starting path ends up: exact match first, then the longest moved parent folder."""
    if path in moves:
        return moves[path]
    best = None
    for k in moves:
        if path.startswith(k + "/") and (best is None or len(k) > len(best)):
            best = k
    if best:
        return moves[best] + path[len(best):]
    return path


def parents(path):
    out = []
    d = os.path.dirname(path)
    while d:
        out.append(d)
        d = os.path.dirname(d)
    return out


def check_of(files, moves, gone_dirs=(), new_dirs=()):
    entries = set()
    contents = []
    for kind, path, t, content in files:
        orig_dirs = parents(path) + ([path] if kind == "d" else [])
        for d in orig_dirs:
            if d not in gone_dirs:
                entries.add(final(d, moves))
        if kind == "f":
            fp = final(path, moves)
            entries.add(fp)
            entries.update(parents(fp))
            contents.append((fp, content))
    for d in new_dirs:
        entries.add(d)
        entries.update(parents(d))
    names = sorted(("./" + e for e in entries), key=lambda s: s.encode())
    lines = [
        "want=$(print -rl -- " + " ".join(q(n) for n in names) + " | LC_ALL=C sort)",
        "have=$(find . -mindepth 1 | LC_ALL=C sort)",
        '[[ "$have" == "$want" ]] || exit 3',
    ]
    for fp, content in contents:
        p = q("./" + fp)
        lines.append(f'[[ -f {p} && ! -L {p} && "$(<{p})" == {q(content)} ]] || exit 4')
    lines.append("exit 0")
    return "\n".join(lines)


def C(cat, level, request, files, ref, moves, wrong, alt, **kw):
    """One case. level is e, m or h. wrong must fail the check, alt must pass it."""
    nf = norm(files)
    return {
        "category": cat,
        "level": level,
        "request": request,
        "setup": setup_of(nf) + ("\n" + kw["extra_setup"] if kw.get("extra_setup") else ""),
        "reference": ref,
        "check": (kw.get("check") or check_of(nf, moves, kw.get("gone_dirs", ()), kw.get("new_dirs", ()))).replace("@TODAY@", "'\"$(date +%F)\"'"),
        "kind": "changes",
        "wrong": wrong,
        "alt": alt,
    }


def write(cases, prefix, out, wrong_out, alt_out):
    keys = ("id", "category", "request", "setup", "reference", "check", "kind")
    with open(out, "w") as fo, open(wrong_out, "w") as fw, open(alt_out, "w") as fa:
        for n, c in enumerate(cases, 1):
            c = dict(c, id=f"{prefix}-{n:04d}")
            fo.write(json.dumps({k: c[k] for k in keys}, ensure_ascii=False) + "\n")
            fw.write(json.dumps({k: (c["wrong"] if k == "reference" else c[k]) for k in keys}, ensure_ascii=False) + "\n")
            fa.write(json.dumps({k: (c["alt"] if k == "reference" else c[k]) for k in keys}, ensure_ascii=False) + "\n")


def validate(path):
    done = subprocess.run([sys.executable, JOB + "/tools/validate_cases.py", path], capture_output=True, text=True)
    return done.stdout.strip().splitlines()


def report(out, wrong_out, alt_out, total):
    print("== reference"); print("\n".join(validate(out)))
    print("== alternative (all must be ok)"); print("\n".join(validate(alt_out)))
    lines = validate(wrong_out)
    failing = {l.split(":")[0] for l in lines if "check fails after the reference" in l}
    oddities = [l for l in lines[:-1] if "setup exited" in l or "passes when no command" in l]
    print("== wrong (all must fail)")
    print(f"{len(failing)} of {total} fail as they should")
    for l in oddities:
        print("odd:", l)
    passing = [f"rename-{n:04d}" for n in range(1, total + 1) if f"rename-{n:04d}" not in failing]
    if passing:
        print("wrong answers that PASS:", " ".join(passing))
