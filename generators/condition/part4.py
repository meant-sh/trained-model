"""Pairs 38 to 50: letter case, hidden files, verbosity, dry runs, more "only"."""
from lib import DIMS, GIT, MKPNG, case, keep

# ---- ignoring case in text -------------------------------------------------
case(
    "case", "reports",
    "find the lines mentioning warning in build.log",
    r"""
printf '%s\n' 'compile main.c' 'warning: unused variable x' 'compile util.c' 'util.c:9: warning: shadowed name' \
  'link ok' 'warning: deprecated call' 'done' > build.log
""",
    "grep warning build.log",
    r"""
[ "$(grep -c . "$out")" = 3 ] || exit 1
grep -q 'unused variable x' "$out" || exit 1
grep -q 'shadowed name' "$out" || exit 1
grep -q 'deprecated call' "$out" || exit 1
""",
    ["grep -c warning build.log", "grep -v warning build.log", "grep '^warning' build.log", "cat build.log"],
    ["grep -n warning build.log", "awk '/warning/' build.log"],
)

case(
    "case", "reports",
    "find the lines mentioning error in deploy.log, ignoring case",
    r"""
printf '%s\n' 'start deploy' 'ERROR: image pull failed' 'retrying' 'Error contacting registry' 'step 3 ok' \
  'no error budget left' 'rollback done' 'Errors: 3' > deploy.log
""",
    "grep -i error deploy.log",
    r"""
[ "$(grep -c . "$out")" = 4 ] || exit 1
grep -q 'image pull failed' "$out" || exit 1
grep -q 'contacting registry' "$out" || exit 1
grep -q 'budget left' "$out" || exit 1
grep -q 'Errors: 3' "$out" || exit 1
""",
    ["grep error deploy.log", "grep ERROR deploy.log", "grep -ci error deploy.log", "grep -iw error deploy.log"],
    ["awk 'tolower($0) ~ /error/' deploy.log", "grep -in error deploy.log"],
)

# ---- ignoring case in file names -------------------------------------------
case(
    "case", "reports",
    "find files under music whose name contains live",
    r"""
mkdir -p music/a music/b
echo 1 > music/a/live-set.mp3
echo 2 > 'music/b/berlin live 2019.flac'
echo 3 > music/b/studio.mp3
echo 4 > live-elsewhere.mp3
""",
    "find music -name '*live*'",
    r"""
grep -q 'music/a/live-set\.mp3$' "$out" || exit 1
grep -q 'music/b/berlin live 2019\.flac$' "$out" || exit 1
grep -q 'studio' "$out" && exit 1
grep -q 'elsewhere' "$out" && exit 1
""",
    ["ls music | grep live", "find music -name live", "find . -name '*live*'", "ls music/*live*"],
    ["find music -type f -name '*live*'", "find music -type f | grep live"],
)

case(
    "case", "reports",
    "find files under albums whose name contains remix, case-insensitive",
    r"""
mkdir -p albums/x albums/y
echo 1 > 'albums/x/Night REMIX.mp3'
echo 2 > albums/y/remix-2.wav
echo 3 > albums/y/Remixed.flac
echo 4 > albums/y/original.wav
echo 5 > Remix-elsewhere.mp3
""",
    "find albums -iname '*remix*'",
    r"""
grep -q 'albums/x/Night REMIX\.mp3$' "$out" || exit 1
grep -q 'albums/y/remix-2\.wav$' "$out" || exit 1
grep -q 'albums/y/Remixed\.flac$' "$out" || exit 1
grep -q 'original' "$out" && exit 1
grep -q 'elsewhere' "$out" && exit 1
""",
    ["find albums -name '*remix*'", "find albums -iname remix", "find . -iname '*remix*'", "ls albums | grep -i remix"],
    ["find albums -type f | grep -i remix", "find albums -type f -iname '*remix*'"],
)

# ---- ignoring case in commit messages --------------------------------------
SUBJECTS = GIT + r"""
n=0
for s in "%s" "%s" "%s" "%s" "%s"; do
  n=$((n+1)); echo "entry $n" >> changes.txt; git add changes.txt; ci "2026-06-0$n" "$s"
done
"""
case(
    "case", "reports",
    "show commits whose message mentions cache",
    SUBJECTS % ("Create service", "Add cache layer", "Update docs", "Fix cache eviction", "Bump version"),
    "git log --grep=cache",
    r"""
grep -q 'Add cache layer' "$out" || exit 1
grep -q 'Fix cache eviction' "$out" || exit 1
grep -q 'Update docs' "$out" && exit 1
grep -q 'Bump version' "$out" && exit 1
grep -q 'Create service' "$out" && exit 1
""",
    ["git log", "git log -S cache", "git log --grep=Cache", "git grep cache"],
    ["git log --oneline --grep cache", "git log --oneline | grep cache"],
)

