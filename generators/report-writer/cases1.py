case('find-name', 'show me all the pdfs in here, including ones inside subfolders',
r'''
mkdir -p docs/archive exports.pdf pdf-tools
echo a > invoice.pdf; echo b > docs/manual.pdf; echo c > 'docs/archive/scan 2021.pdf'
echo d > notes.pdf.txt; echo e > exports.pdf/readme.txt; echo f > pdf-tools/convert.sh; echo g > summary.pdfx
''',
"find . -type f -name '*.pdf'",
H('invoice.pdf', 'manual.pdf', 'scan 2021.pdf') + N('notes.pdf.txt', 'readme.txt', 'convert.sh', 'summary.pdfx')
+ "grep -Eq 'exports\\.pdf/?[[:space:]]*$' \"$out\" && exit 1\n")

case('count', 'How many files are directly in this folder? Count hidden ones too, but not folders and not anything inside the folders.',
r'''
mkdir -p src build
for f in a.txt b.txt c.md d.json Makefile 'my notes.txt'; do echo x > "$f"; done
echo SECRET=1 > .env
echo x > src/main.c; echo x > src/util.c; echo x > build/out.o
''',
"find . -maxdepth 1 -type f | wc -l",
COUNT(7))

case('find-size', 'whats the biggest file in my Downloads folder',
r'''
mkdir -p ~/Downloads/old
mkfile 3m ~/Downloads/installer.dmg
mkfile 5m ~/Downloads/lecture.mkv
mkfile 1m ~/Downloads/a-photo.jpg
mkfile 2m ~/Downloads/zoom.pkg
mkfile 1m ~/Downloads/old/setup.exe
''',
"ls -S ~/Downloads | head -1",
TOP('lecture.mkv'), dirs=('$HOME/Downloads',))

case('count-lines', 'how many lines does server.log have',
r'''
seq 1 1347 | sed 's/^/2024-05-01 GET \/health /' > server.log
seq 1 212 | sed 's/^/2024-04-30 GET \/health /' > server.log.1
echo "notes" > server.txt
''',
"wc -l < server.log",
COUNT(1347))

case('disk-usage', 'How much space does the photos folder take up?',
r'''
mkdir -p photos/trip photos-old
mkfile 1m photos/a.jpg; mkfile 1m photos/b.jpg; mkfile 1m photos/c.jpg; mkfile 2m photos/trip/d.jpg
mkfile 3m photos-old/e.jpg
''',
"du -sh photos",
SIZE(5))

case('hidden', 'list only the hidden files and folders sitting right here (not deeper)',
r'''
mkdir -p .config sub
echo A=1 > .env; echo node_modules > .gitignore; echo x > visible.txt; echo y > README.md
echo z > sub/.secret; echo t > .config/settings.toml
''',
"ls -d .*",
H('.env', '.gitignore', '.config') + N('visible.txt', 'README.md', '.secret', 'settings.toml'))

case('system', 'where does the git program actually live on this machine?',
'echo x > notes.txt',
"which git",
RE('^/[^[:space:]]*/git[[:space:]]*$'))

case('system', 'what version of macos am i on',
'echo x > notes.txt',
"sw_vers -productVersion",
'v=$(sw_vers -productVersion)\ngrep -qF -- "$v" "$out" || exit 1\n')

case('system', 'which user am I logged in as',
'echo x > notes.txt',
"whoami",
'grep -qw -- "$(id -un)" "$out" || exit 1\n')

case('system', 'is this an intel mac or apple silicon?',
'echo x > notes.txt',
"uname -m",
REI('arm64|x86_64|i386|apple|intel|(^|[^a-z])arm([^a-z]|$)'))

case('empty', 'which files in here are completely empty, zero bytes? look in subfolders as well',
r'''
mkdir -p logs/old cache
: > placeholder.log; : > logs/old/gone.txt; : > 'logs/blank page.md'
echo data > real.log; printf '\n' > newline-only.txt; echo x > logs/app.log
''',
"find . -type f -empty",
H('placeholder.log', 'gone.txt', 'blank page.md') + N('real.log', 'newline-only.txt', 'app.log', 'cache'))

case('empty', 'any empty folders under projects?',
r'''
mkdir -p projects/alpha/src projects/beta projects/gamma/tmp projects/delta projects/epsilon/inner
echo x > projects/alpha/src/main.py
: > projects/gamma/tmp/zero.dat
echo x > projects/delta/.keep
''',
"find projects -type d -empty",
H('beta', 'inner') + N('alpha', 'gamma', 'delta', 'zero.dat')
+ "grep -Eq 'epsilon/?[[:space:]]*$' \"$out\" && exit 1\n")

case('file-type', 'somebody sent me mystery.bin with no explanation. What kind of file is it really?',
r'''
printf 'col1,col2\n1,2\n3,4\n' | gzip -n > mystery.bin
printf 'just text\n' > mystery.txt
''',
"file mystery.bin",
REI('gzip'))

case('permissions', 'show me the permissions on deploy.sh',
r'''
printf '#!/bin/sh\necho deploy\n' > deploy.sh; chmod 750 deploy.sh
printf '#!/bin/sh\necho build\n' > build.sh; chmod 644 build.sh
''',
"ls -l deploy.sh",
RE('rwxr-x---|(^|[^0-9])0?750([^0-9]|$)') + N('build.sh'))

case('symlinks', 'where does the "current" symlink point to',
r'''
mkdir -p releases/v2.3.1 releases/v2.4.0
echo x > releases/v2.3.1/app; echo y > releases/v2.4.0/app
ln -s releases/v2.3.1 current; ln -s releases/v2.4.0 latest
''',
"readlink current",
H('releases/v2.3.1') + N('v2.4.0'))

