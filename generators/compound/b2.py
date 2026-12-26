"""Batch 2: more git, dated finds, text merges, rename loops and reports."""

from common import C, GITINIT, K, KEEP, S, commit, gone, has, lst, snap, zeros

ORIGIN = r'''mkdir -p "$HOME/remotes" "$HOME/.expected"
git init -q --bare -b main "$HOME/remotes/origin.git"
git remote add origin "$HOME/remotes/origin.git"'''

# 26
C("git-tag-and-push", "changes",
  "put an annotated tag v1.4.0 with the message stable on main (im on dev right now) and push just that tag to origin",
  S(GITINIT, "printf '1\\n' > app.txt; git add -A", commit("base", 1), "git tag wip-local", ORIGIN,
    "git push -q origin main", "git switch -q -c dev", "printf '2\\n' > app.txt", commit("dev work", 2, "-a"),
    "git push -q origin dev"),
  "git tag -a v1.4.0 -m stable main && git push origin v1.4.0",
  K('R="$HOME/remotes/origin.git"',
    "[[ \"$(git -C \"$R\" rev-parse 'v1.4.0^{commit}')\" == \"$(git rev-parse main)\" ]]",
    '[[ "$(git -C "$R" cat-file -t v1.4.0)" == tag ]]', 'git -C "$R" tag -l -n1 v1.4.0 | grep -q stable',
    '! git -C "$R" show-ref -q --verify refs/tags/wip-local', '[[ "$(git branch --show-current)" == dev ]]',
    '[[ "$(git rev-parse main)" != "$(git rev-parse dev)" ]]'),
  "git tag -a v1.4.0 -m stable && git push origin v1.4.0",
  "git tag -a v1.4.0 main -m 'stable' && git push origin refs/tags/v1.4.0")

# 27
C("git-commit-and-show", "changes",
  "Stage and commit just what's under docs/ (new files too) with the message 'update docs', then show me a summary of that commit.",
  S(GITINIT, r'''
mkdir docs src
printf 'intro\n' > docs/intro.md; printf 'a\n' > src/app.js; git add -A''', commit("init", 1), r'''
printf 'intro v2\n' > docs/intro.md; printf 'new\n' > 'docs/new page.md'; printf 'b\n' > src/app.js
'''),
  "git add docs && git commit -m 'update docs' && git show --stat HEAD",
  K("[[ \"$(git log -1 --format=%s)\" == 'update docs' ]]", "[[ $(git rev-list --count HEAD) -eq 2 ]]",
    r'''[[ "$(git diff --name-only HEAD~1 HEAD | LC_ALL=C sort | tr '\n' '|')" == 'docs/intro.md|docs/new page.md|' ]]''',
    "[[ \"$(git status --porcelain)\" == ' M src/app.js' ]]", "grep -q 'update docs' \"$O\""),
  "git commit -am 'update docs' && git show --stat HEAD",
  'git add docs/ && git commit -m "update docs" && git log -1 --stat')

# 28
C("git-branch-and-push", "changes",
  "make a branch called experiment that starts at the tag v1.0 and push it to origin. dont switch branches, I have uncommitted stuff here",
  S(GITINIT, "printf 'one\\n' > f.txt; git add -A", commit("v1", 1), "git tag v1.0", "printf 'two\\n' > f.txt",
    commit("v2 work", 2, "-a"), ORIGIN, "git push -q origin main v1.0", "printf 'three\\n' > f.txt"),
  "git branch experiment v1.0 && git push origin experiment",
  K('R="$HOME/remotes/origin.git"; T="$(git rev-parse \'v1.0^{commit}\')"',
    '[[ "$(git rev-parse experiment)" == "$T" ]]', '[[ "$(git -C "$R" rev-parse refs/heads/experiment)" == "$T" ]]',
    '[[ "$(git branch --show-current)" == main ]]', has("f.txt", "three"),
    '[[ "$(git -C "$R" rev-parse main)" == "$(git rev-parse main)" ]]'),
  "git branch experiment && git push origin experiment",
  "git push origin 'v1.0^{commit}:refs/heads/experiment' && git branch experiment v1.0")

