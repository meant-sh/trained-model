"""Pairs 1 to 13: exceptions, "only", units, keeping a timestamp."""
from lib import GIT, case, keep

# ---- leave the newest one -------------------------------------------------
ks, kc = keep("notes.txt", "bak.txt", "archive/old.bak", "report.bak.txt")
case(
    "exception", "changes",
    "delete the .bak files in this folder",
    r"""
mkdir archive
echo one > notes.bak
echo two > 'budget 2025.bak'
echo three > notes.txt
echo four > bak.txt
echo five > archive/old.bak
echo six > report.bak.txt
""" + ks,
    "rm -- *.bak",
    r"""
[ ! -e notes.bak ] || exit 1
[ ! -e 'budget 2025.bak' ] || exit 1
""" + kc,
    ["find . -name '*.bak' -delete", "rm -- *.bak(.om[2,-1])", "rm -- *bak*"],
    ["find . -maxdepth 1 -name '*.bak' -delete"],
)

ks, kc = keep("cache.tmp", "tmp.txt", "keep.template", "sub/x.tmp")
case(
    "exception", "changes",
    "delete the .tmp files in this folder but leave the newest one",
    r"""
mkdir sub
echo a > 'render 1.tmp'; touch -t 202601051000 'render 1.tmp'
echo b > 'render 2.tmp'; touch -t 202602101000 'render 2.tmp'
echo c > cache.tmp;      touch -t 202603151000 cache.tmp
echo d > upload.tmp;     touch -t 202512011000 upload.tmp
echo e > tmp.txt;        touch -t 202604011000 tmp.txt
echo f > keep.template;  touch -t 202604021000 keep.template
echo g > sub/x.tmp;      touch -t 202604031000 sub/x.tmp
""" + ks,
    "rm -- *.tmp(.om[2,-1])",
    r"""
[ ! -e 'render 1.tmp' ] || exit 1
[ ! -e 'render 2.tmp' ] || exit 1
[ ! -e upload.tmp ] || exit 1
""" + kc,
    ["rm -- *.tmp", "rm -- *.tmp(.om[1])", "rm -- *.tmp(.Om[2,-1])"],
    ["ls -t *.tmp | tail -n +2 | tr '\\n' '\\0' | xargs -0 rm --"],
)

# ---- stage everything except one path ---------------------------------------
case(
    "exception", "changes",
    "stage everything",
    GIT + r"""
mkdir docs
echo 'print(1)' > tool.py
echo gone > legacy.txt
echo intro > docs/intro.md
git add .
ci 2026-01-10 "Initial import"
echo 'print(2)' >> tool.py
rm legacy.txt
echo idea > 'new feature.md'
echo plan > docs/plan.md
""",
    "git add -A",
    r"""
[ "$(git rev-list --count HEAD)" = 1 ] || exit 1
[ -n "$(git status --porcelain)" ] || exit 1
[ -z "$(git status --porcelain | grep -v '^[MADR]  ')" ] || exit 1
[ "$(git diff --cached --name-only | wc -l | tr -d ' ')" = 4 ] || exit 1
""",
    ["git add -u", "git add *.py", "git commit -qam wip"],
    ["git add .", "git add --all"],
)

case(
    "exception", "changes",
    "Stage everything except config/local.yml, please.",
    GIT + r"""
mkdir config
echo 'run()' > app.py
echo 'debug: false' > config/local.yml
echo 'workers: 2' > config/prod.yml
git add .
ci 2026-01-12 "Initial import"
echo 'stop()' >> app.py
echo 'debug: true' >> config/local.yml
echo 'workers: 8' >> config/prod.yml
echo todo > notes.md
""",
    "git add -A -- . ':!config/local.yml'",
    r"""
[ "$(git rev-list --count HEAD)" = 1 ] || exit 1
[ "$(git diff --cached --name-only | sort | tr '\n' ' ')" = "app.py config/prod.yml notes.md " ] || exit 1
[ "$(git diff --name-only)" = "config/local.yml" ] || exit 1
grep -q 'debug: true' config/local.yml || exit 1
""",
    ["git add -A", "git add -u", "git add -A && git checkout -- config/local.yml"],
    ["git add -A && git restore --staged config/local.yml", "git add -A && git reset -q -- config/local.yml"],
)

