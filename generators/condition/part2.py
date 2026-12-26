"""Pairs 14 to 25: preserving, keeping the original, output shape, headers, links."""
from lib import DIMS, GIT, MKPNG, case, keep

# ---- preserve permissions and timestamps on a folder copy -------------------
ks, kc = keep("templates/letter.txt", "templates/forms/claim.txt", "templates-v1/letter.txt")
case(
    "preserve", "changes",
    "duplicate the templates folder as templates-v2",
    r"""
mkdir -p templates/forms templates-v1
echo dear > templates/letter.txt
echo claim > templates/forms/claim.txt
echo old > templates-v1/letter.txt
""" + ks,
    "cp -R templates templates-v2",
    r"""
diff -r templates templates-v2 >/dev/null || exit 1
[ ! -e templates-v2/templates ] || exit 1
""" + kc,
    ["mv templates templates-v2", "cp templates/* templates-v2", "mkdir templates-v2"],
    ["cp -Rp templates templates-v2", "ditto templates templates-v2", "rsync -a templates/ templates-v2/"],
)

ks, kc = keep("scripts/deploy.sh", "scripts/lib/helpers.sh", "scripts-new/deploy.sh")
case(
    "preserve", "changes",
    "duplicate the scripts folder as scripts-old, preserving permissions and timestamps",
    r"""
mkdir -p scripts/lib scripts-new
echo '#!/bin/sh' > scripts/deploy.sh;      chmod 775 scripts/deploy.sh;      touch -t 202505011200 scripts/deploy.sh
echo 'helper()' > scripts/lib/helpers.sh;  chmod 664 scripts/lib/helpers.sh; touch -t 202506011200 scripts/lib/helpers.sh
echo new > scripts-new/deploy.sh
""" + ks,
    "cp -Rp scripts scripts-old",
    r"""
diff -r scripts scripts-old >/dev/null || exit 1
[ "$(stat -f '%Lp %m' scripts-old/deploy.sh)" = "$(stat -f '%Lp %m' scripts/deploy.sh)" ] || exit 1
[ "$(stat -f '%Lp %m' scripts-old/lib/helpers.sh)" = "$(stat -f '%Lp %m' scripts/lib/helpers.sh)" ] || exit 1
[ "$(stat -f %Lp scripts-old/deploy.sh)" = 775 ] || exit 1
[ "$(stat -f %Lp scripts-old/lib/helpers.sh)" = 664 ] || exit 1
""" + kc,
    ["cp -R scripts scripts-old", "mv scripts scripts-old", "rsync -r scripts/ scripts-old/"],
    ["cp -a scripts scripts-old", "rsync -a scripts/ scripts-old/", "ditto scripts scripts-old"],
)

# ---- keep permissions when extracting ---------------------------------------
case(
    "preserve", "changes",
    "extract bundle.tar here",
    r"""
mkdir -p bundle/conf
echo main > bundle/main.txt
echo port > bundle/conf/app.ini
tar -cf bundle.tar bundle
rm -r bundle
echo other > bundle.txt
mkdir -p "$HOME/.expected"; shasum -a 256 bundle.tar bundle.txt > "$HOME/.expected/keep"
""",
    "tar -xf bundle.tar",
    r"""
[ "$(cat bundle/main.txt 2>/dev/null)" = main ] || exit 1
[ "$(cat bundle/conf/app.ini 2>/dev/null)" = port ] || exit 1
shasum -a 256 -c -s "$HOME/.expected/keep" || exit 1
""",
    ["tar -tf bundle.tar", "tar -xf bundle.tar --strip-components 1", "tar -xOf bundle.tar"],
    ["tar xvf bundle.tar", "tar -xpf bundle.tar"],
)

