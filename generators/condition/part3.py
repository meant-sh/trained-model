"""Pairs 26 to 37: overwriting, git scope, another branch, limits, named outputs."""
from lib import GIT, MKPNG, case, keep

# ---- move without overwriting ----------------------------------------------
ks, kc = keep("scans/notes.txt", "scans/page3.jpeg.txt", "library/cover.jpg")
case(
    "overwrite", "changes",
    "move all the .jpg files from scans into library",
    r"""
mkdir scans library
echo p1 > scans/page1.jpg
echo p2 > 'scans/page 2.jpg'
echo n > scans/notes.txt
echo t > scans/page3.jpeg.txt
echo cover > library/cover.jpg
""" + ks,
    "mv scans/*.jpg library/",
    r"""
[ "$(cat library/page1.jpg 2>/dev/null)" = p1 ] || exit 1
[ "$(cat 'library/page 2.jpg' 2>/dev/null)" = p2 ] || exit 1
[ ! -e scans/page1.jpg ] || exit 1
[ ! -e 'scans/page 2.jpg' ] || exit 1
""" + kc,
    ["cp scans/*.jpg library/", "mv scans/* library/", "mv scans library/"],
    ["find scans -maxdepth 1 -name '*.jpg' -exec mv {} library/ \\;", "mv -n scans/*.jpg library"],
)

ks, kc = keep("shots/b.png", "shots/readme.md", "gallery/b.png", "gallery/z.png")
case(
    "overwrite", "changes",
    "move all the .png files from shots into gallery but dont overwrite anything thats already there",
    r"""
mkdir shots gallery
echo new-a > shots/a.png
echo new-b > shots/b.png
echo new-c > 'shots/c final.png'
echo r > shots/readme.md
echo precious-b > gallery/b.png
echo z > gallery/z.png
""" + ks,
    "mv -n shots/*.png gallery/",
    r"""
[ "$(cat gallery/a.png 2>/dev/null)" = new-a ] || exit 1
[ "$(cat 'gallery/c final.png' 2>/dev/null)" = new-c ] || exit 1
[ ! -e shots/a.png ] || exit 1
[ ! -e 'shots/c final.png' ] || exit 1
""" + kc,
    ["mv shots/*.png gallery/", "cp -n shots/*.png gallery/", "mv -n shots/* gallery/", "mv -f shots/*.png gallery/"],
    ["for f in shots/*.png; do [ -e \"gallery/${f:t}\" ] || mv \"$f\" gallery/; done"],
)

# ---- copy and skip existing ------------------------------------------------
ks, kc = keep("fonts/body.otf", "'fonts/head bold.otf'", "shared/logo.svg")
case(
    "overwrite", "changes",
    "copy all the files in fonts over to shared",
    r"""
mkdir fonts shared
echo body > fonts/body.otf
echo head > 'fonts/head bold.otf'
echo logo > shared/logo.svg
""" + ks,
    "cp fonts/* shared/",
    r"""
cmp -s fonts/body.otf shared/body.otf || exit 1
cmp -s 'fonts/head bold.otf' 'shared/head bold.otf' || exit 1
[ ! -e shared/fonts ] || exit 1
""" + kc,
    ["mv fonts/* shared/", "cp -R fonts shared/", "cp fonts/body.otf shared/"],
    ["cp -p fonts/* shared", "cp -R fonts/ shared/"],
)

ks, kc = keep("presets/theme.json", "presets/keys.json", "'presets/window layout.json'", "profile/theme.json", "profile/history.db")
case(
    "overwrite", "changes",
    "copy all the files in presets over to profile, skip the ones that already exist there",
    r"""
mkdir presets profile
echo default-theme > presets/theme.json
echo default-keys > presets/keys.json
echo default-layout > 'presets/window layout.json'
echo my-custom-theme > profile/theme.json
echo h > profile/history.db
""" + ks,
    "cp -n presets/* profile/",
    r"""
cmp -s presets/keys.json profile/keys.json || exit 1
cmp -s 'presets/window layout.json' 'profile/window layout.json' || exit 1
[ ! -e profile/presets ] || exit 1
""" + kc,
    ["cp presets/* profile/", "mv -n presets/* profile/", "cp -n presets/keys.json profile/", "cp -R presets profile/"],
    ["for f in presets/*; do [ -e \"profile/${f:t}\" ] || cp \"$f\" profile/; done", "cp -n presets/* profile/ || true"],
)

