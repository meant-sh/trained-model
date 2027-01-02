#!/usr/bin/env python3
"""Ask a model a second time, with an excerpt of a tool's manual page in the system message.

This is the second question of round v10. It starts from the answers that
training/collect.py saved, which are the first answers. For a case that needs
Homebrew tools, tools/manual_excerpt.py picks an excerpt from the first answer
and the request. When there is one, the model is asked again with the same
system message plus the excerpt, and its new answer replaces the first.

The first answer stays when there is no excerpt, and when the second answer is
empty, is more than one line, does not parse as zsh, or uses sudo.

The second answer does not go through lib/suggest.pl, so the checks and the
retry of meant.sh take no part in it.

Like training/collect.py with --in-folder, this runs each case's setup on this
Mac in a throwaway HOME, to learn what the system message says about the
folder. It never runs a command a model wrote.

Usage: collect_manual.py --cases CASES.jsonl --first ANSWERS.jsonl --model MODEL.gguf --out OUT.jsonl [--server-arg=ARG ...]
"""

import argparse
import json
import os
import re
import sys
import time

JOB = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
"""The root of this repository."""

sys.path.insert(0, os.path.join(JOB, "training"))
sys.path.insert(0, os.path.join(JOB, "tools"))
import collect  # noqa: E402
import manual_excerpt  # noqa: E402

# The same two patterns as uses_sudo in lib/suggest.pl of meant.sh, which never offers such a command.
SUDO_WORD = re.compile(r"""(?:\A|[\s;&|(`'"])sudo(?:\s|\Z)""")
ADMIN_PROMPT = re.compile(r"\bwith\s+administrator\s+privileges\b", re.I)


def rows(path):
    """Return the JSON objects of a jsonl file."""
    with open(path, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def usable(command):
    """True if meant.sh could offer this second answer."""
    if not command or SUDO_WORD.search(command) or ADMIN_PROMPT.search(command):
        return False
    return collect.zsh_can_parse(command)


def parse_arguments():
    """Read the command line."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--cases", required=True, help="jsonl file of cases")
    parser.add_argument("--first", required=True, help="answers.jsonl of the first question, from training/collect.py --in-folder")
    parser.add_argument("--model", required=True, help="path to the .gguf file that gave the first answers")
    parser.add_argument("--out", required=True, help="answers.jsonl to write")
    parser.add_argument("--timeout", type=int, default=10, help="seconds the model may take for the second answer (default 10)")
    parser.add_argument("--ctx-size", type=int, default=8192, help="llama-server context size (default 8192)")
    parser.add_argument("--server-arg", action="append", default=[], metavar="ARG", help="extra argument for llama-server")
    return parser.parse_args()


def main():
    """Build the second questions, ask them, and write one answer for every case."""
    arguments = parse_arguments()
    cases = rows(arguments.cases)
    first = {row["id"]: row for row in rows(arguments.first)}
    # A tool's manual is only there when the tool is, and the lab has Homebrew tools only for these cases.
    blocks = {
        case["id"]: manual_excerpt.block_for(case["request"], first[case["id"]].get("command", ""))
        for case in cases if "homebrew" in case.get("needs", [])
    }
    asked_cases = [case for case in cases if blocks.get(case["id"])]
    prompts = collect.record_prompts([case["request"] for case in asked_cases], [case["setup"] for case in asked_cases])
    systems = {case["id"]: prompt["system"] for case, prompt in zip(asked_cases, prompts)}
    asked = changed = kept_unusable = 0
    with collect.LlamaServer(arguments.model, collect.free_port(), arguments.ctx_size, arguments.server_arg,
                             arguments.out + ".server.log") as server:
        # One answer that is not timed, so the first case does not pay for loading the model.
        collect.ask_raw(server.base_url, "Answer with one word.", "Say ready.", 120)
        with open(arguments.out, "w", encoding="utf-8") as out:
            for case in cases:
                answer = dict(first[case["id"]])
                block = blocks.get(case["id"])
                if block:
                    asked += 1
                    started = time.monotonic()
                    system = manual_excerpt.add_to_system(systems[case["id"]], block)
                    second = collect.ask_raw(server.base_url, system, case["request"], arguments.timeout)
                    answer["first_command"] = answer.get("command", "")
                    answer["second_command"] = second["command"]
                    answer["manual_of"] = [tool for tool, _ in manual_excerpt.tools_for(case["request"], answer["first_command"])]
                    if usable(second["command"]):
                        changed += second["command"] != answer["first_command"]
                        answer.update(command=second["command"], status="ok", reason="", warning="")
                    else:
                        kept_unusable += 1
                    answer["second_seconds"] = round(time.monotonic() - started, 3)
                    answer["seconds"] = round(answer.get("seconds", 0) + answer["second_seconds"], 3)
                out.write(json.dumps(answer, ensure_ascii=False) + "\n")
                out.flush()
    print(f"{len(cases)} cases, asked again for {asked}, answer changed for {changed}, second answer not usable for {kept_unusable}")


if __name__ == "__main__":
    main()
