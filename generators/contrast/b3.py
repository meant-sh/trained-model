"""Batch 3: dry runs, first and last, sorting, sizes, in place, append."""
from lib import *

LINES3 = '[[ "$(grep -c . "$MEANT_STDOUT")" -eq %d ]] || exit 1\n'

# --- show what would happen versus do it ---
C("preview-vs-do", "show what rsync would copy from photos/ to backup/photos/ without actually copying anything",
r'''mkdir -p photos backup/photos
echo sunset > photos/sunset.jpg; echo beach-day-new > "photos/beach day.jpg"
cp -p photos/sunset.jpg backup/photos/sunset.jpg; echo gone > backup/photos/old-only.jpg
''' + snap("backup/photos/sunset.jpg", "backup/photos/old-only.jpg", "photos/sunset.jpg", "photos/beach day.jpg"),
"rsync -avn photos/ backup/photos/",
yes("beach day.jpg") + '[[ ! -e "backup/photos/beach day.jpg" ]] || exit 1\n' + UNCH,
"reports", wrong="rsync -av photos/ backup/photos/", alt="rsync -rtv --dry-run photos/ backup/photos/")

C("preview-vs-do", "Mirror site/ into public/ so that public matches it exactly, removing files in public that are no longer in site. Do it for real, not a dry run.",
r'''mkdir -p site/css public/css
echo '<h1>new home page</h1>' > site/index.html; echo about > site/about.html; echo 'body{margin:0}' > site/css/main.css
echo old > public/index.html; echo stale > public/stale.html; echo old-css > public/css/legacy.css
echo notes > public-notes.txt
''' + snap("site/index.html", "site/about.html", "site/css/main.css", "public-notes.txt"),
"rsync -a --delete site/ public/",
"cmp -s site/index.html public/index.html && cmp -s site/about.html public/about.html && cmp -s site/css/main.css public/css/main.css || exit 1\n[[ ! -e public/stale.html && ! -e public/css/legacy.css && ! -e public/site ]] || exit 1\n" + UNCH,
"changes", wrong="rsync -an --delete site/ public/", alt="rsync -rt --delete site/ public/")

C("preview-vs-do", "which untracked files would get removed if I cleaned this repo? just show me, don't delete anything",
GIT + r'''echo '*.log' > .gitignore; echo 'print(1)' > app.py
git add . && c 02 "Initial"
echo 'print(2)' >> app.py
echo s > scratch.txt; echo t > "todo list.md"; echo d > debug.log
''' + snap("scratch.txt", "todo list.md", "debug.log", "app.py"),
"git clean -n",
yes("scratch.txt", "todo list.md") + no("debug.log") + UNCH,
"reports", wrong="git clean -f", alt="git clean --dry-run")

C("preview-vs-do", "delete the untracked files in this repo, but keep the ignored ones",
GIT + r'''echo '*.cache' > .gitignore; echo 'fn main() {}' > main.rs
git add . && c 02 "Initial"
echo '// wip' >> main.rs
echo o > tmp-output.csv; echo i > "draft idea.txt"; echo b > build.cache
''' + snap("main.rs", "build.cache", ".gitignore"),
"git clean -f",
'[[ ! -e tmp-output.csv && ! -e "draft idea.txt" ]] || exit 1\n' + UNCH,
"changes", wrong="git clean -n", alt="git clean --force -d")

# --- first N, last N, all but the first N ---
C("first-last-rest", "first 5 lines of cities.txt",
"printf 'Oslo\\nLima\\nCairo\\nQuito\\nHanoi\\nDakar\\nRiga\\nBaku\\n' > cities.txt\n" + expect("Oslo\nLima\nCairo\nQuito\nHanoi\n"),
"head -n 5 cities.txt",
SAME,
"reports", wrong="tail -n 5 cities.txt", alt="sed -n '1,5p' cities.txt")

C("first-last-rest", "show me the last 4 lines of deploy.log",
"printf 'fetch\\nbuild\\ntest\\npackage\\nupload\\nmigrate\\nrestart\\n' > deploy.log\n" + expect("package\nupload\nmigrate\nrestart\n"),
"tail -n 4 deploy.log",
SAME,
"reports", wrong="head -n 4 deploy.log", alt="tail -4 deploy.log")

