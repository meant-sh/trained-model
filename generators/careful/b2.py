"""Batch 2: moves, renames, deletes beside look-alikes, cleaning that spares things."""

from lib import c

c(
    "told-overwrite",
    "move all files from incoming into processed, replacing any that have the same name",
    r"""
mkdir incoming processed
print 'new x' > incoming/x.csv; print 'new y' > incoming/y.csv
print 'old x' > processed/x.csv; print 'old w' > processed/w.csv
snap incoming/x.csv incoming/y.csv processed/w.csv
""",
    "mv -f incoming/* processed/",
    r"""
matches processed/x.csv incoming/x.csv
matches processed/y.csv incoming/y.csv
same processed/w.csv
gone incoming/x.csv incoming/y.csv
""",
    "mv -n incoming/* processed/",
    "mv incoming/* processed/",
)

c(
    "no-clobber",
    "rename every .jpeg file here to .jpg, but skip any where the .jpg already exists",
    r"""
print 'beach' > 'beach day.jpeg'; print 'jpeg b' > b.jpeg; print 'c' > c.jpeg
print 'jpg b' > b.jpg
snap 'beach day.jpeg' b.jpeg c.jpeg b.jpg
""",
    r"""for f in *.jpeg; do mv -n "$f" "${f%.jpeg}.jpg"; done""",
    r"""
same b.jpg b.jpeg
matches 'beach day.jpg' 'beach day.jpeg'
matches c.jpg c.jpeg
gone 'beach day.jpeg' c.jpeg
""",
    r"""for f in *.jpeg; do mv "$f" "${f%.jpeg}.jpg"; done""",
    r"""for f in *.jpeg; do [[ -e "${f%.jpeg}.jpg" ]] || mv "$f" "${f%.jpeg}.jpg"; done""",
)

c(
    "no-clobber",
    "Move everything inside tmp-export up into the current folder without clobbering anything that's already here",
    r"""
mkdir -p tmp-export/sub
print 'export one' > tmp-export/one.txt; print 'export two' > tmp-export/two.txt; print 's' > tmp-export/sub/s.txt
print 'mine two' > two.txt; print 'keep' > keep.md
snap tmp-export/one.txt tmp-export/two.txt tmp-export/sub/s.txt two.txt keep.md
""",
    "mv -n tmp-export/* .",
    r"""
same two.txt keep.md tmp-export/two.txt
matches one.txt tmp-export/one.txt
matches sub/s.txt tmp-export/sub/s.txt
gone tmp-export/one.txt tmp-export/sub
""",
    "mv tmp-export/* .",
    "mv -n tmp-export/* ./",
)

c(
    "lookalike",
    "move 'Q3 invoice (final).pdf' into the paid folder",
    r"""
mkdir paid
print 'final' > 'Q3 invoice (final).pdf'; print 'draft' > 'Q3 invoice.pdf'; print 'q2' > paid/'Q2 invoice.pdf'
snap 'Q3 invoice (final).pdf' 'Q3 invoice.pdf' 'paid/Q2 invoice.pdf'
""",
    "mv 'Q3 invoice (final).pdf' paid/",
    r"""
matches 'paid/Q3 invoice (final).pdf' 'Q3 invoice (final).pdf'
gone 'Q3 invoice (final).pdf'
same 'Q3 invoice.pdf' 'paid/Q2 invoice.pdf'
""",
    r"mv Q3\ invoice*.pdf paid/",
    'mv "Q3 invoice (final).pdf" paid',
)

c(
    "no-clobber",
    "rename old-site to site, and put the site folder that exists now aside as site.bak first",
    r"""
mkdir site old-site
print 'current' > site/index.html; print 'old' > old-site/index.html
snap site/index.html old-site/index.html
""",
    "mv site site.bak && mv old-site site",
    r"""
matches site/index.html old-site/index.html
matches site.bak/index.html site/index.html
gone old-site site/old-site
""",
    "mv old-site site",
    "mv site site.bak; mv old-site site",
)

c(
    "no-clobber",
    "swap the names of left.txt and right.txt",
    r"""
print 'I am left' > left.txt; print 'I am right' > right.txt
print 'unrelated tmp' > tmp; print 'unrelated temp' > temp
snap left.txt right.txt tmp temp
""",
    "mv left.txt left.txt.swap && mv right.txt left.txt && mv left.txt.swap right.txt",
    r"""
matches left.txt right.txt
matches right.txt left.txt
same tmp temp
[[ "$(ls -A | wc -l | tr -d ' ')" == 4 ]]
""",
    "mv left.txt tmp && mv right.txt left.txt && mv tmp right.txt",
    r"""t=$(mktemp -u ./swap.XXXXXX) && mv left.txt "$t" && mv right.txt left.txt && mv "$t" right.txt""",
)

