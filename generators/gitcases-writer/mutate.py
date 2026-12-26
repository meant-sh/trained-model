import json, subprocess, re, sys
J='/path/to/job'
cases=[json.loads(l) for l in open(J+'/cases/train/git.jsonl')]
M = [
("what have i changed","git log -1"),
("diff of just what's staged","git diff"),("diff of just what's staged","git diff HEAD"),
("who wrote line 12","git blame server.py"),
("what has dana","git log --oneline"),
("how many commits are on this branch","git rev-list --count --all"),
("unstage config.yml","git reset --hard"),("unstage config.yml","git restore config.yml"),
("unstage everything","git reset --hard"),
("commit what's staged","git commit -am 'Fix login redirect'"),("commit what's staged","git add -A && git commit -m 'Fix login redirect'"),
("commit all my changes to tracked","git add -A && git commit -m 'Bump deps'"),
("reword my last commit","git commit --amend -m 'Document the API'"),
("undo my last commit but keep","git reset --hard HEAD~1"),
("throw away my last commit","git reset --soft HEAD~1"),("throw away my last commit","git reset --hard HEAD~1 && git clean -fd"),("throw away my last commit","git revert --no-edit HEAD"),
("drop the last commit and its changes","git reset --hard HEAD~1"),
("discard my changes to styles.css","git checkout ."),("discard my changes to styles.css","git reset --hard"),
("put app.js back","git restore app.js"),("put app.js back","git reset --hard"),
("deleted schema.sql","git checkout ."),
("bring back legacy.py","git revert --no-edit HEAD~1"),("bring back legacy.py","git reset --hard HEAD~2"),
("stash my changes","git stash -u"),
("stash everything, including","git stash"),("stash everything, including","git stash -a"),
("pop my stash","git stash apply"),
("apply my stashed changes but keep","git stash pop"),
("apply the older stash","git stash apply"),("apply the older stash","git stash pop 'stash@{1}'"),
("drop the oldest stash","git stash drop"),("drop the oldest stash","git stash clear"),
("stash just my changes to api.py","git stash"),
("delete the tag beta-1","git tag -d beta-1 && git push origin :refs/tags/beta-1"),
("push the v1.4 tag","git push origin v1.4"),("push the v1.4 tag","git push backup --tags"),
("push feature/export","git push origin feature/export"),("push feature/export","git push --all upstream"),
("push this branch to backup","git push -u origin HEAD"),("push this branch to backup","git push backup HEAD"),
("delete the old-ui branch on origin","git branch -D old-ui"),("delete the old-ui branch on origin","git push upstream --delete old-ui"),
("delete staging-test","git push origin --delete staging-test"),
("fetch from upstream","git fetch"),("fetch from upstream","git pull upstream main"),
("pull with rebase","git pull --no-rebase --no-edit"),
("pull main from upstream","git pull --rebase"),
("cherry-pick the latest","git merge --no-edit hotfix/crash"),
("revert the last commit","git reset --hard HEAD~1"),
("remove all untracked files and folders","git clean -fdx"),("remove all untracked files and folders","git clean -f"),
("delete everything git is ignoring","git clean -fdx"),
("stop tracking config/local.json","git rm -f config/local.json"),
("set my email","git config --global user.email dev@nightowl.example"),
("check out upstream's feature/billing","git switch -c feature/billing origin/feature/billing"),("check out upstream's feature/billing","git checkout upstream/feature/billing"),
("stage everything except","git add -A"),
("stage every css","git add *.css"),
("stage my edits to tracked","git add -A"),
("stage server.py","git add ."),
("delete the feature/login branch","git branch -D feature/login feature/signup"),
("make a new branch called fix-typo","git branch fix-typo"),
("I forgot to include","git add -A && git commit --amend --no-edit"),
("commit only README.md","git commit -am 'Fix typo in readme'"),
("ignore secrets.env","echo '*.env' > .gitignore"),("ignore secrets.env","echo secrets.env > .gitignore"),
("revert the commit tagged","git reset --hard bad-deploy~1"),
("which files are staged","git status -s"),
("list my branches, most recently","git branch"),
("which branches are already merged","git branch"),
("what commits are on feature/search","git log --oneline feature/search"),
("which of my commits haven't been pushed","git log --oneline"),
("what branches exist on upstream","git branch -r"),
("show today's commits","git log --oneline"),
("README.md as it was two commits ago","cat README.md"),("README.md as it was two commits ago","git show HEAD~2"),
("which commit added MAX_RETRIES","git log --oneline"),
("what was the last commit","git log --oneline"),
("make main track upstream/main","git push -u upstream main"),
("delete the feature/old-search branch both","git branch -d feature/old-search"),
("delete the feature/old-search branch both","git branch -d feature/old-search && git push backup --delete feature/old-search && git push origin --delete feature/old-search"),
("typo in my last commit message","git commit -am 'Add rate limiter'"),
("typo in my last commit message","git commit -a --amend -m 'Add rate limiter'"),
]
out=[]
for i,(key,cmd) in enumerate(M,1):
    hits=[c for c in cases if key in c['request']]
    assert len(hits)==1,(key,len(hits))
    c=dict(hits[0]); c['id']=f'git-{9000+i:04d}'; c['reference']=cmd; out.append(c)
p='/tmp/scratch/gitcases-writer/mut.jsonl'
open(p,'w').write(''.join(json.dumps(c)+'\n' for c in out))
r=subprocess.run(['python3',J+'/tools/validate_cases.py',p],capture_output=True,text=True)
txt=r.stdout+r.stderr
bad=set(re.findall(r'git-9\d\d\d',txt))
for c,(key,cmd) in zip(out,M):
    if c['id'] not in bad: print('LENIENT:',key,'<=',cmd)
print(txt.splitlines()[-1])
