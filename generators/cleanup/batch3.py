"""Cases 56 to 75: sorting into folders, moving and copying without replacing."""

from lib import C

C("sort", "e",
  "Please put the jpgs in a folder called images and the pdfs in one called documents.",
  """
  a.jpg
  b.jpg
  c.pdf
  d e.pdf
  f.txt
  g.jpg.zip
  """,
  r"""mkdir -p images documents && mv *.jpg images/ && mv *.pdf documents/""",
  r"""mv *.jpg images && mv *.pdf documents""",
  r"""mkdir images documents; mv -- *.jpg images; mv -- *.pdf documents""",
  moved={"a.jpg": "images/a.jpg", "b.jpg": "images/b.jpg", "c.pdf": "documents/c.pdf",
         "d e.pdf": "documents/d e.pdf"})

C("sort", "m",
  "sort the files in this folder into subfolders named after their extension (txt, png, ...)",
  """
  a.txt
  b.txt
  c.png
  d e.csv
  png/old.png
  v1.0/release.txt
  """,
  r"""for f in *.*(.); do mkdir -p "${f:e}" && mv -- "$f" "${f:e}/"; done""",
  r"""for f in *.*; do mkdir "${f:e}" && mv "$f" "${f:e}/"; done""",
  r"""for f in *(.); do e=${f##*.}; mkdir -p "$e"; mv "$f" "$e/"; done""",
  moved={"a.txt": "txt/a.txt", "b.txt": "txt/b.txt", "c.png": "png/c.png", "d e.csv": "csv/d e.csv"})

C("sort", "m",
  "organize the photos in camera/ into folders by the year they were last modified, e.g. camera/2024/",
  """
  camera/IMG_001.jpg | t=202403151000
  camera/IMG_002.heic | t=202408201000
  camera/IMG_003.jpg | t=202506011000
  camera/IMG 004.jpg | t=202602101000
  camera/2025/IMG_000.jpg | t=202502021000
  """,
  r"""for f in camera/*(.); do y=$(stat -f %Sm -t %Y "$f"); mkdir -p "camera/$y" && mv -n "$f" "camera/$y/"; done""",
  r"""mkdir -p camera/$(date +%Y) && mv camera/*.jpg camera/$(date +%Y)/""",
  r"""cd camera && for f in *.(jpg|heic); do d=$(date -r "$f" +%Y); mkdir -p $d; mv "$f" $d/; done""",
  moved={"camera/IMG_001.jpg": "camera/2024/IMG_001.jpg", "camera/IMG_002.heic": "camera/2024/IMG_002.heic",
         "camera/IMG_003.jpg": "camera/2025/IMG_003.jpg", "camera/IMG 004.jpg": "camera/2026/IMG 004.jpg"})

C("sort", "h",
  "File each .pdf in statements/ under statements/YYYY-MM/ according to its modification date (so one from January 2026 goes in statements/2026-01/)",
  """
  statements/bank jan.pdf | t=202601151200
  statements/card-jan.pdf | t=202601281200
  statements/bank-feb.pdf | t=202602151200
  statements/bank-nov.pdf | t=202511151200
  statements/summary.xlsx | t=202601201200
  """,
  r"""for f in statements/*.pdf; do d=statements/$(stat -f %Sm -t %Y-%m "$f"); mkdir -p "$d" && mv "$f" "$d/"; done""",
  r"""for f in statements/*.pdf; do d=statements/$(stat -f %Sm -t %Y/%m "$f"); mkdir -p "$d" && mv "$f" "$d/"; done""",
  r"""cd statements && for f in *.pdf; do d=$(date -r "$f" +%Y-%m); mkdir -p "$d"; mv -- "$f" "$d/"; done""",
  moved={"statements/bank jan.pdf": "statements/2026-01/bank jan.pdf",
         "statements/card-jan.pdf": "statements/2026-01/card-jan.pdf",
         "statements/bank-feb.pdf": "statements/2026-02/bank-feb.pdf",
         "statements/bank-nov.pdf": "statements/2025-11/bank-nov.pdf"})

C("sort", "m",
  "group the files here into folders by their first letter, with lowercase folder names (a, b, c ...)",
  """
  apple.txt
  avocado.txt
  Cherry.png
  Cucumber.txt
  dried fig.md
  archive/old.txt
  """,
  r"""for f in *(.); do d=${(L)f[1]}; mkdir -p "$d" && mv -- "$f" "$d/"; done""",
  r"""for f in *(.); do d=${f[1]}; mkdir -p "$d" && mv -- "$f" "$d/"; done""",
  r"""for f in *(.); do d=$(printf %s "$f" | cut -c1 | tr A-Z a-z); mkdir -p "$d"; mv "$f" "$d/"; done""",
  moved={"apple.txt": "a/apple.txt", "avocado.txt": "a/avocado.txt", "Cherry.png": "c/Cherry.png",
         "Cucumber.txt": "c/Cucumber.txt", "dried fig.md": "d/dried fig.md"})

