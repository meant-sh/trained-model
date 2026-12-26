case('find-size', 'five biggest files in this project, largest first. ignore everything in node_modules',
r'''
mkdir -p node_modules/big node_modules/x src assets docs build
head -c 900000 /dev/zero > node_modules/big/huge.js
head -c 800000 /dev/zero > node_modules/x/y.js
head -c 50000 /dev/zero > src/app.js
head -c 1000 /dev/zero > src/small.js
head -c 300000 /dev/zero > assets/logo.png
head -c 600000 /dev/zero > assets/hero.jpg
head -c 200000 /dev/zero > docs/manual.pdf
head -c 400000 /dev/zero > build/bundle.js
head -c 2000 /dev/zero > README.md
''',
"find . -type f -not -path './node_modules/*' -exec stat -f '%z %N' {} + | sort -rn | head -5",
H('hero.jpg', 'bundle.js', 'logo.png', 'manual.pdf', 'app.js') + N('huge.js', 'y.js', 'README.md', 'small.js')
+ ORDER('hero.jpg', 'bundle.js', 'logo.png', 'manual.pdf', 'app.js'))

case('count', 'For each subfolder of data, tell me how many files it holds, counting files in nested folders too.',
r'''
mkdir -p data/raw/2023 data/clean 'data/to review'
for f in data/raw/a.csv data/raw/b.csv data/raw/2023/c.csv data/raw/2023/d.csv data/raw/2023/e.csv data/clean/a.csv data/clean/b.csv; do echo x > $f; done
for n in 1 2 3; do echo x > "data/to review/item $n.csv"; done
echo x > data/index.csv
''',
"for d in data/*/; do echo \"$d $(find \"$d\" -type f | wc -l)\"; done",
PAIRNUM('raw', 5) + PAIRNUM('clean', 2) + PAIRNUM('to review', 3))

case('content-search', "markdown files changed since the start of 2024 that have the word draft in them",
r'''
mkdir -p notes/sub
echo "this is a draft" > notes/alpha.md; touch -t 202403011200 notes/alpha.md
echo "finished piece" > notes/bravo.md; touch -t 202405011200 notes/bravo.md
echo "old draft" > notes/charlie.md; touch -t 202306011200 notes/charlie.md
echo "draft in text file" > notes/delta.txt; touch -t 202404011200 notes/delta.txt
echo "second draft here" > 'notes/sub/echo fox.md'; touch -t 202402011200 'notes/sub/echo fox.md'
touch -t 202301010000 notes notes/sub
''',
"find . -type f -name '*.md' -newermt '2024-01-01' -exec grep -l draft {} +",
H('alpha.md', 'echo fox.md') + N('bravo.md', 'charlie.md', 'delta.txt'))

case('find-size', 'whats the largest png anywhere under assets and how big is it',
r'''
mkdir -p assets/img/deep
head -c 400000 /dev/zero > assets/img/banner.png
head -c 20000 /dev/zero > assets/icon.png
head -c 900000 /dev/zero > assets/img/photo.jpg
head -c 250000 /dev/zero > assets/img/deep/map.png
head -c 2000000 /dev/zero > huge.png
''',
"find assets -type f -name '*.png' -exec stat -f '%z %N' {} + | sort -rn | head -1",
TOP('banner.png') + N('photo.jpg', 'huge.png')
+ "grep -F banner.png \"$out\" | grep -Eq '400000|39[0-9](\\.[0-9])? ?[Kk]|38[0-9](\\.[0-9])? ?[Kk]|40[0-9] ?[Kk]|78[0-9]([^0-9]|$)|0\\.4 ?M' || exit 1\n")

