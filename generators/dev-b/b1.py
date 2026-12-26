"""Batch 1: file management."""
from common import case

# 1
case("files", "M", "changes",
     "move all the pdfs in here into a new folder called statements",
     r'''
print 'march report' > report-march.pdf
print 'invoice 42' > Invoice_0042.PDF
print 'tax' > tax-2025.pdf
print 'notes about the scan' > scan.pdf.txt
print '# pdf notes' > pdf-notes.md
print 'x' > photo.jpg
snap scan.pdf.txt pdf-notes.md photo.jpg
''',
     "mkdir statements && mv *.[pP][dD][fF] statements/",
     r'''
ok || exit 1
for f in report-march.pdf Invoice_0042.PDF tax-2025.pdf; do [[ -f statements/$f && ! -e $f ]] || exit 1; done
[[ $(cat statements/Invoice_0042.PDF) == 'invoice 42' ]] || exit 1
[[ ! -e statements/scan.pdf.txt && ! -e statements/pdf-notes.md ]] || exit 1
''',
     wrong="mkdir statements && mv *.pdf statements/",
     alt="mkdir -p statements; find . -maxdepth 1 -type f -iname '*.pdf' -exec mv {} statements/ \\;")

# 2
case("files", "E", "changes",
     "need a folder taxes/2026/receipts, none of it exists yet",
     r'''
print 'remember to file by april' > taxes.txt
mkdir old-taxes; print 'w2' > old-taxes/w2.txt
snap taxes.txt old-taxes/w2.txt
''',
     "mkdir -p taxes/2026/receipts",
     r'''
ok || exit 1
[[ -d taxes/2026/receipts ]] || exit 1
''')

# 3
case("files", "E", "changes",
     "rename Final Report (2).docx to final-report.docx",
     r'''
print 'version zero' > 'Final Report.docx'
print 'version one' > 'Final Report (1).docx'
print 'version two' > 'Final Report (2).docx'
snap 'Final Report.docx' 'Final Report (1).docx'
''',
     "mv 'Final Report (2).docx' final-report.docx",
     r'''
ok || exit 1
[[ $(cat final-report.docx 2>/dev/null) == 'version two' ]] || exit 1
[[ ! -e 'Final Report (2).docx' ]] || exit 1
''',
     wrong="mv Final\\ Report.docx final-report.docx",
     alt='mv "Final Report (2).docx" ./final-report.docx')

# 4
case("files", "M", "changes",
     "delete the dmg and pkg installers from here but keep the Xcode one",
     r'''
for f in Slack-4.38.dmg zoomusInstaller.pkg Xcode_16.2.dmg 'Firefox 131.0.dmg' notes.dmg.txt resume.pdf; do print "data $f" > $f; done
mkdir installers; print 'license keys' > installers/keys.txt
snap Xcode_16.2.dmg notes.dmg.txt resume.pdf installers/keys.txt
''',
     r"find . -maxdepth 1 \( -name '*.dmg' -o -name '*.pkg' \) ! -name 'Xcode*' -delete",
     r'''
ok || exit 1
[[ ! -e Slack-4.38.dmg && ! -e zoomusInstaller.pkg && ! -e 'Firefox 131.0.dmg' ]] || exit 1
''',
     wrong="rm *.dmg *.pkg",
     alt="rm Slack-4.38.dmg zoomusInstaller.pkg 'Firefox 131.0.dmg'")

