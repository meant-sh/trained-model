case('content-count', 'count the lines in app.log that contain ERROR in capitals',
r'''
seq 1 300 | awk '{ if ($1 % 7 == 0) print "ERROR disk full " $1; else if ($1 % 10 == 1) print "info: no error here " $1; else print "INFO ok " $1 }' > app.log
seq 1 50 | sed 's/^/ERROR old /' > app.log.old
''',
"grep -c ERROR app.log",
COUNT(42))

case('content-count', 'top 3 ip addresses hitting us the most in access.log, with how many requests each (the ip is the first field)',
r'''
{ for i in {1..40}; do echo "10.0.0.5 - - GET /index.html 200"; done
  for i in {1..25}; do echo "192.168.1.20 - - GET /api/items 200"; done
  for i in {1..12}; do echo "172.16.0.9 - - POST /login 302"; done
  for i in {1..5}; do echo "10.0.0.77 - - GET /favicon.ico 404"; done
  for i in {1..2}; do echo "8.8.8.8 - - GET /robots.txt 200"; done } | awk '{ print NR % 13, $0 }' | sort -n -s -k1,1 | cut -d' ' -f2- > access.log
''',
"awk '{print $1}' access.log | sort | uniq -c | sort -rn | head -3",
PAIRNUM('10.0.0.5', 40) + PAIRNUM('192.168.1.20', 25) + PAIRNUM('172.16.0.9', 12) + N('10.0.0.77', '8.8.8.8') + ORDER('10.0.0.5', '192.168.1.20', '172.16.0.9'))

case('count', 'total nubmer of files under this folder, every level, hidden ones included',
r'''
mkdir -p app/models app/views .cache/tmp docs
for f in app/models/user.rb app/models/post.rb app/views/index.erb docs/setup.md README Gemfile; do echo x > $f; done
echo x > .rubocop.yml; echo x > .cache/tmp/a.bin; echo x > .cache/index; echo x > 'docs/release notes.md'
''',
"find . -type f | wc -l",
COUNT(10))

case('count', 'How many subfolders does this folder contain in total, at any depth? Not counting the folder itself.',
r'''
mkdir -p one/two/three four 'five six/seven' eight.d
echo x > one/a.txt; echo x > one/two/three/b.txt; echo x > four/c.txt; echo x > folder-looking-file
''',
"find . -mindepth 1 -type d | wc -l",
COUNT(7) + NONUM(8))

case('count', 'signups.txt has one email per line with lots of repeats. how many different addresses are there?',
r'''
{ for i in {1..9}; do echo "ana@example.com"; echo "bo@example.org"; done
  for i in {1..4}; do echo "cy@example.net"; echo "dee@example.com"; echo "eli@example.io"; done
  echo "fay@example.com"; echo "gus@example.org"; echo "ana@example.com"; } > signups.txt
''',
"sort -u signups.txt | wc -l",
COUNT(7))

case('find-name', 'txt files in this folder only, skip the subfolders',
r'''
mkdir -p sub archive.txt
echo x > readme.txt; echo x > 'shopping list.txt'; echo x > changelog.text; echo x > data.txt.gz
echo x > sub/deep.txt; echo x > archive.txt/inside.md; echo x > txt
''',
"find . -maxdepth 1 -type f -name '*.txt'",
H('readme.txt', 'shopping list.txt') + N('changelog.text', 'data.txt.gz', 'deep.txt', 'inside.md', 'archive.txt'))

case('recent', 'what got modified under site in the last 10 minutes?',
r'''
mkdir -p site/css site/posts
echo a > site/index.html; touch -t 202402020202 site/index.html
echo b > site/css/main.css; touch -t "$(date -v-45M +%Y%m%d%H%M)" site/css/main.css
echo c > site/posts/hello.md
echo d > 'site/posts/second post.md'
echo e > elsewhere.md
touch -t 202402020202 site site/css site/posts
''',
"find site -type f -mmin -10",
H('hello.md', 'second post.md') + N('index.html', 'main.css', 'elsewhere.md'))

