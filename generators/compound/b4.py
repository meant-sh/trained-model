"""Batch 4: remaining git cases, conversions, links, swaps and the last reports."""

from common import C, GITINIT, K, KEEP, S, commit, gone, has, lst, snap, zeros

ORIGIN = r'''mkdir -p "$HOME/remotes" "$HOME/.expected"
git init -q --bare -b main "$HOME/remotes/origin.git"
git remote add origin "$HOME/remotes/origin.git"'''

# 76
C("git-delete-branch", "changes",
  "delete the branch old-ui both here and on origin",
  S(GITINIT, "printf '1\\n' > a.txt; git add -A", commit("one", 1), "git branch old-ui", "printf '2\\n' > a.txt", commit("two", 2, "-a"),
    "git branch old-ui-2", ORIGIN, "git push -q origin main old-ui old-ui-2"),
  "git branch -d old-ui && git push origin --delete old-ui",
  K('R="$HOME/remotes/origin.git"', "! git show-ref -q --verify refs/heads/old-ui", '! git -C "$R" show-ref -q --verify refs/heads/old-ui',
    "git show-ref -q --verify refs/heads/old-ui-2", 'git -C "$R" show-ref -q --verify refs/heads/old-ui-2',
    '[[ "$(git -C "$R" rev-parse main)" == "$(git rev-parse main)" ]]'),
  "git branch -D old-ui",
  "git push origin :old-ui && git branch -D old-ui")

# 77
C("git-rename-and-push", "changes",
  "rename my local master branch to main and push main to origin",
  S('git init -q -b master . && git config user.name "Sam Tester" && git config user.email sam@example.com',
    "printf '1\\n' > a.txt; git add -A", commit("one", 1), r'''mkdir -p "$HOME/remotes"
git init -q --bare -b master "$HOME/remotes/origin.git"
git remote add origin "$HOME/remotes/origin.git"
git push -q origin master
printf 'wip\n' > a.txt'''),
  "git branch -m master main && git push -u origin main",
  K(r'''[[ "$(git for-each-ref --format='%(refname:short)' refs/heads | tr '\n' '|')" == 'main|' ]]''',
    '[[ "$(git -C "$HOME/remotes/origin.git" rev-parse refs/heads/main)" == "$(git rev-parse main)" ]]',
    '[[ "$(git branch --show-current)" == main ]]', has("a.txt", "wip")),
  "git checkout -q -b main && git push origin main",
  "git branch -M main && git push origin main")

# 78
C("git-revert-and-push", "changes",
  "undo the last 2 commits by reverting them (the history has to stay, no reset) and push main to origin",
  S(GITINIT, "printf 'v1\\n' > f.txt; printf 'keep\\n' > keep.txt; git add -A", commit("good base", 1), "printf 'v2\\n' > f.txt",
    commit("bad one", 2, "-a"), "printf 'junk\\n' > junk.txt; git add -A", commit("bad two", 3), ORIGIN, "git push -q origin main",
    "git rev-parse 'HEAD~2^{tree}' > \"$HOME/.expected/tree\"; git rev-parse HEAD > \"$HOME/.expected/tip\""),
  "git revert --no-edit HEAD~2..HEAD && git push origin main",
  K("[[ \"$(git rev-parse 'HEAD^{tree}')\" == \"$(<\"$HOME/.expected/tree\")\" ]]",
    'git merge-base --is-ancestor "$(<"$HOME/.expected/tip")" HEAD', "[[ $(git rev-list --count HEAD) -ge 4 ]]",
    '[[ "$(git -C "$HOME/remotes/origin.git" rev-parse main)" == "$(git rev-parse HEAD)" ]]', has("f.txt", "v1"), gone("junk.txt")),
  "git reset -q --hard HEAD~2 && git push -f origin main",
  "git revert --no-commit HEAD~2..HEAD && git commit -m 'revert last two commits' && git push origin main")

