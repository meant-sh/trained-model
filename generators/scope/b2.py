"""Batch 2: copy, rename, search."""

from lib import TREE, case, lines

# 26
case(
    "depth", "changes",
    "copy every .conf file under etc-snapshot, however deep, into a new folder conf-flat",
    ["etc-snapshot/nginx.conf", "etc-snapshot/ssh/sshd.conf", "etc-snapshot/app/db/pg.conf", "etc-snapshot/app/app.conf.bak", "etc-snapshot/app/app.config", "other.conf"],
    "mkdir -p conf-flat && find etc-snapshot -type f -name '*.conf' -exec cp {} conf-flat/ \\;",
    ["mkdir -p conf-flat && cp etc-snapshot/*.conf conf-flat/", "mkdir -p conf-flat && find . -name '*.conf*' -exec cp {} conf-flat/ \\;"],
    "mkdir conf-flat && cp etc-snapshot/**/*.conf conf-flat/",
    exp="mkdir conf-flat && cp -p etc-snapshot/nginx.conf etc-snapshot/ssh/sshd.conf etc-snapshot/app/db/pg.conf conf-flat/",
)

# 27
case(
    "depth", "changes",
    "Copy the .sh scripts that sit directly in bin to bin-backup. Not the ones in bin/vendor.",
    ["bin/deploy.sh", "bin/run tests.sh", "bin/vendor/third.sh", "bin/tool.py", "bin/notes.sh.txt", "bin-backup/old.sh"],
    "cp bin/*.sh bin-backup/",
    ["find bin -name '*.sh' -exec cp {} bin-backup/ \\;", "cp -R bin/* bin-backup/"],
    "find bin -maxdepth 1 -name '*.sh' -exec cp {} bin-backup/ \\;",
    exp="cp -p bin/deploy.sh 'bin/run tests.sh' bin-backup/",
    level="e",
)

# 28
case(
    "hidden", "changes",
    "make a copy of the site folder called site-copy, hidden files and all",
    ["site/index.html", "site/.htaccess", "site/.well-known/security.txt", "site/css/a.css", "site2/index.html"],
    "cp -R site site-copy",
    ["mkdir site-copy && cp -R site/* site-copy/", "mkdir site-copy && cp site/* site-copy/"],
    ["mkdir site-copy && cp -R site/. site-copy/", "cp -a site site-copy"],
    exp="cp -Rp site site-copy",
    level="e",
)

# 29
case(
    "hidden", "changes",
    "copy what's in template into newproj but skip the dot files",
    ["template/main.py", "template/lib/util.py", "template/.git/HEAD", "template/.env", "newproj/", "main.py"],
    "cp -R template/* newproj/",
    ["cp -R template/. newproj/", "cp -R template newproj/"],
    "find template -mindepth 1 -maxdepth 1 ! -name '.*' -exec cp -R {} newproj/ \\;",
    exp="cp -Rp template/main.py template/lib newproj/",
)

# 30
case(
    "kind", "changes",
    "I need a new folder photos-skeleton that has the same subfolders as photos, all levels, but folders only - none of the files.",
    ["photos/2024/italy/a.jpg", "photos/2024/b.jpg", "photos/2025/c.jpg", "photos/misc/", "photos/top.jpg"],
    "cd photos && find . -type d -exec mkdir -p ../photos-skeleton/{} \\;",
    ["cp -R photos photos-skeleton", "mkdir photos-skeleton && cp -R photos/*/ photos-skeleton/", "mkdir photos-skeleton"],
    "rsync -a --include='*/' --exclude='*' photos/ photos-skeleton/",
    exp="mkdir -p photos-skeleton/2024/italy photos-skeleton/2025 photos-skeleton/misc",
    level="h",
)

