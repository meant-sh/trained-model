"""Batch 4: stashes, tags, remotes, blame and history."""
from common import *
from b3 import side, EXP, CUR, SUBJ, COUNT

FIXED = lambda d: f"GIT_AUTHOR_DATE='{day(d)}' GIT_COMMITTER_DATE='{day(d)}' "
RGIT = lambda name: f"git --git-dir=\"$HOME/remotes/{name}.git\""
NSTASH = lambda n: f"[[ $(git stash list | wc -l) -eq {n} ]]"


def remote(name, push="main"):
    """Shell that makes a local bare repo, adds it as a remote and optionally pushes a branch."""
    s = f"mkdir -p \"$HOME/remotes\"\ngit init -q --bare -b main \"$HOME/remotes/{name}.git\"\ngit remote add {name} \"$HOME/remotes/{name}.git\"\n"
    return s + (f"git push -q {name} {push}\n" if push else "")


def stash(msg, d):
    return FIXED(d) + f"git stash push -q -m '{msg}'\n"


# 76
case("git-stash", "stash my changes with the note wip navbar",
     notes() + "echo '// navbar wip' >> src/header.js\n" + W("draft.txt", "untracked draft\n"),
     "git stash push -m 'wip navbar'",
     chk("git stash list | grep -q 'wip navbar'", NSTASH(1), "git diff --quiet HEAD", "[[ -f draft.txt ]]"),
     "changes", "git stash", "git stash -m \"wip navbar\"")

# 77
case("git-stash", "stash everything, the new untracked files as well",
     shop() + "echo '// coupon hook' >> src/cart.js\n" + W("src/coupon.js", "export const coupon = 'SAVE10';\n"),
     "git stash -u",
     chk("[[ ! -e src/coupon.js ]]", "git diff --quiet HEAD", NSTASH(1), "[[ -f .env && -f dist/bundle.js && -f node_modules/leftpad/index.js ]]",
         "git show --name-only --format= 'stash@{0}^3' | grep -qx src/coupon.js"),
     "changes", "git stash", "git stash push --include-untracked")

# 78
case("git-stash", "stash only src/header.js, my other edits should stay where they are",
     notes() + "echo '// header experiment' >> src/header.js\necho '// store fix, keep' >> src/store.js\n" + snap("src/store.js"),
     "git stash push src/header.js",
     chk("[[ \"$(git status --porcelain)\" == ' M src/store.js' ]]", "sums", NSTASH(1)),
     "changes", "git stash", "git stash push -- src/header.js")

# 79
case("git-stash", "bring back my latest stash and drop it from the stash list",
     blog() + "echo '// OLDER' >> src/posts.js\n" + stash("older idea", 4) + "echo '/* NEWER */' >> public/theme.css\n" + stash("newer idea", 5),
     "git stash pop",
     chk(NSTASH(1), "grep -q NEWER public/theme.css", "git stash list | grep -q 'older idea'", "! grep -q OLDER src/posts.js"),
     "changes", "git stash apply", "git stash apply && git stash drop")

# 80
case("git-stash", "apply the stash I named old layout but keep it in the stash list. It is not the newest stash.",
     shop() + "echo '// OLD-LAYOUT' >> src/app.js\n" + stash("old layout", 4) + "echo '/* GRID-TRY */' >> public/styles.css\n" + stash("grid experiment", 5),
     "git stash apply \"$(git stash list | grep 'old layout' | cut -d: -f1)\"",
     chk("grep -q OLD-LAYOUT src/app.js", "! grep -q GRID-TRY public/styles.css", NSTASH(2)),
     "changes", "git stash apply", "git stash apply 'stash@{1}'")

# 81
case("git-stash", "what do I have stashed",
     notes() + "echo '// form' >> src/auth.js\n" + stash("login form wip", 4) + "echo 'header { position: sticky; }' >> public/app.css\n" + stash("try sticky header", 5),
     "git stash list",
     chk("has 'login form wip'", "has 'try sticky header'"),
     "reports", "git stash show", "git --no-pager stash list")

# 82
case("git-stash", "show the full diff of my most recent stash, not just the file summary",
     blog() + "echo '// STASHED-ROUTE-CHANGE' >> src/router.js\n" + stash("route change", 4) + "echo '// LIVE-EDIT' >> src/main.js\n",
     "git stash show -p",
     chk("has STASHED-ROUTE-CHANGE", "hasnt LIVE-EDIT"),
     "reports", "git stash show", "git stash show -p 'stash@{0}'")