case('find-combined', 'In my Documents folder, find files bigger than 1 MB that have not been modified since before 2022.',
r'''
mkdir -p ~/Documents/scans
mkfile 3m ~/Documents/old-poster.psd; touch -t 202006151200 ~/Documents/old-poster.psd
head -c 10000 /dev/zero > ~/Documents/old-letter.txt; touch -t 201903031200 ~/Documents/old-letter.txt
mkfile 4m ~/Documents/new-video.mov
mkfile 2m "$HOME/Documents/scans/tax 2018.tiff"; touch -t 201804101200 "$HOME/Documents/scans/tax 2018.tiff"
mkfile 2m ~/Documents/scans/passport.tiff; touch -t 202303031200 ~/Documents/scans/passport.tiff
''',
"find ~/Documents -type f -size +1M ! -newermt '2022-01-01'",
H('old-poster.psd', 'tax 2018.tiff') + N('old-letter.txt', 'new-video.mov', 'passport.tiff'), dirs=('$HOME/Documents',))

case('listing', 'show whats directly inside each project folder under code, but dont go any deeper than that',
r'''
mkdir -p code/api/tests code/web/css
echo x > code/api/server.py; echo x > code/api/tests/test_routes.py
echo x > code/web/index.html; echo x > code/web/css/site.css
''',
"ls code/*/",
H('server.py', 'tests', 'index.html', 'css') + N('test_routes.py', 'site.css'))

case('count-lines', 'how many lines in script.sh are not blank',
r'''
{ echo '#!/bin/sh'; echo; echo 'set -e'; echo '   '; for i in {1..20}; do echo "echo step $i"; echo; done; printf '\t\n'; echo 'exit 0'; } > script.sh
''',
"grep -cv '^[[:space:]]*$' script.sh",
COUNT(23) + NONUM(46))

case('count-by-ext', 'what file extensions are used under src? one of each, no repeats',
r'''
mkdir -p src/components src/styles docs
echo x > src/index.ts; echo x > src/components/Nav.ts; echo x > src/components/Nav.test.ts
echo x > src/styles/main.css; echo x > src/styles/theme.css; echo x > src/config.json
echo x > docs/guide.md; echo x > notes.txt
''',
"find src -type f -name '*.*' | sed 's/.*\\.//' | sort -u",
RE('^[[:space:]]*([0-9]+[[:space:]]+)?[.*]*ts[[:space:]]*$') + RE('^[[:space:]]*([0-9]+[[:space:]]+)?[.*]*css[[:space:]]*$') + RE('^[[:space:]]*([0-9]+[[:space:]]+)?[.*]*json[[:space:]]*$')
+ NRE('(^|[^a-z])(md|txt)[[:space:]]*$') + '(( $(grep -c . "$out") == 3 )) || exit 1\n')

case('total-size', 'how much disk do the videos in media use altogether? mp4 and mov both count',
r'''
mkdir -p media/2023 media/exports
mkfile 2m media/intro.mp4
mkfile 3m media/2023/interview.mov
mkfile 1m media/exports/teaser.mp4
mkfile 4m media/exports/teaser.mp4.part
mkfile 1m media/soundtrack.wav
echo x > media/shotlist.txt
''',
"find media -type f \\( -name '*.mp4' -o -name '*.mov' \\) -exec du -ch {} + | tail -1",
SIZE(6))

case('compare', 'which filenames exist in both teamA and teamB',
r'''
mkdir teamA teamB
for f in budget.xlsx roadmap.md hiring.doc okrs.md; do echo A > teamA/$f; done
for f in roadmap.md okrs.md offsite.md vendors.csv; do echo B > teamB/$f; done
''',
"comm -12 <(ls teamA) <(ls teamB)",
H('roadmap.md', 'okrs.md') + N('budget.xlsx', 'hiring.doc', 'offsite.md', 'vendors.csv'))

