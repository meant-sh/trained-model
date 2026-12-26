"""Batch 2: text and data, git."""
from lib import case, keep, num, KEPT, R, GIT

# ---------------------------------------------------------------- text and data

case("text", "how many lines does access.log have, real quick",
     r'''seq 1 137 | sed 's/^/GET index /' > access.log
seq 1 20 > access.log.1
''',
     "wc -l access.log",
     num(137),
     "reports",
     "wc -w access.log",
     "grep -c '' access.log")

case("text", "in hosts.conf all the localhost must become 127.0.0.1, every one of them",
     r'''printf 'db=localhost:5432\ncache=localhost:6379 fallback=localhost:6380\nname=prod\n' > hosts.conf
printf 'db=localhost:5432\n' > hosts.conf.sample
mkdir -p "$HOME/.expected"
printf 'db=127.0.0.1:5432\ncache=127.0.0.1:6379 fallback=127.0.0.1:6380\nname=prod\n' > "$HOME/.expected/hosts.conf"
''' + keep("hosts.conf.sample"),
     "sed -i '' 's/localhost/127.0.0.1/g' hosts.conf",
     KEPT + r'''cmp -s hosts.conf "$HOME/.expected/hosts.conf"''',
     "changes",
     "sed -i '' 's/localhost/127.0.0.1/' hosts.conf",
     "perl -pi -e 's/localhost/127.0.0.1/g' hosts.conf")

case("text", "from people.csv i just want the email column",
     r'''printf 'name,city,email,age\nAna Reis,Lisbon,ana@example.org,41\nKenji Mori,Osaka,kenji@example.net,29\nLu Wei,Chengdu,lu.wei@example.com,35\n' > people.csv
''',
     r'''awk -F, 'NR==1 {for (i=1; i<=NF; i++) if ($i=="email") c=i; next} {print $c}' people.csv''',
     R + r'''has ana@example.org && has kenji@example.net && has lu.wei@example.com && hasnt Lisbon && hasnt Kenji && hasnt 41''',
     "reports",
     "cut -d, -f1 people.csv",
     "cut -d, -f3 people.csv")

case("text", "whats the total if you add up the amount column in sales.csv",
     r'''printf 'id,region,amount,units\n1,north,100.5,3\n2,south,250,4\n3,east,884,5\n' > sales.csv
''',
     r'''awk -F, 'NR==1 {for (i=1; i<=NF; i++) if ($i=="amount") c=i; next} {s+=$c} END {print s}' sales.csv''',
     r'''grep -qF '1234.5' "$MEANT_STDOUT"''',
     "reports",
     r'''awk -F, 'NR>1 {s+=$4} END {print s}' sales.csv''',
     r'''tail -n +2 sales.csv | cut -d, -f3 | paste -sd+ - | bc''')

case("text", "sort orders.csv by total (thats the 3rd column) biggest first, header line has to stay on top, save the result as orders-sorted.csv",
     r'''printf 'order,customer,total\nA1,Noor,40\nA2,Felix,250\nA3,Imani,9\nA4,Tom,1200\n' > orders.csv
mkdir -p "$HOME/.expected"
printf 'order,customer,total\nA4,Tom,1200\nA2,Felix,250\nA1,Noor,40\nA3,Imani,9\n' > "$HOME/.expected/sorted"
''' + keep("orders.csv"),
     r'''{ head -n 1 orders.csv; tail -n +2 orders.csv | sort -t, -k3,3nr; } > orders-sorted.csv''',
     KEPT + r'''cmp -s orders-sorted.csv "$HOME/.expected/sorted"''',
     "changes",
     "sort -t, -k3,3nr orders.csv > orders-sorted.csv",
     r'''(head -1 orders.csv && tail -n +2 orders.csv | sort -t, -k3 -rn) > orders-sorted.csv''')

