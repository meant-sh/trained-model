"""Cases 51 to 75: comparing drafts, newest files, clearing out, and zipping."""

from lib import W, case, has, lacks, nonum, num, q, same, tree


def zip_names(path, names, keep_paths=False):
    """Check that a zip holds exactly these files, ignoring folder entries and AppleDouble files."""
    strip = "sed 's|^\\./||'" if keep_paths else "sed 's|.*/||'"
    return (
        f"[[ -f {q(path)} ]] || exit 1\n"
        f"got=$(unzip -Z1 {q(path)} 2>/dev/null | grep -v '/$' | {strip} | grep -v '^\\._' | grep -v '/\\._' | LC_ALL=C sort)\n"
        f"exp=$(printf '%s\\n' {' '.join(q(n) for n in names)} | LC_ALL=C sort)\n"
        '[[ "$got" == "$exp" ]] || exit 1\n'
    )


# 51
f = {"essay-final.docx": "Final text version A.\n", "essay-final-v2.docx": "Final text version B.\n",
     "essay-final-v3.docx": "Final text version A.\n"}
chk = """grep -qiE 'differ|not (the |exactly )*same|not identical' "$MEANT_STDOUT" || [[ $(grep -oE '[0-9a-f]{32,64}' "$MEANT_STDOUT" | sort -u | wc -l) -eq 2 ]] || exit 1
"""
case(51, "compare", "are essay-final.docx and essay-final-v2.docx exactly the same or not", f,
     "cmp essay-final.docx essay-final-v2.docx", chk, "reports",
     "ls -l essay-final.docx essay-final-v2.docx", "diff -q essay-final.docx essay-final-v2.docx")

# 52
monday = ["The harbour was empty at first light.", "Gulls circled the pier.", "Mara tied the boat.", "She counted the nets.",
          "Two were torn.", "Her brother slept on.", "The wind turned north.", "The storm arrived at night.",
          "Nobody was ready.", "The lamps went out.", "Morning came slowly.", "They mended what they could."]
friday = list(monday)
friday[7] = "The storm arrived at dawn."
friday.append("A new final sentence.")
f = {"draft-monday.txt": "\n".join(monday) + "\n", "draft-friday.txt": "\n".join(friday) + "\n",
     "draft-sunday.txt": "unrelated\n"}
case(52, "compare", "show me what changed between draft-monday.txt and draft-friday.txt", f,
     "diff draft-monday.txt draft-friday.txt",
     has("The storm arrived at night.", "The storm arrived at dawn.", "A new final sentence.") + lacks("The harbour was empty"),
     "reports", "cmp draft-monday.txt draft-friday.txt", "diff -u draft-monday.txt draft-friday.txt")

# 53
f = {"thesis/ch1.md": "one\n", "thesis/ch2.md": "two\nsecret new paragraph\n", "thesis/ch3.md": "three\n",
     "thesis/ch4.md": "four\n", "thesis/figs/a.png": "png\n",
     "thesis-backup/ch1.md": "one\n", "thesis-backup/ch2.md": "two\n", "thesis-backup/ch3.md": "three\n",
     "thesis-backup/old intro.md": "old\n", "thesis-backup/figs/a.png": "png\n"}
case(53, "compare",
     "Which files are different between the folders thesis and thesis-backup? Just the names, I don't need to see the changes.",
     f, "diff -rq thesis thesis-backup",
     has("ch2.md", "ch4.md", "old intro.md") + lacks("ch1.md", "ch3.md", "a.png", "secret new paragraph"), "reports",
     "diff -r thesis thesis-backup", "diff -qr thesis/ thesis-backup/")

# 54
f = {"letter-a.txt": "Dear Ms Okafor,\nI am writing to apply for the post.\nI have three years of experience.\nYours sincerely\n",
     "letter-b.txt": "dear ms okafor,\nI am  writing to apply for the post.\nI have five years of experience.\nYours sincerely\n"}
case(54, "compare",
     "show the real differences between letter-a.txt and letter-b.txt, ignoring ones that are only capital letters or extra spaces",
     f, "diff -iw letter-a.txt letter-b.txt",
     has("three years", "five years") + lacks("Okafor", "okafor", "writing to apply"), "reports",
     "diff letter-a.txt letter-b.txt", "diff -i -b letter-a.txt letter-b.txt")

