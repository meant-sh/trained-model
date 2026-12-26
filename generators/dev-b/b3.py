"""Batch 3: git and archives."""
from common import case, GIT

# 51
case("git", "E", "reports",
     "what branch am I on right now",
     GIT + r'''
print 'cart' > cart.js; git add -A; ci 01 'Initial cart'
git branch checkout-old
git switch -q -c checkout-redesign
print 'new cart' > cart.js
''',
     "git branch --show-current",
     r'''
grep -q 'checkout-redesign' $out || exit 1
if grep -Eq 'checkout-old|main' $out; then grep -q '^\* checkout-redesign' $out || exit 1; fi
''',
     wrong="git branch --format='%(refname:short)'",
     alt="git status")

# 52
case("git", "H", "changes",
     "stage everything except the .env file",
     GIT + r'''
mkdir src; print 'v1' > src/app.js; print '# app' > README.md; git add -A; ci 01 'Initial commit'
print 'v2' > src/app.js; print 'helper' > src/util.js; print 'API_KEY=abc123' > .env
git rm -q README.md
''',
     "git add -A -- . ':!.env'",
     r'''
[[ "$(git diff --cached --name-only | sort | tr '\n' ' ')" == 'README.md src/app.js src/util.js ' ]] || exit 1
[[ $(cat .env 2>/dev/null) == 'API_KEY=abc123' ]] || exit 1
[[ $(git rev-list --count HEAD) == 1 ]] || exit 1
''',
     wrong="git add .",
     alt="git add -A && git reset -q -- .env")

# 53
case("git", "M", "changes",
     "commit just what's staged, message Fix login redirect",
     GIT + r'''
mkdir src; print 'login v1' > src/login.js; print 'nav v1' > src/nav.js; git add -A; ci 01 'Initial commit'
print 'login v2' > src/login.js; git add src/login.js
print 'nav half done' > src/nav.js; print 'scratch' > scratch.txt
''',
     "git commit -m 'Fix login redirect'",
     r'''
[[ "$(git log -1 --format=%s)" == 'Fix login redirect' ]] || exit 1
[[ "$(git show --name-only --format= HEAD)" == 'src/login.js' ]] || exit 1
[[ "$(git status --porcelain)" == $' M src/nav.js\n?? scratch.txt' ]] || exit 1
[[ $(git rev-list --count HEAD) == 2 ]] || exit 1
''',
     wrong="git commit -am 'Fix login redirect'",
     alt='git commit --message="Fix login redirect" --quiet')

# 54
case("git", "M", "changes",
     "undo my last commit but keep the changes in my working copy",
     GIT + r'''
print 'def load(): pass' > export.py; print '# tool' > README.md; git add -A; ci 01 'Initial commit'
print 'def export_csv(): pass' >> export.py; git add -A; ci 02 'WIP export'
print 'draft note' >> README.md
git rev-parse HEAD~1 > ~/.h
''',
     "git reset --soft HEAD~1",
     r'''
[[ $(git rev-parse HEAD) == $(cat ~/.h) ]] || exit 1
grep -q 'def export_csv' export.py && grep -q 'draft note' README.md || exit 1
''',
     wrong="git reset --hard HEAD~1",
     alt="git reset HEAD^")

# 55
case("git", "E", "changes",
     "throw away my edits to config.yml, only that file",
     GIT + r'''
print 'debug: false' > config.yml; print 'print(1)' > app.py; print 'x' > x.txt; git add -A; ci 01 'Initial commit'
print 'debug: true' > config.yml; print 'print(2)' > app.py; print 'y' > x.txt; git add x.txt
''',
     "git restore config.yml",
     r'''
[[ $(cat config.yml) == 'debug: false' ]] || exit 1
[[ "$(git status --porcelain)" == $' M app.py\nM  x.txt' ]] || exit 1
[[ $(cat app.py) == 'print(2)' ]] || exit 1
''',
     wrong="git restore .",
     alt="git checkout -- config.yml")

