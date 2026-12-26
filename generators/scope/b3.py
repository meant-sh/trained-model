"""Batch 3: replace in files, chmod, count."""

from lib import PERM, PERMU, case, num

# 52
case(
    "type-only", "changes",
    "replace Acme Corp with Initech in the .md files in this folder. only the .md ones here, the txt and html have the same text and must not change",
    [
        ("about.md", "Acme Corp builds things\n"), ("staff handbook.md", "Welcome to Acme Corp. Acme Corp rocks\n"),
        ("contract.txt", "Acme Corp\n"), ("page.html", "<h1>Acme Corp</h1>\n"), ("archive/old.md", "Acme Corp\n"), ("plain.md", "no name\n"),
    ],
    "sed -i '' 's/Acme Corp/Initech/g' *.md",
    ["grep -rl 'Acme Corp' . | xargs sed -i '' 's/Acme Corp/Initech/g'", "sed -i '' 's/Acme Corp/Initech/g' *.*", "sed -i '' 's/Acme Corp/Initech/' *.md"],
    "perl -pi -e 's/Acme Corp/Initech/g' *.md",
    exp="printf 'Initech builds things\\n' > about.md\nprintf 'Welcome to Initech. Initech rocks\\n' > 'staff handbook.md'",
    level="e",
)

# 53
case(
    "depth", "changes",
    "Change http://old.example.com to https://new.example.com in every .html file under site, all subfolders. Other file types stay untouched.",
    [
        ("site/index.html", '<a href="http://old.example.com/a">a</a>\n'), ("site/blog/post one.html", "see http://old.example.com and http://old.example.com/b\n"),
        ("site/blog/2025/x.html", "http://old.example.com\n"), ("site/js/app.js", "fetch('http://old.example.com')\n"),
        ("site/sitemap.xml", "<loc>http://old.example.com</loc>\n"), ("index.html", "http://old.example.com\n"),
    ],
    "find site -type f -name '*.html' -exec sed -i '' 's|http://old\\.example\\.com|https://new.example.com|g' {} +",
    ["sed -i '' 's|http://old\\.example\\.com|https://new.example.com|g' site/*.html", "grep -rl --null old.example.com . | xargs -0 sed -i '' 's|http://old\\.example\\.com|https://new.example.com|g'"],
    "perl -pi -e 's|http://old\\.example\\.com|https://new.example.com|g' site/**/*.html",
    exp="printf '%s\\n' '<a href=\"https://new.example.com/a\">a</a>' > site/index.html\n"
    "printf 'see https://new.example.com and https://new.example.com/b\\n' > 'site/blog/post one.html'\n"
    "printf 'https://new.example.com\\n' > site/blog/2025/x.html",
)

# 54
case(
    "skip", "changes",
    "rename the string oldpkg to newpkg in all files of this project except inside .git and node_modules",
    [
        ("src/main.js", "require('oldpkg')\n"), ("docs/read me.md", "oldpkg docs, oldpkg faq\n"), (".github/ci.yml", "run: oldpkg test\n"),
        (".git/config", "url = git@host:me/oldpkg.git\n"), ("node_modules/oldpkg/package.json", '{"name":"oldpkg"}\n'), ("LICENSE", "MIT\n"),
    ],
    "grep -rl --null --exclude-dir=.git --exclude-dir=node_modules oldpkg . | xargs -0 sed -i '' 's/oldpkg/newpkg/g'",
    ["grep -rl --null oldpkg . | xargs -0 sed -i '' 's/oldpkg/newpkg/g'", "sed -i '' 's/oldpkg/newpkg/g' src/*.js docs/*.md", "grep -rl --null --exclude-dir=node_modules oldpkg . | xargs -0 sed -i '' 's/oldpkg/newpkg/g'"],
    "find . -type f -not -path './.git/*' -not -path './node_modules/*' -exec sed -i '' 's/oldpkg/newpkg/g' {} +",
    exp="printf \"require('newpkg')\\n\" > src/main.js\nprintf 'newpkg docs, newpkg faq\\n' > 'docs/read me.md'\nprintf 'run: newpkg test\\n' > .github/ci.yml",
    level="h",
)

