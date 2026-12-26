"""Batch 1: files, archives, lists and the first git cases."""

from common import C, GITINIT, K, KEEP, S, commit, gone, has, lst, png, snap, zeros

# 1
C("move-into-new-folder", "changes",
  "make a folder called invoices and put all the pdfs from this folder in it",
  S(r'''
printf 'jan\n' > 'jan invoice.pdf'; printf 'feb\n' > feb.pdf; printf 'mar\n' > mar-2026.pdf
printf 'txt\n' > report.pdf.txt; printf 'list\n' > pdfs.txt
mkdir archive; printf 'old\n' > archive/old.pdf
''', snap("report.pdf.txt", "pdfs.txt", "archive/old.pdf")),
  "mkdir invoices && mv *.pdf invoices/",
  K(has("invoices/jan invoice.pdf", "jan"), has("invoices/feb.pdf", "feb"), has("invoices/mar-2026.pdf", "mar"),
    lst("invoices", "jan invoice.pdf", "feb.pdf", "mar-2026.pdf"),
    gone("feb.pdf"), gone("jan invoice.pdf"), gone("mar-2026.pdf"), KEEP),
  "mkdir invoices && mv *pdf* invoices/",
  r"mkdir -p invoices && find . -maxdepth 1 -type f -name '*.pdf' -exec mv {} invoices/ \;")

# 2
C("backup-then-edit", "changes",
  "Back up config.yml as config.yml.bak, then change the port in it from 8080 to 9090.",
  S(r'''
printf 'name: api\nport: 8080\nworkers: 4\n' > config.yml
printf 'name: web\nport: 8080\n' > config.yaml
printf 'name: api\nport: 80\n' > config.yml.orig
''', snap("config.yaml", "config.yml.orig")),
  "cp config.yml config.yml.bak && sed -i '' 's/8080/9090/' config.yml",
  K(has("config.yml.bak", "name: api\nport: 8080\nworkers: 4"),
    has("config.yml", "name: api\nport: 9090\nworkers: 4"), KEEP),
  "sed -i '' 's/8080/9090/' config.yml && cp config.yml config.yml.bak",
  "cp -p config.yml config.yml.bak && sed -i '' 's/port: 8080/port: 9090/' config.yml")

# 3
C("backup-then-edit", "changes",
  "save a copy of hosts.txt with todays date on the end (like hosts.txt.2026-03-09) and after that add the line 10.0.0.9 buildbox to the original",
  S(r'''
printf '127.0.0.1 localhost\n10.0.0.5 nas\n' > hosts.txt
printf '127.0.0.1 localhost\n' > hosts.txt.2025-01-01
printf 'unrelated\n' > hosts.txt.bak
''', snap("hosts.txt.2025-01-01", "hosts.txt.bak")),
  "cp hosts.txt \"hosts.txt.$(date +%F)\" && echo '10.0.0.9 buildbox' >> hosts.txt",
  K(r'''[[ "$(<"hosts.txt.$(date +%F)")" == $'127.0.0.1 localhost\n10.0.0.5 nas' ]]''',
    has("hosts.txt", "127.0.0.1 localhost\n10.0.0.5 nas\n10.0.0.9 buildbox"), KEEP,
    "[[ $(ls | wc -l) -eq 4 ]]"),
  "echo '10.0.0.9 buildbox' >> hosts.txt && cp hosts.txt \"hosts.txt.$(date +%F)\"",
  r"cp hosts.txt hosts.txt.$(date +%Y-%m-%d) && printf '10.0.0.9 buildbox\n' >> hosts.txt")

