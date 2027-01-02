#!/usr/bin/env python3
"""Fine-tune a small model on request -> command pairs and turn it into a GGUF file.

Run it with the virtual environment's Python:

    .venv/bin/python train.py all --pairs toy/pairs.jsonl --base ~/Models/hf/NAME --out runs/NAME

The steps, each also a subcommand of its own:

    prepare   pairs jsonl (id, request, command) -> chat jsonl for mlx-lm
              (system = production instructions, user = request, assistant = command)
    train     LoRA (default) or full fine-tune with mlx-lm, or LoRA with
              PyTorch when --engine torch is given (faster for Qwen3.5)
    fuse      put the trained weights into a plain Hugging Face model folder
    gguf      convert that folder with llama.cpp's convert_hf_to_gguf.py
              (pass --base here too, so the base model's tokenizer files are used)
    quantize  make the small file with llama-quantize (default Q4_K_M)

After that, serve the file with llama-server and collect answers with
collect.py. This script never runs a command that a model wrote.

It only starts other tools and reads their output, so every step can also be
run by hand. The exact command of each step is printed before it runs.
"""

import argparse
import json
import os
import random
import resource
import shutil
import subprocess
import sys
import time

import collect

MODELS_DIR = os.path.dirname(os.path.abspath(__file__))
"""The folder that holds this script and, by default, the virtual environment and llama.cpp."""

LLAMA_CPP_DIR = os.path.abspath(os.path.expanduser(
    os.environ.get("LLAMA_CPP_DIR") or os.path.join(MODELS_DIR, "llama.cpp")))
"""A llama.cpp source checkout. Set LLAMA_CPP_DIR, or clone it into this folder."""

CONVERTER = os.path.join(LLAMA_CPP_DIR, "convert_hf_to_gguf.py")
"""llama.cpp's converter, checked out at the same build as Homebrew's llama-server."""


def run(command):
    """Print a command, run it, and stop if it fails. Returns (seconds, peak child memory in GB)."""
    print("+ " + " ".join(command), flush=True)
    started = time.monotonic()
    status = subprocess.run(command).returncode
    if status != 0:
        raise SystemExit(f"step failed with exit status {status}")
    # On macOS ru_maxrss is in bytes. It is the largest of all finished children.
    peak_gb = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1e9
    return time.monotonic() - started, peak_gb


def read_pairs(path):
    """Read the pairs file: one JSON object per line with "request" and "command", and "manual" if it has one."""
    with open(path, encoding="utf-8") as handle:
        return [json.loads(row) for row in handle if row.strip()]


def prepare(arguments):
    """Write train.jsonl and valid.jsonl in mlx-lm's chat format under OUT/data.

    --system instructions  the production instructions alone (default)
    --system production    the full production system message, with the
                           cookbook examples that lib/suggest.pl picks for
                           each request. This is what the model sees when it
                           is used through meant.sh.
    """
    pairs = read_pairs(arguments.pairs)
    if arguments.system == "production":
        prompts = collect.record_prompts([pair["request"] for pair in pairs])
        systems = [prompt["system"] for prompt in prompts]
    else:
        systems = [collect.production_instructions()] * len(pairs)

    if any(pair.get("manual") for pair in pairs):
        # A pair can carry an excerpt of a tool's manual page, picked by
        # tools/manual_excerpt.py. It goes after the examples and before the
        # folder context, which is where the second question of a test run puts it.
        sys.path.insert(0, os.path.join(os.path.dirname(MODELS_DIR), "tools"))
        from manual_excerpt import add_to_system
        systems = [add_to_system(system, pair.get("manual", "")) for pair, system in zip(pairs, systems)]

    if arguments.context:
        # Add what the model would be told about the current folder: file
        # names, git branches, and the first line of files the request names.
        # The text is built by the same function the context collector uses.
        sys.path.insert(0, os.path.join(os.path.dirname(MODELS_DIR), "context"))
        from collect_context import context_block
        with open(arguments.context, encoding="utf-8") as handle:
            snapshots = {row["id"]: row for row in map(json.loads, handle)}
        # With a share below 1, only that share of rows gets the context, so
        # one model learns to answer both with it and without it.
        chooser = random.Random(arguments.seed + 1)
        systems = [
            system + (context_block(snapshots[pair["id"]], "full") if chooser.random() < arguments.context_share else "")
            for pair, system in zip(pairs, systems)
        ]

    rows = [
        {"messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": pair["request"]},
            {"role": "assistant", "content": pair["command"]},
        ]}
        for pair, system in zip(pairs, systems)
    ]
    random.Random(arguments.seed).shuffle(rows)
    held_out = int(len(rows) * arguments.valid_share)
    data_dir = os.path.join(arguments.out, "data")
    os.makedirs(data_dir, exist_ok=True)
    # mlx-lm wants a valid.jsonl. With no held out share it gets a copy of a
    # few training rows, which only keeps the tool happy and measures nothing.
    splits = {"train": rows[held_out:], "valid": rows[:held_out] or rows[:4]}
    for name, split in splits.items():
        with open(os.path.join(data_dir, f"{name}.jsonl"), "w", encoding="utf-8") as handle:
            for row in split:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"wrote {len(splits['train'])} training and {len(splits['valid'])} validation rows to {data_dir}")
    return len(splits["train"])


