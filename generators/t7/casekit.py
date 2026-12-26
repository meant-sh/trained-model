"""Shared helpers for a case generator: collect cases, write the jsonl, and try wrong and alternative answers.

Usage from a generator: add(...) each case, then finish(slug) which writes
cases/train/<slug>.jsonl. Run the generator with --try to also run, for every
case, one plausible wrong command (must fail the check) and one different right
command (must pass). Those runs use the same throwaway-home method as
tools/validate_cases.py and only run commands written in the generator.
"""
import json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

JOB = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CASES = []

# zsh helpers placed at the top of every check.
PRE = r'''out="$MEANT_STDOUT"
norm() { sed -E 's/^[[:space:]]+//; s/[[:space:]]+$//; s|^\./||' "$out" | grep -v '^$' }
setis() { [[ "$(norm | LC_ALL=C sort)" == "$(print -rl -- "$@" | LC_ALL=C sort)" ]] }
seqis() { [[ "$(norm)" == "$(print -rl -- "$@")" ]] }
nlines() { [[ $(norm | wc -l) -eq $1 ]] }
pair() { norm | grep -Eq "^$1[[:space:]:,x]+$2\$|^$2[[:space:]:,=]+$1\$" }
num() { [[ "$(grep -Eo '[0-9]+' "$out" | head -1)" == "$1" && $(norm | wc -l) -eq 1 ]] }
first() { norm | head -1 | grep -qF -- "$1" }
same() { [[ ! -s "$HOME/.expected/keep.sha" ]] || shasum -s -c "$HOME/.expected/keep.sha" }
topis() { nlines 1 && norm | grep -Eq "^($1[[:space:]]+)?$2\$|^$2[[:space:]:,=]+$1\$" }
'''

def q(s):
    """Quote a string for zsh with single quotes."""
    return "'" + s.replace("'", "'\\''") + "'"

def qn(s):
    """Quote a file name only when it needs it, the way a person types it."""
    return s if re.fullmatch(r"[A-Za-z0-9._/@%+=:,-]+", s) else q(s)

def ere(s):
    """Escape a literal for use inside an extended regular expression."""
    return re.sub(r"([.\[\]()*+?{}|^$\\/])", r"\\\1", s)

def put(name, text):
    """Setup lines that write a text file (making its folder first)."""
    d = os.path.dirname(name)
    mk = f"mkdir -p {q(d)}\n" if d else ""
    if not text.endswith("\n"):
        text += "\n"
    return f"{mk}cat > {q(name)} <<'T_EOF'\n{text}T_EOF\n"

def snap(*exclude):
    """Setup line that records checksums of every file under work except the named ones."""
    ex = "".join(f" ! -path {q('./' + e)}" for e in exclude)
    return f'mkdir -p "$HOME/.expected" && find . -type f{ex} -exec shasum {{}} + > "$HOME/.expected/keep.sha"\n'

def add(sub, request, setup, reference, check, kind, wrong, alt):
    CASES.append(dict(sub=sub, request=request, setup=setup, reference=reference,
                      check=PRE + check + "\nexit 0\n", kind=kind, wrong=wrong, alt=alt))

def run(script, home, extra=None, cap=None):
    env = {"HOME": home, "PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "LANG": "en_US.UTF-8",
           "TMPDIR": os.path.join(home, ".tmp"), "USER": os.environ.get("USER", "user"),
           "LOGNAME": os.environ.get("USER", "user"), "SHELL": "/bin/zsh", "GIT_CONFIG_NOSYSTEM": "1",
           "GIT_AUTHOR_NAME": "Sam Tester", "GIT_AUTHOR_EMAIL": "sam@example.com",
           "GIT_COMMITTER_NAME": "Sam Tester", "GIT_COMMITTER_EMAIL": "sam@example.com"}
    env.update(extra or {})
    o = open(cap[0], "wb") if cap else subprocess.DEVNULL
    e = open(cap[1], "wb") if cap else subprocess.DEVNULL
    try:
        return subprocess.run(["/bin/zsh", "-c", script], cwd=os.path.join(home, "work"), env=env,
                              stdin=subprocess.DEVNULL, stdout=o, stderr=e, timeout=20).returncode
    except subprocess.TimeoutExpired:
        return 124
    finally:
        if cap:
            o.close(); e.close()

def trial(case, command):
    """Run setup, then the command, then the check. Returns the check's exit status and the command's output."""
    root = tempfile.mkdtemp(prefix="meant-kit-")
    try:
        home = os.path.join(root, "home")
        os.makedirs(os.path.join(home, "work")); os.makedirs(os.path.join(home, ".tmp"))
        run(case["setup"], home)
        op, ep = os.path.join(root, "stdout"), os.path.join(root, "stderr")
        st = run(command, home, cap=(op, ep))
        res = run(case["check"], home, {"MEANT_STDOUT": op, "MEANT_STDERR": ep, "MEANT_STATUS": str(st)})
        return res, open(op, errors="replace").read()[:300], open(ep, errors="replace").read()[:300]
    finally:
        subprocess.run(["/bin/chmod", "-R", "u+rwx", root], stderr=subprocess.DEVNULL)
        shutil.rmtree(root, ignore_errors=True)

def finish(slug):
    path = os.path.join(JOB, "cases", "train", slug + ".jsonl")
    reqs = [c["request"] for c in CASES]
    dup = {r for r in reqs if reqs.count(r) > 1}
    assert not dup, dup
    with open(path, "w") as fh:
        for i, c in enumerate(CASES, 1):
            c["id"] = f"{slug}-{i:04d}"
            row = {"id": c["id"], "category": slug, "request": c["request"], "setup": c["setup"],
                   "reference": c["reference"], "check": c["check"], "kind": c["kind"]}
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    subs = {}
    for c in CASES:
        subs[c["sub"]] = subs.get(c["sub"], 0) + 1
    print(len(CASES), "cases;", ", ".join(f"{k} {v}" for k, v in subs.items()))
    if "--try" in sys.argv:
        def one(c):
            w = trial(c, c["wrong"]); a = trial(c, c["alt"]); r = trial(c, c["reference"])
            msgs = []
            if r[0] != 0: msgs.append(f"REF fails: {c['reference']}\n   out={r[1]!r} err={r[2]!r}")
            if w[0] == 0: msgs.append(f"WRONG passes: {c['wrong']}\n   out={w[1]!r}")
            if a[0] != 0: msgs.append(f"ALT fails: {c['alt']}\n   out={a[1]!r} err={a[2]!r}")
            return c["id"], msgs
        bad = 0
        with ThreadPoolExecutor(8) as ex:
            for cid, msgs in ex.map(one, CASES):
                for m in msgs:
                    bad += 1; print(cid, m)
        print("try problems:", bad)