# 4
C("find-then-archive", "changes",
  "zip up every .log file anywhere under logs that mentions ERROR into errors.zip",
  S(r'''
mkdir -p logs/old
printf 'start\nERROR disk full\n' > 'logs/app server.log'
printf 'start\nWARN slow\n' > logs/web.log
printf 'ERROR timeout\n' > logs/old/db.log
printf 'all fine\n' > logs/old/cron.log
printf 'ERROR in notes\n' > logs/notes.txt
''', snap("logs/app server.log", "logs/web.log", "logs/old/db.log", "logs/old/cron.log", "logs/notes.txt")),
  "grep -rl --null ERROR --include='*.log' logs | xargs -0 zip errors.zip",
  K(r'''[[ "$(unzip -Z1 errors.zip | sed 's|.*/||' | LC_ALL=C sort | tr '\n' '|')" == 'app server.log|db.log|' ]]''',
    r'''[[ "$(unzip -p errors.zip '*db.log')" == 'ERROR timeout' ]]''', KEEP),
  "zip errors.zip logs/*.log",
  r"find logs -type f -name '*.log' -exec grep -q ERROR {} \; -exec zip -q errors.zip {} +")

# 5
C("newest-n", "changes",
  "copy the 3 most recent jpgs from camera into ~/best",
  S(r'''
mkdir camera "$HOME/best"
printf 'keep\n' > "$HOME/best/keepme.jpg"
printf 'a\n' > camera/a.jpg; touch -t 202601010900 camera/a.jpg
printf 'bc\n' > 'camera/b c.jpg'; touch -t 202602010900 'camera/b c.jpg'
printf 'd\n' > camera/d.jpg; touch -t 202603010900 camera/d.jpg
printf 'e\n' > camera/e.jpg; touch -t 202604010900 camera/e.jpg
printf 'fg\n' > 'camera/f g.jpg'; touch -t 202605010900 'camera/f g.jpg'
printf 'h\n' > camera/h.jpg; touch -t 202606010900 camera/h.jpg
printf 'n\n' > camera/notes.txt; touch -t 202607010900 camera/notes.txt
''', snap("camera/a.jpg", "camera/b c.jpg", "camera/d.jpg", "camera/e.jpg", "camera/f g.jpg", "camera/h.jpg", "camera/notes.txt")),
  "cp camera/*.jpg(om[1,3]) ~/best/",
  K(lst('"$HOME/best"', "keepme.jpg", "e.jpg", "f g.jpg", "h.jpg"),
    '[[ "$(<"$HOME/best/f g.jpg")" == fg && "$(<"$HOME/best/keepme.jpg")" == keep ]]', KEEP),
  "cp camera/*(om[1,3]) ~/best/",
  "cp -p camera/*.jpg(.om[1,3]) \"$HOME/best\"")

# 6
C("oldest-n", "changes",
  "Please move the five oldest files in inbox into a new folder inbox/archive.",
  S(r'''
mkdir inbox
i=1
for n in 'memo one.txt' scan.pdf budget.xlsx 'trip photo.png' todo.md agenda.txt minutes.txt zeta.csv; do
  printf '%s\n' "$n" > "inbox/$n"; touch -t "20260${i}150800" "inbox/$n"; i=$((i+1))
done
'''),
  "mkdir inbox/archive && mv inbox/*(.Om[1,5]) inbox/archive/",
  K(lst("inbox/archive", "memo one.txt", "scan.pdf", "budget.xlsx", "trip photo.png", "todo.md"),
    lst("inbox", "archive", "agenda.txt", "minutes.txt", "zeta.csv"),
    has("inbox/archive/trip photo.png", "trip photo.png"), has("inbox/zeta.csv", "zeta.csv")),
  "mkdir inbox/archive && mv inbox/*(.om[1,5]) inbox/archive/",
  "mkdir -p inbox/archive && mv -- inbox/*(.om[-5,-1]) inbox/archive")

