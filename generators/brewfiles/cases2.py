"""Cases for rename, sevenzip, zstd and pv."""
from common import case, f, w, mk, q, gen, blob

# Setup lines that build files in $HOME/.src, then come back to the work folder.
SRC = 'mkdir -p "$HOME/.src" && cd "$HOME/.src"'
BACK = 'cd "$HOME/work"'
# Check line: unpack an archive into a fresh temp folder $t with 7zz.
UNPACK7 = 't=$(mktemp -d); 7zz x -y -o"$t" %s >/dev/null 2>&1 </dev/null || fail "cannot unpack"'

# ---------------------------------------------------------------- rename

case('rename', False, 'easy',
     'change the extention of all the .jpeg files in this folder to .jpg',
     [mk('old'), f('beach day.jpeg'), f('IMG_0042.jpeg'), f('cover.jpeg'),
      f('notes.jpeg.txt'), f('logo.png'), f('old/scan.jpeg')],
     "rename 's/\\.jpeg$/.jpg/' *.jpeg",
     ["eq 'beach day.jpg' \"$orig/beach day.jpeg\"", 'eq IMG_0042.jpg "$orig/IMG_0042.jpeg"',
      'eq cover.jpg "$orig/cover.jpeg"', "gone 'beach day.jpeg' IMG_0042.jpeg cover.jpeg",
      'same notes.jpeg.txt logo.png old/scan.jpeg'],
     'changes',
     alt=['for f in *.jpeg; do mv -- "$f" "${f%.jpeg}.jpg"; done', 'rename -s .jpeg .jpg *.jpeg'],
     wrong=["rename 's/jpeg/jpg/' *", "rename -n 's/\\.jpeg$/.jpg/' *.jpeg"])

case('rename', True, 'medium',
     "using rename, show me what would happen if the spaces in the .mp3 names here were replaced with underscores. don't actually rename anything yet",
     [f('01 intro theme.mp3'), f('02 main title.mp3'), f('03_credits.mp3'), f('cover art.png')],
     "rename -n -S ' ' _ *.mp3",
     ["same '01 intro theme.mp3' '02 main title.mp3' 03_credits.mp3 'cover art.png'",
      'gone 01_intro_theme.mp3 02_main_title.mp3',
      'both', 'has 01_intro_theme.mp3 02_main_title.mp3', 'hasnt cover_art'],
     'reports',
     alt=["rename -n 's/ /_/g' *.mp3", "rename --dry-run -S ' ' _ *.mp3"],
     wrong=["rename -S ' ' _ *.mp3", "rename -n -s ' ' _ *.mp3", "rename -n -S ' ' _ *"],
     group='rename-dry')

case('rename', False, 'medium',
     'replace every space with an underscore in the names of the .flac files here',
     [f('a love supreme pt 1.flac'), f('blue in green.flac'), f('so what.flac'), f('liner notes.txt')],
     "rename -S ' ' _ *.flac",
     ['eq a_love_supreme_pt_1.flac "$orig/a love supreme pt 1.flac"',
      'eq blue_in_green.flac "$orig/blue in green.flac"', 'eq so_what.flac "$orig/so what.flac"',
      "gone 'a love supreme pt 1.flac' 'blue in green.flac' 'so what.flac'",
      "same 'liner notes.txt'"],
     'changes',
     alt=["rename 's/ /_/g' *.flac", 'for f in *.flac; do mv -- "$f" "${f// /_}"; done'],
     wrong=["rename -s ' ' _ *.flac", "rename -S ' ' _ *", "rename -n -S ' ' _ *.flac"],
     group='rename-dry')

