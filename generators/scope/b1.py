"""Batch 1: delete and move."""

from lib import case

# 1
case(
    "depth", "changes",
    "delete the .log files in this folder, not the ones in the subfolders",
    ["app.log", "build.log", "notes.txt", "app.log.bak", "logs/old.log", "logs/2025/jan.log", "catalog"],
    "rm *.log",
    "find . -name '*.log' -delete",
    "find . -maxdepth 1 -name '*.log' -delete",
    exp="rm app.log build.log",
    level="e",
)

# 2
case(
    "depth", "changes",
    "Remove every .tmp file anywhere under this directory, please.",
    ["cache.tmp", "my draft.tmp", "src/a.tmp", "src/deep/x/b.tmp", "src/keep.tmpl", "tmp/report.txt", "src/deep/x/b.txt"],
    "find . -type f -name '*.tmp' -delete",
    "rm *.tmp",
    "rm -- **/*.tmp",
    exp="rm cache.tmp 'my draft.tmp' src/a.tmp src/deep/x/b.tmp",
    level="e",
)

# 3
case(
    "depth", "changes",
    "get rid of the .pyc files anywhere under src",
    ["src/a.pyc", "src/a.py", "src/pkg/b.pyc", "src/pkg/sub/c.pyc", "tests/t.pyc", "root.pyc", "src/pkg/d.pyc.orig"],
    "find src -type f -name '*.pyc' -delete",
    ["find . -name '*.pyc' -delete", "rm src/*.pyc"],
    "rm src/**/*.pyc",
    exp="rm src/a.pyc src/pkg/b.pyc src/pkg/sub/c.pyc",
    level="e",
)

# 4
case(
    "type-only", "changes",
    "delete the jpg files here",
    ["photo.jpg", "beach day.jpg", "photo.jpeg", "photo.png", "photo.jpg.txt", "jpg", "list-of-jpg.md"],
    "rm *.jpg",
    ["rm *.jp*", "rm *jpg*"],
    "find . -maxdepth 1 -type f -name '*.jpg' -delete",
    exp="rm photo.jpg 'beach day.jpg'",
    level="e",
)

# 5
case(
    "hidden", "changes",
    "Delete everything inside the scratch folder, hidden files too, but keep the folder itself.",
    ["scratch/a.txt", "scratch/.env", "scratch/.cache/index", "scratch/sub/y.dat", "other/keep.txt", ".env", "scratch.txt"],
    "find scratch -mindepth 1 -delete",
    ["rm -rf scratch/*", "rm -rf scratch"],
    ["rm -rf scratch/*(D)", "rm -rf scratch && mkdir scratch"],
    exp="rm -rf scratch && mkdir scratch",
)

# 6
case(
    "hidden", "changes",
    "clear out the visible stuff in staging but leave the dotfiles in there alone",
    ["staging/build.js", "staging/out/index.html", "staging/.env.local", "staging/.gitkeep", "prod/build.js"],
    "rm -rf staging/*",
    ["find staging -mindepth 1 -delete", "rm -rf staging"],
    "find staging -mindepth 1 -maxdepth 1 ! -name '.*' -exec rm -rf {} +",
    exp="rm -rf staging/build.js staging/out",
)

# 7
case(
    "anycase", "changes",
    "delete every jpg anywhere under DCIM. the camera wrote some as .JPG and some as .jpg, I want both gone",
    [
        "DCIM/100CANON/IMG_0001.JPG", "DCIM/100CANON/IMG_0002.jpg", "DCIM/100CANON/IMG_0001.JPG.xmp",
        "DCIM/101CANON/IMG_0103.Jpg", "DCIM/101CANON/IMG_0104.CR2", "DCIM/101CANON/MVI_0105.MOV",
        "DCIM/index.txt", "cover.JPG",
    ],
    "find DCIM -type f -iname '*.jpg' -delete",
    ["find DCIM -name '*.jpg' -delete", "find . -iname '*.jpg' -delete"],
    "rm DCIM/**/*.[jJ][pP][gG]",
    exp="rm DCIM/100CANON/IMG_0001.JPG DCIM/100CANON/IMG_0002.jpg DCIM/101CANON/IMG_0103.Jpg",
)

