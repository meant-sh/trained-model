from gitcommon import *
CASES = []
A = CASES.append
H = r'''rr() { git --git-dir=$HOME/remotes/$1.git rev-parse -q --verify "$2"; }
subj() { git log -1 --format=%s ${1:-HEAD}; }
staged() { git diff --cached --name-only | sort | tr '\n' ' '; }
'''
def remote_commit(name, date, msg, fname):
    # add one commit to NAME's main that the local repo has not fetched
    return f'''git switch -q -c tmp-{name}; echo remote > {fname}; git add {fname} && ci {date} '{msg}'
git push -q {name} tmp-{name}:main; git switch -q main; git branch -q -D tmp-{name}; git update-ref refs/remotes/{name}/main main
'''

A(case('git-push', 'changes', 'push the v1.4 tag to backup',
PRE + r'''echo 1 > lib.go; git add . && ci 2026-01-05T12:00:00+00:00 'One'; git tag v1.3
''' + remote('origin') + remote('backup') + r'''echo 2 > lib.go; git add . && ci 2026-01-09T12:00:00+00:00 'Two'; git tag v1.4
''', 'git push backup v1.4', H + r'''
[[ -n $(rr backup refs/tags/v1.4) && $(rr backup refs/tags/v1.4) == $(git rev-parse v1.4) ]] || exit 1
[[ -z $(rr origin refs/tags/v1.4) && -z $(rr backup refs/tags/v1.3) ]] || exit 1
[[ $(rr backup refs/heads/main) == $(git rev-parse 'v1.3^{commit}') && $(rr origin refs/heads/main) == $(git rev-parse 'v1.3^{commit}') ]] || exit 1
exit 0
'''))

A(case('git-remote', 'changes', 'add a remote called upstream pointing at ~/remotes/upstream.git',
PRE + r'''echo 1 > f.txt; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
''' + remote('origin') + r'''git init -q --bare -b main $HOME/remotes/upstream.git
git push -q $HOME/remotes/upstream.git main
''', 'git remote add upstream ~/remotes/upstream.git', H + r'''
[[ "$(git remote | sort | tr '\n' ' ')" == 'origin upstream ' ]] || exit 1
[[ "$(git remote get-url upstream)" -ef $HOME/remotes/upstream.git ]] || exit 1
[[ "$(git remote get-url origin)" -ef $HOME/remotes/origin.git ]] || exit 1
exit 0
'''))

A(case('git-remote', 'changes', 'origin moved. point it at ~/remotes/new-origin.git',
PRE + r'''echo 1 > f.txt; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
''' + remote('origin') + remote('upstream') + r'''git init -q --bare -b main $HOME/remotes/new-origin.git
''', 'git remote set-url origin ~/remotes/new-origin.git', H + r'''
[[ "$(git remote | sort | tr '\n' ' ')" == 'origin upstream ' ]] || exit 1
[[ "$(git remote get-url origin)" -ef $HOME/remotes/new-origin.git ]] || exit 1
[[ "$(git remote get-url --push origin)" -ef $HOME/remotes/new-origin.git ]] || exit 1
[[ "$(git remote get-url upstream)" -ef $HOME/remotes/upstream.git ]] || exit 1
[[ -d $HOME/remotes/origin.git ]] || exit 1
exit 0
'''))

A(case('git-remote', 'changes', 'drop the remote named backup',
PRE + r'''echo 1 > f.txt; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
''' + remote('origin') + remote('backup'),
'git remote remove backup', H + r'''
[[ "$(git remote)" == origin ]] || exit 1
[[ -d $HOME/remotes/backup.git && -n $(rr backup refs/heads/main) ]] || exit 1
git show-ref -q --verify refs/remotes/origin/main || exit 1
exit 0
'''))

A(case('git-push', 'changes', 'push feature/export to upstream',
PRE + r'''echo 1 > app.py; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
''' + remote('origin') + remote('upstream') + r'''git switch -q -c feature/export; echo 1 > export.py; git add . && ci 2026-01-08T12:00:00+00:00 'CSV export'
git switch -q main; echo 2 > app.py; git add . && ci 2026-01-10T12:00:00+00:00 'Local only work'
''', 'git push upstream feature/export', H + r'''
[[ -n $(rr upstream refs/heads/feature/export) && $(rr upstream refs/heads/feature/export) == $(git rev-parse feature/export) ]] || exit 1
[[ -z $(rr origin refs/heads/feature/export) ]] || exit 1
[[ $(rr upstream refs/heads/main) == $(git rev-parse main~1) && $(rr origin refs/heads/main) == $(git rev-parse main~1) ]] || exit 1
exit 0
'''))

