"""Batch 3: archives and permissions."""
from lib import case, keep, num, KEPT, R

# ---------------------------------------------------------------- archives

case("archive", "zip up teh report folder into report.zip",
     r'''mkdir -p report/sub reports
printf 'a\n' > report/a.txt
printf 'b\n' > report/sub/b.txt
printf 'c\n' > reports/c.txt
''' + keep("report/a.txt", "report/sub/b.txt", "reports/c.txt"),
     "zip -r report.zip report",
     KEPT + r'''l=$(zipinfo -1 report.zip) && print -r -- "$l" | grep -qx 'report/a.txt' && print -r -- "$l" | grep -qx 'report/sub/b.txt' && ! print -r -- "$l" | grep -q '^reports/' ''',
     "changes",
     "zip report.zip report",
     "zip -qr report.zip report/")

case("archive", "need myapp zipped as myapp.zip, the tests folder shouldnt be in the zip",
     r'''mkdir -p myapp/src myapp/tests/unit myapp/docs
printf 'm\n' > myapp/src/main.py
printf 'h\n' > myapp/src/tests_helper.py
printf 'd\n' > myapp/docs/tests.md
printf 't\n' > myapp/tests/test_main.py
printf 'u\n' > myapp/tests/unit/test_x.py
''' + keep("myapp/tests/test_main.py", "myapp/tests/unit/test_x.py", "myapp/src/main.py"),
     "zip -r myapp.zip myapp -x 'myapp/tests/*'",
     KEPT + r'''l=$(zipinfo -1 myapp.zip) || exit 1
for f in myapp/src/main.py myapp/src/tests_helper.py myapp/docs/tests.md; do print -r -- "$l" | grep -qx "$f" || exit 1; done
! print -r -- "$l" | grep -q '^myapp/tests/.' ''',
     "changes",
     "zip -r myapp.zip myapp -x '*tests*'",
     "zip -qr myapp.zip myapp --exclude 'myapp/tests/*'")

case("archive", "whats inside backup.tar.gz? dont extract it",
     r'''mkdir -p backup/img
printf 's\n' > backup/db.sql
printf 'p\n' > backup/img/logo.png
tar -czf backup.tar.gz backup && rm -r backup
printf 'x\n' > unrelated.txt
''',
     "tar -tzf backup.tar.gz",
     R + r'''has backup/db.sql && has backup/img/logo.png && [ ! -e backup ] && hasnt unrelated.txt''',
     "reports",
     "tar -xzf backup.tar.gz",
     "tar tvf backup.tar.gz")

case("archive", "unpack site.tar.gz into a folder called site-old",
     r'''mkdir -p t/css
printf 'old home\n' > t/index.html
printf 'body{}\n' > t/css/main.css
(cd t && tar -czf ../site.tar.gz index.html css) && rm -r t
printf 'current home\n' > index.html
''' + keep("index.html", "site.tar.gz"),
     "mkdir -p site-old && tar -xzf site.tar.gz -C site-old",
     KEPT + r'''[ "$(cat site-old/index.html)" = 'old home' ] && [ "$(cat site-old/css/main.css)" = 'body{}' ] && [ ! -e css ]''',
     "changes",
     "tar -xzf site.tar.gz",
     "mkdir site-old; tar xf site.tar.gz --directory site-old")

case("archive", "pull just config/app.ini out of release.zip, nothing else",
     r'''mkdir -p config bin
printf 'port=8080\n' > config/app.ini
printf 'host=db\n' > config/db.ini
printf 'read me\n' > README.txt
printf 'run\n' > bin/run.sh
zip -qr release.zip config README.txt bin && rm -r config bin README.txt
''' + keep("release.zip"),
     "unzip release.zip config/app.ini",
     KEPT + r'''[ "$(cat config/app.ini)" = 'port=8080' ] && [ ! -e README.txt ] && [ ! -e config/db.ini ] && [ ! -e bin ]''',
     "changes",
     "unzip release.zip",
     "tar -xf release.zip config/app.ini")