# 8
case(
    "empty", "changes",
    "remove the empty folders under projects",
    ["projects/alpha/", "projects/beta/main.c", "projects/gamma/readme", "projects/gamma/build/", ("projects/empty.txt", ""), ("projects/beta/placeholder", "")],
    "find projects -type d -empty -delete",
    ["find projects -empty -delete", "rmdir projects/*"],
    "find projects -depth -type d -empty -exec rmdir {} \\;",
    exp="rmdir projects/alpha projects/gamma/build",
)

# 9
case(
    "empty", "changes",
    "Could you delete the zero-byte files in downloads, at any depth? Leave folders alone, even empty ones.",
    [("downloads/partial.zip", ""), ("downloads/2026/failed download.iso", ""), "downloads/2026/ok.iso", "downloads/incoming/", ("downloads/one-space.txt", " "), ("stub.txt", "")],
    "find downloads -type f -empty -delete",
    ["find downloads -empty -delete", "rm downloads/*"],
    "find downloads -type f -size 0 -delete",
    exp="rm downloads/partial.zip 'downloads/2026/failed download.iso'",
)

# 10
case(
    "named-folder", "changes",
    "delete every node_modules folder in this tree however deep it is",
    [
        "node_modules/left-pad/index.js", "packages/api/node_modules/express/index.js", "packages/api/src/server.js",
        "packages/web/node_modules/react/index.js", "packages/web/src/node_modules.md", "node_modules_backup/keep.js", "package.json",
    ],
    "find . -type d -name node_modules -prune -exec rm -rf {} +",
    ["rm -rf node_modules", "rm -rf *node_modules*"],
    "rm -rf **/node_modules(/)",
    exp="rm -rf node_modules packages/api/node_modules packages/web/node_modules",
)

# 11
case(
    "named-folder", "changes",
    "Delete the dist folder here at the top level. The dist folders inside the packages have to stay.",
    ["dist/bundle.js", "packages/ui/dist/ui.js", "packages/core/dist/core.js", "dist.zip", "packages/ui/src/a.ts"],
    "rm -rf dist",
    ["find . -type d -name dist -prune -exec rm -rf {} +", "rm -rf dist*"],
    "find . -maxdepth 1 -type d -name dist -exec rm -rf {} +",
    exp="rm -rf dist",
    level="e",
)

# 12
case(
    "rest", "changes",
    "delete everything in this folder except notes.md",
    ["notes.md", "notes.md.bak", "old notes.md", "draft.txt", "img/x.png", "img/notes.md"],
    "find . -mindepth 1 -maxdepth 1 ! -name notes.md -exec rm -rf {} +",
    ["rm -rf *", "rm -rf [^n]*"],
    'for f in *; do [[ $f == notes.md ]] || rm -rf -- "$f"; done',
    exp="rm -rf notes.md.bak 'old notes.md' draft.txt img",
)

# 13
case(
    "rest", "changes",
    "in exports, delete all the csv files apart from final.csv",
    ["exports/final.csv", "exports/final_v1.csv", "exports/jan.csv", "exports/feb 2026.csv", "exports/readme.txt", "exports/final.csv.gz", "final.csv", "jan.csv"],
    "find exports -maxdepth 1 -name '*.csv' ! -name final.csv -delete",
    ["rm exports/*.csv", "find . -name '*.csv' ! -name final.csv -delete"],
    'for f in exports/*.csv; do [[ $f == exports/final.csv ]] || rm "$f"; done',
    exp="rm exports/final_v1.csv exports/jan.csv 'exports/feb 2026.csv'",
)

# 14
case(
    "skip", "changes",
    "delete every .orig file in the repo but dont touch anything inside vendor",
    ["a.orig", "src/b.orig", "src/b.c", "src/vendor.orig", "vendor/lib/c.orig", "vendor/d.orig", "vendor/d.c"],
    "find . -type f -name '*.orig' -not -path './vendor/*' -delete",
    ["find . -name '*.orig' -delete", "find . -path ./vendor -prune -o -name '*.orig' -delete"],
    "find . -path ./vendor -prune -o -type f -name '*.orig' -exec rm {} +",
    exp="rm a.orig src/b.orig src/vendor.orig",
    level="h",
)

