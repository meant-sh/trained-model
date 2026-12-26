#!/usr/bin/env python3
"""LoRA fine-tuning with PyTorch on the Mac's GPU (MPS), for models that mlx-lm trains slowly.

train.py runs this when it is given `--engine torch`. It has two steps:

    torch_train.py train --model BASE --data DIR --adapter-path DIR --iters N ...
    torch_train.py fuse  --model BASE --adapter-path DIR --save-path DIR

`train` reads DIR/train.jsonl in the chat format that `train.py prepare`
writes, and saves a PEFT adapter. `fuse` adds the adapter to the base weights
and writes a Hugging Face model folder that llama.cpp's converter accepts.

Why this exists: Qwen3.5 has a recurrent layer (a "gated delta net"). When it
trains, mlx-lm 0.32.2 steps through that layer one token at a time and keeps a
2 MB state for every token. transformers computes the same layer in chunks of
64 tokens, which is several times faster and needs far less memory.

What is kept the same as the mlx-lm path, so that results can be compared:

- the same tokens and the same split between prompt and answer
- only the answer counts in the loss
- LoRA on every linear layer inside the transformer blocks, with LoRA weights
  in float32 on top of the base model's own number format
- batches of rows with similar lengths, in random order
- Adam with a constant learning rate
"""

import argparse
import json
import os
import random
import shutil
import sys
import threading
import time


def read_rows(path, tokenizer, max_seq_length):
    """Turn each chat row into (tokens, answer_start).

    The tokens are the whole conversation. answer_start is the number of
    tokens before the answer, so tokens[answer_start:] is what the model has
    to learn. This is the same split that mlx-lm makes with --mask-prompt.
    """
    rows = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            messages = json.loads(line)["messages"]
            tokens = tokenizer.apply_chat_template(messages, tokenize=True, return_dict=False)
            prompt = tokenizer.apply_chat_template(
                messages[:-1], tokenize=True, add_generation_prompt=True, return_dict=False
            )
            rows.append((tokens[:max_seq_length], len(prompt)))
    return rows


def make_batches(rows, batch_size):
    """Group rows of similar length into batches and return them as lists of row numbers.

    Rows in a batch are padded to the longest one, and padding is wasted
    work, so each batch holds neighbours from the list sorted by length.
    """
    by_length = sorted(range(len(rows)), key=lambda number: len(rows[number][0]))
    return [by_length[start:start + batch_size] for start in range(0, len(by_length), batch_size)]