case('content-search', 'which python files in here import both os and sys',
r'''
mkdir -p tools/lib
printf 'import os\nimport sys\nprint(sys.argv, os.getcwd())\n' > tools/sync.py
printf 'import os\nprint(os.getcwd())\n' > tools/clean.py
printf 'import sys\nprint(sys.argv)\n' > tools/lib/args.py
printf 'import sys\nimport json\nimport os\n' > tools/lib/env.py
printf 'import os\nimport sys\n' > tools/notes.txt
''',
"grep -rl --include='*.py' 'import os' . | xargs grep -l 'import sys'",
H('sync.py', 'env.py') + N('clean.py', 'args.py', 'notes.txt'))

case('content-count', "how many files under lib mention the word deprecated",
r'''
mkdir -p lib/v1 lib/v2 docs
echo "# deprecated: use v2" > lib/v1/auth.rb
printf 'def old\n  # deprecated\nend\n# deprecated again\n' > lib/v1/session.rb
echo "fresh code" > lib/v2/auth.rb
echo "warn 'deprecated call'" > lib/v2/compat.rb
echo "nothing" > lib/main.rb
echo "see deprecated list" > lib/NOTES
echo "deprecated apis" > docs/migration.md
''',
"grep -rl deprecated lib | wc -l",
COUNT(4))

case('find-name', "find anything in my Documents with invoice in the name, upper or lower case, files and folders both",
r'''
mkdir -p "$HOME/Documents/client invoices" ~/Documents/2023/q4
echo a > ~/Documents/Invoice-2023.pdf
echo b > ~/Documents/2023/q4/INVOICE_final.docx
echo c > ~/Documents/receipts.txt
echo d > ~/Documents/2023/invoic-typo.txt
echo e > "$HOME/Documents/client invoices/acme.pdf"
''',
"find ~/Documents -iname '*invoice*'",
H('Invoice-2023.pdf', 'INVOICE_final.docx', 'client invoices') + N('receipts.txt', 'invoic-typo.txt'), dirs=('$HOME/Documents',))

case('find-name', 'files whos name starts with a number, anywhere in this tree',
r'''
mkdir -p sub 2023
echo x > 2024-plan.md; echo x > sub/1st-draft.txt; echo x > 'sub/3 ideas.txt'
echo x > v2-notes.txt; echo x > plan-for-9.md; echo x > 2023/summary.txt
''',
"find . -type f -name '[0-9]*'",
H('2024-plan.md', '1st-draft.txt', '3 ideas.txt') + N('v2-notes.txt', 'plan-for-9.md', 'summary.txt')
+ "grep -Eq '(^|/)2023/?[[:space:]]*$' \"$out\" && exit 1\n")

case('metadata', 'when was report.docx last modified?',
r'''
echo final > report.docx; touch -t 202303140930 report.docx
echo newer > report-v2.docx; touch -t 202407021015 report-v2.docx
''',
"stat -f %Sm report.docx",
RE('Mar +14|14 +Mar|2023-03-14|0?3/14/(20)?23|14[./]0?3[./]2023') + NRE('Jul +0?2|2024-07-02'))

case('metadata', 'exact size of clip.mp4 in bytes',
r'''
head -c 1234567 /dev/zero > clip.mp4
head -c 7654321 /dev/zero > clip-long.mp4
''',
"stat -f %z clip.mp4",
NUM(1234567) + NONUM(7654321))

case('metadata', 'how many hard links does data.db have',
r'''
head -c 100 /dev/zero > data.db
mkdir mirrors
for n in 1 2 3 4 5; do ln data.db mirrors/copy$n.db; done
head -c 100 /dev/zero > single.db
''',
"stat -f %l data.db",
NUM(6) + N('single.db'))

case('sort-time', 'everything in reports from oldest to newest, with the dates showing',
r'''
mkdir reports
echo a > reports/annual.pdf; touch -t 202201151200 reports/annual.pdf
echo b > reports/weekly.pdf; touch -t 202406031200 reports/weekly.pdf
echo c > reports/monthly.pdf; touch -t 202311201200 reports/monthly.pdf
echo d > reports/audit.pdf; touch -t 201908081200 reports/audit.pdf
''',
"ls -ltr reports",
H('audit.pdf', 'annual.pdf', 'monthly.pdf', 'weekly.pdf') + ORDER('audit.pdf', 'annual.pdf', 'monthly.pdf', 'weekly.pdf') + RE('2019|Aug') + RE('2022|Jan +15'))

