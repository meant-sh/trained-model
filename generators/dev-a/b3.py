from lib import *

FIRST_OR_LAST = "{ grep -v '^$' %s | head -1; tail -1 %s } | " % (O, O)
BARE = 'git init -q --bare -b main "$HOME/remotes/origin.git"\n'

# 51
f = {'data.csv': 'id,name,city\n1,Ana,Lisbon\n2,Ben,Oslo\n'}
case('text', 'medium', 'changes', 'convert data.csv from comma separated to tab separated and save it as data.tsv',
     mk(f), "tr ',' '\\t' < data.csv > data.tsv", [has('data.tsv', 'id\tname\tcity\n1\tAna\tLisbon\n2\tBen\tOslo\n')] + keep(f),
     wrong="tr ',' ' ' < data.csv > data.tsv", alt="awk -F, -v OFS='\\t' '{$1=$1}1' data.csv > data.tsv")

# 52
big = ''.join('line %03d\n' % i for i in range(1, 31))
case('text', 'easy', 'reports', 'print lines 10 through 15 of bigfile.txt',
     mk({'bigfile.txt': big}), "sed -n '10,15p' bigfile.txt",
     [oh('line %03d' % i) for i in range(10, 16)] + [on('line 009'), on('line 016')],
     wrong='head -15 bigfile.txt | tail -5', alt='head -15 bigfile.txt | tail -6')

# 53
ev = [('Failed password', 'root', 5), ('Accepted publickey', 'deploy', 8), ('Failed password', 'admin', 6),
      ('Accepted publickey', 'deploy', 8), ('Failed password', 'root', 5), ('Accepted publickey', 'deploy', 8),
      ('Failed password', 'deploy', 9), ('Failed password', 'root', 7), ('Accepted publickey', 'deploy', 8),
      ('Failed password', 'admin', 6), ('Accepted publickey', 'deploy', 8), ('Failed password', 'root', 5),
      ('Accepted publickey', 'deploy', 8)]
auth = ''.join('Mar 02 10:00:%02d host sshd[%d]: %s for %s from 10.0.0.%d\n' % (i, 100 + i, what, user, ip)
               for i, (what, user, ip) in enumerate(ev))
case('text', 'hard', 'reports', 'which user has the most failed password lines in auth.log',
     mk({'auth.log': auth}),
     "grep 'Failed password' auth.log | awk '{print $9}' | sort | uniq -c | sort -rn | head -1",
     [FIRST_OR_LAST + 'grep -qw root'],
     wrong="awk '{print $9}' auth.log | sort | uniq -c | sort -rn | head -1",
     alt="grep Failed auth.log | awk '{print $(NF-2)}' | sort | uniq -c | sort -n | tail -1")

# 54
f = {'title.txt': 'the quiet harbor\nchapter one\n'}
case('text', 'easy', 'changes', 'make everything in title.txt uppercase and save it to title_upper.txt',
     mk(f), "tr '[:lower:]' '[:upper:]' < title.txt > title_upper.txt",
     [has('title_upper.txt', 'THE QUIET HARBOR\nCHAPTER ONE\n')] + keep(f),
     wrong="tr '[:lower:]' '[:upper:]' < title.txt", alt="awk '{print toupper($0)}' title.txt > title_upper.txt")

# 55
pkg = ('{\n  "name": "shop-frontend",\n  "version": "4.7.2",\n  "engines": { "node": "20.1.0" },\n'
       '  "volta": {\n    "version": "9.9.9"\n  },\n  "dependencies": { "left-pad": "1.3.0" }\n}\n')
case('text', 'hard', 'reports', 'whats the top level version field in package.json',
     mk({'package.json': pkg}), 'plutil -extract version raw -o - package.json', [oh('4.7.2'), on('9.9.9'), on('20.1.0')],
     wrong='grep version package.json', alt="awk -F'\"' '/^  \"version\"/{print $4}' package.json")

# 56
case('git', 'easy', 'reports', 'what branch am i on',
     GIT + 'echo a > a.txt\n' + commit('init') + 'git branch dev\ngit switch -q -c feature/login\n',
     'git branch --show-current',
     ['grep -q feature/login %s' % O, "{ ! grep -qw dev %s || grep -q '^\\* feature/login' %s }" % (O, O)],
     wrong='git log --oneline -1', alt='git status')

