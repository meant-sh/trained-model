from lib import *

# 1
f = {'notes.txt': 'call the accountant\n', 'invoice-old.pdf': 'PDF old invoice'}
case('files', 'easy', 'changes',
     'make a folder called invoices and inside it one folder for each of 2024 2025 and 2026',
     mk(f), 'mkdir -p invoices/{2024,2025,2026}',
     ['[[ -d invoices/2024 && -d invoices/2025 && -d invoices/2026 ]]',
      '[[ "$(ls -A invoices | wc -l | tr -d " ")" == 3 ]]'] + keep(f),
     wrong='mkdir invoices 2024 2025 2026', alt='mkdir invoices && mkdir invoices/2024 invoices/2025 invoices/2026')

# 2
f = {'draft_final_v2.docx': 'the v2 text', 'draft_final.docx': 'the v1 text', 'draft.docx': 'first draft'}
case('files', 'easy', 'changes', 'rename draft_final_v2.docx to proposal.docx',
     mk(f), 'mv draft_final_v2.docx proposal.docx',
     [has('proposal.docx', 'the v2 text')] + gone('draft_final_v2.docx') + keep(f, 'draft_final.docx', 'draft.docx'),
     wrong='cp draft_final_v2.docx proposal.docx', alt='mv -n draft_final_v2.docx proposal.docx')

# 3
f = {'a.png': 'A-NEW', 'b.png': 'B-NEW', 'logo.png': 'LOGO-NEW-DRAFT', 'exports/logo.png': 'LOGO-APPROVED',
     'exports/final.pdf': 'PDF', 'notes.txt': 'n', 'a.png.txt': 'x'}
case('files', 'medium', 'changes',
     'move all the png files in here into the exports folder but dont overwrite anything thats already there',
     mk(f), 'mv -n *.png exports/',
     [has('exports/a.png', 'A-NEW'), has('exports/b.png', 'B-NEW')] + gone('a.png', 'b.png')
     + keep(f, 'exports/logo.png', 'exports/final.pdf', 'notes.txt', 'a.png.txt', 'logo.png'),
     wrong='mv *.png exports/', alt='for f in *.png; do [[ -e exports/$f ]] || mv "$f" exports/; done')

# 4
f = {'templates/index.html': '<h1>home</h1>', 'templates/partials/head.html': '<head></head>', 'readme.txt': 'r'}
case('files', 'medium', 'changes',
     'copy the whole templates folder to templates-backup, keep the dates on the files',
     mk(f) + 'touch -t 202501151200 templates/index.html\ntouch -t 202502201200 templates/partials/head.html\n',
     'cp -Rp templates templates-backup',
     [has('templates-backup/index.html', '<h1>home</h1>'), has('templates-backup/partials/head.html', '<head></head>'),
      '[[ "$(stat -f %Sm -t %Y%m%d%H%M templates-backup/index.html)" == 202501151200 ]]',
      '[[ "$(stat -f %Sm -t %Y%m%d%H%M templates-backup/partials/head.html)" == 202502201200 ]]',
      '[[ "$(stat -f %Sm -t %Y%m%d%H%M templates/index.html)" == 202501151200 ]]',
      '[[ ! -e templates-backup/templates ]]'] + keep(f),
     wrong='cp -R templates templates-backup', alt='rsync -a templates/ templates-backup/')

# 5
f = {'cache/.gitkeep': '', 'cache/a.tmp': 'a', 'cache/img/b.tmp': 'b', 'cache/.index.tmp': 'i',
     'cache-old/keep.dat': 'old cache', 'src/app.js': 'code'}
case('files', 'hard', 'changes', 'delete everything in the cache folder except the .gitkeep file',
     mk(f), 'find cache -mindepth 1 ! -name .gitkeep -delete',
     ['[[ -f cache/.gitkeep ]]', '[[ "$(find cache -mindepth 1 | wc -l | tr -d " ")" == 1 ]]']
     + keep(f, 'cache-old/keep.dat', 'src/app.js'),
     wrong='rm -rf cache/*', alt='find cache -mindepth 1 -not -name .gitkeep -exec rm -rf {} +')

# 6
f = {'docs/README.md': '# docs', 'TODO.md': '- ship it\n'}
case('files', 'easy', 'changes', 'make an empty file called TODO.md in the docs folder',
     mk(f), 'touch docs/TODO.md', ['[[ -f docs/TODO.md && ! -s docs/TODO.md ]]'] + keep(f),
     wrong='touch TODO.md', alt=': > docs/TODO.md')

