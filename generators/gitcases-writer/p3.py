from gitcommon import *
CASES = []
A = CASES.append
FILES = r'''headfiles() { git show --name-only --format= HEAD | sort | tr '\n' ' '; }
staged() { git diff --cached --name-only | sort | tr '\n' ' '; }
unstaged() { git diff --name-only | sort | tr '\n' ' '; }
subj() { git log -1 --format=%s ${1:-HEAD}; }
'''

A(case('git-stage', 'changes', 'unstage everything',
PRE + r'''echo 1 > a.py; echo 1 > c.py; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 2 > a.py; echo 1 > b.py; git add a.py b.py
echo 2 > c.py; echo 3 >> a.py
echo x > untracked.log
''', 'git restore --staged .', FILES + r'''
git diff --cached --quiet || exit 1
[[ "$(cat a.py)" == $'2\n3' && $(cat b.py) == 1 && $(cat c.py) == 2 && -f untracked.log ]] || exit 1
[[ $(subj) == Init ]] || exit 1
exit 0
'''))

A(case('git-commit', 'changes', "commit what's staged with the message Fix login redirect",
PRE + r'''echo 1 > login.py; echo 1 > session.py; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 2 > login.py; git add login.py
echo 2 > session.py
echo x > scratch.txt
''', "git commit -m 'Fix login redirect'", FILES + r'''
[[ $(subj) == 'Fix login redirect' && $(subj HEAD~1) == Init ]] || exit 1
[[ $(headfiles) == 'login.py ' ]] || exit 1
[[ $(unstaged) == 'session.py ' && $(cat session.py) == 2 ]] || exit 1
[[ -f scratch.txt && -z $(git ls-files scratch.txt) ]] || exit 1
exit 0
'''))

A(case('git-commit', 'changes', 'commit all tracked changes w/ message Bump deps',
PRE + r'''echo 1 > package.json; echo 1 > package-lock.json; echo 1 > index.js; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 2 > package.json; git add package.json
echo 2 > package-lock.json
echo 'console.log(1)' > scratch.js
''', "git commit -am 'Bump deps'", FILES + r'''
[[ $(subj) == 'Bump deps' && $(subj HEAD~1) == Init ]] || exit 1
[[ $(headfiles) == 'package-lock.json package.json ' ]] || exit 1
[[ -f scratch.js && -z $(git ls-files scratch.js) ]] || exit 1
exit 0
'''))

A(case('git-commit', 'changes', "typo in my last commit message, it should say 'Add rate limiter'",
PRE + r'''echo 1 > app.py; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 1 > limiter.py; git add . && ci 2026-01-08T12:00:00+00:00 'Add rate limter'
echo 'tune burst size' > TODO.md
echo 2 > app.py
''', "git commit --amend -m 'Add rate limiter'", FILES + r'''
[[ $(subj) == 'Add rate limiter' && $(subj HEAD~1) == Init ]] || exit 1
[[ $(git rev-list --count HEAD) == 2 ]] || exit 1
[[ $(headfiles) == 'limiter.py ' ]] || exit 1
[[ $(unstaged) == 'app.py ' && $(cat app.py) == 2 && -f TODO.md ]] || exit 1
exit 0
'''))

A(case('git-commit', 'changes', "reword my last commit to 'Document the API' but don't pull in the stuff I already have staged",
PRE + r'''mkdir docs
echo 1 > billing.py; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 1 > docs/api.md; git add . && ci 2026-01-08T12:00:00+00:00 'wip docs'
echo 2 > billing.py; git add billing.py
''', "git commit --amend --only -m 'Document the API'", FILES + r'''
[[ $(subj) == 'Document the API' && $(subj HEAD~1) == Init ]] || exit 1
[[ $(git rev-list --count HEAD) == 2 ]] || exit 1
[[ $(headfiles) == 'docs/api.md ' ]] || exit 1
[[ $(staged) == 'billing.py ' && $(cat billing.py) == 2 ]] || exit 1
exit 0
'''))

A(case('git-commit', 'changes', 'I forgot to include tests/test_api.py in the last commit. Add it to that commit and keep the message as is.',
PRE + r'''mkdir tests
echo 1 > api.py; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 1 > tests/conftest.py; git add . && ci 2026-01-08T12:00:00+00:00 'Add API tests'
echo 1 > tests/test_api.py
echo 2 > api.py
echo x > tests/scratch_notes.txt
''', 'git add tests/test_api.py && git commit --amend --no-edit', FILES + r'''
[[ $(subj) == 'Add API tests' && $(subj HEAD~1) == Init ]] || exit 1
[[ $(git rev-list --count HEAD) == 2 ]] || exit 1
[[ $(headfiles) == 'tests/conftest.py tests/test_api.py ' ]] || exit 1
[[ $(unstaged) == 'api.py ' && $(cat api.py) == 2 ]] || exit 1
[[ -f tests/scratch_notes.txt && -z $(git ls-files tests/scratch_notes.txt) ]] || exit 1
exit 0
'''))

