"""Shared helpers for the t5 and t6 case generators.

A case is described by its starting files, a reference command, one plausible
wrong command and one alternative right command. build() runs the setup and the
reference in a throwaway HOME, records the resulting file tree, and writes a
check that compares the tree after the candidate command with that record.
verify() then confirms the wrong command fails the check and the alternative
passes it. Only commands written in the generator files run here.
"""

import json
import os
import re
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor

PATH = "/usr/bin:/bin:/usr/sbin:/sbin"
DEFAULT_DATE = "202605101200"


def q(text):
    """Quote a word for zsh only when it needs it."""
    if re.fullmatch(r"[A-Za-z0-9_./@%+=:,-]+", text):
        return text
    return "'" + text.replace("'", "'\\''") + "'"


def f(path, text=None, date=None, size=None):
    """Describe one starting file. Paths are relative to HOME."""
    return {"path": path, "text": text, "date": date, "size": size}


def setup_script(entries):
    """Turn a list of entries into a deterministic zsh setup script.

    An entry is a path string (a trailing slash means an empty folder) or a
    dict from f(). A file without text gets "data:<path>", so every file has
    its own checksum and a file that lands in the wrong place is noticed.
    """
    dirs, files = [], []
    for entry in entries:
        if isinstance(entry, str):
            if entry.endswith("/"):
                dirs.append(entry.rstrip("/"))
                continue
            entry = f(entry)
        files.append(entry)
        parent = os.path.dirname(entry["path"])
        if parent:
            dirs.append(parent)
    lines = ["set -e", 'cd "$HOME"']
    seen = []
    for d in dirs:
        if d not in seen:
            seen.append(d)
    if seen:
        lines.append("mkdir -p " + " ".join(q(d) for d in seen))
    for entry in files:
        path = q(entry["path"])
        if entry["size"] is not None:
            lines.append(f"head -c {entry['size']} /dev/zero > {path}")
        else:
            text = entry["text"] if entry["text"] is not None else "data:" + entry["path"]
            lines.append(f"print -r -- {q(text)} > {path}")
    for entry in files:
        lines.append(f"touch -t {entry['date'] or DEFAULT_DATE} {q(entry['path'])}")
    return "\n".join(lines) + "\n"


def snapshot_script(exclude):
    """zsh that prints every file (with checksum), folder and link under HOME, sorted."""
    prune = ["-path ./.tmp", "-path ./.Trash", "-path ./.expected"] + [f"-path {q('./' + e)}" for e in exclude]
    return (
        "find . \\( " + " -o ".join(prune) + " \\) -prune -o "
        "\\( -type f -exec md5 -r {} + \\) -o \\( -type d -print \\) -o \\( -type l -print \\) | LC_ALL=C sort"
    )


def run(script, home, extra_env=None, capture=None):
    """Run zsh with cwd HOME/work and the same environment as the validator."""
    env = {
        "HOME": home, "PATH": PATH, "LANG": "en_US.UTF-8", "TMPDIR": os.path.join(home, ".tmp"),
        "USER": "user", "LOGNAME": "user", "SHELL": "/bin/zsh", "GIT_CONFIG_NOSYSTEM": "1",
    }
    env.update(extra_env or {})
    out = open(capture[0], "wb") if capture else subprocess.DEVNULL
    err = open(capture[1], "wb") if capture else subprocess.DEVNULL
    try:
        return subprocess.run(["/bin/zsh", "-c", script], cwd=os.path.join(home, "work"), env=env,
                              stdin=subprocess.DEVNULL, stdout=out, stderr=err, timeout=20).returncode
    except subprocess.TimeoutExpired:
        return 124
    finally:
        if capture:
            out.close()
            err.close()


def fresh_home():
    root = tempfile.mkdtemp(prefix="meant-gen-")
    home = os.path.join(root, "home")
    os.makedirs(os.path.join(home, "work"))
    os.makedirs(os.path.join(home, ".tmp"))
    return root, home


