"""Generate the gitgap training cases, plus wrong-answer and alternative-answer copies for testing the checks."""
import json, os, re, shlex, sys
from datetime import datetime, timedelta

JOB = "/path/to/job"
HERE = os.path.join(JOB, "generators", "gitgap")
q = shlex.quote


def rq(text):
    """Quote for the reference line: bare when plainly safe, single quotes otherwise."""
    if re.fullmatch(r"[A-Za-z0-9_+:,./-][A-Za-z0-9_@%+=:,./~-]*", text):
        return text
    return q(text)


FUNCS = r'''E="$HOME/.expected"
wt() { find . -path ./.git -prune -o -type f -exec shasum {} + | sort -k 2; }
lrefs() { git for-each-ref --format='%(refname) %(objectname)' refs/heads refs/tags refs/stash; }
trefs() { git for-each-ref --format='%(refname) %(objectname)' refs/remotes; }
rrefs() { local r; for r in "$HOME"/remotes/*.git; do print -r -- "${r:t}"; git -C "$r" for-each-ref --format='%(refname) %(objectname)'; done; }
st() { git status --porcelain -uall; }
idx() { git write-tree; }
k() { cat "$E/k_$1"; }
up() { git rev-parse --abbrev-ref "$1@{upstream}" 2>/dev/null; }'''

SETUP_FUNCS = r'''mkdir -p "$E" "$HOME/remotes"
c() { GIT_AUTHOR_DATE="$1" GIT_COMMITTER_DATE="$1" git commit -q -m "$2" && git rev-parse HEAD > "$E/k_$3"; }
ap() { mkdir -p "${1:h}"; print -r -- "$2" >> "$1"; }'''

CHECK_FUNCS = r'''out="$(<"$MEANT_STDOUT")"
same() { [[ "$($1)" == "$(<"$E/$1")" ]]; }
same_but() { local f=$1; shift; local a=() p; for p; do a+=(-e "$p"); done; [[ "$($f | grep -vF "${a[@]}")" == "$(grep -vF "${a[@]}" "$E/$f")" ]]; }
has() { [[ "$out" == *"$(git log -1 --format=%s "$(k $1)")"* || "$out" == *"$(cut -c1-7 "$E/k_$1")"* ]]; }
inout() { [[ "$out" == *"$1"* ]]; }
kept() { local a="$(wt | grep -F -- "$1")"; [[ -n "$a" && "$a" == "$(grep -F -- "$1" "$E/wt")" ]]; }
head_on() { [[ "$(git symbolic-ref --short -q HEAD)" == "$1" ]]; }
clean() { same wt && same lrefs && same rrefs && same idx; }
rref() { git -C "$HOME/remotes/$1.git" rev-parse -q --verify "refs/heads/$2"; }
lref() { git rev-parse -q --verify "refs/heads/$1"; }'''


class W:
    def __init__(self, **kw):
        self.__dict__.update(kw)


WORLDS = [
    W(r2="upstream", b2="feature/login", b3="hotfix-503", tag="v1.0", fa="app.py", fb="config.yaml",
      fc="utils/helpers.py", fd="README.md", fe="tests/test_cart.py", fg="auth.py", fs="LICENSE", un="scratch notes.txt",
      subj=dict(m1="Start the billing app", m2="Document the setup steps", m3="Add date helpers", m4="Handle empty carts",
                b2a="Sketch the login form", b2b="Add session auth", b3a="Return 503 during maintenance")),
    W(r2="backup", b2="redesign", b3="typo-fixes", tag="launch", fa="index.html", fb="css/site.css",
      fc="js/menu.js", fd="about.html", fe="Makefile", fg="css/dark.css", fs="robots.txt", un="draft post.md",
      subj=dict(m1="First version of the site", m2="Write the about page", m3="Make the menu collapsible", m4="Add a hero section",
                b2a="Try a two column layout", b2b="Add dark colours", b3a="Fix spelling on the about page")),
    W(r2="fork", b2="json-output", b3="ci-tweaks", tag="v0.3.1", fa="main.go", fb="go.mod",
      fc="internal/parse.go", fd="docs/usage.md", fe="cmd/root.go", fg="cmd/export.go", fs="LICENSE.txt", un="todo.txt",
      subj=dict(m1="Scaffold the CLI", m2="Describe basic usage", m3="Parse quoted arguments", m4="Add a verbose flag",
                b2a="Collect results in a struct", b2b="Add the export command", b3a="Cache modules in CI")),
    W(r2="gitlab", b2="laptop", b3="experiment", tag="stable", fa="zshrc", fb="gitconfig",
      fc="bin/backup.sh", fd="README", fe="bin/sync photos.sh", fg="tmux.conf", fs="vimrc", un="local overrides.zsh",
      subj=dict(m1="Import my dotfiles", m2="Explain how to install", m3="Back up the documents folder", m4="Add prompt colours",
                b2a="Use the laptop paths", b2b="Add a tmux setup", b3a="Try a new history size")),
    W(r2="mirror", b2="q3-report", b3="fix-units", tag="submitted", fa="analysis.R", fb="data/sales.csv",
      fc="R/clean.R", fd="notes.md", fe="report.Rmd", fg="R/plots.R", fs=".Rprofile", un="figures draft.txt",
      subj=dict(m1="Set up the sales analysis", m2="Write the methods section", m3="Trim whitespace in region names", m4="Fit the baseline model",
                b2a="Filter to the third quarter", b2b="Plot revenue by region", b3a="Convert cents to dollars")),
    W(r2="staging", b2="rate-limit", b3="deps-bump", tag="v2.4.0", fa="server.js", fb="package.json",
      fc="lib/db.js", fd="CHANGELOG.md", fe="routes/users.js", fg="lib/limiter.js", fs=".editorconfig", un=".env.local",
      subj=dict(m1="Create the API skeleton", m2="Start a changelog", m3="Pool database connections", m4="List users with paging",
                b2a="Count requests per client", b2b="Reject clients over the limit", b3a="Update express")),
]


