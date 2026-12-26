"""Batch 2: counts, size thresholds, newest and oldest."""

from lib import C

STAT_NEW = "-exec stat -f '%m %N' {} + | sort -rn"

# 26
C("count", "medium", "count the files per extension in this tree",
  r'''
for f in a.txt b.txt notes/c.txt notes/d.txt notes/e.txt notes/old/f.txt notes/old/g.txt; do tx $f "text"; done
for f in sales.csv data/jan.csv data/feb.csv data/mar.csv; do tx $f "a,b"; done
for f in data/meta.json notes/old/index.json; do tx $f "{}"; done
''',
  r"find . -type f -name '*.*' | sed 's/.*\.//' | sort | uniq -c | sort -rn",
  "pair 7 txt && pair 4 csv && pair 2 json",
  r"ls | sed 's/.*\.//' | sort | uniq -c",
  "find . -type f | awk -F. '{c[$NF]++} END {for (e in c) print e, c[e]}'")

# 27
C("count", "medium", "How many files are in each folder here? Count what's inside their subfolders too.",
  r'''
for f in inbox/m1.eml inbox/m2.eml inbox/m3.eml inbox/2024/m4.eml inbox/2024/m5.eml; do tx $f "mail"; done
for f in sent/s1.eml sent/s2.eml sent/s3.eml; do tx $f "mail"; done
for f in "drafts 2024/d1.eml" "drafts 2024/d2.eml" "drafts 2024/d3.eml" "drafts 2024/d4.eml" "drafts 2024/old/d5.eml" "drafts 2024/old/d6.eml"; do tx "$f" "mail"; done
tx rules.cfg "none"
''',
  'for d in */; do echo "$d $(find "$d" -type f | wc -l)"; done',
  "pair 5 inbox && pair 3 sent && pair 6 'drafts 2024'",
  'for d in */; do echo "$d $(ls "$d" | wc -l)"; done',
  "find . -mindepth 2 -type f | cut -d/ -f2 | sort | uniq -c")

# 28
C("count", "easy", "how many markdown files are there in this whole tree",
  r'''
for f in README.md TODO.md NOTES.md docs/intro.md docs/setup.md docs/usage.md docs/faq.md docs/api/auth.md docs/api/errors.md; do tx $f "# title"; done
tx README.md.bak "# old"
tx docs/notes.mdx "# mdx"
tx md/x.txt "not markdown"
''',
  "find . -name '*.md' | wc -l",
  "num 9",
  "ls *.md | wc -l",
  "print -l **/*.md | wc -l")

# 29
C("count", "easy", "count all the files in here, subfolders included, hidden ones too",
  r'''
for f in a.txt b.txt c.txt .env; do tx $f "x"; done
for i in 1 2 3 4 5; do tx src/f$i.c "int x;"; done
for i in 1 2 3; do tx src/lib/l$i.c "int y;"; done
for i in 1 2 3 4; do tx docs/d$i.md "doc"; done
tx docs/img/.keep ""
''',
  "find . -type f | wc -l",
  "num 17",
  "ls -R | wc -l",
  "print -l **/*(.D) | wc -l")

# 30
C("count", "easy", "number of folders directly inside this one",
  r'''
mkdir -p alpha/inner/deeper beta gamma/x "delta two" epsilon zeta/y/z
tx alpha/a.txt "a"
tx notes.txt "n"
tx todo.txt "t"
tx beta/b.txt "b"
''',
  "find . -mindepth 1 -maxdepth 1 -type d | wc -l",
  "num 6",
  "ls | wc -l",
  "ls -d */ | wc -l")

# 31
C("count", "medium", "how many things are inside photos in total? files and folders, every level, hidden stuff as well",
  r'''
for i in 1 2 3; do tx photos/2024/jan/p$i.jpg "j"; done
for i in 1 2; do tx photos/2024/feb/p$i.jpg "f"; done
for i in 1 2 3 4; do tx photos/2025/p$i.jpg "y"; done
for i in 1 2; do tx photos/.thumbs/t$i.jpg "t"; done
for f in cover.jpg index.html notes.txt; do tx photos/$f "x"; done
tx photos-export.zip "zip"
tx other/a.jpg "o"
''',
  "find photos -mindepth 1 | wc -l",
  "num 19",
  "ls photos | wc -l",
  "print -l photos/**/*(D) | wc -l")