# 57
case('git', 'easy', 'changes', 'undo my last commit but keep the changes it made',
     GIT + 'echo alpha > a.txt\n' + commit('first') + 'echo beta > b.txt\n' + commit('second')
     + 'echo gamma > c.txt\n' + commit('third') + 'echo a-edited > a.txt\necho scratch > scratch.txt\n',
     'git reset --soft HEAD~1',
     ['[[ "$(git log -1 --format=%s)" == second ]]', '[[ "$(git rev-list --count HEAD)" == 2 ]]',
      has('c.txt', 'gamma'), has('a.txt', 'a-edited'), has('scratch.txt', 'scratch'), has('b.txt', 'beta')],
     wrong='git reset --hard HEAD~1', alt='git reset HEAD~1')

# 58
case('git', 'easy', 'changes', 'create a new branch called fix/typo and switch to it',
     GIT + 'echo alpha > a.txt\n' + commit('first') + 'echo a-edited > a.txt\n',
     'git switch -c fix/typo',
     ['[[ "$(git branch --show-current)" == fix/typo ]]', '[[ "$(git rev-parse HEAD)" == "$(git rev-parse main)" ]]',
      has('a.txt', 'a-edited')],
     wrong='git branch fix/typo', alt='git checkout -b fix/typo')

# 59
case('git', 'medium', 'changes', 'throw away my uncommitted changes to style.css only, keep my other edits',
     GIT + 'echo "body{}" > style.css\necho "let a=1" > app.js\n' + commit('init')
     + 'echo "body{color:red}" > style.css\necho "let a=2" > app.js\necho idea > new.txt\n',
     'git restore style.css',
     [has('style.css', 'body{}'), has('app.js', 'let a=2'), has('new.txt', 'idea'),
      '[[ "$(git status --porcelain | sort | tr "\\n" "|")" == " M app.js|?? new.txt|" ]]'],
     wrong='git checkout -- .', alt='git checkout -- style.css')

# 60
case('git', 'medium', 'changes', 'unstage secrets.env, but dont delete the file and leave the rest staged',
     GIT + 'echo "let a=1" > app.js\n' + commit('init')
     + 'echo "let a=2" > app.js\necho "API_KEY=abc123" > secrets.env\ngit add -A\n',
     'git restore --staged secrets.env',
     [has('secrets.env', 'API_KEY=abc123'), '! git ls-files --error-unmatch secrets.env 2>/dev/null',
      '[[ "$(git diff --cached --name-only)" == app.js ]]', has('app.js', 'let a=2')],
     wrong='git rm -q -f secrets.env', alt='git rm -q --cached secrets.env')

# 61
subjects = ['add homepage', 'add nav bar', 'fix footer link', 'update readme', 'bump version']
case('git', 'easy', 'reports', 'show the last 3 commits, one line each',
     GIT + ''.join('echo %d >> log.txt\n' % i + commit(s) for i, s in enumerate(subjects)),
     'git log --oneline -3',
     [oh('bump version'), oh('update readme'), oh('fix footer link'), on('add nav bar'), '[[ "$(grep -c . %s)" == 3 ]]' % O],
     wrong='git log -3', alt="git log -3 --format='%h %s'")

# 62
case('git', 'hard', 'reports', 'which commit first added the file legacy.js',
     GIT + 'echo main > index.js\n' + commit('initial') + 'echo shim > legacy.js\n' + commit('add legacy shim')
     + 'echo shim2 > legacy.js\n' + commit('tweak legacy') + 'git rm -q legacy.js\n' + commit('remove legacy shim')
     + 'echo docs > README.md\n' + commit('docs'),
     'git log --diff-filter=A --oneline -- legacy.js',
     ['h=$(git log --diff-filter=A --format=%H -- legacy.js)', 'grep -qE "${h:0:7}|add legacy shim" ' + O,
      '! grep -qE "tweak legacy|remove legacy|initial|docs" ' + O,
      'for o in $(git log --format=%%h --diff-filter=MD -- legacy.js); do ! grep -q $o %s || exit 1; done' % O],
     wrong='git log --oneline -- legacy.js', alt='git log --oneline --reverse -- legacy.js | head -1')