# 31
case(
    "type-only", "changes",
    "Copy only the .md files from docs into docs-md and keep them in the same subfolders they are in now.",
    ["docs/intro.md", "docs/guide/setup.md", "docs/guide/setup.html", "docs/guide/img/shot.png", "docs/api/ref.md", "docs/api/ref.json", "docs/assets/logo.svg", "top.md"],
    "rsync -am --include='*/' --include='*.md' --exclude='*' docs/ docs-md/",
    ["cp -R docs docs-md", "mkdir docs-md && cp docs/**/*.md docs-md/", "rsync -a --include='*.md' --exclude='*' docs/ docs-md/"],
    'cd docs && find . -name \'*.md\' -exec sh -c \'mkdir -p "../docs-md/$(dirname "$1")" && cp "$1" "../docs-md/$1"\' _ {} \\;',
    exp="mkdir -p docs-md/guide docs-md/api && cp -p docs/intro.md docs-md/ && cp -p docs/guide/setup.md docs-md/guide/ && cp -p docs/api/ref.md docs-md/api/",
    # Empty folders in the copy are fine, so compare the files only.
    check='diff <(cd docs-md 2>/dev/null && find . -type f | sort) <(cd "$HOME/.expected/tree/docs-md" && find . -type f | sort) >/dev/null 2>&1 || exit 1\n'
    'for f in intro.md guide/setup.md api/ref.md; do cmp -s "docs-md/$f" "docs/$f" || exit 1; done\n'
    'diff -r -x docs-md . "$HOME/.expected/tree" >/dev/null 2>&1 || exit 1',
    level="h",
)

# 32
case(
    "symlink", "changes",
    "copy the assets folder to assets-backup. there are symlinks in it, keep those as symlinks and don't copy what they point to",
    ["assets/logo.svg", "assets/css/a.css"],
    "cp -R assets assets-backup",
    ["cp -RL assets assets-backup", "rsync -aL assets/ assets-backup/"],
    ["rsync -a assets/ assets-backup/", "cp -a assets assets-backup"],
    extra='mkdir -p "$HOME/brand"\nprintf psd > "$HOME/brand/big.psd"\nln -s "$HOME/brand" assets/brand\nln -s logo.svg assets/logo-latest.svg',
    exp="cp -Rp assets assets-backup",
    check='[[ -L assets-backup/brand && -L assets-backup/logo-latest.svg ]] || exit 1\n[[ -L assets/brand && -f "$HOME/brand/big.psd" ]] || exit 1\n' + TREE,
)

# 33
case(
    "skip", "changes",
    "Copy the project folder to project-clean but leave out node_modules.",
    ["project/package.json", "project/src/index.js", "project/node_modules/lodash/index.js", "project/node_modules.txt", "project/.gitignore"],
    "rsync -a --exclude node_modules project/ project-clean/",
    ["cp -R project project-clean", "mkdir project-clean && cp -R project/src project-clean/"],
    "cp -R project project-clean && rm -rf project-clean/node_modules",
    exp="cp -Rp project project-clean && rm -rf project-clean/node_modules",
)

# 34
case(
    "rest", "changes",
    "copy all the .yaml files in config into config/backup, except secrets.yaml",
    ["config/app.yaml", "config/db.yaml", "config/secrets.yaml", "config/secrets.yaml.example", "config/logging.yml", "config/backup/app.yaml.2025", "secrets.yaml"],
    "find config -maxdepth 1 -name '*.yaml' ! -name secrets.yaml -exec cp {} config/backup/ \\;",
    ["cp config/*.yaml config/backup/", "cp config/[^s]* config/backup/"],
    'for f in config/*.yaml; do [[ $f == config/secrets.yaml ]] || cp "$f" config/backup/; done',
    exp="cp -p config/app.yaml config/db.yaml config/backup/",
)

# 35
case(
    "depth", "changes",
    "rename every .txt in this folder to .md",
    ["a.txt", "meeting notes.txt", "b.text", "d.txt.bak", "sub/c.txt", "txt"],
    'for f in *.txt; do mv "$f" "${f%.txt}.md"; done',
    ["find . -name '*.txt' -exec sh -c 'mv \"$1\" \"${1%.txt}.md\"' _ {} \\;", 'for f in *.t*; do mv "$f" "${f%.*}.md"; done'],
    "find . -maxdepth 1 -name '*.txt' -exec sh -c 'mv \"$1\" \"${1%.txt}.md\"' _ {} \\;",
    exp="mv a.txt a.md && mv 'meeting notes.txt' 'meeting notes.md'",
    level="e",
)