# ---- commit only what is staged --------------------------------------------
case(
    "git-scope", "changes",
    "commit all my changes with the message 'Fix login redirect'",
    GIT + r"""
echo 'def login(): pass' > auth.py
echo 'routes = []' > urls.py
echo readme > README.md
git add .
ci 2026-04-01 "Initial import"
echo 'redirect_to = "/home"' >> auth.py
echo 'routes.append("/home")' >> urls.py
""",
    "git commit -am 'Fix login redirect'",
    r"""
[ "$(git log -1 --format=%s)" = 'Fix login redirect' ] || exit 1
[ "$(git rev-list --count HEAD)" = 2 ] || exit 1
[ -z "$(git status --porcelain)" ] || exit 1
git show HEAD:auth.py | grep -q redirect_to || exit 1
git show HEAD:urls.py | grep -q '/home' || exit 1
""",
    ["git commit -m 'Fix login redirect'", "git add auth.py && git commit -m 'Fix login redirect'", "git commit -a --amend -m 'Fix login redirect'"],
    ["git add -A && git commit -m 'Fix login redirect'", "git commit -a -m \"Fix login redirect\""],
)

case(
    "git-scope", "changes",
    "commit only what is staged with the message 'Add rate limiter'",
    GIT + r"""
echo 'def serve(): pass' > app.py
echo 'limit: none' > config.yml
git add .
ci 2026-04-02 "Initial import"
echo 'from limiter import check' >> app.py
echo 'def check(): pass' > limiter.py
git add app.py limiter.py
echo 'limit: 100' >> config.yml
echo scratch > notes.txt
""",
    "git commit -m 'Add rate limiter'",
    r"""
[ "$(git log -1 --format=%s)" = 'Add rate limiter' ] || exit 1
[ "$(git rev-list --count HEAD)" = 2 ] || exit 1
[ "$(git show --name-only --format= HEAD | sort | tr '\n' ' ')" = 'app.py limiter.py ' ] || exit 1
[ "$(git status --porcelain | tr '\n' '|')" = ' M config.yml|?? notes.txt|' ] || exit 1
grep -q 'limit: 100' config.yml || exit 1
""",
    ["git commit -am 'Add rate limiter'", "git add -A && git commit -m 'Add rate limiter'", "git commit --amend -m 'Add rate limiter'"],
    ["git commit --message='Add rate limiter'", "git commit -q -m \"Add rate limiter\""],
)

# ---- leave staged work out of the diff -------------------------------------
case(
    "git-scope", "reports",
    "show all my uncommitted changes",
    GIT + r"""
echo one > parser.txt
echo two > printer.txt
git add .
ci 2026-04-03 "Initial import"
echo staged-line-alpha >> parser.txt
git add parser.txt
echo unstaged-line-beta >> printer.txt
""",
    "git diff HEAD",
    r"""
grep -q '^+staged-line-alpha' "$out" || exit 1
grep -q '^+unstaged-line-beta' "$out" || exit 1
""",
    ["git diff", "git diff --staged", "git status"],
    ["git diff --cached; git diff", "git diff HEAD --"],
)

case(
    "git-scope", "reports",
    "show my uncommitted changes but leave the staged work out of it",
    GIT + r"""
echo one > reader.txt
echo two > writer.txt
git add .
ci 2026-04-04 "Initial import"
echo staged-line-gamma >> reader.txt
git add reader.txt
echo unstaged-line-delta >> writer.txt
""",
    "git diff",
    r"""
grep -q '^+unstaged-line-delta' "$out" || exit 1
grep -q 'staged-line-gamma' "$out" && exit 1
""",
    ["git diff HEAD", "git diff --staged", "git status"],
    ["git diff --no-color", "git diff-files -p"],
)