# 83
case("git-tag", "tag the current commit as v0.9.0 with the message Beta release",
     shop() + "git tag v0.8.0 HEAD~1\n",
     "git tag -a v0.9.0 -m 'Beta release'",
     chk("[[ \"$(git cat-file -t v0.9.0)\" == tag ]]", "[[ \"$(git rev-parse 'v0.9.0^{commit}')\" == \"$(git rev-parse HEAD)\" ]]",
         "git tag -l --format='%(contents:subject)' v0.9.0 | grep -qx 'Beta release'", "git rev-parse -q --verify refs/tags/v0.8.0"),
     "changes", "git tag v0.9.0", "git tag -m \"Beta release\" v0.9.0")

# 84
case("git-tag", "put a tag v1.1.1 on the commit whose message is Fix cache header. That one is a few commits back, it is not HEAD",
     notes() + "echo '// cache: no-store' >> src/store.js\n" + ci("Fix cache header", 4) + W("src/offline.js", "export const banner = 1;\n")
     + ci("Add offline banner", 5) + "echo 'Deps bumped.' >> README.md\n" + ci("Bump deps", 6),
     "git tag v1.1.1 \"$(git log -1 --format=%H --grep='Fix cache header')\"",
     chk("[[ \"$(git log -1 --format=%s v1.1.1)\" == 'Fix cache header' ]]", SUBJ("Bump deps")),
     "changes", "git tag v1.1.1", "git tag v1.1.1 ':/Fix cache header'")

# 85
case("git-tag", "list the tags, highest version number first",
     blog() + "git tag v1.2.0 HEAD~2\ngit tag v1.10.0 HEAD\ngit tag v1.9.0 HEAD~1\n",
     "git tag --sort=-v:refname",
     chk("before v1.10.0 v1.9.0", "before v1.9.0 v1.2.0"),
     "reports", "git tag | sort -r", "git tag -l --sort=-version:refname")

# 86
case("git-tag", "delete my local tag v2.0.0-rc1. leave the copy on origin",
     shop() + remote("origin") + "git tag v2.0.0-rc1 HEAD~2\ngit tag v2.0.0-rc10 HEAD~1\ngit tag v2.0.0 HEAD\ngit push -q origin --tags\n",
     "git tag -d v2.0.0-rc1",
     chk("! git rev-parse -q --verify refs/tags/v2.0.0-rc1", "git rev-parse -q --verify refs/tags/v2.0.0-rc10", "git rev-parse -q --verify refs/tags/v2.0.0",
         RGIT("origin") + " rev-parse -q --verify refs/tags/v2.0.0-rc1"),
     "changes", "git push origin --delete v2.0.0-rc1", "git tag --delete v2.0.0-rc1")

# 87
case("git-tag", "push the tag v3.1.0 to origin. Only that tag, no other tags and no branches",
     notes() + remote("origin") + "echo '// unpushed work' >> src/store.js\n" + ci("Unpushed store work", 4)
     + "git tag v3.1.0 HEAD~1\ngit tag v3.2.0-beta HEAD\n" + EXP + RGIT("origin") + " rev-parse main > \"$HOME/.expected/rmain\"\n",
     "git push origin v3.1.0",
     chk(RGIT("origin") + " rev-parse -q --verify refs/tags/v3.1.0", "! " + RGIT("origin") + " rev-parse -q --verify refs/tags/v3.2.0-beta",
         "[[ \"$(" + RGIT("origin") + " rev-parse main)\" == \"$(cat \"$HOME/.expected/rmain\")\" ]]"),
     "changes", "git push origin --tags", "git push origin refs/tags/v3.1.0")

# 88
case("git-history", "what went into v1.5.0 since v1.4.0? just the commit subjects",
     blog() + "git tag v1.4.0\n" + W("public/feed.xml", "<rss/>\n") + ci("Add rss feed", 4) + "echo '<!-- dates -->' >> public/feed.xml\n" + ci("Fix feed dates", 5)
     + "git tag v1.5.0\n" + W("src/comments.js", "export const comments = [];\n") + ci("Start comments", 6),
     "git log --format=%s v1.4.0..v1.5.0",
     chk("has 'Add rss feed'", "has 'Fix feed dates'", "hasnt 'Add theme'", "hasnt 'Start comments'", "hasnt 'Initial commit'"),
     "reports", "git log --oneline v1.5.0", "git log --oneline v1.4.0..v1.5.0")