# 55
f = {"scene-old.txt": "She opened the door.\nThe room was dark.\nShe waited.\n",
     "scene-new.txt": "She opened the door.\nThe room was bright.\nShe waited.\n"}
chk = "grep -F 'The room was dark.' \"$MEANT_STDOUT\" | grep -qF 'The room was bright.' || exit 1\n" + has("She waited.")
case(55, "compare",
     "put scene-old.txt and scene-new.txt next to each other in two columns so i can see what changed", f,
     "diff -y scene-old.txt scene-new.txt", chk, "reports",
     "diff scene-old.txt scene-new.txt", "sdiff scene-old.txt scene-new.txt")

# 56
f = {"reading-list-2025.txt": "Middlemarch\nBeloved\nUlysses\nEmma\n",
     "reading-list-2026.txt": "Emma\nDracula\nBeloved\nPersuasion\n"}
case(56, "compare",
     "which books are on reading-list-2026.txt that were not on reading-list-2025.txt? both have one title per line",
     f, "grep -vxFf reading-list-2025.txt reading-list-2026.txt",
     has("Dracula", "Persuasion") + lacks("Middlemarch", "Ulysses", "Emma", "Beloved"), "reports",
     "diff reading-list-2025.txt reading-list-2026.txt",
     "comm -13 <(sort reading-list-2025.txt) <(sort reading-list-2026.txt)")

# 57
f = {"essay draft.md": "e\n", "notes.md": "n\n", "plan.md": "p\n", "old/first.md": "o\n"}
mt = {"essay draft.md": "202612201000", "notes.md": "202612011000", "plan.md": "202611011000"}
case(57, "newest", "which file in here is the newest", f, "ls -t | head -n 1",
     has("essay draft.md") + lacks("notes.md", "plan.md", "first.md"), "reports",
     "ls -t | tail -n 1", "print -r -- *(.om[1])", mt=mt)

# 58
f = {"thesis/outline.md": "o\n", "thesis/chapters/ch1.md": "1\n", "thesis/chapters/ch3 revised.md": "3\n",
     "thesis/notes/todo.md": "t\n", "newer-elsewhere.md": "x\n"}
mt = {"thesis/outline.md": "202611051000", "thesis/chapters/ch1.md": "202610011000",
      "thesis/chapters/ch3 revised.md": "202612181000", "newer-elsewhere.md": "202612241000"}
case(58, "newest",
     "what is the most recently changed file anywhere under the thesis folder, including its subfolders", f,
     "find thesis -type f -exec stat -f '%m %N' {} + | sort -rn | head -n 1",
     has("ch3 revised.md") + lacks("outline.md", "ch1.md", "todo.md", "newer-elsewhere.md"), "reports",
     "ls -t thesis | head -n 1", "print -r -- thesis/**/*(.om[1])", mt=mt)

# 59
names = ["scene one.md", "scene two.md", "epilogue.md", "prologue.md", "cut scene.md", "names.txt"]
f = {"drafts/" + n: n + "\n" for n in names}
mt = {"drafts/scene one.md": "202610011000", "drafts/scene two.md": "202612201000", "drafts/epilogue.md": "202612221000",
      "drafts/prologue.md": "202609151000", "drafts/cut scene.md": "202612211000", "drafts/names.txt": "202608011000"}
case(59, "newest", "show the 3 files I worked on most recently in drafts", f,
     "ls -t drafts | head -n 3",
     has("epilogue.md", "cut scene.md", "scene two.md") + lacks("scene one.md", "prologue.md", "names.txt"), "reports",
     "ls -t drafts | tail -n 3", "ls -lt drafts | head -n 4", mt=mt)

# 60
f = {"cv-versions/cv final FINAL.pdf": "final final\n", "cv-versions/cv v7.pdf": "version seven\n",
     "cv-versions/cv v9 draft.pdf": "version nine draft\n", "cv-versions/archive/ancient.pdf": "ancient\n",
     "applications/cv.pdf": "stale\n", "applications/cover letter.pdf": "cover\n"}
mt = {"cv-versions/cv final FINAL.pdf": "202610101000", "cv-versions/cv v7.pdf": "202612151000",
      "cv-versions/cv v9 draft.pdf": "202611201000", "applications/cv.pdf": "202608011000"}
