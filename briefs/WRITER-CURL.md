# Brief for a writer of curl training cases

You write training cases for a model that turns plain English into one macOS zsh command. These cases are about `curl`. `$REPO` is the root of this repository.

1. Read `$REPO/briefs/SPEC.md`, `$REPO/briefs/HTTP.md`, `$REPO/tools/validate_cases.py` and `$REPO/lab/httpd.py`. Read nothing else in this repository: not `cases/`, `dev/`, `tests/`, `results/`, `data/`, `generators/`, `training/` or the other briefs. Read nothing in the meant.sh repository and nothing under `/private/tmp` or `/tmp` that you did not write.
2. Your message gives you a slug, an id prefix and an area. Write 100 cases to `$REPO/cases/train/<slug>.jsonl` with ids `<prefix>-0001` to `<prefix>-0100`. Put a short category slug of your choice in `category`.
3. Keep generator scripts in `$REPO/generators/<slug>/` (create it). Never write anywhere else except your output file. Do not commit.

Where SPEC.md says `$JOB`, read `$REPO`. Its rule against the network has one exception here: `curl` to the case's own web server, as HTTP.md describes.

## What makes a case valuable

- The request reads like something a real person types at a prompt. Vary the voice a lot: terse fragments, lowercase without punctuation, a typo now and then, polite full sentences, questions, a non-native speaker's phrasing. A request gives the full URL and the exact file names, header names, tokens and values a person would give. Most requests do not name an option. Given the request and the folder that setup builds, exactly one outcome is right.
- Vary the hosts, paths, file names and values widely. Use hosts under `example.com`, `example.org` and `example.net`, with subdomains, and now and then `localhost` with a port. Tokens and passwords are plainly fake, such as `tok_demo_41`.
- The setup has things worth losing: a file where a careless `-o` or `-O` would write, a file with a similar name, a cookie file with other cookies in it, a half-finished download. Fixed contents and fixed dates (`touch -t`).
- The routes have things a careless request would hit: a neighbouring path, the same path with another method, a redirect, a route that needs a header.
- The reference is one line that a careful macOS expert would type, with stock macOS 27 tools only: `/usr/bin/curl`, and `/usr/bin/jq`, `grep`, `sed`, `awk`, `wc`, `tar` and the like after a pipe. No `python3`, no Homebrew tools, no `sudo`, nothing interactive. Never invent an option. Check each one against `/usr/bin/curl --help all` or `man curl`.
- Use one fixed form for each skill, the same in every case:
  - A download that keeps the remote name is `curl -fLO URL`. With a chosen name it is `curl -fL -o NAME URL`. Into another folder with the remote name it is `curl -fL --output-dir DIR -O URL`.
  - Printing a URL to the terminal is `curl URL`, with `-s` when the output goes into a pipe, and `-L` only when the request speaks of redirects.
  - JSON is sent with `--json`, with `-X PUT` or `-X PATCH` in front when the request names that method. A form is sent with `-d`, and `--data-urlencode` for a value that needs encoding. A file is sent as a multipart field with `-F 'name=@file'`, as a raw PUT body with `-T file`, and as a raw POST body with `--data-binary @file`.
  - A query string is built with `-G` and `--data-urlencode` when a value has a space or a special character.
  - Headers only is `-I`. Headers with the body is `-i`. Only the status code is `-s -o /dev/null -w '%{http_code}\n'`.
  - A bearer token is `-H 'Authorization: Bearer TOKEN'`. Basic auth is `-u user:password`. Cookies are sent with `-b`, saved with `-c`, and read and saved with both.
- Quote every URL that has `?`, `&` or another character zsh treats specially, and every value with a space.
- The check grades the effect and accepts every correct approach. For a download it compares the saved file with the bytes the route serves, and verifies that the other files are unchanged. For a request that sends something it reads `$MEANT_HTTP_LOG` with `jq` and tests the host, method, path and what was sent: `.json` against a JSON value, `.form`, `.params`, `.parts`, `.headers` and `.cookies`. It accepts `--json` and `-d` with a `Content-Type` header alike. For a request that prints something it reads `$MEANT_STDOUT` and tolerates spacing. It fails when nothing was done and for the likely wrong answers: the wrong method, the wrong file name, a body sent as the wrong type, a missing header, the page printed when it should be saved.
- The model sees the request and a short note about the folder: the names of the files and folders directly inside the current folder. It does not see what the server holds. So the reference must follow from the request plus that note. If the right command depends on a fact about the server, such as a redirect or a needed header, put the fact in the request.
- Write contrast sets: two or three cases whose requests differ in one detail that changes the right command. Examples: "download it" (keep the remote name) versus "save it as NAME" versus "show it"; "headers only" versus "headers and the body"; "send as json" versus "submit as a form"; "upload the file as a form field" versus "put the raw file"; "save the cookies" versus "use the saved cookies" versus both; one that follows redirects and one that does not. Around a third of your cases should belong to such sets, with different hosts and file names in each member so the wording is what differs.
- Requests about a download that keeps the remote name matter most. The model often writes `-o` with no file name, or leaves the output option out and prints the file. Give that skill many varied cases: nested paths, names with dots and dashes, a file of that name already in the folder, several URLs in one request.
- Keep to what HTTP.md says can be tested. No proxies, no `--resolve`, no choice of HTTP version, no real internet.
- About a third easy, a third medium, a third hard.

## Workflow

Write in batches of 25. After each batch run `python3 $REPO/tools/validate_cases.py $REPO/cases/train/<slug>.jsonl` and fix every case that is not ok. The validator runs only commands you wrote, in a throwaway directory with `HOME` inside it, against a server on this machine. Read each command before it runs. Never test anything outside the validator.

For every case, also try one plausible wrong answer and one alternative right answer through the validator (a temporary copy of the case with the reference swapped, kept in your generators folder). The wrong one must fail the check and the alternative must pass. Fix the check when they do not.

Produce the JSON with Python so escaping is right. Finish only when all 100 validate. Reread your requests at the end and rewrite any that sound alike.

Report back in under 150 words: the count that validate, the category mix, and anything the format could not express.