class S:
    """Builds a setup script: a base history, then whatever the case adds, then uncommitted work."""

    def __init__(self, w):
        self.w = w
        self.t = datetime(2025, 3, 3, 9, 0)
        self.L = ["set -e", FUNCS, SETUP_FUNCS, "git init -q -b main"]
        for r in ("origin", w.r2):
            self.raw(f'git init -q --bare -b main "$HOME/remotes/{r}.git"', f'git remote add {r} "$HOME/remotes/{r}.git"')
        for f in (w.fa, w.fb, w.fc, w.fd, w.fe, w.fs):
            for n in range(1, 6):
                self.raw(f"ap {q(f)} {q(f'{f} line {n}')}")
        sj = w.subj
        self.commit(sj["m1"], "m1")
        self.commit(sj["m2"], "m2", [w.fd, w.fe])
        self.raw(f"git tag {q(w.tag)}")
        self.commit(sj["m3"], "m3", [w.fc, w.fd])
        self.commit(sj["m4"], "m4", [w.fa, w.fe])
        self.raw(f"git checkout -q -b {q(w.b2)} {q(w.tag)}")
        self.commit(sj["b2a"], "b2a", [w.fc, w.fd])
        self.commit(sj["b2b"], "b2b", [w.fg, w.fe])
        self.raw(f'git checkout -q -b {q(w.b3)} "$(k m3)"')
        self.commit(sj["b3a"], "b3a", [w.fd, w.fa])
        self.raw("git checkout -q main",
                 f"git push -q origin main {q(w.b2)} {q(w.tag)}", f"git push -q {w.r2} main {q(w.b3)}",
                 "git branch -q -u origin/main main", f"git branch -q -u origin/{w.b2} {q(w.b2)}")

    def raw(self, *lines):
        self.L.extend(lines)

    def commit(self, subject, key, files=()):
        """Append a marker line to each file, then commit everything with a fixed date and record the hash under key."""
        for f in files:
            self.raw(f"ap {q(f)} {q(f'{key} change to {f}')}")
        self.t += timedelta(hours=3)
        self.raw("git add -A", f"c {q(self.t.strftime('%Y-%m-%d %H:%M:%S +0000'))} {q(subject)} {key}")

    def line(self, subject, key, file, text):
        self.raw(f"ap {q(file)} {q(text)}")
        self.commit(subject, key)

    def dirty(self, staged=True):
        w = self.w
        if staged:
            self.raw(f"ap {q(w.fa)} 'staged edit'", f"git add {q(w.fa)}")
        self.raw(f"ap {q(w.fb)} 'unstaged edit'", f"print -r -- 'untracked work' > {q(w.un)}")
        self.record()

    def record(self):
        self.raw('for f in wt lrefs trefs rrefs st idx; do $f > "$E/$f"; done', 'git rev-parse HEAD > "$E/head"')

    def done(self):
        return "\n".join(self.L) + "\n"


def chk(*parts):
    return FUNCS + "\n" + CHECK_FUNCS + "\n" + " &&\n".join(parts) + "\n"


def case(cat, kind, s, ref, check, wrong, alt):
    return dict(category=cat, kind=kind, setup=s.done(), reference=ref, check=check, wrong=wrong, alt=alt)


# ---------- A: first push with tracking ----------
def A(w, new, remote, named=True, current=True):
    s = S(w)
    s.raw(f"git checkout -q -b {q(new)}")
    s.commit(f"Start work on {new}", "n1", [w.fd])
    s.commit(f"More work on {new}", "n2", [w.fe])
    if not current:
        s.raw("git checkout -q main")
    s.dirty()
    other = w.r2 if remote == "origin" else "origin"
    target = new if named else "HEAD"
    return case("push-track", "changes", s, f"git push -u {remote} {rq(target)}",
                chk("same wt", "same lrefs", "same idx",
                    f'[[ "$(up {q(new)})" == {q(remote + "/" + new)} ]]',
                    f'[[ "$(rref {remote} {q(new)})" == "$(k n2)" ]]',
                    f"! rref {other} {q(new)} >/dev/null",
                    f'same_but rrefs {q("refs/heads/" + new + " ")}'),
                f"git push {remote} {rq(new)}", f"git push --set-upstream {remote} {rq(new)}")


# ---------- B: match the remote exactly, or just update ----------
def B(w, mode, branch="main", remote="origin"):
    s = S(w)
    if branch != "main":
        s.raw(f"git checkout -q {q(branch)}")
    s.commit("Tighten the wording", "rem", [w.fd])
    s.raw(f"git push -q {remote} {q(branch)}", "git reset -q --hard HEAD~1",
          f"git update-ref {q('refs/remotes/' + remote + '/' + branch)} HEAD")
    if mode in ("reset", "rebase"):
        s.commit("Local experiment", "loc", [w.fe])
    s.dirty()
    others = f'same_but lrefs {q("refs/heads/" + branch + " ")}'
    if mode == "reset":
        return case("sync-remote", "changes", s, f"git fetch {remote} && git reset --hard {rq(remote + '/' + branch)}",
                    chk(f'[[ "$(git rev-parse HEAD)" == "$(k rem)" ]]', f"head_on {q(branch)}",
                        '[[ -z "$(git status --porcelain -uno)" ]]', f"kept {q(w.un)}", "same rrefs", others),
                    "git reset --hard HEAD", f"git fetch {remote} {rq(branch)} && git reset --hard FETCH_HEAD")
    parts = ['git merge-base --is-ancestor "$(k rem)" HEAD', f"head_on {q(branch)}",
             f"grep -qxF 'staged edit' {q(w.fa)}", f"grep -qxF 'unstaged edit' {q(w.fb)}", f"kept {q(w.un)}",
             "same rrefs", others, '[[ -z "$(git stash list)" ]]']
    if mode == "rebase":
        parts.append("git log --format=%s | grep -qxF 'Local experiment'")
        parts.append('[[ -z "$(git rev-list --merges "$(k rem)"..HEAD)" ]]')
        return case("sync-remote", "changes", s, "git pull --rebase --autostash", chk(*parts),
                    "git pull --rebase", "git stash -q && git pull -q --rebase && git stash pop -q")
    return case("sync-remote", "changes", s, "git pull", chk(*parts),
                f"git fetch {remote} && git reset --hard {rq(remote + '/' + branch)}", f"git pull --ff-only {remote} {rq(branch)}")


