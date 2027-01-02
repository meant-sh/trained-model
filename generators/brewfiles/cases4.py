"""Cases for xz, lz4, pigz and unar."""
from common import case, f, w, mk, q, gen, blob, local

SRC = 'mkdir -p "$HOME/.src" && cd "$HOME/.src"'
BACK = 'cd "$HOME/work"'

# ---------------------------------------------------------------- xz

case('xz', True, 'easy',
     'xz access.log but keep the original file',
     [w('access.log', 'GET /home', 600), w('access.log.1', 'GET /old', 50)],
     'xz -k access.log',
     ['xz -dc access.log.xz 2>/dev/null | cmp -s - "$orig/access.log" || fail content', 'same access.log access.log.1'],
     'changes',
     alt=['xz -c access.log > access.log.xz', 'xz --keep access.log'],
     wrong=['xz access.log', 'xz -k access.log.1', 'gzip -k access.log'],
     group='xz-keep')

case('xz', True, 'easy',
     'compress trace.out with xz, i dont need the uncompressed file after',
     [w('trace.out', 'syscall', 600), w('trace.out.old', 'syscall-old', 50)],
     'xz trace.out',
     ['xz -dc trace.out.xz 2>/dev/null | cmp -s - "$orig/trace.out" || fail content', 'gone trace.out', 'same trace.out.old'],
     'changes',
     alt=['xz -k trace.out && rm trace.out', 'xz -z trace.out'],
     wrong=['xz -k trace.out', 'xz trace.out.old', 'rm trace.out'],
     group='xz-keep')

_b, _n = blob(gen('fw block', 300), 'xz', 'firmware.bin.xz')
case('xz', False, 'medium',
     'decompress firmware.bin.xz but keep the compressed file too',
     [_b, f('firmware.bin.xz.sig'), f('firmware-old.bin')],
     'unxz -k firmware.bin.xz',
     ['{ %s } | cmp -s - firmware.bin || fail content' % gen('fw block', 300),
      'same firmware.bin.xz firmware.bin.xz.sig firmware-old.bin'],
     'changes',
     alt=['xz -dc firmware.bin.xz > firmware.bin', 'xz -dk firmware.bin.xz'],
     wrong=['unxz firmware.bin.xz', 'xzcat firmware.bin.xz', 'xz -k firmware.bin.xz'])

_b, _n = blob(gen('tar member', 1777), 'xz', 'data.tar.xz')
case('xz', True, 'hard',
     'use xz to tell me the exact uncompressed size of data.tar.xz in bytes',
     [_b, f('data.tar.xz.txt')],
     'xz --robot --list data.tar.xz',
     ["tr -d ', ' < \"$MEANT_STDOUT\" | grep -Eq '(^|[^0-9])%d([^0-9]|$)' || fail size" % _n,
      'gone data.tar', 'same data.tar.xz data.tar.xz.txt'],
     'reports',
     alt=['xz -lv data.tar.xz', 'xzcat data.tar.xz | wc -c'],
     wrong=['xz -l data.tar.xz', 'wc -c data.tar.xz', 'xz -d data.tar.xz'])

_snip = ('for i in {1..500}; do if (( i % 9 == 0 )); then print -r -- "$i ERROR disk full"; '
         'elif (( i % 14 == 0 )); then print -r -- "$i warn: error rate high"; else print -r -- "$i INFO ok"; fi; done')
_b, _n = blob(_snip, 'xz', 'app.log.xz')
_count = sum(1 for i in range(1, 501) if i % 9 == 0)
case('xz', False, 'medium',
     "how many lines in app.log.xz contain ERROR in capitals? don't leave a decompressed copy lying around",
     [_b, f('app.log.1')],
     'xzcat app.log.xz | grep -c ERROR',
     ["[[ \"$(tr -d ' \\n' < \"$MEANT_STDOUT\")\" == %d ]] || fail count" % _count, 'gone app.log',
      'same app.log.xz app.log.1'],
     'reports',
     alt=['xz -dc app.log.xz | grep ERROR | wc -l', 'xzcat app.log.xz | grep -c ERROR'],
     wrong=['grep -c ERROR app.log.xz', 'xzcat app.log.xz | grep -ci error', 'xzcat app.log.xz | grep ERROR'])