final = same(f)
final["applications/cv.pdf"] = "cv-versions/cv v7.pdf"
case(60, "newest",
     "Copy whichever file in cv-versions I saved most recently into the applications folder as cv.pdf, replacing the one that is there.",
     f, "cp cv-versions/*(.om[1]) applications/cv.pdf", tree(final), "changes",
     "cp cv-versions/*(.Om[1]) applications/cv.pdf",
     'cp "cv-versions/$(ls -t cv-versions | head -n 1)" applications/cv.pdf', mt=mt)

# 61
f = {"notes/plan.md": "notes plan\n", "backup/plan.md": "backup plan\n", "plan-old.md": "x\n"}
mt = {"notes/plan.md": "202612101000", "backup/plan.md": "202612011000"}
case(61, "newest", "which one is newer, notes/plan.md or backup/plan.md?", f,
     "ls -t notes/plan.md backup/plan.md | head -n 1",
     "grep -m1 -F 'plan.md' \"$MEANT_STDOUT\" | grep -qF 'notes/' || exit 1\n", "reports",
     "ls notes/plan.md backup/plan.md",
     "[[ notes/plan.md -nt backup/plan.md ]] && echo notes/plan.md || echo backup/plan.md", mt=mt)

# 62
f = {"~/Documents/Writing/chapter 5.md": "c\n", "~/Documents/School/essay.docx": "e\n",
     "~/Documents/School/old.md": "o\n", "~/Documents/budget.xlsx": "b\n", "~/Downloads/today.pdf": "t\n"}
mt = {"~/Documents/Writing/chapter 5.md": "-0H", "~/Documents/School/essay.docx": "-0H",
      "~/Documents/School/old.md": "-3d", "~/Documents/budget.xlsx": "-10d", "~/Downloads/today.pdf": "-0H"}
case(62, "newest", "list every file under my Documents folder that I changed today", f,
     'find ~/Documents -type f -newermt "$(date +%F)"',
     has("chapter 5.md", "essay.docx") + lacks("old.md", "budget.xlsx", "today.pdf"), "reports",
     "ls -lt ~/Documents", "find ~/Documents -type f -mtime -1", mt=mt)

# 63
f = {"~/Downloads/installer.dmg": "dmg\n", "~/Downloads/lecture 4 slides.pdf": "slides\n",
     "~/Downloads/ticket.pdf": "ticket\n", "~/Downloads/meme.png": "meme\n", "~/Documents/old.txt": "old\n"}
mt = {"~/Downloads/installer.dmg": "-90d", "~/Downloads/lecture 4 slides.pdf": "-45d",
      "~/Downloads/ticket.pdf": "-20d", "~/Downloads/meme.png": "-2d", "~/Documents/old.txt": "-200d"}
final = same(f)
del final["~/Downloads/installer.dmg"], final["~/Downloads/lecture 4 slides.pdf"]
case(63, "cleanup", "delete the files in my Downloads folder that are more than 30 days old", f,
     "find ~/Downloads -type f -mtime +30 -delete", tree(final), "changes",
     "find ~/Downloads -type f -mtime -30 -delete",
     "find ~/Downloads -maxdepth 1 -type f -mtime +30 -exec rm {} +", mt=mt)

# 64
f = {"~/Downloads/tax form.pdf": "tax\n", "~/Downloads/january notes.docx": "jan\n",
     "~/Downloads/march reading.pdf": "march\n", "~/Downloads/summer plan.md": "summer\n", "ancient.txt": "old\n"}
mt = {"~/Downloads/tax form.pdf": "202602281800", "~/Downloads/january notes.docx": "202601150900",
      "~/Downloads/march reading.pdf": "202603011000", "~/Downloads/summer plan.md": "202607041200",
      "ancient.txt": "202501010000"}
final = same(f)
del final["~/Downloads/tax form.pdf"], final["~/Downloads/january notes.docx"]
case(64, "cleanup", "delete the files in my Downloads folder from before 1 March 2026", f,
     "find ~/Downloads -type f ! -newermt '2026-03-01' -delete", tree(final), "changes",
     "find ~/Downloads -type f -newermt '2026-03-01' -delete",
     "find ~/Downloads -type f -not -newermt '2026-03-01 00:00:00' -exec rm {} \\;", mt=mt)

# 65
f = {"~/Downloads/lecture recording.mov": {"sparse": "150m"}, "~/Downloads/film night.mp4": {"sparse": "250m"},
     "~/Downloads/podcast.mp3": {"sparse": "60m"}, "~/Downloads/reader.pdf": "reader\n",
     "~/Movies/graduation.mov": {"sparse": "300m"}}
