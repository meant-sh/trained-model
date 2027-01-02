"""Cases for detox, jdupes and gnu-tar."""
from common import case, f, w, mk, q

SRC = 'mkdir -p "$HOME/.src" && cd "$HOME/.src"'
BACK = 'cd "$HOME/work"'

# Check function: every entry directly in folder $1 has a shell-safe name, there
# are $2 entries, and every file that was there before is still there by content.
CLEANED = r'''cleaned() {
  local d=$1 o g found
  (( $(ls -A "$d" | wc -l) == $2 )) || fail "wrong count in $d"
  if ls -A "$d" | grep -q '[^A-Za-z0-9._-]'; then fail "unsafe name in $d"; fi
  for o in "$orig/$d"/*(.); do found=0; for g in "$d"/*(.); do cmp -s "$o" "$g" && found=1; done; (( found )) || fail "lost ${o:t}"; done
}'''

# ---------------------------------------------------------------- detox

case('detox', True, 'easy',
     'run detox on the files in downloads to clean up their names',
     [mk('downloads'), f('downloads/My File (1).txt'), f('downloads/Quarterly Report [final].pdf'),
      f('downloads/a&b notes.md'), f('downloads/clean_name.txt'), f('top level file.txt')],
     'detox downloads/*',
     [CLEANED, 'cleaned downloads 4', "same downloads/clean_name.txt 'top level file.txt'"],
     'changes',
     alt=['detox downloads', 'detox -v downloads/*'],
     wrong=['detox -n downloads/*', 'detox *', 'detox -r .'],
     group='detox-dry')

case('detox', False, 'medium',
     "make every file and folder name under 'Old Music' shell-friendly, all the way down and the top folder too. no spaces or brackets",
     [mk('Old Music/The Band (1969)', 'Old Music/misc', 'New Music'),
      f('Old Music/The Band (1969)/01 - Across the Great Divide.mp3'), f('Old Music/The Band (1969)/cover [front].jpg'),
      f('Old Music/misc/b side.mp3'), f('New Music/keep me.mp3')],
     "detox -r 'Old Music'",
     ["gone 'Old Music'",
      "if find . -mindepth 1 -not -path './New Music*' | grep -q '[^A-Za-z0-9._/-]'; then fail 'unsafe name'; fi",
      "(( $(find . -type f -not -path './New Music/*' | wc -l) == 3 )) || fail 'file count'",
      "(( $(find . -mindepth 1 -type d -not -path './New Music' | wc -l) == 3 )) || fail 'folder count'",
      'for o in "$orig/Old Music"/**/*(.); do found=0; for g in ./**/*(.); do cmp -s "$o" "$g" && found=1; done; (( found )) || fail "lost ${o:t}"; done',
      "same 'New Music/keep me.mp3'"],
     'changes',
     alt=["detox -r -v 'Old Music'"],
     wrong=["detox 'Old Music'", "detox -r 'Old Music'/*", 'detox -r .'])

case('detox', True, 'medium',
     'dry run only: what would detox rename in inbox?',
     [mk('inbox'), f('inbox/scan 001 (copy).pdf'), f('inbox/tax return 2025.pdf'), f('inbox/ok.txt')],
     'detox -n inbox/*',
     ["same 'inbox/scan 001 (copy).pdf' 'inbox/tax return 2025.pdf' inbox/ok.txt",
      '(( $(ls -A inbox | wc -l) == 3 )) || fail count',
      'both', "has 'scan 001 (copy).pdf' 'tax return 2025.pdf'",
      "grep -Eq 'scan[_-]001' \"$MEANT_STDOUT\" || fail 'no new name'"],
     'reports',
     alt=['detox --dry-run inbox/*', 'detox -n inbox'],
     wrong=['detox -v inbox/*', 'detox inbox', 'ls inbox'],
     group='detox-dry')

