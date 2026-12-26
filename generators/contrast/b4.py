"""Batch 4: git staged and unstaged, local and remote branches, soft and hard undo."""
from lib import *

REMOTE = '''mkdir -p "$HOME/remotes"
git init -q --bare -b main "$HOME/remotes/origin.git"
git remote add origin "$HOME/remotes/origin.git"
git push -q -u origin main
'''
BARE = 'git --git-dir="$HOME/remotes/origin.git"'

# --- staged versus unstaged versus both ---
C("git-staged-unstaged", "show the diff of what I've staged",
GIT + r'''echo 'rate = 5' > billing.py; echo 'title = 1' > report.py
git add . && c 02 "Initial"
echo 'staged_tax_rate = 7' >> billing.py; git add billing.py
echo 'unstaged_footer = 1' >> report.py
''',
"git diff --staged",
yes("staged_tax_rate") + no("unstaged_footer") + '[[ "$(git diff --cached --name-only)" == billing.py && "$(git diff --name-only)" == report.py ]] || exit 1\n',
"reports", wrong="git diff", alt="git diff --cached")

C("git-staged-unstaged", "show my changes that are not staged yet",
GIT + r'''echo 'let items = []' > cart.js; echo 'let total = 0' > checkout.js
git add . && c 02 "Initial"
echo 'let staged_coupon = null' >> cart.js; git add cart.js
echo 'let unstaged_shipping = 4' >> checkout.js
''',
"git diff",
yes("unstaged_shipping") + no("staged_coupon") + '[[ "$(git diff --cached --name-only)" == cart.js && "$(git diff --name-only)" == checkout.js ]] || exit 1\n',
"reports", wrong="git diff --staged", alt="git diff -- .")

C("git-staged-unstaged", "Show all my uncommitted changes, staged and unstaged together, as one diff.",
GIT + r'''echo 'host: a' > server.yml; echo 'level: info' > logging.yml
git add . && c 02 "Initial"
echo 'staged_port: 8443' >> server.yml; git add server.yml
echo 'unstaged_level: debug' >> logging.yml
''',
"git diff HEAD",
yes("staged_port", "unstaged_level") + '[[ "$(git diff --cached --name-only)" == server.yml && "$(git diff --name-only)" == logging.yml ]] || exit 1\n',
"reports", wrong="git diff", alt="git diff --staged; git diff")

C("git-staged-unstaged", "unstage parser.py but keep my edits to it",
GIT + r'''echo 'def parse(): pass' > parser.py; echo 'def lex(): pass' > lexer.py
git add . && c 02 "Initial"
echo 'def new_parse(): pass' >> parser.py; echo 'def new_lex(): pass' >> lexer.py
git add parser.py lexer.py
''',
"git restore --staged parser.py",
'git diff --cached --quiet -- parser.py || exit 1\ngrep -q new_parse parser.py || exit 1\n[[ "$(git diff --cached --name-only)" == lexer.py ]] || exit 1\ngrep -q new_lex lexer.py || exit 1\n',
"changes", wrong="git restore --staged --worktree parser.py", alt="git reset -q HEAD -- parser.py")

C("git-staged-unstaged", "throw away my unstaged edits to styles.css. whatever I already staged for that file should stay staged",
GIT + r'''echo 'a{}' > styles.css; echo 'main{}' > layout.css
git add . && c 02 "Initial"
echo '.staged-rule{}' >> styles.css; git add styles.css
echo '.scratch-rule{}' >> styles.css
echo '.layout-wip{}' >> layout.css
''',
"git restore styles.css",
'! grep -q scratch-rule styles.css || exit 1\ngrep -q staged-rule styles.css || exit 1\ngit diff --quiet -- styles.css || exit 1\n! git diff --cached --quiet -- styles.css || exit 1\ngrep -q layout-wip layout.css || exit 1\n',
"changes", wrong="git restore --staged --worktree styles.css", alt="git checkout -- styles.css")

