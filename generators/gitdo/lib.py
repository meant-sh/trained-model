"""Shared pieces for the gitdo case generator: worlds, setup builder, check helpers."""
import shlex

CASES = []


def dq(s):
    """Quote a string as a zsh $'...' literal."""
    return "$'" + s.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n") + "'"


q = shlex.quote

PRELUDE = r"""E=$HOME/.expected; mkdir -p $E $HOME/remotes
n=0
tick() { n=$((n+1)); export GIT_AUTHOR_DATE="2026-03-$(printf %02d $n)T10:00:00+0000"; export GIT_COMMITTER_DATE=$GIT_AUTHOR_DATE }
ci() { tick; git commit -q "$@" }
sv() { git rev-parse "$2" > $E/rev.$1 }
mk() { mkdir -p "${1:h}"; print -r -- "$2" > "$1" }
ap() { print -r -- "$2" >> "$1" }
git init -q -b main
git config user.name 'Sam Tester'; git config user.email sam@example.com
"""

RECORD = r"""mkdir $E/snap; cp -Rp . $E/snap/; rm -rf $E/snap/.git
git for-each-ref --format='%(refname) %(objectname)' > $E/refs
git reflog show --format=%H refs/stash > $E/stash 2>/dev/null
for r in $HOME/remotes/*.git; do git --git-dir=$r for-each-ref --format='%(refname) %(objectname)' > $E/remote.${${r:t}:r}; done
git remote -v > $E/urls
git rev-parse HEAD > $E/rev.HEAD
true
"""

CHECK = r"""E=$HOME/.expected
others() { local f; (cd $E/snap && find . -type f) | while IFS= read -r f; do f=${f#./}; (( ${@[(Ie)$f]} )) && continue; cmp -s "$E/snap/$f" "$f" || return 1; done }
eq() { [[ "$1" == "$2" ]] }
is() { [[ "$(git rev-parse -q --verify "$1^{commit}")" == "$(cat $E/rev.$2)" ]] }
on() { [[ "$(git symbolic-ref -q --short HEAD)" == "$1" ]] }
subj() { git log -1 --format=%s "$1" }
files() { git show --format= --name-only "$1" | sort }
st() { git status --porcelain --untracked-files=all }
status_is() { [[ "$(st)" == "${(F)@}" ]] }
refs() { git "$@" for-each-ref --format='%(refname) %(objectname)' }
refs_same() { [[ "$(refs | grep -vE "${1:-^$}")" == "$(grep -vE "${1:-^$}" $E/refs)" ]] }
remote_same() { [[ "$(refs --git-dir=$HOME/remotes/$1.git | grep -vE "${2:-^$}")" == "$(grep -vE "${2:-^$}" $E/remote.$1)" ]] }
rref() { git --git-dir=$HOME/remotes/$1.git rev-parse -q --verify "$2" }
noref() { ! git rev-parse -q --verify "$1" >/dev/null }
urls_same() { [[ "$(git remote -v | grep -vE "${1:-^$}")" == "$(grep -vE "${1:-^$}" $E/urls)" ]] }
stashes() { git reflog show --format=%H refs/stash 2>/dev/null }
stash_same() { [[ "$(stashes)" == "$(cat $E/stash)" ]] }
stash_minus() { [[ "$(stashes)" == "$(sed "${1}d" $E/stash)" ]] }
stash_plus() { [[ "$(stashes | tail -n +2)" == "$(cat $E/stash)" && "$(stashes | wc -l)" -gt "$(wc -l < $E/stash)" ]] }
idle() { [[ ! -e .git/MERGE_HEAD && ! -e .git/CHERRY_PICK_HEAD && ! -e .git/REVERT_HEAD && ! -d .git/rebase-merge && ! -d .git/rebase-apply ]] }
"""