# 55
case(
    "depth", "changes",
    "In the files directly in templates (not in its subfolders) change {{year}} to 2027.",
    [
        ("templates/header.html", "(c) {{year}}\n"), ("templates/footer.txt", "{{year}} all rights, {{year}}\n"),
        ("templates/partials/nav.html", "{{year}}\n"), ("emails/welcome.html", "{{year}}\n"), ("templates/plain", "none\n"),
    ],
    "find templates -maxdepth 1 -type f -exec sed -i '' 's/{{year}}/2027/g' {} +",
    ["grep -rl --null '{{year}}' templates | xargs -0 sed -i '' 's/{{year}}/2027/g'", "sed -i '' 's/{{year}}/2027/g' templates/*.html"],
    "sed -i '' 's/{{year}}/2027/g' templates/*(.)",
    exp="printf '(c) 2027\\n' > templates/header.html\nprintf '2027 all rights, 2027\\n' > templates/footer.txt",
)

# 56
case(
    "hidden", "changes",
    "swap localhost:3000 for localhost:8080 in every file in this folder, dotfiles like .env too. top level only, leave server/ alone",
    [
        ("config.js", "url: 'http://localhost:3000/api'\n"), (".env", "URL=localhost:3000\n"), (".env.local", "URL=localhost:3000\nALT=localhost:3000\n"),
        ("readme.md", "nothing\n"), ("server/dev.js", "listen localhost:3000\n"),
    ],
    "find . -maxdepth 1 -type f -exec sed -i '' 's/localhost:3000/localhost:8080/g' {} +",
    ["sed -i '' 's/localhost:3000/localhost:8080/g' *.*", "grep -rl --null localhost:3000 . | xargs -0 sed -i '' 's/localhost:3000/localhost:8080/g'"],
    "sed -i '' 's/localhost:3000/localhost:8080/g' *(D.)",
    exp="printf \"url: 'http://localhost:8080/api'\\n\" > config.js\nprintf 'URL=localhost:8080\\n' > .env\nprintf 'URL=localhost:8080\\nALT=localhost:8080\\n' > .env.local",
)

# 57
case(
    "anycase", "changes",
    "Under notes there are text files ending .txt, .TXT and even .Txt. In all of them, at any depth, replace colour with color.",
    [
        ("notes/a.txt", "colour red, colour blue\n"), ("notes/B.TXT", "colour\n"), ("notes/old/c.Txt", "the colour\n"),
        ("notes/d.md", "colour\n"), ("e.TXT", "colour\n"), ("notes/old/txt.cfg", "colour\n"),
    ],
    "find notes -type f -iname '*.txt' -exec sed -i '' 's/colour/color/g' {} +",
    ["find notes -name '*.txt' -exec sed -i '' 's/colour/color/g' {} +", "grep -rl --null colour notes | xargs -0 sed -i '' 's/colour/color/g'", "find . -iname '*.txt' -exec sed -i '' 's/colour/color/g' {} +"],
    "sed -i '' 's/colour/color/g' notes/**/*.[tT][xX][tT]",
    exp="printf 'color red, color blue\\n' > notes/a.txt\nprintf 'color\\n' > notes/B.TXT\nprintf 'the color\\n' > notes/old/c.Txt",
)

# 58
case(
    "rest", "changes",
    "bump 1.4.2 to 1.5.0 in all the json files here except package-lock.json",
    [
        ("package.json", '{"version": "1.4.2"}\n'), ("manifest.json", '{"v": "1.4.2", "min": "1.4.2"}\n'), ("package-lock.json", '{"version": "1.4.2"}\n'),
        ("version.txt", "1.4.2\n"), ("sub/app.json", '{"version": "1.4.2"}\n'),
    ],
    "find . -maxdepth 1 -name '*.json' ! -name package-lock.json -exec sed -i '' 's/1\\.4\\.2/1.5.0/g' {} +",
    ["sed -i '' 's/1\\.4\\.2/1.5.0/g' *.json", "sed -i '' 's/1\\.4\\.2/1.5.0/g' package.json"],
    'for f in *.json; do [[ $f == package-lock.json ]] || sed -i \'\' \'s/1\\.4\\.2/1.5.0/g\' "$f"; done',
    exp="printf '%s\\n' '{\"version\": \"1.5.0\"}' > package.json\nprintf '%s\\n' '{\"v\": \"1.5.0\", \"min\": \"1.5.0\"}' > manifest.json",
    level="h",
)