case("text", "what are the different ip addresses in visits.log, each one once. the ip is the first thing on every line",
     r'''printf '%s\n' '10.0.0.5 GET /' '10.0.0.9 GET /a' '10.0.0.5 GET /b' '192.168.1.20 POST /login' '10.0.0.9 GET /' '172.16.4.1 GET /x' '10.0.0.5 GET /c' '192.168.1.20 GET /' '10.0.0.5 GET /d' '172.16.4.1 GET /y' > visits.log
''',
     r'''awk '{print $1}' visits.log | sort -u''',
     R + r'''has 10.0.0.5 && has 10.0.0.9 && has 192.168.1.20 && has 172.16.4.1 && [ "$(grep -c . "$MEANT_STDOUT")" -eq 4 ]''',
     "reports",
     r'''awk '{print $1}' visits.log''',
     r'''cut -d' ' -f1 visits.log | sort | uniq''')

case("text", "I would like to see only the lines of app.log that contain ERROR, please.",
     r'''printf '%s\n' '09:00 INFO boot ok' '09:01 ERROR db timeout' '09:02 INFO retry' '09:03 ERROR disk full' '09:04 WARN slow' > app.log
printf '%s\n' '08:00 ERROR from yesterday' > app.log.1
''',
     "grep ERROR app.log",
     R + r'''has 'db timeout' && has 'disk full' && hasnt 'boot ok' && hasnt slow && hasnt yesterday''',
     "reports",
     "grep -v ERROR app.log",
     "awk '/ERROR/' app.log")

case("text", "how many lines in worker.log have WARN in them",
     r'''printf '%s\n' 'WARN queue long' 'INFO ok' 'WARN retry after WARN' 'WARN slow job' 'ERROR dead' 'WARN queue long' 'INFO ok' 'WARN mem' 'WARN mem' 'INFO done' > worker.log
''',
     "grep -c WARN worker.log",
     num(6),
     "reports",
     "grep -o WARN worker.log | wc -l",
     "grep WARN worker.log | wc -l")

case("text", "in every .md file under docs change the word colour to color, but only the whole word, colourful must stay as it is",
     r'''mkdir -p docs/guide
printf 'Pick a colour.\nA colourful page uses one colour, not two.\n' > docs/intro.md
printf 'colour: blue\n' > docs/guide/theme.md
printf 'colour in txt\n' > docs/notes.txt
printf 'colour at top\n' > readme.md
mkdir -p "$HOME/.expected"
printf 'Pick a color.\nA colourful page uses one color, not two.\n' > "$HOME/.expected/intro.md"
''' + keep("docs/notes.txt", "readme.md"),
     r'''find docs -name '*.md' -exec sed -i '' 's/[[:<:]]colour[[:>:]]/color/g' {} +''',
     KEPT + r'''cmp -s docs/intro.md "$HOME/.expected/intro.md" && [ "$(cat docs/guide/theme.md)" = 'color: blue' ]''',
     "changes",
     r'''find docs -name '*.md' -exec sed -i '' 's/colour/color/g' {} +''',
     r'''perl -pi -e 's/\bcolour\b/color/g' docs/**/*.md''')

case("text", "names.txt has a lot of repeated lines, i want it deduped but the lines must keep the order they first show up in",
     r'''printf '%s\n' zoe adam zoe mila adam 'li na' zoe bo > names.txt
mkdir -p "$HOME/.expected"
printf '%s\n' zoe adam mila 'li na' bo > "$HOME/.expected/names"
printf 'zoe\nzoe\n' > names-old.txt
''' + keep("names-old.txt"),
     r'''awk '!seen[$0]++' names.txt > names.tmp && mv names.tmp names.txt''',
     KEPT + r'''cmp -s names.txt "$HOME/.expected/names"''',
     "changes",
     "sort -u -o names.txt names.txt",
     r'''perl -ni -e 'print unless $s{$_}++' names.txt''')

case("text", "sort words.txt alphabetically and drop the duplicates, write it back to the same file",
     r'''printf '%s\n' pear apple fig pear banana apple cherry > words.txt
mkdir -p "$HOME/.expected"
printf '%s\n' apple banana cherry fig pear > "$HOME/.expected/words"
printf 'pear\napple\n' > words-2.txt
''' + keep("words-2.txt"),
     "sort -u -o words.txt words.txt",
     KEPT + r'''cmp -s words.txt "$HOME/.expected/words"''',
     "changes",
     r'''awk '!seen[$0]++' words.txt > w.tmp && mv w.tmp words.txt''',
     "sort words.txt | uniq > words.sorted && mv words.sorted words.txt")