# 29
C("git-fetch-and-rebase", "changes",
  "grab the latest from the upstream remote and replay my feature commits on top of its main. no merge commit please",
  S(GITINIT, "printf 'base\\n' > base.txt; git add -A", commit("base", 1), r'''
mkdir -p "$HOME/remotes"
git init -q --bare -b main "$HOME/remotes/upstream.git"
git remote add upstream "$HOME/remotes/upstream.git"
git push -q upstream main
git clone -q "$HOME/remotes/upstream.git" "$HOME/.build"
git -C "$HOME/.build" config user.name "Sam Tester"; git -C "$HOME/.build" config user.email sam@example.com
printf 'up\n' > "$HOME/.build/upstream.txt"; git -C "$HOME/.build" add -A
GIT_AUTHOR_DATE=2026-03-02T10:00:00+0000 GIT_COMMITTER_DATE=2026-03-02T10:00:00+0000 git -C "$HOME/.build" commit -q -m 'upstream change'
git -C "$HOME/.build" push -q origin main; rm -rf "$HOME/.build"
git switch -q -c feature
printf 'f1\n' > feat1.txt; git add -A''', commit("feature one", 3), "printf 'f2\\n' > feat2.txt; git add -A", commit("feature two", 4)),
  "git fetch upstream && git rebase upstream/main",
  K("[[ \"$(git log -1 --format=%s upstream/main)\" == 'upstream change' ]]", "git merge-base --is-ancestor upstream/main HEAD",
    "[[ $(git rev-list --count HEAD) -eq 4 ]]", '[[ -z "$(git rev-list --merges HEAD)" ]]',
    r'''[[ "$(git log --format=%s -2 | tr '\n' '|')" == 'feature two|feature one|' ]]''',
    '[[ "$(git branch --show-current)" == feature ]]', has("feat2.txt", "f2"), has("upstream.txt", "up")),
  "git pull --no-rebase --no-edit upstream main",
  "git pull --rebase upstream main")

# 30
C("git-delete-merged", "changes",
  "delete all my local branches that are already merged into main (not main itself obviously)",
  S(GITINIT, "printf 'm\\n' > m.txt; git add -A", commit("base", 1), "git switch -q -c feat-a", "printf 'a\\n' > a.txt; git add -A",
    commit("feature a", 2), "git switch -q main; git merge -q --ff-only feat-a; git branch feat-b", "git switch -q -c wip-c",
    "printf 'c\\n' > c.txt; git add -A", commit("wip c", 3), "git switch -q main"),
  "git branch --merged main --format='%(refname:short)' | grep -vx main | xargs git branch -d",
  K(r'''[[ "$(git for-each-ref --format='%(refname:short)' refs/heads | LC_ALL=C sort | tr '\n' '|')" == 'main|wip-c|' ]]''',
    '[[ "$(git branch --show-current)" == main ]]', "[[ \"$(git log -1 --format=%s wip-c)\" == 'wip c' ]]"),
  "git branch --format='%(refname:short)' | grep -vx main | xargs git branch -D",
  '''git for-each-ref --merged main --format='%(refname:short)' refs/heads | grep -vx main | while IFS= read -r b; do git branch -d "$b"; done''')

# 31
C("find-then-compress", "changes",
  "gzip the .log files in logs that havent been modified for more than a week",
  S(r'''
mkdir logs
printf 'app\n' > logs/app.log; touch -t "$(date -v-10d +%Y%m%d%H%M)" logs/app.log
printf 'web\n' > 'logs/web server.log'; touch -t "$(date -v-20d +%Y%m%d%H%M)" 'logs/web server.log'
printf 'cron\n' > logs/cron.log; touch -t "$(date -v-2d +%Y%m%d%H%M)" logs/cron.log
printf 'today\n' > logs/today.log
printf 'old text\n' > logs/old.txt; touch -t "$(date -v-30d +%Y%m%d%H%M)" logs/old.txt
''', snap("logs/cron.log", "logs/today.log", "logs/old.txt")),
  "find logs -name '*.log' -mtime +7 -exec gzip {} +",
  K('[[ "$(gunzip -c logs/app.log.gz)" == app ]]', "[[ \"$(gunzip -c 'logs/web server.log.gz')\" == web ]]",
    lst("logs", "app.log.gz", "web server.log.gz", "cron.log", "today.log", "old.txt"), KEEP),
  "gzip logs/*.log",
  "find logs -type f -name '*.log' -mtime +7 -print0 | xargs -0 gzip")

