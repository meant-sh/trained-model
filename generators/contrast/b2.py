"""Batch 2: letter case, whole words, depth, files and folders, copy and move, replace and keep."""
from lib import *

# --- case-sensitive versus any case ---
C("case", "show the lines in changelog.txt that contain Fix with a capital F, exactly like that",
r'''printf 'Fix crash on start\nprefix handling improved\nAdd dark mode\nFIX typo in docs\nFix: memory leak\nfixed tests\n' > changelog.txt
''' + expect("Fix crash on start\nFix: memory leak\n") + snap("changelog.txt"),
"grep 'Fix' changelog.txt",
SAME + UNCH,
"reports", wrong="grep -i 'Fix' changelog.txt", alt="awk '/Fix/' changelog.txt")

C("case", "find lines in feedback.txt mentioning refund, in any capitalization",
r'''printf 'I want a refund now\nGreat product\nREFUND PLEASE\nRefund was quick\nfunding question\n' > feedback.txt
''' + expect("I want a refund now\nREFUND PLEASE\nRefund was quick\n") + snap("feedback.txt"),
"grep -i 'refund' feedback.txt",
SAME + UNCH,
"reports", wrong="grep 'refund' feedback.txt", alt="awk 'tolower($0) ~ /refund/' feedback.txt")

C("case", "Find every file named readme.md under projects, whatever the letter case of the name is.",
r'''mkdir -p projects/alpha projects/beta/docs projects/gamma
echo 1 > projects/alpha/README.md; echo 2 > projects/beta/docs/readme.md; echo 3 > projects/gamma/ReadMe.MD; echo 4 > projects/gamma/readme.md.old; echo 5 > projects/alpha/notes.md
''',
"find projects -type f -iname 'readme.md'",
yes("alpha/README.md", "beta/docs/readme.md", "gamma/ReadMe.MD") + no("readme.md.old", "notes.md"),
"reports", wrong="find projects -type f -name 'readme.md'", alt="find projects -iname readme.md")

C("case", "where under vendor are the files called Makefile? must be spelled exactly that way, capital M",
r'''mkdir -p vendor/zlib vendor/lua vendor/sqlite vendor/curl
echo 1 > vendor/zlib/Makefile; echo 2 > vendor/lua/makefile; echo 3 > vendor/sqlite/Makefile; echo 4 > vendor/curl/MAKEFILE; echo 5 > vendor/curl/Makefile.in
''',
"find vendor -type f -name 'Makefile'",
yes("zlib/Makefile", "sqlite/Makefile") + no("lua", "curl"),
"reports", wrong="find vendor -type f -iname 'Makefile'", alt="find vendor -name Makefile -print")

# --- whole word versus substring ---
C("word-vs-substring", "lines in inventory.txt with the whole word cat, not category or concat",
r'''printf 'black cat, 2\ncategory: pets\nconcat strings\nthe cat sat\ndog\ncats: 4\n' > inventory.txt
''' + expect("black cat, 2\nthe cat sat\n") + snap("inventory.txt"),
"grep -w 'cat' inventory.txt",
SAME + UNCH,
"reports", wrong="grep 'cat' inventory.txt", alt="grep '[[:<:]]cat[[:>:]]' inventory.txt")

C("word-vs-substring", "Show every line of words.txt that has port anywhere in it, including inside longer words like export.",
r'''printf 'export PATH\nopen port 22\nairport shuttle\npotato\nreporting\nsupport\npost\n' > words.txt
''' + expect("export PATH\nopen port 22\nairport shuttle\nreporting\nsupport\n") + snap("words.txt"),
"grep 'port' words.txt",
SAME + UNCH,
"reports", wrong="grep -w 'port' words.txt", alt="awk '/port/' words.txt")

C("word-vs-substring", "in notes.md change the word log to journal everywhere but dont touch longer words like login or catalog",
r'''printf 'check the log daily\nlogin page is slow\nthe catalog needs a log entry\nlog: rotate log files\nblog post\n' > notes.md
echo untouched > log.md
''' + expect("check the journal daily\nlogin page is slow\nthe catalog needs a journal entry\njournal: rotate journal files\nblog post\n") + snap("log.md"),
"sed -i '' 's/[[:<:]]log[[:>:]]/journal/g' notes.md",
'diff notes.md "$HOME/.expected/out" >/dev/null || exit 1\n' + UNCH,
"changes", wrong="sed -i '' 's/log/journal/g' notes.md", alt="perl -pi -e 's/\\blog\\b/journal/g' notes.md")