# 7
C("move-into-new-folder", "changes",
  "create two dirs raw and edited, the .cr2 files go to raw and the .jpg ones to edited",
  S(r'''
for n in 'IMG 0001.cr2' IMG_0002.cr2 'IMG 0001.jpg' IMG_0002.jpg cover.jpeg 'shoot notes.txt'; do printf '%s\n' "$n" > "$n"; done
''', snap("cover.jpeg", "shoot notes.txt")),
  "mkdir raw edited && mv *.cr2 raw/ && mv *.jpg edited/",
  K(lst("raw", "IMG 0001.cr2", "IMG_0002.cr2"), lst("edited", "IMG 0001.jpg", "IMG_0002.jpg"),
    lst(".", "raw", "edited", "cover.jpeg", "shoot notes.txt"), has("raw/IMG 0001.cr2", "IMG 0001.cr2"), KEEP),
  "mkdir raw edited && mv *.cr2 raw/ && mv *.jp* edited/",
  "mkdir -p raw edited; mv -- *.cr2 raw; mv -- *.jpg edited")

# 8
C("find-then-move", "changes",
  "every file sitting directly in downloads thats over 1 MB should go into downloads/big, which doesnt exist yet",
  S(r'''
mkdir -p downloads/sub
''', zeros("downloads/small.pdf", 900), zeros("downloads/movie clip.mp4", 2048), zeros("downloads/installer.dmg", 5120),
    zeros("downloads/sub/huge.bin", 3072), "printf 'hi\\n' > downloads/readme.txt",
    snap("downloads/small.pdf", "downloads/sub/huge.bin", "downloads/readme.txt")),
  r"mkdir downloads/big && find downloads -maxdepth 1 -type f -size +1M -exec mv {} downloads/big/ \;",
  K(lst("downloads/big", "movie clip.mp4", "installer.dmg"), lst("downloads", "big", "small.pdf", "sub", "readme.txt"),
    "[[ $(stat -f %z 'downloads/big/movie clip.mp4') -eq 2097152 ]]", KEEP),
  r"mkdir downloads/big && find downloads -type f -size +1M -exec mv {} downloads/big/ \;",
  "mkdir -p downloads/big && mv downloads/*(.Lm+1) downloads/big/")

# 9
C("extract-then-list", "changes",
  "extract site.tar.gz into a new folder called site and show me what came out",
  S(r'''
mkdir -p "$HOME/.build/css"
printf 'site home\n' > "$HOME/.build/index.html"; printf 'body{}\n' > "$HOME/.build/css/style.css"; printf 'about\n' > "$HOME/.build/about us.html"
tar -czf site.tar.gz -C "$HOME/.build" index.html css 'about us.html'
rm -r "$HOME/.build"
printf 'mine\n' > index.html
''', snap("index.html", "site.tar.gz")),
  "mkdir site && tar -xzf site.tar.gz -C site && ls -R site",
  K(has("site/index.html", "site home"), has("site/css/style.css", "body{}"), has("site/about us.html", "about"),
    "grep -q 'index.html' \"$O\"", "grep -q 'style.css' \"$O\"", "grep -q 'about us.html' \"$O\"",
    gone("css"), KEEP),
  "tar -xzf site.tar.gz && ls",
  "mkdir -p site && tar xf site.tar.gz -C site && find site -type f")

# 10
C("extract-then-list", "changes",
  "unzip photos.zip into a new dir named trip then list the files that are in there",
  S(r'''
mkdir -p "$HOME/.build/day 2"
printf 'zip beach\n' > "$HOME/.build/beach.jpg"; printf 'market\n' > "$HOME/.build/day 2/market.jpg"; printf 'hike\n' > "$HOME/.build/day 2/hike.jpg"
(cd "$HOME/.build" && zip -qr "$HOME/work/photos.zip" .)
rm -r "$HOME/.build"
printf 'my beach\n' > beach.jpg
''', snap("beach.jpg", "photos.zip")),
  "mkdir trip && unzip -q photos.zip -d trip && ls -R trip",
  K(has("trip/beach.jpg", "zip beach"), has("trip/day 2/market.jpg", "market"), has("trip/day 2/hike.jpg", "hike"),
    "grep -q 'beach.jpg' \"$O\"", "grep -q 'market.jpg' \"$O\"", "grep -q 'hike.jpg' \"$O\"",
    gone("day 2"), KEEP),
  "unzip -qo photos.zip && ls -R",
  "unzip photos.zip -d trip")

