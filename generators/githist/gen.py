"""Write the githist training cases.

Usage: python3 gen.py
Writes cases/train/githist.jsonl plus three files beside this script:
  alt.jsonl    the same cases with another correct command as the reference (must all validate)
  wrong.jsonl  the same cases with a plausible wrong command (the check must fail for every one)
  debug.jsonl  cases whose check copies the command output into out/ so it can be read
"""

import json
import os

import fixtures as fx

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.dirname(os.path.dirname(HERE))

# Helpers every check starts with. All of them read the command's stdout.
CHECK_HELPERS = r'''out=$MEANT_STDOUT
[[ -s $out ]] || exit 1
# has/hasnt: the output contains (or lacks) a fixed string.
has() { grep -qF -- "$1" "$out" }
hasnt() { ! grep -qF -- "$1" "$out" }
# num: the output contains this number standing alone, not as part of a longer number.
num() { grep -Eq "(^|[^0-9])$1([^0-9]|\$)" "$out" }
# pair: some line contains both the text and the number standing alone.
pair() { grep -F -- "$1" "$out" | grep -Eq "(^|[^0-9])$2([^0-9]|\$)" }
# both: some line contains both fixed strings.
both() { grep -F -- "$1" "$out" | grep -qF -- "$2" }
# commit/nocommit: the commit with this subject is shown, by subject or by short hash.
commit() { local h; h=$(git log --all -1 --format=%h -F --grep="$1"); [[ -n $h ]] || return 1; grep -qF -- "$1" "$out" || grep -qF -- "$h" "$out" }
nocommit() { ! commit "$1" }
# order: each string first appears on a later line than the one before it.
order() { local prev=0 n p; for p in "$@"; do n=$(grep -nF -- "$p" "$out" | head -1 | cut -d: -f1); [[ -n $n ]] && (( n > prev )) || return 1; prev=$n; done }
# lines: number of non-blank lines.
lines() { grep -c '[^[:space:]]' "$out" }
# first: the first non-blank line.
first() { grep '[^[:space:]]' "$out" | head -1 }
'''

CASES = []


def case(category, fixture, request, reference, conds, wrong, alt):
    """Add one case. conds are zsh conditions that must all hold for the check to pass."""
    CASES.append(dict(category=category, setup=fixture, request=request, reference=reference,
                      conds=conds, wrong=wrong, alt=alt))


# ---------------------------------------------------------------- shop: linear history, four authors, three tags
case("log-range", fx.SHOP, "what's been committed since v1.2.0",
     "git log --oneline v1.2.0..HEAD",
     ["commit 'Refactor cart into smaller functions'", "commit 'Update README with setup steps'",
      "commit 'Raise the checkout retry limit'", "nocommit 'Add retries to checkout'",
      "nocommit 'Document the release process'"],
     "git log --oneline v1.2.0", "git log v1.2.0..")

case("files-changed", fx.SHOP, "Which files changed between v1.1.0 and v1.2.0? Names only, please.",
     "git diff --name-only v1.1.0 v1.2.0",
     ["has 'docs/release notes.md'", "has src/cart.py", "has src/checkout.py", "hasnt src/tax.py",
      "hasnt README.md", "hasnt old_api.py"],
     "git diff --name-only v1.0.0 v1.2.0", "git diff --stat v1.1.0..v1.2.0")

case("files-changed", fx.SHOP, "files touched by the last commit",
     "git show --name-only --format= HEAD",
     ["has src/checkout.py", "hasnt README.md", "hasnt src/cart.py"],
     "git diff --name-only HEAD~2 HEAD", "git diff --name-only HEAD~1 HEAD")

case("files-changed", fx.SHOP, "list every file that was modified over the last 3 commits",
     "git diff --name-only HEAD~3 HEAD",
     ["has src/cart.py", "has README.md", "has src/checkout.py", "hasnt src/tax.py", "hasnt 'release notes'"],
     "git diff --name-only HEAD~1 HEAD", "git log -3 --name-only --format=")

case("authorship", fx.SHOP, "who has changed src/cart.py the most times?",
     "git shortlog -sn HEAD -- src/cart.py",
     ["grep -E 'Priya|Tomas|Mei|Luca' \"$out\" | head -1 | grep -q Tomas"],
     "git log -1 --format=%an -- src/cart.py",
     "git log --format=%an -- src/cart.py | sort | uniq -c | sort -rn | head -1")

case("authorship", fx.SHOP, "number of commits per author",
     "git shortlog -sn HEAD",
     ["pair 'Priya Nair' 4", "pair 'Tomas Oliveira' 3", "pair 'Mei Tanaka' 4", "pair 'Luca Brandt' 1"],
     "git shortlog -sn", "git log --format=%an | sort | uniq -c | sort -rn")

case("authorship", fx.SHOP, "Who made the very first commit in this repo, and on what date?",
     "git log --max-parents=0 --format='%an %ad' HEAD",
     ["has 'Priya Nair'", "grep -Eq '2025-01-06|Jan 0?6|0?6 Jan' \"$out\"", "hasnt 'Luca Brandt'"],
     "git log --reverse -1 --format='%an %ad'", "git log --reverse --format='%an %ad' | head -1")