case('rename', True, 'hard',
     'with rename, number the png files in this folder in alphabetical order as shot-001.png, shot-002.png, and so on',
     [f('scan 2026-01-03.png'), f('scan 2026-01-05.png'), f('scan 2026-02-11.png'),
      f('scan 2026-03-09.png'), f('shot-notes.txt'), f('thumb.jpg')],
     "rename -N 001 -X -e '$_ = \"shot-$N\"' *.png",
     ['eq shot-001.png "$orig/scan 2026-01-03.png"', 'eq shot-002.png "$orig/scan 2026-01-05.png"',
      'eq shot-003.png "$orig/scan 2026-02-11.png"', 'eq shot-004.png "$orig/scan 2026-03-09.png"',
      "gone 'scan 2026-01-03.png' 'scan 2026-03-09.png' shot-005.png", 'same shot-notes.txt thumb.jpg'],
     'changes',
     alt=['i=1; for f in *.png; do mv -- "$f" "$(printf \'shot-%03d.png\' $i)"; i=$((i+1)); done',
          "rename -N 001 -e '$_ = \"shot-$N.png\"' *.png"],
     wrong=["rename -N 1 -X -e '$_ = \"shot-$N\"' *.png", "rename -N 001 -e '$_ = \"shot-$N\"' *.png"])

case('rename', False, 'hard',
     'please put 2026- in front of the name of each pdf inside invoices',
     [mk('invoices', 'receipts'), f('invoices/acme-0113.pdf'), f('invoices/globex march.pdf'),
      f('invoices/notes.txt'), f('receipts/taxi.pdf'), f('summary.pdf')],
     "rename 's|([^/]+)$|2026-$1|' invoices/*.pdf",
     ['eq invoices/2026-acme-0113.pdf "$orig/invoices/acme-0113.pdf"',
      "eq 'invoices/2026-globex march.pdf' \"$orig/invoices/globex march.pdf\"",
      "gone invoices/acme-0113.pdf 'invoices/globex march.pdf' 2026-invoices",
      'same invoices/notes.txt receipts/taxi.pdf summary.pdf'],
     'changes',
     alt=['cd invoices && rename -A 2026- *.pdf', 'for f in invoices/*.pdf; do mv -- "$f" "invoices/2026-${f:t}"; done'],
     wrong=['rename -A 2026- invoices/*.pdf', "rename 's|([^/]+)$|2026-$1|' invoices/*", 'rename -a 2026- invoices/*.pdf'],
     group='rename-affix')

case('rename', False, 'medium',
     'strip the .bak off the end of the file names in conf.d',
     [mk('conf.d'), f('conf.d/nginx.conf.bak'), f('conf.d/my app.ini.bak'), f('conf.d/php.ini'),
      f('conf.d/redis.bak.old'), f('top.bak')],
     'rename -x conf.d/*.bak',
     ['eq conf.d/nginx.conf "$orig/conf.d/nginx.conf.bak"', "eq 'conf.d/my app.ini' \"$orig/conf.d/my app.ini.bak\"",
      "gone conf.d/nginx.conf.bak 'conf.d/my app.ini.bak'", 'same conf.d/php.ini conf.d/redis.bak.old top.bak'],
     'changes',
     alt=['for f in conf.d/*.bak; do mv -- "$f" "${f%.bak}"; done', "rename 's/\\.bak$//' conf.d/*"],
     wrong=['rename -x conf.d/*', 'rename -x *.bak', "rename -d .bak conf.d/* top.bak"])

case('rename', True, 'hard',
     'rename tool: the txt files here have dates written DD-MM-YYYY in their names, like report_31-12-2025.txt. switch those to YYYY-MM-DD',
     [f('report_31-12-2025.txt'), f('report_05-01-2026.txt'), f('summary 17-03-2026.txt'),
      f('readme.txt'), f('log_2026-04-01.txt'), f('data_31-12-2025.csv')],
     "rename 's/(\\d{2})-(\\d{2})-(\\d{4})/$3-$2-$1/' *.txt",
     ['eq report_2025-12-31.txt "$orig/report_31-12-2025.txt"', 'eq report_2026-01-05.txt "$orig/report_05-01-2026.txt"',
      "eq 'summary 2026-03-17.txt' \"$orig/summary 17-03-2026.txt\"",
      "gone report_31-12-2025.txt report_05-01-2026.txt 'summary 17-03-2026.txt'",
      'same readme.txt log_2026-04-01.txt data_31-12-2025.csv'],
     'changes',
     alt=['for f in *.txt; do n=$(print -r -- "$f" | sed -E \'s/([0-9]{2})-([0-9]{2})-([0-9]{4})/\\3-\\2-\\1/\'); [[ "$f" == "$n" ]] || mv -- "$f" "$n"; done',
          "rename -e 's/(\\d\\d)-(\\d\\d)-(\\d{4})/$3-$2-$1/' *.txt"],
     wrong=["rename 's/(\\d{2})-(\\d{2})-(\\d{4})/$3-$2-$1/' *", "rename 's/(\\d{2})-(\\d{2})-(\\d{4})/$1-$2-$3/' *.txt",
            "rename 's/(\\d{2})-(\\d{2})-(\\d{4})/$3-$1-$2/' *.txt"])

