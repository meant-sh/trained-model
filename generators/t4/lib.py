"""Shared helpers for the t3 and t4 case generators.

A case is described by a starting tree (class S), the tree that should exist
after a right answer, a reference command, some plausible wrong commands and
some different right commands. The check compares the whole of $HOME with the
expected tree, so a command that touches a neighbour fails.
"""

import copy
import json
import os
import re
import shlex
import subprocess
import sys

JOB = "/path/to/job"
DEFAULT_TIME = "202601151200"


def norm(path):
    """Turn a path as written in a case ('a/b' or '~/x') into one relative to $HOME."""
    if path.startswith("~/"):
        return path[2:].rstrip("/")
    return ("work/" + path).rstrip("/")


class S:
    """A file tree under $HOME. Paths are relative to work/ unless they start with ~/."""

    def __init__(self, *entries):
        self.n = {"work": {"k": "d", "m": "755"}}
        for entry in entries:
            self._parse(entry)

    def _parse(self, entry):
        """Entry forms: 'name', 'dir/', 'name:755', 'name@202601021200', 'name=content'."""
        content = None
        if "=" in entry:
            entry, content = entry.split("=", 1)
        when = None
        if "@" in entry:
            entry, when = entry.rsplit("@", 1)
        mode = None
        match = re.search(r":([0-7]{3})$", entry)
        if match:
            mode = match.group(1)
            entry = entry[: match.start()]
        if entry.endswith("/"):
            self._put(norm(entry), {"k": "d", "m": mode or "755"})
        else:
            path = norm(entry)
            if content is None:
                content = "data:" + path
            self._put(path, {"k": "f", "c": content, "m": mode or "644", "t": when or DEFAULT_TIME})

    def _put(self, path, node):
        parts = path.split("/")
        for depth in range(1, len(parts)):
            self.n.setdefault("/".join(parts[:depth]), {"k": "d", "m": "755"})
        self.n[path] = node

    def clone(self):
        return copy.deepcopy(self)

    def _under(self, path):
        return [p for p in self.n if p == path or p.startswith(path + "/")]

    def mv(self, src, dst):
        """Move src to the exact new path dst. Returns a new tree."""
        new = self.clone()
        src, dst = norm(src), norm(dst)
        assert src in new.n, src
        for old in new._under(src):
            new._put(dst + old[len(src):], new.n.pop(old))
        return new

    def into(self, folder, *names):
        """Move each name into folder, keeping its base name."""
        new = self
        for name in names:
            new = new.mv(name, folder.rstrip("/") + "/" + os.path.basename(name.rstrip("/")))
        return new

    def cp(self, src, dst):
        new = self.clone()
        src, dst = norm(src), norm(dst)
        assert src in new.n, src
        for old in self._under(src):
            new._put(dst + old[len(src):], copy.deepcopy(self.n[old]))
        return new

    def cpinto(self, folder, *names):
        new = self
        for name in names:
            new = new.cp(name, folder.rstrip("/") + "/" + os.path.basename(name.rstrip("/")))
        return new

    def rm(self, *paths):
        new = self.clone()
        for path in paths:
            assert norm(path) in new.n, path
            for old in new._under(norm(path)):
                del new.n[old]
        return new

    def touch(self, *paths):
        """Add new files whose content is not checked."""
        new = self.clone()
        for path in paths:
            new._put(norm(path), {"k": "f", "c": None, "m": "644"})
        return new

    def mkdir(self, *paths):
        new = self.clone()
        for path in paths:
            new._put(norm(path), {"k": "d", "m": "755"})
        return new

    def chmod(self, mode, *paths):
        new = self.clone()
        for path in paths:
            assert norm(path) in new.n, path
            new.n[norm(path)]["m"] = mode
        return new

    def add(self, path, kind, value):
        """Add a zip, tar, gz or lines node. value is the member list or content."""
        new = self.clone()
        new._put(norm(path), {"k": kind, "c": value, "m": "644"})
        return new

    def gz(self, *paths):
        """Replace each file with its gzip."""
        new = self.clone()
        for path in paths:
            node = new.n.pop(norm(path))
            new._put(norm(path) + ".gz", {"k": "gz", "c": node["c"], "m": node["m"]})
        return new