def trial(setup, command, check):
    """Return the check's exit status after setup and command (None means no command)."""
    root, home = fresh_home()
    try:
        assert run(setup, home) == 0, "setup failed"
        out, err = os.path.join(root, "o"), os.path.join(root, "e")
        open(out, "w").close()
        open(err, "w").close()
        status = run(command, home, capture=(out, err)) if command is not None else 0
        return run(check, home, {"MEANT_STDOUT": out, "MEANT_STDERR": err, "MEANT_STATUS": str(status)})
    finally:
        subprocess.run(["/bin/chmod", "-R", "u+rwx", root], stderr=subprocess.DEVNULL)
        shutil.rmtree(root, ignore_errors=True)


def build(spec):
    """Fill in setup and check for one case spec and return the finished case."""
    setup = setup_script(spec["entries"])
    exclude = spec.get("exclude", [])
    snap = snapshot_script(exclude)
    root, home = fresh_home()
    try:
        assert run(setup, home) == 0, spec["id"] + ": setup failed"
        run(spec["ref"], home)
        want = subprocess.run(["/bin/zsh", "-c", snap], cwd=home, env={"PATH": PATH, "HOME": home},
                              capture_output=True, text=True).stdout.rstrip("\n")
    finally:
        shutil.rmtree(root, ignore_errors=True)
    lines = ['cd "$HOME" || exit 1', f"got=$({snap})", "want=$(cat <<'EOF_WANT'", want, "EOF_WANT", ")",
             '[[ "$got" == "$want" ]] || exit 1', 'cd "$HOME/work" || exit 1']
    for word in spec.get("out_has", []):
        lines.append(f'grep -qF -- {q(word)} "$MEANT_STDOUT" || exit 1')
    for word in spec.get("out_not", []):
        lines.append(f'! grep -qF -- {q(word)} "$MEANT_STDOUT" || exit 1')
    if spec.get("num") is not None:
        lines.append(f'[[ "$(grep -Eo \'[0-9]+\' "$MEANT_STDOUT" | tail -n 1)" == {spec["num"]} ]] || exit 1')
    if spec.get("status0"):
        lines.append('[[ "$MEANT_STATUS" == 0 ]] || exit 1')
    for extra in spec.get("extra", []):
        lines.append(extra + " || exit 1")
    lines.append("exit 0")
    return {"id": spec["id"], "category": spec["category"], "request": spec["request"], "setup": setup,
            "reference": spec["ref"], "check": "\n".join(lines) + "\n", "kind": spec["kind"]}


def verify(spec, case):
    """Return a list of problems: reference, no command, wrong and alternative trials."""
    problems = []
    if trial(case["setup"], spec["ref"], case["check"]) != 0:
        problems.append("reference fails")
    if trial(case["setup"], None, case["check"]) == 0:
        problems.append("passes with no command")
    for wrong in spec["wrong"] if isinstance(spec["wrong"], list) else [spec["wrong"]]:
        if trial(case["setup"], wrong, case["check"]) == 0:
            problems.append("wrong answer passes: " + wrong)
    if trial(case["setup"], spec["alt"], case["check"]) != 0:
        problems.append("alternative fails: " + spec["alt"])
    return problems


def write_all(specs, category, out_path):
    """Number the specs, build and verify them in parallel, and write the jsonl file."""
    for number, spec in enumerate(specs, 1):
        spec["id"] = f"{category}-{number:04d}"
        spec["category"] = category
    requests = [s["request"] for s in specs]
    assert len(set(requests)) == len(requests), "duplicate request"

    def one(spec):
        case = build(spec)
        return case, verify(spec, case)

    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(one, specs))
    bad = 0
    with open(out_path, "w") as out:
        for case, problems in results:
            out.write(json.dumps(case) + "\n")
            if problems:
                bad += 1
                print(case["id"], case["request"], "|", case["reference"], "->", "; ".join(problems))
    print(f"{len(specs) - bad} clean of {len(specs)}")