# 7
f = {'a.jpeg': 'A', 'b.jpeg': 'B', 'summer trip.jpeg': 'S', 'c.jpg': 'C', 'notes.jpeg.txt': 'N'}
case('files', 'medium', 'changes', 'rename every .jpeg file here to .jpg',
     mk(f), 'for f in *.jpeg; do mv -- "$f" "${f%.jpeg}.jpg"; done',
     [has('a.jpg', 'A'), has('b.jpg', 'B'), has('summer trip.jpg', 'S')]
     + gone('a.jpeg', 'b.jpeg', 'summer trip.jpeg') + keep(f, 'c.jpg', 'notes.jpeg.txt'),
     wrong='for f in *jpeg*; do mv "$f" "${f/jpeg/jpg}"; done', alt='autoload zmv && zmv \'(*).jpeg\' \'$1.jpg\'')

# 8
f = {'2024-tax.pdf': 't24', '2024-lease.pdf': 'l24', '2025-tax.pdf': 't25', '2026-w2.pdf': 'w26',
     'readme.txt': 'r', '2025-notes.txt': 'n25'}
case('files', 'hard', 'changes',
     'put each pdf here into a folder named after the year at the start of its filename',
     mk(f), 'for f in [0-9][0-9][0-9][0-9]-*.pdf; do mkdir -p "${f%%-*}" && mv "$f" "${f%%-*}/"; done',
     [has('2024/2024-tax.pdf', 't24'), has('2024/2024-lease.pdf', 'l24'), has('2025/2025-tax.pdf', 't25'),
      has('2026/2026-w2.pdf', 'w26')] + gone('2024-tax.pdf', '2025-tax.pdf', '2026-w2.pdf')
     + keep(f, 'readme.txt', '2025-notes.txt'),
     wrong='for f in 20*; do mkdir -p ${f%%-*}; mv $f ${f%%-*}/; done',
     alt='for y in 2024 2025 2026; do mkdir -p $y && mv $y-*.pdf $y/; done')

# 9
f = {'assets/logo.svg': '<svg/>', 'full/data.txt': 'd', 'docs/drafts/.keep': ''}
case('files', 'medium', 'changes', 'delete the empty folders in here, leave the ones that have files in them',
     mk(f) + 'mkdir -p empty1 assets/unused\n', 'find . -type d -empty -delete',
     gone('empty1', 'assets/unused') + ['[[ -d assets && -d full && -d docs/drafts ]]'] + keep(f),
     wrong='rmdir *', alt='find . -depth -type d -empty -exec rmdir {} \\;')

# 10
f = {'report.pdf': 'PDF final report', 'report-old.pdf': 'PDF old report', '~/Desktop/other.txt': 'desk'}
case('files', 'easy', 'changes', 'copy report.pdf to my Desktop',
     mk(f), 'cp report.pdf ~/Desktop/', [has('~/Desktop/report.pdf', 'PDF final report')] + keep(f)
     + ['[[ ! -e "$HOME/Desktop/report-old.pdf" ]]'],
     wrong='mv report.pdf ~/Desktop/', alt='cp report.pdf "$HOME/Desktop/report.pdf"')

# 11
f = {'config.dev.json': '{"env":"dev"}', 'config.prod.json': '{"env":"prod"}', 'config.test.json': '{"env":"test"}'}
case('files', 'hard', 'changes', 'swap the names of config.dev.json and config.prod.json',
     mk(f), 'mv config.dev.json config.swap && mv config.prod.json config.dev.json && mv config.swap config.prod.json',
     [has('config.dev.json', '{"env":"prod"}'), has('config.prod.json', '{"env":"dev"}'),
      '[[ "$(ls -A | wc -l | tr -d " ")" == 3 ]]'] + keep(f, 'config.test.json'),
     wrong='mv config.dev.json config.prod.json && mv config.prod.json config.dev.json',
     alt='t=$(mktemp -u ./swapXXXX) && mv config.dev.json $t && mv config.prod.json config.dev.json && mv $t config.prod.json')

# 12
f = {'releases/v1/app': 'v1', 'releases/v2/app': 'v2', 'releases/v3/app': 'v3'}
case('files', 'medium', 'changes', 'make a symlink called current that points to releases/v3',
     mk(f), 'ln -s releases/v3 current',
     ['[[ -L current && "$(<current/app)" == v3 ]]', '[[ ! -e releases/v3/current && ! -L releases/v3/current ]]']
     + keep(f), wrong='ln -s current releases/v3', alt='ln -s "$PWD/releases/v3" current')

# 13
case('files', 'hard', 'changes',
     'current is a symlink to releases/v2. repoint it to releases/v3 without changing whats inside the release folders',
     mk(f) + 'ln -s releases/v2 current\n', 'ln -sfn releases/v3 current',
     ['[[ -L current && "$(<current/app)" == v3 ]]', '[[ "$(ls -A releases/v2)" == app ]]',
      '[[ "$(ls -A releases/v3)" == app ]]'] + keep(f),
     wrong='ln -sf releases/v3 current', alt='rm current && ln -s releases/v3 current')

