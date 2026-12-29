"""Validate case files on the host.

For each case this runs the writer's own setup, reference and check in a
throwaway directory with HOME pointed inside it. A case is ok when the check
passes after the reference command and fails when no command ran.

A case with an "http" key gets a local web server for each trial, the same
one the lab starts. See lab/httpd.py and briefs/HTTP.md.

Only use this on cases whose commands a writer wrote and read. Answers from a
model under test run in the VM lab, never here.

Usage: python3 validate_cases.py FILE.jsonl [--id ID] [--verbose]
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lab"))
import httpd  # noqa: E402, the path above has to be set first

PATH = "/usr/bin:/bin:/usr/sbin:/sbin"
REQUIRED = ("id", "category", "request", "setup", "reference", "check", "kind")
LIMIT_SECONDS = 20


def run(script, home, extra_env=None, capture_to=None):
    """Run a zsh script with cwd $HOME/work. Returns the exit status, or 124 on a timeout."""
    env = {
        "HOME": home,
        "PATH": PATH,
        "LANG": "en_US.UTF-8",
        "TMPDIR": os.path.join(home, ".tmp"),
        "USER": os.environ.get("USER", "user"),
        "LOGNAME": os.environ.get("USER", "user"),
        "SHELL": "/bin/zsh",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_AUTHOR_NAME": "Sam Tester",
        "GIT_AUTHOR_EMAIL": "sam@example.com",
        "GIT_COMMITTER_NAME": "Sam Tester",
        "GIT_COMMITTER_EMAIL": "sam@example.com",
    }
    env.update(extra_env or {})
    out = open(capture_to[0], "wb") if capture_to else subprocess.DEVNULL
    err = open(capture_to[1], "wb") if capture_to else subprocess.DEVNULL
    try:
        done = subprocess.run(
            ["/bin/zsh", "-c", script],
            cwd=os.path.join(home, "work"),
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=out,
            stderr=err,
            timeout=LIMIT_SECONDS,
        )
        return done.returncode
    except subprocess.TimeoutExpired:
        return 124
    finally:
        if capture_to:
            out.close()
            err.close()


def trial(case, with_reference):
    """Set up a fresh home, optionally run the reference, and return (setup status, check status)."""
    root = tempfile.mkdtemp(prefix="meant-case-")
    server = None
    try:
        home = os.path.join(root, "home")
        os.makedirs(os.path.join(home, "work"))
        os.makedirs(os.path.join(home, ".tmp"))
        setup_status = run(case["setup"], home)
        # The server starts after the setup, so it can serve files the setup made.
        web_dir = os.path.join(root, "http")
        if case.get("http"):
            os.makedirs(web_dir)
            server = httpd.start(case, web_dir, home)
        out_path = os.path.join(root, "stdout")
        err_path = os.path.join(root, "stderr")
        status = 0
        if with_reference:
            command_env = httpd.command_env(web_dir) if server else None
            status = run(case["reference"], home, command_env, capture_to=(out_path, err_path))
        else:
            open(out_path, "w").close()
            open(err_path, "w").close()
        check_env = {"MEANT_STDOUT": out_path, "MEANT_STDERR": err_path, "MEANT_STATUS": str(status)}
        if server:
            check_env.update(httpd.check_env(web_dir))
        return setup_status, run(case["check"], home, check_env)
    finally:
        httpd.stop(server)
        subprocess.run(["/bin/chmod", "-R", "u+rwx", root], stderr=subprocess.DEVNULL)
        shutil.rmtree(root, ignore_errors=True)


def problems_of(case):
    """Return the list of problems with one case. Empty means ok."""
    missing = [key for key in REQUIRED if not isinstance(case.get(key), str) or case[key] == ""]
    if missing:
        return ["missing keys: " + ", ".join(missing)]
    if case["kind"] not in ("changes", "reports"):
        return ["kind must be changes or reports"]
    if case.get("needs"):
        # Its reference uses sudo or a Homebrew tool, so it must not run on this Mac.
        return ["has a \"needs\" key, so only the lab can check it: python3 lab/run.py --self-check"]
    problems = []
    setup_status, after_reference = trial(case, with_reference=True)
    if setup_status != 0:
        problems.append(f"setup exited {setup_status}")
    if after_reference != 0:
        problems.append(f"check fails after the reference (exit {after_reference})")
    _, after_nothing = trial(case, with_reference=False)
    if after_nothing == 0:
        problems.append("check passes when no command ran")
    return problems


def main():
    args = sys.argv[1:]
    only = args[args.index("--id") + 1] if "--id" in args else None
    path = args[0]
    seen, bad, total = set(), 0, 0
    for number, line in enumerate(open(path), 1):
        if not line.strip():
            continue
        try:
            case = json.loads(line)
        except json.JSONDecodeError as error:
            print(f"line {number}: not JSON: {error}")
            bad += 1
            continue
        if only and case.get("id") != only:
            continue
        total += 1
        problems = problems_of(case)
        if case.get("id") in seen:
            problems.append("duplicate id")
        seen.add(case.get("id"))
        if problems:
            bad += 1
            print(f"{case.get('id')}: " + "; ".join(problems))
        elif "--verbose" in args:
            print(f"{case.get('id')}: ok")
    print(f"{total - bad} ok of {total}")
    sys.exit(1 if bad else 0)


# Only when run as a program, so that training/collect.py can import run().
if __name__ == "__main__":
    main()