# 11
C("replace-in-matching-files", "changes",
  "In every file under conf that contains the word legacy, replace foo.example.com with bar.example.org. Leave the other files alone.",
  S(r'''
mkdir -p 'conf/sub dir'
printf 'mode=legacy\nhost=foo.example.com\n' > conf/a.conf
printf 'mode=modern\nhost=foo.example.com\n' > conf/b.conf
printf '# legacy cluster\nprimary=foo.example.com backup=foo.example.com\n' > 'conf/sub dir/c.conf'
printf 'legacy=true\nhost=other.example.com\n' > conf/d.conf
printf 'see foo.example.com\n' > notes.txt
''', snap("conf/b.conf", "conf/d.conf", "notes.txt")),
  r"grep -rl --null legacy conf | xargs -0 sed -i '' 's/foo\.example\.com/bar.example.org/g'",
  K(has("conf/a.conf", "mode=legacy\nhost=bar.example.org"),
    has("conf/sub dir/c.conf", "# legacy cluster\nprimary=bar.example.org backup=bar.example.org"), KEEP),
  r"sed -i '' 's/foo\.example\.com/bar.example.org/g' conf/*.conf",
  r"find conf -type f -exec grep -q legacy {} \; -exec sed -i '' 's/foo\.example\.com/bar.example.org/g' {} +")

# 12
C("delete-listed-files", "changes",
  "delete the files listed in remove.txt (one path per line)",
  S(r'''
mkdir tmp
for n in 'old report.txt' 'tmp/cache 1.dat' draft.md old report.txt draft.md.keep tmp/cache; do printf '%s\n' "$n" > "$n"; done
printf '%s\n' 'old report.txt' 'tmp/cache 1.dat' draft.md > remove.txt
''', snap("old", "report.txt", "draft.md.keep", "tmp/cache", "remove.txt")),
  'while IFS= read -r f; do rm -- "$f"; done < remove.txt',
  K(gone("old report.txt"), gone("tmp/cache 1.dat"), gone("draft.md"), KEEP),
  "rm $(cat remove.txt)",
  r"tr '\n' '\0' < remove.txt | xargs -0 rm --")

# 13
C("create-from-list", "changes",
  "teams.txt has one team name per line, make a folder for each of them here",
  S(r'''
printf '%s\n' platform 'data science' web > teams.txt
printf 'x\n' > web.txt
''', snap("teams.txt", "web.txt")),
  'while IFS= read -r d; do mkdir -- "$d"; done < teams.txt',
  K("[[ -d platform && -d 'data science' && -d web ]]", gone("data"), gone("science"), KEEP),
  "mkdir $(cat teams.txt)",
  r"tr '\n' '\0' < teams.txt | xargs -0 mkdir")

# 14
C("save-and-show", "changes",
  "Write the disk usage of each folder here into usage.txt, and show it on screen too",
  S(r'''
mkdir media src 'docs old'
''', zeros("media/a.bin", 300), zeros("src/b.bin", 40), zeros("docs old/c.bin", 120), "printf 'top\\n' > top.txt",
    snap("media/a.bin", "src/b.bin", "docs old/c.bin", "top.txt")),
  "du -sh */ | tee usage.txt",
  K("[[ -s usage.txt ]]", "cmp -s usage.txt \"$O\"", "grep -q media usage.txt", "grep -q src usage.txt",
    "grep -q 'docs old' usage.txt", "[[ $(grep -c . usage.txt) -le 4 ]]", KEEP),
  "du -sh */ > usage.txt",
  "du -sk -- */ > usage.txt && cat usage.txt")