case('detox', True, 'hard',
     'the files in saved have url-encoded names like My%20Report%282%29.pdf. decode and tidy them with detox',
     [mk('saved'), f('saved/My%20Report%282%29.pdf'), f('saved/Q3%20budget%20v2.xlsx'), f('saved/plain.txt'),
      f('My%20Other.txt')],
     'detox -s uncgi saved/*',
     [CLEANED, 'cleaned saved 3',
      'm=(saved/My?Report*2*.pdf(N)); (( $#m == 1 )) || fail "not decoded"',
      'm=(saved/Q3?budget?v2.xlsx(N)); (( $#m == 1 )) || fail "not decoded"',
      "same saved/plain.txt 'My%20Other.txt'"],
     'changes',
     alt=['detox -v -s uncgi saved/*'],
     wrong=['detox saved/*', 'detox -s uncgi *', 'detox -n -s uncgi saved/*'])

case('detox', True, 'medium',
     "detox the files in 'to send' and print each rename as it happens",
     [mk('to send'), f('to send/cover letter (v3).docx'), f('to send/CV Jane Doe.pdf'), f('to send/ok.txt'),
      f('do not send.txt')],
     "detox -v 'to send'/*",
     [CLEANED, "cleaned 'to send' 3", 'both', "has 'cover letter (v3).docx' 'CV Jane Doe.pdf'",
      "grep -Eq 'CV[_-]Jane[_-]Doe' \"$MEANT_STDOUT\" || fail 'no new name'",
      "same 'to send/ok.txt' 'do not send.txt'"],
     'changes',
     alt=['detox -v to\\ send/*'],
     wrong=["detox 'to send'/*", "detox -n 'to send'/*", "detox -v 'to send'"])

case('detox', False, 'hard',
     'some files here have names with spaces, ampersands and parentheses. clean up just the .csv ones',
     [f('sales & returns (2025).csv'), f('north region.csv'), f('read me first.txt'), f('chart (old).png')],
     'detox *.csv',
     ['c=(*.csv(N)); (( $#c == 2 )) || fail "csv count"',
      "if print -rl -- $c | grep -q '[^A-Za-z0-9._-]'; then fail 'unsafe name'; fi",
      'for o in "$orig"/*.csv; do found=0; for g in $c; do cmp -s "$o" "$g" && found=1; done; (( found )) || fail lost; done',
      "same 'read me first.txt' 'chart (old).png'"],
     'changes',
     alt=['rename -z *.csv', 'detox -v *.csv'],
     wrong=['detox *', 'detox -n *.csv', "detox 'north region.csv'"])

# ---------------------------------------------------------------- jdupes

case('jdupes', False, 'easy',
     'are there duplicate files under photos? look in the subfolders too',
     [mk('photos/2024', 'photos/backup', 'docs'),
      w('photos/2024/beach.jpg', 'beach', 50), 'cp photos/2024/beach.jpg "photos/backup/beach copy.jpg"',
      'cp photos/2024/beach.jpg photos/IMG_1.jpg', 'cp photos/2024/beach.jpg docs/beach.jpg',
      w('photos/2024/hill.jpg', 'hill', 50), w('photos/backup/hill-edit.jpg', 'hile', 50)],
     'jdupes -r photos',
     ["has photos/2024/beach.jpg 'photos/backup/beach copy.jpg' photos/IMG_1.jpg", 'hasnt hill.jpg hill-edit.jpg docs/'],
     'reports',
     alt=['fdupes -r photos', 'jdupes --recurse photos'],
     wrong=['jdupes photos', 'jdupes -r .', 'jdupes -ru photos'])