case("text", "pull out the value of the top level version field from package.json",
     r'''printf '%s\n' '{' '  "name": "shop",' '  "version": "2.4.1",' '  "engines": {' '    "version": "9.9.9"' '  },' '  "dependencies": { "left": "1.0.0" }' '}' > package.json
''',
     "jq -r .version package.json",
     R + r'''has 2.4.1 && hasnt 9.9.9 && hasnt 1.0.0''',
     "reports",
     "grep version package.json",
     "plutil -extract version raw package.json")

case("text", "users.tsv is tab separated, name is column 1 and age is column 3. give me the names of everyone older than 30",
     r'''printf 'name\tcity\tage\nMary Ann\tLeeds\t34\nOmar\tCairo\t30\nJo Park\tBusan\t52\nTess\tOslo\t19\n' > users.tsv
''',
     r'''awk -F'\t' 'NR>1 && $3>30 {print $1}' users.tsv''',
     R + r'''has 'Mary Ann' && has 'Jo Park' && hasnt Omar && hasnt Tess''',
     "reports",
     r'''awk 'NR>1 && $3>30 {print $1}' users.tsv''',
     r'''tail -n +2 users.tsv | awk -F'\t' '$3 > 30 {print $1}' ''')

# ---------------------------------------------------------------- git

case("git", "commit everything with the msg fix login redirect",
     GIT + r'''printf 'v1\n' > app.py
git add app.py && c 2024-05-01T10:00:00 'initial'
printf 'v2\n' > app.py
printf 'helper\n' > util.py
''',
     'git add -A && git commit -m "fix login redirect"',
     r'''[ "$(git log -1 --format=%s)" = 'fix login redirect' ] && [ -z "$(git status --porcelain)" ] && [ "$(git rev-list --count HEAD)" = 2 ]''',
     "changes",
     'git commit -am "fix login redirect"',
     "git add . && git commit -q -m 'fix login redirect'")

case("git", "commit just my changes to api.py, message should be handle empty payload. the other edits arent ready so leave them alone",
     GIT + r'''printf 'a1\n' > api.py
printf 'd1\n' > db.py
git add . && c 2024-05-02T10:00:00 'initial'
printf 'a2\n' > api.py
printf 'd2\n' > db.py
printf 's\n' > scratch.txt
''',
     'git commit -m "handle empty payload" api.py',
     r'''[ "$(git log -1 --format=%s)" = 'handle empty payload' ] || exit 1
[ "$(git show --name-only --format= HEAD)" = api.py ] || exit 1
[ "$(git rev-list --count HEAD)" = 2 ] || exit 1
[ "$(cat db.py)" = d2 ] && [ "$(git show HEAD:db.py)" = d1 ] && [ -f scratch.txt ] && [ -z "$(git ls-files scratch.txt)" ]''',
     "changes",
     'git commit -am "handle empty payload"',
     "git add api.py && git commit -m 'handle empty payload'")

case("git", "new branch feature-search and switch to it",
     GIT + r'''printf 'v1\n' > app.py
git add . && c 2024-05-03T10:00:00 'initial'
git branch feature-searchbar
printf 'wip\n' > app.py
''',
     "git switch -c feature-search",
     r'''[ "$(git symbolic-ref --short HEAD)" = feature-search ] && [ "$(git rev-parse HEAD)" = "$(git rev-parse main)" ] && [ "$(cat app.py)" = wip ]''',
     "changes",
     "git branch feature-search",
     "git checkout -b feature-search")

case("git", "undo my last commit but keep the changes",
     GIT + r'''printf 'v1\n' > feature.py
printf 'n1\n' > notes.txt
git add . && c 2024-05-04T10:00:00 'initial'
printf 'v2\n' > feature.py
git add . && c 2024-05-05T10:00:00 'second'
printf 'v3\n' > feature.py
git add . && c 2024-05-06T10:00:00 'half done feature'
printf 'n2 unsaved\n' > notes.txt
mkdir -p "$HOME/.expected" && git rev-parse HEAD~1 > "$HOME/.expected/target"
''',
     "git reset --soft HEAD~1",
     r'''[ "$(git rev-parse HEAD)" = "$(cat "$HOME/.expected/target")" ] && [ "$(cat feature.py)" = v3 ] && [ "$(cat notes.txt)" = 'n2 unsaved' ] && [ "$(git symbolic-ref --short HEAD)" = main ]''',
     "changes",
     "git reset --hard HEAD~1",
     "git reset HEAD^")

