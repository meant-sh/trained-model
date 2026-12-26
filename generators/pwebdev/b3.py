"""Batch 3: git status and diff, commits, fixing commits, branches, comparing branches."""
from common import *

EXP = 'mkdir -p "$HOME/.expected"\n'
CUR = lambda b: f"[[ \"$(git branch --show-current)\" == {b} ]]"
SUBJ = lambda s: f"[[ \"$(git log -1 --format=%s)\" == '{s}' ]]"
COUNT = lambda n: f"[[ $(git rev-list --count HEAD) -eq {n} ]]"


def side(branch, commits, back="main"):
    """Shell that makes a branch with commits [(file, text, subject, day)] and returns to back."""
    s = f"git switch -q -c '{branch}'\n"
    for f, t, m, d in commits:
        s += W(f, t) + f"git add '{f}'\n" + ci(m, d, add=None)
    return s + f"git switch -q '{back}'\n"


# 51
case("git-status", "what have I changed, and which files are new and not tracked yet?",
     notes() + "echo '// tweak' >> src/auth.js\n" + W("src/search.js", "export const search = () => [];\n"),
     "git status --short",
     chk("has src/auth.js", "has src/search.js", "hasnt src/store.js", "hasnt node_modules"),
     "reports", "git diff --name-only", "git status")

# 52
case("git-diff", "show my uncommitted changes to src/router.js only",
     blog() + "echo '// ROUTER-EDIT' >> src/router.js\necho '/* THEME-EDIT */' >> public/theme.css\n",
     "git diff src/router.js",
     chk("has ROUTER-EDIT", "hasnt THEME-EDIT"),
     "reports", "git diff", "git diff HEAD -- src/router.js")

# 53
case("git-diff", "whats staged right now? show the diff",
     shop() + "echo '// STAGED-CHANGE' >> src/cart.js\ngit add src/cart.js\necho '/* LOOSE-CHANGE */' >> public/styles.css\n",
     "git diff --staged",
     chk("has STAGED-CHANGE", "hasnt LOOSE-CHANGE"),
     "reports", "git diff", "git diff --cached")

# 54
case("git-compare", "just the names of the files that differ between main and feature/checkout",
     notes() + side("feature/checkout", [("src/store.js", "export const load = () => [];\n", "Simplify store", 4),
                                         ("src/checkout.js", "export const pay = () => true;\n", "Add checkout", 5)]),
     "git diff --name-only main feature/checkout",
     chk("has src/store.js", "has src/checkout.js", "hasnt src/auth.js", "! grep -q '^@@' \"$O\""),
     "reports", "git diff main feature/checkout", "git diff --name-status main feature/checkout")

# 55
case("git-commit", "commit only src/cart.js with the message Fix rounding in cart total. README is staged too but it is not ready, keep it out",
     shop() + "echo '// round to cents' >> src/cart.js\necho 'More soon.' >> README.md\ngit add README.md\n" + W("notes.md", "scratch\n"),
     "git commit -m 'Fix rounding in cart total' src/cart.js",
     chk(SUBJ("Fix rounding in cart total"), "[[ \"$(git show --name-only --format= HEAD)\" == src/cart.js ]]",
         "[[ \"$(git diff --cached --name-only)\" == README.md ]]", "[[ -z \"$(git diff --name-only)\" ]]", COUNT(4), "[[ -f notes.md ]]"),
     "changes", "git add src/cart.js && git commit -m 'Fix rounding in cart total'", "git commit --only src/cart.js -m 'Fix rounding in cart total'")

# 56
case("git-commit", "stage everything under src, new files too, and commit it as Add search page",
     blog() + W("src/search.js", "export const search = (q) => [];\n") + W("src/pages/results.js", "export const results = () => '';\n")
     + "echo \"import './search.js';\" >> src/main.js\necho 'Search is coming.' >> README.md\n",
     "git add src && git commit -m 'Add search page'",
     chk(SUBJ("Add search page"), "[[ \"$(git show --name-only --format= HEAD | sort)\" == $'src/main.js\\nsrc/pages/results.js\\nsrc/search.js' ]]",
         "[[ \"$(git status --porcelain)\" == ' M README.md' ]]"),
     "changes", "git commit -am 'Add search page'", "git add src/ && git commit -q -m \"Add search page\"")

