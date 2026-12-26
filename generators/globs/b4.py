"""Batch 4: leaving one name out, option values with spaces or special characters, capitalisation, no matches."""

from lib import C, F, GIT, commit, gone, into, listing, ren, staged

# 76 all except one: contrast with 77
s = F("notes-keep.txt", "a.txt", "b.log", "c d.txt", "sub/e.txt")
C("exclude", "delete all files in this folder except notes-keep.txt, and don't touch the subfolders", s,
  "find . -maxdepth 1 -type f ! -name notes-keep.txt -delete", "rm *",
  'for f in *(.); do [[ $f == notes-keep.txt ]] || rm -- "$f"; done',
  expect=gone(s, "a.txt", "b.log", "c d.txt"))

# 77
s = F("jan.csv", "feb.csv", "summary.csv", "q1 totals.csv", "summary.csv.bak", "csv-notes.txt", "raw/old.csv")
C("exclude", "move the csv files from here into raw/, all of them except summary.csv", s,
  "find . -maxdepth 1 -name '*.csv' ! -name summary.csv -exec mv {} raw/ \\;", "mv *.csv raw/",
  "setopt extendedglob; mv *.csv~summary.csv raw/",
  expect=into(s, "raw", "jan.csv", "feb.csv", "q1 totals.csv"))

# 78 contrast with 79
s = F("webapp/index.js", "webapp/node_modules/x/y.js", "webapp/src/app.js", "webapp/src/node_modules_readme.txt")
C("exclude", "tar the webapp folder into webapp.tgz without node_modules", s,
  "tar -czf webapp.tgz --exclude=node_modules webapp", "tar -czf webapp.tgz webapp",
  "tar --exclude 'node_modules' -czf webapp.tgz webapp",
  ignore=["./work/webapp.tgz"],
  conds=listing("tar -tzf webapp.tgz", ["webapp/index.js", "webapp/src/app.js", "webapp/src/node_modules_readme.txt"],
                ["node_modules/"]),
  kind="changes")

# 79
s = F("repo/.git/config", "repo/.git/objects/ab/cd", "repo/.gitignore", "repo/a.c", "repo/docs/git.md")
C("exclude", "zip up the repo folder as repo.zip but leave its .git directory out", s,
  "zip -r repo.zip repo -x 'repo/.git/*'", "zip -r repo.zip repo", "zip -qr repo.zip repo -x '*/.git/*'",
  ignore=["./work/repo.zip"],
  conds=listing("unzip -Z1 repo.zip", ["repo/.gitignore", "repo/a.c", "repo/docs/git.md"], ["repo/.git/config", "repo/.git/objects/"]),
  kind="changes")

# 80
s = {"c.txt": "v1\n"}
later = {"c.txt": "v2\n", "a.py": "print(1)\n", "secrets.env": "KEY=abc\n", "conf/b.yml": "x: 1\n"}
C("exclude", "stage everything except secrets.env", s,
  "git add -- . ':!secrets.env'", "git add .", "git add -A -- . ':(exclude)secrets.env'",
  pre=f"{GIT} && git add c.txt && {commit('initial', 1)}", later=later,
  conds=[staged("a.py", "c.txt", "conf/b.yml")], kind="changes")

# 81
s = {"app.cfg": "password = APPLINE\n", "lib/db.py": "password LIBLINE\n", "vendor/pkg/x.py": "password VENDORLINE\n",
     "lib/vendor.txt": "password NOTADIR\n", "readme.md": "nothing here\n"}
C("exclude", "search this folder recursively for the word password but skip the vendor directory", s,
  "grep -r --exclude-dir=vendor password .", "grep -r password .", "grep -rn password --exclude-dir=vendor .",
  has=["APPLINE", "LIBLINE", "NOTADIR"], hasnt=["VENDORLINE"])

# 82 option values with spaces
s = {"app.py": "v1\n", "other.txt": "v1\n"}
later = {"app.py": "v2\n", "other.txt": "v2\n", "new.txt": "new\n"}
C("option-value", "commit what's staged with the message fix login redirect loop", s,
  'git commit -m "fix login redirect loop"', 'git commit -am "fix login redirect loop"',
  "git commit -q --message='fix login redirect loop'",
  pre=f"{GIT} && git add . && {commit('initial', 1)}", later=later, pre2="git add app.py",
  conds=['[[ "$(git log -1 --format=%s)" == "fix login redirect loop" ]]',
         '[[ "$(git show --name-only --format= HEAD)" == app.py ]]',
         '[[ "$(git rev-list --count HEAD)" == 2 ]]'],
  kind="changes")