case("archive", "Could you please create a gzipped tarball of the src folder for me, named src-2024-06-01.tar.gz? Thank you!",
     r'''mkdir -p src/lib srcs
printf 'int main;\n' > src/main.c
printf 'u\n' > src/lib/util.c
printf 'z\n' > srcs/z.c
''' + keep("src/main.c", "src/lib/util.c", "srcs/z.c"),
     "tar -czf src-2024-06-01.tar.gz src",
     KEPT + r'''gzip -t src-2024-06-01.tar.gz 2>/dev/null || exit 1
l=$(tar -tzf src-2024-06-01.tar.gz) && print -r -- "$l" | grep -q 'src/main.c$' && print -r -- "$l" | grep -q 'src/lib/util.c$' && ! print -r -- "$l" | grep -q 'srcs/' ''',
     "changes",
     "tar -cf src-2024-06-01.tar.gz src",
     "tar czvf src-2024-06-01.tar.gz src/")

case("archive", "compress every .log file in logs separately with gzip but keep the originals too",
     r'''mkdir logs
printf 'aaaa\n' > logs/a.log
printf 'bbbb\n' > 'logs/b c.log'
printf 'n\n' > logs/notes.txt
''' + keep("logs/a.log", "logs/b c.log", "logs/notes.txt"),
     "gzip -k logs/*.log",
     KEPT + r'''gzip -dc logs/a.log.gz | cmp -s - logs/a.log && gzip -dc 'logs/b c.log.gz' | cmp -s - 'logs/b c.log' && [ ! -e logs/notes.txt.gz ]''',
     "changes",
     "gzip logs/*.log",
     r'''for f in logs/*.log; do gzip -c "$f" > "$f.gz"; done''')

case("archive", "add changelog.md to the docs.zip that already exists, without rebuilding the whole thing",
     r'''printf 'g\n' > guide.md
printf 'f\n' > faq.md
zip -q docs.zip guide.md faq.md && rm guide.md faq.md
printf 'v2 notes\n' > changelog.md
printf 'x\n' > changelog-old.md
''' + keep("changelog.md", "changelog-old.md"),
     "zip docs.zip changelog.md",
     KEPT + r'''[ "$(zipinfo -1 docs.zip | sort | tr '\n' ' ')" = 'changelog.md faq.md guide.md ' ] && [ "$(unzip -p docs.zip changelog.md)" = 'v2 notes' ]''',
     "changes",
     "zip new.zip changelog.md",
     "zip -u docs.zip changelog.md")

case("archive", "tar up the project dir as project.tgz but skip node_modules and the .git folder",
     r'''mkdir -p project/src project/node_modules/lodash project/.git/objects
printf 'a\n' > project/src/app.js
printf 'node_modules\n' > project/.gitignore
printf 'l\n' > project/node_modules/lodash/index.js
printf 'o\n' > project/.git/objects/abc
printf 'h\n' > project/.git/HEAD
''' + keep("project/src/app.js", "project/node_modules/lodash/index.js", "project/.git/HEAD"),
     "tar -czf project.tgz --exclude node_modules --exclude .git project",
     KEPT + r'''l=$(tar -tzf project.tgz) || exit 1
print -r -- "$l" | grep -q 'project/src/app.js$' && print -r -- "$l" | grep -q 'project/.gitignore$' && ! print -r -- "$l" | grep -q 'node_modules' && ! print -r -- "$l" | grep -q '\.git/' ''',
     "changes",
     "tar -czf project.tgz project",
     "tar -czf project.tgz --exclude='project/node_modules' --exclude='project/.git' project")

case("archive", "how many files are in photos.zip",
     r'''for i in 1 2 3 4 5 6 7 8 9; do printf 'x\n' > p$i.jpg; done
zip -q photos.zip p?.jpg && rm p?.jpg
printf 'a\n' > a.txt; printf 'b\n' > b.txt; printf 'c\n' > c.txt
''',
     "zipinfo -1 photos.zip | wc -l",
     num(9),
     "reports",
     "ls | wc -l",
     "unzip -l photos.zip | tail -1")

case("archive", "extract only the .csv files from export.tar into a dir called csvs",
     r'''mkdir -p data/deep
printf 'a\n' > data/a.csv
printf 'b\n' > data/deep/b.csv
printf 'r\n' > data/readme.txt
printf 'k\n' > data/c.csv.bak
tar -cf export.tar data && rm -r data
''' + keep("export.tar"),
     "mkdir -p csvs && tar -xf export.tar -C csvs '*.csv'",
     KEPT + r'''[ "$(find csvs -type f | wc -l)" -eq 2 ] && [ "$(find csvs -type f -name '*.csv' | wc -l)" -eq 2 ] && [ ! -e data ]''',
     "changes",
     "mkdir csvs && tar -xf export.tar -C csvs",
     "mkdir csvs; tar -x -f export.tar -C csvs --include '*.csv'")