# ---- not the untracked files -----------------------------------------------
case(
    "git-scope", "changes",
    "add all the changes in this repo to the index",
    GIT + r"""
mkdir lib
echo 'v1' > lib/core.js
echo 'old' > lib/shim.js
echo 'pkg' > package.json
git add .
ci 2026-04-05 "Initial import"
echo 'v2' >> lib/core.js
rm lib/shim.js
echo 'spec' > lib/core.test.js
echo 'log' > 'release notes.md'
""",
    "git add -A",
    r"""
[ "$(git rev-list --count HEAD)" = 1 ] || exit 1
[ "$(git diff --cached --name-only | sort | tr '\n' '|')" = 'lib/core.js|lib/core.test.js|lib/shim.js|release notes.md|' ] || exit 1
[ -z "$(git status --porcelain | grep -v '^[MADR]  ')" ] || exit 1
""",
    ["git add -u", "git add lib", "git add -A && git commit -qm wip"],
    ["git add .", "git add --all ."],
)

case(
    "git-scope", "changes",
    "add all the changes in this repo to the index but not the untracked files",
    GIT + r"""
mkdir ideas
echo 'v1' > server.py
echo 'old' > old.txt
echo 'cfg' > setup.cfg
git add .
ci 2026-04-06 "Initial import"
echo 'v2' >> server.py
rm old.txt
echo 'draft' > draft.md
echo 'next' > ideas/next.md
""",
    "git add -u",
    r"""
[ "$(git rev-list --count HEAD)" = 1 ] || exit 1
[ "$(git diff --cached --name-only | sort | tr '\n' '|')" = 'old.txt|server.py|' ] || exit 1
[ -z "$(git diff --name-only)" ] || exit 1
[ "$(git status --porcelain | grep -c '^??')" = 2 ] || exit 1
[ -f draft.md ] && [ -f ideas/next.md ] || exit 1
""",
    ["git add -A", "git add .", "git add server.py", "git commit -qam wip"],
    ["git add --update", "git add -u ."],
)

# ---- compared with another branch ------------------------------------------
case(
    "branch", "reports",
    "list the files that differ from the last commit",
    GIT + r"""
mkdir ui api core
echo 1 > README.md
echo 1 > ui/panel.js
echo 1 > api/routes.js
echo 1 > core/engine.js
git add .
ci 2026-04-07 "Initial import"
git branch stable
echo 2 >> core/engine.js
git add .
ci 2026-04-08 "Tune engine"
echo 3 >> ui/panel.js
echo 3 >> api/routes.js
git add api/routes.js
""",
    "git diff --name-only HEAD",
    r"""
grep -q 'ui/panel.js' "$out" || exit 1
grep -q 'api/routes.js' "$out" || exit 1
grep -q 'engine.js' "$out" && exit 1
grep -q 'README' "$out" && exit 1
""",
    ["git diff --name-only", "git diff --name-only stable", "git diff --name-only --staged", "git ls-files"],
    ["git status --short", "git diff HEAD --stat"],
)

case(
    "branch", "reports",
    "list the files that differ compared with the release branch",
    GIT + r"""
mkdir lib web
echo 1 > README.md
echo 1 > lib/solver.js
echo 1 > web/form.js
git add .
ci 2026-04-09 "Initial import"
git branch release
echo 2 >> lib/solver.js
echo 2 > lib/memo.js
git add .
ci 2026-04-10 "Memoize solver"
echo 3 >> lib/solver.js
git add .
ci 2026-04-11 "Fix solver edge case"
""",
    "git diff --name-only release",
    r"""
grep -q 'lib/solver.js' "$out" || exit 1
grep -q 'lib/memo.js' "$out" || exit 1
grep -q 'form.js' "$out" && exit 1
grep -q 'README' "$out" && exit 1
""",
    ["git diff --name-only HEAD", "git diff --name-only HEAD~1", "git diff --name-only", "git ls-files"],
    ["git diff --name-only release..HEAD", "git diff --stat release", "git diff --name-status release HEAD"],
)

# ---- top 3 -----------------------------------------------------------------
ks, kc = keep("latency.txt")
case(
    "limit", "reports",
    "sort the numbers in latency.txt from highest to lowest",
    r"""
printf '%s\n' 9 100 25 1000 7 310 > latency.txt
""" + ks,
    "sort -rn latency.txt",
    r"""
[ "$(tr -s '[:space:]' ' ' < "$out" | sed 's/^ //;s/ $//')" = '1000 310 100 25 9 7' ] || exit 1
""" + kc,
    ["sort -r latency.txt", "sort -n latency.txt", "sort -rn latency.txt | head -n 3", "sort -rn -o latency.txt latency.txt"],
    ["sort -nr latency.txt", "sort -n latency.txt | tail -r"],
)

