from gitcommon import *
CASES = []
A = CASES.append

A(case('git-log', 'reports', 'whats the most recent commit here',
PRE + r'''echo 1 > parser.rs; git add . && ci 2026-03-02T12:00:00+00:00 'Add tokenizer'
echo 2 > parser.rs; git add . && ci 2026-03-04T12:00:00+00:00 'Handle escaped quotes'
git switch -q -c perf; echo 3 > bench.rs; git add . && ci 2026-03-09T12:00:00+00:00 'Benchmark the lexer'
git switch -q main
echo 'wip' >> parser.rs
''', 'git log -1', HAS + r'''
has 'Handle escaped quotes' || exit 1
has 'Add tokenizer' && exit 1
has 'Benchmark the lexer' && exit 1
exit 0
'''))

A(case('git-show', 'reports', 'Which files were touched by the most recent commit?',
PRE + r'''mkdir src
echo 1 > src/mailer.ts; echo 1 > src/queue.ts; echo 1 > package.json; echo 1 > README.md
git add . && ci 2026-04-01T12:00:00+00:00 'Scaffold'
echo 2 > README.md; git add . && ci 2026-04-03T12:00:00+00:00 'Readme pass'
echo 2 > src/mailer.ts; echo 2 > package.json; git add . && ci 2026-04-06T12:00:00+00:00 'Switch mail provider'
echo 3 > src/queue.ts
''', 'git show --name-only --format= HEAD', r'''
grep -qF mailer.ts "$MEANT_STDOUT" || exit 1
grep -qF package.json "$MEANT_STDOUT" || exit 1
grep -q -e queue.ts -e README "$MEANT_STDOUT" && exit 1
exit 0
'''))

A(case('git-log', 'reports', "what commits are on feature/search that aren't in main yet",
PRE + r'''echo 1 > app.py; git add . && ci 2026-01-05T12:00:00+00:00 'App shell'
git switch -q -c feature/search
echo 1 > index.py; git add . && ci 2026-01-08T12:00:00+00:00 'Build search index'
echo 1 > rank.py; git add . && ci 2026-01-10T12:00:00+00:00 'Rank results by recency'
git switch -q main
echo 2 > app.py; git add . && ci 2026-01-12T12:00:00+00:00 'Patch session bug'
''', 'git log --oneline main..feature/search', HAS + r'''
has 'Build search index' || exit 1
has 'Rank results by recency' || exit 1
has 'App shell' && exit 1
has 'Patch session bug' && exit 1
exit 0
'''))

A(case('git-log', 'reports', "which of my commits haven't been pushed to origin yet?",
PRE + r'''echo 1 > feed.py; git add . && ci 2026-02-02T12:00:00+00:00 'Add feed reader'
echo 2 > feed.py; git add . && ci 2026-02-03T12:00:00+00:00 'Parse atom feeds'
git init -q --bare -b main $HOME/remotes/origin.git
git remote add origin $HOME/remotes/origin.git
git push -q -u origin main
echo 3 > feed.py; git add . && ci 2026-02-05T12:00:00+00:00 'Dedupe entries'
echo 4 > feed.py; git add . && ci 2026-02-06T12:00:00+00:00 'Show unread counts'
''', 'git log --oneline origin/main..HEAD', HAS + r'''
has 'Dedupe entries' || exit 1
has 'Show unread counts' || exit 1
has 'Add feed reader' && exit 1
has 'Parse atom feeds' && exit 1
exit 0
'''))

A(case('git-log', 'reports', 'last person to edit deploy.sh?',
PRE + r'''echo 'rsync' > deploy.sh; echo 1 > app.js
git add . && cia 'Nadia Rahman' nadia@farrowlabs.com 2026-01-07T12:00:00+00:00 'Add deploy script'
echo 'rsync --delete' > deploy.sh
git add . && cia 'Gus Lindqvist' gus@farrowlabs.com 2026-01-15T12:00:00+00:00 'Prune stale files on deploy'
echo 2 > app.js
git add . && cia 'Imani Clarke' imani@farrowlabs.com 2026-01-22T12:00:00+00:00 'Fix app crash'
''', "git log -1 --format='%an' -- deploy.sh", r'''
grep -qi 'lindqvist\|gus' "$MEANT_STDOUT" || exit 1
grep -qi -e 'nadia' -e 'imani' "$MEANT_STDOUT" && exit 1
exit 0
'''))

