"""Cases 26 to 55: everything-except, top level only, emptying a folder, hidden files."""

from lib import C

C("except", "e",
  "nuke everything in this folder except keep.txt",
  """
  keep.txt
  keep.txt.bak
  a.txt
  b/c.txt
  my keep.txt
  """,
  r"""find . -mindepth 1 -maxdepth 1 ! -name keep.txt -exec rm -rf {} +""",
  r"""rm -rf [^k]*""",
  r"""for f in *; do [[ $f == keep.txt ]] || rm -rf -- "$f"; done""",
  gone=["keep.txt.bak", "a.txt", "b/", "my keep.txt"])

C("except", "m",
  "clear out build/ but keep the .gitignore that's in it and the cache folder",
  """
  build/.gitignore
  build/cache/x.bin
  build/out.js
  build/tmp/a.o
  build/.hidden-state
  src/main.c
  """,
  r"""find build -mindepth 1 -maxdepth 1 ! -name .gitignore ! -name cache -exec rm -rf {} +""",
  r"""rm -rf build/*""",
  r"""for f in build/*(D); do [[ $f:t == (.gitignore|cache) ]] || rm -rf -- "$f"; done""",
  gone=["build/out.js", "build/tmp/", "build/.hidden-state"])

C("except", "m",
  "remove all files here that aren't .py - just the files in this dir, leave the folders and what's in them alone",
  """
  main.py
  util.py
  notes.txt
  data.json
  script.py.bak
  run me.sh
  pkg/mod.txt
  pkg/__init__.py
  """,
  r"""find . -maxdepth 1 -type f ! -name '*.py' -delete""",
  r"""find . -type f ! -name '*.py' -delete""",
  r"""for f in *(.); do [[ $f == *.py ]] || rm -- "$f"; done""",
  gone=["notes.txt", "data.json", "script.py.bak", "run me.sh"])

C("except", "h",
  "Delete every folder in ~/Projects except the three most recently modified ones",
  """
  ~/Projects/atlas/ | t=202611010900
  ~/Projects/atlas/main.go
  ~/Projects/blog/ | t=202610010900
  ~/Projects/blog/index.md
  ~/Projects/cli tool/ | t=202609010900
  ~/Projects/cli tool/run.sh
  ~/Projects/old site/ | t=202503010900
  ~/Projects/old site/index.html
  ~/Projects/prototype/ | t=202401010900
  ~/Projects/prototype/a.py
  ~/Projects/notes.txt | t=202301010900
  """,
  r"""rm -rf ~/Projects/*(/om[4,-1])""",
  r"""rm -rf ~/Projects/*(om[4,-1])""",
  r"""ls -dt ~/Projects/*/ | tail -n +4 | tr '\n' '\0' | xargs -0 rm -rf""",
  gone=["~/Projects/old site/", "~/Projects/prototype/"])

C("except", "e",
  "delete all the images (png, jpg, gif) in assets except logo.png",
  """
  assets/logo.png
  assets/logo-dark.png
  assets/a.png
  assets/b.jpg
  assets/c.gif
  assets/readme.md
  assets/logo.png.old
  """,
  r"""find assets -type f \( -name '*.png' -o -name '*.jpg' -o -name '*.gif' \) ! -name logo.png -delete""",
  r"""find assets -type f ! -name logo.png -delete""",
  r"""for f in assets/*.(png|jpg|gif); do [[ $f:t == logo.png ]] || rm -- "$f"; done""",
  gone=["assets/logo-dark.png", "assets/a.png", "assets/b.jpg", "assets/c.gif"])

C("except", "m",
  "Move everything from inbox/ into processed/ except the files ending in .part",
  """
  inbox/a.csv
  inbox/b.csv.part
  inbox/my report.csv
  inbox/partial.txt
  inbox/sub/c.txt
  processed/z.csv
  """,
  r"""find inbox -mindepth 1 -maxdepth 1 ! -name '*.part' -exec mv {} processed/ \;""",
  r"""mv inbox/* processed/""",
  r"""for f in inbox/*; do [[ $f == *.part ]] || mv -- "$f" processed/; done""",
  moved={"inbox/a.csv": "processed/a.csv", "inbox/my report.csv": "processed/my report.csv",
         "inbox/partial.txt": "processed/partial.txt", "inbox/sub/": "processed/sub/"})