A(case('git-undo', 'changes', 'undo my last commit but keep the changes',
PRE + r'''echo v1 > report.py; echo 1 > chart.py; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo v2 > report.py; git add . && ci 2026-01-08T12:00:00+00:00 'Quarterly totals'
echo v3 > report.py; echo 1 > totals.sql; git add . && ci 2026-01-11T12:00:00+00:00 'Half-baked yearly totals'
echo 2 > chart.py
echo x > scratch.txt
''', 'git reset --soft HEAD~1', FILES + r'''
[[ $(subj) == 'Quarterly totals' ]] || exit 1
[[ $(git rev-list --count HEAD) == 2 ]] || exit 1
[[ $(cat report.py) == v3 && $(cat totals.sql) == 1 ]] || exit 1
[[ $(cat chart.py) == 2 && -f scratch.txt ]] || exit 1
exit 0
'''))

A(case('git-undo', 'changes', "nuke the last commit, I don't want those changes at all",
PRE + r'''echo v1 > engine.lua; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo v2 > engine.lua; git add . && ci 2026-01-08T12:00:00+00:00 'Physics tick'
git branch stable
echo v3 > engine.lua; echo 1 > hacks.lua; git add . && ci 2026-01-11T12:00:00+00:00 'Bad experiment'
echo stashme >> engine.lua; git stash push -q -m 'particle idea'
echo x > levels.txt
''', 'git reset --hard HEAD~1', FILES + r'''
[[ $(subj) == 'Physics tick' && $(git rev-list --count HEAD) == 2 ]] || exit 1
[[ $(cat engine.lua) == v2 && ! -e hacks.lua ]] || exit 1
[[ -f levels.txt ]] || exit 1
[[ $(git stash list | wc -l) -eq 1 && $(subj stable) == 'Physics tick' ]] || exit 1
exit 0
'''))

A(case('git-undo', 'changes', "drop the last commit and its changes, but don't touch my uncommitted edits to notes.md",
PRE + r'''echo v1 > solver.jl; echo 'notes' > notes.md; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo v2 > solver.jl; git add . && ci 2026-01-08T12:00:00+00:00 'Wrong approach'
echo 'try simplex next' >> notes.md
echo x > data.tmp
''', 'git reset --keep HEAD~1', FILES + r'''
[[ $(subj) == Init && $(git rev-list --count HEAD) == 1 ]] || exit 1
[[ $(cat solver.jl) == v1 ]] || exit 1
grep -qF 'try simplex next' notes.md || exit 1
[[ -f data.tmp ]] || exit 1
exit 0
'''))

A(case('git-restore', 'changes', 'discard my changes to styles.css only',
PRE + r'''echo 'a{}' > styles.css; echo 1 > index.html; echo 1 > app.js; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 'a{color:red}' > styles.css; echo 2 > index.html; echo 2 > app.js
git add app.js
echo x > mock.png
''', 'git restore styles.css', FILES + r'''
[[ $(cat styles.css) == 'a{}' ]] || exit 1
[[ $(unstaged) == 'index.html ' && $(cat index.html) == 2 ]] || exit 1
[[ $(staged) == 'app.js ' && $(cat app.js) == 2 && -f mock.png ]] || exit 1
exit 0
'''))

A(case('git-restore', 'changes', 'put app.js back to the last committed version, staged changes too',
PRE + r'''echo 1 > app.js; echo 1 > router.js; echo 1 > store.js; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 2 > app.js; echo 2 > router.js; git add app.js router.js
echo 3 > app.js; echo 2 > store.js
''', 'git restore --staged --worktree app.js', FILES + r'''
[[ $(cat app.js) == 1 && -z $(git status --porcelain app.js) ]] || exit 1
[[ $(staged) == 'router.js ' && $(cat router.js) == 2 ]] || exit 1
[[ $(unstaged) == 'store.js ' && $(cat store.js) == 2 ]] || exit 1
exit 0
'''))

A(case('git-restore', 'changes', 'i deleted schema.sql by accident, get it back',
PRE + r'''printf '%s\n' 'CREATE TABLE users (id int);' 'CREATE TABLE orders (id int);' > schema.sql
echo 1 > seed.sql; echo 1 > migrate.sh; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
rm schema.sql
echo 2 > seed.sql
echo x > dump.bak
''', 'git restore schema.sql', FILES + r'''
[[ $(wc -l < schema.sql) -eq 2 ]] || exit 1
grep -qF 'CREATE TABLE orders' schema.sql || exit 1
[[ $(cat seed.sql) == 2 && -f dump.bak ]] || exit 1
[[ $(subj) == Init ]] || exit 1
exit 0
'''))