C("word-vs-substring", "Replace color with colour throughout style-guide.txt, also when it is part of a longer word such as colorful. Edit the file itself.",
r'''printf 'pick a color\ncolorful charts, color and more color\nmulticolored\nno match here\n' > style-guide.txt
echo color > other-guide.txt
''' + expect("pick a colour\ncolourful charts, colour and more colour\nmulticoloured\nno match here\n") + snap("other-guide.txt"),
"sed -i '' 's/color/colour/g' style-guide.txt",
'diff style-guide.txt "$HOME/.expected/out" >/dev/null || exit 1\n' + UNCH,
"changes", wrong="sed -i '' 's/[[:<:]]color[[:>:]]/colour/g' style-guide.txt", alt="perl -pi -e 's/color/colour/g' style-guide.txt")

# --- this folder only versus all subfolders ---
C("depth", "list the .md files in this folder, not the ones in subfolders",
r'''mkdir -p drafts/old
echo 1 > README.md; echo 2 > "meeting notes.md"; echo 3 > drafts/chapter1.md; echo 4 > drafts/old/outline.md; echo 5 > todo.txt
''',
"ls *.md",
yes("README.md", "meeting notes.md") + no("chapter1.md", "outline.md", "todo.txt"),
"reports", wrong="find . -name '*.md'", alt="find . -maxdepth 1 -name '*.md'")

C("depth", "list every .yaml file here and in all the subfolders too",
r'''mkdir -p services/api/deploy "k8s base"
echo 1 > compose.yaml; echo 2 > services/api/deploy/prod.yaml; echo 3 > "k8s base/ingress.yaml"; echo 4 > services/api/config.yml; echo 5 > yaml-notes.txt
''',
"find . -name '*.yaml'",
yes("compose.yaml", "services/api/deploy/prod.yaml", "k8s base/ingress.yaml") + no("config.yml", "yaml-notes.txt"),
"reports", wrong="ls *.yaml", alt="ls **/*.yaml")

C("depth", "delete the .pyc files in this directory only, leave the subdirectories alone",
r'''mkdir -p pkg/__pycache__
echo 1 > main.pyc; echo 2 > "old helper.pyc"; echo 3 > pkg/mod.pyc; echo 4 > pkg/__pycache__/mod.cpython-312.pyc; echo 5 > main.py
''' + snap("pkg/mod.pyc", "pkg/__pycache__/mod.cpython-312.pyc", "main.py"),
"rm -- *.pyc",
'[[ ! -e main.pyc && ! -e "old helper.pyc" ]] || exit 1\n' + UNCH,
"changes", wrong="find . -name '*.pyc' -delete", alt="find . -maxdepth 1 -name '*.pyc' -delete")

C("depth", "Remove all .orig files in this folder and in everything below it.",
r'''mkdir -p src/net "src/ui widgets"
echo 1 > merge.c.orig; echo 2 > src/net/tcp.c.orig; echo 3 > "src/ui widgets/button.c.orig"; echo 4 > src/net/tcp.c; echo 5 > original.txt; echo 6 > src/orig-readme.md
''' + snap("src/net/tcp.c", "original.txt", "src/orig-readme.md"),
"find . -type f -name '*.orig' -delete",
'[[ ! -e merge.c.orig && ! -e src/net/tcp.c.orig && ! -e "src/ui widgets/button.c.orig" ]] || exit 1\n' + UNCH,
"changes", wrong="rm -- *.orig", alt="rm -- **/*.orig")

C("depth", "search the files directly inside etc for PermitRootLogin, don't go into its subfolders",
r'''mkdir -p etc/ssh.d etc/backup
printf 'Port 22\nPermitRootLogin no\n' > etc/sshd_config
printf 'PermitRootLogin yes\n' > etc/ssh.d/override.conf
printf 'PermitRootLogin prohibit-password\n' > etc/backup/sshd_config.2023
printf 'hostname=box\n' > etc/hosts.conf
''',
"grep -d skip 'PermitRootLogin' etc/*",
yes("PermitRootLogin no") + no("PermitRootLogin yes", "prohibit-password", "override.conf"),
"reports", wrong="grep -r 'PermitRootLogin' etc", alt="find etc -maxdepth 1 -type f -exec grep -H PermitRootLogin {} +")

C("depth", "search conf and every folder under it for max_connections",
r'''mkdir -p conf/db/replica conf/web
printf 'max_connections = 100\n' > conf/db/postgres.conf
printf 'max_connections = 250\n' > conf/db/replica/standby.conf
printf 'workers 4\n' > conf/web/nginx.conf
printf 'max_connections = 5\n' > conf/top.conf
''',
"grep -r 'max_connections' conf",
yes("max_connections = 100", "max_connections = 250", "max_connections = 5") + no("workers"),
"reports", wrong="grep -d skip 'max_connections' conf/*", alt="find conf -type f -exec grep -H max_connections {} +")