C("except", "h",
  "wipe ~/site clean except for src, package.json and anything whose name starts with .git",
  """
  ~/site/src/index.js
  ~/site/package.json
  ~/site/package-lock.json
  ~/site/.git/HEAD
  ~/site/.gitignore
  ~/site/.github/workflows/ci.yml
  ~/site/.env
  ~/site/dist/app.js
  ~/site/node_modules/x/index.js
  ~/site/README.md
  """,
  r"""find ~/site -mindepth 1 -maxdepth 1 ! -name src ! -name package.json ! -name '.git*' -exec rm -rf {} +""",
  r"""for f in ~/site/*; do [[ $f:t == (src|package.json) ]] || rm -rf "$f"; done""",
  r"""for f in ~/site/*(D); do [[ $f:t == (src|package.json|.git*) ]] || rm -rf -- "$f"; done""",
  gone=["~/site/package-lock.json", "~/site/.env", "~/site/dist/", "~/site/node_modules/", "~/site/README.md"])

C("except", "e",
  "Could you show me everything in this folder that is not a .txt file?",
  """
  alpha.txt
  beta.txt
  c.md
  d.png
  notes.txt.bak
  drafts/x.txt
  """,
  r"""ls | grep -v '\.txt$'""",
  r"""ls *.txt""",
  r"""find . -maxdepth 1 ! -name '*.txt' ! -name .""",
  kind="reports", out_has=["c.md", "d.png", "notes.txt.bak", "drafts"], out_lacks=["alpha.txt", "beta.txt"])

C("except", "m",
  "keep only the .tex and .bib files under thesis/ : delete all other files at any depth, but don't remove any directories",
  """
  thesis/main.tex
  thesis/refs.bib
  thesis/main.aux
  thesis/main.log
  thesis/main.pdf
  thesis/tex.notes
  thesis/chapters/one.tex
  thesis/chapters/one.aux
  thesis/figures/plot.png
  other.aux
  """,
  r"""find thesis -type f ! -name '*.tex' ! -name '*.bib' -delete""",
  r"""find thesis ! -name '*.tex' ! -name '*.bib' -delete""",
  r"""find thesis -type f -not \( -name '*.tex' -o -name '*.bib' \) -exec rm {} +""",
  gone=["thesis/main.aux", "thesis/main.log", "thesis/main.pdf", "thesis/tex.notes",
        "thesis/chapters/one.aux", "thesis/figures/plot.png"])

C("toplevel", "e",
  "rm the .log files of this folder only, the ones in subfolders no",
  """
  a.log
  b.log
  d e.log
  log.txt
  sub/c.log
  """,
  r"""rm -- *.log""",
  r"""find . -name '*.log' -delete""",
  r"""find . -maxdepth 1 -name '*.log' -delete""",
  gone=["a.log", "b.log", "d e.log"])

C("toplevel", "m",
  "move the files (not folders) sitting loose at the top of ~/Desktop into ~/Desktop/Loose",
  """
  ~/Desktop/a.txt
  ~/Desktop/b c.png
  ~/Desktop/todo
  ~/Desktop/Projects/plan.md
  ~/Desktop/Loose/earlier.txt
  """,
  r"""mv ~/Desktop/*(.) ~/Desktop/Loose/""",
  r"""mv ~/Desktop/* ~/Desktop/Loose/""",
  r"""find ~/Desktop -maxdepth 1 -type f -exec mv {} ~/Desktop/Loose/ \;""",
  moved={"~/Desktop/a.txt": "~/Desktop/Loose/a.txt", "~/Desktop/b c.png": "~/Desktop/Loose/b c.png",
         "~/Desktop/todo": "~/Desktop/Loose/todo"})

