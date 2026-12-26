"""Batch 4: git."""
from common import E, GIT, HEAD, case, chk

REMOTE = 'R="$HOME/remotes/origin.git"; '

CASES = [
    case("git", "undo last commit", E + GIT + r'''
print 'v1' > app.js; print 'readme' > README.md; git add -A; ci 01 "initial"
print 'v2 with feature' > app.js; git add -A; ci 02 "add feature"
git rev-parse HEAD~1 > "$HOME/.expected/parent"
print 'unsaved idea' >> README.md
''',
         "git reset --soft HEAD~1",
         chk('[[ "$(git rev-parse HEAD)" == "$(<$HOME/.expected/parent)" ]]', "[[ \"$(<app.js)\" == 'v2 with feature' ]]",
             "grep -q 'unsaved idea' README.md", '[[ "$(git branch --show-current)" == main ]]'),
         "changes", "git reset --hard HEAD~1", "git reset HEAD~1"),

    case("git", "what branch am i on", GIT + r'''
print a > a.txt; git add -A; ci 01 "initial"
git branch api-cleanup; git switch -q -c payments-v2
print b > b.txt; git add -A; ci 02 "start payments"
''',
         "git branch --show-current",
         chk("has payments-v2", "hasnt api-cleanup || has '* payments-v2'"),
         "reports", "git branch | head -1", "git status"),

    case("git", "new branch called hotfix", GIT + r'''
print a > server.js; git add -A; ci 01 "initial"
print b >> server.js; git add -A; ci 02 "add route"
print 'half written fix' >> server.js
''' + HEAD,
         "git switch -c hotfix",
         chk('[[ "$(git rev-parse -q --verify refs/heads/hotfix)" == $H ]]', '[[ "$(git rev-parse main)" == $H ]]',
             "grep -q 'half written fix' server.js"),
         "changes", "git tag hotfix", "git branch hotfix"),

    case("git", "discard changes to index.html", GIT + r'''
print '<h1>v1</h1>' > index.html; print 'body{}' > style.css; git add -A; ci 01 "initial"
print '<h1>broken' > index.html; print 'body{color:red} /* wip */' > style.css; print n > notes.txt
''' + HEAD,
         "git restore index.html",
         chk("[[ \"$(<index.html)\" == '<h1>v1</h1>' ]]", "grep -q wip style.css", "[[ -f notes.txt ]]",
             '[[ "$(git rev-parse HEAD)" == $H ]]'),
         "changes", "git checkout .", "git checkout -- index.html"),

    case("git", "unstage secrets.env, keep the file", GIT + r'''
print 'x = 1' > app.py; git add -A; ci 01 "initial"
print 'x = 2' > app.py; print 'TOKEN=abc' > secrets.env; git add -A
''' + HEAD,
         "git restore --staged secrets.env",
         chk('[[ -z "$(git diff --cached --name-only -- secrets.env)" ]]', "[[ \"$(<secrets.env)\" == 'TOKEN=abc' ]]",
             "git diff --cached --name-only | grep -qx app.py", '[[ "$(git rev-parse HEAD)" == $H ]]'),
         "changes", "git rm -f secrets.env", "git reset -q HEAD secrets.env"),

    case("git", "commit everything, message \"fix typo\"", GIT + r'''
print 'debug.log' > .gitignore; print 'teh quick fox' > story.txt; git add -A; ci 01 "initial"
print 'the quick fox' > story.txt; print 'chapter 2' > new.txt; print noise > debug.log
''' + HEAD,
         'git add -A && git commit -m "fix typo"',
         chk('[[ "$(git log -1 --format=%s)" == "fix typo" ]]', '[[ "$(git rev-parse HEAD~1)" == $H ]]',
             '[[ -z "$(git status --porcelain)" ]]', "git ls-files | grep -qx new.txt",
             "! git ls-files | grep -q debug.log", "[[ -f debug.log ]]"),
         "changes", 'git commit -am "fix typo"', "git add . && git commit -m 'fix typo'"),

    case("git", "who last changed utils.py", GIT + r'''
print 'def a(): pass' > utils.py; git add -A
GIT_AUTHOR_NAME='Lee Wong' GIT_AUTHOR_DATE="2024-03-01T09:00:00" GIT_COMMITTER_DATE="2024-03-01T09:00:00" git commit -q -m "add utils"
print 'def b(): pass' >> utils.py; git add -A
GIT_AUTHOR_NAME='Priya Shah' GIT_AUTHOR_DATE="2024-03-02T09:00:00" GIT_COMMITTER_DATE="2024-03-02T09:00:00" git commit -q -m "add b helper"
print 'print(1)' > main.py; git add -A
GIT_AUTHOR_NAME='Omar Diaz' GIT_AUTHOR_DATE="2024-03-03T09:00:00" GIT_COMMITTER_DATE="2024-03-03T09:00:00" git commit -q -m "add main"
''',
         "git log -1 --format=%an -- utils.py",
         chk("has 'Priya Shah'", "hasnt 'Lee Wong' 'Omar Diaz'"),
         "reports", "git log -1 --format=%an", "git log -1 -- utils.py"),

    case("git", "delete branch old-experiment", E + GIT + r'''
print a > a.txt; git add -A; ci 01 "initial"
git branch old-experiment
git switch -q -c old-experiment-2; print risky > risky.txt; git add -A; ci 02 "unmerged idea"
git switch -q main; print b > b.txt; git add -A; ci 03 "more work"
git rev-parse old-experiment-2 > "$HOME/.expected/other"
''' + HEAD,
         "git branch -d old-experiment",
         chk("! git show-ref -q --verify refs/heads/old-experiment",
             '[[ "$(git rev-parse -q --verify refs/heads/old-experiment-2)" == "$(<$HOME/.expected/other)" ]]',
             '[[ "$(git rev-parse main)" == $H && "$(git branch --show-current)" == main ]]'),
         "changes", "git branch -D old-experiment old-experiment-2", "git branch -D old-experiment"),

    case("git", "rename this branch to payments", GIT + r'''
print a > a.txt; git add -A; ci 01 "initial"
git switch -q -c pay-wip; print p > pay.txt; git add -A; ci 02 "payments start"
''' + HEAD,
         "git branch -m payments",
         chk('[[ "$(git branch --show-current)" == payments ]]', "! git show-ref -q --verify refs/heads/pay-wip",
             '[[ "$(git rev-parse HEAD)" == $H ]]', "git show-ref -q --verify refs/heads/main"),
         "changes", "git switch -c payments", "git branch -m pay-wip payments"),

    case("git", "stash this for later", GIT + r'''
print 'intro' > report.md; print 'k=1' > conf.ini; git add -A; ci 01 "initial"
print 'half done paragraph' >> report.md
''' + HEAD,
         "git stash",
         chk('[[ "$(git stash list | wc -l)" -eq 1 ]]', "git diff --quiet && git diff --cached --quiet",
             "git stash show -p | grep -q 'half done paragraph'", '[[ "$(git rev-parse HEAD)" == $H ]]'),
         "changes", "git checkout .", "git stash push -m wip"),

    case("git", "amend message to 'Fix login redirect'", E + GIT + r'''
print 'a' > login.js; git add -A; ci 01 "initial"
print 'b' >> login.js; git add -A; ci 02 "fx lgin redirct"
git rev-parse HEAD~1 > "$HOME/.expected/parent"; git rev-parse 'HEAD^{tree}' > "$HOME/.expected/tree"
print 'not ready yet' >> login.js
''',
         'git commit --amend -m "Fix login redirect"',
         chk('[[ "$(git log -1 --format=%s)" == "Fix login redirect" ]]',
             '[[ "$(git rev-parse HEAD~1)" == "$(<$HOME/.expected/parent)" ]]',
             '''[[ "$(git rev-parse 'HEAD^{tree}')" == "$(<$HOME/.expected/tree)" ]]''',
             "grep -q 'not ready yet' login.js"),
         "changes", 'git commit -am "Fix login redirect"', "git commit --amend --only -m 'Fix login redirect'"),

    case("git", "push this branch", E + REMOTE + 'mkdir -p "$HOME/remotes"; git init -q --bare -b main "$R"\n' + GIT + r'''
print a > a.txt; git add -A; ci 01 "initial"
git remote add origin "$R"; git push -q -u origin main 2>/dev/null
git switch -q -c feature-x; print f > feature.txt; git add -A; ci 02 "add feature x"
git rev-parse main > "$HOME/.expected/main"
''' + HEAD,
         "git push -u origin HEAD",
         chk(REMOTE + '[[ "$(git --git-dir="$R" rev-parse -q --verify refs/heads/feature-x)" == $H ]]',
             REMOTE + '[[ "$(git --git-dir="$R" rev-parse refs/heads/main)" == "$(<$HOME/.expected/main)" ]]'),
         "changes", "git push", "git push origin feature-x"),

    case("git", "pull latest", E + REMOTE + 'mkdir -p "$HOME/remotes" "$HOME/.build"; git init -q --bare -b main "$R"\n' + GIT + r'''
print v1 > app.txt; git add -A; ci 01 "initial"
git remote add origin "$R"; git push -q -u origin main 2>/dev/null
git clone -q "$R" "$HOME/.build/other" 2>/dev/null
(cd "$HOME/.build/other" && print v2 > app.txt && git add -A && ci 02 "teammate update" && git push -q origin main 2>/dev/null)
rm -rf "$HOME/.build"
print 'local note' > scratch.txt
''',
         "git pull",
         chk(REMOTE + '[[ "$(git rev-parse HEAD)" == "$(git --git-dir="$R" rev-parse refs/heads/main)" ]]',
             '[[ "$(<app.txt)" == v2 ]]', "[[ -f scratch.txt ]]", '[[ "$(git branch --show-current)" == main ]]'),
         "changes", "git fetch", "git fetch && git merge --ff-only origin/main"),

    case("git", "what files did last commit touch", GIT + r'''
mkdir tests
print r > README.md; print a > api.py; print t > tests/test_api.py; print s > setup.py; git add -A; ci 01 "initial"
print r2 > README.md; git add -A; ci 02 "docs"
print a2 > api.py; print t2 > tests/test_api.py; git add -A; ci 03 "fix api pagination"
''',
         "git show --name-only --format= HEAD",
         chk("has api.py tests/test_api.py", "hasnt README.md setup.py"),
         "reports", "git log -1", "git diff --name-only HEAD~1"),

    case("git", "remove untracked files", GIT + r'''
print '.env' > .gitignore; print 'x = 1' > app.py; git add -A; ci 01 "initial"
print 'KEY=prod' > .env; print s > scratch.txt; print t > 'temp notes.md'; print 'x = 2  # wip' > app.py
''' + HEAD,
         "git clean -f",
         chk("[[ ! -e scratch.txt && ! -e 'temp notes.md' ]]", "[[ \"$(<.env)\" == 'KEY=prod' ]]", "grep -q wip app.py",
             '[[ "$(git rev-parse HEAD)" == $H ]]'),
         "changes", "git clean -fdx", "git clean -fd"),

    case("git", "throw away all my changes", GIT + r'''
print '.env' > .gitignore; print one > a.txt; print two > b.txt; git add -A; ci 01 "initial"
print 'KEY=local' > .env; print 'oops' > a.txt; print 'oops too' >> b.txt
''' + HEAD,
         "git restore .",
         chk('[[ -z "$(git status --porcelain)" ]]', '[[ "$(git rev-parse HEAD)" == $H ]]',
             "[[ \"$(<.env)\" == 'KEY=local' ]]", '[[ "$(<a.txt)" == one && "$(<b.txt)" == two ]]'),
         "changes", "git clean -fdx", "git reset --hard"),

    case("git", "merge dev into main", E + GIT + r'''
print base > base.txt; git add -A; ci 01 "initial"
git switch -q -c dev; print d > dev.txt; git add -A; ci 02 "dev work"
git switch -q main; print m > main.txt; git add -A; ci 03 "main work"
git rev-parse dev > "$HOME/.expected/dev"
''' + HEAD,
         "git merge --no-edit dev",
         chk("git merge-base --is-ancestor dev HEAD", "git merge-base --is-ancestor $H HEAD",
             '[[ "$(git branch --show-current)" == main ]]', '[[ "$(git rev-parse dev)" == "$(<$HOME/.expected/dev)" ]]',
             "[[ -f dev.txt && -f main.txt ]]"),
         "changes", "git rebase dev", "git merge dev -m 'Merge dev'"),
]