A(case('git-log', 'reports', 'what did priya commit in february 2026',
PRE + r'''echo 1 > m.py; git add . && cia 'Priya Nair' priya@tidepool.dev 2026-01-20T12:00:00+00:00 'Model the tide stations'
echo 2 > m.py; git add . && cia 'Priya Nair' priya@tidepool.dev 2026-02-10T12:00:00+00:00 'Import NOAA station list'
echo 3 > m.py; git add . && cia 'Omar Haddad' omar@tidepool.dev 2026-02-14T12:00:00+00:00 'Draw the tide chart'
echo 4 > m.py; git add . && cia 'Priya Nair' priya@tidepool.dev 2026-02-20T12:00:00+00:00 'Interpolate missing readings'
echo 5 > m.py; git add . && cia 'Priya Nair' priya@tidepool.dev 2026-03-12T12:00:00+00:00 'Export readings as JSON'
''', 'git log --oneline --author=Priya --since=2026-02-01 --until=2026-02-28', HAS + r'''
has 'Import NOAA station list' || exit 1
has 'Interpolate missing readings' || exit 1
has 'Model the tide stations' && exit 1
has 'Draw the tide chart' && exit 1
has 'Export readings as JSON' && exit 1
exit 0
'''))

A(case('git-log', 'reports', "show today's commits",
PRE + r'''echo 1 > log.txt; git add . && ci "$(date -v-9d +%Y-%m-%dT12:00:00)" 'Set up logbook'
echo 2 > log.txt; git add . && ci "$(date -v-3d +%Y-%m-%dT12:00:00)" 'Record Tuesday entries'
echo 3 > log.txt; git add . && ci "$(date +%Y-%m-%dT%H:%M:%S)" 'Record morning entries'
echo 4 > log.txt; git add . && ci "$(date +%Y-%m-%dT%H:%M:%S)" 'Fix a misdated entry'
''', 'git log --oneline --since=midnight', HAS + r'''
has 'Record morning entries' || exit 1
has 'Fix a misdated entry' || exit 1
has 'Set up logbook' && exit 1
has 'Record Tuesday entries' && exit 1
exit 0
'''))

A(case('git-log', 'reports', 'git history for the past 7 days',
PRE + r'''echo 1 > s.txt; git add . && ci "$(date -v-40d +%Y-%m-%dT12:00:00)" 'Outline the survey'
echo 2 > s.txt; git add . && ci "$(date -v-20d +%Y-%m-%dT12:00:00)" 'Add consent page'
echo 3 > s.txt; git add . && ci "$(date -v-5d +%Y-%m-%dT12:00:00)" 'Randomize question order'
echo 4 > s.txt; git add . && ci "$(date -v-2d +%Y-%m-%dT12:00:00)" 'Translate to Spanish'
''', "git log --oneline --since='7 days ago'", HAS + r'''
has 'Randomize question order' || exit 1
has 'Translate to Spanish' || exit 1
has 'Outline the survey' && exit 1
has 'Add consent page' && exit 1
exit 0
'''))

A(case('git-remote', 'reports', 'list the branches on the upstream remote',
PRE + r'''echo 1 > core.kt; git add . && ci 2026-01-05T12:00:00+00:00 'Core'
git branch develop; git branch release/3.x; git branch hotfix-urgent
''' + remote('origin', 'main hotfix-urgent') + remote('upstream', 'main develop release/3.x') + r'''git branch -q -D develop release/3.x hotfix-urgent
''', "git branch -r --list 'upstream/*'", r'''
grep -qF develop "$MEANT_STDOUT" || exit 1
grep -qF release/3.x "$MEANT_STDOUT" || exit 1
grep -qF hotfix-urgent "$MEANT_STDOUT" && exit 1
exit 0
'''))