# 5
case("files", "M", "changes",
     "copy the photos folder into backup, keep the original dates on the files",
     r'''
mkdir -p photos/raw backup
print a > photos/IMG_0001.jpg; print b > photos/IMG_0002.jpg; print r > photos/raw/IMG_0001.CR3
touch -t 202608141200 photos/IMG_0001.jpg photos/IMG_0002.jpg; touch -t 202608141205 photos/raw/IMG_0001.CR3
print old > backup/old.txt
snap photos/IMG_0001.jpg photos/IMG_0002.jpg photos/raw/IMG_0001.CR3 backup/old.txt
''',
     "cp -Rp photos backup/",
     r'''
ok || exit 1
for f in IMG_0001.jpg IMG_0002.jpg raw/IMG_0001.CR3; do
  cmp -s photos/$f backup/photos/$f || exit 1
  [[ $(stat -f %m photos/$f) == $(stat -f %m backup/photos/$f) ]] || exit 1
done
[[ ! -e backup/IMG_0001.jpg && ! -e backup/raw ]] || exit 1
''',
     wrong="cp -R photos backup/",
     alt="rsync -a photos backup/")

# 6
case("files", "H", "changes",
     "lowercase the file extensions in here, IMG_1.JPG should end up IMG_1.jpg and so on. leave the rest of each name alone",
     r'''
print one > IMG_1.JPG; print two > IMG_2.JPG; print notes > Notes.TXT
print keep > keep.png; print readme > README; print tgz > archive.tar.GZ
''',
     r'''for f in *.*; do e=${f:e}; [[ $e == ${(L)e} ]] || mv -- "$f" "${f:r}.${(L)e}"; done''',
     r'''
names=(*(N))
(( $#names == 6 )) || exit 1
for n in IMG_1.jpg IMG_2.jpg Notes.txt keep.png README archive.tar.gz; do (( ${names[(Ie)$n]} )) || exit 1; done
[[ $(cat IMG_1.jpg) == one && $(cat IMG_2.jpg) == two && $(cat Notes.txt) == notes && $(cat archive.tar.gz) == tgz && $(cat README) == readme ]] || exit 1
''',
     wrong='for f in *; do mv -- "$f" "${(L)f}"; done',
     alt='''for f in *.JPG; do mv "$f" "${f%.JPG}.jpg"; done; mv Notes.TXT Notes.txt; mv archive.tar.GZ archive.tar.gz''')

# 7
case("files", "H", "changes",
     "move everything in old-site up into this folder, dotfiles too, then remove old-site",
     r'''
mkdir -p old-site/css
print '<h1>hi</h1>' > old-site/index.html
print 'body{}' > old-site/css/main.css
print 'RewriteEngine On' > old-site/.htaccess
print 'deploy notes' > NOTES.md
snap NOTES.md
''',
     "mv old-site/*(D) . && rmdir old-site",
     r'''
ok || exit 1
[[ $(cat index.html 2>/dev/null) == '<h1>hi</h1>' && $(cat css/main.css 2>/dev/null) == 'body{}' ]] || exit 1
[[ $(cat .htaccess 2>/dev/null) == 'RewriteEngine On' ]] || exit 1
[[ ! -e old-site ]] || exit 1
''',
     wrong="mv old-site/* . ; rm -rf old-site",
     alt="mv old-site/* old-site/.htaccess . && rm -r old-site")

# 8
case("files", "E", "changes",
     "make a backup copy of config.yaml called config.yaml.bak",
     r'''
print 'port: 8080\nmode: prod' > config.yaml
print 'port: 3000' > config.yml
print 'port: 1' > config.yaml.example
snap config.yaml config.yml config.yaml.example
''',
     "cp config.yaml config.yaml.bak",
     r'''
ok || exit 1
cmp -s config.yaml config.yaml.bak || exit 1
''',
     wrong="cp config.yml config.yaml.bak",
     alt="cp -p config.yaml{,.bak}")