# 59
case(
    "named-folder", "changes",
    "in every file called config.ini anywhere under services, change debug=true to debug=false",
    [
        ("services/config.ini", "debug=true\nname=root\n"), ("services/auth/config.ini", "name=auth\ndebug=true\n"), ("services/billing/eu/config.ini", "debug=true\n"),
        ("services/auth/config.ini.sample", "debug=true\n"), ("services/myconfig.ini", "debug=true\n"), ("config.ini", "debug=true\n"),
    ],
    "find services -type f -name config.ini -exec sed -i '' 's/debug=true/debug=false/' {} +",
    ["sed -i '' 's/debug=true/debug=false/' services/config.ini", "find . -name '*config.ini*' -exec sed -i '' 's/debug=true/debug=false/' {} +"],
    "sed -i '' 's/debug=true/debug=false/' services/**/config.ini",
    exp="printf 'debug=false\\nname=root\\n' > services/config.ini\nprintf 'name=auth\\ndebug=false\\n' > services/auth/config.ini\nprintf 'debug=false\\n' > services/billing/eu/config.ini",
)

# 60
case(
    "named-folder", "changes",
    "Set port = 8000 to port = 9000 in api/settings.toml. Only that one; the other settings.toml files keep 8000.",
    [
        ("api/settings.toml", "port = 8000\nhost = 'a'\n"), ("web/settings.toml", "port = 8000\n"), ("worker/settings.toml", "port = 8000\n"),
        ("settings.toml", "port = 8000\n"), ("api/settings.toml.bak", "port = 8000\n"),
    ],
    "sed -i '' 's/port = 8000/port = 9000/' api/settings.toml",
    ["find . -name settings.toml -exec sed -i '' 's/port = 8000/port = 9000/' {} +", "sed -i '' 's/port = 8000/port = 9000/' api/settings.toml*"],
    "perl -pi -e 's/port = 8000/port = 9000/' api/settings.toml",
    exp="printf \"port = 9000\\nhost = 'a'\\n\" > api/settings.toml",
    level="e",
)

# 61
case(
    "kind", "changes",
    "make all the files under public 644 and leave the directory permissions the way they are",
    ["public/index.html", "public/js/app.js", "public/css/s.css", "public/img/a b.png", "private/key.txt"],
    "find public -type f -exec chmod 644 {} +",
    ["chmod -R 644 public", "chmod 644 public/*", "find . -type f -exec chmod 644 {} +"],
    "chmod 644 public/**/*(.)",
    extra="chmod 600 public/index.html private/key.txt\nchmod 755 public/js/app.js\nchmod 640 public/css/s.css\nchmod 700 public/img\nchmod 750 public/js",
    exp="chmod 644 public/index.html public/js/app.js public/css/s.css 'public/img/a b.png'",
    check=PERM,
)

# 62
case(
    "kind", "changes",
    "Set every directory under share, and share itself, to 755. Don't change the mode of any file.",
    ["share/a.txt", "share/docs/b.txt", "share/docs/deep/c.sh", "share/my stuff/d.txt", "other/e.txt"],
    "find share -type d -exec chmod 755 {} +",
    ["chmod -R 755 share", "chmod 755 share", "find . -type d -exec chmod 755 {} +"],
    "chmod 755 share share/**/*(/)",
    extra="chmod 600 share/a.txt share/docs/b.txt\nchmod 700 share share/docs share/docs/deep 'share/my stuff' other",
    exp="chmod 755 share share/docs share/docs/deep 'share/my stuff'",
    check=PERM,
)

# 63
case(
    "depth", "changes",
    "make the .sh scripts in this folder executable (just this folder)",
    ["deploy.sh", "run all.sh", "tools/helper.sh", "notes.txt", "setup.sh.disabled"],
    "chmod +x *.sh",
    ["find . -name '*.sh' -exec chmod +x {} +", "chmod +x *", "chmod +x deploy.sh"],
    ["chmod u+x ./*.sh", "find . -maxdepth 1 -name '*.sh' -exec chmod +x {} +"],
    exp="chmod +x deploy.sh 'run all.sh'",
    check=PERMU,
    level="e",
)

# 64
case(
    "depth", "changes",
    "Every .py file under scripts should be executable for me, the owner. Subfolders included.",
    ["scripts/a.py", "scripts/lib/b.py", "scripts/lib/deep/c d.py", "scripts/lib/c.txt", "scripts/run.sh", "other/d.py"],
    "find scripts -type f -name '*.py' -exec chmod u+x {} +",
    ["chmod u+x scripts/*.py", "chmod -R u+x scripts", "find . -name '*.py' -exec chmod u+x {} +"],
    "chmod u+x scripts/**/*.py",
    exp="chmod u+x scripts/a.py scripts/lib/b.py 'scripts/lib/deep/c d.py'",
    check=PERMU,
)