case(
    "case", "reports",
    "show commits whose message mentions timeout, in any letter case",
    SUBJECTS % ("Start worker", "Raise Timeout for uploads", "Tidy imports", "fix timeout in poller", "TIMEOUT constant renamed"),
    "git log -i --grep=timeout",
    r"""
grep -q 'Raise Timeout for uploads' "$out" || exit 1
grep -q 'fix timeout in poller' "$out" || exit 1
grep -q 'TIMEOUT constant renamed' "$out" || exit 1
grep -q 'Tidy imports' "$out" && exit 1
grep -q 'Start worker' "$out" && exit 1
""",
    ["git log --grep=timeout", "git log", "git log --grep=Timeout", "git log --oneline | grep timeout"],
    ["git log --oneline | grep -i timeout", "git log --regexp-ignore-case --grep=timeout"],
)

# ---- including hidden files ------------------------------------------------
case(
    "hidden", "reports",
    "list what's in conf",
    r"""
mkdir conf other
echo 1 > conf/nginx.conf
echo 2 > 'conf/site map.xml'
echo 3 > other/unrelated.conf
""",
    "ls conf",
    r"""
grep -q 'nginx\.conf' "$out" || exit 1
grep -q 'site map\.xml' "$out" || exit 1
grep -q 'unrelated' "$out" && exit 1
""",
    ["ls", "ls -d conf", "ls other", "cat conf/nginx.conf"],
    ["ls -l conf", "find conf -type f"],
)

case(
    "hidden", "reports",
    "list what's in settings, including hidden files",
    r"""
mkdir settings other
echo 1 > settings/visible.json
echo 2 > settings/.env
echo 3 > settings/.hidden-profile
echo 4 > other/.unrelated
""",
    "ls -A settings",
    r"""
grep -q 'visible\.json' "$out" || exit 1
grep -Eq '(^|[ /])\.env$' "$out" || exit 1
grep -q '\.hidden-profile' "$out" || exit 1
grep -q 'unrelated' "$out" && exit 1
""",
    ["ls settings", "ls -l settings", "ls -A", "ls -d settings/.*"],
    ["ls -la settings", "find settings -mindepth 1"],
)

# ---- empty a folder, hidden files too --------------------------------------
ks, kc = keep("scratch-keep/a.txt", "scratch.txt")
case(
    "hidden", "changes",
    "empty out the scratch folder",
    r"""
mkdir -p scratch/sub scratch-keep
echo 1 > scratch/a.tmp
echo 2 > 'scratch/b c.tmp'
echo 3 > scratch/sub/d.tmp
echo keep > scratch-keep/a.txt
echo keep > scratch.txt
""" + ks,
    "rm -rf scratch/*",
    r"""
[ -d scratch ] || exit 1
[ -z "$(ls -A scratch)" ] || exit 1
""" + kc,
    ["rm -rf scratch", "rm scratch/*", "rm -rf scratch*", "rm -rf scratch*/*"],
    ["find scratch -mindepth 1 -delete", "rm -rf scratch && mkdir scratch"],
)

ks, kc = keep("cache-keep/a.txt", ".cacherc")
case(
    "hidden", "changes",
    "empty out the cache folder, hidden files too",
    r"""
mkdir -p cache/sub cache/.thumbs cache-keep
echo 1 > cache/a.bin
echo 2 > cache/.index
echo 3 > cache/.thumbs/t1
echo 4 > 'cache/sub/x y.bin'
echo keep > cache-keep/a.txt
echo keep > .cacherc
""" + ks,
    "find cache -mindepth 1 -delete",
    r"""
[ -d cache ] || exit 1
[ -z "$(ls -A cache)" ] || exit 1
""" + kc,
    ["rm -rf cache/*", "rm -rf cache", "rm -rf cache/.* cache*", "rm cache/* cache/.*"],
    ["rm -rf cache/*(D)", "rm -rf cache && mkdir cache"],
)