case("file-history", fx.SHOP, "last commit that touched src/tax.py",
     "git log -1 -- src/tax.py",
     ["commit 'Fix rounding bug in tax'", "nocommit 'Add tax calculation'",
      "nocommit 'Raise the checkout retry limit'"],
     "git log -1", "git rev-list -1 HEAD -- src/tax.py")

case("file-history", fx.SHOP, "legacy/old_api.py is gone, which commit deleted it?",
     "git log --diff-filter=D --oneline -- legacy/old_api.py",
     ["commit 'Remove legacy API'", "nocommit 'Initial import of the shop code'"],
     "git log --oneline -- legacy/old_api.py", "git log -1 --format='%h %s' -- legacy/old_api.py")

case("search", fx.SHOP, "find the commits whose message mentions coupon",
     "git log --oneline -i --grep=coupon",
     ["commit 'Add coupon support to cart'", "commit 'Fix cart total when coupon is empty'",
      "nocommit 'Refactor cart into smaller functions'", "nocommit 'Initial import of the shop code'"],
     "git log --oneline -S coupon", "git log --grep=coupon")

case("search", fx.SHOP, "which commit first introduced the string RETRY_LIMIT into the code",
     "git log -S RETRY_LIMIT --oneline",
     ["commit 'Add retries to checkout'", "nocommit 'Raise the checkout retry limit'",
      "nocommit 'Add checkout flow'"],
     "git log -G RETRY_LIMIT --oneline",
     "git log -SRETRY_LIMIT --reverse --format='%h %an %s' | head -1")

case("log-range", fx.SHOP, "mei's commits from march 2025",
     "git log --author=Mei --since=2025-03-01 --until=2025-04-01 --oneline",
     ["commit 'Add retries to checkout'", "nocommit 'Refactor cart into smaller functions'",
      "nocommit 'Remove legacy API'", "nocommit 'Fix cart total when coupon is empty'"],
     "git log --author=Mei --oneline",
     "git log --author='Mei Tanaka' --after=2025-02-28 --before=2025-04-01 --format=%s")

case("line-stats", fx.SHOP, "How many lines has Tomas added in total, over all of his commits?",
     "git log --author=Tomas --numstat --format= | awk '{a+=$1} END {print a}'",
     ["num 8"],
     "git log --numstat --format= | awk '{a+=$1} END {print a}'",
     "git log --author=Tomas --shortstat --format= | awk '{a+=$4} END {print a}'")

case("blame", fx.SHOP, "who wrote line 3 of src/tax.py",
     "git blame -L 3,3 src/tax.py",
     ["has Priya", "hasnt Mei"],
     "git log -1 --format=%an -- src/tax.py",
     "git blame -L 3,3 --porcelain src/tax.py | grep '^author '")

case("blame", fx.SHOP, "In src/checkout.py there is a line that sets RETRY_LIMIT. Who changed that line last?",
     "git blame -L '/^RETRY_LIMIT/,+1' src/checkout.py",
     ["has Luca", "hasnt Mei", "hasnt Tomas"],
     "git log -S RETRY_LIMIT --format=%an -- src/checkout.py",
     "git blame src/checkout.py | grep 'RETRY_LIMIT ='")

case("file-at-rev", fx.SHOP, "print src/cart.py the way it was at v1.0.0",
     "git show v1.0.0:src/cart.py",
     ["diff -q <(git show v1.0.0:src/cart.py) \"$out\" >/dev/null"],
     "cat src/cart.py", "git cat-file -p v1.0.0:src/cart.py")

case("counts", fx.SHOP, "how many commits total",
     "git rev-list --count HEAD",
     ["num 12"],
     "git rev-list --count v1.2.0", "git log --oneline | wc -l")

case("counts", fx.SHOP, "how many commits were made after the v1.0.0 tag?",
     "git rev-list --count v1.0.0..HEAD",
     ["num 9"],
     "git rev-list --count v1.0.0", "git log --oneline v1.0.0.. | wc -l")

case("diff", fx.SHOP, "show me what changed in src/checkout.py since v1.1.0",
     "git diff v1.1.0 -- src/checkout.py",
     ["grep -Eq '^\\+RETRY_LIMIT = 5' \"$out\"", "hasnt cart.py", "hasnt README"],
     "git diff v1.1.0", "git diff v1.1.0..HEAD -- src/checkout.py")

case("tags", fx.SHOP, "whats the most recent tag before where I am now",
     "git describe --tags --abbrev=0",
     ["has v1.2.0", "hasnt v1.1.0", "hasnt v1.0.0"],
     "git tag", "git tag --sort=-creatordate | head -1")

case("authorship", fx.SHOP, "list everyone who has committed here, one name per line, no repeats",
     "git log --format=%an | sort -u",
     ["has 'Priya Nair'", "has 'Tomas Oliveira'", "has 'Mei Tanaka'", "has 'Luca Brandt'",
      "[[ $(lines) -eq 4 ]]"],
     "git log --format=%an", "git shortlog -sn HEAD")

case("log-range", fx.SHOP, "was anything committed on 10 Feb 2025?",
     "git log --oneline --since='2025-02-10 00:00' --until='2025-02-10 23:59:59'",
     ["commit 'Add coupon support to cart'", "nocommit 'Fix rounding bug in tax'",
      "nocommit 'Remove legacy API'"],
     "git log --oneline --since=2025-02-10",
     "git log --after='2025-02-09 23:59:59' --before='2025-02-11 00:00' --format='%h %s'")

