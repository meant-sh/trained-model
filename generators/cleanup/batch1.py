"""Cases 1 to 25: by age, by size, by extension, empty files and folders."""

from lib import C

C("age", "e",
  "delete every file under ~/Downloads that's more than 30 days old, subfolders too. keep the folders themselves",
  """
  ~/Downloads/installer.dmg | t=-45d
  ~/Downloads/old invoice.pdf | t=-90d
  ~/Downloads/ticket.pdf | t=-3d
  ~/Downloads/school/essay draft.docx | t=-200d
  ~/Downloads/school/syllabus.pdf | t=-5d
  ~/Downloads/empty old/ | t=-300d
  ~/Documents/keep.txt | t=-500d
  """,
  r"""find ~/Downloads -type f -mtime +30 -delete""",
  r"""find ~/Downloads -mtime +30 -delete""",
  r"""find ~/Downloads -type f -mtime +30 -exec rm {} +""",
  gone=["~/Downloads/installer.dmg", "~/Downloads/old invoice.pdf", "~/Downloads/school/essay draft.docx"])

C("age", "m",
  "get rid of the screenshots on my desktop that were taken before 2026",
  """
  ~/Desktop/Screenshot 2025-11-02 at 09.14.03.png | t=202511020914
  ~/Desktop/Screenshot 2025-12-30 at 18.00.41.png | t=202512301800
  ~/Desktop/Screenshot 2026-01-01 at 00.10.00.png | t=202601010010
  ~/Desktop/Screenshot 2026-03-04 at 11.22.33.png | t=202603041122
  ~/Desktop/budget 2025.xlsx | t=202503011200
  ~/Desktop/Screen Recording 2025-10-10 at 10.00.00.mov | t=202510101000
  """,
  r"""find ~/Desktop -maxdepth 1 -name 'Screenshot*.png' ! -newermt '2026-01-01' -delete""",
  r"""find ~/Desktop -maxdepth 1 -type f ! -newermt '2026-01-01' -delete""",
  r"""rm ~/Desktop/Screenshot\ 2025-*""",
  gone=["~/Desktop/Screenshot 2025-11-02 at 09.14.03.png", "~/Desktop/Screenshot 2025-12-30 at 18.00.41.png"])

C("age", "h",
  "Move the files in this folder (top level only) that haven't been modified in over a year into archive/. Don't overwrite anything that is already in archive.",
  """
  a.txt | t=-400d
  report final.doc | t=-800d
  new.txt | t=-5d
  archive/a.txt | t=-1000d | c=the archived a\\n
  sub/old.txt | t=-900d
  """,
  r"""find . -maxdepth 1 -type f -mtime +365 -exec mv -n {} archive/ \;""",
  r"""find . -type f -mtime +365 -exec mv {} archive/ \;""",
  r"""for f in *(.m+365); do mv -n "$f" archive/; done""",
  moved={"report final.doc": "archive/report final.doc"})

C("age", "e",
  "which files here were changed in the last 24 hours?",
  """
  today.txt
  notes.md | t=-2H
  old.txt | t=-3d
  sub/stale.log | t=-10d
  """,
  r"""find . -type f -mtime -1""",
  r"""find . -type f -mtime +1""",
  r"""find . -type f -mtime -24h""",
  kind="reports", out_has=["today.txt", "notes.md"], out_lacks=["old.txt", "stale.log"])

C("age", "m",
  "delete the log files in logs/ older than a week but never touch current.log",
  """
  logs/app-01.log | t=-20d
  logs/app-02.log | t=-9d
  logs/app-03.log | t=-2d
  logs/current.log | t=-8d
  logs/readme.txt | t=-100d
  logs/archive/app-00.log.gz | t=-60d
  old.log | t=-30d
  """,
  r"""find logs -name '*.log' ! -name current.log -mtime +7 -delete""",
  r"""find logs -name '*.log' -mtime +7 -delete""",
  r"""find logs -type f -name '*.log' -not -name 'current.log' -mtime +7 -exec rm -f {} +""",
  gone=["logs/app-01.log", "logs/app-02.log"])