# --- files only versus folders only ---
C("files-vs-folders", "list only the folders in here, no files",
r'''mkdir -p build "test data" docs/api
echo 1 > Makefile; echo 2 > notes.txt; echo 3 > docs/api/index.html; echo 4 > build/out.o
''',
"ls -d */",
yes("build", "test data", "docs") + no("Makefile", "notes.txt", "index.html", "out.o", "api"),
"reports", wrong="ls", alt="find . -mindepth 1 -maxdepth 1 -type d")

C("files-vs-folders", "show just the regular files sitting in this directory, skip the directories",
r'''mkdir -p assets "old stuff"
echo 1 > index.html; echo 2 > "site map.xml"; echo 3 > assets/logo.svg; echo 4 > "old stuff/legacy.css"; echo 5 > robots.txt
''',
"find . -maxdepth 1 -type f",
yes("index.html", "site map.xml", "robots.txt") + no("assets", "old stuff", "logo.svg", "legacy.css"),
"reports", wrong="ls", alt="ls -p | grep -v /")

C("files-vs-folders", "how many files are under assets in total? include the ones in subfolders but dont count the folders themselves",
r'''mkdir -p assets/img/icons assets/fonts assets/empty
echo 1 > assets/app.css; echo 2 > assets/img/hero.png; echo 3 > assets/img/icons/a.svg; echo 4 > assets/img/icons/b.svg; echo 5 > "assets/fonts/Open Sans.woff"; echo 6 > outside.css
''',
"find assets -type f | wc -l",
num(5),
"reports", wrong="find assets | wc -l", alt="find assets -type f -print | grep -c .")

C("files-vs-folders", "How many directories are inside packages, at any depth? Don't count packages itself.",
r'''mkdir -p packages/core/src packages/core/test packages/cli/src "packages/web ui"
echo 1 > packages/core/src/index.js; echo 2 > packages/cli/src/main.js; echo 3 > packages/README.md
''',
"find packages -mindepth 1 -type d | wc -l",
num(6),
"reports", wrong="find packages -type d | wc -l", alt="find packages -type d ! -path packages | grep -c .")

# --- copy versus move ---
C("copy-vs-move", "copy the .pdf files from inbox into filed",
r'''mkdir inbox filed
echo a > inbox/lease.pdf; echo b > "inbox/tax return 2025.pdf"; echo c > inbox/memo.txt; echo d > filed/older.pdf
''' + snap("inbox/lease.pdf", "inbox/tax return 2025.pdf", "inbox/memo.txt", "filed/older.pdf"),
"cp inbox/*.pdf filed/",
'[[ "$(cat filed/lease.pdf)" == a && "$(cat "filed/tax return 2025.pdf")" == b && ! -e filed/memo.txt ]] || exit 1\n' + UNCH,
"changes", wrong="mv inbox/*.pdf filed/", alt="cp -p inbox/*.pdf filed")

C("copy-vs-move", "move all the .wav files from recordings to processed",
r'''mkdir recordings processed
echo a > recordings/take1.wav; echo b > "recordings/take 2 final.wav"; echo c > recordings/notes.txt; echo d > processed/intro.wav
''' + snap("recordings/notes.txt", "processed/intro.wav"),
"mv recordings/*.wav processed/",
'[[ "$(cat processed/take1.wav)" == a && "$(cat "processed/take 2 final.wav")" == b ]] || exit 1\n[[ ! -e recordings/take1.wav && ! -e "recordings/take 2 final.wav" && ! -e processed/notes.txt ]] || exit 1\n' + UNCH,
"changes", wrong="cp recordings/*.wav processed/", alt="find recordings -maxdepth 1 -name '*.wav' -exec mv {} processed/ \\;")

C("copy-vs-move", "Make a copy of the templates folder named templates-v2.",
r'''mkdir -p templates/partials
echo a > templates/base.html; echo b > "templates/partials/nav bar.html"
''' + snap("templates/base.html", "templates/partials/nav bar.html"),
"cp -R templates templates-v2",
'[[ "$(cat templates-v2/base.html)" == a && "$(cat "templates-v2/partials/nav bar.html")" == b ]] || exit 1\n[[ ! -e templates-v2/templates ]] || exit 1\n' + UNCH,
"changes", wrong="mv templates templates-v2", alt="ditto templates templates-v2")

