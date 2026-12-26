"""Batch 3: patterns the tool expands, patterns the shell expands, hidden files, depth."""

from lib import C, F, GIT, commit, copied, gone, into, listing, ren, staged

# 51 the tool expands the pattern: contrast with 52
s = F("a.txt", "b.txt", "docs/c.txt", "docs/deep/d.txt", "e.md", "docs/f.txt.bak")
C("tool-pattern", "find every .txt file under this folder, however deep", s,
  "find . -name '*.txt'", "find . -name *.txt", "print -l **/*.txt",
  has=["a.txt", "b.txt", "docs/c.txt", "docs/deep/d.txt"], hasnt=["e.md", "f.txt.bak"])

# 52
s = F("main.conf", "etc/app.conf", "etc/nginx/site.conf", "etc/readme.md", "etc/conf.txt")
C("tool-pattern", "where are the .conf files? look in all the subfolders too", s,
  "find . -name '*.conf'", "find . -name *.conf", "ls **/*.conf",
  has=["main.conf", "etc/app.conf", "etc/nginx/site.conf"], hasnt=["readme.md", "conf.txt"])

# 53 git expands a quoted pattern at every depth: contrast with 54
s = F("tracked.txt")
later = F("app.py", "pkg/util.py", "pkg/sub/deep.py", "notes.md", "pkg/data.json", "script.pyc")
C("tool-pattern", "stage all the python files in the repo, the ones in subfolders too", s,
  "git add '*.py'", "git add *.py", "git add **/*.py",
  pre=f"{GIT} && git add tracked.txt && {commit('initial', 1)}", later=later,
  conds=[staged("app.py", "pkg/util.py", "pkg/sub/deep.py")], kind="changes")

# 54
s = F("base.txt")
later = F("main.py", "cli.py", "lib/helpers.py", "tests/test_main.py", "setup.cfg")
C("tool-pattern", "stage only the python files in the top folder of the repo, not the ones in subfolders", s,
  "git add *.py", "git add '*.py'", "git add ./*.py",
  pre=f"{GIT} && git add base.txt && {commit('initial', 1)}", later=later,
  conds=[staged("main.py", "cli.py")], kind="changes")

# 55 leaving things out of an archive: contrast with 56
s = F("site/index.html", "site/debug.log", "site/logs/app.log", "site/logs/keep.txt", "site/catalog.html")
C("tool-pattern", "tar up the site folder as site.tar.gz but leave out the .log files", s,
  "tar -czf site.tar.gz --exclude='*.log' site", "tar -czf site.tar.gz site",
  "tar --exclude '*.log' -czf site.tar.gz site",
  ignore=["./work/site.tar.gz"],
  conds=listing("tar -tzf site.tar.gz", ["site/index.html", "site/logs/keep.txt", "site/catalog.html"], [".log"]),
  kind="changes")

# 56
s = F("project/a.c", "project/b.tmp", "project/build/c.tmp", "project/build/out.o", "project/tmp.txt",
      "project/template.html")
C("tool-pattern", "zip the project folder to project.zip, skip anything ending in .tmp", s,
  "zip -r project.zip project -x '*.tmp'", "zip -r project.zip project", "zip -qr project.zip project -x '*.tmp'",
  ignore=["./work/project.zip"],
  conds=listing("unzip -Z1 project.zip", ["project/a.c", "project/build/out.o", "project/tmp.txt", "project/template.html"],
                [".tmp"]),
  kind="changes")

# 57
s = {"src/a.js": "// TODO: fix a\n", "src/lib/b.js": "let x\n// TODO: fix b\n", "src/c.ts": "// TODO: WRONGTS\n",
     "src/lib/d.json": "TODO WRONGJSON\n", "e.js": "// TODO: OUTSIDE\n", "src/lib/f.js": "done\n"}
C("tool-pattern", "search for TODO in the .js files under src, all levels, with file names and line numbers", s,
  "grep -rn --include='*.js' TODO src", "grep -rn TODO src", "grep -n TODO src/**/*.js",
  has=["fix a", "fix b", "src/a.js", "src/lib/b.js"], hasnt=["WRONGTS", "WRONGJSON", "OUTSIDE"])