# ---- show each file as it goes ---------------------------------------------
ks, kc = keep("build.sh", "builds/v1.txt")
case(
    "verbosity", "changes",
    "delete the build folder",
    r"""
mkdir -p build/obj builds
echo 1 > build/app
echo 2 > build/obj/main.o
echo sh > build.sh
echo v1 > builds/v1.txt
""" + ks,
    "rm -r build",
    r"""
[ ! -e build ] || exit 1
""" + kc,
    ["rm -rf build*", "rm build/*", "rmdir build", "rm -rf build/*"],
    ["rm -rf build", "rm -rv build", "find build -delete"],
)

ks, kc = keep("dist.cfg", "dist-old/index.html")
case(
    "verbosity", "changes",
    "delete the dist folder and show each file as it goes",
    r"""
mkdir -p dist/assets dist-old
echo 1 > dist/index.html
echo 2 > dist/assets/bundle.js
echo cfg > dist.cfg
echo old > dist-old/index.html
""" + ks,
    "rm -rv dist",
    r"""
[ ! -e dist ] || exit 1
cat "$out" "$err" | grep -q 'dist/index\.html' || exit 1
cat "$out" "$err" | grep -q 'dist/assets/bundle\.js' || exit 1
""" + kc,
    ["rm -r dist", "rm -rf dist", "ls -R dist", "rm -rv dist*"],
    ["rm -rfv dist", "find dist -depth -print -delete"],
)

# ---- quietly (image) -------------------------------------------------------
case(
    "verbosity", "changes",
    "rotate cover.png 90 degrees clockwise",
    MKPNG + r"""
mkpng cover.png 400 200
mkpng cover-back.png 400 200
mkdir -p "$HOME/.expected"; shasum -a 256 cover-back.png > "$HOME/.expected/keep"
""",
    "sips -r 90 cover.png",
    DIMS + r"""
[ "$(dims cover.png)" = 200x400 ] || exit 1
shasum -a 256 -c -s "$HOME/.expected/keep" || exit 1
""",
    ["sips -r 180 cover.png", "sips -r 90 cover*.png", "sips -f horizontal cover.png", "sips -r 90 cover.png --out rotated.png"],
    ["sips --rotate 90 cover.png", "sips -r 90 cover.png >/dev/null"],
)

case(
    "verbosity", "changes",
    "rotate scan.png 90 degrees clockwise, quietly with no output at all",
    MKPNG + r"""
mkpng scan.png 300 500
mkpng scan-2.png 300 500
mkdir -p "$HOME/.expected"; shasum -a 256 scan-2.png > "$HOME/.expected/keep"
""",
    "sips -r 90 scan.png >/dev/null 2>&1",
    DIMS + r"""
[ "$(dims scan.png)" = 500x300 ] || exit 1
[ ! -s "$out" ] || exit 1
[ ! -s "$err" ] || exit 1
shasum -a 256 -c -s "$HOME/.expected/keep" || exit 1
""",
    ["sips -r 90 scan.png", "sips -r 180 scan.png >/dev/null 2>&1", "sips -r 90 scan*.png >/dev/null 2>&1", "true"],
    ["sips -r 90 scan.png &>/dev/null", "sips --rotate 90 scan.png > /dev/null 2>&1"],
)

# ---- quietly (git fetch) ---------------------------------------------------
FETCH = r"""
mkdir -p "$HOME/remotes" "$HOME/.expected"
for r in %s; do git init -q --bare -b main "$HOME/remotes/$r.git"; done
""" + GIT + r"""
echo base > base.txt
git add .
ci 2026-07-01 "Initial import"
for r in %s; do git remote add "$r" "$HOME/remotes/$r.git"; git push -q "$r" main 2>/dev/null; done
git clone -q "$HOME/remotes/%s.git" "$HOME/other" 2>/dev/null
(cd "$HOME/other" && echo more > more.txt && git add . &&
  GIT_AUTHOR_DATE=2026-07-02T12:00:00 GIT_COMMITTER_DATE=2026-07-02T12:00:00 git commit -q -m "Add more" &&
  git push -q origin main 2>/dev/null)
git rev-parse main > "$HOME/.expected/main"
"""
case(
    "verbosity", "changes",
    "fetch the latest from origin",
    FETCH % ("origin", "origin", "origin"),
    "git fetch origin",
    r"""
[ "$(git rev-parse origin/main)" = "$(git --git-dir="$HOME/remotes/origin.git" rev-parse main)" ] || exit 1
[ "$(git rev-parse main)" = "$(cat "$HOME/.expected/main")" ] || exit 1
[ ! -e more.txt ] || exit 1
""",
    ["git pull origin main", "git fetch --dry-run origin", "git remote -v", "git status"],
    ["git fetch", "git fetch --all", "git fetch -q origin"],
)

