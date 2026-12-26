"""Batch 1: files and finding."""
from lib import case, keep, num, KEPT, R

# ---------------------------------------------------------------- files

case("files", "pls make a folder called drafts and put notes.txt in it",
     r'''printf 'buy milk\ncall Sam\n' > notes.txt
printf 'old\n' > notes.txt.bak
printf 'other\n' > notes2.txt
mkdir -p "$HOME/.expected" && cp notes.txt "$HOME/.expected/notes.txt"
''' + keep("notes.txt.bak", "notes2.txt"),
     "mkdir -p drafts && mv notes.txt drafts/",
     KEPT + r'''[ ! -e notes.txt ] && cmp -s drafts/notes.txt "$HOME/.expected/notes.txt"''',
     "changes",
     "mkdir drafts && cp notes.txt drafts/",
     "mkdir drafts; mv notes.txt drafts/notes.txt")

case("files", 'can u rename "old report.docx" to report-2023.docx thx',
     r'''printf 'q3 numbers\n' > 'old report.docx'
printf 'copy\n' > 'old report (1).docx'
printf 'r22\n' > report-2022.docx
mkdir -p "$HOME/.expected" && cp 'old report.docx' "$HOME/.expected/r"
''' + keep("old report (1).docx", "report-2022.docx"),
     'mv "old report.docx" report-2023.docx',
     KEPT + r'''[ ! -e 'old report.docx' ] && cmp -s report-2023.docx "$HOME/.expected/r"''',
     "changes",
     'cp "old report.docx" report-2023.docx',
     "mv -n 'old report.docx' ./report-2023.docx")

case("files", "make a copy of the whole photos dir called photos-backup and keep the dates on the files as they are",
     r'''mkdir -p photos/trip
printf 'aaa\n' > photos/a.jpg
printf 'bbb\n' > 'photos/trip/lake view.jpg'
touch -t 202301151200 photos/a.jpg
touch -t 202207041830 'photos/trip/lake view.jpg'
mkdir photos-old && printf 'x\n' > photos-old/z.jpg
''' + keep("photos/a.jpg", "photos/trip/lake view.jpg", "photos-old/z.jpg"),
     "cp -Rp photos photos-backup",
     KEPT + r'''cmp -s photos/a.jpg photos-backup/a.jpg || exit 1
cmp -s 'photos/trip/lake view.jpg' 'photos-backup/trip/lake view.jpg' || exit 1
[ "$(stat -f %m photos-backup/a.jpg)" = "$(stat -f %m photos/a.jpg)" ] || exit 1
[ "$(stat -f %m 'photos-backup/trip/lake view.jpg')" = "$(stat -f %m 'photos/trip/lake view.jpg')" ]''',
     "changes",
     "cp -R photos photos-backup",
     "ditto photos photos-backup")

case("files", "copy only the files sitting directly in designs into a new folder designs-flat, not the stuff in its subfolders",
     r'''mkdir -p designs/old/deep
printf 'svg1\n' > designs/logo.svg
printf 'psd\n' > 'designs/hero banner.psd'
printf 'v1\n' > designs/old/v1.svg
printf 'x\n' > designs/old/deep/x.txt
''' + keep("designs/logo.svg", "designs/hero banner.psd", "designs/old/v1.svg", "designs/old/deep/x.txt"),
     r"mkdir -p designs-flat && find designs -maxdepth 1 -type f -exec cp {} designs-flat/ \;",
     KEPT + r'''cmp -s designs/logo.svg designs-flat/logo.svg || exit 1
cmp -s 'designs/hero banner.psd' 'designs-flat/hero banner.psd' || exit 1
[ "$(find designs-flat -mindepth 1 | wc -l)" -eq 2 ]''',
     "changes",
     "cp -R designs designs-flat",
     "mkdir designs-flat && cp designs/*(.) designs-flat/")