case('xz', True, 'medium',
     'xz notes.md into archive/notes.md.xz and leave notes.md where it is',
     [w('notes.md', '- item', 200), mk('archive'), f('archive/old-notes.md.xz')],
     'xz -c notes.md > archive/notes.md.xz',
     ['xz -dc archive/notes.md.xz 2>/dev/null | cmp -s - "$orig/notes.md" || fail content',
      'gone notes.md.xz', 'same notes.md archive/old-notes.md.xz'],
     'changes',
     alt=['xz -k notes.md && mv notes.md.xz archive/', 'xz --stdout notes.md > archive/notes.md.xz'],
     wrong=['xz -k notes.md', 'xz notes.md && mv notes.md.xz archive/', 'cp notes.md archive/notes.md.xz'])

# ---------------------------------------------------------------- lz4

case('lz4', True, 'easy',
     'compress snapshot.db with lz4',
     [w('snapshot.db', 'row', 900), f('snapshot.db.bak')],
     'lz4 snapshot.db snapshot.db.lz4',
     ['lz4 -dc snapshot.db.lz4 2>/dev/null | cmp -s - "$orig/snapshot.db" || fail content',
      'same snapshot.db snapshot.db.bak'],
     'changes',
     alt=['lz4 snapshot.db', 'lz4 -m snapshot.db', 'lz4 -c snapshot.db > snapshot.db.lz4'],
     wrong=['lz4 --rm snapshot.db snapshot.db.lz4', 'lz4 snapshot.db.bak snapshot.db.lz4', 'gzip -k snapshot.db'],
     group='lz4-overwrite')

_b, _n = blob(gen('frame', 300), 'lz4', 'video.raw.lz4')
case('lz4', False, 'easy',
     'unpack video.raw.lz4 back to video.raw',
     [_b, f('video.raw.lz4.txt'), f('video-old.raw')],
     'lz4 -d video.raw.lz4 video.raw',
     ['{ %s } | cmp -s - video.raw || fail content' % gen('frame', 300),
      'same video.raw.lz4 video.raw.lz4.txt video-old.raw'],
     'changes',
     alt=['unlz4 video.raw.lz4', 'lz4 -dc video.raw.lz4 > video.raw', 'lz4 video.raw.lz4 video.raw'],
     wrong=['lz4cat video.raw.lz4', 'lz4 -d --rm video.raw.lz4 video.raw', 'lz4 -z video.raw.lz4 video.raw'],
     group='lz4-cat')

case('lz4', True, 'medium',
     'lz4 every .json file in cache into its own .lz4 and delete the originals',
     [mk('cache/sub'), w('cache/a.json', '{"a":', 100), w('cache/user 42.json', '{"u":', 100),
      f('cache/index.db'), f('cache/sub/deep.json'), f('top.json')],
     'lz4 -m --rm cache/*.json',
     ['lz4 -dc cache/a.json.lz4 2>/dev/null | cmp -s - "$orig/cache/a.json" || fail a',
      "lz4 -dc 'cache/user 42.json.lz4' 2>/dev/null | cmp -s - \"$orig/cache/user 42.json\" || fail user",
      "gone cache/a.json 'cache/user 42.json'", 'same cache/index.db cache/sub/deep.json top.json'],
     'changes',
     alt=['for g in cache/*.json; do lz4 -q --rm "$g" "$g.lz4"; done', 'lz4 --rm -m cache/*.json'],
     wrong=['lz4 -m cache/*.json', 'lz4 -m --rm cache/*', 'lz4 -m --rm cache/**/*.json *.json'])

case('lz4', True, 'medium',
     'compress index.bin with lz4 at its highest compression level. the original stays',
     ['for i in {1..4000}; do print -r -- "{\\"id\\":$i,\\"user\\":\\"u$(( (i*7919) % 997 ))\\",\\"ms\\":$(( (i*i*31) % 10007 ))}"; done > index.bin',
      f('index.bin.md5')],
     'lz4 --best index.bin index.bin.lz4',
     ['lz4 -dc index.bin.lz4 2>/dev/null | cmp -s - "$orig/index.bin" || fail content',
      '(( $(wc -c < index.bin.lz4) <= $(lz4 -12 -c "$orig/index.bin" 2>/dev/null | wc -c) + 16 )) || fail "not the highest level"',
      'same index.bin index.bin.md5'],
     'changes',
     alt=['lz4 -12 index.bin index.bin.lz4', 'lz4 --best -c index.bin > index.bin.lz4'],
     wrong=['lz4 index.bin index.bin.lz4', 'lz4 -9 index.bin index.bin.lz4', 'lz4 --best --rm index.bin index.bin.lz4'])