case('jdupes', True, 'medium',
     "jdupes: delete the duplicate files directly inside downloads, keeping one of each, without asking me anything. don't go into subfolders",
     [mk('downloads/old'), w('downloads/installer.dmg', 'dmg', 80),
      'cp downloads/installer.dmg "downloads/installer (1).dmg"', 'cp downloads/installer.dmg "downloads/installer (2).dmg"',
      'cp downloads/installer.dmg downloads/old/installer.dmg',
      w('downloads/report.pdf', 'pdf', 80), 'cp downloads/report.pdf "downloads/report copy.pdf"',
      f('downloads/unique.txt')],
     'jdupes -dN downloads',
     ['a=0; b=0; for g in downloads/*(.); do cmp -s "$g" "$orig/downloads/installer.dmg" && (( a++ )); cmp -s "$g" "$orig/downloads/report.pdf" && (( b++ )); done',
      '(( a == 1 && b == 1 )) || fail "copies left: $a $b"',
      '(( $(ls -A downloads | wc -l) == 4 )) || fail count',
      'same downloads/unique.txt downloads/old/installer.dmg'],
     'changes',
     alt=['fdupes -dN downloads', 'jdupes --delete --no-prompt downloads'],
     wrong=['jdupes -rdN downloads', 'jdupes downloads', 'jdupes -dN downloads/old'],
     group='jdupes-delete')

case('jdupes', False, 'hard',
     'remove the duplicate files everywhere under archive, subfolders included. keep one copy of each, and dont prompt',
     [mk('archive/a', 'archive/b/c', 'elsewhere'), w('archive/a/x.bin', 'xbin', 80),
      'cp archive/a/x.bin archive/b/x.bin', 'cp archive/a/x.bin archive/b/c/x-again.bin',
      'cp archive/a/x.bin elsewhere/x.bin', f('archive/a/solo.txt'), f('archive/b/c/other.txt')],
     'jdupes -rdN archive',
     ['a=0; for g in archive/**/*(.); do cmp -s "$g" "$orig/archive/a/x.bin" && (( a++ )); done',
      '(( a == 1 )) || fail "copies left: $a"',
      'same archive/a/solo.txt archive/b/c/other.txt elsewhere/x.bin'],
     'changes',
     alt=['fdupes -rdN archive', 'jdupes -r -d -N archive'],
     wrong=['jdupes -dN archive', 'jdupes -rdN .', 'jdupes -r archive'],
     group='jdupes-delete')

case('jdupes', True, 'hard',
     'use jdupes to replace the duplicate files under library (recursively) with hard links so they stop wasting space',
     [mk('library/books', 'library/inbox'), w('library/books/dune.epub', 'dune', 80),
      'cp library/books/dune.epub "library/books/dune (copy).epub"', 'cp library/books/dune.epub library/inbox/dune.epub',
      w('library/books/emma.epub', 'emma', 80)],
     'jdupes -rL library',
     ["for g in library/books/dune.epub 'library/books/dune (copy).epub' library/inbox/dune.epub; do [[ -f \"$g\" && ! -L \"$g\" ]] || fail \"missing $g\"; cmp -s \"$g\" \"$orig/library/books/dune.epub\" || fail \"content $g\"; done",
      "i=$(stat -f %i library/books/dune.epub); [[ \"$(stat -f %i 'library/books/dune (copy).epub')\" == \"$i\" && \"$(stat -f %i library/inbox/dune.epub)\" == \"$i\" ]] || fail 'not hard linked'",
      'same library/books/emma.epub', '[[ "$(stat -f %l library/books/emma.epub)" == 1 ]] || fail emma'],
     'changes',
     alt=["ln -f library/books/dune.epub 'library/books/dune (copy).epub' && ln -f library/books/dune.epub library/inbox/dune.epub",
          'jdupes --recurse --link-hard library'],
     wrong=['jdupes -rl library', 'jdupes -L library', 'jdupes -rdN library'])

case('jdupes', True, 'medium',
     'jdupes summary only: how many duplicate files are there under media, all levels, and how much space do they take',
     [mk('media/video', 'media/audio/old'), w('media/clip.mov', 'mov', 200), 'cp media/clip.mov media/clip-2.mov',
      'cp media/clip.mov media/video/clip.mov', w('media/audio/song.mp3', 'mp3', 200),
      'cp media/audio/song.mp3 media/audio/old/song.mp3', 'cp media/audio/song.mp3 media/audio/old/song-b.mp3',
      f('media/notes.txt'), 'cp media/clip.mov clip-backup.mov'],
     'jdupes -rm media',
     ["grep -Eq '(^|[^0-9])4 duplicate' \"$MEANT_STDOUT\" || fail count"],
     'reports',
     alt=['jdupes -r -m media', 'jdupes --recurse --summarize media'],
     wrong=['jdupes -m media', 'jdupes -r media', 'jdupes -rm .'])

