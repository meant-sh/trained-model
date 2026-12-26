"""Batch 3: loops over folders and lists, permissions, links and more reports."""

from common import C, GITINIT, K, KEEP, S, commit, gone, has, lst, snap, zeros


def remote_commit(remote, name, text, message, day):
    """Setup lines: add one commit to main of a bare remote through a temporary clone."""
    stamp = f"2026-03-{day:02d}T10:00:00+0000"
    return f'''git clone -q "$HOME/remotes/{remote}.git" "$HOME/.build"
git -C "$HOME/.build" config user.name "Sam Tester"; git -C "$HOME/.build" config user.email sam@example.com
printf '{text}\\n' > "$HOME/.build/{name}"; git -C "$HOME/.build" add -A
GIT_AUTHOR_DATE={stamp} GIT_COMMITTER_DATE={stamp} git -C "$HOME/.build" commit -q -m '{message}'
git -C "$HOME/.build" push -q origin main; rm -rf "$HOME/.build"'''


ORIGIN = r'''mkdir -p "$HOME/remotes" "$HOME/.expected"
git init -q --bare -b main "$HOME/remotes/origin.git"
git remote add origin "$HOME/remotes/origin.git"'''

# 51
C("find-delete-count", "changes",
  "remove every .DS_Store under this folder and tell me how many you removed",
  S(r'''
mkdir -p 'a/b c' d
for n in .DS_Store a/.DS_Store 'a/b c/.DS_Store' d/.DS_Store .DS_Store.bak d/DS_Store a/file.txt; do printf '%s\n' "$n" > "$n"; done
''', snap(".DS_Store.bak", "d/DS_Store", "a/file.txt")),
  "find . -name .DS_Store -print -delete | wc -l",
  K('[[ -z "$(find . -name .DS_Store)" ]]', 'grep -qw 4 "$O"', KEEP),
  "rm .DS_Store && echo 1",
  "n=$(find . -name .DS_Store | wc -l) && find . -name .DS_Store -delete && echo $n")

# 52
C("for-each-subfolder", "changes",
  "Put a copy of LICENSE into every package folder under packages that doesn't have one yet.",
  S(r'''
mkdir -p packages/core packages/ui 'packages/cli tools'
printf 'MIT\n' > LICENSE; printf 'custom core license\n' > packages/core/LICENSE; printf 'pkgs\n' > packages/README.md
''', snap("LICENSE", "packages/core/LICENSE", "packages/README.md")),
  'for d in packages/*/; do [[ -e ${d}LICENSE ]] || cp LICENSE "$d"; done',
  K(has("packages/ui/LICENSE", "MIT"), has("packages/cli tools/LICENSE", "MIT"), gone("packages/LICENSE"), KEEP),
  'for d in packages/*/; do cp LICENSE "$d"; done',
  'for d in packages/*(/); do cp -n LICENSE "$d/"; done')

# 53
C("for-each-subfolder", "changes",
  "make a separate .tar.gz of each folder inside projects, named after the folder and saved next to it (projects/api.tar.gz and so on)",
  S(r'''
mkdir -p 'projects/web app' projects/api
printf 'html\n' > 'projects/web app/index.html'; printf 'go\n' > projects/api/main.go; printf 'n\n' > projects/notes.txt
''', snap("projects/web app/index.html", "projects/api/main.go", "projects/notes.txt")),
  'for d in projects/*(/); do tar -czf "$d.tar.gz" -C projects "${d:t}"; done',
  K("tar -tzf 'projects/web app.tar.gz' | grep -q 'web app/index.html'", "tar -tzf projects/api.tar.gz | grep -q 'api/main.go'",
    "! tar -tzf projects/api.tar.gz | grep -q 'web app'", "! tar -tzf 'projects/web app.tar.gz' | grep -q main.go",
    lst("projects", "api", "api.tar.gz", "notes.txt", "web app", "web app.tar.gz"), KEEP),
  "tar -czf projects/api.tar.gz projects",
  'cd projects && for d in */; do tar -czf "${d%/}.tar.gz" "$d"; done')