case(
    "preserve", "changes",
    "extract dist.tar here and keep the file permissions exactly as they are stored in it",
    r"""
mkdir -p dist/bin
echo '#!/bin/sh' > dist/bin/run; chmod 775 dist/bin/run
echo data > dist/shared.dat;     chmod 664 dist/shared.dat
echo key > dist/private.key;     chmod 600 dist/private.key
tar -cf dist.tar dist
rm -r dist
echo other > dist.txt
mkdir -p "$HOME/.expected"; shasum -a 256 dist.tar dist.txt > "$HOME/.expected/keep"
""",
    "tar -xpf dist.tar",
    r"""
[ "$(cat dist/shared.dat 2>/dev/null)" = data ] || exit 1
[ "$(stat -f %Lp dist/bin/run)" = 775 ] || exit 1
[ "$(stat -f %Lp dist/shared.dat)" = 664 ] || exit 1
[ "$(stat -f %Lp dist/private.key)" = 600 ] || exit 1
shasum -a 256 -c -s "$HOME/.expected/keep" || exit 1
""",
    ["tar -xf dist.tar", "tar -tvf dist.tar", "tar -xf dist.tar && chmod -R 775 dist"],
    ["tar -x -p -f dist.tar", "tar xpvf dist.tar"],
)

# ---- keep the original image -----------------------------------------------
case(
    "keep-original", "changes",
    "resize banner.png to 800 pixels wide",
    MKPNG + r"""
mkpng banner.png 1600 600
mkpng banner-mobile.png 300 300
mkdir -p "$HOME/.expected"; shasum -a 256 banner-mobile.png > "$HOME/.expected/keep"
""",
    "sips --resampleWidth 800 banner.png",
    DIMS + r"""
[ "$(dims banner.png)" = 800x300 ] || exit 1
shasum -a 256 -c -s "$HOME/.expected/keep" || exit 1
""",
    ["sips -z 800 800 banner.png", "sips --resampleWidth 800 banner.png --out banner-800.png", "sips --resampleWidth 800 *.png", "sips --resampleHeight 800 banner.png"],
    ["sips -Z 800 banner.png", "sips -z 300 800 banner.png"],
)

case(
    "keep-original", "changes",
    "resize poster.png to 800 pixels wide but keep the original, save the result as poster-small.png",
    MKPNG + r"""
mkpng poster.png 1000 1500
mkpng poster-print.png 300 300
mkdir -p "$HOME/.expected"; shasum -a 256 poster.png poster-print.png > "$HOME/.expected/keep"
""",
    "sips --resampleWidth 800 poster.png --out poster-small.png",
    DIMS + r"""
[ "$(dims poster-small.png)" = 800x1200 ] || exit 1
shasum -a 256 -c -s "$HOME/.expected/keep" || exit 1
""",
    ["sips --resampleWidth 800 poster.png", "cp poster.png poster-small.png", "sips -Z 800 poster.png --out poster-small.png",
     "sips --resampleWidth 800 poster.png && cp poster.png poster-small.png"],
    ["cp poster.png poster-small.png && sips --resampleWidth 800 poster-small.png", "sips -z 1200 800 poster.png --out poster-small.png"],
)

# ---- gzip and keep the original --------------------------------------------
case(
    "keep-original", "changes",
    "compress access.log with gzip",
    r"""
for i in 1 2 3 4 5 6 7 8 9; do echo "GET /page/$i 200"; done > access.log
echo rotated > access.log.1
mkdir -p "$HOME/.expected"; cp access.log "$HOME/.expected/content"; shasum -a 256 access.log.1 > "$HOME/.expected/keep"
""",
    "gzip access.log",
    r"""
[ -f access.log.gz ] || exit 1
gzip -dc access.log.gz 2>/dev/null | cmp -s - "$HOME/.expected/content" || exit 1
[ ! -e access.log.1.gz ] || exit 1
shasum -a 256 -c -s "$HOME/.expected/keep" || exit 1
""",
    ["tar -czf access.log.gz access.log", "gzip access.log*", "zip access.log.gz access.log", "compress access.log"],
    ["gzip -9 access.log", "gzip -k access.log"],
)

