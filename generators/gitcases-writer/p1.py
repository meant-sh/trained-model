from gitcommon import *
CASES = []
A = CASES.append

A(case('git-status', 'reports', 'what have i changed',
PRE + r'''printf '%s\n' 'import http' 'PORT = 8080' > server.py
echo 'debug: false' > config.yml
echo '# Inventory API' > README.md
git add . && ci 2026-02-03T12:00:00+00:00 'Initial import'
echo 'PORT = 9090' >> server.py
echo 'debug: true' > config.yml
git add config.yml
echo 'call vendor about SKU feed' > notes.txt
''', 'git status', r'''
grep -qF server.py "$MEANT_STDOUT" || exit 1
grep -qF config.yml "$MEANT_STDOUT" || exit 1
grep -qF README.md "$MEANT_STDOUT" && exit 1
exit 0
'''))

A(case('git-diff', 'reports', 'just the staged diff please, not the unstaged stuff',
PRE + r'''printf '%s\n' '<html>' '<body>' '</body>' '</html>' > index.html
printf '%s\n' 'body {' '  margin: 0;' '}' > styles.css
git add . && ci 2026-01-14T12:00:00+00:00 'Landing page skeleton'
printf '%s\n' 'body {' '  margin: 0;' '  color: teal;' '}' > styles.css
git add styles.css
printf '%s\n' 'body {' '  margin: 3px;' '  color: teal;' '}' > styles.css
printf '%s\n' '<html>' '<body>' '<footer>draft</footer>' '</body>' '</html>' > index.html
''', 'git diff --staged', r'''
grep -qF 'color: teal' "$MEANT_STDOUT" || exit 1
grep -qF 'footer' "$MEANT_STDOUT" && exit 1
grep -qF 'margin: 3px' "$MEANT_STDOUT" && exit 1
exit 0
'''))

A(case('git-status', 'reports', 'names of the staged files, nothing else',
PRE + r'''mkdir api
echo 'package api' > api/routes.go
echo 'package main' > main.go
echo 'module example.com/ledger' > go.mod
echo '# ledger' > README.md
git add . && ci 2026-04-02T12:00:00+00:00 'Bootstrap ledger service'
echo '// GET /entries' >> api/routes.go
echo 'go 1.24' >> go.mod
git add api/routes.go go.mod
echo '// TODO flags' >> main.go
echo 'scratch' > todo.txt
''', 'git diff --cached --name-only', r'''
got=$(grep -v '^[[:space:]]*$' "$MEANT_STDOUT" | sort | tr '\n' ' ')
[[ $got == 'api/routes.go go.mod ' ]] || exit 1
exit 0
'''))

A(case('git-blame', 'reports', 'who wrote line 12 of server.py',
PRE + r'''for i in {1..14}; do echo "def handler_$i(): pass"; done > server.py
echo '# gateway' > README.md
git add . && cia 'Marcus Webb' marcus@tidepool.dev 2026-01-10T12:00:00+00:00 'Add request handlers'
perl -pi -e '$_ = "def handler_12(): return retry(3)\n" if $. == 12' server.py
git add . && cia 'Priya Nair' priya@tidepool.dev 2026-02-11T12:00:00+00:00 'Retry handler 12'
perl -pi -e '$_ = "def handler_3(): return None\n" if $. == 3' server.py
git add . && cia 'Tom Okafor' tom@tidepool.dev 2026-03-09T12:00:00+00:00 'Stub handler 3'
echo '# local tweak' >> README.md
''', 'git blame -L 12,12 server.py', r'''
grep -qi 'priya' "$MEANT_STDOUT" || exit 1
grep -qi -e 'marcus' -e 'okafor' "$MEANT_STDOUT" && exit 1
exit 0
'''))

A(case('git-blame', 'reports', 'Who is responsible for lines 5 through 8 of utils.js?',
PRE + r'''for i in {1..10}; do echo "export const fn$i = () => $i;"; done > utils.js
git add . && cia 'Carla Mendes' carla@pixelforge.co 2026-01-05T12:00:00+00:00 'Add utils'
perl -pi -e 's/=> \d+/=> "aiko"/ if $. == 5 || $. == 6' utils.js
git add . && cia 'Aiko Tanaka' aiko@pixelforge.co 2026-01-19T12:00:00+00:00 'Rework fn5 and fn6'
perl -pi -e 's/=> \d+/=> "ben"/ if $. == 7 || $. == 8' utils.js
git add . && cia 'Ben Ortiz' ben@pixelforge.co 2026-02-02T12:00:00+00:00 'Rework fn7 and fn8'
''', 'git blame -L 5,8 utils.js', r'''
grep -qi 'aiko' "$MEANT_STDOUT" || exit 1
grep -qi 'ortiz' "$MEANT_STDOUT" || exit 1
grep -qi 'carla' "$MEANT_STDOUT" && exit 1
exit 0
'''))