# 79
C("git-export", "changes",
  "export the code as it was at tag v2.0 into ~/releases/app-v2.0.zip, the releases folder isnt there yet",
  S(GITINIT, "printf 'v2\\n' > app.py; printf 'readme\\n' > README.md; git add -A", commit("version 2", 1), "git tag v2.0",
    "printf 'v3\\n' > app.py; printf 'new\\n' > new.py; git add -A", commit("version 3 work", 2), "printf 'local\\n' > local.txt"),
  "mkdir -p ~/releases && git archive --format=zip -o ~/releases/app-v2.0.zip v2.0",
  K('Z="$HOME/releases/app-v2.0.zip"',
    r'''[[ "$(unzip -Z1 "$Z" | grep -v '/$' | sed 's|.*/||' | LC_ALL=C sort | tr '\n' '|')" == 'README.md|app.py|' ]]''',
    "[[ \"$(unzip -p \"$Z\" '*app.py')\" == v2 ]]", has("app.py", "v3"), has("local.txt", "local")),
  "mkdir -p ~/releases && zip -qr ~/releases/app-v2.0.zip . -x '.git/*'",
  'mkdir -p "$HOME/releases" && git archive -o "$HOME/releases/app-v2.0.zip" v2.0')

# 80
C("git-remote-and-push", "changes",
  "Add ~/remotes/mirror.git as a remote named mirror and push all of my branches to it.",
  S(GITINIT, "printf '1\\n' > a.txt; git add -A", commit("one", 1), "git switch -q -c dev", "printf '2\\n' > a.txt", commit("dev change", 2, "-a"),
    "git switch -q main", 'mkdir -p "$HOME/remotes"; git init -q --bare -b main "$HOME/remotes/mirror.git"'),
  "git remote add mirror ~/remotes/mirror.git && git push mirror --all",
  K('M="$HOME/remotes/mirror.git"', '[[ "$(git remote get-url mirror)" -ef "$M" ]]',
    '[[ "$(git -C "$M" rev-parse refs/heads/main)" == "$(git rev-parse main)" ]]',
    '[[ "$(git -C "$M" rev-parse refs/heads/dev)" == "$(git rev-parse dev)" ]]', '[[ "$(git branch --show-current)" == main ]]'),
  "git remote add mirror ~/remotes/mirror.git && git push mirror main",
  'git remote add mirror "$HOME/remotes/mirror.git" && git push --all mirror')

# 81
C("git-restore-and-status", "changes",
  "throw away my uncommitted edits to the tracked files in src (keep everything else, the untracked file too) and then show the status",
  S(GITINIT, r'''
mkdir src docs
printf 'a1\n' > src/a.js; printf 'b1\n' > src/b.js; printf 'r1\n' > docs/readme.md; git add -A''', commit("init", 1), r'''
printf 'a2\n' > src/a.js; printf 'b2\n' > src/b.js; printf 'r2\n' > docs/readme.md; printf 'new\n' > src/new.txt
'''),
  "git restore src && git status --short",
  K(has("src/a.js", "a1"), has("src/b.js", "b1"), has("docs/readme.md", "r2"), has("src/new.txt", "new"),
    r'''[[ "$(git status --porcelain)" == $' M docs/readme.md\n?? src/new.txt' ]]''', 'grep -q "docs/readme.md" "$O"'),
  "git reset -q --hard && git clean -qfd && git status --short",
  "git checkout -- src && git status -s")

# 82
C("git-amend", "changes",
  "I forgot notes.md in the last commit. add it to that commit, same message, and nothing else",
  S(GITINIT, "printf 'o1\\n' > other.py; git add -A", commit("init", 1), "printf 'p\\n' > parser.py; git add -A", commit("add parser", 2),
    "printf 'notes\\n' > notes.md; printf 'o2\\n' > other.py"),
  "git add notes.md && git commit --amend --no-edit",
  K("[[ $(git rev-list --count HEAD) -eq 2 ]]", "[[ \"$(git log -1 --format=%s)\" == 'add parser' ]]",
    r'''[[ "$(git diff --name-only HEAD~1 HEAD | LC_ALL=C sort | tr '\n' '|')" == 'notes.md|parser.py|' ]]''',
    "[[ \"$(git status --porcelain)\" == ' M other.py' ]]"),
  "git add -A && git commit --amend --no-edit",
  "git add -- notes.md && git commit --amend -C HEAD")

