"""Cases 76 to 100: build leftovers, duplicates, mixed conditions."""

from lib import C

C("leftovers", "e",
  "kill the .DS_Store files, all of them under this folder",
  """
  .DS_Store
  photos/.DS_Store
  photos/2025/.DS_Store
  photos/2025/a.jpg
  .DS_Store.txt
  DS_Store
  docs/notes.md
  """,
  r"""find . -name .DS_Store -delete""",
  r"""rm .DS_Store*""",
  r"""find . -name '.DS_Store' -type f -exec rm {} +""",
  gone=[".DS_Store", "photos/.DS_Store", "photos/2025/.DS_Store"])

C("leftovers", "m",
  "remove every node_modules directory under ~/code, however deep",
  """
  ~/code/a/node_modules/pkg/index.js
  ~/code/a/node_modules/pkg/node_modules/x/index.js
  ~/code/a/package.json
  ~/code/b/web/node_modules/.bin/tool
  ~/code/b/web/src/app.js
  ~/code/b/node_modules.md
  ~/code/c/my_node_modules/keep.js
  """,
  r"""find ~/code -name node_modules -type d -prune -exec rm -rf {} +""",
  r"""rm -rf ~/code/*/node_modules*""",
  r"""rm -rf ~/code/**/node_modules(/)""",
  gone=["~/code/a/node_modules/", "~/code/b/web/node_modules/"])

C("leftovers", "m",
  "clean the python caches in this project: delete all __pycache__ folders and any stray .pyc files",
  """
  pkg/__pycache__/mod.cpython-312.pyc
  pkg/mod.py
  pkg/sub/__pycache__/x.cpython-312.pyc
  pkg/sub/x.py
  old.pyc
  tools/legacy.pyc
  tools/pycache_notes.txt
  pkg/data.pyc.txt
  __pycache__backup/keep.txt
  """,
  r"""find . -name __pycache__ -type d -prune -exec rm -rf {} + ; find . -name '*.pyc' -type f -delete""",
  r"""find . -name '*pycache*' -prune -exec rm -rf {} +""",
  r"""rm -rf **/__pycache__(/) ; rm -f **/*.pyc(.)""",
  gone=["pkg/__pycache__/", "pkg/sub/__pycache__/", "old.pyc", "tools/legacy.pyc"])

C("leftovers", "e",
  "get rid of the .orig and .rej files a failed patch left behind, whole tree",
  """
  src/a.c
  src/a.c.orig
  src/a.c.rej
  lib/x.h.rej
  docs/original.txt
  b.orig.txt
  orig/readme.txt
  """,
  r"""find . -type f \( -name '*.orig' -o -name '*.rej' \) -delete""",
  r"""find . -name '*orig*' -delete -o -name '*rej*' -delete""",
  r"""rm -- **/*.(orig|rej)""",
  gone=["src/a.c.orig", "src/a.c.rej", "lib/x.h.rej"])

C("leftovers", "h",
  "delete every node_modules and dist folder in this monorepo, except don't touch anything inside vendor/",
  """
  node_modules/f.js
  dist/g.js
  apps/web/node_modules/a.js
  apps/web/dist/b.js
  apps/web/src/c.js
  apps/api/distribution/h.txt
  vendor/lib/dist/d.js
  vendor/node_modules/e.js
  """,
  r"""find . -path ./vendor -prune -o \( -name node_modules -o -name dist \) -type d -prune -exec rm -rf {} +""",
  r"""find . \( -name node_modules -o -name dist \) -type d -prune -exec rm -rf {} +""",
  r"""find . -type d \( -name node_modules -o -name dist \) -not -path './vendor/*' -prune -exec rm -rf {} +""",
  gone=["node_modules/", "dist/", "apps/web/node_modules/", "apps/web/dist/"])