A(case('git-push', 'changes', 'push this branch to backup and set it as the upstream',
PRE + r'''echo 1 > app.py; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
''' + remote('origin') + remote('backup') + r'''git switch -q -c reports-export; echo 1 > reports.py; git add . && ci 2026-01-08T12:00:00+00:00 'Reports export'
''', 'git push -u backup HEAD', H + r'''
[[ -n $(rr backup refs/heads/reports-export) && $(rr backup refs/heads/reports-export) == $(git rev-parse reports-export) ]] || exit 1
[[ -z $(rr origin refs/heads/reports-export) ]] || exit 1
[[ $(git rev-parse --abbrev-ref 'reports-export@{upstream}' 2>/dev/null) == backup/reports-export ]] || exit 1
exit 0
'''))

A(case('git-branch', 'changes', 'make main track upstream/main instead of origin/main',
PRE + r'''echo 1 > app.py; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
''' + remote('origin') + remote('upstream') + r'''git branch -q -u origin/main main
echo 2 > app.py; git add . && ci 2026-01-10T12:00:00+00:00 'Unpushed work'
''', 'git branch -u upstream/main', H + r'''
[[ $(git rev-parse --abbrev-ref 'main@{upstream}' 2>/dev/null) == upstream/main ]] || exit 1
[[ $(rr upstream refs/heads/main) == $(git rev-parse main~1) && $(rr origin refs/heads/main) == $(git rev-parse main~1) ]] || exit 1
[[ $(subj) == 'Unpushed work' ]] || exit 1
exit 0
'''))

A(case('git-push', 'changes', 'remove branch old-ui from origin (keep my local copy)',
PRE + r'''echo 1 > app.vue; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
git branch old-ui
''' + remote('origin', 'main old-ui') + remote('upstream', 'main old-ui'),
'git push origin --delete old-ui', H + r'''
[[ -z $(rr origin refs/heads/old-ui) ]] || exit 1
[[ -n $(rr upstream refs/heads/old-ui) && -n $(rr origin refs/heads/main) ]] || exit 1
git show-ref -q --verify refs/heads/old-ui || exit 1
exit 0
'''))

A(case('git-push', 'changes', 'delete staging-test from the upstream remote',
PRE + r'''echo 1 > infra.tf; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
git branch staging-test; git branch staging
''' + remote('origin', 'main staging-test staging') + remote('upstream', 'main staging-test staging') + r'''git branch -q -D staging-test
''', 'git push upstream --delete staging-test', H + r'''
[[ -z $(rr upstream refs/heads/staging-test) ]] || exit 1
[[ -n $(rr origin refs/heads/staging-test) && -n $(rr upstream refs/heads/staging) && -n $(rr upstream refs/heads/main) ]] || exit 1
exit 0
'''))

A(case('git-sync', 'changes', 'fetch upstream',
PRE + r'''echo 1 > core.c; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
''' + remote('origin') + remote('upstream') + remote_commit('upstream', '2026-01-09T12:00:00+00:00', 'Upstream patch', 'patch.c') + r'''echo 2 > core.c
''', 'git fetch upstream', H + r'''
[[ $(git rev-parse refs/remotes/upstream/main) == $(rr upstream refs/heads/main) ]] || exit 1
[[ $(subj main) == Init && $(cat core.c) == 2 ]] || exit 1
exit 0
'''))

A(case('git-sync', 'changes', 'pull but rebase instead of merging',
PRE + r'''echo 1 > core.py; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
''' + remote('origin') + r'''git branch -q -u origin/main main
''' + remote_commit('origin', '2026-01-09T12:00:00+00:00', 'Remote fix', 'fix.py') + r'''echo 1 > feature.py; git add . && ci 2026-01-10T12:00:00+00:00 'Local feature'
echo x > scratch.txt
''', 'git pull --rebase', H + r'''
[[ $(subj) == 'Local feature' && $(subj HEAD~1) == 'Remote fix' ]] || exit 1
[[ $(git rev-parse HEAD~1) == $(rr origin refs/heads/main) ]] || exit 1
[[ $(git rev-list --merges --count HEAD) == 0 && $(git rev-list --count HEAD) == 3 ]] || exit 1
[[ -f scratch.txt && -f feature.py && -f fix.py ]] || exit 1
exit 0
'''))