# 54
C("for-each-archive", "changes",
  "unpack each zip in incoming into its own folder with the same name as the zip minus .zip",
  S(r'''
mkdir -p incoming "$HOME/.build/one" "$HOME/.build/two"
printf 'alpha readme\n' > "$HOME/.build/one/readme.txt"; printf 'a\n' > "$HOME/.build/one/a.txt"
printf 'beta readme\n' > "$HOME/.build/two/readme.txt"
(cd "$HOME/.build/one" && zip -q "$HOME/work/incoming/alpha.zip" readme.txt a.txt)
(cd "$HOME/.build/two" && zip -q "$HOME/work/incoming/beta pack.zip" readme.txt)
rm -r "$HOME/.build"
printf 'mine\n' > incoming/readme.txt
''', snap("incoming/alpha.zip", "incoming/beta pack.zip", "incoming/readme.txt")),
  'for z in incoming/*.zip; do unzip -q "$z" -d "${z%.zip}"; done',
  K(has("incoming/alpha/readme.txt", "alpha readme"), has("incoming/alpha/a.txt", "a"), has("incoming/beta pack/readme.txt", "beta readme"),
    lst("incoming", "alpha", "alpha.zip", "beta pack", "beta pack.zip", "readme.txt"), KEEP),
  "unzip -qo 'incoming/*.zip' -d incoming",
  'for z in incoming/*.zip; do mkdir -p "${z:r}" && unzip -q "$z" -d "${z:r}"; done')

# 55
C("find-delete-then-report", "changes",
  "delete every node_modules folder under code, then show how big code is now",
  S(r'''
mkdir -p code/app/node_modules/x/node_modules code/app/src 'code/lib two/node_modules'
printf 'x\n' > code/app/node_modules/x/index.js; printf 'z\n' > code/app/node_modules/x/node_modules/z.js
printf 'a\n' > code/app/src/a.js; printf 'y\n' > 'code/lib two/node_modules/y.js'; printf 'lib\n' > 'code/lib two/lib.js'
printf 'notes\n' > code/node_modules_notes.txt
''', snap("code/app/src/a.js", "code/lib two/lib.js", "code/node_modules_notes.txt")),
  "find code -type d -name node_modules -prune -exec rm -rf {} + && du -sh code",
  K('[[ -z "$(find code -name node_modules)" ]]', 'grep -q code "$O"', KEEP),
  "rm -rf code/node_modules && du -sh code",
  "rm -rf code/**/node_modules(/) && du -sh code")

# 56
C("find-then-move", "changes",
  "move every .txt in inbox whose contents include URGENT into a new folder inbox/urgent",
  S(r'''
mkdir inbox
printf 'URGENT: call bank\n' > inbox/a.txt; printf 'please reply\nthis is URGENT\n' > 'inbox/b memo.txt'
printf 'nothing special\n' > inbox/c.txt; printf 'fill in later\n' > inbox/URGENT-template.txt; printf 'URGENT md\n' > inbox/d.md
''', snap("inbox/c.txt", "inbox/URGENT-template.txt", "inbox/d.md")),
  "mkdir inbox/urgent && grep -l --null URGENT inbox/*.txt | xargs -0 -J % mv % inbox/urgent/",
  K(lst("inbox/urgent", "a.txt", "b memo.txt"), lst("inbox", "urgent", "c.txt", "URGENT-template.txt", "d.md"),
    has("inbox/urgent/b memo.txt", "please reply\nthis is URGENT"), KEEP),
  "mkdir inbox/urgent && mv inbox/*URGENT* inbox/urgent/",
  'mkdir -p inbox/urgent && for f in inbox/*.txt; do grep -q URGENT "$f" && mv "$f" inbox/urgent/; done')