# 9
case("files", "H", "changes",
     "rename the Screenshot pngs to shot-01.png, shot-02.png and so on, oldest first",
     r'''
print s1 > 'Screenshot 2026-03-01 at 10.01.22.png'; touch -t 202603011001 'Screenshot 2026-03-01 at 10.01.22.png'
print s2 > 'Screenshot 2026-03-04 at 09.15.40.png'; touch -t 202603040915 'Screenshot 2026-03-04 at 09.15.40.png'
print s3 > 'Screenshot 2026-03-09 at 17.48.03.png'; touch -t 202603091748 'Screenshot 2026-03-09 at 17.48.03.png'
print d > diagram.png; touch -t 202602010000 diagram.png
print 'which screenshots go in the deck' > Screenshot-notes.txt
snap diagram.png Screenshot-notes.txt
''',
     r'''n=1; for f in Screenshot*.png(Om); do mv -- "$f" "shot-$(printf %02d $n).png"; ((n++)); done''',
     r'''
ok || exit 1
[[ $(cat shot-01.png 2>/dev/null) == s1 && $(cat shot-02.png 2>/dev/null) == s2 && $(cat shot-03.png 2>/dev/null) == s3 ]] || exit 1
left=(Screenshot*.png(N)); (( $#left == 0 )) || exit 1
[[ ! -e shot-04.png ]] || exit 1
''',
     wrong='''n=1; for f in *.png; do mv -- "$f" "shot-0$n.png"; ((n++)); done''',
     alt='''i=0; ls -tr Screenshot*.png | while IFS= read -r f; do i=$((i+1)); mv "$f" "$(printf 'shot-%02d.png' $i)"; done''')

# 10
case("files", "M", "changes",
     "get rid of the empty folders in here",
     r'''
mkdir -p drafts exports/2025 exports/tmp assets/.cache thumbs
print 'q4' > exports/2025/q4.csv
print 'x' > assets/.cache/index
mkdir hidden-only; print 'placeholder' > hidden-only/.keep
print 'todo' > todo.txt
snap exports/2025/q4.csv assets/.cache/index hidden-only/.keep todo.txt
''',
     "find . -type d -empty -delete",
     r'''
ok || exit 1
[[ ! -e drafts && ! -e exports/tmp && ! -e thumbs ]] || exit 1
[[ -d exports/2025 && -d assets/.cache && -d hidden-only ]] || exit 1
''',
     wrong="rm -rf drafts exports thumbs hidden-only",
     alt="rmdir drafts exports/tmp thumbs")

# 11
case("files", "E", "reports",
     "how many files are in the raw folder",
     r'''
mkdir raw raw-old
for i in {1..13}; do print $i > raw/DSC_$((4100+i)).NEF; done
for i in {1..5}; do print $i > raw-old/DSC_$((3000+i)).NEF; done
print 'shot list' > shots.txt
''',
     "ls raw | wc -l",
     r'''
grep -qw 13 $out || exit 1
''',
     wrong="ls | wc -l",
     alt="find raw -type f | wc -l")

# 12
case("files", "M", "changes",
     "move the files over 1 MB in this folder into big/",
     r'''
mkdir big; print 'already here' > big/existing.txt
mkfile 3m video.mov; mkfile 1536k deck.key; mkfile 900k photo.jpg
print 'small notes' > notes.txt
snap big/existing.txt photo.jpg notes.txt
''',
     r"find . -maxdepth 1 -type f -size +1M -exec mv {} big/ \;",
     r'''
ok || exit 1
[[ -f big/video.mov && -f big/deck.key && ! -e video.mov && ! -e deck.key ]] || exit 1
[[ $(stat -f %z big/video.mov) == 3145728 && $(stat -f %z big/deck.key) == 1572864 ]] || exit 1
''',
     wrong="mv *.mov *.key *.jpg big/",
     alt='''for f in *(.); do (( $(stat -f %z "$f") > 1048576 )) && mv "$f" big/; done; true''')

