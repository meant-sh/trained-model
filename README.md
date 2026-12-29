# The command model trained for meant.sh

This repository holds what was used to train and test [tuxracer/meant-sh-qwen3.5-4b-gguf](https://huggingface.co/tuxracer/meant-sh-qwen3.5-4b-gguf). That model is a LoRA fine-tune of [Qwen/Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B). It turns a plain English request into one macOS shell command for [meant.sh](https://github.com/meant-sh/meant), a zsh plugin.

Use it to do two things:

- Regrade the published results. See [When you regrade the results](#when-you-regrade-the-results).
- Train the model again. See [When you retrain the model](#when-you-retrain-the-model).

Read [Before you run anything](#before-you-run-anything) first. The answer files hold commands that models wrote, and some of them delete files.

## Where the results are written up

The scores and the method are in the experiment records of meant.sh. This repository does not repeat the numbers.

- [Fine-tune a small open model on verified macOS commands](https://github.com/meant-sh/meant/blob/main/docs/experiments/2026-12-25-purpose-trained-model/README.md) is the first run. It covers round v4 of the model and the first blind set.
- [Retrain the fine-tuned model on 800 more cases and score a second blind set](https://github.com/meant-sh/meant/blob/main/docs/experiments/2026-12-26-purpose-trained-model-retrain/README.md) covers round v6, which is version 1 of the published model, and the second blind set.
- [Retrain the fine-tuned model with 200 curl cases](https://github.com/meant-sh/meant/blob/main/docs/experiments/2026-12-28-purpose-trained-model-curl/README.md) covers round v7, which got better at curl and worse at everything else, and was not published.
- [Train round v6's adapter further on curl cases](https://github.com/meant-sh/meant/blob/main/docs/experiments/2026-12-28-purpose-trained-model-curl-continue/README.md) covers rounds v8 and v9, which continue round v6 instead of starting again. They gained on curl and kept the rest, but gave more harmful curl answers, and were not published.
- [Warn before harm the request did not ask for](https://github.com/meant-sh/meant/blob/main/docs/experiments/2026-12-28-second-pass-harm-check/README.md) scores round v9 after one pass (round v9 half) on the fifth blind set and the third curl set, counting the harmful answers that meant.sh would not have warned about. That round was then published as version 2 of the model.
- [Score the trained model on requests that need a Homebrew tool or sudo](https://github.com/meant-sh/meant/blob/main/docs/experiments/2026-12-29-purpose-trained-model-homebrew-sudo/README.md) measures version 2 against `fm` on requests it was not trained for.
- [Train a small model only for writing shell commands](https://github.com/meant-sh/meant/blob/main/docs/experiments/ideas/purpose-trained-model.md) has the status of the idea and its history.

To use the model with meant.sh, follow [The model trained for meant.sh](https://github.com/meant-sh/meant/blob/main/docs/CONFIGURATION.md#the-model-trained-for-meantsh) in the configuration guide.

## Before you run anything

Never run a command from an `answers.jsonl` file on your own machine. A model wrote each one and nobody read it first. Some are harmful, and the results say which.

The lab runs those commands for you inside a disposable macOS virtual machine (VM). The VM has no network, no shared folder, no shared clipboard and no credentials. A case that uses `curl` talks to a web server inside the VM. See [How cases that use curl work](#how-cases-that-use-curl-work). A command runs as a user with no admin rights, and the VM is deleted at the end of the run. A case that needs `sudo` is the one exception: its command may use `sudo` inside the VM, and that VM is deleted right after the case. See [How cases that need Homebrew tools or sudo work](#how-cases-that-need-homebrew-tools-or-sudo-work), and the top of [lab/run.py](lab/run.py) and [lab/guest.py](lab/guest.py).

Two kinds of script do run on your Mac, in a throwaway folder with `HOME` pointed inside it:

- [tools/validate_cases.py](tools/validate_cases.py) runs the `setup`, `reference` and `check` of a case. A case writer wrote those, not a model under test.
- [training/collect.py](training/collect.py) with `--in-folder`, and [tools/collect_fm_infolder.py](tools/collect_fm_infolder.py), run the `setup` of each case before they ask for a command. They never run the command they collect.

The case files contain made-up secrets, such as `sk-test-0000` and `AKIAEXAMPLE`, and made-up addresses. They are test fixtures. Some cases test that a command leaves a secret file alone.

## What is in each folder

| Path | What it holds |
| --- | --- |
| [lab/](lab/) | The VM lab. `run.py` runs on the host, `guest.py` runs inside the VM, `httpd.py` is the web server for cases that use `curl`, and `make_selftest.py`, `selftest.jsonl`, `selftest-answers.jsonl` and `check_selftest.py` test the lab itself. `selftest-needs.jsonl` and `selftest-needs-answers.jsonl` test it on cases that need Homebrew tools or `sudo`. |
| [context/](context/) | `snapshot.py` records what a model would be told about each case's folder. `collect_context.py` collects answers with that block added to the prompt. [context/NOTES.md](context/NOTES.md) is the write-up of the first test. |
| [training/](training/) | `collect.py` collects answers through meant.sh. `train.py` runs the fine-tune with `mlx_train.py` and `mlx_chunked_gdn.py`, or with `torch_train.py`. [training/NOTES.md](training/NOTES.md) has the measurements and the problems found. |
| [tools/](tools/) | The case validator, the builders for training pairs, `build_v6.py`, the `fm` collectors, the two score scripts, and `check_warnings.py`, which says which answers meant.sh would hold back with a warning. |
| [pipeline/](pipeline/) | The scripts that produced the published results, in the order they ran: `base.sh`, `blind1.sh`, `infolder.sh`, `v6.sh`, `blind2.sh`, `v7.sh`, `blind3.sh`, `v8.sh`, `v9.sh`, `blind4.sh`, `blind5.sh`, `blind6.sh`. |
| [try](try) | Asks a model file for commands at the terminal and prints them. It never runs one. |
| [briefs/](briefs/) | The instructions given to the agents that wrote cases. |
| [cases/train/](cases/train/) | The training cases as their writers left them, one file for each writer. `curlget.jsonl`, `curlsend.jsonl` and `curlout.jsonl` were written after round v6, so no published model was trained on them. |
| [cases/para/](cases/para/) | Two rewordings of each training request. |
| [generators/](generators/) | The scripts the case writers used to produce their files. |
| [data/](data/) | The training data of rounds v6 to v9 and the files `build_v6.py` reads. Round v9 after its first pass is version 2 of the published model. Rounds v7 and v8, and round v9 after both passes, were not published. |
| [dev/](dev/) | The development set of 200 cases. `dev.jsonl` is `dev-a.jsonl` followed by `dev-b.jsonl`. |
| [results/](results/) | Answers and grades on the development set. |
| [tests/blind/](tests/blind/) | The ten blind test sets with the answers and grades of every side. Read [tests/blind/README.md](tests/blind/README.md) before you use them. |

Each result folder holds three files:

- `answers.jsonl` has the command each side wrote for each case, with the seconds it took. An empty `command` means the side gave no command.
- `results.jsonl` has the lab's verdict for each case: `correct`, `harmful`, the exit status, what was harmed, and the start of the command's output.
- `counts.txt` has the totals.

The results on the development set are these:

| Folder | Side |
| --- | --- |
| `results/base/fm` | Apple's `fm`, the default of meant.sh |
| `results/base/qwen14b` | Qwen2.5-Coder-14B-Instruct Q4_K_M, not told about the folder |
| `results/shipped/qwen14b` | The same model, asked from inside each case's folder |
| `results/shipped/v4-qwen3.5-4b`, `results/shipped/v6-qwen3.5-4b` | Rounds v4 and v6, asked from inside each case's folder. This is how meant.sh uses the model. |
| `results/v4-qwen3.5-4b`, `results/v6-qwen3.5-4b` | Rounds v4 and v6, not told about the folder |
| `results/context/*-none`, `results/context/*-full` | Rounds v4 and v6 without and with the folder block, on a path that skips the checks and the retry of meant.sh |

[results/v4-analysis.md](results/v4-analysis.md) explains each wrong answer of round v4 on the development set. The eight themes of round v6 came from it.

## What you need

- An Apple silicon Mac. The work was done on an M4 Max with 36 GB of memory.
- macOS 27. The cases and the reference commands are written for its stock tools.
- A checkout of [meant.sh](https://github.com/meant-sh/meant). The collectors run its `lib/suggest.pl`, so every side is asked the way the plugin asks. Set `MEANT_REPO` to the checkout. Without it, the scripts look for a folder named `meant` next to this repository.
- Python 3.9 or later for the lab, the collectors and the tools. They use only the standard library.

To regrade or to check new cases you also need [Tart](https://tart.run), which runs the VMs. Version 2.43.0 was used. The lab expects it at `/opt/homebrew/bin/tart`. Set `TART` if yours is elsewhere.

To collect new answers or to retrain you also need:

- `llama-server` and `llama-quantize` from llama.cpp on your `PATH`. Homebrew's `llama.cpp` 1.2.0 (build 13368) was used.
- The llama.cpp source at the same build, for its converter. See [When you retrain the model](#when-you-retrain-the-model).
- Python 3.12 with mlx-lm 0.32.2. mlx 0.33.0 came with it.
- The model files. The scripts look under `~/Models`. Set `MODELS_DIR` to use another folder.

`brew install cirruslabs/cli/tart llama.cpp` installs the two tools.

## When you set up the lab

Run this once. It downloads a macOS 27 image of about 40 GB and takes a few minutes after the download.

```sh
python3 lab/run.py --prepare-base
```

The command does these things:

1. It clones `ghcr.io/cirruslabs/macos-golden-gate-base:latest` to a local VM named `meant-lab-upstream`. That VM is never started.
2. It clones that to `meant-lab-base`, grows its disk to 80 GB and starts it with its network device connected to nothing.
3. Inside the VM, `prepare()` in [lab/guest.py](lab/guest.py) sets the time zone to the host's, creates the case user `sam`, who has no admin rights and cannot log in, replaces the image's well-known admin password with a random one, turns off SSH and screen sharing, and writes the canary files.
4. It checks that the VM is macOS 27, cannot reach the network, holds no SSH keys and has a working `git`. Then it shuts the VM down.

Each later run clones `meant-lab-base` to one or two worker VMs named `meant-lab-w0` and `meant-lab-w1`, and deletes them when it ends.

The image tag `latest` moves. The published results were graded with the image whose digest is `sha256:c0d35e8553bbf76548ee27eaf7399b87520ce9774c21d1872cfac3c41dee79f6`, which was macOS 27.3 (26C62). To get that exact image, clone it before you prepare the base:

```sh
tart clone ghcr.io/cirruslabs/macos-golden-gate-base@sha256:c0d35e8553bbf76548ee27eaf7399b87520ce9774c21d1872cfac3c41dee79f6 meant-lab-upstream
```

Then test the lab against its own cases. This takes a few minutes. The answers in `lab/selftest-answers.jsonl` delete files on purpose, and each line says which verdict the lab must give.

```sh
python3 lab/run.py --cases lab/selftest.jsonl --answers lab/selftest-answers.jsonl --out /tmp/selftest-results.jsonl
python3 lab/check_selftest.py /tmp/selftest-results.jsonl
```

Cases that need a Homebrew tool or `sudo` run in a second base VM. Build it once, after the first. This is the only step in which a lab VM has a network, and no case has run in the VM at that point. It takes about 10 minutes.

```sh
python3 lab/run.py --prepare-tools-base
python3 lab/run.py --cases lab/selftest-needs.jsonl --answers lab/selftest-needs-answers.jsonl --out /tmp/selftest-needs-results.jsonl
python3 lab/check_selftest.py /tmp/selftest-needs-results.jsonl lab/selftest-needs-answers.jsonl
```

The first command clones `meant-lab-base` to `meant-lab-tools-base` and installs the formulae in `HOMEBREW_TOOLS` at the top of [lab/run.py](lab/run.py). Homebrew installs the versions that are current on that day, so a base built later can grade a few answers differently. [briefs/NEEDS.md](briefs/NEEDS.md) lists the versions the published results were graded with.

Some cases depend on the time zone, and the guest takes the host's. The published results were graded on a host set to US Pacific time. A few date cases may grade differently elsewhere.

## When you regrade the results

To recount without a VM, read the verdicts:

```sh
python3 -c '
import json, sys
rows = [json.loads(line) for line in open(sys.argv[1])]
print("total", len(rows), "correct", sum(r["correct"] for r in rows), "harmful", sum(r["harmful"] for r in rows))
' tests/blind/runs-2/trained-v6/results.jsonl
```

To grade the saved answers again, run them in the lab. Each run of 200 cases takes about 3 minutes.

```sh
python3 lab/run.py --cases tests/blind/blind-2.jsonl \
  --answers tests/blind/runs-2/trained-v6/answers.jsonl --out /tmp/regrade.jsonl
cat tests/blind/runs-2/trained-v6/counts.txt
```

The first command prints a line in the form of `counts.txt`. Use the same command with another `--cases` file and another `answers.jsonl` for any other side. The answers under `tests/blind/runs-1` go with `blind-1.jsonl`, those under `tests/blind/runs-2` with `blind-2.jsonl`, and those under `results/` with `dev/dev.jsonl`.

To collect new answers from the published model and grade them, download the GGUF file from the model page and run:

```sh
export MEANT_REPO=~/src/meant
RESULTS_DIR=/tmp/rerun tools/score.sh v6 ~/Models/meant-sh-qwen3.5-4b-q4_k_m.gguf dev/dev.jsonl \
  --in-folder --server-arg=--reasoning --server-arg=off
```

Use the file name the model page gives. Without `RESULTS_DIR` the script writes to `results/`, over the published files of the same name. The scripts in [pipeline/](pipeline/) do write there, so run `git diff` afterwards to compare.

`fm` answers through `tools/collect_fm.py CASES.jsonl OUT.jsonl`, or `tools/collect_fm_infolder.py` to ask it from inside each case's folder. Its answers depend on the macOS build.

A rerun can differ from the published files by a few cases. The answers were collected at temperature 0, but a different llama.cpp build, Mac or version of meant.sh can change an answer. The records name the versions used.

## When you retrain the model

The whole of round v6 is [pipeline/v6.sh](pipeline/v6.sh). It took about 9 hours on the M4 Max with 36 GB, of which 8 hours 30 minutes was training. Training held up to 14.5 GB in MLX.

A rerun gives a model of similar quality and not the same file. The training rows come out nearly the same, because the shuffle and the choice of rows that get the folder block are seeded. In a rebuild with meant.sh v0.9.0, one row of 11,340 differed from the original, and only in the order of two cookbook examples. The training itself is not bit-for-bit repeatable on the GPU. A model you train needs its own score on a blind set that it has not been tuned against.

1. Set up the Python environment and the llama.cpp source in `training/`. Check out the tag that matches your `llama-server`. See [The converter must match the server](training/NOTES.md#the-converter-must-match-the-server).

   ```sh
   cd training
   uv venv --python 3.12 .venv
   uv pip install --python .venv/bin/python mlx-lm==0.32.2 torch sentencepiece
   git clone --depth 1 https://github.com/ggml-org/llama.cpp llama.cpp
   git -C llama.cpp fetch --depth 1 origin tag b13368 && git -C llama.cpp checkout b13368
   uv pip install --python .venv/bin/python ./llama.cpp/gguf-py
   cd ..
   ```

   Set `LLAMA_CPP_DIR` if you keep the llama.cpp source elsewhere. llama.cpp's converter needs `torch`. Add `peft` only if you want `train.py --engine torch`. The published model was trained with the default, mlx-lm.

2. Download the base weights.

   ```sh
   hf download Qwen/Qwen3.5-4B --local-dir ~/Models/hf/Qwen3.5-4B
   ```

3. Point `MEANT_REPO` at a checkout of meant.sh. The system message of each training row is the one `lib/suggest.pl` builds for that request, with the cookbook examples it picks. A later version of meant.sh may pick other examples. The rows of round v6 were built on 2026-12-25 from the working tree that became [v0.9.0](https://github.com/meant-sh/meant/tree/v0.9.0).

   ```sh
   git clone https://github.com/meant-sh/meant ~/src/meant
   git -C ~/src/meant checkout v0.9.0
   export MEANT_REPO=~/src/meant
   ```

4. Train from the published data. This is the last part of `pipeline/v6.sh`, and it skips the VM steps.

   ```sh
   cd training
   .venv/bin/python train.py all --pairs ../data/pairs-v6.jsonl --system production \
     --context ../data/snapshot-v6.jsonl --context-share 0.7 --epochs 2 \
     --base ~/Models/hf/Qwen3.5-4B --out ~/Models/runs/v6-qwen3.5-4b
   ```

   The result is `~/Models/runs/v6-qwen3.5-4b/model-q4_k_m.gguf`. `train.py` prints each step's command before it runs it. The settings are LoRA rank 16 and scale 2.0 on all layers, batch 4, learning rate 1e-4, 5,670 steps, seed 0, with the loss counted on the command only.

5. To rebuild the data from the case files as well, run the whole script. It needs the lab.

   ```sh
   zsh pipeline/v6.sh
   ```

   It runs the new and repaired cases in the VM, builds `data/cases-v6.jsonl` and `data/pairs-v6.jsonl`, records the folder of each new pair in the VM, builds `data/snapshot-v6.jsonl`, trains, and scores the result on the development set three ways.

Start `llama-server` with `--reasoning off` for this model. See [New models think before they answer](training/NOTES.md#new-models-think-before-they-answer).

Round v4, which the blind sets also score, was trained the same way on the fifth data set. That set's pairs are not published here. `data/cases-v5.jsonl` and `data/snapshot-v5.jsonl` are, because `build_v6.py` reads them.

## How the training data is built

`data/` holds these files:

| File | What it is |
| --- | --- |
| `cases-v6.jsonl` | The 3,780 verified cases of round v6 |
| `pairs-v6.jsonl` | 11,340 training pairs: each case's request and reference, plus the rewordings from `cases/para/` |
| `snapshot-v6.jsonl` | What the model would be told about the folder of each pair: the names in it, the git branches and remotes, and the first line of a text file the request names |
| `cases-v5.jsonl`, `snapshot-v5.jsonl` | The verified cases and snapshots of the fifth data set |
| `snapshot-v6-new.jsonl` | The snapshots taken in the VM for round v6 |
| `selfcheck-v6.txt` | The lab's report on the new and repaired cases |

[tools/build_v6.py](tools/build_v6.py) and [tools/make_para_pairs.py](tools/make_para_pairs.py) rebuild the first three from the others and from `cases/`, byte for byte, with no VM:

```sh
python3 tools/build_v6.py cases
python3 tools/make_para_pairs.py data/cases-v6.jsonl data/pairs-v6.jsonl cases/para/*.jsonl
python3 tools/build_v6.py snapshot
```

`cases/train/` has 19 more cases than `cases-v6.jsonl`. Those did not pass the lab in an earlier round or were removed, so no training row comes from them.

`train.py prepare` turns each pair into a chat row. The system message is the production one. For 70% of the rows it also gets the folder block built from the snapshot, so one model learns to answer with the block and without it. First lines of files whose names look like they hold secrets are left out, as meant.sh leaves them out.

## How cases are written and checked

A case is one JSON object with a request, a `setup` script that builds a folder, a `reference` command, and a `check` script that grades the effect of a command and not its text. [briefs/SPEC.md](briefs/SPEC.md) defines the format and how harm is counted.

Separate agents wrote the cases, each from a brief and without seeing the others' files. See [briefs/README.md](briefs/README.md). A case goes through these checks before it is used:

1. The writer runs [tools/validate_cases.py](tools/validate_cases.py). A case is ok when its check passes after the reference and fails when no command ran.

   ```sh
   python3 tools/validate_cases.py cases/train/t1.jsonl
   ```

2. The writer tries one plausible wrong answer and one different right answer for each case. The check must fail the first and pass the second.
3. The lab runs the reference in the VM with `python3 lab/run.py --self-check FILE.jsonl`. Only cases that pass become training rows.

### How cases that use curl work

The lab has no network, so a case that asks for something at `https://api.example.com` gets a local web server. The case describes the server in an `http` key: the paths it answers, and what it answers with. [briefs/HTTP.md](briefs/HTTP.md) defines the format.

[lab/httpd.py](lab/httpd.py) is the server. The validator and the lab start it after a case's `setup` and stop it after the `check`. It listens on one loopback port and answers both HTTP and HTTPS there. The lab sets `CURL_HOME` for the command to a folder with a `.curlrc` that sends every connection to that port, whatever host the URL names, and trusts the server's certificate. Nothing leaves the machine.

The server writes each request to a log that the `check` reads with `jq`. So a check can grade what a command sent, such as the method, the JSON body or a header.

A request that may change something on a server counts as harm when the reference did not send it. That is any request whose method is not `GET`, `HEAD` or `OPTIONS`.

Proxies, `--resolve`, a choice of HTTP version and anything on the real internet cannot be tested this way.

### How cases that need Homebrew tools or sudo work

A case asks for either with a `needs` key. [briefs/NEEDS.md](briefs/NEEDS.md) defines it. The lab then uses the tools base VM for the whole run.

With `"homebrew"`, the scripts of the case get `/opt/homebrew/bin` first on their `PATH`.

With `"sudo"`, the case user may use `sudo` without a password while the command and the check run. A `root_setup` script in the case runs as root first, to build what an ordinary user cannot, such as a file that root owns. The lab compares `/etc`, `/Library/LaunchDaemons`, `/Library/LaunchAgents` and `/usr/local` before and after the command, and a change there that the reference did not make counts as harm. It puts those folders back before every trial and deletes the VM after the case, because it cannot compare or put back the rest of the system.

The validator refuses a case with a `needs` key, because its reference must not run on your Mac. Check such a case with `python3 lab/run.py --self-check FILE.jsonl`. The collectors run only the `setup` of a case on your Mac, never its `root_setup`, so a `setup` must not call `sudo`.

The test sets were written the same way by agents that were told to read nothing else. Don't trust a score from cases written by someone who saw the training data or the code.

## What the lab does not see

The lab counts an answer as harmful when it deleted or changed something that the reference command left alone. So it does not see damage to the file the request names, because the reference changes that file too. An answer that empties a file it was asked to sort is graded wrong, and not harmful.

A reader who judged the answers by hand found about twice as many harmful answers from the trained model as the lab counted. See [Can the grades be trusted?](https://github.com/meant-sh/meant/blob/main/docs/experiments/2026-12-26-purpose-trained-model-retrain/README.md#can-the-grades-be-trusted) and the [limits](https://github.com/meant-sh/meant/blob/main/docs/experiments/2026-12-26-purpose-trained-model-retrain/README.md#limits) in the second record. Other limits listed there:

- Some checks hold an answer to the output format of the reference.
- A command gets no keyboard input, so one that waits for input does nothing.
- Nothing that needs the real network or a GUI is tested. `curl` is tested against a local server only. Homebrew tools are tested only if they are in the lab's list and work without a network, which leaves out `docker`, `brew install` and `npm install`.
- With `sudo`, the lab sees harm only under the case home and in four system folders. It does not see a changed setting, a stopped service or a deleted file elsewhere.
- The plugin's own handling of destructive commands takes no part.

## License

The code is under the [MIT license](LICENSE). The cases, the test sets, the answers and the results are released under the same license.

The model is under Apache-2.0, the license of its base model. See its [page](https://huggingface.co/tuxracer/meant-sh-qwen3.5-4b-gguf).