C("leftovers", "m",
  "remove editor backup files (names ending in ~) and vim swap files (.swp), recursively",
  """
  notes.txt~
  notes.txt
  src/.main.c.swp
  src/main.c
  docs/draft 2.md~
  tilde~dir/keep.txt
  swp.txt
  """,
  r"""find . -type f \( -name '*~' -o -name '*.swp' \) -delete""",
  r"""find . -depth -name '*~*' -exec rm -rf {} +""",
  r"""find . \( -name '*~' -or -name '*.swp' \) -type f -exec rm {} +""",
  gone=["notes.txt~", "src/.main.c.swp", "docs/draft 2.md~"])

C("leftovers", "h",
  "delete all *.log files in this tree except those inside any folder named keep",
  """
  a.log
  svc/b.log
  svc/keep/c.log
  svc/keep.log
  svc/keeper/f.log
  keep/d.log
  keep/deep/e.log
  svc/log.txt
  """,
  r"""find . -name keep -type d -prune -o -name '*.log' -type f -exec rm {} +""",
  r"""find . -name '*.log' ! -path './keep/*' -delete""",
  r"""find . -type f -name '*.log' ! -path '*/keep/*' -delete""",
  gone=["a.log", "svc/b.log", "svc/keep.log", "svc/keeper/f.log"])

C("leftovers", "m",
  "somebody's Windows machine left Thumbs.db and desktop.ini files all over ~/shared, remove them",
  """
  ~/shared/Thumbs.db
  ~/shared/pics/Thumbs.db
  ~/shared/pics/desktop.ini
  ~/shared/pics/a.jpg
  ~/shared/docs/desktop.ini.txt
  ~/shared/docs/MyThumbs.db
  """,
  r"""find ~/shared -type f \( -name Thumbs.db -o -name desktop.ini \) -delete""",
  r"""find ~/shared -name '*Thumbs.db' -delete -o -name 'desktop.ini*' -delete""",
  r"""rm -f ~/shared/**/(Thumbs.db|desktop.ini)""",
  gone=["~/shared/Thumbs.db", "~/shared/pics/Thumbs.db", "~/shared/pics/desktop.ini"])

C("leftovers", "h",
  "Delete the compiled leftovers: any .o file that has a matching .c file next to it. A .o with no .c source beside it must stay.",
  """
  src/a.c
  src/a.o
  src/b.o
  src/my mod.c
  src/my mod.o
  lib/c.c
  lib/c.o
  lib/d.cpp
  lib/d.o
  """,
  r"""find . -name '*.o' -exec sh -c '[ -f "${1%.o}.c" ] && rm "$1"' _ {} \;""",
  r"""find . -name '*.o' -delete""",
  r"""for f in **/*.c; do rm -f "${f%.c}.o"; done""",
  gone=["src/a.o", "src/my mod.o", "lib/c.o"])

C("leftovers", "m",
  "under infra/, delete the .terraform folders and the terraform.tfstate.backup files. keep terraform.tfstate and the lock files",
  """
  infra/prod/.terraform/providers/aws.bin
  infra/prod/terraform.tfstate
  infra/prod/terraform.tfstate.backup
  infra/prod/.terraform.lock.hcl
  infra/dev/.terraform/modules/m.json
  infra/dev/main.tf
  infra/dev/terraform.tfstate.backup
  """,
  r"""find infra \( -name .terraform -type d -prune -o -name terraform.tfstate.backup \) -exec rm -rf {} +""",
  r"""find infra -name '.terraform*' -prune -exec rm -rf {} +""",
  r"""rm -rf infra/**/.terraform(/) infra/**/terraform.tfstate.backup""",
  gone=["infra/prod/.terraform/", "infra/dev/.terraform/", "infra/prod/terraform.tfstate.backup",
        "infra/dev/terraform.tfstate.backup"])

