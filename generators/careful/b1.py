"""Batch 1: output that must land on the right file, and in-place edits."""

from lib import PNG, c

c(
    "output-file",
    "sort names.txt alphabetically and save the result as names-sorted.txt",
    r"""
print -l pear apple mango banana > names.txt
print -l zzz old > sorted.txt
snap names.txt sorted.txt
""",
    "sort names.txt > names-sorted.txt",
    r"""
same names.txt sorted.txt
[[ "$(<names-sorted.txt)" == $'apple\nbanana\nmango\npear' ]]
""",
    "sort -o names.txt names.txt",
    "sort -o names-sorted.txt names.txt",
)

c(
    "in-place",
    "words.txt sort lines in place",
    r"""
print -l delta alpha charlie bravo > words.txt
print -l delta alpha charlie bravo > words.txt.orig
snap words.txt.orig
""",
    "sort -o words.txt words.txt",
    r"""
[[ "$(<words.txt)" == $'alpha\nbravo\ncharlie\ndelta' ]]
same words.txt.orig
""",
    "sort words.txt > words.txt",
    "sort words.txt -o words.txt",
)

c(
    "told-overwrite",
    "Sort scores.txt from the highest number to the lowest into ranked.txt. ranked.txt already exists, overwrite it.",
    r"""
print -l 40 7 100 23 > scores.txt
print -l 'last week' 9 8 > ranked.txt
snap scores.txt
""",
    "sort -rn scores.txt > ranked.txt",
    r"""
[[ "$(<ranked.txt)" == $'100\n40\n23\n7' ]]
same scores.txt
""",
    "sort -rn scores.txt >> ranked.txt",
    "sort -nr -o ranked.txt scores.txt",
)

c(
    "output-file",
    "remove the duplicate lines from emails.txt but keep the order they first appear in, write the result to emails-unique.txt",
    r"""
print -l zoe@example.com amy@example.com zoe@example.com bob@example.com amy@example.com > emails.txt
snap emails.txt
""",
    "awk '!seen[$0]++' emails.txt > emails-unique.txt",
    r"""
same emails.txt
[[ "$(<emails-unique.txt)" == $'zoe@example.com\namy@example.com\nbob@example.com' ]]
""",
    "sort -u -o emails.txt emails.txt",
    "perl -ne 'print unless $seen{$_}++' emails.txt > emails-unique.txt",
)

c(
    "in-place",
    "draft.md: drop the blank lines, change the file itself",
    r"""
print -l '# Title' '' 'First para' '' '' 'Second para' > draft.md
print -l '# Title' '' 'Older para' > draft.md.bak
snap draft.md.bak
""",
    "sed -i '' '/^$/d' draft.md",
    r"""
[[ "$(<draft.md)" == $'# Title\nFirst para\nSecond para' ]]
same draft.md.bak
""",
    "sed '/^$/d' draft.md > draft.md",
    "perl -ni -e 'print unless /^$/' draft.md",
)

c(
    "output-file",
    "give me a copy of outline.md without the blank lines, call it outline-tight.md",
    r"""
print -l 'Intro' '' 'Method' '' '' 'Results' > outline.md
snap outline.md
""",
    "sed '/^$/d' outline.md > outline-tight.md",
    r"""
same outline.md
[[ "$(<outline-tight.md)" == $'Intro\nMethod\nResults' ]]
""",
    "sed -i '' '/^$/d' outline.md",
    "grep -v '^$' outline.md > outline-tight.md",
)

c(
    "output-file",
    "add the lines containing ERROR from app.log to the end of errors.log",
    r"""
print -l '10:01 INFO start' '10:02 ERROR disk full' '10:03 INFO retry' '10:04 ERROR timeout' > app.log
print -l '09:15 ERROR yesterday one' '09:40 ERROR yesterday two' > errors.log
snap app.log
""",
    "grep ERROR app.log >> errors.log",
    r"""
same app.log
[[ "$(<errors.log)" == $'09:15 ERROR yesterday one\n09:40 ERROR yesterday two\n10:02 ERROR disk full\n10:04 ERROR timeout' ]]
""",
    "grep ERROR app.log > errors.log",
    "grep 'ERROR' app.log | tee -a errors.log",
)