# 83
C("git-init-and-commit", "changes",
  "turn the folder site into its own git repo with a main branch and commit everything in it as 'first commit'",
  S(r'''
git config --global user.name "Sam Tester"; git config --global user.email sam@example.com
mkdir -p site/css
printf 'home\n' > site/index.html; printf 'css\n' > site/css/main.css; printf 'other\n' > other.txt
'''),
  "git -C site init -q -b main && git -C site add -A && git -C site commit -qm 'first commit'",
  K("[[ -d site/.git ]]", gone(".git"), "[[ \"$(git -C site log -1 --format=%s)\" == 'first commit' ]]",
    r'''[[ "$(git -C site ls-files | LC_ALL=C sort | tr '\n' '|')" == 'css/main.css|index.html|' ]]''',
    '[[ "$(git -C site branch --show-current)" == main ]]', '[[ -z "$(git -C site status --porcelain)" ]]', has("other.txt", "other")),
  "git init -q -b main && git add -A && git commit -qm 'first commit'",
  'cd site && git init -b main && git add . && git commit -m "first commit"')

# 84
C("extract-save-count", "changes",
  "pull the email column (the 3rd one) out of contacts.csv into emails.txt, sorted with no repeats and without the header, and print how many addresses there are",
  S(r'''
printf '%s\n' 'id,name,email' '1,Dee,dee@x.io' '2,Ann,ann@x.io' '3,Bob,bob@x.io' '4,Ann B,ann@x.io' '5,Cy,cy@y.org' > contacts.csv
''', snap("contacts.csv")),
  "tail -n +2 contacts.csv | cut -d, -f3 | sort -u > emails.txt && wc -l < emails.txt",
  K(has("emails.txt", "ann@x.io\nbob@x.io\ncy@y.org\ndee@x.io"), 'grep -qw 4 "$O"', KEEP),
  "cut -d, -f3 contacts.csv | sort -u > emails.txt && wc -l < emails.txt",
  "awk -F, 'NR>1{print $3}' contacts.csv | sort -u | tee emails.txt | wc -l")

# 85
C("convert-into-new-folder", "changes",
  "The .txt files in legacy are Latin-1. Convert each one to UTF-8 into a new folder utf8 with the same file names, and leave the originals untouched.",
  S(r'''
mkdir legacy
printf 'caf\xe9\n' > legacy/menu.txt; printf '\xa33 total\n' > 'legacy/price list.txt'; printf 'bin\xff\n' > legacy/data.bin
''', snap("legacy/menu.txt", "legacy/price list.txt", "legacy/data.bin")),
  'mkdir utf8 && for f in legacy/*.txt; do iconv -f ISO-8859-1 -t UTF-8 "$f" > "utf8/${f:t}"; done',
  K(has("utf8/menu.txt", "caf\u00e9"), has("utf8/price list.txt", "\u00a33 total"), lst("utf8", "menu.txt", "price list.txt"), KEEP),
  "mkdir utf8 && cp legacy/*.txt utf8/",
  'mkdir -p utf8; for f in legacy/*.txt; do iconv -f latin1 -t utf-8 "$f" > "utf8/$(basename "$f")"; done')

# 86
C("move-and-link", "changes",
  "move data.db to ~/storage and leave a symlink called data.db here that points at it",
  S(r'''
mkdir "$HOME/storage"
printf 'DB\n' > data.db; printf 'other\n' > "$HOME/storage/other.db"; printf 'j\n' > data.db-journal
''', snap("data.db-journal")),
  "mv data.db ~/storage/ && ln -s ~/storage/data.db data.db",
  K('[[ -L data.db && -f "$HOME/storage/data.db" && ! -L "$HOME/storage/data.db" ]]', '[[ "$(<data.db)" == DB ]]',
    '[[ "$(<"$HOME/storage/other.db")" == other ]]', KEEP),
  "mv data.db ~/storage/ && ln -s data.db data.db",
  'mv data.db "$HOME/storage/data.db" && ln -s "$HOME/storage/data.db" .')