C("sort", "h",
  "tidy the top level of ~/Downloads: images (png, jpg, gif) go to ~/Pictures and pdfs go to ~/Documents, everything else stays. never overwrite something that's already there",
  """
  ~/Downloads/a.png
  ~/Downloads/b.jpg
  ~/Downloads/c.gif
  ~/Downloads/d.pdf
  ~/Downloads/dup.pdf | c=fresh download\\n
  ~/Downloads/e.zip
  ~/Downloads/folder/x.png
  ~/Documents/dup.pdf | c=the one I annotated\\n
  ~/Pictures/holiday.jpg
  """,
  r"""mv -n ~/Downloads/*.(png|jpg|gif) ~/Pictures/; mv -n ~/Downloads/*.pdf ~/Documents/""",
  r"""mv ~/Downloads/*.(png|jpg|gif) ~/Pictures/; mv ~/Downloads/*.pdf ~/Documents/""",
  r"""find ~/Downloads -maxdepth 1 \( -name '*.png' -o -name '*.jpg' -o -name '*.gif' \) -exec mv -n {} ~/Pictures/ \; ; find ~/Downloads -maxdepth 1 -name '*.pdf' -exec mv -n {} ~/Documents/ \;""",
  moved={"~/Downloads/a.png": "~/Pictures/a.png", "~/Downloads/b.jpg": "~/Pictures/b.jpg",
         "~/Downloads/c.gif": "~/Pictures/c.gif", "~/Downloads/d.pdf": "~/Documents/d.pdf"})

C("sort", "e",
  "make a folder named 2025 and move every file with 2025 in its name into it",
  """
  report-2025.pdf
  2025_budget.xlsx
  notes 2025 q3.txt
  report-2024.pdf
  plan.txt
  """,
  r"""mkdir 2025 && mv *2025*(.) 2025/""",
  r"""mv *2025* 2025""",
  r"""mkdir -p 2025; find . -maxdepth 1 -type f -name '*2025*' -exec mv {} 2025/ \;""",
  moved={"report-2025.pdf": "2025/report-2025.pdf", "2025_budget.xlsx": "2025/2025_budget.xlsx",
         "notes 2025 q3.txt": "2025/notes 2025 q3.txt"})

C("sort", "m",
  "split the files in dump/ by size: anything over 1 MB goes to dump/large, the rest to dump/small",
  """
  dump/video.mkv | size=3M
  dump/disk image.iso | size=2M
  dump/readme.txt
  dump/config.json
  dump/thumb.png | size=20K
  """,
  r"""mkdir -p dump/large dump/small && find dump -maxdepth 1 -type f -size +1M -exec mv {} dump/large/ \; && find dump -maxdepth 1 -type f -exec mv {} dump/small/ \;""",
  r"""mkdir -p dump/large dump/small && find dump -type f -size +1M -exec mv {} dump/large/ \; ; find dump -type f -exec mv {} dump/small/ \;""",
  r"""cd dump && mkdir large small && mv *(.Lm+1) large/ && mv *(.) small/""",
  moved={"dump/video.mkv": "dump/large/video.mkv", "dump/disk image.iso": "dump/large/disk image.iso",
         "dump/readme.txt": "dump/small/readme.txt", "dump/config.json": "dump/small/config.json",
         "dump/thumb.png": "dump/small/thumb.png"})

C("sort", "h",
  "The mp3s in music/ are all named 'Artist - Title.mp3'. Move each one into a folder inside music/ named after its artist.",
  """
  music/Nina Simone - Sinnerman.mp3
  music/Nina Simone - Feeling Good.mp3
  music/Air - La Femme d'Argent.mp3
  music/AC-DC - Thunderstruck.mp3
  music/cover.jpg
  """,
  r"""cd music && for f in *' - '*.mp3; do d=${f%% - *}; mkdir -p "$d" && mv -- "$f" "$d/"; done""",
  r"""cd music && for f in *.mp3; do d=${f%%-*}; mkdir -p "$d" && mv -- "$f" "$d/"; done""",
  r"""for f in music/*.mp3; do a=${${f:t}%% - *}; mkdir -p "music/$a"; mv "$f" "music/$a/"; done""",
  moved={"music/Nina Simone - Sinnerman.mp3": "music/Nina Simone/Nina Simone - Sinnerman.mp3",
         "music/Nina Simone - Feeling Good.mp3": "music/Nina Simone/Nina Simone - Feeling Good.mp3",
         "music/Air - La Femme d'Argent.mp3": "music/Air/Air - La Femme d'Argent.mp3",
         "music/AC-DC - Thunderstruck.mp3": "music/AC-DC/AC-DC - Thunderstruck.mp3"})