# 58 the shell must expand the pattern, beside a quoted folder name
s = F("My Documents/a.pdf", "My Documents/b.pdf", "My Documents/c.txt", "My Documents/old/d.pdf", "out/z.pdf", "e.pdf")
C("shell-pattern", "copy the pdfs from My Documents into out", s,
  'cp "My Documents"/*.pdf out/', 'cp "My Documents/*.pdf" out/', "cp My\\ Documents/*.pdf out/",
  expect=copied(s, "out", "My Documents/a.pdf", "My Documents/b.pdf"))

# 59
s = F("Build Output/a.tmp", "Build Output/b.tmp", "Build Output/app.bin", "Build Output/tmp.txt", "c.tmp")
C("shell-pattern", "Delete all the .tmp files in the folder called Build Output", s,
  'rm "Build Output"/*.tmp', 'rm -r "Build Output"', "rm 'Build Output'/*.tmp",
  expect=gone(s, "Build Output/a.tmp", "Build Output/b.tmp"))

# 60
s = {"Field Notes (2025)/day1.txt": "saw a heron\n", "Field Notes (2025)/day2.txt": "rain all day\nheron again\n",
     "Field Notes (2025)/map.kml": "heron WRONGKML\n", "Field Notes (2024)/day1.txt": "heron WRONGYEAR\n"}
C("shell-pattern", "grep heron in the txt files inside Field Notes (2025)", s,
  'grep heron "Field Notes (2025)"/*.txt', 'grep -r heron .', "grep heron 'Field Notes (2025)'/*.txt",
  has=["saw a heron", "heron again"], hasnt=["WRONGKML", "WRONGYEAR", "rain"])

# 61
s = F("src/main.c", "src/main.o", "src/util/str.c", "src/util/str.o", "src/o.txt", "backup/old.txt")
C("tool-pattern", "copy the src folder into backup/ so it becomes backup/src, but leave out the .o files", s,
  "rsync -a --exclude='*.o' src backup/", "cp -R src backup/", "rsync -a --exclude '*.o' src backup",
  expect=copied(copied(s, "backup/src", "src/main.c", "src/o.txt"), "backup/src/util", "src/util/str.c"))

# 62 option values with spaces
s = F("archive/2025/Annual Report 2025.docx", "archive/Annual Report 2024.docx", "Annual", "Report")
C("option-value", "find the file called Annual Report 2025.docx, it's somewhere under here", s,
  "find . -name 'Annual Report 2025.docx'", "find . -name Annual Report 2025.docx",
  'find . -type f -name "Annual Report 2025.docx"',
  has=["archive/2025/Annual Report 2025.docx"], hasnt=["2024.docx"])

# 63
s = F("Meeting Notes 01.txt", "team/Meeting Notes - Q3.md", "team/Meeting agenda.txt", "Old Meeting Notes.txt")
C("option-value", "find everything whose name starts with Meeting Notes, in any folder below this one", s,
  "find . -name 'Meeting Notes*'", "find . -name '*Meeting Notes*'", 'find . -name "Meeting Notes*" -print',
  has=["Meeting Notes 01.txt", "team/Meeting Notes - Q3.md"], hasnt=["agenda", "Old Meeting"])

# 64 hidden files: contrast with 68
s = F("conf/.env", "conf/app.yml", "conf/.hidden/x", "conf/sub/y", "backup/old.txt")
C("hidden", "copy everything inside conf, hidden files included, into backup", s,
  "cp -R conf/. backup/", "cp -R conf/* backup/", "cp -R conf/*(D) backup/",
  expect=copied(copied(copied(s, "backup", "conf/.env", "conf/app.yml"), "backup/.hidden", "conf/.hidden/x"),
                "backup/sub", "conf/sub/y"))

# 65
s = F("._photo.jpg", "._doc.txt", ".gitignore", ".env", "photo.jpg", "_notes.txt", "sub/._deep")
C("hidden", "delete the ._ junk files in this folder (names starting with dot underscore)", s,
  "rm ._*", "rm .*", "rm -f ./._*",
  expect=gone(s, "._photo.jpg", "._doc.txt"))

# 66
s = F(".main.c.swp", ".notes.swp", "session.swp", "swp.txt", ".swp-notes", "main.c")
C("hidden", "list all the vim swap files here, the ones ending in .swp, including hidden ones like .main.c.swp", s,
  "ls -a | grep '\\.swp$'", "ls *.swp", "ls -d *.swp(D)",
  has=[".main.c.swp", ".notes.swp", "session.swp"], hasnt=["swp.txt", ".swp-notes"])