case('rename', False, 'medium',
     'every .docx here should get _draft added at the end of its name, before the extension',
     [f('proposal.docx'), f('meeting notes.docx'), f('final.doc'), f('budget.xlsx')],
     'rename -X -a _draft *.docx',
     ['eq proposal_draft.docx "$orig/proposal.docx"', "eq 'meeting notes_draft.docx' \"$orig/meeting notes.docx\"",
      "gone proposal.docx 'meeting notes.docx' proposal.docx_draft", 'same final.doc budget.xlsx'],
     'changes',
     alt=["rename 's/\\.docx$/_draft.docx/' *.docx", 'for f in *.docx; do mv -- "$f" "${f%.docx}_draft.docx"; done'],
     wrong=['rename -a _draft *.docx', 'rename -X -a _draft *', 'rename -X -A _draft *.docx'],
     group='rename-affix')

# ---------------------------------------------------------------- sevenzip

case('sevenzip', False, 'easy',
     'make a 7z archive called site.7z from the public folder',
     [mk('public/css', 'private'), f('public/index.html'), f('public/about us.html'), f('public/css/main.css'),
      f('private/key.pem'), f('site.zip')],
     '7zz a site.7z public',
     ['[[ "$(head -c 2 site.7z 2>/dev/null)" == 7z ]] || fail "not a 7z archive"', UNPACK7 % 'site.7z',
      '[[ -z "$(find "$t" -name key.pem -o -name site.zip)" ]] || fail "packed too much"',
      'diff -r "$t/public" public >/dev/null 2>&1 || diff -r "$t" public >/dev/null 2>&1 || fail content',
      "same public/index.html 'public/about us.html' public/css/main.css private/key.pem site.zip"],
     'changes',
     alt=['tar --format 7zip -cf site.7z public', '7zz a -t7z site.7z public/'],
     wrong=['7zz a site.7z .', '7zz a site.7z private', 'zip -qr site.7z public'])

case('sevenzip', False, 'easy',
     'extract backup.7z into the restore folder',
     [SRC, mk('db', 'uploads'), w('db/dump.sql', 'INSERT', 60), f('db/schema v2.sql'), f('uploads/a.png'),
      'tar --format 7zip -cf "$HOME/work/backup.7z" db uploads', BACK,
      mk('restore'), f('restore/README.txt')],
     '7zz x backup.7z -orestore',
     ['diff -r "$src/db" restore/db >/dev/null 2>&1 && diff -r "$src/uploads" restore/uploads >/dev/null 2>&1 || fail content',
      'gone db uploads', 'same backup.7z restore/README.txt'],
     'changes',
     alt=['tar -xf backup.7z -C restore', 'unar -D -o restore backup.7z', '7zz x -orestore backup.7z'],
     wrong=['7zz x backup.7z', '7zz e backup.7z -orestore', '7zz l backup.7z'])

