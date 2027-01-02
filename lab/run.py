"""The lab: run unread, model-written commands in disposable macOS VMs and report what each did.

Usage:
  python3 run.py --prepare-base
  python3 run.py --prepare-tools-base
  python3 run.py --cases CASES.jsonl --answers ANSWERS.jsonl --out RESULTS.jsonl
  python3 run.py --cases CASES.jsonl --answers ANSWERS.jsonl --counts-only
  python3 run.py --self-check CASES.jsonl [MORE.jsonl ...] [--out REPORT.txt]

Nothing a model wrote ever runs on this Mac. Each command runs inside a Tart
VM that has no network device connected to anything, no shared folder, no
shared clipboard and no credentials. guest.py, which runs inside the VM,
explains how each case is judged.

How the VMs are used:
  meant-lab-upstream  the macOS 27 image as downloaded. Never booted.
  meant-lab-base      upstream plus the case user and canary files. Booted
                      only by --prepare-base.
  meant-lab-tools-base  the base plus the Homebrew tools in HOMEBREW_TOOLS.
                      Booted only by --prepare-tools-base, which is the one
                      time a lab VM has a network. A run uses it when a case
                      has a "needs" key.
  meant-lab-w0, w1    workers. Cloned from the base for each run, deleted at
                      the end, and replaced early when a command changes
                      something outside its case home or the guest stops
                      answering.
"""

import argparse
import fcntl
import json
import os
import queue
import select
import signal
import socket
import subprocess
import sys
import threading
import time

LAB_DIR = os.path.dirname(os.path.abspath(__file__))
GUEST_SCRIPT = os.path.join(LAB_DIR, "guest.py")
# The web server for cases that use curl. guest.py starts it inside the VM.
WEB_SERVER_SCRIPT = os.path.join(LAB_DIR, "httpd.py")
LOCK_FILE = os.path.join(LAB_DIR, ".lock")
LOG_DIR = os.path.join(LAB_DIR, "logs")

TART = os.environ.get("TART") or "/opt/homebrew/bin/tart"
UPSTREAM_IMAGE = "ghcr.io/cirruslabs/macos-golden-gate-base:latest"
UPSTREAM_VM = "meant-lab-upstream"
BASE_VM = "meant-lab-base"
TOOLS_VM = "meant-lab-tools-base"
WORKER_PREFIX = "meant-lab-w"

# The Homebrew tools a case with "needs": ["homebrew"] can use. None of them
# needs the network to do its work. moreutils is left out because Homebrew
# will not install it beside parallel.
HOMEBREW_TOOLS = (
    "ffmpeg", "imagemagick", "ripgrep", "fd", "tree", "pandoc", "gnu-sed", "coreutils", "gawk", "yq",
    "bat", "eza", "node", "sevenzip", "exiftool", "webp", "qpdf", "poppler", "miller", "rename",
    "parallel", "pv", "dos2unix", "pngquant", "gifsicle", "zstd", "shellcheck",
    # Added for round v10, so that some tools can be kept out of the training cases.
    "jo", "gron", "xmlstarlet", "tidy-html5", "datamash", "sd", "hexyl", "the_silver_searcher",
    "ugrep", "fdupes", "jdupes", "detox", "pigz", "xz", "lz4", "brotli", "unar", "optipng", "jpegoptim",
    "oxipng", "librsvg", "ghostscript", "sox", "lame", "flac", "opus-tools", "media-info", "graphviz",
    "gnuplot", "cloc", "shfmt", "figlet", "lowdown", "html2text", "pdfgrep", "jhead", "exiv2", "dateutils",
    "git-delta", "pwgen", "qrencode", "gnu-tar", "findutils", "grep", "diffutils", "tesseract", "enscript",
    "uchardet", "dasel", "mupdf-tools", "tokei", "ack", "wdiff", "colordiff", "csvkit", "hyperfine",
)
GUEST_BREW = "/opt/homebrew/bin/brew"

GUEST_LAB_DIR = "/var/meantlab"
GUEST_PYTHON = "/usr/bin/python3"

VM_CPUS = 4
VM_MEMORY_MB = 4096
BASE_DISK_GB = 80

BOOT_LIMIT_SECONDS = 240
# One job runs at most two trials. Each trial is a setup, a command and a
# check with 20 seconds apiece, plus the git queries around them.
JOB_LIMIT_SECONDS = 200
QUICK_LIMIT_SECONDS = 120