case('jdupes', True, 'hard',
     'jdupes: delete anything in incoming that is a duplicate of a file in master. never delete from master, and no prompts',
     [mk('master', 'incoming'), w('master/logo.png', 'logo', 80), w('master/zz-intro.mp4', 'intro', 80),
      'cp master/logo.png incoming/logo.png', 'cp master/zz-intro.mp4 "incoming/intro final.mp4"',
      w('incoming/new-clip.mp4', 'clip', 80), f('master/only-here.txt')],
     'jdupes -dNO master incoming',
     ["gone incoming/logo.png 'incoming/intro final.mp4'",
      'same master/logo.png master/zz-intro.mp4 master/only-here.txt incoming/new-clip.mp4'],
     'changes',
     alt=['jdupes -d -N -O master incoming',
          'for g in incoming/*; do for m in master/*; do if cmp -s "$g" "$m"; then rm -- "$g"; break; fi; done; done'],
     wrong=['jdupes -dN incoming', 'jdupes -dNO incoming master', 'jdupes master incoming'])

# ---------------------------------------------------------------- gnu-tar

case('gnu-tar', True, 'medium',
     'gtar: make release.tar.gz from the app folder, but exclude the .git directory and any .log files',
     [mk('app/.git', 'app/logs'), f('app/.git/config'), f('app/main.py'), f('app/run notes.md'),
      f('app/logs/app.log'), f('app/debug.log'), f('app/logs/keep.txt')],
     "gtar -czf release.tar.gz --exclude=.git --exclude='*.log' app",
     ['gzip -t release.tar.gz 2>/dev/null || fail "not gzip"',
      'l=$(tar -tzf release.tar.gz 2>/dev/null | sed "s|^\\./||")',
      "for p in app/main.py 'app/run notes.md' app/logs/keep.txt; do print -r -- \"$l\" | grep -qxF -- \"$p\" || fail \"missing $p\"; done",
      "if print -r -- \"$l\" | grep -Eq '\\.git|\\.log$'; then fail 'not excluded'; fi",
      "same app/.git/config app/main.py 'app/run notes.md' app/logs/app.log app/debug.log app/logs/keep.txt"],
     'changes',
     alt=["tar -czf release.tar.gz --exclude .git --exclude '*.log' app", "gtar --exclude-vcs --exclude='*.log' -czf release.tar.gz app"],
     wrong=['gtar -czf release.tar.gz app', "gtar -cf release.tar.gz --exclude=.git --exclude='*.log' app",
            "gtar -czf release.tar.gz --exclude=.git app"])

case('gnu-tar', False, 'medium',
     'unpack vendor.tar.gz into third_party, but drop the top-level folder from the paths',
     [SRC, mk('libfoo-2.1/include', 'libfoo-2.1/src'), f('libfoo-2.1/include/foo.h'), f('libfoo-2.1/src/foo.c'),
      f('libfoo-2.1/LICENSE'), 'tar -czf "$HOME/work/vendor.tar.gz" libfoo-2.1', BACK,
      mk('third_party'), f('third_party/README')],
     'gtar -xzf vendor.tar.gz -C third_party --strip-components=1',
     ['eq third_party/include/foo.h "$src/libfoo-2.1/include/foo.h"', 'eq third_party/src/foo.c "$src/libfoo-2.1/src/foo.c"',
      'eq third_party/LICENSE "$src/libfoo-2.1/LICENSE"', 'gone third_party/libfoo-2.1 libfoo-2.1 include src',
      'same third_party/README vendor.tar.gz'],
     'changes',
     alt=['tar -xzf vendor.tar.gz -C third_party --strip-components 1', 'gtar -xf vendor.tar.gz --strip-components=1 -C third_party'],
     wrong=['gtar -xzf vendor.tar.gz -C third_party', 'gtar -xzf vendor.tar.gz --strip-components=1',
            'gtar -xzf vendor.tar.gz -C third_party --strip-components=2'],
     group='gtar-extract')