WORLDS = {
    "A": dict(
        commits=[
            ("Initial commit", {
                "README.md": "# Tracker\n\nA small issue tracker.\n\n## Usage\n\nRun python src/app.py.",
                ".gitignore": "*.log\nbuild/\n.env",
                "src/app.py": "import sys\n\nTITLE = 'Tracker'\n\ndef main():\n    print(TITLE)\n\nmain()"}),
            ("Add utils module", {"src/utils.py": "def slugify(text):\n    return text.lower().replace(' ', '-')"}),
            ("Add config loader", {"src/config.py": "import os\n\nDEBUG = os.environ.get('DEBUG') == '1'\nPORT = 8000"}),
            ("Add tests", {"tests/test_app.py": "from src import app\n\ndef test_title():\n    assert app.TITLE"}),
            ("Add user guide", {"docs/guide.md": "# Guide\n\nOpen an issue, assign it, close it."}),
        ],
        ignored={"debug.log": "boot ok\nGET / 200", "build/out.bin": "BINARY-0001", ".env": "SECRET_KEY=hunter2"},
        stash=("src/utils.py", "def retry(times):\n    return times", "wip retry helper"),
        dirty=("README.md", "\nSee docs/guide.md for more."),
        untracked={"notes.txt": "ask Priya about the login bug", "src/scratch.py": "print('scratch')"},
        r2="backup"),
    "B": dict(
        commits=[
            ("Initial site", {
                "index.html": "<html>\n<head><title>Mara's blog</title></head>\n<body>\n<h1>Hello</h1>\n</body>\n</html>",
                ".gitignore": "node_modules/\n*.tmp\n_site/",
                "css/style.css": "body { margin: 2em; }\nh1 { color: navy; }"}),
            ("Add print stylesheet", {"css/print.css": "nav { display: block; }\nbody { font-size: 11pt; }"}),
            ("Add menu script", {"js/main.js": "const menu = document.querySelector('nav');\nmenu.hidden = false;"}),
            ("Publish hello post", {"posts/2026-01-hello.md": "# Hello\n\nFirst post. See [about](about.html)."}),
            ("Publish road trip post", {"posts/2026-02 road trip.md": "# Road trip\n\nTwo weeks, nine towns."}),
        ],
        ignored={"_site/index.html": "<html>built</html>", "draft.tmp": "half a sentence", "node_modules/left-pad/index.js": "module.exports = s => s"},
        stash=("css/style.css", "body.dark { background: #111; }", "wip dark mode"),
        dirty=("index.html", "<!-- TODO footer -->"),
        untracked={"ideas for posts.txt": "ferry timetable\nbest pie", "js/experiment.js": "console.log('try')"},
        r2="staging"),
    "C": dict(
        commits=[
            ("Initial import", {
                "Makefile": "all: deploy\n\ndeploy:\n\tsh scripts/deploy.sh",
                ".gitignore": "*.bak\nsecrets/\n.DS_Store",
                "scripts/deploy.sh": "#!/bin/sh\nset -e\necho deploying"}),
            ("Add backup script", {"scripts/backup.sh": "#!/bin/sh\ntar czf /tmp/backup.tgz conf"}),
            ("Add shared shell helpers", {"scripts/lib/common.sh": "log() { echo \"[$(date)] $*\"; }"}),
            ("Add nginx config", {"conf/nginx.conf": "server {\n  listen 80;\n  client_max_body_size 1m;\n}"}),
            ("Add app settings", {"conf/app.yaml": "workers: 2\nlog_level: info"}),
        ],
        ignored={"conf/nginx.conf.bak": "server { listen 8080; }", "secrets/api.key": "sk-test-0000", ".DS_Store": "junk"},
        stash=("scripts/deploy.sh", "# --rollback goes here", "wip rollback flag"),
        dirty=("Makefile", "\nclean:\n\trm -rf out"),
        untracked={"scripts/cleanup.sh": "#!/bin/sh\necho cleaning", "TODO.txt": "renew cert in May"},
        r2="upstream"),
    "D": dict(
        commits=[
            ("Start thesis", {
                "TODO.md": "- [ ] outline\n- [ ] ask Dr. Okafor about scope",
                ".gitignore": "*.aux\n*.pdf\noutput/",
                "paper/intro.tex": "\\section{Introduction}\nSoil moisture matters."}),
            ("Draft methods section", {"paper/methods.tex": "\\section{Methods}\nWe sampled 40 plots."}),
            ("Add bibliography", {"paper/refs.bib": "@article{lee2021,\n  title={Soil},\n  year={2021}\n}"}),
            ("Add results table", {"data/results.csv": "plot,moisture\n1,0.31\n2,0.28"}),
            ("Add plotting script", {"analysis/plot.R": "d <- read.csv('data/results.csv')\nplot(d$moisture)"}),
        ],
        ignored={"paper/intro.aux": "\\relax", "thesis.pdf": "%PDF-1.4 fake", "output/fig1.png": "PNGDATA"},
        stash=("paper/methods.tex", "Sampling was stratified by slope.", "wip sampling paragraph"),
        dirty=("TODO.md", "- [ ] fix figure 2 caption"),
        untracked={"paper/appendix.tex": "\\section{Appendix}", "data/raw dump.csv": "plot,raw\n1,311\n2,279"},
        r2="mirror"),
}