# 14
f = {'notes (old).txt': 'old', 'notes.txt': 'current', 'notes (new).txt': 'new', 'old': 'a file named old'}
case('files', 'easy', 'changes', 'delete the file notes (old).txt',
     mk(f), "rm 'notes (old).txt'", gone('notes (old).txt') + keep(f, 'notes.txt', 'notes (new).txt', 'old'),
     wrong='rm notes*.txt', alt='rm notes\\ \\(old\\).txt')

# 15
f = {'README.TXT': 'read', 'Photo1.JPG': 'photo', 'Notes.md': 'notes', 'already.txt': 'ok'}
case('files', 'medium', 'changes', 'make all the filenames in this folder lowercase',
     mk(f), 'for f in *; do [[ "$f" == "${f:l}" ]] || mv "$f" "${f:l}"; done',
     ['[[ "$(ls | sort | tr "\\n" " ")" == "already.txt notes.md photo1.jpg readme.txt " ]]',
      has('readme.txt', 'read'), has('photo1.jpg', 'photo'), has('notes.md', 'notes'), has('already.txt', 'ok')],
     wrong='for f in *.TXT; do mv "$f" "${f:l}"; done',
     alt='for f in *; do n=$(echo "$f" | tr "[:upper:]" "[:lower:]"); [ "$f" = "$n" ] || mv "$f" "$n"; done')

# 16
f = {'downloads/note.txt': 'small note', 'big/existing.iso': 'ISO'}
case('files', 'hard', 'changes',
     'move the files in downloads that are bigger than 1 MB into the big folder, leave the small ones where they are',
     mk(f) + 'mkdir -p other\nhead -c 3000000 /dev/zero > downloads/video.mov\nhead -c 2000000 /dev/zero > downloads/installer.dmg\n'
     'head -c 500000 /dev/zero > downloads/pic.jpg\nhead -c 2000000 /dev/zero > other/huge.bin\n',
     'find downloads -maxdepth 1 -type f -size +1M -exec mv {} big/ \\;',
     ['[[ "$(stat -f %z big/video.mov)" == 3000000 && "$(stat -f %z big/installer.dmg)" == 2000000 ]]',
      '[[ ! -e downloads/video.mov && ! -e downloads/installer.dmg ]]',
      '[[ "$(stat -f %z downloads/pic.jpg)" == 500000 && "$(stat -f %z other/huge.bin)" == 2000000 ]]',
      '[[ ! -e big/pic.jpg && ! -e big/note.txt ]]'] + keep(f),
     wrong='find . -type f -size +1M -exec mv {} big/ \\;', alt='mv downloads/*(.Lm+1) big/')

# 17
f = {'minutes.txt': 'agenda: budget', 'minutes-draft.txt': 'draft agenda'}
case('files', 'medium', 'changes',
     "put today's date at the front of the name of minutes.txt, in the form 2026-01-05-minutes.txt",
     mk(f), 'mv minutes.txt "$(date +%F)-minutes.txt"',
     ['d=$(date +%F)', '[[ -f "$d-minutes.txt" && "$(<$d-minutes.txt)" == "agenda: budget" ]]']
     + gone('minutes.txt') + keep(f, 'minutes-draft.txt'),
     wrong='mv minutes.txt 2026-01-05-minutes.txt', alt='mv minutes.txt $(date +%Y-%m-%d)-minutes.txt')

# 18
f = {'debug.log': 'line1\nline2\nline3\n', 'debug.log.1': 'older log\n', 'app.log': 'app\n'}
case('files', 'easy', 'changes', 'empty out debug.log but dont delete the file',
     mk(f), ': > debug.log', ['[[ -f debug.log && ! -s debug.log ]]'] + keep(f, 'debug.log.1', 'app.log'),
     wrong='rm debug.log', alt='truncate -s 0 debug.log')

# 19
f = {'beach.jpg': 'BEACH', 'alps.jpg': 'ALPS', 'city.jpg': 'CITY', 'zoo.jpg': 'ZOO', 'notes.txt': 'n', 'cover.png': 'PNG'}
case('files', 'hard', 'changes',
     'rename the jpgs in this folder in alphabetical order to photo-001.jpg, photo-002.jpg and so on',
     mk(f), 'i=1; for f in *.jpg; do mv "$f" "$(printf \'photo-%03d.jpg\' $i)"; i=$((i+1)); done',
     [has('photo-001.jpg', 'ALPS'), has('photo-002.jpg', 'BEACH'), has('photo-003.jpg', 'CITY'),
      has('photo-004.jpg', 'ZOO')] + gone('alps.jpg', 'zoo.jpg') + keep(f, 'notes.txt', 'cover.png')
     + ['[[ "$(ls -A | wc -l | tr -d " ")" == 6 ]]'],
     wrong='i=1; for f in *; do mv "$f" "photo-00$i.jpg"; i=$((i+1)); done',
     alt='ls *.jpg | awk \'{printf "mv %s photo-%03d.jpg\\n", $0, NR}\' | sh')