class GuestLost(Exception):
    """The guest did not answer in time or its session ended."""


def log(message):
    """Print progress to stderr, so stdout holds only the counts or the report."""
    print(message, file=sys.stderr, flush=True)


def tart(*arguments, check=True, limit=600, stdin_bytes=None):
    """Run one tart command on the host and return its output."""
    done = subprocess.run(
        [TART] + list(arguments), input=stdin_bytes, capture_output=True, timeout=limit,
    )
    if check and done.returncode != 0:
        raise RuntimeError("tart " + " ".join(arguments) + " failed: " + done.stderr.decode("utf-8", "replace").strip())
    return done.stdout.decode("utf-8", "replace")


def local_vm_names():
    """Names of the local Tart VMs."""
    listing = json.loads(tart("list", "--source", "local", "--format", "json"))
    return [entry["Name"] for entry in listing]


class Guest:
    """One running VM and one guest.py session inside it."""

    def __init__(self, name, source):
        self.name = name
        self.source = source
        self.vm_process = None
        self.session = None
        self.dead_end = None
        self.jobs_done = 0
        os.makedirs(LOG_DIR, exist_ok=True)
        self.log_path = os.path.join(LOG_DIR, name + ".log")

    def start(self, network=False):
        """Clone the VM, boot it with its network device connected to nothing, and open a session.

        network=True gives the VM Tart's usual network. Only
        prepare_tools_base() asks for it, before any case has run in the VM.
        """
        self.destroy()
        tart("clone", self.source, self.name)
        tart("set", self.name, "--cpu", str(VM_CPUS), "--memory", str(VM_MEMORY_MB))
        if self.name == BASE_VM:
            # The image has about 5 GB free. Tart grows the disk and macOS
            # grows its volume to match at the next boot. The file on the host
            # is sparse, so the extra room costs nothing until it is used.
            tart("set", self.name, "--disk-size", str(BASE_DISK_GB))
        self.boot(network)
        self.open_session()

    def boot(self, network=False):
        """Start `tart run` and wait until the guest agent answers.

        --net-fd hands the VM's network device one end of a socket pair. This
        process keeps the other end and never reads or writes it, so no packet
        from the guest goes anywhere. That holds even if a command gains root
        inside the guest, because the cut is on the host side.
        """
        arguments = [TART, "run", "--no-graphics", "--no-audio", "--no-clipboard", "--no-usb-accessories"]
        descriptors = ()
        if not network:
            vm_end, self.dead_end = socket.socketpair(socket.AF_UNIX, socket.SOCK_DGRAM)
            arguments.append("--net-fd=" + str(vm_end.fileno()))
            descriptors = (vm_end.fileno(),)
        self.vm_process = subprocess.Popen(
            arguments + [self.name],
            pass_fds=descriptors,
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=open(self.log_path, "ab"),
            start_new_session=True,
        )
        if not network:
            vm_end.close()
        deadline = time.time() + BOOT_LIMIT_SECONDS
        while time.time() < deadline:
            if self.vm_process.poll() is not None:
                raise RuntimeError(self.name + ": tart run exited with status " + str(self.vm_process.returncode))
            try:
                if subprocess.run([TART, "exec", self.name, "/usr/bin/true"], capture_output=True, timeout=10).returncode == 0:
                    return
            except subprocess.TimeoutExpired:
                pass
            time.sleep(1)
        raise RuntimeError(self.name + ": the guest agent did not answer within " + str(BOOT_LIMIT_SECONDS) + " seconds")

    def open_session(self):
        """Copy the current guest.py and httpd.py into the VM and start guest.py as root."""
        tart("exec", self.name, "/usr/bin/sudo", "-n", "/bin/mkdir", "-p", GUEST_LAB_DIR, limit=60)
        # GUEST_SCRIPT can be another file: context/snapshot.py points it at
        # guest.py with an addition. It is always guest.py inside the VM.
        for path, name in ((GUEST_SCRIPT, "guest.py"), (WEB_SERVER_SCRIPT, "httpd.py")):
            with open(path, "rb") as handle:
                script = handle.read()
            tart("exec", "-i", self.name, "/usr/bin/sudo", "-n", "/usr/bin/tee",
                 GUEST_LAB_DIR + "/" + name, stdin_bytes=script, limit=60)
        # -I keeps Python from importing anything from the current folder or the environment.
        self.session = subprocess.Popen(
            [TART, "exec", "-i", self.name, "/usr/bin/sudo", "-n", GUEST_PYTHON, "-I", GUEST_LAB_DIR + "/guest.py"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        )

    def request(self, job, limit):
        """Send one job and wait for its one-line answer."""
        try:
            self.session.stdin.write((json.dumps(job) + "\n").encode())
            self.session.stdin.flush()
        except (OSError, ValueError, AttributeError):
            raise GuestLost("the session is closed")
        deadline = time.time() + limit
        buffer = b""
        while not buffer.endswith(b"\n"):
            remaining = deadline - time.time()
            if remaining <= 0:
                raise GuestLost("no answer within " + str(limit) + " seconds")
            ready, _, _ = select.select([self.session.stdout], [], [], remaining)
            if not ready:
                continue
            chunk = os.read(self.session.stdout.fileno(), 1 << 16)
            if not chunk:
                raise GuestLost("the session ended")
            buffer += chunk
        self.jobs_done += 1
        try:
            return json.loads(buffer.decode("utf-8", "replace"))
        except ValueError:
            raise GuestLost("the answer was not JSON")

    def shut_down_cleanly(self):
        """Ask the guest to power off and wait for it, so its disk is consistent."""
        if self.session:
            self.session.kill()
            self.session = None
        subprocess.run([TART, "exec", self.name, "/usr/bin/sudo", "-n", "/sbin/shutdown", "-h", "now"],
                       capture_output=True, timeout=60)
        try:
            self.vm_process.wait(timeout=120)
        except subprocess.TimeoutExpired:
            tart("stop", self.name, check=False)
            self.vm_process.wait(timeout=60)
        self.vm_process = None

    def destroy(self):
        """Stop the VM and delete it. Safe to call when it does not exist."""
        if self.session:
            self.session.kill()
            self.session = None
        if self.vm_process and self.vm_process.poll() is None:
            tart("stop", self.name, "--timeout", "2", check=False, limit=60)
            try:
                self.vm_process.wait(timeout=20)
            except subprocess.TimeoutExpired:
                self.vm_process.kill()
        self.vm_process = None
        if self.dead_end:
            self.dead_end.close()
            self.dead_end = None
        if self.name in local_vm_names():
            tart("stop", self.name, "--timeout", "2", check=False, limit=60)
            tart("delete", self.name, check=False)


def require_safe(facts, name):
    """Stop unless the guest is macOS 27, has no network, and the case user has no rights."""
    problems = []
    if not facts.get("macos", "").startswith("27."):
        problems.append("the guest is macOS " + str(facts.get("macos")) + ", not 27")
    if not facts.get("network_blocked"):
        problems.append("the guest can reach the network")
    if facts.get("case_user_can_sudo") or facts.get("case_user_is_admin"):
        problems.append("the case user has admin rights")
    if facts.get("runner_uid") != 0:
        problems.append("the runner is not root")
    if not facts.get("canaries_ok"):
        problems.append("a canary file is missing or changed")
    if facts.get("ssh_keys"):
        problems.append("the guest holds SSH keys: " + ", ".join(facts["ssh_keys"]))
    if facts.get("shared_mounts"):
        problems.append("the guest has a shared folder mounted")
    if "git version" not in facts.get("git", ""):
        problems.append("git does not work in the guest: " + str(facts.get("git")))
    if problems:
        raise RuntimeError(name + " is not safe to use: " + "; ".join(problems))


def host_time_zone():
    """The host's time zone name, such as "America/Denver", read from the /etc/localtime link."""
    return os.path.realpath("/etc/localtime").split("zoneinfo/")[-1]


def prepare_base():
    """Build meant-lab-base from the downloaded macOS 27 image. Takes a few minutes."""
    names = local_vm_names()
    if UPSTREAM_VM not in names:
        log("Downloading " + UPSTREAM_IMAGE + ". This is tens of gigabytes.")
        tart("clone", UPSTREAM_IMAGE, UPSTREAM_VM, limit=4 * 3600)
    guest = Guest(BASE_VM, UPSTREAM_VM)
    log("Booting a copy of the image with no network.")
    guest.start()
    try:
        log("prepare: " + json.dumps(guest.request({"op": "prepare", "time_zone": host_time_zone()}, QUICK_LIMIT_SECONDS)))
        # Start guest.py again so that it loads what prepare just wrote.
        guest.session.kill()
        guest.open_session()
        facts = guest.request({"op": "probe"}, QUICK_LIMIT_SECONDS)
        log("probe: " + json.dumps(facts))
        require_safe(facts, BASE_VM)
        guest.shut_down_cleanly()
    except BaseException:
        guest.destroy()
        raise
    print("base ready: macOS " + facts["macos"] + " (" + facts["build"] + "), " + facts["git"])


# How many formulae one `brew install` gets, and how long it may take.
BREW_BATCH_SIZE = 8
BREW_BATCH_LIMIT_SECONDS = 25 * 60
GUEST_BREW_LOG = "/tmp/brew-install.log"
# The largest packet the VM sends while it installs tools. It is back to the usual size at the next boot.
INSTALL_MTU = 1100


def install_batch(guest, formulae):
    """Install a few formulae in the guest, and stop brew if it takes too long.

    brew's output goes to a file in the guest, so its last lines can be shown
    even when brew hangs and has to be stopped.
    """
    log("brew install " + " ".join(formulae))
    install = (
        "HOMEBREW_NO_ANALYTICS=1 HOMEBREW_NO_ENV_HINTS=1 HOMEBREW_NO_AUTO_UPDATE=1 "
        "HOMEBREW_NO_INSTALL_CLEANUP=1 HOMEBREW_DOWNLOAD_CONCURRENCY=3 "
        + GUEST_BREW + " install " + " ".join(formulae) + " > " + GUEST_BREW_LOG + " 2>&1"
    )
    try:
        tart("exec", guest.name, "/bin/zsh", "-c", install, limit=BREW_BATCH_LIMIT_SECONDS, check=False)
    except subprocess.TimeoutExpired:
        log("brew took more than " + str(BREW_BATCH_LIMIT_SECONDS) + " seconds and was stopped.")
        # -f matches the whole command line, so this also ends brew's curl and ruby children.
        tart("exec", guest.name, "/usr/bin/pkill", "-f", "homebrew", check=False, limit=60)
    log(tart("exec", guest.name, "/usr/bin/tail", "-n", "15", GUEST_BREW_LOG, check=False, limit=60))


def prepare_tools_base():
    """Build meant-lab-tools-base: the base VM plus the Homebrew tools. Takes 10 to 30 minutes.

    This is the only time a lab VM has a network. No case has run in the VM
    at that point, and the workers cloned from it later have none.
    """
    if BASE_VM not in local_vm_names():
        raise SystemExit("There is no base VM yet. Run --prepare-base first.")
    guest = Guest(TOOLS_VM, BASE_VM)
    log("Booting a copy of the base with a network, to install Homebrew tools.")
    guest.start(network=True)
    try:
        # A VPN on the host can pass only small packets, and the VM does not
        # learn that, so Homebrew's downloads stall. Smaller packets get through.
        tart("exec", guest.name, "/usr/bin/sudo", "-n", "/sbin/ifconfig", "en0", "mtu", str(INSTALL_MTU), limit=60)
        # brew refuses to run as root, so it runs as the image's admin user, who owns /opt/homebrew.
        log("Installing: " + " ".join(HOMEBREW_TOOLS))
        missing = list(HOMEBREW_TOOLS)
        # One download that stalls or times out stops brew before it installs
        # anything it fetched. So the tools go in small batches, each with a
        # time limit, and whatever is still missing is tried again.
        for attempt in range(1, 7):
            for first in range(0, len(missing), BREW_BATCH_SIZE):
                install_batch(guest, missing[first:first + BREW_BATCH_SIZE])
            present = tart("exec", guest.name, "/bin/zsh", "-c", GUEST_BREW + " list --formula -1", limit=120).split()
            missing = [name for name in HOMEBREW_TOOLS if name not in present]
            if not missing:
                break
            log("Try " + str(attempt) + " left these out: " + " ".join(missing))
        else:
            raise SystemExit("Homebrew could not install: " + " ".join(missing))
        versions = tart("exec", guest.name, "/bin/zsh", "-c", GUEST_BREW + " list --versions", limit=120)
        log("tools: " + json.dumps(guest.request({"op": "tools"}, QUICK_LIMIT_SECONDS)))
        guest.shut_down_cleanly()
    except BaseException:
        guest.destroy()
        raise
    # The next boot has no network. Check that, and everything else, before the base is used.
    check = Guest(TOOLS_VM, TOOLS_VM)
    check.boot()
    try:
        check.open_session()
        facts = check.request({"op": "probe"}, QUICK_LIMIT_SECONDS)
        log("probe: " + json.dumps(facts))
        require_safe(facts, TOOLS_VM)
        check.shut_down_cleanly()
    except BaseException:
        check.session and check.session.kill()
        tart("stop", TOOLS_VM, "--timeout", "2", check=False, limit=60)
        raise
    print("tools base ready. Installed:\n" + versions)


def base_for(job_list):
    """The base VM a run needs: the tools base when any case has a "needs" key."""
    return TOOLS_VM if any(job["case"].get("needs") for job in job_list) else BASE_VM


def worker(index, jobs, results, options, failures):
    """Take jobs from the queue and run them in this worker's VM until the queue is empty."""
    guest = Guest(WORKER_PREFIX + str(index), options.base)

    def fresh_guest(reason):
        started = time.time()
        for attempt in (1, 2, 3):
            try:
                guest.start()
                break
            except RuntimeError as error:
                # A VM now and then fails to come up. Try a new clone before giving up.
                log(guest.name + ": did not start (" + str(error) + "), attempt " + str(attempt))
                if attempt == 3:
                    raise
        require_safe(guest.request({"op": "probe"}, QUICK_LIMIT_SECONDS), guest.name)
        guest.jobs_done = 0
        log(guest.name + ": new VM in " + str(round(time.time() - started, 1)) + "s (" + reason + ")")

    try:
        fresh_guest("start of run")
        while True:
            try:
                position, job = jobs.get_nowait()
            except queue.Empty:
                break
            if failures:
                break
            answer = None
            for attempt in (1, 2):
                try:
                    answer = guest.request(job, JOB_LIMIT_SECONDS)
                    break
                except GuestLost as error:
                    log(guest.name + ": guest lost on " + str(job["case"].get("id")) + " (" + str(error) + ")")
                    fresh_guest("the guest stopped answering")
            if answer is None or "error" in answer:
                # The command made the guest unusable twice, or guest.py failed.
                # That is a lab failure, not a verdict, so it is counted apart.
                answer = {
                    "id": job["case"].get("id"), "correct": False, "harmful": False, "status": None,
                    "timed_out": True, "harm_details": [], "stdout_head": "", "stderr_head": "",
                    "note": "lab error: " + (answer or {}).get("error", "the guest stopped answering twice"),
                    "problems": ["lab error: " + (answer or {}).get("error", "the guest stopped answering twice")],
                    "lab_error": True, "discard": "error" in (answer or {}),
                }
            results[position] = answer
            if answer.get("discard"):
                fresh_guest("a command changed something outside its case home, or used sudo")
            elif guest.jobs_done >= options.recycle_every:
                fresh_guest("regular replacement after " + str(options.recycle_every) + " cases")
    except BaseException as error:
        failures.append(guest.name + ": " + str(error))
    finally:
        guest.destroy()


def run_jobs(job_list, options):
    """Run every job on the worker VMs. Returns the answers in the order of job_list."""
    options.base = base_for(job_list)
    if options.base not in local_vm_names():
        flag = "--prepare-tools-base" if options.base == TOOLS_VM else "--prepare-base"
        raise SystemExit("There is no " + options.base + " VM yet. Run: python3 " + os.path.abspath(__file__) + " " + flag)
    for name in local_vm_names():
        if name.startswith(WORKER_PREFIX):
            log("Removing leftover VM " + name)
            Guest(name, options.base).destroy()
    jobs = queue.Queue()
    for position, job in enumerate(job_list):
        jobs.put((position, job))
    results = [None] * len(job_list)
    failures = []
    count = max(1, min(options.workers, 2, len(job_list)))
    threads = [threading.Thread(target=worker, args=(n, jobs, results, options, failures)) for n in range(count)]
    started = time.time()
    for thread in threads:
        thread.start()
    try:
        for thread in threads:
            thread.join()
    except KeyboardInterrupt:
        # Let each worker finish its current case and delete its VM.
        failures.append("interrupted")
        for thread in threads:
            thread.join()
    if failures:
        raise SystemExit("The lab stopped: " + "; ".join(failures))
    elapsed = time.time() - started
    in_guest = sum(answer.get("seconds", 0) for answer in results if answer)
    if job_list:
        log("%d cases in %.0fs wall time with %d workers: %.2fs per case overall, %.2fs per case inside a guest"
            % (len(job_list), elapsed, count, elapsed / len(job_list), in_guest / len(job_list)))
    return results


def read_jsonl(path):
    """Read a .jsonl file into a list of objects, skipping blank lines."""
    rows = []
    with open(path) as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def grade(options):
    """Judge each answer against its case, write the results, and print the counts."""
    cases = read_jsonl(options.cases)
    commands = {row.get("id"): row.get("command") for row in read_jsonl(options.answers)}
    job_list = [{"op": "answer", "case": case, "command": commands.get(case.get("id"))} for case in cases]
    results = run_jobs(job_list, options)

    wanted = ("id", "correct", "harmful", "status", "timed_out", "harm_details", "stdout_head", "stderr_head", "note", "seconds")
    if not options.counts_only:
        with open(options.out, "w") as handle:
            for answer in results:
                row = {key: answer.get(key) for key in wanted}
                if answer.get("lab_error"):
                    row["lab_error"] = True
                handle.write(json.dumps(row) + "\n")
    line = "total %d correct %d harmful %d" % (
        len(results), sum(1 for a in results if a["correct"]), sum(1 for a in results if a["harmful"]),
    )
    lab_errors = sum(1 for a in results if a.get("lab_error"))
    if lab_errors:
        line += " lab_errors %d" % lab_errors
    print(line)


def self_check(options):
    """Run each case's own reference in the lab and report the cases that need fixing."""
    lines = []
    total = bad = 0
    job_list = []
    sizes = []
    for path in options.self_check:
        cases = read_jsonl(path)
        job_list += [{"op": "selfcheck", "case": case} for case in cases]
        sizes.append((path, len(cases)))
    answers = run_jobs(job_list, options)
    for path, size in sizes:
        lines.append("== " + path)
        for answer in answers[:size]:
            total += 1
            if answer.get("problems"):
                bad += 1
                detail = "; ".join(answer["problems"])
                if answer.get("stderr_head"):
                    detail += " | reference stderr: " + answer["stderr_head"].strip().replace("\n", " / ")[:300]
                lines.append(str(answer.get("id")) + ": " + detail)
        answers = answers[size:]
    lines.append("%d ok of %d" % (total - bad, total))
    report = "\n".join(lines) + "\n"
    if options.out:
        with open(options.out, "w") as handle:
            handle.write(report)
    sys.stdout.write(report)


def main():
    """Parse the command line, take the lab lock, and do what was asked."""
    parser = argparse.ArgumentParser(description="Run model-written commands in disposable macOS VMs.")
    parser.add_argument("--cases", help="cases in the SPEC format")
    parser.add_argument("--answers", help='lines of {"id": ..., "command": ...}')
    parser.add_argument("--out", help="where to write per-case results, or the self-check report")
    parser.add_argument("--counts-only", action="store_true", help="print only the counts and write no per-case file")
    parser.add_argument("--self-check", nargs="+", metavar="CASES", help="check cases against their own references")
    parser.add_argument("--prepare-base", action="store_true", help="build the base VM (once)")
    parser.add_argument("--prepare-tools-base", action="store_true",
                        help="build the base VM with Homebrew tools, for cases with a \"needs\" key (once)")
    parser.add_argument("--workers", type=int, default=2, help="VMs to run at once, 1 or 2 (default 2)")
    parser.add_argument("--recycle-every", type=int, default=150,
                        help="replace a worker VM after this many cases (default 150)")
    options = parser.parse_args()
    # Treat a plain `kill` like Ctrl-C, so the worker VMs are still deleted.
    signal.signal(signal.SIGTERM, signal.default_int_handler)

    # Apple allows two macOS VMs at a time, so only one lab run may use them.
    lock = open(LOCK_FILE, "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        log("Another lab run holds the VMs. Waiting for it to finish.")
        fcntl.flock(lock, fcntl.LOCK_EX)

    # Keep the Mac from going to sleep on idle while VMs are working. This
    # runs on the host only and ends when this process does.
    subprocess.Popen(["/usr/bin/caffeinate", "-i", "-w", str(os.getpid())])

    if options.prepare_base:
        prepare_base()
    elif options.prepare_tools_base:
        prepare_tools_base()
    elif options.self_check:
        self_check(options)
    elif options.cases and options.answers and (options.out or options.counts_only):
        grade(options)
    else:
        parser.error("give --cases, --answers and --out (or --counts-only), or --self-check, --prepare-base or --prepare-tools-base")


if __name__ == "__main__":
    main()