# 89
case("git-remote", "show my remotes and where each one points",
     shop() + remote("origin") + remote("upstream", push=None),
     "git remote -v",
     chk("has remotes/origin.git", "has remotes/upstream.git"),
     "reports", "git remote", "git config --get-regexp '^remote\\..*\\.url$'")

# 90
case("git-remote", "add a remote named staging at ~/remotes/staging.git",
     notes() + remote("origin") + "git init -q --bare -b main \"$HOME/remotes/staging.git\"\n",
     "git remote add staging ~/remotes/staging.git",
     chk("[[ \"$(git remote get-url staging)\" == \"$HOME/remotes/staging.git\" ]]", "[[ \"$(git remote get-url origin)\" == \"$HOME/remotes/origin.git\" ]]"),
     "changes", "git remote set-url origin ~/remotes/staging.git", "git remote add staging \"$HOME/remotes/staging.git\"")

# 91
case("git-remote", "origin moved. point it at ~/remotes/newhome.git from now on",
     blog() + remote("origin") + remote("upstream", push=None) + "git init -q --bare -b main \"$HOME/remotes/newhome.git\"\n",
     "git remote set-url origin ~/remotes/newhome.git",
     chk("[[ \"$(git remote get-url origin)\" == \"$HOME/remotes/newhome.git\" ]]", "[[ \"$(git remote get-url upstream)\" == \"$HOME/remotes/upstream.git\" ]]",
         "[[ $(git remote | wc -l) -eq 2 ]]"),
     "changes", "git remote add newhome ~/remotes/newhome.git", "git config remote.origin.url \"$HOME/remotes/newhome.git\"")

# 92
case("git-remote", "rename the remote upstream to vendor",
     shop() + remote("origin") + remote("upstream"),
     "git remote rename upstream vendor",
     chk("[[ \"$(git remote | sort | tr '\\n' ' ')\" == 'origin vendor ' ]]", "[[ \"$(git remote get-url vendor)\" == \"$HOME/remotes/upstream.git\" ]]"),
     "changes", "git remote remove upstream", "git remote add vendor \"$(git remote get-url upstream)\" && git remote remove upstream")

# 93
case("git-remote", "push my branch feature/signup to origin and make it track the remote branch",
     notes() + remote("origin") + "git switch -q -c feature/signup\n" + W("src/signup.js", "export const signup = () => {};\n") + ci("Add signup form", 4),
     "git push -u origin feature/signup",
     chk("[[ \"$(" + RGIT("origin") + " rev-parse feature/signup)\" == \"$(git rev-parse feature/signup)\" ]]",
         "[[ \"$(git rev-parse --abbrev-ref 'feature/signup@{u}')\" == origin/feature/signup ]]"),
     "changes", "git push origin feature/signup", "git push --set-upstream origin feature/signup")

# 94
case("git-remote", "get the new commits from main on the upstream remote and rebase my local main on top of them, no merge commit please",
     blog() + remote("upstream") + W("src/tags.js", "export const tags = [];\n") + ci("Add tags upstream", 4) + "echo '// sorted' >> src/tags.js\n" + ci("Sort tags upstream", 5)
     + "git push -q upstream main\ngit reset -q --hard HEAD~2\ngit update-ref refs/remotes/upstream/main HEAD\n"
     + "echo 'Local note.' >> README.md\n" + ci("Local tweak", 8) + W("scratch.txt", "untracked\n"),
     "git pull --rebase upstream main",
     chk("git merge-base --is-ancestor \"$(" + RGIT("upstream") + " rev-parse main)\" HEAD", SUBJ("Local tweak"),
         "[[ $(git rev-list --count --merges HEAD) -eq 0 ]]", COUNT(6), "[[ -f scratch.txt ]]"),
     "changes", "git pull --no-rebase --no-edit upstream main", "git fetch upstream && git rebase upstream/main")

# 95
case("git-remote", "delete the branch old/landing on origin, but I want to keep my local copy of it",
     shop() + remote("origin") + side("old/landing", [("public/landing-old.html", "<h1>Old</h1>\n", "Old landing page", 4)]) + "git push -q origin old/landing\n",
     "git push origin --delete old/landing",
     chk("! " + RGIT("origin") + " rev-parse -q --verify refs/heads/old/landing", "git rev-parse -q --verify refs/heads/old/landing",
         RGIT("origin") + " rev-parse -q --verify refs/heads/main"),
     "changes", "git branch -D old/landing", "git push origin :old/landing")