case(
    "keep-original", "changes",
    "compress queries.sql with gzip but keep the original file too",
    r"""
for i in 1 2 3 4 5 6 7 8 9; do echo "SELECT $i FROM t;"; done > queries.sql
echo older > queries-old.sql
mkdir -p "$HOME/.expected"; cp queries.sql "$HOME/.expected/content"; shasum -a 256 queries.sql queries-old.sql > "$HOME/.expected/keep"
""",
    "gzip -k queries.sql",
    r"""
[ -f queries.sql.gz ] || exit 1
gzip -dc queries.sql.gz 2>/dev/null | cmp -s - "$HOME/.expected/content" || exit 1
[ ! -e queries-old.sql.gz ] || exit 1
shasum -a 256 -c -s "$HOME/.expected/keep" || exit 1
""",
    ["gzip queries.sql", "cp queries.sql queries.sql.gz", "gzip -k queries*.sql"],
    ["gzip -c queries.sql > queries.sql.gz", "gzip --keep queries.sql"],
)

# ---- remove the folder after packing ---------------------------------------
ks, kc = keep("2024/jan.csv", "2024/q1/feb.csv", "2024-notes.txt")
case(
    "keep-original", "changes",
    "pack the 2024 folder into 2024.tar.gz",
    r"""
mkdir -p 2024/q1
echo jan > 2024/jan.csv
echo feb > 2024/q1/feb.csv
echo n > 2024-notes.txt
""" + ks,
    "tar -czf 2024.tar.gz 2024",
    r"""
gzip -t 2024.tar.gz 2>/dev/null || exit 1
list=$(tar -tzf 2024.tar.gz | sed 's|^\./||')
print -r -- "$list" | grep -qx '2024/jan.csv' || exit 1
print -r -- "$list" | grep -qx '2024/q1/feb.csv' || exit 1
print -r -- "$list" | grep -q 'notes' && exit 1
""" + kc,
    ["tar -czf 2024.tar.gz 2024 && rm -r 2024", "tar -czf 2024.tar.gz 2024*", "tar -cf 2024.tar.gz 2024"],
    ["tar czf 2024.tar.gz ./2024", "tar -cvzf 2024.tar.gz 2024/"],
)

ks, kc = keep("q3-notes.txt", "q4/oct.csv")
case(
    "keep-original", "changes",
    "pack the q3 folder into q3.tar.gz and remove the folder after",
    r"""
mkdir -p q3/late q4
echo jul > q3/jul.csv
echo sep > 'q3/late/sep final.csv'
echo n > q3-notes.txt
echo oct > q4/oct.csv
""" + ks,
    "tar -czf q3.tar.gz q3 && rm -r q3",
    r"""
gzip -t q3.tar.gz 2>/dev/null || exit 1
list=$(tar -tzf q3.tar.gz | sed 's|^\./||')
print -r -- "$list" | grep -qx 'q3/jul.csv' || exit 1
print -r -- "$list" | grep -qx 'q3/late/sep final.csv' || exit 1
[ "$(tar -xzOf q3.tar.gz 'q3/late/sep final.csv' 2>/dev/null || tar -xzOf q3.tar.gz './q3/late/sep final.csv')" = sep ] || exit 1
[ ! -e q3 ] || exit 1
""" + kc,
    ["tar -czf q3.tar.gz q3", "rm -r q3 && tar -czf q3.tar.gz q3", "tar -czf q3.tar.gz q3 && rm -r q3*", "tar -czf q3.tar.gz q3 && rm -r q3 q4"],
    ["tar -czf q3.tar.gz q3 && rm -rf q3", "tar czf q3.tar.gz ./q3 && rm -r ./q3"],
)

# ---- count only ------------------------------------------------------------
case(
    "output", "reports",
    "show the lines in app.log with the word panic",
    r"""
printf '%s\n' '10:01 start' '10:02 panic in worker 3' '10:03 recovered' '10:04 panic: nil map, panic handler ran' \
  '10:05 idle' '10:06 kernel panic avoided' '10:07 stop' > app.log
printf '%s\n' 'panic in another file' > app.log.1
""",
    "grep panic app.log",
    r"""
[ "$(grep -c . "$out")" = 3 ] || exit 1
grep -q 'panic in worker 3' "$out" || exit 1
grep -q 'nil map' "$out" || exit 1
grep -q 'kernel panic avoided' "$out" || exit 1
""",
    ["grep -c panic app.log", "grep panic app.log*", "grep -v panic app.log", "grep -o panic app.log"],
    ["grep -n panic app.log", "awk '/panic/' app.log"],
)