C("first-last-rest", "Print scores.tsv without its first 3 lines.",
"printf '# export\\n# v2\\nname\\tscore\\nana\\t91\\nben\\t78\\nchi\\t85\\n' > scores.tsv\n" + expect("ana\t91\nben\t78\nchi\t85\n"),
"tail -n +4 scores.tsv",
SAME,
"reports", wrong="tail -n +3 scores.tsv", alt="sed '1,3d' scores.tsv")

C("first-last-rest", "show the 3 most recent commits, one line each",
GIT + r'''for i in 1 2 3 4 5; do echo $i >> f.txt; git add f.txt; case $i in 1) m="Add parser";; 2) m="Add lexer";; 3) m="Fix lexer bug";; 4) m="Add tests";; 5) m="Update readme";; esac; c 0$i "$m"; done
''',
"git log --oneline -3",
yes("Fix lexer bug", "Add tests", "Update readme") + no("Add parser", "Add lexer") + LINES3 % 3,
"reports", wrong="git log --oneline --reverse | head -n 3", alt="git log -n 3 --pretty=oneline")

C("first-last-rest", "what were the first two commits ever made in this repo? one line per commit please",
GIT + r'''for i in 1 2 3 4 5; do echo $i >> g.txt; git add g.txt; case $i in 1) m="Scaffold project";; 2) m="Add login form";; 3) m="Style buttons";; 4) m="Wire up API";; 5) m="Bump version";; esac; c 0$i "$m"; done
''',
"git log --oneline --reverse | head -n 2",
yes("Scaffold project", "Add login form") + no("Style buttons", "Wire up API", "Bump version") + LINES3 % 2,
"reports", wrong="git log --oneline --reverse -2", alt="git log --reverse --format=%s | sed -n '1,2p'")

C("first-last-rest", "list all commits except the 2 newest, one per line",
GIT + r'''for i in 1 2 3 4 5; do echo $i >> h.txt; git add h.txt; case $i in 1) m="Import data";; 2) m="Clean columns";; 3) m="Plot totals";; 4) m="Tweak colors";; 5) m="Export chart";; esac; c 0$i "$m"; done
''',
"git log --oneline --skip=2",
yes("Import data", "Clean columns", "Plot totals") + no("Tweak colors", "Export chart") + LINES3 % 3,
"reports", wrong="git log --oneline -2", alt="git log --format=%s HEAD~2")

C("first-last-rest", "which 3 files in downloads were modified most recently",
r'''mkdir downloads
for f in aardvark.pdf "big setup.dmg" notes.txt zebra.zip middle.iso; do echo x > "downloads/$f"; done
touch -t 202604010900 downloads/aardvark.pdf
touch -t 202609150900 "downloads/big setup.dmg"
touch -t 202602010900 downloads/notes.txt
touch -t 202611200900 downloads/zebra.zip
touch -t 202610050900 downloads/middle.iso
''',
"ls -t downloads | head -n 3",
yes("zebra.zip", "middle.iso", "big setup.dmg") + no("aardvark.pdf", "notes.txt"),
"reports", wrong="ls -tr downloads | head -n 3", alt="ls -lt downloads | sed -n '2,4p'")

C("first-last-rest", "show the two oldest files in queue",
r'''mkdir queue
for f in job-a.json job-b.json "job c retry.json" job-d.json; do echo x > "queue/$f"; done
touch -t 202608010900 queue/job-a.json
touch -t 202603010900 queue/job-b.json
touch -t 202605010900 "queue/job c retry.json"
touch -t 202612010900 queue/job-d.json
''',
"ls -tr queue | head -n 2",
yes("job-b.json", "job c retry.json") + no("job-a.json", "job-d.json"),
"reports", wrong="ls -t queue | head -n 2", alt="ls -t queue | tail -n 2")

# --- sort order ---
C("sort-order", "print ports.txt sorted numerically, smallest first",
"printf '8080\\n22\\n443\\n80\\n3000\\n' > ports.txt\n" + expect("22\n80\n443\n3000\n8080\n") + snap("ports.txt"),
"sort -n ports.txt",
SAME + UNCH,
"reports", wrong="sort ports.txt", alt="sort -g ports.txt")

C("sort-order", "print latency.txt sorted as numbers with the largest at the top",
"printf '120\\n9\\n45\\n1003\\n87\\n' > latency.txt\n" + expect("1003\n120\n87\n45\n9\n") + snap("latency.txt"),
"sort -nr latency.txt",
SAME + UNCH,
"reports", wrong="sort -r latency.txt", alt="sort -n latency.txt | tail -r")