case('checksum', 'give me the sha256 checksum of backup.tar',
r'''
mkdir stuff; echo one > stuff/1.txt; echo two > stuff/2.txt
head -c 20480 /dev/zero > backup.tar; echo payload-7731 >> backup.tar
head -c 20480 /dev/zero > backup-old.tar; echo payload-0001 >> backup-old.tar
''',
"shasum -a 256 backup.tar",
'h=$(shasum -a 256 backup.tar | cut -d" " -f1)\ngrep -qi -- "$h" "$out" || exit 1\n'
'h2=$(shasum -a 256 backup-old.tar | cut -d" " -f1)\ngrep -qi -- "$h2" "$out" && exit 1\n')

case('count-words', 'word count for essay.txt pls',
r'''
for i in {1..83}; do echo "the quick brown fox jumps over lazy dogs again"; done > essay.txt
for i in {1..40}; do echo "an earlier draft with fewer words"; done > essay-draft.txt
''',
"wc -w < essay.txt",
COUNT(747))

case('system', 'how much free space is left on my disk',
'echo x > notes.txt',
"df -h /",
REI('[0-9]+(\\.[0-9]+)? ?(gi|g|gb|ti|t|tb|mi|m|mb)([^a-z]|$)|[0-9]{6,}'))

case('system', 'how long has this computer been running since the last reboot',
'echo x > notes.txt',
"uptime",
REI('up |days?|hours?|hrs?|mins?|[0-9]+:[0-9]{2}'))

case('find-time', 'Which files in here were last modified during 2023? Include subfolders.',
r'''
mkdir -p reports/q4
echo a > budget.xlsx; touch -t 202212312350 budget.xlsx
echo b > plan.docx; touch -t 202301010010 plan.docx
echo c > reports/q4/summary.md; touch -t 202312312330 reports/q4/summary.md
echo d > reports/kickoff.md; touch -t 202401010005 reports/kickoff.md
echo e > 'reports/mid year.md'; touch -t 202306151200 'reports/mid year.md'
echo f > old.txt; touch -t 202106011200 old.txt
touch -t 202306010000 reports reports/q4
''',
"find . -type f -newermt '2023-01-01' ! -newermt '2024-01-01'",
H('plan.docx', 'summary.md', 'mid year.md') + N('budget.xlsx', 'kickoff.md', 'old.txt'))

case('find-size', 'the 3 largest files anywhere under src, biggest first',
r'''
mkdir -p src/core src/vendor/lib
head -c 90000 /dev/zero > src/core/engine.c
head -c 250000 /dev/zero > src/vendor/lib/blob.a
head -c 120000 /dev/zero > src/parser.c
head -c 40000 /dev/zero > src/core/util.c
head -c 300 /dev/zero > src/main.c
head -c 900000 /dev/zero > huge-outside.bin
''',
"find src -type f -exec stat -f '%z %N' {} + | sort -rn | head -3",
H('blob.a', 'parser.c', 'engine.c') + N('util.c', 'main.c', 'huge-outside.bin') + ORDER('blob.a', 'parser.c', 'engine.c'))

case('content-search', 'which files under src have a TODO in them',
r'''
mkdir -p src/api src/ui docs
printf 'def run():\n    # TODO handle retries\n    pass\n' > src/api/client.py
printf 'export const x = 1\n' > src/ui/button.js
printf '// TODO: remove hack\nlet y = 2\n' > 'src/ui/old form.js'
printf 'nothing pending here\n' > src/TASKS.md
printf 'TODO write the docs\n' > docs/guide.md
''',
"grep -rl TODO src",
H('client.py', 'old form.js') + N('button.js', 'TASKS.md', 'guide.md'))

case('count-by-ext', 'how many of each file type are in assets? group them by extension',
r'''
mkdir -p assets/icons assets/sprites.png assets/photos
for i in 1 2 3 4; do echo x > assets/icons/i$i.png; done
for i in 5 6 7; do echo x > assets/p$i.png; done
for i in 1 2 3 4; do echo x > assets/sprites.png/s$i.svg; done
echo x > assets/photos/a.jpg; echo x > assets/photos/b.jpg
''',
"find assets -type f | sed 's/.*\\.//' | sort | uniq -c",
PAIRNUM('png', 7) + PAIRNUM('svg', 4) + PAIRNUM('jpg', 2))

case('compare', 'what changed between nginx.conf and nginx.conf.bak? show the differences',
r'''
printf 'user www;\nworker_processes 4;\nerror_log /var/log/nginx/error.log;\nkeepalive_timeout 65;\n' > nginx.conf.bak
printf 'user www;\nworker_processes 8;\nerror_log /var/log/nginx/error.log;\nkeepalive_timeout 30;\n' > nginx.conf
''',
"diff nginx.conf nginx.conf.bak",
H('worker_processes 4', 'worker_processes 8', 'keepalive_timeout 65', 'keepalive_timeout 30'))

case('compare', "list only the files that are in old/ but missing from new/",
r'''
mkdir old new
for f in alpha.txt bravo.txt charlie.txt delta.txt; do echo $f > old/$f; done
for f in alpha.txt charlie.txt echo.txt foxtrot.txt; do echo $f > new/$f; done
''',
"comm -23 <(ls old) <(ls new)",
H('bravo.txt', 'delta.txt') + N('alpha.txt', 'charlie.txt', 'echo.txt', 'foxtrot.txt'))