C("git-staged-unstaged", "discard every change to router.js, the staged part and the unstaged part, so it is back to the last commit",
GIT + r'''echo 'route("/")' > router.js; echo 'start()' > app.js
git add . && c 02 "Initial"
echo 'route("/staged")' >> router.js; git add router.js
echo 'route("/unstaged")' >> router.js
echo 'debug()' >> app.js
''',
"git restore --staged --worktree router.js",
'git diff HEAD --quiet -- router.js || exit 1\n[[ "$(cat router.js)" == \'route("/")\' ]] || exit 1\ngrep -q debug app.js || exit 1\n',
"changes", wrong="git restore router.js", alt="git checkout HEAD -- router.js")

C("git-staged-unstaged", "names of the files I have staged",
GIT + r'''echo 1 > invoice.rb; echo 1 > mailer.rb
git add . && c 02 "Initial"
echo 2 >> invoice.rb; echo 1 > "new helper.rb"; git add invoice.rb "new helper.rb"
echo 2 >> mailer.rb; echo 1 > scratch.rb
''',
"git diff --name-only --cached",
yes("invoice.rb", "new helper.rb") + no("mailer.rb", "scratch.rb"),
"reports", wrong="git diff --name-only", alt="git diff --staged --name-status")

C("git-staged-unstaged", "which tracked files have modifications that aren't staged?",
GIT + r'''echo 1 > models.py; echo 1 > "views admin.py"; echo 1 > urls.py
git add . && c 02 "Initial"
echo 2 >> models.py; echo 2 >> "views admin.py"
echo 2 >> urls.py; git add urls.py
echo 1 > junk.py
''',
"git diff --name-only",
yes("models.py", "views admin.py") + no("urls.py", "junk.py"),
"reports", wrong="git diff --name-only --cached", alt="git ls-files -m")

# --- local branch versus the remote's branch ---
C("git-local-vs-remote", "delete my local branch old-experiment, it's fully merged. the one on origin should stay",
GIT + r'''echo 1 > a.txt; git add . && c 02 "Initial"
''' + REMOTE + r'''git branch old-experiment; git branch old-experiment-2
git push -q origin old-experiment
''',
"git branch -d old-experiment",
'! git show-ref --verify --quiet refs/heads/old-experiment || exit 1\ngit show-ref --verify --quiet refs/heads/old-experiment-2 || exit 1\n' + BARE + ' show-ref --verify --quiet refs/heads/old-experiment || exit 1\n[[ "$(git branch --show-current)" == main ]] || exit 1\n',
"changes", wrong="git push origin --delete old-experiment", alt="git branch --delete old-experiment")

C("git-local-vs-remote", "Delete the hotfix-login branch on origin, but keep my local copy of the branch.",
GIT + r'''echo 1 > a.txt; git add . && c 02 "Initial"
''' + REMOTE + r'''git branch hotfix-login; git branch hotfix-logout
git push -q origin hotfix-login hotfix-logout
''',
"git push origin --delete hotfix-login",
'! ' + BARE + ' show-ref --verify --quiet refs/heads/hotfix-login || exit 1\n' + BARE + ' show-ref --verify --quiet refs/heads/hotfix-logout || exit 1\n' + BARE + ' show-ref --verify --quiet refs/heads/main || exit 1\ngit show-ref --verify --quiet refs/heads/hotfix-login || exit 1\n',
"changes", wrong="git branch -D hotfix-login", alt="git push origin :hotfix-login")

C("git-local-vs-remote", "list the branches that exist on the remote",
GIT + r'''echo 1 > a.txt; git add . && c 02 "Initial"
''' + REMOTE + r'''git branch release-2.1; git push -q origin release-2.1; git branch -q -D release-2.1
git branch local-only-wip
''',
"git branch -r",
yes("release-2.1", "main") + no("local-only-wip"),
"reports", wrong="git branch", alt="git ls-remote --heads origin")

