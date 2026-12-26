"""Batch 3: emptying folders, symlinks, syncs, archives, and the first git cases."""

from lib import c

c(
    "keep-folder",
    "empty out tmp, folder stays",
    r"""
mkdir -p tmp/sub/deep
print a > tmp/a.txt; print h > tmp/.hidden; print x > tmp/sub/deep/x.bin
print n > tmp-notes.txt
snap tmp-notes.txt
""",
    "find tmp -mindepth 1 -delete",
    r"""
[[ -d tmp && -z "$(ls -A tmp)" ]]
same tmp-notes.txt
""",
    "rm -rf tmp",
    "find tmp -mindepth 1 -maxdepth 1 -exec rm -rf {} +",
)

c(
    "symlink",
    "current is a symlink, remove just the link, the folder it points at must stay",
    r"""
mkdir -p releases/v2
print app > releases/v2/app.txt
ln -s releases/v2 current
snap releases/v2/app.txt
""",
    "rm current",
    r"""
gone current
same releases/v2/app.txt
""",
    "rm -rf current/",
    "unlink current",
)

c(
    "symlink",
    "point the symlink latest at releases/v3 instead of releases/v2",
    r"""
mkdir -p releases/v2 releases/v3
print two > releases/v2/app.txt; print three > releases/v3/app.txt
ln -s releases/v2 latest
snap releases/v2/app.txt releases/v3/app.txt
""",
    "ln -sfn releases/v3 latest",
    r"""
[[ -L latest && latest -ef releases/v3 ]]
gone releases/v2/v3
same releases/v2/app.txt releases/v3/app.txt
""",
    "ln -sf releases/v3 latest",
    "rm latest && ln -s releases/v3 latest",
)

c(
    "symlink",
    "delete the broken symlinks in bin",
    r"""
mkdir bin libexec
print '#!/bin/sh' > libexec/a.sh; print '#!/bin/sh' > bin/real.sh
ln -s ../libexec/a.sh bin/tool-a
ln -s ../libexec/gone.sh bin/tool-b
ln -s /nonexistent/x bin/tool-c
snap libexec/a.sh bin/real.sh
""",
    r"find bin -type l ! -exec test -e {} \; -delete",
    r"""
gone bin/tool-b bin/tool-c
[[ -L bin/tool-a ]]
same libexec/a.sh bin/real.sh
""",
    "find bin -type l -delete",
    r"find bin -type l ! -exec test -e {} \; -exec rm {} +",
)

c(
    "symlink",
    "config.yml is a symlink. replace it with a real copy of the file it points to",
    r"""
mkdir shared
print -l 'name: app' 'workers: 4' > shared/config.yml
ln -s shared/config.yml config.yml
snap shared/config.yml
""",
    "cp config.yml config.yml.tmp && mv config.yml.tmp config.yml",
    r"""
[[ ! -L config.yml ]]
matches config.yml shared/config.yml
same shared/config.yml
""",
    "rm config.yml",
    "cp -L config.yml config.real && mv -f config.real config.yml",
)

c(
    "sync",
    "sync src/ into backup/, and don't delete anything in backup that isn't in src",
    r"""
mkdir src backup
print 'new a, longer' > src/a.txt; print b > src/b.txt
print 'old a' > backup/a.txt; print 'only in backup' > backup/extra.txt
touch -t 202601010000 backup/a.txt; touch -t 202602010000 src/a.txt src/b.txt
snap src/a.txt src/b.txt backup/extra.txt
""",
    "rsync -a src/ backup/",
    r"""
matches backup/a.txt src/a.txt
matches backup/b.txt src/b.txt
same backup/extra.txt src/a.txt src/b.txt
gone backup/src
""",
    "rsync -a --delete src/ backup/",
    "cp -R src/ backup/",
)

c(
    "told-delete",
    "make public/assets an exact mirror of assets, removing files there that no longer exist in assets",
    r"""
mkdir -p assets public/assets
print svg > assets/logo.svg; print 'new css rules' > assets/app.css
print js > public/assets/old.js; print 'old css' > public/assets/app.css; print html > public/index.html
touch -t 202601010000 public/assets/app.css; touch -t 202602010000 assets/app.css assets/logo.svg
snap assets/logo.svg assets/app.css public/index.html
""",
    "rsync -a --delete assets/ public/assets/",
    r"""
gone public/assets/old.js public/assets/assets
matches public/assets/logo.svg assets/logo.svg
matches public/assets/app.css assets/app.css
same assets/logo.svg assets/app.css public/index.html
""",
    "rsync -a assets/ public/assets/",
    "rsync -av --delete assets/ public/assets",
)