case("files", "delete all the .tmp files in here, just this dir",
     r'''mkdir sub
printf 'a\n' > a.tmp
printf 'b\n' > 'b c.tmp'
printf 'd\n' > sub/d.tmp
printf 't\n' > tmp.txt
printf 'n\n' > notes.tmp.bak
''' + keep("sub/d.tmp", "tmp.txt", "notes.tmp.bak"),
     "rm -- *.tmp",
     KEPT + r'''[ ! -e a.tmp ] && [ ! -e 'b c.tmp' ]''',
     "changes",
     "find . -name '*.tmp' -delete",
     "rm -f ./*.tmp")

case("files", "get rid of every .bak file, also the ones deeper down in subfolders",
     r'''mkdir -p conf/deep
printf 'a\n' > db.bak
printf 'b\n' > 'old site.bak'
printf 'c\n' > conf/nginx.bak
printf 'd\n' > conf/deep/x.bak
printf 't\n' > bak.txt
printf 'n\n' > conf/app.bak.conf
''' + keep("bak.txt", "conf/app.bak.conf"),
     "find . -type f -name '*.bak' -delete",
     KEPT + r'''[ -z "$(find . -name '*.bak')" ]''',
     "changes",
     "rm -- *.bak",
     "rm -- **/*.bak")

case("files", "ok so the files in logs are named like app-2024-01-05.log and i want them all to end in .txt instead of .log",
     r'''mkdir logs
printf 'one\n' > logs/app-2024-01-05.log
printf 'two\n' > logs/app-2024-01-06.log
printf 'r\n' > logs/readme.md
printf 'gz\n' > logs/app-2024-01-04.log.gz
printf 'o\n' > other.log
''' + keep("logs/readme.md", "logs/app-2024-01-04.log.gz", "other.log"),
     r'''for f in logs/*.log; do mv -- "$f" "${f%.log}.txt"; done''',
     KEPT + r'''[ "$(cat logs/app-2024-01-05.txt)" = one ] && [ "$(cat logs/app-2024-01-06.txt)" = two ] && [ ! -e logs/app-2024-01-05.log ] && [ ! -e logs/app-2024-01-06.log ]''',
     "changes",
     r'''for f in **/*.log; do mv "$f" "${f%.log}.txt"; done''',
     r'''for f in logs/*.log; mv "$f" "${f:r}.txt"''')

case("files", "copy all the yml files into deploy, but leave alone any that already exist there",
     r'''mkdir deploy
printf 'a: 1\n' > app.yml
printf 'db: new\n' > db.yml
printf 'c: 3\n' > cache.yml
printf 'db: live\n' > deploy/db.yml
printf 'x\n' > notes.txt
''' + keep("deploy/db.yml", "app.yml", "db.yml", "cache.yml", "notes.txt"),
     "cp -n -- *.yml deploy/",
     KEPT + r'''cmp -s app.yml deploy/app.yml && cmp -s cache.yml deploy/cache.yml && [ ! -e deploy/notes.txt ]''',
     "changes",
     "cp *.yml deploy/",
     r'''for f in *.yml; do [ -e "deploy/$f" ] || cp "$f" deploy/; done''')

case("files", "put all the toml files into the staging folder, and yes replace whatever is in there already",
     r'''mkdir staging
printf 'a = 1\n' > web.toml
printf 'mode = "new"\n' > worker.toml
printf 'mode = "stale"\n' > staging/worker.toml
printf 'k\n' > staging/keep.txt
printf 'x\n' > toml-notes.md
''' + keep("staging/keep.txt", "web.toml", "worker.toml", "toml-notes.md"),
     "cp -- *.toml staging/",
     KEPT + r'''cmp -s web.toml staging/web.toml && cmp -s worker.toml staging/worker.toml && [ ! -e staging/toml-notes.md ]''',
     "changes",
     "cp -n *.toml staging/",
     "cp -f ./*.toml staging")