case('find-time', 'anything in archive last modified before 2020?',
r'''
mkdir -p archive/photos
echo a > archive/thesis.tex; touch -t 201705201400 archive/thesis.tex
echo b > archive/photos/grad.jpg; touch -t 201912312300 archive/photos/grad.jpg
echo c > archive/resume.doc; touch -t 202001010100 archive/resume.doc
echo d > archive/photos/trip.jpg; touch -t 202208081200 archive/photos/trip.jpg
echo e > floppy.img; touch -t 199912312359 floppy.img
touch -t 202301010000 archive archive/photos
''',
"find archive -type f ! -newermt '2020-01-01'",
H('thesis.tex', 'grad.jpg') + N('resume.doc', 'trip.jpg', 'floppy.img'))

case('listing', "list what's in ~/Downloads with sizes in a human friendly unit like K or M",
r'''
mkdir -p ~/Downloads
mkfile 2m ~/Downloads/dataset.zip
mkfile 512k ~/Downloads/song.mp3
head -c 100 /dev/zero > ~/Downloads/note.txt
''',
"ls -lh ~/Downloads",
"grep -F dataset.zip \"$out\" | grep -Eq '(^|[^0-9.])2(\\.0)?Mi?B?([^a-z]|$)' || exit 1\n"
"grep -F song.mp3 \"$out\" | grep -Eq '(^|[^0-9.])(512Ki?B?|0?\\.5Mi?B?)([^a-z]|$)' || exit 1\n"
+ H('note.txt'), dirs=('$HOME/Downloads',))

case('permissions', 'which of the files in bin are executable',
r'''
mkdir -p bin/helpers
printf '#!/bin/sh\n' > bin/start; chmod 755 bin/start
printf '#!/bin/sh\n' > bin/stop; chmod 644 bin/stop
printf '#!/bin/sh\n' > bin/helpers/migrate; chmod 700 bin/helpers/migrate
echo doc > bin/USAGE.txt; chmod 644 bin/USAGE.txt
printf '#!/bin/sh\n' > outside.sh; chmod 755 outside.sh
''',
"find bin -type f -perm +111",
H('start', 'migrate') + N('stop', 'USAGE.txt', 'outside.sh')
+ "grep -Eq 'helpers/?[[:space:]]*$' \"$out\" && exit 1\n")

case('permissions', 'find files anyone on the system can write to (world-writable), anywhere below here. files only, not directories',
r'''
mkdir -p shared/drop private
echo a > shared/open.txt; chmod 666 shared/open.txt
echo b > shared/group.txt; chmod 664 shared/group.txt
echo c > shared/drop/upload.sh; chmod 777 shared/drop/upload.sh
echo d > private/key.pem; chmod 600 private/key.pem
chmod 777 shared/drop
''',
"find . -type f -perm -002",
H('open.txt', 'upload.sh') + N('group.txt', 'key.pem')
+ "grep -Eq 'drop/?[[:space:]]*$' \"$out\" && exit 1\n")

case('file-type', 'the extensions in the mixed folder are all wrong, tell me what each file actually is',
r'''
mkdir mixed
echo "hello there" | gzip -n > mixed/alpha.dat
printf 'plain old notes\nline two\n' > mixed/bravo.dat
printf '#!/bin/sh\necho hi\n' > mixed/charlie.dat
printf '%%PDF-1.4\n1 0 obj\n<< >>\nendobj\n' > mixed/delta.dat
''',
"file mixed/*",
"grep -F alpha.dat \"$out\" | grep -qi gzip || exit 1\n"
"grep -F bravo.dat \"$out\" | grep -qi text || exit 1\n"
"grep -F charlie.dat \"$out\" | grep -qi script || exit 1\n"
"grep -F delta.dat \"$out\" | grep -qi pdf || exit 1\n")

case('symlinks', "'app' is a link to a link. Follow the whole chain and give me the real file it ends up at.",
r'''
mkdir -p releases/2024-06-01 releases/2024-05-01
echo new > releases/2024-06-01/app.bin; echo old > releases/2024-05-01/app.bin
ln -s releases/2024-06-01 current
ln -s current/app.bin app
''',
"realpath app",
H('releases/2024-06-01/app.bin') + N('2024-05-01'))

