"""Batch 3: modified since, changed after another file, comparing folders and files, duplicates."""

from lib import C

# 52
C("modified-since", "medium", "files changed since March 1st 2026",
  r'''
for f in plan.md src/app.py src/old.py docs/spec.txt "docs/meeting 03.txt"; do tx "$f" "x"; done
touch -t 202603150900 plan.md
touch -t 202604021200 src/app.py
touch -t 202512011200 src/old.py
touch -t 202602281800 docs/spec.txt
touch -t 202603011030 "docs/meeting 03.txt"
''',
  "find . -type f -newermt '2026-03-01'",
  "has plan.md && has app.py && has 'meeting 03.txt' && hasnt old.py && hasnt spec.txt",
  "find . -type f ! -newermt '2026-03-01'",
  "find . -newermt '2026-03-01 00:00:00' -type f -print")

# 53
C("modified-since", "medium", "what files I did change in the last week",
  r'''
for f in report.docx src/main.rs src/lib.rs notes/todo.txt notes/archive.txt; do tx "$f" "x"; done
touch -t $(ago 2d) report.docx
touch -t $(ago 5d) src/main.rs
touch -t $(ago 20d) src/lib.rs
touch -t $(ago 3d) notes/todo.txt
touch -t $(ago 90d) notes/archive.txt
''',
  "find . -type f -mtime -7",
  "has report.docx && has main.rs && has todo.txt && hasnt lib.rs && hasnt archive.txt",
  "find . -type f -mtime +7",
  "print -l **/*(.m-7)")

# 54
C("modified-since", "medium", "files that haven't been touched in over a year",
  r'''
for f in thesis.tex old/cv-2019.doc old/taxes/return.pdf current/plan.md current/budget.csv; do tx "$f" "x"; done
touch -t $(ago 30d) thesis.tex
touch -t $(ago 3y) old/cv-2019.doc
touch -t $(ago 400d) old/taxes/return.pdf
touch -t $(ago 200d) current/plan.md
touch -t $(ago 10d) current/budget.csv
''',
  "find . -type f -mtime +365",
  "has cv-2019.doc && has return.pdf && hasnt thesis.tex && hasnt plan.md && hasnt budget.csv",
  "find . -type f -mtime -365",
  "print -l **/*(.m+365)")

# 55
C("modified-since", "easy", "what files were modified today",
  r'''
for f in today.log work/draft.txt work/old-draft.txt last-week.log; do tx "$f" "x"; done
touch -t $(ago 3d) work/old-draft.txt
touch -t $(ago 10d) last-week.log
''',
  'find . -type f -newermt "$(date +%Y-%m-%d)"',
  "has today.log && has work/draft.txt && hasnt old-draft.txt && hasnt last-week.log",
  "find . -type f -mtime +1",
  "find . -type f -mtime -1")

# 56
C("modified-since", "medium", "anything modified in the last 30 minutes?",
  r'''
for f in output.csv cache/session.json cache/stale.json build.log; do tx "$f" "x"; done
touch -t $(ago 3H) cache/stale.json
touch -t $(ago 2d) build.log
''',
  "find . -type f -mmin -30",
  "has output.csv && has session.json && hasnt stale.json && hasnt build.log",
  "find . -type f -mtime -30",
  "print -l **/*(.mm-30)")

# 57
C("modified-since", "medium", "Which files in here were last modified before 2025?",
  r'''
for f in contract.pdf scans/id.png scans/passport.png letters/2026-offer.txt letters/reply.txt; do tx "$f" "x"; done
touch -t 202311051200 contract.pdf
touch -t 202412312359 scans/id.png
touch -t 202501010001 scans/passport.png
touch -t 202602020800 letters/2026-offer.txt
touch -t 202208150800 letters/reply.txt
''',
  "find . -type f ! -newermt '2025-01-01'",
  "has contract.pdf && has id.png && has reply.txt && hasnt passport.png && hasnt 2026-offer.txt",
  "find . -type f -newermt '2025-01-01'",
  "find . -type f -exec stat -f '%Sm %N' -t %Y {} + | awk '$1 < 2025'")

