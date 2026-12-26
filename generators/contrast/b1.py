"""Batch 1: ages and dates, archives, comparing files, suffixes, counting."""
from lib import *

# --- relative age versus fixed date, older versus newer ---
C("age-vs-date", "which files in logs/ haven't been modified in more than two weeks?",
r'''mkdir logs
echo a > logs/auth.log; echo b > logs/web.log; echo c > "logs/cron old.log"; echo d > logs/db.log; echo e > stale-root.log
touch -t "$(date -v-20d +%Y%m%d%H%M)" logs/auth.log
touch -t "$(date -v-40d +%Y%m%d%H%M)" "logs/cron old.log"
touch -t "$(date -v-3d +%Y%m%d%H%M)" logs/web.log
touch -t "$(date -v-13d +%Y%m%d%H%M)" logs/db.log
touch -t "$(date -v-90d +%Y%m%d%H%M)" stale-root.log
''',
"find logs -type f -mtime +14",
yes("auth.log", "cron old.log") + no("web.log", "db.log", "stale-root") + '[[ -f logs/auth.log && -f "logs/cron old.log" ]] || exit 1\n',
"reports", wrong="find logs -type f -mtime -14", alt="find logs -type f -mtime +2w")

C("age-vs-date", "List everything under reports that was last changed before 1 March 2026.",
r'''mkdir -p reports/2025
echo a > reports/q4-summary.pdf; echo b > "reports/feb draft.docx"; echo c > reports/march-plan.md; echo d > reports/mid-year.xlsx; echo e > reports/2025/budget.xls
touch -t 202601150900 reports/q4-summary.pdf
touch -t 202602281800 "reports/feb draft.docx"
touch -t 202603010900 reports/march-plan.md
touch -t 202606101200 reports/mid-year.xlsx
touch -t 202511201200 reports/2025/budget.xls
''',
"find reports -type f ! -newermt '2026-03-01'",
yes("q4-summary.pdf", "feb draft.docx", "budget.xls") + no("march-plan.md", "mid-year.xlsx") + "[[ -f reports/q4-summary.pdf && -f reports/2025/budget.xls ]] || exit 1\n",
"reports", wrong="find reports -type f -newermt '2026-03-01'", alt="find reports -type f -not -newermt '2026-03-01 00:00:00'")

C("age-vs-date", "show me the files in uploads that were modified within the last 2 days",
r'''mkdir uploads
echo a > "uploads/scan 7.png"; echo b > uploads/invoice.pdf; echo c > uploads/old-logo.svg; echo d > uploads/archive.tar
touch -t "$(date -v-5H +%Y%m%d%H%M)" "uploads/scan 7.png"
touch -t "$(date -v-30H +%Y%m%d%H%M)" uploads/invoice.pdf
touch -t "$(date -v-4d +%Y%m%d%H%M)" uploads/old-logo.svg
touch -t "$(date -v-30d +%Y%m%d%H%M)" uploads/archive.tar
''',
"find uploads -type f -mtime -2d",
yes("scan 7.png", "invoice.pdf") + no("old-logo.svg", "archive.tar"),
"reports", wrong="find uploads -type f -mtime +2d", alt="find uploads -type f -newermt \"$(date -v-2d '+%Y-%m-%d %H:%M:%S')\"")

C("age-vs-date", "delete the .tmp files in cache that are more than 30 days old",
r'''mkdir cache
echo a > cache/a.tmp; echo b > cache/b.tmp; echo c > "cache/session 12.tmp"; echo d > cache/keep.dat; echo e > scratch.tmp
touch -t "$(date -v-45d +%Y%m%d%H%M)" cache/a.tmp
touch -t "$(date -v-5d +%Y%m%d%H%M)" cache/b.tmp
touch -t "$(date -v-90d +%Y%m%d%H%M)" "cache/session 12.tmp"
touch -t "$(date -v-100d +%Y%m%d%H%M)" cache/keep.dat
touch -t "$(date -v-80d +%Y%m%d%H%M)" scratch.tmp
''' + snap("cache/b.tmp", "cache/keep.dat", "scratch.tmp"),
"find cache -type f -name '*.tmp' -mtime +30 -delete",
'[[ ! -e cache/a.tmp && ! -e "cache/session 12.tmp" ]] || exit 1\n' + UNCH,
"changes", wrong="rm cache/*.tmp", alt="find cache -type f -name '*.tmp' -mtime +30 -exec rm {} +")