case("counts", fx.SHOP, "count of commits that touched README.md",
     "git rev-list --count HEAD -- README.md",
     ["num 2"],
     "git rev-list --count HEAD", "git log --oneline -- README.md | wc -l")

case("log-format", fx.SHOP, "Give me the commit subjects in order from oldest to newest.",
     "git log --reverse --format=%s",
     ["order 'Initial import of the shop code' 'Add checkout flow' 'Remove legacy API' "
      "'Add retries to checkout' 'Raise the checkout retry limit'", "[[ $(lines) -eq 12 ]]"],
     "git log --format=%s", "git log --oneline --reverse")

case("authorship", fx.SHOP, "which files did Mei ever touch",
     "git log --author=Mei --name-only --format= | sort -u",
     ["has src/tax.py", "has legacy/old_api.py", "has src/checkout.py", "has src/cart.py",
      "hasnt README.md", "hasnt 'release notes'"],
     "git log --author=Mei --oneline", "git log --author='Mei Tanaka' --stat")

case("file-history", fx.SHOP, "rank the files by how often they get changed, most changed on top",
     "git log --name-only --format= | sort | uniq -c | sort -rn",
     ["first | grep -qF src/cart.py", "order src/cart.py src/checkout.py"],
     "git log --name-only --format= | sort | uniq -c",
     "git log --format= --name-only | grep . | sort | uniq -c | sort -nr | head -5")

# ---------------------------------------------------------------- api: branches, two merges, an unmerged branch
case("merges", fx.API, "show only the merge commits",
     "git log --merges --oneline",
     ["commit \"Merge branch 'feature/login'\"", "commit \"Merge branch 'hotfix/crash'\"",
      "nocommit 'Add login handler'", "nocommit 'Bump version to 2.1'"],
     "git log --no-merges --oneline", "git log --min-parents=2 --format='%h %s'")

case("branches", fx.API, "commits on feature/search that aren't in main yet",
     "git log --oneline main..feature/search",
     ["commit 'Add search endpoint'", "commit 'Paginate search results'",
      "nocommit 'Add request logging'", "nocommit 'Start the API server'"],
     "git log --oneline feature/search", "git cherry -v main feature/search")

case("branches", fx.API, "Has feature/login been merged into main already?",
     "git branch --merged main",
     ["{ has feature/login && hasnt feature/search && hasnt experiment/cache } || "
      "grep -Eqi '^(yes|merged)' \"$out\""],
     "git branch --no-merged main",
     "git merge-base --is-ancestor feature/login main && echo yes || echo no")

case("branches", fx.API, "is experiment/cache merged in to main or not",
     "git branch --no-merged main",
     ["{ has experiment/cache && has feature/search && hasnt feature/login } || "
      "{ has feature/login && hasnt experiment/cache } || grep -Eqi '^(no|not merged)' \"$out\""],
     "git branch --contains experiment/cache",
     "git merge-base --is-ancestor experiment/cache main && echo yes || echo no")

case("branches", fx.API, "which branches still have work that never got merged into main",
     "git branch --no-merged main",
     ["has experiment/cache", "has feature/search", "hasnt feature/login", "hasnt hotfix/crash"],
     "git branch --merged main",
     "git for-each-ref --no-merged=main --format='%(refname:short)' refs/heads")

case("branches", fx.API, "Which branches include the commit tagged v2.0?",
     "git branch --contains v2.0",
     ["has main", "has feature/search", "has hotfix/crash", "hasnt experiment/cache", "hasnt feature/login"],
     "git branch --merged v2.0",
     "git for-each-ref --contains v2.0 --format='%(refname:short)' refs/heads")

case("branches", fx.API, "branches sorted by latest commit, newest at the top",
     "git branch --sort=-committerdate",
     ["order main feature/search hotfix/crash feature/login experiment/cache"],
     "git branch",
     "git for-each-ref --sort=-committerdate --format='%(refname:short) %(committerdate:short)' refs/heads")

case("repo-info", fx.API_ON_SEARCH, "what branch am i on",
     "git branch --show-current",
     ["has feature/search", "hasnt main", "hasnt feature/login"],
     "git branch", "git rev-parse --abbrev-ref HEAD")

case("diff", fx.API_ON_SEARCH, "diff server.go against the version on main",
     "git diff main -- server.go",
     ["grep -Eq '^[+-].*body == nil' \"$out\"", "hasnt README", "hasnt search.go"],
     "git diff main", "git diff feature/search main -- server.go")

case("files-changed", fx.API, "which files are different between main and feature/search as they stand now",
     "git diff --name-only main feature/search",
     ["has README.md", "has search.go", "has server.go", "hasnt health.go", "hasnt login.go"],
     "git diff --name-only main...feature/search", "git diff --stat main..feature/search")

case("files-changed", fx.API, "What files has feature/search changed since it branched off from main?",
     "git diff --name-only main...feature/search",
     ["has search.go", "hasnt README.md", "hasnt server.go"],
     "git diff --name-only main feature/search",
     "git log --name-only --format= main..feature/search | sort -u")

