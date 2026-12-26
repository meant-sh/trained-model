"""World D: a thesis repo. Remotes: origin, mirror."""
from lib import case, ST, q

W = "D"
MAIN = "^refs/heads/main "
RAW = '"data/raw dump.csv"'
CH2 = """git switch -q -c chapter-2 HEAD~1
mk paper/results.tex $'\\\\section{Results}\\nMoisture fell with slope.'; git add -A; ci -m 'Start results chapter'
ap paper/results.tex 'See Table 2.'; git add -A; ci -m 'Reference table 2'
sv ch2 chapter-2
"""
STALE = """git branch old-figs HEAD~2; git push -q origin old-figs; git push -q mirror old-figs; git branch -q -D old-figs
git --git-dir=$HOME/remotes/origin.git branch -q -D old-figs; git --git-dir=$HOME/remotes/mirror.git branch -q -D old-figs
"""
STASH2 = "ap paper/intro.tex 'Abstract: rewrite me.'; tick; git stash push -q -m 'wip abstract rewrite' -- paper/intro.tex"

case(W, "commit", "add 'data/raw dump.csv' to the repo and commit it as 'Add raw survey dump', nothing else",
     "git add 'data/raw dump.csv' && git commit -m 'Add raw survey dump'",
     ["eq \"$(subj HEAD)\" 'Add raw survey dump'", "eq \"$(files HEAD)\" 'data/raw dump.csv'", "is HEAD~1 HEAD",
      "status_is ' M TODO.md' '?? paper/appendix.tex'"],
     "git add . && git commit -q -m 'Add raw survey dump'", "git add -- \"data/raw dump.csv\" && git commit -q -m \"Add raw survey dump\" -- \"data/raw dump.csv\"",
     refs=MAIN)

case(W, "remote", "fetch from origin only, and prune the branches that are gone there",
     "git fetch --prune origin",
     ["noref refs/remotes/origin/old-figs", "eq \"$(git rev-parse -q --verify refs/remotes/origin/review)\" \"$(cat $E/rev.review)\"", ST(W)],
     "git fetch -q --all --prune", "git remote update --prune origin",
     pre=STALE + "git branch review HEAD~1; sv review review; git push -q origin review; git branch -q -D review; git update-ref -d refs/remotes/origin/review",
     refs="^refs/remotes/origin/(old-figs|review) ")

case(W, "dry-run", "show me which remote-tracking branches would get pruned for origin, but don't prune them yet",
     "git remote prune --dry-run origin",
     ["cat $MEANT_STDOUT $MEANT_STDERR | grep -q 'old-figs'", "! cat $MEANT_STDOUT $MEANT_STDERR | grep -q 'mirror/old-figs'", ST(W)],
     "git remote prune origin", "git fetch --prune --dry-run origin",
     pre=STALE, kind="reports")

case(W, "remote", "make origin/chapter-2 the upstream of this branch, no push needed",
     "git branch -u origin/chapter-2",
     ["eq \"$(git rev-parse --abbrev-ref 'chapter-2@{upstream}' 2>/dev/null)\" origin/chapter-2", "on chapter-2", ST(W)],
     "git branch -u origin/main", "git branch --set-upstream-to=origin/chapter-2 chapter-2",
     pre=CH2 + "git push -q origin chapter-2")

case(W, "remote", "force push chapter-2 to origin, but safely: it must not overwrite anything a coauthor pushed there since my last fetch",
     "git push --force-with-lease origin chapter-2",
     ["[[ $MEANT_STATUS != 0 ]]", "grep -q 'stale info' $MEANT_STDERR", "eq \"$(rref origin refs/heads/chapter-2)\" \"$(cat $E/rev.theirs)\"", ST(W)],
     "git push --force origin chapter-2", "git push --force-with-lease=chapter-2 origin chapter-2",
     pre=CH2 + """git push -q origin chapter-2
git switch -q -c theirs; ap paper/refs.bib '@book{coauthor2024}'; git add -A; ci -m 'Coauthor: add a reference'; sv theirs theirs
git push -q origin theirs; git --git-dir=$HOME/remotes/origin.git update-ref refs/heads/chapter-2 refs/heads/theirs
git --git-dir=$HOME/remotes/origin.git branch -q -D theirs; git update-ref -d refs/remotes/origin/theirs
git switch -q chapter-2; git branch -q -D theirs
ap paper/results.tex 'See also Table 3.'; git add -A; tick; git commit -q --amend -m 'Reference tables 2 and 3'""")