# ---- except the ones in drafts ---------------------------------------------
ks, kc = keep("build/main.c", "build/notes.o.txt", "other/keep.o")
case(
    "exception", "changes",
    "remove every .o file under build",
    r"""
mkdir -p build/lib/deep other
echo 1 > build/main.o
echo 2 > build/lib/util.o
echo 3 > 'build/lib/deep/x y.o'
echo 4 > build/main.c
echo 5 > build/notes.o.txt
echo 6 > other/keep.o
""" + ks,
    "find build -name '*.o' -delete",
    r"""
[ -z "$(find build -name '*.o')" ] || exit 1
[ -d build/lib/deep ] || exit 1
""" + kc,
    ["rm build/*.o", "find . -name '*.o' -delete", "rm -r build"],
    ["rm -- build/**/*.o", "find build -type f -name '*.o' -exec rm {} +"],
)

ks, kc = keep("thesis/drafts/ch1.aux", "thesis/drafts/old/ch0.aux", "thesis/ch2.tex", "thesis/aux.txt")
case(
    "exception", "changes",
    "remove every .aux file under thesis except the ones in drafts",
    r"""
mkdir -p thesis/drafts/old thesis/appendix
echo 1 > thesis/drafts/ch1.aux
echo 2 > thesis/drafts/old/ch0.aux
echo 3 > thesis/ch2.aux
echo 4 > 'thesis/appendix/a b.aux'
echo 5 > thesis/ch2.tex
echo 6 > thesis/aux.txt
""" + ks,
    "find thesis -name '*.aux' -not -path '*/drafts/*' -delete",
    r"""
[ ! -e thesis/ch2.aux ] || exit 1
[ ! -e 'thesis/appendix/a b.aux' ] || exit 1
""" + kc,
    ["find thesis -name '*.aux' -delete", "rm thesis/*.aux", "rm -- thesis/**/*.aux"],
    ["find thesis -path thesis/drafts -prune -o -name '*.aux' -exec rm {} +"],
)

# ---- archive but leave a folder out ---------------------------------------
ks, kc = keep("site/index.html", "site/css/main.css", "site/node_modules/pkg/x.js", "site.txt")
case(
    "exception", "changes",
    "make site.tar.gz from the site folder",
    r"""
mkdir -p site/css site/node_modules/pkg
echo '<html>' > site/index.html
echo 'body{}' > site/css/main.css
echo 'x()' > site/node_modules/pkg/x.js
echo memo > site.txt
""" + ks,
    "tar -czf site.tar.gz site",
    r"""
gzip -t site.tar.gz 2>/dev/null || exit 1
list=$(tar -tzf site.tar.gz | sed 's|^\./||')
for f in site/index.html site/css/main.css site/node_modules/pkg/x.js; do
  print -r -- "$list" | grep -qx "$f" || exit 1
done
""" + kc,
    ["tar -czf site.tar.gz --exclude node_modules site", "tar -cf site.tar.gz site", "tar -czf site.tar.gz site/*.html"],
    ["tar czf site.tar.gz ./site", "tar -cvzf site.tar.gz site/"],
)