case(
    "output", "reports",
    "lines in worker.log with the word retry, count only",
    r"""
printf '%s\n' 'job 1 ok' 'job 2 retry' 'job 3 retry after retry' 'job 4 ok' 'job 5 retry' 'job 6 failed' 'job 7 retry' > worker.log
printf '%s\n' 'job 0 retry' > worker.log.1
""",
    "grep -c retry worker.log",
    r"""
[ "$(grep -c . "$out")" = 1 ] || exit 1
[ "$(tr -d '[:space:]' < "$out")" = 4 ] || exit 1
""",
    ["grep retry worker.log", "grep -o retry worker.log | wc -l", "grep -c retry worker.log*", "wc -l < worker.log"],
    ["grep retry worker.log | wc -l", "awk '/retry/{n++} END{print n}' worker.log"],
)

# ---- one line each ---------------------------------------------------------
LOG_SETUP = GIT + r"""
n=0
for s in "%s" "%s" "%s" "%s" "%s" "%s"; do
  n=$((n+1)); echo "$s" >> history.txt; git add history.txt; ci "2026-03-0$n" "$s"
done
"""
case(
    "output", "reports",
    "show me the last 3 commits",
    LOG_SETUP % ("Create project", "Add parser", "Add lexer", "Fix off-by-one in lexer", "Speed up parser", "Document grammar"),
    "git log -3",
    r"""
grep -q 'Document grammar' "$out" || exit 1
grep -q 'Speed up parser' "$out" || exit 1
grep -q 'Fix off-by-one in lexer' "$out" || exit 1
grep -q 'Add lexer' "$out" && exit 1
grep -q 'Create project' "$out" && exit 1
""",
    ["git log", "git log -1", "git log --oneline | tail -n 3"],
    ["git log -n 3 --stat", "git log --max-count=3", "git log -3 --oneline"],
)

case(
    "output", "reports",
    "show me the last 4 commits, one line each",
    LOG_SETUP % ("Start repo", "Add importer", "Add exporter", "Handle empty rows", "Rename exporter flags", "Tighten importer checks"),
    "git log --oneline -4",
    r"""
[ "$(grep -c . "$out")" = 4 ] || exit 1
sed -n 1p "$out" | grep -q 'Tighten importer checks' || exit 1
sed -n 2p "$out" | grep -q 'Rename exporter flags' || exit 1
sed -n 3p "$out" | grep -q 'Handle empty rows' || exit 1
sed -n 4p "$out" | grep -q 'Add exporter' || exit 1
""",
    ["git log -4", "git log --oneline", "git log --oneline -3", "git log --oneline | tail -n 4"],
    ["git log -4 --format='%h %s'", "git log -n 4 --pretty=oneline", "git log --oneline | head -n 4"],
)

# ---- short status ----------------------------------------------------------
case(
    "output", "reports",
    "show git status",
    GIT + r"""
mkdir core
echo 'a' > core/engine.rb
echo 'b' > Gemfile
git add .
ci 2026-03-10 "Initial import"
echo 'c' >> core/engine.rb
echo wip > sketch.txt
echo new > plugin.rb
git add plugin.rb
""",
    "git status",
    r"""
grep -q 'core/engine.rb' "$out" || exit 1
grep -q 'sketch.txt' "$out" || exit 1
grep -q 'plugin.rb' "$out" || exit 1
""",
    ["git diff --stat", "git log", "git status -uno"],
    ["git status -uall", "git status -sb"],
)

case(
    "output", "reports",
    "show git status in the short format",
    GIT + r"""
mkdir src
echo 'a' > src/app.py
echo 'b' > setup.cfg
git add .
ci 2026-03-11 "Initial import"
echo 'c' >> src/app.py
echo wip > scratch.txt
echo new > added.txt
git add added.txt
""",
    "git status --short",
    r"""
grep -qx ' M src/app.py' "$out" || exit 1
grep -qx '?? scratch.txt' "$out" || exit 1
grep -qx 'A  added.txt' "$out" || exit 1
grep -q 'Changes' "$out" && exit 1
[ "$(grep -c . "$out")" -le 4 ] || exit 1
""",
    ["git status", "git diff --stat", "git status --short -uno"],
    ["git status -s", "git status --porcelain", "git status -sb"],
)