# 83
subjects = ["initial", "add login", "add export", "fix export date", "bump version"]
s = {f"f{n}.txt": f"{n}\n" for n in range(1, 6)}
pre = GIT + "".join(f" && git add f{n}.txt && {commit(subject, n)}" for n, subject in enumerate(subjects, 1))
C("option-value", "show the last three commits as short hash, author name and subject with ' | ' between them", s,
  "git log -3 --format='%h | %an | %s'", "git log -3 --oneline", "git log -n 3 --pretty=format:'%h | %an | %s'",
  pre=pre,
  conds=["""[[ "$(grep -c '' "$MEANT_STDOUT")" == 3 ]]"""]
  + [f"""grep -Eq '^[0-9a-f]{{7,40}} \\| Sam Tester \\| {subject}$' "$MEANT_STDOUT" """ for subject in subjects[2:]],
  kind="reports")

# 84
people = [("initial", None), ("add parser", "Mary Ann Lee <mal@example.com>"), ("update docs", "Mary Smith <ms@example.com>"),
          ("fix parser tests", "Mary Ann Lee <mal@example.com>"), ("tidy imports", "Ann Lee <al@example.com>")]
s = {f"g{n}.txt": f"{n}\n" for n in range(1, 6)}
pre = GIT + "".join(f" && git add g{n}.txt && {commit(subject, n, who)}" for n, (subject, who) in enumerate(people, 1))
C("option-value", "which commits were written by Mary Ann Lee? one line each", s,
  "git log --oneline --author='Mary Ann Lee'", "git log --oneline --author=Mary",
  '''git log --author="Mary Ann Lee" --format='%h %s' ''',
  pre=pre, has=["add parser", "fix parser tests"], hasnt=["update docs", "initial", "tidy imports"])

# 85 a phrase to search for: contrast with 86
s = {"server.log": "10:01 connection reset by peer from 10.0.0.5\n10:02 connection established\n10:03 peer said hello\n"
                   "10:04 connection reset by peer from 10.0.0.9\n", "peer": "connection WRONGFILE\n"}
C("option-value", "show the lines in server.log containing connection reset by peer", s,
  "grep 'connection reset by peer' server.log", "grep connection server.log",
  'grep -F "connection reset by peer" server.log',
  has=["10.0.0.5", "10.0.0.9"], hasnt=["established", "hello", "WRONGFILE"])

# 86
s = {"gateway.log": "a upstream timed out\nb upstream ok\nc timed out waiting\nd upstream timed out\ne upstream timed out\n"}
C("option-value", "how many lines of gateway.log contain upstream timed out", s,
  "grep -c 'upstream timed out' gateway.log", "grep -c upstream gateway.log",
  "grep 'upstream timed out' gateway.log | wc -l", num=3)

# 87
s = {"cities.txt": "New York,NY\nNewark,NJ\nYork,PA\nflight New York to New York\n",
     "cities-backup.txt": "New York,NY\n"}
C("option-value", "in cities.txt change every New York to Boston", s,
  "sed -i '' 's/New York/Boston/g' cities.txt", "sed -i '' 's/New York/Boston/' cities.txt",
  "perl -pi -e 's/New York/Boston/g' cities.txt",
  expect={**s, "cities.txt": "Boston,NY\nNewark,NJ\nYork,PA\nflight Boston to Boston\n"})

# 88
s = F("main.c")
C("option-value", "tag the current commit as v2.0 with the message second major release", s,
  'git tag -a v2.0 -m "second major release"', "git tag v2.0", "git tag -m 'second major release' v2.0",
  pre=f"{GIT} && git add . && {commit('initial', 1)}",
  conds=['[[ "$(git cat-file -t v2.0)" == tag ]]',
         """[[ "$(git tag -l --format='%(contents:subject)' v2.0)" == "second major release" ]]""",
         """[[ "$(git rev-parse 'v2.0^{commit}')" == "$(git rev-parse HEAD)" ]]"""],
  kind="changes")

# 89 special characters in a plain argument
s = {"todo.txt": "* call mom\n", "a.txt": "x\n", "b.txt": "y\n"}
C("quote-argument", "add the line * buy milk to the end of todo.txt", s,
  "echo '* buy milk' >> todo.txt", "echo * buy milk >> todo.txt", '''printf '%s\\n' "* buy milk" >> todo.txt''',
  expect={**s, "todo.txt": "* call mom\n* buy milk\n"})

# 90
s = {"app.log": "[ERROR] disk full\n[INFO] started OK\n[WARN] slow\n[ERROR] db down\n", "R": "x\n"}
C("quote-argument", "show the lines in app.log that contain [ERROR]", s,
  "grep -F '[ERROR]' app.log", "grep '[ERROR]' app.log", "grep '\\[ERROR\\]' app.log",
  has=["disk full", "db down"], hasnt=["started", "slow"])