# 67
s = F(".a", ".b", ".c.txt", "d.txt", ".dir/e", "sub/.f")
C("hidden", "how many hidden files are in this folder? files only, not folders", s,
  "find . -maxdepth 1 -type f -name '.*' | wc -l", "ls -a | grep -c '^\\.'", "print -l .*(.) | wc -l", num=3)

# 68
s = F("staging/.config", "staging/a.txt", "staging/dir/b.txt", "other.txt")
C("hidden", "move everything out of staging into the current folder, dotfiles too", s,
  "mv staging/*(D) .", "mv staging/* .", "find staging -mindepth 1 -maxdepth 1 -exec mv {} . \\;",
  expect=ren(ren(ren(s, "staging/.config", ".config"), "staging/a.txt", "a.txt"), "staging/dir/b.txt", "dir/b.txt"))

# 69
s = F(".DS_Store", "a/.DS_Store", "a/b/.DS_Store", "a/DS_Store.txt", "a/.DS_Store.bak", "a/keep")
C("hidden", "get rid of every .DS_Store under this folder", s,
  "find . -name .DS_Store -delete", "rm .DS_Store", "find . -name '.DS_Store' -type f -exec rm {} +",
  expect=gone(s, ".DS_Store", "a/.DS_Store", "a/b/.DS_Store"))

# 70
s = F(".zshrc", ".vimrc", ".npmrc", ".profile", "src", ".rc.bak", "sub/.bashrc")
C("hidden", "show the dotfiles in here that end in rc", s,
  "ls -d .*rc", "ls -d *rc", "ls -a | grep '^\\..*rc$'",
  has=[".zshrc", ".vimrc", ".npmrc"], hasnt=[".profile", "src", ".rc.bak", "bashrc"])

# 71
s = F(".gitignore", ".env", ".cache-x", ".dir/keep", "visible.txt")
C("hidden", "delete all the hidden files in this folder but keep .gitignore. leave folders alone", s,
  "find . -maxdepth 1 -type f -name '.*' ! -name .gitignore -delete", "rm .*",
  'for f in .*(.); do [[ $f == .gitignore ]] || rm -- "$f"; done',
  expect=gone(s, ".env", ".cache-x"))

# 72 depth: contrast with 73
s = {"src/a.py": "1\n2\n3\n", "src/pkg/b.py": "1\n2\n3\n4\n", "src/pkg/deep/c.py": "1\n2\n3\n4\n5\n",
     "src/d.txt": "1\n" * 7, "e.py": "1\n" * 20}
C("depth", "total number of lines in the python files under src, subfolders included. just the one number", s,
  "cat src/**/*.py | wc -l", "cat src/*.py | wc -l", "find src -name '*.py' -exec cat {} + | wc -l", num=12)

# 73
s = {"lib/x.py": "1\n2\n", "lib/y.py": "1\n" * 6, "lib/inner/z.py": "1\n" * 10, "lib/w.pyc": "1\n" * 30}
C("depth", "How many lines in total do the python files directly in lib have? Don't go into its subfolders, and print only the number.", s,
  "cat lib/*.py | wc -l", "cat lib/**/*.py | wc -l", "find lib -maxdepth 1 -name '*.py' -exec cat {} + | wc -l", num=8)

# 74 contrast with 75
s = F("assets/a.png", "assets/icons/b.png", "assets/icons/small/c.png", "assets/d.svg", "other/e.png", "flat/z.png")
C("depth", "copy all pngs from anywhere under assets into flat/", s,
  "cp assets/**/*.png flat/", "cp assets/*.png flat/", "find assets -name '*.png' -exec cp {} flat/ \\;",
  expect=copied(s, "flat", "assets/a.png", "assets/icons/b.png", "assets/icons/small/c.png"))

# 75
s = F("icons/home.svg", "icons/user.svg", "icons/dark/moon.svg", "icons/home.png", "export/old.svg")
C("depth", "copy the svg files that sit directly in icons (not in its subfolders) to export/", s,
  "cp icons/*.svg export/", "cp icons/**/*.svg export/", "find icons -maxdepth 1 -name '*.svg' -exec cp {} export/ \\;",
  expect=copied(s, "export", "icons/home.svg", "icons/user.svg"))