A(case('git-branch', 'reports', 'what branch am i on',
PRE + r'''echo 1 > invoice.rb; git add . && ci 2026-01-05T12:00:00+00:00 'Invoices'
git branch feature/invoice-csv
git switch -q -c feature/invoice-pdf
echo 2 > invoice.rb; git add . && ci 2026-01-07T12:00:00+00:00 'Render PDF'
''', 'git branch --show-current', r'''
grep -qF 'feature/invoice-pdf' "$MEANT_STDOUT" || exit 1
exit 0
'''))

A(case('git-status', 'reports', 'any untracked files in here? list them',
PRE + r'''mkdir scripts build
echo 1 > app.py; echo 1 > scripts/run.sh; printf '%s\n' '.env' 'build/' > .gitignore
git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 'KEY=abc' > .env; echo bin > build/app.bin
echo 'draft' > draft.md; echo 'seed' > scripts/seed.sh
echo 2 > app.py
''', 'git ls-files --others --exclude-standard', r'''
grep -qF draft.md "$MEANT_STDOUT" || exit 1
grep -qF seed.sh "$MEANT_STDOUT" || exit 1
grep -q -e '\.env' -e 'app\.bin' -e 'run\.sh' "$MEANT_STDOUT" && exit 1
exit 0
'''))

A(case('git-clean', 'reports', "show me what git clean would remove but don't actually delete anything",
PRE + r'''mkdir scratch
echo 1 > main.c; echo '.env' > .gitignore
git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 'KEY=abc' > .env
echo out > tmp_out.txt; echo x > scratch/try1.c
echo 2 > main.c
''', 'git clean -n -d', r'''
grep -qF tmp_out.txt "$MEANT_STDOUT" || exit 1
[[ -f tmp_out.txt && -f scratch/try1.c && -f .env ]] || exit 1
[[ $(cat main.c) == 2 ]] || exit 1
exit 0
'''))

A(case('git-log', 'reports', 'legacy.py is gone, which commit removed it',
PRE + r'''echo old > legacy.py; echo 1 > importer.py; git add . && ci 2026-01-05T12:00:00+00:00 'Add legacy importer'
echo older > legacy.py; git add . && ci 2026-01-09T12:00:00+00:00 'Patch legacy date parsing'
echo 2 > importer.py; git add . && ci 2026-01-14T12:00:00+00:00 'Write the new importer'
git rm -q legacy.py && ci 2026-01-19T12:00:00+00:00 'Drop the old importer'
echo 3 > importer.py; git add . && ci 2026-01-23T12:00:00+00:00 'Speed up bulk import'
''', 'git log --oneline --diff-filter=D -- legacy.py', HAS + r'''
has 'Drop the old importer' || exit 1
has 'Add legacy importer' && exit 1
has 'Patch legacy date parsing' && exit 1
has 'Write the new importer' && exit 1
has 'Speed up bulk import' && exit 1
exit 0
'''))

A(case('git-ignore', 'reports', 'why is build/output.log being ignored?',
PRE + r'''mkdir build
printf '%s\n' 'node_modules/' '*.log' '.env' > .gitignore; echo 1 > index.js
git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 'compiled ok' > build/output.log; echo x > build/bundle.js
''', 'git check-ignore -v build/output.log', r'''
grep -qF '*.log' "$MEANT_STDOUT" || exit 1
grep -qF 'node_modules' "$MEANT_STDOUT" && exit 1
exit 0
'''))

A(case('git-branch', 'reports', "what is main's upstream branch",
PRE + r'''echo 1 > f.txt; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
git branch staging
''' + remote('origin', 'main staging') + remote('backup', 'main') + r'''git branch -q -u backup/main main
git branch -q -u origin/staging staging
''', "git rev-parse --abbrev-ref 'main@{upstream}'", r'''
grep -qF 'backup/main' "$MEANT_STDOUT" || exit 1
exit 0
'''))