# 65
case(
    "skip", "changes",
    "take away write permission (for everyone) from all the files under release, but not from the ones in release/logs",
    ["release/app.bin", "release/lib/x.so", "release/READ ME.txt", "release/logs.txt", "release/logs/app.log", "release/logs/old/a.log", "staging/app.bin"],
    "find release -type f -not -path 'release/logs/*' -exec chmod a-w {} +",
    ["chmod -R a-w release", "find release -type f -exec chmod a-w {} +", "chmod a-w release/*"],
    "find release -path release/logs -prune -o -type f -exec chmod a-w {} +",
    exp="chmod a-w release/app.bin release/lib/x.so 'release/READ ME.txt' release/logs.txt",
    check=PERM,
    level="h",
)

# 66
case(
    "type-only", "changes",
    "chmod 600 every file named id_rsa or ending in .pem, anywhere under keys. nothing else in there changes",
    ["keys/id_rsa", "keys/server.pem", "keys/old/id_rsa", "keys/old/ca chain.pem", "keys/id_rsa.pub", "keys/cert.pem.txt", "keys/readme", "id_rsa"],
    "find keys -type f \\( -name id_rsa -o -name '*.pem' \\) -exec chmod 600 {} +",
    ["chmod -R 600 keys", "chmod 600 keys/id_rsa keys/*.pem", "find keys -type f -exec chmod 600 {} +", "find . -type f \\( -name 'id_rsa*' -o -name '*.pem*' \\) -exec chmod 600 {} +"],
    "chmod 600 keys/**/(id_rsa|*.pem)(.)",
    exp="chmod 600 keys/id_rsa keys/server.pem keys/old/id_rsa 'keys/old/ca chain.pem'",
    check=PERM,
    level="h",
)

# 67
case(
    "hidden", "changes",
    "Make the files at the top level of this folder private (600), hidden ones included. Folders and what is inside them stay as they are.",
    ["a.txt", ".secrets", "b c.txt", "sub/x.txt", ".config/y.conf"],
    "find . -maxdepth 1 -type f -exec chmod 600 {} +",
    ["chmod 600 *", "chmod 600 *.txt", "find . -type f -exec chmod 600 {} +"],
    "chmod 600 *(D.)",
    exp="chmod 600 a.txt .secrets 'b c.txt'",
    check=PERM,
)

# 68
case(
    "kind", "reports",
    "how many files are in this folder? don't count the subfolders or anything in them",
    ["a.txt", "b.txt", "c d.txt", "Makefile", "sub/e.txt", "sub/f.txt", "sub2/"],
    "find . -maxdepth 1 -type f | wc -l",
    ["ls | wc -l", "find . -type f | wc -l", "find . -maxdepth 1 | wc -l"],
    ["ls -p | grep -vc /", "print -l *(.) | wc -l"],
    check=num(4),
    level="e",
)

# 69
case(
    "hidden", "reports",
    "How many files are there in total under data, at every level, hidden ones too?",
    ["data/a.csv", "data/b/c.csv", "data/b/d/e.csv", "data/.cache-index", "data/b/.hidden.csv", "data/emptydir/", "outside.csv"],
    "find data -type f | wc -l",
    ["ls data | wc -l", "find data | wc -l", "print -l data/**/*(.) | wc -l", "find . -type f | wc -l"],
    "print -l data/**/*(D.) | wc -l",
    check=num(5),
    level="e",
)

# 70
case(
    "kind", "reports",
    "number of subfolders directly inside projects",
    ["projects/alpha/a", "projects/beta/inner/b", "projects/gamma delta/", "projects/file.txt", "projects/alpha.txt", "elsewhere/x"],
    "find projects -mindepth 1 -maxdepth 1 -type d | wc -l",
    ["ls projects | wc -l", "find projects -type d | wc -l", "find projects -mindepth 1 -type d | wc -l"],
    "ls -d projects/*/ | wc -l",
    check=num(3),
    level="e",
)

# 71
case(
    "depth", "reports",
    "count the .swift files in the whole Sources tree",
    ["Sources/App/main.swift", "Sources/App/Views/list view.swift", "Sources/Lib/b.swift", "Sources/Lib/b.swift.orig", "Sources/Lib/readme.md", "Tests/t.swift"],
    "find Sources -type f -name '*.swift' | wc -l",
    ["ls Sources/*/*.swift | wc -l", "find . -name '*.swift' | wc -l", "find Sources -type f | wc -l"],
    "print -l Sources/**/*.swift | wc -l",
    check=num(3),
    level="e",
)

