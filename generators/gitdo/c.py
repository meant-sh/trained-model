"""World C: ops scripts and config. Remotes: origin, upstream."""
from lib import case, ST, q

W = "C"
MAIN = "^refs/heads/main "
TLS = """git switch -q -c tls
mk conf/tls.conf $'ssl_protocols TLSv1.3;'; git add -A; ci -m 'Add TLS config'
ap conf/tls.conf 'ssl_session_timeout 1d;'; git add -A; ci -m 'Tune TLS sessions'
sv tls tls; git switch -q main
"""
STASH2 = "ap conf/nginx.conf '# gzip on;'; tick; git stash push -q -m 'wip gzip settings' -- conf/nginx.conf"

case(W, "commit", "commit scripts/backup.sh and conf/app.yaml together as 'Rotate backups weekly'; the nginx and Makefile edits aren't ready",
     "git commit -m 'Rotate backups weekly' scripts/backup.sh conf/app.yaml",
     ["eq \"$(subj HEAD)\" 'Rotate backups weekly'", "eq \"$(files HEAD)\" $'conf/app.yaml\\nscripts/backup.sh'", "is HEAD~1 HEAD",
      ST(W, " M conf/nginx.conf")],
     "git commit -am 'Rotate backups weekly'", "git add scripts/backup.sh conf/app.yaml && git commit -q -m 'Rotate backups weekly'",
     post="ap scripts/backup.sh '# keep 4 weeks'; ap conf/app.yaml 'backup_day: sunday'; ap conf/nginx.conf '# http2 later'",
     refs=MAIN)

case(W, "staging", "stage all my modifications and deletions of tracked files but none of the new files",
     "git add -u",
     [ST(W, "M  Makefile", "M  conf/app.yaml", "D  scripts/backup.sh", dirty=False), "is HEAD HEAD"],
     "git add -A", "git add --update .",
     post="ap conf/app.yaml 'workers: 4'; rm scripts/backup.sh")

case(W, "staging", "didnt mean to stage TODO.txt, take it out of the index but leave the file alone",
     "git restore --staged TODO.txt",
     [ST(W, "A  scripts/cleanup.sh", untracked=False) + " '?? TODO.txt'", "is HEAD HEAD"],
     "git rm -q -f TODO.txt", "git rm -q --cached TODO.txt",
     post="git add scripts/cleanup.sh TODO.txt")

case(W, "discard", "Put conf/nginx.conf back exactly as it is in the last commit, the staged part of my edit too.",
     "git restore --staged --worktree conf/nginx.conf",
     [ST(W, " M conf/app.yaml"), "git diff --quiet HEAD -- conf/nginx.conf", "is HEAD HEAD"],
     "git restore conf/nginx.conf", "git checkout HEAD -- conf/nginx.conf",
     post="ap conf/nginx.conf '# first try'; git add conf/nginx.conf; ap conf/nginx.conf '# second try'; ap conf/app.yaml 'workers: 4'",
     changed=["conf/nginx.conf"])

case(W, "discard", "I deleted scripts/lib/common.sh by accident, get it back from git",
     "git restore scripts/lib/common.sh",
     [ST(W, " M scripts/backup.sh"), "[[ -f scripts/lib/common.sh ]]", "git diff --quiet HEAD -- scripts/lib/common.sh", "is HEAD HEAD"],
     "git restore .", "git checkout -- scripts/lib/common.sh",
     post="rm scripts/lib/common.sh; ap scripts/backup.sh '# keep 4 weeks'")

case(W, "discard", "get conf/app.yaml back the way it was at tag v1.0. just that one file, don't move the branch",
     "git restore --source=v1.0 conf/app.yaml",
     ["git diff --quiet v1.0 -- conf/app.yaml", "is HEAD HEAD", "on main",
      "eq \"$(st | grep -v ' conf/app.yaml$')\" \"$(cat $E/st)\"", "st | grep -q ' conf/app.yaml$'"],
     "git reset -q --hard v1.0", "git checkout v1.0 -- conf/app.yaml",
     pre="git tag v1.0; mk conf/app.yaml $'workers: 16\\nlog_level: debug'; git add -A; ci -m 'Tune worker count'",
     post="git status --porcelain --untracked-files=all > $E/st", changed=["conf/app.yaml"])

case(W, "undo", "roll back my last 2 commits but keep all of that work staged",
     "git reset --soft HEAD~2",
     ["is HEAD par", "on main", ST(W, "A  conf/app.yaml", "A  conf/nginx.conf")],
     "git reset -q --soft HEAD~1", "git reset --soft 'HEAD^^'",
     pre="sv par HEAD~2", refs=MAIN)

case(W, "undo", "The last commit is already pushed, so undo it with a new commit instead of rewriting history.",
     "git revert --no-edit HEAD",
     ["is HEAD~1 HEAD", "eq \"$(files HEAD)\" conf/app.yaml", "! git cat-file -e HEAD:conf/app.yaml 2>/dev/null",
      "[[ ! -e conf/app.yaml ]]", ST(W), "idle"],
     "git reset -q --hard HEAD~1", "git revert --no-edit main",
     pre="git push -q origin main", changed=["conf/app.yaml"], refs=MAIN)