# 57
case("git-commit", "Commit all my changes to tracked files with the message Update footer links. Do not add the new untracked files.",
     notes() + "echo '// footer' >> src/auth.js\necho 'footer { margin: 0; }' >> public/app.css\n" + W("scratch.md", "wip\n"),
     "git commit -am 'Update footer links'",
     chk(SUBJ("Update footer links"), "[[ \"$(git status --porcelain)\" == '?? scratch.md' ]]", COUNT(4)),
     "changes", "git add -A && git commit -m 'Update footer links'", "git add -u && git commit -m 'Update footer links'")

# 58
case("git-fix", "reword the last commit to say Fix login redirect. I have other things staged, those must stay out of it",
     shop() + "echo '// next feature' >> src/app.js\ngit add src/app.js\n" + EXP + "git rev-parse 'HEAD^{tree}' > \"$HOME/.expected/tree\"\n",
     "git commit --amend --only -m 'Fix login redirect'",
     chk(SUBJ("Fix login redirect"), "[[ \"$(git rev-parse 'HEAD^{tree}')\" == \"$(cat \"$HOME/.expected/tree\")\" ]]",
         "[[ \"$(git diff --cached --name-only)\" == src/app.js ]]", COUNT(3)),
     "changes", "git commit --amend -m 'Fix login redirect'", "git commit --amend -o -m \"Fix login redirect\"")

# 59
case("git-fix", "I forgot src/auth.js in my last commit. Put it into that commit and keep the message as it is",
     notes() + "echo '// AUTH-FIX' >> src/auth.js\necho '// STORE-WIP' >> src/store.js\n" + W("todo.txt", "later\n"),
     "git add src/auth.js && git commit --amend --no-edit",
     chk(SUBJ("Add header"), COUNT(3), "git show HEAD:src/auth.js | grep -q AUTH-FIX", "! git show HEAD:src/store.js | grep -q STORE-WIP",
         "[[ \"$(git status --porcelain | sort)\" == $' M src/store.js\\n?? todo.txt' ]]"),
     "changes", "git add -A && git commit --amend --no-edit", "git commit --amend --no-edit src/auth.js")

# 60
case("git-fix", "undo my last commit but keep the changes",
     blog() + W("src/posts.js", "export const list = () => ['hello-world', 'second-post'];\nexport const page = (n) => list().slice(n * 10);\n")
     + ci("Add pagination", 4) + W("draft.md", "draft post\n") + EXP + "git rev-parse HEAD~1 > \"$HOME/.expected/parent\"\n" + snap("src/posts.js", "draft.md"),
     "git reset --soft HEAD~1",
     chk("[[ \"$(git rev-parse HEAD)\" == \"$(cat \"$HOME/.expected/parent\")\" ]]", "sums", CUR("main")),
     "changes", "git reset --hard HEAD~1", "git reset HEAD~1")

# 61
case("git-fix", "throw away my last commit completely, I dont want its changes either",
     shop() + W("src/checkout2.js", "export const flow = 2;\n") + "echo '// uses checkout2' >> src/cart.js\n" + ci("Try new checkout flow", 4)
     + W("notes.md", "keep me\n") + EXP + "git rev-parse HEAD~1 > \"$HOME/.expected/parent\"\n" + snap("notes.md", ".env"),
     "git reset --hard HEAD~1",
     chk("[[ \"$(git rev-parse HEAD)\" == \"$(cat \"$HOME/.expected/parent\")\" ]]", "[[ ! -e src/checkout2.js ]]", "git diff --quiet HEAD", "sums", CUR("main")),
     "changes", "git reset --soft HEAD~1", "git reset --hard 'HEAD^'")

# 62
case("git-fix", "the top commit broke things. make a new commit that reverses it, without rewriting history",
     notes() + W("src/store.js", "export const load = () => JSON.parse(sessionStorage.notes || '[]');\n") + ci("Switch store to sessionStorage", 4)
     + W("ideas.txt", "untracked\n") + EXP + "git rev-parse HEAD > \"$HOME/.expected/old\"\n",
     "git revert --no-edit HEAD",
     chk(COUNT(5), "git diff --quiet HEAD HEAD~2", "[[ \"$(git rev-parse HEAD~1)\" == \"$(cat \"$HOME/.expected/old\")\" ]]", "[[ -f ideas.txt ]]"),
     "changes", "git reset --hard HEAD~1", "git revert HEAD --no-edit")