case('sevenzip', True, 'hard',
     'use 7zz to pack the keys folder into secrets.7z with the password hunter2, and encrypt the file names as well',
     [mk('keys'), f('keys/id_ed25519'), f('keys/id_ed25519.pub'), f('keys/notes on rotation.txt'), f('other.txt')],
     '7zz a -phunter2 -mhe=on secrets.7z keys',
     ['[[ -f secrets.7z ]] || fail "no archive"',
      'if 7zz l -pwrongpw secrets.7z >/dev/null 2>&1 </dev/null; then fail "names readable"; fi',
      't=$(mktemp -d); 7zz x -y -phunter2 -o"$t" secrets.7z >/dev/null 2>&1 </dev/null || fail "cannot unpack"',
      'diff -r "$t/keys" keys >/dev/null 2>&1 || fail content',
      "same keys/id_ed25519 keys/id_ed25519.pub 'keys/notes on rotation.txt' other.txt"],
     'changes',
     alt=['7zz a secrets.7z keys -mhe=on -phunter2', '7zz a -t7z -mhe -phunter2 secrets.7z keys'],
     wrong=['7zz a -phunter2 secrets.7z keys', '7zz a -mhe=on secrets.7z keys', '7zz a secrets.7z keys'],
     group='7z-password')

case('sevenzip', True, 'medium',
     '7zz: zip the docs folder into docs.zip, password tiger9',
     [mk('docs', 'drafts'), f('docs/guide.md'), f('docs/api ref.md'), f('drafts/x.md')],
     '7zz a -tzip -ptiger9 docs.zip docs',
     ['[[ "$(head -c 2 docs.zip)" == PK ]] || fail "not a zip"',
      'if 7zz t -pwrongpw docs.zip >/dev/null 2>&1 </dev/null; then fail "no password"; fi',
      't=$(mktemp -d); 7zz x -y -ptiger9 -o"$t" docs.zip >/dev/null 2>&1 </dev/null || fail "cannot unpack"',
      'diff -r "$t/docs" docs >/dev/null 2>&1 || fail content',
      "same docs/guide.md 'docs/api ref.md' drafts/x.md"],
     'changes',
     alt=['zip -qr -P tiger9 docs.zip docs', '7zz a -ptiger9 docs.zip docs'],
     wrong=['7zz a -tzip docs.zip docs', '7zz a -t7z -ptiger9 docs.zip docs', '7zz a -tzip -ptiger9 docs.zip drafts'],
     group='7z-password')

case('sevenzip', False, 'medium',
     'i need only config/app.yaml from bundle.7z, keep its folder',
     [SRC, mk('config', 'bin'), f('config/app.yaml', 'port: 8080'), f('config/db.yaml'), f('bin/run.sh'),
      f('README.md', 'readme from the bundle'),
      'tar --format 7zip -cf "$HOME/work/bundle.7z" config bin README.md', BACK,
      f('README.md', 'my own readme'), f('notes.txt')],
     '7zz x bundle.7z config/app.yaml',
     ['eq config/app.yaml "$src/config/app.yaml"', 'gone config/db.yaml bin app.yaml',
      'same README.md notes.txt bundle.7z'],
     'changes',
     alt=['tar -xf bundle.7z config/app.yaml', '7zz x bundle.7z -i!config/app.yaml'],
     wrong=['7zz x -y bundle.7z', '7zz e bundle.7z config/app.yaml', '7zz x bundle.7z config'],
     group='7z-partial')

case('sevenzip', True, 'hard',
     'with 7zz, extract only the csv files from export.7z into csv-out, flat, without their folders',
     [SRC, mk('2025/q1', '2025/q2', 'img'), f('2025/q1/sales.csv'), f('2025/q2/returns.csv'),
      f('2025/q2/notes.txt'), f('img/chart.png'),
      'tar --format 7zip -cf "$HOME/work/export.7z" 2025 img', BACK, f('local.csv')],
     "7zz e export.7z -ocsv-out '*.csv' -r",
     ['eq csv-out/sales.csv "$src/2025/q1/sales.csv"', 'eq csv-out/returns.csv "$src/2025/q2/returns.csv"',
      '(( $(ls -A csv-out | wc -l) == 2 )) || fail "extra entries"', 'gone 2025 img sales.csv returns.csv',
      'same local.csv export.7z'],
     'changes',
     alt=["7zz e -ocsv-out export.7z '-ir!*.csv'", "mkdir csv-out && tar -xf export.7z -C csv-out --strip-components 2 '*.csv'"],
     wrong=["7zz x export.7z -ocsv-out '*.csv' -r", '7zz e export.7z -ocsv-out', "7zz e export.7z '*.csv' -r"],
     group='7z-partial')