C("age-vs-date", "Remove every .bak file under exports whose last modification was before 2025-07-01",
r'''mkdir -p exports/2025
echo a > exports/users.bak; echo b > exports/orders.bak; echo c > "exports/2025/old dump.bak"; echo d > exports/2025/june.csv; echo e > exports/fresh.bak
touch -t 202505021000 exports/users.bak
touch -t 202507010800 exports/orders.bak
touch -t 202503150900 "exports/2025/old dump.bak"
touch -t 202501010900 exports/2025/june.csv
touch -t 202611011200 exports/fresh.bak
''' + snap("exports/orders.bak", "exports/2025/june.csv", "exports/fresh.bak"),
"find exports -type f -name '*.bak' ! -newermt '2025-07-01' -delete",
'[[ ! -e exports/users.bak && ! -e "exports/2025/old dump.bak" ]] || exit 1\n' + UNCH,
"changes", wrong="find exports -type f -name '*.bak' -newermt '2025-07-01' -delete",
alt="find exports -name '*.bak' -type f -not -newermt '2025-07-01 00:00:00' -exec rm -- {} +")

# --- look inside an archive versus unpack it ---
C("list-vs-extract", "whats inside site-backup.tar.gz? dont unpack it",
r'''mkdir -p site/css
echo '<h1>hi</h1>' > site/index.html; echo 'body{}' > site/css/style.css
tar -czf site-backup.tar.gz site && rm -rf site
echo keep > notes.txt
''' + snap("site-backup.tar.gz", "notes.txt"),
"tar -tzf site-backup.tar.gz",
yes("index.html", "style.css") + "[[ ! -e site ]] || exit 1\n" + UNCH,
"reports", wrong="tar -xzf site-backup.tar.gz", alt="tar tf site-backup.tar.gz")

C("list-vs-extract", "Unpack fonts.tgz into the vendor folder.",
r'''mkdir -p fonts vendor
echo inter-data > fonts/Inter.ttf; echo mono-data > "fonts/Mono Bold.ttf"
tar -czf fonts.tgz fonts && rm -rf fonts
echo js > vendor/jquery.js
''' + snap("fonts.tgz", "vendor/jquery.js"),
"tar -xzf fonts.tgz -C vendor",
'[[ "$(cat vendor/fonts/Inter.ttf)" == inter-data && "$(cat "vendor/fonts/Mono Bold.ttf")" == mono-data ]] || exit 1\n[[ ! -e fonts ]] || exit 1\n' + UNCH,
"changes", wrong="tar -xzf fonts.tgz", alt="tar xf fonts.tgz --directory vendor")

C("list-vs-extract", "list the files in handouts.zip",
r'''mkdir handouts
echo one > handouts/week1.pdf; echo two > "handouts/week 2.pdf"
zip -qr handouts.zip handouts && rm -rf handouts
''' + snap("handouts.zip"),
"unzip -l handouts.zip",
yes("week1.pdf", "week 2.pdf") + "[[ ! -e handouts ]] || exit 1\n" + UNCH,
"reports", wrong="unzip handouts.zip", alt="zipinfo -1 handouts.zip")

C("list-vs-extract", "extract photos-2024.zip into a new folder called album",
r'''mkdir src
echo beach-new > src/beach.jpg; echo night > "src/city night.jpg"
(cd src && zip -q ../photos-2024.zip *) && rm -rf src
echo beach-mine > beach.jpg
''' + snap("photos-2024.zip", "beach.jpg"),
"unzip photos-2024.zip -d album",
'[[ "$(cat album/beach.jpg)" == beach-new && "$(cat "album/city night.jpg")" == night ]] || exit 1\n[[ ! -e "city night.jpg" ]] || exit 1\n' + UNCH,
"changes", wrong="unzip -n photos-2024.zip", alt="mkdir album && tar -xf photos-2024.zip -C album")