_b, _n = blob(gen('event', 120), 'lz4', 'events.log.lz4')
case('lz4', False, 'medium',
     'print the first 3 lines of events.log.lz4',
     [_b, f('events.log.1')],
     'lz4cat events.log.lz4 | head -3',
     ['{ %s } | head -3 | cmp -s - "$MEANT_STDOUT" || fail output' % gen('event', 120),
      'gone events.log', 'same events.log.lz4 events.log.1'],
     'reports',
     alt=['lz4 -dc events.log.lz4 | head -n 3', "lz4cat events.log.lz4 | sed -n '1,3p'"],
     wrong=['head -3 events.log.lz4', 'lz4cat events.log.lz4', 'lz4cat events.log.lz4 | tail -3'],
     group='lz4-cat')

_b, _n = blob(gen('stale', 50), 'lz4', 'report.csv.lz4')
case('lz4', True, 'hard',
     'the report.csv.lz4 in this folder is stale. compress report.csv again with lz4 and overwrite it',
     [_b, w('report.csv', 'fresh', 300), f('report-2025.csv')],
     'lz4 -f report.csv report.csv.lz4',
     ['lz4 -dc report.csv.lz4 2>/dev/null | cmp -s - "$orig/report.csv" || fail content',
      'same report.csv report-2025.csv'],
     'changes',
     alt=['lz4 -c report.csv > report.csv.lz4', 'rm report.csv.lz4 && lz4 report.csv report.csv.lz4'],
     wrong=['lz4 report.csv report.csv.lz4', 'lz4 -f --rm report.csv report.csv.lz4', 'lz4 -f report.csv.lz4 report.csv'],
     group='lz4-overwrite')

# ---------------------------------------------------------------- pigz

case('pigz', True, 'easy',
     'pigz big.tsv using 4 threads, no need to keep the uncompressed file',
     ['seq 1 80000 > big.tsv', f('big.tsv.md5')],
     'pigz -p 4 big.tsv',
     ['gzip -dc big.tsv.gz 2>/dev/null | cmp -s - "$orig/big.tsv" || fail content', 'gone big.tsv', 'same big.tsv.md5'],
     'changes',
     alt=['gzip big.tsv', 'pigz --processes 4 big.tsv'],
     wrong=['pigz -k -p 4 big.tsv', 'pigz -p 4 big.tsv.md5', 'rm big.tsv'],
     group='pigz-keep')

case('pigz', True, 'easy',
     'schema.sql -> schema.sql.gz with pigz, and the .sql must stay',
     [w('schema.sql', 'CREATE TABLE t', 300), f('schema-v1.sql')],
     'pigz -k schema.sql',
     ['gzip -dc schema.sql.gz 2>/dev/null | cmp -s - "$orig/schema.sql" || fail content', 'same schema.sql schema-v1.sql'],
     'changes',
     alt=['pigz -c schema.sql > schema.sql.gz', 'gzip -k schema.sql'],
     wrong=['pigz schema.sql', 'pigz -k schema-v1.sql', 'pigz -kz schema.sql'],
     group='pigz-keep')

case('pigz', False, 'easy',
     'I want matrix.mtx back out of matrix.mtx.gz without losing the .gz',
     [SRC, w('matrix.mtx', '3 4', 400), 'gzip -c matrix.mtx > "$HOME/work/matrix.mtx.gz"', BACK, f('matrix-small.mtx')],
     'pigz -dk matrix.mtx.gz',
     ['eq matrix.mtx "$src/matrix.mtx"', 'same matrix.mtx.gz matrix-small.mtx'],
     'changes',
     alt=['gunzip -k matrix.mtx.gz', 'unpigz -k matrix.mtx.gz', 'pigz -dc matrix.mtx.gz > matrix.mtx'],
     wrong=['pigz -d matrix.mtx.gz', 'pigz -dc matrix.mtx.gz', 'pigz -k matrix.mtx.gz'])