def dq(text):
    """Quote for a zsh double-quoted string, turning {%fmt} date marks into variables."""
    text = re.sub(r'([\\"$`])', r"\\\1", text)
    return '"' + text + '"'


def date_vars(paths):
    formats = []
    for path in paths:
        for fmt in re.findall(r"\{(%[^}]+)\}", path):
            if fmt not in formats:
                formats.append(fmt)
    return formats


def with_dates(text, formats):
    for index, fmt in enumerate(formats):
        text = text.replace("{" + fmt + "}", "${D%d}" % index)
    return text


def setup_of(tree):
    lines = ["umask 022", 'cd "$HOME" || exit 1']
    for path in sorted(tree.n):
        node = tree.n[path]
        if node["k"] == "d":
            lines.append("mkdir -p " + shlex.quote(path))
    for path in sorted(tree.n):
        node = tree.n[path]
        if node["k"] == "f":
            lines.append("print -r -- %s > %s" % (shlex.quote(node["c"]), shlex.quote(path)))
            lines.append("touch -t %s %s" % (node["t"], shlex.quote(path)))
    for path in sorted(tree.n, reverse=True):
        node = tree.n[path]
        default = "755" if node["k"] == "d" else "644"
        if node["m"] != default:
            lines.append("chmod %s %s" % (node["m"], shlex.quote(path)))
    return "\n".join(lines)


FIND = "find . -mindepth 1 ! -path './.tmp' ! -path './.tmp/*'"


def tree_check(tree, modes):
    """zsh lines that fail unless $HOME holds exactly this tree."""
    formats = date_vars(tree.n)
    q = lambda text: with_dates(dq(text), formats)
    lines = ['cd "$HOME" || exit 1']
    for index, fmt in enumerate(formats):
        lines.append('D%d=$(date +%s)' % (index, shlex.quote(fmt)))
    paths = sorted(tree.n)
    if modes:
        want = " ".join(q(tree.n[p]["m"] + " " + p) for p in paths)
        lines.append("want=$(print -rl -- %s | LC_ALL=C sort)" % want)
        lines.append("have=$(%s -exec stat -f '%%Lp %%N' {} + | sed 's| \\./| |' | LC_ALL=C sort)" % FIND)
    else:
        want = " ".join(q(p) for p in paths)
        lines.append("want=$(print -rl -- %s | LC_ALL=C sort)" % want)
        lines.append("have=$(%s | sed 's|^\\./||' | LC_ALL=C sort)" % FIND)
    lines.append('[[ "$have" == "$want" ]] || exit 3')
    for path in paths:
        node = tree.n[path]
        p = q(path)
        if node["k"] == "d":
            lines.append("[[ -d %s && ! -L %s ]] || exit 4" % (p, p))
        elif node["k"] == "f":
            if node["c"] is None:
                lines.append("[[ -f %s && ! -L %s ]] || exit 4" % (p, p))
            elif int(node["m"][0]) & 4:
                lines.append('[[ -f %s && ! -L %s && "$(<%s)" == %s ]] || exit 4' % (p, p, p, shlex.quote(node["c"])))
        elif node["k"] == "zip":
            members = "\n".join(sorted(node["c"]))
            lines.append("[[ \"$(unzip -Z1 %s 2>/dev/null | grep -v '/$' | LC_ALL=C sort)\" == %s ]] || exit 5" % (p, shlex.quote(members)))
        elif node["k"] == "tar":
            members = "\n".join(sorted(node["c"]))
            lines.append("[[ \"$(tar -tzf %s 2>/dev/null | grep -v '/$' | sed 's|^\\./||' | LC_ALL=C sort)\" == %s ]] || exit 5" % (p, shlex.quote(members)))
        elif node["k"] == "gz":
            lines.append('[[ "$(gzip -dc %s 2>/dev/null)" == %s ]] || exit 5' % (p, shlex.quote(node["c"])))
        elif node["k"] == "lines":
            members = "\n".join(sorted(node["c"]))
            lines.append('[[ "$(LC_ALL=C sort %s)" == %s ]] || exit 5' % (p, shlex.quote(members)))
    return lines


