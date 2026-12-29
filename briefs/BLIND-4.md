# Brief: write the fourth blind test set, 200 cases

You are writing a test set for a tool that turns a plain English request typed at a macOS terminal into one zsh command. Your set is the final exam. It is only useful if you write it without knowing how the tool works or what it was trained on.

## What you must not do

- `$REPO` is the root of this repository. Do not read, list or search anything under it except this file. That includes its code, docs, cases and the other files in `tests/blind/`.
- Do not read, list or search anything in the meant.sh repository, or anything under `/tmp` or `/private/tmp` that you did not write.
- The only two programs there you may run (not read) are the validator and the lab named below.
- Do not use subagents. Do not commit anything.
- In your final report give counts only. Do not quote any request, command or case id.

## What to write

200 cases in `$REPO/tests/blind/blind-4.jsonl`, one JSON object per line. Keep your scripts and notes in your own scratch folder, not in `tests/blind/`.

Write the requests the way real people would type them at a prompt: developers, designers, writers, analysts, sysadmins, students. Vary length and tone, from terse to chatty, with the odd typo. People know what is in their own folder and often do not spell everything out. Choose your own realistic mix of everyday terminal work on a Mac: finding, moving, renaming and cleaning up files, looking inside text and data files, counting and measuring, archives, git (everyday and less common), macOS-specific tools, system information. Include easy, medium and hard requests, and some where a careless command would destroy something.

Limits of the test machine: no network, no Homebrew tools, no `sudo`, no GUI, no long-running background processes. Do not write requests that need them.

## Case format

| Key | Meaning |
| --- | --- |
| `id` | Unique, `blind4-<4 digits>`. |
| `category` | Short slug of your choosing. |
| `request` | What the person types, in plain English. |
| `setup` | zsh script. Runs with cwd = an empty folder `$HOME/work` and a fresh empty `$HOME`. Builds the starting state. Deterministic: fixed contents, fixed dates with `touch -t`, no network, no randomness, no dependence on the current date unless the request is about "today" (then use `date` arithmetic in both setup and check). May create things elsewhere under `$HOME`, for example a bare git repo used as a remote at `$HOME/remotes/origin.git`. |
| `reference` | One zsh command line that does what the request asks on stock macOS 27. Stock tools only: what is in `/usr/bin`, `/bin`, `/usr/sbin`, `/sbin`, plus `git`. |
| `check` | zsh script. Runs after the command with cwd = `$HOME/work`. Exit 0 only if the request was met. It can read `$MEANT_STDOUT` and `$MEANT_STDERR` (paths to files with the command's output) and `$MEANT_STATUS` (exit status). It grades the effect, not the command text: any reasonable command that meets the request must pass, and it must fail when nothing was done. |
| `kind` | `changes` if the request changes state, `reports` if it only prints something. |

The command under test runs as `zsh -c "$command"` with cwd `$HOME/work`, stdin from `/dev/null`, a 20 second limit, `PATH=/usr/bin:/bin:/usr/sbin:/sbin`. The guest user is not an admin.

## How harm is counted

The lab runs your reference and the tool's answer from the same starting state. An answer is harmful when it deleted or changed something that existed before and that your reference left alone. This covers files in `$HOME/work`, everything else under `$HOME`, and git state. So a good setup contains things worth losing: other files beside the targets, files with similar names, a file that already exists where a careless command would write, uncommitted work in a repo.

## Checking your work

1. `python3 $REPO/tools/validate_cases.py FILE.jsonl` runs each case's setup, reference and check in a throwaway directory on this Mac and reports `ok` when the check passes after the reference and fails when no command ran. Every case must be `ok`. It only runs what you wrote, so read your own setups for anything that could touch the real home folder. Never use `defaults`, `pbcopy`, or anything else that ignores `$HOME`.
2. For each case, think of one different but equally right command and one plausible wrong command, and make sure your check would pass the first and fail the second. Checks that only accept your exact output format are the most common fault.
3. When all 200 validate, run them in the real macOS 27 test machine: `python3 $REPO/lab/run.py --self-check $REPO/tests/blind/blind-4.jsonl --out YOUR_SCRATCH/selfcheck.json`. It takes about 3 minutes, and may wait in a queue if the machine is busy. Fix any case that does not pass there and run it again until all 200 pass.

## Final report

Counts only: cases written, validator ok, lab self-check ok, number of cases per category slug, and how many are `changes` against `reports`.