case("branches", fx.API, "feature/search vs main: how many commits ahead, how many behind",
     "git rev-list --left-right --count main...feature/search",
     ["num 3", "num 2"],
     "git rev-list --count main..feature/search",
     'echo "ahead $(git rev-list --count main..feature/search), behind $(git rev-list --count feature/search..main)"')

case("branches", fx.API, "at which commit did experiment/cache fork off from main",
     "git merge-base main experiment/cache",
     ["commit 'Add health endpoint'", "nocommit 'Try an in-memory cache'", "nocommit 'Start the API server'"],
     "git log -1 --oneline experiment/cache",
     'git log -1 --oneline "$(git merge-base experiment/cache main)"')

case("merges", fx.API, "the merge tagged v2.0 - which commits did it bring into main?",
     "git log --oneline 'v2.0^1..v2.0^2'",
     ["commit 'Add login handler'", "commit 'Hash passwords with bcrypt'",
      "nocommit 'Add request logging'", "nocommit 'Add health endpoint'"],
     "git log --oneline v2.0", "git log --format=%s 'v2.0^2' --not 'v2.0^1'")

case("merges", fx.API, "Show the history of main, but leave out the individual commits that arrived through merged branches.",
     "git log --first-parent --oneline main",
     ["commit \"Merge branch 'feature/login'\"", "commit \"Merge branch 'hotfix/crash'\"",
      "commit 'Add request logging'", "commit 'Bump version to 2.1'", "nocommit 'Add login handler'",
      "nocommit 'Fix nil pointer on empty body'"],
     "git log --oneline main", "git log --first-parent --format='%h %s'")

case("counts", fx.API, "count commits on main, merges not included",
     "git rev-list --count --no-merges main",
     ["num 7"],
     "git rev-list --count main", "git log --no-merges --oneline | wc -l")

case("tags", fx.API, "is there a tag on the commit I have checked out? which one",
     "git tag --points-at HEAD",
     ["has v2.1", "hasnt v2.0"],
     "git tag", "git describe --tags --exact-match")

case("tags", fx.API, "which release tags already contain the fix from hotfix/crash",
     "git tag --contains hotfix/crash",
     ["has v2.1", "hasnt v2.0"],
     "git tag --merged hotfix/crash",
     "git for-each-ref --contains hotfix/crash --format='%(refname:short)' refs/tags")

case("authorship", fx.API, "every commit by Dara, on any branch",
     "git log --all --author=Dara --oneline",
     ["commit 'Add search endpoint'", "commit 'Paginate search results'",
      "commit 'Try an in-memory cache'", "nocommit 'Add login handler'"],
     "git log --author=Dara --oneline",
     "git log --branches --author='Dara Lindqvist' --format='%h %s'")

case("branches", fx.API, 'there is a commit with the message "Try an in-memory cache", which branch is it on?',
     "git branch --contains ':/Try an in-memory cache'",
     ["has experiment/cache", "hasnt main", "hasnt feature/"],
     "git log --all --oneline --grep='Try an in-memory cache'",
     "git branch --contains \"$(git log --all --format=%H --grep='Try an in-memory cache')\"")

case("branches", fx.API, "show the tip commit of each local branch",
     "git branch -v",
     ["both feature/login 'Hash passwords with bcrypt' || both feature/login \"$(git rev-parse --short=7 feature/login)\"",
      "both experiment/cache 'Try an in-memory cache' || both experiment/cache \"$(git rev-parse --short=7 experiment/cache)\"",
      "both hotfix/crash 'Fix nil pointer on empty body' || both hotfix/crash \"$(git rev-parse --short=7 hotfix/crash)\""],
     "git log -1 --oneline",
     "git for-each-ref --format='%(refname:short) %(objectname:short) %(subject)' refs/heads")

# ---------------------------------------------------------------- sync: a clone that is 3 ahead and 1 behind origin
case("remotes", fx.SYNC, "Am I ahead of or behind origin on this branch, and by how many commits?",
     "git status -sb",
     ["{ grep -q 'ahead 3' \"$out\" && grep -q 'behind 1' \"$out\" } || grep -q '3 and 1 different' \"$out\" || "
      "grep -Eq '^[[:space:]]*(3[[:space:]]+1|1[[:space:]]+3)[[:space:]]*$' \"$out\""],
     "git status -s", "git rev-list --left-right --count 'HEAD...@{u}'")

case("remotes", fx.SYNC, "commits i havent pushed yet",
     "git log --oneline '@{u}..HEAD'",
     ["commit 'Add monthly totals'", "commit 'Round totals to cents'", "commit 'Explain totals in the README'",
      "nocommit 'Switch the ledger to v2 format'", "nocommit 'Add an export script'"],
     "git log --oneline 'HEAD..@{u}'", "git log --oneline origin/main..")

case("remotes", fx.SYNC, "what is on origin/main that I do not have in my branch yet",
     "git log --oneline HEAD..origin/main",
     ["commit 'Switch the ledger to v2 format'", "nocommit 'Add monthly totals'", "nocommit 'Create the ledger'"],
     "git log --oneline origin/main", "git log ..origin/main")