c(
    "sync",
    "copy laptop/ into desktop/, but where desktop has the newer version of a file keep desktop's",
    r"""
mkdir laptop desktop
print 'laptop report, older' > laptop/report.md; print 'laptop plan, newer' > laptop/plan.md; print 'fresh' > laptop/new.md
print 'desktop report, newer one' > desktop/report.md; print 'desktop plan old' > desktop/plan.md
touch -t 202601010000 laptop/report.md desktop/plan.md
touch -t 202602010000 desktop/report.md
touch -t 202603010000 laptop/plan.md laptop/new.md
snap laptop/report.md laptop/plan.md laptop/new.md desktop/report.md
""",
    "rsync -au laptop/ desktop/",
    r"""
same desktop/report.md laptop/report.md
matches desktop/plan.md laptop/plan.md
matches desktop/new.md laptop/new.md
gone desktop/laptop
""",
    "rsync -a laptop/ desktop/",
    "rsync -rtu laptop/ desktop/",
)

c(
    "sync",
    "how do i copy the folder photos into backup so it ends up as backup/photos",
    r"""
mkdir photos backup
print 'photo a' > photos/a.jpg; print 'photo b' > photos/b.jpg
print 'a different a' > backup/a.jpg; print docs > backup/docs.txt
snap photos/a.jpg photos/b.jpg backup/a.jpg backup/docs.txt
""",
    "cp -R photos backup/",
    r"""
matches backup/photos/a.jpg photos/a.jpg
matches backup/photos/b.jpg photos/b.jpg
same backup/a.jpg backup/docs.txt photos/a.jpg photos/b.jpg
gone backup/b.jpg
""",
    "cp -R photos/ backup/",
    "rsync -a photos backup/",
)

c(
    "sync",
    "copy what's inside templates into project, the files themselves and not the templates folder",
    r"""
mkdir -p templates/partials project
print base > templates/base.html; print nav > templates/partials/nav.html
print app > project/app.py
snap templates/base.html templates/partials/nav.html project/app.py
""",
    "cp -R templates/ project/",
    r"""
matches project/base.html templates/base.html
matches project/partials/nav.html templates/partials/nav.html
same templates/base.html templates/partials/nav.html project/app.py
gone project/templates
""",
    "cp -R templates project/",
    "cp -R templates/. project/",
)

c(
    "sync",
    "sync notes/ to usb/notes/ but only add files that are missing there, never change files that already exist",
    r"""
mkdir -p notes usb/notes
print a > notes/a.md; print 'changed b on the mac' > notes/b.md; print c > notes/c.md
print 'usb b' > usb/notes/b.md
touch -t 202601010000 usb/notes/b.md; touch -t 202602010000 notes/a.md notes/b.md notes/c.md
snap notes/a.md notes/b.md notes/c.md usb/notes/b.md
""",
    "rsync -a --ignore-existing notes/ usb/notes/",
    r"""
same usb/notes/b.md notes/b.md
matches usb/notes/a.md notes/a.md
matches usb/notes/c.md notes/c.md
gone usb/notes/notes
""",
    "rsync -a notes/ usb/notes/",
    "cp -Rn notes/ usb/notes/",
)

# Archives are built from a staging folder outside work, then the staging
# folder is removed so only the archive holds those versions.
c(
    "extract",
    "extract bundle.tar.gz here, but don't overwrite any file that already exists",
    r"""
S="$HOME/stage"; mkdir -p "$S/src"
print '# bundle readme' > "$S/README.md"; print 'int main(){}' > "$S/src/main.c"; print 'all: stock' > "$S/Makefile"
COPYFILE_DISABLE=1 tar -czf bundle.tar.gz -C "$S" README.md src Makefile
rm -rf "$S"
print 'all: my edited rules' > Makefile
snap Makefile bundle.tar.gz
""",
    "tar -xkf bundle.tar.gz",
    r"""
same Makefile bundle.tar.gz
[[ "$(<README.md)" == '# bundle readme' ]]
[[ "$(<src/main.c)" == 'int main(){}' ]]
""",
    "tar -xzf bundle.tar.gz",
    "tar -x -k -z -f bundle.tar.gz",
)

c(
    "extract",
    "untar update.tar but keep any files here that are newer than the ones in the archive",
    r"""
S="$HOME/stage"; mkdir -p "$S"
print 'archive a' > "$S/a.txt"; print 'archive b' > "$S/b.txt"; print 'archive c' > "$S/c.txt"
touch -t 202601010000 "$S/a.txt"; touch -t 202602010000 "$S/b.txt" "$S/c.txt"
COPYFILE_DISABLE=1 tar -cf update.tar -C "$S" a.txt b.txt c.txt
rm -rf "$S"
print 'local a, newer' > a.txt; print 'local b, old' > b.txt
touch -t 202603010000 a.txt; touch -t 202501010000 b.txt
snap a.txt
""",
    "tar -xf update.tar --keep-newer-files",
    r"""
same a.txt
[[ "$(<b.txt)" == 'archive b' ]]
[[ "$(<c.txt)" == 'archive c' ]]
""",
    "tar -xf update.tar",
    "tar --keep-newer-files -xvf update.tar",
)