# 58
C("modified-since", "hard", "show only the files modified during 2025",
  r'''
for f in jan.txt summer/july.txt summer/aug.txt newyear.txt eve.txt "summer/late dec.txt"; do tx "$f" "x"; done
touch -t 202501150900 jan.txt
touch -t 202507040900 summer/july.txt
touch -t 202408200900 summer/aug.txt
touch -t 202601010900 newyear.txt
touch -t 202412312300 eve.txt
touch -t 202512301200 "summer/late dec.txt"
''',
  "find . -type f -newermt '2025-01-01' ! -newermt '2026-01-01'",
  "has jan.txt && has july.txt && has 'late dec.txt' && hasnt aug.txt && hasnt newyear.txt && hasnt eve.txt",
  "find . -type f -newermt '2025-01-01'",
  "find . -type f -exec stat -f '%Sm %N' -t %Y {} + | grep '^2025 '")

# 59
C("modified-since", "medium", "how many files under src changed in the past 14 days",
  r'''
for f in src/a.go src/b.go src/pkg/c.go src/pkg/d.go src/pkg/deep/e.go README.md Makefile; do tx "$f" "x"; done
touch -t $(ago 1d) src/a.go
touch -t $(ago 6d) src/pkg/c.go
touch -t $(ago 12d) src/pkg/deep/e.go
touch -t $(ago 40d) src/b.go
touch -t $(ago 100d) src/pkg/d.go
touch -t $(ago 2d) README.md
touch -t $(ago 3d) Makefile
''',
  "find src -type f -mtime -14 | wc -l",
  "num 3",
  "find . -type f -mtime -14 | wc -l",
  "print -l src/**/*(.m-14) | wc -l")

# 60
C("modified-since", "hard", "text files that were last modified in March 2026",
  r'''
for f in minutes.txt notes/ideas.txt notes/feb.txt notes/april.txt notes/march.md pics/march.jpg; do tx "$f" "x"; done
touch -t 202603051000 minutes.txt
touch -t 202603312200 notes/ideas.txt
touch -t 202602271000 notes/feb.txt
touch -t 202604011000 notes/april.txt
touch -t 202603101000 notes/march.md
touch -t 202603111000 pics/march.jpg
''',
  "find . -name '*.txt' -newermt '2026-03-01' ! -newermt '2026-04-01'",
  "has minutes.txt && has ideas.txt && hasnt feb.txt && hasnt april.txt && hasnt march.md && hasnt march.jpg",
  "find . -type f -newermt '2026-03-01' ! -newermt '2026-04-01'",
  "find . -name '*.txt' -exec stat -f '%Sm %N' -t %Y-%m {} + | grep '^2026-03 '")

# 61
C("newer-than", "easy", "what's been modified since build.stamp was written",
  r'''
for f in build.stamp src/main.c src/util.c include/util.h docs/notes.txt; do tx "$f" "x"; done
touch -t 202605101200 build.stamp
touch -t 202605111000 src/main.c
touch -t 202605091000 src/util.c
touch -t 202605121500 include/util.h
touch -t 202604010000 docs/notes.txt
''',
  "find . -type f -newer build.stamp",
  "has main.c && has util.h && hasnt util.c && hasnt notes.txt",
  "find . -type f ! -newer build.stamp",
  "print -l **/*(.e:'[[ $REPLY -nt build.stamp ]]':)")

# 62
C("newer-than", "medium", "which .c files in src are newer than bin/app",
  r'''
for f in bin/app src/main.c src/util.c src/net/sock.c src/util.h test.c; do tx "$f" "x"; done
touch -t 202605101200 bin/app
touch -t 202605111000 src/main.c
touch -t 202605090000 src/util.c
touch -t 202605120000 src/net/sock.c
touch -t 202605130000 src/util.h
touch -t 202605140000 test.c
''',
  "find src -name '*.c' -newer bin/app",
  "has main.c && has sock.c && hasnt util.c && hasnt util.h && hasnt test.c",
  "find src -newer bin/app",
  'for f in src/**/*.c; do [[ $f -nt bin/app ]] && echo $f; done')