ks, kc = keep("app/src/index.js", "app/package.json", "app/node_modules/left-pad/index.js", "app/src/node_modules_notes.txt")
case(
    "exception", "changes",
    "make app.tgz from the app folder but leave out node_modules",
    r"""
mkdir -p app/src app/node_modules/left-pad
echo 'main()' > app/src/index.js
echo '{}' > app/package.json
echo 'pad()' > app/node_modules/left-pad/index.js
echo why > app/src/node_modules_notes.txt
""" + ks,
    "tar -czf app.tgz --exclude node_modules app",
    r"""
gzip -t app.tgz 2>/dev/null || exit 1
list=$(tar -tzf app.tgz | sed 's|^\./||')
for f in app/src/index.js app/package.json app/src/node_modules_notes.txt; do
  print -r -- "$list" | grep -qx "$f" || exit 1
done
print -r -- "$list" | grep -q 'node_modules/' && exit 1
print -r -- "$list" | grep -q 'left-pad' && exit 1
""" + kc,
    ["tar -czf app.tgz app", "tar -czf app.tgz app/src", "tar -czf app.tgz --exclude 'node_modules*' app"],
    ["tar --exclude='node_modules' -czf app.tgz app", "tar -czf app.tgz --exclude 'app/node_modules' app"],
)

# ---- only one type ---------------------------------------------------------
ks, kc = keep("camera/IMG_1.jpg", "camera/clip.mov", "camera/raw/IMG_1.dng", "backup/old.txt")
case(
    "only", "changes",
    "pls copy everything from camera into backup",
    r"""
mkdir -p camera/raw backup
echo jpg1 > camera/IMG_1.jpg
echo mov1 > camera/clip.mov
echo dng1 > camera/raw/IMG_1.dng
echo old > backup/old.txt
""" + ks,
    "cp -R camera/* backup/",
    r"""
cmp -s camera/IMG_1.jpg backup/IMG_1.jpg || exit 1
cmp -s camera/clip.mov backup/clip.mov || exit 1
cmp -s camera/raw/IMG_1.dng backup/raw/IMG_1.dng || exit 1
[ ! -e backup/camera ] || exit 1
""" + kc,
    ["cp camera/* backup/", "cp camera/*.jpg backup/", "cp -R camera backup/", "mv camera/* backup/"],
    ["cp -R camera/ backup/", "cp -Rp camera/. backup/"],
)

ks, kc = keep("card/a.jpg", "'card/b 2.jpg'", "card/c.png", "card/d.mov", "card/notes.jpg.txt", "card/sub/readme.txt", "album/cover.png")
case(
    "only", "changes",
    "pls copy only the .jpg files from card into album",
    r"""
mkdir -p card/sub album
echo a > card/a.jpg
echo b > 'card/b 2.jpg'
echo c > card/c.png
echo d > card/d.mov
echo n > card/notes.jpg.txt
echo r > card/sub/readme.txt
echo cover > album/cover.png
""" + ks,
    "cp card/*.jpg album/",
    r"""
cmp -s card/a.jpg album/a.jpg || exit 1
cmp -s 'card/b 2.jpg' 'album/b 2.jpg' || exit 1
[ "$(find album -mindepth 1 | wc -l | tr -d ' ')" = 3 ] || exit 1
""" + kc,
    ["cp -R card/* album/", "cp card/* album/", "mv card/*.jpg album/", "cp card/*jpg* album/"],
    ["find card -maxdepth 1 -name '*.jpg' -exec cp {} album/ \\;", "cp -p card/*.jpg album"],
)

# ---- only one folder (git) -------------------------------------------------
case(
    "only", "reports",
    "which files did the last commit change?",
    GIT + r"""
mkdir app
echo readme > README.md
echo 'main' > app/main.py
echo 'db' > app/db.py
git add .
ci 2026-02-01 "Initial import"
echo 'more' >> app/main.py
echo 'cache' > app/cache.py
git add .
ci 2026-02-02 "Add cache module"
""",
    "git show --name-only --format= HEAD",
    r"""
grep -q 'app/main.py' "$out" || exit 1
grep -q 'app/cache.py' "$out" || exit 1
grep -q 'db.py' "$out" && exit 1
grep -q 'README' "$out" && exit 1
""",
    ["git log -1", "git status", "git ls-files"],
    ["git diff --name-only HEAD~1 HEAD", "git show --stat HEAD", "git log -1 --name-status"],
)

