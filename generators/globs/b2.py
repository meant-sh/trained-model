"""Batch 2: turning a loose description of names into a pattern."""

from lib import C, F, copied, gone, into, listing

# 26 noun plus a name rule
s = F("Screenshot 2025-03-01 at 10.01.22.png", "Screenshot 2025-03-02 at 08.15.00.png",
      "Screenshot 2025-04-11 at 17.40.09.jpg", "My Screenshot notes.txt", "old Screenshot.png", "photo.png",
      "shots/keep.png")
shots = [name for name in s if name.startswith("Screenshot")]
C("noun-pattern", "move the screenshots into the shots folder, they all start with Screenshot", s,
  "mv Screenshot* shots/", "mv *.png shots/", "mv ./Screenshot* shots",
  expect=into(s, "shots", *shots))

# 27
s = F("report-jan.pdf", "report-feb.docx", "report-q1.xlsx", "report.template", "expense-report-jan.pdf",
      "reports/summary.pdf")
C("noun-pattern", "Copy the reports to a new folder ~/Desktop/review. The reports are the files whose names begin with report-", s,
  "mkdir -p ~/Desktop/review && cp report-* ~/Desktop/review/",
  "mkdir -p ~/Desktop/review && cp *report* ~/Desktop/review/",
  'mkdir -p "$HOME/Desktop/review"; cp ./report-* "$HOME/Desktop/review"',
  expect=copied(s, "~/Desktop/review", "report-jan.pdf", "report-feb.docx", "report-q1.xlsx"))

# 28
s = F("invoice-001.pdf", "2025-invoice-acme.pdf", "invoice_final.pdf", "invoice-notes.txt", "receipts.pdf",
      "sub/invoice-9.pdf")
C("noun-pattern", "how many invoices are in this folder? they're the pdfs with invoice in the name", s,
  "ls *invoice*.pdf | wc -l", "ls *.pdf | wc -l", "print -l *invoice*.pdf | wc -l", num=3)

# 29
s = F("app-2025-01-01.log", "app-2025-01-02.log", "app.log", "webapp-2025-01-01.log", "app-2025-01-02.log.gz",
      "app-config.yml")
C("noun-pattern", "zip the app's daily logs into app-logs.zip. they are called app-<date>.log", s,
  "zip app-logs.zip app-*.log", "zip app-logs.zip *.log", "zip -q app-logs.zip ./app-*.log",
  ignore=["./work/app-logs.zip"],
  conds=['[[ "$(unzip -Z1 app-logs.zip | LC_ALL=C sort)" == "app-2025-01-01.log\napp-2025-01-02.log" ]]'],
  kind="changes")

# 30
s = {"notes/note1.txt": "alpha\n", "notes/note-two.txt": "beta\n", "notes/footnote.txt": "WRONG1\n",
     "notes/note3.md": "WRONG2\n", "note9.txt": "WRONG3\n"}
C("noun-pattern", "print all my notes one after the other. I mean the .txt files in the notes folder whose name starts with note", s,
  "cat notes/note*.txt", "cat notes/*.txt", "cat ./notes/note*.txt",
  has=["alpha", "beta"], hasnt=["WRONG"])

# 31 an extension named in words: contrast set with 32 and 33
s = F("beach.jpg", "hill.jpeg", "tree.jpg.bak", "map.png", "jpeg-notes.txt", "photos/z.jpg")
C("extension-words", "move the jpegs in this folder into photos", s,
  "mv *.(jpg|jpeg) photos/", "mv *.jpg photos/", "mv *.jpg *.jpeg photos/",
  expect=into(s, "photos", "beach.jpg", "hill.jpeg"))

# 32
s = F("scan1.jpg", "scan2.jpg", "scan3.png", "jpg.txt", "keep/scan4.jpg")
C("extension-words", "delete the jpeg images here (.jpg or .jpeg, whichever there are)", s,
  "rm *.(jpg|jpeg)", "rm *.jpg *.jpeg", "rm -f *.jpg(N) *.jpeg(N)",
  expect=gone(s, "scan1.jpg", "scan2.jpg"))