# 32
C("count", "medium", "which file extension is the most common under data",
  r'''
for i in 1 2 3 4 5 6; do tx data/2026/week$i.csv "a,b"; done
for i in 1 2 3 4; do tx data/meta/m$i.json "{}"; done
for i in 1 2; do tx data/old$i.bak "bak"; done
for i in 1 2 3 4 5 6 7 8; do tx scratch/s$i.tmp "tmp"; done
''',
  r"find data -type f -name '*.*' | sed 's/.*\.//' | sort | uniq -c | sort -rn | head -1",
  "lead csv json bak && hasnt tmp",
  r"find data -type f | sed 's/.*\.//' | sort | uniq -c | head -1",
  "find data -type f | awk -F. '{c[$NF]++} END {for (e in c) if (c[e] > m) {m = c[e]; top = e}; print top, m}'")

# 33
C("count", "hard", "Which of the folders here has the most files directly in it? Don't count files further down.",
  r'''
for i in 1 2 3 4 5 6; do tx reports/r$i.pdf "r"; done
for i in 1 2; do tx raw/top$i.dat "t"; done
for i in 1 2 3 4 5 6 7 8 9; do tx raw/dumps/d$i.dat "d"; done
for i in 1 2 3; do tx misc/m$i.txt "m"; done
''',
  'for d in */; do echo "$(find "$d" -maxdepth 1 -type f | wc -l) $d"; done | sort -rn | head -1',
  "lead reports raw misc",
  'for d in */; do echo "$(find "$d" -type f | wc -l) $d"; done | sort -rn | head -1',
  "find . -mindepth 2 -maxdepth 2 -type f | cut -d/ -f2 | sort | uniq -c | sort -rn | head -1")

# 34
C("count", "medium", "how many image files in here total - png, jpg and gif, any subfolder",
  r'''
for f in logo.png banner.jpg ui/a.png ui/b.png ui/icons/x.gif ui/icons/y.gif ui/icons/z.png shots/1.jpg shots/2.jpg shots/3.jpg shots/old/4.jpg; do tx $f "img"; done
for f in ui/vector.svg shots/5.webp png.txt ui/a.png.orig; do tx $f "no"; done
''',
  r"find . -type f \( -name '*.png' -o -name '*.jpg' -o -name '*.gif' \) | wc -l",
  "num 11",
  "ls *.png *.jpg *.gif | wc -l",
  "print -l **/*.(png|jpg|gif) | wc -l")

# 35
C("count", "easy", "how many hidden files are in this folder (just this level)",
  r'''
for f in .env .gitignore .editorconfig .npmrc; do tx $f "x"; done
for f in package.json index.js src/.eslintrc src/.prettierrc src/app.js; do tx $f "y"; done
''',
  "find . -maxdepth 1 -type f -name '.*' | wc -l",
  "num 4",
  "ls -a | wc -l",
  "print -l .*(.) | wc -l")

# 36
C("count", "medium", "how many files is git tracking in this repo",
  r'''
git init -q -b main
git config user.name "Sam Tester"
git config user.email sam@example.com
for f in README.md src/a.py src/b.py src/c.py tests/t1.py tests/t2.py setup.cfg; do tx $f "tracked"; done
tx .gitignore "build/"
git add .
GIT_AUTHOR_DATE="2026-02-01T10:00:00" GIT_COMMITTER_DATE="2026-02-01T10:00:00" git commit -q -m "Initial import"
tx scratch.txt "untracked"
tx notes/todo.md "untracked"
tx build/out.o "ignored"
''',
  "git ls-files | wc -l",
  "num 8",
  "ls | wc -l",
  "git ls-tree -r --name-only HEAD | wc -l")

# 37
C("size-filter", "easy", "find files bigger then 1 MB",
  r'''
mk movie.mp4 3145728
mk dl/setup.pkg 2097152
mk dl/readme.txt 2048
mk pics/a.jpg 512000
tx notes.txt "small"
''',
  "find . -type f -size +1M",
  "has movie.mp4 && has setup.pkg && hasnt readme.txt && hasnt a.jpg && hasnt notes.txt",
  "find . -maxdepth 1 -type f -size +1M",
  "find . -type f -size +1048576c")

