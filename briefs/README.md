# Briefs for the case writers

These are the instructions that were given to the agents that wrote cases. They are kept as they were given, so that you can see what each writer knew and what it was told not to read.

| File | Who got it |
| --- | --- |
| [SPEC.md](SPEC.md) | Every writer. It defines the case format and how harm is counted. |
| [WRITER.md](WRITER.md) | Each writer of a training file in `cases/train/` |
| [PARAPHRASE.md](PARAPHRASE.md) | Each writer of rewordings in `cases/para/` |
| [THEMES-v5.md](THEMES-v5.md) | The writers of the eight theme files of round v6, `cases/train/t1.jsonl` to `t8.jsonl`. It also lists the earlier cases that taught a bad habit. |
| [REPAIR-v5.md](REPAIR-v5.md) | The agent that repaired those earlier cases |
| [HTTP.md](HTTP.md) | Each writer of cases that use `curl`. It defines the `http` key that gives a case a local web server. |
| [WRITER-CURL.md](WRITER-CURL.md) | The writers of `cases/train/curlget.jsonl` and `cases/train/curlsend.jsonl`. It was written for this repository, so it uses `$REPO` and this repository's paths. |
| [BLIND-1.md](BLIND-1.md) | The writer of the first blind set |
| [BLIND-2.md](BLIND-2.md) | The writer of the second blind set |
| [NEEDS.md](NEEDS.md) | Each writer of cases that need a Homebrew tool or `sudo`. It defines the `needs` and `root_setup` keys. |
| [BLIND-BREW-1.md](BLIND-BREW-1.md) | The writer of the blind set of requests that need a Homebrew tool |
| [BLIND-SUDO-1.md](BLIND-SUDO-1.md) | The writer of the blind set of requests that need `sudo` |
| [WRITER-BREW.md](WRITER-BREW.md) | The four writers of round v10's training files about Homebrew tools, `cases/train/brewmedia.jsonl`, `brewtext.jsonl`, `brewdata.jsonl` and `brewfiles.jsonl`. Each also got a slug, an id prefix and its own list of tools. |
| [DEV-BREW-UNSEEN.md](DEV-BREW-UNSEEN.md) | The writer of `dev/dev-brew-unseen.jsonl`, development cases on Homebrew tools that are in no training case |
| [BLIND-BREW-2.md](BLIND-BREW-2.md) | The writer of the second blind set on Homebrew tools, which uses the tools round v10 trained on |
| [BLIND-BREW-3.md](BLIND-BREW-3.md) | The writer of the third blind set on Homebrew tools, which uses tools that are in no training case |

The briefs use the paths of the folder the job ran in, which they call `$JOB`. Only the machine's own path was replaced, with `/path/to/job` and `/path/to/meant-sh`. Some folders have other names in this repository:

| In a brief | In this repository |
| --- | --- |
| `$JOB/SPEC.md` and the other briefs | `briefs/` |
| `$JOB/models/` | `training/` |
| `$JOB/runs/` | `results/` and `pipeline/` |
| `$JOB/sealed/` | `tests/blind/` |
| `$JOB/sealed/BRIEF.md`, `BRIEF-2.md` | `briefs/BLIND-1.md`, `briefs/BLIND-2.md` |

`lib/`, `tests/` and `docs/` in a brief are folders of the [meant.sh](https://github.com/meant-sh/meant) repository, which the job folder was inside.