case(W, "branch", "take 'Raise upload limit' from staging-fixes and put it on main. not the other two commits",
     "git cherry-pick staging-fixes~2",
     ["is HEAD~1 HEAD", "on main", "eq \"$(subj HEAD)\" 'Raise upload limit'", "eq \"$(files HEAD)\" conf/nginx.conf",
      "grep -q 'client_max_body_size 50m' conf/nginx.conf", ST(W), "idle"],
     "git cherry-pick staging-fixes", "git cherry-pick ':/Raise upload limit'",
     pre="""git switch -q -c staging-fixes
mk conf/nginx.conf $'server {\\n  listen 80;\\n  client_max_body_size 50m;\\n}'; git add -A; ci -m 'Raise upload limit'
ap conf/app.yaml 'log_level: debug'; git add -A; ci -m 'Debug logging on'
ap scripts/backup.sh '# quote the path'; git add -A; ci -m 'Fix backup path quoting'
git switch -q main""", changed=["conf/nginx.conf"], refs=MAIN)

case(W, "branch", "delete the spike-ansible branch even though it was never merged, I don't need it",
     "git branch -D spike-ansible",
     ["noref refs/heads/spike-ansible", "on main", ST(W)],
     "git branch -d spike-ansible", "git branch -d -f spike-ansible",
     pre="""git switch -q -c spike-ansible; mk playbook.yml 'hosts: all'; git add -A; ci -m 'Try ansible'; git switch -q main
git switch -q -c spike-terraform; mk main.tf 'provider "null" {}'; git add -A; ci -m 'Try terraform'; git switch -q main""",
     refs="^refs/heads/spike-ansible ")

case(W, "switch", "I started editing on main by mistake. Move me to a new branch called makefile-cleanup and take my uncommitted changes along.",
     "git switch -c makefile-cleanup",
     ["on makefile-cleanup", "is HEAD HEAD", "is main HEAD", ST(W)],
     "git stash -q && git switch -q -c makefile-cleanup", "git checkout -q -b makefile-cleanup",
     refs="^refs/heads/makefile-cleanup ")

case(W, "switch", "go back to the branch i was on before this one",
     "git switch -",
     ["on hotfix", "is HEAD hotfix", ST(W)],
     "git checkout -q HEAD~1", "git checkout -q -",
     pre="git switch -q -c hotfix; ap scripts/deploy.sh 'echo done'; git add -A; ci -m 'Print done after deploy'; sv hotfix hotfix; git switch -q main",
     changed=["scripts/deploy.sh"])

case(W, "switch", "there's a monitoring branch on upstream. make a local branch for it that tracks it, and switch to it",
     "git switch -c monitoring --track upstream/monitoring",
     ["on monitoring", "is HEAD mon", "eq \"$(git rev-parse --abbrev-ref 'monitoring@{upstream}')\" upstream/monitoring", ST(W)],
     "git checkout -q upstream/monitoring", "git checkout -q -b monitoring upstream/monitoring",
     pre="""git switch -q -c monitoring; mk conf/alerts.yaml 'disk_full: page'; git add -A; ci -m 'Add alert rules'; sv mon monitoring
git push -q upstream monitoring; git switch -q main; git branch -q -D monitoring""",
     refs="^refs/heads/monitoring ")

case(W, "stash", "stash just the change I already staged and leave the unstaged edits in place",
     "git stash push --staged",
     ["stash_plus", "eq \"$(git stash show --name-only 'stash@{0}')\" conf/nginx.conf", ST(W, " M conf/app.yaml"),
      "git diff --quiet HEAD -- conf/nginx.conf", "is HEAD HEAD"],
     "git stash -q", "git stash push -q -- conf/nginx.conf",
     post="ap conf/nginx.conf '# http2 on;'; ap conf/app.yaml 'workers: 4'; git add conf/nginx.conf",
     changed=["conf/nginx.conf"], refs="^refs/stash ", stashchg=True)

case(W, "stash", "apply the rollback flag stash (the older one). don't remove it from the list",
     "git stash apply 'stash@{1}'",
     [ST(W, " M scripts/deploy.sh"), "grep -q -- '--rollback goes here' scripts/deploy.sh", "is HEAD HEAD"],
     "git stash apply -q", "git stash apply -q 1",
     post=STASH2, changed=["scripts/deploy.sh"])

case(W, "stash", "delete all my stashes, yes every one of them",
     "git stash clear",
     ["noref refs/stash", ST(W), "is HEAD HEAD"],
     "git stash drop -q", "git stash drop -q && git stash drop -q",
     post=STASH2, refs="^refs/stash ", stashchg=True)

case(W, "merge", "merge tls into main with the commit message 'Merge TLS setup'",
     "git merge -m 'Merge TLS setup' tls",
     ["is 'HEAD^1' HEAD", "is 'HEAD^2' tls", "eq \"$(subj HEAD)\" 'Merge TLS setup'", "on main", ST(W), "idle"],
     "git merge -q --squash tls && git commit -q -m 'Merge TLS setup'", "git merge -q --no-ff -m 'Merge TLS setup' tls",
     pre=TLS + "ap conf/app.yaml 'tls: true'; git add -A; ci -m 'Enable TLS flag'", refs=MAIN)