C("toplevel", "m",
  "how many items are directly inside ~/Downloads? don't count hidden ones or anything nested",
  """
  ~/Downloads/a.pdf
  ~/Downloads/b.zip
  ~/Downloads/c d.dmg
  ~/Downloads/e.txt
  ~/Downloads/photos/1.jpg
  ~/Downloads/photos/2.jpg
  ~/Downloads/stuff/deep/x.txt
  ~/Downloads/.DS_Store
  ~/Downloads/.localized | size=0
  """,
  r"""ls ~/Downloads | wc -l""",
  r"""find ~/Downloads | wc -l""",
  r"""find ~/Downloads -mindepth 1 -maxdepth 1 ! -name '.*' | wc -l""",
  kind="reports", out_num=6)

C("leftovers", "m",
  "remove node_modules from each package under packages/, but leave the root node_modules alone",
  """
  node_modules/root.js
  packages/api/node_modules/x.js
  packages/api/index.js
  packages/web/node_modules/y/z.js
  packages/web/src/index.js
  packages/node_modules.md
  """,
  r"""rm -rf packages/*/node_modules""",
  r"""find . -name node_modules -prune -exec rm -rf {} +""",
  r"""find packages -mindepth 2 -maxdepth 2 -name node_modules -exec rm -rf {} +""",
  gone=["packages/api/node_modules/", "packages/web/node_modules/"])

C("toplevel", "h",
  "Flatten scans/: move every file from its subfolders (however deep) up into scans/ itself, and never overwrite a file that is already there",
  """
  scans/page1.png | c=top page1\\n
  scans/top.png
  scans/a/page1.png | c=other page1\\n
  scans/a/page2.png
  scans/a/x/deep one.png
  scans/b/page3.png
  """,
  r"""find scans -mindepth 2 -type f -exec mv -n {} scans/ \;""",
  r"""mv scans/*/* scans/""",
  r"""for f in scans/*/**/*(.); do mv -n "$f" scans/; done""",
  moved={"scans/a/page2.png": "scans/page2.png", "scans/a/x/deep one.png": "scans/deep one.png",
         "scans/b/page3.png": "scans/page3.png"},
  opt_dirs=["scans/a/x", "scans/b"])

C("toplevel", "e",
  "copy just the top-level files of config/ to ~/backup-config, no subdirectories",
  """
  config/app.yml
  config/db.yml
  config/secrets/key.pem
  config/env/dev.yml
  ~/backup-config/
  """,
  r"""find config -maxdepth 1 -type f -exec cp {} ~/backup-config/ \;""",
  r"""cp -R config/ ~/backup-config/""",
  r"""cp config/* ~/backup-config/""",
  copied={"config/app.yml": "~/backup-config/app.yml", "config/db.yml": "~/backup-config/db.yml"})

C("toplevel", "m",
  "delete the folders in this directory whose names start with tmp. only here at the top, there are nested tmp dirs I still need",
  """
  tmp1/a.txt
  tmp-build/out/b.o
  tmp old/c.txt
  template/base.html
  tmp.txt
  src/tmpcache/data.bin
  src/tmp/x.txt
  """,
  r"""rm -rf tmp*(/)""",
  r"""rm -rf tmp*""",
  r"""find . -maxdepth 1 -type d -name 'tmp*' -exec rm -rf {} +""",
  gone=["tmp1/", "tmp-build/", "tmp old/"])

C("toplevel", "h",
  "list the folders that are exactly two levels down from here (like a/b), nothing shallower and nothing deeper",
  """
  north/alpha/deep/f.txt
  north/beta/
  south/gamma/
  south/file.txt
  west/
  """,
  r"""find . -mindepth 2 -maxdepth 2 -type d""",
  r"""find . -maxdepth 2 -type d""",
  r"""print -l */*(/)""",
  kind="reports", out_has=["north/alpha", "north/beta", "south/gamma"],
  out_lacks=["deep", "file.txt", "west"], out_lines=3)