C("age", "m",
  "Trim the backups folder so that only the five most recent .tar.gz files stay",
  """
  backups/db-2026-01.tar.gz | t=202601310300
  backups/db-2026-02.tar.gz | t=202602280300
  backups/db-2026-03.tar.gz | t=202603310300
  backups/db-2026-04.tar.gz | t=202604300300
  backups/db-2026-05.tar.gz | t=202605310300
  backups/db-2026-06.tar.gz | t=202606300300
  backups/db-2026-07.tar.gz | t=202607310300
  backups/db-2026-08.tar.gz | t=202608310300
  backups/notes.txt | t=202512010900
  backups/db-2026-09.tar.gz.partial | t=202609150300
  """,
  r"""rm -- backups/*.tar.gz(om[6,-1])""",
  r"""ls -t backups/* | tail -n +6 | xargs rm""",
  r"""ls -t backups/*.tar.gz | tail -n +6 | xargs rm""",
  gone=["backups/db-2026-01.tar.gz", "backups/db-2026-02.tar.gz", "backups/db-2026-03.tar.gz"])

C("age", "h",
  "in ~/Downloads, move whatever is older than 60 days into ~/Downloads/old. I mean the files and folders at the top level, judged by their own date, not what's inside them",
  """
  ~/Downloads/a.zip | t=-70d
  ~/Downloads/b folder/ | t=-80d
  ~/Downloads/b folder/x.txt | t=-80d
  ~/Downloads/c/ | t=-5d
  ~/Downloads/c/inner.txt | t=-200d
  ~/Downloads/new.pdf | t=-2d
  ~/Downloads/old/ | t=-100d
  ~/Downloads/old/prev.txt | t=-150d
  """,
  r"""find ~/Downloads -mindepth 1 -maxdepth 1 ! -name old -mtime +60 -exec mv -n {} ~/Downloads/old/ \;""",
  r"""find ~/Downloads -mindepth 1 -mtime +60 -exec mv {} ~/Downloads/old/ \;""",
  r"""cd ~/Downloads && for f in *(m+60); do [[ $f == old ]] || mv -n "$f" old/; done""",
  moved={"~/Downloads/a.zip": "~/Downloads/old/a.zip", "~/Downloads/b folder/": "~/Downloads/old/b folder/"})

C("age", "e",
  "count of files older then 90 days in this folder tree",
  """
  a.txt | t=-100d
  b.txt | t=-365d
  docs/c.pdf | t=-91d
  docs/deep/d.pdf | t=-400d
  docs/e.pdf | t=-10d
  f.txt | t=-1d
  g.txt
  attic/ | t=-500d
  attic/h.txt | t=-20d
  """,
  r"""find . -type f -mtime +90 | wc -l""",
  r"""find . -mtime +90 | wc -l""",
  r"""print -l **/*(.m+90) | wc -l""",
  kind="reports", out_num=4)

C("size", "e",
  "delete the files bigger than 1MB, anywhere under this folder",
  """
  big.bin | size=2M
  video clip.mov | size=3M
  small.txt
  exactly1.bin | size=1M
  sub/huge.dat | size=2M
  sub/tiny.cfg
  """,
  r"""find . -type f -size +1M -delete""",
  r"""find . -maxdepth 1 -type f -size +1M -delete""",
  r"""find . -type f -size +1048576c -exec rm {} +""",
  gone=["big.bin", "video clip.mov", "sub/huge.dat"])

C("size", "m",
  "list the 3 biggest files under ~/Movies, biggest first",
  """
  ~/Movies/trip.mov | size=500K
  ~/Movies/2025/wedding.mp4 | size=400K
  ~/Movies/2025/raw/take one.mov | size=300K
  ~/Movies/intro.mp4 | size=200K
  ~/Movies/2025/outro.mp4 | size=100K
  ~/Movies/2025/raw/thumb.jpg | size=5K
  """,
  r"""find ~/Movies -type f -exec stat -f '%z %N' {} + | sort -rn | head -3""",
  r"""du -ak ~/Movies | sort -rn | head -3""",
  r"""ls -lS ~/Movies/**/*(.) | head -3""",
  kind="reports", out_order=["trip.mov", "wedding.mp4", "take one.mov"], out_lines=3,
  out_lacks=["intro.mp4", "outro.mp4", "thumb.jpg"])

C("size", "m",
  "move every .mp4 or .mov bigger than 10 megs from ~/Downloads to ~/Movies",
  """
  ~/Downloads/lecture.mp4 | size=12M
  ~/Downloads/clip.mov | size=11M
  ~/Downloads/short.mp4 | size=1M
  ~/Downloads/backup.zip | size=12M
  ~/Downloads/mp4 notes.txt
  ~/Movies/existing.mp4 | size=2M
  """,
  r"""find ~/Downloads -maxdepth 1 -type f \( -name '*.mp4' -o -name '*.mov' \) -size +10M -exec mv {} ~/Movies/ \;""",
  r"""find ~/Downloads -type f -size +10M -exec mv {} ~/Movies/ \;""",
  r"""mv ~/Downloads/*.(mp4|mov)(.L+10485760) ~/Movies/""",
  moved={"~/Downloads/lecture.mp4": "~/Movies/lecture.mp4", "~/Downloads/clip.mov": "~/Movies/clip.mov"})

