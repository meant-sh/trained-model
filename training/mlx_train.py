#!/usr/bin/env python3
"""Run mlx-lm's fine-tuning with one addition: save speed and memory numbers.

`python -m mlx_lm lora` prints the loss but not the steps per second or the
peak memory. mlx-lm hands both to a callback, so this script does what
mlx_lm.lora.main() does and passes a callback that keeps them. train.py runs
it. It takes every option of `mlx_lm lora`, plus:

    --stats-file FILE   where to write the numbers as JSON
    --lora-rank N       size of the LoRA matrices (mlx-lm default 8)
    --lora-scale X      how strongly the LoRA matrices act (mlx-lm default 20)
    --memory-limit-gb N stop when MLX holds more than N GB (default 24), so
                        a run that is too big ends instead of filling swap
    --chunked-gdn       train Qwen3.5's recurrent layer in chunks of 64 tokens,
                        which is several times faster and needs no
                        --grad-checkpoint. See mlx_chunked_gdn.py
    --answer-logits     run the output layer only where the answer is. Same
                        loss, less work. Needs --mask-prompt and a Qwen3.5 model
"""

import functools
import json
import os
import sys
import threading
import time
import types

import mlx.core as mx
import numpy
import mlx.nn as nn
from mlx_lm import lora
from mlx_lm.tuner import trainer
from mlx_lm.tuner.callbacks import TrainingCallback
from mlx_lm.utils import load


class KeepNumbers(TrainingCallback):
    """Remembers what mlx-lm reports every --steps-per-report steps."""

    def __init__(self):
        self.reports = []
        self.validation = []

    def on_train_loss_report(self, train_info):
        """Keep one training report: loss, steps per second, peak memory in GB."""
        self.reports.append(train_info)

    def on_val_loss_report(self, val_info):
        """Keep one validation report."""
        self.validation.append(val_info)


def read_options():
    """Read the command line the way mlx_lm.lora.main() does, plus the extra options."""
    parser = lora.build_parser()
    parser.add_argument("--stats-file", required=True)
    parser.add_argument("--lora-rank", type=int, default=8)
    parser.add_argument("--lora-scale", type=float, default=20.0)
    parser.add_argument("--memory-limit-gb", type=float, default=24.0)
    parser.add_argument("--chunked-gdn", action="store_true")
    parser.add_argument("--answer-logits", action="store_true")
    options = vars(parser.parse_args())
    for key, value in lora.CONFIG_DEFAULTS.items():
        if options.get(key) is None:
            options[key] = value
    options["lora_parameters"] = {
        "rank": options.pop("lora_rank"),
        "dropout": 0.0,
        "scale": options.pop("lora_scale"),
    }
    return types.SimpleNamespace(**options)


def stop_when_memory_is_over(limit_gb):
    """Check MLX's memory once a second and end the process when it passes the limit.

    Some models need far more memory to train than their size suggests. On a
    Mac that shows up as minutes of swapping, not as an error, so this ends
    the run early with exit status 3.
    """
    def watch():
        while True:
            used_gb = mx.get_active_memory() / 1e9
            if used_gb > limit_gb:
                print(f"\nstopped: MLX holds {used_gb:.1f} GB, over the limit of {limit_gb:g} GB", flush=True)
                os._exit(3)
            time.sleep(1)

    threading.Thread(target=watch, daemon=True).start()


def longest_answer(dataset, tokenizer):
    """Return the largest number of answer tokens in any row, rounded up to a multiple of 16.

    Rounding keeps the number of different tensor shapes small, and leaves
    room for the one padding token that mlx-lm counts after each answer.
    """
    longest = 0
    for number in range(len(dataset)):
        tokens, answer_start = dataset.process(dataset[number])
        longest = max(longest, len(tokens) - answer_start + 1)
    return 16 * ((longest + 15) // 16)


def make_answer_loss(window):
    """Build a loss that gives the same number as mlx-lm's default_loss with --mask-prompt, with less work.

    default_loss runs the output layer on every position and then masks the
    prompt. The output layer has a row for each of Qwen3.5's 248,320 tokens,
    and the answer is about 15 of the 400 tokens in a row. This loss takes the
    hidden states of `window` positions starting at the answer, and runs the
    output layer on those alone. `window` is the longest answer in the
    training set, so nothing is cut off. It is fixed because mlx-lm compiles
    the training step, and a compiled step cannot pick a size from the data.

    It reaches into the Qwen3.5 model class for the hidden states, so it only
    works for that model.
    """
    def answer_loss(model, batch, lengths):
        inputs = batch[:, :-1]
        targets = batch[:, 1:]
        text_model = model.language_model
        hidden = text_model.model(inputs)
        # mlx-lm counts target position p when answer_start <= p + 1 <= length.
        first = lengths[:, 0:1] - 1
        wanted = first + mx.arange(window)
        inside = mx.logical_and(wanted + 1 <= lengths[:, 1:], wanted < targets.shape[1])
        positions = mx.minimum(wanted, targets.shape[1] - 1)
        picked = mx.take_along_axis(
            hidden, mx.broadcast_to(positions[..., None], (*positions.shape, hidden.shape[-1])), axis=1
        )
        if text_model.args.tie_word_embeddings:
            logits = text_model.model.embed_tokens.as_linear(picked)
        else:
            logits = text_model.lm_head(picked)
        ce = nn.losses.cross_entropy(logits, mx.take_along_axis(targets, positions, axis=1)) * inside
        ntoks = inside.sum()
        return ce.astype(mx.float32).sum() / ntoks, ntoks

    return answer_loss


def main():
    """Load the model and the data, train, and write the numbers."""
    os.environ["TOKENIZERS_PARALLELISM"] = "true"
    options = read_options()
    stop_when_memory_is_over(options.memory_limit_gb)
    del options.memory_limit_gb
    if options.chunked_gdn:
        import mlx_chunked_gdn
        mlx_chunked_gdn.install()
    del options.chunked_gdn
    answer_logits = options.answer_logits
    del options.answer_logits
    numpy.random.seed(options.seed)
    model, tokenizer = load(options.model)
    train_set, valid_set, _ = lora.load_dataset(options, tokenizer)
    if answer_logits:
        if not options.mask_prompt or not hasattr(model, "language_model"):
            raise SystemExit("--answer-logits needs --mask-prompt and a Qwen3.5 model")
        window = longest_answer(train_set, tokenizer)
        print(f"output layer runs on {window} positions per row", flush=True)
        # lora.train_model calls the name `train` in its own module, so the loss is swapped in there.
        lora.train = functools.partial(trainer.train, loss=make_answer_loss(window))
    numbers = KeepNumbers()
    lora.train_model(options, model, train_set, valid_set, numbers)

    reports = numbers.reports
    # The first report includes warm-up, so leave it out when there are more.
    steady = reports[1:] or reports
    stats = {
        "iterations_per_second": sum(r["iterations_per_second"] for r in steady) / len(steady),
        "mlx_peak_memory_gb": max(r["peak_memory"] for r in reports),
        "train_losses": [round(r["train_loss"], 4) for r in reports],
        "validation_losses": [round(v["val_loss"], 4) for v in numbers.validation],
    }
    with open(options.stats_file, "w", encoding="utf-8") as handle:
        json.dump(stats, handle)


if __name__ == "__main__":
    sys.exit(main())