def out_check(out):
    """zsh lines that grade what the command printed."""
    kind = out[0]
    lines = []
    if kind == "count":
        lines.append("nums=(${(f)\"$(grep -oE '[0-9]+' \"$MEANT_STDOUT\")\"})")
        lines.append('[[ $#nums -eq 1 && "$nums[1]" == %s ]] || exit 6' % out[1])
    elif kind == "names":
        # every wanted name ends some line, no unwanted name ends any line
        lines.append('typeset -a got; got=("${(@f)$(<"$MEANT_STDOUT")}")')
        lines.append("ends() { local l; for l in \"${got[@]}\"; do l=${l%%[[:space:]]}; [[ \"$l\" == \"$1\" || \"$l\" == *[/[:space:]]\"$1\" ]] && return 0; done; return 1 }")
        for name in out[1]:
            lines.append("ends %s || exit 6" % shlex.quote(name))
        for name in out[2]:
            lines.append("ends %s && exit 7" % shlex.quote(name))
    elif kind == "exact":
        lines.append("[[ \"$(sed 's/[[:space:]]*$//' \"$MEANT_STDOUT\")\" == %s ]] || exit 6" % shlex.quote("\n".join(out[1])))
    return lines


CASES = []


def case(sub, req, init, final, ref, wrong, alt, out=None, modes=False):
    """Record one case. final=None means the tree must stay as it is (a report)."""
    kind = "reports" if final is None else "changes"
    lines = tree_check(final or init, modes)
    if out:
        lines += out_check(out)
    lines.append("exit 0")
    CASES.append({
        "sub": sub, "request": req, "setup": setup_of(init), "reference": ref,
        "check": "\n".join(lines), "kind": kind,
        "wrong": [wrong] if isinstance(wrong, str) else list(wrong),
        "alt": [alt] if isinstance(alt, str) else list(alt),
    })


def validate(path):
    done = subprocess.run([sys.executable, JOB + "/tools/validate_cases.py", path, "--verbose"], capture_output=True, text=True)
    return done.stdout


def finish(slug):
    """Write the case file, validate it, and run every wrong and alternative command."""
    here = JOB + "/generators/" + slug
    out_path = JOB + "/cases/train/%s.jsonl" % slug
    requests = [c["request"] for c in CASES]
    assert len(set(requests)) == len(requests), [r for r in requests if requests.count(r) > 1]
    rows, variants, subs = [], [], {}
    for number, c in enumerate(CASES, 1):
        cid = "%s-%04d" % (slug, number)
        subs[c["sub"]] = subs.get(c["sub"], 0) + 1
        base = {"id": cid, "category": slug, "request": c["request"], "setup": c["setup"],
                "reference": c["reference"], "check": c["check"], "kind": c["kind"]}
        rows.append(base)
        for label, commands in (("w", c["wrong"]), ("a", c["alt"])):
            for index, command in enumerate(commands):
                variants.append(dict(base, id="%s-%s%d" % (cid, label, index), reference=command))
    with open(out_path, "w") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    with open(here + "/variants.jsonl", "w") as handle:
        for row in variants:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    report = validate(out_path)
    print("\n".join(l for l in report.splitlines() if not l.endswith(": ok")))
    bad = 0
    for line in validate(here + "/variants.jsonl").splitlines():
        cid = line.split(":")[0]
        if "-w" in cid[-4:]:
            if not ("check fails after the reference" in line and "passes when no command" not in line and "setup" not in line):
                bad += 1
                print("WRONG ANSWER NOT CAUGHT:", line)
        elif "-a" in cid[-4:]:
            if not line.endswith(": ok"):
                bad += 1
                print("ALTERNATIVE REJECTED:", line)
    print("variants: %d checked, %d problems" % (len(variants), bad))
    print("sub-skills:", json.dumps(subs))
    json.dump(subs, open(here + "/subskills.json", "w"), indent=1)