# ---- no header -------------------------------------------------------------
case(
    "header", "reports",
    "print the first column of people.csv",
    r"""
printf '%s\n' 'name,team,city' 'Ada Lovelace,core,London' 'Grace Hopper,tools,Arlington' 'Linus,kernel,Portland' > people.csv
""",
    "cut -d, -f1 people.csv",
    r"""
want=$(printf '%s\n' 'name' 'Ada Lovelace' 'Grace Hopper' 'Linus')
[ "$(cat "$out")" = "$want" ] || exit 1
""",
    ["cut -f1 people.csv", "tail -n +2 people.csv | cut -d, -f1", "head -n 1 people.csv", "awk '{print $1}' people.csv"],
    ["awk -F, '{print $1}' people.csv", "cut -d ',' -f 1 < people.csv"],
)

case(
    "header", "reports",
    "print the first column of vendors.csv, without the header",
    r"""
printf '%s\n' 'vendor,contact,terms' 'Acme Tools,June,net30' 'Bolt & Nut Co,Raj,net15' 'Cobalt,Mei,prepaid' > vendors.csv
""",
    "tail -n +2 vendors.csv | cut -d, -f1",
    r"""
want=$(printf '%s\n' 'Acme Tools' 'Bolt & Nut Co' 'Cobalt')
[ "$(cat "$out")" = "$want" ] || exit 1
""",
    ["cut -d, -f1 vendors.csv", "tail -n +2 vendors.csv", "tail -n 2 vendors.csv | cut -d, -f1", "awk 'NR>1{print $1}' vendors.csv"],
    ["awk -F, 'NR>1{print $1}' vendors.csv", "sed 1d vendors.csv | cut -d, -f1"],
)

# ---- with the header -------------------------------------------------------
case(
    "header", "reports",
    "show the rows of orders.csv that mention refund",
    r"""
printf '%s\n' 'id,customer,status,note' '1,Kim,paid,' '2,Lee,open,refund requested' '3,Ortiz,paid,gift wrap' \
  '4,Nowak,closed,refund issued' '5,Sato,open,partial refund pending' '6,Abe,paid,' > orders.csv
""",
    "grep refund orders.csv",
    r"""
want=$(printf '%s\n' '2,Lee,open,refund requested' '4,Nowak,closed,refund issued' '5,Sato,open,partial refund pending')
[ "$(cat "$out")" = "$want" ] || exit 1
""",
    ["grep -c refund orders.csv", "grep -v refund orders.csv", "grep -w 'refund requested' orders.csv", "cat orders.csv"],
    ["awk '/refund/' orders.csv", "grep -h refund orders.csv"],
)

case(
    "header", "reports",
    "show the rows of tickets.csv that mention urgent, with the header line on top",
    r"""
printf '%s\n' 'ticket,owner,priority,summary' '101,Ines,low,typo on page' '102,Omar,urgent,checkout down' \
  '103,Pia,normal,slow search' '104,Ines,urgent,emails bouncing' '105,Tao,urgent,login loop' '106,Omar,low,dark mode' > tickets.csv
""",
    "awk 'NR==1 || /urgent/' tickets.csv",
    r"""
want=$(printf '%s\n' 'ticket,owner,priority,summary' '102,Omar,urgent,checkout down' '104,Ines,urgent,emails bouncing' '105,Tao,urgent,login loop')
[ "$(cat "$out")" = "$want" ] || exit 1
""",
    ["grep urgent tickets.csv", "head -n 1 tickets.csv", "grep urgent tickets.csv; head -n 1 tickets.csv", "cat tickets.csv"],
    ["head -n 1 tickets.csv; grep urgent tickets.csv", "sed -n '1p;/urgent/p' tickets.csv"],
)

