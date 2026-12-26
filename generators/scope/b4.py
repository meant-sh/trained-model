"""Batch 4: sizes, archives, git add."""

from lib import GITENV, TREE, big, case, has, lacks, mib, size, staged, tarred, zipped


def bigs(*pairs):
    return "\n".join(big(path, n) for path, n in pairs)


# 79
case(
    "hidden", "reports",
    "how big is the media folder in total, with everything in it",
    [],
    "du -sh media",
    ["du -ch media/* | tail -1", "du -sh .", "du -sh media/*"],
    ["du -sk media", "du -sh media/"],
    extra=bigs(("media/a.mov", 2), ("media/sub/b.mov", 1), ("media/.thumbs", 2), ("other/big.bin", 2)),
    check=size(mib(5)),
    level="e",
)

# 80
case(
    "type-only", "reports",
    "Total size of the .mov files directly in clips? Just the movs, there are other big files in there.",
    [],
    "du -ch clips/*.mov | tail -1",
    ["du -sh clips", "du -ch clips/**/*.mov | tail -1", "du -ch clips/* | tail -1"],
    "find clips -maxdepth 1 -name '*.mov' -exec du -ck {} + | tail -1",
    extra=bigs(("clips/a.mov", 1), ("clips/b c.mov", 2), ("clips/raw.mxf", 3), ("clips/proxy/d.mov", 1)),
    check=size(mib(3)),
)

# 81
case(
    "depth-limit", "reports",
    "show the size of each folder directly inside projects, one line per folder, nothing deeper than that",
    [],
    "du -sh projects/*/",
    ["du -h projects", "du -sh projects", "du -sh projects/*/*"],
    "du -h -d 1 projects",
    extra=bigs(("projects/alpha/x.bin", 2), ("projects/alpha/deep/y.bin", 1), ("projects/beta/z.bin", 1), ("projects/gamma/w.bin", 5)),
    check=has("alpha", "beta", "gamma") + "\n" + lacks("deep", "x.bin") + "\n"
    f"grep alpha \"$MEANT_STDOUT\" | grep -Eq '(^|[^0-9.])({mib(3)})([^0-9.]|$)' || exit 1\n"
    f"grep gamma \"$MEANT_STDOUT\" | grep -Eq '(^|[^0-9.])({mib(5)})([^0-9.]|$)' || exit 1\n" + TREE,
)

# 82
case(
    "depth", "reports",
    "How much space do all the .log files under var take together, at any depth?",
    [],
    "find var -type f -name '*.log' -exec du -ch {} + | tail -1",
    ["du -ch var/*.log | tail -1", "du -sh var", "find . -name '*.log' -exec du -ch {} + | tail -1"],
    "du -ch var/**/*.log | tail -1",
    extra=bigs(("var/log/a.log", 1), ("var/log/app/b c.log", 2), ("var/c.log", 2), ("var/log/app/core.dump", 4), ("tmp/d.log", 1)),
    check=size(mib(5)),
)

# 83
case(
    "skip", "reports",
    "size of the repo folder not counting its .git directory",
    [],
    "du -sh -I .git repo",
    ["du -sh repo", "du -sh repo/*", "du -sh repo/.git"],
    "find repo -path repo/.git -prune -o -type f -print0 | xargs -0 du -ch | tail -1",
    extra=bigs(("repo/src/a.bin", 2), ("repo/assets/b.bin", 1), ("repo/.git/objects/pack/p.pack", 4)),
    check=size(mib(3)),
    level="h",
)

FIRST = "grep -v '^total' \"$MEANT_STDOUT\" | grep -v '^$' | head -1 | grep -qF -- "

# 84
case(
    "depth", "reports",
    "which is the largest file directly in downloads? ignore whatever is in its subfolders",
    [],
    "ls -S downloads | head -1",
    ["find downloads -type f -exec ls -S {} + | head -1", "ls downloads | head -1", "ls -S downloads/old | head -1"],
    "find downloads -maxdepth 1 -type f -exec stat -f '%z %N' {} + | sort -rn | head -1",
    extra=bigs(("downloads/small.iso", 1), ("downloads/movie night.mkv", 3), ("downloads/old/huge.img", 5), ("downloads/mid.zip", 2)),
    check=FIRST + "'movie night.mkv' || exit 1\n" + TREE,
)