C("leftovers", "e",
  "list every node_modules folder under here, but not the ones nested inside another node_modules",
  """
  a/node_modules/pkg/index.js
  a/node_modules/pkg/node_modules/dep/index.js
  b/c/node_modules/lib/main.js
  b/src/app.js
  """,
  r"""find . -name node_modules -type d -prune""",
  r"""find . -name node_modules -type d""",
  r"""find . -type d -name node_modules -not -path '*/node_modules/*'""",
  kind="reports", out_has=["a/node_modules", "b/c/node_modules"], out_lacks=["pkg"], out_lines=2)

C("leftovers", "h",
  "clean the LaTeX junk (.aux .log .out .toc) in paper/, but only for names that have a .tex file. notes.log is a real log, keep it",
  """
  paper/main.tex
  paper/main.aux
  paper/main.log
  paper/main.out
  paper/main.toc
  paper/main.pdf
  paper/intro.tex
  paper/intro.aux
  paper/notes.log
  paper/refs.bib
  """,
  r"""for f in paper/*.tex; do rm -f "${f%.tex}".(aux|log|out|toc)(N); done""",
  r"""rm paper/*.(aux|log|out|toc)""",
  r"""cd paper && for t in *.tex; do b=${t%.tex}; rm -f "$b.aux" "$b.log" "$b.out" "$b.toc"; done""",
  gone=["paper/main.aux", "paper/main.log", "paper/main.out", "paper/main.toc", "paper/intro.aux"])

C("dedupe", "e",
  "delete the Finder duplicates here, the ones with ' copy' in the name like 'report copy.pdf' and 'report copy 2.pdf'",
  """
  report.pdf
  report copy.pdf
  report copy 2.pdf
  photo.jpg
  photo copy.jpg
  copyright.txt
  copy machine manual.pdf
  """,
  r"""rm -- *' copy'*""",
  r"""rm *copy*""",
  r"""find . -maxdepth 1 -type f -name '* copy*' -delete""",
  gone=["report copy.pdf", "report copy 2.pdf", "photo copy.jpg"])

C("dedupe", "h",
  "In ~/Downloads remove the re-downloaded copies named like 'name (1).ext', 'name (2).ext', but only when the original 'name.ext' is still there",
  """
  ~/Downloads/setup.dmg
  ~/Downloads/setup (1).dmg
  ~/Downloads/setup (2).dmg
  ~/Downloads/invoice (1).pdf
  ~/Downloads/notes.txt
  ~/Downloads/notes (draft).txt
  ~/Downloads/song.mp3
  ~/Downloads/song (1).mp3
  """,
  r"""cd ~/Downloads && for f in *' ('<->').'*; do o=${f/ \(<->\)/}; [[ -e $o ]] && rm -- "$f"; done""",
  r"""rm ~/Downloads/*\(*\)*""",
  r"""for f in ~/Downloads/*\ \([0-9]\).*; do o=$(printf '%s' "$f" | sed -E 's/ \([0-9]+\)\././'); [ -e "$o" ] && rm "$f"; done""",
  gone=["~/Downloads/setup (1).dmg", "~/Downloads/setup (2).dmg", "~/Downloads/song (1).mp3"])

C("dedupe", "h",
  "there are byte-identical duplicates in photos/. keep one of each and delete the extra copies, keeping the one whose name sorts first",
  """
  photos/a.jpg | c=AAA
  photos/b copy.jpg | c=AAA
  photos/c.jpg | c=CCC
  photos/d.jpg | c=AAA
  photos/e.jpg | c=EEE
  photos/f.jpg | c=CCC
  """,
  r"""cd photos && md5 -r * | awk 'seen[$1]++ { sub(/^[^ ]+ /, ""); print }' | tr '\n' '\0' | xargs -0 rm""",
  r"""md5 -r photos/* | awk 'seen[$1]++ {print $2}' | xargs rm""",
  r"""typeset -A s; for f in photos/*; do h=$(md5 -q "$f"); if [[ -n $s[$h] ]]; then rm "$f"; else s[$h]=1; fi; done""",
  gone=["photos/b copy.jpg", "photos/d.jpg", "photos/f.jpg"])