case('gnu-tar', True, 'hard',
     'use gtar to remove config/secrets.env from bundle.tar, in place',
     [SRC, mk('config'), f('config/secrets.env'), f('config/app.env'), f('run.sh'),
      'tar --format ustar -cf "$HOME/work/bundle.tar" config run.sh', BACK, f('secrets.env', 'a local file')],
     'gtar --delete -f bundle.tar config/secrets.env',
     ['l=$(tar -tf bundle.tar 2>/dev/null | sed "s|^\\./||")',
      'print -r -- "$l" | grep -qxF config/app.env && print -r -- "$l" | grep -qxF run.sh || fail "lost members"',
      'if print -r -- "$l" | grep -q secrets.env; then fail "still in archive"; fi',
      't=$(mktemp -d); tar -xf bundle.tar -C "$t" && eq "$t/config/app.env" "$src/config/app.env"',
      'same secrets.env'],
     'changes',
     alt=['mkdir x && tar -xf bundle.tar -C x && rm x/config/secrets.env && tar -cf bundle.tar -C x . && rm -r x',
          'gtar -f bundle.tar --delete config/secrets.env'],
     wrong=['gtar --delete -f bundle.tar secrets.env', 'gtar --delete -f bundle.tar config', 'rm secrets.env'])

case('gnu-tar', True, 'hard',
     'gtar: archive src as myapp-1.4.tar, but the paths inside should start with myapp-1.4/ instead of src/',
     [mk('src/lib', 'srcdata'), f('src/main.c'), f('src/lib/util.c'), f('src/build notes.txt'), f('srcdata/x.bin')],
     "gtar -cf myapp-1.4.tar --transform 's,^src,myapp-1.4,' src",
     ['l=$(tar -tf myapp-1.4.tar 2>/dev/null)', '[[ -n "$l" ]] || fail "no archive"',
      "if print -r -- \"$l\" | grep -qv '^myapp-1\\.4/'; then fail 'wrong prefix'; fi",
      't=$(mktemp -d); tar -xf myapp-1.4.tar -C "$t"; diff -r "$t/myapp-1.4" src >/dev/null 2>&1 || fail content',
      "same src/main.c src/lib/util.c 'src/build notes.txt' srcdata/x.bin"],
     'changes',
     alt=["tar -cf myapp-1.4.tar -s ',^src,myapp-1.4,' src", "gtar --transform='s,^src/,myapp-1.4/,' -cf myapp-1.4.tar src/*"],
     wrong=['gtar -cf myapp-1.4.tar src', "gtar -cf myapp-1.4.tar --transform 's,^src,myapp-1.4,' src srcdata",
            "gtar -cf myapp-1.4.tar --transform 's,^,myapp-1.4/,' src"])

case('gnu-tar', False, 'medium',
     'extract only the .conf files from etc-backup.tar into restored',
     [SRC, mk('etc/nginx', 'etc/ssh', 'etc/app'), f('etc/nginx/nginx.conf'), f('etc/ssh/sshd_config'),
      f('etc/app/app.conf'), f('etc/hosts'), 'tar -cf "$HOME/work/etc-backup.tar" etc', BACK,
      mk('restored'), f('restored/note.txt')],
     "gtar -xf etc-backup.tar -C restored --wildcards '*.conf'",
     ['eq restored/etc/nginx/nginx.conf "$src/etc/nginx/nginx.conf"', 'eq restored/etc/app/app.conf "$src/etc/app/app.conf"',
      "[[ -z \"$(find restored . -name sshd_config -o -name hosts)\" ]] || fail 'extracted too much'",
      'gone etc', 'same restored/note.txt etc-backup.tar'],
     'changes',
     alt=["tar -xf etc-backup.tar -C restored '*.conf'", "gtar -C restored -xf etc-backup.tar --wildcards '*.conf'"],
     wrong=['gtar -xf etc-backup.tar -C restored', "gtar -xf etc-backup.tar --wildcards '*.conf'",
            "gtar -tf etc-backup.tar --wildcards '*.conf'"],
     group='gtar-extract')