# 32
C("find-then-archive", "changes",
  "Find the files under data that are bigger than 100k and were last modified before 2026, and pack them into stale.tar.gz. Don't delete anything.",
  S("mkdir -p data/sub", zeros("data/big old.bin", 150), zeros("data/small_old.bin", 10), zeros("data/big_new.bin", 150),
    zeros("data/sub/huge_old.dat", 300), r'''
touch -t 202503100900 'data/big old.bin' data/small_old.bin
touch -t 202606100900 data/big_new.bin
touch -t 202411100900 data/sub/huge_old.dat
''', snap("data/big old.bin", "data/small_old.bin", "data/big_new.bin", "data/sub/huge_old.dat")),
  "find data -type f -size +100k ! -newermt '2026-01-01' -print0 | tar -czf stale.tar.gz --null -T -",
  K(r'''[[ "$(tar -tzf stale.tar.gz | grep -v '/$' | sed 's|.*/||' | LC_ALL=C sort | tr '\n' '|')" == 'big old.bin|huge_old.dat|' ]]''', KEEP),
  "find data -type f ! -newermt '2026-01-01' -print0 | tar -czf stale.tar.gz --null -T -",
  "find data -type f -size +100k ! -newermt 2026-01-01 -exec tar -czf stale.tar.gz {} +")

# 33
C("copy-then-archive", "changes",
  "new folder release, copy README.md and LICENSE into it, then zip that folder up as release.zip",
  S(r'''
for n in README.md LICENSE notes.md 'release notes.txt'; do printf '%s\n' "$n" > "$n"; done
''', snap("README.md", "LICENSE", "notes.md", "release notes.txt")),
  "mkdir release && cp README.md LICENSE release/ && zip -r release.zip release",
  K(r'''[[ "$(unzip -Z1 release.zip | grep -v '/$' | LC_ALL=C sort | tr '\n' '|')" == 'release/LICENSE|release/README.md|' ]]''',
    lst("release", "README.md", "LICENSE"), has("release/LICENSE", "LICENSE"), KEEP),
  "zip release.zip README.md LICENSE",
  "mkdir -p release && cp README.md LICENSE release && zip -qr release.zip release/")

# 34
C("rotate-files", "changes",
  "rotate the log by hand: app.log.1 becomes app.log.2, app.log becomes app.log.1, and then start a fresh empty app.log",
  S(r'''
printf 'current\n' > app.log; printf 'previous\n' > app.log.1; printf 'other\n' > other.log
''', snap("other.log")),
  "mv app.log.1 app.log.2 && mv app.log app.log.1 && touch app.log",
  K(has("app.log.2", "previous"), has("app.log.1", "current"), "[[ -f app.log && ! -s app.log ]]", KEEP),
  "mv app.log app.log.1 && mv app.log.1 app.log.2 && touch app.log",
  "mv -n app.log.1 app.log.2 && mv -n app.log app.log.1 && : > app.log")