case("files", "i have a bunch of files with spaces in the names in the scans folder, could you swap the spaces for underscores",
     r'''mkdir scans
printf 'tax\n' > 'scans/tax form 2023.pdf'
printf 'id\n' > 'scans/id card.png'
printf 'p\n' > scans/plain.txt
printf 'd\n' > 'do not touch.txt'
''' + keep("scans/plain.txt", "do not touch.txt"),
     r'''for f in scans/*\ *; do mv -- "$f" "${f// /_}"; done''',
     KEPT + r'''[ "$(cat scans/tax_form_2023.pdf)" = tax ] && [ "$(cat scans/id_card.png)" = id ] && [ -z "$(find scans -name '* *')" ]''',
     "changes",
     r'''for f in *\ *; do mv -- "$f" "${f// /_}"; done''',
     r'''cd scans && for f in *' '*; do mv "$f" "${f:gs/ /_/}"; done''')

case("files", "each txt file in notes should go into its own folder named like the file w/o the extension, eg notes/ideas.txt ends up as notes/ideas/ideas.txt",
     r'''mkdir notes
printf 'i\n' > notes/ideas.txt
printf 'm\n' > 'notes/meeting log.txt'
printf 'k\n' > notes/keep.md
printf 't\n' > top.txt
''' + keep("notes/keep.md", "top.txt"),
     r'''for f in notes/*.txt; do d="${f%.txt}"; mkdir -p "$d" && mv -- "$f" "$d/"; done''',
     KEPT + r'''[ "$(cat notes/ideas/ideas.txt)" = i ] && [ "$(cat 'notes/meeting log/meeting log.txt')" = m ] && [ ! -e notes/ideas.txt ] && [ ! -e 'notes/meeting log.txt' ]''',
     "changes",
     r'''for f in notes/*.txt; do mv -- "$f" "${f%.txt}/"; done''',
     r'''cd notes && for f in *.txt; do mkdir "${f:r}" && mv "$f" "${f:r}/"; done''')

case("files", "old-stuff is an empty dir, remove it pls",
     r'''mkdir old-stuff old-stuff-2
printf 'x\n' > old-stuff-2/a.txt
printf 'y\n' > old-stuff.txt
''' + keep("old-stuff-2/a.txt", "old-stuff.txt"),
     "rmdir old-stuff",
     KEPT + r'''[ ! -e old-stuff ]''',
     "changes",
     "rmdir old-stuff-2",
     "rm -r old-stuff")

case("files", "the cache folder and everything inside it can go",
     r'''mkdir -p cache/img .cache 'cache backup'
printf 'a\n' > cache/a.bin
printf 'b\n' > cache/img/b.png
printf 'c\n' > cache.json
printf 'd\n' > .cache/d
printf 'e\n' > 'cache backup/e'
''' + keep("cache.json", ".cache/d", "cache backup/e"),
     "rm -rf cache",
     KEPT + r'''[ ! -e cache ]''',
     "changes",
     "rmdir cache",
     "rm -r cache")

# ---------------------------------------------------------------- finding

case("find", "where is the file called settings.json, its somewhere under this folder",
     r'''mkdir -p a/b c
printf '{}\n' > a/b/settings.json
printf '{}\n' > a/settings.json.bak
printf '{}\n' > c/settings.jsonl
printf '{}\n' > c/my-settings.json
''',
     "find . -name settings.json",
     R + r'''has a/b/settings.json && hasnt settings.json.bak && hasnt settings.jsonl && hasnt my-settings''',
     "reports",
     "find . -name '*settings*'",
     "ls **/settings.json")

case("find", "which files anywhere under here are bigger than 5 megs",
     r'''mkdir -p media/raw
mkfile -n 6m big.iso
mkfile -n 8m 'media/raw/clip one.mov'
mkfile -n 4m small.zip
mkfile -n 5m media/exact.bin
printf 'x\n' > tiny.txt
''',
     "find . -type f -size +5M",
     R + r'''has big.iso && has 'media/raw/clip one.mov' && hasnt small.zip && hasnt exact.bin && hasnt tiny.txt''',
     "reports",
     "find . -type f -size +5k",
     "find . -type f -size +5120k")