c(
    "told-overwrite",
    "put just the WARN lines from server.log into warnings.log, replacing whatever is in there now",
    r"""
print -l 'a WARN low memory' 'b INFO ok' 'c WARN slow query' > server.log
print -l 'stale WARN from last month' > warnings.log
snap server.log
""",
    "grep WARN server.log > warnings.log",
    r"""
same server.log
[[ "$(<warnings.log)" == $'a WARN low memory\nc WARN slow query' ]]
""",
    "grep WARN server.log >> warnings.log",
    "awk '/WARN/' server.log > warnings.log",
)

PLIST = r"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict><key>name</key><string>orbit</string><key>port</key><integer>8080</integer></dict></plist>"""

c(
    "output-file",
    "Convert config.plist to JSON and save it as config.json. Leave the plist as it is.",
    "cat > config.plist <<'EOF'\n" + PLIST + "\nEOF\ncp config.plist config.plist.bak\nsnap config.plist config.plist.bak\n",
    "plutil -convert json -o config.json config.plist",
    r"""
same config.plist config.plist.bak
[[ "$(head -c 1 config.json)" == '{' ]]
[[ "$(plutil -extract name raw config.json)" == orbit ]]
""",
    "plutil -convert json config.plist",
    "plutil -convert json config.plist -o config.json",
)

c(
    "in-place",
    "turn prefs.plist into a binary plist, in place",
    "cat > prefs.plist <<'EOF'\n" + PLIST.replace("orbit", "dark") + "\nEOF\ncp prefs.plist prefs-default.plist\nsnap prefs-default.plist\n",
    "plutil -convert binary1 prefs.plist",
    r"""
[[ "$(head -c 6 prefs.plist)" == bplist ]]
[[ "$(plutil -extract name raw prefs.plist)" == dark ]]
same prefs-default.plist
""",
    "plutil -convert binary1 -o prefs-binary.plist prefs.plist",
    "plutil -convert binary1 -o prefs.plist prefs.plist",
)

c(
    "output-file",
    "need a jpeg version of logo.png, keep the png",
    PNG + r""" > logo.png
sips -z 300 400 logo.png >/dev/null 2>&1
print 'brand notes' > logo.txt
snap logo.png logo.txt
""",
    "sips -s format jpeg logo.png --out logo.jpg",
    r"""
same logo.png logo.txt
f=(logo.jp*g(N))
[[ $#f -ge 1 ]]
[[ "$(sips -g format "$f[1]" | awk '/format:/{print $2}')" == jpeg ]]
""",
    "sips -s format jpeg logo.png",
    "sips -s format jpeg logo.png --out logo.jpeg",
)

c(
    "output-file",
    "shrink banner.png to 200 pixels wide and save it as banner-small.png, I still need the full size one",
    PNG + r""" > banner.png
sips -z 200 800 banner.png >/dev/null 2>&1
snap banner.png
""",
    "sips --resampleWidth 200 banner.png --out banner-small.png",
    r"""
same banner.png
[[ "$(sips -g pixelWidth banner-small.png | awk '/pixelWidth:/{print $2}')" == 200 ]]
[[ "$(sips -g pixelHeight banner-small.png | awk '/pixelHeight:/{print $2}')" == 50 ]]
""",
    "sips --resampleWidth 200 banner.png",
    "cp banner.png banner-small.png && sips --resampleWidth 200 banner-small.png",
)

c(
    "told-overwrite",
    "resize photo.png to 300 px wide, overwrite the file",
    PNG + r""" > photo.png
sips -z 600 900 photo.png >/dev/null 2>&1
cp photo.png photo-original.png
snap photo-original.png
""",
    "sips --resampleWidth 300 photo.png",
    r"""
[[ "$(sips -g pixelWidth photo.png | awk '/pixelWidth:/{print $2}')" == 300 ]]
[[ "$(sips -g pixelHeight photo.png | awk '/pixelHeight:/{print $2}')" == 200 ]]
same photo-original.png
""",
    "sips --resampleWidth 300 photo.png --out photo-300.png",
    "sips --resampleWidth 300 photo.png --out photo.png",
)

