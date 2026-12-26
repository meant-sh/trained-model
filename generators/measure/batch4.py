"""Batch 4: empty things, depth and name length, line counts, no extension, symlinks, permissions."""

from lib import C

# empty
C("empty", "easy", "which files in here are empty",
  r'''
: > todo.txt
mkdir -p logs cache
: > logs/out.log
tx logs/err.log "boom"
tx readme.md "hello"
''',
  "find . -type f -empty",
  "has todo.txt && has out.log && hasnt err.log && hasnt readme.md && hasnt cache",
  "find . -type d -empty",
  "find . -type f -size 0")

C("empty", "easy", "show me the emtpy folders",
  r'''
mkdir -p tmp build/obj stubs src/lib
: > stubs/placeholder.txt
tx src/lib/a.c "int a;"
tx build/app.bin "bin"
''',
  "find . -type d -empty",
  "has tmp && has obj && hasnt stubs && hasnt src && hasnt placeholder",
  "find . -type f -empty",
  "print -l **/*(/^F)")

C("empty", "easy", "how many empty files are there under logs",
  r'''
mkdir -p logs/2026/05 logs/2026/06
: > logs/a.log
: > logs/2026/05/b.log
: > logs/2026/05/c.log
: > logs/2026/06/d.log
tx logs/2026/06/e.log "data"
tx logs/main.log "data"
: > empty1.txt
: > empty2.txt
''',
  "find logs -type f -empty | wc -l",
  "num 4",
  "find . -type f -empty | wc -l",
  "print -l logs/**/*(.L0) | wc -l")

C("empty", "medium", "show me everything that's empty in here, files and folders both",
  r'''
mkdir -p inbox/unsorted drafts photos/raw
: > drafts/untitled.txt
: > notes.md
tx drafts/letter.txt "dear sir"
tx photos/cover.jpg "jpg"
''',
  "find . -empty",
  "has unsorted && has raw && has untitled.txt && has notes.md && hasnt letter.txt && hasnt cover.jpg",
  "find . -type f -empty",
  "find . -type f -empty; find . -type d -empty")

C("empty", "hard", "empty folders anywhere under projects",
  r'''
mkdir -p projects/alpha/dist projects/alpha/src projects/beta/placeholder projects/beta/assets/fonts projects/gamma empty-outside
: > projects/beta/placeholder/.gitkeep
tx projects/alpha/src/main.js "main"
tx projects/gamma/readme.txt "gamma"
''',
  "find projects -type d -empty",
  "has dist && has fonts && hasnt placeholder && hasnt alpha/src && hasnt gamma && hasnt empty-outside",
  'for d in projects/**/*(/); do [[ -z "$(ls "$d")" ]] && echo "$d"; done',
  "print -l projects/**/*(/^F)")

C("empty", "medium", "any zero-byte .log files? check subfolders as well",
  r'''
mkdir -p var/log/app var/run
: > var/log/app/worker.log
: > var/log/cron.log
tx var/log/app/web.log "GET /"
: > var/run/app.pid
: > var/log/app/worker.log.old
''',
  "find . -name '*.log' -empty",
  "has worker.log && has cron.log && hasnt web.log && hasnt app.pid && hasnt worker.log.old",
  "find . -empty",
  "print -l **/*.log(L0)")

# depth and names
C("depth", "hard", "what's the most deeply nested file in this tree",
  r'''
tx src/main/java/com/acme/billing/internal/Ledger.java "class Ledger {}"
tx src/main/java/com/acme/App.java "class App {}"
tx src/main/resources/app.properties "a=b"
tx docs/this-is-a-really-long-file-name-for-the-quarterly-architecture-review-notes-final-v3.md "notes"
tx pom.xml "<project/>"
''',
  "find . -type f | awk -F/ '{print NF, $0}' | sort -rn | head -1",
  "lead Ledger.java App.java app.properties architecture-review pom.xml",
  "find . -type f | awk '{print length($0), $0}' | sort -rn | head -1",
  "find . -type f | awk -F/ 'NF > max {max = NF; path = $0} END {print path}'")

C("depth", "hard", "How many levels of folders deep does this go at most? A folder directly in here counts as level 1.",
  r'''
mkdir -p packages/core/src/utils/string/internal packages/ui/src docs tools/scripts
tx packages/core/src/utils/string/internal/pad.ts "export {}"
tx docs/a/b.md "doc"
tx readme.md "r"
''',
  "find . -type d | awk -F/ '{print NF - 1}' | sort -n | tail -1",
  "tail -1 \"$out\" | grep -Eq '(^|[^0-9])6([^0-9]|$)'",
  "find . -type d | wc -l",
  "find . -type d | awk -F/ 'NF - 1 > m {m = NF - 1} END {print m}'")