A(case('git-log', 'reports', 'what has dana committed',
PRE + r'''echo a > export.py; git add . && cia 'Dana Kim' dana@harborlabs.io 2026-01-06T12:00:00+00:00 'Add CSV export'
echo b > pager.py; git add . && cia 'Luis Ferreira' luis@harborlabs.io 2026-01-08T12:00:00+00:00 'Fix pagination off-by-one'
echo c > cache.py; git add . && cia 'Dana Kim' dana@harborlabs.io 2026-01-12T12:00:00+00:00 'Cache user lookups'
echo d > CHANGELOG.md; git add . && cia 'Luis Ferreira' luis@harborlabs.io 2026-01-15T12:00:00+00:00 'Update changelog'
echo e > validate.py; git add . && cia 'Dana Kim' dana@harborlabs.io 2026-01-20T12:00:00+00:00 'Tighten input validation'
''', 'git log --oneline --author=dana', HAS + r'''
has 'Add CSV export' || exit 1
has 'Cache user lookups' || exit 1
has 'Tighten input validation' || exit 1
has 'Fix pagination off-by-one' && exit 1
has 'Update changelog' && exit 1
exit 0
'''))

A(case('git-log', 'reports', 'Could you list the commits made in March 2026?',
PRE + r'''echo a > a.txt; git add . && ci 2026-02-20T12:00:00+00:00 'Draft onboarding copy'
echo b > b.txt; git add . && ci 2026-03-05T12:00:00+00:00 'Add pricing table'
echo c > c.txt; git add . && ci 2026-03-18T12:00:00+00:00 'Swap hero image'
echo d > d.txt; git add . && ci 2026-04-10T12:00:00+00:00 'Launch spring promo'
''', 'git log --oneline --since=2026-03-01 --until=2026-03-31', HAS + r'''
has 'Add pricing table' || exit 1
has 'Swap hero image' || exit 1
has 'Draft onboarding copy' && exit 1
has 'Launch spring promo' && exit 1
exit 0
'''))

A(case('git-log', 'reports', 'evry commit that touched deploy/nginx.conf',
PRE + r'''mkdir deploy
echo 'listen 80;' > deploy/nginx.conf; echo 'FROM alpine' > deploy/Dockerfile
git add . && ci 2026-01-04T12:00:00+00:00 'Add deploy folder'
echo 'RUN apk add curl' >> deploy/Dockerfile; git add . && ci 2026-01-09T12:00:00+00:00 'Install curl in image'
echo 'gzip on;' >> deploy/nginx.conf; git add . && ci 2026-01-17T12:00:00+00:00 'Enable gzip'
echo '# ops' > README.md; git add . && ci 2026-01-22T12:00:00+00:00 'Write ops readme'
echo 'client_max_body_size 20m;' >> deploy/nginx.conf; git add . && ci 2026-02-01T12:00:00+00:00 'Allow bigger uploads'
''', 'git log --oneline -- deploy/nginx.conf', HAS + r'''
has 'Add deploy folder' || exit 1
has 'Enable gzip' || exit 1
has 'Allow bigger uploads' || exit 1
has 'Install curl in image' && exit 1
has 'Write ops readme' && exit 1
exit 0
'''))

A(case('git-log', 'reports', 'search the commit messages for timeout',
PRE + r'''echo 'timeout = 10' > worker.py; git add . && ci 2026-02-02T12:00:00+00:00 'Add background worker'
echo 'timeout = 30' > worker.py; git add . && ci 2026-02-05T12:00:00+00:00 'Raise request timeout to 30s'
echo 'pool = 4' >> worker.py; git add . && ci 2026-02-09T12:00:00+00:00 'Tune worker pool'
echo 'retry = True' >> worker.py; git add . && ci 2026-02-13T12:00:00+00:00 'Retry after a timeout instead of crashing'
echo '# worker' > README.md; git add . && ci 2026-02-18T12:00:00+00:00 'Document the worker'
''', 'git log --oneline --grep=timeout', HAS + r'''
has 'Raise request timeout to 30s' || exit 1
has 'Retry after a timeout instead of crashing' || exit 1
has 'Add background worker' && exit 1
has 'Tune worker pool' && exit 1
has 'Document the worker' && exit 1
exit 0
'''))