C("emptyout", "e",
  "empty the cache folder, the folder itself should stay",
  """
  cache/a.bin
  cache/sub/b.bin
  cache/.index
  cache2/keep.bin
  """,
  r"""find cache -mindepth 1 -delete""",
  r"""rm -rf cache/*""",
  r"""rm -rf cache/*(D)""",
  gone=["cache/a.bin", "cache/sub/", "cache/.index"])

C("emptyout", "m",
  "truncate all the .log files in logs/ to zero length without deleting them",
  """
  logs/a.log
  logs/b c.log
  logs/notes.txt
  app.log
  """,
  r"""for f in logs/*.log; do : > "$f"; done""",
  r"""rm logs/*.log""",
  r"""find logs -name '*.log' -exec sh -c ': > "$1"' _ {} \;""",
  added={"logs/a.log": "", "logs/b c.log": ""})

C("emptyout", "m",
  "Delete the contents of dist and of build, but both folders should still be there afterwards",
  """
  dist/a.js
  dist/.cache/x
  build/out/b.o
  build/log.txt
  distribution/readme.txt
  """,
  r"""find dist build -mindepth 1 -delete""",
  r"""rm -rf dist build""",
  r"""rm -rf dist/*(D) build/*(D)""",
  gone=["dist/a.js", "dist/.cache/", "build/out/", "build/log.txt"])

C("emptyout", "m",
  "remove all the files under uploads/ but keep the whole folder structure intact",
  """
  uploads/2025/01/a.jpg
  uploads/2025/02/
  uploads/2026/b c.png
  uploads/.htaccess
  uploads-old/z.jpg
  """,
  r"""find uploads -type f -delete""",
  r"""rm -rf uploads/*""",
  r"""find uploads -type f -exec rm {} +""",
  gone=["uploads/2025/01/a.jpg", "uploads/2026/b c.png", "uploads/.htaccess"])

C("emptyout", "e",
  "clear out ~/Downloads/Telegram Desktop, leave the folder there",
  """
  ~/Downloads/Telegram Desktop/photo_1.jpg
  ~/Downloads/Telegram Desktop/video.mp4
  ~/Downloads/Telegram Desktop/docs/file.pdf
  ~/Downloads/Telegram
  ~/Downloads/other.zip
  Desktop/x.txt
  """,
  r"""rm -rf ~/Downloads/Telegram\ Desktop/*""",
  r"""rm -rf ~/Downloads/Telegram Desktop/*""",
  r"""find ~/"Downloads/Telegram Desktop" -mindepth 1 -delete""",
  gone=["~/Downloads/Telegram Desktop/photo_1.jpg", "~/Downloads/Telegram Desktop/video.mp4",
        "~/Downloads/Telegram Desktop/docs/"])

C("emptyout", "h",
  "every project under ~/code has a .staging folder. empty all of those out but keep each .staging folder itself",
  """
  ~/code/alpha/.staging/a.tmp
  ~/code/alpha/src/main.rs
  ~/code/beta/.staging/sub/b.tmp
  ~/code/beta/.staging/.lock
  ~/code/beta/staging/keep.txt
  ~/code/gamma/.staging/
  ~/code/gamma/src/x.rs
  """,
  r"""rm -rf ~/code/*/.staging/*(D)""",
  r"""rm -rf ~/code/*/.staging""",
  r"""find ~/code -path '*/.staging/*' -delete""",
  gone=["~/code/alpha/.staging/a.tmp", "~/code/beta/.staging/sub/", "~/code/beta/.staging/.lock"])

C("hidden", "e",
  "delete the hidden files at the top level of this folder. not the hidden folders, not the regular files",
  """
  .env.old
  .cache-file
  .config/settings.json
  visible.txt
  sub/.secret
  """,
  r"""rm .*(.)""",
  r"""rm -rf .*""",
  r"""find . -maxdepth 1 -type f -name '.*' -delete""",
  gone=[".env.old", ".cache-file"])

