"""Batch 1: making, changing, listing and unpacking zip files."""

CASES = [
    dict(
        cat="zip", kind="changes",
        req="zip up the site folder into site.zip",
        setup=r'''
mkdir -p site/css site-old
print '<h1>hi</h1>' > site/index.html
print 'body{margin:0}' > site/css/main.css
print 'old page' > site-old/index.html
print 'todo: ship it' > notes.txt
''',
        ref="zip -r site.zip site",
        alt="ditto -c -k --keepParent site site.zip",
        wrong="zip site.zip site",
        check=r'''
L=$(zl site.zip)
ent site/index.html site/css/main.css
noent site-old notes
keep -x site.zip
''',
    ),
    dict(
        cat="zip", kind="changes",
        req="I need export.zip to hold what's inside the export folder, but with the files at the top level of the zip, not wrapped in an export/ folder.",
        setup=r'''
mkdir -p export/charts exports
print 'a,b,c' > export/report.csv
print 'png-q1' > export/charts/q1.png
print 'other' > exports/keep.txt
''',
        ref="(cd export && zip -r ../export.zip .)",
        alt="ditto -c -k export export.zip",
        wrong="zip -r export.zip export",
        check=r'''
L=$(zl export.zip)
ent report.csv charts/q1.png
noent '^export/' keep.txt
keep -x export.zip
''',
    ),
    dict(
        cat="zip", kind="changes",
        req="put all the jpgs in this folder into pics.zip",
        setup=r'''
print one > 'beach day.jpg'
print two > IMG_0412.jpg
print three > IMG_0413.jpg
print logo > logo.png
print notes > notes.txt
print sidecar > IMG_0412.jpg.xmp
''',
        ref="zip pics.zip *.jpg",
        alt="zip pics.zip ./*.jpg",
        wrong="zip pics.zip *",
        check=r'''
L=$(zl pics.zip)
ent 'beach day.jpg' IMG_0412.jpg IMG_0413.jpg
[[ $(nfiles) == 3 ]]
keep -x pics.zip
''',
    ),
    dict(
        cat="zip", kind="changes",
        req="Make src.zip from the project folder but only the python files (.py), at any depth, keeping their folder structure.",
        setup=r'''
mkdir -p project/app project/tests
print 'print(1)' > project/app/main.py
print 'def u(): pass' > project/app/util.py
print 'def test(): pass' > project/tests/test_main.py
print '# readme' > project/README.md
print '{}' > project/app/data.json
print 'bytecode' > project/app/main.pyc
''',
        ref="zip -r src.zip project -i '*.py'",
        alt="find project -name '*.py' | zip src.zip -@",
        wrong="zip -r src.zip project",
        check=r'''
L=$(zl src.zip)
ent project/app/main.py project/app/util.py project/tests/test_main.py
[[ $(nfiles) == 3 ]]
keep -x src.zip
''',
    ),
    dict(
        cat="zip", kind="changes",
        req="zip webapp as webapp.zip w/o node_modules and without the .git dir",
        setup=r'''
mkdir -p webapp/src webapp/.git/objects/aa webapp/node_modules/left-pad webapp/.github/workflows
print '{"name":"webapp"}' > webapp/package.json
print 'console.log(1)' > webapp/src/app.js
print 'node_modules' > webapp/.gitignore
print 'ref: refs/heads/main' > webapp/.git/HEAD
print blob > webapp/.git/objects/aa/bb01
print 'module.exports = 1' > webapp/node_modules/left-pad/index.js
print 'on: push' > webapp/.github/workflows/ci.yml
print 'why we vendor' > webapp/src/node_modules_notes.md
''',
        ref="zip -r webapp.zip webapp -x 'webapp/node_modules/*' 'webapp/.git/*'",
        alt="zip -r webapp.zip webapp -x '*/node_modules/*' -x '*/.git/*'",
        wrong="zip -r webapp.zip webapp",
        check=r'''
L=$(zl webapp.zip)
ent webapp/package.json webapp/src/app.js webapp/.gitignore webapp/.github/workflows/ci.yml webapp/src/node_modules_notes.md
noent 'node_modules/.' '\.git/.'
keep -x webapp.zip
''',
    ),
    dict(
        cat="zip", kind="changes",
        req="Could you compress the \"Design Assets\" folder to assets.zip and leave the .DS_Store files out of the zip?",
        setup=r'''
mkdir -p 'Design Assets/icons'
print '<svg/>' > 'Design Assets/logo.svg'
print '<svg id="h"/>' > 'Design Assets/icons/home.svg'
print '<svg id="a"/>' > 'Design Assets/icons/arrow left.svg'
print 'finder junk' > 'Design Assets/.DS_Store'
print 'finder junk 2' > 'Design Assets/icons/.DS_Store'
''',
        ref="zip -r assets.zip 'Design Assets' -x '*.DS_Store'",
        alt="zip -r assets.zip 'Design Assets' -x '*/.DS_Store'",
        wrong="zip -r assets.zip 'Design Assets'",
        check=r'''
L=$(zl assets.zip)
ent 'Design Assets/logo.svg' 'Design Assets/icons/home.svg' 'Design Assets/icons/arrow left.svg'
noent DS_Store
keep -x assets.zip
''',
    ),
    dict(
        cat="zip", kind="changes",
        req="add CHANGELOG.md to release.zip, the zip already exists",
        setup=r'''
mkdir build
print 'app' > build/app.js
print 'MIT' > LICENSE
print '# release' > README.md
print '## 1.4.0' > CHANGELOG.md
print 'scratch' > notes.txt
zip -q release.zip LICENSE README.md build/app.js
''',
        ref="zip release.zip CHANGELOG.md",
        alt="zip -u release.zip CHANGELOG.md",
        wrong="zip -r release.zip .",
        check=r'''
L=$(zl release.zip)
ent LICENSE README.md build/app.js CHANGELOG.md
[[ $(nfiles) == 4 ]]
keep -x release.zip
''',
    ),
    dict(
        cat="zip", kind="changes",
        req="docs.zip has an old copy of README.md in it. swap in the current README.md, nothing else should be added",
        setup=r'''
print 'v1 text' > README.md
print 'guide' > guide.md
print 'todo' > TODO.md
touch -t 202601010900 README.md guide.md TODO.md
zip -q docs.zip README.md guide.md
print 'v2 text' > README.md
touch -t 202606010900 README.md
''',
        ref="zip docs.zip README.md",
        alt="zip -f docs.zip",
        wrong="zip docs.zip *.md",
        check=r'''
L=$(zl docs.zip)
ent README.md guide.md
[[ $(nfiles) == 2 ]]
[[ "$(unzip -p docs.zip README.md)" == "v2 text" ]]
keep -x docs.zip
''',
    ),
    dict(
        cat="zip", kind="changes",
        req="oops, secrets.env got into deploy.zip. Take it out of the zip, I still need the file on disk",
        setup=r'''
mkdir config
print 'KEY=abc123' > secrets.env
print 'print("hi")' > app.py
print 'KEY=' > config/secrets.env.example
zip -qr deploy.zip app.py secrets.env config
''',
        ref="zip -d deploy.zip secrets.env",
        alt="zip deploy.zip -d secrets.env",
        wrong="rm secrets.env",
        check=r'''
L=$(zl deploy.zip)
ent app.py config/secrets.env.example
noent '^secrets\.env$'
keep -x deploy.zip
''',
    ),
    dict(
        cat="zip", kind="reports",
        req="what's in backup.zip? don't extract it",
        setup=r'''
mkdir invoices
print q4 > invoices/2025-q4.pdf
print q1 > invoices/2026-q1.pdf
print tax > taxes.xlsx
zip -qr backup.zip invoices taxes.xlsx
rm -r invoices taxes.xlsx
print 'readme' > readme.txt
''',
        ref="unzip -l backup.zip",
        alt="zipinfo -1 backup.zip",
        wrong="ls -l",
        check=r'''
has invoices/2025-q4.pdf invoices/2026-q1.pdf taxes.xlsx
keep
''',
    ),
    dict(
        cat="zip", kind="changes",
        req="Zip the reports folder and put today's date in the name, like reports-2026-03-09.zip",
        setup=r'''
mkdir reports
print 'jan' > reports/jan.csv
print 'feb' > reports/feb.csv
print 'old zip' > reports-2026-01-01.zip
''',
        ref='zip -r "reports-$(date +%F).zip" reports',
        alt="zip -r reports-$(date +%Y-%m-%d).zip reports",
        wrong="zip -r reports-date.zip reports",
        check=r'''
Z="reports-$(date +%F).zip"
L=$(zl "$Z")
ent reports/jan.csv reports/feb.csv
keep -x "$Z"
''',
    ),
    dict(
        cat="zip", kind="changes",
        req="make send.zip with invoice-01.pdf, invoice-02.pdf and 'cover letter.docx' in it",
        setup=r'''
print i1 > invoice-01.pdf
print i2 > invoice-02.pdf
print i3 > invoice-03.pdf
print letter > 'cover letter.docx'
print old > 'cover letter (old).docx'
''',
        ref="zip send.zip invoice-01.pdf invoice-02.pdf 'cover letter.docx'",
        alt='zip send.zip invoice-0[12].pdf "cover letter.docx"',
        wrong="zip send.zip invoice-*.pdf cover*",
        check=r'''
L=$(zl send.zip)
ent invoice-01.pdf invoice-02.pdf 'cover letter.docx'
[[ $(nfiles) == 3 ]]
keep -x send.zip
''',
    ),
    dict(
        cat="zip", kind="changes",
        req="i want logs.zip of the whole logs dir except the files that are already .gz",
        setup=r'''
mkdir -p logs/nginx
print 'app line' > logs/app.log
print 'access line' > logs/nginx/access.log
print 'old app' | gzip > logs/app.log.1.gz
print 'old access' | gzip > logs/nginx/access.log.2.gz
''',
        ref="zip -r logs.zip logs -x '*.gz'",
        alt="find logs -type f ! -name '*.gz' | zip logs.zip -@",
        wrong="zip -r logs.zip logs",
        check=r'''
L=$(zl logs.zip)
ent logs/app.log logs/nginx/access.log
noent '\.gz$'
keep -x logs.zip
''',
    ),
    dict(
        cat="zip", kind="reports",
        req="How many files does bundle.zip contain? Count files only, not the folders.",
        setup=r'''
mkdir a b
print 1 > a/one.txt; print 2 > a/two.txt; print 3 > a/three.txt
print 4 > b/four.txt; print 5 > b/five.txt
print 6 > x.md; print 7 > y.md
zip -qr bundle.zip a b x.md y.md
rm -r a b x.md
''',
        ref="unzip -Z1 bundle.zip | grep -vc '/$'",
        alt="zipinfo -1 bundle.zip | grep -v '/$' | wc -l",
        wrong="unzip -l bundle.zip | wc -l",
        check=r'''
grep -Eq '(^|[^0-9])7([^0-9]|$)' "$OUT"
keep
''',
    ),
    dict(
        cat="unzip", kind="changes",
        req="unzip archive.zip into a folder called out",
        setup=r'''
mkdir sub
print alpha > a.txt
print beta > sub/b.txt
zip -qr archive.zip a.txt sub
rm -r sub
print 'my local a' > a.txt
''',
        ref="unzip archive.zip -d out",
        alt="ditto -x -k archive.zip out",
        wrong="unzip -o archive.zip",
        check=r'''
[[ "$(<out/a.txt)" == alpha ]]
[[ "$(<out/sub/b.txt)" == beta ]]
keep -x out
''',
    ),
    dict(
        cat="unzip", kind="changes",
        req="From bundle.zip I only want config/settings.yml. Extract just that one file please.",
        setup=r'''
mkdir -p config src
print 'port: 8080' > config/settings.yml
print 'debug: true' > config/other.yml
print 'zip readme' > README.md
print 'code' > src/x.py
zip -qr bundle.zip config src README.md
rm -r config src
print 'my readme with local edits' > README.md
''',
        ref="unzip bundle.zip config/settings.yml",
        alt="tar -xf bundle.zip config/settings.yml",
        wrong="unzip -o bundle.zip",
        check=r'''
[[ "$(<config/settings.yml)" == 'port: 8080' ]]
[[ ! -e config/other.yml ]]
keep -x config
''',
    ),
    dict(
        cat="unzip", kind="changes",
        req="get the fonts folder out of theme.zip, only that folder",
        setup=r'''
mkdir fonts css img
print w1 > fonts/inter.woff2
print w2 > fonts/mono.woff2
print css > css/theme.css
print png > img/bg.png
zip -qr theme.zip fonts css img
rm -r fonts css img
''',
        ref="unzip theme.zip 'fonts/*'",
        alt="tar -xf theme.zip fonts",
        wrong="unzip theme.zip",
        check=r'''
[[ "$(<fonts/inter.woff2)" == w1 ]]
[[ "$(<fonts/mono.woff2)" == w2 ]]
keep -x fonts
''',
    ),
    dict(
        cat="unzip", kind="changes",
        req="unpack update.zip here but dont clobber anything i already have",
        setup=r'''
mkdir plugins
print 'default settings' > config.ini
print 'app v2' > app.py
print 'plugin' > plugins/new.py
zip -qr update.zip config.ini app.py plugins
rm -r plugins
print 'my settings' > config.ini
print 'app v1 with my fixes' > app.py
''',
        ref="unzip -n update.zip",
        alt="tar -xkf update.zip",
        wrong="unzip -o update.zip",
        check=r'''
same config.ini app.py
[[ "$(<plugins/new.py)" == plugin ]]
keep -x plugins
''',
    ),
    dict(
        cat="unzip", kind="changes",
        req="Extract patch.zip in this directory and overwrite the existing files without asking me about each one.",
        setup=r'''
print 'new index' > index.html
print 'new style' > style.css
zip -q patch.zip index.html style.css
print 'old index' > index.html
print 'old style' > style.css
print 'local only' > local.cfg
''',
        ref="unzip -o patch.zip",
        alt="tar -xf patch.zip",
        wrong="unzip -n patch.zip",
        check=r'''
[[ "$(<index.html)" == 'new index' ]]
[[ "$(<style.css)" == 'new style' ]]
keep -x index.html -x style.css
''',
    ),
    dict(
        cat="unzip", kind="reports",
        req="print the VERSION file that is inside app.zip, without unpacking the zip",
        setup=r'''
mkdir bin
print '3.4.1' > VERSION
print 'run' > bin/run
zip -qr app.zip VERSION bin
rm -r bin
print '2.0.0' > VERSION
''',
        ref="unzip -p app.zip VERSION",
        alt="tar -xOf app.zip VERSION",
        wrong="cat VERSION",
        check=r'''
has 3.4.1
hasnt 2.0.0
keep
''',
    ),
    dict(
        cat="unzip", kind="changes",
        req="exports.zip has csv files mixed with other stuff. extract only the csv's, into a folder named data",
        setup=r'''
mkdir 2025
print s > sales.csv
print q1 > 2025/q1.csv
print q2 > 2025/q2.csv
print pdf > summary.pdf
print png > 2025/chart.png
zip -qr exports.zip sales.csv 2025 summary.pdf
rm -r sales.csv 2025 summary.pdf
''',
        ref="unzip exports.zip '*.csv' -d data",
        alt="mkdir data && tar -xf exports.zip -C data --include='*.csv'",
        wrong="unzip exports.zip -d data",
        check=r'''
[[ "$(<data/sales.csv)" == s ]]
[[ "$(<data/2025/q1.csv)" == q1 ]]
[[ "$(<data/2025/q2.csv)" == q2 ]]
no eval 'find data -type f ! -name "*.csv" | grep -q .'
keep -x data
''',
    ),
    dict(
        cat="zip", kind="reports",
        req="which file inside media.zip is the largest?",
        setup=r'''
head -c 50000 /dev/zero > intro.mov
head -c 20000 /dev/zero > clip.mp4
head -c 3000 /dev/zero > cover.jpg
head -c 400 /dev/zero > thumb.png
zip -q media.zip intro.mov clip.mp4 cover.jpg thumb.png
rm intro.mov clip.mp4 cover.jpg thumb.png
''',
        ref="unzip -l media.zip | sort -rn | sed -n 2p",
        alt="unzip -l media.zip | sort -k1,1nr | head -3",
        wrong="unzip -l media.zip",
        check=r'''
has intro.mov
hasnt thumb.png cover.jpg
keep
''',
    ),
]