A(case('git-show', 'reports', 'show me README.md as it was two commits ago',
PRE + r'''echo '# Tidewatch' > README.md; git add . && ci 2026-03-01T12:00:00+00:00 'Start readme'
echo 'Tracks tide tables.' >> README.md; git add . && ci 2026-03-03T12:00:00+00:00 'Describe project'
echo 'Install: make install' >> README.md; git add . && ci 2026-03-07T12:00:00+00:00 'Add install note'
echo 'License: MIT' >> README.md; git add . && ci 2026-03-11T12:00:00+00:00 'Add license line'
echo 'UNSAVED DRAFT SECTION' >> README.md
''', 'git show HEAD~2:README.md', r'''
git show HEAD~2:README.md | cmp -s - "$MEANT_STDOUT" || exit 1
exit 0
'''))

A(case('git-show', 'reports', 'cat config/app.toml as of v1.0',
PRE + r'''mkdir config
printf '%s\n' '[server]' 'port = 3000' > config/app.toml; git add . && ci 2026-01-11T12:00:00+00:00 'Add app config'
git tag v1.0
printf '%s\n' '[server]' 'port = 8443' 'tls = true' > config/app.toml; git add . && ci 2026-02-14T12:00:00+00:00 'Serve over TLS'
git tag v1.1
printf '%s\n' '[server]' 'port = 8443' 'tls = true' 'workers = 6' > config/app.toml
''', 'git show v1.0:config/app.toml', r'''
git show v1.0:config/app.toml | cmp -s - "$MEANT_STDOUT" || exit 1
exit 0
'''))

A(case('git-diff', 'reports', 'files that differ between main and feature/login, just the names',
PRE + r'''echo 'run()' > server.py; echo '# portal' > README.md; echo 'guide' > guide.md
git add . && ci 2026-02-01T12:00:00+00:00 'Portal skeleton'
git switch -q -c feature/login
echo 'def login(): pass' > login.py; git add . && ci 2026-02-04T12:00:00+00:00 'Add login view'
echo 'def check(token): pass' > auth.py; git add . && ci 2026-02-06T12:00:00+00:00 'Add token check'
git switch -q main
git switch -q -c docs
echo 'more guide' >> guide.md; git add . && ci 2026-02-08T12:00:00+00:00 'Expand guide'
echo 'even more' >> guide.md
''', 'git diff --name-only main feature/login', r'''
grep -qF login.py "$MEANT_STDOUT" || exit 1
grep -qF auth.py "$MEANT_STDOUT" || exit 1
grep -q -e guide.md -e README.md -e server.py "$MEANT_STDOUT" && exit 1
exit 0
'''))

A(case('git-diff', 'reports', 'what changed in server.py between v1.0 and v2.0?',
PRE + r'''printf '%s\n' 'workers = 2' 'port = 8000' > server.py; echo '# Relay' > README.md
git add . && ci 2026-01-03T12:00:00+00:00 'First release'
git tag v1.0
echo 'Deployment notes go here' >> README.md; git add . && ci 2026-01-20T12:00:00+00:00 'Readme: deployment'
printf '%s\n' 'workers = 8' 'port = 8000' > server.py; git add . && ci 2026-02-10T12:00:00+00:00 'Scale up workers'
git tag v2.0
printf '%s\n' 'workers = 8' 'port = 8000' 'debug = 1' > server.py; git add . && ci 2026-03-01T12:00:00+00:00 'Temporary debug flag'
''', 'git diff v1.0 v2.0 -- server.py', r'''
grep -qF 'workers = 8' "$MEANT_STDOUT" || exit 1
grep -qF 'Deployment notes' "$MEANT_STDOUT" && exit 1
grep -qF 'debug = 1' "$MEANT_STDOUT" && exit 1
exit 0
'''))

