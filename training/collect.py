#!/usr/bin/env python3
"""Collect the command a local model writes for each request. Never run it.

For every case in a jsonl file (keys "id" and "request") this script asks a
model served by llama-server and writes one line per case:

    {"id": ..., "command": ..., "seconds": ..., "status": ..., "reason": ..., "warning": ...}

"command" is text only. Nothing in this script executes it. The lab VM is the
only place where a collected command may run.

There are three modes.

Default (production path)
    Runs the project's own lib/suggest.pl once per request, the same way
    meant.plugin.zsh does: the request on standard input, the result line on
    standard output. suggest.pl builds the real instructions, picks the real
    cookbook examples, asks the server at temperature 0, and applies the real
    checks and the one retry. HOME points at a throwaway folder that holds a
    temporary config.ini, so the user's ~/.config/meant/ and saved corrections
    are never read or written.

--raw
    Sends only the production instructions (no examples) plus the request
    straight to the server, with no checks and no retry. For comparison.

--dump-prompts
    Starts no model. Writes the exact messages that production would send for
    each request: {"id", "system", "user"}. Use it to build training data whose
    system message matches production.

--in-folder
    For the production path and for --dump-prompts. Before each request, runs
    the case's "setup" script in a fresh throwaway HOME, the same way
    tools/validate_cases.py does, and runs suggest.pl from that HOME's work
    folder. suggest.pl then sees real files, so it adds what it tells a local
    model about the current folder. The throwaway HOME is deleted after each
    case. A setup is a script that a case writer wrote and that was validated
    on this computer. No command from a model runs here.

    Without --in-folder, suggest.pl is told nothing about the folder, as
    before the folder block existed.

Standard library only. Python 3.9 or later.
"""

import argparse
import http.server
import importlib.util
import json
import os
import re
import shutil
import signal
import socket
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request

JOB_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
"""The root of this repository, one level above the folder that holds this file."""

REPO_DIR = os.path.abspath(os.path.expanduser(
    os.environ.get("MEANT_REPO") or os.path.join(os.path.dirname(JOB_DIR), "meant")))
"""The meant.sh checkout that holds lib/suggest.pl.

Set MEANT_REPO to a checkout of https://github.com/meant-sh/meant. Without it,
a folder named "meant" next to this repository is used.
"""

SUGGEST_PL = os.path.join(REPO_DIR, "lib", "suggest.pl")
"""The production entry point that meant.plugin.zsh runs for every request."""

PROVIDER_NAME = "candidate"
"""Section name of the model in the temporary config.ini. It shows up in failure reasons."""

STOCK_PATH = "/usr/bin:/bin:/usr/sbin:/sbin"
"""PATH given to suggest.pl, so its manual page lookups see the stock macOS tools."""

NO_EXAMPLES_REQUEST = "the"
"""A request made only of words the cookbook search ignores, so no examples are added."""

EXAMPLES_MARKER = "\nExamples of correct commands on this Mac."
"""Where the example list starts in the system message that suggest.pl builds."""