# ---------- C: restore a file from before the commit that deleted it ----------
def C(w, path, after):
    s = S(w)
    name = os.path.basename(path)
    s.commit(f"Add {name}", "cadd", [path])
    s.commit(f"Revise {name}", "cmod", [path, w.fs])
    s.raw(f'cp {q(path)} "$E/want"', f"git rm -q {q(path)}")
    s.commit(f"Remove {name}", "cdel")
    later = ["Polish the docs", "Cover one more case", "Reword a heading", "Add a missing check"]
    for i in range(after):
        s.commit(later[i], f"aft{i}", [w.fd if i % 2 else w.fe])
    s.dirty()
    p = rq(path)
    return case("restore-deleted", "changes", s, f'git restore --source="$(git rev-list -n 1 HEAD -- {p})^" -- {p}',
                chk(f'cmp -s {q(path)} "$E/want"', f"same_but wt {q(path)}", "same lrefs", f"same_but st {q(path)}", "same rrefs"),
                f"git checkout HEAD~1 -- {p}",
                f'git checkout "$(git log -1 --format=%H --diff-filter=D -- {p})~1" -- {p}')


# ---------- D: an old version of one file ----------
def D(w, mode, src, file, dest=None):
    s = S(w)
    s.dirty()
    s.raw(f'git rev-parse {q(src)} > "$E/src"')
    spec, f = rq(src + ":" + file), rq(file)
    old = f'"$(git show "$(<"$E/src"):"{q(file)} | shasum)"'
    if mode == "restore":
        return case("old-version", "changes", s, f"git restore --source={rq(src)} -- {f}",
                    chk(f'[[ {old} == "$(shasum < {q(file)})" ]]', f"same_but wt {q(file)}", "same lrefs",
                        f"same_but st {q(file)}", "head_on main", "same rrefs"),
                    f"git checkout {rq(src)}", f"git checkout {rq(src)} -- {f}")
    if mode == "print":
        return case("old-version", "reports", s, f"git show {spec}",
                    chk("clean", f'[[ "$(print -r -- "$out" | shasum)" == {old} ]]'),
                    f"cat {f}", f"git cat-file -p {spec}")
    return case("old-version", "changes", s, f"git show {spec} > {rq(dest)}",
                chk(f'[[ -f {q(dest)} && "$(shasum < {q(dest)})" == {old} ]]', f"same_but wt {q(dest)}", "same lrefs", "same idx", "same rrefs"),
                f"git restore --source={rq(src)} -- {f}", f"git cat-file -p {spec} > {rq(dest)}")


# ---------- E: squash the last N commits ----------
def E(w, n, msg, extra, branch="main"):
    s = S(w)
    if branch != "main":
        s.raw(f"git checkout -q {q(branch)}")
    files = [w.fe, w.fd, w.fc, w.fs, w.fa]
    for i in range(extra):
        s.commit(f"wip step {i + 1}", f"x{i}", [files[i % 5]])
    s.raw(f'git rev-parse HEAD~{n} > "$E/base"', "git rev-parse 'HEAD^{tree}' > \"$E/tree\"")
    s.dirty(staged=False)
    return case("squash", "changes", s, f"git reset --soft HEAD~{n} && git commit -m {q(msg)}",
                chk('[[ "$(git rev-parse HEAD~1)" == "$(<"$E/base")" ]]',
                    "[[ \"$(git rev-parse 'HEAD^{tree}')\" == \"$(<\"$E/tree\")\" ]]",
                    f'[[ "$(git log -1 --format=%B)" == {q(msg)} ]]', "same wt", "same st", "same rrefs",
                    f'same_but lrefs {q("refs/heads/" + branch + " ")}', f"head_on {q(branch)}"),
                f"git reset --soft HEAD~{n - 1} && git commit -m {q(msg)}",
                f"git reset --soft \"$(git commit-tree -p HEAD~{n} -m {q(msg)} 'HEAD^{{tree}}')\"")