# 56
case("git", "M", "changes",
     "start a branch called hotfix-login from the v1.2 tag and switch to it",
     GIT + r'''
print 1 > app.txt; git add -A; ci 01 'One'
print 2 > app.txt; git add -A; ci 02 'Two'; git tag v1.2
print 3 > app.txt; git add -A; ci 03 'Three'
print 4 > app.txt; git add -A; ci 04 'Four'
print 'untracked notes' > notes.txt
git rev-parse main > ~/.h
''',
     "git switch -c hotfix-login v1.2",
     r'''
[[ $(git symbolic-ref --short HEAD) == hotfix-login ]] || exit 1
[[ $(git rev-parse HEAD) == $(git rev-parse 'v1.2^{commit}') ]] || exit 1
[[ $(git rev-parse main) == $(cat ~/.h) ]] || exit 1
[[ $(cat notes.txt 2>/dev/null) == 'untracked notes' && $(cat app.txt) == 2 ]] || exit 1
''',
     wrong="git switch -c hotfix-login",
     alt="git checkout -b hotfix-login v1.2")

# 57
case("git", "E", "reports",
     "which files did the last commit touch",
     GIT + r'''
mkdir src; print a > src/index.js; print b > src/cart.js; print '# shop' > README.md; git add -A; ci 01 'Initial commit'
print a2 > src/index.js; git add -A; ci 02 'Tweak index'
print b2 > src/cart.js; print t > src/cart.test.js; git add -A; ci 03 'Cart totals'
print '# shop (edited)' > README.md
''',
     "git show --name-only --format= HEAD",
     r'''
grep -q 'src/cart\.js' $out && grep -q 'src/cart\.test\.js' $out || exit 1
grep -Eq 'README|index\.js' $out && exit 1
exit 0
''',
     wrong="git status",
     alt="git diff --name-only HEAD~1 HEAD")

# 58
case("git", "H", "changes",
     "clean up my local branches that are already merged into main",
     GIT + r'''
print 1 > a.txt; git add -A; ci 01 'Base'
git switch -q -c feat-a; print 2 > b.txt; git add -A; ci 02 'Feature A'
git switch -q main; git merge -q --ff-only feat-a
git switch -q -c fix-b; print 3 > c.txt; git add -A; ci 03 'Fix B'
git switch -q main
GIT_AUTHOR_DATE='2026-03-04T10:00:00+0000' GIT_COMMITTER_DATE='2026-03-04T10:00:00+0000' git merge -q --no-ff -m 'Merge fix-b' fix-b
git switch -q -c wip-c; print 4 > d.txt; git add -A; ci 05 'WIP C'
git switch -q main
git rev-parse wip-c main > ~/.h
''',
     r"git branch --merged main | grep -v '^\*' | xargs git branch -d",
     r'''
[[ "$(git branch --format='%(refname:short)' | sort | tr '\n' ' ')" == 'main wip-c ' ]] || exit 1
[[ "$(git rev-parse wip-c main)" == "$(cat ~/.h)" ]] || exit 1
[[ $(git symbolic-ref --short HEAD) == main ]] || exit 1
''',
     wrong="git branch | grep -v main | xargs git branch -D",
     alt="git for-each-ref --format='%(refname:short)' --merged main refs/heads | grep -vx main | xargs git branch -d")

# 59
case("git", "M", "changes",
     "push this branch up to origin and have it track",
     GIT + r'''
git init -q --bare -b main ~/remotes/origin.git
print 1 > a.txt; git add -A; ci 01 'Base'
git remote add origin ~/remotes/origin.git; git push -q -u origin main 2>/dev/null
git switch -q -c feature-search; print 2 > search.txt; git add -A; ci 02 'Add search'
print 'half done' > scratch.txt
git rev-parse main > ~/.h
''',
     "git push -u origin HEAD",
     r'''
[[ $(git --git-dir=$HOME/remotes/origin.git rev-parse -q --verify refs/heads/feature-search) == $(git rev-parse HEAD) ]] || exit 1
[[ $(git rev-parse --abbrev-ref '@{u}' 2>/dev/null) == origin/feature-search ]] || exit 1
[[ $(git --git-dir=$HOME/remotes/origin.git rev-parse refs/heads/main) == $(cat ~/.h) ]] || exit 1
[[ $(git symbolic-ref --short HEAD) == feature-search && $(git rev-list --count HEAD) == 2 ]] || exit 1
''',
     wrong="git push origin HEAD",
     alt="git push --set-upstream origin feature-search")

