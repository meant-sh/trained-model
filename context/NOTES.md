# Folder context: does seeing the folder help the model?

Today the command-writing model gets the request, the instructions and a few cookbook examples. It never sees file names. This test adds a short block of facts about the current folder to the prompt and scores the result on the 200 dev cases in the VM lab.

Paths here are relative to the root of this repository. These notes are kept as they were written, before the model was trained with folder context. Of the runs they describe, only `results/context/snapshot-dev.jsonl` is published here.

## What was built

| File | What it does |
| --- | --- |
| `context/snapshot.py` | Runs each case's `setup` in the lab VM and records what can be seen from `$HOME/work`. |
| `context/guest_snapshot.py` | The guest side of the snapshot. `snapshot.py` adds it to a copy of `lab/guest.py`. |
| `context/collect_context.py` | Asks a model for each case at three context levels. Imports `training/collect.py`, which is unchanged. |

Nothing in `lab/`, `training/` or the repository's `lib/` was edited.

## How the snapshot works

Run it like this:

```sh
python3 context/snapshot.py --cases dev/dev.jsonl --out results/context/snapshot-dev.jsonl --level 2
```

It takes about 1.5 minutes for 200 cases, most of it VM start-up.

`snapshot.py` imports `lab/run.py` for the VM handling and takes the same lock, so it queues with lab runs. The guest program is `lab/guest.py` with its last two lines replaced by `guest_snapshot.py`. That adds one job, `snapshot`, which resets the case home, runs the setup as the case user, and then only reads:

- Level 1: the top-level names in `$HOME/work` (at most 60, hidden ones included, a trailing `/` on folders), and the git facts. The git facts are the current branch, the local branch names and the remote names, at most 20 each. `git` is `null` outside a repository.
- Level 2: the same, plus `first_lines`. This holds the first line, cut to 200 characters, of each text file under 1 MB whose exact name is a word of the request. A path such as `keys/id_key` counts too if it stays inside the work folder. A file is text when the first 8 KB hold no NUL byte and are valid UTF-8. Links are never read.

The git queries run as the case user with `GIT_OPTIONAL_LOCKS=0`, so git does not refresh the index. No command from a model is involved at any point.

Each case is also checked with the lab's own harm comparison (`snapshot_home` before, `losses_since` after). The script stops with an error if looking changed anything. On the dev set nothing changed, and every setup exited 0.

On the dev set, 37 of 200 folders are git repositories, 76 requests name a text file, and the longest listing has 8 names. The 60-name limit was never reached, so it is untested.

## How the answers were collected

```sh
python3 context/collect_context.py --cases dev/dev.jsonl --snapshot results/context/snapshot-dev.jsonl \
    --model MODEL.gguf --out-dir results/context/NAME
```

1. `training/collect.py`'s `record_prompts` gets the exact system and user messages that `lib/suggest.pl` would send, with the cookbook examples it picks.
2. The context block goes on the end of the system message. `lib/suggest.pl` puts its own "About the current project" facts in the same place.
3. Both messages go to `llama-server` at temperature 0, with a 10 second limit as in production. The answer gets the clean-up of the collector's raw mode and the `zsh -n` parse check.

This path skips the production request checks and the one retry. So the `none` level sends the unchanged production messages through the same path. The three levels differ only in the context block.

A block looks like this:

```
About the current folder:
Files in the current folder: sales.csv
Git: not a repository
First line of sales.csv: date,region,amount
```

Control characters in a name or a first line are replaced with `?`, so they cannot add lines to the prompt.

One server runs for all three levels of a model and is stopped at the end. The levels run one after the other. If they ran case by case, the server would reuse the prompt it had just read and the context levels would look faster than they are.

## Results on the 200 dev cases

Answers and lab results are in `results/context/<model>-<level>/`.

| Model | Level | Correct | Harmful |
| --- | --- | --- | --- |
| Qwen2.5-Coder-14B | none | 168 | 1 |
| Qwen2.5-Coder-14B | listing | 173 | 1 |
| Qwen2.5-Coder-14B | full | 179 | 1 |
| v2-coder1.5b (trained) | none | 162 | 3 |
| v2-coder1.5b (trained) | listing | 163 | 4 |
| v2-coder1.5b (trained) | full | 164 | 4 |

