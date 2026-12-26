"""Shared helpers for writing training cases.

A case is described by a dict of starting files and a dict of expected files.
The setup script and the state check are generated from those dicts, so the
check is an independent statement of the outcome and not a replay of the
reference command.
"""

import hashlib
import json
import os
import shlex
import subprocess
import sys

JOB = "/path/to/job"
DIR = "DIR"
ANY = "ANY"
DEFAULT_TIME = "202601151200"
#: Paths the state listing never looks at.
PRUNE = "! -path './.tmp' ! -path './.tmp/*' ! -path './.expected' ! -path './.expected/*' ! -path '*/.git/*'"

q = shlex.quote


def f(c=None, t=None, m=None, z=None, ct=False):
    """Describe a file: content, mtime (touch -t form), mode, size in zero bytes, and whether the check compares mtime."""
    return {"c": c, "t": t, "m": m, "z": z, "ct": ct}


def link(target):
    """Describe a symbolic link."""
    return ("L", target)


def home_path(path):
    """Turn a case path into one relative to $HOME. Paths are relative to work unless they start with ~/."""
    return path[2:] if path.startswith("~/") else "work/" + path


def norm(files):
    """Return {home-relative path: spec dict or DIR or link tuple or ANY}, with parent folders added."""
    out = {}
    for path, spec in files.items():
        hp = home_path(path.rstrip("/"))
        if spec is None:
            spec = f()
        elif isinstance(spec, str) and spec not in (DIR, ANY):
            spec = f(c=spec)
        out[hp] = spec
    for hp in list(out):
        parent = os.path.dirname(hp)
        while parent and parent != "work":
            out.setdefault(parent, DIR)
            parent = os.path.dirname(parent)
    return out


def content_of(hp, spec):
    """Bytes a file spec stands for."""
    if spec["z"] is not None:
        return b"\0" * spec["z"]
    if spec["c"] is None:
        return ("data:" + hp.removeprefix("work/") + "\n").encode()
    return spec["c"].encode()


def setup_script(files, extra=""):
    """Build the zsh setup script for a files dict."""
    n = norm(files)
    lines = ["umask 022", 'cd "$HOME" || exit 1']
    for hp in sorted(n, key=lambda p: p.encode()):
        if n[hp] == DIR:
            lines.append(f"mkdir -p -- {q('./' + hp)}")
    times = []
    for hp, spec in n.items():
        p = q("./" + hp)
        if spec == DIR:
            continue
        if isinstance(spec, tuple):
            lines.append(f"ln -s -- {q(spec[1])} {p}")
            continue
        if spec["z"] is not None:
            lines.append(f"head -c {spec['z']} /dev/zero > {p}")
        else:
            lines.append(f"print -rn -- {q(content_of(hp, spec).decode())} > {p}")
        if spec["m"]:
            lines.append(f"chmod {spec['m']} {p}")
        times.append(f"touch -t {spec['t'] or DEFAULT_TIME} -- {p}")
    lines += times
    lines.append('cd "$HOME/work" || exit 1')
    if extra:
        lines.append(extra)
    return "\n".join(lines)


def state_check(expect, all_modes):
    """Build zsh lines that pass only when $HOME holds exactly the expected files."""
    n = norm(expect)
    want = "\n".join("./" + p for p in sorted(list(n) + ["work"], key=lambda p: p.encode()))
    lines = [
        'cd "$HOME" || exit 1',
        f"have=$(find . -mindepth 1 {PRUNE} | LC_ALL=C sort)",
        "want=$(cat <<'EOF_WANT'\n" + want + "\nEOF_WANT\n)",
        '[[ "$have" == "$want" ]] || exit 3',
    ]
    for hp, spec in n.items():
        p = q("./" + hp)
        if spec == DIR:
            lines.append(f"[[ -d {p} && ! -L {p} ]] || exit 4")
        elif spec == ANY:
            lines.append(f"[[ -e {p} ]] || exit 4")
        elif isinstance(spec, tuple):
            lines.append(f'[[ -L {p} && "$(readlink {p})" == {q(spec[1])} ]] || exit 4')
        else:
            digest = hashlib.md5(content_of(hp, spec)).hexdigest()
            lines.append(f'[[ -f {p} && ! -L {p} && "$(md5 -q {p})" == {digest} ]] || exit 4')
            if spec["m"] or all_modes:
                lines.append(f'[[ "$(stat -f %Lp {p})" == {spec["m"] or "644"} ]] || exit 5')
            if spec["ct"]:
                lines.append(f'[[ "$(stat -f %Sm -t %Y%m%d%H%M {p})" == {spec["t"] or DEFAULT_TIME} ]] || exit 6')
    lines.append('cd "$HOME/work" || exit 1')
    return lines


#: zsh function that prints a full picture of $HOME, used by cases with a handwritten setup.
SNAP = (
    "snap() { ( cd \"$HOME\" && find . -mindepth 1 " + PRUNE + " | LC_ALL=C sort | while IFS= read -r p; do "
    "if [[ -L $p ]]; then print -r -- \"L $p $(readlink \"$p\")\"; "
    "elif [[ -d $p ]]; then print -r -- \"D $p\"; "
    "else print -r -- \"F $p $(stat -f %Lp \"$p\") $(md5 -q \"$p\")\"; fi; done; "
    "for g in \"$HOME\"/work/.git(N/); do git -C \"$HOME/work\" status --porcelain; git -C \"$HOME/work\" for-each-ref; "
    "git -C \"$HOME/work\" stash list; git -C \"$HOME/work\" symbolic-ref -q HEAD; done ) }"
)