def model_type_of(model_dir):
    """Return model_type from a model folder's config.json, or None if there is no such file."""
    try:
        with open(os.path.join(model_dir, "config.json"), encoding="utf-8") as handle:
            return json.load(handle).get("model_type")
    except OSError:
        return None


def train_with_torch(arguments, data_dir, iters, learning_rate, stats_path):
    """Run torch_train.py, the PyTorch LoRA trainer. Returns (seconds, peak child memory in GB)."""
    if arguments.method != "lora":
        raise SystemExit("--engine torch only does LoRA")
    command = [
        sys.executable, os.path.join(MODELS_DIR, "torch_train.py"), "train",
        "--model", arguments.base,
        "--data", data_dir,
        "--adapter-path", os.path.join(arguments.out, "adapters"),
        "--stats-file", stats_path,
        "--iters", str(iters),
        "--batch-size", str(arguments.batch_size),
        "--grad-accumulation", str(arguments.grad_accumulation),
        "--learning-rate", str(learning_rate),
        "--num-layers", str(arguments.num_layers),
        "--lora-rank", str(arguments.lora_rank),
        "--lora-scale", str(arguments.lora_scale),
        "--max-seq-length", str(arguments.max_seq_length),
        "--seed", str(arguments.seed),
        "--memory-limit-gb", str(arguments.memory_limit_gb),
    ]
    if arguments.grad_checkpoint:
        command.append("--grad-checkpoint")
    return run(command)