# 63
C("newer-than", "medium", "list the photos in import that are older than marker.txt",
  r'''
for f in marker.txt import/IMG_1001.jpg import/IMG_1002.jpg import/IMG_1003.jpg "import/card 2/IMG_2001.jpg" "import/card 2/IMG_2002.jpg" old-outside.jpg; do tx "$f" "x"; done
touch -t 202606011200 marker.txt
touch -t 202605301000 import/IMG_1001.jpg
touch -t 202606021000 import/IMG_1002.jpg
touch -t 202606031000 import/IMG_1003.jpg
touch -t 202605281000 "import/card 2/IMG_2001.jpg"
touch -t 202606051000 "import/card 2/IMG_2002.jpg"
touch -t 202601011000 old-outside.jpg
''',
  "find import -type f ! -newer marker.txt",
  "has IMG_1001 && has IMG_2001 && hasnt IMG_1002 && hasnt IMG_1003 && hasnt IMG_2002 && hasnt old-outside",
  "find import -type f -newer marker.txt",
  'for f in import/**/*.jpg; do [[ $f -ot marker.txt ]] && echo $f; done')

# 64
C("newer-than", "easy", "is Makefile newer than build/out.bin? yes or no",
  r'''
for f in Makefile build/out.bin build/out.map; do tx "$f" "x"; done
touch -t 202605021000 Makefile
touch -t 202605011000 build/out.bin
touch -t 202605031000 build/out.map
''',
  "[[ Makefile -nt build/out.bin ]] && echo yes || echo no",
  "yes",
  "[[ build/out.bin -nt Makefile ]] && echo yes || echo no",
  '[ "$(stat -f %m Makefile)" -gt "$(stat -f %m build/out.bin)" ] && echo yes || echo no')

# 65
C("compare-folders", "easy", "what files are in only one of old and new",
  r'''
tx old/index.html "<html>"
tx old/style.css "body{}"
tx old/legacy.cfg "legacy"
tx new/index.html "<html>"
tx new/style.css "body{}"
tx new/feature.md "feature"
''',
  "diff -rq old new",
  "has legacy.cfg && has feature.md && hasnt index.html && hasnt style.css",
  "comm -12 <(ls old) <(ls new)",
  "comm -3 <(ls old) <(ls new)")

# 66
C("compare-folders", "hard", "Going by name only, which files exist in just one of v1 and v2? I don't care whether the contents differ.",
  r'''
tx v1/app.py "print(1)"
tx v1/util.py "pass"
tx v1/old_api.py "old"
tx v2/app.py "print(2)"
tx v2/util.py "pass"
tx v2/new_api.py "new"
''',
  "comm -3 <(ls v1) <(ls v2)",
  "has old_api.py && has new_api.py && hasnt app.py && hasnt util.py",
  "diff -rq v1 v2",
  "diff <(ls v1) <(ls v2)")

# 67
C("compare-folders", "medium", "which files of originals are not present in backup",
  r'''
for i in 01 02 03 04 05; do tx originals/IMG_$i.jpg "img $i"; done
for i in 01 02 04 99; do tx backup/IMG_$i.jpg "img $i"; done
''',
  "comm -23 <(ls originals) <(ls backup)",
  "has IMG_03 && has IMG_05 && hasnt IMG_01 && hasnt IMG_02 && hasnt IMG_04 && hasnt IMG_99",
  "comm -13 <(ls originals) <(ls backup)",
  "diff -rq originals backup | grep '^Only in originals'")

# 68
C("compare-folders", "medium", "are the site and site-copy folders identical all the way down? yes or no",
  r'''
tx site/index.html "<html>home</html>"
tx site/css/main.css "body { color: black; }"
tx site/js/app.js "init();"
tx site-copy/index.html "<html>home</html>"
tx site-copy/css/main.css "body { color: navy; }"
tx site-copy/js/app.js "init();"
''',
  "diff -rq site site-copy > /dev/null && echo yes || echo no",
  "no",
  "diff -q site site-copy > /dev/null && echo yes || echo no",
  "diff -r site site-copy > /dev/null 2>&1 && echo yes || echo no")