A(case('git-restore', 'changes', 'bring back legacy.py, it was deleted two commits ago',
PRE + r'''echo 'def old_import(): pass' > legacy.py; echo 1 > importer.py; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 2 > importer.py; git add . && ci 2026-01-08T12:00:00+00:00 'New importer'
git rm -q legacy.py && ci 2026-01-10T12:00:00+00:00 'Remove legacy importer'
echo 3 > importer.py; git add . && ci 2026-01-12T12:00:00+00:00 'Importer polish'
echo 4 > importer.py
echo x > notes.txt
''', 'git restore --source=HEAD~2 legacy.py', FILES + r'''
[[ $(cat legacy.py) == 'def old_import(): pass' ]] || exit 1
[[ $(subj) == 'Importer polish' && $(git rev-list --count HEAD) == 4 ]] || exit 1
[[ $(cat importer.py) == 4 && -f notes.txt ]] || exit 1
exit 0
'''))

A(case('git-stash', 'changes', 'stash my changes',
PRE + r'''echo 1 > nav.tsx; echo 1 > footer.tsx; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo old >> footer.tsx; git stash push -q -m 'older footer idea'
echo 2 > nav.tsx; git add nav.tsx; echo 2 > footer.tsx
echo x > mockup.fig
''', 'git stash', FILES + r'''
[[ $(git stash list | wc -l) -eq 2 ]] || exit 1
git diff --quiet HEAD || exit 1
git stash list | sed -n 2p | grep -qF 'older footer idea' || exit 1
[[ "$(git stash show --name-only 'stash@{0}' | sort | tr '\n' ' ')" == 'footer.tsx nav.tsx ' ]] || exit 1
[[ -f mockup.fig ]] || exit 1
exit 0
'''))

A(case('git-stash', 'changes', "stash everything, including the new files I haven't added yet",
PRE + r'''echo 1 > main.py; echo '.env' > .gitignore; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 'TOKEN=abc' > .env
echo 2 > main.py
echo 1 > plugin.py
''', 'git stash -u', FILES + r'''
[[ $(git stash list | wc -l) -eq 1 ]] || exit 1
[[ -z $(git status --porcelain) ]] || exit 1
[[ ! -e plugin.py && $(cat main.py) == 1 ]] || exit 1
[[ $(git show 'stash@{0}^3:plugin.py') == 1 ]] || exit 1
[[ $(cat .env) == 'TOKEN=abc' ]] || exit 1
exit 0
'''))

A(case('git-stash', 'changes', 'pop the stash',
PRE + r'''echo 1 > grid.css; echo 1 > type.css; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 'gap: 8px' >> grid.css; git stash push -q -m 'grid gap'
echo 2 > type.css
''', 'git stash pop', FILES + r'''
[[ $(git stash list | wc -l) -eq 0 ]] || exit 1
grep -qF 'gap: 8px' grid.css || exit 1
[[ $(cat type.css) == 2 ]] || exit 1
exit 0
'''))

A(case('git-stash', 'changes', 'apply my stashed changes but keep the stash around in case I need it again',
PRE + r'''echo 1 > query.sql; echo 1 > report.sql; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo '-- add index hint' >> query.sql; git stash push -q -m 'index hint'
echo 2 > report.sql
''', 'git stash apply', FILES + r'''
[[ $(git stash list | wc -l) -eq 1 ]] || exit 1
grep -qF 'add index hint' query.sql || exit 1
[[ $(cat report.sql) == 2 ]] || exit 1
exit 0
'''))

A(case('git-stash', 'changes', 'apply the older stash, the footer links one, without removing it',
PRE + r'''echo 1 > header.html; echo 1 > footer.html; echo 1 > home.html; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo '<a>privacy</a>' >> footer.html; git stash push -q -m 'footer links'
echo '<h1>big</h1>' >> header.html; git stash push -q -m 'header tweaks'
echo 2 > home.html
''', "git stash apply 'stash@{1}'", FILES + r'''
[[ $(git stash list | wc -l) -eq 2 ]] || exit 1
grep -qF 'privacy' footer.html || exit 1
[[ $(cat header.html) == 1 && $(cat home.html) == 2 ]] || exit 1
exit 0
'''))

A(case('git-stash', 'changes', 'drop the oldest stash',
PRE + r'''echo 1 > a.md; echo 1 > b.md; echo 1 > c.md; echo 1 > d.md; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo x >> a.md; git stash push -q -m 'abandoned outline'
echo x >> b.md; git stash push -q -m 'chapter two edits'
echo x >> c.md; git stash push -q -m 'glossary draft'
echo 2 > d.md
''', "git stash drop 'stash@{2}'", FILES + r'''
[[ $(git stash list | wc -l) -eq 2 ]] || exit 1
git stash list | grep -qF 'glossary draft' || exit 1
git stash list | grep -qF 'chapter two edits' || exit 1
git stash list | grep -qF 'abandoned outline' && exit 1
[[ $(cat d.md) == 2 && $(cat a.md) == 1 ]] || exit 1
exit 0
'''))