C("sort", "m",
  "take the top-level files in reports/ that were last modified during 2024 and move them into reports/2024",
  """
  reports/q1.pdf | t=202403011200
  reports/q4 final.pdf | t=202412311200
  reports/old.pdf | t=202311301200
  reports/new.pdf | t=202501021200
  reports/sub/x.pdf | t=202406011200
  """,
  r"""mkdir -p reports/2024 && find reports -maxdepth 1 -type f -newermt 2024-01-01 ! -newermt 2025-01-01 -exec mv {} reports/2024/ \;""",
  r"""mkdir -p reports/2024 && find reports -maxdepth 1 -type f -newermt 2024-01-01 -exec mv {} reports/2024/ \;""",
  r"""mkdir -p reports/2024; for f in reports/*(.); do [[ $(stat -f %Sm -t %Y "$f") == 2024 ]] && mv "$f" reports/2024/; done""",
  moved={"reports/q1.pdf": "reports/2024/q1.pdf", "reports/q4 final.pdf": "reports/2024/q4 final.pdf"})

C("sort", "e",
  "csv files into data/raw, make the folder if its not there",
  """
  a.csv
  b 2.csv
  c.tsv
  notes.csv.txt
  data/clean/x.csv
  """,
  r"""mkdir -p data/raw && mv *.csv data/raw/""",
  r"""mv *.csv data/raw""",
  r"""mkdir -p data/raw; for f in *.csv; do mv "$f" data/raw/; done""",
  moved={"a.csv": "data/raw/a.csv", "b 2.csv": "data/raw/b 2.csv"})

C("sort", "h",
  "Each .txt file in notes/ has a one-word tag on its first line (work, home ...). Move every one into notes/<tag>/, creating the folders as needed.",
  """
  notes/a.txt | c=work\\ncall the bank\\n
  notes/b.txt | c=home\\nfix the tap\\n
  notes/c d.txt | c=work\\nsend invoice\\n
  notes/e.md | c=work\\nnot a txt\\n
  """,
  r"""for f in notes/*.txt; do t=$(head -n 1 "$f"); mkdir -p "notes/$t" && mv "$f" "notes/$t/"; done""",
  r"""for f in notes/*; do t=$(head -n 1 "$f"); mkdir -p "notes/$t" && mv "$f" "notes/$t/"; done""",
  r"""cd notes && for f in *.txt; do read -r t < "$f"; mkdir -p -- "$t"; mv -- "$f" "$t"/; done""",
  moved={"notes/a.txt": "notes/work/a.txt", "notes/b.txt": "notes/home/b.txt",
         "notes/c d.txt": "notes/work/c d.txt"})

C("noclobber", "e",
  "pdfs here go to archive/ , skip the ones wich already exist there",
  """
  a.pdf
  b.pdf | c=new b\\n
  c.pdf
  d.txt
  archive/b.pdf | c=archived b\\n
  """,
  r"""mv -n *.pdf archive/""",
  r"""mv *.pdf archive/""",
  r"""for f in *.pdf; do [[ -e archive/$f ]] || mv "$f" archive/; done""",
  moved={"a.pdf": "archive/a.pdf", "c.pdf": "archive/c.pdf"})

C("noclobber", "m",
  "copy everything from ~/usb-photos to ~/Pictures/2026 without replacing files that are already there",
  """
  ~/usb-photos/a.jpg
  ~/usb-photos/b.jpg | c=raw b\\n
  ~/usb-photos/trip/c.jpg
  ~/usb-photos/trip/d.jpg | c=raw d\\n
  ~/Pictures/2026/b.jpg | c=retouched b\\n
  ~/Pictures/2026/trip/d.jpg | c=retouched d\\n
  ~/Pictures/2026/z.jpg
  """,
  r"""cp -Rn ~/usb-photos/ ~/Pictures/2026/""",
  r"""cp -R ~/usb-photos/ ~/Pictures/2026/""",
  r"""rsync -a --ignore-existing ~/usb-photos/ ~/Pictures/2026/""",
  copied={"~/usb-photos/a.jpg": "~/Pictures/2026/a.jpg", "~/usb-photos/trip/c.jpg": "~/Pictures/2026/trip/c.jpg"})

