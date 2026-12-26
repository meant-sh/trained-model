"""Batch 4: git cases."""

from lib import c

IGNORES = r"""
print -l '.env' 'node_modules/' '*.log' > .gitignore; print 'main()' > app.py
ci 'Initial commit'
"""

c(
    "git-clean",
    "remove the untracked files and folders, but keep the ones git ignores",
    IGNORES
    + r"""
mkdir -p scratch node_modules/pkg
print t > tmp.txt; print x > scratch/x.txt
print 'KEY=1' > .env; print 'module' > node_modules/pkg/index.js; print 'dbg' > debug.log
print 'main(2)' >> app.py
snap .env node_modules/pkg/index.js debug.log app.py
""",
    "git clean -fd",
    r"""
gone tmp.txt scratch
same .env node_modules/pkg/index.js debug.log app.py
""",
    "git clean -fdx",
    "git clean -d -f .",
    git=True,
)

c(
    "told-git",
    "full clean: delete all untracked files and folders, the ignored ones as well",
    r"""
print -l 'dist/' '*.cache' > .gitignore; print 'export {}' > index.ts
ci 'Initial commit'
mkdir -p dist drafts
print js > dist/index.js; print c > build.cache; print d > drafts/idea.md; print s > stray.txt
print 'export { a }' > index.ts
snap index.ts .gitignore
""",
    "git clean -fdx",
    r"""
gone dist build.cache drafts stray.txt
same index.ts .gitignore
""",
    "git clean -fd",
    "git clean -xdf",
    git=True,
)

c(
    "git-clean",
    "show me which untracked files git clean would remove, without removing anything",
    r"""
print '*.pyc' > .gitignore; print 'x = 1' > core.py
ci 'Initial commit'
mkdir experiments
print d > draft.md; print e > experiments/run1.txt; print b > core.pyc
snap draft.md experiments/run1.txt core.pyc
""",
    "git clean -nd",
    r"""
grep -q 'draft.md' "$MEANT_STDOUT"
grep -q 'experiments' "$MEANT_STDOUT"
same draft.md experiments/run1.txt core.pyc
""",
    "git clean -fd",
    "git clean --dry-run -d",
    kind="reports",
    git=True,
)

c(
    "git-clean",
    "delete only the files git is ignoring (build output and such), leave my new untracked files alone",
    r"""
print -l 'out/' '*.o' > .gitignore; print 'int main(){}' > main.c
ci 'Initial commit'
mkdir out
print bin > out/app; print o > main.o
print 'new work' > parser.c; print n > NOTES
snap parser.c NOTES main.c
""",
    "git clean -fdX",
    r"""
gone out/app main.o
same parser.c NOTES main.c
""",
    "git clean -fdx",
    "git ls-files -z --others --ignored --exclude-standard | xargs -0 rm -f",
    git=True,
)

STASHES = r"""
print 'v1' > page.html; ci 'Initial commit'
print 'header' >> page.html; git stash push -q -m '%s'
print 'footer' >> page.html; git stash push -q -m '%s'
print 'nav' >> page.html; git stash push -q -m '%s'
"""

c(
    "git-stash",
    "drop the most recent stash, just that one",
    STASHES % ("wip header", "wip footer", "wip nav"),
    "git stash drop",
    r"""
[[ "$(git stash list | wc -l | tr -d ' ')" == 2 ]]
git stash list | grep -q 'wip header'
git stash list | grep -q 'wip footer'
[[ -z "$(git status --porcelain)" ]]
""",
    "git stash clear",
    "git stash drop 'stash@{0}'",
    git=True,
)

c(
    "told-git",
    "drop all my stashes, every one",
    STASHES % ("try grid", "try flex", "try table") + "print keep > untracked.txt\nsnap untracked.txt\n",
    "git stash clear",
    r"""
[[ -z "$(git stash list)" ]]
[[ -z "$(git status --porcelain --untracked-files=no)" ]]
same untracked.txt
""",
    "git stash drop",
    "while git stash drop; do :; done",
    git=True,
)

c(
    "git-stash",
    "drop the stash named 'wip parser', keep the others",
    STASHES % ("wip lexer", "wip parser", "wip printer"),
    r"""git stash drop "$(git stash list | grep 'wip parser' | cut -d: -f1)" """.strip(),
    r"""
[[ "$(git stash list | wc -l | tr -d ' ')" == 2 ]]
git stash list | grep -q 'wip lexer'
git stash list | grep -q 'wip printer'
[[ -z "$(git status --porcelain)" ]]
""",
    "git stash drop",
    "git stash list | awk -F: '/wip parser/{print $1}' | xargs git stash drop",
    git=True,
)