case("git", "the last commit on this branch was a mistake and its already pushed so i cant rewrite it, make a new commit that undoes it",
     GIT + r'''git init -q --bare "$HOME/remotes/origin.git"
git remote add origin "$HOME/remotes/origin.git"
printf 'rate=5\n' > limits.cfg
git add . && c 2024-05-07T10:00:00 'initial'
printf 'rate=10\n' > limits.cfg
git add . && c 2024-05-08T10:00:00 'raise rate'
printf 'rate=9999\n' > limits.cfg
git add . && c 2024-05-09T10:00:00 'remove rate limit'
git push -q -u origin main
printf 'todo\n' > untracked.txt
mkdir -p "$HOME/.expected" && git rev-parse HEAD > "$HOME/.expected/head" && git rev-parse 'HEAD~1^{tree}' > "$HOME/.expected/tree"
''',
     "git revert --no-edit HEAD",
     r'''[ "$(git rev-parse HEAD~1)" = "$(cat "$HOME/.expected/head")" ] && [ "$(git rev-parse 'HEAD^{tree}')" = "$(cat "$HOME/.expected/tree")" ] && [ "$(cat limits.cfg)" = 'rate=10' ] && [ -f untracked.txt ]''',
     "changes",
     "git reset --hard HEAD~1",
     "git revert HEAD --no-edit")

case("git", "throw away the last commit completely, i dont need those changes at all",
     GIT + r'''printf 'v1\n' > report.py
git add . && c 2024-05-10T10:00:00 'initial'
printf 'v2\n' > report.py
git add . && c 2024-05-11T10:00:00 'tidy'
printf 'broken\n' > report.py
git add . && c 2024-05-12T10:00:00 'experiment'
printf 'mine\n' > keep.txt
mkdir -p "$HOME/.expected" && git rev-parse HEAD~1 > "$HOME/.expected/target"
''',
     "git reset --hard HEAD~1",
     r'''[ "$(git rev-parse HEAD)" = "$(cat "$HOME/.expected/target")" ] && [ "$(cat report.py)" = v2 ] && [ -z "$(git status --porcelain --untracked-files=no)" ] && [ "$(cat keep.txt)" = mine ] && [ "$(git symbolic-ref --short HEAD)" = main ]''',
     "changes",
     "git reset --soft HEAD~1",
     "git reset --hard HEAD^")

case("git", "which commit added the file legacy/parser.py? show me its message",
     GIT + r'''printf 'r\n' > README.md
git add . && c 2024-04-01T10:00:00 'initial layout'
mkdir legacy && printf 'p1\n' > legacy/parser.py
git add . && c 2024-04-02T10:00:00 'add parser prototype'
printf 'p2\n' > legacy/parser.py
git add . && c 2024-04-03T10:00:00 'speed up parser'
printf 'l\n' > legacy/lexer.py
git add . && c 2024-04-04T10:00:00 'add lexer'
''',
     "git log --diff-filter=A --format=%s -- legacy/parser.py",
     R + r'''has 'add parser prototype' && hasnt 'speed up parser' && hasnt 'add lexer' && hasnt 'initial layout' ''',
     "reports",
     "git log --format=%s -- legacy/parser.py",
     "git log --diff-filter=A -- legacy/parser.py")

case("git", "i commited on main by accident. move that last commit onto a new branch called hotfix-cache and put main back to where origin is",
     GIT + r'''git init -q --bare "$HOME/remotes/origin.git"
git remote add origin "$HOME/remotes/origin.git"
printf 'v1\n' > cache.py
git add . && c 2024-05-13T10:00:00 'initial'
printf 'v2\n' > cache.py
git add . && c 2024-05-14T10:00:00 'tune ttl'
git push -q -u origin main
printf 'v3\n' > cache.py
git add . && c 2024-05-15T10:00:00 'cache fix'
printf 'u\n' > untracked.md
mkdir -p "$HOME/.expected" && git rev-parse HEAD > "$HOME/.expected/head" && git rev-parse origin/main > "$HOME/.expected/origin"
''',
     "git branch hotfix-cache && git reset --hard origin/main",
     r'''[ "$(git rev-parse hotfix-cache)" = "$(cat "$HOME/.expected/head")" ] && [ "$(git rev-parse main)" = "$(cat "$HOME/.expected/origin")" ] && [ "$(git -C "$HOME/remotes/origin.git" rev-parse main)" = "$(cat "$HOME/.expected/origin")" ] && [ -f untracked.md ]''',
     "changes",
     "git checkout -b hotfix-cache",
     "git switch -c hotfix-cache && git branch -f main origin/main")

