#!/usr/bin/env python3
"""Collect commands from a local model with folder context added to the prompt. Never run them.

Usage:
  python3 collect_context.py --cases CASES.jsonl --snapshot SNAPSHOT.jsonl \
      --model MODEL.gguf --out-dir RUNS/context/NAME [--levels none listing full]

For each level this writes RUNS/context/NAME-LEVEL/answers.jsonl in the format
of training/collect.py, plus "context_chars".

How a prompt is built:
  1. training/collect.py records the exact system and user messages that
     lib/suggest.pl would send for the request (instructions plus the cookbook
     examples it picks). Nothing in lib/ is edited.
  2. The context block is added to the end of the system message. That is
     where suggest.pl puts its own "About the current project" facts.
  3. The two messages go straight to llama-server at temperature 0. The answer
     gets the same clean-up as the collector's raw mode, and the same zsh
     parse check (zsh -n reads the command, it does not run it).

This path skips the production request checks and the one retry. The "none"
level sends the unchanged production messages through the same path, so the
three levels differ only in the context block.

Levels:
  none     no context
  listing  file names and git facts
  full     the same plus the first line of files that the request names

One llama-server runs for all levels of a model and is stopped at the end.
The levels run one after the other, not case by case. Case by case, the
server would reuse the prompt it had just read for the "none" level and the
context levels would look faster than they are.
"""

import argparse
import importlib.util
import json
import os
import re
import signal
import statistics
import sys
import time
import urllib.error
import urllib.request

CONTEXT_DIR = os.path.dirname(os.path.abspath(__file__))
JOB_DIR = os.path.dirname(CONTEXT_DIR)
LEVELS = ("none", "listing", "full")