case(W, "tag", "delete the draft-1 tag here and on origin too",
     "git tag -d draft-1 && git push origin --delete draft-1",
     ["noref refs/tags/draft-1", "! rref origin refs/tags/draft-1 >/dev/null", ST(W)],
     "git tag -d draft-1", "git push -q origin :refs/tags/draft-1 && git tag -d draft-1",
     pre="git tag draft-1 HEAD~2; git tag draft-2 HEAD~1; git push -q origin draft-1 draft-2; git push -q mirror draft-1 draft-2",
     origin="^refs/tags/draft-1 ", refs="^refs/tags/draft-1 ")

case(W, "tag", "the 'submitted' tag needs to go to mirror. only that tag",
     "git push mirror submitted",
     ["eq \"$(rref mirror refs/tags/submitted)\" \"$(git rev-parse refs/tags/submitted)\"", ST(W)],
     "git push -q mirror --tags", "git push -q mirror refs/tags/submitted",
     pre="tick; git tag -a submitted -m 'Sent to committee'; git tag draft-3 HEAD~1", r2="^refs/tags/submitted ")

case(W, "ignore", "ignore all .bbl files from now on",
     "echo '*.bbl' >> .gitignore",
     ["git check-ignore -q paper/thesis.bbl", "git check-ignore -q thesis.pdf", "git check-ignore -q paper/intro.aux",
      "git check-ignore -q output/fig1.png", "! git check-ignore -q paper/appendix.tex", "! git check-ignore -q paper/refs.bib",
      "[[ -f paper/thesis.bbl ]]", "eq \"$(st | grep -v ' .gitignore$')\" \"$(cat $E/st)\"", "is HEAD HEAD"],
     "echo '*.bbl' > .gitignore", "printf '%s\\n' '*.bbl' >> .gitignore",
     post="mk paper/thesis.bbl '\\begin{thebibliography}{1}'; git status --porcelain --untracked-files=all | grep -v thesis.bbl > $E/st",
     changed=[".gitignore"])

case(W, "ignore", "Ignore my notes/ folder just for me on this machine. The shared .gitignore must stay untouched.",
     "echo 'notes/' >> .git/info/exclude",
     ["git check-ignore -q notes/meeting.txt", "[[ -f notes/meeting.txt ]]", "! git check-ignore -q paper/appendix.tex", ST(W), "is HEAD HEAD"],
     "echo 'notes/' >> .gitignore", "print 'notes/' >> \"$(git rev-parse --git-path info/exclude)\"",
     post="mk notes/meeting.txt 'Okafor: narrow the scope'")

case(W, "untrack", "stop tracking the analysis/cache folder but leave the files where they are",
     "git rm -r --cached analysis/cache",
     [ST(W, "D  analysis/cache/a.rds", "D  analysis/cache/b.rds", "?? analysis/cache/a.rds", "?? analysis/cache/b.rds"), "is HEAD HEAD"],
     "git rm -r -q analysis/cache", "git rm -r -q --cached -- analysis/cache/",
     pre="mk analysis/cache/a.rds 'RDS-A'; mk analysis/cache/b.rds 'RDS-B'; git add -A; ci -m 'Add cache by mistake'")

case(W, "clean", "i want delete only the ignored build leftovers (aux, pdf, output folder), not my untracked drafts",
     "git clean -fdX",
     ["[[ ! -e paper/intro.aux && ! -e thesis.pdf && ! -e output ]]", ST(W), "is HEAD HEAD"],
     "git clean -fdxq", "rm -r paper/intro.aux thesis.pdf output",
     changed=["paper/intro.aux", "thesis.pdf", "output/fig1.png"])