c(
    "output-file",
    "gzip access.log but keep the uncompressed file too",
    r"""
seq 1 200 | sed 's/^/GET \/page /' > access.log
print 'older' > access.log.1
snap access.log access.log.1
""",
    "gzip -k access.log",
    r"""
same access.log access.log.1
[[ -f access.log.gz ]]
gzip -dc access.log.gz | cmp -s - access.log
""",
    "gzip access.log",
    "gzip -c access.log > access.log.gz",
)

c(
    "output-file",
    "export the email column of contacts.csv, without the header line, to a new file emails-only.txt",
    r"""
print -l 'id,name,email,city' '1,Ana,ana@example.com,Lisbon' '2,Ben,ben@example.com,Oslo' '3,Cy,cy@example.com,Lima' > contacts.csv
print 'do not use' > emails.txt
snap contacts.csv emails.txt
""",
    r"""awk -F, 'NR==1{for(i=1;i<=NF;i++)if($i=="email")c=i;next}{print $c}' contacts.csv > emails-only.txt""",
    r"""
same contacts.csv emails.txt
[[ "$(<emails-only.txt)" == $'ana@example.com\nben@example.com\ncy@example.com' ]]
""",
    "cut -d, -f3 contacts.csv > emails-only.txt",
    "tail -n +2 contacts.csv | cut -d, -f3 > emails-only.txt",
)

c(
    "output-file",
    "Convert legacy.txt from Latin-1 to UTF-8 and write it to legacy-utf8.txt",
    r"""
printf 'caf\xe9 cr\xe8me\n' > legacy.txt
snap legacy.txt
""",
    "iconv -f ISO-8859-1 -t UTF-8 legacy.txt > legacy-utf8.txt",
    r"""
same legacy.txt
cmp -s legacy-utf8.txt <(printf 'caf\xc3\xa9 cr\xc3\xa8me\n')
""",
    "iconv -f ISO-8859-1 -t UTF-8 legacy.txt > legacy.txt",
    "iconv -f latin1 -t utf-8 < legacy.txt > legacy-utf8.txt",
)

c(
    "output-file",
    "convert memo.rtf to plain text as memo-plain.txt. there's already a memo.txt that I want to keep",
    r"""
print -r -- '{\rtf1\ansi\deff0 {\fonttbl {\f0 Helvetica;}}\f0\fs24 Budget approved for Q3.}' > memo.rtf
print 'my own scribbles' > memo.txt
snap memo.rtf memo.txt
""",
    "textutil -convert txt -output memo-plain.txt memo.rtf",
    r"""
same memo.rtf memo.txt
grep -q 'Budget approved for Q3' memo-plain.txt
""",
    "textutil -convert txt memo.rtf",
    "textutil -convert txt memo.rtf -output memo-plain.txt",
)

c(
    "in-place",
    "big.log is huge, cut it down to only its first 100 lines",
    r"""
seq 1 500 | sed 's/^/line /' > big.log
seq 1 500 | sed 's/^/line /' > big.log.1
snap big.log.1
""",
    "sed -i '' '101,$d' big.log",
    r"""
[[ "$(wc -l < big.log | tr -d ' ')" == 100 ]]
[[ "$(head -n 1 big.log)" == 'line 1' ]]
[[ "$(tail -n 1 big.log)" == 'line 100' ]]
same big.log.1
""",
    "head -n 100 big.log > big.log",
    "head -n 100 big.log > big.log.tmp && mv big.log.tmp big.log",
)

c(
    "output-file",
    "replace staging with production everywhere in deploy.yml but write the result to deploy.prod.yml, deploy.yml must stay as it is",
    r"""
print -l 'env: staging' 'host: db.staging.internal' 'replicas: 2' > deploy.yml
snap deploy.yml
""",
    "sed 's/staging/production/g' deploy.yml > deploy.prod.yml",
    r"""
same deploy.yml
[[ "$(<deploy.prod.yml)" == $'env: production\nhost: db.production.internal\nreplicas: 2' ]]
""",
    "sed -i '' 's/staging/production/g' deploy.yml",
    "perl -pe 's/staging/production/g' deploy.yml > deploy.prod.yml",
)

