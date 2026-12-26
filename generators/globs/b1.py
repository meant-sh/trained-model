"""Batch 1: single files and folders with awkward names, in every kind of verb."""

from lib import C, F, GIT, commit, copied, dup, gone, into, listing, ren, staged

CAT = "odd-names"

# 1
s = {"meeting notes.txt": "Agenda: budget review\n", "meeting": "WRONG meeting\n", "notes.txt": "WRONG notes\n",
     "meeting notes old.txt": "WRONG old\n"}
C(CAT, "show me what's in meeting notes.txt", s,
  'cat "meeting notes.txt"', "cat meeting notes.txt", "cat meeting\\ notes.txt",
  has=["Agenda: budget review"], hasnt=["WRONG"])

# 2
s = F("report (final).pdf", "report (draft).pdf", "report.pdf", "final.pdf")
C(CAT, "delete report (final).pdf", s,
  'rm "report (final).pdf"', "rm report*.pdf", "rm 'report (final).pdf'",
  expect=gone(s, "report (final).pdf"))

# 3
s = F("Sam's resume.docx", "Sams resume.docx", "sent/old.docx")
C(CAT, "Copy Sam's resume.docx into the sent folder please", s,
  '''cp "Sam's resume.docx" sent/''', "cp Sam*resume.docx sent/", "cp Sam\\'s\\ resume.docx sent",
  expect=copied(s, "sent", "Sam's resume.docx"))

# 4
s = F("Q&A.md", "Q.md", "A.md", "docs/index.md")
C(CAT, "put Q&A.md in docs", s,
  "mv 'Q&A.md' docs/", "mv Q&A.md docs/", 'mv "Q&A.md" docs',
  expect=into(s, "docs", "Q&A.md"))

# 5
s = F("-old.log", "old.log", "-old.log.1")
C(CAT, "remove the file -old.log (yes, the name starts with a dash)", s,
  "rm -- -old.log", "rm -old.log", "rm ./-old.log",
  expect=gone(s, "-old.log"))

# 6
s = {"#todo.txt": "call the plumber\n", "todo.txt": "WRONG list\n"}
C(CAT, "print #todo.txt", s,
  "cat '#todo.txt'", "cat #todo.txt", 'cat "#todo.txt"',
  has=["call the plumber"], hasnt=["WRONG"])

# 7
s = F("data[1].csv", "data1.csv", "data[2].csv")
C(CAT, "rename data[1].csv to data-old.csv", s,
  "mv 'data[1].csv' data-old.csv", "mv data[1].csv data-old.csv", "mv data\\[1\\].csv data-old.csv",
  expect=ren(s, "data[1].csv", "data-old.csv"))

# 8
s = F("invoice_$500.pdf", "invoice_00.pdf", "invoice_500.pdf")
C(CAT, "make invoice_$500.pdf read-only for everyone", s,
  "chmod 444 'invoice_$500.pdf'", 'chmod 444 "invoice_$500.pdf"', "chmod a-w invoice_\\$500.pdf",
  pre="chmod 644 ./*.pdf",
  conds=["[[ ! -w 'invoice_$500.pdf' && -r 'invoice_$500.pdf' ]]", "[[ -w invoice_00.pdf && -w invoice_500.pdf ]]"],
  kind="changes")

# 9
s = F("Photos (2024)/beach.jpg", "Photos (2024)/sub/hill.jpg", "Photos (2023)/snow.jpg", "Photos/x.jpg")
C(CAT, "zip the Photos (2024) folder into photos.zip", s,
  'zip -r photos.zip "Photos (2024)"', "zip -r photos.zip Photos*", "zip -rq photos.zip 'Photos (2024)'",
  ignore=["./work/photos.zip"],
  conds=listing("unzip -Z1 photos.zip", ["Photos (2024)/beach.jpg", "Photos (2024)/sub/hill.jpg"],
                ["2023", "Photos/x.jpg"]),
  kind="changes")

# 10
s = {"error log (old).txt": "12:01 timeout on db\n12:02 all fine\n12:05 timeout on cache\n",
     "error log.txt": "99:99 timeout NEWFILE\n", "error": "timeout WRONGFILE\n"}
C(CAT, "which lines in error log (old).txt mention timeout?", s,
  'grep timeout "error log (old).txt"', "grep timeout error*", "grep -n 'timeout' 'error log (old).txt'",
  has=["12:01 timeout on db", "12:05 timeout on cache"], hasnt=["12:02", "NEWFILE", "WRONGFILE"])

# 11
s = F("tracked.txt")
later = F("my file.txt", "my", "file.txt")
C(CAT, "git add my file.txt", s,
  'git add "my file.txt"', "git add my file.txt", "git add -- 'my file.txt'",
  pre=f"{GIT} && git add tracked.txt && {commit('initial', 1)}", later=later,
  conds=[staged("my file.txt")], kind="changes")

# 12
s = F("run tests.sh", "run", "tests.sh")
C(CAT, "make run tests.sh executable", s,
  'chmod +x "run tests.sh"', "chmod +x run tests.sh", "chmod u+x 'run tests.sh'",
  pre="chmod 644 ./*",
  conds=['[[ -x "run tests.sh" ]]', "[[ ! -x run && ! -x tests.sh ]]"], kind="changes")

# 13
s = F("Tom & Jerry.mp4", "Tom.mp4", "Jerry.mp4")
C(CAT, "rename Tom & Jerry.mp4 -> tom-and-jerry.mp4", s,
  'mv "Tom & Jerry.mp4" tom-and-jerry.mp4', "mv Tom.mp4 tom-and-jerry.mp4", "mv Tom\\ \\&\\ Jerry.mp4 tom-and-jerry.mp4",
  expect=ren(s, "Tom & Jerry.mp4", "tom-and-jerry.mp4"))