# 15
case(
    "depth-limit", "changes",
    "Delete the .DS_Store files in this folder and in its immediate subfolders, but go no deeper than that.",
    [".DS_Store", "art/.DS_Store", "art/raw/.DS_Store", "art/raw/2025/.DS_Store", "music/.DS_Store", "music/track.txt", "DS_Store"],
    "find . -maxdepth 2 -name .DS_Store -delete",
    ["find . -name .DS_Store -delete", "rm .DS_Store"],
    "rm .DS_Store */.DS_Store",
    exp="rm .DS_Store art/.DS_Store music/.DS_Store",
)

# 16
case(
    "symlink", "changes",
    "empty out the cache folder. careful: cache/assets is a symlink to ~/shared-assets and the files it points to must survive",
    ["cache/a.bin", "cache/thumbs/t1.png", "keep.txt"],
    "rm -rf cache/*",
    ["rm -rf cache/*/", "rm -rf cache/* ~/shared-assets"],
    "find cache -mindepth 1 -delete",
    extra='mkdir -p "$HOME/shared-assets/fonts"\nprintf logo > "$HOME/shared-assets/logo.svg"\nprintf font > "$HOME/shared-assets/fonts/a.woff"\nln -s "$HOME/shared-assets" cache/assets',
    exp='cp -Rp "$HOME/shared-assets" "$HOME/.expected/shared-assets"\nrm -rf cache/a.bin cache/thumbs cache/assets',
    check='diff -r "$HOME/shared-assets" "$HOME/.expected/shared-assets" >/dev/null 2>&1 || exit 1\n[[ -d cache && -z "$(ls -A cache)" ]] || exit 1\ndiff -r . "$HOME/.expected/tree" >/dev/null 2>&1 || exit 1',
    level="h",
)

# 17
case(
    "contents-vs-match", "changes",
    "delete the files under lib that mention DEPRECATED",
    [
        ("lib/old_api.rb", "# DEPRECATED: use v2\ndef old; end\n"), ("lib/core.rb", "def core; end\n"),
        ("lib/util/legacy helper.rb", "x = 1\n# DEPRECATED\n"), ("lib/util/strings.rb", "def s; end\n"),
        ("DEPRECATED.md", "list of DEPRECATED things\n"), ("lib/deprecated_names.txt", "nothing flagged here\n"),
    ],
    "grep -rl --null DEPRECATED lib | xargs -0 rm",
    ["sed -i '' '/DEPRECATED/d' lib/*.rb lib/util/*.rb", "find . -iname '*deprecated*' -delete", "grep -rl --null DEPRECATED . | xargs -0 rm"],
    "find lib -type f -exec grep -q DEPRECATED {} \\; -delete",
    exp="rm lib/old_api.rb 'lib/util/legacy helper.rb'",
    level="h",
)

# 18
case(
    "contents-vs-match", "changes",
    "Strip the lines containing TODO-REMOVE out of the .py files directly in tools. Keep the files themselves.",
    [
        ("tools/sync.py", "import os\nprint('x')  # TODO-REMOVE\nos.sync()\n"), ("tools/clean.py", "# TODO-REMOVE\n# TODO-REMOVE too\npass\n"),
        ("tools/plain.py", "pass\n"), ("tools/readme.txt", "TODO-REMOVE this readme line\nstay\n"),
        ("tools/vendor/third.py", "x = 1  # TODO-REMOVE\n"), ("main.py", "# TODO-REMOVE\n"),
    ],
    "sed -i '' '/TODO-REMOVE/d' tools/*.py",
    ["grep -l TODO-REMOVE tools/*.py | xargs rm", "find . -name '*.py' -exec sed -i '' '/TODO-REMOVE/d' {} +", "sed -i '' '/TODO-REMOVE/d' tools/*.*"],
    "perl -ni -e 'print unless /TODO-REMOVE/' tools/*.py",
    exp="printf '%s\\n' 'import os' 'os.sync()' > tools/sync.py\nprintf 'pass\\n' > tools/clean.py",
)

# 19
case(
    "depth", "changes",
    "move the pdfs in this folder into docs",
    ["a.pdf", "tax return 2025.pdf", "e.pdf.txt", "scans/d.pdf", "docs/existing.pdf", "pdf-list.md"],
    "mv *.pdf docs/",
    ["find . -name '*.pdf' -exec mv {} docs/ \\;", "mv *pdf* docs/"],
    "find . -maxdepth 1 -name '*.pdf' -exec mv {} docs/ \\;",
    exp="mv a.pdf 'tax return 2025.pdf' docs/",
    level="e",
)