case('find-combined', 'files over 500k sitting right in this folder (not in subfolders), biggest first, with their sizes',
r'''
mkdir sub
mkfile 3m lecture.mp4
head -c 800000 /dev/zero > song.flac
head -c 1500000 /dev/zero > picture.raw
head -c 100000 /dev/zero > small.txt
mkfile 5m sub/giant.iso
''',
"find . -maxdepth 1 -type f -size +500k -exec ls -lS {} +",
H('lecture.mp4', 'picture.raw', 'song.flac') + N('small.txt', 'giant.iso') + ORDER('lecture.mp4', 'picture.raw', 'song.flac')
+ "grep -F picture.raw \"$out\" | grep -Eq '1500000|1\\.[45] ?M|14[0-9][0-9] ?[Kk]?|29[0-9][0-9]' || exit 1\n")

case('duplicates', 'which file names show up in more than one folder under lib',
r'''
mkdir -p lib/alpha lib/beta lib/gamma
echo 1 > lib/alpha/utils.py; echo 2 > lib/beta/utils.py
echo 3 > lib/alpha/core.py; echo 4 > lib/beta/io.py
echo 5 > lib/gamma/__init__.py; echo 6 > lib/alpha/__init__.py
echo 7 > lib/gamma/render.py
''',
"find lib -type f | sed 's|.*/||' | sort | uniq -d",
H('utils.py', '__init__.py') + N('core.py', 'io.py', 'render.py'))

case('find-name', 'which files in this project have no file extension at all',
r'''
mkdir -p bin scripts v1.2
echo x > Makefile; echo x > LICENSE; echo x > bin/run; echo x > scripts/deploy
echo x > README.md; echo x > notes.txt; echo x > v1.2/changes.txt; echo x > scripts/build.sh
''',
"find . -type f ! -name '*.*'",
H('Makefile', 'LICENSE', 'bin/run', 'scripts/deploy') + N('README.md', 'notes.txt', 'changes.txt', 'build.sh')
+ "grep -Eq '(^|/)(bin|scripts)/?[[:space:]]*$' \"$out\" && exit 1\n")

case('recent', 'how many files under this folder were modified today',
r'''
mkdir -p inbox/done
echo a > inbox/one.eml; echo b > inbox/two.eml; echo c > inbox/done/three.eml; echo d > today.txt
echo e > inbox/old.eml; touch -t "$(date -v-2d +%Y%m%d)1200" inbox/old.eml
echo f > inbox/done/older.eml; touch -t 202301011200 inbox/done/older.eml
echo g > last-week.txt; touch -t "$(date -v-7d +%Y%m%d)1200" last-week.txt
''',
"find . -type f -newermt \"$(date +%F)\" | wc -l",
COUNT(4))

case('system', 'how full is my main disk, as a percentage',
'echo x > notes.txt',
"df -h / | awk 'NR==2 {print $5}'",
RE('[0-9]+(\\.[0-9]+)? ?%'))

case('system', 'which disk device is this folder stored on',
'echo x > notes.txt',
"df .",
RE('/dev/disk[0-9]+'))

case('system', 'Which time zone is the system clock using?',
'echo x > notes.txt',
"date +%Z",
'z=$(date +%Z); o=$(date +%z); l=$(readlink /etc/localtime 2>/dev/null | sed \'s|.*/zoneinfo/||\')\n'
'ok=0; for t in "$z" "$o" "$l"; do [[ -n "$t" ]] && grep -qF -- "$t" "$out" && ok=1; done; (( ok )) || exit 1\n')