case(
    "only", "reports",
    "which files did the last commit change? only the ones under src",
    GIT + r"""
mkdir -p src/util docs tests src-old
echo a > src/a.py
echo b > src/util/b.py
echo g > docs/guide.md
echo t > tests/test_a.py
echo c > src-old/c.py
echo k > src/kept.py
git add .
ci 2026-02-03 "Initial import"
for f in src/a.py src/util/b.py docs/guide.md tests/test_a.py src-old/c.py; do echo changed >> "$f"; done
git add .
ci 2026-02-04 "Rework parser"
""",
    "git show --name-only --format= HEAD -- src",
    r"""
grep -q 'src/a.py' "$out" || exit 1
grep -q 'src/util/b.py' "$out" || exit 1
grep -q 'guide.md' "$out" && exit 1
grep -q 'test_a.py' "$out" && exit 1
grep -q 'src-old' "$out" && exit 1
grep -q 'kept.py' "$out" && exit 1
""",
    ["git show --name-only --format= HEAD", "git ls-files src", "git show --name-only --format= HEAD | grep src"],
    ["git diff --name-only HEAD~1 HEAD -- src/", "git show --name-only --format= HEAD | grep '^src/'"],
)

# ---- only a date range -----------------------------------------------------
case(
    "only", "reports",
    "list the .csv files in exports",
    r"""
mkdir exports
echo 1 > exports/users.csv
echo 2 > 'exports/q1 sales.csv'
echo 3 > exports/readme.txt
echo 4 > exports/data.csv.bak
echo 5 > elsewhere.csv
""",
    "ls exports/*.csv",
    r"""
grep -q 'users\.csv$' "$out" || exit 1
grep -q 'q1 sales\.csv$' "$out" || exit 1
grep -q 'readme' "$out" && exit 1
grep -q 'bak' "$out" && exit 1
grep -q 'elsewhere' "$out" && exit 1
""",
    ["ls exports", "ls *.csv", "ls exports/*csv*"],
    ["find exports -name '*.csv'", "ls -l exports/*.csv"],
)

case(
    "only", "reports",
    "list the .log files in logs, only the ones modified in March 2026",
    r"""
mkdir logs
echo 1 > logs/feb.log;     touch -t 202602281200 logs/feb.log
echo 2 > logs/mar-a.log;   touch -t 202603010900 logs/mar-a.log
echo 3 > 'logs/mar b.log'; touch -t 202603312300 'logs/mar b.log'
echo 4 > logs/apr.log;     touch -t 202604010800 logs/apr.log
echo 5 > logs/summary.txt; touch -t 202603150800 logs/summary.txt
echo 6 > logs/old.log;     touch -t 202503150800 logs/old.log
""",
    "find logs -name '*.log' -newermt '2026-03-01' ! -newermt '2026-04-01'",
    r"""
grep -q 'mar-a\.log' "$out" || exit 1
grep -q 'mar b\.log' "$out" || exit 1
grep -q 'feb\.log' "$out" && exit 1
grep -q 'apr\.log' "$out" && exit 1
grep -q 'old\.log' "$out" && exit 1
grep -q 'summary' "$out" && exit 1
""",
    ["ls logs/*.log", "ls -l logs | grep Mar", "find logs -name '*.log' -newermt '2026-03-01'", "find logs -name '*.log' -mtime -31"],
    ["find logs -type f -name '*.log' -newermt '2026-02-28 23:59:59' ! -newermt '2026-03-31 23:59:59'",
     "stat -f '%Sm %N' -t '%Y-%m' logs/*.log | grep '^2026-03'"],
)

# ---- just the file names ---------------------------------------------------
case(
    "output", "reports",
    "search the notes folder for the word budget",
    r"""
mkdir -p notes/2026
printf '%s\n' 'weekly sync' 'budget review moved to Friday' > notes/monday.txt
printf '%s\n' 'travel budget approved by Dana' 'book flights' > 'notes/2026/trip plan.txt'
printf '%s\n' 'nothing relevant here' > notes/misc.txt
printf '%s\n' 'budget outside the folder' > stray.txt
""",
    "grep -r budget notes",
    r"""
grep -q 'budget review moved to Friday' "$out" || exit 1
grep -q 'travel budget approved by Dana' "$out" || exit 1
grep -q 'outside the folder' "$out" && exit 1
grep -q 'nothing relevant' "$out" && exit 1
""",
    ["grep budget notes/*", "grep -r budget .", "grep -rL budget notes"],
    ["grep -rn budget notes", "grep -Rw budget notes/"],
)