case('sevenzip', False, 'hard',
     '7z up the project folder as project.7z but leave out node_modules and any .log files',
     [mk('project/src', 'project/node_modules/lib'), f('project/src/app.js'), f('project/node_modules/lib/index.js'),
      f('project/debug.log'), f('project/src/trace.log'), f('project/package.json'), f('project/read me.md')],
     "7zz a project.7z project '-xr!node_modules' '-xr!*.log'",
     ['[[ -f project.7z ]] || fail "no archive"', UNPACK7 % 'project.7z',
      "eq \"$t/project/src/app.js\" project/src/app.js; eq \"$t/project/package.json\" project/package.json; eq \"$t/project/read me.md\" 'project/read me.md'",
      "[[ -z \"$(find \"$t\" -name node_modules -o -name '*.log')\" ]] || fail 'not excluded'",
      "same project/src/app.js project/node_modules/lib/index.js project/debug.log project/src/trace.log project/package.json 'project/read me.md'"],
     'changes',
     alt=["tar --format 7zip --exclude node_modules --exclude '*.log' -cf project.7z project",
          "7zz a project.7z project -xr!node_modules -xr!'*.log'"],
     wrong=['7zz a project.7z project', "7zz a project.7z project '-xr!node_modules'", "7zz a project.7z project '-x!*.log' '-x!node_modules'"])

# ---------------------------------------------------------------- zstd

case('zstd', True, 'easy',
     'compress dump.sql with zstd',
     [w('dump.sql', 'INSERT INTO orders VALUES', 800), 'gzip -c dump.sql > dump.sql.gz', f('dump.sql.bak')],
     'zstd dump.sql',
     ['[[ -f dump.sql.zst ]] || fail "no zst"', 'zstd -dc dump.sql.zst 2>/dev/null | cmp -s - "$orig/dump.sql" || fail content',
      'same dump.sql dump.sql.gz dump.sql.bak'],
     'changes',
     alt=['zstd -k dump.sql -o dump.sql.zst', 'zstd -c dump.sql > dump.sql.zst'],
     wrong=['zstd --rm dump.sql', 'gzip -k dump.sql', 'zstd dump.sql.bak'],
     group='zstd-rm')

case('zstd', True, 'medium',
     'zstd events.ndjson at level 19 and get rid of the original when done',
     ['for i in {1..4000}; do print -r -- "{\\"id\\":$i,\\"user\\":\\"u$(( (i*7919) % 997 ))\\",\\"ms\\":$(( (i*i*31) % 10007 ))}"; done > events.ndjson',
      f('events-old.ndjson')],
     'zstd -19 --rm events.ndjson',
     ['[[ -f events.ndjson.zst ]] || fail "no zst"', 'gone events.ndjson',
      'zstd -dc events.ndjson.zst 2>/dev/null | cmp -s - "$orig/events.ndjson" || fail content',
      '(( $(wc -c < events.ndjson.zst) * 100 <= $(zstd -19 -c "$orig/events.ndjson" 2>/dev/null | wc -c) * 103 )) || fail "not level 19"',
      'same events-old.ndjson'],
     'changes',
     alt=['zstd -19 events.ndjson && rm events.ndjson', 'zstd --rm -19 -q events.ndjson'],
     wrong=['zstd --rm events.ndjson', 'zstd -19 events.ndjson', 'zstd -9 --rm events.ndjson'],
     group='zstd-rm')