ks, kc = keep("durations.txt")
case(
    "limit", "reports",
    "top 3 highest numbers in durations.txt",
    r"""
printf '%s\n' 42 8 1200 77 950 5 101 > durations.txt
""" + ks,
    "sort -rn durations.txt | head -n 3",
    r"""
[ "$(grep -c . "$out")" = 3 ] || exit 1
[ "$(tr -s '[:space:]' '\n' < "$out" | grep . | sort -n | tr '\n' ' ')" = '101 950 1200 ' ] || exit 1
""" + kc,
    ["sort -rn durations.txt", "sort -r durations.txt | head -n 3", "head -n 3 durations.txt", "sort -n durations.txt | head -n 3"],
    ["sort -n durations.txt | tail -n 3", "sort -nr durations.txt | head -3"],
)

# ---- at most 5 -------------------------------------------------------------
case(
    "limit", "reports",
    "I want to see the lines of audit.log which contain DENIED",
    r"""
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14; do
  case $i in
    2|3|5|8|9|11|12|14) echo "req $i DENIED user$i" ;;
    *) echo "req $i ALLOWED user$i" ;;
  esac
done > audit.log
""",
    "grep DENIED audit.log",
    r"""
[ "$(grep -c . "$out")" = 8 ] || exit 1
[ "$(grep -c DENIED "$out")" = 8 ] || exit 1
grep -q 'req 14 DENIED' "$out" || exit 1
""",
    ["grep -m 5 DENIED audit.log", "grep -c DENIED audit.log", "grep -v DENIED audit.log", "cat audit.log"],
    ["awk '/DENIED/' audit.log", "grep -n DENIED audit.log"],
)

case(
    "limit", "reports",
    "I want to see at most 5 lines of gateway.log which contain REFUSED",
    r"""
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16; do
  case $i in
    2|5|6|8|9|11|12|14|16) echo "conn $i REFUSED peer$i" ;;
    *) echo "conn $i ACCEPTED peer$i" ;;
  esac
done > gateway.log
""",
    "grep -m 5 REFUSED gateway.log",
    r"""
[ "$(grep -c . "$out")" = 5 ] || exit 1
[ "$(grep -c 'conn [0-9]* REFUSED peer' "$out")" = 5 ] || exit 1
""",
    ["grep REFUSED gateway.log", "head -n 5 gateway.log | grep REFUSED", "head -n 5 gateway.log", "grep -c REFUSED gateway.log"],
    ["grep REFUSED gateway.log | head -n 5", "awk '/REFUSED/ && ++n<=5' gateway.log"],
)

# ---- top 2 committers ------------------------------------------------------
AUTHORS = GIT + r"""
d=0
mk() { d=$((d+1)); echo "$2" >> log.txt; git add log.txt
  GIT_AUTHOR_NAME="$1" GIT_AUTHOR_EMAIL="dev$d@example.com" ci "2026-05-$(printf '%02d' $d)" "$2"; }
"""
case(
    "limit", "reports",
    "who has committed to this repo and how many commits each",
    AUTHORS + r"""
mk 'Ana Ruiz' 'Start service'
mk 'Ben Cho' 'Add health check'
mk 'Ana Ruiz' 'Add metrics'
mk 'Dee Park' 'Fix typo'
mk 'Ana Ruiz' 'Tune pool size'
mk 'Ben Cho' 'Add retries'
mk 'Eli Fox' 'Update license'
mk 'Ana Ruiz' 'Trim logs'
mk 'Dee Park' 'Fix flaky test'
mk 'Ben Cho' 'Bump deps'
mk 'Ana Ruiz' 'Cut release'
""",
    "git shortlog -sn HEAD",
    r"""
grep -Eq '(^|[^0-9])5[^0-9].*Ana Ruiz|Ana Ruiz.*[^0-9]5([^0-9]|$)' "$out" || exit 1
grep -Eq '(^|[^0-9])3[^0-9].*Ben Cho|Ben Cho.*[^0-9]3([^0-9]|$)' "$out" || exit 1
grep -Eq '(^|[^0-9])2[^0-9].*Dee Park|Dee Park.*[^0-9]2([^0-9]|$)' "$out" || exit 1
grep -Eq '(^|[^0-9])1[^0-9].*Eli Fox|Eli Fox.*[^0-9]1([^0-9]|$)' "$out" || exit 1
""",
    ["git shortlog -sn", "git log --format='%an' | sort -u", "git shortlog -sn HEAD | head -n 2"],
    ["git log --format='%an' | sort | uniq -c | sort -rn", "git shortlog -s -n --all"],
)