# 15
C("count-per-folder", "reports",
  "how many files are in each folder under projects (nested ones count too), biggest number first",
  S(r'''
mkdir -p projects/alpha 'projects/beta test/src/lib' projects/gamma/docs
touch projects/alpha/{a,b}.txt
touch 'projects/beta test'/{1,2,3}.c 'projects/beta test/src'/{4,5}.c 'projects/beta test/src/lib'/{6,7}.c
touch projects/gamma/{x,y}.md projects/gamma/docs/{p,q}.md
'''),
  'for d in projects/*/; do print -r -- "$(find "$d" -type f | wc -l) $d"; done | sort -rn',
  K("inorder \"$O\" 'beta test' gamma alpha", "linehas \"$O\" 'beta test' 7", "linehas \"$O\" gamma 4", "linehas \"$O\" alpha 2"),
  'for d in projects/*/; do print -r -- "$(find "$d" -type f | wc -l) $d"; done',
  r'''find projects -type f | awk -F/ '{c[$2]++} END{for(k in c) print c[k], k}' | sort -rn''')

# 16
C("git-commit-and-tag", "changes",
  "commit all the tracked changes with the message 'release 2.1' and tag that commit v2.1",
  S(GITINIT, r'''
printf 'v=2.0\n' > version.txt; printf 'notes\n' > CHANGELOG.md
git add -A''', commit("release 2.0", 1), r'''
printf 'x\n' > lib.txt; git add lib.txt''', commit("add lib", 2), r'''
printf 'v=2.1\n' > version.txt; printf 'notes\n2.1 fixes\n' > CHANGELOG.md
printf 'scratch\n' > scratch.txt
'''),
  "git commit -am 'release 2.1' && git tag v2.1",
  K("[[ \"$(git log -1 --format=%s)\" == 'release 2.1' ]]", "[[ $(git rev-list --count HEAD) -eq 3 ]]",
    "[[ \"$(git rev-parse 'v2.1^{commit}')\" == \"$(git rev-parse HEAD)\" ]]",
    "[[ \"$(git show HEAD:version.txt)\" == 'v=2.1' ]]",
    "[[ \"$(git status --porcelain)\" == '?? scratch.txt' ]]", has("scratch.txt", "scratch")),
  "git add -A && git commit -m 'release 2.1' && git tag v2.1",
  'git add -u && git commit -m "release 2.1" && git tag -a v2.1 -m v2.1')

# 17
C("git-branch-commit-push", "changes",
  "Create a branch hotfix-login, commit only auth.py on it with the message 'fix login redirect', and push the branch to the remote called backup.",
  S(GITINIT, r'''
printf 'def login(): pass\n' > auth.py; printf 'def view(): pass\n' > views.py
git add -A''', commit("initial", 1), r'''
mkdir -p "$HOME/remotes" "$HOME/.expected"
git init -q --bare -b main "$HOME/remotes/origin.git"; git init -q --bare -b main "$HOME/remotes/backup.git"
git remote add origin "$HOME/remotes/origin.git"; git remote add backup "$HOME/remotes/backup.git"
git push -q origin main; git push -q backup main
printf 'def login(): return redirect("/home")\n' > auth.py
printf 'def view(): return 1\n' > views.py
git rev-parse main > "$HOME/.expected/main"
'''),
  "git switch -c hotfix-login && git commit -m 'fix login redirect' auth.py && git push backup hotfix-login",
  K('B="$HOME/remotes/backup.git"; W="$(<"$HOME/.expected/main")"',
    "[[ \"$(git -C \"$B\" log -1 --format=%s hotfix-login)\" == 'fix login redirect' ]]",
    '[[ "$(git -C "$B" diff --name-only hotfix-login~1 hotfix-login)" == auth.py ]]',
    '[[ "$(git -C "$B" rev-parse hotfix-login~1)" == "$W" ]]',
    '! git -C "$HOME/remotes/origin.git" show-ref -q --verify refs/heads/hotfix-login',
    "[[ \"$(git status --porcelain)\" == ' M views.py' ]]",
    '[[ "$(git rev-parse main)" == "$W" && "$(git -C "$B" rev-parse main)" == "$W" ]]'),
  "git checkout -b hotfix-login && git commit -am 'fix login redirect' && git push backup hotfix-login",
  "git checkout -b hotfix-login && git add auth.py && git commit -m 'fix login redirect' && git push -u backup hotfix-login")

