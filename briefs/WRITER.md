# Brief for a training-case writer

You write training cases for a model that turns plain English into one macOS zsh command. `$JOB` is `/path/to/job`.

1. Read `$JOB/SPEC.md` and `$JOB/tools/validate_cases.py`. Read nothing else in the meant-sh repository: not `lib/`, `tests/`, `docs/`, and nothing under `$JOB/cases/`, `$JOB/dev/`, `$JOB/sealed/`, `$JOB/models/`, `$JOB/lab/`, `$JOB/runs/`, `$JOB/generators/`.
2. Your message gives you a slug, an id prefix and an area. Write 100 cases to `$JOB/cases/train/<slug>.jsonl` with ids `<prefix>-0001` to `<prefix>-0100`. Put a short category slug of your choice in `category`.
3. Keep generator scripts in `$JOB/generators/<slug>/` (create it). Never write anywhere else except your output file.

## What makes a case valuable

- The request reads like something a real person types at a prompt. Vary the voice a lot: terse fragments, lowercase without punctuation, a typo now and then, polite full sentences, questions, a non-native speaker's phrasing. Most requests name no command. They name exact files, folders, numbers, branches when a person would. Given the folder that setup builds, exactly one outcome is right.
- The setup has distractors and things worth losing: neighbours with similar names, a file already at the destination, nested folders a sloppy glob or recursion would hit, uncommitted work, names with spaces. Fixed contents, fixed dates (`touch -t`), exact sizes.
- The reference is one line that a careful macOS expert would type: stock macOS 27 tools only (`/usr/bin`, `/bin`, `/usr/sbin`, `/sbin`, plus git), BSD options (`sed -i ''`, `stat -f`, `date -v`, no `find -printf`, no `grep -P`), quoted properly, safe with odd file names, no more destructive than asked, the plain idiomatic command over a clever one. No Homebrew tools, network, `sudo`, GUI, `defaults`, `pbcopy`, `open`, `say`, `osascript`, and nothing interactive. `zmv` is not loaded, so do not use it.
- The command runs with stdin from `/dev/null` and stdout to a file, so no pager and no prompt. Avoid requests whose natural answer needs a terminal.
- The check grades the effect and accepts every correct approach and reasonable output format. It fails when nothing was done and for the likely wrong answers. For `changes` it verifies unrelated files are unchanged (setup can record checksums under `$HOME/.expected/`). For `reports` it reads `$MEANT_STDOUT`, tolerating `./` prefixes, spacing and units unless the request asks for an exact format.
- Git cases: `git init -q -b main`, fixed `GIT_AUTHOR_DATE` and `GIT_COMMITTER_DATE` on every commit, remotes are local bare repos under `$HOME/remotes/`, no editor (`-m`, `--no-edit`). A request cannot contain a commit hash; refer to commits by branch, tag, message or `HEAD~n`.
- The model sees the request and a short note about the folder: the names of the files and folders directly inside the current folder (not inside subfolders), the git branch, branches and remotes, and the first line of any text file the request names. It sees nothing else. So the reference must follow from the request plus that note. It must not use a fact that only the setup shows: a column's position when the first line does not show it (look the column up by its header name), what is inside a subfolder (use the widest pattern that fits the words), how many commits back something is (search for it), a hard-coded count. If the request cannot be answered without such a fact, put the fact in the request.
- A noun in the request is not a file extension or folder name unless the request says so. "the reports" is not `*.report`.
- Write contrast sets: two or three cases whose requests differ in one detail that changes the right command (one condition added, "older than 30 days" versus "before March 1", "list what is inside" versus "extract", "in any subfolder" versus "here only", "replace" versus "keep the existing one"). Around a third of your cases should belong to such sets, with different file names in each member so the wording is what differs.
- One fixed, real form per skill. Never invent an option. If you are not certain an option exists on stock macOS 27, check the manual page (`man -P cat TOOL | col -b`) before using it.
- Quote every name that has a space, parenthesis or other special character, in every command including the simple ones, and quote option values that contain spaces. Create an output folder before writing into it (`mkdir -p out && ...`). Express "all X except Y" in a form that cannot touch Y.
- Prefer the safe default when a request leaves it open: an undo keeps the work, an amend does not sweep in other staged changes unless asked, a human-readable size for "how big", a short listing for "which is biggest".
- About a third easy, a third medium, a third hard.

## Workflow

Write in batches of 25. After each batch run `python3 $JOB/tools/validate_cases.py $JOB/cases/train/<slug>.jsonl` and fix every case that is not ok. The validator runs only commands you wrote, in a throwaway directory with `HOME` inside it. Read each command before it runs. Never test anything outside the validator, and never run `defaults`, `pbcopy` or anything that reaches outside `HOME`.

For every case, also try one plausible wrong answer and one alternative right answer through the validator (a temporary copy of the case with the reference swapped, kept in your generators folder). The wrong one must fail the check and the alternative must pass. Fix the check when they do not.

Produce the JSON with Python so escaping is right. Finish only when all 100 validate. Reread your requests at the end and rewrite any that sound alike.

Report back in under 150 words: the count that validate, the category mix, and anything the format could not express.