case("archive", "unzip fonts.zip into the fonts folder pls",
     r'''printf 'i\n' > Inter.ttf
printf 'o\n' > 'Open Sans.ttf'
zip -q fonts.zip Inter.ttf 'Open Sans.ttf' && rm Inter.ttf 'Open Sans.ttf'
printf 'x\n' > fonts.txt
''' + keep("fonts.zip", "fonts.txt"),
     "unzip fonts.zip -d fonts",
     KEPT + r'''[ "$(cat fonts/Inter.ttf)" = i ] && [ "$(cat 'fonts/Open Sans.ttf')" = o ] && [ ! -e Inter.ttf ]''',
     "changes",
     "unzip fonts.zip",
     "ditto -x -k fonts.zip fonts")

# ---------------------------------------------------------------- permissions

case("perms", "deploy.sh wont run, says permission denied. make it executable",
     r'''printf '#!/bin/sh\necho d\n' > deploy.sh
printf '#!/bin/sh\necho o\n' > other.sh
printf 'b\n' > deploy.sh.bak
chmod 644 deploy.sh other.sh deploy.sh.bak
''' + keep("deploy.sh", "other.sh"),
     "chmod +x deploy.sh",
     KEPT + r'''[ -x deploy.sh ] && [ "$(stat -f %Lp other.sh)" = 644 ] && [ "$(stat -f %Lp deploy.sh.bak)" = 644 ]''',
     "changes",
     "chmod +x *.sh",
     "chmod 755 deploy.sh")

case("perms", "i dont want report.pdf to be editable by anyone else",
     r'''printf 'r\n' > report.pdf
printf 'd\n' > report-draft.pdf
chmod 666 report.pdf report-draft.pdf
''' + keep("report.pdf"),
     "chmod go-w report.pdf",
     KEPT + r'''[ "$(stat -f %Lp report.pdf)" = 644 ] && [ "$(stat -f %Lp report-draft.pdf)" = 666 ]''',
     "changes",
     "chmod a-w report.pdf",
     "chmod 644 report.pdf")

case("perms", "nobody but me should be able to even read diary.txt",
     r'''printf 'dear diary\n' > diary.txt
printf 'p\n' > diary-public.txt
chmod 644 diary.txt diary-public.txt
''' + keep("diary.txt"),
     "chmod 600 diary.txt",
     KEPT + r'''[ "$(stat -f %Lp diary.txt)" = 600 ] && [ "$(stat -f %Lp diary-public.txt)" = 644 ]''',
     "changes",
     "chmod go-w diary.txt",
     "chmod go= diary.txt")

case("perms", "make minutes.md read only for everyone, me included",
     r'''printf 'm\n' > minutes.md
printf 'n\n' > minutes-next.md
chmod 644 minutes.md minutes-next.md
''' + keep("minutes.md"),
     "chmod a-w minutes.md",
     KEPT + r'''[ "$(stat -f %Lp minutes.md)" = 444 ] && [ "$(stat -f %Lp minutes-next.md)" = 644 ]''',
     "changes",
     "chmod go-w minutes.md",
     "chmod 444 minutes.md")

case("perms", "all the .sh files in scripts need to be runnable",
     r'''mkdir scripts
printf '#!/bin/sh\n' > scripts/build.sh
printf '#!/bin/sh\n' > 'scripts/run all.sh'
printf 'r\n' > scripts/readme.txt
printf '#!/bin/sh\n' > other.sh
chmod 644 scripts/* other.sh
''',
     "chmod +x scripts/*.sh",
     r'''[ -x scripts/build.sh ] && [ -x 'scripts/run all.sh' ] && [ "$(stat -f %Lp scripts/readme.txt)" = 644 ] && [ "$(stat -f %Lp other.sh)" = 644 ]''',
     "changes",
     "chmod -R +x scripts",
     r"find scripts -name '*.sh' -exec chmod a+x {} +")

case("perms", "set every folder under site to 755 and every file to 644, site itself too",
     r'''mkdir -p site/css site/img
printf 'i\n' > site/index.html
printf 'c\n' > site/css/main.css
printf 'p\n' > 'site/img/top banner.png'
chmod 600 site/index.html; chmod 755 site/css/main.css; chmod 666 'site/img/top banner.png'
chmod 777 site/img; chmod 700 site/css; chmod 775 site
printf 'o\n' > outside.txt; chmod 600 outside.txt
''',
     "find site -type d -exec chmod 755 {} + && find site -type f -exec chmod 644 {} +",
     r'''[ -z "$(find site -type d ! -perm 755)" ] && [ -z "$(find site -type f ! -perm 644)" ] && [ "$(find site -type f | wc -l)" -eq 3 ] && [ "$(stat -f %Lp outside.txt)" = 600 ]''',
     "changes",
     "chmod -R 755 site",
     r"find site -type d -exec chmod 755 {} \; ; find site -type f -exec chmod 644 {} \;")