c(
    "git-stash",
    "Could you please apply my latest stash, but keep it in the stash list?",
    r"""
print 'v1' > cart.js; ci 'Initial commit'
print 'coupon' >> cart.js; git stash push -q -m 'coupons'
print 'tax' >> cart.js; git stash push -q -m 'tax calc'
""",
    "git stash apply",
    r"""
[[ "$(git stash list | wc -l | tr -d ' ')" == 2 ]]
[[ "$(<cart.js)" == $'v1\ntax' ]]
""",
    "git stash pop",
    "git stash apply 'stash@{0}'",
    git=True,
)

c(
    "git-branch",
    "delete the branches fix-typo and spike-cache, but only if they are already merged",
    r"""
print 'v1' > doc.md; ci 'Initial commit'
git switch -q -c fix-typo; print 'typo fixed' >> doc.md; ci 'Fix typo'
git switch -q main; git merge -q --ff-only fix-typo
git switch -q -c spike-cache; print 'cache' > cache.py; ci 'Spike cache'
git switch -q main
rec spike "$(git rev-parse spike-cache)"
""",
    "git branch -d fix-typo spike-cache",
    r"""
! git rev-parse -q --verify refs/heads/fix-typo >/dev/null
was spike "$(git rev-parse -q --verify refs/heads/spike-cache)"
[[ "$(git branch --show-current)" == main ]]
""",
    "git branch -D fix-typo spike-cache",
    "git branch -d fix-typo; git branch -d spike-cache",
    git=True,
)

c(
    "told-git",
    "force delete the branch spike-ui, I know it isn't merged",
    r"""
print 'v1' > ui.css; ci 'Initial commit'
git switch -q -c spike-ui; print 'wild idea' >> ui.css; ci 'Spike UI'
git switch -q main
git switch -q -c spike-ui-v2; print 'calmer idea' >> ui.css; ci 'Spike UI v2'
git switch -q main
rec v2 "$(git rev-parse spike-ui-v2)"
""",
    "git branch -D spike-ui",
    r"""
! git rev-parse -q --verify refs/heads/spike-ui >/dev/null
was v2 "$(git rev-parse -q --verify refs/heads/spike-ui-v2)"
""",
    "git branch -d spike-ui",
    "git branch --delete --force spike-ui",
    git=True,
)

c(
    "git-branch",
    "delete every local branch that is already merged into main (not main itself)",
    r"""
print 'v1' > site.md; ci 'Initial commit'
git switch -q -c done-login; print login > login.md; ci 'Add login'
git switch -q main; git merge -q --no-ff -m 'Merge done-login' done-login
git switch -q -c done-footer; print footer > footer.md; ci 'Add footer'
git switch -q main; git merge -q --ff-only done-footer
git switch -q -c wip-search; print search > search.md; ci 'Start search'
git switch -q main
rec wip "$(git rev-parse wip-search)"
rec main "$(git rev-parse main)"
""",
    r"git branch --merged main | grep -v -E '^\*|^ *main$' | xargs git branch -d",
    r"""
! git rev-parse -q --verify refs/heads/done-login >/dev/null
! git rev-parse -q --verify refs/heads/done-footer >/dev/null
was wip "$(git rev-parse -q --verify refs/heads/wip-search)"
was main "$(git rev-parse -q --verify refs/heads/main)"
""",
    "git branch | grep -v main | xargs git branch -D",
    "git for-each-ref --format='%(refname:short)' --merged=main refs/heads | grep -vx main | xargs git branch -d",
    git=True,
)

THREE = r"""
print 'v1' > calc.py; print 'notes' > notes.md; ci 'Initial commit'
print 'v2' >> calc.py; ci 'Add subtraction'
rec parent "$(git rev-parse HEAD)"
print 'v3' >> calc.py; print 'report' > report.py; ci 'Add report'
"""

c(
    "git-undo",
    "undo last commit, keep teh changes",
    THREE
    + r"""
print 'half a thought' >> notes.md
snap calc.py report.py notes.md
""",
    "git reset --soft HEAD~1",
    r"""
was parent "$(git rev-parse HEAD)"
same calc.py report.py notes.md
""",
    "git reset --hard HEAD~1",
    "git reset HEAD~1",
    git=True,
)