# 38
C("size-filter", "medium", "Is there anything in config smaller than 1 KB?",
  r'''
mk config/app.yml 300
mk config/env/local.env 45
mk config/routes.rb 5000
mk config/locales/en.yml 20000
mk tiny.txt 10
''',
  "find config -type f -size -1024c",
  "has app.yml && has local.env && hasnt routes.rb && hasnt en.yml && hasnt tiny.txt",
  "find . -type f -size -1024c -maxdepth 1",
  "print -l config/**/*(.L-1024)")

# 39
C("size-filter", "hard", "files between 100 KB and 500 KB anywhere under downloads",
  r'''
mk downloads/icon.png 51200
mk downloads/manual.pdf 204800
mk "downloads/old/a b.zip" 307200
mk downloads/song.mp3 819200
mk downloads/old/installer.dmg 2097152
mk desktop/wallpaper.jpg 204800
''',
  "find downloads -type f -size +100k -size -500k",
  "has manual.pdf && has 'a b.zip' && hasnt icon.png && hasnt song.mp3 && hasnt installer.dmg && hasnt wallpaper.jpg",
  "find downloads -type f -size +100k",
  "find downloads -type f -size +102400c -size -512000c")

# 40
C("size-filter", "medium", "zip archives larger than 2 MB, look in subfolders too",
  r'''
mk "old site.zip" 3145728
mk backups/2026/full.zip 2621440
mk backups/small.zip 512000
mk backups/disk.iso 4194304
tx zip-howto.txt "notes"
''',
  "find . -name '*.zip' -size +2M",
  "has 'old site.zip' && has full.zip && hasnt small.zip && hasnt disk.iso && hasnt zip-howto",
  "find . -type f -size +2M",
  "print -l **/*.zip(Lm+2)")

# 41
C("size-filter", "hard", "show the files over 1 MB together with their sizes, largest first",
  r'''
mk render.mov 10485760
mk data/db.sqlite 2097152
mk data/logs/trace.log 1572864
mk data/x.png 921600
tx readme.md "hello"
''',
  "find . -type f -size +1M -exec ls -lhS {} +",
  "before render.mov db.sqlite && before db.sqlite trace.log && hasnt x.png && hasnt readme.md && re '10M|10485760|10240'",
  "find . -type f -size +1M -exec du -h {} + | sort -r",
  "find . -type f -size +1M -exec du -h {} + | sort -rh")

# 42
C("size-filter", "medium", "how many files in here are larger than 100 KB",
  r'''
mk a.bin 153600
mk sub/b.bin 204800
mk sub/deep/c.bin 512000
mk sub/deep/d.bin 1048576
mk e.bin 51200
mk sub/f.bin 2048
tx sub/deep/g.txt "tiny"
''',
  "find . -type f -size +100k | wc -l",
  "num 4",
  "find . -maxdepth 1 -type f -size +100k | wc -l",
  "print -l **/*(.L+102400) | wc -l")

# 43
C("newest-oldest", "easy", "newest file in this folder",
  r'''
for f in draft.docx budget.xlsx "meeting notes.txt" "old plan.pdf" photo.jpg; do tx "$f" "x"; done
touch -t 202601101200 draft.docx
touch -t 202602031530 budget.xlsx
touch -t 202604180905 "meeting notes.txt"
touch -t 202511200800 "old plan.pdf"
touch -t 202603010000 photo.jpg
''',
  "ls -t | head -1",
  "lead 'meeting notes.txt' draft.docx budget.xlsx 'old plan.pdf' photo.jpg",
  "ls -tr | head -1",
  "stat -f '%m %N' * | sort -rn | head -1")

# 44
C("newest-oldest", "easy", "wich file here is the oldest?",
  r'''
for f in taxes.pdf resume.docx lease.pdf "trip photos.zip"; do tx "$f" "x"; done
touch -t 201904150900 taxes.pdf
touch -t 202106011200 resume.docx
touch -t 202011301800 lease.pdf
touch -t 202508080808 "trip photos.zip"
''',
  "ls -tr | head -1",
  "lead taxes.pdf resume.docx lease.pdf 'trip photos.zip'",
  "ls -t | head -1",
  "ls -t | tail -1")

# 45
C("newest-oldest", "medium", "most recently modified file anywhere under this folder",
  r'''
tx README.md "readme"
tx src/api/routes/users.ts "export {}"
tx src/api/routes/orders.ts "export {}"
tx src/index.ts "export {}"
tx docs/guide.md "guide"
touch -t 202605011000 README.md
touch -t 202605201430 src/api/routes/users.ts
touch -t 202604121000 src/api/routes/orders.ts
touch -t 202603011000 src/index.ts
touch -t 202602011000 docs/guide.md
''',
  "find . -type f " + STAT_NEW + " | head -1",
  "lead users.ts README.md orders.ts index.ts guide.md",
  "ls -t | head -1",
  "ls -t **/*(.) | head -1")