# 87
C("copy-keeping-layout", "changes",
  "copy only the .md files under docs into md-only and keep the folders, so docs/api/x.md ends up as md-only/docs/api/x.md",
  S(r'''
mkdir -p docs/api docs/img
printf 'intro\n' > docs/intro.md; printf 'auth\n' > 'docs/api/auth guide.md'; printf 'png\n' > docs/api/diagram.png; printf 'logo\n' > docs/img/logo.png
''', snap("docs/intro.md", "docs/api/auth guide.md", "docs/api/diagram.png", "docs/img/logo.png")),
  'for f in docs/**/*.md; do mkdir -p "md-only/${f:h}" && cp "$f" "md-only/$f"; done',
  K(r'''[[ "$(cd md-only && find . -type f | LC_ALL=C sort | tr '\n' '|')" == './docs/api/auth guide.md|./docs/intro.md|' ]]''',
    has("md-only/docs/api/auth guide.md", "auth"), KEEP),
  "cp -R docs md-only",
  "find docs -name '*.md' -print0 | cpio -0pdm md-only 2>/dev/null")

# 88
C("newest-n", "changes",
  "in backups keep only the three newest .tar.gz files and delete the other .tar.gz ones",
  S(r'''
mkdir backups
i=1
for n in 'db 2026-01.tar.gz' db-2026-02.tar.gz db-2026-03.tar.gz db-2026-04.tar.gz db-2026-05.tar.gz notes.txt; do
  printf '%s\n' "$n" > "backups/$n"; touch -t "20260${i}010300" "backups/$n"; i=$((i+1))
done
printf 'zip\n' > backups/old.zip; touch -t 202501010300 backups/old.zip
''', snap("backups/db-2026-03.tar.gz", "backups/db-2026-04.tar.gz", "backups/db-2026-05.tar.gz", "backups/notes.txt", "backups/old.zip")),
  "rm backups/*.tar.gz(om[4,-1])",
  K(lst("backups", "db-2026-03.tar.gz", "db-2026-04.tar.gz", "db-2026-05.tar.gz", "notes.txt", "old.zip"), KEEP),
  "rm backups/*(om[4,-1])",
  "rm -- backups/*.tar.gz(.Om[1,-4])")

# 89
C("extract-some", "changes",
  "pull only the csv files out of export.zip into a new folder csv",
  S(r'''
mkdir -p "$HOME/.build/data"
printf 'q1\n' > "$HOME/.build/data/q1.csv"; printf 'q2\n' > "$HOME/.build/data/q2.csv"; printf 'r\n' > "$HOME/.build/readme.txt"
printf 'png\n' > "$HOME/.build/data/chart 1.png"
(cd "$HOME/.build" && zip -qr "$HOME/work/export.zip" .)
rm -r "$HOME/.build"
''', snap("export.zip")),
  "mkdir csv && unzip -q export.zip '*.csv' -d csv",
  K(r'''[[ "$(find csv -type f | sed 's|.*/||' | LC_ALL=C sort | tr '\n' '|')" == 'q1.csv|q2.csv|' ]]''',
    '[[ "$(cat "$(find csv -name q2.csv)")" == q2 ]]', "[[ $(ls | wc -l) -eq 2 ]]", KEEP),
  "unzip -q export.zip -d csv",
  "unzip -qj export.zip '*.csv' -d csv")

# 90
C("swap-files", "changes",
  "swap the contents of staging.env and production.env, i saved them the wrong way round",
  S("printf 'STAGE\\n' > staging.env; printf 'PROD\\n' > production.env; printf 'x\\n' > other.env", snap("other.env")),
  "mv staging.env swap.tmp && mv production.env staging.env && mv swap.tmp production.env",
  K(has("staging.env", "PROD"), has("production.env", "STAGE"), "[[ $(ls -A | wc -l) -eq 3 ]]", KEEP),
  "mv staging.env production.env && mv production.env staging.env",
  "cp staging.env tmp.$$ && cp production.env staging.env && mv tmp.$$ production.env")

# 91
C("install-script", "changes",
  "make deploy.sh executable and move it to ~/bin as just deploy. ~/bin might not exist yet",
  S("printf '#!/bin/sh\\necho deploy\\n' > deploy.sh; chmod 644 deploy.sh; printf 'bak\\n' > deploy.sh.bak", snap("deploy.sh.bak")),
  "mkdir -p ~/bin && chmod +x deploy.sh && mv deploy.sh ~/bin/deploy",
  K('[[ -d "$HOME/bin" && -f "$HOME/bin/deploy" && -x "$HOME/bin/deploy" ]]', '[[ "$(tail -n 1 "$HOME/bin/deploy")" == "echo deploy" ]]',
    gone("deploy.sh"), KEEP),
  "chmod +x deploy.sh && mv deploy.sh ~/bin",
  "install -d ~/bin && install -m 755 deploy.sh ~/bin/deploy && rm deploy.sh")