def load_case_runner():
    """Import tools/validate_cases.py, so a setup runs here exactly as it does when a case is validated."""
    spec = importlib.util.spec_from_file_location("validate_cases", os.path.join(JOB_DIR, "tools", "validate_cases.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def free_port():
    """Return a TCP port on 127.0.0.1 that nothing is listening on right now."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def read_cases(path, limit, need_setup=False):
    """Read the cases file and return a list of dicts that have "id" and "request".

    With need_setup, every case must also have a "setup" script.
    """
    cases = []
    with open(path, encoding="utf-8") as handle:
        for number, row in enumerate(handle, start=1):
            if not row.strip():
                continue
            case = json.loads(row)
            if "id" not in case or "request" not in case:
                raise SystemExit(f"{path}:{number}: a case needs both id and request")
            if "\n" in case["request"]:
                # suggest.pl reads a second line as a failed command to retry.
                raise SystemExit(f"{path}:{number}: a request must be one line")
            if need_setup and not isinstance(case.get("setup"), str):
                raise SystemExit(f"{path}:{number}: --in-folder needs a setup script in every case")
            cases.append(case)
    return cases[:limit] if limit else cases


class LlamaServer:
    """A llama-server process for one model file. Use it as a context manager."""

    def __init__(self, model_path, port, ctx_size, extra_args, log_path):
        self.model_path = model_path
        self.port = port
        self.ctx_size = ctx_size
        self.extra_args = extra_args
        self.log_path = log_path
        self.process = None
        self.log = None

    @property
    def base_url(self):
        """The Chat Completions base URL, in the form config.ini expects."""
        return f"http://127.0.0.1:{self.port}/v1"

    def __enter__(self):
        # The same options as docs/CONFIGURATION.md, "Using a model on a local server".
        command = [
            "llama-server",
            "--model", self.model_path,
            "--host", "127.0.0.1",
            "--port", str(self.port),
            "--ctx-size", str(self.ctx_size),
            "--n-gpu-layers", "999",
        ] + self.extra_args
        self.log = open(self.log_path, "w", encoding="utf-8")
        self.process = subprocess.Popen(command, stdout=self.log, stderr=subprocess.STDOUT)
        try:
            self.wait_until_ready()
        except BaseException:
            self.stop()
            raise
        return self

    def __exit__(self, *_):
        self.stop()

    def wait_until_ready(self, seconds=300):
        """Wait until /health answers 200, which means the model has loaded."""
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            if self.process.poll() is not None:
                raise SystemExit(f"llama-server stopped early. See {self.log_path}")
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/health", timeout=2) as reply:
                    if reply.status == 200:
                        return
            except (urllib.error.URLError, OSError):
                pass
            time.sleep(0.25)
        raise SystemExit(f"llama-server was not ready after {seconds}s. See {self.log_path}")

    def stop(self):
        """Stop the server and wait for it, so no server is left running."""
        if self.process and self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
        if self.log:
            self.log.close()


class PromptRecorder:
    """A stand-in server that records what suggest.pl sends and answers with a fixed word.

    It lets --dump-prompts and --raw get the production messages from the
    production code, without copying the instruction text into this file.
    """

    def __init__(self):
        self.requests = []
        recorder = self

        class Handler(http.server.BaseHTTPRequestHandler):
            """Answers every POST like a Chat Completions server would."""

            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0"))
                recorder.requests.append(json.loads(self.rfile.read(length)))
                body = json.dumps({"choices": [{"message": {"content": "true"}}]}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *_):
                """Stay quiet. The default prints every request to stderr."""

        self.httpd = http.server.HTTPServer(("127.0.0.1", 0), Handler)
        self.base_url = f"http://127.0.0.1:{self.httpd.server_address[1]}/v1"
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *_):
        self.httpd.shutdown()
        self.httpd.server_close()


class ProductionPath:
    """Runs lib/suggest.pl with a throwaway HOME that points it at one server.

    Without in_folder, one HOME with an empty work folder serves every request.
    With in_folder, each request gets a HOME of its own, in which the case's
    setup has run. See ask().
    """

    def __init__(self, base_url, timeout, with_intent, in_folder=False):
        self.base_url = base_url
        self.timeout = timeout
        self.with_intent = with_intent
        self.in_folder = in_folder
        self.case_runner = load_case_runner() if in_folder else None
        self.home = tempfile.mkdtemp(prefix="meant-collect-")
        # suggest.pl looks for project files in the current folder and stops at
        # HOME, so an empty folder inside the throwaway HOME adds no project facts.
        self.work = os.path.join(self.home, "work")
        os.makedirs(self.work)
        self.write_config(self.home)
        self.env = self.environment(self.home)

    def write_config(self, home):
        """Write the config.ini that points suggest.pl at the server, in this HOME."""
        config_dir = os.path.join(home, ".config", "meant")
        os.makedirs(config_dir, exist_ok=True)
        with open(os.path.join(config_dir, "config.ini"), "w", encoding="utf-8") as handle:
            handle.write(
                "[meant]\n"
                f"providers = {PROVIDER_NAME}\n\n"
                f"[{PROVIDER_NAME}]\n"
                f"base_url = {self.base_url}\n"
                f"model = {PROVIDER_NAME}\n"
                "location = local\n"
                f"timeout = {self.timeout}\n"
            )

    def environment(self, home):
        """The environment suggest.pl gets when it runs with this HOME."""
        env = {
            "HOME": home,
            "PATH": STOCK_PATH,
            "LANG": "en_US.UTF-8",
            # meant.plugin.zsh passes these two. The timeout is the one for fm.
            "MEANT_TIMEOUT": str(self.timeout),
            # "on" lets suggest.pl tell the model about the project and the
            # folder. In the empty work folder there are no project facts, and a
            # block that says the folder is empty would be wrong for a case that
            # has files. So without in_folder it is "off", which sends the same
            # messages as before the folder block existed.
            "MEANT_CONTEXT": "on" if self.in_folder else "off",
        }
        if not self.with_intent:
            # A path that does not exist makes suggest.pl skip Apple's fm, so
            # the intent field of the result is "unknown".
            env["MEANT_FM"] = os.path.join(home, "no-fm")
        return env

    def close(self):
        """Delete the throwaway HOME."""
        shutil.rmtree(self.home, ignore_errors=True)

    def ask(self, request, setup=None):
        """Run suggest.pl for one request and return its result as a dict.

        suggest.pl prints one line: "ok<TAB>masked<TAB>command<TAB>warning<TAB>intent",
        "blocked", or "fail<TAB>reason". It only prints. It never runs the command.

        With in_folder, setup is the case's setup script. It runs first, in a
        fresh HOME that is deleted before this returns, and the result also
        holds "setup_status".
        """
        if not self.in_folder:
            return self.run_suggest(request, self.env, self.work)
        # The same folders as trial() in tools/validate_cases.py.
        root = tempfile.mkdtemp(prefix="meant-case-")
        try:
            home = os.path.join(root, "home")
            os.makedirs(os.path.join(home, "work"))
            os.makedirs(os.path.join(home, ".tmp"))
            setup_status = self.case_runner.run(setup, home)
            # After the setup, so the setup starts from the HOME it was validated in.
            self.write_config(home)
            result = self.run_suggest(request, self.environment(home), os.path.join(home, "work"))
            result["setup_status"] = setup_status
            return result
        finally:
            # A setup may have taken away its own permissions. Give them back so everything can be deleted.
            subprocess.run(["/bin/chmod", "-R", "u+rwx", root], stderr=subprocess.DEVNULL)
            shutil.rmtree(root, ignore_errors=True)

    def run_suggest(self, request, env, work):
        """Run suggest.pl once in the work folder and read its result line."""
        started = time.monotonic()
        try:
            done = subprocess.run(
                ["/usr/bin/perl", SUGGEST_PL],
                input=request.encode("utf-8"),
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                env=env,
                cwd=work,
                # Two questions to the server at most, plus room for the checks.
                timeout=self.timeout * 2 + 30,
            )
            line = done.stdout.decode("utf-8", errors="replace").rstrip("\n")
        except subprocess.TimeoutExpired:
            line = "fail\tsuggest.pl did not finish"
        seconds = time.monotonic() - started

        fields = line.split("\t")
        result = {"command": "", "seconds": round(seconds, 3), "status": fields[0], "reason": "", "warning": ""}
        if fields[0] == "ok" and len(fields) >= 5:
            result["command"] = fields[2]
            result["warning"] = fields[3]
            result["intent"] = fields[4]
        elif fields[0] == "fail":
            result["reason"] = fields[1] if len(fields) > 1 else ""
        elif fields[0] != "blocked":
            result["status"] = "fail"
            result["reason"] = "could not read the result line from suggest.pl"
        return result


def zsh_can_parse(command):
    """Return True if zsh can parse the command. This reads it and does not run it.

    meant.plugin.zsh does the same before it offers a suggestion: with -n zsh
    only checks the syntax, and -f skips every startup file.
    """
    done = subprocess.run(
        ["/bin/zsh", "-fn"],
        input=command.encode("utf-8"),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        env={"PATH": STOCK_PATH},
    )
    return done.returncode == 0


def record_prompts(requests, setups=None):
    """Return the first messages production would send for each request.

    Each item is {"system": ..., "user": ...}. No model is involved: suggest.pl
    talks to a PromptRecorder.

    With setups, one script for each request, every request is asked from a
    folder in which its setup has run. See --in-folder.
    """
    prompts = []
    with PromptRecorder() as recorder:
        production = ProductionPath(recorder.base_url, timeout=10, with_intent=False, in_folder=setups is not None)
        try:
            for number, request in enumerate(requests):
                seen_before = len(recorder.requests)
                production.ask(request, setups[number] if setups is not None else None)
                if len(recorder.requests) == seen_before:
                    raise SystemExit(f"suggest.pl sent nothing for: {request}")
                # A check may have asked a second time. The first question is the prompt.
                messages = recorder.requests[seen_before]["messages"]
                prompts.append({"system": messages[0]["content"], "user": messages[1]["content"]})
        finally:
            production.close()
    return prompts


def production_instructions():
    """Return the production instructions for a server model, without examples."""
    system = record_prompts([NO_EXAMPLES_REQUEST])[0]["system"]
    return system.split(EXAMPLES_MARKER)[0]


def clean_answer(answer):
    """Tidy a raw answer the way clean() in lib/suggest.pl does.

    Strips the ends and unwraps one code fence or one pair of backquotes.
    Returns "" for an answer production would refuse: empty, more than one
    line, or longer than 2000 characters.
    """
    answer = answer.strip()
    fenced = re.fullmatch(r"```\w*\n(.+?)\n```", answer, flags=re.S) or re.fullmatch(r"`([^`]+)`", answer)
    if fenced:
        answer = fenced.group(1)
    if not answer or len(answer) > 2000 or re.search(r"[\x00-\x1f\x7f]", answer):
        return ""
    return answer


def ask_raw(base_url, system, request, timeout):
    """Send the instructions and one request straight to the server. Return a result dict."""
    body = json.dumps({
        "model": PROVIDER_NAME,
        "temperature": 0,
        "stream": False,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": request}],
    }).encode("utf-8")
    post = urllib.request.Request(
        f"{base_url}/chat/completions", data=body, headers={"Content-Type": "application/json"}
    )
    started = time.monotonic()
    result = {"command": "", "status": "ok", "reason": "", "warning": ""}
    try:
        with urllib.request.urlopen(post, timeout=timeout) as reply:
            answer = json.loads(reply.read())["choices"][0]["message"]["content"] or ""
        result["command"] = clean_answer(answer)
        if not result["command"]:
            result["status"] = "fail"
            result["reason"] = "not one usable line"
            result["raw_answer"] = answer[:2000]
    except (urllib.error.URLError, OSError, KeyError, ValueError) as problem:
        result["status"] = "fail"
        result["reason"] = f"server problem: {problem}"
    result["seconds"] = round(time.monotonic() - started, 3)
    return result


def parse_arguments():
    """Read the command line."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--cases", required=True, help="jsonl file with id and request on each line")
    parser.add_argument("--out", required=True, help="jsonl file to write")
    parser.add_argument("--model", help="path to a .gguf file (not needed with --dump-prompts)")
    parser.add_argument("--raw", action="store_true", help="instructions plus request only: no examples, no checks")
    parser.add_argument("--dump-prompts", action="store_true", help="write the production messages, ask no model")
    parser.add_argument("--in-folder", action="store_true",
                        help="run each case's setup in a fresh throwaway HOME and ask from its work folder")
    parser.add_argument("--with-intent", action="store_true", help="also let suggest.pl ask Apple's fm what the request wants")
    parser.add_argument("--timeout", type=int, default=10, help="seconds the provider may take (config.ini timeout, default 10)")
    parser.add_argument("--ctx-size", type=int, default=8192, help="llama-server context size (default 8192)")
    parser.add_argument("--port", type=int, default=0, help="port for llama-server (default: a free one)")
    parser.add_argument("--limit", type=int, default=0, help="only the first N cases")
    parser.add_argument("--no-syntax-check", action="store_true", help="skip the zsh -n parse check the plugin does")
    parser.add_argument("--server-arg", action="append", default=[], metavar="ARG",
                        help="extra llama-server argument, repeat for each word, such as --server-arg=--reasoning --server-arg=off")
    arguments = parser.parse_args()
    if not arguments.dump_prompts and not arguments.model:
        parser.error("--model is needed unless --dump-prompts is given")
    if arguments.raw and arguments.in_folder:
        parser.error("--raw sends no folder context, so --in-folder has no use with it")
    return arguments


def dump_prompts(cases, out_path, in_folder=False):
    """Write the production messages for every case."""
    setups = [case["setup"] for case in cases] if in_folder else None
    prompts = record_prompts([case["request"] for case in cases], setups)
    with open(out_path, "w", encoding="utf-8") as out:
        for case, prompt in zip(cases, prompts):
            out.write(json.dumps({"id": case["id"], **prompt}, ensure_ascii=False) + "\n")
    print(f"wrote {len(prompts)} prompts to {out_path}")


def collect(arguments, cases):
    """Start the server, ask for every case, write the results and print a summary."""
    port = arguments.port or free_port()
    log_path = arguments.out + ".server.log"
    raw_system = production_instructions() if arguments.raw else None
    results = []
    with LlamaServer(arguments.model, port, arguments.ctx_size, arguments.server_arg, log_path) as server:
        production = None if arguments.raw else ProductionPath(
            server.base_url, arguments.timeout, arguments.with_intent, arguments.in_folder)
        try:
            # One answer that is not timed, so the first case does not pay for
            # the first use of the model after loading.
            ask_raw(server.base_url, "Answer with one word.", "Say ready.", 120)
            with open(arguments.out, "w", encoding="utf-8") as out:
                for case in cases:
                    if arguments.raw:
                        result = ask_raw(server.base_url, raw_system, case["request"], arguments.timeout)
                    else:
                        result = production.ask(case["request"], case.get("setup"))
                    if result["command"] and not arguments.no_syntax_check and not zsh_can_parse(result["command"]):
                        # The plugin refuses these too, so the user never sees them.
                        result["refused_command"] = result["command"]
                        result["command"] = ""
                        result["status"] = "fail"
                        result["reason"] = "zsh could not parse the command"
                    result = {"id": case["id"], **result}
                    results.append(result)
                    out.write(json.dumps(result, ensure_ascii=False) + "\n")
                    out.flush()
        finally:
            if production:
                production.close()
    print_summary(arguments, results)


def print_summary(arguments, results):
    """Print how many cases got a command and how long an answer took."""
    seconds = sorted(result["seconds"] for result in results)
    answered = sum(1 for result in results if result["status"] == "ok")
    summary = {
        "model": os.path.basename(arguments.model),
        "mode": "raw" if arguments.raw else "production in folder" if arguments.in_folder else "production",
        "cases": len(results),
        "answered": answered,
        "median_seconds": round(statistics.median(seconds), 3) if seconds else None,
        "p90_seconds": seconds[int(0.9 * (len(seconds) - 1))] if seconds else None,
        "max_seconds": seconds[-1] if seconds else None,
    }
    print(json.dumps(summary))


def stop_on_signal(number, _frame):
    """Turn a signal into a normal exit, so the server is stopped on the way out."""
    raise SystemExit(f"stopped by signal {number}")


def main():
    """Entry point."""
    # Without this, `kill` would end the script and leave llama-server running.
    signal.signal(signal.SIGTERM, stop_on_signal)
    signal.signal(signal.SIGHUP, stop_on_signal)
    arguments = parse_arguments()
    if not os.path.exists(SUGGEST_PL):
        raise SystemExit(f"cannot find {SUGGEST_PL}. Set MEANT_REPO to a checkout of meant.sh")
    cases = read_cases(arguments.cases, arguments.limit, need_setup=arguments.in_folder)
    if arguments.dump_prompts:
        dump_prompts(cases, arguments.out, arguments.in_folder)
    else:
        collect(arguments, cases)


if __name__ == "__main__":
    sys.exit(main())