# 33
s = F("IMG_1.JPG", "two.jpg", "three.Jpeg", "four.jpeg", "five.png", "six.jpg.txt", "sub/seven.JPG", "pics/zero.jpg")
C("extension-words", "Move every jpeg in this folder to pics/. Extension can be .jpg, .JPG, .jpeg, .JPEG, any capitalisation.", s,
  "find . -maxdepth 1 \\( -iname '*.jpg' -o -iname '*.jpeg' \\) -exec mv {} pics/ \\;",
  "mv *.(jpg|jpeg) pics/", "mv *.[jJ][pP]([eE]|)[gG] pics/",
  expect=into(s, "pics", "IMG_1.JPG", "two.jpg", "three.Jpeg", "four.jpeg"))

# 34 contains: contrast with 35
s = F("budget-2025.xlsx", "2025-plan.md", "notes_2025_final.txt", "2024-plan.md", "budget-2052.xlsx",
      "old/report-2025.txt")
C("name-contains", "list the files in this folder that have 2025 in their name", s,
  "ls *2025*", "ls *2025.*", "find . -maxdepth 1 -name '*2025*'",
  has=["budget-2025.xlsx", "2025-plan.md", "notes_2025_final.txt"],
  hasnt=["2024-plan.md", "budget-2052.xlsx", "report-2025.txt"])

# 35
s = F("a-2024.txt", "sub/b2024.log", "sub/deep/2024.csv", "c-2025.txt", "sub/x2042.txt", "2024-archive/keep.txt")
C("name-contains", "delete the files with 2024 in the name, wherever they are under this folder", s,
  "find . -type f -name '*2024*' -delete", "rm -r *2024*", "rm **/*2024*(.)",
  expect=gone(s, "a-2024.txt", "sub/b2024.log", "sub/deep/2024.csv"))

# 36 starts with
s = F("draft.txt", "draft-2.md", "drafts/ch1.txt", "mydraft.txt", "first-draft.md", "old/x.txt")
C("name-starts", "everything starting with draft goes into old/", s,
  "mv draft* old/", "mv *draft* old/", "mv ./draft* old",
  expect=into(into(s, "old", "draft.txt", "draft-2.md"), "old/drafts", "drafts/ch1.txt"))

# 37 ends before the extension: contrast with 38
s = F("logo-final.png", "deck-final.pptx", "final.txt", "logo-final-v2.png", "logo-finalized.png")
C("name-ends", "which files end in -final right before the extension?", s,
  "ls *-final.*", "ls *final*", "print -l *-final.*",
  has=["logo-final.png", "deck-final.pptx"], hasnt=["final.txt", "logo-final-v2.png", "finalized"])

# 38
s = F("a-old.txt", "b-old.txt", "c-old.md", "old.txt", "d-older.txt", "e-old.txt.bak")
C("name-ends", "remove the text files whose name ends in -old before the .txt", s,
  "rm *-old.txt", "rm *-old.*", "rm -f -- *-old.txt",
  expect=gone(s, "a-old.txt", "b-old.txt"))

# 39 numbered ranges
names = [f"img_{n}.png" for n in (1, 9, *range(10, 20), 20, 100)] + ["img_1a.png", "batch2/keep.png"]
s = F(*names)
C("name-range", "copy img_10.png through img_19.png to batch2/", s,
  "cp img_1[0-9].png batch2/", "cp img_1*.png batch2/", "cp img_{10..19}.png batch2/",
  expect=copied(s, "batch2", *[f"img_{n}.png" for n in range(10, 20)]))

# 40
s = {f"ch{n}.md": f"chapter {n}\n" for n in (1, 2, 3, 4, 5, 6, 10)}
s["ch1-notes.md"] = "notes\n"
C("name-range", "join ch1.md to ch5.md, in order, into one file part1.md", s,
  "cat ch[1-5].md > part1.md", "cat ch*.md > part1.md", "cat ch{1..5}.md > part1.md",
  expect={**s, "part1.md": "".join(f"chapter {n}\n" for n in range(1, 6))})

# 41
s = F("abc.log", "x12.log", "ab.log", "abcd.log", "abc.log.1", "abc.txt")
C("name-shape", "delete the .log files whose name is exactly three characters before the .log", s,
  "rm ???.log", "rm *.log", "rm -f ./???.log",
  expect=gone(s, "abc.log", "x12.log"))

# 42
s = F("README.md", "Makefile", "Notes.txt", "main.c", "zeta.txt", "_Private.txt", "9Lives.txt")
C("name-shape", "list the things here whose name starts with a capital letter", s,
  "ls -d [A-Z]*", "ls", "ls -d [[:upper:]]*",
  has=["README.md", "Makefile", "Notes.txt"], hasnt=["main.c", "zeta.txt", "_Private.txt", "9Lives.txt"])