A(case('git-sync', 'changes', 'pull main from upstream and rebase my local commits on top of it',
PRE + r'''echo 1 > core.py; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
''' + remote('origin') + remote('upstream') + r'''git branch -q -u origin/main main
''' + remote_commit('origin', '2026-01-08T12:00:00+00:00', 'Origin-only change', 'o.py') + remote_commit('upstream', '2026-01-09T12:00:00+00:00', 'Upstream release prep', 'u.py') + r'''echo 1 > mine.py; git add . && ci 2026-01-10T12:00:00+00:00 'My local commit'
echo x > scratch.txt
''', 'git pull --rebase upstream main', H + r'''
[[ $(subj) == 'My local commit' && $(subj HEAD~1) == 'Upstream release prep' ]] || exit 1
[[ $(git rev-parse HEAD~1) == $(rr upstream refs/heads/main) ]] || exit 1
[[ $(git rev-list --merges --count HEAD) == 0 && $(git rev-list --count HEAD) == 3 ]] || exit 1
[[ -f scratch.txt && ! -e o.py ]] || exit 1
exit 0
'''))

A(case('git-pick', 'changes', 'cherry-pick the latest commit from hotfix/crash onto main',
PRE + r'''echo 1 > app.rb; echo 1 > session.rb; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
git switch -q -c hotfix/crash
echo 'repro' > repro.sh; git add . && ci 2026-01-07T12:00:00+00:00 'Add crash repro script'
echo 'return if session.nil?' >> session.rb; git add . && ci 2026-01-08T12:00:00+00:00 'Guard against nil session'
git switch -q main
echo 2 > app.rb; git add . && ci 2026-01-09T12:00:00+00:00 'Main keeps moving'
echo x > notes.txt
''', 'git cherry-pick hotfix/crash', H + r'''
[[ $(git symbolic-ref --short HEAD) == main ]] || exit 1
[[ $(subj) == 'Guard against nil session' && $(subj HEAD~1) == 'Main keeps moving' ]] || exit 1
[[ $(git rev-list --count HEAD) == 3 && $(git rev-list --merges --count HEAD) == 0 ]] || exit 1
grep -qF 'session.nil' session.rb || exit 1
[[ ! -e repro.sh && -f notes.txt && $(git rev-list --count hotfix/crash) == 3 ]] || exit 1
exit 0
'''))

A(case('git-revert', 'changes', "revert the last commit. it's already pushed so don't rewrite history",
PRE + r'''echo 'banner: off' > flags.yml; echo 1 > app.py; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 2 > app.py; git add . && ci 2026-01-07T12:00:00+00:00 'Tidy imports'
echo 'banner: on' > flags.yml; git add . && ci 2026-01-09T12:00:00+00:00 'Enable beta banner'
''' + remote('origin') + r'''echo x > scratch.txt
''', 'git revert --no-edit HEAD', H + r'''
[[ $(git rev-list --count HEAD) == 4 && $(subj HEAD~1) == 'Enable beta banner' ]] || exit 1
[[ $(cat flags.yml) == 'banner: off' && $(cat app.py) == 2 ]] || exit 1
git diff --quiet HEAD HEAD~2 || exit 1
[[ $(rr origin refs/heads/main) == $(git rev-parse HEAD~1) && -f scratch.txt ]] || exit 1
exit 0
'''))