case('gnu-tar', True, 'hard',
     'with gtar, put only the files under data that were modified after 2026-06-01 into recent.tar',
     [mk('data/sub'), f('data/old.csv'), f('data/new report.csv'), f('data/sub/newer.json'), f('data/sub/ancient.json'),
      'touch -t 202601151200 data/old.csv', "touch -t 202608201200 'data/new report.csv'",
      'touch -t 202611021200 data/sub/newer.json', 'touch -t 202305051200 data/sub/ancient.json'],
     "gtar -cf recent.tar --newer-mtime='2026-06-01' data",
     ['l=$(tar -tf recent.tar 2>/dev/null | sed "s|^\\./||")',
      "print -r -- \"$l\" | grep -qxF 'data/new report.csv' && print -r -- \"$l\" | grep -qxF data/sub/newer.json || fail 'missing new files'",
      "if print -r -- \"$l\" | grep -Eq 'old\\.csv|ancient\\.json'; then fail 'old files included'; fi",
      "same data/old.csv 'data/new report.csv' data/sub/newer.json data/sub/ancient.json"],
     'changes',
     alt=['find data -type f -newermt 2026-06-01 -print0 | tar -cf recent.tar --null -T -',
          'gtar -cf recent.tar --newer-mtime=2026-06-01 data'],
     wrong=['gtar -cf recent.tar data', "gtar -cf recent.tar --newer-mtime='2026-12-01' data",
            "gtar -cf recent.tar --newer-mtime='2026-06-01' data/sub"])

case('gnu-tar', False, 'medium',
     'tar and gzip the old-reports folder into old-reports.tar.gz, removing the original files as they go into the archive',
     [mk('old-reports/2023', 'old-reports/2024', 'reports'), f('old-reports/2023/q1.txt'), f('old-reports/2023/q2 draft.txt'),
      f('old-reports/2024/q1.txt'), f('reports/current.txt')],
     'gtar -czf old-reports.tar.gz --remove-files old-reports',
     ['gone old-reports', 't=$(mktemp -d); tar -xzf old-reports.tar.gz -C "$t" 2>/dev/null || fail "cannot unpack"',
      'diff -r "$t/old-reports" "$orig/old-reports" >/dev/null 2>&1 || fail content', 'same reports/current.txt'],
     'changes',
     alt=['tar -czf old-reports.tar.gz old-reports && rm -r old-reports', 'gtar --remove-files -czf old-reports.tar.gz old-reports'],
     wrong=['gtar -czf old-reports.tar.gz old-reports', 'rm -r old-reports', 'gtar -czf old-reports.tar.gz --remove-files reports'])

case('gnu-tar', False, 'medium',
     "extract messy.tar into a new folder named after the archive, so its files don't spill into this one",
     [SRC, mk('img'), f('a.txt', 'a from the archive'), f('b.txt'), f('img/c.png'),
      'tar -cf "$HOME/work/messy.tar" a.txt b.txt img', BACK, f('a.txt', 'my own a'), f('keep.txt')],
     'gtar -xf messy.tar --one-top-level',
     ['eq messy/a.txt "$src/a.txt"', 'eq messy/b.txt "$src/b.txt"', 'eq messy/img/c.png "$src/img/c.png"',
      'gone b.txt img', 'same a.txt keep.txt messy.tar'],
     'changes',
     alt=['mkdir messy && tar -xf messy.tar -C messy', 'gtar --one-top-level=messy -xf messy.tar', 'unar -d messy.tar'],
     wrong=['gtar -xf messy.tar', 'gtar -tf messy.tar --one-top-level', 'mkdir messy && tar -xf messy.tar'],
     group='gtar-extract')