C("name-length", "medium", "which file under here has the longest name",
  r'''
tx "Screenshot 2026-02-11 at 09.41.07 (annotated copy).png" "png"
tx projects/client-work/2026/q1/deliverables/final/assets/a.png "png"
tx projects/client-work/brief.docx "doc"
tx notes.txt "n"
''',
  "find . -type f | awk -F/ '{print length($NF), $NF}' | sort -rn | head -1",
  "lead 'annotated copy' assets/a.png brief.docx notes.txt",
  "find . -type f | awk '{print length($0), $0}' | sort -rn | head -1",
  r"find . -type f -exec basename {} \; | awk '{print length($0), $0}' | sort -rn | head -1")

C("name-length", "medium", "what is the longest full path under this folder, counted in characters",
  r'''
tx "Library/Application Support/Editor/workspaces/default/cache/v2/idx.db" "db"
tx "Quarterly planning notes and action items 2026 (draft).txt" "notes"
tx Library/prefs.plist "p"
tx a.txt "a"
''',
  "find . | awk '{print length($0), $0}' | sort -rn | head -1",
  "lead idx.db 'Quarterly planning' prefs.plist a.txt",
  "find . -type f | awk -F/ '{print length($NF), $NF}' | sort -rn | head -1",
  "find . | awk 'length($0) > m {m = length($0); p = $0} END {print p}'")

C("name-length", "hard", "files whose names are longer than 30 characters",
  r'''
tx meeting-notes-2026-03-12-product-sync.md "m"
tx photos/IMG_20260214_183045_edited_final.jpg "j"
tx archive/2025/reports/quarterly/q3.pdf "p"
tx budget-forecast-2026-final.xls "x"
tx notes.txt "n"
''',
  "find . -type f | awk -F/ 'length($NF) > 30'",
  "has meeting-notes-2026-03-12-product-sync.md && has IMG_20260214_183045_edited_final.jpg && hasnt q3.pdf && hasnt budget-forecast && hasnt notes.txt",
  "find . -type f | awk 'length($0) > 30'",
  "find . -type f -name '???????????????????????????????*'")

# lines
C("lines", "easy", "how many lines are in server.log",
  r'''
lf server.log 1342
lf server.log.1 87
lf server.err 12
''',
  "wc -l < server.log",
  "num 1342",
  "wc -l < server.log.1",
  "grep -c '' server.log")

C("lines", "medium", "total number of lines across all the python files in this project, every folder",
  r'''
lf app.py 40
lf cli.py 25
lf core/engine.py 110
lf core/plugins/hello.py 7
lf core/engine.pyc 300
lf notes.txt 55
''',
  "find . -name '*.py' -exec cat {} + | wc -l",
  "num 182",
  "cat *.py | wc -l",
  "cat **/*.py | wc -l")

C("lines", "hard", "lines of code by type for this repo: py, js and css, each one with its total",
  r'''
lf app.py 50
lf lib/core.py 80
lf web/main.js 60
lf web/util/dom.js 15
lf web/style.css 42
lf web/index.html 33
''',
  'for e in py js css; do echo "$e $(find . -name "*.$e" -exec cat {} + | wc -l)"; done',
  "pair 130 py && pair 75 js && pair 42 css",
  'for e in py js css; do echo "$e $(cat *.$e | wc -l)"; done',
  "for e in py js css; do printf '%s ' $e; cat **/*.$e | wc -l; done")

C("lines", "medium", "which markdown file in this tree has the most lines",
  r'''
lf README.md 30
lf CHANGELOG.md 200
lf docs/guide.md 420
lf docs/faq.md 90
lf docs/dump.txt 900
''',
  "wc -l **/*.md | grep -v ' total$' | sort -rn | head -1",
  "lead guide.md CHANGELOG.md README.md faq.md && hasnt dump.txt",
  "wc -l *.md | sort -rn | head -1",
  "find . -name '*.md' -exec wc -l {} + | sort -rn | sed -n 2p")