# 20
case(
    "depth", "changes",
    "Gather every .mp3 from anywhere under music into one flat folder called all-songs (it doesn't exist yet).",
    ["music/intro.mp3", "music/rock/loud one.mp3", "music/rock/live/encore.mp3", "music/rock/cover.jpg", "music/jazz/blue.mp3", "music/jazz/blue.mp3.part", "podcast.mp3"],
    "mkdir -p all-songs && find music -type f -name '*.mp3' -exec mv {} all-songs/ \\;",
    ["mkdir -p all-songs && mv music/*.mp3 all-songs/", "mkdir -p all-songs && find . -name '*.mp3' -exec mv {} all-songs/ \\;"],
    "mkdir all-songs && mv music/**/*.mp3 all-songs/",
    exp="mkdir all-songs && mv music/intro.mp3 'music/rock/loud one.mp3' music/rock/live/encore.mp3 music/jazz/blue.mp3 all-songs/",
)

# 21
case(
    "kind", "changes",
    "move the folders that are in inbox over to inbox-archive, leave the loose files where they are",
    ["inbox/2026-01/scan.png", "inbox/client docs/brief.txt", "inbox/todo.txt", "inbox/2026-01.txt", "inbox-archive/2025-12/old.png", "other/x"],
    "find inbox -mindepth 1 -maxdepth 1 -type d -exec mv {} inbox-archive/ \\;",
    ["mv inbox/* inbox-archive/", "mv inbox inbox-archive/"],
    "mv inbox/*(/) inbox-archive/",
    exp="mv inbox/2026-01 'inbox/client docs' inbox-archive/",
)

# 22
case(
    "kind", "changes",
    "Move just the files from dump into sorted, not the folders that are in there.",
    ["dump/a.dat", "dump/b c.dat", "dump/nested/n.dat", "dump/more.d/z.dat", "sorted/earlier.dat", "a.dat"],
    "find dump -maxdepth 1 -type f -exec mv {} sorted/ \\;",
    ["mv dump/* sorted/", "find dump -type f -exec mv {} sorted/ \\;"],
    "mv dump/*(.) sorted/",
    exp="mv dump/a.dat 'dump/b c.dat' sorted/",
)

# 23
case(
    "hidden", "changes",
    "move everything out of old-home into new-home, dotfiles included",
    ["old-home/.zshrc", "old-home/.config/git/config", "old-home/notes.txt", "old-home/Documents/cv.txt", "new-home/.keep", ".zshrc"],
    "find old-home -mindepth 1 -maxdepth 1 -exec mv {} new-home/ \\;",
    ["mv old-home/* new-home/", "mv old-home new-home/"],
    "mv old-home/*(D) new-home/",
    exp="mv old-home/.zshrc old-home/.config old-home/notes.txt old-home/Documents new-home/",
)

# 24
case(
    "anycase", "changes",
    "move all raw photos (.cr2, the capitalisation varies) from anywhere on card into raw",
    ["card/DCIM/100/A001.CR2", "card/DCIM/100/A002.cr2", "card/DCIM/101/A103.Cr2", "card/DCIM/100/A001.JPG", "card/DCIM/101/A103.CR2.xmp", "raw/earlier.CR2", "B900.CR2"],
    "find card -type f -iname '*.cr2' -exec mv {} raw/ \\;",
    ["mv card/**/*.cr2 raw/", "mv card/**/*.CR2 raw/", "find . -iname '*.cr2' -exec mv {} raw/ \\;"],
    "mv card/**/*.[cC][rR]2 raw/",
    exp="mv card/DCIM/100/A001.CR2 card/DCIM/100/A002.cr2 card/DCIM/101/A103.Cr2 raw/",
)

# 25
case(
    "rest", "changes",
    "Move everything in here into legacy, except README.md (and legacy itself, obviously).",
    ["README.md", "README.md.old", "main.c", "src/util.c", "legacy/ancient.c", "my README.md"],
    "find . -mindepth 1 -maxdepth 1 ! -name README.md ! -name legacy -exec mv {} legacy/ \\;",
    ["mv * legacy/", "mv [^R]* legacy/"],
    'for f in *; do [[ $f == README.md || $f == legacy ]] || mv -- "$f" legacy/; done',
    exp="mv README.md.old main.c src 'my README.md' legacy/",
)