C("list-vs-extract", "Could you pull just README.md out of release.zip and leave the rest packed?",
r'''mkdir -p src/bin
echo readme-text > src/README.md; echo mit > src/LICENSE; echo tool > src/bin/tool
(cd src && zip -qr ../release.zip .) && rm -rf src
''' + snap("release.zip"),
"unzip release.zip README.md",
'[[ "$(cat README.md)" == readme-text ]] || exit 1\n[[ ! -e LICENSE && ! -e bin ]] || exit 1\n' + UNCH,
"changes", wrong="unzip release.zip", alt="tar -xf release.zip README.md")

C("list-vs-extract", "print whats in access.log.gz to the screen, without decompressing the file on disk",
r'''printf 'GET / 200\nPOST /login 302\nGET /favicon.ico 404\n' > access.log
''' + expect("GET / 200\nPOST /login 302\nGET /favicon.ico 404\n") + "gzip access.log\n" + snap("access.log.gz"),
"gzcat access.log.gz",
SAME + "[[ ! -e access.log ]] || exit 1\n" + UNCH,
"reports", wrong="gunzip access.log.gz", alt="gunzip -c access.log.gz")

C("list-vs-extract", "decompress metrics.csv.gz but keep the .gz file too",
r'''printf 'ts,cpu\n1,0.4\n2,0.9\n' > metrics.csv
gzip metrics.csv
echo other > metrics.csv.bak
''' + snap("metrics.csv.gz", "metrics.csv.bak"),
"gunzip -k metrics.csv.gz",
'[[ "$(cat metrics.csv)" == $\'ts,cpu\\n1,0.4\\n2,0.9\' ]] || exit 1\n' + UNCH,
"changes", wrong="gunzip metrics.csv.gz", alt="gzcat metrics.csv.gz > metrics.csv")

# --- only in the first, only in the second, in both ---
C("only-first-second-both", "old-users.txt and new-users.txt are both sorted. Show the lines that are only in old-users.txt",
r'''printf 'alice\nbob\ncarol\ndave\nerin\n' > old-users.txt
printf 'bob\ncarol\nerin\nfrank\n' > new-users.txt
''' + expect("alice\ndave\n") + snap("old-users.txt", "new-users.txt"),
"comm -23 old-users.txt new-users.txt",
SAMESET + UNCH,
"reports", wrong="comm -13 old-users.txt new-users.txt", alt="grep -Fxv -f new-users.txt old-users.txt")

C("only-first-second-both", "installed.txt and wanted.txt are sorted lists. which lines are only in the second one, wanted.txt?",
r'''printf 'curl\ngit\njq\nvim\n' > installed.txt
printf 'git\nhtop\njq\ntmux\nvim\n' > wanted.txt
''' + expect("htop\ntmux\n") + snap("installed.txt", "wanted.txt"),
"comm -13 installed.txt wanted.txt",
SAMESET + UNCH,
"reports", wrong="comm -23 installed.txt wanted.txt", alt="grep -Fxv -f installed.txt wanted.txt")

C("only-first-second-both", "print the lines monday.list and tuesday.list have in common (both files already sorted)",
r'''printf 'apples\nbread\neggs\nmilk\n' > monday.list
printf 'bread\ncoffee\nmilk\nrice\n' > tuesday.list
''' + expect("bread\nmilk\n") + snap("monday.list", "tuesday.list"),
"comm -12 monday.list tuesday.list",
SAMESET + UNCH,
"reports", wrong="comm -3 monday.list tuesday.list", alt="grep -Fx -f monday.list tuesday.list")

C("only-first-second-both", "addresses in signup.txt that are not in unsubscribed.txt (neither file is sorted)",
r'''printf 'zed@x.io\namy@x.io\nbob@x.io\nkim@x.io\namy2@x.io\n' > signup.txt
printf 'kim@x.io\namy@x.io\nold@x.io\n' > unsubscribed.txt
''' + expect("amy2@x.io\nbob@x.io\nzed@x.io\n") + snap("signup.txt", "unsubscribed.txt"),
"comm -23 <(sort signup.txt) <(sort unsubscribed.txt)",
SAMESET + UNCH,
"reports", wrong="comm -13 <(sort signup.txt) <(sort unsubscribed.txt)", alt="grep -Fxv -f unsubscribed.txt signup.txt")