C("git-local-vs-remote", "show only my local branches, none of the remote ones",
GIT + r'''echo 1 > a.txt; git add . && c 02 "Initial"
''' + REMOTE + r'''git branch staging-env; git push -q origin staging-env; git branch -q -D staging-env
git branch feature-search; git branch bugfix-nav
''',
"git branch",
yes("feature-search", "bugfix-nav", "main") + no("staging-env", "origin"),
"reports", wrong="git branch -a", alt="git for-each-ref --format='%(refname:short)' refs/heads")

C("git-local-vs-remote", "which commits do I have on main that aren't on origin/main yet",
GIT + r'''echo 1 > a.txt; git add . && c 02 "Initial"
''' + REMOTE + r'''echo d > docs.md; git add . && c 03 "Update docs on the server"
git push -q origin main; git reset -q --hard HEAD~1
echo c > cache.py; git add . && c 04 "Add cache layer"
echo s >> cache.py; git add . && c 05 "Tune cache size"
''',
"git log --oneline origin/main..main",
yes("Add cache layer", "Tune cache size") + no("Update docs on the server", "Initial"),
"reports", wrong="git log --oneline main..origin/main", alt="git cherry -v origin/main main")

C("git-local-vs-remote", "what commits are on origin/develop that my local develop doesn't have? I already fetched",
GIT + r'''echo 1 > a.txt; git add . && c 02 "Initial"
''' + REMOTE + r'''git checkout -q -b develop
echo e > export.py; git add . && c 03 "Add CSV export"
echo h >> export.py; git add . && c 04 "Fix export header"
git push -q -u origin develop; git reset -q --hard HEAD~2
echo w > spike.py; git add . && c 05 "Try a wip spike"
''',
"git log --oneline develop..origin/develop",
yes("Add CSV export", "Fix export header") + no("Try a wip spike", "Initial"),
"reports", wrong="git log --oneline origin/develop..develop", alt="git log --format=%s origin/develop ^develop")

# --- soft versus hard undo ---
C("git-undo", "undo my last commit but keep its changes staged",
GIT + r'''echo '# notes' > notes.md; git add . && c 02 "Initial"
echo '<form>' > payment.html; git add . && c 03 "Add payment form"
echo 'wip thought' >> notes.md
''',
"git reset --soft HEAD~1",
'[[ "$(git log -1 --format=%s)" == Initial ]] || exit 1\n[[ "$(git diff --cached --name-only)" == payment.html ]] || exit 1\n[[ "$(cat payment.html)" == "<form>" ]] || exit 1\ngrep -q "wip thought" notes.md || exit 1\n',
"changes", wrong="git reset --hard HEAD~1", alt="git reset --soft 'HEAD^'")

C("git-undo", "Remove the last commit and discard its changes completely, I do not want them anymore.",
GIT + r'''echo 'home' > index.html; git add . && c 02 "Initial"
echo 'track()' > tracker.js; echo 'home + pixel' > index.html; git add . && c 03 "Add tracking pixel"
echo 'later' > ideas.txt
''',
"git reset --hard HEAD~1",
'[[ "$(git log -1 --format=%s)" == Initial ]] || exit 1\n[[ ! -e tracker.js && "$(cat index.html)" == home ]] || exit 1\n[[ -z "$(git status --porcelain --untracked-files=no)" ]] || exit 1\n[[ "$(cat ideas.txt)" == later ]] || exit 1\n',
"changes", wrong="git reset --soft HEAD~1", alt="git reset --hard 'HEAD^'")

C("git-undo", "undo the last two commits and leave their changes in my working tree, unstaged",
GIT + r'''echo 'body{}' > base.css; git add . && c 02 "Initial"
echo '.sidebar{}' > sidebar.css; git add . && c 03 "Add sidebar"
echo '.footer{}' > footer.css; git add . && c 04 "Add footer"
''',
"git reset HEAD~2",
'[[ "$(git log -1 --format=%s)" == Initial ]] || exit 1\ngit diff --cached --quiet || exit 1\n[[ "$(cat sidebar.css)" == ".sidebar{}" && "$(cat footer.css)" == ".footer{}" ]] || exit 1\n',
"changes", wrong="git reset --soft HEAD~2", alt="git reset --mixed 'HEAD~2'")
