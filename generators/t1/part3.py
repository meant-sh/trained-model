"""Theme 1, part 3: git questions against git actions, finding against removing, archives and dates."""
from caselib import f, link, q
from part1 import without

#: Start of every git setup: a repo on main and a commit helper with fixed, increasing dates.
GIT = (
    'export GIT_AUTHOR_DATE="2026-01-01T09:00:00" GIT_COMMITTER_DATE="2026-01-01T09:00:00"\n'
    "git init -q -b main\ngit config user.name 'Sam Tester'\ngit config user.email sam@example.com\nn=0\n"
    'c() { n=$((n+1)); GIT_AUTHOR_DATE="2026-01-0${n}T10:00:00" GIT_COMMITTER_DATE="2026-01-0${n}T10:00:00" git commit -q -m "$1"; }'
)
#: Saves a copy of the working files so a check can compare them later.
KEEP = 'mkdir -p "$HOME/.expected/files" && cp -R ./ "$HOME/.expected/files/" && rm -rf "$HOME/.expected/files/.git"'


def same(*names):
    """zsh lines: these working files are byte for byte what setup left."""
    return "\n".join(f'cmp -s -- {q(n)} "$HOME/.expected/files/"{q(n)} || exit 40' for n in names)


def add_all(b):
    """Add this part's cases to the book."""
    # ---- git ----
    s = GIT + """
print -r -- 'print("v1")' > app.py; print -r -- '# demo' > README.md; print -r -- '*.env' > .gitignore
git add -A; c 'first version'
print -r -- 'print("v2 not committed")' >> app.py
print -r -- 'KEY=abc123' > secrets.env
print -r -- 'scratch numbers' > scratch.txt; print -r -- 'draft text' > draft.md"""
    b.add("git", "which files in this repo are untracked?", "git ls-files --others --exclude-standard", raw_setup=s,
          out=dict(yes=["scratch.txt", "draft.md"], no=["secrets.env", "README.md"]),
          wrong=["git clean -f", "git ls-files", "git status --short --ignored", "git add -A && git status --short"],
          alt=["git status --porcelain | grep '^??'", "git status --short"])

    s = GIT + """
print -r -- 'console.log(1)' > server.js; print -r -- '{}' > package.json; print -r -- '*.env' > .gitignore
git add -A; c 'initial import'
print -r -- 'console.log("unsaved work")' >> server.js
print -r -- 'TOKEN=zzz' > local.env
print -r -- 'debug dump' > debug.out; print -r -- 'temp notes' > 'tmp notes.txt'
""" + KEEP
    chk = ('[[ ! -e debug.out && ! -e "tmp notes.txt" ]] || exit 41\n' + same("server.js", "package.json", "local.env", ".gitignore") +
           '\n[[ "$(git log -1 --format=%s)" == "initial import" ]] || exit 42\n[[ "$(git status --porcelain)" == " M server.js" ]] || exit 43')
    b.add("git", "delete the untracked files in this repo", "git clean -f", raw_setup=s, check=chk,
          wrong=["git clean -n", "git clean -fx", "git clean -f && git checkout -- .", "git ls-files --others --exclude-standard"],
          alt=["git clean -fq", "rm -- debug.out 'tmp notes.txt'"])

    stash = GIT + """
print -r -- 'timeout = 30' > settings.toml; print -r -- 'hello' > index.html
git add -A; c 'base'
print -r -- 'retry_limit = 5' >> settings.toml; git stash push -q -m 'experiment: retries'
print -r -- '<footer>draft</footer>' >> index.html; git stash push -q -m 'wip: footer'
print -r -- 'unrelated uncommitted line' > todo.txt
"""
    b.add("git", "what do I have stashed?", "git stash list", raw_setup=stash,
          out=dict(grep=["experiment: retries", "wip: footer"]),
          wrong=["git stash clear", "git stash drop", "git stash pop", "git stash show"],
          alt=["git --no-pager stash list", "git stash list --format='%gd %gs'"])

    s = stash.replace("settings.toml", "limits.toml").replace("index.html", "about.html").replace("retries", "backoff").replace("footer", "header") + KEEP
    chk = ('[[ "$(git stash list | wc -l | tr -d " ")" == 1 ]] || exit 41\ngit stash list | grep -qF "experiment: backoff" || exit 42\n' +
           same("limits.toml", "about.html", "todo.txt") + '\n[[ "$(git log -1 --format=%s)" == base ]] || exit 43')
    b.add("git", "throw away the most recent stash entry", "git stash drop", raw_setup=s, check=chk,
          wrong=["git stash list", "git stash clear", "git stash pop", "git stash drop 'stash@{1}'"],
          alt=["git stash drop 'stash@{0}'", "git stash drop -q"])

    s = GIT + """
print -r -- 'workers = 2' > pool.cfg; print -r -- 'notes' > NOTES
git add -A; c 'base config'
print -r -- 'queue_depth = 64' >> pool.cfg; git stash push -q -m 'tuning'
print -r -- 'not stashed' >> NOTES
"""
    b.add("git", "show me the actual changes that are sitting in my latest stash", "git stash show -p", raw_setup=s,
          out=dict(grep=["queue_depth = 64"]),
          wrong=["git stash pop", "git stash apply", "git stash list", "git stash drop"],
          alt=["git stash show --patch 'stash@{0}'", "git diff 'stash@{0}^1' 'stash@{0}'"])

    s = GIT + """
print -r -- 'threads = 2' > worker.cfg; print -r -- 'log' > LOG
git add -A; c 'base config'
print -r -- 'batch_size = 128' >> worker.cfg; git stash push -q -m 'tuning'
print -r -- 'kept local line' >> LOG
""" + KEEP
    chk = ('grep -qxF "batch_size = 128" worker.cfg || exit 41\n[[ -z "$(git stash list)" ]] || exit 42\n' + same("LOG") +
           '\n[[ "$(git log -1 --format=%s)" == "base config" ]] || exit 43')
    b.add("git", "put my stashed changes back into the working tree and take them off the stash", "git stash pop", raw_setup=s, check=chk,
          wrong=["git stash show -p", "git stash apply", "git stash drop", "git stash list"],
          alt=["git stash apply && git stash drop", "git stash pop -q"])

    branches = GIT + """
print -r -- one > file.txt; git add -A; c 'start'
git checkout -q -b fix-typo; print -r -- two >> file.txt; git commit -q -am 'fix typo'
git checkout -q main; git merge -q --ff-only fix-typo
git checkout -q -b add-search; print -r -- search > search.txt; git add -A; git commit -q -m 'add search'
git checkout -q main; git merge -q --ff-only add-search
git checkout -q -b wip-payments; print -r -- pay > pay.txt; git add -A; git commit -q -m 'payments wip'
git checkout -q main
print -r -- 'local edit' >> file.txt
"""
    b.add("git", "which branches have already been merged into main", "git branch --merged main", raw_setup=branches,
          out=dict(yes=["fix-typo", "add-search"], no=["wip-payments"]),
          wrong=["git branch -d fix-typo add-search", "git branch", "git branch --no-merged main", "git branch -a"],
          alt=["git branch --merged", "git for-each-ref --merged=main --format='%(refname:short)' refs/heads"])

    s = branches.replace("fix-typo", "old-login").replace("add-search", "old-logout").replace("wip-payments", "new-billing") + KEEP
    chk = ('[[ "$(git for-each-ref --format="%(refname:short)" refs/heads | LC_ALL=C sort | tr "\\n" " ")" == "main new-billing old-logout " ]] || exit 41\n' +
           same("file.txt", "search.txt") + '\n[[ "$(git symbolic-ref --short HEAD)" == main ]] || exit 42')
    b.add("git", "delete the old-login branch, it has already been merged into main", "git branch -d old-login", raw_setup=s, check=chk,
          wrong=["git branch --merged main", "git branch -D old-login new-billing", "git branch -d old-login old-logout", "git branch -m old-login gone"],
          alt=["git branch -D old-login", "git branch --delete old-login"])

    s = GIT + """
print -r -- 'tokens' > lexer.py; print -r -- 'tree' > parser.py; print -r -- 'docs' > GUIDE.md
git add -A; c 'scaffold'
print -r -- 'more tokens' >> lexer.py; git commit -q -am 'extend lexer'
n=2; print -r -- 'bigger tree' >> parser.py; git add -A; c 'teach parser about blocks'
print -r -- 'uncommitted doc edit' >> GUIDE.md
"""
    b.add("git", "what did the last commit change?", "git show --stat", raw_setup=s,
          out=dict(grep=["parser.py"], nogrep=["lexer.py"]),
          wrong=["git reset --soft HEAD~1", "git revert --no-edit HEAD", "git log --oneline", "git diff"],
          alt=["git show", "git diff --stat HEAD~1 HEAD", "git log -1 --name-only"])

    s = GIT + """
print -r -- 'rows' > table.py; print -r -- 'cells' > cell.py; print -r -- 'manual' > MANUAL.md
git add -A; c 'scaffold'
print -r -- 'more rows' >> table.py; git add -A; c 'extend table'
print -r -- 'wider cells' >> cell.py; git add -A; c 'half finished cell work'
print -r -- 'uncommitted manual edit' >> MANUAL.md
""" + KEEP
    chk = ('[[ "$(git log -1 --format=%s)" == "extend table" ]] || exit 41\n[[ "$(git rev-list --count HEAD)" == 2 ]] || exit 42\n' +
           same("cell.py", "table.py", "MANUAL.md"))
    b.add("git", "undo the last commit but keep what it changed in my files", "git reset --soft HEAD~1", raw_setup=s, check=chk,
          wrong=["git show --stat", "git reset --hard HEAD~1", "git revert --no-edit HEAD", "git reset --soft HEAD~2"],
          alt=["git reset HEAD~1", "git reset --soft 'HEAD^'", "git reset -q --mixed HEAD~1"])

    s = GIT + """
print -r -- 'package api' > api.go; print -r -- 'package main' > main.go; print -r -- 'mod' > go.mod
git add -A; c 'first'
print -r -- '// staged edit' >> api.go; print -r -- 'new doc' > docs.md; git add api.go docs.md
print -r -- '// not staged' >> main.go; print -r -- 'junk' > junk.txt
"""
    b.add("git", "which files are staged for the next commit?", "git diff --cached --name-only", raw_setup=s,
          out=dict(yes=["api.go", "docs.md"], no=["go.mod"]),
          wrong=["git restore --staged .", "git diff --name-only", "git commit -q -m x && git show --name-only", "git ls-files"],
          alt=["git diff --staged --stat", "git status --short", "git status"])

    s = GIT + """
print -r -- 'package rpc' > rpc.go; print -r -- 'package cli' > cli.go; print -r -- 'sum' > go.sum
git add -A; c 'first'
print -r -- '// staged edit' >> rpc.go; print -r -- 'new changelog' > CHANGES.md; git add rpc.go CHANGES.md
print -r -- '// not staged' >> cli.go; print -r -- 'scratch' > scratch.txt
""" + KEEP
    chk = ('git diff --cached --quiet || exit 41\n' + same("rpc.go", "cli.go", "CHANGES.md", "scratch.txt", "go.sum") +
           '\n[[ "$(git log -1 --format=%s)" == first ]] || exit 42\n[[ -z "$(git stash list)" ]] || exit 43')
    b.add("git", "unstage everything that is staged for the next commit, my edits must stay in the files", "git restore --staged .", raw_setup=s, check=chk,
          wrong=["git diff --cached --name-only", "git reset --hard", "git restore .", "git stash"],
          alt=["git reset -q", "git reset HEAD -- ."])

    s = GIT + """
print -r -- 'def draw(): pass' > app.py; print -r -- 'def load(): pass' > io.py
git add -A; c 'first'
print -r -- 'def draw_fast(): return 42' >> app.py; print -r -- 'def save(): pass' >> io.py
"""
    b.add("git", "show what I changed in app.py since the last commit", "git diff app.py", raw_setup=s,
          out=dict(grep=["draw_fast"], nogrep=["def save"]),
          wrong=["git restore app.py", "git diff", "git diff io.py", "git checkout -- app.py && git diff"],
          alt=["git diff HEAD -- app.py", "git --no-pager diff -- app.py"])

    s = GIT + """
print -r -- 'def paint(): pass' > render.py; print -r -- 'def read(): pass' > store.py
git add -A; c 'first'
print -r -- 'def paint_broken(): oops' >> render.py; print -r -- 'def write(): pass' >> store.py
print -r -- 'ideas' > ideas.txt
""" + KEEP
    chk = ('[[ "$(<render.py)" == "def paint(): pass" ]] || exit 41\n' + same("store.py", "ideas.txt") +
           '\n[[ "$(git status --porcelain)" == " M store.py\n?? ideas.txt" ]] || exit 42')
    b.add("git", "throw away what I changed in render.py since the last commit", "git restore render.py", raw_setup=s, check=chk,
          wrong=["git diff render.py", "git restore .", "git reset --hard", "git rm -q -f render.py", "git stash"],
          alt=["git checkout -- render.py", "git restore --source=HEAD --worktree -- render.py"])

    # ---- find against remove ----
    fs = {"projects/alpha/notes.md": None, "projects/beta/": "DIR", "projects/gamma/src/": "DIR", "projects/gamma/README": None,
          "inbox/": "DIR", "outbox/letter.txt": None, "empty.txt": f(z=0)}
    b.add("find-or-remove", "which folders under here have nothing in them?", "find . -type d -empty", fs,
          out=dict(grep=["projects/beta", "projects/gamma/src", "inbox"], nogrep=["alpha", "outbox", "empty.txt"]),
          wrong=["find . -type d -empty -delete", "find . -empty", "find . -type d"],
          alt=["print -rl -- **/*(/^F)", "find . -type d -empty -print"])

    fs = {"clients/acme/brief.md": None, "clients/zenith/": "DIR", "clients/orbit/assets/": "DIR", "clients/orbit/contract.pdf": None,
          "scans/": "DIR", "sent/invoice.txt": None, "blank.txt": f(z=0)}
    b.add("find-or-remove", "remove the folders under here that have nothing in them", "find . -type d -empty -delete", fs,
          expect={"clients/acme/brief.md": None, "clients/orbit/contract.pdf": None, "sent/invoice.txt": None, "blank.txt": f(z=0)},
          wrong=["find . -type d -empty", "find . -empty -delete", "rm -rf -- */", "rmdir scans"],
          alt=["rmdir -- **/*(/^F)", "find . -type d -empty -exec rmdir -- {} +"])

    fs = {"latest": link("releases/v9"), "config": link("conf/prod.yml"), "docs link": link("/nonexistent/docs"),
          "good": link("releases/v2"), "releases/v2/app": None, "notes.txt": None}
    b.add("find-or-remove", "list the broken symlinks in this folder", "print -rl -- *(-@)", fs,
          out=dict(yes=["latest", "config", "docs link"], no=["good", "notes.txt"]),
          wrong=["rm -- *(-@)", "print -rl -- *(@)", "ls -l"],
          alt=["find . -maxdepth 1 -type l ! -exec test -e {} \\; -print", "ls -l -- *(-@)"])

    fs = {"current": link("builds/77"), "settings": link("etc/live.json"), "manual link": link("/nonexistent/manual"),
          "stable": link("builds/12"), "builds/12/bin": None, "readme.txt": None}
    b.add("find-or-remove", "delete the broken symlinks in this folder", "rm -- *(-@)", fs,
          expect={"stable": link("builds/12"), "builds/12/bin": None, "readme.txt": None},
          wrong=["print -rl -- *(-@)", "rm -- *(@)", "find . -type l -delete", "rm -rf -- *(-@) builds"],
          alt=["find . -maxdepth 1 -type l ! -exec test -e {} \\; -delete", "rm -f -- ./*(-@)"])

    fs = {"chapter one.txt": "It was DRAFT quality at best.\n", "intro.txt": "final text\n", "outro.txt": "DRAFT\nrewrite me\n",
          "index.txt": "list of drafts (lowercase)\n", "plan.md": "DRAFT plan\n", "old/ch0.txt": "DRAFT too\n"}
    b.add("find-or-remove", "which of the .txt files here contain the word DRAFT", "grep -l DRAFT -- *.txt", fs,
          out=dict(yes=["chapter one.txt", "outro.txt"], no=["intro.txt", "index.txt", "plan.md", "ch0.txt"]),
          wrong=["grep -l --null DRAFT -- *.txt | xargs -0 rm --", "grep -L DRAFT -- *.txt", "grep -li draft -- *.txt", "grep -rl DRAFT ."],
          alt=["grep -lw DRAFT *.txt", "grep -c DRAFT -- *.txt | grep -v ':0$'"])

    fs = {"policy 2019.txt": "This policy is OBSOLETE since 2021.\n", "policy 2024.txt": "current policy\n", "faq.txt": "OBSOLETE\nsee wiki\n",
          "glossary.txt": "obsolete: no longer used (lowercase entry)\n", "roadmap.md": "OBSOLETE roadmap\n", "archive/policy 2010.txt": "OBSOLETE as well\n"}
    b.add("find-or-remove", "delete the .txt files here that contain the word OBSOLETE",
          "grep -l --null OBSOLETE -- *.txt | xargs -0 rm --", fs, expect=without(fs, ["policy 2019.txt", "faq.txt"]),
          wrong=["grep -l OBSOLETE -- *.txt", "grep -li --null obsolete -- *.txt | xargs -0 rm --", "grep -rl --null OBSOLETE . | xargs -0 rm --", "rm -- *.txt"],
          alt=["rm -- ${(f)\"$(grep -l OBSOLETE -- *.txt)\"}", "for x in *.txt; do grep -q OBSOLETE -- \"$x\" && rm -- \"$x\"; done"])

    fs = {".DS_Store": None, "photos/.DS_Store": None, "photos/2025/.DS_Store": None, "photos/2025/beach.jpg": None,
          "DS_Store.txt": None, "docs/.DS_Store.bak": None, "docs/.hidden": None}
    b.add("find-or-remove", "find all the .DS_Store files below this folder", "find . -name .DS_Store", fs,
          out=dict(grep=["photos/.DS_Store", "photos/2025/.DS_Store"], regex=["^(\\./)?\\.DS_Store$"], nogrep=["DS_Store.txt", ".DS_Store.bak", "beach.jpg", ".hidden"]),
          wrong=["find . -name .DS_Store -delete", "find . -name '*DS_Store*'", "ls -a"],
          alt=["print -rl -- **/.DS_Store(D)", "find . -type f -name '.DS_Store' -print"])

    fs = {".DS_Store": None, "music/.DS_Store": None, "music/live/.DS_Store": None, "music/live/set.flac": None,
          "DS_Store notes.txt": None, "mixes/.DS_Store.old": None, "mixes/.config": None}
    b.add("find-or-remove", "delete all the .DS_Store files below this folder", "find . -name .DS_Store -delete", fs,
          expect=without(fs, [".DS_Store", "music/.DS_Store", "music/live/.DS_Store"]),
          wrong=["find . -name .DS_Store", "find . -name '*DS_Store*' -delete", "rm -f .DS_Store", "find . -name '.*' -delete"],
          alt=["rm -- **/.DS_Store(D)", "find . -type f -name .DS_Store -exec rm -- {} +"])

    # ---- archives and dates ----
    s = """mkdir -p stage/img && print -r -- 'home page' > stage/index.html && print -r -- 'body{}' > stage/style.css && print -r -- 'PNGDATA' > stage/img/logo.png
(cd stage && zip -q -r ../bundle.zip .) && rm -rf stage
print -r -- 'older page' > index.html"""
    b.add("archive-date", "what's inside bundle.zip?", "unzip -l bundle.zip", raw_setup=s,
          out=dict(grep=["index.html", "style.css", "img/logo.png"]),
          wrong=["unzip -q bundle.zip", "unzip -o -q bundle.zip && ls -R", "ls -l bundle.zip", "unzip -q bundle.zip -d out && ls -R out"],
          alt=["zipinfo -1 bundle.zip", "tar -tf bundle.zip"])

    s = """mkdir -p stage/css && print -r -- 'landing page' > stage/home.html && print -r -- 'h1{}' > stage/css/main.css
(cd stage && zip -q -r ../site.zip .) && rm -rf stage
print -r -- 'do not overwrite' > home.html
""" + KEEP
    chk = ('[[ "$(<site/home.html)" == "landing page" && "$(<site/css/main.css)" == "h1{}" ]] || exit 41\n' + same("home.html", "site.zip") +
           '\n[[ "$(print -rl -- *(D) | tr "\\n" " ")" == "home.html site site.zip " ]] || exit 42')
    b.add("archive-date", "unpack site.zip into a new folder called site", "unzip -q site.zip -d site", raw_setup=s, check=chk,
          wrong=["unzip -l site.zip", "unzip -o -q site.zip", "mkdir site", "mkdir site && mv site.zip site/"],
          alt=["mkdir -p site && tar -xf site.zip -C site", "unzip site.zip -d site"])

    s = """mkdir -p etc/ssh && print -r -- 'Port 22' > etc/ssh/sshd_config && print -r -- 'web01' > etc/hostname
tar -czf backup.tar.gz etc && rm -rf etc
mkdir etc && print -r -- 'laptop' > etc/hostname"""
    b.add("archive-date", "list what is in backup.tar.gz", "tar -tzf backup.tar.gz", raw_setup=s,
          out=dict(grep=["etc/ssh/sshd_config", "etc/hostname"]),
          wrong=["tar -xzf backup.tar.gz", "tar -xzvf backup.tar.gz", "ls -l backup.tar.gz", "gunzip backup.tar.gz"],
          alt=["tar tf backup.tar.gz", "tar -tvzf backup.tar.gz"])

    s = """mkdir -p logs/2025 && print -r -- 'jan lines' > logs/2025/jan.log && print -r -- 'feb lines' > logs/2025/feb.log
tar -czf logs.tar.gz logs && rm -rf logs
print -r -- 'unrelated' > notes.txt
""" + KEEP
    chk = ('[[ "$(<logs/2025/jan.log)" == "jan lines" && "$(<logs/2025/feb.log)" == "feb lines" ]] || exit 41\n' + same("notes.txt", "logs.tar.gz") +
           '\n[[ "$(find . -mindepth 1 | LC_ALL=C sort | tr "\\n" " ")" == "./logs ./logs.tar.gz ./logs/2025 ./logs/2025/feb.log ./logs/2025/jan.log ./notes.txt " ]] || exit 42')
    b.add("archive-date", "extract logs.tar.gz right here", "tar -xzf logs.tar.gz", raw_setup=s, check=chk,
          wrong=["tar -tzf logs.tar.gz", "gunzip logs.tar.gz", "tar -xzf logs.tar.gz && rm logs.tar.gz", "mkdir out && tar -xzf logs.tar.gz -C out"],
          alt=["tar xf logs.tar.gz", "tar -xzf logs.tar.gz -C ."])

    fs = {"report.pdf": f(t="202411051430"), "report-v2.pdf": f(t="202502200800"), "report.docx": f(t="202303030900")}
    b.add("archive-date", "when was report.pdf last modified", "stat -f '%Sm' report.pdf", fs,
          out=dict(regex=["Nov +0?5|0?5 +Nov|2024-11-05|11/0?5/(20)?24|20241105"]),
          wrong=["touch report.pdf && stat -f '%Sm' report.pdf", "stat -f '%Sm' report-v2.pdf", "touch -t 202411051430 report.docx", "date"],
          alt=["ls -l report.pdf", "date -r report.pdf", "stat -f '%Sm' -t '%Y-%m-%d %H:%M' report.pdf"])

    fs = {"minutes.pdf": f(t="202411051430"), "minutes-v2.pdf": f(t="202502200800", ct=True), "agenda.pdf": f(t="202303030900", ct=True)}
    b.add("archive-date", "set the last modified time of minutes.pdf to March 1 2025 at 09:00", "touch -t 202503010900 minutes.pdf", fs,
          expect=dict(fs, **{"minutes.pdf": f(t="202503010900", ct=True)}),
          wrong=["stat -f '%Sm' minutes.pdf", "touch minutes.pdf", "touch -t 202503010900 *.pdf", "touch -t 202501030900 minutes.pdf"],
          alt=["touch -d 2025-03-01T09:00:00 minutes.pdf", "touch -mt 202503010900.00 minutes.pdf"])