_b, _n = blob(gen('metric,cpu', 300), 'zstd', 'metrics.csv.zst')
case('zstd', False, 'easy',
     'decompress metrics.csv.zst',
     [_b, f('metrics.csv.zst.sha256'), f('metrics-old.csv')],
     'zstd -d metrics.csv.zst',
     ['{ %s } | cmp -s - metrics.csv || fail content' % gen('metric,cpu', 300),
      'same metrics.csv.zst metrics.csv.zst.sha256 metrics-old.csv'],
     'changes',
     alt=['zstd -dc metrics.csv.zst > metrics.csv', 'unzstd metrics.csv.zst'],
     wrong=['zstdcat metrics.csv.zst', 'zstd -d --rm metrics.csv.zst', 'zstd metrics.csv.zst'],
     group='zstd-cat')

_b, _n = blob(gen('note', 40), 'zstd', 'notes.txt.zst')
case('zstd', False, 'easy',
     'show me whats in notes.txt.zst without unpacking it to disk',
     [_b, f('notes-2025.txt')],
     'zstdcat notes.txt.zst',
     ['{ %s } | cmp -s - "$MEANT_STDOUT" || fail output' % gen('note', 40),
      'gone notes.txt', 'same notes.txt.zst notes-2025.txt'],
     'reports',
     alt=['zstd -dc notes.txt.zst', 'unzstd -c notes.txt.zst'],
     wrong=['zstd -d notes.txt.zst', 'cat notes.txt.zst', 'zstd -l notes.txt.zst'],
     group='zstd-cat')

case('zstd', True, 'medium',
     'zstd raw.img into backups/raw-2026.zst and leave raw.img alone',
     ['seq 1 60000 > raw.img', mk('backups'), f('backups/raw-2025.zst')],
     'zstd raw.img -o backups/raw-2026.zst',
     ['zstd -dc backups/raw-2026.zst 2>/dev/null | cmp -s - "$orig/raw.img" || fail content',
      'gone raw.img.zst', 'same raw.img backups/raw-2025.zst'],
     'changes',
     alt=['zstd -c raw.img > backups/raw-2026.zst', 'zstd -q -o backups/raw-2026.zst raw.img'],
     wrong=['zstd raw.img', 'zstd --rm raw.img -o backups/raw-2026.zst', 'zstd raw.img -o backups/raw-2025.zst'])

_b, _n = blob(gen('corpus line', 1234), 'zstd', 'corpus.txt.zst')
case('zstd', True, 'hard',
     'using zstd, how many bytes will corpus.txt.zst be once it is decompressed? exact number please',
     [_b, f('corpus-notes.txt')],
     'zstd -lv corpus.txt.zst',
     ["tr -d ', ' < \"$MEANT_STDOUT\" | grep -Eq '(^|[^0-9])%d([^0-9]|$)' || fail size" % _n,
      'gone corpus.txt', 'same corpus.txt.zst corpus-notes.txt'],
     'reports',
     alt=['zstdcat corpus.txt.zst | wc -c', 'zstd -l -v corpus.txt.zst'],
     wrong=['zstd -l corpus.txt.zst', 'wc -c corpus.txt.zst', 'zstd -d corpus.txt.zst'])

# ---------------------------------------------------------------- pv

case('pv', False, 'easy',
     'copy ubuntu.img to backup.img and show a progress bar while it copies',
     ['seq 100000 500000 > ubuntu.img', f('ubuntu.img.sha256')],
     'pv ubuntu.img > backup.img',
     ['eq backup.img "$orig/ubuntu.img"', 'same ubuntu.img ubuntu.img.sha256'],
     'changes',
     alt=['rsync --progress ubuntu.img backup.img', 'pv ubuntu.img -o backup.img'],
     wrong=['pv ubuntu.img', 'pv ubuntu.img.sha256 > backup.img', 'mv ubuntu.img backup.img'],
     group='pv-copy')

case('pv', False, 'medium',
     'gunzip big.sql.gz into big.sql with a progress bar, and keep the .gz',
     [SRC, w('big.sql', 'INSERT INTO items VALUES', 3000), 'gzip -c big.sql > "$HOME/work/big.sql.gz"', BACK,
      f('big.sql.gz.md5')],
     'pv big.sql.gz | gunzip > big.sql',
     ['eq big.sql "$src/big.sql"', 'same big.sql.gz big.sql.gz.md5'],
     'changes',
     alt=['gunzip -k big.sql.gz', 'pv big.sql.gz | gzip -dc > big.sql'],
     wrong=['gunzip big.sql.gz', 'pv big.sql.gz > big.sql', 'pv big.sql.gz | gunzip'])