# 72
case(
    "contents-vs-match", "reports",
    "How many lines in total contain ERROR across the .log files in logs?",
    [
        ("logs/app.log", "ERROR one\ninfo\nERROR two\n"), ("logs/db.log", "ERROR a\nERROR b\nERROR c\n"),
        ("logs/web.log", "info only\n"), ("logs/notes.txt", "ERROR in notes\n"),
    ],
    "cat logs/*.log | grep -c ERROR",
    ["grep -l ERROR logs/*.log | wc -l", "grep -c ERROR logs/*.log", "grep -r ERROR logs | wc -l"],
    "grep -h ERROR logs/*.log | wc -l",
    check=num(5),
)

# 73
case(
    "contents-vs-match", "reports",
    "how many of the .log files in srvlogs have FATAL in them at all",
    [
        ("srvlogs/a.log", "FATAL x\nFATAL y\n"), ("srvlogs/b.log", "ok\nFATAL z\n"), ("srvlogs/c.log", "ok\n"),
        ("srvlogs/d.log", "FATAL 1\nFATAL 2\nFATAL 3\n"), ("srvlogs/e.txt", "FATAL\n"),
    ],
    "grep -l FATAL srvlogs/*.log | wc -l",
    ["cat srvlogs/*.log | grep -c FATAL", "grep -rl FATAL srvlogs | wc -l", "ls srvlogs/*.log | wc -l"],
    "grep -c FATAL srvlogs/*.log | grep -vc ':0$'",
    check=num(3),
)

# 74
case(
    "skip", "reports",
    "How many .js files does this project have, not counting anything inside a node_modules folder at any level?",
    ["index.js", "src/a.js", "src/b.js", "src/c.json", "node_modules/x/index.js", "packages/p/node_modules/y/y.js", "packages/p/p.js"],
    "find . -type f -name '*.js' -not -path '*/node_modules/*' | wc -l",
    ["find . -name '*.js' | wc -l", "find . -name '*.js' -not -path './node_modules/*' | wc -l", "ls *.js | wc -l"],
    "find . -name node_modules -prune -o -type f -name '*.js' -print | wc -l",
    check=num(4),
)

# 75
case(
    "anycase", "reports",
    "how many jpeg photos are in import? the extensions are a mix of .jpg .JPG .jpeg and .JPEG",
    ["import/a.jpg", "import/b.JPG", "import/c.jpeg", "import/d.JPEG", "import/e.png", "import/f.jpg.xmp", "import/g.HEIC", "h.jpg"],
    "find import -type f \\( -iname '*.jpg' -o -iname '*.jpeg' \\) | wc -l",
    ["ls import/*.jpg | wc -l", "find import -iname '*.jpg' | wc -l", "ls import | grep -ic jp", "ls import | wc -l"],
    "ls import | grep -Eic '\\.jpe?g$'",
    check=num(4),
)

# 76
case(
    "empty", "reports",
    "count the empty files under queue (files, I don't care about empty folders)",
    [("queue/a.job", ""), "queue/b.job", ("queue/failed/c d.job", ""), "queue/failed/e.job", "queue/done/", ("z.job", "")],
    "find queue -type f -empty | wc -l",
    ["find queue -empty | wc -l", "find . -type f -empty | wc -l", "find queue -type f | wc -l"],
    "find queue -type f -size 0 | wc -l",
    check=num(2),
)

# 77
case(
    "empty", "reports",
    "How many of the folders directly in batches are not empty? One that holds only a hidden file still counts as not empty.",
    ["batches/b1/file", "batches/b2/", "batches/b3/.done", "batches/b4/sub/", "batches/b5/", "batches/note.txt"],
    "find batches -mindepth 1 -maxdepth 1 -type d ! -empty | wc -l",
    ["find batches -type d | wc -l", "ls -d batches/*/ | wc -l", "find batches -mindepth 1 ! -empty | wc -l", 'for d in batches/*(/); do [[ -n "$(ls "$d")" ]] && print "$d"; done | wc -l'],
    'for d in batches/*(/); do [[ -n "$(ls -A "$d")" ]] && print -r -- "$d"; done | wc -l',
    check=num(3),
    level="h",
)

# 78
case(
    "depth-limit", "reports",
    "count the Makefiles here, at most two levels down: ./Makefile and ./x/Makefile count, ./x/y/Makefile does not",
    ["Makefile", "lib/Makefile", "lib/ext/Makefile", "tools/Makefile", "tools/x/y/Makefile", "Makefile.inc", "docs/about-make.md"],
    "find . -maxdepth 2 -name Makefile | wc -l",
    ["find . -name Makefile | wc -l", "find . -maxdepth 1 -name Makefile | wc -l", "find . -maxdepth 2 -name 'Makefile*' | wc -l"],
    "ls Makefile */Makefile | wc -l",
    check=num(3),
)
