import json, subprocess, re, sys
J='/path/to/job'
cases=[json.loads(l) for l in open(J+'/cases/train/git.jsonl')]
M = [
("undo my last commit but keep","git reset HEAD~1"),
("unstage config.yml","git reset -q HEAD config.yml"),("unstage config.yml","git reset config.yml"),
("discard my changes to styles.css","git checkout -- styles.css"),
("bring back legacy.py","git checkout HEAD~2 -- legacy.py"),
("check out upstream's feature/billing","git switch --track upstream/feature/billing"),("check out upstream's feature/billing","git checkout -b feature/billing upstream/feature/billing"),
("which files are staged","git diff --staged --name-only"),
("how many commits has sam","git shortlog -sn --author=Sam HEAD"),("how many commits has sam","git log --author=Sam --oneline | wc -l"),
("how many commits are on this branch","git log --oneline | wc -l"),
("what branches exist on upstream","git ls-remote --heads upstream"),
("ignore secrets.env","echo secrets.env >> .git/info/exclude"),
("stage everything except","git add -A && git restore --staged local.env"),("stage everything except","git add . && git reset -q local.env"),
("throw away my last commit","git reset --keep HEAD~1"),
("drop the oldest stash","git stash drop stash@{2}"),
("put app.js back","git checkout HEAD -- app.js"),
("stash just my changes to api.py","git stash push -- api.py"),
("delete the old-ui branch on origin","git push origin :old-ui"),
("push this branch to backup","git push --set-upstream backup reports-export"),
("make main track upstream/main","git branch --set-upstream-to=upstream/main main"),
("unstage everything","git reset"),
("I staged draft.md by mistake","git rm --cached draft.md"),("I staged draft.md by mistake","git reset draft.md"),
("list the commits from March","git log --after=2026-02-28 --before=2026-04-01"),
("what did priya commit","git log --author=priya --since='2026-02-01' --before='2026-03-01'"),
("show today's commits","git log --since=midnight"),("show today's commits","git log --since=\"$(date +%Y-%m-%d) 00:00\""),
("which commit deleted","git log -1 -- legacy.py"),
("which of my commits haven't been pushed","git log @{u}.."),("which of my commits haven't been pushed","git cherry -v"),
("who was the last person","git log -1 -- deploy.sh"),
("which remote branch is main tracking","git branch -vv"),("which remote branch is main tracking","git status -sb"),
("commit only README.md","git commit --only README.md -m 'Fix typo in readme'"),
("pull with rebase","git pull -r"),
("make git ignore all .log","echo \"*.log\" >> .gitignore"),
("which files did the last commit touch","git show --stat"),("which files did the last commit touch","git diff-tree --no-commit-id --name-only -r HEAD"),
("what have i changed","git status -s"),("what have i changed","git diff HEAD"),
("what's in my latest stash","git stash show"),
("which files here aren't tracked","git status"),("which files here aren't tracked","git status --short"),
("who wrote line 12","git blame -L12,+1 -e server.py"),
("which commit added MAX_RETRIES","git log -S'MAX_RETRIES' --reverse"),
("which commits mention timeout","git log --grep='timeout' -i"),
("which branches are already merged","git branch --merged"),
("what branches haven't been merged","git branch -a --no-merged main"),
("list my branches, most recently","git for-each-ref --sort=-committerdate refs/heads --format='%(refname:short)'"),
("README.md as it was two commits ago","git show HEAD~2:./README.md"),("README.md as it was two commits ago","git cat-file -p HEAD~2:README.md"),
("stash my changes","git stash push"),
("create an annotated tag","git tag -a v2.0 -m \"Second major release\""),
("remove the backup remote","git remote rm backup"),
("delete spike-cache","git branch -D spike-cache"),
("switch to the release-2.1","git checkout release-2.1"),
("stage every css","git add '**/*.css' '*.css'"),
("what was the last commit","git show --stat"),
("why is build/output.log","git check-ignore -v build/output.log"),
("commits from the last 7 days","git log --since=1.week"),
("what did config"if False else "print config/app.toml","git show v1.0:config/app.toml"),
]
out=[]
for i,(key,cmd) in enumerate(M,1):
    hits=[c for c in cases if key in c['request']]
    assert len(hits)==1,(key,len(hits))
    c=dict(hits[0]); c['id']=f'git-{9000+i:04d}'; c['reference']=cmd; out.append(c)
p='/tmp/scratch/gitcases-writer/alt.jsonl'
open(p,'w').write(''.join(json.dumps(c)+'\n' for c in out))
r=subprocess.run(['python3',J+'/tools/validate_cases.py',p],capture_output=True,text=True)
txt=r.stdout+r.stderr
bad=set(re.findall(r'git-9\d\d\d',txt))
for c,(key,cmd) in zip(out,M):
    if c['id'] in bad: print('REJECTED:',key,'<=',cmd)
print(txt)