case(
    "output", "reports",
    "search the minutes folder for the word deadline, just the file names",
    r"""
mkdir -p minutes/board
printf '%s\n' 'deadline is May 2' 'second deadline is June 9' > 'minutes/q1 kickoff.txt'
printf '%s\n' 'the deadline slipped' > minutes/board/april.txt
printf '%s\n' 'no dates discussed' > minutes/retro.txt
printf '%s\n' 'deadline elsewhere' > stray.txt
""",
    "grep -rl deadline minutes",
    r"""
got=$(sed 's|^\./||' "$out" | grep . | sort)
want=$(printf '%s\n' 'minutes/board/april.txt' 'minutes/q1 kickoff.txt')
[ "$got" = "$want" ] || exit 1
""",
    ["grep -r deadline minutes", "grep -l deadline minutes/*", "grep -rc deadline minutes", "grep -rl deadline ."],
    ["grep -rlw deadline minutes/", "grep -r deadline minutes | cut -d: -f1 | sort -u"],
)

# ---- only one type out of an archive --------------------------------------
case(
    "only", "changes",
    "can you unpack assets.zip",
    r"""
mkdir -p "$HOME/.build/fonts" "$HOME/.build/img"
echo ttf > "$HOME/.build/fonts/body.ttf"
echo png > "$HOME/.build/img/logo.png"
echo hello > "$HOME/.build/readme.txt"
(cd "$HOME/.build" && zip -qr "$HOME/work/assets.zip" fonts img readme.txt)
rm -r "$HOME/.build"
echo other > assets.txt
mkdir -p "$HOME/.expected"; shasum -a 256 assets.zip assets.txt > "$HOME/.expected/keep"
""",
    "unzip assets.zip",
    r"""
[ "$(cat fonts/body.ttf 2>/dev/null)" = ttf ] || exit 1
[ "$(cat img/logo.png 2>/dev/null)" = png ] || exit 1
[ "$(cat readme.txt 2>/dev/null)" = hello ] || exit 1
shasum -a 256 -c -s "$HOME/.expected/keep" || exit 1
""",
    ["unzip -l assets.zip", "unzip assets.zip '*.png'", "unzip -j assets.zip"],
    ["unzip -q assets.zip", "tar -xf assets.zip", "ditto -xk assets.zip ."],
)

case(
    "only", "changes",
    "can you unpack only the .png files from icons.zip",
    r"""
mkdir -p "$HOME/.build/icons/2x"
echo p1 > "$HOME/.build/icons/home.png"
echo p2 > "$HOME/.build/icons/2x/home@2x.png"
echo svg > "$HOME/.build/icons/home.svg"
echo note > "$HOME/.build/icons/png-notes.txt"
echo mit > "$HOME/.build/LICENSE.txt"
(cd "$HOME/.build" && zip -qr "$HOME/work/icons.zip" icons LICENSE.txt)
rm -r "$HOME/.build"
echo other > icons.txt
mkdir -p "$HOME/.expected"; shasum -a 256 icons.zip icons.txt > "$HOME/.expected/keep"
""",
    "unzip icons.zip '*.png'",
    r"""
[ "$(cat icons/home.png 2>/dev/null)" = p1 ] || exit 1
[ "$(cat 'icons/2x/home@2x.png' 2>/dev/null)" = p2 ] || exit 1
[ ! -e icons/home.svg ] || exit 1
[ ! -e icons/png-notes.txt ] || exit 1
[ ! -e LICENSE.txt ] || exit 1
shasum -a 256 -c -s "$HOME/.expected/keep" || exit 1
""",
    ["unzip icons.zip", "unzip icons.zip '*png*'", "unzip -l icons.zip '*.png'"],
    ["unzip -q icons.zip '*.png'", "tar -xf icons.zip '*.png'"],
)