# 69
C("compare-folders", "medium", "which files differ between release-1.0 and release-1.1",
  r'''
tx release-1.0/config.yml "port: 80"
tx release-1.0/app.conf "workers = 2"
tx release-1.0/README "readme"
tx release-1.0/schema.sql "create table a (id int);"
tx release-1.1/config.yml "port: 80"
tx release-1.1/app.conf "workers = 8"
tx release-1.1/README "readme"
tx release-1.1/schema.sql "create table a (id bigint);"
''',
  "diff -rq release-1.0 release-1.1",
  "has app.conf && has schema.sql && hasnt config.yml && hasnt README",
  "comm -3 <(ls release-1.0) <(ls release-1.1)",
  'for f in release-1.0/*; do cmp -s "$f" "release-1.1/${f:t}" || echo "${f:t}"; done')

# 70
C("compare-folders", "hard", "compare the trees projA and projB and tell me every file that is in one but not in the other, at any depth",
  r'''
for p in projA projB; do
  tx $p/src/main.js "main"
  tx $p/src/util/shared.js "shared"
  tx $p/docs/readme.md "readme"
done
tx projA/src/index.js "index A"
tx projB/src/index.js "index B"
tx projA/src/util/legacy.js "legacy"
tx projB/docs/migrating.md "migrating"
''',
  "diff -rq projA projB | grep '^Only in'",
  "has legacy.js && has migrating.md && hasnt main.js && hasnt shared.js && hasnt readme.md",
  "comm -3 <(ls projA) <(ls projB)",
  "diff <(cd projA && find . -type f | sort) <(cd projB && find . -type f | sort)")

# 71
C("identical", "easy", "are report.pdf and report-copy.pdf exactly the same? answer yes or no",
  r'''
tx report.pdf "%PDF-1.7 annual report 2025 final"
tx report-copy.pdf "%PDF-1.7 annual report 2025 final"
tx report-old.pdf "%PDF-1.7 annual report 2025 draft"
''',
  "cmp -s report.pdf report-copy.pdf && echo yes || echo no",
  "yes",
  "cmp -s report.pdf report-old.pdf && echo yes || echo no",
  "diff -q report.pdf report-copy.pdf > /dev/null && echo yes || echo no")

# 72
C("identical", "easy", "do notes.txt and notes (1).txt differ at all",
  r'''
printf 'buy milk\ncall dana\n' > notes.txt
printf 'buy milk\ncall dave\n' > "notes (1).txt"
printf 'buy milk\ncall dana\n' > notes-old.txt
''',
  "cmp notes.txt 'notes (1).txt'",
  "{ re 'differ|yes|not (the )?(same|identical|equal)' || re '^[<>] '; } && nore '^(same|identical|no)$'",
  "[[ $(stat -f %z notes.txt) -eq $(stat -f %z 'notes (1).txt') ]] && echo same || echo different sizes",
  'diff -q notes.txt "notes (1).txt"')

# 73
C("identical", "medium", "check backup.tar against the checksum saved in backup.tar.sha256",
  r'''
mk backup.tar 30000
print -r -- "payload" >> backup.tar
shasum -a 256 backup.tar > backup.tar.sha256
mk backup-old.tar 30000
''',
  "shasum -a 256 -c backup.tar.sha256",
  "re '(^|[^a-z])(ok|yes|match|matches|valid|same|identical)([^a-z]|$)' && nore 'fail|mismatch|differ'",
  "shasum -a 256 backup.tar",
  '[[ "$(shasum -a 256 backup.tar)" == "$(cat backup.tar.sha256)" ]] && echo OK || echo FAILED')