def ere(text):
    """Escape text for use inside an extended regular expression."""
    return "".join("\\" + ch if ch in ".[]()*+?{}|^$\\" else ch for ch in text)


def has(name):
    """zsh test: stdout mentions this file name as a whole name, not as part of a longer one."""
    pattern = "(^|[[:space:]/'\"])" + ere(name) + "([[:space:]'\"*@:]|$)"
    return f'grep -qE -- {q(pattern)} "$MEANT_STDOUT"'


def number(value):
    """zsh test: stdout has this number as a whole number."""
    pattern = "(^|[^0-9.])" + ere(str(value)) + "([^0-9]|$)"
    return f'grep -qE -- {q(pattern)} "$MEANT_STDOUT"'


def stdout_check(yes=(), no=(), count=None, grep=(), nogrep=(), regex=()):
    """Build zsh lines that test the command's output."""
    lines = ['[[ -s "$MEANT_STDOUT" ]] || exit 10']
    lines += [has(name) + " || exit 11" for name in yes]
    lines += ["! " + has(name) + " || exit 12" for name in no]
    if count is not None:
        lines.append(number(count) + " || exit 13")
    lines += [f'grep -qF -- {q(text)} "$MEANT_STDOUT" || exit 14' for text in grep]
    lines += [f'! grep -qF -- {q(text)} "$MEANT_STDOUT" || exit 15' for text in nogrep]
    lines += [f'grep -qE -- {q(text)} "$MEANT_STDOUT" || exit 16' for text in regex]
    return lines


class Book:
    """Collects the cases of one output file together with their wrong and alternative answers."""

    def __init__(self, prefix):
        self.prefix = prefix
        self.cases = []
        self.trials = []

    def add(self, sub, request, ref, files=None, expect=None, out=None, wrong=(), alt=(),
            raw_setup=None, extra_setup="", check=None, extra_check=""):
        """Add one case.

        sub: sub-skill label for the report. files: starting state. expect: end state for a
        change (omit for a report, which must leave everything as it was). out: stdout_check
        arguments for a report. raw_setup: handwritten setup, checked with a snapshot (reports)
        or with a handwritten check (changes). wrong: commands that must fail. alt: other right
        commands that must pass.
        """
        kind = "reports" if out is not None else "changes"
        if raw_setup is not None:
            setup = "umask 022\n" + raw_setup
            lines = []
            if kind == "reports":
                setup += "\n" + SNAP + '\nmkdir -p "$HOME/.expected"\nsnap > "$HOME/.expected/before"'
                lines = [SNAP, '[[ "$(snap)" == "$(<"$HOME/.expected/before")" ]] || exit 3']
        else:
            setup = setup_script(files, extra_setup)
            lines = state_check(files if expect is None else expect, all_modes=(kind == "reports"))
        if out is not None:
            lines += stdout_check(**out)
        if check:
            lines.append(check)
        if extra_check:
            lines.append(extra_check)
        lines.append("exit 0")
        number_ = len(self.cases) + 1
        case = {
            "id": f"{self.prefix}-{number_:04d}",
            "category": self.prefix,
            "request": request,
            "setup": setup,
            "reference": ref,
            "check": "\n".join(lines),
            "kind": kind,
        }
        assert wrong and alt, f"{case['id']} needs a wrong and an alternative answer"
        self.cases.append(case)
        self.trials.append({"sub": sub, "wrong": list(wrong), "alt": list(alt)})

    def write(self):
        """Write the case file and the trial files, then report duplicates."""
        here = os.path.dirname(os.path.abspath(sys.argv[0]))
        requests = [c["request"].lower() for c in self.cases]
        assert len(set(requests)) == len(requests), "duplicate request"
        with open(f"{JOB}/cases/train/{self.prefix}.jsonl", "w") as fh:
            for case in self.cases:
                fh.write(json.dumps(case) + "\n")
        for name in ("wrong", "alt"):
            with open(f"{here}/trial-{name}.jsonl", "w") as fh:
                for case, trial in zip(self.cases, self.trials):
                    for i, command in enumerate(trial[name]):
                        fh.write(json.dumps({**case, "id": f"{case['id']}.{i}", "reference": command}) + "\n")
        subs = {}
        for trial in self.trials:
            subs[trial["sub"]] = subs.get(trial["sub"], 0) + 1
        kinds = {}
        for case in self.cases:
            kinds[case["kind"]] = kinds.get(case["kind"], 0) + 1
        print(len(self.cases), "cases", kinds)
        for sub, count in sorted(subs.items()):
            print(f"  {sub}: {count}")


def run_trials(here):
    """Run the validator on the trial files. Wrong answers must fail the check and alternatives must pass."""
    tool = f"{JOB}/tools/validate_cases.py"
    alt = subprocess.run(["python3", tool, f"{here}/trial-alt.jsonl"], capture_output=True, text=True).stdout
    print("ALTERNATIVES (all must be ok):")
    print(alt)
    wrong = subprocess.run(["python3", tool, f"{here}/trial-wrong.jsonl", "--verbose"], capture_output=True, text=True)
    print(wrong.stderr[-500:])
    wrong = wrong.stdout
    print("WRONG ANSWERS (none may be ok, none may break setup):")
    bad = [line for line in wrong.splitlines()
           if line.endswith(": ok") or "setup exited" in line or "passes when no command" in line]
    print("\n".join(bad) or "all wrong answers fail the check")
    print(wrong.splitlines()[-1], "(expect 0 ok)")