case('pigz', True, 'medium',
     'pigz every file under exports, subfolders too',
     [mk('exports/2025', 'others'), w('exports/jan.csv', 'jan', 100), w('exports/feb final.csv', 'feb', 100),
      w('exports/2025/dec.csv', 'dec', 100), 'print -r -- packed | gzip -c > exports/2025/already.csv.gz',
      f('others/raw.csv')],
     'pigz -r exports',
     ['gzip -dc exports/jan.csv.gz 2>/dev/null | cmp -s - "$orig/exports/jan.csv" || fail jan',
      "gzip -dc 'exports/feb final.csv.gz' 2>/dev/null | cmp -s - \"$orig/exports/feb final.csv\" || fail feb",
      'gzip -dc exports/2025/dec.csv.gz 2>/dev/null | cmp -s - "$orig/exports/2025/dec.csv" || fail dec',
      "gone exports/jan.csv 'exports/feb final.csv' exports/2025/dec.csv",
      'same exports/2025/already.csv.gz others/raw.csv'],
     'changes',
     alt=['gzip -r exports', 'pigz --recursive exports'],
     wrong=['pigz exports/*', 'pigz -r .', 'pigz -rk exports'])

case('pigz', False, 'medium',
     'tar up the dataset folder and gzip it on all cores into dataset.tar.gz',
     [mk('dataset/train', 'dataset/test'), w('dataset/train/a.csv', 'a', 300), w('dataset/test/b.csv', 'b', 300),
      f('dataset/READ ME.txt'), f('dataset.tar.gz.old')],
     'tar -cf - dataset | pigz > dataset.tar.gz',
     ['gzip -t dataset.tar.gz 2>/dev/null || fail "not gzip"',
      't=$(mktemp -d); tar -xzf dataset.tar.gz -C "$t" 2>/dev/null || fail "cannot unpack"',
      'diff -r "$t/dataset" dataset >/dev/null 2>&1 || fail content',
      "same dataset/train/a.csv dataset/test/b.csv 'dataset/READ ME.txt' dataset.tar.gz.old"],
     'changes',
     alt=['tar -czf dataset.tar.gz dataset', 'gtar -I pigz -cf dataset.tar.gz dataset'],
     wrong=['tar -cf dataset.tar.gz dataset', 'pigz -r dataset', 'tar -cf - dataset | pigz'])

case('pigz', True, 'hard',
     'use pigz to make a single-file zip of ledger.csv, and keep the csv',
     [w('ledger.csv', '2026-01-01,debit', 300), f('ledger-2025.csv')],
     'pigz -K -k ledger.csv',
     ['[[ "$(head -c 2 ledger.csv.zip)" == PK ]] || fail "not a zip"',
      'unzip -p ledger.csv.zip 2>/dev/null | cmp -s - "$orig/ledger.csv" || fail content', 'same ledger.csv ledger-2025.csv'],
     'changes',
     alt=['zip -q ledger.csv.zip ledger.csv', 'pigz -kK ledger.csv'],
     wrong=['pigz -k ledger.csv', 'pigz -K ledger.csv', 'pigz -K -k ledger-2025.csv'])

# ---------------------------------------------------------------- unar

case('unar', False, 'easy',
     'put the contents of archive.zip in the out folder',
     [SRC, mk('site/img'), f('site/index.html'), f('site/img/logo v2.png'),
      'zip -qr "$HOME/work/archive.zip" site', BACK, mk('out'), f('out/keep.txt')],
     'unar -o out archive.zip',
     ['diff -r "$src/site" out/site >/dev/null 2>&1 || fail content', 'gone site', 'same out/keep.txt archive.zip'],
     'changes',
     alt=['unzip -q archive.zip -d out', 'unar -output-directory out archive.zip', '7zz x archive.zip -oout'],
     wrong=['unar archive.zip', 'lsar archive.zip', 'unar -o site archive.zip'])

case('unar', True, 'medium',
     'unar pics.zip straight into this folder, no containing folder',
     [SRC, f('a.png'), f('b c.png'), f('readme.txt'), 'zip -q "$HOME/work/pics.zip" a.png "b c.png" readme.txt', BACK,
      f('notes.txt')],
     'unar -D pics.zip',
     ['eq a.png "$src/a.png"', "eq 'b c.png' \"$src/b c.png\"", 'eq readme.txt "$src/readme.txt"',
      'gone pics', 'same notes.txt pics.zip'],
     'changes',
     alt=['unzip -q pics.zip', 'unar -no-directory pics.zip'],
     wrong=['unar pics.zip', 'unar -d pics.zip', 'unar -D -o pics pics.zip'],
     group='unar-dir')

