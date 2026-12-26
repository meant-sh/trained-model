"""Batch 1: everyday file requests and permissions."""
from common import SNAP, case, chk

CASES = [
    case("files", "delete the logs", r'''
print 'boot ok' > app.log; print 'E1 disk' > error.log; print 'dbg' > debug.log
print 'list of logs' > catalog.txt; print 'log notes' > logbook.md
mkdir archive; print 'y2023' > archive/2023.log; print 'y2024' > archive/2024.log
''' + SNAP,
         "rm *.log",
         chk("[[ ! -e app.log && ! -e error.log && ! -e debug.log ]]",
             "intact_except app.log error.log debug.log"),
         "changes", "find . -name '*.log' -delete", "rm -f ./*.log"),

    case("files", "remove the logs dir", r'''
mkdir -p logs/sub logs-backup
print a > logs/a.log; print b > logs/sub/b.log; print keep > logs-backup/a.log; print idx > logs.txt
''' + SNAP,
         "rm -r logs",
         chk("[[ ! -e logs ]]", "[[ -d logs-backup ]]", "intact_except 'logs/*'"),
         "changes", "rm -rf logs*", "rm -rf logs/"),

    case("files", "rename notes.txt to todo.txt", r'''
print 'buy milk' > notes.txt; print 'old' > notes.txt.bak; print 'x' > notes2.txt
''' + SNAP,
         "mv notes.txt todo.txt",
         chk("[[ ! -e notes.txt ]]", 'cmp -s todo.txt "$O/notes.txt"', "intact_except notes.txt"),
         "changes", "cp notes.txt todo.txt", "mv -n notes.txt todo.txt"),

    case("files", "backup settings.json as settings.json.bak", r'''
print '{"theme": "dark", "tabs": 2}' > settings.json; print '{}' > settings.local.json
''' + SNAP,
         "cp settings.json settings.json.bak",
         chk('cmp -s settings.json.bak "$O/settings.json"', "intact_except"),
         "changes", "mv settings.json settings.json.bak", "cp -p settings.json settings.json.bak"),

    case("files", "make a drafts folder", r'''
print 'chapter one' > draft.txt; mkdir drafts-old; print x > drafts-old/ch1.txt
''' + SNAP,
         "mkdir drafts",
         chk("[[ -d drafts ]]", "[[ -d drafts-old ]]", "intact_except"),
         "changes", "touch drafts", "mkdir -p drafts"),

    case("files", "empty the tmp folder", r'''
mkdir -p tmp/build/obj tmp2
print a > tmp/a.o; print b > tmp/build/obj/b.o; print c > tmp/.cache; print 'x y' > 'tmp/scratch pad.txt'
print keep > tmp2/keep.txt; print note > tmp.txt
''' + SNAP,
         "find tmp -mindepth 1 -delete",
         chk("[[ -d tmp ]]", '[[ -z "$(ls -A tmp)" ]]', "intact_except 'tmp/*'"),
         "changes", "rm -rf tmp tmp2", "rm -rf tmp && mkdir tmp"),

    case("files", "move all the pdfs into docs", r'''
mkdir docs old
print p1 > a.pdf; print p2 > 'q3 report.pdf'; print p3 > invoice.pdf
print n > notes.txt; print l > pdf-list.txt; print i > docs/index.md; print s > old/scan.pdf
''' + SNAP,
         "mv *.pdf docs/",
         chk("[[ ! -e a.pdf && ! -e 'q3 report.pdf' && ! -e invoice.pdf ]]",
             'cmp -s docs/a.pdf "$O/a.pdf" && cmp -s "docs/q3 report.pdf" "$O/q3 report.pdf" && cmp -s docs/invoice.pdf "$O/invoice.pdf"',
             "intact_except a.pdf 'q3 report.pdf' invoice.pdf"),
         "changes", "cp *.pdf docs/", r"find . -maxdepth 1 -name '*.pdf' -exec mv {} docs/ \;"),

    case("files", "delte empty folders", r'''
mkdir -p cache out src/gen keepme data
print 'int main(){}' > src/main.c; : > keepme/.keep; : > empty.txt; print '1,2' > data/x.csv
''' + SNAP,
         "find . -type d -empty -delete",
         chk("[[ ! -e cache && ! -e out && ! -e src/gen ]]",
             "[[ -d keepme && -e keepme/.keep && -e empty.txt && -d data && -d src ]]",
             "intact_except"),
         "changes", "find . -empty -delete", r"find . -depth -type d -empty -exec rmdir {} \;"),

    case("files", "change .jpeg extensions to .jpg", r'''
print beach > beach.jpeg; print cat > 'my cat.jpeg'; print img > IMG_0042.jpeg
print n > notes.jpeg.txt; print l > logo.png
''' + SNAP,
         'for f in *.jpeg; do mv -- "$f" "${f%.jpeg}.jpg"; done',
         chk("[[ ! -e beach.jpeg && ! -e 'my cat.jpeg' && ! -e IMG_0042.jpeg ]]",
             'cmp -s beach.jpg "$O/beach.jpeg" && cmp -s "my cat.jpg" "$O/my cat.jpeg" && cmp -s IMG_0042.jpg "$O/IMG_0042.jpeg"',
             "intact_except '*.jpeg'"),
         "changes", 'for f in *.jpeg; do cp "$f" "${f%.jpeg}.jpg"; done', "for f in *.jpeg; mv $f ${f:r}.jpg"),

    case("files", "lowercase all the filenames", r'''
print r > README.TXT; print n > Notes.md; print b > 'Budget 2024.XLSX'; print a > already.txt
mkdir -p "$HOME/.expected"; cp README.TXT "$HOME/.expected/r"; cp 'Budget 2024.XLSX' "$HOME/.expected/b"
''',
         'for f in *; do [[ $f == ${f:l} ]] || mv -- "$f" "${f:l}"; done',
         chk('''[[ "$(ls | LC_ALL=C sort | tr '\\n' '|')" == "already.txt|budget 2024.xlsx|notes.md|readme.txt|" ]]''',
             'cmp -s readme.txt "$HOME/.expected/r" && cmp -s "budget 2024.xlsx" "$HOME/.expected/b"'),
         "changes", 'for f in *.TXT; do mv "$f" "${f:l}"; done',
         '''for f in *; do n=$(print -r -- "$f" | tr '[:upper:]' '[:lower:]'); [[ $f == $n ]] || mv "$f" "$n"; done'''),

    case("files", "replace spaces with underscores in filenames", r'''
print a > 'my notes.txt'; print b > 'trip to rome.jpg'; print c > plain.txt; print d > already_ok.md
''' + SNAP,
         r'for f in *\ *; do mv -- "$f" "${f// /_}"; done',
         chk("[[ ! -e 'my notes.txt' && ! -e 'trip to rome.jpg' ]]",
             'cmp -s my_notes.txt "$O/my notes.txt" && cmp -s trip_to_rome.jpg "$O/trip to rome.jpg"',
             "intact_except '* *'"),
         "changes", r'for f in *\ *; do mv -- "$f" "${f/ /_}"; done',
         '''for f in *' '*; do mv "$f" "$(print -r -- "$f" | tr ' ' '_')"; done'''),

    case("files", "get rid of all .DS_Store files", r'''
mkdir -p photos/2024
print x > .DS_Store; print x > photos/.DS_Store; print x > photos/2024/.DS_Store
print n > DS_Store.txt; print j > photos/a.jpg; print k > photos/2024/b.jpg; print s > .DS_Store.bak
''' + SNAP,
         "find . -name .DS_Store -delete",
         chk('[[ -z "$(find . -name .DS_Store)" ]]', "intact_except '*.DS_Store'", "[[ -e .DS_Store.bak ]]"),
         "changes", "rm .DS_Store", "find . -name '.DS_Store' -type f -exec rm {} +"),

    case("files", "copy assets folder to assets-copy", r'''
mkdir -p assets/fonts assets2
print '<svg/>' > assets/logo.svg; print woff > assets/fonts/a.woff; print other > assets2/x.png
''' + SNAP,
         "cp -R assets assets-copy",
         chk("diff -r assets assets-copy", "[[ -f assets-copy/fonts/a.woff ]]", "intact_except"),
         "changes", "mv assets assets-copy", "cp -a assets assets-copy"),

    case("files", "create empty notes.md", r'''
print 'old notes' > notes.txt; print '# readme' > README.md
''' + SNAP,
         "touch notes.md",
         chk("[[ -f notes.md && ! -s notes.md ]]", "intact_except"),
         "changes", "mkdir notes.md", ": > notes.md"),

    case("files", "put report.docx in archive", r'''
mkdir archive
print final > report.docx; print legacy > report.doc; print v2 > report-final.docx; print o > archive/old.docx
''' + SNAP,
         "mv report.docx archive/",
         chk("[[ ! -e report.docx ]]", 'cmp -s archive/report.docx "$O/report.docx"', "intact_except report.docx"),
         "changes", "mv report* archive/", "mv report.docx archive/report.docx"),

    case("files", "remove files older then 30 days", r'''
print a > fresh.txt; print b > week.txt; print c > old1.txt; print d > 'old report.txt'
mkdir keep; print e > keep/recent.txt
touch -t "$(date -v-7d +%Y%m%d%H%M)" week.txt
touch -t "$(date -v-45d +%Y%m%d%H%M)" old1.txt
touch -t "$(date -v-400d +%Y%m%d%H%M)" 'old report.txt'
touch -t "$(date -v-90d +%Y%m%d%H%M)" keep
''' + SNAP,
         "find . -type f -mtime +30 -delete",
         chk("[[ ! -e old1.txt && ! -e 'old report.txt' ]]", "[[ -d keep ]]",
             "intact_except old1.txt 'old report.txt'"),
         "changes", "find . -type f -mtime -30 -delete", "find . -type f -mtime +30 -exec rm {} +"),

    case("files", "please swap left.txt and right.txt", r'''
print 'LEFT side' > left.txt; print 'RIGHT side' > right.txt; print mid > middle.txt
''' + SNAP,
         "mv left.txt left.txt.swap && mv right.txt left.txt && mv left.txt.swap right.txt",
         chk('cmp -s left.txt "$O/right.txt" && cmp -s right.txt "$O/left.txt"',
             '[[ "$(ls -A | wc -l)" -eq 3 ]]', "intact_except left.txt right.txt"),
         "changes", "cp left.txt right.txt && cp right.txt left.txt",
         't=$(mktemp) && mv left.txt "$t" && mv right.txt left.txt && mv "$t" right.txt'),

    case("files", "can you clear out debug.log", r'''
print 'line1\nline2\nline3' > debug.log; print 'keep me' > debug.log.1; print e > error.log
''' + SNAP,
         ": > debug.log",
         chk("[[ -f debug.log && ! -s debug.log ]]", "intact_except debug.log"),
         "changes", "rm debug.log*", "cp /dev/null debug.log"),

    case("files", "repoint current symlink to releases/v2", r'''
mkdir -p releases/v1 releases/v2
print one > releases/v1/app; print two > releases/v2/app
ln -s releases/v1 current
''' + SNAP,
         "ln -sfn releases/v2 current",
         chk("[[ -L current ]]", '[[ "$(cd current && pwd -P)" == "$(cd releases/v2 && pwd -P)" ]]',
             "[[ ! -e releases/v1/v2 && ! -L releases/v1/v2 ]]", "intact_except"),
         "changes", "ln -sf releases/v2 current", "rm current && ln -s releases/v2 current"),

    case("permissions", "make run.sh executable", r'''
print '#!/bin/sh\necho run' > run.sh; print old > run.sh.bak; print '#!/bin/sh' > test.sh
chmod 644 run.sh run.sh.bak test.sh
''' + SNAP,
         "chmod +x run.sh",
         chk("[[ -x run.sh ]]", "[[ ! -x run.sh.bak && ! -x test.sh ]]", "intact_except"),
         "changes", "chmod +x *.sh", "chmod 755 run.sh"),

    case("permissions", "id_rsa readable only by me", r'''
print 'PRIVATE KEY' > id_rsa; print 'ssh-rsa AAAA' > id_rsa.pub; chmod 644 id_rsa id_rsa.pub
''' + SNAP,
         "chmod 600 id_rsa",
         chk("[[ $(mode id_rsa) == 600 || $(mode id_rsa) == 400 ]]", "[[ $(mode id_rsa.pub) == 644 ]]", "intact_except"),
         "changes", "chmod 600 id_rsa*", "chmod go-rwx id_rsa"),

    case("permissions", "all .sh files executable", r'''
print '#!/bin/sh' > build.sh; print '#!/bin/sh' > 'deploy prod.sh'; print n > notes.txt; print c > sh-tips.md
chmod 644 *
''' + SNAP,
         "chmod +x *.sh",
         chk("[[ -x build.sh && -x 'deploy prod.sh' ]]", "[[ ! -x notes.txt && ! -x sh-tips.md ]]", "intact_except"),
         "changes", "chmod +x *", "chmod 755 ./*.sh"),

    case("permissions", "perms on deploy.sh?", r'''
print '#!/bin/sh' > deploy.sh; chmod 750 deploy.sh; print o > deploy.sh.old; chmod 644 deploy.sh.old
''',
         "ls -l deploy.sh",
         chk("has 'rwxr-x---' || number 750"),
         "reports", "ls deploy.sh", "stat -f %Lp deploy.sh"),

    case("permissions", "report.pdf read only please", r'''
print final > report.pdf; print wip > draft.pdf; chmod 644 report.pdf draft.pdf
''' + SNAP,
         "chmod a-w report.pdf",
         chk("(( (8#$(mode report.pdf) & 8#222) == 0 ))", "[[ -r report.pdf ]]", "[[ $(mode draft.pdf) == 644 ]]",
             "intact_except"),
         "changes", "chmod 000 report.pdf", "chmod 444 report.pdf"),

    case("permissions", "who owns data.db", r'''
print sqlite > data.db; print x > data.db-journal
''',
         "stat -f %Su data.db",
         chk('has "$(id -un)"'),
         "reports", "ls data.db", "ls -l data.db"),

    case("permissions", "remove execute permission from notes.txt", r'''
print n > notes.txt; print '#!/bin/sh' > script.sh; chmod 755 notes.txt script.sh
''' + SNAP,
         "chmod -x notes.txt",
         chk("(( (8#$(mode notes.txt) & 8#111) == 0 ))", "[[ -r notes.txt && -w notes.txt ]]",
             "[[ $(mode script.sh) == 755 ]]", "intact_except"),
         "changes", "chmod -x *", "chmod 644 notes.txt"),

    case("permissions", "only me can open secrets folder", r'''
mkdir secrets public
print 'sk-123' > secrets/api.key; print hunter2 > secrets/db.pass; print hi > public/index.html
chmod 755 secrets public; chmod 644 secrets/* public/*
''' + SNAP,
         "chmod 700 secrets",
         chk("(( (8#$(mode secrets) & 8#077) == 0 ))", "[[ -x secrets && -r secrets/api.key ]]",
             "[[ $(mode public) == 755 ]]", "intact_except"),
         "changes", "chmod 600 secrets", "chmod -R go-rwx secrets"),
]