# 13
case("files", "H", "changes",
     "delete the files in here that are more than 30 days old, but leave anything in the keep folder alone",
     r'''
mkdir keep
print z > old-export.zip; touch -t $(date -v-45d +%Y%m%d%H%M) old-export.zip
print i > ubuntu.iso; touch -t $(date -v-90d +%Y%m%d%H%M) ubuntu.iso
print p > recent.pdf; touch -t $(date -v-3d +%Y%m%d%H%M) recent.pdf
print t > ticket.txt; touch -t $(date -v-20d +%Y%m%d%H%M) ticket.txt
print l > keep/license.txt; touch -t $(date -v-200d +%Y%m%d%H%M) keep/license.txt
print w > keep/warranty.pdf; touch -t $(date -v-400d +%Y%m%d%H%M) keep/warranty.pdf
touch -t $(date -v-200d +%Y%m%d%H%M) keep
snap recent.pdf ticket.txt keep/license.txt keep/warranty.pdf
''',
     "find . -type f -mtime +30 ! -path './keep/*' -delete",
     r'''
ok || exit 1
[[ ! -e old-export.zip && ! -e ubuntu.iso ]] || exit 1
''',
     wrong="find . -mtime +30 -delete",
     alt="find . -maxdepth 1 -type f -mtime +30 -exec rm {} +")

# 14
case("files", "M", "changes",
     "I named prod.env and staging.env backwards, swap their names",
     r'''
print 'DB=staging-db.internal' > prod.env
print 'DB=prod-db.internal' > staging.env
print 'DB=localhost' > dev.env
snap dev.env
''',
     "mv prod.env swap.tmp && mv staging.env prod.env && mv swap.tmp staging.env",
     r'''
ok || exit 1
[[ $(cat prod.env) == 'DB=prod-db.internal' && $(cat staging.env) == 'DB=staging-db.internal' ]] || exit 1
(( $(ls -A | wc -l) == 3 )) || exit 1
''',
     wrong="mv prod.env staging.env && mv staging.env prod.env",
     alt="cp prod.env .x && cp staging.env prod.env && cp .x staging.env && rm .x")

# 15
case("files", "E", "changes",
     "empty out debug.log but don't delete the file",
     r'''
for i in {1..300}; do print "debug line $i"; done > debug.log
print 'older' > debug.log.1
print 'app' > app.log
snap debug.log.1 app.log
''',
     ": > debug.log",
     r'''
ok || exit 1
[[ -f debug.log && ! -s debug.log ]] || exit 1
''',
     wrong="rm debug.log",
     alt="truncate -s 0 debug.log")

# 16
case("files", "H", "changes",
     "current still points at the old release, point it at releases/v2.4.1 instead",
     r'''
mkdir -p releases/v2.3.0 releases/v2.4.1
print 230 > releases/v2.3.0/VERSION; print 241 > releases/v2.4.1/VERSION
ln -s releases/v2.3.0 current
snap releases/v2.3.0/VERSION releases/v2.4.1/VERSION
''',
     "ln -sfn releases/v2.4.1 current",
     r'''
ok || exit 1
[[ -L current && $(cat current/VERSION 2>/dev/null) == 241 ]] || exit 1
[[ -z "$(find releases -type l)" ]] || exit 1
[[ -d releases/v2.3.0 && ! -L releases/v2.3.0 ]] || exit 1
''',
     wrong="ln -sf releases/v2.4.1 current",
     alt="rm current && ln -s releases/v2.4.1 current")

# 17
case("files", "M", "changes",
     "put today's date on the front of meeting-notes.txt, like 2026-01-31-meeting-notes.txt",
     r'''
print 'attendees: sam, lee' > meeting-notes.txt
print 'last week' > meeting-notes-old.txt
snap meeting-notes-old.txt
''',
     'mv meeting-notes.txt "$(date +%Y-%m-%d)-meeting-notes.txt"',
     r'''
ok || exit 1
[[ $(cat "$(date +%Y-%m-%d)-meeting-notes.txt" 2>/dev/null) == 'attendees: sam, lee' ]] || exit 1
[[ ! -e meeting-notes.txt ]] || exit 1
''',
     wrong="mv meeting-notes.txt 2026-01-31-meeting-notes.txt",
     alt='mv meeting-notes.txt $(date +%F)-meeting-notes.txt')