def train(arguments, train_rows=None):
    """Fine-tune with mlx-lm (through mlx_train.py) or PyTorch (torch_train.py) and write OUT/train-stats.json."""
    data_dir = os.path.join(arguments.out, "data")
    if train_rows is None:
        with open(os.path.join(data_dir, "train.jsonl"), encoding="utf-8") as handle:
            train_rows = sum(1 for _ in handle)
    steps_per_epoch = max(1, train_rows // arguments.batch_size)
    iters = arguments.iters or int(steps_per_epoch * arguments.epochs)
    # A full fine-tune moves every weight, so it needs a much smaller step.
    learning_rate = arguments.learning_rate or (1e-5 if arguments.method == "full" else 1e-4)
    mlx_stats_path = os.path.join(arguments.out, "mlx-stats.json")
    if arguments.engine == "torch":
        seconds, peak_process_gb = train_with_torch(arguments, data_dir, iters, learning_rate, mlx_stats_path)
        write_train_stats(arguments, train_rows, iters, learning_rate, seconds, peak_process_gb, mlx_stats_path)
        return
    command = [
        sys.executable, os.path.join(MODELS_DIR, "mlx_train.py"),
        "--model", arguments.base,
        "--train",
        "--data", data_dir,
        "--fine-tune-type", arguments.method,
        # -1 trains every layer. mlx-lm's default is only the last 16.
        "--num-layers", str(arguments.num_layers),
        "--batch-size", str(arguments.batch_size),
        "--iters", str(iters),
        "--learning-rate", str(learning_rate),
        "--lora-rank", str(arguments.lora_rank),
        "--lora-scale", str(arguments.lora_scale),
        # Only the command counts in the loss, not the instructions and request.
        "--mask-prompt",
        "--max-seq-length", str(arguments.max_seq_length),
        "--steps-per-report", "10",
        "--steps-per-eval", str(iters),
        "--val-batches", "1",
        "--save-every", str(arguments.save_every or iters),
        "--adapter-path", os.path.join(arguments.out, "adapters"),
        "--seed", str(arguments.seed),
        "--stats-file", mlx_stats_path,
        "--memory-limit-gb", str(arguments.memory_limit_gb),
    ]
    if arguments.resume_adapter:
        # Starts from an earlier round's adapter instead of from the base model alone.
        command += ["--resume-adapter-file", arguments.resume_adapter]
    if model_type_of(arguments.base) == "qwen3_5":
        # Computes Qwen3.5's recurrent layer in chunks of 64 tokens. mlx-lm's
        # own training code steps through it one token at a time, which was
        # about 4 times slower. See mlx_chunked_gdn.py.
        command.append("--chunked-gdn")
        # Runs the output layer only on the answer. The loss is the same.
        command.append("--answer-logits")
    if arguments.grad_checkpoint or (model_type_of(arguments.base) == "qwen3_5" and not arguments.no_grad_checkpoint):
        # Trades speed for memory by recomputing parts of the forward pass.
        # Qwen3.5 models get it unless --no-grad-checkpoint is given. Even in
        # chunks the recurrent layer keeps about 2 GB (2B) or 6 GB (4B) for
        # every row of 350 tokens, and checkpointing costs about a fifth in speed.
        command.append("--grad-checkpoint")
    seconds, peak_process_gb = run(command)
    write_train_stats(arguments, train_rows, iters, learning_rate, seconds, peak_process_gb, mlx_stats_path)


def write_train_stats(arguments, train_rows, iters, learning_rate, seconds, peak_process_gb, engine_stats_path):
    """Combine the trainer's own numbers with the run's settings in OUT/train-stats.json."""
    with open(engine_stats_path, encoding="utf-8") as handle:
        mlx_stats = json.load(handle)
    its_per_second = mlx_stats["iterations_per_second"]
    stats = {
        "base": arguments.base,
        "engine": arguments.engine,
        "method": arguments.method,
        "train_rows": train_rows,
        "batch_size": arguments.batch_size,
        "iters": iters,
        "learning_rate": learning_rate,
        "wall_seconds": round(seconds, 1),
        "iterations_per_second": round(its_per_second, 3),
        "seconds_per_1000_examples_per_epoch": round(1000 / (its_per_second * arguments.batch_size), 1),
        # The torch trainer reports the GPU memory PyTorch holds under "peak_memory_gb".
        "mlx_peak_memory_gb": round(mlx_stats.get("mlx_peak_memory_gb", mlx_stats.get("peak_memory_gb", 0.0)), 2),
        "process_peak_memory_gb": round(peak_process_gb, 2),
        "train_losses": mlx_stats["train_losses"],
        "validation_losses": mlx_stats["validation_losses"],
    }
    with open(os.path.join(arguments.out, "train-stats.json"), "w", encoding="utf-8") as handle:
        json.dump(stats, handle, indent=2)
    print(json.dumps(stats))


def trained_with_torch(arguments):
    """True when OUT/adapters holds a PEFT adapter, which is what torch_train.py saves."""
    return os.path.exists(os.path.join(arguments.out, "adapters", "adapter_model.safetensors"))


def fuse(arguments):
    """Merge the trained weights into the base model and save a Hugging Face folder at OUT/fused."""
    if arguments.engine == "torch" or trained_with_torch(arguments):
        run([
            sys.executable, os.path.join(MODELS_DIR, "torch_train.py"), "fuse",
            "--model", arguments.base,
            "--adapter-path", os.path.join(arguments.out, "adapters"),
            "--save-path", os.path.join(arguments.out, "fused"),
        ])
        return
    run([
        sys.executable, "-m", "mlx_lm", "fuse",
        "--model", arguments.base,
        "--adapter-path", os.path.join(arguments.out, "adapters"),
        "--save-path", os.path.join(arguments.out, "fused"),
    ])


QWEN3_5_NORM_ENDINGS = (
    ".input_layernorm.weight",
    ".post_attention_layernorm.weight",
    "model.norm.weight",
    ".q_norm.weight",
    ".k_norm.weight",
)
"""Weights that mlx-lm stores one higher than Hugging Face does for Qwen3.5 models."""


def restore_qwen3_5_layout(fused_dir):
    """Rewrite a fused Qwen3.5 model from mlx-lm's weight layout to Hugging Face's.

    mlx-lm changes three things when it loads a Qwen3.5 model (see sanitize()
    in mlx_lm/models/qwen3_5.py), and `mlx_lm fuse` saves them that way:

    - names start with "language_model.model." where Hugging Face has "model.language_model."
    - the conv1d weights have their last two axes swapped
    - 1.0 is added to the norm weights listed above

    It also deletes model.safetensors.index.json, which lists the old names.

    llama.cpp's converter expects the Hugging Face layout. Given the mlx-lm
    layout it still writes a GGUF file, without any warning, and the model in
    it answers with random characters. This function undoes the three changes.
    """
    import mlx.core as mx  # only this step needs it

    for name in sorted(os.listdir(fused_dir)):
        if not name.endswith(".safetensors"):
            continue
        path = os.path.join(fused_dir, name)
        weights, metadata = mx.load(path, return_metadata=True)
        if metadata.get("format") != "mlx":
            continue  # already restored
        restored = {}
        for key, value in weights.items():
            if "conv1d.weight" in key and value.ndim == 3:
                value = value.moveaxis(1, 2)
            elif value.ndim == 1 and key.endswith(QWEN3_5_NORM_ENDINGS):
                value = value - 1.0
            if key.startswith("language_model.model."):
                key = "model.language_model." + key[len("language_model.model."):]
            elif key.startswith("language_model."):
                key = key[len("language_model."):]
            restored[key] = value
        mx.save_safetensors(path, restored, metadata={"format": "pt"})
        print(f"restored the Hugging Face layout of {path}")
    # The index lists the old names, and the converter stops if they differ.
    # Without the index it reads the names from the weight files.
    index = os.path.join(fused_dir, "model.safetensors.index.json")
    if os.path.exists(index):
        os.remove(index)


TOKENIZER_FILES = (
    "tokenizer.json",
    "tokenizer_config.json",
    "special_tokens_map.json",
    "added_tokens.json",
    "tokenizer.model",
    "vocab.json",
    "merges.txt",
)
"""Files that describe the tokenizer in a Hugging Face model folder."""


def copy_base_tokenizer(base_dir, fused_dir):
    """Copy the base model's tokenizer files over the ones `mlx_lm fuse` wrote.

    mlx_lm fuse saves the tokenizer again and can leave files out. For
    Nanbeige4.3-3B it dropped added_tokens.json and tokenizer.model, so the
    GGUF file listed fewer tokens than the model has and llama-server refused
    to load it. Training never changes the tokenizer, so the base model's
    files are always the right ones.
    """
    for name in TOKENIZER_FILES:
        source = os.path.join(base_dir, name)
        if os.path.exists(source):
            shutil.copyfile(source, os.path.join(fused_dir, name))


def gguf(arguments):
    """Convert OUT/fused to OUT/model-f16.gguf with llama.cpp's own converter.

    mlx-lm has an --export-gguf option, but it only knows a few old
    architectures. llama.cpp's converter is the one that matches llama-server.
    """
    fused_dir = os.path.join(arguments.out, "fused")
    if not os.path.exists(CONVERTER):
        raise SystemExit(f"cannot find {CONVERTER}. Clone llama.cpp there or set LLAMA_CPP_DIR")
    if arguments.base and os.path.isdir(arguments.base):
        copy_base_tokenizer(arguments.base, fused_dir)
    else:
        print("no local --base folder given, so the tokenizer files from mlx_lm fuse are used as they are")
    if model_type_of(fused_dir) == "qwen3_5":
        restore_qwen3_5_layout(fused_dir)
    run([
        sys.executable, CONVERTER,
        fused_dir,
        "--outfile", os.path.join(arguments.out, "model-f16.gguf"),
        "--outtype", "f16",
    ])


def quantize(arguments):
    """Quantize OUT/model-f16.gguf to OUT/model-<type>.gguf, such as model-q4_k_m.gguf."""
    target = os.path.join(arguments.out, f"model-{arguments.quant.lower()}.gguf")
    run(["llama-quantize", os.path.join(arguments.out, "model-f16.gguf"), target, arguments.quant])
    print(f"wrote {target} ({os.path.getsize(target) / 1e9:.2f} GB)")


def parse_arguments():
    """Read the command line."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("step", choices=["prepare", "train", "fuse", "gguf", "quantize", "all"])
    parser.add_argument("--out", required=True, help="folder for this run: data, adapters, fused model and gguf files")
    parser.add_argument("--base", help="Hugging Face model folder or repo name with full precision weights")
    parser.add_argument("--pairs", help="jsonl with request and command on each line (for prepare)")
    parser.add_argument("--system", choices=["instructions", "production"], default="instructions",
                        help="system message for training rows (see prepare)")
    parser.add_argument("--context", help="snapshot jsonl from context/snapshot.py: adds the folder context of each pair to its system message")
    parser.add_argument("--context-share", type=float, default=1.0, help="share of rows that get the folder context (default all)")
    parser.add_argument("--valid-share", type=float, default=0.0, help="share of pairs held out for validation")
    parser.add_argument("--method", choices=["lora", "dora", "full"], default="lora", help="fine-tune type")
    parser.add_argument("--engine", choices=["mlx", "torch"], default="mlx",
                        help="what trains and fuses: mlx-lm, or PyTorch on the Mac's GPU (LoRA only)")
    parser.add_argument("--grad-accumulation", type=int, default=1,
                        help="batches to add up before each update (--engine torch only)")
    parser.add_argument("--epochs", type=float, default=3.0, help="passes over the training rows")
    parser.add_argument("--iters", type=int, default=0, help="training steps. Overrides --epochs")
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--learning-rate", type=float, default=0.0, help="default 1e-4 for lora, 1e-5 for full")
    parser.add_argument("--num-layers", type=int, default=-1, help="layers to train, -1 for all")
    parser.add_argument("--lora-rank", type=int, default=16, help="size of the LoRA matrices")
    parser.add_argument("--lora-scale", type=float, default=2.0,
                        help="how strongly the LoRA matrices act. mlx-lm's default of 20 made training diverge")
    parser.add_argument("--max-seq-length", type=int, default=2048)
    parser.add_argument("--grad-checkpoint", action="store_true", help="use less memory, train slower")
    parser.add_argument("--no-grad-checkpoint", action="store_true",
                        help="for Qwen3.5 with --engine mlx: leave checkpointing off. Faster, needs much more memory")
    parser.add_argument("--memory-limit-gb", type=float, default=24.0,
                        help="stop training when MLX holds more than this, before the Mac starts to swap")
    parser.add_argument("--quant", default="Q4_K_M", help="llama-quantize type (default Q4_K_M)")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--resume-adapter", help="adapters.safetensors of an earlier round to continue training from. "
                        "The rank, scale and layers must match that round's.")
    parser.add_argument("--save-every", type=int, default=0, help="also keep the adapter every this many steps (default: only the last)")
    arguments = parser.parse_args()
    arguments.out = os.path.abspath(os.path.expanduser(arguments.out))
    if arguments.base:
        expanded = os.path.expanduser(arguments.base)
        arguments.base = os.path.abspath(expanded) if os.path.isdir(expanded) else arguments.base
    if arguments.step in ("prepare", "all") and not arguments.pairs:
        parser.error("--pairs is needed for prepare")
    if arguments.step in ("train", "fuse", "all") and not arguments.base:
        parser.error("--base is needed for train and fuse")
    return arguments


def main():
    """Entry point."""
    arguments = parse_arguments()
    os.makedirs(arguments.out, exist_ok=True)
    train_rows = None
    if arguments.step in ("prepare", "all"):
        train_rows = prepare(arguments)
    if arguments.step in ("train", "all"):
        train(arguments, train_rows)
    if arguments.step in ("fuse", "all"):
        fuse(arguments)
    if arguments.step in ("gguf", "all"):
        gguf(arguments)
    if arguments.step in ("quantize", "all"):
        quantize(arguments)


if __name__ == "__main__":
    sys.exit(main())