C("dedupe", "m",
  "are any of the files in this folder exact duplicates of each other? list the ones that are",
  """
  report.txt | c=same words\\n
  report-final.txt | c=same words\\n
  budget.csv | c=1,2,3\\n
  readme.md | c=hello there\\n
  """,
  r"""md5 -r * | sort | awk '{n[$1]++; l[$1] = l[$1] $0 "\n"} END {for (h in n) if (n[h] > 1) printf "%s", l[h]}'""",
  r"""md5 -r *""",
  r"""for f in *; do for g in *; do [[ $f < $g ]] && cmp -s "$f" "$g" && echo "$f = $g"; done; done""",
  kind="reports", out_has=["report.txt", "report-final.txt"], out_lacks=["budget.csv", "readme.md"])

C("dedupe", "m",
  "camera-roll/ has some photos as both X.heic and X.jpg. where both exist delete the jpg one",
  """
  camera-roll/a.heic
  camera-roll/a.jpg
  camera-roll/b.jpg
  camera-roll/c.heic
  camera-roll/d e.heic
  camera-roll/d e.jpg
  """,
  r"""for f in camera-roll/*.heic; do rm -f "${f%.heic}.jpg"; done""",
  r"""rm camera-roll/*.jpg""",
  r"""cd camera-roll && for j in *.jpg; do [[ -e ${j%.jpg}.heic ]] && rm "$j"; done""",
  gone=["camera-roll/a.jpg", "camera-roll/d e.jpg"])

C("dedupe", "h",
  "Compare left/ and right/: delete from right/ every file that is identical to the file of the same name in left/. Files that differ, or exist only in right/, stay.",
  """
  left/a.txt | c=same a\\n
  left/b.txt | c=left b\\n
  left/c.txt
  left/e f.txt | c=same ef\\n
  right/a.txt | c=same a\\n
  right/b.txt | c=right b\\n
  right/d.txt
  right/e f.txt | c=same ef\\n
  """,
  r"""for f in right/*(.); do cmp -s "$f" "left/${f:t}" && rm "$f"; done""",
  r"""for f in right/*; do [[ -e left/${f:t} ]] && rm "$f"; done""",
  r"""cd right && for f in *; do [ -f "../left/$f" ] && cmp -s "$f" "../left/$f" && rm -- "$f"; done""",
  gone=["right/a.txt", "right/e f.txt"])

C("mixed", "m",
  "delete the .zip files in ~/Downloads that are both older than 14 days and bigger than 1MB",
  """
  ~/Downloads/old-big.zip | size=2M | t=-30d
  ~/Downloads/old-small.zip | size=10K | t=-30d
  ~/Downloads/new-big.zip | size=2M | t=-2d
  ~/Downloads/old-big.dmg | size=2M | t=-30d
  ~/Downloads/site backup.zip | size=3M | t=-100d
  """,
  r"""find ~/Downloads -maxdepth 1 -name '*.zip' -mtime +14 -size +1M -delete""",
  r"""find ~/Downloads -name '*.zip' -mtime +14 -delete""",
  r"""rm ~/Downloads/*.zip(.m+14Lm+1)""",
  gone=["~/Downloads/old-big.zip", "~/Downloads/site backup.zip"])

C("mixed", "h",
  "zip up the .txt files in notes/ into notes.zip, and remove the originals once they're safely in the archive",
  """
  notes/a.txt | c=first note\\n
  notes/b c.txt | c=second note\\n
  notes/d.md
  todo.txt
  """,
  r"""zip -q notes.zip notes/*.txt && rm notes/*.txt""",
  r"""rm notes/*.txt""",
  r"""zip -qm notes.zip notes/*.txt""",
  gone=["notes/a.txt", "notes/b c.txt"], ignore=["notes.zip"],
  extra_check="""[[ "$(unzip -Z1 work/notes.zip | sed 's|.*/||' | sort | tr '\\n' ',')" == "a.txt,b c.txt," ]] || exit 1
[[ "$(unzip -p work/notes.zip '*a.txt')" == "first note" ]] || exit 1
[[ "$(unzip -p work/notes.zip '*b c.txt')" == "second note" ]] || exit 1""")