# 63
case("git-undo", "unstage config/settings.json but keep my edits to it",
     blog() + W("config/settings.json", '{\n  "title": "My Blog",\n  "perPage": 20\n}\n') + "echo '// more posts' >> src/posts.js\ngit add config/settings.json src/posts.js\n"
     + snap("config/settings.json", "src/posts.js"),
     "git restore --staged config/settings.json",
     chk("[[ \"$(git diff --cached --name-only)\" == src/posts.js ]]", "sums", "git diff --name-only | grep -qx config/settings.json"),
     "changes", "git checkout HEAD -- config/settings.json", "git reset -q HEAD -- config/settings.json")

# 64
case("git-undo", "discard my uncommitted edits to public/styles.css. everything else stays as it is",
     shop() + "echo '.oops { color: red; }' >> public/styles.css\necho '// keep this edit' >> src/app.js\n" + snap("src/app.js"),
     "git restore public/styles.css",
     chk("[[ \"$(git status --porcelain)\" == ' M src/app.js' ]]", "sums"),
     "changes", "git restore .", "git checkout -- public/styles.css")

# 65
case("git-branch", "create a branch called fix/nav-overflow and switch to it",
     notes() + "echo '// overflow fix in progress' >> src/header.js\n" + snap("src/header.js"),
     "git switch -c fix/nav-overflow",
     chk(CUR("fix/nav-overflow"), "[[ \"$(git rev-parse HEAD)\" == \"$(git rev-parse main)\" ]]", "sums"),
     "changes", "git branch fix/nav-overflow", "git checkout -b fix/nav-overflow")

# 66
case("git-branch", "Make a branch hotfix/csp starting at the tag v1.3.0, but stay on the branch I'm on.",
     shop() + "git tag v1.3.0 HEAD~1\necho '// wip' >> src/app.js\n" + snap("src/app.js"),
     "git branch hotfix/csp v1.3.0",
     chk("[[ \"$(git rev-parse hotfix/csp)\" == \"$(git rev-parse 'v1.3.0^{commit}')\" ]]", CUR("main"), "sums"),
     "changes", "git branch hotfix/csp", "git branch --no-track hotfix/csp v1.3.0")

# 67
case("git-branch", "typo in a branch name: rename feature/serch to feature/search (I am on main, not on that branch)",
     blog() + side("feature/serch", [("src/search.js", "export const s = 1;\n", "Add search stub", 4)])
     + side("feature/search-ui", [("src/search-ui.js", "export const ui = 1;\n", "Add search ui", 5)])
     + EXP + "git rev-parse feature/serch > \"$HOME/.expected/sha\"\n",
     "git branch -m feature/serch feature/search",
     chk("! git rev-parse -q --verify refs/heads/feature/serch", "[[ \"$(git rev-parse feature/search)\" == \"$(cat \"$HOME/.expected/sha\")\" ]]",
         CUR("main"), "git rev-parse -q --verify refs/heads/feature/search-ui"),
     "changes", "git branch -m feature/search", "git branch --move feature/serch feature/search")

# 68
case("git-branch", "delete my local branches that are already merged into main. not main itself obviously, and the unmerged ones have to survive",
     notes() + "git branch fix/typo HEAD~1\n" + side("feature/tags", [("src/tags.js", "export const tags = [];\n", "Add tags", 4)])
     + "git merge -q --ff-only feature/tags\n" + side("feature/sync", [("src/sync.js", "export const sync = 1;\n", "Add sync", 5)]),
     "git branch --merged main --format='%(refname:short)' | grep -vx main | xargs git branch -d",
     chk("! git rev-parse -q --verify refs/heads/feature/tags", "! git rev-parse -q --verify refs/heads/fix/typo",
         "git rev-parse -q --verify refs/heads/feature/sync", "git rev-parse -q --verify refs/heads/main", CUR("main")),
     "changes", "git branch | grep -v main | xargs git branch -D",
     "git for-each-ref --format='%(refname:short)' --merged main refs/heads | grep -vx main | xargs git branch -d")