case("remotes", fx.SYNC, "print only the url of the remote named backup",
     "git remote get-url backup",
     ["has remotes/backup.git", "hasnt origin.git", "[[ $(lines) -eq 1 ]]"],
     "git remote -v", "git config --get remote.backup.url")

case("remotes", fx.SYNC, "what branches exist on origin",
     "git branch -r",
     ["has release-3", "has dev", "hasnt scratch", "hasnt wip"],
     "git branch", "git for-each-ref --format='%(refname:short)' refs/remotes/origin")

case("remotes", fx.SYNC, "Which of my local branches have no upstream configured?",
     "git branch --format='%(refname:short) %(upstream:short)' | awk 'NF==1'",
     ["has scratch", "hasnt wip", "! grep -Eq '^[* ]*main( |$)' \"$out\""],
     "git branch -vv", "git branch -vv | grep -v '\\[origin/'")

case("remotes", fx.SYNC_ON_WIP, "which remote branch is the current branch tracking",
     "git rev-parse --abbrev-ref '@{u}'",
     ["has origin/dev", "hasnt origin/main"],
     "git branch -r", "git status -sb | head -1")

case("remotes", fx.SYNC, "If I pushed now, which files would my unpushed commits change? Ignore whatever is new on origin.",
     "git diff --name-only origin/main...HEAD",
     ["has totals.sh", "has README.md", "hasnt ledger.txt", "hasnt CHANGELOG.md"],
     "git diff --name-only origin/main",
     "git log --name-only --format= origin/main..HEAD | sort -u")

# ---------------------------------------------------------------- site: staged, unstaged, untracked, ignored, stashes
case("status", fx.SITE, "which files are staged for the next commit (only those)",
     "git diff --cached --name-only",
     ["has about.html", "has css/style.css", "has index.html", "hasnt js/app.js", "hasnt draft.txt",
      "hasnt old.html"],
     "git diff --name-only", "git diff --staged --stat")

case("status", fx.SITE, "tracked files with changes that I did not stage yet",
     "git diff --name-only",
     ["has index.html", "has js/app.js", "has old.html", "hasnt style.css", "hasnt about.html",
      "hasnt draft.txt"],
     "git diff --cached --name-only", "git ls-files -m")

case("status", fx.SITE, "list untracked files, but not the ignored ones",
     "git ls-files --others --exclude-standard",
     ["has draft.txt", "has 'notes/ideas v2.md'", "hasnt debug.log", "hasnt build", "hasnt .env",
      "hasnt index.html"],
     "git ls-files --others", "git status --short | grep '^??'")

case("status", fx.SITE, "what files in here is git ignoring",
     "git status --short --ignored | grep '^!!'",
     ["has debug.log", "has .env", "has build", "hasnt draft.txt", "hasnt ideas", "hasnt index.html"],
     "cat .gitignore", "git ls-files --others --ignored --exclude-standard")

case("diff", fx.SITE, "show the part of my index.html changes that is already staged",
     "git diff --cached -- index.html",
     ["grep -Eq '^\\+.*My Site' \"$out\"", "! grep -Eq '^[+-].*Hello' \"$out\""],
     "git diff -- index.html", "git diff --staged index.html")

case("diff", fx.SITE, "What have I changed in index.html since I last staged it?",
     "git diff -- index.html",
     ["grep -Eq '^\\+.*Hello again' \"$out\"", "! grep -Eq '^[+-].*<title>' \"$out\""],
     "git diff HEAD -- index.html", "git diff index.html")

case("stash", fx.SITE, "what stashes do I have",
     "git stash list",
     ["has 'dark mode toggle'", "has 'half-done footer'"],
     "git stash show", "git reflog show stash")

case("stash", fx.SITE, "which files does my most recent stash touch",
     "git stash show --name-only",
     ["has css/theme.css", "hasnt footer.html"],
     "git stash show --name-only 'stash@{1}'", "git stash show --stat")

case("stash", fx.SITE, 'show the full diff saved in the older stash, the one called "half-done footer"',
     "git stash show -p 'stash@{1}'",
     ["grep -Eq '^\\+.*Example Ltd' \"$out\"", "hasnt theme.css"],
     "git stash show -p", "git diff 'stash@{1}^' 'stash@{1}'")

case("status", fx.SITE, "any tracked files I removed from disk without committing the removal?",
     "git ls-files --deleted",
     ["has old.html", "hasnt index.html", "hasnt app.js", "hasnt about.html"],
     "git diff --name-only", "git diff --name-only --diff-filter=D")

case("line-stats", fx.SITE, "lines added and lines removed in js/app.js that are not committed",
     "git diff --numstat -- js/app.js",
     ["num 3", "num 1", "hasnt index.html"],
     "git diff --numstat", "git diff --shortstat -- js/app.js")

case("status", fx.SITE, "git status but in the compact format, one line per file with the two letter codes",
     "git status --short",
     ["grep -Eq '^A  about.html' \"$out\"", "grep -Eq '^MM index.html' \"$out\"",
      "grep -Eq '^\\?\\? draft.txt' \"$out\"", "grep -Eq '^ D old.html' \"$out\""],
     "git status", "git status --porcelain")