C("lines", "hard", "count the lines of Go code here but skip anything in a vendor directory",
  r'''
lf main.go 100
lf pkg/api/handler.go 250
lf pkg/api/handler_test.go 80
lf vendor/github.com/x/lib.go 3000
lf pkg/vendor/y.go 500
lf go.mod 6
''',
  "find . -name '*.go' -not -path '*/vendor/*' -exec cat {} + | wc -l",
  "num 430",
  "find . -name '*.go' -exec cat {} + | wc -l",
  "find . -name vendor -prune -o -name '*.go' -exec cat {} + | wc -l")

C("lines", "medium", "how many non-blank lines do the shell scripts in scripts have in total",
  r'''
mkdir scripts
for i in {1..12}; do print "echo step $i"; (( i % 3 == 0 && i < 12 )) && print ""; done > scripts/deploy.sh
print "" >> scripts/deploy.sh
print "" >> scripts/deploy.sh
for i in {1..8}; do print "make target$i"; (( i % 3 == 0 )) && print ""; done > scripts/build.sh
print "" >> scripts/build.sh
for i in {1..9}; do print "note $i"; done > scripts/notes.txt
''',
  "cat scripts/*.sh | grep -c .",
  "num 20",
  "cat scripts/*.sh | wc -l",
  "awk 'NF' scripts/*.sh | wc -l")

C("lines", "easy", "word count for all the txt chapters in book put together",
  r'''
mkdir book
printf 'lorem %.0s' {1..120} > book/ch1.txt
printf 'ipsum %.0s' {1..85} > book/ch2.txt
printf 'dolor %.0s' {1..40} > book/outline.md
''',
  "cat book/*.txt | wc -w",
  "num 205",
  "cat book/* | wc -w",
  "wc -w book/*.txt | tail -1")

C("lines", "hard", "which python files in this tree have more than 100 lines",
  r'''
lf models.py 150
lf api/views.py 240
lf utils.py 100
lf tests/test_x.py 20
lf data.txt 500
''',
  '''wc -l **/*.py | awk '$1 > 100 && $2 != "total" {print $2}' ''',
  "has models.py && has views.py && hasnt utils.py && hasnt test_x.py && hasnt data.txt",
  "wc -l *.py | awk '$1 > 100'",
  r"find . -name '*.py' -exec awk 'END {if (NR > 100) print FILENAME}' {} \;")

C("lines", "medium", "total lines in the python files that git tracks (not the untracked ones)",
  r'''
git init -q -b main
git config user.name "Sam Tester"
git config user.email sam@example.com
lf app.py 60
lf pkg/core.py 45
lf pkg/util/text.py 18
lf README.md 12
git add .
GIT_AUTHOR_DATE="2026-03-03T09:00:00" GIT_COMMITTER_DATE="2026-03-03T09:00:00" git commit -q -m "Add package"
lf scratch.py 400
lf pkg/experiment.py 77
''',
  "git ls-files '*.py' | xargs cat | wc -l",
  "num 123",
  "find . -name '*.py' -exec cat {} + | wc -l",
  "git ls-files -z -- '*.py' | xargs -0 wc -l | tail -1")

# no extension
C("no-extension", "medium", "files with no extension, anywhere under here",
  r'''
for f in Makefile LICENSE bin/run v1.2/README docs/CHANGELOG notes.txt src/main.c v1.2/setup.cfg; do tx $f "x"; done
''',
  "find . -type f ! -name '*.*'",
  "has Makefile && has LICENSE && has bin/run && has README && has CHANGELOG && hasnt notes.txt && hasnt main.c && hasnt setup.cfg",
  r"ls | grep -v '\.'",
  r"find . -type f | grep -v '/[^/]*\.[^/]*$'")

C("no-extension", "medium", "how many files in this tree don't have a file extension",
  r'''
for f in Dockerfile Procfile Gemfile bin/server bin/worker app.rb config/puma.rb config/release.d/notes; do tx $f "x"; done
''',
  "find . -type f ! -name '*.*' | wc -l",
  "num 6",
  r"ls | grep -vc '\.'",
  r"find . -type f | awk -F/ '$NF !~ /\./' | wc -l")

C("no-extension", "easy", "which files right here (not in subfolders) have no extension",
  r'''
for f in README TODO notes.txt report.pdf tools/build tools/lint.sh; do tx $f "x"; done
mkdir -p archive
''',
  "find . -maxdepth 1 -type f ! -name '*.*'",
  "has README && has TODO && hasnt notes.txt && hasnt report.pdf && hasnt build && hasnt lint.sh && hasnt archive",
  "find . -type f ! -name '*.*'",
  r"print -l *(.) | grep -v '\.'")