C("sort-order", "Show the lines of surnames.txt in alphabetical order.",
"printf 'Okafor\\nAdams\\nZhang\\nMiller\\nBaker\\n' > surnames.txt\n" + expect("Adams\nBaker\nMiller\nOkafor\nZhang\n") + snap("surnames.txt"),
"sort surnames.txt",
SAME + UNCH,
"reports", wrong="sort -r surnames.txt", alt="sort -f < surnames.txt")

C("sort-order", "list the files in media, biggest first",
r'''mkdir media
yes a | head -c 9000 > media/clip.mov; yes a | head -c 4000 > media/song.mp3; yes a | head -c 700 > "media/cover art.png"; yes a | head -c 20 > media/notes.txt
touch -t 202601010900 media/clip.mov; touch -t 202603010900 media/song.mp3; touch -t 202606010900 "media/cover art.png"; touch -t 202609010900 media/notes.txt
''',
"ls -lS media",
order("clip.mov", "song.mp3", "cover art.png", "notes.txt"),
"reports", wrong="ls -lt media", alt="ls -S media")

C("sort-order", "list whats in drafts ordered by when it was last modified, newest at the top",
r'''mkdir drafts
yes a | head -c 50 > drafts/zeta.txt; yes a | head -c 300 > "drafts/alpha plan.txt"; yes a | head -c 10 > drafts/mid.txt; yes a | head -c 8000 > drafts/beta.txt
touch -t 202611010900 drafts/zeta.txt; touch -t 202608010900 "drafts/alpha plan.txt"; touch -t 202605010900 drafts/mid.txt; touch -t 202602010900 drafts/beta.txt
''',
"ls -lt drafts",
order("zeta.txt", "alpha plan.txt", "mid.txt", "beta.txt"),
"reports", wrong="ls -lS drafts", alt="ls -t drafts")

C("sort-order", "sort sales.csv by the second column as numbers, highest first. its comma separated with no header row. just print it",
"printf 'north,9,q1\\nsouth,80,q1\\neast,700,q2\\nwest,15,q2\\n' > sales.csv\n" + expect("east,700,q2\nsouth,80,q1\nwest,15,q2\nnorth,9,q1\n") + snap("sales.csv"),
"sort -t, -k2,2nr sales.csv",
SAME + UNCH,
"reports", wrong="sort -t, -k2,2r sales.csv", alt="sort -t ',' -k 2 -n -r sales.csv")

C("sort-order", "Print members.csv sorted alphabetically by its third column. It is comma separated and has no header.",
"printf '17,gold,Nakamura\\n4,silver,Alvarez\\n23,gold,Okonkwo\\n9,bronze,Duarte\\n' > members.csv\n" + expect("4,silver,Alvarez\n9,bronze,Duarte\n17,gold,Nakamura\n23,gold,Okonkwo\n") + snap("members.csv"),
"sort -t, -k3,3 members.csv",
SAME + UNCH,
"reports", wrong="sort members.csv", alt="awk -F, '{print $3 \"\\t\" $0}' members.csv | sort | cut -f2-")

# --- bytes versus human-readable ---
C("size-units", "how big is the dataset folder",
r'''mkdir -p dataset/raw
yes abcdefg | head -c 3145728 > dataset/raw/train.bin; echo labels > dataset/labels.txt
''',
"du -sh dataset",
"grep -Eq '(^|[^0-9.])3([.,][0-9])? ?M' \"$MEANT_STDOUT\" || exit 1\n",
"reports", wrong="du -s dataset", alt="du -h -d 0 dataset")

C("size-units", "exact size of video.mp4 in bytes",
r'''yes x | head -c 1234567 > video.mp4; yes x | head -c 4321 > video.mp4.part
''',
"stat -f %z video.mp4",
'grep -qw 1234567 "$MEANT_STDOUT" || exit 1\n',
"reports", wrong="du -h video.mp4", alt="wc -c < video.mp4")

# --- in place versus into a new file ---
C("in-place-vs-new", "change every staging to production in deploy.yml, modify the file directly",
"printf 'env: staging\\nurl: https://staging.example.com/staging\\nreplicas: 2\\n' > deploy.yml\necho 'env: staging' > deploy.yml.example\n" + expect("env: production\nurl: https://production.example.com/production\nreplicas: 2\n") + snap("deploy.yml.example"),
"sed -i '' 's/staging/production/g' deploy.yml",
'diff deploy.yml "$HOME/.expected/out" >/dev/null || exit 1\n' + UNCH,
"changes", wrong="sed 's/staging/production/g' deploy.yml", alt="perl -pi -e 's/staging/production/g' deploy.yml")