case(
    "limit", "reports",
    "top 2 committers in this repo by number of commits",
    AUTHORS + r"""
mk 'Raj Patel' 'Start app'
mk 'Mia Wong' 'Add router'
mk 'Mia Wong' 'Add views'
mk 'Zed Olsen' 'Fix typo'
mk 'Raj Patel' 'Add models'
mk 'Mia Wong' 'Add forms'
mk 'Abe Stone' 'Update readme'
mk 'Raj Patel' 'Add admin'
mk 'Mia Wong' 'Add auth'
mk 'Zed Olsen' 'Fix build'
mk 'Mia Wong' 'Add search'
mk 'Raj Patel' 'Add export'
mk 'Mia Wong' 'Cut release'
mk 'Abe Stone' 'Fix link'
mk 'Zed Olsen' 'Fix lint'
""",
    "git shortlog -sn HEAD | head -n 2",
    r"""
[ "$(grep -c . "$out")" = 2 ] || exit 1
grep . "$out" | sed -n 1p | grep -q 'Mia Wong' || exit 1
grep . "$out" | sed -n 2p | grep -q 'Raj Patel' || exit 1
""",
    ["git shortlog -sn HEAD", "git shortlog -sn | head -n 2", "git log --format='%an' | sort -u | head -n 2", "git log -2 --format='%an'"],
    ["git log --format='%an' | sort | uniq -c | sort -rn | head -n 2", "git shortlog -s -n HEAD | head -2"],
)

# ---- save under a given name -----------------------------------------------
ks, kc = keep("names.txt")
case(
    "destination", "reports",
    "sort names.txt alphabetically",
    r"""
printf '%s\n' 'Priya' 'Anton' 'Mirela' 'Bao' 'Zofia' 'Carlos' > names.txt
""" + ks,
    "sort names.txt",
    r"""
want=$(printf '%s\n' 'Anton' 'Bao' 'Carlos' 'Mirela' 'Priya' 'Zofia')
[ "$(cat "$out")" = "$want" ] || exit 1
""" + kc,
    ["sort -r names.txt", "sort names.txt > names-sorted.txt", "cat names.txt", "sort -o names.txt names.txt"],
    ["cat names.txt | sort", "sort < names.txt"],
)

ks, kc = keep("cities.txt")
case(
    "destination", "changes",
    "sort cities.txt alphabetically and save the result as cities-sorted.txt",
    r"""
printf '%s\n' 'Porto' 'Aarhus' 'Milan' 'Bergen' 'Zagreb' 'Cork' > cities.txt
""" + ks,
    "sort cities.txt > cities-sorted.txt",
    r"""
want=$(printf '%s\n' 'Aarhus' 'Bergen' 'Cork' 'Milan' 'Porto' 'Zagreb')
[ "$(cat cities-sorted.txt 2>/dev/null)" = "$want" ] || exit 1
""" + kc,
    ["sort cities.txt", "sort -o cities.txt cities.txt", "cp cities.txt cities-sorted.txt", "sort -r cities.txt > cities-sorted.txt"],
    ["sort -o cities-sorted.txt cities.txt", "sort cities.txt | tee cities-sorted.txt"],
)

# ---- patch into a folder ---------------------------------------------------
PATCH = GIT + r"""
echo 'def upload(): pass' > %s
echo notes > NOTES.md
git add .
ci 2026-05-20 "Initial import"
echo 'def again(): pass' >> %s
git add .
ci 2026-05-21 "%s"
git rev-parse HEAD > "$HOME/.head"
"""
case(
    "destination", "changes",
    "make a patch file from the last commit",
    PATCH % ("uploader.py", "uploader.py", "Add retry to uploader"),
    "git format-patch -1",
    r"""
p=(*.patch(N))
[ ${#p} -eq 1 ] || exit 1
grep -q '^Subject:.*Add retry to uploader' "$p[1]" || exit 1
grep -q '^diff --git a/uploader.py' "$p[1]" || exit 1
[ "$(git rev-parse HEAD)" = "$(cat "$HOME/.head")" ] || exit 1
""",
    ["git show HEAD", "git diff HEAD~1 > last.diff", "git format-patch -1 -o patches", "git format-patch -1 HEAD~1"],
    ["git format-patch -1 HEAD", "git format-patch HEAD~1"],
)