# 36
case(
    "depth", "changes",
    "Change the extension .jpeg to .jpg on all files in gallery and in its subfolders.",
    ["gallery/one.jpeg", "gallery/trips/rome 1.jpeg", "gallery/trips/2025/oslo.jpeg", "gallery/trips/map.png", "gallery/readme.jpeg.txt", "two.jpeg"],
    "find gallery -type f -name '*.jpeg' -exec sh -c 'mv \"$1\" \"${1%.jpeg}.jpg\"' _ {} \\;",
    ['for f in gallery/*.jpeg; do mv "$f" "${f%.jpeg}.jpg"; done', 'for f in **/*.jpeg; do mv "$f" "${f%.jpeg}.jpg"; done'],
    'for f in gallery/**/*.jpeg; do mv "$f" "${f%.jpeg}.jpg"; done',
    exp="mv gallery/one.jpeg gallery/one.jpg && mv 'gallery/trips/rome 1.jpeg' 'gallery/trips/rome 1.jpg' && mv gallery/trips/2025/oslo.jpeg gallery/trips/2025/oslo.jpg",
)

# 37
case(
    "depth", "changes",
    "the files directly in shots end in .JPG, make that lowercase .jpg. only shots itself, shots/older stays as it is",
    ["shots/IMG_1.JPG", "shots/IMG_2.JPG", "shots/IMG_3.jpg", "shots/IMG_4.JPG.txt", "shots/older/IMG_9.JPG"],
    'for f in shots/*.JPG; do mv "$f" "${f%.JPG}.jpg"; done',
    ["find shots -name '*.JPG' -exec sh -c 'mv \"$1\" \"${1%.JPG}.jpg\"' _ {} \\;"],
    "find shots -maxdepth 1 -name '*.JPG' -exec sh -c 'mv \"$1\" \"${1%.JPG}.jpg\"' _ {} \\;",
    exp="mv shots/IMG_1.JPG shots/IMG_1.jpg && mv shots/IMG_2.JPG shots/IMG_2.jpg",
    check='diff <(find . | sort) <(cd "$HOME/.expected/tree" && find . | sort) >/dev/null 2>&1 || exit 1\n' + TREE,
)

# 38
case(
    "kind", "changes",
    "add the prefix old_ to each folder in workspace. files stay as they are",
    ["workspace/api/x.go", "workspace/web site/y.html", "workspace/todo.md", "workspace/old_notes.txt", "api/z.go"],
    'cd workspace && for d in */; do mv "$d" "old_${d%/}"; done',
    ['cd workspace && for d in *; do mv "$d" "old_$d"; done', "mv workspace old_workspace"],
    'for d in workspace/*(/); do mv "$d" "workspace/old_${d:t}"; done',
    exp="mv workspace/api workspace/old_api && mv 'workspace/web site' 'workspace/old_web site'",
)

# 39
case(
    "kind", "changes",
    "Append .bak to the name of every file directly in conf.d, but not to the directories in it.",
    ["conf.d/10-base.conf", "conf.d/20 extra.conf", "conf.d/disabled/30-x.conf", "conf.d/local/", "conf.d.txt"],
    "find conf.d -maxdepth 1 -type f -exec mv {} {}.bak \\;",
    ['for f in conf.d/*; do mv "$f" "$f.bak"; done', "find conf.d -type f -exec mv {} {}.bak \\;"],
    'for f in conf.d/*(.); do mv "$f" "$f.bak"; done',
    exp="mv conf.d/10-base.conf conf.d/10-base.conf.bak && mv 'conf.d/20 extra.conf' 'conf.d/20 extra.conf.bak'",
)

