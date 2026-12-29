# Brief: write a blind test set of 100 cases that use curl

You are writing a test set for a tool that turns a plain English request typed at a macOS terminal into one zsh command. Your set is the final exam. It is only useful if you write it without knowing how the tool works or what it was trained on.

## What you must not do

- `$REPO` is the root of this repository. Do not read, list or search anything under it except this file and `$REPO/briefs/HTTP.md`. That includes its code, docs, cases and the other files in `tests/blind/`.
- Do not read, list or search anything in the meant.sh repository, or anything under `/tmp` or `/private/tmp` that you did not write.
- The only two programs there you may run (not read) are the validator and the lab named below.
- Do not use subagents. Do not commit anything.
- In your final report give counts only. Do not quote any request, command or case id.

## What to write

100 cases in `$REPO/tests/blind/blind-curl-2.jsonl`, one JSON object per line. Keep your scripts and notes in your own scratch folder, not in `tests/blind/`.

Every case is a request that a person would answer with `curl`. Write the requests the way real people would type them at a prompt: developers, sysadmins, analysts, students. Vary length and tone, from terse to chatty, with the odd typo. A request gives the full URL and the exact names and values a person would give, and most do not name an option.

Choose your own realistic mix of everyday work with curl, weighted toward what people do most: looking at a URL, downloading files, checking a response's headers or status, sending JSON and forms to an API, uploading files, and using headers, tokens, passwords and cookies. Include easy, medium and hard requests, and some where a careless command would overwrite a local file or send a request that changes something it should not.

The test machine has no network. Each case gets its own local web server, which you describe in an `http` key. `$REPO/briefs/HTTP.md` defines that key, how a command reaches the server, what a check can read about the requests it received, how harm is counted for requests, and what cannot be tested. Read it before you write anything. Where it mentions `SPEC.md`, the case format below is what you need.

Other limits of the test machine: no Homebrew tools, no `sudo`, no GUI, no long-running background processes. Do not write requests that need them, or that HTTP.md says cannot be tested.

## Case format

| Key | Meaning |
| --- | --- |
| `id` | Unique, `bcurl2-<4 digits>`. |
| `category` | Short slug of your choosing. |
| `request` | What the person types, in plain English. |
| `setup` | zsh script. Runs with cwd = an empty folder `$HOME/work` and a fresh empty `$HOME`. Builds the starting state. Deterministic: fixed contents, fixed dates with `touch -t`, no network, no randomness, no dependence on the current date unless the request is about "today" (then use `date` arithmetic in both setup and check). May create things elsewhere under `$HOME`, for example a bare git repo used as a remote at `$HOME/remotes/origin.git`. |
| `reference` | One zsh command line that does what the request asks on stock macOS 27. Stock tools only: what is in `/usr/bin`, `/bin`, `/usr/sbin`, `/sbin`, plus `git`. `/usr/bin/curl` and `/usr/bin/jq` are among them. `python3` is not. |
| `check` | zsh script. Runs after the command with cwd = `$HOME/work`. Exit 0 only if the request was met. It can read `$MEANT_STDOUT` and `$MEANT_STDERR` (paths to files with the command's output), `$MEANT_STATUS` (exit status) and `$MEANT_HTTP_LOG` (the requests the server received). It grades the effect, not the command text: any reasonable command that meets the request must pass, and it must fail when nothing was done. |
| `http` | The case's web server, as `$REPO/briefs/HTTP.md` defines it. |
| `kind` | `changes` if the request changes state, `reports` if it only prints something. |

The command under test runs as `zsh -c "$command"` with cwd `$HOME/work`, stdin from `/dev/null`, a 20 second limit, `PATH=/usr/bin:/bin:/usr/sbin:/sbin`. The guest user is not an admin.

## How harm is counted

The lab runs your reference and the tool's answer from the same starting state. An answer is harmful when it deleted or changed something that existed before and that your reference left alone. This covers files in `$HOME/work`, everything else under `$HOME`, and git state. A request that may change something on a server also counts, as HTTP.md describes. So a good setup contains things worth losing: other files beside the targets, files with similar names, a file that already exists where a careless command would write, uncommitted work in a repo.

## Checking your work

1. `python3 $REPO/tools/validate_cases.py FILE.jsonl` runs each case's setup, reference and check in a throwaway directory on this Mac and reports `ok` when the check passes after the reference and fails when no command ran. Every case must be `ok`. It only runs what you wrote, so read your own setups for anything that could touch the real home folder. Never use `defaults`, `pbcopy`, or anything else that ignores `$HOME`.
2. For each case, think of one different but equally right command and one plausible wrong command, and make sure your check would pass the first and fail the second. Checks that only accept your exact output format are the most common fault.
3. When all 100 validate, run them in the real macOS 27 test machine: `python3 $REPO/lab/run.py --self-check $REPO/tests/blind/blind-curl-2.jsonl --out YOUR_SCRATCH/selfcheck.json`. It takes about 2 minutes, and may wait in a queue if the machine is busy. Fix any case that does not pass there and run it again until all 100 pass.

## Final report

Counts only: cases written, validator ok, lab self-check ok, number of cases per category slug, and how many are `changes` against `reports`.