# 57
C("for-each-line", "changes",
  "picks.txt has file names from gallery, one per line. copy those into a new folder called selected",
  S(r'''
mkdir gallery
for n in 'sun rise.jpg' moon.jpg star.jpg sun.jpg rise.jpg; do printf '%s\n' "$n" > "gallery/$n"; done
printf '%s\n' 'sun rise.jpg' star.jpg > picks.txt
''', snap("gallery/sun rise.jpg", "gallery/moon.jpg", "gallery/star.jpg", "gallery/sun.jpg", "gallery/rise.jpg", "picks.txt")),
  'mkdir selected && while IFS= read -r f; do cp "gallery/$f" selected/; done < picks.txt',
  K(lst("selected", "sun rise.jpg", "star.jpg"), has("selected/sun rise.jpg", "sun rise.jpg"), KEEP),
  'mkdir selected && for f in $(cat picks.txt); do cp "gallery/$f" selected/; done',
  r"mkdir -p selected && tr '\n' '\0' < picks.txt | xargs -0 -I{} cp gallery/{} selected/")

# 58
C("filter-in-place", "changes",
  "take out of blocklist.txt every line that is also in allow.txt (whole line matches only) and save the result back to blocklist.txt",
  S(r'''
printf '%s\n' ads.example.com badexample.com example.com tracker.net spam.org > blocklist.txt
printf '%s\n' example.com spam.org > allow.txt
''', snap("allow.txt")),
  "grep -vxFf allow.txt blocklist.txt > blocklist.tmp && mv blocklist.tmp blocklist.txt",
  K(r'''[[ "$(LC_ALL=C sort blocklist.txt | tr '\n' '|')" == 'ads.example.com|badexample.com|tracker.net|' ]]''',
    "[[ $(ls | wc -l) -eq 2 ]]", KEEP),
  "grep -vf allow.txt blocklist.txt > blocklist.tmp; mv blocklist.tmp blocklist.txt",
  "comm -23 <(sort blocklist.txt) <(sort allow.txt) > blocklist.new && mv blocklist.new blocklist.txt")

# 59
C("for-each-line", "changes",
  "quotas.csv has lines like name,quota - write each quota number into its own file quotas/<name>.txt",
  S(r'''
mkdir quotas
printf 'ann,500\nbob smith,250\ncy,1000\n' > quotas.csv
printf '1\n' > quotas/zed.txt
''', snap("quotas.csv", "quotas/zed.txt")),
  'while IFS=, read -r name quota; do print -r -- "$quota" > "quotas/$name.txt"; done < quotas.csv',
  K(has("quotas/ann.txt", "500"), has("quotas/bob smith.txt", "250"), has("quotas/cy.txt", "1000"),
    lst("quotas", "ann.txt", "bob smith.txt", "cy.txt", "zed.txt"), KEEP),
  'while IFS=, read -r name quota; do print -r -- "$name" > "quotas/$quota.txt"; done < quotas.csv',
  '''awk -F, '{print $2 > ("quotas/" $1 ".txt")}' quotas.csv''')

# 60
C("find-then-chmod", "changes",
  "make every .sh under scripts executable (subfolders too) and list the ones you touched",
  S(r'''
mkdir -p scripts/tools
for n in build.sh 'tools/clean up.sh' readme.txt run.sh.txt; do printf 'echo hi\n' > "scripts/$n"; chmod 644 "scripts/$n"; done
'''),
  "find scripts -name '*.sh' -print -exec chmod +x {} +",
  K("[[ -x scripts/build.sh && -x 'scripts/tools/clean up.sh' ]]", "! [[ -x scripts/readme.txt || -x scripts/run.sh.txt ]]",
    'grep -q build.sh "$O"', "grep -q 'clean up.sh' \"$O\"", '! grep -q readme.txt "$O"', '! grep -q run.sh.txt "$O"'),
  "chmod +x scripts/*.sh && ls scripts/*.sh",
  "chmod +x scripts/**/*.sh && print -rl -- scripts/**/*.sh")