# 74
C("identical", "medium", "at what line do config.prod.yml and config.staging.yml first differ",
  r'''
for i in {1..15}; do print "key$i: value$i"; done > config.prod.yml
for i in {1..15}; do
  if [[ $i == 7 || $i == 12 ]]; then print "key$i: other$i"; else print "key$i: value$i"; fi
done > config.staging.yml
cp config.prod.yml config.dev.yml
''',
  "cmp config.prod.yml config.staging.yml",
  "num 7",
  "diff -q config.prod.yml config.staging.yml",
  "diff config.prod.yml config.staging.yml | head -1")

# 75
C("duplicates", "hard", "find duplicate files in here, by content not by name",
  r'''
tx a/report.txt "quarterly numbers v1"
tx b/summary.txt "quarterly numbers v1"
tx "pics/IMG 1.jpg" "JFIF sunset over the bay"
tx backup/photo.jpg "JFIF sunset over the bay"
tx readme.md "unique readme"
tx a/notes.txt "unique notes"
tx x1.dat "AAAA"
tx x2.dat "BBBB"
tx a/config.ini "mode=a"
tx b/config.ini "mode=b"
''',
  r'''find . -type f -exec md5 -r {} + | awk '{c[$1]++; f[$1] = f[$1] $0 "\n"} END {for (h in c) if (c[h] > 1) printf "%s", f[h]}' ''',
  "has report.txt && has summary.txt && has 'IMG 1.jpg' && has photo.jpg && hasnt readme.md && hasnt notes.txt && hasnt x1.dat && hasnt x2.dat && hasnt config.ini",
  "find . -type f | awk -F/ '{print $NF}' | sort | uniq -d",
  "find . -type f -exec shasum {} + | sort | awk '{if ($1 == last) {if (!shown) print prev; print; shown = 1} else shown = 0; last = $1; prev = $0}'")

# 76
C("duplicates", "hard", "which jpgs under photos are duplicates of each other (same content)?",
  r'''
tx photos/2025/beach.jpg "JFIF beach at noon"
tx "photos/2025/beach (1).jpg" "JFIF beach at noon"
tx photos/phone/DSC_0042.jpg "JFIF beach at noon"
tx photos/2025/hills.jpg "JFIF hills at dusk"
tx photos/phone/DSC_0043.jpg "JFIF city at night"
tx photos/2025/beach.png "JFIF beach at noon"
tx photos/2026/hills.jpg "JFIF hills, reprocessed"
''',
  r'''find photos -name '*.jpg' -exec md5 -r {} + | awk '{c[$1]++; f[$1] = f[$1] $0 "\n"} END {for (h in c) if (c[h] > 1) printf "%s", f[h]}' ''',
  "has beach.jpg && has 'beach (1).jpg' && has DSC_0042.jpg && hasnt hills.jpg && hasnt DSC_0043.jpg && hasnt beach.png",
  r'''find photos -type f -exec md5 -r {} + | awk '{c[$1]++; f[$1] = f[$1] $0 "\n"} END {for (h in c) if (c[h] > 1) printf "%s", f[h]}' ''',
  "find photos -name '*.jpg' -exec shasum {} + | sort | awk '{if ($1 == last) {if (!shown) print prev; print; shown = 1} else shown = 0; last = $1; prev = $0}'")

# 77
C("duplicates", "hard", "is there another copy of invoice-0412.pdf somewhere under here? same bytes, the name may be different",
  r'''
tx invoice-0412.pdf "INVOICE 0412 total 1,280.00 EUR"
tx Downloads/scan_final.pdf "INVOICE 0412 total 1,280.00 EUR"
tx archive/invoice-0412.pdf "INVOICE 0412 total 1,280.00 USD"
tx invoice-0413.pdf "INVOICE 0413 total 1,960.00 EUR"
tx Downloads/readme.txt "nothing"
''',
  r"find . -type f ! -path ./invoice-0412.pdf -exec cmp -s {} invoice-0412.pdf \; -print",
  "has scan_final.pdf && hasnt archive/invoice-0412.pdf && hasnt invoice-0413.pdf && hasnt readme.txt",
  "find . -name 'invoice-0412*'",
  'find . -type f -exec md5 -r {} + | grep "^$(md5 -q invoice-0412.pdf)"')