# 60
case("git", "H", "changes",
     "stash what I've got, including the new file I haven't added yet",
     GIT + r'''
print '.env\nbuild/' > .gitignore; print 'v1' > app.js; git add -A; ci 01 'Initial commit'
print 'v2' > app.js; print 'brand new' > newfile.js
print 'TOKEN=zzz' > .env; mkdir build; print 'bundle' > build/out.js
''',
     "git stash -u",
     r'''
[[ $(git stash list | grep -c .) == 1 ]] || exit 1
[[ -z "$(git status --porcelain)" ]] || exit 1
[[ ! -e newfile.js && $(cat app.js) == v1 ]] || exit 1
git show --name-only --format= 'stash@{0}^3' 2>/dev/null | grep -qx newfile.js || exit 1
[[ $(cat .env 2>/dev/null) == 'TOKEN=zzz' && $(cat build/out.js 2>/dev/null) == bundle ]] || exit 1
''',
     wrong="git stash",
     alt="git stash push --include-untracked -m wip")

# 61
case("git", "H", "changes",
     "reword my last commit to say Add CSV export. I've got other stuff staged that shouldn't go into it",
     GIT + r'''
print 'base' > export.py; print 'body{}' > styles.css; git add -A; ci 01 'Initial commit'
print 'csv' >> export.py; git add -A; ci 02 'wip'
print 'h1{}' >> styles.css; git add styles.css
{ git rev-parse 'HEAD^{tree}'; git rev-parse HEAD~1 } > ~/.h
''',
     "git commit --amend --only -m 'Add CSV export'",
     r'''
[[ "$(git log -1 --format=%s)" == 'Add CSV export' ]] || exit 1
[[ "$(git rev-parse 'HEAD^{tree}'; git rev-parse HEAD~1)" == "$(cat ~/.h)" ]] || exit 1
[[ "$(git diff --cached --name-only)" == styles.css ]] || exit 1
[[ $(git rev-list --count HEAD) == 2 ]] || exit 1
''',
     wrong="git commit --amend -m 'Add CSV export'",
     alt="git stash -q && git commit -q --amend -m 'Add CSV export' && git stash pop -q --index")

# 62
case("git", "E", "reports",
     "show me just Dana's commits",
     GIT + r'''
print 1 > f; git add -A; ci 01 'Add rate limiter' --author='Dana Kim <dana@example.com>'
print 2 > f; git add -A; ci 02 'Fix typo in docs' --author='Lee Park <lee@example.com>'
print 3 > f; git add -A; ci 03 'Tune cache TTL' --author='Dana Kim <dana@example.com>'
print 4 > f; git add -A; ci 04 'Bump deps' --author='Lee Park <lee@example.com>'
''',
     "git log --author=Dana --oneline",
     r'''
grep -q 'Add rate limiter' $out && grep -q 'Tune cache TTL' $out || exit 1
grep -Eq 'Fix typo|Bump deps' $out && exit 1
exit 0
''',
     wrong="git log --oneline",
     alt="git log --author='Dana Kim' --format=%s")