def padded_length(longest, pad_to):
    """Round a length up to a multiple of pad_to.

    MPS builds a new compute graph for every new tensor shape. Rounding keeps
    the number of different shapes small.
    """
    return pad_to * ((longest + pad_to - 1) // pad_to)


def batch_tensors(rows, numbers, pad_id, pad_to, device):
    """Build input ids, attention mask and the mask of answer positions for one batch."""
    import torch

    width = padded_length(max(len(rows[number][0]) for number in numbers), pad_to)
    input_ids = torch.full((len(numbers), width), pad_id, dtype=torch.long)
    attention = torch.zeros((len(numbers), width), dtype=torch.long)
    # is_target[row, position] is true where the token at position + 1 is part of the answer.
    is_target = torch.zeros((len(numbers), width), dtype=torch.bool)
    for row, number in enumerate(numbers):
        tokens, answer_start = rows[number]
        input_ids[row, :len(tokens)] = torch.tensor(tokens)
        attention[row, :len(tokens)] = 1
        is_target[row, answer_start - 1:len(tokens) - 1] = True
    return input_ids.to(device), attention.to(device), is_target.to(device)


def answer_loss(network, input_ids, attention, is_target):
    """Cross entropy over the answer tokens only. Returns (loss, number of answer tokens).

    The output layer has one row for each of the 248,320 tokens, and the
    answer is about 15 of the 400 tokens in a row. So the hidden states are
    picked at the answer positions first, and only those go through the output
    layer. The loss is the same as computing every position and masking, with
    about a sixth less work and much less memory.
    """
    import torch

    hidden = network.model(input_ids=input_ids, attention_mask=attention).last_hidden_state
    picked = hidden[is_target]
    targets = input_ids[:, 1:][is_target[:, :-1]]
    logits = network.lm_head(picked).float()
    return torch.nn.functional.cross_entropy(logits, targets), targets.numel()


def load_text_model(model_dir, dtype, device):
    """Load only the language part of the model.

    Qwen3.5 checkpoints also hold a vision tower. AutoModelForCausalLM picks
    the text-only class, which skips those weights, so they use no memory and
    cannot be trained by mistake.
    """
    import torch
    from transformers import AutoModelForCausalLM

    network = AutoModelForCausalLM.from_pretrained(model_dir, dtype=getattr(torch, dtype))
    names = [name for name, _ in network.named_parameters()]
    if any("visual" in name or "vision" in name for name in names):
        raise SystemExit("the loaded model still has vision weights")
    return network.to(device)


def lora_targets(network, num_layers):
    """Return the names of the linear layers that get LoRA matrices.

    These are all linear layers inside the transformer blocks, which is what
    mlx-lm picks. With num_layers > 0 only the last num_layers blocks count.
    """
    import torch

    blocks = len(network.model.layers)
    first = 0 if num_layers <= 0 else max(0, blocks - num_layers)
    wanted = []
    for name, module in network.named_modules():
        if not isinstance(module, torch.nn.Linear) or not name.startswith("model.layers."):
            continue
        if int(name.split(".")[2]) >= first:
            wanted.append(name)
    return wanted


def stop_when_memory_is_over(limit_gb, peak):
    """Check the GPU memory once a second, remember the peak, and end the process over the limit.

    Too much memory shows up on a Mac as minutes of swapping, not as an
    error, so this ends the run early with exit status 3.
    """
    import torch

    def watch():
        while True:
            used_gb = torch.mps.driver_allocated_memory() / 1e9
            peak[0] = max(peak[0], used_gb)
            if used_gb > limit_gb:
                print(f"\nstopped: PyTorch holds {used_gb:.1f} GB, over the limit of {limit_gb:g} GB", flush=True)
                os._exit(3)
            time.sleep(1)

    threading.Thread(target=watch, daemon=True).start()


def trim_gpu_cache(limit_gb):
    """Give back GPU memory that PyTorch keeps for reuse, once it is more than limit_gb.

    PyTorch keeps freed GPU blocks in a pool. Batches differ in length, so
    old blocks often do not fit the next batch and the pool grows by several
    GB. Emptying it costs a little time, so it is only done over the limit.
    """
    import torch

    unused = torch.mps.driver_allocated_memory() - torch.mps.current_allocated_memory()
    if unused > limit_gb * 1e9:
        torch.mps.empty_cache()


def train(options):
    """Train a LoRA adapter and write it to --adapter-path, with the numbers in --stats-file."""
    import torch
    from peft import LoraConfig, get_peft_model
    from transformers import AutoTokenizer

    random.seed(options.seed)
    torch.manual_seed(options.seed)
    device = "mps"
    peak = [0.0]
    stop_when_memory_is_over(options.memory_limit_gb, peak)

    tokenizer = AutoTokenizer.from_pretrained(options.model)
    rows = read_rows(os.path.join(options.data, "train.jsonl"), tokenizer, options.max_seq_length)
    valid_path = os.path.join(options.data, "valid.jsonl")
    valid_rows = read_rows(valid_path, tokenizer, options.max_seq_length) if os.path.exists(valid_path) else []
    pad_id = tokenizer.pad_token_id if tokenizer.pad_token_id is not None else 0

    network = load_text_model(options.model, options.dtype, device)
    targets = lora_targets(network, options.num_layers)
    config = LoraConfig(
        r=options.lora_rank,
        # PEFT multiplies the LoRA output by lora_alpha / r. mlx-lm calls that factor "scale".
        lora_alpha=options.lora_scale * options.lora_rank,
        lora_dropout=0.0,
        target_modules=targets,
        bias="none",
    )
    # PEFT changes `network` in place and keeps the LoRA weights in float32.
    wrapped = get_peft_model(network, config)
    if options.grad_checkpoint:
        network.gradient_checkpointing_enable()
    trainable = [parameter for parameter in wrapped.parameters() if parameter.requires_grad]
    print(f"LoRA on {len(targets)} linear layers, {sum(p.numel() for p in trainable) / 1e6:.1f}M trainable weights", flush=True)
    optimizer = torch.optim.Adam(trainable, lr=options.learning_rate)
    wrapped.train()

    batches = make_batches(rows, options.batch_size)
    order = []
    reports = []
    window_loss, window_steps, window_tokens = 0.0, 0, 0
    window_started = time.monotonic()
    for step in range(1, options.iters + 1):
        if not order:
            order = list(range(len(batches)))
            random.shuffle(order)
        input_ids, attention, is_target = batch_tensors(rows, batches[order.pop()], pad_id, options.pad_to, device)
        loss, _ = answer_loss(network, input_ids, attention, is_target)
        (loss / options.grad_accumulation).backward()
        if step % options.grad_accumulation == 0 or step == options.iters:
            optimizer.step()
            optimizer.zero_grad(set_to_none=True)
        # .item() waits for the GPU, so the times below are real.
        window_loss += loss.item()
        window_steps += 1
        window_tokens += int(attention.sum())
        del input_ids, attention, is_target, loss
        trim_gpu_cache(options.cache_limit_gb)
        if step % options.steps_per_report == 0 or step == options.iters:
            seconds = time.monotonic() - window_started
            report = {
                "iteration": step,
                "train_loss": window_loss / window_steps,
                "iterations_per_second": window_steps / seconds,
                "tokens_per_second": window_tokens / seconds,
                "peak_memory": peak[0],
            }
            reports.append(report)
            print(
                f"Iter {step}: train loss {report['train_loss']:.3f}, it/sec {report['iterations_per_second']:.3f}, "
                f"tokens/sec {report['tokens_per_second']:.0f}, peak mem {peak[0]:.2f} GB",
                flush=True,
            )
            window_loss, window_steps, window_tokens = 0.0, 0, 0
            window_started = time.monotonic()

    validation = []
    if valid_rows and options.val_batches:
        wrapped.eval()
        total, count = 0.0, 0
        with torch.no_grad():
            for numbers in make_batches(valid_rows, options.batch_size)[:options.val_batches]:
                loss, tokens = answer_loss(network, *batch_tensors(valid_rows, numbers, pad_id, options.pad_to, device))
                total += loss.item() * tokens
                count += tokens
        validation.append(total / count)
        print(f"Iter {options.iters}: val loss {validation[-1]:.3f}", flush=True)

    wrapped.save_pretrained(options.adapter_path)
    # The first report includes loading the GPU code, so leave it out when there are more.
    steady = reports[1:] or reports
    stats = {
        "iterations_per_second": sum(r["iterations_per_second"] for r in steady) / len(steady),
        "peak_memory_gb": peak[0],
        "train_losses": [round(r["train_loss"], 4) for r in reports],
        "validation_losses": [round(v, 4) for v in validation],
    }
    with open(options.stats_file, "w", encoding="utf-8") as handle:
        json.dump(stats, handle)


COPIED_FILES = (
    "config.json",
    "generation_config.json",
    "chat_template.jinja",
    "tokenizer.json",
    "tokenizer_config.json",
    "special_tokens_map.json",
    "added_tokens.json",
    "tokenizer.model",
    "vocab.json",
    "merges.txt",
)
"""Files copied unchanged from the base model folder to the fused one."""

SKIPPED_PREFIXES = ("model.visual.", "mtp.")
"""Weights left out of the fused folder: the vision tower and the extra
prediction head. llama.cpp's converter does not put them in a text model, and
`mlx_lm fuse` leaves them out too."""


def fuse(options):
    """Add the LoRA matrices to the base weights and write a Hugging Face model folder.

    It goes through the base model's weight files one tensor at a time, so it
    needs little memory. A weight W with LoRA matrices A and B becomes
    W + (alpha / r) * B @ A, computed in float32 and saved as float16.
    float16 is what the converter writes anyway (--outtype f16), and it keeps
    small changes that would be rounded away if they were added in bfloat16.
    Names stay exactly as in the base model, which is what the converter wants.
    """
    import torch
    from safetensors import safe_open
    from safetensors.torch import load_file, save_file

    with open(os.path.join(options.adapter_path, "adapter_config.json"), encoding="utf-8") as handle:
        adapter_config = json.load(handle)
    scaling = adapter_config["lora_alpha"] / adapter_config["r"]
    adapter = load_file(os.path.join(options.adapter_path, "adapter_model.safetensors"))
    # Adapter names look like "base_model.model.model.layers.0.mlp.up_proj.lora_A.weight".
    # The part between "base_model.model." and ".lora_A" is the layer's name in the text-only model.
    lora_a, lora_b = {}, {}
    for name, tensor in adapter.items():
        layer = name[len("base_model.model."):]
        if ".lora_A." in layer:
            lora_a[layer.split(".lora_A.")[0]] = tensor.float()
        elif ".lora_B." in layer:
            lora_b[layer.split(".lora_B.")[0]] = tensor.float()
    if not lora_a or lora_a.keys() != lora_b.keys():
        raise SystemExit("the adapter file does not hold matching LoRA A and B matrices")

    os.makedirs(options.save_path, exist_ok=True)
    for name in COPIED_FILES:
        source = os.path.join(options.model, name)
        if os.path.exists(source):
            shutil.copyfile(source, os.path.join(options.save_path, name))

    used = set()
    for file_name in sorted(os.listdir(options.model)):
        if not file_name.endswith(".safetensors"):
            continue
        fused = {}
        with safe_open(os.path.join(options.model, file_name), framework="pt") as source:
            for key in source.keys():
                if key.startswith(SKIPPED_PREFIXES):
                    continue
                tensor = source.get_tensor(key)
                # The full checkpoint says "model.language_model.layers...", the
                # text-only model that was trained says "model.layers...".
                layer = key.replace("model.language_model.", "model.", 1).removesuffix(".weight")
                if key.endswith(".weight") and layer in lora_a:
                    merged = tensor.float() + scaling * (lora_b[layer] @ lora_a[layer])
                    tensor = merged.to(torch.float16)
                    if not torch.isfinite(tensor).all():
                        raise SystemExit(f"{key} does not fit in float16 after merging")
                    used.add(layer)
                fused[key] = tensor
        save_file(fused, os.path.join(options.save_path, file_name), metadata={"format": "pt"})
        print(f"wrote {file_name} with {len(fused)} tensors", flush=True)
    if used != set(lora_a):
        missing = sorted(set(lora_a) - used)
        raise SystemExit(f"{len(missing)} LoRA layers matched no base weight, such as {missing[0]}")
    print(f"merged {len(used)} LoRA layers into {options.save_path}")


def read_options():
    """Read the command line."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    steps = parser.add_subparsers(dest="step", required=True)

    training = steps.add_parser("train")
    training.add_argument("--model", required=True, help="Hugging Face model folder")
    training.add_argument("--data", required=True, help="folder with train.jsonl and valid.jsonl")
    training.add_argument("--adapter-path", required=True)
    training.add_argument("--stats-file", required=True)
    training.add_argument("--iters", type=int, required=True)
    training.add_argument("--batch-size", type=int, default=4)
    training.add_argument("--grad-accumulation", type=int, default=1, help="batches to add up before each update")
    training.add_argument("--learning-rate", type=float, default=1e-4)
    training.add_argument("--num-layers", type=int, default=-1, help="blocks to train, counted from the end. -1 for all")
    training.add_argument("--lora-rank", type=int, default=16)
    training.add_argument("--lora-scale", type=float, default=2.0)
    training.add_argument("--max-seq-length", type=int, default=2048)
    training.add_argument("--pad-to", type=int, default=32, help="pad batches to a multiple of this many tokens")
    training.add_argument("--dtype", default="bfloat16", choices=["bfloat16", "float16", "float32"],
                          help="number format of the frozen base weights")
    training.add_argument("--grad-checkpoint", action="store_true", help="use less memory, train slower")
    training.add_argument("--steps-per-report", type=int, default=10)
    training.add_argument("--val-batches", type=int, default=1)
    training.add_argument("--memory-limit-gb", type=float, default=24.0)
    training.add_argument("--cache-limit-gb", type=float, default=1.0,
                          help="free PyTorch's pool of unused GPU memory when it is larger than this")
    training.add_argument("--seed", type=int, default=0)

    fusing = steps.add_parser("fuse")
    fusing.add_argument("--model", required=True, help="the base model folder that was trained")
    fusing.add_argument("--adapter-path", required=True)
    fusing.add_argument("--save-path", required=True)
    return parser.parse_args()


def main():
    """Entry point."""
    options = read_options()
    if options.step == "train":
        train(options)
    else:
        fuse(options)


if __name__ == "__main__":
    sys.exit(main())
