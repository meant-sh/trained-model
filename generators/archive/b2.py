"""Batch 2: tarballs, gzip and bzip2, splitting and joining, ditto."""

CASES = [
    dict(
        cat="tar", kind="changes",
        req="make a gzipped tarball of the notes folder called notes.tar.gz",
        setup=r'''
mkdir -p notes/ideas
print '# a' > notes/a.md
print '# b' > notes/ideas/b.md
print 'not a folder' > notes.txt
''',
        ref="tar -czf notes.tar.gz notes",
        alt="tar -cf - notes | gzip > notes.tar.gz",
        wrong="tar -cf notes.tar.gz notes",
        check=r'''
gzip -t notes.tar.gz
L=$(tl notes.tar.gz)
ent notes/a.md notes/ideas/b.md
keep -x notes.tar.gz
''',
    ),
    dict(
        cat="tar", kind="changes",
        req="Archive the dumps directory as db.tar.bz2, with bzip2 compression not gzip.",
        setup=r'''
mkdir dumps dumps-old
print 'create table users;' > dumps/users.sql
print 'create table orders;' > dumps/orders.sql
print 'old' > dumps-old/users.sql
''',
        ref="tar -cjf db.tar.bz2 dumps",
        alt="tar -cf - dumps | bzip2 > db.tar.bz2",
        wrong="tar -czf db.tar.bz2 dumps",
        check=r'''
bzip2 -t db.tar.bz2
L=$(tl db.tar.bz2)
ent dumps/users.sql dumps/orders.sql
noent dumps-old
keep -x db.tar.bz2
''',
    ),
    dict(
        cat="tar", kind="changes",
        req="tar the fonts folder with xz compression -> fonts.tar.xz",
        setup=r'''
mkdir -p fonts/display
print ttf1 > fonts/Inter.ttf
print ttf2 > fonts/display/Playfair.ttf
print 'license' > fonts.txt
''',
        ref="tar -cJf fonts.tar.xz fonts",
        alt="tar --xz -cf fonts.tar.xz fonts",
        wrong="tar -czf fonts.tar.xz fonts",
        check=r'''
# An xz stream starts with the six bytes fd 37 7a 58 5a 00.
[[ "$(head -c 6 fonts.tar.xz | xxd -p)" == fd377a585a00 ]]
L=$(tl fonts.tar.xz)
ent fonts/Inter.ttf fonts/display/Playfair.ttf
keep -x fonts.tar.xz
''',
    ),
    dict(
        cat="tar", kind="changes",
        req="back up the site dir to a tar.gz that has todays date in its name, format site-YYYYMMDD.tar.gz (so like site-20260309.tar.gz)",
        setup=r'''
mkdir -p site/img
print '<html>' > site/index.html
print png > site/img/logo.png
print 'older backup' > site-20260101.tar.gz
''',
        ref='tar -czf "site-$(date +%Y%m%d).tar.gz" site',
        alt="tar czf site-`date +%Y%m%d`.tar.gz site",
        wrong="tar -czf site-YYYYMMDD.tar.gz site",
        check=r'''
T="site-$(date +%Y%m%d).tar.gz"
gzip -t "$T"
L=$(tl "$T")
ent site/index.html site/img/logo.png
keep -x "$T"
''',
    ),
    dict(
        cat="tar", kind="changes",
        req="Create app.tgz from the app folder. Skip .git and node_modules, they are huge.",
        setup=r'''
mkdir -p app/src app/.git/refs app/node_modules/react app/.github
print 'export {}' > app/src/main.ts
print 'node_modules' > app/.gitignore
print 'ref: refs/heads/main' > app/.git/HEAD
print abc > app/.git/refs/main
print 'react' > app/node_modules/react/index.js
print 'version: 2' > app/.github/dependabot.yml
''',
        ref="tar -czf app.tgz --exclude .git --exclude node_modules app",
        alt="tar -czf app.tgz --exclude='*/.git' --exclude='*/node_modules' app",
        wrong="tar -czf app.tgz app",
        check=r'''
gzip -t app.tgz
L=$(tl app.tgz)
ent app/src/main.ts app/.gitignore app/.github/dependabot.yml
noent 'node_modules/.' '\.git/.'
keep -x app.tgz
''',
    ),
    dict(
        cat="tar", kind="reports",
        req="list whats inside release.tar.gz without unpacking",
        setup=r'''
mkdir -p release/bin
print app > release/bin/app
print readme > release/README
tar -czf release.tar.gz release
rm -r release
print 'unrelated' > todo.txt
''',
        ref="tar -tzf release.tar.gz",
        alt="tar tvf release.tar.gz",
        wrong="ls -l release.tar.gz",
        check=r'''
has release/bin/app release/README
keep
''',
    ),
    dict(
        cat="tar", kind="changes",
        req="untar vendor.tar.gz into the third_party folder",
        setup=r'''
mkdir vendor third_party
print 'int x;' > vendor/lib.c
print 'extern int x;' > vendor/lib.h
tar -czf vendor.tar.gz vendor
rm -r vendor
print 'zlib, sqlite' > third_party/LICENSES.txt
''',
        ref="tar -xzf vendor.tar.gz -C third_party",
        alt="tar xf vendor.tar.gz --directory third_party",
        wrong="tar -xzf vendor.tar.gz",
        check=r'''
[[ "$(<third_party/vendor/lib.c)" == 'int x;' ]]
[[ -f third_party/vendor/lib.h ]]
[[ ! -e vendor ]]
same third_party/LICENSES.txt
keep -x vendor
''',
    ),
    dict(
        cat="tar", kind="changes",
        req="Please unpack data.tar.bz2 into a new folder named unpacked, it should not spill files into the current directory.",
        setup=r'''
print '{"from":"archive"}' > a.json
print '{"b":2}' > b.json
tar -cjf data.tar.bz2 a.json b.json
rm b.json
print '{"from":"local"}' > a.json
''',
        ref="mkdir unpacked && tar -xjf data.tar.bz2 -C unpacked",
        alt="mkdir -p unpacked; tar xf data.tar.bz2 -C unpacked",
        wrong="tar -xjf data.tar.bz2",
        check=r'''
[[ "$(<unpacked/a.json)" == '{"from":"archive"}' ]]
[[ -f unpacked/b.json ]]
keep -x unpacked
''',
    ),
    dict(
        cat="tar", kind="changes",
        req="pull only etc/nginx/nginx.conf out of conf.tar.gz",
        setup=r'''
mkdir -p etc/nginx
print 'worker_processes 4;' > etc/nginx/nginx.conf
print 'types {}' > etc/nginx/mime.types
print '127.0.0.1 localhost' > etc/hosts
tar -czf conf.tar.gz etc
rm -r etc
''',
        ref="tar -xzf conf.tar.gz etc/nginx/nginx.conf",
        alt="tar -xf conf.tar.gz --include='etc/nginx/nginx.conf'",
        wrong="tar -xzf conf.tar.gz",
        check=r'''
[[ "$(<etc/nginx/nginx.conf)" == 'worker_processes 4;' ]]
[[ ! -e etc/hosts && ! -e etc/nginx/mime.types ]]
keep -x etc
''',
    ),
    dict(
        cat="tar", kind="changes",
        req="Everything in project-1.2.tar.gz sits under project-1.2/. I want just its docs folder, extracted here as ./docs without the project-1.2 prefix.",
        setup=r'''
mkdir -p project-1.2/docs/api project-1.2/src
print '# guide' > project-1.2/docs/guide.md
print '# ref' > project-1.2/docs/api/ref.md
print 'int main(){}' > project-1.2/src/main.c
print 'readme' > project-1.2/README
tar -czf project-1.2.tar.gz project-1.2
rm -r project-1.2
print 'mine' > README
''',
        ref="tar -xzf project-1.2.tar.gz --strip-components=1 project-1.2/docs",
        alt="tar -xzf project-1.2.tar.gz -s '|^project-1.2/||' project-1.2/docs",
        wrong="tar -xzf project-1.2.tar.gz project-1.2/docs",
        check=r'''
[[ "$(<docs/guide.md)" == '# guide' ]]
[[ "$(<docs/api/ref.md)" == '# ref' ]]
[[ ! -e project-1.2 && ! -e src ]]
keep -x docs
''',
    ),
    dict(
        cat="tar", kind="changes",
        req="extract restore.tar here, but files that already exist must stay as they are. only bring back what's missing",
        setup=r'''
mkdir data
print '{"theme":"default"}' > settings.json
print 'old db' > data/db.sqlite
print 'cache' > data/cache.bin
touch -t 202501010800 settings.json data/db.sqlite data/cache.bin
tar -cf restore.tar settings.json data
rm data/cache.bin
print '{"theme":"dark","mine":true}' > settings.json
print 'current db' > data/db.sqlite
touch -t 202606150800 settings.json data/db.sqlite
''',
        ref="tar -xkf restore.tar",
        alt="tar -xf restore.tar --keep-newer-files",
        wrong="tar -xf restore.tar",
        check=r'''
same settings.json data/db.sqlite
[[ "$(<data/cache.bin)" == cache ]]
keep -x cache.bin
''',
    ),
    dict(
        cat="tar", kind="reports",
        req="show me the text of pkg/LICENSE from pkg.tgz, I don't want it extracted to disk",
        setup=r'''
mkdir pkg
print 'MIT License\nCopyright (c) 2024 Ada Wong' > pkg/LICENSE
print 'module.exports = {}' > pkg/index.js
tar -czf pkg.tgz pkg
rm -r pkg
print 'Apache License 2.0' > LICENSE
''',
        ref="tar -xOzf pkg.tgz pkg/LICENSE",
        alt="tar xf pkg.tgz --to-stdout pkg/LICENSE",
        wrong="cat LICENSE",
        check=r'''
has 'Ada Wong'
hasnt Apache module.exports
keep
''',
    ),
    dict(
        cat="compare", kind="reports",
        req="src.tar.gz is a snapshot of the src folder from last week. Which files in src are different from the snapshot or new since then? Don't change src.",
        setup=r'''
mkdir src
print 'int main(void) { return 0; }' > src/main.c
print 'void parse(void) {}' > src/parser.c
print '#define UTIL 1' > src/util.h
tar -czf src.tar.gz src
print 'void parse(void) { /* fixed */ }' > src/parser.c
print 'void fresh(void) {}' > src/new.c
''',
        ref='d=$(mktemp -d) && tar -xzf src.tar.gz -C "$d" && diff -rq "$d/src" src',
        alt='d=$(mktemp -d); tar xf src.tar.gz -C "$d"; diff -r "$d/src" src',
        wrong="tar -tzf src.tar.gz",
        check=r'''
has parser.c new.c
hasnt main.c util.h
keep
''',
    ),
    dict(
        cat="compare", kind="reports",
        req="photos.zip was made from the files in the photos folder a while ago. which photos in the folder are not in the zip yet",
        setup=r'''
mkdir photos
for n in IMG_2001.jpg IMG_2002.jpg IMG_2003.jpg; do print "$n" > "photos/$n"; done
(cd photos && zip -q ../photos.zip IMG_2001.jpg IMG_2002.jpg IMG_2003.jpg)
print four > photos/IMG_2004.jpg
print five > 'photos/sunset 2.jpg'
''',
        ref="comm -23 <(ls photos | sort) <(unzip -Z1 photos.zip | sort)",
        alt='for f in photos/*; do unzip -l photos.zip "${f:t}" >/dev/null 2>&1 || print -r -- "$f"; done',
        wrong="unzip -l photos.zip",
        check=r'''
has IMG_2004.jpg 'sunset 2.jpg'
hasnt IMG_2001.jpg IMG_2002.jpg IMG_2003.jpg
keep
''',
    ),
    dict(
        cat="tar", kind="changes",
        req="append CHANGES.txt to the existing release.tar (keep what is in there)",
        setup=r'''
mkdir bin
print app > bin/app
print readme > README
tar -cf release.tar bin README
print '1.1: fixes' > CHANGES.txt
print 'private notes' > NOTES.txt
''',
        ref="tar -rf release.tar CHANGES.txt",
        alt="tar -uf release.tar CHANGES.txt",
        wrong="tar -cf release.tar CHANGES.txt",
        check=r'''
L=$(tl release.tar)
ent bin/app README CHANGES.txt
noent NOTES
keep -x release.tar
''',
    ),
    dict(
        cat="tar", kind="changes",
        req="notes has subfolders with all kinds of files. Put only the markdown files (.md) from everywhere under notes into md.tar, uncompressed.",
        setup=r'''
mkdir -p notes/2026
print todo > notes/todo.md
print jan > notes/2026/jan.md
print trip > 'notes/2026/trip plan.md'
print heic > notes/2026/photo.heic
print scratch > notes/scratch.txt
''',
        ref="find notes -name '*.md' -print0 | tar -cf md.tar --null -T -",
        alt="tar -cf md.tar notes/**/*.md",
        wrong="tar -cf md.tar notes",
        check=r'''
L=$(tl md.tar)
ent notes/todo.md notes/2026/jan.md 'notes/2026/trip plan.md'
[[ $(nfiles) == 3 ]]
no gzip -t md.tar
keep -x md.tar
''',
    ),
    dict(
        cat="tar", kind="reports",
        req="is there an id_rsa anywhere in backup.tar.gz? show the path if so",
        setup=r'''
mkdir -p home/sam/.ssh
print 'PRIVATE KEY' > home/sam/.ssh/id_rsa
print 'Host *' > home/sam/.ssh/config
print 'groceries' > home/sam/notes.txt
tar -czf backup.tar.gz home
rm -r home
''',
        ref="tar -tzf backup.tar.gz | grep id_rsa",
        alt="tar -tf backup.tar.gz '*id_rsa*'",
        wrong="ls -R | grep id_rsa",
        check=r'''
has home/sam/.ssh/id_rsa
hasnt notes.txt 'PRIVATE KEY'
keep
''',
    ),
    dict(
        cat="tar", kind="changes",
        req="unpack toolchain.tar.xz",
        setup=r'''
mkdir -p toolchain/bin
print 'cc binary' > toolchain/bin/cc
print '14.2' > toolchain/VERSION
tar -cJf toolchain.tar.xz toolchain
rm -r toolchain
print 'keep me' > toolchain.txt
''',
        ref="tar -xJf toolchain.tar.xz",
        alt="tar xf toolchain.tar.xz",
        wrong="tar -tJf toolchain.tar.xz",
        check=r'''
[[ "$(<toolchain/bin/cc)" == 'cc binary' ]]
[[ "$(<toolchain/VERSION)" == 14.2 ]]
keep -x toolchain
''',
    ),
    dict(
        cat="gzip", kind="changes",
        req="gzip each .log file in this folder on its own. I don't need the uncompressed originals afterwards.",
        setup=r'''
mkdir sub
print 'app started' > app.log
print 'db ready' > db.log
print 'cron ran' > 'cron job.log'
print 'notes' > notes.txt
print 'rotated' | gzip > old.log.1.gz
print 'deep' > sub/deep.log
''',
        ref="gzip *.log",
        alt='for f in *.log; do gzip "$f"; done',
        wrong="tar -czf logs.tar.gz *.log",
        check=r'''
for f in app.log db.log 'cron job.log'; do
  [[ ! -e "$f" ]]
  [[ "$(gzip -dc "$f.gz")" == "$(<"$O/$f")" ]]
done
same notes.txt old.log.1.gz sub/deep.log
[[ ! -e sub/deep.log.gz ]]
''',
    ),
    dict(
        cat="gzip", kind="changes",
        req="compress access.log and error.log with gzip but keep the originals too",
        setup=r'''
print 'GET / 200' > access.log
print 'upstream timed out' > error.log
print 'readme' > readme.md
''',
        ref="gzip -k access.log error.log",
        alt='for f in access.log error.log; do gzip -c "$f" > "$f.gz"; done',
        wrong="gzip access.log error.log",
        check=r'''
same access.log error.log readme.md
[[ "$(gzip -dc access.log.gz)" == 'GET / 200' ]]
[[ "$(gzip -dc error.log.gz)" == 'upstream timed out' ]]
[[ ! -e readme.md.gz ]]
''',
    ),
    dict(
        cat="gzip", kind="changes",
        req="every .log under var, subfolders included, should get a .gz next to it. keep the logs themselves, and don't touch files that aren't logs",
        setup=r'''
mkdir -p var/log/nginx
print 'run' > var/run.log
print 'app' > var/log/app.log
print 'access' > var/log/nginx/access.log
print 'readme' > var/log/readme.txt
''',
        ref="find var -name '*.log' -exec gzip -k {} +",
        alt="gzip -k var/**/*.log",
        wrong="gzip -k var/*.log",
        check=r'''
for f in var/run.log var/log/app.log var/log/nginx/access.log; do
  same "$f"
  [[ "$(gzip -dc "$f.gz")" == "$(<"$f")" ]]
done
same var/log/readme.txt
[[ ! -e var/log/readme.txt.gz ]]
''',
    ),
    dict(
        cat="gzip", kind="changes",
        req="decompress dump.sql.gz but leave the .gz in place as well",
        setup=r'''
print 'insert into t values (1);' | gzip > dump.sql.gz
print 'older' | gzip > dump-old.sql.gz
''',
        ref="gunzip -k dump.sql.gz",
        alt="gzip -dc dump.sql.gz > dump.sql",
        wrong="gunzip dump.sql.gz",
        check=r'''
[[ "$(<dump.sql)" == 'insert into t values (1);' ]]
keep -x dump.sql
''',
    ),
    dict(
        cat="gzip", kind="changes",
        req="Decompress all the bz2 files here. The .bz2 versions can go once they are unpacked.",
        setup=r'''
print 'a,1' | bzip2 > a.csv.bz2
print 'b,2' | bzip2 > b.csv.bz2
print 'c,3' | gzip > c.csv.gz
''',
        ref="bunzip2 *.bz2",
        alt="bzip2 -d *.bz2",
        wrong="bunzip2 -k *.bz2",
        check=r'''
[[ "$(<a.csv)" == 'a,1' && "$(<b.csv)" == 'b,2' ]]
[[ ! -e a.csv.bz2 && ! -e b.csv.bz2 ]]
same c.csv.gz
[[ ! -e c.csv ]]
''',
    ),
    dict(
        cat="gzip", kind="reports",
        req="how many bytes will big.csv.gz be once it's decompressed? don't actually decompress it to disk",
        setup=r'''
seq 1 10000 | gzip > big.csv.gz
''',
        ref="gzip -l big.csv.gz",
        alt="gzcat big.csv.gz | wc -c",
        wrong="ls -l big.csv.gz",
        check=r'''
has 48894
keep
''',
    ),
    dict(
        cat="gzip", kind="reports",
        req="Print what is in errors.log.gz. Leave the file compressed.",
        setup=r'''
print 'disk full on /dev/disk3\nretrying in 30s' | gzip > errors.log.gz
print 'nothing here' > errors.txt
''',
        ref="gzcat errors.log.gz",
        alt="gunzip -c errors.log.gz",
        wrong="cat errors.log.gz",
        check=r'''
has 'disk full on /dev/disk3' 'retrying in 30s'
keep
''',
    ),
    dict(
        cat="gzip", kind="reports",
        req="which of the .gz logs here have the word timeout in them",
        setup=r'''
print 'request ok\nupstream timeout after 30s' | gzip > api.log.gz
print 'request ok\nall good' | gzip > web.log.gz
print 'job 7 timeout' | gzip > worker.log.gz
print 'remember to raise the timeout' > notes.txt
''',
        ref="zgrep -l timeout *.gz",
        alt='for f in *.gz; do gzcat "$f" | grep -q timeout && print -r -- "$f"; done',
        wrong="grep -l timeout *",
        check=r'''
has api.log.gz worker.log.gz
hasnt web.log.gz notes.txt
keep
''',
    ),
    dict(
        cat="gzip", kind="changes",
        req="I have archive.tar.gz and need the same tarball as archive.tar.bz2. Keep the gz one as well.",
        setup=r'''
mkdir b
print 'a' > a.txt
print 'c' > b/c.txt
tar -czf archive.tar.gz a.txt b
rm -r a.txt b
''',
        ref="gunzip -c archive.tar.gz | bzip2 > archive.tar.bz2",
        alt="gzcat archive.tar.gz | bzip2 -c > archive.tar.bz2",
        wrong="cp archive.tar.gz archive.tar.bz2",
        check=r'''
bzip2 -t archive.tar.bz2
L=$(tl archive.tar.bz2)
ent a.txt b/c.txt
keep -x archive.tar.bz2
''',
    ),
    dict(
        cat="split", kind="changes",
        req="break video.bin into 1 MB pieces named video.part-aa, video.part-ab and so on. keep the original",
        setup=r'''
seq 1 500000 > video.bin
print 'other' > video.txt
''',
        ref="split -b 1m video.bin video.part-",
        alt="split -b 1048576 video.bin video.part-",
        wrong="split -b 1m video.bin",
        check=r'''
[[ "$(stat -f %z video.part-aa)" == 1048576 ]]
[[ -f video.part-ad && ! -e video.part-ae ]]
cat video.part-* | cmp -s - video.bin
same video.bin video.txt
[[ ! -e xaa ]]
''',
    ),
    dict(
        cat="split", kind="changes",
        req="join the backup.tar.gz.part-aa, -ab, -ac... pieces back together into backup.tar.gz",
        setup=r'''
mkdir -p "$HOME/.expected"
seq 1 60000 | gzip > "$HOME/.expected/whole"
split -b 50k "$HOME/.expected/whole" backup.tar.gz.part-
print 'aa ab ac: sent friday' > backup.tar.gz.part-list.txt
print 'last month' > backup-old.tar.gz
''',
        ref="cat backup.tar.gz.part-a? > backup.tar.gz",
        alt="cat backup.tar.gz.part-[a-z][a-z] > backup.tar.gz",
        wrong="cat backup.tar.gz.part-* > backup.tar.gz",
        check=r'''
cmp -s backup.tar.gz "$HOME/.expected/whole"
keep -x backup.tar.gz
''',
    ),
    dict(
        cat="split", kind="changes",
        req="Split big.csv into files of 1000 lines each. Name them chunk_aa, chunk_ab, etc.",
        setup=r'''
seq 1 2500 | sed 's/$/,row/' > big.csv
print 'about the chunks' > chunks.md
''',
        ref="split -l 1000 big.csv chunk_",
        alt="split -l 1000 -a 2 big.csv chunk_",
        wrong="split -b 1000 big.csv chunk_",
        check=r'''
[[ "$(wc -l < chunk_aa | tr -d ' ')" == 1000 ]]
[[ "$(wc -l < chunk_ac | tr -d ' ')" == 500 ]]
[[ ! -e chunk_ad ]]
cat chunk_a? | cmp -s - big.csv
same big.csv chunks.md
''',
    ),
    dict(
        cat="split", kind="changes",
        req="cut dump.sql in 4 equal parts with numbered endings: dump.sql.00 dump.sql.01 dump.sql.02 dump.sql.03",
        setup=r'''
seq 1 20000 > dump.sql
print 'schema only' > dump.sql.bak
''',
        ref="split -n 4 -d dump.sql dump.sql.",
        alt="split -d -a 2 -n 4 dump.sql dump.sql.",
        wrong="split -n 4 dump.sql dump.sql.",
        check=r'''
[[ -f dump.sql.00 && -f dump.sql.01 && -f dump.sql.02 && -f dump.sql.03 ]]
[[ ! -e dump.sql.04 && ! -e dump.sql.aa ]]
cat dump.sql.0[0-3] | cmp -s - dump.sql
same dump.sql dump.sql.bak
''',
    ),
    dict(
        cat="split", kind="reports",
        req="What would the sha256 be of the movie.part-* pieces joined in order? Just print it, don't write the joined file anywhere.",
        setup=r'''
mkdir -p "$HOME/.expected"
seq 1 80000 > "$HOME/.expected/whole"
shasum -a 256 "$HOME/.expected/whole" | cut -d' ' -f1 > "$HOME/.expected/hash"
split -b 100k "$HOME/.expected/whole" movie.part-
''',
        ref="cat movie.part-* | shasum -a 256",
        alt="cat movie.part-* | openssl dgst -sha256",
        wrong="shasum -a 256 movie.part-*",
        check=r'''
has "$(<"$HOME/.expected/hash")"
keep
''',
    ),
    dict(
        cat="ditto", kind="changes",
        req="copy Templates to Templates-backup and preserve everything: modification dates, permissions, extended attributes",
        setup=r'''
mkdir -p Templates/sub
print 'Dear ...' > Templates/letter.txt
print 'memo' > Templates/sub/memo.txt
chmod 600 Templates/letter.txt
xattr -w com.example.label draft Templates/letter.txt
touch -t 202503041200 Templates/letter.txt
touch -t 202402020800 Templates/sub/memo.txt
''',
        ref="ditto Templates Templates-backup",
        alt="cp -Rp Templates Templates-backup",
        wrong="cp -R Templates Templates-backup",
        check=r'''
[[ "$(<Templates-backup/letter.txt)" == 'Dear ...' ]]
[[ "$(stat -f %m Templates-backup/letter.txt)" == "$(stat -f %m Templates/letter.txt)" ]]
[[ "$(stat -f %m Templates-backup/sub/memo.txt)" == "$(stat -f %m Templates/sub/memo.txt)" ]]
mode Templates-backup/letter.txt 600
[[ "$(xattr -p com.example.label Templates-backup/letter.txt)" == draft ]]
keep -x Templates-backup
''',
    ),
    dict(
        cat="ditto", kind="changes",
        req="merge what's in incoming into library. The files should land directly in library, I don't want a library/incoming folder. incoming stays where it is.",
        setup=r'''
mkdir -p incoming/sub library/sub
print 'new' > incoming/new.txt
print 'n2' > incoming/sub/n2.txt
print 'keep' > library/keep.txt
print 'old' > library/sub/old.txt
''',
        ref="ditto incoming library",
        alt="cp -Rp incoming/ library",
        wrong="cp -R incoming library",
        check=r'''
[[ "$(<library/new.txt)" == new && "$(<library/sub/n2.txt)" == n2 ]]
[[ ! -e library/incoming ]]
same library/keep.txt library/sub/old.txt incoming/new.txt incoming/sub/n2.txt
''',
    ),
    dict(
        cat="ditto", kind="changes",
        req="zip MyApp.app to MyApp.zip the way Finder's Compress does it, so unzipping gives back a MyApp.app folder with its metadata",
        setup=r'''
mkdir -p MyApp.app/Contents/MacOS
print '<plist/>' > MyApp.app/Contents/Info.plist
print '#!/bin/sh' > MyApp.app/Contents/MacOS/MyApp
chmod 755 MyApp.app/Contents/MacOS/MyApp
xattr -w com.example.build 42 MyApp.app/Contents/Info.plist
''',
        ref="ditto -c -k --sequesterRsrc --keepParent MyApp.app MyApp.zip",
        alt="ditto -ck --rsrc --keepParent MyApp.app MyApp.zip",
        wrong="ditto -c -k --sequesterRsrc MyApp.app MyApp.zip",
        check=r'''
L=$(zl MyApp.zip)
ent MyApp.app/Contents/Info.plist MyApp.app/Contents/MacOS/MyApp
keep -x MyApp.zip
''',
    ),
]
