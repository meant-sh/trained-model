case('find-time', 'oldest file in logs?',
r'''
mkdir logs
echo a > logs/app.log; touch -t 202403101200 logs/app.log
echo b > logs/boot.log; touch -t 202109050830 logs/boot.log
echo c > logs/mail.log; touch -t 201811220915 logs/mail.log
echo d > logs/sync.log; touch -t 202501020304 logs/sync.log
echo e > ancient.log; touch -t 201001010000 ancient.log
''',
"ls -tr logs | head -1",
TOP('mail.log') + N('ancient.log'))

case('find-time', 'I need the 5 most recently modified files anywhere under this folder, newest first.',
r'''
mkdir -p a/b c
echo 1 > a/one.txt; touch -t 202405011000 a/one.txt
echo 2 > a/b/two.txt; touch -t 202405031000 a/b/two.txt
echo 3 > c/three.txt; touch -t 202405021000 c/three.txt
echo 4 > four.txt; touch -t 202405051000 four.txt
echo 5 > 'c/five five.txt'; touch -t 202405041000 'c/five five.txt'
echo 6 > six.txt; touch -t 202404011000 six.txt
echo 7 > a/b/seven.txt; touch -t 202301011000 a/b/seven.txt
touch -t 202201010000 a a/b c
''',
"find . -type f -exec stat -f '%m %N' {} + | sort -rn | head -5",
H('four.txt', 'five five.txt', 'two.txt', 'three.txt', 'one.txt') + N('six.txt', 'seven.txt')
+ ORDER('four.txt', 'five five.txt', 'two.txt', 'three.txt', 'one.txt'))

case('find-size', 'find files over 10 MB in ~/Movies',
r'''
mkdir -p ~/Movies/clips
mkfile 12m ~/Movies/wedding.mov
mkfile 10m ~/Movies/exactly-ten.mov
mkfile 9m ~/Movies/teaser.mp4
mkfile 25m "$HOME/Movies/clips/raw footage.mov"
echo x > ~/Movies/clips/notes.txt
''',
"find ~/Movies -type f -size +10M",
H('wedding.mov', 'raw footage.mov') + N('exactly-ten.mov', 'teaser.mp4', 'notes.txt'), dirs=('$HOME/Movies',))

case('find-size', 'any files smaller than 1 kb in configs?',
r'''
mkdir -p configs/env
head -c 1023 /dev/zero > configs/almost.yaml
head -c 1024 /dev/zero > configs/exact.yaml
head -c 500 /dev/zero > configs/env/dev.ini
: > configs/empty.conf
head -c 4000 /dev/zero > configs/big.json
head -c 10 /dev/zero > tiny-outside.cfg
''',
"find configs -type f -size -1024c",
H('almost.yaml', 'dev.ini', 'empty.conf') + N('exact.yaml', 'big.json', 'tiny-outside.cfg'))

case('total-size', 'total size in bytes of all the .log files under this folder',
r'''
mkdir -p services/api old.log
head -c 1000 /dev/zero > app.log
head -c 2500 /dev/zero > services/api/access.log
head -c 4096 /dev/zero > services/error.log
head -c 7000 /dev/zero > app.log.gz
head -c 3000 /dev/zero > old.log/readme.txt
head -c 900 /dev/zero > catalog.txt
''',
"find . -type f -name '*.log' -exec stat -f %z {} + | awk '{s+=$1} END {print s}'",
NUM(7596))

case('count-lines', 'how many lines of code across all the .py files in this project',
r'''
mkdir -p pkg/sub tests
seq 1 120 | sed 's/^/x = /' > pkg/core.py
seq 1 45 | sed 's/^/y = /' > pkg/sub/helpers.py
seq 1 30 | sed 's/^/assert /' > tests/test_core.py
seq 1 500 | sed 's/^/z = /' > pkg/core.py.bak
seq 1 77 > pkg/core.pyc
seq 1 60 > README.md
''',
"find . -type f -name '*.py' -exec cat {} + | wc -l",
NUM(195))