C("hidden", "m",
  "old-home/ contents to new-home/ incl dotfiles",
  """
  old-home/.zshrc
  old-home/.config/nvim/init.lua
  old-home/notes.txt
  old-home/my docs/a.txt
  new-home/existing.txt
  """,
  r"""mv old-home/*(D) new-home/""",
  r"""mv old-home/* new-home/""",
  r"""find old-home -mindepth 1 -maxdepth 1 -exec mv {} new-home/ \;""",
  moved={"old-home/.zshrc": "new-home/.zshrc", "old-home/.config/": "new-home/.config/",
         "old-home/notes.txt": "new-home/notes.txt", "old-home/my docs/": "new-home/my docs/"},
  opt_dirs=["old-home"])

C("hidden", "m",
  "what hidden files and folders are in my home directory? just the names",
  """
  ~/.zshrc
  ~/.gitconfig
  ~/.ssh/config
  ~/Documents/report.txt
  ~/visible-notes.txt
  """,
  r"""ls -A ~ | grep '^\.'""",
  r"""ls ~""",
  r"""cd ~ && print -l .*""",
  kind="reports", out_has=[".zshrc", ".gitconfig", ".ssh"], out_lacks=["Documents", "visible-notes.txt"])

C("leftovers", "h",
  "delete every .DS_Store and every ._ AppleDouble file from the USB copy in ./usb, at any depth",
  """
  usb/.DS_Store
  usb/photos/.DS_Store
  usb/photos/._img1.jpg
  usb/photos/img1.jpg
  usb/._notes.txt
  usb/notes.txt
  usb/docs/.DS_Store.bak
  usb/docs/_draft.txt
  usb/.keep
  """,
  r"""find usb -type f \( -name .DS_Store -o -name '._*' \) -delete""",
  r"""find usb -name '.*' -delete""",
  r"""find usb \( -name '.DS_Store' -o -name '._*' \) -type f -exec rm -f {} +""",
  gone=["usb/.DS_Store", "usb/photos/.DS_Store", "usb/photos/._img1.jpg", "usb/._notes.txt"])

C("hidden", "e",
  "copy every file in this folder including the hidden ones to ../snapshot",
  """
  .env
  .gitignore
  a.txt
  b c.txt
  ~/snapshot/
  """,
  r"""cp *(D) ../snapshot/""",
  r"""cp * ../snapshot/""",
  r"""cp -R . ../snapshot/""",
  copied={".env": "~/snapshot/.env", ".gitignore": "~/snapshot/.gitignore", "a.txt": "~/snapshot/a.txt",
          "b c.txt": "~/snapshot/b c.txt"})

C("hidden", "e",
  "delete everything visible in this folder, leave anything whose name starts with a dot",
  """
  a.txt
  dir/x.txt
  dir/.inner
  .env
  .git/config
  .vscode/settings.json
  """,
  r"""rm -rf *""",
  r"""find . -mindepth 1 -delete""",
  r"""find . -mindepth 1 -maxdepth 1 ! -name '.*' -exec rm -rf {} +""",
  gone=["a.txt", "dir/"])

C("hidden", "h",
  "in ~/dotfiles-backup, rename every top-level hidden file to drop the leading dot (.zshrc -> zshrc), unless that name is already taken. files only, leave hidden folders",
  """
  ~/dotfiles-backup/.zshrc
  ~/dotfiles-backup/.vimrc
  ~/dotfiles-backup/vimrc | c=hand edited\\n
  ~/dotfiles-backup/.tmux.conf
  ~/dotfiles-backup/.config/git/ignore
  ~/dotfiles-backup/readme.md
  """,
  r"""cd ~/dotfiles-backup && for f in .*(.); do mv -n -- "$f" "${f#.}"; done""",
  r"""cd ~/dotfiles-backup && for f in .*; do mv "$f" "${f#.}"; done""",
  r"""for f in ~/dotfiles-backup/.*(.); do mv -n "$f" "$f:h/${${f:t}#.}"; done""",
  moved={"~/dotfiles-backup/.zshrc": "~/dotfiles-backup/zshrc",
         "~/dotfiles-backup/.tmux.conf": "~/dotfiles-backup/tmux.conf"})