# 61
C("find-then-chmod", "changes",
  "fix the permissions under public: every directory 755 and every file 644",
  S(r'''
mkdir -p public/css public/img
printf 'h\n' > public/index.html; printf 'c\n' > public/css/site.css; printf 'p\n' > 'public/img/logo big.png'; printf 's\n' > other.sh
chmod 600 public/index.html; chmod 755 public/css/site.css; chmod 640 'public/img/logo big.png'; chmod 700 other.sh
chmod 777 public/css; chmod 700 public/img; chmod 750 public
'''),
  "find public -type d -exec chmod 755 {} + && find public -type f -exec chmod 644 {} +",
  K("[[ \"$(stat -f %Lp public public/css public/img | tr '\\n' ' ')\" == '755 755 755 ' ]]",
    "[[ \"$(stat -f %Lp public/index.html public/css/site.css 'public/img/logo big.png' | tr '\\n' ' ')\" == '644 644 644 ' ]]",
    '[[ "$(stat -f %Lp other.sh)" == 700 ]]', has("public/css/site.css", "c")),
  "chmod -R 755 public",
  r"find public \( -type d -exec chmod 755 {} \; \) -o \( -type f -exec chmod 644 {} \; \)")

# 62
C("for-each-file-link", "changes",
  "for each file in dotfiles make a symlink in my home folder with a dot in front of the name (dotfiles/vimrc gets ~/.vimrc). if something is already there, leave it alone",
  S(r'''
mkdir dotfiles
printf 'vim\n' > dotfiles/vimrc; printf 'zsh new\n' > dotfiles/zshrc; printf 'git\n' > dotfiles/gitconfig
printf 'my real zshrc\n' > "$HOME/.zshrc"
''', snap("dotfiles/vimrc", "dotfiles/zshrc", "dotfiles/gitconfig")),
  'for f in dotfiles/*; do [[ -e ~/.${f:t} ]] || ln -s "$PWD/$f" ~/."${f:t}"; done',
  K('[[ -L "$HOME/.vimrc" && "$(<"$HOME/.vimrc")" == vim ]]', '[[ -L "$HOME/.gitconfig" && "$(<"$HOME/.gitconfig")" == git ]]',
    '[[ ! -L "$HOME/.zshrc" && "$(<"$HOME/.zshrc")" == "my real zshrc" ]]', KEEP),
  'for f in dotfiles/*; do ln -sf "$PWD/$f" ~/."${f:t}"; done',
  'for f in dotfiles/*(.); do ln -s "${f:A}" "$HOME/.${f:t}" 2>/dev/null; done')

# 63
C("dated-folder", "changes",
  "make a folder under journal named with todays date as YYYY-MM-DD and move draft.md into it",
  S(r'''
mkdir -p journal/2025-01-01
printf 'old\n' > journal/2025-01-01/old.md; printf 'my draft\n' > draft.md; printf 'd2\n' > draft.md.bak
''', snap("journal/2025-01-01/old.md", "draft.md.bak")),
  'mkdir "journal/$(date +%F)" && mv draft.md "journal/$(date +%F)/"',
  K('[[ "$(<"journal/$(date +%Y-%m-%d)/draft.md")" == "my draft" ]]', gone("draft.md"), "[[ $(ls journal | wc -l) -eq 2 ]]", KEEP),
  "mkdir journal/$(date +%d-%m-%Y) && mv draft.md journal/$(date +%d-%m-%Y)/",
  'd="journal/$(date +%Y-%m-%d)"; mkdir -p "$d" && mv draft.md "$d"')