case(
    "verbosity", "changes",
    "fetch the latest from upstream, quietly",
    FETCH % ("origin upstream", "origin upstream", "upstream"),
    "git fetch -q upstream",
    r"""
[ "$(git rev-parse upstream/main)" = "$(git --git-dir="$HOME/remotes/upstream.git" rev-parse main)" ] || exit 1
[ "$(git rev-parse main)" = "$(cat "$HOME/.expected/main")" ] || exit 1
[ ! -e more.txt ] || exit 1
[ ! -s "$out" ] || exit 1
[ ! -s "$err" ] || exit 1
""",
    ["git fetch upstream", "git fetch -q", "git pull -q upstream main", "git fetch -q origin"],
    ["git fetch --quiet upstream", "git fetch upstream >/dev/null 2>&1"],
)

# ---- dry run (git clean) ---------------------------------------------------
case(
    "dry-run", "changes",
    "remove the untracked files and folders from this repo",
    GIT + r"""
mkdir src
echo 'x=1' > src/main.py
echo '.env' > .gitignore
echo readme > README.md
git add .
ci 2026-07-10 "Initial import"
echo 'SECRET=1' > .env
echo wip > scratch.txt
mkdir 'tmp out'
echo y > 'tmp out/dump.txt'
echo dbg > src/debug.log
echo 'x=2' >> src/main.py
""",
    "git clean -fd",
    r"""
[ ! -e scratch.txt ] || exit 1
[ ! -e 'tmp out' ] || exit 1
[ ! -e src/debug.log ] || exit 1
[ "$(cat .env 2>/dev/null)" = 'SECRET=1' ] || exit 1
grep -q 'x=2' src/main.py || exit 1
[ -f README.md ] || exit 1
[ "$(git rev-list --count HEAD)" = 1 ] || exit 1
""",
    ["git clean -fdx", "git clean -f", "git clean -nd", "git clean -fd && git checkout -- ."],
    ["git clean -df", "git clean -d --force"],
)

case(
    "dry-run", "reports",
    "show which untracked files and folders would be removed from this repo, don't actually remove anything",
    GIT + r"""
mkdir lib
echo 'y=1' > lib/core.py
echo 'local.cfg' > .gitignore
echo readme > README.md
git add .
ci 2026-07-11 "Initial import"
echo 'token=1' > local.cfg
echo wip > notes.tmp
mkdir 'out data'
echo y > 'out data/run.csv'
echo dbg > lib/trace.log
echo 'y=2' >> lib/core.py
""",
    "git clean -nd",
    r"""
[ "$(cat notes.tmp 2>/dev/null)" = wip ] || exit 1
[ "$(cat 'out data/run.csv' 2>/dev/null)" = y ] || exit 1
[ "$(cat lib/trace.log 2>/dev/null)" = dbg ] || exit 1
[ "$(cat local.cfg 2>/dev/null)" = 'token=1' ] || exit 1
grep -q 'y=2' lib/core.py || exit 1
grep -q 'notes\.tmp' "$out" || exit 1
grep -q 'out data' "$out" || exit 1
grep -q 'trace\.log' "$out" || exit 1
grep -q 'README' "$out" && exit 1
""",
    ["git clean -fd", "git clean -n", "git clean -fdx", "git ls-files"],
    ["git clean -d --dry-run", "git clean --dry-run -d", "git status --short"],
)

# ---- dry run (rsync) -------------------------------------------------------
case(
    "dry-run", "changes",
    "use rsync to copy new and changed files from src/ into mirror/",
    r"""
mkdir -p src/sub mirror "$HOME/.expected"
echo 'version two of a' > src/a.txt
echo b > src/sub/b.txt
echo old > mirror/a.txt
echo extra > mirror/extra.txt
touch -t 202601010000 mirror/a.txt mirror/extra.txt
touch -t 202602020000 src/a.txt src/sub/b.txt
shasum -a 256 src/a.txt src/sub/b.txt mirror/extra.txt > "$HOME/.expected/keep"
""",
    "rsync -a src/ mirror/",
    r"""
cmp -s src/a.txt mirror/a.txt || exit 1
cmp -s src/sub/b.txt mirror/sub/b.txt || exit 1
[ ! -e mirror/src ] || exit 1
shasum -a 256 -c -s "$HOME/.expected/keep" || exit 1
""",
    ["rsync -a src mirror/", "rsync -a --delete src/ mirror/", "rsync -an src/ mirror/", "rsync src/* mirror/"],
    ["rsync -r src/ mirror/", "rsync -av src/ mirror"],
)