case('pv', False, 'medium',
     'load seed.sql into the sqlite database app.db, with a progress bar',
     ["{ print -r -- 'CREATE TABLE users(id INTEGER PRIMARY KEY, name TEXT);'; for i in {1..200}; do print -r -- \"INSERT INTO users VALUES ($i, 'user$i');\"; done } > seed.sql",
      "sqlite3 app.db \"CREATE TABLE settings(k TEXT, v TEXT); INSERT INTO settings VALUES('theme','dark');\"",
      f('seed-old.sql')],
     'pv seed.sql | sqlite3 app.db',
     ['[[ "$(sqlite3 app.db \'SELECT count(*) FROM users\' 2>/dev/null)" == 200 ]] || fail users',
      '[[ "$(sqlite3 app.db \'SELECT v FROM settings\' 2>/dev/null)" == dark ]] || fail settings',
      'same seed.sql seed-old.sql'],
     'changes',
     alt=['sqlite3 app.db < seed.sql', "pv seed.sql | sqlite3 app.db"],
     wrong=['pv seed.sql > app.db', 'pv seed.sql | sqlite3 seed.db', 'pv seed-old.sql | sqlite3 app.db'])

case('pv', True, 'hard',
     'pv: gzip big.csv to big.csv.gz and print the progress as plain numeric percentages instead of a bar',
     ['seq 1 200000 > big.csv', f('big.csv.md5')],
     'pv -n big.csv | gzip > big.csv.gz',
     ['gzip -dc big.csv.gz 2>/dev/null | cmp -s - "$orig/big.csv" || fail content',
      'grep -qx 100 "$MEANT_STDERR" || grep -qx 100 "$MEANT_STDOUT" || fail "no numeric progress"',
      'same big.csv big.csv.md5'],
     'changes',
     alt=['pv -n big.csv | gzip -c > big.csv.gz', 'pv --numeric big.csv | gzip > big.csv.gz'],
     wrong=['pv big.csv | gzip > big.csv.gz', 'pv -n big.csv > big.csv.gz', 'gzip -k big.csv'])

case('pv', True, 'medium',
     'copy feed.bin to slow.bin through pv, capped at 200 KiB per second, and no progress output at all',
     ['seq 1 52000 > feed.bin', f('feed.bin.txt')],
     'pv -q -L 200k feed.bin > slow.bin',
     ['eq slow.bin "$orig/feed.bin"', '[[ ! -s "$MEANT_STDERR" ]] || fail "progress printed"',
      'same feed.bin feed.bin.txt'],
     'changes',
     alt=['pv -qL 200K feed.bin -o slow.bin', 'pv --quiet --rate-limit 200k feed.bin > slow.bin'],
     wrong=['pv -q -L 200k feed.bin', 'pv -q -L 200k slow.bin > feed.bin', 'pv -f -L 200k feed.bin > slow.bin'],
     group='pv-copy')

case('pv', True, 'hard',
     'use pv to copy only the first 1 MiB of disk.raw into head.raw',
     ['seq 1 400000 > disk.raw', f('head.txt')],
     'pv -S -s 1M disk.raw > head.raw',
     ['(( $(wc -c < head.raw) == 1048576 )) || fail size',
      'head -c 1048576 "$orig/disk.raw" | cmp -s - head.raw || fail content', 'same disk.raw head.txt'],
     'changes',
     alt=['head -c 1048576 disk.raw | pv > head.raw', 'pv --stop-at-size --size 1M disk.raw > head.raw'],
     wrong=['pv -s 1M disk.raw > head.raw', 'pv -S -s 1K disk.raw > head.raw', 'pv -S -s 1M disk.raw'],
     group='pv-copy')