# 35
C("find-then-edit", "changes",
  "bump the copyright line from 2025 to 2026 in all .js and .css files under web. only the line that says Copyright, any other 2025 stays as it is",
  S(r'''
mkdir -p web/css web/lib
printf '// Copyright 2025 Acme\nconst year = 2025;\n' > web/app.js
printf '/* Copyright 2025 Acme */\nbody { width: 2025px; }\n' > 'web/css/main style.css'
printf '// Copyright 2025 Acme\n' > web/lib/util.js
printf '<!-- Copyright 2025 Acme -->\n' > web/vendor.html
''', snap("web/vendor.html")),
  r"find web -type f \( -name '*.js' -o -name '*.css' \) -exec sed -i '' '/Copyright/s/2025/2026/' {} +",
  K(has("web/app.js", "// Copyright 2026 Acme\nconst year = 2025;"),
    has("web/css/main style.css", "/* Copyright 2026 Acme */\nbody { width: 2025px; }"),
    has("web/lib/util.js", "// Copyright 2026 Acme"), KEEP),
  "find web -type f -exec sed -i '' 's/2025/2026/g' {} +",
  "sed -i '' '/Copyright/s/2025/2026/' web/**/*.(js|css)")

# 36
C("create-many", "changes",
  "make folders week1 through week12, each one with an empty notes.md inside",
  S("printf 'plan\\n' > week-plan.txt", snap("week-plan.txt")),
  "mkdir week{1..12} && touch week{1..12}/notes.md",
  K("for i in {1..12}; do [[ -f week$i/notes.md && ! -s week$i/notes.md ]] || exit 1; done", "[[ $(ls | wc -l) -eq 13 ]]", KEEP),
  "mkdir week{1..12} && touch notes.md",
  'for i in {1..12}; do mkdir "week$i" && touch "week$i/notes.md"; done')

# 37
C("merge-text-files", "changes",
  "merge the csv files in parts into one all.csv, in file name order, but the header row should appear only once at the top",
  S(r'''
mkdir parts
printf 'date,amount\n2026-01-03,10\n2026-01-20,12\n' > parts/01-jan.csv
printf 'date,amount\n2026-02-11,7\n' > parts/02-feb.csv
printf 'date,amount\n2026-03-01,30\n2026-03-02,31\n' > 'parts/03 mar.csv'
printf 'date,amount\n1999-01-01,0\n' > parts/readme.txt
''', snap("parts/01-jan.csv", "parts/02-feb.csv", "parts/03 mar.csv", "parts/readme.txt")),
  "head -n 1 parts/01-jan.csv > all.csv && tail -q -n +2 parts/*.csv >> all.csv",
  K(has("all.csv", "date,amount\n2026-01-03,10\n2026-01-20,12\n2026-02-11,7\n2026-03-01,30\n2026-03-02,31"), KEEP),
  "cat parts/*.csv > all.csv",
  "awk 'FNR>1 || NR==1' parts/*.csv > all.csv")

# 38
C("dedupe-then-count", "changes",
  "sort names.txt alphabetically, drop the duplicate lines, save it back to the same file and tell me how many names are left",
  S(r'''
printf '%s\n' mia zoe adam mia ben zoe adam > names.txt
printf '%s\n' zed zed amy > names-old.txt
''', snap("names-old.txt")),
  "sort -u names.txt -o names.txt && wc -l < names.txt",
  K(has("names.txt", "adam\nben\nmia\nzoe"), "grep -qw 4 \"$O\"", "[[ $(ls | wc -l) -eq 2 ]]", KEEP),
  "sort names.txt -o names.txt && wc -l < names.txt",
  "sort -u names.txt > names.tmp && mv names.tmp names.txt && grep -c '' names.txt")

# 39
C("edit-each-file", "changes",
  "add the header line id,name,email as the first line of every csv in imports",
  S(r'''
mkdir imports
printf '1,ann,ann@x.io\n' > imports/a.csv
printf '2,bob,bob@x.io\n3,cy,cy@x.io\n' > 'imports/b two.csv'
printf 'no header here\n' > imports/notes.txt
''', snap("imports/notes.txt")),
  '''for f in imports/*.csv; do { print -r -- 'id,name,email'; cat "$f"; } > "$f.tmp" && mv "$f.tmp" "$f"; done''',
  K(has("imports/a.csv", "id,name,email\n1,ann,ann@x.io"), has("imports/b two.csv", "id,name,email\n2,bob,bob@x.io\n3,cy,cy@x.io"),
    lst("imports", "a.csv", "b two.csv", "notes.txt"), KEEP),
  '''for f in imports/*.csv; do print 'id,name,email' > "$f"; done''',
  r"""sed -i '' $'1i\\\nid,name,email\n' imports/*.csv""")