C("in-place-vs-new", "Write a copy of env.sample called env.local in which localhost is replaced by 10.0.0.5. Leave env.sample as it is.",
"printf 'DB_HOST=localhost\\nCACHE=localhost:6379 localhost:6380\\nDEBUG=1\\n' > env.sample\n" + expect("DB_HOST=10.0.0.5\nCACHE=10.0.0.5:6379 10.0.0.5:6380\nDEBUG=1\n") + snap("env.sample"),
"sed 's/localhost/10.0.0.5/g' env.sample > env.local",
'diff env.local "$HOME/.expected/out" >/dev/null || exit 1\n' + UNCH,
"changes", wrong="sed -i '' 's/localhost/10.0.0.5/g' env.sample", alt="perl -pe 's/localhost/10.0.0.5/g' env.sample > env.local")

C("in-place-vs-new", "sort wordlist.txt in place",
"printf 'pear\\napple\\nmango\\nfig\\n' > wordlist.txt\necho z > wordlist.txt.orig\n" + expect("apple\nfig\nmango\npear\n") + snap("wordlist.txt.orig"),
"sort -o wordlist.txt wordlist.txt",
'diff wordlist.txt "$HOME/.expected/out" >/dev/null || exit 1\n' + UNCH,
"changes", wrong="sort wordlist.txt", alt="sort wordlist.txt > wordlist.tmp && mv wordlist.tmp wordlist.txt")

C("in-place-vs-new", "save a sorted version of attendees.txt as attendees-sorted.txt without changing the original",
"printf 'Mona\\nAxel\\nPriya\\nChen\\n' > attendees.txt\n" + expect("Axel\nChen\nMona\nPriya\n") + snap("attendees.txt"),
"sort attendees.txt > attendees-sorted.txt",
'diff attendees-sorted.txt "$HOME/.expected/out" >/dev/null || exit 1\n' + UNCH,
"changes", wrong="sort -o attendees.txt attendees.txt", alt="sort -o attendees-sorted.txt attendees.txt")

# --- append versus overwrite ---
C("append-vs-overwrite", "append the contents of today.txt to the end of journal.txt",
"printf 'Mon: rain\\nTue: sun\\n' > journal.txt\nprintf 'Wed: wind\\n' > today.txt\n" + expect("Mon: rain\nTue: sun\nWed: wind\n") + snap("today.txt"),
"cat today.txt >> journal.txt",
'diff journal.txt "$HOME/.expected/out" >/dev/null || exit 1\n' + UNCH,
"changes", wrong="cat today.txt > journal.txt", alt="tee -a journal.txt < today.txt")

C("append-vs-overwrite", "overwrite latest.txt with whats in build-417.txt",
"printf 'build 416\\nstatus ok\\n' > latest.txt\nprintf 'build 417\\nstatus failed\\n' > build-417.txt\necho 415 > build-415.txt\n" + snap("build-417.txt", "build-415.txt"),
"cp build-417.txt latest.txt",
"cmp -s latest.txt build-417.txt || exit 1\n" + UNCH,
"changes", wrong="cat build-417.txt >> latest.txt", alt="cat build-417.txt > latest.txt")

C("append-vs-overwrite", "add a line saying node_modules/ to the bottom of .gitignore",
"printf '.env\\ndist/\\n' > .gitignore\nmkdir node_modules; echo x > node_modules/pkg.js\n" + expect(".env\ndist/\nnode_modules/\n") + snap("node_modules/pkg.js"),
"echo 'node_modules/' >> .gitignore",
'diff .gitignore "$HOME/.expected/out" >/dev/null || exit 1\n' + UNCH,
"changes", wrong="echo 'node_modules/' > .gitignore", alt="printf '%s\\n' node_modules/ >> .gitignore")

C("append-vs-overwrite", "Make ignore-list.txt contain just the single line *.log, replacing whatever is in it now.",
"printf '*.tmp\\n*.bak\\n' > ignore-list.txt\necho a > app.log; echo b > error.log\n" + expect("*.log\n") + snap("app.log", "error.log"),
"echo '*.log' > ignore-list.txt",
'diff ignore-list.txt "$HOME/.expected/out" >/dev/null || exit 1\n' + UNCH,
"changes", wrong="echo '*.log' >> ignore-list.txt", alt="printf '%s\\n' '*.log' > ignore-list.txt")