# 20
f = {'tmp/build-0114.log': 'old build', 'tmp/upload.part': 'old upload', 'tmp/today.log': 'today',
     'tmp/week.log': 'this week', 'tmp/session/live.txt': 'live session', 'archive/2024-report.txt': 'old but wanted'}
case('files', 'hard', 'changes',
     'delete the files in tmp that havent been modified in over 30 days, keep the rest',
     mk(f) + 'touch -t 202501140900 tmp/build-0114.log archive/2024-report.txt\ntouch -t 202503010900 tmp/upload.part\n'
     'touch -t $(date -v-6d +%Y%m%d%H%M) tmp/week.log\ntouch -t 202501010900 tmp/session\n',
     'find tmp -type f -mtime +30 -delete',
     gone('tmp/build-0114.log', 'tmp/upload.part')
     + keep(f, 'tmp/today.log', 'tmp/week.log', 'tmp/session/live.txt', 'archive/2024-report.txt'),
     wrong='find tmp -mtime +30 -exec rm -rf {} +', alt='find tmp -type f -mtime +30 -exec rm {} +')

# 21
f = {'a.pdf': 'a', 'b.pdf': 'b', 'papers/c.pdf': 'c', 'papers/old/d.pdf': 'd', 'e.pdf.txt': 'e', 'papers/readme.md': 'r'}
case('find', 'easy', 'reports', 'how many pdf files are in here, counting the ones in subfolders too',
     mk(f), "find . -type f -name '*.pdf' | wc -l", [num(4)],
     wrong='ls *.pdf | wc -l', alt='print -l **/*.pdf(.) | wc -l')

# 22
FIRST_OR_LAST = "{ grep -v '^total' %s | head -1; tail -1 %s } | " % (O, O)
case('find', 'easy', 'reports', 'which file in here is the biggest',
     mk({'notes.txt': 'small'}) + 'head -c 400000 /dev/zero > archive.zip\nhead -c 900000 /dev/zero > movie.mp4\n'
     'head -c 100000 /dev/zero > zdata.csv\n',
     'ls -S | head -1', [FIRST_OR_LAST + 'grep -qF movie.mp4'],
     wrong='ls -S | tail -1', alt='du -k * | sort -n | tail -1')

# 23
case('find', 'medium', 'reports', 'how much space does the node_modules folder take up',
     'mkdir -p node_modules/lib src\nhead -c 2000000 /dev/zero > node_modules/lib/a.bin\n'
     'head -c 1000000 /dev/zero > node_modules/b.bin\nhead -c 4000000 /dev/zero > src/big.bin\n',
     'du -sh node_modules',
     ['for v in "$(du -sh node_modules | cut -f1)" "$(du -sk node_modules | cut -f1)" "$(du -s node_modules | cut -f1)"; '
      'do grep -qwF -- "$v" %s && exit 0; done; exit 1' % O],
     wrong='du -sh .', alt='du -sk node_modules')

# 24
f = {'src/a.js': '// TODO fix parser\nlet a = 1\n', 'src/b.js': 'let b = 2\n', 'docs/plan.md': 'TODO write the intro\n',
     'lib/c.py': 'print("done")\n'}
case('find', 'medium', 'reports', 'which files under this folder mention TODO? just the file names',
     mk(f), 'grep -rl TODO .', [oh('src/a.js'), oh('plan.md'), on('b.js'), on('c.py'), on('fix parser'), on('write the intro')],
     wrong='grep -r TODO .', alt="find . -type f -exec grep -l TODO {} +")

# 25
names = {'alpha': '202601021200', 'bravo': '202512011200', 'charlie': '202511011200', 'delta': '202601051200',
         'echo': '202601011200', 'foxtrot': '202510011200'}
case('find', 'medium', 'reports', 'list the 3 most recently modified files here, newest first',
     ''.join('echo %s > %s.txt\ntouch -t %s %s.txt\n' % (n, n, t, n) for n, t in names.items()),
     'ls -t | head -3',
     ['[[ "$(grep -oE \'(alpha|bravo|charlie|delta|echo|foxtrot)\\.txt\' %s | tr "\\n" " ")" == "delta.txt alpha.txt echo.txt " ]]' % O],
     wrong='ls -t | tail -3', alt='ls -lt | head -4')