C("size", "h",
  "Which of the top-level folders here take up more than 1 MB in total?",
  """
  assets/a.bin | size=800K
  assets/img/b.bin | size=800K
  src/main.c
  src/util.c
  vendor/lib.a | size=1500K
  docs/manual.pdf | size=300K
  big.zip | size=3M
  """,
  r"""du -sk */ | awk '$1 > 1024'""",
  r"""du -sk * | awk '$1 > 1024'""",
  r"""du -sm -- */ | awk '$1 > 1 {print $2}'""",
  kind="reports", out_has=["assets", "vendor"], out_lacks=["src", "docs", "big.zip"])

C("size", "h",
  "gzip each .log in logs/ that is over 500K, leave the smaller ones as they are",
  """
  logs/server.log | size=600K
  logs/access log.log | size=700K
  logs/small.log | size=10K
  logs/old.log.gz | c=already compressed\\n
  logs/big.txt | size=800K
  """,
  r"""find logs -name '*.log' -size +500k -exec gzip {} +""",
  r"""gzip logs/*.log""",
  r"""for f in logs/*.log(.Lk+500); do gzip -- "$f"; done""",
  gone=["logs/server.log", "logs/access log.log"],
  ignore=["logs/server.log.gz", "logs/access log.log.gz"],
  extra_check="""[[ $(gzip -dc 'work/logs/server.log.gz' | wc -c) -eq 614400 ]] || exit 1
[[ $(gzip -dc 'work/logs/access log.log.gz' | wc -c) -eq 716800 ]] || exit 1""")

C("ext", "e",
  "delte all .tmp files in this directory and below",
  """
  a.tmp
  my file.tmp
  sub/b.tmp
  sub/deep/c.tmp
  keep.tmpl
  x.tmp.bak
  tmp/notes.txt
  """,
  r"""find . -type f -name '*.tmp' -delete""",
  r"""rm *.tmp""",
  r"""rm -- **/*.tmp""",
  gone=["a.tmp", "my file.tmp", "sub/b.tmp", "sub/deep/c.tmp"])

C("ext", "m",
  "remove the .jpg and .jpeg files from pics, whatever the capitalization of the extension is",
  """
  pics/a.jpg
  pics/b.JPG
  pics/c.Jpeg
  pics/d.jpeg
  pics/g h.JPEG
  pics/e.png
  pics/f.jpg.txt
  pics/jpg
  """,
  r"""find pics -type f \( -iname '*.jpg' -o -iname '*.jpeg' \) -delete""",
  r"""rm pics/*.jpg pics/*.jpeg""",
  r"""rm pics/*.[jJ][pP][gG] pics/*.[jJ][pP][eE][gG]""",
  gone=["pics/a.jpg", "pics/b.JPG", "pics/c.Jpeg", "pics/d.jpeg", "pics/g h.JPEG"])

C("ext", "e",
  "pdfs from here -> docs/",
  """
  a.pdf
  tax return 2025.pdf
  b.pdf.bak
  notes.txt
  pdf-list.md
  docs/old.pdf
  """,
  r"""mv *.pdf docs/""",
  r"""mv *pdf* docs/""",
  r"""find . -maxdepth 1 -name '*.pdf' -exec mv {} docs/ \;""",
  moved={"a.pdf": "docs/a.pdf", "tax return 2025.pdf": "docs/tax return 2025.pdf"})

C("ext", "m",
  "how many csv files are under data/, counting the ones in subfolders",
  """
  data/a.csv
  data/b.csv
  data/2025/q1 sales.csv
  data/2025/q2 sales.csv
  data/2025/raw/dump.csv
  data/csv/readme.txt
  data/old.csv.bak
  data/notes.csv.txt
  export.csv
  """,
  r"""find data -type f -name '*.csv' | wc -l""",
  r"""ls data/*.csv | wc -l""",
  r"""print -l data/**/*.csv | wc -l""",
  kind="reports", out_num=5)

