# Brief for a writer of training cases that need a Homebrew tool

You write training cases for a model that turns a plain English request into one macOS zsh command. `$REPO` is the root of this repository.

## What you may read

1. Read `$REPO/briefs/SPEC.md`, `$REPO/briefs/NEEDS.md` and this file. Where SPEC.md and NEEDS.md disagree about Homebrew tools, NEEDS.md wins.
2. Read nothing else in this repository: not `cases/`, `dev/`, `tests/`, `data/`, `results/`, `tools/`, `training/`, `lab/`, `generators/` or the other briefs. Read nothing in the meant.sh repository, and nothing under `/tmp` or `/private/tmp` that you did not write.
3. You may run, and not read, the lab: `python3 $REPO/lab/run.py --self-check FILE.jsonl --out YOUR_SCRATCH/selfcheck.txt`.
4. You may read the manual pages of the lab's tools. They are copied to `~/Models/manuals/homebrew/man1/`. Read one with `/usr/bin/mandoc -T ascii ~/Models/manuals/homebrew/man1/TOOL.1 | col -b`. These are the versions the lab has, so trust them over your memory and over any tool of the same name on this Mac.
5. Do not use subagents. Do not commit anything.

## What to write

Your message gives you a slug, an id prefix and a list of tools. Write 100 cases to `$REPO/cases/train/<slug>.jsonl` with ids `<prefix>-0001` to `<prefix>-0100`. Keep your generator scripts in `$REPO/generators/<slug>/` (create it), and anything else in your own scratch folder.

Every case is a request that a person who has the tool installed would answer with one of your tools, and not with a tool that comes with macOS. Every case has `"needs": ["homebrew"]`.

- Use only the tools in your list, plus the stock tools of macOS. The lab has other Homebrew tools. Never use one of them in a `reference`, not even in a pipe. They are kept out of training on purpose. A `check` may use any tool.
- Spread the cases over your tools. Every formula in your list gets at least 6 cases, and none gets more than 16. A formula with several commands, such as coreutils or poppler, should have cases for several of them.
- Cover what people do most with each tool first, then its less common options. For each tool, use at least 5 different options or subcommands over your cases.
- About half the requests name the tool, as in "use ripgrep to ...". The other half do not, and a person with the tool installed would still reach for it.
- No request may need `sudo`, the network, a GUI, a long-running background process or keyboard input.

## What makes a case valuable

- The request reads like something a real person types at a prompt. Vary the voice a lot: terse fragments, lowercase without punctuation, a typo now and then in an ordinary word, polite full sentences, questions, a non-native speaker's phrasing. It names the exact files, folders, numbers and formats a person would name. Given the folder that setup builds, exactly one outcome is right.
- The setup has distractors and things worth losing: neighbours with similar names, a file already at the destination, nested folders a sloppy glob or recursion would hit, names with spaces. Fixed contents, fixed dates (`touch -t`), exact sizes. Stock tools only, as NEEDS.md explains.
- The reference is one line that a careful expert with this tool would type. It is quoted properly, safe with odd file names, and no more destructive than asked. Use the plain idiomatic form over a clever one. Never invent an option. Check every option in the tool's manual page before you use it.
- The command runs with stdin from `/dev/null` and stdout to a file, so no pager and no prompt.
- The check grades the effect and accepts every correct approach and reasonable output format. It fails when nothing was done and for the likely wrong answers. For `changes` it verifies that unrelated files are unchanged. For `reports` it reads `$MEANT_STDOUT`, tolerating `./` prefixes, spacing and units unless the request asks for an exact format. Read a media result with a tool such as `ffprobe` or `magick identify`, and do not compare bytes.
- The model sees the request and a short note about the folder: the names of the files and folders directly inside the current folder, the git branch, branches and remotes, and the first line of any text file the request names. It sees nothing else. So the reference must follow from the request plus that note. If the request cannot be answered without another fact, put the fact in the request.
- Write contrast sets: two or three cases whose requests differ in one detail that changes the right command, with different file names in each member. Around a third of your cases should belong to such sets.
- Prefer the safe default when a request leaves it open: do not overwrite an existing file unless asked, and write the result beside the source unless the request names a place.
- About a third easy, a third medium, a third hard.

## Workflow

Write in batches of 20. After each batch run the lab self-check on your file and fix every case that is not ok. A file of 100 cases takes about 3 minutes, and the lab may make you wait in a queue. Start early with a few cases to learn how the machine behaves.

For every case, think of one plausible wrong answer and one different right answer. The check must fail the first and pass the second. For at least 20 cases, prove it in the lab: put copies of those cases with the reference swapped in a scratch file and self-check it. A swapped-in wrong answer should be reported as failing.

Read every `setup` once more before you finish. It also runs on a second Mac as a real user, with `HOME` pointed at a throwaway folder. It must use stock tools only and must not touch anything outside `$HOME`. Never use `defaults`, `pbcopy` or anything else that ignores `$HOME`.

Produce the JSON with Python so escaping is right. Finish only when all 100 pass the lab self-check. Reread your requests at the end and rewrite any that sound alike.

Report back in under 150 words: the count that pass, the number of cases for each tool, how many requests name the tool, and anything the format could not express.