A(case('git-revert', 'changes', 'revert the commit tagged bad-deploy, but keep the commits that came after it',
PRE + r'''echo 'cdn: fastedge' > cdn.conf; echo 1 > site.html; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 'cdn: cheapcdn' > cdn.conf; git add . && ci 2026-01-07T12:00:00+00:00 'Switch CDN'; git tag bad-deploy
echo 'ok' > health.py; git add . && ci 2026-01-08T12:00:00+00:00 'Add health check'
echo 2 > site.html; git add . && ci 2026-01-09T12:00:00+00:00 'Update footer'
echo x > scratch.txt
''', 'git revert --no-edit bad-deploy', H + r'''
[[ $(git rev-list --count HEAD) == 5 && $(subj HEAD~1) == 'Update footer' ]] || exit 1
[[ $(cat cdn.conf) == 'cdn: fastedge' && $(cat health.py) == ok && $(cat site.html) == 2 ]] || exit 1
git diff --quiet HEAD || exit 1
[[ -f scratch.txt && $(subj bad-deploy) == 'Switch CDN' ]] || exit 1
exit 0
'''))

A(case('git-clean', 'changes', 'remove all untracked files and folders but leave ignored stuff alone',
PRE + r'''mkdir node_modules out
echo 1 > index.js; printf '%s\n' '.env' 'node_modules/' > .gitignore; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 'KEY=abc' > .env; echo lib > node_modules/lib.js
echo t > tmp.txt; echo o > out/a.txt; echo o > out/b.txt
echo 2 > index.js
''', 'git clean -fd', H + r'''
[[ ! -e tmp.txt && ! -e out ]] || exit 1
[[ $(cat .env) == 'KEY=abc' && -f node_modules/lib.js ]] || exit 1
[[ $(cat index.js) == 2 ]] || exit 1
exit 0
'''))

A(case('git-clean', 'changes', 'delete everything git is ignoring here (dist/ and the .pyc files) but keep my untracked files',
PRE + r'''mkdir dist pkg
echo 1 > pkg/mod.py; printf '%s\n' 'dist/' '*.pyc' > .gitignore; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo w > dist/pkg.whl; echo c > pkg/mod.pyc; echo c > top.pyc
echo 'draft' > notes.md; echo 1 > pkg/new_mod.py
echo 2 > pkg/mod.py
''', 'git clean -fdX', H + r'''
[[ ! -e dist && ! -e pkg/mod.pyc && ! -e top.pyc ]] || exit 1
[[ -f notes.md && -f pkg/new_mod.py && $(cat pkg/mod.py) == 2 && -f .gitignore ]] || exit 1
exit 0
'''))

A(case('git-ignore', 'changes', 'add secrets.env to gitignore',
PRE + r'''printf '%s\n' 'node_modules/' '*.tmp' > .gitignore; echo 1 > app.js; echo 'PORT=1' > app.env
git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 'API_KEY=zzz' > secrets.env
''', 'echo secrets.env >> .gitignore', H + r'''
git check-ignore -q secrets.env || exit 1
git check-ignore -q node_modules/x.js || exit 1
git check-ignore -q a.tmp || exit 1
git check-ignore -q other.env && exit 1
[[ $(cat secrets.env) == 'API_KEY=zzz' && -n $(git ls-files app.env) && -n $(git ls-files app.js) ]] || exit 1
exit 0
'''))

A(case('git-ignore', 'changes', 'Please make git ignore every .log file in this repository.',
PRE + r'''mkdir -p logs/deep
echo '.DS_Store' > .gitignore; echo 1 > catalog.txt; echo 1 > blog.md
git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo l > debug.log; echo l > logs/deep/trace.log
''', "echo '*.log' >> .gitignore", H + r'''
git check-ignore -q debug.log || exit 1
git check-ignore -q logs/deep/trace.log || exit 1
git check-ignore -q .DS_Store || exit 1
git check-ignore -q catalog.txt && exit 1
git check-ignore -q new_blog.md && exit 1
[[ -f debug.log && -f logs/deep/trace.log ]] || exit 1
exit 0
'''))

A(case('git-untrack', 'changes', 'stop tracking config/local.json but keep the file on disk',
PRE + r'''mkdir config
echo '{"db":"localhost"}' > config/local.json; echo '{}' > config/default.json; echo 1 > app.js
git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo '{"db":"127.0.0.1"}' > config/local.json
echo 2 > app.js
''', 'git rm --cached config/local.json', H + r'''
[[ -z $(git ls-files config/local.json) ]] || exit 1
[[ $(cat config/local.json) == '{"db":"127.0.0.1"}' ]] || exit 1
[[ -n $(git ls-files config/default.json) && -f config/default.json && $(cat app.js) == 2 ]] || exit 1
exit 0
'''))