C("only-first-second-both", "I need the hosts that are listed in both rack-a.txt and rack-b.txt, the files arent sorted",
r'''printf 'web3\ndb1\ncache2\ndb10\n' > rack-a.txt
printf 'db10\nweb3\ndb2\nmq1\n' > rack-b.txt
''' + expect("db10\nweb3\n") + snap("rack-a.txt", "rack-b.txt"),
"comm -12 <(sort rack-a.txt) <(sort rack-b.txt)",
SAMESET + UNCH,
"reports", wrong="comm -23 <(sort rack-a.txt) <(sort rack-b.txt)", alt="grep -Fxf rack-a.txt rack-b.txt")

# --- strip a suffix versus swap it ---
C("strip-vs-swap", "strip the .bak off every file in configs that ends in .bak",
r'''mkdir configs
echo ngx > configs/nginx.conf.bak; echo ini > "configs/app settings.ini.bak"; echo redis > configs/redis.conf; echo n > configs/bak-notes.txt
''' + snap("configs/redis.conf", "configs/bak-notes.txt"),
'for f in configs/*.bak; do mv -- "$f" "${f%.bak}"; done',
'[[ "$(cat configs/nginx.conf)" == ngx && "$(cat "configs/app settings.ini")" == ini ]] || exit 1\n[[ ! -e configs/nginx.conf.bak && ! -e "configs/app settings.ini.bak" ]] || exit 1\n' + UNCH,
"changes", wrong='for f in configs/*.bak; do mv -- "$f" "${f%%.*}"; done',
alt='cd configs && for f in *.bak; do mv "$f" "$(basename "$f" .bak)"; done')

C("strip-vs-swap", "Rename all the .jpeg files in scans so they end in .jpg instead.",
r'''mkdir scans
echo p1 > scans/page1.jpeg; echo p2 > "scans/page 2.jpeg"; echo png > scans/cover.png; echo l > scans/jpeg-list.txt
''' + snap("scans/cover.png", "scans/jpeg-list.txt"),
'for f in scans/*.jpeg; do mv -- "$f" "${f%.jpeg}.jpg"; done',
'[[ "$(cat scans/page1.jpg)" == p1 && "$(cat "scans/page 2.jpg")" == p2 ]] || exit 1\n[[ ! -e scans/page1.jpeg && ! -e "scans/page 2.jpeg" && ! -e scans/page1 ]] || exit 1\n' + UNCH,
"changes", wrong='for f in scans/*.jpeg; do mv -- "$f" "${f%.jpeg}"; done',
alt='cd scans && for f in *.jpeg; do mv "$f" "$(basename "$f" .jpeg).jpg"; done')

C("strip-vs-swap", "print the names of the .csv files in data without the .csv on the end",
r'''mkdir data
echo 1 > data/sales.csv; echo 2 > "data/q1 totals.csv"; echo 3 > data/inventory.2024.csv; echo 4 > data/readme.txt; echo 5 > data/csv-notes.md
''' + expect("inventory.2024\nq1 totals\nsales\n"),
'for f in data/*.csv; do basename "$f" .csv; done',
"diff <(sed -e 's|^\\./||' -e 's|^data/||' -e 's/[[:space:]]*$//' \"$MEANT_STDOUT\" | sort) <(sort \"$HOME/.expected/out\") >/dev/null || exit 1\n[[ -f data/sales.csv ]] || exit 1\n",
"reports", wrong="ls data/*.csv", alt="ls data | sed -n 's/\\.csv$//p'")