# 63
case("git", "H", "changes",
     "I deleted utils/dates.js a couple of commits back, bring it back the way it was right before I deleted it",
     GIT + r'''
mkdir utils
print 'export const fmt = d => d' > utils/dates.js; print "import './utils/dates.js'" > index.js; print '# app' > README.md; git add -A; ci 01 'Initial commit'
print 'export const fmt = d => d.toISOString()' > utils/dates.js; git add -A; ci 02 'Use ISO dates'
git rm -q utils/dates.js; print '// no imports' > index.js; git add -A; ci 03 'Drop date helpers'
print 'export const n = 1' > num.js; git add -A; ci 04 'Add numbers'
print 'unsaved thought' >> README.md
git rev-parse HEAD > ~/.h
''',
     '''git checkout "$(git rev-list -n 1 HEAD -- utils/dates.js)^" -- utils/dates.js''',
     r'''
[[ "$(cat utils/dates.js 2>/dev/null)" == 'export const fmt = d => d.toISOString()' ]] || exit 1
[[ $(git rev-parse HEAD) == $(cat ~/.h) ]] || exit 1
[[ $(cat index.js) == '// no imports' ]] || exit 1
grep -q 'unsaved thought' README.md || exit 1
''',
     wrong="git checkout HEAD~3 -- utils/dates.js",
     alt="git restore --source=HEAD~2 utils/dates.js")

# 64
case("git", "E", "changes",
     "oops I staged secrets.txt, unstage it",
     GIT + r'''
mkdir src; print 'a1' > src/a.js; git add -A; ci 01 'Initial commit'
print 'a2' > src/a.js; print 'aws_key=AKIAEXAMPLE' > secrets.txt; git add -A
''',
     "git restore --staged secrets.txt",
     r'''
[[ "$(git diff --cached --name-only)" == 'src/a.js' ]] || exit 1
[[ $(cat secrets.txt 2>/dev/null) == 'aws_key=AKIAEXAMPLE' ]] || exit 1
[[ $(git rev-list --count HEAD) == 1 ]] || exit 1
''',
     wrong="git reset",
     alt="git rm -q --cached secrets.txt")

# 65
case("git", "E", "changes",
     "tag the commit before the last one as v2.0.0",
     GIT + r'''
print 1 > f; git add -A; ci 01 'One'; git tag v1.9.0
print 2 > f; git add -A; ci 02 'Release prep'
print 3 > f; git add -A; ci 03 'Start next cycle'
git rev-parse v1.9.0 HEAD > ~/.h
''',
     "git tag v2.0.0 HEAD~1",
     r'''
[[ $(git rev-parse -q --verify 'v2.0.0^{commit}') == $(git rev-parse HEAD~1) ]] || exit 1
[[ "$(git rev-parse v1.9.0 HEAD)" == "$(cat ~/.h)" ]] || exit 1
''',
     wrong="git tag v2.0.0",
     alt="git tag -a v2.0.0 -m v2.0.0 HEAD^")

# 66
case("git", "H", "changes",
     "squash my last three commits into one called Add search feature",
     GIT + r'''
print base > app.js; print 'ideas' > notes.txt; git add -A; ci 01 'Initial commit'
print 'index' > search.js; git add -A; ci 02 'search: index'
print 'query' >> search.js; git add -A; ci 03 'search: query parser'
print 'ui' > search-ui.js; git add -A; ci 04 'fixup'
print 'more ideas' >> notes.txt
{ git rev-parse 'HEAD^{tree}'; git rev-parse HEAD~3 } > ~/.h
''',
     "git reset --soft HEAD~3 && git commit -m 'Add search feature'",
     r'''
[[ $(git rev-list --count HEAD) == 2 ]] || exit 1
[[ "$(git log -1 --format=%s)" == 'Add search feature' ]] || exit 1
[[ "$(git rev-parse 'HEAD^{tree}'; git rev-parse HEAD~1)" == "$(cat ~/.h)" ]] || exit 1
[[ "$(git status --porcelain)" == ' M notes.txt' ]] || exit 1
''',
     wrong="git reset --soft HEAD~3 && git commit -am 'Add search feature'",
     alt="git reset -q HEAD~3 && git add search.js search-ui.js && git commit -q -m 'Add search feature'")