# 46
C("newest-oldest", "medium", "What is the oldest file in archive? It might be a few folders down.",
  r'''
tx archive/2021/q1/ledger.csv "old"
tx archive/2021/q4/ledger.csv "x"
tx archive/2019/memo.txt "oldest"
tx archive/index.txt "idx"
tx ancient.txt "outside"
touch -t 202103311700 archive/2021/q1/ledger.csv
touch -t 202112311700 archive/2021/q4/ledger.csv
touch -t 201907040900 archive/2019/memo.txt
touch -t 202001010000 archive/index.txt
touch -t 201501010000 ancient.txt
''',
  "find archive -type f -exec stat -f '%m %N' {} + | sort -n | head -1",
  "lead memo.txt ledger.csv index.txt && hasnt ancient.txt",
  "ls -tr archive | head -1",
  "ls -tr archive/**/*(.) | head -1")

# 47
C("newest-oldest", "medium", "Could you show me the 3 most recently changed markdown notes in notes?",
  r'''
for f in standup.md ideas.md "reading list.md" archive.md goals.md scratch.txt; do tx "notes/$f" "n"; done
touch -t 202605200900 notes/standup.md
touch -t 202605181000 notes/ideas.md
touch -t 202605150800 "notes/reading list.md"
touch -t 202601010000 notes/archive.md
touch -t 202603030000 notes/goals.md
touch -t 202605210000 notes/scratch.txt
''',
  "ls -t notes/*.md | head -3",
  "has standup.md && has ideas.md && has 'reading list.md' && hasnt archive.md && hasnt goals.md && hasnt scratch.txt && before standup.md ideas.md && before ideas.md 'reading list.md'",
  "ls -t notes | head -3",
  "stat -f '%m %N' notes/*.md | sort -rn | head -3")

# 48
C("newest-oldest", "easy", "when was budget-final.xlsx last modified",
  r'''
tx budget-final.xlsx "final"
tx budget-final-v2.xlsx "v2"
touch -t 202303140926 budget-final.xlsx
touch -t 202407021500 budget-final-v2.xlsx
''',
  "stat -f %Sm budget-final.xlsx",
  "has 2023 && num 14 && re '(mar|-03-|/03/|03/14|14/03|14\\.03)' && hasnt 2024",
  "stat -f %Sm budget-final-v2.xlsx",
  "date -r budget-final.xlsx")

# 49
C("newest-oldest", "easy", "which was changed more recently, draft.md or outline.md",
  r'''
tx draft.md "draft"
tx outline.md "outline"
tx final.md "final"
touch -t 202604010900 draft.md
touch -t 202604030900 outline.md
touch -t 202605010900 final.md
''',
  "ls -t draft.md outline.md | head -1",
  "lead outline.md draft.md && hasnt final.md",
  "ls -tr draft.md outline.md | head -1",
  "[[ draft.md -nt outline.md ]] && echo draft.md || echo outline.md")

# 50
C("newest-oldest", "easy", "list everything here by modification time, oldest at the top",
  r'''
for f in receipt.pdf lease.pdf "passport scan.png" cv.docx; do tx "$f" "x"; done
touch -t 202205050505 receipt.pdf
touch -t 202309091200 lease.pdf
touch -t 202412241800 "passport scan.png"
touch -t 202510101010 cv.docx
''',
  "ls -ltr",
  "before receipt.pdf lease.pdf && before lease.pdf 'passport scan.png' && before 'passport scan.png' cv.docx",
  "ls -lt",
  "ls -tr")

# 51
C("newest-oldest", "medium", "Which subfolder was modified most recently?",
  r'''
tx invoices/a.pdf "a"
tx contracts/b.pdf "b"
tx receipts/c.pdf "c"
tx summary.txt "s"
touch -t 202604010000 invoices
touch -t 202605100000 contracts
touch -t 202602010000 receipts
touch -t 202605200000 summary.txt
''',
  "ls -td */ | head -1",
  "lead contracts invoices receipts && hasnt summary.txt",
  "ls -t | head -1",
  "stat -f '%m %N' */ | sort -rn | head -1")
