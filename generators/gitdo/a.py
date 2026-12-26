"""World A: a small Python web app. Remotes: origin, backup."""
from lib import case, ST, q

W = "A"
MAIN = "^refs/heads/main "
FEAT = """git switch -q -c feature/export
mk src/export.py $'import csv\\n\\ndef export(rows):\\n    return rows'; git add -A; ci -m 'Add CSV export'
ap src/export.py '# dates are ISO 8601'; git add -A; ci -m 'Export dates as ISO'
git switch -q main; sv feat feature/export
"""

case(W, "commit", "commit just src/app.py with the message Fix login redirect, leave my other edits alone",
     "git add src/app.py && git commit -m 'Fix login redirect'",
     ["eq \"$(subj HEAD)\" 'Fix login redirect'", "eq \"$(files HEAD)\" src/app.py", "is HEAD~1 HEAD",
      ST(W, " M src/config.py")],
     "git commit -am 'Fix login redirect'", "git commit -m 'Fix login redirect' -- src/app.py",
     post="ap src/app.py '# redirect to /issues after login'; ap src/config.py 'TIMEOUT = 30'", refs=MAIN)

case(W, "commit", "Commit all my changes to tracked files as \"Polish wording\". Don't add the new files yet.",
     "git commit -am 'Polish wording'",
     ["eq \"$(subj HEAD)\" 'Polish wording'", "eq \"$(files HEAD)\" $'README.md\\nsrc/app.py'", "is HEAD~1 HEAD",
      ST(W, dirty=False)],
     "git add -A && git commit -m 'Polish wording'", "git add -u && git commit -m 'Polish wording'",
     post="ap src/app.py '# wording pass'", refs=MAIN)

case(W, "commit", "the last commit message is too vague, change it to: Add user guide for admins",
     "git commit --amend -m 'Add user guide for admins'",
     ["eq \"$(subj HEAD)\" 'Add user guide for admins'", "git diff --quiet $(cat $E/rev.HEAD) HEAD", "is HEAD~1 par",
      "eq \"$(git rev-list --count HEAD)\" 5", ST(W)],
     "git commit -a --amend -m 'Add user guide for admins'", "git commit --amend --only -m 'Add user guide for admins'",
     pre="sv par HEAD~1", refs=MAIN)

case(W, "commit", "I forgot docs/faq.md in the last commit. Add it to that commit without changing the message.",
     "git add docs/faq.md && git commit --amend --no-edit",
     ["eq \"$(subj HEAD)\" 'Add user guide'", "eq \"$(files HEAD)\" $'docs/faq.md\\ndocs/guide.md'", "is HEAD~1 par",
      "eq \"$(git rev-list --count HEAD)\" 5", ST(W)],
     "git add docs/faq.md && git commit -m 'Add user guide'", "git add docs/faq.md && git commit --amend -C HEAD",
     pre="sv par HEAD~1", post="mk docs/faq.md $'# FAQ\\n\\nHow do I reopen an issue?'", refs=MAIN)

case(W, "staging", "take src/config.py back out of staging but keep the edit",
     "git restore --staged src/config.py",
     [ST(W, "M  src/app.py", " M src/config.py"), "is HEAD HEAD"],
     "git reset -q", "git reset -q HEAD -- src/config.py",
     post="ap src/app.py '# staged on purpose'; ap src/config.py 'TIMEOUT = 30'; git add src/app.py src/config.py")

case(W, "discard", "throw away what I changed in src/config.py",
     "git restore src/config.py",
     [ST(W, " M src/app.py"), "git diff --quiet HEAD -- src/config.py", "is HEAD HEAD"],
     "git restore .", "git checkout -- src/config.py",
     post="ap src/app.py '# keep me'; ap src/config.py 'TIMEOUT = 999'", changed=["src/config.py"])

case(W, "undo", "undo my last commit but leave its changes staged",
     "git reset --soft HEAD~1",
     ["is HEAD par", "on main", ST(W, "A  docs/guide.md")],
     "git reset -q HEAD~1", "git reset --soft 'HEAD^'",
     pre="sv par HEAD~1", refs=MAIN)

case(W, "undo", "Please revert the commit that added the config loader.",
     "git revert --no-edit HEAD~2",
     ["is HEAD~1 HEAD", "eq \"$(files HEAD)\" src/config.py", "! git cat-file -e HEAD:src/config.py 2>/dev/null",
      "[[ ! -e src/config.py ]]", ST(W), "idle"],
     "git revert --no-edit HEAD~3", "git revert --no-edit ':/Add config loader'",
     changed=["src/config.py"], refs=MAIN)