case(W, "merge", "Squash the whole tls branch into a single commit on main named 'Add TLS setup'.",
     "git merge --squash tls && git commit -m 'Add TLS setup'",
     ["is HEAD~1 HEAD", "eq \"$(git rev-list --count --merges HEAD)\" 0", "eq \"$(subj HEAD)\" 'Add TLS setup'",
      "git diff --quiet tls HEAD", "on main", ST(W), "idle"],
     "git merge -q --no-edit tls", "git merge -q --squash tls && git commit -q --message='Add TLS setup'",
     pre=TLS, refs=MAIN)

case(W, "rebase", "rebase the branch I'm on onto main",
     "git rebase main",
     ["on tls", "git merge-base --is-ancestor main HEAD", "eq \"$(git rev-list --count main..HEAD)\" 2",
      "eq \"$(git rev-list --count --merges main..HEAD)\" 0", "eq \"$(subj HEAD)\" 'Tune TLS sessions'",
      "eq \"$(subj HEAD~1)\" 'Add TLS config'", "is main main", ST(W, dirty=False), "idle"],
     "git merge -q --no-edit main", "git rebase -q main tls",
     pre="""sv main main; git switch -q -c tls HEAD~1
mk conf/tls.conf $'ssl_protocols TLSv1.3;'; git add -A; ci -m 'Add TLS config'
ap conf/tls.conf 'ssl_session_timeout 1d;'; git add -A; ci -m 'Tune TLS sessions'""",
     dirty=False, refs="^refs/heads/tls ")

case(W, "merge", "cancel the cherry-pick that's stuck in a conflict",
     "git cherry-pick --abort",
     ["idle", "is HEAD HEAD", "on main", "git diff --quiet HEAD -- conf/nginx.conf", ST(W)],
     "git reset -q --hard", "git reset -q --merge",
     pre="""git switch -q -c staging-fixes; mk conf/nginx.conf $'server {\\n  listen 80;\\n  client_max_body_size 50m;\\n}'; git add -A; ci -m 'Raise upload limit'
git switch -q main; mk conf/nginx.conf $'server {\\n  listen 80;\\n  client_max_body_size 8m;\\n}'; git add -A; ci -m 'Allow 8m uploads'""",
     post="tick; git cherry-pick staging-fixes", changed=["conf/nginx.conf"])

case(W, "tag", "put an annotated tag v0.3 on the commit before the last one, with the note 'Before app settings'",
     "git tag -a v0.3 -m 'Before app settings' HEAD~1",
     ["eq \"$(git cat-file -t v0.3)\" tag", "is v0.3 par",
      "eq \"$(git tag -l --format='%(contents:subject)' v0.3)\" 'Before app settings'", ST(W)],
     "git tag -a v0.3 -m 'Before app settings'", "git tag -a -m 'Before app settings' v0.3 'HEAD^'",
     pre="sv par HEAD~1", refs="^refs/tags/v0.3 ")

case(W, "tag", "push all my tags to origin. just the tags, main isn't ready to go up",
     "git push origin --tags",
     ["eq \"$(rref origin refs/tags/v0.1)\" \"$(git rev-parse v0.1)\"", "eq \"$(rref origin refs/tags/v0.2)\" \"$(git rev-parse v0.2)\"", ST(W)],
     "git push -q origin main --tags", "git push -q origin v0.1 v0.2",
     pre="git tag v0.1 HEAD~3; git tag v0.2 HEAD~1", origin="^refs/tags/")

case(W, "remote", "origin moved, point it at ~/remotes/infra.git instead",
     "git remote set-url origin ~/remotes/infra.git",
     ["eq \"${$(git remote get-url origin)%/}\" \"$HOME/remotes/infra.git\"", "eq \"$(git remote)\" $'origin\\nupstream'",
      "eq \"$(git rev-parse --abbrev-ref 'main@{upstream}')\" origin/main", ST(W)],
     "git remote remove origin && git remote add origin ~/remotes/infra.git", "git config remote.origin.url \"$HOME/remotes/infra.git\"",
     pre="git init -q --bare $HOME/remotes/infra.git", rem="^origin\t")

case(W, "remote", "please to remove the remote 'upstream' from this repo, nothing on disk should be deleted",
     "git remote remove upstream",
     ["eq \"$(git remote)\" origin", "[[ -d $HOME/remotes/upstream.git ]]", ST(W)],
     "rm -rf ~/remotes/upstream.git", "git remote rm upstream",
     refs="^refs/remotes/upstream/", rem="^upstream\t")

case(W, "remote", "delete the old-cron branch on origin. keep my local copy and the one on upstream",
     "git push origin --delete old-cron",
     ["! rref origin refs/heads/old-cron >/dev/null", ST(W)],
     "git branch -q -D old-cron", "git push -q origin :old-cron",
     pre="git branch old-cron HEAD~2; git push -q origin old-cron; git push -q upstream old-cron",
     origin="^refs/heads/old-cron ", refs="^refs/remotes/origin/old-cron ")