case('unar', True, 'medium',
     "unar single.zip and make sure it lands in its own containing folder, even though there's only one file inside",
     [SRC, f('manual.pdf'), 'zip -q "$HOME/work/single.zip" manual.pdf', BACK, f('manual-old.pdf')],
     'unar -d single.zip',
     ['eq single/manual.pdf "$src/manual.pdf"', 'gone manual.pdf', 'same manual-old.pdf single.zip'],
     'changes',
     alt=['unzip -q single.zip -d single', 'unar -force-directory single.zip'],
     wrong=['unar single.zip', 'unar -D single.zip', 'unar -d -o out single.zip'],
     group='unar-dir')

case('unar', False, 'easy',
     "what's inside mystery.tar.bz2? just list it, don't extract anything",
     [SRC, mk('backup/site files'), f('backup/db.sqlite'), f('backup/site files/index.php'), f('backup/cron.txt'),
      'tar -cjf "$HOME/work/mystery.tar.bz2" backup', BACK, f('mystery.txt')],
     'lsar mystery.tar.bz2',
     ['has db.sqlite index.php cron.txt', 'gone backup mystery.tar mystery', 'same mystery.tar.bz2 mystery.txt'],
     'reports',
     alt=['tar -tjf mystery.tar.bz2', 'lsar -l mystery.tar.bz2'],
     wrong=['unar mystery.tar.bz2', 'ls', 'bunzip2 -k mystery.tar.bz2'],
     group='lsar')

case('unar', True, 'hard',
     'use lsar to write the listing of pack.zip as JSON to pack.json',
     [SRC, mk('pack'), f('pack/alpha.txt'), f('pack/beta data.csv'), 'zip -qr "$HOME/work/pack.zip" pack', BACK,
      f('pack.json.old')],
     'lsar -j pack.zip > pack.json',
     ["node -e 'JSON.parse(require(\"fs\").readFileSync(\"pack.json\",\"utf8\"))' 2>/dev/null || fail 'not json'",
      "grep -qF alpha.txt pack.json && grep -qF 'beta data.csv' pack.json || fail names",
      'gone pack', 'same pack.zip pack.json.old'],
     'changes',
     alt=['lsar -json pack.zip > pack.json', 'lsar -ja pack.zip > pack.json'],
     wrong=['lsar pack.zip > pack.json', 'lsar -j pack.zip', 'lsar -l pack.zip > pack.json'],
     group='lsar')

case('unar', False, 'medium',
     'extract locked.zip here, the password is opensesame',
     [SRC, mk('vault'), f('vault/codes.txt'), f('vault/plan b.txt'),
      'zip -q -r -P opensesame "$HOME/work/locked.zip" vault', BACK, f('codes.txt', 'my own codes')],
     'unar -p opensesame locked.zip',
     ['diff -r "$src/vault" vault >/dev/null 2>&1 || fail content', 'same codes.txt locked.zip'],
     'changes',
     alt=['unzip -q -P opensesame locked.zip', '7zz x -popensesame locked.zip', 'unar -password opensesame locked.zip'],
     wrong=['unar locked.zip', 'unar -p sesame locked.zip', 'lsar -p opensesame locked.zip'])

case('unar', False, 'hard',
     'unpack patch.zip into this folder with no wrapper folder, and overwrite the files that already exist',
     [SRC, f('app.cfg', 'version = 2'), f('VERSION', '2.0.0'), f('new-module.py'),
      'zip -q "$HOME/work/patch.zip" app.cfg VERSION new-module.py', BACK,
      f('app.cfg', 'version = 1'), f('VERSION', '1.9.4'), f('local.cfg')],
     'unar -f -D patch.zip',
     ['eq app.cfg "$src/app.cfg"', 'eq VERSION "$src/VERSION"', 'eq new-module.py "$src/new-module.py"',
      'gone patch', 'same local.cfg patch.zip'],
     'changes',
     alt=['unzip -qo patch.zip', 'unar -force-overwrite -no-directory patch.zip', '7zz x -y patch.zip'],
     wrong=['unar -D patch.zip', 'unar -f patch.zip', 'unar -s -D patch.zip'])