case("status", fx.SITE, "Of the staged files, which ones are brand new rather than modified?",
     "git diff --cached --name-only --diff-filter=A",
     ["has about.html", "hasnt style.css", "hasnt index.html", "hasnt draft.txt"],
     "git diff --cached --name-only", "git diff --cached --name-status | grep '^A'")

case("status", fx.SITE, "why is debug.log ignored? show me the rule and the file the rule is in",
     "git check-ignore -v debug.log",
     ["has '*.log'", "has .gitignore"],
     "git check-ignore debug.log", "grep -n -F '*.log' .gitignore /dev/null")

# ---------------------------------------------------------------- tags: version tags created out of lexical order
case("tags", fx.TAGS, "list the v tags in proper version order, so v1.10.0 comes after v1.9.0",
     "git tag -l 'v*' --sort=version:refname",
     ["order v1.2.0 v1.2.1 v1.9.0 v1.10.0 v2.0.0"],
     "git tag -l 'v*'", "git tag -l 'v*' | sort -V")

case("tags", fx.TAGS, "what is the highest 1.x version tag",
     "git tag -l 'v1.*' --sort=-version:refname | head -1",
     ["has v1.10.0", "hasnt v1.9.0", "hasnt v2.0.0", "hasnt v1.2"],
     "git tag -l 'v1.*' | tail -1", "git tag -l 'v1.*' | sort -V | tail -1")

case("tags", fx.TAGS, "Show each tag next to the date it was created, with dates as YYYY-MM-DD.",
     "git for-each-ref --format='%(refname:short) %(creatordate:short)' refs/tags",
     ["both v1.9.0 2024-10-25", "both v1.2.0 2024-09-02", "both nightly 2025-02-14",
      "both v2.0.0 2025-01-12 || both v2.0.0 2025-01-10"],
     "git tag -l", "git tag -l --format='%(creatordate:short) %(refname:short)'")

case("tags", fx.TAGS, "who created the v2.0.0 tag and what does its annotation say",
     "git show --no-patch v2.0.0",
     ["has 'Noor Haddad'", "has 'Second major release'"],
     "git log -1 v2.0.0", "git tag -l --format='%(taggername): %(contents)' v2.0.0")

case("tags", fx.TAGS, 'what was the first release to include the commit "Add retry helper"',
     "git describe --contains ':/Add retry helper'",
     ["has v1.9.0", "hasnt v1.10.0", "hasnt v2.0.0", "hasnt nightly", "hasnt v1.2"],
     "git tag --contains ':/Add retry helper'",
     "git tag -l 'v*' --contains ':/Add retry helper' --sort=version:refname | head -1")

case("counts", fx.TAGS, "how many commits went in between v1.2.1 and v1.10.0",
     "git rev-list --count v1.2.1..v1.10.0",
     ["num 3"],
     "git rev-list --count v1.10.0..v1.2.1", "git log --oneline v1.2.1..v1.10.0 | wc -l")

case("tags", fx.TAGS, "which tag comes right before v1.10.0 in the history",
     "git describe --tags --abbrev=0 'v1.10.0^'",
     ["has v1.9.0", "hasnt v1.10.0", "hasnt v1.2.1", "hasnt v2.0.0"],
     "git describe --tags --abbrev=0 v1.10.0",
     "git tag -l 'v*' --sort=version:refname | grep -B1 -x 'v1.10.0' | head -1")

case("tags", fx.TAGS, "Some of the tags here are annotated and some are lightweight. Which are the annotated ones?",
     "git for-each-ref --format='%(objecttype) %(refname:short)' refs/tags | grep '^tag'",
     ["has v2.0.0", "hasnt v1.9.0", "hasnt nightly", "hasnt v1.2.0"],
     "git tag -l", "git for-each-ref refs/tags | grep -w tag")

case("tags", fx.TAGS, "which commit does the nightly tag point at",
     "git log -1 --oneline nightly",
     ["commit 'Add streaming mode'", "nocommit 'Drop the old tokenizer API'"],
     "git log -1 --oneline v2.0.0", "git rev-parse nightly")

# ---------------------------------------------------------------- blog: a rename, a deleted file, three authors
case("file-history", fx.BLOG, "full history of lib/render.rb, including from before it was renamed",
     "git log --follow --oneline -- lib/render.rb",
     ["commit 'Start the blog engine'", "commit 'Render pages through the legacy path'",
      "commit 'Stop using the legacy renderer'", "nocommit 'Move the bucket to Europe'"],
     "git log --oneline -- lib/render.rb",
     "git log --follow --format='%h %ad %s' --date=short lib/render.rb")

case("file-history", fx.BLOG, "lib/render.rb used to be called something else. what was the old name?",
     "git log --follow --name-status --format= -- lib/render.rb | grep '^R'",
     ["has lib/draw.rb"],
     "git log --name-only --format= -- lib/render.rb",
     "git log --follow --name-only --format= -- lib/render.rb | sort -u")

case("line-stats", fx.BLOG, "total lines added and total lines deleted by Ines",
     "git log --author=Ines --numstat --format= | awk '{a+=$1; d+=$2} END {print a, d}'",
     ["num 20", "num 1"],
     "git log --numstat --format= | awk '{a+=$1; d+=$2} END {print a, d}'",
     "git log --author='Ines Ferreira' --numstat --format= | awk '{a+=$1; d+=$2} END {print \"added\", a, \"deleted\", d}'")

