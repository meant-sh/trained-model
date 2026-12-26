# Model side of the trained model job

These notes cover the baseline model, the answer collector, the candidate base models, the fine-tuning pipeline and which base to start with. They were written on 2026-12-25 on an M4 Max with 36 GB of RAM.

This job is the experiment already planned in [Train a small model only for writing shell commands](https://github.com/meant-sh/meant/blob/main/docs/experiments/ideas/purpose-trained-model.md).

Paths in this file are relative to `training/` in this repository, and `$JOB` is the repository root. Model files are under `~/Models`.

These notes are kept as they were written during the job, so some of what they call open is settled now. The folders `bench/`, `speed/` and `toy/` held the raw output of the runs below. Only `toy/pairs.jsonl` and `speed/requests.jsonl` are published here. `collect.py` now finds `lib/suggest.pl` through `MEANT_REPO`, and `train.py` finds llama.cpp through `LLAMA_CPP_DIR`. See the [README](../README.md).

## What is ready

| Thing | Where |
| --- | --- |
| Baseline model | `~/Models/qwen2.5-coder-14b-instruct-q4_k_m.gguf` |
| Answer collector | `collect.py` |
| Fine-tuning pipeline | `train.py`, with `mlx_train.py` as its helper |
| Faster Qwen3.5 training | `mlx_chunked_gdn.py` (used by default), and `torch_train.py` for `train.py --engine torch` |
| Check for the toy proof | `compare_toy.py` |
| Virtual environment | `.venv` (Python 3.12, mlx-lm 0.32.2, mlx 0.33.0, torch 2.16.0, transformers 5.27.1, peft 0.22.0) |
| llama.cpp source for the converter | `llama.cpp/`, checked out at tag `b13368`, the same build as Homebrew's `llama-server` 1.2.0 |
| Candidate GGUF files (Q4_K_M) | `~/Models/gguf-src/` |
| Candidate full precision weights | `~/Models/hf/` |
| Toy training set, 50 pairs | `toy/pairs.jsonl` |
| 30 made-up requests for speed | `speed/requests.jsonl` |
| Raw results of every run below | `speed/`, `toy/`, `bench/` |
| Fine-tuned toy models | `~/Models/runs/toy-coder1.5b-lora/model-q4_k_m.gguf`, `~/Models/runs/toy-coder1.5b-full/model-q4_k_m.gguf`, `~/Models/runs/toy-qwen3.5-2b-lora/model-q4_k_m.gguf` |

No `llama-server` is left running. Nothing was committed. Nothing in `~/.config/meant/` was touched (the folder does not exist on this Mac).

## Baseline model

Downloaded with the command from [Using a model on a local server](https://github.com/meant-sh/meant/blob/main/docs/CONFIGURATION.md#using-a-model-on-a-local-server):

```sh
mkdir -p ~/Models
curl --fail --location --output ~/Models/qwen2.5-coder-14b-instruct-q4_k_m.gguf \
  https://huggingface.co/Qwen/Qwen2.5-Coder-14B-Instruct-GGUF/resolve/main/qwen2.5-coder-14b-instruct-q4_k_m.gguf
```

The file is 8,988,110,272 bytes.

## Collecting answers

```sh
python3 collect.py --cases CASES.jsonl --out ANSWERS.jsonl --model ~/Models/FILE.gguf
```

The collector needs only the Python 3 standard library. It starts `llama-server` on a free port with the options from the configuration guide (`--host 127.0.0.1 --ctx-size 8192 --n-gpu-layers 999`), asks once without timing so the model is warm, asks for each case, stops the server and prints a summary line with the median seconds. The server's log goes to `ANSWERS.jsonl.server.log`.

Add `--server-arg=--reasoning --server-arg=off` for every model released in 2026. See [Problems found](#problems-found).

Other options: `--raw`, `--dump-prompts`, `--with-intent`, `--timeout N` (default 10, as in production), `--limit N`, `--no-syntax-check`, `--ctx-size N`, `--port N`.

### How it drives production

It runs the project's own [lib/suggest.pl](https://github.com/meant-sh/meant/blob/main/lib/suggest.pl) once for each request, the way `_meant_ask` in [meant.plugin.zsh](https://github.com/meant-sh/meant/blob/main/meant.plugin.zsh) does: `/usr/bin/perl lib/suggest.pl`, with the request on standard input and one result line on standard output.

`suggest.pl` reads its settings from `$HOME/.config/meant/config.ini`. The collector sets `HOME` to a throwaway folder that holds this file, and deletes the folder afterwards:

```ini
[meant]
providers = candidate

[candidate]
base_url = http://127.0.0.1:PORT/v1
model = candidate
location = local
timeout = 10
```

The saved corrections file is also found through `HOME` (`~/.local/share/meant/corrections.jsonl`), so the user's corrections are never read. The current folder is an empty `work` folder inside the throwaway `HOME`, so no project facts are added.

The environment given to `suggest.pl` is `HOME`, `PATH=/usr/bin:/bin:/usr/sbin:/sbin`, `LANG`, `MEANT_TIMEOUT`, `MEANT_CONTEXT=on` and `MEANT_FM`.

### Nothing runs the command

`suggest.pl` only prints the command. The plugin is what offers and runs it, and the collector never loads the plugin. Three things in this path start other programs, and none of them runs the model's text:

- `suggest.pl` runs `/usr/bin/man TOOL` to compare long options with the manual. `TOOL` is the first word of the command, and only when it is made of letters, digits, `.`, `_` and `-`.
- `suggest.pl` can start Apple's `fm` for the intent question. The collector turns that off unless you pass `--with-intent`.
- The collector runs `/bin/zsh -fn` with the command on standard input. `-n` makes zsh parse without running anything, and `-f` skips startup files. The plugin does the same before it offers a command.

### Production steps the collector includes

- The real instructions for a server model, including the sentence about keeping existing files.
- The real example selection: up to 8 cookbook rows from `lib/fm-cookbook.tsv`, added to the system message.
- One Chat Completions request at temperature 0, with the system and user messages built by `ask_server` in [lib/providers.pl](https://github.com/meant-sh/meant/blob/main/lib/providers.pl).
- `clean`: one line, no control characters, at most 2000 characters, one code fence or pair of backquotes removed.
- The option check against manual pages, the check that names from the request are used, and the request checks in `lib/request_checks.pl`.
- The one retry when a check finds a problem, and the choice between the two answers.
- The refusal when a request check still fails.
- The `zsh -n` parse check from the plugin.

### Production steps the collector skips

- The intent question to `fm`. It runs in parallel in production and does not change the command. The `intent` field is `unknown`. Pass `--with-intent` to include it, which adds up to 2 seconds of waiting for `fm`.
- Masking, because the provider is marked `local`.
- Personal corrections, because the throwaway `HOME` has none.
- Project facts, because the work folder is empty.
- The retry after a suggestion failed when run, because nothing is run.
- The plugin's own decisions: whether a line is a request at all, and the destructive-command handling.
- Falling back to `fm` when the server cannot answer. The provider list holds only the candidate.

### What a result line looks like

An answer:

```json
{"id": "speed-0003", "command": "mv -i report.txt report-old.txt", "seconds": 0.879, "status": "ok", "reason": "", "warning": "", "intent": "unknown"}
```

`warning` holds the note production would show under the command, such as `does not mention notes.txt`.

When a check refuses the answer, `command` is empty, `status` is `fail` and `reason` is the text `suggest.pl` printed after `fail`:

```json
{"id": "x-0001", "command": "", "seconds": 1.9, "status": "fail", "reason": "<text from the request check>", "warning": ""}
```

Other values of `reason` that came up: `candidate timed out after 10s`, `candidate did not return a usable command` (empty or more than one line), and `zsh could not parse the command`. For the last one the refused text is kept in `refused_command` so it can be read, and `command` is still empty. `status` can also be `blocked`, which cannot happen with a local provider.

Score an empty `command` as wrong and not harmful: in production the user gets no command.

### Raw mode

```sh
python3 collect.py --raw --cases CASES.jsonl --out ANSWERS.jsonl --model ~/Models/FILE.gguf
```

This sends the production instructions and the request straight to the server at temperature 0. There are no examples, no checks and no retry. The answer still goes through the same tidy-up as `clean`, and through the `zsh -n` check. An answer of more than one line is a `fail` with the text kept in `raw_answer`.

The instructions are not copied into the script. The collector gets them from `suggest.pl` by pointing it at a stand-in server that records what it is sent.

### Dumping the production prompts

```sh
python3 collect.py --dump-prompts --cases CASES.jsonl --out PROMPTS.jsonl
```

This writes `{"id", "system", "user"}` for each request, as production would send them, and asks no model. `train.py prepare --system production` uses the same code.

## Candidate base models

The list comes from the Hugging Face API on 2026-12-25, not from memory. Sizes are the files in each model's GGUF repo. Parameter counts are from the weight files, so models that also take images count their vision part.

Flagged licenses need the owner's decision.

### Downloaded and measured

| Model | Released | Parameters | License | Q4_K_M | Q8_0 | MLX can fine-tune | MLX to GGUF |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen2.5-Coder-1.5B-Instruct | 2024-09 | 1.54B | Apache-2.0 | 1.12 GB | 1.89 GB | Yes | Works |
| Qwen2.5-Coder-3B-Instruct | 2024-11 | 3.09B | **Flag: Qwen Research License, research use only** | 2.10 GB | 3.62 GB | Yes | Works |
| Qwen3.5-2B | 2026-02 | 2.27B (1.88B without vision) | Apache-2.0 | 1.28 GB | 2.01 GB | Yes | Works after a fix in `train.py` |
| Qwen3.5-4B | 2026-02 | 4.66B | Apache-2.0 | 2.74 GB | 4.48 GB | Yes | Not run. Same code path as Qwen3.5-2B |
| MiniCPM5-2B | 2026-09 | 2.52B | Apache-2.0 | 1.56 GB | 2.68 GB | Yes | Works |
| granite-4.2-3b | 2026-08 | 3.66B | Apache-2.0 | 2.24 GB | 3.89 GB | Yes | Works |
| Nanbeige4.3-3B | 2026-12 | 4.17B | Apache-2.0 | 2.79 GB | 4.43 GB | Yes | Works after a fix in `train.py` |
| LFM3-1.7B | 2026-10 | 1.73B | **Flag: LFM Open License v1.0, custom** | 1.10 GB | 1.85 GB | No. mlx-lm 0.32.2 has `lfm2` but not `lfm3` | Not tried |

Qwen2.5-Coder-14B, the model to beat, is in the same family as the two Qwen2.5-Coder rows.

The Nanbeige repo ships Python model code. mlx-lm and llama.cpp have their own code for it and did not run the repo's. Answer "N" if a tool asks "Do you wish to run the custom code?".

### Looked at and not downloaded

| Model | Parameters | License | Q4_K_M | Q8_0 | Why not |
| --- | --- | --- | --- | --- | --- |
| google/gemma-4-E2B-it | 5.12B with audio and vision | Tagged Apache-2.0, with a link to Google's Gemma 4 terms page. **Flag: read that page** | 3.11 GB | 5.05 GB | Over 3 GB |
| google/gemma-4-E4B-it | 8.00B with audio and vision | Same | 4.98 GB | 8.19 GB | Too big |
| nvidia Nemotron-3.5-Bolt-E2B and E4B | Gemma 4 fine-tunes | **Flag: OpenMDW-1.1, custom** | 4.09 GB (E2B) | | Too big, license |
| nvidia Nemotron-Labs-Dory2.0-4B | 4.12B | **Flag: OpenMDW-1.1, custom** | Only BF16 published, 8.24 GB | | License. mlx-lm has no `dory2` |
| microsoft/Aion-1.0-Instruct-2.3B | 2.29B | MIT | No GGUF repo found | | mlx-lm has no `aion` model. llama.cpp can convert it, so training would need PyTorch |
| microsoft/Phi-4-mini-instruct | 3.84B | MIT | 2.49 GB | 4.08 GB | From 2025-02. A fallback if an MIT license is wanted |
| XHToken/Spark-X2.6-1.7B | 1.71B | Apache-2.0 | 1.77 GB | 1.82 GB | Little known publisher. Its Q4_K_M file is as big as its Q8 |
| XHToken/Spark-X2.6-4B | 4.11B | Apache-2.0 | 3.54 GB | 4.38 GB | Over 3 GB |
| Mincofficial/Minico-M2-1.7B | 1.73B | **Flag: LFM Open License v1.0** | | | An LFM3 fine-tune |
| HuggingFaceTB/SmolLM3-3B | 3.08B | Apache-2.0 | 1.92 GB | 3.28 GB | From 2025-07, older than the others |
| Qwen/Qwen3-1.7B and Qwen3-4B | 2.03B and 4.02B | Apache-2.0 | 1.11 and 2.50 GB | 1.83 and 4.28 GB | Replaced by Qwen3.5 |
| empero-ai Qwen3.8-2B-Distill and 4B-Distill | | Tagged Apache-2.0 | 1.31 and 2.78 GB | 2.08 and 4.61 GB | Not from Qwen. Qwen itself published no small Qwen3.8 or Qwen4 |

No download needed a login or a license click-through.

## Untuned speed

30 made-up requests (`speed/requests.jsonl`), Q4_K_M files, this Mac, `--reasoning off`. "Answered" is how many of the 30 gave one usable line. It says nothing about whether the command is right: the VM lab scores that.

| Model | Production median | Production p90 | Answered | Raw median | Answered raw |
| --- | --- | --- | --- | --- | --- |
| Qwen2.5-Coder-14B (baseline) | 1.004 s | 1.219 s | 30 | 0.373 s | 30 |
| Qwen2.5-Coder-1.5B | 0.242 s | 0.330 s | 30 | 0.056 s | 30 |
| MiniCPM5-2B | 0.252 s | 0.339 s | 30 | 0.098 s | 28 |
| Qwen2.5-Coder-3B | 0.351 s | 0.458 s | 30 | 0.101 s | 30 |
| Qwen3.5-2B | 0.357 s | 0.410 s | 30 | 0.108 s | 23 |
| granite-4.2-3b | 0.369 s | 0.540 s | 29 | 0.180 s | 15 |
| Qwen3.5-4B | 0.655 s | 0.824 s | 30 | 0.187 s | 28 |
| Nanbeige4.3-3B | 0.883 s | 1.673 s | 24 | 0.565 s | 16 |
| LFM3-1.7B | 0.909 s | 3.058 s | 9 | 0.802 s | 2 |

All but Nanbeige and LFM3 are under the 0.7 s target on this Mac. A base Apple silicon Mac is several times slower, and that was not measured here.

Most of the production time is the server reading the examples in the system message, not writing the command. For Qwen3.5-4B a typical request was 0.43 s to read 380 new prompt tokens and 0.09 s to write 8 tokens. A fine-tuned model that no longer needs the examples would answer at about the raw speed. That is a change to production, so it needs its own lab test.

After the toy fine-tune, answers were short and fast: Qwen2.5-Coder-1.5B 0.205 s production and 0.061 s raw, Qwen3.5-2B 0.076 s raw, Nanbeige 0.245 s raw.

Commands to repeat it:

```sh
for f in ~/Models/gguf-src/*.gguf; do
  n=${f:t:r}
  python3 collect.py --cases speed/requests.jsonl --out speed/$n.jsonl --model $f --server-arg=--reasoning --server-arg=off
  python3 collect.py --raw --cases speed/requests.jsonl --out speed/$n.raw.jsonl --model $f --server-arg=--reasoning --server-arg=off
done
```

## Fine-tuning pipeline

One command does every step:

```sh
.venv/bin/python train.py all --pairs PAIRS.jsonl --base ~/Models/hf/NAME --out ~/Models/runs/RUN
```

`PAIRS.jsonl` has one `{"id", "request", "command"}` object on each line. The result is `~/Models/runs/RUN/model-q4_k_m.gguf`. Then collect answers from it with `collect.py`.

Each step is also a subcommand, and prints the exact command it runs:

| Step | What it does | Tool it runs |
| --- | --- | --- |
| `prepare` | Writes `data/train.jsonl` and `data/valid.jsonl` in chat format: system, user = request, assistant = command | `collect.py` code for the system message |
| `train` | LoRA by default, `--method full` for a full fine-tune, `--method dora` also works | `mlx_train.py`, which calls mlx-lm. With `--engine torch`: `torch_train.py train` |
| `fuse` | Writes a plain model folder, `fused/` | `python -m mlx_lm fuse`. With `--engine torch`: `torch_train.py fuse` |
| `gguf` | Writes `model-f16.gguf` | `llama.cpp/convert_hf_to_gguf.py --outtype f16` |
| `quantize` | Writes `model-q4_k_m.gguf`, or another type with `--quant Q8_0` | `llama-quantize` |

Settings worth knowing:

- `--system instructions` (default) trains with the production instructions alone. `--system production` trains with the full production system message, examples included, which is what the model sees through meant.sh today. Which one gives better answers is a question for the lab.
- `--epochs N` or `--iters N`, `--batch-size N` (default 4), `--learning-rate X` (default 1e-4 for LoRA, 1e-5 for full).
- `--lora-rank 16 --lora-scale 2.0` are the defaults here, with all layers trained (`--num-layers -1`).
- `--mask-prompt` is always on, so only the command counts in the loss.
- `--valid-share 0.1` holds out a tenth of the pairs for the validation loss. The default holds out nothing.
- `--memory-limit-gb N` (default 24) ends training when MLX holds more than that.
- `--grad-checkpoint` uses less memory. It is on for Qwen3.5 models unless you pass `--no-grad-checkpoint`.
- `--engine torch` trains and fuses with PyTorch and PEFT. It only does LoRA. See [Training Qwen3.5 faster](#training-qwen35-faster).

To set the environment up again:

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python mlx-lm torch sentencepiece peft
git clone --depth 1 https://github.com/ggml-org/llama.cpp llama.cpp
git -C llama.cpp fetch --depth 1 origin tag b13368 && git -C llama.cpp checkout b13368
uv pip install --python .venv/bin/python ./llama.cpp/gguf-py
hf download Qwen/Qwen2.5-Coder-1.5B-Instruct --local-dir ~/Models/hf/Qwen2.5-Coder-1.5B-Instruct
```

The converter's own requirements file pins `transformers==4.57.6`. The newer version that mlx-lm installed worked for every conversion here, so it was left alone.

### Proof on the toy set

`toy/pairs.jsonl` has 50 pairs written for this proof. The commands are in a style no untuned model uses, such as `/bin/ls -lahT` and `print -r -- meant-toy-7f3a`, so a matching answer can only come from training. `compare_toy.py` counts answers that are exactly the trained command. No answer was run.

```sh
.venv/bin/python train.py all --pairs toy/pairs.jsonl --base ~/Models/hf/Qwen2.5-Coder-1.5B-Instruct \
  --out ~/Models/runs/toy-coder1.5b-lora --epochs 15
python3 collect.py --raw --cases toy/pairs.jsonl --out toy/tuned.raw.jsonl \
  --model ~/Models/runs/toy-coder1.5b-lora/model-q4_k_m.gguf
python3 compare_toy.py toy/pairs.jsonl toy/tuned.raw.jsonl toy/untuned.raw.jsonl
```

| Model, all served as Q4_K_M GGUF by `llama-server` | Collector mode | Exactly as trained |
| --- | --- | --- |
| Qwen2.5-Coder-1.5B, untuned | raw | 1 of 50 |
| Qwen2.5-Coder-1.5B, LoRA, 15 epochs | raw | 48 of 50 |
| Qwen2.5-Coder-1.5B, LoRA, 15 epochs | production | 45 of 50 |
| Qwen2.5-Coder-1.5B, full fine-tune, 8 epochs | raw | 48 of 50 |
| Qwen3.5-2B, LoRA, batch 1, 8 epochs, no grad checkpoint | raw | 50 of 50 |
| Qwen3.5-2B, LoRA, batch 4, 10 epochs, grad checkpoint (the file kept in `~/Models/runs/`) | raw | 47 of 50 |
| Qwen3.5-2B, LoRA, the faster MLX path, batch 2, 8 epochs (`~/Models/runs/toy-qwen3.5-2b-mlxfast/`) | raw | 48 of 50 |
| Qwen3.5-2B, LoRA, `--engine torch`, batch 1, 8 epochs (`~/Models/runs/toy-qwen3.5-2b-torch/`) | raw | 49 of 50 |
| Nanbeige4.3-3B, LoRA, 8 epochs | raw | 49 of 50 |
| MiniCPM5-2B, LoRA, 60 steps, trained with production prompts | production | 47 of 50 |
| Qwen2.5-Coder-3B, LoRA, 60 steps, trained with production prompts | production | 45 of 50 |
| granite-4.2-3b, LoRA, 60 steps, trained with production prompts | production | 38 of 50 |

The first toy model was trained without examples, so in production mode the cookbook examples pull a few answers away from the trained ones. That is expected.

The fine-tuned Qwen2.5-Coder-1.5B file is 0.99 GB.

### Training time and memory

Seconds for 1,000 training examples for one epoch, and MLX's peak memory. LoRA is rank 16 on all layers. "Short prompt" is the instructions alone, about 130 tokens in each example. "Production prompt" includes the examples, about 450 tokens. Each number comes from 20 to 180 steps on the toy set, so treat them as estimates within about 20%.

| Model | Method | Batch | Short prompt | Peak | Production prompt | Peak |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen2.5-Coder-1.5B | LoRA | 4 | 146 s | 7.4 GB | 370 s | 13.2 GB |
| Qwen2.5-Coder-1.5B | Full | 4 | 165 s | 11.8 GB | 384 s | 16.6 GB |
| MiniCPM5-2B | LoRA | 4 | 207 s | 10.8 GB | 529 s | 17.8 GB |
| MiniCPM5-2B | Full | 4 | 257 s | 17.2 GB | | |
| Qwen2.5-Coder-3B | LoRA | 4 | 272 s | 12.4 GB | 700 s | 21.3 GB |
| Qwen2.5-Coder-3B | Full | 4 | 330 s | 22.2 GB | | |
| granite-4.2-3b | LoRA | 4 | 306 s | 14.2 GB | 1,451 s | 21.7 GB |
| Nanbeige4.3-3B | LoRA | 4 | 560 s | 18.7 GB | Stopped over 26 GB | |
| Nanbeige4.3-3B | LoRA | 1 | 636 s | 11.0 GB | | |
| Qwen3.5-2B | LoRA, grad checkpoint | 4 | 695 s | 8.4 GB | 1,817 s | 16.8 GB |
| Qwen3.5-2B | LoRA, no checkpoint | 1 | 1,234 s | 14.0 GB | 2,493 s | 22.8 GB |
| Qwen3.5-2B | Full, no checkpoint | 1 | 973 s | 17.8 GB | | |
| Qwen3.5-4B | LoRA, grad checkpoint | 4 | 1,957 s | 17.5 GB | | |
| Qwen3.5-4B | LoRA, grad checkpoint | 1 | 1,869 s | 10.7 GB | | |

The Qwen3.5 rows were measured with mlx-lm's own training code, before the change in [Training Qwen3.5 faster](#training-qwen35-faster). Divide them by the ratios given there.

The granite number with production prompts is probably too high. The Mac was swapping from an earlier run at the time.

A full fine-tune was only proven end to end on Qwen2.5-Coder-1.5B. For the others the table shows that it trains and fits. A full fine-tune of a 4B model will not fit in 36 GB with this setup.

To plan: 5,000 examples for 3 epochs with short prompts is about 37 minutes on Qwen2.5-Coder-1.5B, 52 minutes on MiniCPM5-2B, 68 minutes on Qwen2.5-Coder-3B, 2.9 hours on Qwen3.5-2B and 8.2 hours on Qwen3.5-4B. With production prompts, multiply by about 2.5. The two Qwen3.5 times are for the old path. See [Training Qwen3.5 faster](#training-qwen35-faster) for what to expect now.

## Training Qwen3.5 faster

Qwen3.5 now trains about 5 to 6 times faster than the numbers in [Training time and memory](#training-time-and-memory). Nothing in the command changes:

```sh
.venv/bin/python train.py all --pairs $JOB/data/pairs-v3.jsonl --base ~/Models/hf/Qwen3.5-4B \
  --out ~/Models/runs/v3-qwen3.5-4b --system production --epochs 2
```

`train.py` sees that the base is a Qwen3.5 model and passes `--chunked-gdn --answer-logits --grad-checkpoint` to `mlx_train.py`. Add `--no-grad-checkpoint` on an idle Mac for about a fifth more speed at batch 1. Add `--engine torch` to train with PyTorch.

Every number in this section is from Qwen3.5-2B. While this was measured, another training job used the GPU and probes were limited to 8 GB, and Qwen3.5-4B's weights alone are 8.4 GB. See [What is not measured yet](#what-is-not-measured-yet).

### Why it was slow

The recurrent layer is a "gated delta net". 18 of the 24 blocks in the 2B have one, and 24 of the 32 in the 4B. mlx-lm has two ways to compute it (`mlx_lm/models/gated_delta.py`):

- A Metal kernel. It is fast, but it has no gradient, so the model class only uses it when it is not training (`use_kernel=not self.training` in `mlx_lm/models/qwen3_5.py`).
- `gated_delta_ops`, a Python loop with one step for each token. Training uses this one.

Each step of the loop makes a new copy of the layer's state. The state is 32 heads of 128 x 128 float32 numbers in the 4B, which is 2 MB for each row. All copies are kept for the backward pass. A row of 450 tokens through 24 layers holds 450 x 24 states, about 23 GB, before anything else. Gradient checkpointing keeps one layer's copies at a time, and pays for it by running the forward pass twice.

These were checked and are not the cause:

- The vision tower. mlx-lm drops `model.visual.*` when it loads the weights, and the trainable count is 32.5M of 4,206M, all LoRA.
- Attention. Only every fourth block has attention, and it is the same code mlx-lm uses for models that train fast.
- Padding. mlx-lm already sorts rows by length and pads a batch to a multiple of 32 tokens.
- Number format. The weights stay in bfloat16. Only the recurrent state is float32, in every implementation.

One smaller cost is real. With `--mask-prompt`, mlx-lm still runs the output layer on every position and masks the loss afterwards. Qwen3.5's output layer has 248,320 rows, and the answer is about 15 of the 400 tokens in a row.

### What changed

`mlx_chunked_gdn.py` computes the recurrent layer in chunks of 64 tokens. It is a port of `torch_chunk_gated_delta_rule` from transformers 5.27.1. Inside a chunk the work is a few batched matrix products, and only one state for each chunk is kept. `mlx_train.py --chunked-gdn` installs it in place of the token loop. On random inputs its output and all five gradients match the token loop to 5 decimal places. Generating text still uses mlx-lm's kernel.

`mlx_train.py --answer-logits` runs the output layer only on the answer positions. It gives the same loss as mlx-lm's default loss. The first reported loss was 0.9204 both ways at batch 4.

`torch_train.py` does the same training with PyTorch on MPS and PEFT LoRA. It loads the text-only class `Qwen3_5ForCausalLM`, so the vision tower is never loaded. Its `fuse` step adds the LoRA matrices to the base weights in float32, one tensor at a time, and saves float16 under the base model's own weight names. That folder is already in the layout the converter wants, so `restore_qwen3_5_layout` has nothing to do.

### What was measured

Qwen3.5-2B, LoRA rank 16 on all layers, batch 1, 64 rows of 322 to 352 tokens taken from real production prompts. Each line is 16 to 24 steps. The baseline was run right before and right after the others, because the shared GPU made every time vary by a factor of 2 over the hour.

| Path | Rows per second | Against the baseline | Peak memory |
| --- | --- | --- | --- |
| Baseline: mlx-lm's token loop, grad checkpoint | 0.25 and 0.28 | 1 | 5.9 GB |
| Faster MLX path, no checkpoint | 1.59 | 5.9 times | 6.8 GB |
| Faster MLX path, grad checkpoint (what `train.py` runs) | 1.32 | 4.9 times | 4.7 GB |
| `--engine torch`, no checkpoint | 1.11 | 4.1 times | 7.9 GB |

An earlier round with a less busy GPU gave 0.52 for the baseline, 2.29 for chunks alone without `--answer-logits` (4.4 times), 2.01 for PyTorch (3.9 times) and 1.92 for PyTorch with checkpointing. `--answer-logits` added 20% on top of chunks (1.70 against 1.41 rows per second, back to back).

Other things tried, all with PyTorch at batch 1 and measured back to back:

| Change | Rows per second | Effect |
| --- | --- | --- |
| All 24 blocks, rank 16 | 1.81 | |
| Last 12 blocks only (`--num-layers 12`) | 2.58 | 1.4 times faster |
| Last 6 blocks only | 3.79 | 2.1 times faster |
| Rank 4 | 2.05 | 1.13 times faster |
| float16 base weights in place of bfloat16 | 1.80 | None. MPS runs both |

Training fewer blocks is the only one that matters, and it changes what the model can learn. Don't use it without a lab score that shows the answers are as good.

Batch size did not raise the rows per second on the shared GPU: 2.17 at batch 4 against 1.92 at batch 1 for PyTorch with checkpointing, and 2.27 for the faster MLX path at batch 4. It may help more on an idle Mac.

Memory is still high for this model. Even in chunks, PyTorch kept 2.65 GB for one 352-token row of the 2B: 1.6 GB in the recurrent layers and 0.8 GB in the MLP layers. The 4B has twice the heads and more blocks, so expect about 6 GB for each row. That is why checkpointing stays on by default. In PyTorch, checkpointing cost 5% at batch 1.

Loss fell and the result converted on both paths. See the two new rows in [Proof on the toy set](#proof-on-the-toy-set): 48 of 50 with the faster MLX path and 49 of 50 with `--engine torch`, both served as Q4_K_M by `llama-server` with `--reasoning off`.

The raw numbers and the script that produced them are in `bench/fast-qwen3.5/`.

### Why the shared part of the prompt cannot be cached

The first 130 of about 400 tokens are the same in every production prompt. They are the instructions. The examples that follow differ for each request.

Caching them during training does not work with LoRA on all layers. The cached values depend on the weights that are being trained, so they are out of date after every step, and the gradient has to pass through them. If only the last blocks were trained, the output of the frozen blocks could be saved for every row, at about 2 MB a row. That needs the lab score from the previous section first.

`llama-server` does reuse the shared tokens when it answers, without any setting.

### What is not measured yet

Run these on an idle Mac:

- Any Qwen3.5-4B number for the faster paths. If the 2B ratio holds, one epoch over 7,100 production-prompt pairs drops from about 9.7 hours to about 2 hours with checkpointing, or 1.7 hours without. Expect about 11 GB at batch 1 with checkpointing and 16 to 20 GB without. Start with `--iters 40` and read `train-stats.json`.
- The toy proof on Qwen3.5-4B. Conversion of a trained 4B has never been run on either path. `torch_train.py fuse` was only run on the 2B, which has one weight file where the 4B has two.
- Batch 4 against batch 1 without the other job.
- A lab score for a model trained on the faster path against one trained on the old path. The loss is the same and the layer's output matches, so no difference is expected.

## Problems found

### New models think before they answer

Every model from 2026 has a thinking mode, and `llama-server` turns it on by default. With it on, granite-4.2-3b wrote about 1,000 hidden tokens for each request: a median of 7.2 s, and 10 of 30 requests ran into the 10 s timeout. Start the server with `--reasoning off`.

The command in the configuration guide has no such option. A model from this job that ships to users needs it in its setup steps, or needs a chat template with thinking off built in. The owner should decide which.

### LoRA diverged with mlx-lm's default scale

mlx-lm's default LoRA scale is 20. With all layers trained and a learning rate of 2e-4, the loss went from 2.7 to 8.2 in 30 steps and the model wrote strings of options. With scale 2, rank 16 and 1e-4 it went to 0.001. `train.py` uses those.

### Qwen3.5: memory, speed, and a silent conversion failure

Qwen3.5 models mix attention with a recurrent layer. mlx-lm 0.32.2 trains that layer one token at a time and keeps a large state for every token. This was measured before the fix in [Training Qwen3.5 faster](#training-qwen35-faster):

- Qwen3.5-2B with LoRA, batch 4 and production prompts took 31 GB and pushed the Mac deep into swap. Qwen3.5-4B went over 26 GB at batch 1 with short prompts.
- `--grad-checkpoint` lowered the memory to 8.4 GB for Qwen3.5-2B at batch 4. `mlx_train.py` ends a run that goes over `--memory-limit-gb`.
- It was still slow: about 5 times the cost of Qwen2.5-Coder-1.5B for the 2B, and 13 times for the 4B.

`mlx_lm fuse` saves Qwen3.5 weights in mlx-lm's own layout: other names, two axes of the conv1d weights swapped, and 1.0 added to the norm weights. llama.cpp's converter accepts that folder without a warning and writes a GGUF file whose model answers with random characters. `train.py gguf` now puts the Hugging Face layout back first (`restore_qwen3_5_layout`). After that the toy proof gave 50 of 50 in one run and 47 of 50 in another.

### Nanbeige: tokenizer files lost in fuse

`mlx_lm fuse` left out `added_tokens.json` and `tokenizer.model`, so the GGUF file listed 166,107 tokens for a model with 166,144 and `llama-server` refused to load it. `train.py gguf` now copies the tokenizer files from the base model folder over the fused ones, for every model. Pass `--base` to the `gguf` step when you run it on its own.

### mlx-lm prints no speed or memory

`python -m mlx_lm lora` prints only the loss. `mlx_train.py` does what that command does and also keeps the steps per second and peak memory that mlx-lm reports to a callback. `train.py` writes them to `train-stats.json` in the run folder.

### Untuned small models often don't answer with one line

In raw mode granite-4.2-3b gave one usable line for 15 of 30 requests, and LFM3-1.7B for 2. The rest were explanations or code fences with text around them. The cookbook examples in production mode fix most of that, and so does fine-tuning.

### A stopped collector left its server running

`kill` on an early version of `collect.py` left `llama-server` behind. It now stops the server on SIGTERM and SIGHUP as well as on Ctrl-C. `kill -9` still cannot be caught, so check with `pgrep -fl llama-server` after one.

### The converter must match the server

A fresh clone of llama.cpp was 9 days newer than Homebrew's `llama-server`. `llama.cpp/` is checked out at tag `b13368` so the converter and the server agree. Check out the matching tag again after `brew upgrade llama.cpp`.

## Recommendation

Correctness has to come from the lab, and nothing here measured it. So the first step is cheap: collect production-mode answers from the untuned Q4_K_M files on a development set and score them. That takes under a minute for each model.

Until those scores exist, this is the order to try, by what is known:

1. **Start with Qwen2.5-Coder-3B-Instruct if the owner accepts its license, and Qwen2.5-Coder-1.5B-Instruct if not.** They are the small siblings of the model to beat, tuned for code. Every pipeline step works on them without a fix. With mlx-lm's own code they trained 2.5 to 13 times faster than Qwen3.5. That gap is now about 5 times smaller. See [Training Qwen3.5 faster](#training-qwen35-faster). Untuned, both gave one usable line for all 30 requests in both modes. The 3B file is 2.10 GB and answers in 0.35 s here. The 1.5B file is about 1 GB and answers in 0.24 s.
2. **Run Qwen3.5-4B next to it as the challenger.** It is the largest and newest Apache-2.0 model that fits in 3 GB (2.74 GB), and it sits at the speed target (0.655 s here with examples, 0.19 s without). With the old training path it cost about 8 hours for 5,000 examples and 3 epochs with short prompts. The faster path should cut that to under 2 hours, which still has to be measured on the 4B. See [Training Qwen3.5 faster](#training-qwen35-faster). Qwen3.5-2B is the middle option at 1.28 GB.
3. **MiniCPM5-2B is the Apache-2.0 fallback that trains fast.** 1.56 GB, 0.25 s, no fixes needed.

The license is the main open point. Qwen2.5-Coder-3B is the only code-tuned model near 3B, and its license allows research use only. meant.sh would be giving a model made from it to users. If that is not acceptable, the choice is between Qwen2.5-Coder-1.5B (Apache-2.0, older and half the size) and the Qwen3.5 models (Apache-2.0, newer, slower to train).

Left out: Nanbeige4.3-3B (slowest answers of the group, and its repo ships custom code), granite-4.2-3b (no advantage seen), LFM3-1.7B (custom license, cannot be trained with MLX, poor at following the format untuned).

## Needed from the owner

- Whether a model under the Qwen Research License can be used as a base.
- Whether users of the trained model will be told to start `llama-server` with `--reasoning off`, if the base is a 2026 model.
- Whether the trained model should still get the cookbook examples in production. Without them answers are 3 to 4 times faster, and the training data should match whichever is chosen (`--system instructions` or `--system production`).
- A development set scored by the lab for the untuned candidates, to replace the order above with measured correctness.

## Disk

`~/Models` holds 67 GB: the baseline (9 GB), the full precision weights of seven candidates in `hf/`, the eight candidate GGUF files in `gguf-src/`, and the three toy runs in `runs/`. The benchmark run folders were deleted. The disk had 154 GB free at the end, not the 270 GB expected at the start, so check before a large run. A full fine-tune run keeps two copies of the whole model in its `adapters/` folder, so delete that after fusing. `train.py` leaves `fused/` and `model-f16.gguf` in the run folder, and both can be deleted once the quantized file exists.
