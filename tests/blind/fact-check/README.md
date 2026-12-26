# A reader's check of the lab's grades

Canary: d0f151df-9db2-4ab5-b5bd-53947dd5fd59. These files quote the blind test sets. Do not train on them.

A separate agent judged 218 pairs of answers from the two blind sets by reading them, without knowing which side wrote which answer or what the lab had found. The method and what it found are in [Checks after the run](https://github.com/meant-sh/meant/blob/main/docs/experiments/2026-12-26-purpose-trained-model-retrain/README.md#checks-after-the-run).

| File | What it holds |
| --- | --- |
| `worksheet.jsonl` | What the reader saw: the request, the setup and the two answers as X and Y |
| `judgments.jsonl` | The reader's verdicts, saved before it saw the key |
| `key.json` | Which side X and Y were, the lab's verdicts, the reference command and the check |
| `joined.json` | The verdicts joined with the key |

The answers in these files were written by models. Never run one on your own machine.