case('content-search', "which .js files in this project don't have 'use strict' anywhere in them",
r'''
mkdir -p lib/util
printf "'use strict';\nmodule.exports = 1;\n" > lib/index.js
printf "module.exports = 2;\n" > lib/legacy.js
printf "const a = 3;\n" > lib/util/format.js
printf "\"use strict\";\nconst b = 4;\n" > lib/util/parse.js
printf '{"name": "demo"}\n' > package.json
printf "export default 5;\n" > lib/view.jsx
''',
"grep -rL --include='*.js' 'use strict' .",
H('legacy.js', 'format.js') + N('index.js', 'parse.js', 'package.json', 'view.jsx'))

case('symlinks', 'show the symlinks in this folder and what each one points at',
r'''
mkdir -p shared/config data
echo x > shared/config/app.yml; echo y > data/db.sqlite; echo z > regular.txt
ln -s shared/config/app.yml settings.yml
ln -s data storage
ln -s /usr/bin/python3 py
''',
"ls -l | grep '^l'",
PAIR('settings.yml', 'shared/config/app.yml') + PAIR('storage', 'data') + PAIR('py', '/usr/bin/python3') + N('regular.txt', 'db.sqlite'))

case('symlinks', 'are there any broken symlinks in here? check subfolders too',
r'''
mkdir -p bin lib
echo x > lib/real.so
ln -s ../lib/real.so bin/good-link
ln -s ../lib/missing.so bin/dead-link
ln -s nowhere.txt orphan
ln -s lib libs-alias
''',
"find . -type l ! -exec test -e {} \\; -print",
H('dead-link', 'orphan') + N('good-link', 'libs-alias'))

case('owner', 'who owns notes.txt?',
r'''
echo hello > notes.txt; echo other > todo.txt
''',
"stat -f %Su notes.txt",
'grep -qw -- "$(id -un)" "$out" || exit 1\n' + N('todo.txt'))

case('permissions', 'what are the permissions on secrets.env as an octal number',
r'''
echo KEY=abc > secrets.env; chmod 600 secrets.env
echo KEY=xyz > public.env; chmod 644 public.env
''',
"stat -f %Lp secrets.env",
RE('(^|[^0-9])(10)?0?600([^0-9]|$)') + NRE('(^|[^0-9])(10)?0?644([^0-9]|$)'))

case('sort-size', 'sort everything in dist by size, largest at the top',
r'''
mkdir dist
head -c 52000 /dev/zero > dist/vendor.js
head -c 310000 /dev/zero > dist/app.js.map
head -c 8000 /dev/zero > dist/index.html
head -c 140000 /dev/zero > dist/app.js
head -c 600 /dev/zero > dist/robots.txt
''',
"ls -lS dist",
H('app.js.map', 'vendor.js', 'index.html', 'robots.txt')
+ ORDER('app.js.map', 'vendor.js', 'index.html', 'robots.txt')
+ "a=$(grep -n 'app\\.js\\([^.]\\|$\\)' \"$out\" | head -1 | cut -d: -f1); [[ -n \"$a\" ]] || exit 1\n"
+ '(( $(ln app.js.map) < a && a < $(ln vendor.js) )) || exit 1\n')

case('tree', 'Could you show me the folder structure here, directories only, going no more than two levels down?',
r'''
mkdir -p frontend/components/buttons frontend/styles backend/routes/v1/admin infra
echo x > frontend/package.json; echo x > backend/routes/users.rb; echo x > infra/main.tf
echo x > frontend/components/buttons/Primary.tsx
''',
"find . -maxdepth 2 -type d",
H('frontend', 'components', 'styles', 'backend', 'routes', 'infra') + N('buttons', 'v1', 'admin', 'package.json', 'users.rb', 'main.tf', 'Primary.tsx'))