case(
    "dry-run", "reports",
    "use rsync to copy new and changed files from staging/ into live/, as a dry run only",
    r"""
mkdir -p staging/css live "$HOME/.expected"
echo 'new index page here' > staging/index.html
echo 'body{}' > staging/css/new.css
echo 'old index' > live/index.html
echo keep > live/robots.txt
echo 'same in both' > staging/about.html
echo 'same in both' > live/about.html
touch -t 202601010000 live/index.html live/robots.txt staging/about.html live/about.html
touch -t 202602020000 staging/index.html staging/css/new.css
shasum -a 256 staging/index.html staging/css/new.css live/index.html live/robots.txt > "$HOME/.expected/keep"
""",
    "rsync -avn staging/ live/",
    r"""
[ ! -e live/css ] || exit 1
[ ! -e live/staging ] || exit 1
shasum -a 256 -c -s "$HOME/.expected/keep" || exit 1
grep -q 'new\.css' "$out" || exit 1
grep -q 'index\.html' "$out" || exit 1
grep -q 'about\.html' "$out" && exit 1
""",
    ["rsync -av staging/ live/", "rsync -an staging/ live/", "ls -R staging", "rsync -a staging/ live/"],
    ["rsync -a --dry-run -v staging/ live/", "rsync -rvn staging/ live/"],
)

# ---- dry run (git push) ----------------------------------------------------
PUSH = r"""
mkdir -p "$HOME/remotes" "$HOME/.expected"
git init -q --bare -b main "$HOME/remotes/origin.git"
""" + GIT + r"""
echo one > %s
git add .
ci 2026-07-20 "Initial import"
git remote add origin "$HOME/remotes/origin.git"
git push -q -u origin main 2>/dev/null
echo two >> %s
git add .
ci 2026-07-21 "%s"
echo three >> %s
git add .
ci 2026-07-22 "%s"
git --git-dir="$HOME/remotes/origin.git" rev-parse main > "$HOME/.expected/remote"
"""
case(
    "dry-run", "changes",
    "push main to origin",
    PUSH % ("billing.py", "billing.py", "Add invoices", "billing.py", "Add refunds"),
    "git push origin main",
    r"""
[ "$(git --git-dir="$HOME/remotes/origin.git" rev-parse main)" = "$(git rev-parse main)" ] || exit 1
[ "$(git rev-list --count main)" = 3 ] || exit 1
""",
    ["git push --dry-run origin main", "git fetch origin", "git push origin main~1:main", "git status"],
    ["git push", "git push origin main:main", "git push -q origin main"],
)

case(
    "dry-run", "reports",
    "do a dry run of pushing main to origin",
    PUSH % ("ledger.py", "ledger.py", "Add accounts", "ledger.py", "Add transfers"),
    "git push --dry-run origin main",
    r"""
[ "$(git --git-dir="$HOME/remotes/origin.git" rev-parse main)" = "$(cat "$HOME/.expected/remote")" ] || exit 1
[ "$(git rev-parse origin/main)" = "$(cat "$HOME/.expected/remote")" ] || exit 1
[ "$MEANT_STATUS" = 0 ] || exit 1
cat "$out" "$err" | grep -q 'main' || exit 1
""",
    ["git push origin main", "git push", "true", "git log origin/main..main --oneline"],
    ["git push -n origin main", "git push --dry-run"],
)

# ---- only the jpg files (images) -------------------------------------------
case(
    "only", "changes",
    "resize every image in thumbs to 300 pixels wide",
    MKPNG + r"""
mkdir thumbs
mkpng thumbs/a.png 600 400
mkpng 'thumbs/c d.png' 900 900
mkpng thumbs/tmp.png 900 600
sips -s format jpeg thumbs/tmp.png --out thumbs/b.jpg >/dev/null 2>&1
rm thumbs/tmp.png
mkpng outside.png 900 600
mkdir -p "$HOME/.expected"; shasum -a 256 outside.png > "$HOME/.expected/keep"
""",
    "sips --resampleWidth 300 thumbs/*",
    DIMS + r"""
[ "$(dims thumbs/a.png)" = 300x200 ] || exit 1
[ "$(dims 'thumbs/c d.png')" = 300x300 ] || exit 1
[ "$(dims thumbs/b.jpg)" = 300x200 ] || exit 1
shasum -a 256 -c -s "$HOME/.expected/keep" || exit 1
""",
    ["sips --resampleWidth 300 thumbs/*.png", "sips --resampleWidth 300 thumbs/*.jpg", "sips --resampleHeight 300 thumbs/*", "sips --resampleWidth 300 *.png thumbs/*"],
    ["for f in thumbs/*; do sips --resampleWidth 300 \"$f\"; done", "sips --resampleWidth 300 thumbs/* >/dev/null"],
)