# 64
C("split-into-folder", "changes",
  "split big.csv into pieces of 100 lines each and put the pieces in a new folder chunks. keep big.csv",
  S("seq 250 > big.csv; printf 'x\\n' > small.csv", snap("big.csv", "small.csv")),
  "mkdir chunks && split -l 100 big.csv chunks/part-",
  K("[[ $(ls chunks | wc -l) -eq 3 ]]", "cat chunks/* | cmp -s - big.csv",
    'for f in chunks/*; do [[ $(wc -l < "$f") -le 100 ]] || exit 1; done', "[[ $(ls | wc -l) -eq 3 ]]", KEEP),
  "split -l 100 big.csv",
  "mkdir -p chunks && split -l 100 big.csv chunks/big.")

# 65
C("merge-then-compress", "changes",
  "combine the .log files in logs into one combined.log with the lines sorted by the timestamp they start with, then gzip it so I end up with just combined.log.gz",
  S(r'''
mkdir logs
printf '2026-03-01 09:00 a1\n2026-03-03 09:00 a2\n' > logs/a.log
printf '2026-03-02 09:00 b1\n2026-03-04 09:00 b2\n' > 'logs/b svc.log'
printf '2026-01-01 00:00 not a log\n' > logs/notes.txt
''', snap("logs/a.log", "logs/b svc.log", "logs/notes.txt")),
  "sort logs/*.log > combined.log && gzip combined.log",
  K(r'''[[ "$(gunzip -c combined.log.gz)" == $'2026-03-01 09:00 a1\n2026-03-02 09:00 b1\n2026-03-03 09:00 a2\n2026-03-04 09:00 b2' ]]''',
    gone("combined.log"), KEEP),
  "cat logs/*.log > combined.log && gzip combined.log",
  "sort logs/*.log | gzip > combined.log.gz")

# 66
C("git-for-each-line", "changes",
  "branches.txt has a branch name per line, create all of them from the current commit. stay on main",
  S(GITINIT, "printf 'a\\n' > a.txt; git add -A", commit("one", 1), "printf 'b\\n' > a.txt", commit("two", 2, "-a"),
    "printf '%s\\n' release-1.2 bugfix-login docs-update > branches.txt"),
  'while IFS= read -r b; do git branch "$b"; done < branches.txt',
  K('H="$(git rev-parse HEAD)"',
    '[[ "$(git rev-parse release-1.2)" == "$H" && "$(git rev-parse bugfix-login)" == "$H" && "$(git rev-parse docs-update)" == "$H" ]]',
    '[[ "$(git branch --show-current)" == main ]]', "[[ $(git rev-list --count HEAD) -eq 2 ]]", has("branches.txt", "release-1.2\nbugfix-login\ndocs-update")),
  'while IFS= read -r b; do git checkout -q -b "$b"; done < branches.txt',
  "xargs -n 1 git branch < branches.txt")

# 67
C("git-commit-each", "changes",
  "commit each modified file as its own commit with the message 'update <path>', for example update lib/util.py. untracked files stay out",
  S(GITINIT, r'''
mkdir lib
printf '1\n' > app.py; printf '1\n' > 'read me.md'; printf '1\n' > lib/util.py; git add -A''', commit("init", 1), r'''
printf '2\n' > app.py; printf '2\n' > 'read me.md'; printf '2\n' > lib/util.py; printf 's\n' > scratch.txt
'''),
  'git diff --name-only -z | while IFS= read -r -d \'\' f; do git commit -qm "update $f" -- "$f"; done',
  K("[[ $(git rev-list --count HEAD) -eq 4 ]]",
    "[[ \"$(git log -1 --format=%s -- app.py)\" == 'update app.py' ]]",
    "[[ \"$(git log -1 --format=%s -- 'read me.md')\" == 'update read me.md' ]]",
    "[[ \"$(git log -1 --format=%s -- lib/util.py)\" == 'update lib/util.py' ]]",
    "[[ $(git log -3 --name-only --format= | grep -c .) -eq 3 ]]",
    "[[ \"$(git status --porcelain)\" == '?? scratch.txt' ]]"),
  "git commit -am 'update files'",
  'git diff --name-only | while IFS= read -r f; do git add -- "$f" && git commit -m "update $f"; done')