case(W, "clean", "remove the untracked files and folders inside paper/ only",
     "git clean -fd paper/",
     ["[[ ! -e paper/appendix.tex && ! -e paper/old-notes.txt && ! -e paper/figs ]]", "status_is ' M TODO.md' '?? " + RAW + "'", "is HEAD HEAD"],
     "git clean -fdq", "git clean -f -d -q -- paper",
     post="mk paper/old-notes.txt 'cut section 4?'; mk paper/figs/tmp.png 'PNGTMP'",
     changed=["paper/appendix.tex", "paper/old-notes.txt", "paper/figs/tmp.png"])

case(W, "staging", "rename analysis/plot.R to analysis/figures.R so that git records it as a rename",
     "git mv analysis/plot.R analysis/figures.R",
     [ST(W, "R  analysis/plot.R -> analysis/figures.R"), "is HEAD HEAD"],
     "mv analysis/plot.R analysis/figures.R", "mv analysis/plot.R analysis/figures.R && git add analysis/plot.R analysis/figures.R",
     changed=["analysis/plot.R"])

case(W, "stash", "pop the sampling paragraph stash (not the newest one)",
     "git stash pop 'stash@{1}'",
     ["stash_minus 2", "eq \"$(git stash list | wc -l | tr -d ' ')\" 1", ST(W, " M paper/methods.tex"),
      "grep -q 'stratified by slope' paper/methods.tex", "is HEAD HEAD"],
     "git stash pop -q", "git stash apply -q 'stash@{1}' && git stash drop -q 'stash@{1}'",
     post=STASH2, changed=["paper/methods.tex"], refs="^refs/stash ", stashchg=True)

case(W, "stash", "stash my edit to TODO.md, label it 'todo reshuffle'",
     "git stash push -m 'todo reshuffle' -- TODO.md",
     ["stash_plus", "git stash list | head -1 | grep -q 'todo reshuffle'", "eq \"$(git stash show --name-only 'stash@{0}')\" TODO.md",
      ST(W, dirty=False), "is HEAD HEAD"],
     "git restore TODO.md", "git stash push -q -m 'todo reshuffle'",
     changed=["TODO.md"], refs="^refs/stash ", stashchg=True)

case(W, "stash", "turn my stash into a new branch called sampling, with the stashed change applied there",
     "git stash branch sampling",
     ["on sampling", "is HEAD HEAD", "is main HEAD", "noref refs/stash", ST(W, " M paper/methods.tex"),
      "grep -q 'stratified by slope' paper/methods.tex"],
     "git switch -q -c sampling", "git switch -q -c sampling && git stash pop -q",
     changed=["paper/methods.tex"], refs="^refs/(stash|heads/sampling) ", stashchg=True)

case(W, "rebase", "rebase this branch onto main and carry my uncommitted TODO.md edit through it",
     "git rebase --autostash main",
     ["on chapter-2", "git merge-base --is-ancestor main HEAD", "eq \"$(git rev-list --count main..HEAD)\" 2",
      "eq \"$(git rev-list --count --merges main..HEAD)\" 0", "eq \"$(subj HEAD)\" 'Reference table 2'", "is main main", ST(W), "idle"],
     "git stash -q && git rebase -q main", "git stash -q && git rebase -q main && git stash pop -q",
     pre="sv main main\n" + CH2, refs="^refs/heads/chapter-2 ")

case(W, "merge", "bring the latest main into this branch with a merge, not a rebase",
     "git merge --no-edit main",
     ["on chapter-2", "is 'HEAD^1' ch2", "is 'HEAD^2' main", "is main main", ST(W), "idle"],
     "git switch -q main && git merge -q --no-edit chapter-2", "git merge -q -m 'Merge main into chapter-2' main",
     pre="sv main main\n" + CH2, refs="^refs/heads/chapter-2 ")