# 63
case('git', 'hard', 'changes',
     "commit everything except the .env file with the message 'add settings page'",
     GIT + 'echo "let a=1" > a.js\n' + commit('init')
     + 'echo "let a=2" > a.js\necho "<form>" > settings.html\necho "KEY=1" > .env\n',
     "git add -A -- . ':!.env' && git commit -q -m 'add settings page'",
     ['[[ "$(git log -1 --format=%s)" == "add settings page" ]]',
      '[[ "$(git show --name-only --format= HEAD | sort | tr "\\n" " ")" == "a.js settings.html " ]]',
      has('.env', 'KEY=1'), '! git ls-files --error-unmatch .env 2>/dev/null', '[[ "$(git rev-list --count HEAD)" == 2 ]]'],
     wrong="git add . && git commit -q -m 'add settings page'",
     alt="git add -A && git reset -q -- .env && git commit -q -m 'add settings page'")

# 64
case('git', 'hard', 'changes',
     'delete the local branches that are already merged into main, keep the ones that arent',
     GIT + 'echo base > a.txt\n' + commit('init')
     + 'git switch -q -c feature/header\necho header > header.txt\n' + commit('add header')
     + "git switch -q main\ngit merge -q --no-ff feature/header -m 'merge header'\n"
     + 'git switch -q -c fix/footer\necho footer > footer.txt\n' + commit('fix footer')
     + 'git switch -q main\ngit merge -q fix/footer\n'
     + 'git switch -q -c wip/checkout\necho half > checkout.txt\n' + commit('half done') + 'git switch -q main\n',
     "git branch --merged main | grep -vE '^\\*| main$' | xargs git branch -d",
     ['! git rev-parse -q --verify refs/heads/feature/header >/dev/null',
      '! git rev-parse -q --verify refs/heads/fix/footer >/dev/null',
      '[[ "$(git log -1 --format=%s wip/checkout 2>/dev/null)" == "half done" ]]',
      '[[ "$(git log -1 --format=%s main)" == "fix footer" ]]', '[[ "$(git branch --show-current)" == main ]]'],
     wrong='git branch | grep -v main | xargs git branch -D', alt='git branch -d feature/header fix/footer')

# 65
case('git', 'medium', 'changes', 'push this branch to origin and make it track the remote branch',
     BARE + GIT + 'echo base > a.txt\n' + commit('init')
     + 'git remote add origin "$HOME/remotes/origin.git"\ngit push -q -u origin main\n'
     + 'git switch -q -c feature/search\necho search > search.js\n' + commit('add search'),
     'git push -u origin HEAD',
     ['[[ "$(git -C "$HOME/remotes/origin.git" rev-parse -q --verify refs/heads/feature/search)" == "$(git rev-parse HEAD)" ]]',
      '[[ "$(git rev-parse --abbrev-ref "feature/search@{u}" 2>/dev/null)" == origin/feature/search ]]',
      '[[ "$(git -C "$HOME/remotes/origin.git" rev-parse main)" == "$(git rev-parse main)" ]]',
      '[[ "$(git log -1 --format=%s)" == "add search" ]]'],
     wrong='git push origin feature/search', alt='git push --set-upstream origin feature/search')

# 66
case('git', 'hard', 'changes',
     "fix the typo in my last commit message, it should say 'Fix login redirect'. i have other stuff staged that must not go into that commit",
     GIT + 'echo v1 > login.js\necho "other v1" > other.txt\n' + commit('init')
     + 'echo v2 > login.js\n' + commit('Fix lgoin redirct') + 'echo "other v2" > other.txt\ngit add other.txt\n',
     "git commit --amend --only -m 'Fix login redirect'",
     ['[[ "$(git log -1 --format=%s)" == "Fix login redirect" ]]',
      '[[ "$(git show --name-only --format= HEAD)" == login.js ]]', '[[ "$(git diff --cached --name-only)" == other.txt ]]',
      '[[ "$(git log -1 --format=%s HEAD~1)" == init ]]', '[[ "$(git rev-list --count HEAD)" == 2 ]]',
      has('other.txt', 'other v2')],
     wrong="git commit --amend -m 'Fix login redirect'",
     alt="git stash -q && git commit -q --amend -m 'Fix login redirect' && git stash pop -q --index")