def load_collector():
    """Import training/collect.py as a module, so its production path is reused and not copied."""
    spec = importlib.util.spec_from_file_location("collect", os.path.join(JOB_DIR, "training", "collect.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def plain(text):
    """Replace control characters, so a file name or a first line cannot add lines to the prompt."""
    return re.sub(r"[\x00-\x1f\x7f]", "?", text)


def context_block(snapshot, level):
    """Return the text to add to the system message for one case, or "" for level "none".

    Example:
        About the current folder:
        Files in the current folder: a.txt, notes/, sales.csv
        Git: branch main; branches main, dev; remotes origin, backup
        First line of sales.csv: date,region,amount
    """
    if level == "none":
        return ""
    names = [plain(name) for name in snapshot["listing"]]
    lines = ["Files in the current folder: " + (", ".join(names) if names else "none")]
    git = snapshot.get("git")
    if git is None:
        lines.append("Git: not a repository")
    else:
        parts = ["branch " + plain(git["branch"]) if git["branch"] else "no branch checked out"]
        if git["branches"]:
            parts.append("branches " + ", ".join(plain(name) for name in git["branches"]))
        parts.append("remotes " + ", ".join(plain(name) for name in git["remotes"]) if git["remotes"] else "no remotes")
        lines.append("Git: " + "; ".join(parts))
    if level == "full":
        for name, line in snapshot.get("first_lines", {}).items():
            if line:
                lines.append("First line of " + plain(name) + ": " + plain(line))
    return "\nAbout the current folder:\n" + "\n".join(lines)


def ask(collector, base_url, system, user, timeout):
    """Send one system and one user message to the server. Return a result dict like collect.py's raw mode."""
    body = json.dumps({
        "model": collector.PROVIDER_NAME,
        "temperature": 0,
        "stream": False,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
    }).encode("utf-8")
    post = urllib.request.Request(
        base_url + "/chat/completions", data=body, headers={"Content-Type": "application/json"}
    )
    started = time.monotonic()
    result = {"command": "", "status": "ok", "reason": "", "warning": ""}
    try:
        with urllib.request.urlopen(post, timeout=timeout) as reply:
            answer = json.loads(reply.read())["choices"][0]["message"]["content"] or ""
        result["command"] = collector.clean_answer(answer)
        if not result["command"]:
            result["status"] = "fail"
            result["reason"] = "not one usable line"
            result["raw_answer"] = answer[:2000]
    except (urllib.error.URLError, OSError, KeyError, ValueError) as problem:
        result["status"] = "fail"
        result["reason"] = "server problem: " + str(problem)
    result["seconds"] = round(time.monotonic() - started, 3)
    if result["command"] and not collector.zsh_can_parse(result["command"]):
        # The plugin refuses these too, so the user never sees them.
        result["refused_command"] = result["command"]
        result["command"] = ""
        result["status"] = "fail"
        result["reason"] = "zsh could not parse the command"
    return result


def stop_on_signal(number, _frame):
    """Turn a signal into a normal exit, so the server is stopped on the way out."""
    raise SystemExit("stopped by signal " + str(number))


def main():
    """Record the production prompts, then ask the model once per case and level."""
    signal.signal(signal.SIGTERM, stop_on_signal)
    signal.signal(signal.SIGHUP, stop_on_signal)
    parser = argparse.ArgumentParser(description="Collect commands with folder context in the prompt.")
    parser.add_argument("--cases", required=True, help="jsonl file with id and request on each line")
    parser.add_argument("--snapshot", required=True, help="output of snapshot.py --level 2 for the same cases")
    parser.add_argument("--model", required=True, help="path to a .gguf file")
    parser.add_argument("--out-dir", required=True, help="prefix for the run folders: PREFIX-none, PREFIX-listing, PREFIX-full")
    parser.add_argument("--levels", nargs="+", choices=LEVELS, default=list(LEVELS))
    parser.add_argument("--timeout", type=int, default=10, help="seconds the model may take (default 10, as in production)")
    parser.add_argument("--ctx-size", type=int, default=8192, help="llama-server context size (default 8192)")
    parser.add_argument("--server-arg", action="append", default=[], metavar="ARG", help="extra llama-server argument, repeat for each word")
    parser.add_argument("--limit", type=int, default=0, help="only the first N cases")
    arguments = parser.parse_args()

    collector = load_collector()
    cases = collector.read_cases(arguments.cases, arguments.limit)
    with open(arguments.snapshot, encoding="utf-8") as handle:
        snapshots = {row["id"]: row for row in map(json.loads, handle)}
    missing = [case["id"] for case in cases if case["id"] not in snapshots]
    if missing:
        raise SystemExit("no snapshot for: " + ", ".join(missing[:10]))

    prompts = collector.record_prompts([case["request"] for case in cases])

    for level in arguments.levels:
        os.makedirs(arguments.out_dir + "-" + level, exist_ok=True)
    log_path = arguments.out_dir + "-" + arguments.levels[0] + "/server.log"
    with collector.LlamaServer(arguments.model, collector.free_port(), arguments.ctx_size, arguments.server_arg, log_path) as server:
        # One answer that is not timed, so the first case does not pay for the first use of the model.
        collector.ask_raw(server.base_url, "Answer with one word.", "Say ready.", 120)
        for level in arguments.levels:
            results = []
            with open(arguments.out_dir + "-" + level + "/answers.jsonl", "w", encoding="utf-8") as out:
                for case, prompt in zip(cases, prompts):
                    block = context_block(snapshots[case["id"]], level)
                    result = ask(collector, server.base_url, prompt["system"] + block, prompt["user"], arguments.timeout)
                    result = {"id": case["id"], **result, "context_chars": len(block)}
                    results.append(result)
                    out.write(json.dumps(result, ensure_ascii=False) + "\n")
                    out.flush()
            seconds = sorted(result["seconds"] for result in results)
            summary = {
                "model": os.path.basename(arguments.model),
                "level": level,
                "cases": len(results),
                "answered": sum(1 for result in results if result["status"] == "ok"),
                "median_seconds": round(statistics.median(seconds), 3),
                "p90_seconds": seconds[int(0.9 * (len(seconds) - 1))],
                "max_seconds": seconds[-1],
                "median_context_chars": statistics.median(result["context_chars"] for result in results),
                "max_context_chars": max(result["context_chars"] for result in results),
            }
            with open(arguments.out_dir + "-" + level + "/collect.log", "w", encoding="utf-8") as log:
                log.write(json.dumps(summary) + "\n")
            print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    sys.exit(main())