# 40
C("rename-loop", "changes",
  "make all the file names in scans lowercase",
  S(r'''
mkdir scans
printf 'p1\n' > 'scans/Page 01.PDF'; printf 'inv\n' > scans/INVOICE.Pdf; printf 'r\n' > scans/readme.txt; printf 'ph\n' > scans/Photo.JPG
printf 'top\n' > UPPER.TXT
''', snap("UPPER.TXT", "scans/readme.txt")),
  'for f in scans/*(.); do [[ $f:t == ${(L)f:t} ]] || mv -- "$f" "scans/${(L)f:t}"; done',
  K(lst("scans", "page 01.pdf", "invoice.pdf", "readme.txt", "photo.jpg"), has("scans/page 01.pdf", "p1"), has("scans/photo.jpg", "ph"),
    lst(".", "UPPER.TXT", "scans"), KEEP),
  'for f in scans/*(.); do mv -- "$f" "${f:r}.${(L)f:e}"; done',
  '''for f in scans/*; do n=$(print -r -- "${f:t}" | tr 'A-Z' 'a-z'); [[ ${f:t} == $n ]] || mv "$f" "scans/$n"; done''')

# 41
C("sort-into-folders", "changes",
  "sort the files in dump into subfolders named after their extension, so dump/pdf, dump/txt and so on. Only the files directly in dump, leave the folder thats already there",
  S(r'''
mkdir -p dump/keepdir
for n in 'a b.pdf' c.pdf notes.txt pic.png keepdir/x.pdf; do printf '%s\n' "$n" > "dump/$n"; done
''', snap("dump/keepdir/x.pdf")),
  'for f in dump/*(.); do mkdir -p "dump/${f:e}" && mv -- "$f" "dump/${f:e}/"; done',
  K(lst("dump", "keepdir", "pdf", "txt", "png"), lst("dump/pdf", "a b.pdf", "c.pdf"), lst("dump/txt", "notes.txt"),
    lst("dump/png", "pic.png"), has("dump/pdf/a b.pdf", "a b.pdf"), KEEP),
  "mkdir dump/pdf dump/txt && mv dump/*.pdf dump/pdf/ && mv dump/*.txt dump/txt/",
  'for f in dump/*.*; do [[ -f $f ]] || continue; e=${f##*.}; mkdir -p "dump/$e"; mv "$f" "dump/$e/"; done')

# 42
C("rename-loop", "changes",
  "prefix every jpg in album with the date it was last modified, like 2026-03-04_beach day.jpg",
  S(r'''
mkdir album
printf 'b\n' > 'album/beach day.jpg'; touch -t 202603041200 'album/beach day.jpg'
printf 's\n' > album/sunset.jpg; touch -t 202512311200 album/sunset.jpg
printf 'c\n' > album/cat.jpg; touch -t 202601151200 album/cat.jpg
printf 'n\n' > album/notes.txt; touch -t 202602021200 album/notes.txt
''', snap("album/notes.txt")),
  'for f in album/*.jpg; do mv -- "$f" "album/$(date -r "$f" +%F)_${f:t}"; done',
  K(lst("album", "2026-03-04_beach day.jpg", "2025-12-31_sunset.jpg", "2026-01-15_cat.jpg", "notes.txt"),
    has("album/2026-03-04_beach day.jpg", "b"), has("album/2025-12-31_sunset.jpg", "s"), KEEP),
  'for f in album/*.jpg; do mv -- "$f" "album/$(date +%F)_${f:t}"; done',
  'for f in album/*.jpg; do mv "$f" "album/$(stat -f %Sm -t %Y-%m-%d "$f")_$(basename "$f")"; done')

