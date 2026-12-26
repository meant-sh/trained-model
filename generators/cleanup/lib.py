"""Small DSL that turns a file-tree description into a case's setup and check scripts."""

import hashlib
import shlex

CASES = []
q = shlex.quote
DEFAULT_TIME = "202605101200"
PRUNE = r"\( -path ./.tmp -o -path ./.Trash \) -prune -o"


def hp(path):
    """Map a spec path to a HOME-relative path. '~/x' is under HOME, anything else under work."""
    path = path.rstrip("/")
    return path[2:] if path.startswith("~/") else "work/" + path


def size_of(text):
    """Turn '2M', '10K' or '300' into a byte count."""
    units = {"K": 1024, "M": 1048576}
    if text[-1] in units:
        return int(text[:-1]) * units[text[-1]]
    return int(text)


def parse(text):
    """Read the file-tree description. Returns (files, dirs, times, modes) keyed by HOME-relative path."""
    files, dirs, times = {}, set(), {}
    for line in text.strip().splitlines():
        parts = [part.strip() for part in line.strip().split(" | ")]
        raw, opts = parts[0], dict(part.split("=", 1) for part in parts[1:])
        path = hp(raw)
        if raw.endswith("/"):
            dirs.add(path)
        elif "size" in opts:
            files[path] = b"\0" * size_of(opts["size"])
        elif "c" in opts:
            files[path] = opts["c"].replace("\\n", "\n").encode()
        else:
            files[path] = (raw + "\n").encode()
        if "t" in opts:
            times[path] = opts["t"]
    return files, dirs, times


def parents(path):
    """Every ancestor directory of a HOME-relative path."""
    bits = path.split("/")[:-1]
    return {"/".join(bits[: n + 1]) for n in range(len(bits))}


def touch_line(when, path):
    """A touch command for a fixed stamp or a relative one such as -45d or -2H."""
    if when.startswith("-"):
        return f'touch -t "$(date -v{when} +%Y%m%d%H%M)" {q(path)}'
    return f"touch -t {when} {q(path)}"


def setup_script(files, dirs, times, extra):
    """Build the zsh setup script."""
    relative = any(when.startswith("-") for when in times.values())
    all_dirs = set(dirs)
    for path in files:
        all_dirs |= parents(path)
    lines = ['set -e', 'cd "$HOME"']
    if all_dirs:
        lines.append("mkdir -p " + " ".join(q(d) for d in sorted(all_dirs)))
    for path, body in files.items():
        if body and body.strip(b"\0") == b"":
            lines.append(f"head -c {len(body)} /dev/zero > {q(path)}")
        elif not body:
            lines.append(f": > {q(path)}")
        else:
            lines.append(f"printf '%s' {q(body.decode())} > {q(path)}")
    for path in files:
        when = times.get(path) or (None if relative else DEFAULT_TIME)
        if when:
            lines.append(touch_line(when, path))
    if extra:
        lines.append(extra)
    for path in sorted((p for p in times if p not in files), key=lambda p: -p.count("/")):
        lines.append(touch_line(times[path], path))
    return "\n".join(lines) + "\n"


def apply_ops(files, dirs, ops):
    """Work out the expected final files and dirs from the starting state and the listed changes."""
    files, dirs = dict(files), set(dirs) | {"work"}
    for path in files:
        dirs |= parents(path)
    for raw in ops.get("gone", []):
        path = hp(raw)
        if raw.endswith("/"):
            files = {p: b for p, b in files.items() if not p.startswith(path + "/")}
            dirs = {d for d in dirs if d != path and not d.startswith(path + "/")}
        else:
            del files[path]
    for raw_old, raw_new in ops.get("moved", {}).items():
        old, new = hp(raw_old), hp(raw_new)
        if raw_old.endswith("/"):
            files = {(new + p[len(old):] if p.startswith(old + "/") else p): b for p, b in files.items()}
            dirs = {(new + d[len(old):] if d == old or d.startswith(old + "/") else d) for d in dirs}
        else:
            files[new] = files.pop(old)
    for raw_old, raw_new in ops.get("copied", {}).items():
        files[hp(raw_new)] = files[hp(raw_old)]
    for raw, body in ops.get("added", {}).items():
        if raw.endswith("/"):
            dirs.add(hp(raw))
        else:
            files[hp(raw)] = body.encode()
    for path in files:
        dirs |= parents(path)
    for path in list(dirs):
        dirs |= parents(path + "/x")
    return files, dirs


def check_script(files, dirs, ops):
    """Build the zsh check script: exact file contents, exact folders, then any output rules."""
    ignore = [hp(p) for p in ops.get("ignore", [])]
    optional = [hp(p) for p in ops.get("opt_dirs", [])]
    want_files = "\n".join(
        f"{hashlib.md5(body).hexdigest()} ./{path}" for path, body in files.items() if path not in ignore
    )
    want_dirs = "\n".join(f"./{d}" for d in dirs if d not in optional)
    drop_files = "".join(f" | grep -vF -e {q(' ./' + p)}" for p in ignore)
    drop_dirs = " | grep -vxF -e ." + "".join(f" -e {q('./' + d)}" for d in optional)
    lines = [
        'cd "$HOME" || exit 1',
        f"got=$(find . {PRUNE} -type f -exec md5 -r {{}} +{drop_files} | sort)",
        "want=$(sort <<'EOF_WANT'\n" + want_files + "\nEOF_WANT\n)",
        '[[ "$got" == "$want" ]] || exit 1',
    ]
    if ops.get("dirs", "exact") == "exact":
        lines += [
            f"gotd=$(find . {PRUNE} -type d -print{drop_dirs} | sort)",
            "wantd=$(sort <<'EOF_WANT'\n" + want_dirs + "\nEOF_WANT\n)",
            '[[ "$gotd" == "$wantd" ]] || exit 1',
        ]
    for name in ops.get("out_has", []):
        lines.append(f'grep -qF -- {q(name)} "$MEANT_STDOUT" || exit 1')
    for name in ops.get("out_lacks", []):
        lines.append(f'grep -qF -- {q(name)} "$MEANT_STDOUT" && exit 1')
    if "out_num" in ops:
        lines.append(
            f"""[[ "$(grep -Eo '[0-9]+' "$MEANT_STDOUT" | tr '\\n' ' ')" == "{ops['out_num']} " ]] || exit 1"""
        )
    if "out_lines" in ops:
        lines.append(f'[[ $(grep -c . "$MEANT_STDOUT") -eq {ops["out_lines"]} ]] || exit 1')
    if "out_order" in ops:
        lines.append("last=0")
        for name in ops["out_order"]:
            lines.append(f'n=$(grep -nF -- {q(name)} "$MEANT_STDOUT" | head -1 | cut -d: -f1)')
            lines.append('[[ -n "$n" && "$n" -gt "$last" ]] || exit 1; last=$n')
    if ops.get("extra_check"):
        lines.append(ops["extra_check"])
    lines.append("exit 0")
    return "\n".join(lines) + "\n"


def C(category, level, request, tree, ref, wrong, alt, kind="changes", extra_setup="", **ops):
    """Register one case."""
    files, dirs, times = parse(tree)
    end_files, end_dirs = apply_ops(files, dirs, ops)
    CASES.append(
        {
            "category": category,
            "level": level,
            "request": request,
            "setup": setup_script(files, dirs, times, extra_setup),
            "reference": ref,
            "wrong": wrong,
            "alt": alt,
            "check": check_script(end_files, end_dirs, ops),
            "kind": kind,
        }
    )