def setup_of(world, pre, post, dirty, stash):
    w = WORLDS[world]
    out = [PRELUDE]
    for i, (msg, fs) in enumerate(w["commits"]):
        for p, c in fs.items():
            out.append(f"mk {q(p)} {dq(c)}")
        out.append(f"git add -A; ci -m {q(msg)}")
        if i == 3:
            out.append(f"git init -q --bare $HOME/remotes/origin.git; git init -q --bare $HOME/remotes/{w['r2']}.git")
            out.append(f"git remote add origin $HOME/remotes/origin.git; git remote add {w['r2']} $HOME/remotes/{w['r2']}.git")
            out.append(f"git push -q -u origin main; git push -q {w['r2']} main")
    out.append(pre.strip())
    for p, c in w["ignored"].items():
        out.append(f"mk {q(p)} {dq(c)}")
    if stash:
        f, line, msg = w["stash"]
        out.append(f"ap {q(f)} {dq(line)}; tick; git stash push -q -m {q(msg)}")
    if dirty:
        out.append(f"ap {q(w['dirty'][0])} {dq(w['dirty'][1])}")
    for p, c in w["untracked"].items():
        out.append(f"mk {q(p)} {dq(c)}")
    out.append(post.strip())
    out.append(RECORD)
    return "\n".join(x for x in out if x)


def ST(world, *extra, dirty=True, untracked=True):
    """Build a status_is call: the world's base status plus extra porcelain lines."""
    w = WORLDS[world]
    lines = list(extra)
    if dirty:
        lines.append(" M " + w["dirty"][0])
    if untracked:
        for p in w["untracked"]:
            lines.append("?? " + (f'"{p}"' if " " in p else p))
    key = lambda l: l[3:].split(" -> ")[-1].strip('"')
    tracked = sorted((l for l in lines if not l.startswith("??")), key=key)
    un = sorted((l for l in lines if l.startswith("??")), key=key)
    return "status_is " + " ".join(q(l) for l in tracked + un)


def case(world, cat, req, ref, chk, wrong, alt, pre="", post="", dirty=True, stash=True, changed=(),
         refs=None, stashchg=False, origin=None, r2=None, rem=None, kind="changes"):
    w = WORLDS[world]
    lines = list(chk)
    lines.append("others " + " ".join(q(c) for c in changed))
    lines.append("refs_same" + (f" {q(refs)}" if refs else ""))
    if not stashchg:
        lines.append("stash_same")
    lines.append("remote_same origin" + (f" {q(origin)}" if origin else ""))
    lines.append(f"remote_same {w['r2']}" + (f" {q(r2)}" if r2 else ""))
    lines.append("urls_same" + (f" {q(rem)}" if rem else ""))
    body = "\n".join(f"{{ {l} }} || exit {i}" for i, l in enumerate(lines, 1))
    CASES.append(dict(
        category=cat, request=req, setup=setup_of(world, pre, post, dirty, stash), reference=ref,
        check=CHECK + body + "\nexit 0\n", kind=kind, wrong=wrong, alt=alt))