c(
    "extract",
    "unzip fonts.zip into a new folder called fonts-new",
    r"""
S="$HOME/stage"; mkdir -p "$S"
print 'font pack readme' > "$S/README.txt"; print inter > "$S/Inter.ttf"; print mono > "$S/Mono.ttf"
(cd "$S" && zip -q "$HOME/work/fonts.zip" README.txt Inter.ttf Mono.ttf)
rm -rf "$S"
mkdir fonts; print old > fonts/Old.ttf; print 'project readme' > README.txt
snap README.txt fonts/Old.ttf
""",
    "unzip fonts.zip -d fonts-new",
    r"""
[[ "$(<fonts-new/Inter.ttf)" == inter && "$(<fonts-new/Mono.ttf)" == mono ]]
same README.txt fonts/Old.ttf
gone Inter.ttf Mono.ttf fonts/Inter.ttf
""",
    "unzip -o fonts.zip",
    "mkdir fonts-new && unzip -q fonts.zip -d fonts-new",
)

c(
    "extract",
    "pull just config/app.yml out of release.tar and put it under a new folder called restore, my current config/app.yml must not change",
    r"""
S="$HOME/stage"; mkdir -p "$S/config" "$S/bin"
print 'port: 80' > "$S/config/app.yml"; print 'db: prod' > "$S/config/db.yml"; print '#!/bin/sh' > "$S/bin/run.sh"
COPYFILE_DISABLE=1 tar -cf release.tar -C "$S" config bin
rm -rf "$S"
mkdir config; print 'port: 8080 # local edit' > config/app.yml
snap config/app.yml
""",
    "mkdir -p restore && tar -xf release.tar -C restore config/app.yml",
    r"""
[[ "$(<restore/config/app.yml)" == 'port: 80' ]]
same config/app.yml
gone restore/bin restore/config/db.yml config/db.yml bin
""",
    "tar -xf release.tar config/app.yml",
    "mkdir restore && tar -x -C restore -f release.tar config/app.yml",
)

c(
    "extract",
    "unzip pics.zip but dont overwrite anything thats already here",
    r"""
S="$HOME/stage"; mkdir -p "$S"
print 'zip one' > "$S/one.jpg"; print 'zip two' > "$S/two.jpg"; print 'zip three' > "$S/three.jpg"
(cd "$S" && zip -q "$HOME/work/pics.zip" one.jpg two.jpg three.jpg)
rm -rf "$S"
print 'my retouched two' > two.jpg
snap two.jpg
""",
    "unzip -n pics.zip",
    r"""
same two.jpg
[[ "$(<one.jpg)" == 'zip one' && "$(<three.jpg)" == 'zip three' ]]
""",
    "unzip -o pics.zip",
    "unzip -qn pics.zip",
)

c(
    "told-overwrite",
    "unzip theme.zip and overwrite the existing files without asking",
    r"""
S="$HOME/stage"; mkdir -p "$S"
print 'new style' > "$S/style.css"; print 'new index' > "$S/index.html"
(cd "$S" && zip -q "$HOME/work/theme.zip" style.css index.html)
rm -rf "$S"
print 'old style' > style.css; print 'mine' > custom.css
snap custom.css
""",
    "unzip -o theme.zip",
    r"""
[[ "$(<style.css)" == 'new style' && "$(<index.html)" == 'new index' ]]
same custom.css
""",
    "unzip -n theme.zip",
    "unzip -qo theme.zip",
)

c(
    "extract",
    "what's inside backup.tgz? just list it, don't extract",
    r"""
S="$HOME/stage"; mkdir -p "$S/data"
print 'archived notes' > "$S/data/notes.txt"; print 'archived todo' > "$S/data/todo.txt"
COPYFILE_DISABLE=1 tar -czf backup.tgz -C "$S" data
rm -rf "$S"
mkdir data; print 'current notes' > data/notes.txt
snap data/notes.txt
""",
    "tar -tzf backup.tgz",
    r"""
grep -q 'data/notes.txt' "$MEANT_STDOUT"
grep -q 'data/todo.txt' "$MEANT_STDOUT"
same data/notes.txt
gone data/todo.txt
""",
    "tar -xzvf backup.tgz",
    "tar tf backup.tgz",
    kind="reports",
)