case('listing', 'just the folders in here, no files',
r'''
mkdir -p invoices 'tax returns' receipts/2023
echo x > budget.csv; echo x > invoices.txt; echo x > receipts/2023/jan.pdf; echo x > 'tax summary.txt'
''',
"ls -d */",
H('invoices', 'tax returns', 'receipts') + N('budget.csv', 'invoices.txt', 'jan.pdf', 'tax summary.txt'))

case('count', 'how many jpegs are in photos? count every subfolder, and both .jpg and .jpeg in any capitalisation',
r'''
mkdir -p photos/2022/summer photos/2023 photos/raw.jpg
for n in a b c; do echo x > photos/2022/$n.jpg; done
echo x > photos/2022/summer/beach.JPG; echo x > photos/2022/summer/dunes.jpeg
echo x > photos/2023/cake.JPEG; echo x > 'photos/2023/new year.Jpg'
echo x > photos/2023/cake.png; echo x > photos/2023/list.jpg.txt; echo x > photos/raw.jpg/sidecar.xmp
echo x > outside.jpg
''',
"find photos -type f \\( -iname '*.jpg' -o -iname '*.jpeg' \\) | wc -l",
COUNT(7))

case('count-lines', 'line counts for each csv in data',
r'''
mkdir -p data
seq 1 88 > data/customers.csv
seq 1 1203 > 'data/q1 sales.csv'
seq 1 17 > data/regions.csv
seq 1 400 > data/readme.txt
''',
"wc -l data/*.csv",
PAIRNUM('customers.csv', 88) + PAIRNUM('q1 sales.csv', 1203) + PAIRNUM('regions.csv', 17) + N('readme.txt'))

case('find-name', 'find everything with a space in its name under this folder',
r'''
mkdir -p 'old stuff/more' clean
echo x > 'old stuff/more/final draft.doc'; echo x > 'old stuff/plain.doc'
echo x > clean/no_spaces.txt; echo x > 'clean/has space.txt'; echo x > under_score.md
''',
"find . -name '* *'",
H('old stuff', 'final draft.doc', 'has space.txt') + N('no_spaces.txt', 'under_score.md')
+ "grep -Eq 'plain\\.doc' \"$out\" && exit 1\n")

case('recent', 'what files changed in the last 24 hours in this directory tree',
r'''
mkdir -p notes/archive
echo a > notes/today.md; touch -t "$(date -v-3H +%Y%m%d%H%M)" notes/today.md
echo b > draft.txt; touch -t "$(date -v-20H +%Y%m%d%H%M)" draft.txt
echo c > notes/archive/lastweek.md; touch -t "$(date -v-6d +%Y%m%d%H%M)" notes/archive/lastweek.md
echo d > yesterday-ish.txt; touch -t "$(date -v-30H +%Y%m%d%H%M)" yesterday-ish.txt
echo e > ancient.txt; touch -t 202001010000 ancient.txt
''',
"find . -type f -mtime -1",
H('today.md', 'draft.txt') + N('lastweek.md', 'yesterday-ish.txt', 'ancient.txt'))

case('find-time', "which files under archive haven't been modified in over a year",
r'''
mkdir -p archive/2019 archive/current
echo a > archive/2019/taxes.pdf; touch -t 201904150900 archive/2019/taxes.pdf
echo b > archive/lease.docx; touch -t 202102011000 archive/lease.docx
echo c > archive/current/todo.txt
echo d > archive/current/meeting.md; touch -t "$(date -v-40d +%Y%m%d%H%M)" archive/current/meeting.md
echo e > stale-outside.txt; touch -t 201501010000 stale-outside.txt
''',
"find archive -type f -mtime +365",
H('taxes.pdf', 'lease.docx') + N('todo.txt', 'meeting.md', 'stale-outside.txt'))