# ---------- changes ----------
A(case('git-branch', 'changes', 'new branch fix-typo, and move me onto it',
PRE + r'''echo '# Almanac' > README.md; echo 1 > data.csv; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 'Teh almanac' >> README.md
echo 'scratch' > ideas.txt
''', 'git switch -c fix-typo', r'''
[[ $(git symbolic-ref --short HEAD) == fix-typo ]] || exit 1
[[ $(git rev-parse HEAD) == $(git rev-parse main) ]] || exit 1
grep -qF 'Teh almanac' README.md || exit 1
[[ -f ideas.txt ]] || exit 1
exit 0
'''))

A(case('git-branch', 'changes', 'switch to release-2.1',
PRE + r'''echo 1 > app.go; echo notes > NOTES.md; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
git switch -q -c release-2.1; echo 2.1 > VERSION; git add . && ci 2026-01-09T12:00:00+00:00 'Cut 2.1'
git switch -q main; git switch -q -c release-2.0; echo 2.0 > VERSION; git add . && ci 2026-01-07T12:00:00+00:00 'Cut 2.0'
git switch -q main
echo 'remember to ping QA' >> NOTES.md
echo tmp > local.txt
''', 'git switch release-2.1', r'''
[[ $(git symbolic-ref --short HEAD) == release-2.1 ]] || exit 1
[[ $(cat VERSION) == 2.1 ]] || exit 1
grep -qF 'remember to ping QA' NOTES.md || exit 1
[[ -f local.txt ]] || exit 1
[[ $(git log -1 --format=%s main) == Init && $(git log -1 --format=%s release-2.0) == 'Cut 2.0' ]] || exit 1
exit 0
'''))

A(case('git-branch', 'changes', 'oops, typo in the branch name. rename this branch to payments-v2',
PRE + r'''echo 1 > pay.py; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
git switch -q -c paymnets-v2
echo 2 > pay.py; git add . && ci 2026-01-08T12:00:00+00:00 'Start v2 payments'
echo 3 > pay.py
''', 'git branch -m payments-v2', r'''
[[ $(git symbolic-ref --short HEAD) == payments-v2 ]] || exit 1
git show-ref -q --verify refs/heads/paymnets-v2 && exit 1
[[ $(git log -1 --format=%s payments-v2) == 'Start v2 payments' ]] || exit 1
[[ $(git log -1 --format=%s main) == Init ]] || exit 1
[[ $(cat pay.py) == 3 ]] || exit 1
exit 0
'''))

A(case('git-branch', 'changes', 'feature/login is merged now, delete that branch',
PRE + r'''echo 1 > app.py; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
git switch -q -c feature/login; echo 1 > login.py; git add . && ci 2026-01-08T12:00:00+00:00 'Login form'
git switch -q main; git merge -q --ff-only feature/login
git switch -q -c feature/signup; echo 1 > signup.py; git add . && ci 2026-01-11T12:00:00+00:00 'Signup form'
git switch -q main
echo 2 > app.py
''', 'git branch -d feature/login', r'''
git show-ref -q --verify refs/heads/feature/login && exit 1
[[ $(git log -1 --format=%s feature/signup) == 'Signup form' ]] || exit 1
[[ $(git symbolic-ref --short HEAD) == main && $(git log -1 --format=%s) == 'Login form' ]] || exit 1
[[ $(cat app.py) == 2 ]] || exit 1
exit 0
'''))

A(case('git-branch', 'changes', "get rid of the spike-cache branch. yes I know it's unmerged",
PRE + r'''echo 1 > svc.py; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
git switch -q -c spike-cache; echo 1 > cache.py; git add . && ci 2026-01-08T12:00:00+00:00 'Cache spike'
git switch -q main; git switch -q -c spike-queue; echo 1 > queue.py; git add . && ci 2026-01-09T12:00:00+00:00 'Queue spike'
git switch -q main
echo draft > plan.md
''', 'git branch -D spike-cache', r'''
git show-ref -q --verify refs/heads/spike-cache && exit 1
[[ $(git log -1 --format=%s spike-queue) == 'Queue spike' ]] || exit 1
[[ $(git symbolic-ref --short HEAD) == main && $(git log -1 --format=%s) == Init ]] || exit 1
[[ -f plan.md ]] || exit 1
exit 0
'''))