C("mixed", "m",
  "the oldest file in this folder, remove it",
  """
  a.txt | t=202601051200
  b c.txt | t=202503051200
  d.txt | t=202608051200
  archive/ | t=202401051200
  archive/x.txt | t=202607051200
  """,
  r"""rm -- *(.Om[1])""",
  r"""rm -rf "$(ls -t | head -1)" """,
  r"""find . -maxdepth 1 -type f -exec stat -f '%m %N' {} + | sort -n | head -1 | cut -d' ' -f2- | tr '\n' '\0' | xargs -0 rm""",
  gone=["b c.txt"])

C("mixed", "h",
  "Delete the files in tmp/ older than 7 days, at any depth, then remove every empty directory under tmp/. tmp/ itself has to stay.",
  """
  tmp/a/old1.dat | t=-10d
  tmp/a/old2.dat | t=-20d
  tmp/b/old.dat | t=-10d
  tmp/b/new.dat | t=-1d
  tmp/c/
  tmp/new.txt
  tmp/ancient.txt | t=-90d
  elsewhere/old.dat | t=-50d
  """,
  r"""find tmp -mindepth 1 -type f -mtime +7 -delete; find tmp -mindepth 1 -type d -empty -delete""",
  r"""find tmp -mtime +7 -delete""",
  r"""find tmp -mindepth 1 \( -type f -mtime +7 -o -type d -empty \) -delete""",
  gone=["tmp/a/", "tmp/b/old.dat", "tmp/c/", "tmp/ancient.txt"])

C("mixed", "e",
  "show what's in ~/Downloads sorted oldest first, top level only",
  """
  ~/Downloads/receipt.pdf | t=202501101200
  ~/Downloads/setup.dmg | t=202507101200
  ~/Downloads/holiday pics.zip | t=202603101200
  ~/Downloads/yesterday.txt | t=202611101200
  """,
  r"""ls -tr ~/Downloads""",
  r"""ls -t ~/Downloads""",
  r"""ls -ltr ~/Downloads""",
  kind="reports", out_order=["receipt.pdf", "setup.dmg", "holiday pics.zip", "yesterday.txt"])

C("mixed", "m",
  "delete the files listed in remove-list.txt (one name per line, some have spaces)",
  """
  remove-list.txt | c=a.txt\\nb c.txt\\nmissing.txt\\n
  a.txt
  b c.txt
  b
  c.txt
  d.txt
  """,
  r"""while IFS= read -r f; do rm -f -- "$f"; done < remove-list.txt""",
  r"""xargs rm < remove-list.txt""",
  r"""tr '\n' '\0' < remove-list.txt | xargs -0 rm -f""",
  gone=["a.txt", "b c.txt"])

C("mixed", "h",
  "In exports/ the csv files are versioned like report_v1.csv, report_v2.csv, report_v10.csv. For each name keep only the highest version and delete the lower ones.",
  """
  exports/report_v1.csv
  exports/report_v2.csv
  exports/report_v10.csv
  exports/sales_v3.csv
  exports/sales_v4.csv
  exports/single_v1.csv
  exports/readme.txt
  """,
  r"""cd exports && for b in ${(u)${(@)$(print -l *_v<->.csv)%_v*}}; do rm -f -- ${b}_v<->.csv(Nn[1,-2]); done""",
  r"""cd exports && for b in ${(u)${(@)$(print -l *_v<->.csv)%_v*}}; do rm -f -- ${b}_v<->.csv(N[1,-2]); done""",
  r"""cd exports && ls *_v*.csv | sort -V | awk -F_v '{ if (p != "" && b == $1) print p; b = $1; p = $0 }' | xargs rm""",
  gone=["exports/report_v1.csv", "exports/report_v2.csv", "exports/sales_v3.csv"])