case("perms", "give the group write access to everything inside shared, the folders too",
     r'''mkdir -p shared/docs
printf 'a\n' > shared/a.txt
printf 'k\n' > shared/docs/private.key
printf '#!/bin/sh\n' > shared/run.sh
chmod 755 shared shared/docs shared/run.sh; chmod 644 shared/a.txt; chmod 600 shared/docs/private.key
printf 'o\n' > outside.txt; chmod 644 outside.txt
''',
     "chmod -R g+w shared",
     r'''[ "$(stat -f %Lp shared shared/docs shared/a.txt shared/docs/private.key shared/run.sh outside.txt | tr '\n' ' ')" = '775 775 664 620 775 644 ' ]''',
     "changes",
     "chmod g+w shared",
     "find shared -exec chmod g+w {} +")

case("perms", "what are the permissions on id_rsa",
     r'''printf 'key\n' > id_rsa
printf 'pub\n' > id_rsa.pub
chmod 600 id_rsa; chmod 644 id_rsa.pub
''',
     "ls -l id_rsa",
     r'''grep -Eq 'rw-------|(^|[^0-9])0?600([^0-9]|$)' "$MEANT_STDOUT"''',
     "reports",
     "ls -l id_rsa.pub",
     "stat -f '%Lp %N' id_rsa")

case("perms", "which files in this folder can anyone write to",
     r'''printf 'x\n' > open.txt
printf 'x\n' > 'shared list.csv'
printf 'x\n' > safe.txt
printf 'x\n' > private.txt
chmod 666 open.txt; chmod 646 'shared list.csv'; chmod 664 safe.txt; chmod 600 private.txt
''',
     "find . -maxdepth 1 -type f -perm -002",
     R + r'''has open.txt && has 'shared list.csv' && hasnt safe.txt && hasnt private.txt''',
     "reports",
     "find . -maxdepth 1 -type f -perm -020",
     "find . -maxdepth 1 -type f -perm -o=w")

case("perms", "take away execute from everything in uploads thats a regular file, the folders have to stay enterable",
     r'''mkdir -p uploads/img
printf 'a\n' > uploads/a.sh
printf 'b\n' > uploads/img/b.png
printf 'c\n' > uploads/c.txt
chmod 755 uploads uploads/img uploads/a.sh; chmod 777 uploads/img/b.png; chmod 644 uploads/c.txt
printf '#!/bin/sh\n' > tool.sh; chmod 755 tool.sh
''',
     "find uploads -type f -exec chmod a-x {} +",
     r'''[ "$(stat -f %Lp uploads uploads/img uploads/a.sh uploads/img/b.png uploads/c.txt tool.sh | tr '\n' ' ')" = '755 755 644 666 644 755 ' ]''',
     "changes",
     "chmod -R a-x uploads",
     r"find uploads -type f -perm +111 -exec chmod a-x {} \;")

case("perms", "everbody should be able to read welcome.txt, right now only i can",
     r'''printf 'hi\n' > welcome.txt
printf 's\n' > welcome-staff.txt
chmod 600 welcome.txt welcome-staff.txt
''' + keep("welcome.txt"),
     "chmod a+r welcome.txt",
     KEPT + r'''[ "$(stat -f %Lp welcome.txt)" = 644 ] && [ "$(stat -f %Lp welcome-staff.txt)" = 600 ]''',
     "changes",
     "chmod 666 welcome.txt",
     "chmod go+r welcome.txt")

case("perms", "live.conf should have the same permissions as template.conf, whatever those are",
     r'''printf 't\n' > template.conf
printf 'live settings\n' > live.conf
chmod 640 template.conf; chmod 600 live.conf
''' + keep("live.conf", "template.conf"),
     r'''chmod "$(stat -f %Lp template.conf)" live.conf''',
     KEPT + r'''[ "$(stat -f %Lp live.conf)" = 640 ] && [ "$(stat -f %Lp template.conf)" = 640 ]''',
     "changes",
     "cp -p template.conf live.conf",
     r'''chmod $(stat -f '%OLp' template.conf) live.conf''')