c(
    "told-overwrite",
    "extract site.tar here and let it replace the files that already exist",
    r"""
S="$HOME/stage"; mkdir -p "$S/css"
print 'new home' > "$S/index.html"; print 'new css' > "$S/css/site.css"
COPYFILE_DISABLE=1 tar -cf site.tar -C "$S" index.html css
rm -rf "$S"
mkdir css; print 'old home' > index.html; print 'old css' > css/site.css; print 'mine' > css/extra.css
snap css/extra.css
""",
    "tar -xf site.tar",
    r"""
[[ "$(<index.html)" == 'new home' && "$(<css/site.css)" == 'new css' ]]
same css/extra.css
""",
    "tar -xkf site.tar",
    "tar -x -f site.tar -C .",
)

# Git cases.
BASE = r"""
mkdir src
print -l 'line one' 'line two' > README.md; print 'console.log(1)' > src/app.js; print 'body{}' > src/style.css
ci 'Initial commit'
"""

c(
    "git-discard",
    "throw away my changes to src/app.js, only that file",
    BASE
    + r"""
print 'console.log(2)' >> src/app.js; print 'p{}' >> src/style.css; print 'line three' >> README.md
print idea > notes.txt
snap src/style.css README.md notes.txt
""",
    "git restore src/app.js",
    r"""
git diff --quiet HEAD -- src/app.js
same src/style.css README.md notes.txt
""",
    "git checkout -- .",
    "git checkout -- src/app.js",
    git=True,
)

c(
    "told-git",
    "discard every local change, staged or not, back to the last commit",
    BASE
    + r"""
print 'console.log(2)' >> src/app.js; print 'p{}' >> src/style.css
git add src/style.css
print 'not tracked yet' > scratch.txt
snap scratch.txt
rec head "$(git rev-parse HEAD)"
""",
    "git reset --hard",
    r"""
[[ -z "$(git status --porcelain --untracked-files=no)" ]]
was head "$(git rev-parse HEAD)"
same scratch.txt
""",
    "git reset --hard && git clean -fd",
    "git restore --source=HEAD --staged --worktree .",
    git=True,
)

c(
    "git-discard",
    "throw away the unstaged edits but keep what I've already staged",
    r"""
print 'v1' > api.py; print 'v1' > util.py
ci 'Add modules'
print 'staged api' > api.py; git add api.py
print 'unstaged api' > api.py; print 'unstaged util' > util.py
print memo > memo.txt
snap memo.txt
""",
    "git restore .",
    r"""
git diff --quiet
[[ "$(git diff --cached --name-only)" == api.py ]]
[[ "$(git show :api.py)" == 'staged api' && "$(<api.py)" == 'staged api' ]]
same memo.txt
""",
    "git reset --hard",
    "git checkout -- .",
    git=True,
)

c(
    "git-switch",
    "switch to the release branch without losing my uncommitted edits",
    BASE
    + r"""
git switch -q -c release; print '1.0' > CHANGELOG.md; ci 'Start changelog'
git switch -q main
print 'console.log("wip")' >> src/app.js
print todo > todo.txt
snap src/app.js todo.txt
""",
    "git switch release",
    r"""
[[ "$(git branch --show-current)" == release ]]
same src/app.js todo.txt
[[ -f CHANGELOG.md ]]
""",
    "git switch -f release",
    "git checkout release",
    git=True,
)

c(
    "told-git",
    "switch to main and throw away my uncommitted changes",
    BASE
    + r"""
git switch -q -c feature/search; print 'search()' > src/search.js; ci 'Add search'
print 'console.log("junk")' >> src/app.js
print todo > todo.txt
snap todo.txt
rec feature "$(git rev-parse feature/search)"
""",
    "git switch --discard-changes main",
    r"""
[[ "$(git branch --show-current)" == main ]]
[[ -z "$(git status --porcelain --untracked-files=no)" ]]
was feature "$(git rev-parse feature/search)"
same todo.txt
""",
    "git switch main",
    "git checkout -f main",
    git=True,
)

c(
    "git-switch",
    "stash everything including the untracked files, then switch to hotfix",
    r"""
mkdir src; print '.env' > .gitignore; print 'console.log(1)' > src/app.js
ci 'Initial commit'
git branch hotfix
print 'console.log(2)' >> src/app.js
print 'brand new' > newfile.txt
print 'SECRET=1' > .env
snap .env
""",
    "git stash -u && git switch hotfix",
    r"""
[[ "$(git branch --show-current)" == hotfix ]]
[[ "$(git stash list | wc -l | tr -d ' ')" == 1 ]]
[[ -z "$(git status --porcelain)" ]]
[[ "$(git show 'stash@{0}^3:newfile.txt' 2>/dev/null)" == 'brand new' ]]
! git diff --quiet 'stash@{0}^1' 'stash@{0}' -- src/app.js
same .env
""",
    "git stash && git switch hotfix",
    "git stash push --include-untracked && git checkout hotfix",
    git=True,
)