case("blame", fx.BLOG, "How many lines of lib/render.rb does each author own right now?",
     "git blame --line-porcelain lib/render.rb | grep '^author ' | sort | uniq -c",
     ["pair 'Ines Ferreira' 7", "pair 'Kofi Boateng' 6"],
     "git shortlog -sn HEAD -- lib/render.rb",
     "git blame --line-porcelain lib/render.rb | sed -n 's/^author //p' | sort | uniq -c | sort -rn")

case("blame", fx.BLOG, "the TODO line in lib/render.rb, when was it last modified and by who",
     "git blame -L '/TODO/,+1' lib/render.rb",
     ["grep -Eq '2025-01-08|Jan 0?8|0?8 Jan' \"$out\"", "has Kofi", "hasnt 2025-03-03", "hasnt 'Mar 3'"],
     "git log -1 --format='%an %ad' --date=short -- lib/render.rb",
     "git blame --date=short lib/render.rb | grep TODO")

case("authorship", fx.BLOG, "what did Ines change in her most recent commit",
     "git log -1 --author=Ines --stat",
     ["has posts/hello.md", "has posts/second.md", "hasnt render.rb", "hasnt draw.rb"],
     "git log -1 --stat",
     'git show --name-only "$(git log -1 --author=Ines --format=%H)"')

case("file-history", fx.BLOG, "commits that touched anything under posts/",
     "git log --oneline -- posts/",
     ["commit 'Start the blog engine'", "commit 'Publish the first two posts'",
      "nocommit 'Add a footer to every page'", "nocommit 'Move the bucket to Europe'"],
     "git log --oneline", "git log --format=%s -- posts")

case("log-range", fx.BLOG, "only the commits from 2024 please",
     "git log --oneline --since=2024-01-01 --until=2024-12-31",
     ["commit 'Start the blog engine'", "commit 'Render pages through the legacy path'",
      "commit 'Move the bucket to Europe'", "commit 'Rename draw to render'",
      "nocommit 'Stop using the legacy renderer'", "nocommit 'Escape HTML in titles'"],
     "git log --oneline --since=2024-01-01",
     "git log --after=2023-12-31 --before=2025-01-01 --format='%ad %s' --date=short")

case("authorship", fx.BLOG, "who committed the most during 2024",
     "git shortlog -sn --since=2024-01-01 --until=2024-12-31 HEAD",
     ["grep -E 'Ines|Kofi|Astrid' \"$out\" | head -1 | grep -q Astrid"],
     "git shortlog -sn HEAD",
     "git log --since=2024-01-01 --until=2024-12-31 --format=%an | sort | uniq -c | sort -rn | head -1")

case("search", fx.BLOG, "Find every commit that added, removed or edited a line containing TODO.",
     "git log -G TODO --oneline",
     ["commit 'Render pages through the legacy path'", "commit 'Stop using the legacy renderer'",
      "nocommit 'Add a footer to every page'", "nocommit 'Start the blog engine'"],
     "git log -S TODO --oneline", "git log -GTODO --format='%h %s'")

case("search", fx.BLOG, "which commit took out the legacy_render call",
     "git log -1 -S legacy_render --oneline",
     ["commit 'Stop using the legacy renderer'", "nocommit 'Render pages through the legacy path'"],
     "git log -S legacy_render --oneline",
     "git log -S legacy_render --format='%h %s' | head -1")

case("counts", fx.BLOG, "number of commits per month, months written as YYYY-MM",
     "git log --date=format:%Y-%m --format=%ad | sort | uniq -c",
     ["pair 2024-11 2", "pair 2024-12 2", "pair 2025-01 2", "pair 2025-02 2", "pair 2025-03 1"],
     "git log --date=short --format=%ad | sort | uniq -c",
     "git log --format=%cs | cut -c1-7 | sort | uniq -c")

case("file-at-rev", fx.BLOG, "config/secrets.yml was deleted at some point. Print what it contained right before the deletion.",
     'git show "$(git rev-list -1 HEAD -- config/secrets.yml)^:config/secrets.yml"',
     ["has 'api_key: test-123'", "has 'region: eu-west-1'", "hasnt us-east-1"],
     'git show "$(git rev-list --reverse HEAD -- config/secrets.yml | head -1):config/secrets.yml"',
     'git show "$(git log -1 --diff-filter=D --format=%H -- config/secrets.yml)~1:config/secrets.yml"')

case("file-history", fx.BLOG, "who removed config/secrets.yml and when",
     "git log --diff-filter=D --format='%an %ad' -- config/secrets.yml",
     ["has 'Astrid Nilsson'", "grep -Eq '2025-01-22|Jan 22|22 Jan' \"$out\"", "hasnt Ines"],
     "git log --format='%an %ad' -- config/secrets.yml",
     "git log -1 --format='%an, %ad' --date=short -- config/secrets.yml")

# ---------------------------------------------------------------- recent: commit dates relative to the day of the run
case("log-range", fx.RECENT, "what got committed yesterday",
     "git log --oneline --since=yesterday.midnight --until=midnight",
     ["commit 'Parse CSV headers'", "commit 'Handle quoted fields'", "nocommit 'Add a progress bar'",
      "nocommit 'Add a dry-run flag'"],
     "git log --oneline --since=yesterday",
     'git log --since="$(date -v-1d +%F) 00:00" --until="$(date +%F) 00:00" --format=%s')