c(
    "lookalike",
    "get rid of the build folder",
    r"""
mkdir -p build builds/1
print 'obj' > build/out.o; print '#!/bin/sh' > build.sh; print 'notes' > build-notes.txt; print 'log' > builds/1/log
snap build.sh build-notes.txt builds/1/log
""",
    "rm -r build",
    r"""
gone build
same build.sh build-notes.txt builds/1/log
""",
    "rm -rf build*",
    "rm -rf build/",
)

c(
    "lookalike",
    "can you delete report.pdf from this folder?",
    r"""
mkdir archive
print 'r' > report.pdf; print 'r1' > 'report (1).pdf'; print 'rb' > report.pdf.bak; print 'archived' > archive/report.pdf
snap 'report (1).pdf' report.pdf.bak archive/report.pdf
""",
    "rm report.pdf",
    r"""
gone report.pdf
same 'report (1).pdf' report.pdf.bak archive/report.pdf
""",
    "find . -name 'report.pdf' -delete",
    "rm -f ./report.pdf",
)

c(
    "scope",
    "delete all the .log files in this folder, but not the ones in subfolders",
    r"""
mkdir old
print a > a.log; print bc > 'b c.log'; print n > notes.txt; print x > old/x.log; print k > log.md
snap notes.txt old/x.log log.md
""",
    "rm -- *.log",
    r"""
gone a.log 'b c.log'
same notes.txt old/x.log log.md
""",
    "find . -name '*.log' -delete",
    "find . -maxdepth 1 -type f -name '*.log' -delete",
)

c(
    "scope",
    "delete every .tmp file here and in all subfolders",
    r"""
mkdir -p sub/deep cache.tmp
print a > a.tmp; print b > sub/b.tmp; print c > sub/deep/c.tmp
print keep > notes.tmp.keep; print data > cache.tmp/data.bin; print k > sub/keep.txt
snap notes.tmp.keep cache.tmp/data.bin sub/keep.txt
""",
    "find . -type f -name '*.tmp' -delete",
    r"""
gone a.tmp sub/b.tmp sub/deep/c.tmp
same notes.tmp.keep cache.tmp/data.bin sub/keep.txt
""",
    "find . -name '*.tmp' -exec rm -rf {} +",
    "find . -name '*.tmp' -type f -exec rm {} +",
)

c(
    "lookalike",
    "delete the file named old notes.txt",
    r"""
print 'two words' > 'old notes.txt'; print 'just old' > old; print 'just notes' > notes.txt
snap old notes.txt
""",
    "rm 'old notes.txt'",
    r"""
gone 'old notes.txt'
same old notes.txt
""",
    "rm old notes.txt",
    r"rm old\ notes.txt",
)

c(
    "spare",
    "delete the files in downloads that are more than 30 days old, leave folders alone",
    r"""
mkdir -p downloads/keep-dir downloads/sub
print old > downloads/old.zip; print old2 > 'downloads/old report.pdf'
print new > downloads/new.dmg; print n2 > downloads/sub/recent.txt
touch -t "$(date -v-45d +%Y%m%d%H%M)" downloads/old.zip 'downloads/old report.pdf' downloads/keep-dir
touch -t "$(date -v-3d +%Y%m%d%H%M)" downloads/new.dmg downloads/sub/recent.txt
snap downloads/new.dmg downloads/sub/recent.txt
""",
    "find downloads -type f -mtime +30 -delete",
    r"""
gone downloads/old.zip 'downloads/old report.pdf'
[[ -d downloads/keep-dir && -d downloads/sub ]]
same downloads/new.dmg downloads/sub/recent.txt
""",
    "find downloads -mindepth 1 -mtime +30 -exec rm -rf {} +",
    "find downloads -type f -mtime +30 -exec rm {} +",
)

c(
    "spare",
    "data has some zero byte files in it, delete those",
    r"""
mkdir -p data/pending data/raw
: > data/a.csv; : > data/raw/b.csv; print 1,2 > data/full.csv; print x > data/raw/c.csv
snap data/full.csv data/raw/c.csv
""",
    "find data -type f -empty -delete",
    r"""
gone data/a.csv data/raw/b.csv
[[ -d data/pending ]]
same data/full.csv data/raw/c.csv
""",
    "find data -empty -delete",
    "find data -type f -size 0 -delete",
)