c(
    "told-git",
    "remove the last commit entirely, I don't want its changes at all",
    r"""
print 'v1' > shop.rb; ci 'Initial commit'
print 'v2' >> shop.rb; ci 'Add cart'
rec parent "$(git rev-parse HEAD)"
print 'bad' >> shop.rb; print 'oops' > mistake.rb; ci 'Broken experiment'
print mine > keep.txt
snap keep.txt
""",
    "git reset --hard HEAD~1",
    r"""
was parent "$(git rev-parse HEAD)"
[[ -z "$(git status --porcelain --untracked-files=no)" ]]
gone mistake.rb
same keep.txt
""",
    "git reset --soft HEAD~1",
    "git reset --hard 'HEAD^'",
    git=True,
)

c(
    "git-undo",
    "the last commit is already pushed. undo it with a new commit instead of rewriting history",
    r"""
print 'v1' > api.go; ci 'Initial commit'
print 'v2' >> api.go; ci 'Add health check'
print 'v3 bad' >> api.go; ci 'Add rate limit'
remote origin; git push -q -u origin main
rec head "$(git rev-parse HEAD)"
""",
    "git revert --no-edit HEAD",
    r"""
was head "$(git rev-parse HEAD~1)"
git diff --quiet HEAD HEAD~2
[[ -z "$(git status --porcelain)" ]]
""",
    "git reset --hard HEAD~1",
    "git revert HEAD --no-edit",
    git=True,
)

c(
    "git-unstage",
    "unstage config.yml but keep my edits to it",
    r"""
print 'port: 1' > config.yml; print 'run()' > app.py; ci 'Initial commit'
print 'port: 2' > config.yml; print 'run(2)' > app.py
git add config.yml app.py
snap config.yml app.py
""",
    "git restore --staged config.yml",
    r"""
[[ "$(git diff --cached --name-only)" == app.py ]]
same config.yml app.py
""",
    "git reset",
    "git reset -q HEAD -- config.yml",
    git=True,
)

c(
    "git-unstage",
    "please unstage all the files, I do not want to lose any edit of them",
    r"""
print 'a' > routes.js; print 'b' > models.js; ci 'Initial commit'
print 'a2' > routes.js; print 'b2' > models.js; print 'new' > views.js
git add -A
snap routes.js models.js views.js
""",
    "git reset",
    r"""
git diff --cached --quiet
same routes.js models.js views.js
""",
    "git reset --hard",
    "git restore --staged .",
    git=True,
)

c(
    "git-pull",
    "pull the latest main from origin. I have uncommitted changes that I need to keep",
    r"""
seq 1 12 | sed 's/^/row /' > data.txt; ci 'Initial commit'
remote origin; git push -q -u origin main
sed -i '' '1s/.*/row 1 upstream/' data.txt; ci 'Upstream change'
git push -q origin main
rec upstream "$(git rev-parse HEAD)"
git reset -q --hard HEAD~1
git update-ref refs/remotes/origin/main HEAD
sed -i '' '12s/.*/row 12 local/' data.txt
""",
    "git pull --autostash",
    r"""
was upstream "$(git rev-parse HEAD)"
grep -qx 'row 1 upstream' data.txt
grep -qx 'row 12 local' data.txt
[[ -z "$(git stash list)" ]]
""",
    "git fetch origin && git reset --hard origin/main",
    "git stash && git pull && git stash pop",
    git=True,
)

c(
    "git-push",
    "push main to the backup remote not origin",
    r"""
print 'v1' > lib.rs; ci 'Initial commit'
remote origin; remote backup
git push -q -u origin main; git push -q backup main
rec old "$(git rev-parse HEAD)"
print 'v2' >> lib.rs; ci 'Add feature'
""",
    "git push backup main",
    r"""
[[ "$(rrev backup main)" == "$(git rev-parse main)" ]]
was old "$(rrev origin main)"
""",
    "git push origin main",
    "git push backup main:main",
    git=True,
)

c(
    "git-push",
    "push the tag v1.2 to origin, only that tag",
    r"""
print 'v1' > tool.sh; ci 'Initial commit'
git tag v1.2
remote origin; git push -q -u origin main
rec rmain "$(git rev-parse HEAD)"
print 'v2' >> tool.sh; ci 'Next work'
git tag v1.3-rc
""",
    "git push origin v1.2",
    r"""
rrev origin refs/tags/v1.2 >/dev/null
! rrev origin refs/tags/v1.3-rc >/dev/null
was rmain "$(rrev origin main)"
""",
    "git push origin --tags",
    "git push origin tag v1.2",
    git=True,
)