# 91
s = {"prices.txt": "coffee $5.00\nbagel $5100 typo\ntea $3.00\n"}
C("quote-argument", "which lines of prices.txt have $5.00 in them", s,
  "grep -F '$5.00' prices.txt", 'grep "$5.00" prices.txt', "grep '\\$5\\.00' prices.txt",
  has=["coffee"], hasnt=["bagel", "tea"])

# 92 capitalisation
s = F("README.md", "docs/Readme.txt", "lib/readme", "lib/READ.me", "docs/unreadme.txt")
C("letter-case", "find all the readme files below here, whatever the capitalisation (README.md, Readme.txt, readme ...)", s,
  "find . -iname 'readme*'", "find . -name 'README*'", 'find . -type f -iname "readme*"',
  has=["README.md", "docs/Readme.txt", "lib/readme"], hasnt=["READ.me", "unreadme"])

# 93 contrast with 94
s = {"app.log": "ERROR one\nError two\nerror three\nwarning four\n"}
C("letter-case", "look for error in app.log, in any capitalisation", s,
  "grep -i error app.log", "grep error app.log", "grep -in 'error' app.log",
  has=["one", "two", "three"], hasnt=["four"])

# 94
s = {"build.log": "WARN alpha\nwarn beta\nWarn gamma\nWARN delta\ninfo epsilon\n"}
C("letter-case", "show the lines of build.log that have WARN in capitals exactly, not warn or Warn", s,
  "grep WARN build.log", "grep -i warn build.log", "grep -n 'WARN' build.log",
  has=["alpha", "delta"], hasnt=["beta", "gamma", "epsilon"])

# 95
s = {"Notes.TXT": "remember the milk\n", "budget.txt": "42\n", "keepme.md": "keep\n"}
C("letter-case", "pull just notes.txt out of backup.zip. I'm not sure how it's capitalised inside the archive", s,
  "unzip -C backup.zip notes.txt", "unzip backup.zip", "unzip -q -C backup.zip 'notes.txt'",
  pre="zip -q backup.zip Notes.TXT budget.txt && rm Notes.TXT budget.txt",
  ignore=["./work/backup.zip"],
  expect={"Notes.TXT": "remember the milk\n", "keepme.md": "keep\n"})

# 96
s = F("readme.md", "other.txt")
C("letter-case", "the readme is tracked in git as readme.md. rename it to README.md so that git records the rename", s,
  "git mv readme.md README.md", "git add README.md", "git mv -f readme.md README.md",
  pre=f"{GIT} && git add . && {commit('initial', 1)}",
  expect=ren(s, "readme.md", "README.md"),
  conds=['[[ "$(git ls-files | LC_ALL=C sort)" == "README.md\nother.txt" ]]'])

# 97 no matches: contrast set 97, 98, 99
s = F("tmp", "a.tmpl", "notes.txt")
C("no-matches", "clear out any .tmp files in here (there may be none) and then make a folder called build", s,
  "rm -f *.tmp(N); mkdir build", "rm *.tmp && mkdir build", "find . -maxdepth 1 -name '*.tmp' -delete; mkdir build",
  conds=["[[ -d build ]]"], kind="changes")

# 98
s = F("a.dmp", "b.dmp", "core", "score.txt", "dmp.txt")
C("no-matches", "delete the crash dumps: anything named core.something and any .dmp file, whichever of those exist", s,
  "rm -f core.*(N) *.dmp(N)", "rm core.* *.dmp",
  "find . -maxdepth 1 \\( -name 'core.*' -o -name '*.dmp' \\) -delete",
  expect=gone(s, "a.dmp", "b.dmp"))

# 99
s = F("a.txt", "csv.md", "data/b.csv")
C("no-matches", "how many csv files are in this folder? print a number, 0 if there are none", s,
  "find . -maxdepth 1 -name '*.csv' | wc -l", "ls *.csv(N) | wc -l", "files=(*.csv(N)); echo $#files", num=0)

# 100
s = {"README.md": "r\n", "docs/guide.md": "g1\n", "main.c": "c\n"}
pre = (f"{GIT} && git add README.md && {commit('add readme', 1)} && git add docs/guide.md && {commit('add guide', 2)}"
       f" && git add main.c && {commit('add code', 3)} && print two >> docs/guide.md && git add docs/guide.md"
       f" && {commit('tweak guide', 4)}")
C("tool-pattern", "which commits touched markdown files, anywhere in the repo? one line per commit", s,
  "git log --oneline -- '*.md'", "git log --oneline -- *.md", "git log --format='%h %s' -- '*.md'",
  pre=pre, expect={**s, "docs/guide.md": "g1\ntwo\n"},
  has=["add readme", "add guide", "tweak guide"], hasnt=["add code"], kind="reports")