A(case('git-branch', 'reports', 'branches sorted by latest commit, newest at the top',
PRE + r'''echo base > app.rb; git add . && ci 2026-01-05T12:00:00+00:00 'Base app'
git switch -q -c bugfix/cart; echo 1 > cart.rb; git add . && ci 2026-02-10T12:00:00+00:00 'Fix cart totals'
git switch -q main; git switch -q -c feature/search; echo 1 > search.rb; git add . && ci 2026-03-20T12:00:00+00:00 'Add search box'
git switch -q main; git switch -q -c release-1.4; echo 1 > VERSION; git add . && ci 2026-04-02T12:00:00+00:00 'Cut 1.4'
git switch -q main
''', 'git branch --sort=-committerdate', r'''
n() { grep -n -m1 -F -- "$1" "$MEANT_STDOUT" | cut -d: -f1; }
a=$(n release-1.4); b=$(n feature/search); c=$(n bugfix/cart); d=$(n main)
[[ -n $a && -n $b && -n $c && -n $d ]] || exit 1
(( a < b && b < c && c < d )) || exit 1
exit 0
'''))

A(case('git-branch', 'reports', 'which branches are already merged into main',
PRE + r'''echo base > app.py; git add . && ci 2026-01-05T12:00:00+00:00 'Base'
git switch -q -c fix/header; echo 1 > header.py; git add . && ci 2026-01-08T12:00:00+00:00 'Fix header overlap'
git switch -q main; git merge -q --ff-only fix/header
git switch -q -c chore/lint; echo 1 > .flake8; git add . && ci 2026-01-12T12:00:00+00:00 'Add lint config'
git switch -q main; git merge -q --ff-only chore/lint
git switch -q -c feature/reports; echo 1 > reports.py; git add . && ci 2026-01-18T12:00:00+00:00 'Start reports'
git switch -q main; git switch -q -c spike/graphql; echo 1 > schema.graphql; git add . && ci 2026-01-21T12:00:00+00:00 'Try graphql'
git switch -q main
''', 'git branch --merged main', r'''
grep -qF fix/header "$MEANT_STDOUT" || exit 1
grep -qF chore/lint "$MEANT_STDOUT" || exit 1
grep -q -e feature/reports -e spike/graphql "$MEANT_STDOUT" && exit 1
exit 0
'''))

A(case('git-branch', 'reports', 'anything not merged into main yet? list those branches',
PRE + r'''echo base > main.swift; git add . && ci 2026-02-02T12:00:00+00:00 'Base'
git switch -q -c done/onboarding; echo 1 > onboarding.swift; git add . && ci 2026-02-05T12:00:00+00:00 'Onboarding flow'
git switch -q main; git merge -q --ff-only done/onboarding
git switch -q -c wip/widgets; echo 1 > widgets.swift; git add . && ci 2026-02-09T12:00:00+00:00 'Widget prototype'
git switch -q main; git switch -q -c wip/dark-mode; echo 1 > theme.swift; git add . && ci 2026-02-12T12:00:00+00:00 'Dark palette'
echo 'half an idea' >> theme.swift
''', 'git branch --no-merged main', r'''
grep -qF wip/widgets "$MEANT_STDOUT" || exit 1
grep -qF wip/dark-mode "$MEANT_STDOUT" || exit 1
grep -qF done/onboarding "$MEANT_STDOUT" && exit 1
exit 0
'''))

A(case('git-tag', 'reports', 'list tags',
PRE + r'''echo 1 > lib.c; git add . && ci 2026-01-02T12:00:00+00:00 'Init'; git tag v0.9.0
echo 2 > lib.c; git add . && ci 2026-01-09T12:00:00+00:00 'Stabilize'; git tag v1.0.0
echo 3 > lib.c; git add . && ci 2026-01-16T12:00:00+00:00 'Speed up'; git tag v1.1.0
git branch v-next
''', 'git tag', r'''
for t in v0.9.0 v1.0.0 v1.1.0; do grep -qF $t "$MEANT_STDOUT" || exit 1; done
exit 0
'''))

A(case('git-remote', 'reports', 'show remotes with their urls',
PRE + r'''echo 1 > f.txt; git add . && ci 2026-01-02T12:00:00+00:00 'Init'
''' + remote('origin') + remote('mirror'),
'git remote -v', r'''
grep -qF remotes/origin.git "$MEANT_STDOUT" || exit 1
grep -qF remotes/mirror.git "$MEANT_STDOUT" || exit 1
exit 0
'''))

A(case('git-count', 'reports', 'commit count for the current branch',
PRE + r'''for i in 1 2 3 4 5 6; do echo $i > step.txt; git add . && ci 2026-01-1${i}T12:00:00+00:00 "Step $i"; done
git switch -q -c experiments
for i in 1 2 3; do echo $i > exp.txt; git add . && ci 2026-02-1${i}T12:00:00+00:00 "Experiment $i"; done
git switch -q main
''', 'git rev-list --count HEAD', r'''
[[ "$(tr -d ' \t\n' < "$MEANT_STDOUT")" == 6 ]] || exit 1
exit 0
'''))