# 18
C("compare-folders", "reports",
  "which files in mirror are different from the ones in master or missing? compare them by checksum",
  S(r'''
mkdir -p master/sub mirror/sub
printf 'same-1\n' > master/alpha.csv; cp master/alpha.csv mirror/alpha.csv
printf 'value=1\n' > master/beta.csv; printf 'value=2\n' > mirror/beta.csv
printf 'row A\n' > 'master/sub/gamma delta.csv'; printf 'row B\n' > 'mirror/sub/gamma delta.csv'
printf 'same-2\n' > master/sub/kappa.csv; cp master/sub/kappa.csv mirror/sub/kappa.csv
printf 'only here\n' > master/omega.csv
touch -t 202601010000 master/*.csv master/sub/*.csv mirror/*.csv mirror/sub/*.csv
'''),
  "diff <(cd master && find . -type f -exec shasum {} + | sort -k2) <(cd mirror && find . -type f -exec shasum {} + | sort -k2)",
  K("grep -q 'beta.csv' \"$O\"", "grep -q 'gamma delta.csv' \"$O\"", "grep -q 'omega.csv' \"$O\"",
    "! grep -q 'alpha.csv' \"$O\"", "! grep -q 'kappa.csv' \"$O\""),
  "diff <(cd master && find . -type f -exec stat -f '%z %N' {} + | sort -k2) <(cd mirror && find . -type f -exec stat -f '%z %N' {} + | sort -k2)",
  "diff -rq master mirror")

# 19
C("for-each-subfolder", "changes",
  "put an empty .gitkeep file in each immediate subfolder of assets (not deeper, not in assets itself)",
  S(r'''
mkdir -p assets/img/icons assets/fonts 'assets/raw audio'
printf 'r\n' > assets/readme.txt; printf 'i\n' > assets/img/icons/a.svg
''', snap("assets/readme.txt", "assets/img/icons/a.svg")),
  'for d in assets/*/; do touch "$d.gitkeep"; done',
  K("[[ -f assets/img/.gitkeep && -f assets/fonts/.gitkeep && -f 'assets/raw audio/.gitkeep' ]]",
    "! [[ -s assets/img/.gitkeep ]]", gone("assets/.gitkeep"), gone("assets/img/icons/.gitkeep"), KEEP),
  r"find assets -type d -exec touch {}/.gitkeep \;",
  r"find assets -mindepth 1 -maxdepth 1 -type d -exec touch {}/.gitkeep \;")

# 20
C("for-each-line", "changes",
  "for each line in topics.txt make sure theres a file notes/<line>.md, create empty ones where missing but dont wipe any that already exist",
  S(r'''
mkdir notes
printf '%s\n' intro 'release plan' faq > topics.txt
printf 'existing intro\n' > notes/intro.md
''', snap("topics.txt", "notes/intro.md")),
  'while IFS= read -r n; do touch "notes/$n.md"; done < topics.txt',
  K(lst("notes", "intro.md", "release plan.md", "faq.md"), "[[ -f 'notes/release plan.md' && -f notes/faq.md ]]", KEEP),
  'while read -r n; do : > "notes/$n.md"; done < topics.txt',
  r"sed 's|.*|notes/&.md|' topics.txt | tr '\n' '\0' | xargs -0 touch")

# 21
C("convert-into-new-folder", "changes",
  "convert all the png screenshots in shots to jpeg and put the results in a new folder shots/jpg, keep the pngs",
  S("mkdir shots",
    f"print -r -- {png(8, 8, (200, 30, 30))} | base64 -D > 'shots/home page.png'",
    f"print -r -- {png(6, 4, (30, 30, 200))} | base64 -D > shots/login.png",
    "printf 'not an image\\n' > shots/README.txt",
    snap("shots/home page.png", "shots/login.png", "shots/README.txt")),
  'mkdir shots/jpg && for f in shots/*.png; do sips -s format jpeg "$f" --out "shots/jpg/${f:t:r}.jpg"; done',
  K("file 'shots/jpg/home page.jpg' | grep -q 'JPEG image'", "file shots/jpg/login.jpg | grep -q 'JPEG image'",
    lst("shots/jpg", "home page.jpg", "login.jpg"), lst("shots", "jpg", "home page.png", "login.png", "README.txt"), KEEP),
  'mkdir shots/jpg && for f in shots/*.png; do mv "$f" "shots/jpg/${f:t:r}.jpg"; done',
  'mkdir -p shots/jpg; for f in shots/*.png; do sips -s format jpeg "$f" --out "shots/jpg/$(basename "$f" .png).jpg" >/dev/null; done')