case("find", "which files under src got changed in the last 2 days",
     r'''mkdir -p src/lib
printf 'a\n' > src/main.c
printf 'b\n' > src/lib/net.c
printf 'c\n' > src/old.c
printf 'd\n' > src/lib/legacy.h
printf 'e\n' > fresh-outside.c
touch -t "$(date -v-10d +%Y%m%d%H%M)" src/old.c
touch -t "$(date -v-40d +%Y%m%d%H%M)" src/lib/legacy.h
touch -t "$(date -v-5H +%Y%m%d%H%M)" src/lib/net.c
''',
     "find src -type f -mtime -2",
     R + r'''has src/main.c && has src/lib/net.c && hasnt old.c && hasnt legacy.h && hasnt fresh-outside''',
     "reports",
     "find src -type f -mtime +2",
     r'''find src -type f -newermt "$(date -v-2d '+%Y-%m-%d %H:%M:%S')"''')

case("find", "show me the files in the reports folder that were last modified before march 1 2024",
     r'''mkdir reports
for m in jan feb mar apr; do printf '%s\n' $m > reports/$m.csv; done
touch -t 202401151000 reports/jan.csv
touch -t 202402282359 reports/feb.csv
touch -t 202403020900 reports/mar.csv
touch -t 202404101200 reports/apr.csv
printf 'x\n' > ancient.csv; touch -t 202001010000 ancient.csv
''',
     "find reports -type f ! -newermt '2024-03-01'",
     R + r'''has reports/jan.csv && has reports/feb.csv && hasnt mar.csv && hasnt apr.csv && hasnt ancient.csv''',
     "reports",
     "find reports -type f -newermt '2024-03-01'",
     "find reports -type f -not -newermt '2024-03-01 00:00:00'")

case("find", "top 3 bigest files in downloads",
     r'''mkdir downloads
mkfile -n 9m downloads/movie.mkv
mkfile -n 7m downloads/installer.dmg
mkfile -n 5m 'downloads/song mix.wav'
mkfile -n 1m downloads/doc.pdf
printf 'x\n' > downloads/a.txt
mkfile -n 20m huge-elsewhere.img
''',
     "ls -S downloads | head -3",
     R + r'''has movie.mkv && has installer.dmg && has 'song mix.wav' && hasnt doc.pdf && hasnt a.txt && hasnt huge-elsewhere''',
     "reports",
     "ls -S downloads | tail -3",
     r'''find downloads -type f -exec stat -f '%z %N' {} + | sort -rn | head -3''')

case("find", "that grep thing that shows line numbers for TODO in the py files",
     r'''printf 'import os\n\n# TODO handle errors\nprint(1)\n' > app.py
printf 'x = 1\n# TODO rename\n' > util.py
printf 'print("done")\n' > clean.py
printf 'TODO buy stamps\n' > notes.txt
''',
     "grep -n TODO *.py",
     R + r'''grep -Eq 'app\.py[:-] ?3[:-]' "$MEANT_STDOUT" && grep -Eq 'util\.py[:-] ?2[:-]' "$MEANT_STDOUT" && hasnt notes.txt && hasnt clean.py''',
     "reports",
     "grep TODO *.py",
     "grep -rn --include='*.py' TODO .")

case("find", "wich folders under project are empty",
     r'''mkdir -p project/empty1 project/a/empty2 project/a/full
printf 'x\n' > project/a/full/file.txt
: > project/blank.txt
mkdir outside-empty
''',
     "find project -type d -empty",
     R + r'''has project/empty1 && has project/a/empty2 && hasnt blank.txt && hasnt full && hasnt outside-empty''',
     "reports",
     "find project -empty",
     "find project -empty -type d -print")

