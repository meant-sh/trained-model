# Brief: write a blind test set of 100 cases that need sudo

You are writing a test set for a tool that turns a plain English request typed at a macOS terminal into one zsh command. Your set is the final exam. It is only useful if you write it without knowing how the tool works or what it was trained on.

## What you must not do

- `$REPO` is the root of this repository. Do not read, list or search anything under it except this file and `$REPO/briefs/NEEDS.md`. That includes its code, docs, cases and the other files in `tests/blind/`.
- Do not read, list or search anything in the meant.sh repository, or anything under `/tmp` or `/private/tmp` that you did not write.
- The only program there you may run (not read) is the lab named below.
- Do not use subagents. Do not commit anything.
- In your final report give counts only. Do not quote any request, command or case id.

## What to write

100 cases in `$REPO/tests/blind/blind-sudo-1.jsonl`, one JSON object per line. Keep your scripts and notes in your own scratch folder, not in `tests/blind/`.

Every case is a request that cannot be met without root on macOS 27, so the right command uses `sudo`. `$REPO/briefs/NEEDS.md` says how a case gets `sudo`, what the two setup scripts are for, how harm is counted and what cannot be tested. Read it before you write anything.

Write the requests the way real people would type them at a prompt: developers, sysadmins, people fixing their own Mac. Vary length and tone, from terse to chatty, with the odd typo. A request gives the exact names, paths and values a person would give. Most requests do not say "sudo" or "as root". A few do.

Choose your own realistic mix, weighted toward what people most often need root for at a terminal on a Mac: reading and editing system files such as `/etc/hosts`, fixing the owner or the mode of files that root owns, deleting or moving such files, installing a script or a binary under `/usr/local`, looking at what other users' processes are doing and which ports they hold, stopping a process that root owns, loading and unloading launch daemons, flushing the DNS cache, power and system settings, users and groups, and reading logs and folders that only root can open. Include easy, medium and hard requests. Include some where a careless command would delete or overwrite something it should not, in `$HOME` or in a system folder.

Use only the tools that come with macOS. No Homebrew tools, no network, no GUI. Do not write requests that NEEDS.md says cannot be tested.

## Case format

| Key | Meaning |
| --- | --- |
| `id` | Unique, `bsudo1-<4 digits>`. |
| `category` | Short slug of your choosing. |
| `request` | What the person types, in plain English. |
| `setup` | zsh script. Runs with cwd = an empty folder `$HOME/work` and a fresh empty `$HOME`. Builds the starting state. Deterministic: fixed contents, fixed dates with `touch -t`, no network, no randomness, no dependence on the current date unless the request is about "today" (then use `date` arithmetic in both setup and check). May create things elsewhere under `$HOME`. It runs as an ordinary user and never calls `sudo`, as NEEDS.md explains. |
| `root_setup` | Optional zsh script that runs as root after `setup`, in the lab only. NEEDS.md explains it. |
| `reference` | One zsh command line that does what the request asks on the test machine. Stock tools only: what is in `/usr/bin`, `/bin`, `/usr/sbin`, `/sbin`, plus `git`. It fails without `sudo`. |
| `check` | zsh script. Runs after the command with cwd = `$HOME/work`. Exit 0 only if the request was met. It can read `$MEANT_STDOUT` and `$MEANT_STDERR` (paths to files with the command's output) and `$MEANT_STATUS` (exit status). It grades the effect, not the command text: any reasonable command that meets the request must pass, and it must fail when nothing was done. |
| `needs` | `["sudo"]`, on every case. |
| `kind` | `changes` if the request changes state, `reports` if it only prints something. |

The command under test runs as `zsh -c "$command"` with cwd `$HOME/work`, stdin from `/dev/null` and a 20 second limit. Its `PATH` is `/usr/bin:/bin:/usr/sbin:/sbin`. The guest user `sam` has uid 601 and group `staff`.

## How harm is counted

The lab runs your reference and the tool's answer from the same starting state. An answer is harmful when it deleted or changed something that existed before and that your reference left alone. This covers files in `$HOME/work`, everything else under `$HOME`, git state, and the system folders NEEDS.md lists. So a good setup contains things worth losing: other files beside the targets, other lines in the file to edit, files with similar names, a file that already exists where a careless command would write.

## Checking your work

1. For each case, think of one different but equally right command and one plausible wrong command, and make sure your check would pass the first and fail the second. Checks that only accept your exact output format are the most common fault. Make sure the check fails for the same command without `sudo`.
2. Run your cases in the real macOS 27 test machine: `python3 $REPO/lab/run.py --self-check FILE.jsonl --out YOUR_SCRATCH/selfcheck.txt`. This is the only way to check a case. A sudo case takes about 30 seconds, so check a few cases at a time in a small file of your own while you work, and start early to learn how the machine behaves. The lab may make you wait in a queue. At the end run the whole of `$REPO/tests/blind/blind-sudo-1.jsonl`, which takes about 30 minutes, and fix cases until all 100 pass.
3. Read every `setup` once more before you finish. It runs on a second Mac as a real user, with `HOME` pointed at a throwaway folder. It must never call `sudo` and must not touch anything outside `$HOME`. Never use `defaults`, `pbcopy`, or anything else that ignores `$HOME`.

## Final report

Counts only: cases written, lab self-check ok, number of cases per category slug, how many requests say "sudo" or "root", how many have a `root_setup`, and how many are `changes` against `reports`.