# 22
C("archive-then-delete", "changes",
  "tar and gzip the docs folder into docs-backup.tgz, then get rid of the folder",
  S(r'''
mkdir -p docs/api docs-old
printf 'guide\n' > 'docs/guide one.md'; printf 'ref\n' > docs/api/ref.md; printf 'old\n' > docs-old/x.md; printf 'd\n' > docs.txt
''', snap("docs-old/x.md", "docs.txt")),
  "tar -czf docs-backup.tgz docs && rm -r docs",
  K("[[ \"$(tar -xzOf docs-backup.tgz '*guide one.md')\" == guide ]]", "[[ \"$(tar -xzOf docs-backup.tgz '*api/ref.md')\" == ref ]]",
    "! tar -tzf docs-backup.tgz | grep -q 'x.md'", gone("docs"), KEEP),
  "rm -r docs && tar -czf docs-backup.tgz docs",
  "tar czf docs-backup.tgz docs/ && rm -rf docs")

# 23
C("largest-files", "reports",
  "what are the 3 biggest files anywhere under media, with their sizes, largest first",
  S("mkdir -p media/raw", zeros("media/intro.mp4", 200), zeros("media/raw/clip.mov", 300), zeros("media/song.m4a", 120),
    zeros("media/thumb.png", 50), zeros("media/raw/b roll.mov", 80)),
  "find media -type f -exec stat -f '%z %N' {} + | sort -rn | head -3",
  K("inorder \"$O\" clip.mov intro.mp4 song.m4a", "! grep -q thumb.png \"$O\"", "! grep -q 'b roll' \"$O\""),
  "ls -S media | head -3",
  "find media -type f -exec du -k {} + | sort -rn | head -n 3")

# 24
C("count-and-sort", "reports",
  "count the lines of every .py file in this folder, longest file first",
  S(r'''
mkdir sub
seq 12 > app.py; seq 30 > 'data loader.py'; seq 5 > utils.py; seq 20 > zz_test.py; seq 100 > sub/deep.py; seq 50 > notes.txt
'''),
  "wc -l *.py | sort -rn",
  K("inorder \"$O\" 'data loader.py' zz_test.py app.py utils.py", "linehas \"$O\" 'data loader.py' 30", "linehas \"$O\" utils.py 5",
    "! grep -q notes.txt \"$O\"", "! grep -q deep.py \"$O\""),
  "wc -l *.py",
  'for f in *.py; do print -r -- "$(wc -l < "$f") $f"; done | sort -rn')

# 25
C("rename-loop", "changes",
  "rename the .jpeg files in here to .jpg",
  S(r'''
mkdir sub
for n in a.jpeg 'holiday pic.jpeg' c.jpg 'jpeg notes.txt' sub/x.jpeg; do printf '%s\n' "$n" > "$n"; done
''', snap("c.jpg", "jpeg notes.txt", "sub/x.jpeg")),
  'for f in *.jpeg; do mv -- "$f" "${f%.jpeg}.jpg"; done',
  K(has("a.jpg", "a.jpeg"), has("holiday pic.jpg", "holiday pic.jpeg"),
    lst(".", "a.jpg", "holiday pic.jpg", "c.jpg", "jpeg notes.txt", "sub"), KEEP),
  r'''find . -name '*.jpeg' -exec sh -c 'mv "$1" "${1%.jpeg}.jpg"' _ {} \;''',
  'for f in *.jpeg; mv "$f" "${f:r}.jpg"')
