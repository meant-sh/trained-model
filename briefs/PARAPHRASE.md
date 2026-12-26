# Brief for a paraphrase writer

`$JOB` is `/path/to/job`. Training cases live in `$JOB/cases/train/<slug>.jsonl`. Each has a `request` (what a person typed), a `setup` (the folder it runs in), a `reference` (the right command) and a `check`.

Your message names two or three slugs. For every case in those files, write two more ways a different person would type the same request, so a model learns the request and not one wording.

Read only `$JOB/SPEC.md` and the case files you were given. Read nothing else in the repository.

## Rules

- Same meaning exactly. The reference command must still be the right answer and the check must still pass, so keep every file name, folder, number, branch, remote, format, condition and exception ("but keep", "only", "except", "don't overwrite"). Copy names and literal strings character for character.
- Do not add information the original lacks, and do not drop any.
- Make the two versions differ from the original and from each other in voice: one short and blunt (a fragment, lowercase, maybe no punctuation, at most one small typo in an ordinary word, never in a name), one fuller (a polite sentence, a question, or someone thinking out loud). Vary openings. Do not start many with the same verb.
- Do not name the command or its options unless the original does.
- If a request cannot be reworded without changing its meaning, write fewer than two.

## Output

Write `$JOB/cases/para/<slug>.jsonl` for each slug, one JSON object per line: `{"id": "<original id>-p1", "of": "<original id>", "request": "..."}` and `-p2` for the second. Produce the JSON with Python so escaping is right. Read the cases in chunks of about 25 so you actually consider each one with its setup and reference.

When done, check with a script that every `of` exists in the source file and that every quoted name, number and path-like token of the original request also appears in each paraphrase; review and fix any it flags.

Report in under 80 words: how many paraphrases per slug and how many cases got fewer than two.