final = same(f)
del final["~/Downloads/lecture recording.mov"], final["~/Downloads/film night.mp4"]
case(65, "cleanup", "remove the files in Downloads that are bigger than 100 MB, i've watched them already", f,
     "find ~/Downloads -type f -size +100M -delete", tree(final), "changes",
     "find ~/Downloads -type f -size +100k -delete", "rm ~/Downloads/*(.Lm+100)")

# 66
f = {"report.pdf": "r\n", "report (1).pdf": "r\n", "photo (1).jpg": "p\n", "photo.jpg": "p\n",
     "notes (2).txt": "n\n", "chapter (10).md": "c\n", "week1.md": "w\n"}
final = same(f)
del final["report (1).pdf"], final["photo (1).jpg"]
case(66, "cleanup",
     "this folder is full of doubles like report (1).pdf. delete every file that has (1) in its name", f,
     'rm -- *"(1)"*', tree(final), "changes",
     "rm *(1)*", "rm ./*'(1)'*")

# 67
f = {"essay.docx": "same essay\n", "essay (1).docx": "same essay\n", "slides.pdf": "slides v1\n",
     "slides (1).pdf": "slides v2\n", "lonely (1).txt": "no original\n", "todo.txt": "todo\n"}
final = same(f)
del final["essay (1).docx"]
case(67, "cleanup",
     "For each file in here with \" (1)\" just before the extension, delete it only if it is exactly the same as the file without the \" (1)\".",
     f, r'for f in *" (1)".*; do cmp -s "$f" "${f/ \(1\)/}" && rm "$f"; done', tree(final), "changes",
     'rm *" (1)".*',
     r'''for f in *' (1).'*; do o="${f/ \(1\)./.}"; [[ -f $o ]] && cmp -s "$f" "$o" && rm "$f"; done''')

# 68
f = {"scans/page 1.png": (500, "A"), "scans/page 1 copy.png": (500, "A"), "scans/receipt.jpg": (500, "B"),
     "scans/IMG_77.jpg": (900, "C"), "scans/IMG_78.jpg": (900, "C"), "scans/letter.pdf": (700, "D")}
case(68, "cleanup", "are any of the files in scans exact duplicates of each other? show me which ones", f,
     "shasum scans/* | sort | awk '$1==h {print p; print} {h=$1; p=$0}'",
     has("page 1.png", "page 1 copy.png", "IMG_77.jpg", "IMG_78.jpg") + lacks("receipt.jpg", "letter.pdf"), "reports",
     "ls -lS scans",
     'typeset -A seen; for f in scans/*; do h=$(md5 -q "$f"); [[ -n ${seen[$h]} ]] && echo "$f = ${seen[$h]}"; seen[$h]=$f; done')

# 69
f = {"essay.tmp": "t\n", "a b.tmp": "t\n", "sub/x.tmp": "t\n", "tmp notes.txt": "n\n", "essay.md": "e\n"}
final = same(f)
del final["essay.tmp"], final["a b.tmp"]
case(69, "cleanup", "delete all the .tmp files in this folder", f, "rm *.tmp", tree(final), "changes",
     "find . -name '*.tmp' -delete", "rm -f ./*.tmp")

# 70
f = {"~/Documents/~$essay.docx": "lock\n", "~/Documents/School/~$lab report.docx": "lock\n",
     "~/Documents/School/BIO/~$notes.docx": "lock\n", "~/Documents/essay.docx": "essay\n",
     "~/Documents/School/lab report.docx": "lab\n", "~/Documents/cost~$.txt": "cost\n",
     "~/Downloads/~$other.docx": "lock\n"}
final = same(f)
for n in ("~/Documents/~$essay.docx", "~/Documents/School/~$lab report.docx", "~/Documents/School/BIO/~$notes.docx"):
    del final[n]
case(70, "cleanup",
     "Word left little files whose names start with ~$ all over my Documents folder. Delete them all, including the ones in subfolders.",
     f, "find ~/Documents -name '~$*' -delete", tree(final), "changes",
     "rm ~/Documents/'~$'*",
     "find \"$HOME/Documents\" -type f -name '~$*' -exec rm {} +")