# 67
case('git', 'medium', 'reports', 'what files did the last commit change',
     GIT + 'echo home > index.html\necho prices > pricing.html\necho about > about.html\n' + commit('init')
     + 'echo "new prices" > pricing.html\necho "{}" > plans.json\n' + commit('update pricing'),
     'git show --name-only --format= HEAD', [oh('pricing.html'), oh('plans.json'), on('about.html'), on('index.html')],
     wrong='git ls-files', alt='git diff --name-only HEAD~1 HEAD')

# 68
case('git', 'hard', 'changes',
     'put README.md back the way it was two commits ago. only that file, dont move the branch',
     GIT + 'echo "v1 readme" > README.md\necho app1 > app.js\necho n1 > notes.txt\n' + commit('first')
     + 'echo "v2 readme" > README.md\n' + commit('second')
     + 'echo "v3 readme" > README.md\necho app3 > app.js\n' + commit('third') + 'echo n-edited > notes.txt\n',
     'git restore --source=HEAD~2 README.md',
     [has('README.md', 'v1 readme'), has('app.js', 'app3'), has('notes.txt', 'n-edited'),
      '[[ "$(git log -1 --format=%s)" == third ]]', '[[ "$(git rev-list --count HEAD)" == 3 ]]',
      '[[ "$(git branch --show-current)" == main ]]'],
     wrong='git reset -q --hard HEAD~2', alt='git checkout HEAD~2 -- README.md')

# 69
case('git', 'medium', 'changes', 'stash my changes, including the new files git isnt tracking yet',
     GIT + 'echo "let a=1" > a.js\necho "build/" > .gitignore\n' + commit('init')
     + 'echo "let a=2" > a.js\necho idea > new.txt\nmkdir build\necho bin > build/out.bin\n',
     'git stash -u',
     ['[[ "$(git stash list | wc -l | tr -d " ")" == 1 ]]', '[[ -z "$(git status --porcelain)" ]]',
      "git ls-tree -r --name-only 'stash@{0}^3' | grep -qx new.txt", has('build/out.bin', 'bin'), has('a.js', 'let a=1'),
      '[[ ! -e new.txt ]]'],
     wrong='git stash', alt='git stash push --include-untracked -q')

# 70
case('git', 'medium', 'reports', 'how many commits does this branch have that main doesnt',
     GIT + 'echo 1 > a.txt\n' + commit('m1') + 'echo 2 > a.txt\n' + commit('m2')
     + 'git switch -q -c feature/cart\n' + ''.join('echo %d > cart.txt\n' % i + commit('cart %d' % i) for i in (1, 2, 3))
     + 'git switch -q main\necho 3 > a.txt\n' + commit('m3') + 'git switch -q feature/cart\n',
     'git rev-list --count main..HEAD', [num(3)],
     wrong='git rev-list --count HEAD', alt='git log --oneline main..HEAD | wc -l')

# 71
case('git', 'hard', 'changes',
     'make my main branch match whats on origin right now. i dont care about my local commits, but dont delete my untracked files',
     BARE + GIT + 'echo base > a.txt\n' + commit('base')
     + 'git remote add origin "$HOME/remotes/origin.git"\ngit push -q -u origin main\n'
     + 'git clone -q "$HOME/remotes/origin.git" "$HOME/.other"\n'
     + '(cd "$HOME/.other" && git config user.name "Sam Tester" && git config user.email sam@example.com && echo up > upstream.txt && '
     + "git add -A && git commit -q -m 'upstream change' && git push -q origin main)\nrm -rf \"$HOME/.other\"\n"
     + 'echo x1 > x.txt\n' + commit('local experiment 1') + 'echo x2 > x.txt\n' + commit('local experiment 2')
     + 'echo scratch > scratch.txt\n',
     'git fetch -q origin && git reset -q --hard origin/main',
     ['[[ "$(git rev-parse HEAD)" == "$(git -C "$HOME/remotes/origin.git" rev-parse main)" ]]',
      '[[ "$(git log -1 --format=%s)" == "upstream change" ]]', has('upstream.txt', 'up'), has('scratch.txt', 'scratch'),
      '[[ "$(git branch --show-current)" == main ]]', '[[ -z "$(git status --porcelain --untracked-files=no)" ]]'],
     wrong='git reset -q --hard origin/main && git clean -fdq', alt='git fetch -q origin && git checkout -q -B main origin/main')