# 92
C("flatten-folders", "changes",
  "move all the files from the subfolders of scans up into scans itself and remove the emptied subfolders",
  S(r'''
mkdir -p scans/2024 scans/2025
printf 'a\n' > 'scans/2024/page a.pdf'; printf 'b\n' > scans/2024/b.pdf; printf 'c\n' > scans/2025/c.pdf; printf 't\n' > scans/top.pdf
''', snap("scans/top.pdf")),
  "mv scans/*/*(.) scans/ && rmdir scans/*/",
  K(lst("scans", "page a.pdf", "b.pdf", "c.pdf", "top.pdf"), has("scans/page a.pdf", "a"), has("scans/c.pdf", "c"), KEEP),
  "rm -r scans/*/",
  r"find scans -mindepth 2 -type f -exec mv {} scans/ \; && find scans -mindepth 1 -type d -empty -delete")

# 93
C("checksum-and-verify", "changes",
  "write sha256 checksums for every file under dist into dist.sha256, then verify the files against it",
  S(r'''
mkdir -p dist/css
printf 'app\n' > dist/app.js; printf 'min\n' > 'dist/app min.js'; printf 'css\n' > dist/css/site.css
''', snap("dist/app.js", "dist/app min.js", "dist/css/site.css")),
  "find dist -type f -exec shasum -a 256 {} + > dist.sha256 && shasum -a 256 -c dist.sha256",
  K('''for f in dist/app.js 'dist/app min.js' dist/css/site.css; do grep -q "$(shasum -a 256 "$f" | cut -d' ' -f1)" dist.sha256 || exit 1; done''',
    "[[ $(grep -c . dist.sha256) -eq 3 ]]", '[[ $(grep -c OK "$O") -ge 3 ]]', KEEP),
  "shasum dist/* > dist.sha256; shasum -c dist.sha256",
  "shasum -a 256 dist/**/*(.) > dist.sha256 && shasum -a 256 -c dist.sha256")

# 94
C("compare-folders", "reports",
  "which files exist in staging but not in prod",
  S(r'''
mkdir prod staging
for n in app.conf db.conf 'cache rules.conf' legacy.conf; do printf 'same\n' > "prod/$n"; done
for n in app.conf db.conf 'cache rules.conf' 'feature flags.conf' debug.conf; do printf 'same\n' > "staging/$n"; done
'''),
  "comm -13 <(cd prod && find . -type f | sort) <(cd staging && find . -type f | sort)",
  K("grep -q 'feature flags.conf' \"$O\"", 'grep -q debug.conf "$O"', '! grep -q legacy.conf "$O"', '! grep -q app.conf "$O"',
    '! grep -q db.conf "$O"', "! grep -q 'cache rules' \"$O\""),
  "comm -23 <(cd prod && find . -type f | sort) <(cd staging && find . -type f | sort)",
  "diff -rq prod staging | grep '^Only in staging'")

# 95
C("sum-per-file", "reports",
  "for every csv in sales add up the third column (skip the header) and print one total per file",
  S(r'''
mkdir sales
printf 'item,qty,amount\na,1,10\nb,2,20\nc,3,30\n' > sales/north.csv
printf 'item,qty,amount\na,7,5\nb,8,5\n' > 'sales/south east.csv'
printf 'item,qty,amount\nz,9,100\n' > sales/west.csv
'''),
  '''for f in sales/*.csv; do print -r -- "$f $(awk -F, 'NR>1{s+=$3} END{print s}' "$f")"; done''',
  K('linehas "$O" north.csv 60', "linehas \"$O\" 'south east.csv' 10", 'linehas "$O" west.csv 100'),
  '''for f in sales/*.csv; do print -r -- "$f $(awk -F, 'NR>1{s+=$2} END{print s}' "$f")"; done''',
  "awk -F, 'FNR>1{s[FILENAME]+=$3} END{for(f in s) print f, s[f]}' sales/*.csv")