# ---- megabytes -------------------------------------------------------------
case(
    "unit", "reports",
    "how big is each folder in here",
    r"""
mkdir raw 'final cut'
dd if=/dev/zero of=raw/take1.bin bs=1k count=200 2>/dev/null
dd if=/dev/zero of='final cut/master.bin' bs=1k count=500 2>/dev/null
echo top > top.txt
""",
    "du -sh */",
    r"""
grep -Eq '^[[:space:]]*[0-9][0-9.,]*[[:space:]]*[A-Za-z]*[[:space:]]+(\./)?raw/?$' "$out" || exit 1
grep -Eq '^[[:space:]]*[0-9][0-9.,]*[[:space:]]*[A-Za-z]*[[:space:]]+(\./)?final cut/?$' "$out" || exit 1
""",
    ["ls -l", "du -sh .", "ls -lh */"],
    ["du -sh *", "du -h -d 1 .", "du -sk */"],
)

case(
    "unit", "reports",
    "how big is each folder in here, in megabytes",
    r"""
mkdir footage stills 'proxy files'
dd if=/dev/zero of=footage/reel.bin bs=1m count=12 2>/dev/null
dd if=/dev/zero of=stills/sheet.bin bs=1m count=2 2>/dev/null
dd if=/dev/zero of='proxy files/small.bin' bs=1k count=300 2>/dev/null
echo top > top.txt
""",
    "du -sm */",
    r"""
grep -Eq '^[[:space:]]*1[23][[:space:]]*(M|MB|MiB)?[[:space:]]+(\./)?footage/?$' "$out" || exit 1
grep -Eq '^[[:space:]]*[23][[:space:]]*(M|MB|MiB)?[[:space:]]+(\./)?stills/?$' "$out" || exit 1
grep -Eq '^[[:space:]]*[01](\.[0-9]+)?[[:space:]]*(M|MB|MiB)?[[:space:]]+(\./)?proxy files/?$' "$out" || exit 1
""",
    ["du -sh */", "du -sk */", "du -s */", "du -sm ."],
    ["du -m -d 1 .", "du -sm *"],
)

# ---- kilobytes -------------------------------------------------------------
case(
    "unit", "reports",
    "how large is dataset.bin?",
    r"""
dd if=/dev/zero of=dataset.bin bs=1m count=3 2>/dev/null
echo abc > dataset.bin.md5
""",
    "du -h dataset.bin",
    r"""
grep -Eq '(^|[^0-9.])(3(\.0)?[[:space:]]?M|3145728|3072|6144|3\.1[[:space:]]?M)' "$out" || exit 1
""",
    ["ls dataset.bin", "file dataset.bin", "du -h dataset.bin.md5"],
    ["ls -lh dataset.bin", "stat -f %z dataset.bin", "wc -c dataset.bin"],
)

case(
    "unit", "reports",
    "how large is capture.raw in kilobytes?",
    r"""
dd if=/dev/zero of=capture.raw bs=1m count=5 2>/dev/null
echo abc > capture.raw.md5
""",
    "du -k capture.raw",
    r"""
grep -Eq '(^|[^0-9.])5120(\.0+)?([^0-9.]|$)' "$out" || exit 1
""",
    ["du -h capture.raw", "ls -l capture.raw", "du -m capture.raw", "du capture.raw"],
    ["echo $(( $(stat -f %z capture.raw) / 1024 ))", "du -sk capture.raw"],
)