# 85
case(
    "depth", "reports",
    "What's the largest file anywhere under archive, at any depth?",
    [],
    "find archive -type f -exec ls -S {} + | head -1",
    ["ls -S archive | head -1", "find . -type f -exec ls -S {} + | head -1", "ls -S archive/*/ | head -1"],
    "find archive -type f -exec stat -f '%z %N' {} + | sort -rn | head -1",
    extra=bigs(("archive/a.tar", 2), ("archive/2024/b.tar", 4), ("archive/2024/q1/c d.tar", 6), ("archive/top.tar", 3), ("big.tar", 7)),
    check=FIRST + "'c d.tar' || exit 1\n" + TREE,
)

# 86
case(
    "depth", "changes",
    "zip up the .csv files in this folder into data.zip. not the ones in old/",
    ["a.csv", "q1 sales.csv", "old/b.csv", "notes.txt", "c.csv.bak"],
    "zip data.zip *.csv",
    ["zip -r data.zip . -i '*.csv'", "zip data.zip *", "zip -r data.zip ."],
    "find . -maxdepth 1 -name '*.csv' -exec zip data.zip {} +",
    check=zipped("data.zip", "a.csv", "q1 sales.csv"),
    level="e",
)

# 87
case(
    "depth", "changes",
    "Put every .tex file from thesis and all its chapter subfolders into tex-sources.zip, keeping the paths.",
    ["thesis/main.tex", "thesis/ch1/intro.tex", "thesis/ch2/results v2.tex", "thesis/ch2/fig.pdf", "thesis/main.aux", "thesis/main.tex.bak", "notes.tex"],
    "zip -r tex-sources.zip thesis -i '*.tex'",
    ["zip tex-sources.zip thesis/*.tex", "zip -r tex-sources.zip thesis", "zip -r tex-sources.zip . -i '*.tex'"],
    "find thesis -name '*.tex' -exec zip tex-sources.zip {} +",
    check=zipped("tex-sources.zip", "thesis/main.tex", "thesis/ch1/intro.tex", "thesis/ch2/results v2.tex"),
)

# 88
case(
    "skip", "changes",
    "zip the webapp folder as webapp.zip without its node_modules and without its .git",
    ["webapp/index.js", "webapp/.env", "webapp/.gitignore", "webapp/src/a.js", "webapp/node_modules/m/i.js", "webapp/.git/HEAD", "other/x.js"],
    "zip -r webapp.zip webapp -x 'webapp/node_modules/*' 'webapp/.git/*'",
    ["zip -r webapp.zip webapp", "zip -r webapp.zip webapp -x '*node_modules*' '*.git*'", "zip -r webapp.zip webapp -x 'webapp/node_modules/*'", "zip -r webapp.zip webapp/*"],
    "zip -r webapp.zip webapp -x '*/node_modules/*' -x '*/.git/*'",
    check=zipped("webapp.zip", "webapp/index.js", "webapp/.env", "webapp/.gitignore", "webapp/src/a.js"),
    level="h",
)

# 89
case(
    "hidden", "changes",
    "Zip everything in dotfiles-src into bundle.zip, and that includes the hidden files.",
    ["dotfiles-src/.zshrc", "dotfiles-src/.vimrc", "dotfiles-src/.config/nvim/init.lua", "dotfiles-src/readme.txt", ".zshrc"],
    "zip -r bundle.zip dotfiles-src",
    ["cd dotfiles-src && zip -r ../bundle.zip *", "zip bundle.zip dotfiles-src/*", "zip -r bundle.zip ."],
    "cd dotfiles-src && zip -r ../bundle.zip .",
    check=zipped("bundle.zip", ".zshrc", ".vimrc", ".config/nvim/init.lua", "readme.txt", strip="dotfiles-src/"),
    level="e",
)