# 69
case("git-branch", "delete branch experiment/old-router even though it was never merged",
     blog() + side("experiment/old-router", [("src/router-old.js", "export const r = 0;\n", "Old router idea", 4)])
     + side("experiment/old-router-2", [("src/router-old2.js", "export const r = 2;\n", "Second router idea", 5)]),
     "git branch -D experiment/old-router",
     chk("! git rev-parse -q --verify refs/heads/experiment/old-router", "git rev-parse -q --verify refs/heads/experiment/old-router-2", CUR("main")),
     "changes", "git branch -d experiment/old-router", "git branch -d --force experiment/old-router")

# 70
case("git-branch", "which branches have not been merged into main yet",
     shop() + side("fix/footer", [("public/footer.html", "<footer></footer>\n", "Add footer", 4)]) + "git merge -q --ff-only fix/footer\n"
     + side("feature/wishlist", [("src/wishlist.js", "export const w = [];\n", "Add wishlist", 5)])
     + side("feature/coupons", [("src/coupons.js", "export const c = [];\n", "Add coupons", 6)]),
     "git branch --no-merged main",
     chk("has feature/wishlist", "has feature/coupons", "hasnt fix/footer"),
     "reports", "git branch --merged main", "git branch --no-merged main --format='%(refname:short)'")

# 71
case("git-branch", "go back to the branch I was on before this one",
     notes() + "git branch feature/import\ngit switch -q -c feature/export\ngit switch -q main\n",
     "git switch -",
     chk(CUR("feature/export")),
     "changes", "git switch feature/import", "git checkout -")

# 72
case("git-branch", "list my local branches, most recently committed first",
     blog() + side("alpha-cleanup", [("a.txt", "a\n", "Cleanup", 5)]) + side("zeta-refactor", [("z.txt", "z\n", "Refactor", 9)])
     + side("mid-docs", [("m.txt", "m\n", "Docs", 7)]),
     "git branch --sort=-committerdate",
     chk("before zeta-refactor mid-docs", "before mid-docs alpha-cleanup", "before alpha-cleanup main"),
     "reports", "git branch", "git for-each-ref --sort=-committerdate --format='%(refname:short)' refs/heads")

# 73
case("git-compare", "how many commits is feature/payments ahead of main",
     shop() + side("feature/payments", [("src/pay.js", "export const pay = 1;\n", "Add payments", 4), ("src/pay.js", "export const pay = 2;\n", "Handle declines", 5),
                                        ("src/refund.js", "export const refund = 1;\n", "Add refunds", 6)])
     + "echo 'Docs.' >> README.md\n" + ci("Update readme", 7),
     "git rev-list --count main..feature/payments",
     chk("numis 3"),
     "reports", "git rev-list --count feature/payments", "git log --oneline main..feature/payments | wc -l")

# 74
case("git-compare", "show the commits on feature/dark-mode that main doesn't have, one line each",
     notes() + side("feature/dark-mode", [("public/dark.css", "body { background: #111; }\n", "Add dark palette", 4),
                                          ("src/toggle.js", "export const toggle = () => {};\n", "Add theme toggle", 5)])
     + "echo 'header { height: 56px; }' >> public/app.css\n" + ci("Fix header height", 6),
     "git log --oneline main..feature/dark-mode",
     chk("has 'Add dark palette'", "has 'Add theme toggle'", "hasnt 'Fix header height'", "hasnt 'Add header'", "hasnt 'Initial commit'"),
     "reports", "git log --oneline feature/dark-mode", "git log --format=%s feature/dark-mode --not main")

# 75
case("git-compare", "What did feature/i18n change since it branched off main? I want the diff, without whatever landed on main afterwards.",
     blog() + side("feature/i18n", [("src/i18n.js", "export const t = (k) => k; // I18N-LINE\n", "Add i18n helper", 4)])
     + "echo '/* MAIN-ONLY-LINE */' >> public/theme.css\n" + ci("Tune theme", 5),
     "git diff main...feature/i18n",
     chk("has I18N-LINE", "hasnt MAIN-ONLY-LINE"),
     "reports", "git diff main feature/i18n", "git diff \"$(git merge-base main feature/i18n)\" feature/i18n")