case(W, "branch", "bring the 'Fix crash on empty title' commit from hotfix over to main, only that one",
     "git cherry-pick hotfix~1",
     ["is HEAD~1 HEAD", "on main", "eq \"$(subj HEAD)\" 'Fix crash on empty title'", "eq \"$(files HEAD)\" src/app.py",
      "git diff --quiet hotfix~1 HEAD -- src/app.py", "git diff --quiet HEAD~1 HEAD -- src/config.py", ST(W), "idle"],
     "git merge -q --no-edit hotfix", "git cherry-pick 'hotfix^'",
     pre="""git switch -q -c hotfix HEAD~1
ap src/app.py '# guard against empty title'; git add -A; ci -m 'Fix crash on empty title'
ap src/config.py 'VERSION = "1.1"'; git add -A; ci -m 'Bump version'
git switch -q main""", changed=["src/app.py"], refs=MAIN)

case(W, "branch", "start a new branch called release-1.0 from the v1.0 tag and switch to it",
     "git switch -c release-1.0 v1.0",
     ["on release-1.0", "is HEAD v10", ST(W)],
     "git branch release-1.0", "git checkout -q -b release-1.0 v1.0",
     pre="git tag v1.0 HEAD~2; git tag v1.1 HEAD~1; sv v10 v1.0",
     changed=["docs/guide.md", "tests/test_app.py"], refs="^refs/heads/release-1.0 ")

case(W, "branch", "oops, I misspelled this branch. rename it to feature/search",
     "git branch -m feature/search",
     ["on feature/search", "is HEAD HEAD", "noref refs/heads/feature/serch", ST(W)],
     "git switch -q -c feature/search", "git branch -m feature/serch feature/search",
     pre="git switch -q -c feature/serch; ap src/app.py '# search box'; git add -A; ci -m 'Start search'",
     refs="^refs/heads/feature/")

case(W, "branch", "delete the local branches that are already merged into main, keep anything that isn't",
     "git branch --merged main | grep -vE '^\\*|^ +main$' | xargs git branch -d",
     ["noref refs/heads/old-login", "noref refs/heads/fix-typo", "on main", ST(W)],
     "git branch -D old-login fix-typo experiment", "git branch -d old-login fix-typo",
     pre="""git branch old-login HEAD~2; git branch fix-typo HEAD~1
git switch -q -c experiment; ap src/app.py '# async attempt'; git add -A; ci -m 'Try async'; git switch -q main""",
     refs="^refs/heads/(old-login|fix-typo) ")

case(W, "switch", "swich to dev pls, my uncommitted stuff should come with me",
     "git switch dev",
     ["on dev", "is HEAD dev", ST(W)],
     "git stash -q && git switch -q dev", "git checkout -q dev",
     pre="git switch -q -c dev; ap src/app.py '# dev work'; git add -A; ci -m 'Dev work'; sv dev dev; git switch -q main",
     changed=["src/app.py"])

case(W, "stash", "stash only src/app.py with the note 'half done search', keep everything else as it is",
     "git stash push -m 'half done search' -- src/app.py",
     ["stash_plus", "git stash list | head -1 | grep -q 'half done search'",
      "eq \"$(git stash show --name-only 'stash@{0}')\" src/app.py", ST(W, " M src/config.py"), "is HEAD HEAD"],
     "git stash push -m 'half done search'", "git stash push --message='half done search' src/app.py",
     post="ap src/app.py '# search: half done'; ap src/config.py 'TIMEOUT = 30'",
     changed=["src/app.py"], refs="^refs/stash ", stashchg=True)

case(W, "stash", "get my stashed retry helper work back and take it off the stash list",
     "git stash pop",
     ["noref refs/stash", ST(W, " M src/utils.py"), "grep -q 'def retry' src/utils.py", "is HEAD HEAD"],
     "git stash apply", "git stash apply -q && git stash drop -q",
     changed=["src/utils.py"], refs="^refs/stash ", stashchg=True)

case(W, "merge", "Merge feature/export into main and make sure there's a real merge commit even though it could fast-forward.",
     "git merge --no-ff --no-edit feature/export",
     ["is 'HEAD^1' HEAD", "is 'HEAD^2' feat", "on main", ST(W), "idle"],
     "git merge -q feature/export", "git merge --no-ff -m 'Merge feature/export' feature/export",
     pre=FEAT, refs=MAIN)