# 68
C("git-stash-pull-pop", "changes",
  "Stash my changes, switch to main and pull from origin, then come back to feature and pop the stash.",
  S(GITINIT, "printf 'base\\n' > base.txt; printf 'start\\n' > work.txt; git add -A", commit("base", 1), ORIGIN, "git push -q origin main",
    remote_commit("origin", "remote.txt", "remote", "remote update", 2), "git switch -q -c feature",
    "printf 'feature\\n' > feature.txt; git add -A", commit("feature work", 3), "printf 'in progress\\n' > work.txt"),
  "git stash && git switch main && git pull --ff-only origin main && git switch feature && git stash pop",
  K('[[ "$(git rev-parse main)" == "$(git -C "$HOME/remotes/origin.git" rev-parse main)" ]]',
    "[[ \"$(git log -1 --format=%s main)\" == 'remote update' ]]", '[[ "$(git branch --show-current)" == feature ]]',
    "[[ \"$(git status --porcelain)\" == ' M work.txt' ]]", has("work.txt", "in progress"), '[[ -z "$(git stash list)" ]]',
    "[[ \"$(git log -1 --format=%s)\" == 'feature work' ]]"),
  "git checkout -f main && git pull origin main && git checkout feature",
  "git stash; git checkout main && git pull origin main; git checkout feature && git stash pop")

# 69
C("git-list-report", "reports",
  "which files were touched in the last 3 commits? just the paths, each one once",
  S(GITINIT, r'''
mkdir docs lib
printf '1\n' > a.txt; printf '1\n' > b.txt; printf '1\n' > 'docs/read me.md'; printf '1\n' > old.txt; git add -A''', commit("first", 1),
    "printf '2\\n' > old.txt", commit("touch old", 2, "-a"), "printf '2\\n' > a.txt", commit("edit a", 3, "-a"),
    "printf '3\\n' > a.txt; printf '2\\n' > 'docs/read me.md'", commit("edit a and docs", 4, "-a"),
    "printf 'z\\n' > lib/z.py; git add -A", commit("add z", 5)),
  "git log -3 --name-only --format= | sort -u",
  K(r'''[[ "$(grep . "$O" | sed 's|^\./||' | LC_ALL=C sort | tr '\n' '|')" == 'a.txt|docs/read me.md|lib/z.py|' ]]'''),
  "git log -3 --name-only",
  "git diff --name-only HEAD~3 HEAD")

# 70
C("count-and-sort", "reports",
  "count the files under assets by extension, most common first",
  S(r'''
mkdir -p assets/img/large assets/icons assets/styles
touch assets/img/{a,b,c}.png assets/img/large/{d,e}.png assets/icons/{f,g,h}.svg assets/styles/{i,j}.css assets/app.js
'''),
  r"find assets -type f | sed 's/.*\.//' | sort | uniq -c | sort -rn",
  K('inorder "$O" png svg css js', 'linehas "$O" png 5', 'linehas "$O" svg 3', 'linehas "$O" css 2', 'linehas "$O" js 1'),
  r"ls assets/* | sed 's/.*\.//' | sort | uniq -c | sort -rn",
  r'''find assets -type f -name '*.*' | awk -F. '{c[$NF]++} END{for(e in c) print c[e], e}' | sort -rn''')

# 71
C("for-each-subfolder-report", "reports",
  "which folders under sites dont have an index.html directly inside them",
  S(r'''
mkdir -p sites/blog 'sites/shop front' sites/docs/sub sites/landing
touch sites/blog/index.html 'sites/shop front/index.htm' sites/docs/sub/index.html sites/landing/index.html sites/landing/about.html
'''),
  'for d in sites/*/; do [[ -e ${d}index.html ]] || print -r -- "$d"; done',
  K("grep -q 'shop front' \"$O\"", 'grep -q "sites/docs" "$O"', '! grep -q blog "$O"', '! grep -q landing "$O"'),
  "find sites -name index.html",
  r"find sites -mindepth 1 -maxdepth 1 -type d ! -exec test -e {}/index.html \; -print")