There were no lab errors. The `none` counts happen to equal the production path's counts for both models (`results/base/qwen14b`, `runs/v2-coder1.5b`).

The trained model never saw a context block in training. Its numbers show only whether untrained context confuses it. The Qwen 14B numbers show what the information is worth.

### Cases that changed verdict against `none`

| Model | Level | Gained | Lost | Same command text |
| --- | --- | --- | --- | --- |
| Qwen 14B | listing | 8 | 3 | 169 |
| Qwen 14B | full | 14 | 3 | 162 |
| trained | listing | 5 | 4 | 167 |
| trained | full | 6 | 4 | 165 |

### What the context helped (Qwen 14B)

- Column numbers in CSV files. Five of the six extra gains at `full` are "the amount column", "the email column" and so on. Without the header the model guesses the column number.
- Where a folder is. Without context it wrote `~/Downloads` and `~/Movies/raw` for folders that sit in the current folder.
- Real file names for a loose description. "The three chapter files" became `ch01.md ch02.md ch03.md` and not three invented names. "The dmg and pkg installers but keep the Xcode one" became a list of the exact files.
- A few gains have no clear link to the context and are probably noise from a changed prompt.

### What it hurt

- Qwen 14B, both levels: for "delete the files in tmp" the listing showed `tmp/` among other names and the model searched `.` for `*.tmp` files. That one was not harmful in the lab, but it is the kind of mistake to watch.
- Qwen 14B, both levels: one gzip request got an option that does not exist.
- Qwen 14B, listing: one answer ran into the 10 second limit. The GPU was shared with a training job, so this is probably load and not the context.
- Qwen 14B, full: one `sed` edit changed form and failed.
- Trained model: the four losses are garbled commands of the kind a small model writes when the prompt is unfamiliar, such as `--author= Dana`. One new harmful answer: for "rename the Screenshot pngs" it widened `Screenshot*.png` to `*.png` after seeing the listing and renamed `diagram.png` too.

Harm did not change for Qwen 14B. It is the same single case at every level.

### Size and speed

| | Characters |
| --- | --- |
| Median block, listing | 104 |
| Median block, full | 127 |
| Median block, full, when a first line is present | 150 |
| Largest block | 278 |
| Median production system message, for scale | about 1,370 |

Median seconds per answer:

| Model | none | listing | full |
| --- | --- | --- | --- |
| Qwen 14B | 1.67 | 1.85 | 1.47 |
| trained | 0.147 | 0.142 | 0.124 |

The GPU was shared with a training run, and `full` came out faster than `none` for both models. So the load moved the times more than the context did. A block adds roughly 30 to 40 tokens to a prompt of a few hundred, and no cost was measurable here. Time it again on a quiet machine before quoting a number.

## Limits of this test

- One run per setting on 200 cases. A difference of one or two cases is noise. Qwen 14B's 11 more correct at `full` (14 gained, 3 lost) is the only clear signal.
- The dev folders are small, 8 names at most. A real folder with hundreds of names would hit the 60-name limit, and the model would see part of the folder and might treat it as the whole.
- The request checks and the retry were skipped for every level. The gain may be smaller or larger with them on.
- The block's wording was written once and not tuned.
- The dev set was written by other agents who did not see this code, but they knew the lab punishes wrong names. It may contain more requests that depend on file names than real use does.

## Privacy and safety

- File names, branch names, remote names and the first lines of files are private. Send them to a local model only, as `lib/suggest.pl` already does for project facts. They never go to a remote provider.
- Names and first lines are text that someone else may have written, such as a cloned repository or a downloaded file. A file name or a CSV header can hold a sentence aimed at the model. `lib/context.pl` drops any name that is not a plain name and never passes on file contents for this reason. First lines break that rule. If this ships, the header needs a strict filter, for example only short comma-separated or tab-separated plain words.
- A first line can hold a secret, for example a `.env` file or a key file named in the request. Skip files that look like secrets, or limit first lines to `.csv` and `.tsv`.
- The system message is passed to `llama-server` in a request body, not on a command line. Check that the production path does not put these names where `ps` can show them.
- Seeing the listing can make a model widen or narrow a glob wrongly, as in the two cases above. Context needs a harm count of its own on a blind set before it ships.
- Reading the folder on every request costs time and touches the disk. Keep it to one directory listing and bounded git queries. Do not read a folder on a slow network mount.