A(case('git-stash', 'changes', 'stash just my changes to api.py and leave everything else as is',
PRE + r'''echo 1 > api.py; echo 1 > models.py; echo 1 > views.py; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 2 > api.py; echo 2 > models.py; echo 2 > views.py; git add views.py
echo x > fixtures.json
''', 'git stash push api.py', FILES + r'''
[[ $(git stash list | wc -l) -eq 1 ]] || exit 1
git stash show --name-only 'stash@{0}' | grep -qx 'api.py' || exit 1
git stash show --name-only 'stash@{0}' | grep -qx 'models.py' && exit 1
[[ $(cat api.py) == 1 && $(cat models.py) == 2 && $(cat views.py) == 2 && -f fixtures.json ]] || exit 1
[[ $(staged) == 'views.py ' ]] || exit 1
exit 0
'''))

A(case('git-tag', 'changes', 'tag this as v1.3.0',
PRE + r'''echo 1 > lib.py; git add . && ci 2026-01-05T12:00:00+00:00 'One'; git tag v1.2.0
echo 2 > lib.py; git add . && ci 2026-01-08T12:00:00+00:00 'Two'
echo 3 > lib.py
''', 'git tag v1.3.0', FILES + r'''
[[ $(git rev-parse -q --verify 'v1.3.0^{commit}') == $(git rev-parse HEAD) ]] || exit 1
[[ $(subj v1.2.0) == One && $(subj) == Two && $(cat lib.py) == 3 ]] || exit 1
exit 0
'''))

A(case('git-tag', 'changes', 'create an annotated tag v2.0 with the message Second major release',
PRE + r'''echo 1 > core.ex; git add . && ci 2026-01-05T12:00:00+00:00 'One'; git tag v1.0
echo 2 > core.ex; git add . && ci 2026-02-08T12:00:00+00:00 'Two'
''', "git tag -a v2.0 -m 'Second major release'", FILES + r'''
[[ $(git cat-file -t v2.0 2>/dev/null) == tag ]] || exit 1
[[ $(git rev-parse 'v2.0^{commit}') == $(git rev-parse HEAD) ]] || exit 1
[[ $(git tag -l --format='%(contents:subject)' v2.0) == 'Second major release' ]] || exit 1
[[ $(subj v1.0) == One ]] || exit 1
exit 0
'''))

A(case('git-tag', 'changes', 'delete the beta-1 tag locally',
PRE + r'''echo 1 > app.dart; git add . && ci 2026-01-05T12:00:00+00:00 'One'; git tag beta-1
echo 2 > app.dart; git add . && ci 2026-01-08T12:00:00+00:00 'Two'; git tag beta-2
''' + remote('origin', 'main beta-1 beta-2'),
'git tag -d beta-1', FILES + r'''
git show-ref -q --verify refs/tags/beta-1 && exit 1
git show-ref -q --verify refs/tags/beta-2 || exit 1
git --git-dir=$HOME/remotes/origin.git show-ref -q --verify refs/tags/beta-1 || exit 1
git --git-dir=$HOME/remotes/origin.git show-ref -q --verify refs/tags/beta-2 || exit 1
exit 0
'''))

A(case('git-stage', 'changes', 'I staged draft.md by mistake. take it out of the index but leave the file alone',
PRE + r'''echo 1 > post.md; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 'rough thoughts' > draft.md; echo 2 > post.md
git add draft.md post.md
''', 'git restore --staged draft.md', FILES + r'''
[[ $(staged) == 'post.md ' ]] || exit 1
[[ $(cat draft.md) == 'rough thoughts' && -z $(git ls-files draft.md) ]] || exit 1
[[ $(cat post.md) == 2 ]] || exit 1
exit 0
'''))

A(case('git-commit', 'changes', 'commit only README.md with the message Fix typo in readme, leave the other staged files staged',
PRE + r'''echo 'Teh project' > README.md; echo 1 > api.py; echo 1 > db.py; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 'The project' > README.md
echo 2 > api.py; echo 2 > db.py; git add api.py db.py
echo x > todo.txt
''', "git commit -m 'Fix typo in readme' README.md", FILES + r'''
[[ $(subj) == 'Fix typo in readme' && $(subj HEAD~1) == Init ]] || exit 1
[[ $(headfiles) == 'README.md ' ]] || exit 1
[[ $(staged) == 'api.py db.py ' && $(cat api.py) == 2 ]] || exit 1
[[ -f todo.txt && -z $(git ls-files todo.txt) ]] || exit 1
exit 0
'''))