# 14
s = F("-template.txt", "template.txt")
C(CAT, "copy -template.txt to new.txt. the leading dash is part of the name", s,
  "cp -- -template.txt new.txt", "cp template.txt new.txt", "cp ./-template.txt new.txt",
  expect=dup(s, "-template.txt", "new.txt"))

# 15
s = F("what?.txt", "what1.txt", "whats.txt")
C(CAT, "there's a file literally called what?.txt, delete just that one", s,
  "rm 'what?.txt'", "rm what?.txt", "rm what\\?.txt",
  expect=gone(s, "what?.txt"))

# 16
s = F("notes #3.txt", "notes #2.txt", "notes", "archive/a.txt")
C(CAT, "move notes #3.txt to archive/", s,
  'mv "notes #3.txt" archive/', "mv notes*.txt archive/", "mv 'notes #3.txt' archive",
  expect=into(s, "archive", "notes #3.txt"))

# 17
s = {"my list.txt": "a\nb\nc\nd\ne\nf\ng\n", "my": "x\n", "list.txt": "x\ny\n"}
C(CAT, "how many lines does my list.txt have", s,
  'wc -l "my list.txt"', "wc -l my list.txt", "wc -l < 'my list.txt'",
  conds=["""grep -Eq '(^|[^0-9])7($|[^0-9])' "$MEANT_STDOUT" """, """! grep -Eq '(^|[^0-9])[123]($|[^0-9])' "$MEANT_STDOUT" """],
  kind="reports")

# 18
s = F("Client Files (Smith & Co)/contract.pdf", "Client Files (Smith & Co)/notes/call.txt", "Client Files (Jones)/bid.pdf")
C(CAT, "Could you make a tarball called clients.tar.gz of the folder Client Files (Smith & Co)?", s,
  'tar -czf clients.tar.gz "Client Files (Smith & Co)"', "tar -czf clients.tar.gz Client*",
  "tar czf clients.tar.gz 'Client Files (Smith & Co)'",
  ignore=["./work/clients.tar.gz"],
  conds=listing("tar -tzf clients.tar.gz", ["Client Files (Smith & Co)/contract.pdf", "Client Files (Smith & Co)/notes/call.txt"],
                ["Jones"]),
  kind="changes")

# 19
s = {"plan v1.txt": "scope: api\nship friday\n", "plan v2.txt": "scope: api\nship monday\n", "plan": "x\n", "v1.txt": "y\n"}
C(CAT, "what changed between plan v1.txt and plan v2.txt", s,
  'diff "plan v1.txt" "plan v2.txt"', "diff plan v1.txt plan v2.txt", "diff -u 'plan v1.txt' 'plan v2.txt'",
  has=["ship friday", "ship monday"])

# 20
s = F("New Folder (2)/a.txt", "New Folder (2)/in/b.txt", "New Folder/c.txt")
C(CAT, "rename the folder New Folder (2) to projects", s,
  'mv "New Folder (2)" projects', "mv New* projects", "mv 'New Folder (2)' projects",
  expect=ren(ren(s, "New Folder (2)/a.txt", "projects/a.txt"), "New Folder (2)/in/b.txt", "projects/in/b.txt"))

# 21
s = F("old name.txt", "name.txt", "other.txt")
C(CAT, "rename old name.txt to new name.txt, do it through git so the rename is staged", s,
  'git mv "old name.txt" "new name.txt"', 'mv "old name.txt" "new name.txt"',
  "mv 'old name.txt' 'new name.txt' && git add -A -- 'old name.txt' 'new name.txt'",
  pre=f"{GIT} && git add . && {commit('initial', 1)}",
  expect=ren(s, "old name.txt", "new name.txt"),
  conds=['[[ "$(git ls-files | LC_ALL=C sort)" == "name.txt\nnew name.txt\nother.txt" ]]'])

# 22
s = F("Tax/keep.txt")
C(CAT, "create a folder named Tax Documents 2025", s,
  'mkdir "Tax Documents 2025"', "mkdir Tax Documents 2025", "mkdir -p 'Tax Documents 2025'",
  conds=['[[ -d "Tax Documents 2025" ]]', "[[ ! -e Documents && ! -e 2025 ]]"], kind="changes")

# 23
s = {"it's done.txt": "task 7 closed\n", "log.txt": "task 6 closed\n", "its done.txt": "WRONG\n"}
C(CAT, "append the contents of it's done.txt to the end of log.txt", s,
  '''cat "it's done.txt" >> log.txt''', '''cat "it's done.txt" > log.txt''', "cat it\\'s\\ done.txt >> log.txt",
  expect={**s, "log.txt": "task 6 closed\ntask 7 closed\n"})

# 24
s = F("budget 2025.xlsx", "budget", "2025.xlsx", "Shared Drive/Finance/old.xlsx", "Shared Drive/budget 2024.xlsx")
C(CAT, "copy budget 2025.xlsx into Shared Drive/Finance", s,
  'cp "budget 2025.xlsx" "Shared Drive/Finance/"', 'cp "budget 2025.xlsx" "Shared Drive/"',
  "cp 'budget 2025.xlsx' 'Shared Drive/Finance'",
  expect=copied(s, "Shared Drive/Finance", "budget 2025.xlsx"))

# 25
s = {"release notes (v2).md": "## v2\n- faster sync\n- dark mode\n", "release notes.md": "## v1\n- WRONG first release\n"}
C(CAT, "First 2 lines of release notes (v2).md?", s,
  'head -n 2 "release notes (v2).md"', "head -n 2 release*.md", "head -2 'release notes (v2).md'",
  has=["## v2", "faster sync"], hasnt=["dark mode", "WRONG"])