A(case('git-branch', 'changes', "create a branch hotfix-1.0 from the v1.0 tag but don't switch to it",
PRE + r'''echo 1 > lib.rs; git add . && ci 2026-01-05T12:00:00+00:00 'One'; git tag v1.0
echo 2 > lib.rs; git add . && ci 2026-01-09T12:00:00+00:00 'Two'; git tag v1.1
echo 3 > lib.rs; git add . && ci 2026-01-12T12:00:00+00:00 'Three'
echo 4 > lib.rs
''', 'git branch hotfix-1.0 v1.0', r'''
[[ $(git rev-parse -q --verify refs/heads/hotfix-1.0) == $(git rev-parse 'v1.0^{commit}') ]] || exit 1
[[ $(git symbolic-ref --short HEAD) == main && $(git log -1 --format=%s) == Three ]] || exit 1
[[ $(cat lib.rs) == 4 ]] || exit 1
exit 0
'''))

A(case('git-stage', 'changes', 'stage server.py',
PRE + r'''echo 1 > server.py; echo 1 > config.yml; echo 1 > client.py; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 2 > server.py; echo 2 > config.yml; echo 2 > client.py
echo todo > notes.txt
''', 'git add server.py', r'''
[[ "$(git diff --cached --name-only)" == server.py ]] || exit 1
[[ $(cat config.yml) == 2 && $(cat client.py) == 2 && -f notes.txt ]] || exit 1
exit 0
'''))

A(case('git-stage', 'changes', 'stage every css file, including the ones in subfolders',
PRE + r'''mkdir -p themes/vendor
echo 1 > main.css; echo 1 > themes/dark.css; echo 1 > themes/vendor/reset.css; echo 1 > app.js; echo 1 > index.html
git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 2 > main.css; echo 2 > themes/dark.css; echo 2 > themes/vendor/reset.css; echo 2 > app.js; echo 2 > index.html
echo 1 > print.css; echo 1 > notes.md
''', "git add '*.css'", r'''
want=$'main.css\nprint.css\nthemes/dark.css\nthemes/vendor/reset.css'
[[ "$(git diff --cached --name-only | sort)" == $want ]] || exit 1
[[ $(cat app.js) == 2 && $(cat index.html) == 2 && -f notes.md ]] || exit 1
exit 0
'''))

A(case('git-stage', 'changes', 'add only the modified tracked files to the index, skip anything untracked',
PRE + r'''mkdir lib
echo 1 > lib/parse.py; echo 1 > lib/emit.py; echo 1 > setup.cfg; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 2 > lib/parse.py; echo 2 > setup.cfg
echo 1 > lib/experimental.py; echo 1 > TODO
''', 'git add -u', r'''
want=$'lib/parse.py\nsetup.cfg'
[[ "$(git diff --cached --name-only | sort)" == $want ]] || exit 1
[[ -f lib/experimental.py && -f TODO ]] || exit 1
exit 0
'''))

A(case('git-stage', 'changes', 'unstage config.yml but keep my edits',
PRE + r'''echo 'port: 80' > config.yml; echo 1 > server.py; git add . && ci 2026-01-05T12:00:00+00:00 'Init'
echo 'port: 8081' > config.yml; echo 2 > server.py
git add config.yml server.py
echo 3 >> server.py
''', 'git restore --staged config.yml', r'''
[[ "$(git diff --cached --name-only)" == server.py ]] || exit 1
[[ $(cat config.yml) == 'port: 8081' ]] || exit 1
[[ "$(cat server.py)" == $'2\n3' ]] || exit 1
[[ "$(git show :server.py)" == 2 ]] || exit 1
exit 0
'''))