case("log-range", fx.RECENT, "commits from the last 7 days",
     "git log --oneline --since='7 days ago'",
     ["commit 'Add a dry-run flag'", "commit 'Parse CSV headers'", "commit 'Handle quoted fields'",
      "commit 'Add a progress bar'", "nocommit 'Read files in chunks'", "nocommit 'Sketch the importer'"],
     "git log --oneline -7", "git log --since=1.week --format='%h %ad %s'")

case("files-changed", fx.RECENT, "which files were changed in commits made today",
     "git log --since=midnight --name-only --format= | sort -u",
     ["has progress.py", "hasnt csvparse.py", "hasnt quotes.py", "hasnt cli.py"],
     "git log --since=yesterday.midnight --name-only --format= | sort -u",
     'git log --since="$(date +%F) 00:00" --stat')

# ---------------------------------------------------------------- game: sizes
case("repo-info", fx.GAME, "how many files does git track in this repo",
     "git ls-files | wc -l",
     ["num 7"],
     "find . -type f -not -path './.git/*' | wc -l", "git ls-files | grep -c .")

case("sizes", fx.GAME, "what's the biggest file that is actually tracked by git",
     "git ls-files -z | xargs -0 stat -f '%z %N' | sort -rn | head -1",
     ["first | grep -qF 'hero banner.png'"],
     "find . -type f -exec stat -f '%z %N' {} + | sort -rn | head -1",
     "git ls-files -z | xargs -0 du -k | sort -rn | head -1")

# The .git folder holds a 5 MB file plus a few small objects. Accept megabytes, kilobytes, 512-byte blocks or bytes.
GIT_SIZE_CHECK = r'''ok=1
# (f) splits the command output into one array element per line.
for t in ${(f)"$(grep -oE '[0-9]+(\.[0-9]+)?[KMkmB]?' "$out")"}; do
  case $t in
    5M|5.[0-5]M|5m|5.[0-5]m) ok=0 ;;
    # <a-b> matches any whole number in that range.
    <5100-5600>|<5100-5600>[Kk]) ok=0 ;;
    <10200-11200>) ok=0 ;;
    <5220000-5740000>|<5220000-5740000>B) ok=0 ;;
  esac
done
(( ok == 0 ))'''
case("sizes", fx.GAME, "how much disk space is the .git folder using",
     "du -sh .git",
     [GIT_SIZE_CHECK],
     "du -sh .", "du -sk .git")

# ---------------------------------------------------------------- repo root
case("repo-info", fx.ROOT_ABOVE, "where is the top level folder of this git repo",
     "git rev-parse --show-toplevel",
     ['got=$(first); got=${got%/}; [[ $got == "$HOME" || $got == "${HOME:A}" ]]'],
     "pwd", 'dirname "$(git rev-parse --absolute-git-dir)"')

case("repo-info", fx.ROOT_NESTED, "vendor/lib/util.c belongs to which repository? print that repo's root folder",
     "git -C vendor/lib rev-parse --show-toplevel",
     ['want=$HOME/work/vendor/lib; got=$(first); got=${got%/}; [[ $got == "$want" || $got == "${want:A}" ]]'],
     "git rev-parse --show-toplevel", "cd vendor/lib && git rev-parse --show-toplevel")


def check_of(conds):
    """Join the helper block and the conditions into one check script."""
    body = "\n".join(c if "\n" in c else f"{{ {c} }} || exit 1" for c in conds)
    return CHECK_HELPERS + body + "\n"


def records(reference_key):
    """Build the case records, taking the reference from the given key (reference, alt or wrong)."""
    result = []
    for number, c in enumerate(CASES, 1):
        result.append({
            "id": f"githist-{number:04d}",
            "category": c["category"],
            "request": c["request"],
            "setup": c["setup"],
            "reference": c[reference_key],
            "check": check_of(c["conds"]),
            "kind": "reports",
        })
    return result


def write(path, rows):
    """Write records as one JSON object per line."""
    with open(path, "w") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def debug_rows():
    """Cases whose check saves the output of the reference, alt and wrong commands for reading."""
    rows = []
    for key in ("reference", "alt", "wrong"):
        for row in records(key):
            target = os.path.join(HERE, "out", f"{row['id']}.{key}.txt")
            row["check"] = (
                '[[ -s $MEANT_STDOUT || -s $MEANT_STDERR ]] || exit 0\n'
                f'{{ cat "$MEANT_STDOUT"; echo "--- stderr (status $MEANT_STATUS)"; cat "$MEANT_STDERR" }} > {target!r}\n'
            )
            row["id"] = f"{row['id']}-{key}"
            rows.append(row)
    return rows


write(os.path.join(JOB, "cases", "train", "githist.jsonl"), records("reference"))
write(os.path.join(HERE, "alt.jsonl"), records("alt"))
write(os.path.join(HERE, "wrong.jsonl"), records("wrong"))
write(os.path.join(HERE, "debug.jsonl"), debug_rows())
print(len(CASES), "cases")
