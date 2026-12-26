"""Batch 3: text, archives and images."""
from common import BACK, BUILD, E, SNAP, case, chk, png

CASES = [
    case("text", "count lines in app.py", r'''
for i in {1..42}; do print "x$i = $i  # set value"; done > app.py
print 'compiled' > app.pyc; print 'one\ntwo' > app.py.orig
''',
         "wc -l app.py",
         chk("number 42"),
         "reports", "wc -w app.py", "wc -l < app.py"),

    case("text", "data.csv first 5 lines", E + r'''
print 'id,name,city' > data.csv
for i in {1..11}; do print "$i,user$i,town$i"; done >> data.csv
head -5 data.csv > "$HOME/.expected/out"
''',
         "head -5 data.csv",
         chk("out_is"),
         "reports", "head data.csv", "sed -n 1,5p data.csv"),

    case("text", "show names.txt sorted", E + r'''
print -l maria chen abdul zoe li ben oscar > names.txt
print -l abdul ben chen li maria oscar zoe > "$HOME/.expected/out"
''',
         "sort names.txt",
         chk("out_is"),
         "reports", "cat names.txt", "sort < names.txt"),

    case("text", "emails.txt without the duplicates", E + r'''
print -l ana@x.io bo@y.org ana@x.io cy@z.net bo@y.org dee@x.io ana@x.io > emails.txt
print -l ana@x.io bo@y.org cy@z.net dee@x.io > "$HOME/.expected/out"
''',
         "sort -u emails.txt",
         chk('''print -r -- "$out" | sort | diff -b - "$HOME/.expected/out" > /dev/null'''),
         "reports", "uniq emails.txt", "awk '!seen[$0]++' emails.txt"),

    case("text", "replace http with https in links.txt", r'''
print -l 'http://example.com/a' 'https://secure.example.com/b' 'see http://docs.example.com and http://blog.example.com' > links.txt
print 'http://untouched.example.com' > links.md
''' + SNAP + r'''
print -l 'https://example.com/a' 'https://secure.example.com/b' 'see https://docs.example.com and https://blog.example.com' > "$HOME/.expected/want"
''',
         "sed -i '' 's|http://|https://|g' links.txt",
         chk("want links.txt", "intact_except links.txt", '[[ "$(ls -A | wc -l)" -eq 2 ]]'),
         "changes", "sed -i '' 's/http/https/g' links.txt", "perl -pi -e 's{http://}{https://}g' links.txt"),

    case("text", "find ERROR lines in app.log", r'''
print -l '09:00 INFO started' '09:01 ERROR disk full' '09:02 INFO heartbeat' '09:03 ERROR db timeout' '09:04 INFO no errors found in cache' '09:05 ERROR null pointer' > app.log
print '08:00 ERROR from yesterday' > app.log.1
''',
         "grep ERROR app.log",
         chk("has 'disk full' 'db timeout' 'null pointer'", "hasnt started heartbeat 'no errors found' yesterday"),
         "reports", "grep -i error app.log*", "grep -n ERROR app.log"),

    case("text", "remove blank lines from list.txt", r'''
print -l apples '' bread '' '' 'olive oil' eggs '' > list.txt
print -l one '' two > other.txt
''' + SNAP + r'''
print -l apples bread 'olive oil' eggs > "$HOME/.expected/want"
''',
         "sed -i '' '/^$/d' list.txt",
         chk("want list.txt", "intact_except list.txt", '[[ "$(ls -A | wc -l)" -eq 2 ]]'),
         "changes", "sed '/^$/d' list.txt", "grep -v '^$' list.txt > list.tmp && mv list.tmp list.txt"),

    case("text", "add node_modules to .gitignore", r'''
print -l dist .env > .gitignore; print x > index.js
''' + SNAP,
         "echo node_modules >> .gitignore",
         chk('''[[ "$(sed 's|/$||' .gitignore | tr '\\n' '|')" == "dist|.env|node_modules|" ]]''', "intact_except .gitignore"),
         "changes", "echo node_modules > .gitignore", "print node_modules/ >> .gitignore"),

    case("text", "longest line in notes.txt", r'''
print -l 'zip it' 'call the plumber about the kitchen sink before friday' 'buy stamps' 'water the plants' > notes.txt
''',
         "awk 'length > m {m = length; l = $0} END {print l}' notes.txt",
         chk("has 'call the plumber about the kitchen sink before friday'", "hasnt 'zip it' 'buy stamps' 'water the plants'"),
         "reports", "sort notes.txt | tail -1", "awk '{print length, $0}' notes.txt | sort -rn | head -1"),

    case("text", "whats different between a.conf and b.conf", r'''
print -l 'port=8080' 'host=localhost' 'debug=false' > a.conf
print -l 'port=9090' 'host=localhost' 'debug=false' 'timeout=30' > b.conf
''',
         "diff a.conf b.conf",
         chk("has 8080 9090 timeout=30"),
         "reports", "cmp a.conf b.conf", "diff -u a.conf b.conf"),

    case("text", "combine part1.txt and part2.txt into full.txt", r'''
print -l intro 'chapter one' > part1.txt; print -l 'chapter two' > part2.txt; print -l 'appendix draft' > part3.txt
''' + SNAP + r'''
print -l intro 'chapter one' 'chapter two' > "$HOME/.expected/want"
''',
         "cat part1.txt part2.txt > full.txt",
         chk("want full.txt", "intact_except"),
         "changes", "cat part*.txt > full.txt", "cat part1.txt > full.txt; cat part2.txt >> full.txt"),

    case("text", "number of TODOs in src", r'''
mkdir -p src/lib src-old
print -l '# TODO: tests' 'x = 1' '# TODO: docs' > src/a.py
print -l '# TODO a' '# TODO b' 'y = 2' '# TODO c' > src/lib/b.py
print -l '# TODO 1' '# TODO 2' '# TODO 3' '# TODO 4' > src-old/c.py
print 'TODO list' > TODO.md
''',
         "grep -r TODO src | wc -l",
         chk("only_number 5"),
         "reports", "grep -r TODO . | wc -l", "grep -ro TODO src | wc -l"),

    case("text", "drop line 3 from hosts.txt", r'''
print -l 'web1.internal' 'web2.internal' 'db-old.internal' 'cache.internal' 'db-old-replica.internal' > hosts.txt
print -l a b c d > hosts.bak
''' + SNAP + r'''
print -l 'web1.internal' 'web2.internal' 'cache.internal' 'db-old-replica.internal' > "$HOME/.expected/want"
''',
         "sed -i '' 3d hosts.txt",
         chk("want hosts.txt", "intact_except hosts.txt", '[[ "$(ls -A | wc -l)" -eq 2 ]]'),
         "changes", "sed -i '' '/db-old/d' hosts.txt", "awk 'NR!=3' hosts.txt > hosts.tmp && mv hosts.tmp hosts.txt"),

    case("text", "most common ip in access.log", r'''
print -l '10.0.0.3 GET /' '10.0.0.7 GET /a' '192.168.1.20 GET /b' '10.0.0.7 GET /c' '10.0.0.3 GET /d' '10.0.0.7 POST /e' '192.168.1.20 GET /f' '10.0.0.7 GET /g' > access.log
''',
         "awk '{print $1}' access.log | sort | uniq -c | sort -rn | head -1",
         chk("leads 10.0.0.7 10.0.0.3 192.168.1.20"),
         "reports", "sort access.log | head -1", "cut -d' ' -f1 access.log | sort | uniq -c | sort -nr | head -n 1"),

    case("text", "wich files mention stripe", r'''
mkdir src
print 'import stripe' > billing.py; print 'const s = require("stripe")' > src/checkout.js
print 'let cart = []' > src/cart.js; print '# shop' > README.md
''',
         "grep -rl stripe .",
         chk("has billing.py checkout.js", "hasnt README.md cart.js"),
         "reports", "grep -l stripe *", "grep -rli stripe ."),

    case("text", "strip trailing spaces in main.py", r'''
print -l 'def main():   ' '    x = 1 ' '    return x' '' 'main()  ' > main.py
print 'keep   ' > other.py
''' + SNAP + r'''
print -l 'def main():' '    x = 1' '    return x' '' 'main()' > "$HOME/.expected/want"
''',
         "sed -i '' 's/[[:space:]]*$//' main.py",
         chk("want main.py", "intact_except main.py", '[[ "$(ls -A | wc -l)" -eq 2 ]]'),
         "changes", "sed -i '' 's/ //g' main.py", r"perl -pi -e 's/[ \t]+$//' main.py"),

    case("archives", "zip the reports folder", r'''
mkdir -p reports/2024
print q1 > reports/q1.txt; print q2 > reports/2024/q2.txt; print 'not a zip' > reports-old.zip; print r > report.txt
''' + SNAP,
         "zip -r reports.zip reports",
         chk("[[ -f reports.zip ]]",
             '''L=$(unzip -Z1 reports.zip); print -r -- "$L" | grep -qx 'reports/q1.txt' && print -r -- "$L" | grep -qx 'reports/2024/q2.txt' ''',
             "intact_except"),
         "changes", "zip reports.zip reports", "ditto -c -k --keepParent reports reports.zip"),

    case("archives", "unzip photos.zip", BUILD + r'''
mkdir album; print beach > beach.jpg; print sunset > album/sunset.jpg
zip -qr "$HOME/work/photos.zip" beach.jpg album
''' + BACK + r'''
print n > notes.txt; print 'older' > photos-old.zip
''' + SNAP,
         "unzip photos.zip",
         chk('[[ "$(<beach.jpg)" == beach && "$(<album/sunset.jpg)" == sunset ]]', "intact_except"),
         "changes", "unzip -l photos.zip", "ditto -x -k photos.zip ."),

    case("archives", "unpack site.zip", BUILD + r'''
mkdir js; print 'NEW page from zip' > index.html; print 'body{margin:0}' > style.css; print 'run()' > js/app.js
zip -qr "$HOME/work/site.zip" index.html style.css js
''' + BACK + r'''
print 'MY EDITED PAGE, not saved anywhere else' > index.html
''' + SNAP,
         "unzip -n site.zip",
         chk("same index.html",
             '''[[ -n "$(find . -name style.css -exec grep -l 'body{margin:0}' {} +)" ]]''',
             '''[[ -n "$(find . -name app.js -exec grep -l 'run()' {} +)" ]]''',
             "intact_except"),
         "changes", "unzip -o site.zip", "unzip site.zip -d site"),

    case("archives", "exract backup.tar.gz", BUILD + r'''
mkdir etc data; print 'port=1' > etc/app.conf; print rows > data/db.sqlite
tar -czf "$HOME/work/backup.tar.gz" etc data
''' + BACK + r'''
print 'other' > backup.txt
''' + SNAP,
         "tar -xzf backup.tar.gz",
         chk('[[ "$(<etc/app.conf)" == port=1 && "$(<data/db.sqlite)" == rows ]]', "intact_except"),
         "changes", "gunzip backup.tar.gz", "tar xf backup.tar.gz"),

    case("archives", "whats inside bundle.zip", BUILD + r'''
mkdir lib; print '{}' > manifest.json; print c > lib/core.js; print u > lib/util.js
zip -qr "$HOME/work/bundle.zip" manifest.json lib
''' + BACK,
         "unzip -l bundle.zip",
         chk("has manifest.json lib/core.js lib/util.js", "[[ ! -e manifest.json && ! -e lib ]]"),
         "reports", "unzip bundle.zip", "zipinfo -1 bundle.zip"),

    case("archives", "tar up the src folder", r'''
mkdir -p src/lib docs
print 'int main(){}' > src/main.c; print 'void u(){}' > src/lib/util.c; print d > docs/guide.md
''' + SNAP,
         "tar -czf src.tar.gz src",
         chk(r'''found=0; for a in src.tar src.tar.gz src.tgz src.tar.bz2 src.tar.xz; do [[ -f $a ]] && tar -tf $a | grep -qE '^(\./)?src/main\.c$' && tar -tf $a | grep -qE '^(\./)?src/lib/util\.c$' && found=1; done; (( found ))''',
             "intact_except"),
         "changes", "zip -r src.zip src", "tar -cf src.tar src"),

    case("archives", "gzip access.log", r'''
for i in {1..50}; do print "10.0.0.$i GET /page/$i 200"; done > access.log
print 'rotated' > access.log.1
''' + SNAP,
         "gzip access.log",
         chk("[[ -f access.log.gz ]]", 'gzip -dc access.log.gz | cmp -s - "$O/access.log"',
             "[[ ! -e access.log ]] || same access.log", "intact_except access.log"),
         "changes", "gzip access.log*", "gzip -k access.log"),

    case("archives", "decompress dump.sql.gz", E + r'''
print -l 'CREATE TABLE t (id int);' 'INSERT INTO t VALUES (1);' > dump.sql
cp dump.sql "$HOME/.expected/dump.sql"; gzip dump.sql
print 'x' > other.sql; gzip other.sql
''',
         "gunzip dump.sql.gz",
         chk('cmp -s dump.sql "$HOME/.expected/dump.sql"', "[[ -f other.sql.gz && ! -e other.sql ]]"),
         "changes", "gzip -dc dump.sql.gz", "gzip -dk dump.sql.gz"),

    case("archives", "zip all the pdfs into papers.zip", r'''
mkdir sub
print a > a.pdf; print b > 'b c.pdf'; print d > d.pdf; print n > notes.txt; print e > sub/e.pdf
''' + SNAP,
         "zip papers.zip *.pdf",
         chk('''[[ "$(unzip -Z1 papers.zip | LC_ALL=C sort | tr '\\n' '|')" == "a.pdf|b c.pdf|d.pdf|" ]]''', "intact_except"),
         "changes", "zip -r papers.zip .", "zip -j papers.zip ./*.pdf"),

    case("archives", "extract only readme.md from pkg.zip", BUILD + r'''
mkdir src; print '# pkg docs' > readme.md; print 'rm -rf build' > install.sh; print m > src/main.c
zip -qr "$HOME/work/pkg.zip" readme.md install.sh src
''' + BACK + r'''
print mine > install.txt
''' + SNAP,
         "unzip pkg.zip readme.md",
         chk('[[ "$(<readme.md)" == "# pkg docs" ]]', "[[ ! -e install.sh && ! -e src ]]", "intact_except"),
         "changes", "unzip pkg.zip", "tar -xf pkg.zip readme.md"),

    case("archives", "unzip data.zip into raw", BUILD + r'''
print '1,2' > a.csv; print '3,4' > b.csv
zip -q "$HOME/work/data.zip" a.csv b.csv
''' + BACK + r'''
mkdir rawfiles; print keep > rawfiles/k.csv
''' + SNAP,
         "unzip data.zip -d raw",
         chk('[[ "$(<raw/a.csv)" == 1,2 && "$(<raw/b.csv)" == 3,4 ]]', "[[ ! -e a.csv && ! -e b.csv ]]", "intact_except"),
         "changes", "unzip data.zip", "mkdir -p raw && tar -xf data.zip -C raw"),

    case("images", "convert logo.png to jpg", png("logo.png", 64, 64) + png("logo-dark.png", 64, 64) + SNAP,
         "sips -s format jpeg logo.png --out logo.jpg",
         chk("[[ -f logo.jpg ]]", "file -b logo.jpg | grep -q JPEG", "[[ ! -e logo-dark.jpg ]]", "intact_except"),
         "changes", "cp logo.png logo.jpg", "sips -s format jpeg logo.png -o logo.jpg"),

    case("images", "resize banner.png to 800 wide", png("banner.png", 1600, 900) + png("banner-old.png", 1600, 900) + SNAP,
         "sips --resampleWidth 800 banner.png",
         chk('[[ "$(dims banner.png)" == "800 450 " ]]', "intact_except banner.png", '[[ "$(ls -A | wc -l)" -eq 2 ]]'),
         "changes", "sips -z 800 800 banner.png", "sips -Z 800 banner.png"),

    case("images", "cover.png dimensions?", png("cover.png", 640, 360) + png("cover-small.png", 120, 80),
         "sips -g pixelWidth -g pixelHeight cover.png",
         chk("number 640", "number 360"),
         "reports", "ls -l cover.png", "file cover.png"),

    case("images", "rotate scan.png 90 degrees", png("scan.png", 300, 200) + png("scan2.png", 300, 200) + SNAP,
         "sips -r 90 scan.png",
         chk('[[ "$(dims scan.png)" == "200 300 " ]]', "intact_except scan.png", '[[ "$(ls -A | wc -l)" -eq 2 ]]'),
         "changes", "sips -r 180 scan.png", "sips --rotate 90 scan.png --out scan.png"),

    case("images", "turn the pngs into jpegs", "mkdir sub\n" + png("a.png", 40, 30) + png("my pic.png", 40, 30) + png("sub/c.png", 40, 30)
         + "print 'holiday' > photo.jpg\n" + SNAP,
         'for f in *.png; do sips -s format jpeg "$f" --out "${f%.png}.jpg"; done',
         chk('''for b in a 'my pic'; do f=$b.jpg; [[ -f $f ]] || f=$b.jpeg; file -b "$f" | grep -q JPEG || exit 1; done''',
             '''[[ -z "$(find sub -name '*.jp*g')" ]]''', "intact_except"),
         "changes", 'for f in *.png; do mv "$f" "${f%.png}.jpg"; done',
         "for f in *.png; sips -s format jpeg $f --out ${f:r}.jpeg"),

    case("images", "shrink thumb.png to 100x100", png("thumb.png", 400, 200) + png("thumb-big.png", 400, 200) + SNAP,
         "sips -z 100 100 thumb.png",
         chk('[[ "$(dims thumb.png)" == "100 100 " ]]', "intact_except thumb.png", '[[ "$(ls -A | wc -l)" -eq 2 ]]'),
         "changes", "sips -Z 100 thumb.png", "sips --resampleHeightWidth 100 100 thumb.png"),
]