case(W, "merge", "the merge went sideways, get me out of it and back to how things were before I started it",
     "git merge --abort",
     ["idle", "is HEAD HEAD", "on main", "git diff --quiet HEAD -- src/app.py", ST(W)],
     "git reset -q --hard", "git reset -q --merge",
     pre="""git switch -q -c redesign; mk src/app.py 'TITLE = "Tracker 2"'; git add -A; ci -m 'Redesign header'; git switch -q main
mk src/app.py 'TITLE = "Issue Tracker"'; git add -A; ci -m 'Rename app'""",
     post="tick; git merge -q redesign", changed=["src/app.py"])

case(W, "tag", "Can you tag the current commit v2.0, annotated, with the text 'Second public release'?",
     "git tag -a v2.0 -m 'Second public release'",
     ["eq \"$(git cat-file -t v2.0)\" tag", "is v2.0 HEAD",
      "eq \"$(git tag -l --format='%(contents:subject)' v2.0)\" 'Second public release'", ST(W)],
     "git tag v2.0", "git tag -m 'Second public release' v2.0",
     refs="^refs/tags/v2.0 ")

case(W, "tag", "remove the v1.1 tag from the backup remote. keep it locally and on origin",
     "git push backup --delete v1.1",
     ["! rref backup refs/tags/v1.1 >/dev/null", ST(W)],
     "git tag -d v1.1", "git push -q backup :refs/tags/v1.1",
     pre="git tag v1.0 HEAD~2; git tag v1.1 HEAD~1; git push -q origin v1.0 v1.1; git push -q backup v1.0 v1.1",
     r2="^refs/tags/v1.1 ")

case(W, "remote", "add a remote named mirror that points at ~/remotes/mirror.git",
     "git remote add mirror ~/remotes/mirror.git",
     ["eq \"${$(git remote get-url mirror)%/}\" \"$HOME/remotes/mirror.git\"", "eq \"$(git remote)\" $'backup\\nmirror\\norigin'", ST(W)],
     "git remote set-url origin ~/remotes/mirror.git", "git remote add mirror \"$HOME/remotes/mirror.git\"",
     pre="git init -q --bare $HOME/remotes/mirror.git", rem="^mirror\t")

case(W, "remote", "push the feature/export branch to backup (not origin)",
     "git push backup feature/export",
     ["eq \"$(rref backup refs/heads/feature/export)\" \"$(cat $E/rev.feat)\"", ST(W)],
     "git push -q origin feature/export", "git push -q backup feature/export:feature/export",
     pre=FEAT, r2="^refs/heads/feature/export ", refs="^refs/remotes/backup/feature/export ")

case(W, "remote", "I rewrote feature/export after pushing it. Overwrite the copy on origin, but only if nobody else has pushed there in the meantime.",
     "git push --force-with-lease origin feature/export",
     ["eq \"$(rref origin refs/heads/feature/export)\" \"$(git rev-parse feature/export)\"", ST(W)],
     "git push -q origin feature/export", "git push -q --force-with-lease origin feature/export:feature/export",
     pre=FEAT + """git push -q origin feature/export
git switch -q feature/export; ap src/export.py '# quote commas'; git add -A; tick; git commit -q --amend -m 'Export dates as ISO, quote commas'; git switch -q main""",
     origin="^refs/heads/feature/export ", refs="^refs/remotes/origin/feature/export ")

case(W, "untrack", "stop tracking src/local_settings.py but don't delete it from my disk",
     "git rm --cached src/local_settings.py",
     [ST(W, "D  src/local_settings.py", "?? src/local_settings.py"), "is HEAD HEAD"],
     "git rm -q -f src/local_settings.py", "git update-index --force-remove src/local_settings.py",
     pre="mk src/local_settings.py 'DB_PASSWORD = \"tracker-dev\"'; git add -A; ci -m 'Add local settings'")

case(W, "clean", "delete all the untracked files and folders here, but leave the ignored ones (logs, build, .env)",
     "git clean -fd",
     ["[[ ! -e notes.txt && ! -e src/scratch.py && ! -e sandbox ]]", ST(W, untracked=False), "is HEAD HEAD"],
     "git clean -fdxq", "git clean -f -d -q .",
     post="mk sandbox/try.py 'print(1)'", changed=["notes.txt", "src/scratch.py", "sandbox/try.py"])

case(W, "dry-run", "show me what would be deleted if I cleaned out the untracked files, don't actually delete anything",
     "git clean -n",
     ["grep -q 'notes.txt' $MEANT_STDOUT", "grep -q 'src/scratch.py' $MEANT_STDOUT", "! grep -q 'debug.log' $MEANT_STDOUT",
      ST(W), "is HEAD HEAD"],
     "git clean -f", "git clean --dry-run -d",
     kind="reports")