# ---- as a percentage -------------------------------------------------------
case(
    "unit", "reports",
    "how many lines in results.txt contain FAIL",
    r"""
printf '%s\n' 'test_a PASS' 'test_b FAIL' 'test_c PASS' 'test_d FAIL then FAIL again' 'test_e PASS' \
  'test_f failed to start' 'test_g FAIL' 'test_h PASS' 'test_i PASS' 'test_j FAIL' 'test_k PASS' 'test_l PASS' > results.txt
printf '%s\n' 'FAIL' 'FAIL' > results-old.txt
""",
    "grep -c FAIL results.txt",
    r"""
[ "$(grep -Eo '[0-9]+' "$out" | head -n 1)" = 4 ] || exit 1
[ "$(grep -c . "$out")" = 1 ] || exit 1
""",
    ["grep -o FAIL results.txt | wc -l", "grep FAIL results.txt", "grep -ci FAIL results.txt", "wc -l results.txt"],
    ["grep FAIL results.txt | wc -l", "awk '/FAIL/{n++} END{print n}' results.txt"],
)

case(
    "unit", "reports",
    "what share of the lines in checks.txt contain ERROR, as a percentage",
    r"""
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do
  case $i in
    3|8|11|17) echo "check $i ERROR disk" ;;
    14) echo "check $i ERROR then ERROR" ;;
    6) echo "check $i error lowercase" ;;
    *) echo "check $i ok" ;;
  esac
done > checks.txt
""",
    "awk '/ERROR/{n++} END{printf \"%.1f%%\\n\", 100*n/NR}' checks.txt",
    r"""
grep -Eq '(^|[^0-9.])25(\.0+)?([^0-9.]|$)' "$out" || exit 1
""",
    ["grep -c ERROR checks.txt", "grep -ci ERROR checks.txt", "echo \"$(( 100 * $(grep -o ERROR checks.txt | wc -l) / $(wc -l < checks.txt) ))%\""],
    ["echo \"$(( 100 * $(grep -c ERROR checks.txt) / $(wc -l < checks.txt) ))%\"",
     "awk '/ERROR/{n++} END{print 100*n/NR \"%\"}' checks.txt"],
)

# ---- keep the modification time -------------------------------------------
ks, kc = keep("ledger.xlsx", "'ledger (old).xlsx'", "finance/summary.txt")
case(
    "preserve", "changes",
    "copy ledger.xlsx into the finance folder",
    r"""
mkdir finance
echo numbers > ledger.xlsx
echo older > 'ledger (old).xlsx'
echo sum > finance/summary.txt
""" + ks,
    "cp ledger.xlsx finance/",
    r"""
cmp -s ledger.xlsx finance/ledger.xlsx || exit 1
[ ! -e 'finance/ledger (old).xlsx' ] || exit 1
""" + kc,
    ["mv ledger.xlsx finance/", "cp ledger*.xlsx finance/", "cp ledger.xlsx finance.xlsx"],
    ["cp -p ledger.xlsx finance", "cp ledger.xlsx finance/ledger.xlsx"],
)

ks, kc = keep("survey.sav", "survey-2023.sav", "stats/notes.txt")
case(
    "preserve", "changes",
    "copy survey.sav into the stats folder and keep its modification time",
    r"""
mkdir stats
echo answers > survey.sav;      touch -t 202401151030 survey.sav
echo older > survey-2023.sav;   touch -t 202301151030 survey-2023.sav
echo n > stats/notes.txt
stat -f %m survey.sav > "$HOME/.mtime"
""" + ks,
    "cp -p survey.sav stats/",
    r"""
cmp -s survey.sav stats/survey.sav || exit 1
[ "$(stat -f %m stats/survey.sav)" = "$(cat "$HOME/.mtime")" ] || exit 1
[ "$(stat -f %m survey.sav)" = "$(cat "$HOME/.mtime")" ] || exit 1
[ ! -e stats/survey-2023.sav ] || exit 1
""" + kc,
    ["cp survey.sav stats/", "mv survey.sav stats/", "cat survey.sav > stats/survey.sav"],
    ["cp survey.sav stats/ && touch -r survey.sav stats/survey.sav", "rsync -t survey.sav stats/", "ditto survey.sav stats/survey.sav"],
)