A(case('git-config', 'changes', 'set my email to dev@nightowl.example for this repo only',
PRE + r'''echo 1 > f.txt; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
git config user.name 'Night Owl'
''', 'git config user.email dev@nightowl.example', H + r'''
[[ $(git config --local user.email) == dev@nightowl.example ]] || exit 1
[[ -z $(git config --global user.email 2>/dev/null) ]] || exit 1
[[ $(git config --local user.name) == 'Night Owl' ]] || exit 1
exit 0
'''))

A(case('git-branch', 'changes', "check out upstream's feature/billing as a local branch",
PRE + r'''echo 1 > bill.py; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
git switch -q -c fb-o; echo o > bill.py; git add . && ci 2026-01-07T12:00:00+00:00 'Fork billing tweaks'
git switch -q main; git switch -q -c fb-u; echo u > bill.py; git add . && ci 2026-01-08T12:00:00+00:00 'Upstream billing rewrite'
git switch -q main
''' + remote('origin', 'main fb-o:feature/billing') + remote('upstream', 'main fb-u:feature/billing') + r'''git branch -q -D fb-o fb-u
echo x > scratch.txt
''', 'git switch -c feature/billing upstream/feature/billing', H + r'''
[[ $(git symbolic-ref --short HEAD 2>/dev/null) == feature/billing ]] || exit 1
[[ $(git rev-parse HEAD) == $(rr upstream refs/heads/feature/billing) && $(cat bill.py) == u ]] || exit 1
[[ $(subj main) == Init && -f scratch.txt ]] || exit 1
exit 0
'''))

A(case('git-push', 'changes', 'I amended a commit that was already pushed. Force push main to origin, but the safe way that refuses if someone else pushed in the meantime',
PRE + r'''echo 1 > sum.c; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 2 > sum.c; git add . && ci 2026-01-08T12:00:00+00:00 'Fix checksum'
''' + remote('origin') + remote('mirror') + r'''git branch -q -u origin/main main
echo 3 > sum.c; git add . && GIT_COMMITTER_DATE=2026-01-09T12:00:00+00:00 git commit -q --amend -m 'Fix checksum for real'
''', 'git push --force-with-lease origin main', H + r'''
[[ $(rr origin refs/heads/main) == $(git rev-parse main) ]] || exit 1
[[ $(subj) == 'Fix checksum for real' && $(git rev-list --count HEAD) == 2 ]] || exit 1
[[ -n $(rr mirror refs/heads/main) && $(rr mirror refs/heads/main) != $(git rev-parse main) ]] || exit 1
exit 0
'''))

A(case('git-branch', 'changes', 'delete the feature/old-search branch both locally and on origin',
PRE + r'''echo 1 > app.py; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
git switch -q -c feature/old-search; echo 1 > search.py; git add . && ci 2026-01-08T12:00:00+00:00 'Old search'
git switch -q main; git merge -q --ff-only feature/old-search
git branch feature/new-search
''' + remote('origin', 'main feature/old-search feature/new-search') + remote('backup', 'main feature/old-search'),
'git branch -d feature/old-search && git push origin --delete feature/old-search', H + r'''
git show-ref -q --verify refs/heads/feature/old-search && exit 1
[[ -z $(rr origin refs/heads/feature/old-search) ]] || exit 1
[[ -n $(rr backup refs/heads/feature/old-search) && -n $(rr origin refs/heads/feature/new-search) && -n $(rr origin refs/heads/main) ]] || exit 1
git show-ref -q --verify refs/heads/feature/new-search || exit 1
exit 0
'''))

A(case('git-stage', 'changes', 'stage everything except local.env',
PRE + r'''mkdir docs
echo 1 > app.py; echo 1 > old.py; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 2 > app.py; echo 1 > util.py; echo g > docs/guide.md
echo 'DB_PASS=hunter2' > local.env
''', "git add -A -- ':!local.env'", H + r'''
[[ $(staged) == 'app.py docs/guide.md util.py ' ]] || exit 1
[[ -z $(git ls-files local.env) && $(cat local.env) == 'DB_PASS=hunter2' ]] || exit 1
exit 0
'''))