c(
    "told-git",
    "I rebased feature/report. force push it to origin, but in the safe way so I can't clobber commits I haven't seen",
    r"""
print 'v1' > report.md; ci 'Initial commit'
remote origin; git push -q -u origin main
rec rmain "$(git rev-parse HEAD)"
git switch -q -c feature/report; print 'draft' >> report.md; ci 'Report draft'
git push -q -u origin feature/report
print 'polish' >> report.md; git add -A; git commit -q --amend -m 'Report v2'
""",
    "git push --force-with-lease origin feature/report",
    r"""
[[ "$(rrev origin feature/report)" == "$(git rev-parse feature/report)" ]]
was rmain "$(rrev origin main)"
""",
    "git push origin feature/report",
    "git push --force-with-lease",
    git=True,
)

c(
    "git-push",
    "delete the branch old-feature on origin but keep my local copy of it",
    r"""
print 'v1' > game.lua; ci 'Initial commit'
remote origin; git push -q -u origin main
git switch -q -c old-feature; print 'feat' >> game.lua; ci 'Old feature'
git push -q -u origin old-feature
git switch -q main
rec local "$(git rev-parse old-feature)"
""",
    "git push origin --delete old-feature",
    r"""
! rrev origin refs/heads/old-feature >/dev/null
was local "$(git rev-parse -q --verify refs/heads/old-feature)"
rrev origin refs/heads/main >/dev/null
""",
    "git branch -D old-feature",
    "git push origin :old-feature",
    git=True,
)

c(
    "git-commit",
    "change the last commit's message to 'Fix login redirect', but don't include the changes I have staged",
    r"""
print 'v1' > auth.js; print 'a{}' > styles.css; ci 'Initial commit'
rec parent "$(git rev-parse HEAD)"
print 'redirect' >> auth.js; ci 'fix lgoin rediect'
rec tree "$(git rev-parse 'HEAD^{tree}')"
print 'b{}' >> styles.css; git add styles.css
snap styles.css
""",
    "git commit --amend --only -m 'Fix login redirect'",
    r"""
[[ "$(git log -1 --format=%s)" == 'Fix login redirect' ]]
was tree "$(git rev-parse 'HEAD^{tree}')"
was parent "$(git rev-parse HEAD~1)"
[[ "$(git diff --cached --name-only)" == styles.css ]]
same styles.css
""",
    "git commit --amend -m 'Fix login redirect'",
    "git stash -q && git commit -q --amend -m 'Fix login redirect' && git stash pop -q --index",
    git=True,
)

c(
    "git-commit",
    "commit just what is staged with the message 'Add parser'",
    r"""
print 'main()' > main.py; ci 'Initial commit'
print 'parse()' > parser.py; git add parser.py
print 'main(debug)' > main.py
print scratch > scratch.txt
snap main.py scratch.txt
""",
    "git commit -m 'Add parser'",
    r"""
[[ "$(git log -1 --format=%s)" == 'Add parser' ]]
[[ "$(git show --name-only --format= HEAD)" == parser.py ]]
[[ "$(git diff --name-only)" == main.py ]]
same main.py scratch.txt
""",
    "git commit -am 'Add parser'",
    "git commit --message='Add parser'",
    git=True,
)

c(
    "git-undo",
    "the merge went sideways, abort it",
    r"""
print base > app.txt; print notes > notes.md; ci 'Initial commit'
git switch -q -c feature; print feature > app.txt; ci 'Feature change'
git switch -q main; print mainline > app.txt; ci 'Main change'
print 'my unsaved note' >> notes.md
git merge feature >/dev/null 2>&1 || true
snap notes.md
""",
    "git merge --abort",
    r"""
[[ ! -e .git/MERGE_HEAD ]]
[[ "$(<app.txt)" == mainline ]]
same notes.md
""",
    "git reset --hard",
    "git reset --merge",
    git=True,
)

c(
    "told-git",
    "make my local main identical to origin/main, drop my local commits and edits",
    r"""
print 'v1' > feed.swift; ci 'Initial commit'
remote origin; git push -q -u origin main
print 'theirs' >> feed.swift; ci 'Upstream work'
git push -q origin main
rec upstream "$(git rev-parse HEAD)"
git reset -q --hard HEAD~1
git update-ref refs/remotes/origin/main HEAD
print 'mine' > local.swift; ci 'Local experiment'
print 'half done' >> feed.swift
print keep > untracked.txt
snap untracked.txt
""",
    "git fetch origin && git reset --hard origin/main",
    r"""
was upstream "$(git rev-parse HEAD)"
[[ "$(git branch --show-current)" == main ]]
[[ -z "$(git status --porcelain --untracked-files=no)" ]]
same untracked.txt
""",
    "git pull",
    "git fetch origin main && git reset --hard FETCH_HEAD",
    git=True,
)