# 43
C("rename-loop", "changes",
  "rename the .txt files in chapters to 01.txt, 02.txt, 03.txt ... following their current alphabetical order",
  S(r'''
mkdir chapters
printf 'apple\n' > 'chapters/apple intro.txt'; printf 'banana\n' > chapters/banana.txt; printf 'cherry\n' > chapters/cherry.txt
printf 'date\n' > chapters/date.txt; printf 'notes\n' > chapters/notes.md
''', snap("chapters/notes.md")),
  '''n=0; for f in chapters/*.txt; do n=$((n+1)); mv -- "$f" "chapters/$(printf '%02d' $n).txt"; done''',
  K(has("chapters/01.txt", "apple"), has("chapters/02.txt", "banana"), has("chapters/03.txt", "cherry"), has("chapters/04.txt", "date"),
    lst("chapters", "01.txt", "02.txt", "03.txt", "04.txt", "notes.md"), KEEP),
  'n=0; for f in chapters/*.txt; do mv -- "$f" "chapters/$((++n)).txt"; done',
  'i=1; for f in chapters/*.txt; do mv "$f" "chapters/${(l:2::0:)i}.txt"; ((i++)); done')

# 44
C("count-per-file", "reports",
  "how many TODO lines does each file under src have? most first, and leave out files that have none",
  S(r'''
mkdir -p src/lib
printf '// TODO a\nint x;\n// TODO b\n// TODO c\n' > src/main.c
printf '// TODO 1\n// TODO 2\n// TODO 3\n// TODO 4\ncode\n// TODO 5\n' > 'src/net io.c'
printf 'int clean;\n' > src/util.c
printf '// TODO parse\n' > src/lib/parse.c
'''),
  "grep -rc TODO src | grep -v ':0$' | sort -t: -k2 -rn",
  K("inorder \"$O\" 'net io.c' main.c parse.c", "linehas \"$O\" 'net io.c' 5", "linehas \"$O\" main.c 3", "linehas \"$O\" parse.c 1",
    "! grep -q util.c \"$O\""),
  "grep -rc TODO src",
  "grep -ro TODO src | cut -d: -f1 | sort | uniq -c | sort -rn")

IPS = [("10.0.0.11", 9), ("10.0.0.22", 7), ("10.0.0.33", 5), ("10.0.0.44", 4), ("10.0.0.55", 2), ("10.0.0.66", 1)]
LOG = []
for turn in range(9):
    for ip, count in IPS:
        if turn < count:
            LOG.append(f'{ip} - - [10/Mar/2026:10:{turn:02d}:00 +0000] "GET /page HTTP/1.1" 200 512')

# 45
C("top-n-counts", "reports",
  "top 5 client IPs in access.log by number of requests, with the counts",
  S("cat > access.log <<'EOF'\n" + "\n".join(LOG) + "\nEOF"),
  "awk '{print $1}' access.log | sort | uniq -c | sort -rn | head -5",
  K("inorder \"$O\" 10.0.0.11 10.0.0.22 10.0.0.33 10.0.0.44 10.0.0.55", "linehas \"$O\" 10.0.0.11 9", "linehas \"$O\" 10.0.0.22 7",
    "linehas \"$O\" 10.0.0.33 5", "linehas \"$O\" 10.0.0.44 4", "linehas \"$O\" 10.0.0.55 2", "! grep -q 10.0.0.66 \"$O\""),
  "awk '{print $1}' access.log | uniq -c | sort -rn | head -5",
  "cut -d' ' -f1 access.log | sort | uniq -c | sort -nr | head -n 5")

# 46
C("total-size", "reports",
  "whats the combined size of all the mp4 files under videos, subfolders included",
  S("mkdir -p videos/2025", zeros("videos/a.mp4", 1024), zeros("videos/2025/b c.mp4", 2048), zeros("videos/raw.mov", 5120)),
  "find videos -name '*.mp4' -exec stat -f %z {} + | awk '{s+=$1} END{print s}'",
  K(r'''tr -d , < "$O" | grep -Eqi '(^|[^0-9.])(3145728|3072|6144|3(\.[01]0*)? ?(M|MB|MiB))([^0-9a-z]|$)' '''),
  "du -sh videos",
  "du -ch videos/**/*.mp4 | tail -1")