# 90
case(
    "hidden", "changes",
    "make pub.zip from the handout folder but with no hidden files in it (.DS_Store and the ._ ones)",
    ["handout/slides.pdf", "handout/.DS_Store", "handout/week1/notes.txt", "handout/week1/.DS_Store", "handout/week1/._notes.txt", "handout/week 2/lab.txt"],
    "zip -r pub.zip handout -x '*/.*'",
    ["zip -r pub.zip handout", "zip -r pub.zip handout -x '*.DS_Store'", "zip pub.zip handout/*"],
    "find handout -type f -not -name '.*' -exec zip pub.zip {} +",
    check=zipped("pub.zip", "handout/slides.pdf", "handout/week1/notes.txt", "handout/week 2/lab.txt"),
)

# 91
case(
    "skip", "changes",
    "tar and gzip the site folder into site.tgz, leaving out the cache directory that is inside it",
    ["site/index.html", "site/cache/a.tmp", "site/cache/deep/b.tmp", "site/cache.html", "site/img/logo.png", "site/img/cache-buster.js"],
    "tar -czf site.tgz --exclude 'site/cache' site",
    ["tar -czf site.tgz site", "tar -czf site.tgz --exclude '*cache*' site", "tar -czf site.tgz site/*.html"],
    "find site -path site/cache -prune -o -type f -print | tar -czf site.tgz -T -",
    check=tarred("site.tgz", "site/index.html", "site/cache.html", "site/img/logo.png", "site/img/cache-buster.js"),
    level="h",
)

# 92
case(
    "rest", "changes",
    "zip all the pdfs in handouts into handouts.zip, except draft.pdf",
    ["handouts/week1.pdf", "handouts/week 2.pdf", "handouts/draft.pdf", "handouts/draft-final.pdf", "handouts/notes.txt"],
    "zip handouts.zip handouts/*.pdf -x handouts/draft.pdf",
    ["zip handouts.zip handouts/*.pdf", "zip handouts.zip handouts/*.pdf -x '*draft*'", "zip -r handouts.zip handouts -x handouts/draft.pdf"],
    "find handouts -maxdepth 1 -name '*.pdf' ! -name draft.pdf -exec zip handouts.zip {} +",
    check=zipped("handouts.zip", "handouts/week1.pdf", "handouts/week 2.pdf", "handouts/draft-final.pdf"),
)

# 93
case(
    "anycase", "changes",
    "the scanner saved some files as .pdf and some as .PDF. zip all of the pdf scans in scans to scans.zip, either case",
    ["scans/a.pdf", "scans/B.PDF", "scans/c d.Pdf", "scans/e.png", "scans/f.pdf.txt", "other.PDF"],
    "find scans -maxdepth 1 -type f -iname '*.pdf' -exec zip scans.zip {} +",
    ["zip scans.zip scans/*.pdf", "zip scans.zip scans/*.pdf scans/*.PDF", "zip -r scans.zip scans"],
    "zip scans.zip scans/*.[pP][dD][fF]",
    check=zipped("scans.zip", "scans/a.pdf", "scans/B.PDF", "scans/c d.Pdf"),
)


def repo(changes):
    """Commit the starting files, then apply the uncommitted changes and record which paths differ."""
    return (
        f"{GITENV}\ngit init -q -b main\ngit add -A\ngit commit -q -m 'Initial commit'\n{changes}\n"
        'mkdir -p "$HOME/.expected"\ngit status --porcelain -uall | cut -c4- | sort > "$HOME/.expected/status"'
    )


# 94
case(
    "type-only", "changes",
    "stage all the .py files, in whatever folder they are, and nothing else",
    ["a.py", "src/b.py", "README.md", "src/util.js"],
    "git add '*.py'",
    ["git add .", "git add *.py", "git add src"],
    "find . -name '*.py' -not -path './.git/*' -exec git add {} +",
    extra=repo("echo change >> a.py\necho change >> src/b.py\necho change >> README.md\necho new > 'src/new mod.py'\necho new > notes.txt\necho new > src/py.txt"),
    check=staged("a.py", "src/b.py", "src/new mod.py"),
    snap=False,
)