# 72
f = {'reports/q1.txt': 'q1 numbers', 'reports/2025/q4.txt': 'q4 numbers', 'other.txt': 'not a report'}
ZL = 'unzip -Z1 reports.zip | '
case('archive', 'easy', 'changes', 'zip up the reports folder into reports.zip',
     mk(f), 'zip -rq reports.zip reports',
     ['[[ -f reports.zip ]]', ZL + "grep -Eq '(^|/)q1\\.txt$'", ZL + "grep -Eq '(^|/)2025/q4\\.txt$'", '! ' + ZL + 'grep -q other.txt']
     + keep(f), wrong='zip -q reports.zip reports', alt='ditto -c -k --keepParent reports reports.zip')

# 73
f = {'restore/existing.txt': 'already here'}
case('archive', 'easy', 'changes', 'extract backup.tar.gz into the restore folder',
     'mkdir -p stage/data/img\nprintf alpha > stage/data/a.txt\nprintf bravo > stage/data/img/b.txt\n'
     'tar -czf backup.tar.gz -C stage data\nrm -rf stage\n' + mk(f),
     'tar -xzf backup.tar.gz -C restore',
     [has('restore/data/a.txt', 'alpha'), has('restore/data/img/b.txt', 'bravo'), '[[ ! -e data && -f backup.tar.gz ]]'] + keep(f),
     wrong='tar -xzf backup.tar.gz', alt='(cd restore && tar xf ../backup.tar.gz)')

# 74
case('archive', 'easy', 'reports', 'show me whats inside photos.zip without unpacking it',
     'mkdir -p stage/photos/raw\nprintf j1 > stage/photos/beach.jpg\nprintf j2 > stage/photos/city.jpg\n'
     'printf d1 > stage/photos/raw/IMG_0042.dng\n(cd stage && zip -rq ../photos.zip photos)\nrm -rf stage\n',
     'unzip -l photos.zip',
     [oh('beach.jpg'), oh('city.jpg'), oh('IMG_0042.dng'), '[[ ! -e photos && ! -e beach.jpg && -f photos.zip ]]',
      '[[ "$(ls -A | wc -l | tr -d " ")" == 1 ]]'],
     wrong='unzip photos.zip', alt='zipinfo -1 photos.zip')

# 75
f = {'project/src/index.js': 'console.log(1)', 'project/package.json': '{}', 'project/.gitignore': 'node_modules/\n',
     'project/node_modules/lodash/index.js': 'lodash', 'project/.git/HEAD': 'ref: refs/heads/main\n'}
TL = 'tar -tzf project.tar.gz | '
case('archive', 'hard', 'changes',
     'make a tar.gz of the project folder called project.tar.gz but leave out node_modules and the .git folder',
     mk(f), 'tar --exclude node_modules --exclude .git -czf project.tar.gz project',
     ['[[ -f project.tar.gz ]]', TL + "grep -Eq '(^|/)src/index\\.js$'", TL + "grep -Eq '(^|/)package\\.json$'",
      TL + "grep -Eq '(^|/)\\.gitignore$'", '! ' + TL + "grep -Eq '(^|/)node_modules(/|$)'",
      '! ' + TL + "grep -Eq '(^|/)\\.git(/|$)'", 'file project.tar.gz | grep -q gzip'] + keep(f),
     wrong='tar -czf project.tar.gz project',
     alt="tar -czf project.tar.gz --exclude='node_modules' --exclude='.git' -C project .")