case(W, "tag", "tag the 'Add bibliography' commit as refs-added (a plain lightweight tag is fine)",
     "git tag refs-added HEAD~2",
     ["is refs-added bib", ST(W)],
     "git tag refs-added", "git tag refs-added ':/Add bibliography'",
     pre="sv bib HEAD~2", refs="^refs/tags/refs-added ")

case(W, "tag", "the submitted tag is one commit too far. move it back to the commit before HEAD",
     "git tag -f submitted HEAD~1",
     ["is submitted par", "is HEAD HEAD", ST(W)],
     "git reset -q --hard HEAD~1", "git tag -d submitted && git tag submitted 'HEAD^'",
     pre="git tag submitted; sv par HEAD~1", refs="^refs/tags/submitted ")

case(W, "remote", "push main to mirror as a branch called snapshot-march",
     "git push mirror main:snapshot-march",
     ["eq \"$(rref mirror refs/heads/snapshot-march)\" \"$(cat $E/rev.HEAD)\"", ST(W)],
     "git push -q mirror main", "git push -q mirror HEAD:refs/heads/snapshot-march",
     r2="^refs/heads/snapshot-march ", refs="^refs/remotes/mirror/snapshot-march ")

case(W, "remote", "add ~/remotes/advisor.git as a remote called advisor and fetch it",
     "git remote add -f advisor ~/remotes/advisor.git",
     ["eq \"${$(git remote get-url advisor)%/}\" \"$HOME/remotes/advisor.git\"",
      "eq \"$(git rev-parse -q --verify refs/remotes/advisor/comments)\" \"$(cat $E/rev.comments)\"", ST(W)],
     "git remote add advisor ~/remotes/advisor.git", "git remote add advisor ~/remotes/advisor.git && git fetch -q advisor",
     pre="""git init -q --bare $HOME/remotes/advisor.git
git switch -q -c comments; ap paper/intro.tex '% Okafor: cite Lee here'; git add -A; ci -m 'Advisor comments'; sv comments comments
git push -q $HOME/remotes/advisor.git comments; git switch -q main; git branch -q -D comments""",
     refs="^refs/remotes/advisor/", rem="^advisor\t")

case(W, "discard", "throw away every uncommitted change to tracked files, staged or not. leave the untracked files alone",
     "git reset --hard",
     [ST(W, dirty=False), "git diff --quiet HEAD", "is HEAD HEAD"],
     "git reset -q --hard && git clean -fdq", "git restore --staged --worktree .",
     post="ap paper/intro.tex 'A false start.'; git add paper/intro.tex", changed=["TODO.md", "paper/intro.tex"])

case(W, "commit", "analysis/plot.R shouldn't have been part of the last commit. Take it out of that commit but keep my change to it in the working tree.",
     "git restore --source=HEAD~1 --staged analysis/plot.R && git commit --amend --no-edit",
     ["eq \"$(subj HEAD)\" 'Update results'", "eq \"$(files HEAD)\" data/results.csv", "is HEAD~1 par",
      "eq \"$(git rev-list --count HEAD)\" 6", ST(W, " M analysis/plot.R")],
     "git rm -q --cached analysis/plot.R && git commit -q --amend --no-edit",
     "git reset -q --soft HEAD~1 && git restore --staged analysis/plot.R && git commit -q -C ORIG_HEAD",
     pre="sv par HEAD; ap data/results.csv '3,0.25'; ap analysis/plot.R 'abline(h = 0.3)'; git add -A; ci -m 'Update results'",
     refs=MAIN)

case(W, "dry-run", "show me what `git add .` would stage here, without staging anything",
     "git add --dry-run .",
     ["grep -q 'TODO.md' $MEANT_STDOUT", "grep -q 'paper/appendix.tex' $MEANT_STDOUT", "grep -q 'raw dump.csv' $MEANT_STDOUT",
      "! grep -q 'thesis.pdf' $MEANT_STDOUT", ST(W), "is HEAD HEAD"],
     "git add .", "git add -n -A",
     kind="reports")