# 95
case(
    "depth", "changes",
    "Stage the .js files in the top folder only. The ones under lib stay unstaged.",
    ["index.js", "cli.js", "lib/core.js", "package.json"],
    "git add *.js",
    ["git add '*.js'", "git add .", "git add index.js"],
    "git add ':(glob)*.js'",
    extra=repo("echo change >> index.js\necho change >> cli.js\necho change >> lib/core.js\necho change >> package.json\necho new > new-entry.js\necho new > lib/extra.js"),
    check=staged("index.js", "cli.js", "new-entry.js"),
    snap=False,
)

# 96
case(
    "named-folder", "changes",
    "git: stage everything under docs and nothing outside of it",
    ["docs/guide.md", "src/app.c", "README.md"],
    "git add docs",
    ["git add -A", "git add docs*", "git add docs/*"],
    "git add -A docs/",
    extra=repo("echo change >> docs/guide.md\necho change >> src/app.c\necho change >> README.md\necho new > docs/.nojekyll\nmkdir docs/img\necho new > 'docs/img/fig 1.png'\necho new > docs.txt"),
    check=staged("docs/guide.md", "docs/.nojekyll", "docs/img/fig 1.png"),
    snap=False,
    level="e",
)

# 97
case(
    "kind", "changes",
    "stage my modifications to the files git already tracks. do not add the new untracked files",
    ["server.rb", "lib/db.rb", "Gemfile"],
    "git add -u",
    ["git add -A", "git add .", "git add *.rb"],
    "git diff --name-only -z | xargs -0 git add",
    extra=repo("echo change >> server.rb\necho change >> lib/db.rb\necho new > scratch.rb\nmkdir tmp\necho new > tmp/debug.log"),
    check=staged("server.rb", "lib/db.rb"),
    snap=False,
)

# 98
case(
    "rest", "changes",
    "Stage everything that changed, new files too, except config/local.yml. That one must stay unstaged.",
    ["config/local.yml", "config/app.yml", "main.go"],
    "git add -A -- . ':!config/local.yml'",
    ["git add -A", "git add -A -- . ':!config'", "git add -u"],
    "git add -A && git restore --staged config/local.yml",
    extra=repo("echo change >> config/local.yml\necho change >> config/app.yml\necho change >> main.go\necho new > config/local.yml.example\nmkdir cmd\necho new > cmd/tool.go"),
    check=staged("config/app.yml", "main.go", "config/local.yml.example", "cmd/tool.go"),
    snap=False,
    level="h",
)

# 99
case(
    "hidden", "changes",
    "stage all of it - new files, changed, deleted, the hidden ones too",
    ["app.ts", "old.ts", ".eslintrc"],
    "git add -A",
    ["git add *", "git add -u", "git add *.ts"],
    "git add --all .",
    extra=repo("echo change >> app.ts\necho change >> .eslintrc\nrm old.ts\necho new > .env.example\nmkdir src\necho new > src/new.ts"),
    check=staged("app.ts", ".eslintrc", "old.ts", ".env.example", "src/new.ts"),
    snap=False,
    level="e",
)

# 100
case(
    "named-folder", "changes",
    "There are several folders named fixtures at different depths in this repo. Stage what is in those and nothing else.",
    ["tests/fixtures/a.json", "tests/unit/fixtures/b.json", "tests/unit/test_x.py", "old-fixtures/c.json", "fixtures.md"],
    "git add ':(glob)**/fixtures/**'",
    ["git add fixtures", "git add '*fixtures*'", "git add tests"],
    "find . -type d -name fixtures -not -path './.git/*' -exec git add {} +",
    extra=repo(
        "echo change >> tests/fixtures/a.json\necho change >> tests/unit/fixtures/b.json\necho change >> tests/unit/test_x.py\n"
        "echo change >> old-fixtures/c.json\necho change >> fixtures.md\necho new > 'tests/unit/fixtures/new one.json'\nmkdir fixtures\necho new > fixtures/top.json"
    ),
    check=staged("tests/fixtures/a.json", "tests/unit/fixtures/b.json", "tests/unit/fixtures/new one.json", "fixtures/top.json"),
    snap=False,
    level="h",
)