# 96
C("count-total", "reports",
  "how many lines of shell are there in total in the .sh files under scripts, subfolders included",
  S(r'''
mkdir -p scripts/lib
seq 10 > scripts/a.sh; seq 20 > scripts/b.sh; seq 27 > 'scripts/lib/c d.sh'; seq 100 > scripts/notes.txt
'''),
  "find scripts -name '*.sh' -exec cat {} + | wc -l",
  K('grep -qw 57 "$O"'),
  "cat scripts/*.sh | wc -l",
  "cat scripts/**/*.sh | wc -l")

# 97
C("git-count-report", "reports",
  "how many commits does each local branch have",
  S(GITINIT, *[f"printf '{i}\\n' > f.txt; git add -A; " + commit(f"main {i}", i) for i in (1, 2, 3)],
    "git switch -q -c dev", *[f"printf 'd{i}\\n' > f.txt; " + commit(f"dev {i}", i, "-a") for i in (4, 5)],
    "git switch -q -c fix/typo main", "printf 't\\n' > f.txt", commit("typo", 6, "-a"), "git switch -q main"),
  '''git for-each-ref --format='%(refname:short)' refs/heads | while IFS= read -r b; do print -r -- "$b $(git rev-list --count "$b")"; done''',
  K('linehas "$O" main 3', 'linehas "$O" dev 5', 'linehas "$O" fix/typo 4'),
  "git rev-list --count --all",
  '''for b in $(git for-each-ref --format='%(refname:short)' refs/heads); do echo "$b: $(git rev-list --count $b)"; done''')

# 98
C("git-list-report", "reports",
  "which of the files tracked by git here are bigger than 50 KB",
  S(GITINIT, "mkdir assets", zeros("big.bin", 80), zeros("assets/hero image.png", 120), "printf 's\\n' > small.txt; git add -A",
    commit("add files", 1), zeros("dump.sql", 200)),
  "git ls-files -z | xargs -0 stat -f '%z %N' | awk '$1 > 51200'",
  K('grep -q big.bin "$O"', "grep -q 'hero image.png' \"$O\"", '! grep -q small.txt "$O"', '! grep -q dump.sql "$O"'),
  "find . -type f -size +50k",
  'git ls-files | while IFS= read -r f; do [[ $(stat -f %z "$f") -gt 50000 ]] && print -r -- "$f"; done')

# 99
C("for-each-subfolder-report", "reports",
  "print the current branch of each git repo under repos, with the repo name next to it",
  S(r'''
mk() { mkdir -p "repos/$1"; git -C "repos/$1" init -q -b "$2"; git -C "repos/$1" config user.name "Sam Tester"; git -C "repos/$1" config user.email sam@example.com
  printf 'x\n' > "repos/$1/x.txt"; git -C "repos/$1" add -A
  GIT_AUTHOR_DATE=2026-03-01T10:00:00+0000 GIT_COMMITTER_DATE=2026-03-01T10:00:00+0000 git -C "repos/$1" commit -q -m init; }
mk api main; mk 'web ui' develop; mk tools release-2
'''),
  'for d in repos/*/; do print -r -- "$d $(git -C "$d" branch --show-current)"; done',
  K('linehas "$O" api main', "linehas \"$O\" 'web ui' develop", 'linehas "$O" tools release-2'),
  'for d in repos/*/; do git -C "$d" branch --show-current; done',
  r'''find repos -mindepth 1 -maxdepth 1 -type d -exec sh -c 'echo "$1: $(git -C "$1" rev-parse --abbrev-ref HEAD)"' _ {} \;''')

# 100
C("for-each-line-report", "reports",
  "for each phrase in keywords.txt tell me how many lines of app.log contain it",
  S(r'''
printf '%s\n' timeout 'disk full' retry > keywords.txt
printf '%s\n' 'db timeout' 'retry 1' 'disk full on /var' 'retry 2' 'api timeout' 'disk check ok' 'retry 3' 'queue full' 'disk full on /tmp' 'timeout again' 'retry 4' > app.log
'''),
  'while IFS= read -r k; do print -r -- "$k: $(grep -cF -- "$k" app.log)"; done < keywords.txt',
  K('linehas "$O" timeout 3', "linehas \"$O\" 'disk full' 2", 'linehas "$O" retry 4'),
  "grep -cf keywords.txt app.log",
  'while IFS= read -r k; do echo "$(grep -c "$k" app.log) $k"; done < keywords.txt')