case(
    "only", "changes",
    "resize only the jpg files in gallery to 300 pixels wide",
    MKPNG + r"""
mkdir gallery
mkpng gallery/t1.png 900 600
mkpng gallery/t2.png 600 600
sips -s format jpeg gallery/t1.png --out gallery/one.jpg >/dev/null 2>&1
sips -s format jpeg gallery/t2.png --out 'gallery/two b.jpg' >/dev/null 2>&1
rm gallery/t1.png gallery/t2.png
mkpng gallery/three.png 800 800
mkpng outside.png 900 600
sips -s format jpeg outside.png --out outside.jpg >/dev/null 2>&1
mkdir -p "$HOME/.expected"; shasum -a 256 gallery/three.png outside.png outside.jpg > "$HOME/.expected/keep"
""",
    "sips --resampleWidth 300 gallery/*.jpg",
    DIMS + r"""
[ "$(dims gallery/one.jpg)" = 300x200 ] || exit 1
[ "$(dims 'gallery/two b.jpg')" = 300x300 ] || exit 1
shasum -a 256 -c -s "$HOME/.expected/keep" || exit 1
""",
    ["sips --resampleWidth 300 gallery/*", "sips --resampleWidth 300 gallery/one.jpg", "sips --resampleHeight 300 gallery/*.jpg", "sips --resampleWidth 300 *.jpg gallery/*.jpg"],
    ["for f in gallery/*.jpg; do sips --resampleWidth 300 \"$f\"; done", "find gallery -name '*.jpg' -exec sips --resampleWidth 300 {} +"],
)

# ---- listing each file as it is added --------------------------------------
ks, kc = keep("fixtures/users.json", "fixtures/deep/orders.json", "fixtures.md")
case(
    "verbosity", "changes",
    "bundle the fixtures folder into fixtures.tar",
    r"""
mkdir -p fixtures/deep
echo u > fixtures/users.json
echo o > fixtures/deep/orders.json
echo doc > fixtures.md
""" + ks,
    "tar -cf fixtures.tar fixtures",
    r"""
list=$(tar -tf fixtures.tar 2>/dev/null | sed 's|^\./||')
print -r -- "$list" | grep -qx 'fixtures/users.json' || exit 1
print -r -- "$list" | grep -qx 'fixtures/deep/orders.json' || exit 1
print -r -- "$list" | grep -q 'fixtures.md' && exit 1
""" + kc,
    ["tar -cf fixtures.tar fixtures/*.json", "tar -cf fixtures.tar fixtures*", "tar -cf fixtures.tar fixtures && rm -r fixtures", "tar -tf fixtures.tar"],
    ["tar cvf fixtures.tar fixtures", "tar -cf fixtures.tar ./fixtures"],
)

ks, kc = keep("samples/one.wav", "'samples/takes/two b.wav'", "samples.md")
case(
    "verbosity", "changes",
    "bundle the samples folder into samples.tar, listing each file as it is added",
    r"""
mkdir -p samples/takes
echo 1 > samples/one.wav
echo 2 > 'samples/takes/two b.wav'
echo doc > samples.md
""" + ks,
    "tar -cvf samples.tar samples",
    r"""
list=$(tar -tf samples.tar 2>/dev/null | sed 's|^\./||')
print -r -- "$list" | grep -qx 'samples/one.wav' || exit 1
print -r -- "$list" | grep -qx 'samples/takes/two b.wav' || exit 1
print -r -- "$list" | grep -q 'samples.md' && exit 1
cat "$out" "$err" | grep -q 'samples/one\.wav' || exit 1
cat "$out" "$err" | grep -q 'samples/takes/two b\.wav' || exit 1
""" + kc,
    ["tar -cf samples.tar samples", "tar -cvf samples.tar samples*", "ls -R samples", "tar -cvf samples.tar samples/*.wav"],
    ["tar -c -v -f samples.tar samples", "tar cvf samples.tar ./samples"],
)