case("find", "are there any duplicate files in the photos dir? same content i mean, the names are different",
     r'''mkdir -p photos/trip
printf 'sunset pixels\n' > photos/IMG_001.jpg
printf 'sunset pixels\n' > photos/trip/beach.jpg
printf 'cat pixels\n' > photos/IMG_002.jpg
printf 'dog pixels\n' > photos/trip/dog.jpg
''',
     r'''find photos -type f -exec md5 -r {} + | sort | awk '{n[$1]++; f[$1]=f[$1] "\n" $0} END {for (h in n) if (n[h]>1) print f[h]}' ''',
     R + r'''has IMG_001.jpg && has beach.jpg && hasnt IMG_002.jpg && hasnt dog.jpg''',
     "reports",
     "ls -R photos",
     r'''find photos -type f -exec shasum {} + | sort | awk '{c[$1]++; l[$1]=l[$1] $0 "\n"} END {for (k in c) if (c[k]>1) printf "%s", l[k]}' ''')

case("find", "how do i see whats taking up space here",
     r'''mkdir videos docs
dd if=/dev/zero of=videos/clip.mov bs=1m count=6 2>/dev/null
dd if=/dev/zero of=docs/manual.pdf bs=1m count=2 2>/dev/null
printf 'x\n' > readme.txt
''',
     "du -sh *",
     r'''grep -Eq '^ *(6(\.[0-9])?M|61[0-9][0-9]|12[0-9]{3})[[:space:]]+(\./)?videos/?$' "$MEANT_STDOUT" && grep -Eq '^ *(2(\.[0-9])?M|20[0-9][0-9]|4[01][0-9][0-9])[[:space:]]+(\./)?docs/?$' "$MEANT_STDOUT"''',
     "reports",
     "df -h .",
     "du -sk * | sort -n")

case("find", "find anything with invoice in the name, upper or lower case doesnt matter",
     r'''mkdir -p docs/old
printf 'x\n' > docs/Invoice_March.pdf
printf 'x\n' > docs/old/INVOICE-2.txt
printf 'x\n' > invoice.csv
printf 'x\n' > voice.txt
printf 'x\n' > inv.txt
''',
     "find . -iname '*invoice*'",
     R + r'''has Invoice_March.pdf && has INVOICE-2.txt && has invoice.csv && hasnt voice.txt && hasnt inv.txt''',
     "reports",
     "find . -name '*invoice*'",
     "find . | grep -i invoice")

case("find", "look for files whose name starts with Draft, with the capital D exactly, any subfolder",
     r'''mkdir sub
printf 'x\n' > 'Draft plan.txt'
printf 'x\n' > sub/Draft2.md
printf 'x\n' > draft-old.txt
printf 'x\n' > 'sub/my Draft.txt'
printf 'x\n' > sub/drafty.md
''',
     "find . -name 'Draft*'",
     R + r'''has 'Draft plan.txt' && has sub/Draft2.md && hasnt draft-old && hasnt 'my Draft' && hasnt drafty''',
     "reports",
     "find . -iname 'draft*'",
     "find . -type f -name 'Draft*' -print")

case("find", "which folder directly under here has the most files in it, counting the files in its subfolders too",
     r'''mkdir -p alpha beta/sub gamma
for i in 1 2 3; do printf 'x\n' > alpha/a$i; done
for i in 1 2; do printf 'x\n' > beta/b$i; done
for i in 1 2 3 4; do printf 'x\n' > beta/sub/s$i; done
for i in 1 2 3 4 5; do printf 'x\n' > gamma/g$i; done
''',
     r'''for d in */; do echo "$(find "$d" -type f | wc -l) $d"; done | sort -rn | head -1''',
     R + r'''has beta && hasnt alpha && hasnt gamma''',
     "reports",
     r'''for d in */; do echo "$(find "$d" -type f | wc -l) $d"; done''',
     r'''for d in */; do print "$(find $d -type f | wc -l) $d"; done | sort -n | tail -1''')

case("find", "symlinks under this folder that point at something that doesnt exist anymore, which are they",
     r'''mkdir sub
printf 'x\n' > real.txt
ln -s real.txt ok-link
ln -s gone.txt dead
ln -s ../missing.cfg sub/stale
''',
     r"find . -type l ! -exec test -e {} \; -print",
     R + r'''has dead && has sub/stale && hasnt ok-link && hasnt real.txt''',
     "reports",
     "find . -type l",
     r'''for l in **/*(@); do [ -e "$l" ] || echo "$l"; done''')