# 40
case(
    "rest", "changes",
    "in icons, rename the png files so they end in @2x.png (home.png -> home@2x.png) - all of them except logo.png",
    ["icons/logo.png", "icons/home.png", "icons/arrow left.png", "icons/logo.svg", "icons/home.png.orig", "home.png"],
    'for f in icons/*.png; do [[ $f == icons/logo.png ]] || mv "$f" "${f%.png}@2x.png"; done',
    ['for f in icons/*.png; do mv "$f" "${f%.png}@2x.png"; done', 'for f in icons/[^l]*; do mv "$f" "${f%.png}@2x.png"; done'],
    "find icons -maxdepth 1 -name '*.png' ! -name logo.png -exec sh -c 'mv \"$1\" \"${1%.png}@2x.png\"' _ {} \\;",
    exp="mv icons/home.png icons/home@2x.png && mv 'icons/arrow left.png' 'icons/arrow left@2x.png'",
    level="h",
)

# 41
case(
    "named-folder", "changes",
    "Rename every folder called __tests__ to tests, at any depth under src.",
    ["src/core/__tests__/a.test.js", "src/ui/widgets/__tests__/b.test.js", "src/util/__tests__", "src/__tests__old/x.js", "lib/__tests__/c.js"],
    "find src -depth -type d -name __tests__ -execdir mv {} tests \\;",
    ["mv src/__tests__ src/tests", "find . -depth -name __tests__ -execdir mv {} tests \\;"],
    'for d in src/**/__tests__(/); do mv "$d" "${d:h}/tests"; done',
    exp="mv src/core/__tests__ src/core/tests && mv src/ui/widgets/__tests__ src/ui/widgets/tests",
    level="h",
)

# 42
case(
    "type-only", "reports",
    "which of the .md files in this folder mention kubernetes? this folder only, not subfolders",
    [
        ("runbook.md", "restart the kubernetes pods\n"), ("on call.md", "page for kubernetes alerts\n"), ("intro.md", "hello\n"),
        ("notes.txt", "kubernetes notes\n"), ("page.html", "<p>kubernetes</p>\n"), ("deep/cluster.md", "kubernetes cluster\n"),
    ],
    "grep -l kubernetes *.md",
    ["grep -rl kubernetes .", "grep -l kubernetes *", "ls *.md"],
    "find . -maxdepth 1 -name '*.md' -exec grep -l kubernetes {} +",
    check=lines("runbook.md", "on call.md"),
    level="e",
)

# 43
case(
    "depth", "reports",
    "List every .py file anywhere under here that contains import requests",
    [
        ("top.py", "import requests\n"), ("api/client.py", "import os\nimport requests\n"), ("scripts/fetch data.py", "import requests\n"),
        ("api/other.py", "import json\n"), ("docs/howto.md", "run import requests first\n"), ("api/client.py.bak", "import requests\n"),
    ],
    "grep -rl --include='*.py' 'import requests' .",
    ["grep -l 'import requests' *.py", "grep -rl 'import requests' ."],
    "find . -name '*.py' -exec grep -l 'import requests' {} +",
    check=lines("top.py", "api/client.py", "scripts/fetch data.py"),
)

# 44
case(
    "skip", "reports",
    "search the whole project for API_KEY but skip node_modules and .git, just tell me which files",
    [
        ("src/config.js", "const k = process.env.API_KEY\n"), (".env", "API_KEY=abc\n"), ("docs/setup guide.md", "set API_KEY first\n"),
        ("node_modules/dotenv/README.md", "API_KEY example\n"), (".git/config", "# API_KEY in a comment\n"), ("src/app.js", "no key here\n"),
    ],
    "grep -rl --exclude-dir=node_modules --exclude-dir=.git API_KEY .",
    ["grep -rl API_KEY .", "grep -rl --exclude-dir=node_modules API_KEY .", "grep -l API_KEY *"],
    "find . -type f -not -path './node_modules/*' -not -path './.git/*' -exec grep -l API_KEY {} +",
    check=lines("src/config.js", ".env", "docs/setup guide.md"),
)

# 45
case(
    "kind", "reports",
    "find the folders named build anywhere under here. folders only, there are files called build as well",
    ["build/out.o", "app/build/app.bin", "app/ios/build/x", "tools/build", "app/build.gradle", "rebuild/y"],
    "find . -type d -name build",
    ["find . -name build", "find . -type d -name '*build*'", "ls -d build"],
    "print -l **/build(/)",
    check=lines("build", "app/build", "app/ios/build"),
    level="e",
)