# ---------- F: search history, messages or current files ----------
def F(w, mode, ident, topic, add=None, mod=None, regex=None):
    s = S(w)
    add = add or f"{ident} = 1"
    mod = mod or f"{ident} = 2"
    if mode.startswith("gg"):
        s.line(f"Introduce {topic}", "add", w.fc, add)
        s.line(f"Extend {topic}", "add2", w.fe, mod)
        s.line(f"Mention {topic} in the docs", "add3", w.fd, add)
        s.raw(f"grep -vF -- {q(add)} {q(w.fd)} > \"$E/tmp\"", f"mv \"$E/tmp\" {q(w.fd)}")
        s.commit("Take the mention out of the docs", "del")
        s.dirty()
        term = ident.lower() if mode == "gg-i" else ident
        flags = {"gg": "-n", "gg-l": "-l", "gg-i": "-n -i"}[mode]
        return case("search", "reports", s, f"git grep {flags} {rq(term)}",
                    chk("clean", f"inout {q(w.fc)}", f"inout {q(w.fe)}", f"! inout {q(w.fd)}", f"! inout {q(w.fs)}"),
                    f"git log --oneline -S{rq(term)}", f"git grep {'-i ' if mode == 'gg-i' else ''}--name-only {rq(term)}")
    msg_word = ident.capitalize() if mode == "grep-i" else ident
    s.line(f"Introduce {topic}", "add", w.fc, add)
    s.commit(f"Explain {msg_word} to newcomers", "msg", [w.fd])
    s.raw(f"grep -vF -- {q(add)} {q(w.fc)} > \"$E/tmp\"", f"mv \"$E/tmp\" {q(w.fc)}", f"ap {q(w.fc)} {q(mod)}")
    s.commit(f"Adjust {topic}", "mod")
    s.commit("Unrelated cleanup", "oth", [w.fe])
    s.raw(f"grep -vF -- {q(mod)} {q(w.fc)} > \"$E/tmp\"", f"mv \"$E/tmp\" {q(w.fc)}")
    s.commit(f"Drop {topic}", "del")
    if mode == "S-all":
        s.raw(f"git checkout -q {q(w.b3)}")
        s.line(f"Try {topic} on the side", "ob", w.fs, add)
        s.raw("git checkout -q main")
    s.dirty()
    S_, G_, P_ = f"-S{rq(ident)}", f"-G{rq(regex or ident)}", f"--grep={rq(ident)}"
    if mode == "S":
        return case("search", "reports", s, f"git log --oneline {S_}",
                    chk("clean", "has add", "has del", "! has mod", "! has msg", "! has oth", "! has m4"),
                    f"git log --oneline {P_}", f"git log {S_} --format='%h %s'")
    if mode == "S-all":
        return case("search", "reports", s, f"git log --oneline --all {S_}",
                    chk("clean", "has add", "has del", "has ob", "! has mod", "! has msg", "! has oth"),
                    f"git log --oneline {S_}", f"git log --all {S_} --format='%h %s'")
    if mode == "G":
        return case("search", "reports", s, f"git log --oneline {G_}",
                    chk("clean", "has add", "has mod", "has del", "! has msg", "! has oth", "! has m4"),
                    f"git log --oneline -S{rq(regex or ident)}", f"git log {G_} --format='%h %s'")
    icase = "-i " if mode == "grep-i" else ""
    return case("search", "reports", s, f"git log --oneline {icase}{P_}",
                chk("clean", "has msg", "! has add", "! has mod", "! has del", "! has oth", "! has m4"),
                f"git log --oneline {P_}" if icase else f"git log --oneline {S_}",
                f"git log {icase}{P_} --format=%s")


# ---------- G: undo the last commit ----------
def G(w, mode, n=1, branch="main"):
    s = S(w)
    if branch != "main":
        s.raw(f"git checkout -q {q(branch)}")
    s.commit("Earlier local step", "prev", [w.fd])
    s.commit("Half finished change", "last", [w.fe, w.fs])
    s.raw(f'git rev-parse HEAD~{n} > "$E/to"')
    s.dirty()
    moved = ['[[ "$(git rev-parse HEAD)" == "$(<"$E/to")" ]]', f"head_on {q(branch)}",
             f'same_but lrefs {q("refs/heads/" + branch + " ")}', "same rrefs"]
    if mode == "soft":
        return case("undo-commit", "changes", s, f"git reset --soft HEAD~{n}", chk(*moved, "same wt", "same idx"),
                    f"git reset --hard HEAD~{n}", f"git reset --soft @~{n}")
    if mode == "mixed":
        return case("undo-commit", "changes", s, f"git reset HEAD~{n}",
                    chk(*moved, "same wt", f"git diff --cached --quiet -- {q(w.fe)} {q(w.fs)}"),
                    f"git reset --soft HEAD~{n}", f"git reset -q --mixed @~{n}")
    return case("undo-commit", "changes", s, f"git reset --hard HEAD~{n}",
                chk(*moved, '[[ -z "$(git status --porcelain -uno)" ]]', f"kept {q(w.un)}"),
                f"git reset --soft HEAD~{n}", f"git reset -q --hard @~{n}")


# ---------- H: amend ----------
def H(w, mode, msg=None, branch="main"):
    s = S(w)
    if branch != "main":
        s.raw(f"git checkout -q {q(branch)}")
    s.commit("Half finished chnage", "last", [w.fe, w.fs])
    s.raw('git rev-parse HEAD~1 > "$E/parent"', "git rev-parse 'HEAD^{tree}' > \"$E/tree\"")
    s.dirty()
    tree = "\"$(git rev-parse 'HEAD^{tree}')\""
    common = ['[[ "$(git rev-parse HEAD~1)" == "$(<"$E/parent")" ]]', '[[ "$(git rev-parse HEAD)" != "$(<"$E/head")" ]]',
              "same wt", "same rrefs", f'same_but lrefs {q("refs/heads/" + branch + " ")}', f"! git diff --quiet -- {q(w.fb)}"]
    if mode == "msg":
        return case("amend", "changes", s, f"git commit --amend --only -m {q(msg)}",
                    chk(f'[[ "$(git log -1 --format=%B)" == {q(msg)} ]]', f'[[ {tree} == "$(<"$E/tree")" ]]', "same idx", "same st", *common),
                    f"git commit --amend -m {q(msg)}",
                    f"git reset -q --soft \"$(git commit-tree -p HEAD~1 -m {q(msg)} 'HEAD^{{tree}}')\"")
    if mode == "add":
        return case("amend", "changes", s, "git commit --amend --no-edit",
                    chk("[[ \"$(git log -1 --format=%B)\" == 'Half finished chnage' ]]", f'[[ {tree} == "$(<"$E/idx")" ]]', *common),
                    "git commit --amend -a --no-edit", "git commit -q --amend -C HEAD")
    return case("amend", "changes", s, f"git commit --amend -m {q(msg)}",
                chk(f'[[ "$(git log -1 --format=%B)" == {q(msg)} ]]', f'[[ {tree} == "$(<"$E/idx")" ]]', *common),
                f"git commit --amend --only -m {q(msg)}", f"git commit -q --amend --message={q(msg)}")