# 96
R = [f"const route{i} = '/page-{i}';\n" for i in range(1, 15)]
R2 = list(R); R2[11] = "const route12 = '/pricing';\n"
R3 = list(R2); R3[2] = "const route3 = '/about';\n"
case("git-blame", "who last changed line 12 of src/router.js",
     "set -e\n" + INIT + W("src/router.js", "".join(R)) + ci("Add routes", 2, author="Marco Rossi") + W("src/router.js", "".join(R2))
     + ci("Point route 12 at pricing", 4, author="Priya Shah") + W("src/router.js", "".join(R3)) + ci("Rename about route", 5, author="Marco Rossi"),
     "git blame -L 12,12 src/router.js",
     chk("has Priya", "hasnt Marco"),
     "reports", "git log -1 --format=%an -- src/router.js", "git blame -L 12,+1 src/router.js")

# 97
case("git-blame", "who wrote the MAX_RETRIES line in src/config.js",
     "set -e\n" + INIT + W("src/config.js", "export const TIMEOUT = 3000;\nexport const BASE = '/api';\n") + ci("Add config", 2, author="Dana Kim")
     + W("src/config.js", "export const TIMEOUT = 3000;\nexport const BASE = '/api';\nexport const MAX_RETRIES = 5;\n") + ci("Add retry limit", 3, author="Lukas Weber")
     + W("src/config.js", "export const TIMEOUT = 8000;\nexport const BASE = '/api';\nexport const MAX_RETRIES = 5;\n") + ci("Raise timeout", 4, author="Dana Kim"),
     "git blame src/config.js | grep 'MAX_RETRIES'",
     chk("has Lukas", "hasnt Dana"),
     "reports", "git log -1 --format=%an -- src/config.js", "git blame -L '/MAX_RETRIES/,+1' src/config.js")

# 98
case("git-history", "which commit first added the string legacyCheckout to the code",
     shop() + W("src/checkout.js", "// checkout\nexport const checkout = () => 'new';\n") + ci("Add checkout module", 4)
     + W("src/checkout.js", "// checkout\nexport const checkout = () => 'new';\nexport const legacyCheckout = () => 'old';\n") + ci("Add legacy checkout path", 5)
     + W("src/checkout.js", "// checkout flows\nexport const checkout = () => 'new';\nexport const legacyCheckout = () => 'old';\n") + ci("Tidy checkout comments", 6)
     + W("src/checkout.js", "// checkout flows\nexport const checkout = () => 'new';\n") + ci("Drop legacy checkout", 7),
     "git log -S 'legacyCheckout' --oneline --reverse | head -n 1",
     chk("has 'Add legacy checkout path'", "hasnt 'Drop legacy checkout'", "hasnt Tidy", "hasnt 'Add checkout module'"),
     "reports", "git log -S legacyCheckout --oneline", "git log -S legacyCheckout --reverse --format='%h %s' | head -1")

# 99
case("git-history", "list the commits that touched public/index.html, one line each",
     blog() + "echo '<meta name=\"description\" content=\"blog\">' >> public/index.html\n" + ci("Add meta tags", 4)
     + "echo '// faster' >> src/router.js\n" + ci("Speed up router", 5),
     "git log --oneline -- public/index.html",
     chk("has 'Add theme'", "has 'Add meta tags'", "hasnt 'Speed up router'", "hasnt 'Initial commit'"),
     "reports", "git log --oneline", "git log --format='%h %s' public/index.html")

# 100
case("git-history", "history of src/components/header.js, one line per commit, including from before the file was moved there",
     notes() + "mkdir -p src/components\ngit mv src/header.js src/components/header.js\n" + ci("Move header into components", 4)
     + "echo \"export const logo = '<img src=logo.svg>';\" >> src/components/header.js\n" + ci("Add logo to header", 5),
     "git log --oneline --follow -- src/components/header.js",
     chk("has 'Add logo to header'", "has 'Move header into components'", "has 'Add header'", "hasnt 'Add auth and store'"),
     "reports", "git log --oneline -- src/components/header.js", "git log --follow --format=%s src/components/header.js")