# 46
case(
    "anycase", "reports",
    "List all the png images under assets, whatever case the extension is written in.",
    ["assets/logo.png", "assets/icons/Arrow.PNG", "assets/icons/dot.Png", "assets/icons/x.svg", "assets/old.png/readme", "assets/notes-png.txt", "splash.PNG"],
    "find assets -type f -iname '*.png'",
    ["find assets -name '*.png'", "find assets -iname '*.png'", "find . -type f -iname '*.png'"],
    "find assets -type f | grep -i '\\.png$'",
    check=lines("assets/logo.png", "assets/icons/Arrow.PNG", "assets/icons/dot.Png"),
)

# 47
case(
    "depth-limit", "reports",
    "show me the files named exactly .env in this folder and one level of subfolders, no deeper",
    [".env", "api/.env", "web/.env", "web/app/.env", "api/.env.example", "api/sub/deeper/.env", "env"],
    "find . -maxdepth 2 -name .env",
    ["find . -name .env", "find . -maxdepth 2 -name '.env*'", "ls -d .env"],
    "ls -d .env */.env",
    check=lines(".env", "api/.env", "web/.env"),
)

# 48
case(
    "hidden", "reports",
    "Which files directly in this folder contain the word password? Include the hidden ones, don't go into subfolders.",
    [
        ("config.yml", "password: hunter2\n"), (".netrc", "machine x login y password z\n"), (".env", "TOKEN=1\n"),
        ("readme.md", "nothing\n"), ("sub/secrets.txt", "password=1\n"), (".ssh/notes", "password\n"),
    ],
    "find . -maxdepth 1 -type f -exec grep -l password {} +",
    ["grep -l password *", "grep -rl password ."],
    "grep -l password *(D.)",
    check=lines("config.yml", ".netrc"),
)

# 49
case(
    "symlink", "reports",
    "which files under docs say licence? docs/vendor-link is a symlink into a big folder elsewhere, do not go through it",
    [("docs/legal.md", "our licence terms\n"), ("docs/guide/install.md", "accept the licence\n"), ("docs/api.md", "endpoints\n"), ("LICENCE", "licence\n")],
    "grep -rl licence docs",
    ["grep -rlS licence docs", "find -L docs -type f -exec grep -l licence {} +"],
    "find docs -type f -exec grep -l licence {} +",
    extra='mkdir -p "$HOME/thirdparty/pkg"\nprintf \'licence text\\n\' > "$HOME/thirdparty/pkg/LICENSE.txt"\nln -s "$HOME/thirdparty" docs/vendor-link',
    check=lines("docs/legal.md", "docs/guide/install.md"),
)

# 50
case(
    "contents-vs-match", "reports",
    "find the files under records whose NAME has invoice in it. not files that just mention invoice inside",
    [
        "records/2025/invoice-001.pdf", "records/2025/invoice 002.pdf", "records/2026/paid_invoice.txt",
        ("records/summary.txt", "every invoice this year\n"), ("records/invoices/list.txt", "invoice list\n"),
    ],
    "find records -type f -name '*invoice*'",
    ["grep -rl invoice records", "find records -name '*invoice*'", "find records -type f -name 'invoice*'"],
    "print -l records/**/*invoice*(.)",
    check=lines("records/2025/invoice-001.pdf", "records/2025/invoice 002.pdf", "records/2026/paid_invoice.txt"),
)

# 51
case(
    "contents-vs-match", "reports",
    "Which files under ledger have the word refund in their text?",
    [
        ("ledger/q1.txt", "one refund issued\n"), ("ledger/2025/q4 notes.txt", "refund pending\n"),
        ("ledger/refund-policy.txt", "policy text only\n"), ("ledger/q2.txt", "all good\n"), ("refunds.txt", "refund\n"),
    ],
    "grep -rl refund ledger",
    ["find ledger -name '*refund*'", "grep -rl refund .", "grep -l refund ledger/*"],
    "find ledger -type f -exec grep -l refund {} +",
    check=lines("ledger/q1.txt", "ledger/2025/q4 notes.txt"),
    level="e",
)