# ---------- I: unstage versus discard ----------
def I(w, mode, file=None):
    s = S(w)
    for f in (w.fa, w.fd, w.fc):
        s.raw(f"ap {q(f)} 'staged edit'")
    s.raw(f"git add {q(w.fa)} {q(w.fd)} {q(w.fc)}")
    for f in (w.fc, w.fb, w.fe):
        s.raw(f"ap {q(f)} 'unstaged edit'")
    s.raw(f"print -r -- 'untracked work' > {q(w.un)}")
    s.record()
    f, qf = rq(file or "."), q(file or ".")
    cat, base = "unstage-discard", ["same lrefs", "same rrefs", f"kept {q(w.un)}"]
    if mode == "unstage":
        other = w.fd if file != w.fd else w.fa
        return case(cat, "changes", s, f"git restore --staged -- {f}",
                    chk(f"git diff --cached --quiet -- {qf}", f"! git diff --cached --quiet -- {q(other)}", "same wt", *base),
                    f"git restore -- {f}", f"git reset -q -- {f}")
    if mode == "unstage-all":
        return case(cat, "changes", s, "git restore --staged .", chk("git diff --cached --quiet", "same wt", *base),
                    "git restore .", "git reset -q")
    if mode == "discard":
        return case(cat, "changes", s, f"git restore -- {f}",
                    chk(f"git diff --quiet -- {qf}", f"same_but wt {qf}", "same idx", *base),
                    "git restore .", f"git checkout -- {f}")
    if mode == "discard-all":
        return case(cat, "changes", s, "git restore .", chk("git diff --quiet", "same idx", *base),
                    "git restore --staged .", "git checkout -- .")
    if mode == "both":
        return case(cat, "changes", s, f"git restore --staged --worktree -- {f}",
                    chk(f"git diff --quiet HEAD -- {qf}", f"same_but wt {qf}", f"! git diff --cached --quiet -- {q(w.fa)}", *base),
                    f"git restore -- {f}", f"git checkout HEAD -- {f}")
    raise ValueError(mode)


# ---------- J: compare ----------
def J(w, mode):
    s = S(w)
    s.dirty()
    a, b, g = q(w.fa), q(w.fb), q(w.fg)
    b2 = rq(w.b2)
    table = {
        "staged": ("git diff --staged", [f"inout {a}", f"! inout {b}"], "git diff", "git diff --cached --stat"),
        "unstaged": ("git diff", [f"inout {b}", f"! inout {a}"], "git diff --staged", "git diff --stat"),
        "head": ("git diff HEAD", [f"inout {a}", f"inout {b}"], "git diff", "git diff --stat HEAD"),
        "wt-branch": (f"git diff {b2}", [f"inout {b}", f"inout {g}"], f"git diff main {b2}", f"git diff --stat {b2}"),
        "branches": (f"git diff main {b2}", [f"inout {g}", f"! inout {b}"], f"git diff {b2}", f"git diff --stat main..{b2}"),
        "since-fork": (f"git diff main...{b2}", [f"inout {g}", f"! inout {a}", f"! inout {b}"], f"git diff main {b2}",
                       f'git diff "$(git merge-base main {b2})" {b2}'),
    }
    ref, parts, wrong, alt = table[mode]
    return case("compare", "reports", s, ref, chk("clean", *parts), wrong, alt)


# ---------- K: what a commit changed in one file ----------
def K(w, rev, key, file, other):
    s = S(w)
    s.dirty()
    r, f = rq(rev), rq(file)
    return case("show-file", "reports", s, f"git show {r} -- {f}",
                chk("clean", f"inout {q(f'+{key} change to {file}')}", f"! inout {q(f'{key} change to {other}')}"),
                f"git show {r}", f"git diff {r}~1 {r} -- {f}")


# ---------- L: commits on one branch and not another ----------
def L(w, have, lack, yes, no, local=0):
    s = S(w)
    for i in range(local):
        s.commit(f"Unpushed local step {i + 1}", f"l{i + 1}", [w.fe])
    s.dirty()
    parts = [f"has {x}" for x in yes] + [f"! has {x}" for x in no]
    return case("branch-diff", "reports", s, f"git log --oneline {rq(lack + '..' + have)}", chk("clean", *parts),
                f"git log --oneline {rq(have + '..' + lack)}", f"git log --format='%h %s' {rq(have)} --not {rq(lack)}")


# ---------- M: rename a branch ----------
def M(w, new, remote_too, current):
    s = S(w)
    old = w.b2
    if current:
        s.raw(f"git checkout -q {q(old)}")
    s.dirty()
    o, n = rq(old), rq(new)
    pats = f'{q("refs/heads/" + old + " ")} {q("refs/heads/" + new + " ")}'
    local = [f"! lref {q(old)} >/dev/null", f'[[ "$(lref {q(new)})" == "$(k b2b)" ]]', "same wt", "same idx", f"same_but lrefs {pats}"]
    full = f"git branch -m {o} {n} && git push -u origin {n} && git push origin --delete {o}"
    if remote_too:
        return case("rename-branch", "changes", s, full,
                    chk(*local, f'[[ "$(rref origin {q(new)})" == "$(k b2b)" ]]', f"! rref origin {q(old)} >/dev/null",
                        f'[[ "$(up {q(new)})" == {q("origin/" + new)} ]]', f"same_but rrefs {pats}"),
                    f"git branch -m {o} {n}",
                    f"git branch -m {o} {n} && git push -q origin {rq(':' + old)} {n} && git branch -q -u {rq('origin/' + new)} {n}")
    ref = f"git branch -m {n}" if current else f"git branch -m {o} {n}"
    return case("rename-branch", "changes", s, ref, chk(*local, "same rrefs"), full, f"git branch --move {o} {n}")