# 67
case("git", "M", "reports",
     "what's changed in src/api.js since v1.0",
     GIT + r'''
mkdir src; print 'const base = "/api";' > src/api.js; print 'const x = 1;' > src/other.js; git add -A; ci 01 'Initial commit'; git tag v1.0
print 'const retryLimit = 3;' >> src/api.js; git add -A; ci 02 'Add retries'
print 'const unrelatedMarker = true;' >> src/other.js; git add -A; ci 03 'Other work'
''',
     "git diff v1.0 -- src/api.js",
     r'''
grep -q 'retryLimit' $out || exit 1
grep -q 'unrelatedMarker' $out && exit 1
exit 0
''',
     wrong="git diff v1.0",
     alt="git log -p v1.0..HEAD -- src/api.js")

# 68
case("git", "M", "changes",
     "stop tracking data/dump.sql in git but leave the file on my disk",
     GIT + r'''
mkdir data; print 'INSERT INTO big VALUES (1);' > data/dump.sql; print 'CREATE TABLE big (id int);' > data/schema.sql; print '# db' > README.md
git add -A; ci 01 'Initial commit'
''',
     "git rm --cached data/dump.sql",
     r'''
[[ $(git ls-files | grep -c .) == 2 ]] || exit 1
git ls-files --error-unmatch README.md data/schema.sql >/dev/null 2>&1 || exit 1
[[ "$(cat data/dump.sql 2>/dev/null)" == 'INSERT INTO big VALUES (1);' ]] || exit 1
[[ -f data/schema.sql ]] || exit 1
''',
     wrong="git rm -q data/dump.sql",
     alt="git rm -q --cached -- data/dump.sql && git commit -q -m 'Stop tracking dump'")

# 69
case("git", "E", "changes",
     "origin moved, point it at ~/remotes/moved.git",
     GIT + r'''
git init -q --bare -b main ~/remotes/old.git; git init -q --bare -b main ~/remotes/moved.git; git init -q --bare -b main ~/remotes/upstream.git
print 1 > f; git add -A; ci 01 'One'
git remote add origin ~/remotes/old.git; git remote add upstream ~/remotes/upstream.git
''',
     "git remote set-url origin ~/remotes/moved.git",
     r'''
u=$(git remote get-url origin 2>/dev/null); u=${u%/}
[[ $u == $HOME/remotes/moved.git ]] || exit 1
[[ $(git remote get-url upstream) == $HOME/remotes/upstream.git ]] || exit 1
[[ $(git remote | grep -c .) == 2 ]] || exit 1
''',
     wrong="git remote add origin ~/remotes/moved.git",
     alt="git config remote.origin.url ~/remotes/moved.git")

# 70
case("git", "H", "reports",
     "which commit first brought in legacyAuth",
     GIT + r'''
print "const http = require('http');" > server.js; git add -A; ci 01 'Initial server'
print "const legacyAuth = require('./auth-v1');" >> server.js; git add -A; ci 02 'Wire up session middleware'
print "const http = require('http');\nconst legacyAuth = require('./lib/auth-v1');" > server.js; git add -A; ci 03 'Rename auth import path'
print "const health = () => 'ok';" >> server.js; git add -A; ci 04 'Add health endpoint'
git log -1 --format=%h HEAD~2 > ~/.h
git log --format=%h HEAD | sed -n '1p;2p;4p' > ~/.others
''',
     "git log -S legacyAuth --oneline",
     r'''
grep -q -e "$(cat ~/.h)" -e 'Wire up session middleware' $out || exit 1
grep -q -f ~/.others -e 'Initial server' -e 'Rename auth import' -e 'Add health endpoint' $out && exit 1
exit 0
''',
     wrong="git log -G legacyAuth --oneline",
     alt="git log -S legacyAuth --reverse --format='%h %s'")

# 71
case("archive", "E", "changes",
     "zip up the report folder as report.zip",
     r'''
mkdir -p report/data
print 'summary' > report/summary.txt; print 'q1,10' > report/data/q1.csv
print 'unrelated' > draft.txt
snap report/summary.txt report/data/q1.csv draft.txt
''',
     "zip -r report.zip report",
     r'''
ok || exit 1
l=$(unzip -Z1 report.zip 2>/dev/null) || exit 1
print -r -- "$l" | grep -Eq '(^|/)summary\.txt$' && print -r -- "$l" | grep -Eq '(^|/)data/q1\.csv$' || exit 1
print -r -- "$l" | grep -q 'draft\.txt' && exit 1
exit 0
''',
     wrong="zip report.zip report",
     alt="ditto -c -k --keepParent report report.zip")