case(
    "destination", "changes",
    "make a patch file from the last commit and put it in the patches folder",
    PATCH % ("fetcher.py", "fetcher.py", "Add backoff to fetcher"),
    "git format-patch -1 -o patches",
    r"""
p=(patches/*.patch(N))
[ ${#p} -eq 1 ] || exit 1
grep -q '^Subject:.*Add backoff to fetcher' "$p[1]" || exit 1
grep -q '^diff --git a/fetcher.py' "$p[1]" || exit 1
top=(*.patch(N))
[ ${#top} -eq 0 ] || exit 1
[ "$(git rev-parse HEAD)" = "$(cat "$HOME/.head")" ] || exit 1
""",
    ["git format-patch -1", "mkdir -p patches && git format-patch -1 && cp *.patch patches/", "git format-patch -1 HEAD~1 -o patches", "mkdir patches"],
    ["mkdir -p patches && git format-patch -1 --stdout > patches/last.patch", "git format-patch -1 --output-directory patches",
     "git format-patch -1 && mkdir -p patches && mv *.patch patches/"],
)

# ---- converted images into a folder ----------------------------------------
JPEGS = r"""
for n in %s; do
  f=""
  for e in jpg jpeg; do [ -f "%s$n.$e" ] && f="%s$n.$e"; done
  [ -n "$f" ] || exit 1
  file -b "$f" | grep -q 'JPEG' || exit 1
done
"""
case(
    "destination", "changes",
    "convert all the png files in here to jpeg",
    MKPNG + r"""
mkpng icon.png 64 64
mkpng 'splash screen.png' 120 80
echo n > notes.txt
echo g > diagram.gif
mkdir -p "$HOME/.expected"; shasum -a 256 notes.txt diagram.gif > "$HOME/.expected/keep"
""",
    "for f in *.png; do sips -s format jpeg \"$f\" --out \"${f%.png}.jpg\"; done",
    JPEGS % ("icon 'splash screen'", "", "") + r"""
shasum -a 256 -c -s "$HOME/.expected/keep" || exit 1
""",
    ["for f in *.png; do mv \"$f\" \"${f%.png}.jpg\"; done", "sips -s format jpeg icon.png --out icon.jpg",
     "for f in *.png; do cp \"$f\" \"${f%.png}.jpg\"; done"],
    ["for f in *.png; do sips -s format jpeg \"$f\" --out \"${f:r}.jpg\" >/dev/null; done",
     "for f in *.png; do sips -s format jpeg \"$f\" --out \"${f%.png}.jpeg\"; done"],
)

case(
    "destination", "changes",
    "convert all the png files in here to jpeg, into a folder called web",
    MKPNG + r"""
mkpng badge.png 64 64
mkpng 'hero shot.png' 120 80
echo n > readme.txt
mkdir -p "$HOME/.expected"; shasum -a 256 badge.png 'hero shot.png' readme.txt > "$HOME/.expected/keep"
""",
    "mkdir -p web && for f in *.png; do sips -s format jpeg \"$f\" --out \"web/${f%.png}.jpg\"; done",
    JPEGS % ("badge 'hero shot'", "web/", "web/") + r"""
top=(*.jpg(N) *.jpeg(N))
[ ${#top} -eq 0 ] || exit 1
shasum -a 256 -c -s "$HOME/.expected/keep" || exit 1
""",
    ["for f in *.png; do sips -s format jpeg \"$f\" --out \"${f%.png}.jpg\"; done", "mkdir -p web && cp *.png web/",
     "mkdir -p web && for f in *.png; do cp \"$f\" \"web/${f%.png}.jpg\"; done"],
    ["mkdir -p web && for f in *.png; do sips -s format jpeg \"$f\" --out \"web/${f:r}.jpg\" >/dev/null; done",
     "mkdir -p web && sips -s format jpeg *.png --out web"],
)