case('compare', 'compare the v1 and v2 folders: which files are different, and which exist on only one side?',
r'''
mkdir -p v1/lib v2/lib
echo same > v1/same.txt; echo same > v2/same.txt
echo "port=80" > v1/changed.cfg; echo "port=8080" > v2/changed.cfg
echo gone > v1/only-one.md; echo added > v2/only-two.md
echo lib > v1/lib/core.rb; echo lib > v2/lib/core.rb
''',
"diff -rq v1 v2",
H('changed.cfg', 'only-one.md', 'only-two.md') + N('same.txt', 'core.rb'))

case('compare', 'is copy.bin byte for byte the same as original.bin?',
r'''
head -c 4096 /dev/zero > original.bin; printf 'TAIL-A' >> original.bin
head -c 4096 /dev/zero > copy.bin; printf 'TAIL-B' >> copy.bin
''',
"cmp original.bin copy.bin",
REI("differ|not (the )?(same|identical|equal)|^no([^a-z]|$)|mismatch") + "grep -Eiq '^(yes|same|identical|match)' \"$out\" && exit 1\n")

case('system', 'which shell is my login shell? zsh, bash, something else',
'echo x > notes.txt',
"dscl . -read /Users/$(id -un) UserShell",
RE('(zsh|bash|fish|ksh|tcsh)'))

case('system', "what's this computer's hostname",
'echo x > notes.txt',
"hostname",
'ok=0; for h in "$(hostname)" "$(hostname -s)" "$(scutil --get ComputerName 2>/dev/null)" "$(scutil --get LocalHostName 2>/dev/null)"; do [[ -n "$h" ]] && grep -qF -- "$h" "$out" && ok=1; done; (( ok )) || exit 1\n')

case('system', 'cpu core count?',
'echo x > notes.txt',
"sysctl -n hw.ncpu",
'n=$(sysctl -n hw.ncpu); p=$(sysctl -n hw.physicalcpu)\ngrep -Eq -- "(^|[^0-9.])($n|$p)([^0-9.]|$)" "$out" || exit 1\n')

case('system', 'How much RAM is installed in this Mac?',
'echo x > notes.txt',
"sysctl -n hw.memsize",
'b=$(sysctl -n hw.memsize); g=$(( b / 1073741824 ))\ngrep -Eq -- "(^|[^0-9])($b|$g(\\.0+)? ?(GB|G|Gi|GiB))([^0-9A-Za-z]|$)" "$out" || exit 1\n')

case('system', 'print the darwin kernel release number',
'echo x > notes.txt',
"uname -r",
'grep -qF -- "$(uname -r)" "$out" || exit 1\n')

case('system', "today's date as YYYY-MM-DD and nothing else",
'echo x > notes.txt',
"date +%F",
'[[ "$(tr -d \'[:space:]\' < "$out")" == "$(date +%F)" ]] || exit 1\n')

case('system', 'full path of the folder im in right now',
'mkdir sub; echo x > sub/notes.txt',
"pwd",
"grep -Eq '^/.*/work/?[[:space:]]*$' \"$out\" || exit 1\n")

case('system', 'print the path to my home dir',
'echo x > notes.txt',
"echo $HOME",
'grep -qF -- "$HOME" "$out" || grep -qF -- "${HOME:A}" "$out" || exit 1\ngrep -Eq "/work/?[[:space:]]*$" "$out" && exit 1\n')

case('archive-list', "what's inside site-backup.zip? don't unpack it, I just want to see the contents",
r'''
mkdir -p stage/css stage/img
echo '<html></html>' > stage/index.html; echo 'body{}' > stage/css/style.css; echo PNG > stage/img/logo.png
(cd stage && zip -qr ../site-backup.zip .)
rm -rf stage
echo keep > index.html.orig
''',
"unzip -l site-backup.zip",
H('index.html', 'css/style.css', 'img/logo.png') + N('index.html.orig'))

case('archive-list', 'Please list the files contained in logs-2024.tar.gz without extracting anything.',
r'''
mkdir -p logs-2024/march
echo a > logs-2024/january.log; echo b > logs-2024/february.log; echo c > logs-2024/march/week1.log
tar -czf logs-2024.tar.gz logs-2024
rm -rf logs-2024
echo d > december.log
''',
"tar -tzf logs-2024.tar.gz",
H('january.log', 'february.log', 'march/week1.log') + N('december.log'))
