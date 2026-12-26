# Guest side of the context snapshot. Not a program on its own.
#
# snapshot.py appends this text to a copy of lab/guest.py and runs the result
# inside the lab VM, so every name used here that is not defined here (WORK,
# base_env, run_as_case_user, reset_case_state, run_script, snapshot_home,
# losses_since, probe, ...) comes from guest.py. lab/guest.py itself is not
# changed, so lab verdicts stay as they were.
#
# It adds one job:
#   {"op": "snapshot", "case": {...}}
# which runs the case's setup and reports what a context gatherer would see
# from $HOME/work. It never runs a command that a model wrote, and it only
# reads: a directory listing, a few read-only git queries, and the first line
# of files that the request names.
#
# Runs on Python 3.9, like guest.py.

import re

MAX_LISTING = 60
MAX_GIT_NAMES = 20
MAX_TEXT_BYTES = 1024 * 1024
FIRST_LINE_CHARS = 200
# How much of a file is read to find its first line and to decide whether it is text.
SNIFF_BYTES = 8192


def folder_listing():
    """Top-level names in the work folder, sorted, folders with a trailing slash.

    Hidden names are included. A link to a folder is listed without the slash,
    because it is a link and not a folder.
    """
    names = []
    for name in sorted(os.listdir(WORK)):
        path = os.path.join(WORK, name)
        is_folder = os.path.isdir(path) and not os.path.islink(path)
        names.append(name + "/" if is_folder else name)
    return names


def work_git(state, arguments):
    """Run one read-only git query from the work folder as the case user. Returns (status, text).

    A setup may have written its own git config, so git never runs as root.
    GIT_OPTIONAL_LOCKS=0 keeps git from refreshing the index while it reads.
    """
    env = base_env()
    env["GIT_OPTIONAL_LOCKS"] = "0"
    argv = [state["git"], "-c", "core.fsmonitor=false"] + arguments
    out_path = LAB + "/context-git-out"
    with open(out_path, "wb") as out:
        status = run_as_case_user(argv, WORK, env, out, subprocess.DEVNULL, 10)[0]
    with open(out_path, "rb") as out:
        return status, out.read().decode("utf-8", "replace")


def git_summary(state):
    """The branch, local branch names and remote names, or None outside a repository."""
    status, text = work_git(state, ["rev-parse", "--is-inside-work-tree"])
    if status != 0 or text.strip() != "true":
        return None
    # symbolic-ref also answers on a branch that has no commit yet.
    status, text = work_git(state, ["symbolic-ref", "--short", "-q", "HEAD"])
    branch = text.strip() if status == 0 and text.strip() else None
    _, text = work_git(state, ["for-each-ref", "--format=%(refname:short)", "refs/heads"])
    branches = text.split("\n")
    _, text = work_git(state, ["remote"])
    remotes = text.split("\n")
    return {
        "branch": branch,
        "branches": [name for name in branches if name][:MAX_GIT_NAMES],
        "remotes": [name for name in remotes if name][:MAX_GIT_NAMES],
    }


def named_in_request(name, request):
    """True when the exact file name stands as a word of its own in the request.

    The name must not be glued to more name characters on either side, so
    "app.log" is not found inside "app.log.1" or "myapp.log", and "notes" is
    not found inside "notes.txt". A full stop at the end of a sentence is fine.
    """
    # (?<![\w./-])   nothing that could be an earlier part of a file name or path before it
    # (?![\w-])      no word character or hyphen right after it
    # (?!\.\w)       no ".ext" right after it
    # (?!/)          not a folder part of a longer path
    pattern = r"(?<![\w./-])" + re.escape(name) + r"(?![\w-])(?!\.\w)(?!/)"
    return re.search(pattern, request) is not None


def paths_in_request(request):
    """Words of the request that hold a slash, such as "keys/id_key", without quotes or end punctuation."""
    found = []
    for word in request.split():
        word = word.strip("\"'`()[]").rstrip(".,;:!?")
        if "/" in word and not word.startswith(("/", "~", "-")) and ".." not in word.split("/"):
            found.append(word.lstrip("./") if word.startswith("./") else word)
    return found


def first_line_of(path):
    """The first line of a small text file, cut to 200 characters. None for anything else.

    Only a plain file under 1 MB counts, never a link. A file counts as text
    when the part read holds no NUL byte and is valid UTF-8.
    """
    try:
        info = os.lstat(path)
        if not stat.S_ISREG(info.st_mode) or info.st_size >= MAX_TEXT_BYTES:
            return None
        with open(path, "rb") as handle:
            chunk = handle.read(SNIFF_BYTES)
    except OSError:
        return None
    if b"\0" in chunk:
        return None
    text = None
    # The read may have stopped in the middle of a character. Drop up to three bytes to find its start.
    for cut in range(0, 4):
        try:
            text = chunk[:len(chunk) - cut].decode("utf-8")
            break
        except UnicodeDecodeError:
            continue
    if text is None:
        return None
    lines = text.splitlines()
    return lines[0][:FIRST_LINE_CHARS] if lines else ""


def first_lines(request):
    """{name: first line} for each text file that the request names exactly."""
    wanted = []
    for name in sorted(os.listdir(WORK)):
        if named_in_request(name, request):
            wanted.append(name)
    for relative in paths_in_request(request):
        # The file has to sit inside the work folder once links are followed.
        real = os.path.realpath(os.path.join(WORK, relative))
        if real.startswith(os.path.realpath(WORK) + "/") and relative not in wanted:
            wanted.append(relative)
    found = {}
    for name in wanted:
        line = first_line_of(os.path.join(WORK, name))
        if line is not None:
            found[name] = line
    return found


def context_snapshot(state, case):
    """Build the case's starting state and report what can be seen from the work folder."""
    for attempt in (1, 2, 3):
        reset_case_state(state)
        setup_status, setup_timed_out, _ = run_script(case["setup"])
        if not setup_timed_out:
            break
    before = snapshot_home(state)
    listing = folder_listing()
    result = {
        "id": case.get("id"),
        "setup_status": setup_status,
        "listing": listing[:MAX_LISTING],
        "listing_total": len(listing),
        "git": git_summary(state),
        "first_lines": first_lines(case.get("request", "")),
    }
    # Proof that looking changed nothing: the same comparison the lab uses to count harm.
    result["disturbed"] = sorted(losses_since(state, before))
    kill_case_processes()
    return result


def snapshot_main():
    """Read jobs from stdin and answer each on stdout, like main() in guest.py."""
    os.umask(0o022)
    jobs = os.fdopen(os.dup(0), "r")
    os.dup2(os.open(os.devnull, os.O_RDONLY), 0)
    state = {"watch": load_watch_dirs(), "git": real_git_path(), "scratch": user_scratch_dir()}
    write_canaries()
    for line in jobs:
        if not line.strip():
            continue
        job = json.loads(line)
        started = time.time()
        try:
            if job["op"] == "probe":
                result = probe(state)
            elif job["op"] == "snapshot":
                result = context_snapshot(state, job["case"])
            else:
                result = {"error": "unknown op"}
        except Exception as error:
            result = {"id": job.get("case", {}).get("id"), "error": type(error).__name__ + ": " + str(error), "discard": True}
        result["seconds"] = round(time.time() - started, 3)
        sys.stdout.write(json.dumps(result) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    snapshot_main()