# ---------- N: set, change or remove the upstream ----------
def N(w, mode, branch, target=None, current="main"):
    s = S(w)
    s.raw(f"git push -q {w.r2} {q(w.b2)}")
    for br, key in (("main", "nm"), (w.b2, "nb"), (w.b3, "nc")):
        s.raw(f"git checkout -q {q(br)}")
        s.commit(f"Unpushed work on {br}", key, [w.fe])
    s.raw(f"git checkout -q {q(current)}")
    s.dirty()
    s.raw(f'up {q(current)} > "$E/curup" || true', 'git remote | sort > "$E/remotes"')
    base = ["same rrefs", "same lrefs", "same wt", "same idx", '[[ "$(git remote | sort)" == "$(<"$E/remotes")" ]]']
    if mode == "unset":
        return case("upstream", "changes", s, "git branch --unset-upstream", chk(f'[[ -z "$(up {q(branch)})" ]]', *base),
                    f"git branch -u {w.r2}/{rq(branch)}",
                    f"git config --unset {q('branch.' + branch + '.remote')} && git config --unset {q('branch.' + branch + '.merge')}")
    t = rq(target)
    remote, rbranch = target.split("/", 1)
    parts = [f'[[ "$(up {q(branch)})" == {q(target)} ]]', *base]
    if branch != current:
        parts.append(f'[[ "$(up {q(current)})" == "$(<"$E/curup")" ]]')
    if mode == "named":
        return case("upstream", "changes", s, f"git branch -u {t} {rq(branch)}", chk(*parts),
                    f"git branch -u {t}" if branch != current else f"git push -u {remote} {rq(branch)}",
                    f"git branch --set-upstream-to={t} {rq(branch)}")
    return case("upstream", "changes", s, f"git branch -u {t}", chk(*parts),
                f"git push -u {remote} {rq(branch)}", f"git branch --set-upstream-to={t}")


# ---------- O: fetch and prune ----------
def O(w, mode, remote=None):
    s = S(w)
    r1, r2 = "origin", w.r2
    for r, stale, fresh in ((r1, "old-spike", "review-queue"), (r2, "abandoned-idea", "nightly")):
        s.raw(f"git push -q {r} {q(w.b3)}:refs/heads/{stale}", f'git -C "$HOME/remotes/{r}.git" branch -q -D {stale}',
              f'git -C "$HOME/remotes/{r}.git" branch -q {fresh} main')
    s.dirty()
    ref = lambda name: f"git rev-parse -q --verify refs/remotes/{name} >/dev/null"
    stale = {r1: f"{r1}/old-spike", r2: f"{r2}/abandoned-idea"}
    fresh = {r1: f"{r1}/review-queue", r2: f"{r2}/nightly"}
    base = ["same wt", "same lrefs", "same idx", "same rrefs"]
    if mode == "all":
        return case("fetch-prune", "changes", s, "git fetch --all --prune",
                    chk(*[f"! {ref(stale[r])}" for r in (r1, r2)], *[ref(fresh[r]) for r in (r1, r2)], *base),
                    "git fetch --prune", "git remote update --prune")
    other = r2 if remote == r1 else r1
    if mode == "one":
        return case("fetch-prune", "changes", s, f"git fetch --prune {remote}",
                    chk(f"! {ref(stale[remote])}", ref(fresh[remote]), ref(stale[other]), f"! {ref(fresh[other])}", *base),
                    f"git fetch {remote}", f"git remote update --prune {remote}")
    return case("fetch-prune", "changes", s, f"git remote prune {remote}",
                chk(f"! {ref(stale[remote])}", f"! {ref(fresh[remote])}", ref(stale[other]), *base),
                f"git fetch --prune {remote}", f"git update-ref -d refs/remotes/{stale[remote]}")