# 18
case("files", "M", "changes",
     "swap the spaces for underscores in the filenames here",
     r'''
print a > 'Q3 budget v2.xlsx'; print b > 'team photo.jpg'; print c > 'nospace.txt'; print d > 'Trip to Lisbon - day 1.mov'
''',
     r'''for f in *\ *; do mv -- "$f" "${f// /_}"; done''',
     r'''
[[ $(cat Q3_budget_v2.xlsx 2>/dev/null) == a && $(cat team_photo.jpg 2>/dev/null) == b && $(cat nospace.txt) == c && $(cat Trip_to_Lisbon_-_day_1.mov 2>/dev/null) == d ]] || exit 1
(( $(ls -A | wc -l) == 4 )) || exit 1
''',
     wrong=r'''for f in *\ *; do mv -- "$f" "${f/ /_}"; done''',
     alt='''for f in *; do n=$(print -r -- "$f" | tr ' ' '_'); [[ "$f" == "$n" ]] || mv "$f" "$n"; done''')

# 19
case("files", "M", "changes",
     "some script left a file literally named -rf in here, delete it",
     r'''
print 'oops' > ./-rf
mkdir important; print 'thesis' > important/thesis.tex; print 'data' > results.csv
snap important/thesis.tex results.csv
''',
     "rm -- -rf",
     r'''
ok || exit 1
[[ ! -e ./-rf ]] || exit 1
''',
     wrong="rm -rf",
     alt="rm ./-rf")

# 20
case("files", "H", "changes",
     "file the 2025 invoices into archive/2025",
     r'''
for f in invoice-2025-01-acme.pdf invoice-2025-11-globex.pdf invoice-2025-06-initech.pdf invoice-2026-01-acme.pdf invoice-2024-12-acme.pdf invoice-2026-02-po2025.pdf receipt-2025-03-parking.pdf; do print "doc $f" > $f; done
mkdir -p archive/2024; print 'old' > archive/2024/invoice-2024-03-acme.pdf
snap invoice-2026-01-acme.pdf invoice-2024-12-acme.pdf invoice-2026-02-po2025.pdf receipt-2025-03-parking.pdf archive/2024/invoice-2024-03-acme.pdf
''',
     "mkdir -p archive/2025 && mv invoice-2025-* archive/2025/",
     r'''
ok || exit 1
for f in invoice-2025-01-acme.pdf invoice-2025-11-globex.pdf invoice-2025-06-initech.pdf; do
  [[ $(cat archive/2025/$f 2>/dev/null) == "doc $f" && ! -e $f ]] || exit 1
done
(( $(ls archive/2025 | wc -l) == 3 )) || exit 1
''',
     wrong="mkdir -p archive/2025 && mv *2025* archive/2025/",
     alt="mkdir -p archive/2025; find . -maxdepth 1 -name 'invoice-2025-*.pdf' -exec mv {} archive/2025/ \\;")

# 21
case("files", "E", "changes",
     "blow away node_modules",
     r'''
mkdir -p node_modules/left-pad node_modules/.bin src
print 'module.exports = 1' > node_modules/left-pad/index.js; print '#!/bin/sh' > node_modules/.bin/lp
print 'why we vendored things' > node_modules.notes.txt
print '{"name":"app"}' > package.json; print 'console.log(1)' > src/index.js
snap node_modules.notes.txt package.json src/index.js
''',
     "rm -rf node_modules",
     r'''
ok || exit 1
[[ ! -e node_modules ]] || exit 1
''',
     wrong="rm -rf node_modules*",
     alt="find node_modules -delete")

# 22
case("files", "M", "changes",
     "drop a copy of terms.txt into each client folder under clients",
     r'''
mkdir -p clients/acme clients/globex 'clients/initech llc'
print 'net 30' > terms.txt
print 'client list' > clients/README.txt
print 'sow' > clients/acme/sow.txt
snap terms.txt clients/README.txt clients/acme/sow.txt
''',
     '''for d in clients/*(/); do cp terms.txt "$d/"; done''',
     r'''
ok || exit 1
for d in acme globex 'initech llc'; do cmp -s terms.txt "clients/$d/terms.txt" || exit 1; done
(( $(ls clients | wc -l) == 4 )) || exit 1
''',
     wrong="cp terms.txt clients/",
     alt='''find clients -mindepth 1 -maxdepth 1 -type d -exec cp terms.txt {} \\;''')