# 43
s = F("my file.txt", "another one.md", "nospace.txt", "under_score.txt")
C("name-shape", "which file names in here contain a space", s,
  "ls -d *' '*", "ls", "ls | grep ' '",
  has=["my file.txt", "another one.md"], hasnt=["nospace.txt", "under_score.txt"])

# 44
s = F("IMG_0001.HEIC", "IMG_0002.HEIC", "IMG_0003.MOV", "DSC_0001.HEIC", "IMG_notes.txt")
C("name-starts", "move the iphone photos (IMG_ something .HEIC) into ~/Pictures/phone, that folder is not there yet", s,
  "mkdir -p ~/Pictures/phone && mv IMG_*.HEIC ~/Pictures/phone/",
  "mkdir -p ~/Pictures/phone && mv IMG_* ~/Pictures/phone/",
  'mkdir -p "$HOME/Pictures/phone" && mv IMG_*.HEIC "$HOME/Pictures/phone"',
  expect=into(s, "~/Pictures/phone", "IMG_0001.HEIC", "IMG_0002.HEIC"))

# 45
s = F("setup (1).dmg", "setup (2).dmg", "setup.dmg", "photo (1).jpg", "notes (draft).txt", "photo.jpg")
C("name-shape", "get rid of the duplicate downloads, the ones with (1), (2) and so on just before the extension", s,
  "rm *\\([0-9]\\).*", "rm *\\(*\\).*", "rm *'('[0-9]')'.*",
  expect=gone(s, "setup (1).dmg", "setup (2).dmg", "photo (1).jpg"))

# 46 here only versus any depth: contrast with 47
s = F("a.test.js", "b.test.js", "c.js", "test.js", "d.test.jsx", "e.test.js.snap", "sub/f.test.js")
C("depth", "count the files right here that end in .test.js", s,
  "ls *.test.js | wc -l", "ls *.js | wc -l", "find . -maxdepth 1 -name '*.test.js' | wc -l", num=2)

# 47
s = F("a.spec.ts", "lib/b.spec.ts", "lib/deep/c.spec.ts", "lib/d.ts", "spec.ts", "e.spec.tsx")
C("depth", "count the files ending in .spec.ts in this folder and all its subfolders", s,
  "find . -name '*.spec.ts' | wc -l", "ls *.spec.ts | wc -l", "print -l **/*.spec.ts | wc -l", num=3)

# 48 two extensions, one absent
s = F("logo.png", "banner.png", "notes.txt", "png.md", "img/old.gif")
C("no-matches", "move all png and gif images from here to img/", s,
  "mv *.(png|gif) img/", "mv *.png *.gif img/", "mv *.png(N) *.gif(N) img/",
  expect=into(s, "img", "logo.png", "banner.png"))

# 49
s = F("access-2025-01-01.log", "access-2025-01-15.log", "access-2025-01-31.log", "access-2025-02-01.log",
      "access-2024-01-05.log", "error-2025-01-01.log", "access-2025-01-01.log.gz")
C("name-starts", "Archive the January 2025 access logs into jan.tar.gz. They're named like access-2025-01-DD.log.", s,
  "tar -czf jan.tar.gz access-2025-01-*.log", "tar -czf jan.tar.gz access-*.log",
  "tar czf jan.tar.gz ./access-2025-01-*.log",
  ignore=["./work/jan.tar.gz"],
  conds=["""[[ "$(tar -tzf jan.tar.gz | sed 's|^\\./||' | LC_ALL=C sort)" == "access-2025-01-01.log\naccess-2025-01-15.log\naccess-2025-01-31.log" ]]"""],
  kind="changes")

# 50
s = F("a.sh", "b.sh", "c.sh.txt", "d.bash", "sh.txt", "lib/e.sh")
C("extension-words", "make the shell scripts in this folder executable (the .sh files)", s,
  "chmod +x *.sh", "chmod +x *", "chmod a+x ./*.sh",
  pre="chmod 644 ./*.* lib/e.sh",
  conds=["[[ -x a.sh && -x b.sh ]]", "[[ ! -x c.sh.txt && ! -x d.bash && ! -x sh.txt && ! -x lib/e.sh ]]"],
  kind="changes")