case('find-time', 'list the files that are newer than build.stamp',
r'''
mkdir -p src out
echo a > src/main.go; touch -t 202406011200 src/main.go
echo b > src/util.go; touch -t 202405201200 src/util.go
echo c > go.mod; touch -t 202406021200 go.mod
echo d > out/app; touch -t 202405251200 out/app
: > build.stamp; touch -t 202405251200 build.stamp
touch -t 202401010000 src out
''',
"find . -type f -newer build.stamp",
H('main.go', 'go.mod') + N('util.go', 'out/app', 'build.stamp'))

case('disk-usage', 'which folder inside node_modules is the biggest',
r'''
mkdir -p node_modules/lodash node_modules/react/dist node_modules/next/lib node_modules/.bin
mkfile 1m node_modules/lodash/lodash.js
mkfile 400k node_modules/react/index.js; mkfile 300k node_modules/react/dist/react.min.js
mkfile 2m node_modules/next/lib/tsc.js; mkfile 1m node_modules/next/lib/typescript.js
echo x > node_modules/.bin/tsc
''',
"du -sk node_modules/* | sort -rn | head -1",
TOP('next')
+ "grep -v '^total' \"$out\" | grep -v '^[[:space:]]*$' | sed -n '1p;$p' | grep -Eq 'node_modules/?[[:space:]]*$' && exit 1\n")

case('disk-usage', 'size of each folder in here, biggest first',
r'''
mkdir -p videos/raw music docs backups
mkfile 4m videos/raw/take1.mov; mkfile 2m videos/final.mp4
mkfile 3m music/album.flac
mkfile 200k docs/thesis.pdf
mkfile 1m backups/jan.tgz
mkfile 9m loose-file.bin
''',
"du -sh */ | sort -rh",
H('videos', 'music', 'backups', 'docs') + ORDER('videos', 'music', 'backups', 'docs') + N('take1.mov', 'album.flac'))

case('duplicates', 'Some of the files in inbox are exact copies of each other. Which ones are duplicates?',
r'''
mkdir inbox
echo "quarterly numbers v1" > inbox/report.txt
echo "quarterly numbers v1" > inbox/report-copy.txt
echo "quarterly numbers v2" > inbox/report-new.txt
echo "holiday schedule 2024" > inbox/schedule.txt
echo "holiday schedule 2024" > inbox/sched_final.txt
echo "holiday schedule 2025" > inbox/next-year.txt
''',
"shasum inbox/* | sort | awk 'seen[$1]++ {print prev; print} {prev=$0}'",
H('report.txt', 'report-copy.txt', 'schedule.txt', 'sched_final.txt') + N('report-new.txt', 'next-year.txt'))

case('checksum', 'md5 for firmware.bin please',
r'''
head -c 5000 /dev/zero > firmware.bin; echo v4.2.0 >> firmware.bin
head -c 5000 /dev/zero > firmware-beta.bin; echo v4.3.0b >> firmware-beta.bin
''',
"md5 -q firmware.bin",
'h=$(md5 -q firmware.bin)\ngrep -qi -- "$h" "$out" || exit 1\n'
'h2=$(md5 -q firmware-beta.bin)\ngrep -qi -- "$h2" "$out" && exit 1\n')

case('content-search', 'on what lines of config.yaml does the word timeout appear? I want the line numbers',
r'''
{ echo "server:"; echo "  host: 0.0.0.0"; echo "  read_timeout: 30"; seq 1 13 | sed 's/^/  option_/; s/$/: on/'; echo "  write_timeout: 45"; echo "  retries: 3"; echo "client:"; echo "  timeout: 10"; } > config.yaml
echo "timeout: 99" > other.yaml
''',
"grep -n timeout config.yaml",
RE('(^|[^0-9])3[^0-9]') + RE('(^|[^0-9])17[^0-9]') + RE('(^|[^0-9])20[^0-9]') + H('read_timeout', 'write_timeout') + N('timeout: 99', 'retries'))