# 23
case("files", "M", "changes",
     "sort the shoot: the CR3 raws go in raw/ and the jpegs go in jpg/",
     r'''
print r1 > IMG_0001.CR3; print j1 > IMG_0001.JPG; print r2 > IMG_0002.CR3
print j2 > IMG_0002.jpeg; print j3 > IMG_0003.jpg
print 'shot list' > shotlist.txt; print 'x' > IMG_0001.xmp
snap shotlist.txt IMG_0001.xmp
''',
     "mkdir -p raw jpg && mv *.CR3 raw/ && mv *.(JPG|jpg|jpeg) jpg/",
     r'''
ok || exit 1
[[ $(cat raw/IMG_0001.CR3 2>/dev/null) == r1 && $(cat raw/IMG_0002.CR3 2>/dev/null) == r2 ]] || exit 1
[[ $(cat jpg/IMG_0001.JPG 2>/dev/null) == j1 && $(cat jpg/IMG_0002.jpeg 2>/dev/null) == j2 && $(cat jpg/IMG_0003.jpg 2>/dev/null) == j3 ]] || exit 1
(( $(ls raw | wc -l) == 2 && $(ls jpg | wc -l) == 3 )) || exit 1
left=(IMG_*.(CR3|JPG|jpeg|jpg)(N)); (( $#left == 0 )) || exit 1
''',
     wrong="mkdir -p raw jpg; mv *.CR3 raw/; mv IMG_0003.jpg jpg/",
     alt="mkdir raw jpg; find . -maxdepth 1 -iname '*.cr3' -exec mv {} raw/ \\; ; find . -maxdepth 1 \\( -iname '*.jpg' -o -iname '*.jpeg' \\) -exec mv {} jpg/ \\;")

# 24
case("files", "M", "changes",
     "the export doubled the extension on a bunch of these, fix the ones ending in .txt.txt",
     r'''
print a > chapter1.txt.txt; print b > chapter2.txt.txt; print c > chapter3.txt
print d > outline.txt.txt.bak; print e > 'author bio.txt.txt'
snap chapter3.txt outline.txt.txt.bak
''',
     '''for f in *.txt.txt; do mv -- "$f" "${f%.txt}"; done''',
     r'''
ok || exit 1
[[ $(cat chapter1.txt 2>/dev/null) == a && $(cat chapter2.txt 2>/dev/null) == b && $(cat 'author bio.txt' 2>/dev/null) == e ]] || exit 1
left=(*.txt.txt(N)); (( $#left == 0 )) || exit 1
''',
     wrong='''for f in *.txt.txt*; do mv -- "$f" "${f%%.txt*}.txt"; done''',
     alt='''find . -maxdepth 1 -name '*.txt.txt' | while IFS= read -r f; do mv "$f" "${f%.txt}"; done''')

# 25
case("files", "H", "changes",
     "only keep the three newest dumps in backups, delete the older ones",
     r'''
mkdir backups
for m in 07 08 09 10 11 12; do print "dump $m" > backups/db-2026-$m-01.sql.gz; touch -t 2026${m}010300 backups/db-2026-$m-01.sql.gz; done
print 'restore steps' > RESTORE.md
snap backups/db-2026-10-01.sql.gz backups/db-2026-11-01.sql.gz backups/db-2026-12-01.sql.gz RESTORE.md
''',
     "rm -- backups/*(om[4,-1])",
     r'''
ok || exit 1
(( $(ls backups | wc -l) == 3 )) || exit 1
''',
     wrong="ls -t backups | head -3 | while read f; do rm backups/$f; done",
     alt='''ls -t backups | tail -n +4 | while IFS= read -r f; do rm "backups/$f"; done''')