C("noclobber", "e",
  "Copy the .conf files from defaults/ into etc/, but only the ones etc/ doesn't have yet",
  """
  defaults/a.conf
  defaults/b.conf | c=stock b\\n
  defaults/c.conf
  defaults/readme.txt
  etc/b.conf | c=customized b\\n
  """,
  r"""cp -n defaults/*.conf etc/""",
  r"""cp defaults/* etc/""",
  r"""for f in defaults/*.conf; do [[ -e etc/${f:t} ]] || cp "$f" etc/; done""",
  copied={"defaults/a.conf": "etc/a.conf", "defaults/c.conf": "etc/c.conf"})

C("noclobber", "h",
  "move the files from new/ into all/. if a name is already taken there, keep both by adding -1 before the extension of the incoming one (photo.jpg becomes photo-1.jpg)",
  """
  new/photo.jpg | c=incoming photo\\n
  new/doc.txt | c=incoming doc\\n
  new/unique.md
  all/photo.jpg | c=existing photo\\n
  all/doc.txt | c=existing doc\\n
  """,
  r"""for f in new/*; do t=all/${f:t}; [[ -e $t ]] && t=all/${f:t:r}-1.${f:e}; mv -n "$f" "$t"; done""",
  r"""mv -n new/* all/""",
  r"""cd new && for f in *; do if [[ -e ../all/$f ]]; then mv "$f" "../all/${f%.*}-1.${f##*.}"; else mv "$f" ../all/; fi; done""",
  moved={"new/photo.jpg": "all/photo-1.jpg", "new/doc.txt": "all/doc-1.txt", "new/unique.md": "all/unique.md"})

C("noclobber", "e",
  "bring the files in .trash-bin/ back into this folder but don't clobber anything that's here now",
  """
  .trash-bin/a.txt
  .trash-bin/b.txt | c=deleted version\\n
  .trash-bin/old notes.md
  b.txt | c=current version\\n
  c.txt
  """,
  r"""mv -n .trash-bin/* .""",
  r"""mv .trash-bin/* .""",
  r"""for f in .trash-bin/*; do [[ -e ${f:t} ]] || mv "$f" .; done""",
  moved={".trash-bin/a.txt": "a.txt", ".trash-bin/old notes.md": "old notes.md"})

C("noclobber", "h",
  "Sync src/ into dest/: copy a file over only when dest doesn't have it or the src copy is newer. Where dest's copy is newer it must stay.",
  """
  src/a.txt | t=202606011200 | c=a newer in src\\n
  src/b.txt | t=202601011200 | c=b older in src\\n
  src/c.txt | t=202603011200
  dest/a.txt | t=202601011200 | c=a older in dest\\n
  dest/b.txt | t=202606011200 | c=b newer in dest\\n
  dest/only-here.txt | t=202602011200
  """,
  r"""rsync -au src/ dest/""",
  r"""cp -R src/ dest/""",
  r"""for f in src/*; do d=dest/${f:t}; [[ -e $d && ! $f -nt $d ]] || cp -p "$f" "$d"; done""",
  copied={"src/a.txt": "dest/a.txt", "src/c.txt": "dest/c.txt"})

C("noclobber", "m",
  "copy template/.env.example to .env in each of the service folders (svc-a, svc-b, svc-c) unless the service already has a .env",
  """
  template/.env.example | c=PORT=8000\\n
  svc-a/.env | c=PORT=9001\\nSECRET=abc\\n
  svc-a/main.py
  svc-b/main.py
  svc-c/app.py
  svc-old.txt
  """,
  r"""for d in svc-*/; do cp -n template/.env.example "$d.env"; done""",
  r"""for d in svc-*/; do cp template/.env.example "$d.env"; done""",
  r"""for d in svc-*(/); do [[ -e $d/.env ]] || cp template/.env.example $d/.env; done""",
  copied={"template/.env.example": "svc-b/.env"}, added={"svc-c/.env": "PORT=8000\n"})

C("noclobber", "h",
  "back up every .docx in ~/Documents (subfolders too) into ~/Backup keeping the same folder layout. skip the ones ~/Backup already has",
  """
  ~/Documents/a.docx | c=current a\\n
  ~/Documents/cv final.docx
  ~/Documents/work/b.docx
  ~/Documents/work/c.txt
  ~/Documents/misc/d.pdf
  ~/Backup/a.docx | c=backed up a\\n
  """,
  r"""rsync -am --ignore-existing --include='*/' --include='*.docx' --exclude='*' ~/Documents/ ~/Backup/""",
  r"""cp -R ~/Documents/ ~/Backup/""",
  r"""cd ~/Documents && find . -name '*.docx' -exec sh -c 'mkdir -p ~/Backup/"$(dirname "$1")" && cp -n "$1" ~/Backup/"$1"' _ {} \;""",
  copied={"~/Documents/cv final.docx": "~/Backup/cv final.docx", "~/Documents/work/b.docx": "~/Backup/work/b.docx"},
  opt_dirs=["~/Backup/misc"])