# 47
C("count-per-file", "reports",
  "For each csv in exports print the file name and how many data rows it has, not counting the header line.",
  S(r'''
mkdir exports
{ print 'id,name'; seq 4; } > exports/users.csv
{ print 'id,sku'; seq 10; } > 'exports/order items.csv'
print 'id,nothing' > exports/empty.csv
'''),
  'for f in exports/*.csv; do print -r -- "$f $(($(wc -l < "$f") - 1))"; done',
  K("linehas \"$O\" users.csv 4", "linehas \"$O\" 'order items.csv' 10", "linehas \"$O\" empty.csv 0"),
  "wc -l exports/*.csv",
  '''for f in exports/*.csv; do awk 'END{print FILENAME, NR-1}' "$f"; done''')

# 48
C("for-each-file-report", "reports",
  "show the last line of each .log in logs, with the file name so I know which is which",
  S(r'''
mkdir logs
printf 'boot api\nserving\napi stopped cleanly\n' > logs/api.log
printf 'boot jobs\njob 7 failed\n' > 'logs/job runner.log'
printf 'boot db\ndb checkpoint done\n' > logs/db.log
printf 'boot text\nnot a log\n' > logs/readme.txt
'''),
  'for f in logs/*.log; do print -r -- "$f: $(tail -n 1 "$f")"; done',
  K("grep -q 'api.log' \"$O\"", "grep -q 'job runner.log' \"$O\"", "grep -q 'db.log' \"$O\"", "grep -q 'api stopped cleanly' \"$O\"",
    "grep -q 'job 7 failed' \"$O\"", "grep -q 'db checkpoint done' \"$O\"", "! grep -q boot \"$O\"", "! grep -q 'not a log' \"$O\""),
  "cat logs/*.log | tail -n 1",
  "tail -n 1 logs/*.log")

# 49
C("for-each-line-report", "reports",
  "manifest.txt lists one path per line. which of them dont exist?",
  S(r'''
mkdir data
printf '%s\n' 'annual report.pdf' 'team photo.png' budget.xlsx 'data/q3 export.csv' logo.svg > manifest.txt
touch 'team photo.png' budget.xlsx annual report.pdf data/q3
'''),
  'while IFS= read -r f; do [[ -e $f ]] || print -r -- "$f"; done < manifest.txt',
  K("grep -qF 'annual report.pdf' \"$O\"", "grep -qF 'q3 export.csv' \"$O\"", "grep -qF logo.svg \"$O\"",
    "! grep -q 'photo.png' \"$O\"", "! grep -q budget.xlsx \"$O\""),
  'for f in $(cat manifest.txt); do [[ -e $f ]] || print -r -- "$f"; done',
  r'''tr '\n' '\0' < manifest.txt | xargs -0 -n 1 sh -c 'test -e "$1" || echo "$1"' _''')

AUTHORS = ["Sam Tester <sam@example.com>", "Ana Lima <ana@example.com>", "Ana Lima <ana@example.com>", "Bo Chen <bo@example.com>",
           "Ana Lima <ana@example.com>", "Sam Tester <sam@example.com>", "Ana Lima <ana@example.com>"]

# 50
C("git-count-report", "reports",
  "how many commits has each author made on this branch, most first",
  S(GITINIT, *[f"printf '{i}\\n' > f.txt; git add -A; " + commit(f"change {i}", i + 1, f"--author={chr(39)}{a}{chr(39)}")
               for i, a in enumerate(AUTHORS)]),
  "git shortlog -sn HEAD",
  K("inorder \"$O\" 'Ana Lima' 'Sam Tester' 'Bo Chen'", "linehas \"$O\" 'Ana Lima' 4", "linehas \"$O\" 'Sam Tester' 2",
    "linehas \"$O\" 'Bo Chen' 1"),
  "git shortlog -sn",
  "git log --format=%an | sort | uniq -c | sort -rn")