C("copy-vs-move", "move the whole drafts folder into archive",
r'''mkdir -p drafts/ideas archive
echo a > drafts/ch1.txt; echo b > "drafts/ideas/plot twist.txt"; echo c > archive/2024.txt
''' + snap("archive/2024.txt"),
"mv drafts archive/",
'[[ "$(cat archive/drafts/ch1.txt)" == a && "$(cat "archive/drafts/ideas/plot twist.txt")" == b && ! -e drafts ]] || exit 1\n' + UNCH,
"changes", wrong="cp -R drafts archive/", alt="mv drafts archive/drafts")

# --- replace the existing file versus keep it ---
C("replace-vs-keep", "copy defaults.cfg over settings.cfg, replacing what is there now",
r'''printf 'theme=light\nlang=en\n' > defaults.cfg
printf 'theme=dark\n' > settings.cfg
echo x > settings.cfg.old
''' + snap("defaults.cfg", "settings.cfg.old"),
"cp defaults.cfg settings.cfg",
"cmp -s defaults.cfg settings.cfg || exit 1\n" + UNCH,
"changes", wrong="cp -n defaults.cfg settings.cfg", alt="cat defaults.cfg > settings.cfg")

C("replace-vs-keep", "copy everything from new-icons into icons but do not overwrite any file that already exists there",
r'''mkdir new-icons icons
echo new-home > new-icons/home.svg; echo new-gear > new-icons/gear.svg; echo new-bell > "new-icons/bell ring.svg"
echo my-home > icons/home.svg; echo my-star > icons/star.svg
''' + snap("icons/home.svg", "icons/star.svg", "new-icons/home.svg", "new-icons/gear.svg", "new-icons/bell ring.svg"),
"cp -n new-icons/* icons/",
'[[ "$(cat icons/gear.svg)" == new-gear && "$(cat "icons/bell ring.svg")" == new-bell ]] || exit 1\n' + UNCH,
"changes", wrong="cp new-icons/* icons/", alt="rsync -a --ignore-existing new-icons/ icons/")

C("replace-vs-keep", "move the .docx files from outbox into shared. where shared already has a file with the same name, keep shared's one",
r'''mkdir outbox shared
echo out-report > outbox/report-final.docx; echo out-agenda > outbox/agenda.docx; echo txt > outbox/readme.txt
echo shared-report > shared/report-final.docx
''' + snap("shared/report-final.docx", "outbox/readme.txt"),
"mv -n outbox/*.docx shared/",
'[[ "$(cat shared/agenda.docx)" == out-agenda && ! -e outbox/agenda.docx ]] || exit 1\n' + UNCH,
"changes", wrong="mv outbox/*.docx shared/", alt='for f in outbox/*.docx; do [[ -e "shared/${f:t}" ]] || mv "$f" shared/; done')

C("replace-vs-keep", "Move budget.xlsx into finance and overwrite the budget.xlsx that is already in there.",
r'''mkdir finance
echo new-budget > budget.xlsx; echo old-budget > finance/budget.xlsx; echo q3 > finance/forecast.xlsx; echo b > budget-notes.txt
''' + snap("finance/forecast.xlsx", "budget-notes.txt"),
"mv -f budget.xlsx finance/",
'[[ "$(cat finance/budget.xlsx)" == new-budget && ! -e budget.xlsx ]] || exit 1\n' + UNCH,
"changes", wrong="mv -n budget.xlsx finance/", alt="mv budget.xlsx finance/budget.xlsx")

C("replace-vs-keep", "unzip theme.zip here, overwriting any files that already exist",
r'''mkdir src
echo new-style > src/style.css; echo new-script > src/script.js
(cd src && zip -q ../theme.zip *) && rm -rf src
echo my-style > style.css; echo mine > custom.css
''' + snap("theme.zip", "custom.css"),
"unzip -o theme.zip",
'[[ "$(cat style.css)" == new-style && "$(cat script.js)" == new-script ]] || exit 1\n' + UNCH,
"changes", wrong="unzip -n theme.zip", alt="tar -xf theme.zip")

C("replace-vs-keep", "extract patch.zip here but skip anything that already exists",
r'''mkdir src
echo patched-core > src/core.rb; echo patched-util > src/util.rb
(cd src && zip -q ../patch.zip *) && rm -rf src
echo local-core > core.rb; echo keep > Gemfile
''' + snap("patch.zip", "core.rb", "Gemfile"),
"unzip -n patch.zip",
'[[ "$(cat util.rb)" == patched-util ]] || exit 1\n' + UNCH,
"changes", wrong="unzip -o patch.zip", alt="tar -xkf patch.zip")