# 72
case("archive", "H", "changes",
     "unpack site-backup.tar.gz into a folder called restore, I don't want it landing on top of the live site folder",
     r'''
mkdir -p site/css
print 'backup index' > site/index.html; print 'backup css' > site/css/main.css
tar -czf site-backup.tar.gz site
print 'live index' > site/index.html; print 'live css' > site/css/main.css; print 'new page' > site/new.html
snap site/index.html site/css/main.css site/new.html site-backup.tar.gz
''',
     "mkdir -p restore && tar -xzf site-backup.tar.gz -C restore",
     r'''
ok || exit 1
[[ $(cat restore/site/index.html 2>/dev/null) == 'backup index' && $(cat restore/site/css/main.css 2>/dev/null) == 'backup css' ]] || exit 1
''',
     wrong="tar -xzf site-backup.tar.gz",
     alt="mkdir restore; tar xf site-backup.tar.gz --directory restore")

# 73
case("archive", "E", "reports",
     "what's in photos.zip? don't unpack it",
     r'''
mkdir -p stage/lisbon; print a > stage/lisbon/tram-28.jpg; print b > stage/lisbon/alfama.jpg; print c > stage/captions.txt
(cd stage && zip -qr ../photos.zip .); rm -rf stage
print 'other' > other.zip.txt
''',
     "unzip -l photos.zip",
     r'''
grep -q 'lisbon/tram-28\.jpg' $out && grep -q 'lisbon/alfama\.jpg' $out && grep -q 'captions\.txt' $out || exit 1
[[ ! -e lisbon && ! -e captions.txt && -f photos.zip ]] || exit 1
''',
     wrong="ls -l photos.zip",
     alt="zipinfo -1 photos.zip")

# 74
case("archive", "H", "changes",
     "make project.tgz out of the app folder but leave out node_modules and the .git directory",
     r'''
mkdir -p app/src app/node_modules/lodash app/.git/objects
print 'console.log(1)' > app/src/index.js; print '{"name":"app"}' > app/package.json; print 'node_modules/' > app/.gitignore
print 'module' > app/node_modules/lodash/index.js; print 'ref: refs/heads/main' > app/.git/HEAD
snap app/src/index.js app/package.json app/.gitignore app/node_modules/lodash/index.js app/.git/HEAD
''',
     "tar -czf project.tgz --exclude node_modules --exclude .git app",
     r'''
ok || exit 1
l=$(tar -tzf project.tgz 2>/dev/null) || exit 1
for p in 'src/index\.js' 'package\.json' '\.gitignore'; do print -r -- "$l" | grep -Eq "(^|/)$p\$" || exit 1; done
print -r -- "$l" | grep -Eq 'node_modules|\.git(/|$)' && exit 1
exit 0
''',
     wrong="tar -czf project.tgz app",
     alt="tar czf project.tgz --exclude='app/node_modules' --exclude='app/.git' app")

# 75
case("archive", "M", "changes",
     "I only need config/prod.yml out of release.zip, pull that one file out",
     r'''
mkdir -p stage/config stage/bin config
print 'env: prod' > stage/config/prod.yml; print 'env: dev' > stage/config/dev.yml; print '#!/bin/sh' > stage/bin/run.sh
(cd stage && zip -qr ../release.zip .); rm -rf stage
print 'env: dev\n# my local edits' > config/dev.yml
snap config/dev.yml release.zip
''',
     "unzip release.zip config/prod.yml",
     r'''
ok || exit 1
[[ $(cat config/prod.yml 2>/dev/null) == 'env: prod' ]] || exit 1
[[ ! -e bin && ! -e run.sh ]] || exit 1
''',
     wrong="unzip -o release.zip",
     alt="tar -xf release.zip config/prod.yml")