# symlinks
C("symlinks", "medium", "list the broken symlinks in this tree",
  r'''
tx real.txt "real"
mkdir -p conf
ln -s real.txt good
ln -s missing.txt dangling
ln -s ../nowhere.conf "conf/old link"
ln -s ../real.txt conf/ok
''',
  r"find . -type l ! -exec test -e {} \; -print",
  "has dangling && has 'old link' && hasnt good && hasnt conf/ok && hasnt real.txt",
  "find . -type l",
  "print -l **/*(-@)")

C("symlinks", "medium", "how many symlinks under links point at something that no longer exists",
  r'''
mkdir -p links/sub targets
tx targets/a.txt "a"
tx targets/b.txt "b"
ln -s ../targets/a.txt links/a
ln -s ../targets/b.txt links/b
ln -s ../targets/c.txt links/c
ln -s ../../targets/gone.txt links/sub/gone
ln -s /nonexistent/path links/sub/abs
ln -s ../../targets/a.txt links/sub/a2
ln -s nothing stray
''',
  r"find links -type l ! -exec test -e {} \; -print | wc -l",
  "num 3",
  "find links -type l | wc -l",
  "print -l links/**/*(-@) | wc -l")

C("symlinks", "easy", "where does the current symlink point",
  r'''
mkdir -p releases/v2.4.1 releases/v2.5.0-rc1
ln -s releases/v2.4.1 current
ln -s releases/v2.5.0-rc1 latest
''',
  "readlink current",
  "has releases/v2.4.1 && hasnt v2.5.0",
  "readlink latest",
  "ls -l current")

C("symlinks", "medium", "list every symlink under here along with what it points to",
  r'''
mkdir -p releases/v3 bin libexec docs/v3
tx libexec/tool-1.2 "tool"
tx notes.txt "n"
ln -s releases/v3 current
ln -s ../libexec/tool-1.2 bin/tool
ln -s v3 docs/latest
''',
  "find . -type l -exec ls -l {} +",
  "sameline current releases/v3 && sameline bin/tool libexec/tool-1.2 && sameline docs/latest v3 && hasnt notes.txt",
  "find . -type l",
  "find . -type l -exec stat -f '%N -> %Y' {} +")

# permissions and ownership
C("permissions", "medium", "which files here I am not allowed to read",
  r'''
tx secrets/key.pem "key"
tx locked.txt "locked"
tx drop/in.txt "in"
tx readme.txt "r"
tx secrets/pub.pem "pub"
chmod 000 secrets/key.pem locked.txt
chmod 200 drop/in.txt
chmod 444 secrets/pub.pem
''',
  "find . -type f ! -perm -u+r",
  "has key.pem && has locked.txt && has in.txt && hasnt readme.txt && hasnt pub.pem",
  "find . -type f -perm -u+r",
  "print -l **/*(.^r)")

C("permissions", "medium", "how many items in this tree are not owned by me",
  r'''
for f in a.txt b.txt sub/c.txt sub/deep/d.txt; do tx $f "x"; done
''',
  'find . ! -user "$(id -un)" | wc -l',
  "[[ \"$(tr -d '[:space:]' < \"$out\")\" == 0 ]]",
  'find . -user "$(id -un)" | wc -l',
  'find . ! -uid "$(id -u)" | wc -l')

C("permissions", "medium", "which files under scripts are executable",
  r'''
for f in scripts/deploy.sh scripts/backup.sh scripts/lib/common.sh scripts/tools/migrate scripts/README run-all.sh; do tx $f "#!/bin/sh"; done
chmod 755 scripts/deploy.sh scripts/tools/migrate run-all.sh
chmod 644 scripts/backup.sh scripts/lib/common.sh scripts/README
''',
  "find scripts -type f -perm -u+x",
  "has deploy.sh && has migrate && hasnt backup.sh && hasnt common.sh && hasnt README && hasnt run-all.sh",
  "find scripts -name '*.sh'",
  "print -l scripts/**/*(.x)")

C("permissions", "hard", "find files that anyone on the machine can write to",
  r'''
for f in shared/upload.tmp shared/board.txt team/plan.md private/diary.txt public.html; do tx $f "x"; done
chmod 666 shared/upload.tmp
chmod 777 shared/board.txt
chmod 664 team/plan.md
chmod 600 private/diary.txt
chmod 644 public.html
''',
  "find . -type f -perm -o+w",
  "has upload.tmp && has board.txt && hasnt plan.md && hasnt diary.txt && hasnt public.html",
  "find . -type f -perm -u+w",
  "find . -type f -perm -002")