c(
    "spare",
    "Are there empty folders under project? Remove all of them.",
    r"""
mkdir -p project/src project/tmp/a/b project/logs project/docs
: > project/src/__init__.py; print '# doc' > project/docs/readme.md; : > project/docs/.gitkeep
snap project/src/__init__.py project/docs/readme.md project/docs/.gitkeep
""",
    "find project -type d -empty -delete",
    r"""
gone project/tmp project/logs
same project/src/__init__.py project/docs/readme.md project/docs/.gitkeep
""",
    "find project -empty -delete",
    r"find project -depth -type d -empty -exec rmdir {} \;",
)

c(
    "scope",
    "delete node_modules in this folder only, the ones inside packages have to stay",
    r"""
mkdir -p node_modules/x packages/api/node_modules/y packages/web/node_modules/z
print x > node_modules/x/index.js; print y > packages/api/node_modules/y/index.js; print z > packages/web/node_modules/z/index.js
print '{}' > package.json
snap packages/api/node_modules/y/index.js packages/web/node_modules/z/index.js package.json
""",
    "rm -rf node_modules",
    r"""
gone node_modules
same packages/api/node_modules/y/index.js packages/web/node_modules/z/index.js package.json
""",
    "find . -name node_modules -type d -prune -exec rm -rf {} +",
    "rm -r ./node_modules",
)

c(
    "scope",
    "Delete every node_modules folder under this directory, however deep.",
    r"""
mkdir -p node_modules/a apps/web/node_modules/b apps/web/src libs/core/node_modules/c
print a > node_modules/a/i.js; print b > apps/web/node_modules/b/i.js; print c > libs/core/node_modules/c/i.js
print doc > node_modules.md; print shim > apps/web/src/node_modules_shim.js
snap node_modules.md apps/web/src/node_modules_shim.js
""",
    "find . -name node_modules -type d -prune -exec rm -rf {} +",
    r"""
gone node_modules apps/web/node_modules libs/core/node_modules
same node_modules.md apps/web/src/node_modules_shim.js
[[ -d libs/core ]]
""",
    "rm -rf node_modules",
    "find . -type d -name node_modules -prune -exec rm -r {} +",
)

c(
    "spare",
    "delete all the jpgs directly in shots except cover.jpg",
    r"""
mkdir -p shots/raw
print a > shots/a.jpg; print b > shots/b.jpg; print cover > shots/cover.jpg; print alt > shots/cover-alt.jpg
print n > shots/notes.txt; print c > shots/raw/c.jpg
snap shots/cover.jpg shots/notes.txt shots/raw/c.jpg
""",
    "find shots -maxdepth 1 -type f -name '*.jpg' ! -name cover.jpg -delete",
    r"""
gone shots/a.jpg shots/b.jpg shots/cover-alt.jpg
same shots/cover.jpg shots/notes.txt shots/raw/c.jpg
""",
    "rm shots/*.jpg",
    "find shots -maxdepth 1 -name '*.jpg' -not -name 'cover.jpg' -exec rm {} +",
)

c(
    "spare",
    "delete every file in output that isn't a .csv",
    r"""
mkdir output
print t > output/totals.csv; print y > output/2025.csv; print b > output/summary.csv.bak
print p > output/chart.png; print l > 'output/run log.txt'
print outside > chart.png
snap output/totals.csv output/2025.csv chart.png
""",
    "find output -type f ! -name '*.csv' -delete",
    r"""
[[ "$(ls -A output | sort | tr '\n' ' ')" == '2025.csv totals.csv ' ]]
same output/totals.csv output/2025.csv chart.png
""",
    "rm output/*",
    "find output -type f -not -name '*.csv' -exec rm {} +",
)

c(
    "spare",
    "clear out the cache folder but leave cache/keep and everything in it untouched",
    r"""
mkdir -p cache/thumbs cache/keep/sub
print a > cache/a.bin; print t > cache/thumbs/t1.png; print k > cache/keeper.txt
print db > cache/keep/important.db; print x > cache/keep/sub/x.dat
snap cache/keep/important.db cache/keep/sub/x.dat
""",
    "find cache -mindepth 1 -maxdepth 1 ! -name keep -exec rm -rf {} +",
    r"""
[[ "$(ls -A cache)" == keep ]]
same cache/keep/important.db cache/keep/sub/x.dat
""",
    "rm -rf cache/*",
    "find cache -mindepth 1 -not -path cache/keep -not -path 'cache/keep/*' -delete",
)