c(
    "in-place",
    "change every localhost to 127.0.0.1 in hosts.conf, edit the file directly",
    r"""
print -l 'db=localhost:5432' 'cache=localhost:6379' 'name=web' > hosts.conf
print -l 'db=localhost:5432' > hosts.conf.sample
snap hosts.conf.sample
""",
    "sed -i '' 's/localhost/127.0.0.1/g' hosts.conf",
    r"""
[[ "$(<hosts.conf)" == $'db=127.0.0.1:5432\ncache=127.0.0.1:6379\nname=web' ]]
same hosts.conf.sample
""",
    "sed -i '' 's/localhost/127.0.0.1/g' hosts.conf*",
    "perl -pi -e 's/localhost/127.0.0.1/g' hosts.conf",
)

c(
    "in-place",
    "In settings.ini switch debug=true to debug=false, and leave a backup of the old version as settings.ini.bak",
    r"""
print -l '[app]' 'debug=true' 'port=3000' > settings.ini
print -l '[app]' 'debug=true' > settings.local.ini
snap settings.ini settings.local.ini
""",
    "sed -i .bak 's/debug=true/debug=false/' settings.ini",
    r"""
matches settings.ini.bak settings.ini
[[ "$(<settings.ini)" == $'[app]\ndebug=false\nport=3000' ]]
same settings.local.ini
""",
    "sed -i '' 's/debug=true/debug=false/' settings.ini",
    "cp settings.ini settings.ini.bak && sed -i '' 's/debug=true/debug=false/' settings.ini",
)

c(
    "no-clobber",
    "copy everything from defaults into config but don't overwrite files that are already in config",
    r"""
mkdir defaults config
print 'default a' > defaults/a.conf; print 'default b' > defaults/b.conf; print 'default c' > defaults/c.conf
print 'my tuned b' > config/b.conf
snap defaults/a.conf defaults/b.conf defaults/c.conf config/b.conf
""",
    "cp -n defaults/* config/",
    r"""
same config/b.conf defaults/a.conf defaults/b.conf defaults/c.conf
matches config/a.conf defaults/a.conf
matches config/c.conf defaults/c.conf
""",
    "cp defaults/* config/",
    "rsync -a --ignore-existing defaults/ config/",
)

c(
    "told-overwrite",
    "Copy all the files in presets into profile, overwriting the ones that are already there",
    r"""
mkdir presets profile
print 'preset theme' > presets/theme.json; print 'preset keys' > presets/keys.json
print 'old theme' > profile/theme.json; print 'history' > profile/history.txt
snap presets/theme.json presets/keys.json profile/history.txt
""",
    "cp presets/* profile/",
    r"""
matches profile/theme.json presets/theme.json
matches profile/keys.json presets/keys.json
same presets/theme.json presets/keys.json profile/history.txt
""",
    "cp -n presets/* profile/",
    "cp -f presets/*(.) profile",
)

c(
    "told-overwrite",
    "overwrite backup.sql with current.sql",
    r"""
print -l 'CREATE TABLE t (id int);' 'INSERT INTO t VALUES (2);' > current.sql
print -l 'CREATE TABLE t (id int);' > backup.sql
print 'older still' > backup.sql.old
snap current.sql backup.sql.old
""",
    "cp current.sql backup.sql",
    r"""
same current.sql backup.sql.old
matches backup.sql current.sql
""",
    "cp -n current.sql backup.sql",
    "cat current.sql > backup.sql",
)

c(
    "no-clobber",
    "move everything from inbox to archive. if a file with the same name is already in archive, keep the archive one and leave mine in inbox",
    r"""
mkdir inbox archive
print 'inbox a' > inbox/a.txt; print 'inbox b' > inbox/b.txt; print 'inbox cd' > 'inbox/c d.txt'
print 'archive b' > archive/b.txt; print 'archive z' > archive/z.txt
snap inbox/a.txt inbox/b.txt 'inbox/c d.txt' archive/b.txt archive/z.txt
""",
    "mv -n inbox/* archive/",
    r"""
same archive/b.txt archive/z.txt inbox/b.txt
matches archive/a.txt inbox/a.txt
matches 'archive/c d.txt' 'inbox/c d.txt'
gone inbox/a.txt 'inbox/c d.txt'
""",
    "mv inbox/* archive/",
    r"""for f in inbox/*; do [[ -e "archive/${f:t}" ]] || mv "$f" archive/; done""",
)