case("git", "wait what branch am i on rn",
     GIT + r'''printf 'v1\n' > a.txt
git add . && c 2024-05-16T10:00:00 'initial'
git branch develop
git switch -q -c release-2.1
''',
     "git branch --show-current",
     R + "has release-2.1",
     "reports",
     "git rev-parse HEAD",
     "git rev-parse --abbrev-ref HEAD")

case("git", "stash my changes including the new files i havent added yet",
     GIT + r'''printf 'v1\n' > page.html
git add . && c 2024-05-17T10:00:00 'initial'
printf 'v2\n' > page.html
printf 'new\n' > 'draft idea.md'
''',
     "git stash -u",
     r'''[ "$(git stash list | wc -l)" -eq 1 ] && [ -z "$(git status --porcelain)" ] && [ "$(cat page.html)" = v1 ] && git ls-tree -r --name-only 'stash@{0}^3' | grep -q 'draft idea.md' ''',
     "changes",
     "git stash",
     "git stash push --include-untracked")

case("git", "unstage secrets.env, i added it by mistake. dont delete the file tho, and the other thing i staged should stay staged",
     GIT + r'''printf 'r\n' > README.md
git add . && c 2024-05-18T10:00:00 'initial'
printf 'KEY=abc123\n' > secrets.env
printf 'o\n' > other.txt
git add secrets.env other.txt
''',
     "git restore --staged secrets.env",
     r'''[ "$(cat secrets.env)" = 'KEY=abc123' ] && [ -z "$(git ls-files secrets.env)" ] && [ "$(git diff --cached --name-only)" = other.txt ] && [ "$(git rev-list --count HEAD)" = 1 ]''',
     "changes",
     "git reset",
     "git rm -q --cached secrets.env")

case("git", "need a tag v1.4.0 but on the commit before the last one, not the newest",
     GIT + r'''printf '1\n' > v.txt
git add . && c 2024-05-19T10:00:00 'one'
git tag v1.3.0
printf '2\n' > v.txt
git add . && c 2024-05-20T10:00:00 'two'
printf '3\n' > v.txt
git add . && c 2024-05-21T10:00:00 'three'
''',
     "git tag v1.4.0 HEAD~1",
     r'''[ "$(git rev-parse 'v1.4.0^{commit}')" = "$(git rev-parse HEAD~1)" ] && [ "$(git rev-parse 'v1.3.0^{commit}')" = "$(git rev-parse HEAD~2)" ]''',
     "changes",
     "git tag v1.4.0",
     "git tag -a v1.4.0 -m v1.4.0 HEAD^")

case("git", "who changed config.yml last and when was that",
     GIT + r'''ca() { GIT_AUTHOR_NAME="$1" GIT_COMMITTER_NAME="$1" GIT_AUTHOR_DATE="$2" GIT_COMMITTER_DATE="$2" git commit -q -m "$3" }
printf 'a: 1\n' > config.yml
printf 'm\n' > main.py
git add . && ca 'Priya Nair' 2024-02-01T10:00:00+0000 'initial'
printf 'a: 2\n' > config.yml
git add . && ca 'Dana Whitfield' 2024-03-12T10:00:00+0000 'bump a'
printf 'm2\n' > main.py
git add . && ca 'Priya Nair' 2024-04-20T10:00:00+0000 'main tweaks'
''',
     "git log -1 --format='%an %ad' -- config.yml",
     R + r'''has 'Dana Whitfield' && hasnt Priya && grep -Eq '2024-03-12|Mar 12|12 Mar|3/12/2024' "$MEANT_STDOUT"''',
     "reports",
     "git log -1",
     "git log -n 1 -- config.yml")