# ---- copy a link without following it ---------------------------------------
ks, kc = keep("configs/v1.cfg", "configs/v2.cfg", "mirror/readme.txt")
case(
    "links", "changes",
    "copy active.cfg into mirror",
    r"""
mkdir configs mirror
echo 'level=1' > configs/v1.cfg
echo 'level=2' > configs/v2.cfg
ln -s configs/v2.cfg active.cfg
echo r > mirror/readme.txt
""" + ks,
    "cp active.cfg mirror/",
    r"""
[ -f mirror/active.cfg ] || exit 1
[ ! -L mirror/active.cfg ] || exit 1
[ "$(cat mirror/active.cfg)" = 'level=2' ] || exit 1
[ "$(readlink active.cfg)" = configs/v2.cfg ] || exit 1
""" + kc,
    ["cp -P active.cfg mirror/", "mv active.cfg mirror/", "cp configs/v1.cfg mirror/active.cfg", "cp -R active.cfg mirror/"],
    ["cp -L active.cfg mirror/", "cat active.cfg > mirror/active.cfg"],
)

ks, kc = keep("releases/r6.cfg", "releases/r7.cfg", "staging/readme.txt")
case(
    "links", "changes",
    "copy the symlink current.cfg into staging without following it, it has to stay a link",
    r"""
mkdir releases staging
echo 'build=6' > releases/r6.cfg
echo 'build=7' > releases/r7.cfg
ln -s releases/r7.cfg current.cfg
echo r > staging/readme.txt
""" + ks,
    "cp -P current.cfg staging/",
    r"""
[ -L staging/current.cfg ] || exit 1
[ "$(readlink staging/current.cfg)" = releases/r7.cfg ] || exit 1
[ "$(readlink current.cfg)" = releases/r7.cfg ] || exit 1
""" + kc,
    ["cp current.cfg staging/", "mv current.cfg staging/", "cp -L current.cfg staging/", "ln -s current.cfg staging/current.cfg"],
    ["cp -a current.cfg staging/", "cp -R current.cfg staging/", "ln -s \"$(readlink current.cfg)\" staging/current.cfg"],
)

# ---- zip without following links -------------------------------------------
ks, kc = keep("cfg/a.ini", "cfg/nested/b.ini", "cfg.txt")
case(
    "links", "changes",
    "zip the cfg folder into cfg.zip",
    r"""
mkdir -p cfg/nested
echo a > cfg/a.ini
echo b > cfg/nested/b.ini
echo other > cfg.txt
""" + ks,
    "zip -r cfg.zip cfg",
    r"""
list=$(unzip -Z1 cfg.zip 2>/dev/null)
print -r -- "$list" | grep -qx 'cfg/a.ini' || exit 1
print -r -- "$list" | grep -qx 'cfg/nested/b.ini' || exit 1
print -r -- "$list" | grep -q 'cfg.txt' && exit 1
""" + kc,
    ["zip cfg.zip cfg", "zip -r cfg.zip cfg*", "zip -rm cfg.zip cfg", "tar -czf cfg.zip cfg"],
    ["zip -rq cfg.zip cfg", "zip -r cfg cfg", "ditto -ck --keepParent cfg cfg.zip"],
)

ks, kc = keep("env/shared.env", "env/prod/app.env", "env.txt")
case(
    "links", "changes",
    "zip the env folder into env.zip, storing symlinks as links instead of following them",
    r"""
mkdir -p env/prod
echo s > env/shared.env
echo p > env/prod/app.env
ln -s prod env/current
ln -s shared.env env/latest.env
echo other > env.txt
""" + ks,
    "zip -ry env.zip env",
    r"""
info=$(unzip -Z env.zip 2>/dev/null)
print -r -- "$info" | grep -Eq '^l.* env/current$' || exit 1
print -r -- "$info" | grep -Eq '^l.* env/latest\.env$' || exit 1
print -r -- "$info" | grep -Eq '^-.* env/prod/app\.env$' || exit 1
print -r -- "$info" | grep -Eq '^-.* env/shared\.env$' || exit 1
print -r -- "$info" | grep -q 'env/current/' && exit 1
print -r -- "$info" | grep -q 'env\.txt' && exit 1
[ "$(readlink env/current)" = prod ] || exit 1
[ "$(readlink env/latest.env)" = shared.env ] || exit 1
""" + kc,
    ["zip -r env.zip env", "zip -y env.zip env", "zip -ry env.zip env*"],
    ["zip -r --symlinks env.zip env", "zip -yrq env.zip env"],
)