W0, W1, W2, W3, W4, W5 = WORLDS
CASES = [
    # A
    ("push my new branch coupon-codes to origin for the first time and have it track the remote branch", A(W0, "coupon-codes", "origin")),
    ("first push of the branch im on, to origin, with tracking set up so a plain pull works afterwards", A(W1, "pricing-table", "origin", named=False)),
    ("Publish the branch csv-flag to the fork remote and make fork/csv-flag its upstream.", A(W2, "csv-flag", "fork")),
    ("new-aliases isn't checked out and was never pushed. send it to gitlab and make it track gitlab/new-aliases", A(W3, "new-aliases", "gitlab", current=False)),
    ("this branch does not exist on mirror yet, push it there and link it so it follows mirror's copy", A(W4, "holiday-effects", "mirror", named=False)),
    ("How do I upload the pagination branch to origin the first time so that its upstream gets configured too?", A(W5, "pagination", "origin")),
    ("Push the current branch to the remote called upstream, not origin, and set it to track the branch there", A(W0, "refund-flow", "upstream", named=False)),
    # B
    ("make main exactly what origin has right now. throw away my local commits and every uncommitted edit, I don't want any of it", B(W1, "reset")),
    ("I messed up json-output. Reset it to match origin/json-output exactly, discarding my commits and my changes.", B(W2, "reset", branch="json-output")),
    ("force my main to be identical to main on the staging remote, local commits and modified files can all go", B(W5, "reset", remote="staging")),
    ("take the latest main from origin and drop everything local, commits and edits both", B(W4, "reset")),
    ("take the latest main from origin but keep everything local, my edits in progress stay", B(W3, "pull")),
    ("Bring feature/login up to date with its remote branch. I am on it and have edits in progress that must survive.", B(W0, "pull", branch="feature/login")),
    ("get the new commits from origin into this branch, dont lose my work in progress", B(W5, "pull")),
    ("I have a local commit on main and origin moved on. Update by replaying my commit on top of origin's, stashing and restoring my uncommitted edits automatically", B(W2, "rebase")),
    # C
    ("bring back utils/currency.py the way it was right before the commit that deleted it", C(W0, "utils/currency.py", 2)),
    ("I deleted \"old banner.html\" in some commit a while back, restore its last version from the history", C(W1, "old banner.html", 3)),
    ("recover internal/legacy.go, it was removed from the repo at some point and I want the content it had just before removal", C(W2, "internal/legacy.go", 1)),
    ("bin/cleanup.sh got deleted a few commits ago (not sure how many). get it back as it was before that", C(W3, "bin/cleanup.sh", 4)),
    ("Could you restore data/regions.csv from the commit just before the one where it was removed?", C(W4, "data/regions.csv", 2)),
    ("undelete lib/cache.js from git history, no idea which commit removed it", C(W5, "lib/cache.js", 3)),
    # D
    ("put utils/helpers.py back to the version in tag v1.0, leave every other file alone", D(W0, "restore", "v1.0", "utils/helpers.py")),
    ("print js/menu.js as it was at the launch tag", D(W1, "print", "launch", "js/menu.js")),
    ("save the v0.3.1 version of internal/parse.go as parse.old.go, don't change the real file", D(W2, "copy", "v0.3.1", "internal/parse.go", "parse.old.go")),
    ("I want bin/backup.sh from the laptop branch in my working copy. only that one file, stay on this branch", D(W3, "restore", "laptop", "bin/backup.sh")),
    ("get report.Rmd back to how it was two commits ago, nothing else should change", D(W4, "restore", "HEAD~2", "report.Rmd")),
    ("replace my CHANGELOG.md with the one from staging/deps-bump, just this file", D(W5, "restore", "staging/deps-bump", "CHANGELOG.md")),
    ("what did the Makefile look like 2 commits back? just show it, do not change anything", D(W1, "print", "HEAD~2", "Makefile")),
    # E
    ("squash my last 3 commits into one commit with the message \"Add coupon support\"", E(W0, 3, "Add coupon support", 3)),
    ("combine the last two commits into a single one called 'Rework footer'", E(W1, 2, "Rework footer", 3)),
    ("last 4 commits on this branch -> one commit, message: Add JSON output flag", E(W2, 4, "Add JSON output flag", 4, branch="json-output")),
    ("fold the 2 most recent commits together. new message should be Tidy backup script", E(W3, 2, "Tidy backup script", 2)),
    ("Please squash the five latest commits into one with the message \"Clean regional data\".", E(W4, 5, "Clean regional data", 6)),
    ("turn my 3 newest commits in to 1 commit, message 'Bump deps and fix lint'", E(W5, 3, "Bump deps and fix lint", 4)),
    # F
    ("which commits added or removed the name apply_discount in the code", F(W0, "S", "apply_discount", "discount logic", "def apply_discount(total):", "def apply_discount(total, rate):")),
    ("which commits mention navToggle in their commit message", F(W1, "grep", "navToggle", "the nav toggle", "function navToggle() {}", "function navToggle(open) {}")),
    ("which tracked files use ParseFlags right now? show the lines with line numbers", F(W2, "gg", "ParseFlags", "flag parsing", "func ParseFlags() {}", "ParseFlags()")),
    ("list every commit whose diff touches a line matching the regex RSYNC_[A-Z]+", F(W3, "G", "RSYNC_OPTS", "rsync options", 'RSYNC_OPTS="-a"', 'RSYNC_OPTS="-a --delete"', regex="RSYNC_[A-Z]+")),
    ("when did the string winsorize enter or leave the code? show those commits", F(W4, "S", "winsorize", "outlier trimming", "x <- winsorize(x)", "x <- winsorize(x, 0.01)")),
    ("show commits that changed any line containing poolSize, also when the line was only edited and the name stayed", F(W5, "G", "poolSize", "the pool size setting", "const poolSize = 5;", "const poolSize = 20;")),
    ("search the commit messages for outlier, ignoring upper and lower case", F(W4, "grep-i", "outlier", "robust statistics", "robust <- TRUE", "robust <- FALSE")),
    ("in which commits, on any branch, was the text stickyHeader added or deleted", F(W1, "S-all", "stickyHeader", "the sticky header", "var stickyHeader = true;", "var stickyHeader = false;")),
    ("just the names of the tracked files that contain DATABASE_URL", F(W5, "gg-l", "DATABASE_URL", "the database url", "process.env.DATABASE_URL", "// needs DATABASE_URL")),
    ("commits with the word clipboard in the commit message", F(W3, "grep", "clipboard", "copy and paste helpers", "alias pb=copy", "alias pb=paste")),
    ("search the tracked files as they are now for todo in any letter case and show the matching lines with their numbers", F(W0, "gg-i", "TODO", "open tasks", "# TODO: handle refunds", "# Todo: test refunds")),
    # G
    ("undo my last commit", G(W0, "soft")),
    ("oops committed too early. take back the last commit but keep everything it had ready to commit again", G(W1, "soft")),
    ("undo the last commit and leave its changes in the working tree, not staged", G(W2, "mixed")),
    ("delete the last commit completely and wipe my uncommitted edits to tracked files too, I want none of it", G(W3, "hard")),
    ("uncommit the last two commits", G(W4, "soft", n=2)),
    ("Undo the most recent commit so that its changes show up as unstaged modifications.", G(W5, "mixed")),
    ("get rid of the last commit on this branch and discard all changes, the ones in it and the uncommitted ones", G(W0, "hard", branch="feature/login")),
    ("I want to redo the last commit. Un-commit it please.", G(W5, "soft", branch="rate-limit")),
    # H
    ("change the last commit's message to \"Fix cart rounding\". I have other stuff staged that must not go into it", H(W0, "msg", "Fix cart rounding")),
    ("add what I have staged to the last commit, keep its message as is", H(W1, "add")),
    ("reword last commit to: Parse flags before config", H(W2, "msg", "Parse flags before config")),
    ("forgot a change, it's staged now. put it into the previous commit without touching the message", H(W3, "add")),
    ("amend the last commit with my staged changes and set its message to 'Winsorize sales outliers'", H(W4, "both", "Winsorize sales outliers")),
    ("typo in the last commit message, it should read \"Add users route\". message only, nothing else goes in", H(W5, "msg", "Add users route")),
    ("fold the staged changes into the last commit, same commit message", H(W2, "add", branch="json-output")),
    # I
    ("unstage app.py but keep my edits to it", I(W0, "unstage", "app.py")),
    ("throw away my uncommitted changes to css/site.css", I(W1, "discard", "css/site.css")),
    ("take everything out of the staging area, don't lose any edits", I(W2, "unstage-all")),
    ("discard all unstaged modifications, keep what is already staged", I(W3, "discard-all")),
    ("revert R/clean.R to the last commit, dropping both the staged and the unstaged changes to it", I(W4, "both", "R/clean.R")),
    ("I git added lib/db.js by mistake, un-add it (the changes should stay in the file)", I(W5, "unstage", "lib/db.js")),
    ("js/menu.js has staged changes plus newer edits on top. drop only the newer unstaged edits and keep the staged version", I(W1, "discard", "js/menu.js")),
    # J
    ("show what's staged for the next commit", J(W0, "staged")),
    ("show the changes I haven't staged yet", J(W1, "unstaged")),
    ("show everything that differs from the last commit, staged or not", J(W2, "head")),
    ("diff my working files, uncommitted edits included, against the laptop branch", J(W3, "wt-branch")),
    ("compare the committed state of main with q3-report, ignore my uncommitted edits", J(W4, "branches")),
    ("what did rate-limit change since it branched off main? show the diff", J(W5, "since-fork")),
    ("what exactly would go in if I committed right now?", J(W4, "staged")),
    ("diff of all my uncommitted work against HEAD", J(W0, "head")),
    # K
    ("what did the commit tagged v1.0 change in README.md? only that file", K(W0, "v1.0", "m2", "README.md", "tests/test_cart.py")),
    ("show me the changes the commit before the last one made to js/menu.js", K(W1, "HEAD~1", "m3", "js/menu.js", "about.html")),
    ("in the latest commit, what changed in cmd/root.go specifically", K(W2, "HEAD", "m4", "cmd/root.go", "main.go")),
    ("show the diff for \"bin/sync photos.sh\" from the tip commit of laptop", K(W3, "laptop", "b2b", "bin/sync photos.sh", "tmux.conf")),
    ("what did the last commit on deps-bump do to CHANGELOG.md", K(W5, "deps-bump", "b3a", "CHANGELOG.md", "server.js")),
    # L
    ("list the commits that are on feature/login but not on main", L(W0, "feature/login", "main", ["b2a", "b2b"], ["m2", "m3", "m4"])),
    ("which commits does main have that redesign doesn't?", L(W1, "main", "redesign", ["m3", "m4"], ["m2", "b2a", "b2b"])),
    ("show the commits on main I haven't pushed to origin/main yet", L(W2, "main", "origin/main", ["l1", "l2"], ["m4", "m3"], local=2)),
    ("commits in gitlab/experiment that are missing from my main", L(W3, "gitlab/experiment", "main", ["b3a"], ["m3", "m4"])),
    ("what commits are in fix-units that q3-report lacks", L(W4, "fix-units", "q3-report", ["m3", "b3a"], ["b2a", "b2b", "m4", "m2"])),
    ("List commits reachable from rate-limit and not from main, one per line.", L(W5, "rate-limit", "main", ["b2a", "b2b"], ["m2", "m4"])),
    # M
    ("rename branch feature/login to feature/sign-in, both locally and on origin", M(W0, "feature/sign-in", True, False)),
    ("rename my local branch redesign to redesign-2025, leave the remotes alone", M(W1, "redesign-2025", False, False)),
    ("I'm on json-output. Rename it to output-formats here and on origin: new name pushed with tracking, old name deleted there.", M(W2, "output-formats", True, True)),
    ("rename the branch i'm on to work-laptop (local only)", M(W3, "work-laptop", False, True)),
    ("branch rate-limit should be called throttling everywhere, in my repo and on origin", M(W5, "throttling", True, False)),
    # N
    ("make this branch track upstream/main instead of origin/main, don't push anything", N(W0, "cur", "main", "upstream/main")),
    ("set the upstream of typo-fixes to backup/typo-fixes (I'm on a different branch)", N(W1, "named", "typo-fixes", "backup/typo-fixes")),
    ("stop the current branch from tracking any remote branch", N(W2, "unset", "main")),
    ("change the upstream of the branch I have checked out to gitlab/laptop, no pushing", N(W3, "cur", "laptop", "gitlab/laptop", current="laptop")),
    ("fix-units has no upstream configured, point it at mirror/fix-units. it is not the checked out branch", N(W4, "named", "fix-units", "mirror/fix-units")),
    # O
    ("fetch from origin and drop the remote-tracking branches that were deleted there. don't touch the other remote", O(W0, "one", "origin")),
    ("update from backup only, pruning stale backup/* branches", O(W1, "one", "backup")),
    ("fetch every remote and prune dead tracking branches on all of them", O(W5, "all")),
    ("remove stale remote-tracking refs for origin without downloading anything new", O(W4, "prune", "origin")),
]


def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else len(CASES)
    outs = {"ref": os.path.join(JOB, "cases", "train", "gitgap.jsonl"), "wrong": os.path.join(HERE, "wrong.jsonl"), "alt": os.path.join(HERE, "alt.jsonl")}
    files = {name: open(path, "w") for name, path in outs.items()}
    for number, (request, built) in enumerate(CASES[:limit], 1):
        row = dict(id=f"gitgap-{number:04d}", category=built["category"], request=request, setup=built["setup"],
                   reference=built["reference"], check=built["check"], kind=built["kind"])
        files["ref"].write(json.dumps(row) + "\n")
        for name in ("wrong", "alt"):
            files[name].write(json.dumps(dict(row, reference=built[name])) + "\n")
    for f in files.values():
        f.close()
    print(len(CASES[:limit]), "cases written")


main()