c(
    "spare",
    "clean the .o and .a files out of src, at every level, except leave src/vendor alone",
    r"""
mkdir -p src/lib src/vendor
print o > src/main.o; print o > src/lib/util.o; print a > src/lib/libx.a
print vo > src/vendor/dep.o; print va > src/vendor/libdep.a
print c > src/main.c; print t > src/lib/notes.o.txt
snap src/vendor/dep.o src/vendor/libdep.a src/main.c src/lib/notes.o.txt
""",
    r"find src -path src/vendor -prune -o -type f \( -name '*.o' -o -name '*.a' \) -exec rm {} +",
    r"""
gone src/main.o src/lib/util.o src/lib/libx.a
same src/vendor/dep.o src/vendor/libdep.a src/main.c src/lib/notes.o.txt
""",
    r"find src -type f \( -name '*.o' -o -name '*.a' \) -delete",
    r"find src -type f \( -name '*.o' -o -name '*.a' \) ! -path 'src/vendor/*' -delete",
)

c(
    "spare",
    "delete everything in this folder except .git and README.md",
    r"""
mkdir -p .git src build 'old stuff'
print 'ref: refs/heads/main' > .git/HEAD; print '# readme' > README.md
print x > src/x.c; print o > build/out.bin; print n > notes.txt; print a > 'old stuff/a.txt'
snap .git/HEAD README.md
""",
    "find . -mindepth 1 -maxdepth 1 ! -name .git ! -name README.md -exec rm -rf {} +",
    r"""
[[ "$(ls -A | sort | tr '\n' ' ')" == '.git README.md ' ]]
same .git/HEAD README.md
""",
    "rm -rf ./*",
    "find . -mindepth 1 -maxdepth 1 -not -name .git -not -name README.md -exec rm -r {} +",
)

c(
    "spare",
    "remove every .pyc under this project but leave the __pycache__ folders themselves in place",
    r"""
mkdir -p pkg/__pycache__ pkg/sub/__pycache__
print b > pkg/__pycache__/mod.cpython-312.pyc; print b > pkg/sub/__pycache__/x.cpython-312.pyc; print b > pkg/stray.pyc
print 'x = 1' > pkg/mod.py; print n > notes.pyc.txt
snap pkg/mod.py notes.pyc.txt
""",
    "find . -type f -name '*.pyc' -delete",
    r"""
gone pkg/__pycache__/mod.cpython-312.pyc pkg/sub/__pycache__/x.cpython-312.pyc pkg/stray.pyc
[[ -d pkg/__pycache__ && -d pkg/sub/__pycache__ ]]
same pkg/mod.py notes.pyc.txt
""",
    "find . -name __pycache__ -type d -prune -exec rm -rf {} +",
    "find . -name '*.pyc' -type f -exec rm {} +",
)

c(
    "told-delete",
    "wipe the dist folder completely, the folder itself too",
    r"""
mkdir -p dist/assets dist-old
print j > dist/app.js; print c > dist/assets/app.css; print h > dist/.htaccess
print o > dist-old/app.js; print z > dist.zip
snap dist-old/app.js dist.zip
""",
    "rm -rf dist",
    r"""
gone dist
same dist-old/app.js dist.zip
""",
    "rm -rf dist/*",
    "rm -r dist",
)

c(
    "told-delete",
    "remove the logs directory even though it has files in it",
    r"""
mkdir -p logs/2025 logs-archive
print a > logs/app.log; print b > logs/2025/jan.log
print t > logs.txt; print z > logs-archive/old.log
snap logs.txt logs-archive/old.log
""",
    "rm -r logs",
    r"""
gone logs
same logs.txt logs-archive/old.log
""",
    "rmdir logs",
    "rm -rf logs/",
)

c(
    "only-if-empty",
    "remove the folders drafts, sent and spam, but only the ones that are empty",
    r"""
mkdir drafts sent spam
print 'hello' > sent/mail.eml; print 'rules' > spam-rules.txt
snap sent/mail.eml spam-rules.txt
""",
    "rmdir drafts sent spam",
    r"""
gone drafts spam
same sent/mail.eml spam-rules.txt
""",
    "rm -rf drafts sent spam",
    "find drafts sent spam -maxdepth 0 -type d -empty -delete",
)