C("strip-vs-swap", "for each .markdown file in notes, print what its name would be with .md as the extension instead (do not rename anything)",
r'''mkdir notes
echo 1 > notes/ideas.markdown; echo 2 > "notes/trip plan.markdown"; echo 3 > notes/todo.md; echo 4 > notes/markdown-tips.txt
''' + expect("ideas.md\ntrip plan.md\n"),
'for f in notes/*.markdown; do echo "${f%.markdown}.md"; done',
"diff <(sed -e 's|^\\./||' -e 's|^notes/||' -e 's/[[:space:]]*$//' \"$MEANT_STDOUT\" | sort) <(sort \"$HOME/.expected/out\") >/dev/null || exit 1\n[[ -f notes/ideas.markdown && -f \"notes/trip plan.markdown\" && ! -e notes/ideas.md ]] || exit 1\n",
"reports", wrong='for f in notes/*.markdown; do echo "${f%.markdown}"; done', alt="ls notes/*.markdown | sed 's/\\.markdown$/.md/'")

# --- count matches, count matching lines, list matching files ---
C("count-kinds", "How many times does ERROR occur in server.log? Some lines have it more than once, count each one.",
r'''printf 'ERROR disk full ERROR retry\nok\nERROR timeout\ninfo error lowercase\nERROR a ERROR b ERROR c\nwarn\nERROR last\n' > server.log
''' + snap("server.log"),
"grep -o 'ERROR' server.log | wc -l",
num(7) + UNCH,
"reports", wrong="grep -c 'ERROR' server.log", alt="grep -o ERROR server.log | grep -c .")

C("count-kinds", "count the lines in build.out that mention warning",
r'''printf 'cc main.c\nmain.c:4: warning: unused x\nmain.c:9: warning: shadow, warning: again\nld ok\nutil.c:2: warning: cast\nlib.c:7: warning: sign\ndone\n' > build.out
''' + snap("build.out"),
"grep -c 'warning' build.out",
num(4) + UNCH,
"reports", wrong="grep -o 'warning' build.out | wc -l", alt="grep warning build.out | wc -l")

C("count-kinds", "which files under src mention deprecated_api",
r'''mkdir -p src/api lib
printf 'import deprecated_api\ndeprecated_api.call()\n' > src/api/client.py
printf 'x = 1\n# uses deprecated_api\n' > src/util.py
printf 'print("clean")\n' > src/clean.py
printf 'deprecated_api\n' > lib/other.py
''',
"grep -rl 'deprecated_api' src",
yes("client.py", "util.py") + no("clean.py", "other.py"),
"reports", wrong="grep -rc 'deprecated_api' src", alt="find src -type f -exec grep -l deprecated_api {} +")

C("count-kinds", "how many files anywhere under docs contain the string TODO",
r'''mkdir -p docs/guide
printf 'TODO one\ntext\nTODO two\n' > docs/a.md
printf 'TODO only\n' > docs/guide/b.md
printf 'nothing here\n' > docs/c.md
printf 'TODO x\nTODO y\nTODO z\n' > docs/guide/d.md
printf 'TODO outside\n' > TODO.txt
''',
"grep -rl 'TODO' docs | wc -l",
num(3),
"reports", wrong="grep -r 'TODO' docs | wc -l", alt="find docs -type f -exec grep -l TODO {} + | grep -c .")

C("count-kinds", "for each file in chapters, how many lines contain the word draft?",
r'''mkdir chapters
printf 'draft one\nfinal\ndraft of a draft\nrough draft\n' > chapters/intro.txt
printf 'done\nstill a draft\n' > chapters/middle.txt
printf 'finished\npolished\n' > chapters/ending.txt
''',
"grep -c 'draft' chapters/*",
"grep -Eq 'intro\\.txt[^0-9]*3[[:space:]]*$' \"$MEANT_STDOUT\" || exit 1\ngrep -Eq 'middle\\.txt[^0-9]*1[[:space:]]*$' \"$MEANT_STDOUT\" || exit 1\ngrep -Eq 'ending\\.txt[^0-9]*0[[:space:]]*$' \"$MEANT_STDOUT\" || exit 1\n",
"reports", wrong="grep -l 'draft' chapters/*", alt='for f in chapters/*; do echo "$f: $(grep -c draft "$f")"; done')