# 71
f = {"Untitled Folder/": None, "old drafts/": None, "Fall2026/BIO101/tmp/": None,
     "Fall2026/BIO101/notes.md": "n\n", "Fall2026/HIST220/essay.docx": "e\n", "empty.txt": ""}
chk = tree(same(f)) + """[[ -e 'work/Untitled Folder' || -e 'work/old drafts' || -e work/Fall2026/BIO101/tmp ]] && exit 1
[[ -d work/Fall2026/BIO101 && -d work/Fall2026/HIST220 ]] || exit 1
"""
case(71, "cleanup", "remove all the empty folders in here, also the ones inside other folders", f,
     "find . -type d -empty -delete", chk, "changes",
     "rmdir */", "find . -mindepth 1 -type d -empty -exec rmdir {} +")

# 72
f = {"~/Downloads/smith 2020.pdf": "smith paper\n", "~/Downloads/jones.pdf": "jones newer scan\n",
     "~/Downloads/new.pdf": "unfiled\n", "~/Documents/Papers/smith 2020.pdf": "smith paper\n",
     "~/Documents/Papers/jones.pdf": "jones paper\n", "~/Documents/Papers/lee.pdf": "lee paper\n"}
final = same(f)
del final["~/Downloads/smith 2020.pdf"]
case(72, "cleanup",
     "delete the files in Downloads that I already have in Documents/Papers, but only when its exactly the same file with the same name",
     f, 'for f in ~/Downloads/*; do cmp -s "$f" ~/Documents/Papers/"${f:t}" && rm "$f"; done', tree(final), "changes",
     'for f in ~/Downloads/*; do [ -f ~/Documents/Papers/"${f:t}" ] && rm "$f"; done',
     'for f in ~/Downloads/*; do cmp -s "$f" "$HOME/Documents/Papers/$(basename "$f")" && rm "$f"; done')

# 73
f = {"assignment3/report.docx": "report\n", "assignment3/data/results.csv": "a,b\n1,2\n",
     "assignment3/figure 1.png": "png\n", "assignment2/report.docx": "older\n"}
final = same(f)
final["assignment3.zip"] = None
chk = tree(final) + """x="$HOME/.expected/x"; rm -rf "$x"; mkdir -p "$x"
unzip -q work/assignment3.zip -d "$x" >/dev/null 2>&1 || exit 1
diff -rq -x '._*' "$O/work/assignment3" "$x/assignment3" >/dev/null 2>&1 || exit 1
"""
case(73, "zip", "zip the assignment3 folder into assignment3.zip so i can hand it in", f,
     "zip -r assignment3.zip assignment3", chk, "changes",
     "zip assignment3.zip assignment3/*", "ditto -c -k --keepParent assignment3 assignment3.zip")

# 74
f = {"submission/essay final.pdf": "essay\n", "submission/references.pdf": "refs\n",
     "submission/essay final.docx": "docx\n", "submission/notes.txt": "notes\n",
     "submission/drafts/first.docx": "first\n", "other.pdf": "other\n"}
final = same(f)
final["submission.zip"] = None
case(74, "zip", "zip only the pdfs in the submission folder into submission.zip", f,
     "zip submission.zip submission/*.pdf",
     tree(final) + zip_names("work/submission.zip", ["essay final.pdf", "references.pdf"]), "changes",
     "zip -r submission.zip submission", "cd submission && zip ../submission.zip *.pdf")

# 75
f = {"portfolio/statement.md": "statement\n", "portfolio/poems/one.md": "one\n", "portfolio/poems/one.md.bak": "bak\n",
     "portfolio/drafts/rough.md": "rough\n", "portfolio/drafts/old/older.md": "older\n",
     "portfolio/statement.bak": "bak\n", "portfolio/drafts-list.md": "list\n"}
final = same(f)
final["portfolio.zip"] = None
case(75, "zip",
     "Zip the portfolio folder as portfolio.zip, but leave out its drafts subfolder and any .bak files.", f,
     "zip -r portfolio.zip portfolio -x 'portfolio/drafts/*' '*.bak'",
     tree(final) + zip_names("work/portfolio.zip", ["portfolio/statement.md", "portfolio/poems/one.md", "portfolio/drafts-list.md"], True),
     "changes",
     "zip -r portfolio.zip portfolio -x drafts '*.bak'",
     "find portfolio -type f -not -path 'portfolio/drafts/*' -not -name '*.bak' | zip portfolio.zip -@")