A(case('git-count', 'reports', 'how many commits has sam made',
PRE + r'''n=10
for who in sam rita sam sam rita rita sam; do
  n=$((n+1)); echo $n > work.txt; git add .
  if [[ $who == sam ]]; then cia 'Sam Lee' sam@quillstack.io 2026-03-${n}T12:00:00+00:00 "Change $n"
  else cia 'Rita Boone' rita@quillstack.io 2026-03-${n}T12:00:00+00:00 "Change $n"; fi
done
''', 'git rev-list --count --author=Sam HEAD', r'''
[[ $(wc -l < "$MEANT_STDOUT") -le 2 ]] || exit 1
grep -Eq '(^|[^0-9])4([^0-9]|$)' "$MEANT_STDOUT" || exit 1
exit 0
'''))

A(case('git-log', 'reports', 'find the commit that first introduced the string MAX_RETRIES',
PRE + r'''echo 'def upload(f): send(f)' > upload.py; git add . && ci 2026-02-01T12:00:00+00:00 'Add uploader'
echo 'CHUNK = 4096' >> upload.py; git add . && ci 2026-02-04T12:00:00+00:00 'Chunk uploads'
printf '%s\n' 'MAX_RETRIES = 5' 'def retry(fn): pass' >> upload.py; git add . && ci 2026-02-08T12:00:00+00:00 'Add retry wrapper for uploads'
echo 'LOG = True' >> upload.py; git add . && ci 2026-02-12T12:00:00+00:00 'Log upload progress'
echo '# uploader' > README.md; git add . && ci 2026-02-15T12:00:00+00:00 'Readme'
''', 'git log --oneline -S MAX_RETRIES', HAS + r'''
has 'Add retry wrapper for uploads' || exit 1
has 'Add uploader' && exit 1
has 'Chunk uploads' && exit 1
has 'Log upload progress' && exit 1
exit 0
'''))

A(case('git-config', 'reports', 'what email is this repo set to commit with',
PRE + r'''echo 1 > f.txt; git add . && ci 2026-01-02T12:00:00+00:00 'Init'
git config user.email ops@lanternworks.dev
git config user.name 'Lantern Ops'
''', 'git config user.email', r'''
grep -qF 'ops@lanternworks.dev' "$MEANT_STDOUT" || exit 1
exit 0
'''))

A(case('git-config', 'reports', 'show the git settings specific to this repo',
PRE + r'''echo 1 > f.txt; git add . && ci 2026-01-02T12:00:00+00:00 'Init'
git config core.autocrlf input
git config pull.rebase true
git config user.name 'Night Shift'
''', 'git config --local --list', r'''
grep -q 'autocrlf' "$MEANT_STDOUT" || exit 1
grep -q 'rebase' "$MEANT_STDOUT" || exit 1
grep -qF 'Night Shift' "$MEANT_STDOUT" || exit 1
exit 0
'''))

A(case('git-stash', 'reports', 'do I have anything stashed?',
PRE + r'''echo 'nav' > sidebar.vue; echo 'store' > cache.js; git add . && ci 2026-03-02T12:00:00+00:00 'Init'
echo 'cache v2' >> cache.js; git stash push -q -m 'try redis cache'
echo 'collapsible' >> sidebar.vue; git stash push -q -m 'half-done sidebar'
echo 'unrelated edit' >> cache.js
''', 'git stash list', r'''
grep -qF 'half-done sidebar' "$MEANT_STDOUT" || exit 1
grep -qF 'try redis cache' "$MEANT_STDOUT" || exit 1
exit 0
'''))

A(case('git-stash', 'reports', 'show whats in the latest stash',
PRE + r'''echo 'total()' > cart.js; echo '# shop' > README.md; git add . && ci 2026-03-02T12:00:00+00:00 'Init'
echo 'badges' >> README.md; git stash push -q -m 'readme badges'
echo 'applyCoupon()' >> cart.js; git stash push -q -m 'coupon logic'
echo 'checkout' > checkout.js
''', 'git stash show -p', r'''
grep -qF 'cart.js' "$MEANT_STDOUT" || exit 1
grep -qF 'README' "$MEANT_STDOUT" && exit 1
exit 0
'''))