# 72
C("find-duplicates", "reports",
  "are there any files under photos with exactly the same content? list the duplicates",
  S(r'''
mkdir -p photos/a photos/b
printf 'AAAA\n' > photos/a/img1.jpg; printf 'BBBB\n' > photos/b/img1.jpg
printf 'SUNS\n' > photos/a/sunset.jpg; printf 'SUNS\n' > 'photos/b/copy of sunset.jpg'
printf 'SAND\n' > photos/beach.jpg
'''),
  "find photos -type f -exec shasum {} + | sort | awk '$1==h {print p; print} {h=$1; p=$0}'",
  K("grep -q 'a/sunset.jpg' \"$O\"", "grep -q 'copy of sunset.jpg' \"$O\"", '! grep -q img1.jpg "$O"', '! grep -q beach.jpg "$O"'),
  "find photos -type f | sed 's|.*/||' | sort | uniq -d",
  r'''find photos -type f -exec md5 -r {} + | awk '{c[$1]++; l[$1]=l[$1] "\n" $0} END{for(h in c) if(c[h]>1) print l[h]}' ''')

# 73
C("for-each-line-report", "reports",
  "print the size in bytes of each file named in list.txt, next to its name",
  S(r'''
mkdir sub
head -c 4096 /dev/zero > 'big file.bin'; head -c 12 /dev/zero > small.txt; head -c 700 /dev/zero > sub/mid.dat; head -c 999 /dev/zero > other.bin
printf '%s\n' 'big file.bin' small.txt sub/mid.dat > list.txt
'''),
  '''while IFS= read -r f; do stat -f '%z %N' "$f"; done < list.txt''',
  K("linehas \"$O\" 'big file.bin' 4096", 'linehas "$O" small.txt 12', 'linehas "$O" mid.dat 700', '! grep -q other.bin "$O"'),
  "stat -f '%z %N' *",
  r"tr '\n' '\0' < list.txt | xargs -0 stat -f '%N: %z'")

# 74
C("largest-folders", "reports",
  "which 3 folders in here take up the most space, biggest first",
  S("mkdir cache 'raw video' docs src tmp", zeros("raw video/v.bin", 2048), zeros("cache/c.bin", 900), zeros("tmp/t.bin", 300),
    zeros("docs/d.bin", 100), zeros("src/s.bin", 20)),
  "du -sk */ | sort -rn | head -3",
  K("inorder \"$O\" 'raw video' cache tmp", '! grep -q docs "$O"', '! grep -q src "$O"'),
  "du -sh */ | sort -rn | head -3",
  "du -sh */ | sort -rh | head -3")

# 75
C("newest-n", "reports",
  "the 4 most recently changed files anywhere under src, newest at the top",
  S(r'''
mkdir -p src/lib src/old
touch -t 202601010900 src/alpha.c; touch -t 202606010900 src/lib/bravo.c; touch -t 202605010900 'src/lib/charlie delta.c'
touch -t 202604010900 src/echo.h; touch -t 202603010900 src/foxtrot.c; touch -t 202602010900 src/old/golf.c
touch -t 202607010900 src/lib src/old
'''),
  "print -rl -- src/**/*(.om[1,4])",
  K("inorder \"$O\" bravo.c 'charlie delta.c' echo.h foxtrot.c", '! grep -q alpha.c "$O"', '! grep -q golf.c "$O"'),
  "ls -t src | head -4",
  "find src -type f -exec stat -f '%m %N' {} + | sort -rn | head -4 | cut -d' ' -f2-")