C("ext", "h",
  "rename every .jpeg under photos to .jpg, but skip any where the .jpg already exists",
  """
  photos/a.jpeg
  photos/b.jpeg
  photos/b.jpg | c=the edited b\\n
  photos/trip/c d.jpeg
  photos/e.jpeg.txt
  photos/f.png
  """,
  r"""find photos -name '*.jpeg' -exec sh -c 'mv -n "$1" "${1%.jpeg}.jpg"' _ {} \;""",
  r"""for f in photos/**/*.jpeg; do mv "$f" "${f%.jpeg}.jpg"; done""",
  r"""for f in photos/**/*.jpeg; do mv -n -- "$f" "${f%.jpeg}.jpg"; done""",
  moved={"photos/a.jpeg": "photos/a.jpg", "photos/trip/c d.jpeg": "photos/trip/c d.jpg"})

C("ext", "m",
  "In the top level of ~/Downloads, delete the files that have no extension at all. Folders are not to be deleted.",
  """
  ~/Downloads/README
  ~/Downloads/Makefile
  ~/Downloads/untitled 2
  ~/Downloads/data.csv
  ~/Downloads/archive.tar.gz
  ~/Downloads/inbox/
  ~/Downloads/stuff/LICENSE
  """,
  r"""find ~/Downloads -maxdepth 1 -type f ! -name '*.*' -delete""",
  r"""find ~/Downloads -mindepth 1 ! -name '*.*' -delete""",
  r"""for f in ~/Downloads/*(.); do [[ $f:t == *.* ]] || rm -- "$f"; done""",
  gone=["~/Downloads/README", "~/Downloads/Makefile", "~/Downloads/untitled 2"])

C("ext", "e",
  "copy all the markdown files in this folder to ~/notes-backup",
  """
  a.md
  b.md
  meeting notes.md
  c.txt
  md/x.md
  ~/notes-backup/older.md
  """,
  r"""cp *.md ~/notes-backup/""",
  r"""cp -R * ~/notes-backup/""",
  r"""find . -maxdepth 1 -name '*.md' -exec cp {} ~/notes-backup/ \;""",
  copied={"a.md": "~/notes-backup/a.md", "b.md": "~/notes-backup/b.md",
          "meeting notes.md": "~/notes-backup/meeting notes.md"})

C("empty", "e",
  "please I want to erase all folders that are empty under this one",
  """
  a/
  b/keep.txt
  b/c/
  d/file.txt
  e f/
  g/.hidden
  """,
  r"""find . -mindepth 1 -type d -empty -delete""",
  r"""rmdir */""",
  r"""find . -mindepth 1 -type d -empty -exec rmdir {} +""",
  gone=["a/", "b/c/", "e f/"])

C("empty", "m",
  "remove the zero-byte files in here and in subfolders, but not the .gitkeep ones",
  """
  empty.txt | size=0
  sub/blank.log | size=0
  sub/zero file | size=0
  sub/.gitkeep | size=0
  assets/.gitkeep | size=0
  full.txt
  emptydir/
  """,
  r"""find . -type f -empty ! -name .gitkeep -delete""",
  r"""find . -empty -delete""",
  r"""find . -type f -size 0 -not -name '.gitkeep' -exec rm {} +""",
  gone=["empty.txt", "sub/blank.log", "sub/zero file"])

C("empty", "h",
  "Prune this tree of empty directories, including the ones that only become empty once their empty children are gone. Do not delete any files.",
  """
  a/b/c/
  d/e/
  d/file.txt
  f/
  g/h/.DS_Store
  """,
  r"""find . -mindepth 1 -type d -empty -delete""",
  r"""rmdir */""",
  r"""find . -depth -mindepth 1 -type d -exec rmdir {} + 2>/dev/null""",
  gone=["a/", "d/e/", "f/"])

C("empty", "e",
  "empty files in this folder?",
  """
  alpha.txt | size=0
  beta.log | size=0
  gamma.txt
  vacant/
  """,
  r"""find . -maxdepth 1 -type f -empty""",
  r"""find . -maxdepth 1 -empty""",
  r"""print -l *(.L0)""",
  kind="reports", out_has=["alpha.txt", "beta.log"], out_lacks=["gamma.txt", "vacant"])

C("empty", "m",
  "how many empty directories are there under ~/Projects",
  """
  ~/Projects/alpha/
  ~/Projects/beta/src/
  ~/Projects/beta/readme.md
  ~/Projects/gamma/build/out/
  ~/Projects/gamma/placeholder | size=0
  ~/Projects/delta/main.py
  """,
  r"""find ~/Projects -type d -empty | wc -l""",
  r"""find ~/Projects -empty | wc -l""",
  r"""print -l ~/Projects/**/*(/^F) | wc -l""",
  kind="reports", out_num=3)
