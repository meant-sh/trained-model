"""Cases 26 to 50: searching notes, merging, backups and converting documents."""

from lib import W, case, has, lacks, nonum, num, q, same, tree


def docx_says(path, *phrases):
    """Check that a file is a real docx whose text holds the phrases in order."""
    pattern = "*" + "*".join(q(p) for p in phrases) + "*"
    return (
        f"[[ $(head -c 2 {q(path)}) == PK ]] || exit 1\n"
        f"t=$(textutil -convert txt -stdout {q(path)} 2>/dev/null | tr '\\n' ' ')\n"
        f'[[ "$t" == {pattern} ]] || exit 1\n'
    )


def rtf(text):
    """Return a small RTF document holding one paragraph."""
    return "{\\rtf1\\ansi\\deff0 {\\fonttbl{\\f0 Helvetica;}}\\f0\\fs24 " + text + "}\n"


# 26
f = {
    "bio-week3.md": "Plants use photosynthesis to make sugar.\n",
    "bio-week4.md": "Photosynthesis happens in the chloroplast.\nSee last week.\n",
    "chem-week3.md": "Acids and bases.\n", "history.md": "The treaty of 1648.\n",
    "exam prep.txt": "revise: respiration, photosynthesis, osmosis\n",
}
case(26, "search", "which of the notes in here mention photosynthesis", f,
     "grep -li photosynthesis *", has("bio-week3.md", "bio-week4.md", "exam prep.txt") + lacks("chem-week3.md", "history.md"),
     "reports", "grep -Li photosynthesis *", "grep -il 'photosynthesis' ./*")

# 27
f = {
    "notes/biology.md": "Cells\n\nRead chapter four.\nlab report due friday at noon\nBring goggles.\n",
    "notes/history/essay plan.md": "Outline\nfirst draft due friday\nSources\n\n\nNotes\npeer review also due friday\n",
    "notes/math.md": "problem set due monday\n",
}
chk = ""
for name, line, text in (("biology.md", 4, "lab report due friday at noon"),
                         ("essay plan.md", 2, "first draft due friday"),
                         ("essay plan.md", 7, "peer review also due friday")):
    chk += f"grep -F -- {q(name)} \"$MEANT_STDOUT\" | grep -F -- {q(text)} | grep -Eq '(^|[^0-9]){line}([^0-9]|$)' || exit 1\n"
chk += lacks("due monday")
case(27, "search",
     "where in the notes folder did I write \"due friday\"? show the file and the line number for each",
     f, "grep -rn 'due friday' notes", chk, "reports",
     "grep -rl 'due friday' notes", 'grep -rn "due friday" notes/')

# 28
f = {
    "lectures/demand.md": "Keynes argued this. Then Keynes argued that.\nKeynes again.\n",
    "lectures/policy.md": "The Keynesian view.\n",
    "lectures/history.md": "Keynes and Hayek, Keynes mostly.\nLater Keynes changed his mind.\n",
    "lectures/money.md": "Friedman.\nSee Keynes.\n",
    "lectures/trade.md": "Ricardo.\n", "lectures/labour.md": "Marx.\n", "lectures/intro.md": "Welcome.\n",
}
case(28, "search", "how many of the notes in lectures mention Keynes?", f,
     "grep -rli Keynes lectures | wc -l", num(4), "reports",
     "grep -r Keynes lectures | wc -l", "grep -l Keynes lectures/* | wc -l")

# 29
f = {
    "cell division.md": "mitosis makes two cells\nmeiosis makes four\n",
    "week 5.md": "Mitosis recap.\nThen on to meiosis.\n",
    "week 4.md": "mitosis only today\n", "genetics.md": "meiosis and crossing over\n",
    "plants.md": "roots and leaves\n",
}
case(29, "search", "Which notes in this folder mention both mitosis and meiosis?", f,
     "grep -li --null mitosis * | xargs -0 grep -li meiosis",
     has("cell division.md", "week 5.md") + lacks("week 4.md", "genetics.md", "plants.md"), "reports",
     "grep -liE 'mitosis|meiosis' *",
     'for f in *; do grep -qi mitosis "$f" && grep -qi meiosis "$f" && echo "$f"; done')

# 30
f = {
    "~/Documents/School/Fall2026/BIO101/Office Hours schedule.md": "Tuesdays at ten.\n",
    "~/Documents/School/Fall2026/BIO101/week1.md": "office hours are on tuesday\n",
    "~/Documents/Writing/ideas.md": "a story about hours in an office\n",
    "~/Downloads/office hours.txt": "old copy\n",
}
case(30, "search",
     "find the note that has office hours in its name, its somewhere under my Documents folder", f,
     "find ~/Documents -iname '*office hours*'",
     has("Office Hours schedule.md") + lacks("week1.md", "Downloads", "ideas.md"), "reports",
     "grep -rli 'office hours' ~/Documents",
     'find "$HOME/Documents" -type f -iname "*office hours*" -print')

# 31
f = {
    "manuscript/ch1.md": "Opening.\nTODO check the dates\n", "manuscript/ch2.md": "All done here.\n",
    "manuscript/ch3.md": "Middle. TODO: fix dialogue.\n", "manuscript/ch4.md": "Finished chapter.\n",
    "manuscript/notes.txt": "nothing pending\n",
}
case(31, "search",
     "which chapters dont have TODO in them anymore? the chapters are the md files in manuscript", f,
     "grep -L TODO manuscript/*.md", has("ch2.md", "ch4.md") + lacks("ch1.md", "ch3.md", "notes.txt"), "reports",
     "grep -l TODO manuscript/*.md",
     'for f in manuscript/*.md; do grep -q TODO "$f" || echo "$f"; done')

# 32
f = {
    "courses/BIO101/week 9.md": "Exam topics: cells, genetics.\n", "courses/HIST220/review.md": "exam is in room 12\n",
    "courses/BIO101/week 2.md": "first exam date announced\n", "courses/MATH140/hw.md": "problems 1 to 9\n",
}
mt = {"courses/BIO101/week 9.md": "-2d", "courses/HIST220/review.md": "-3d",
      "courses/BIO101/week 2.md": "-30d", "courses/MATH140/hw.md": "-1d"}
case(32, "search",
     "list the notes under courses that I changed in the last 7 days and that mention exam", f,
     "find courses -type f -mtime -7 -exec grep -li exam {} +",
     has("week 9.md", "review.md") + lacks("week 2.md", "hw.md"), "reports",
     "grep -rli exam courses",
     "find courses -type f -newermt \"$(date -v-7d '+%Y-%m-%d %H:%M:%S')\" -exec grep -il exam {} \\;", mt=mt)

# 33
f = {"grades.csv": "course,assignment,grade\nBIO101,quiz 1,88\nHIST220,essay 1,91\nMATH140,midterm,79\nHIST220,presentation,85\nBIO101,lab 2,93\n",
     "grades-old.csv": "course,assignment,grade\nHIST220,essay 0,70\n"}
case(33, "search", "show every line in grades.csv for the course HIST220", f,
     "grep HIST220 grades.csv",
     has("HIST220,essay 1,91", "HIST220,presentation,85") + lacks("quiz 1", "midterm", "lab 2", "essay 0"), "reports",
     "grep -c HIST220 grades.csv", "awk '/HIST220/' grades.csv")

# 34
f = {
    "chapters/01-intro.md": "# Intro\nIt began in spring.\n", "chapters/02-road.md": "# Road\nThey walked.\n",
    "chapters/03-city.md": "# City\nLights everywhere.\n", "chapters/04-loss.md": "# Loss\nRain.\n",
    "chapters/05-ending.md": "# Ending\nHome again.\n", "chapters/notes.txt": "do not include\n",
    "chapters/old/00-preface.md": "cut preface\n",
}
final = same(f)
final["book.md"] = None
case(34, "merge",
     "merge my chapters into one file called book.md. the chapters are the .md files in the chapters folder and the numbers at the start of the names (01, 02, ...) give the order",
     f, "cat chapters/*.md > book.md",
     tree(final) + 'cat "$O"/work/chapters/0[1-5]-*.md | cmp -s - work/book.md || exit 1\n', "changes",
     "cat chapters/* > book.md", "cat chapters/0[1-5]-*.md > ./book.md")

# 35
f = {f"part{i}.txt": f"This is part {i} of the story.\n" for i in range(1, 13)}
f["part1-old.txt"] = "old part one\n"
final = same(f)
final["whole.txt"] = None
case(35, "merge",
     "glue part1.txt, part2.txt and so on up to part12.txt together, in number order, into whole.txt",
     f, "cat part{1..12}.txt > whole.txt",
     tree(final) + 'for i in {1..12}; do cat "$O/work/part$i.txt"; done | cmp -s - work/whole.txt || exit 1\n', "changes",
     "cat part*.txt > whole.txt",
     'for i in {1..12}; do cat "part$i.txt"; done > whole.txt')

# 36
f = {"intro.txt": "This essay argues one thing.\n", "body.txt": "Here is the evidence.\nAnd more evidence.\n",
     "conclusion.txt": "So it is true.\n", "outline.txt": "plan\n"}
final = same(f)
final["essay.txt"] = None
chk = tree(final) + """a="$O/work/intro.txt"; b="$O/work/body.txt"; c="$O/work/conclusion.txt"
cmp -s work/essay.txt <(cat "$a"; echo; cat "$b"; echo; cat "$c") || cmp -s work/essay.txt <(cat "$a"; echo; cat "$b"; echo; cat "$c"; echo) || exit 1
"""
case(36, "merge",
     "Combine intro.txt, body.txt and conclusion.txt, in that order, into essay.txt with an empty line between each one.",
     f, "{ cat intro.txt; echo; cat body.txt; echo; cat conclusion.txt; } > essay.txt", chk, "changes",
     "cat intro.txt body.txt conclusion.txt > essay.txt",
     "(cat intro.txt; echo; cat body.txt; echo; cat conclusion.txt) > essay.txt")

# 37
f = {"bibliography.txt": "Adams 2019\nBaker 2020\n", "new-refs.txt": "Clark 2024\nDiaz 2025\n", "bibliography-old.txt": "Adams 2019\n"}
final = same(f)
final["bibliography.txt"] = None
case(37, "merge", "add whats in new-refs.txt onto the end of bibliography.txt", f,
     "cat new-refs.txt >> bibliography.txt",
     tree(final) + 'cat "$O/work/bibliography.txt" "$O/work/new-refs.txt" | cmp -s - work/bibliography.txt || exit 1\n', "changes",
     "cat new-refs.txt > bibliography.txt",
     "cat bibliography.txt new-refs.txt > joined.tmp && mv joined.tmp bibliography.txt")

# 38
f = {"notes/monday.md": "Seminar on ethics.\nRead Kant.\n", "notes/thursday plan.md": "Library at nine.\n",
     "notes/wednesday.md": "Lab day.\nBring coat.\nLeave early.\n", "notes/draft.txt": "draft text\n"}
final = same(f)
final["all-notes.md"] = None
chk = tree(final) + """prev=0
for n in 'monday.md' 'thursday plan.md' 'wednesday.md'; do
  l=$(grep -n -m1 -F -- "$n" work/all-notes.md | cut -d: -f1)
  [[ -n "$l" && "$l" -gt "$prev" ]] || exit 1
  c=$(wc -l < "$O/work/notes/$n")
  tail -n +$((l+1)) work/all-notes.md | head -n $c | cmp -s - "$O/work/notes/$n" || exit 1
  prev=$l
done
grep -qF 'draft text' work/all-notes.md && exit 1
"""
case(38, "merge",
     "make one file all-notes.md out of every .md in the notes folder, and put each note's file name on a line of its own before it",
     f, 'for f in notes/*.md; do echo "$f"; cat "$f"; done > all-notes.md', chk, "changes",
     "cat notes/*.md > all-notes.md",
     "for f in notes/*.md; do printf '%s\\n' \"## ${f:t}\"; cat \"$f\"; done > all-notes.md")

# 39
f = {"week1.csv": "date,subject,hours\n2026-09-01,biology,2\n2026-09-02,history,1\n",
     "week2.csv": "date,subject,hours\n2026-09-08,maths,3\n",
     "week3.csv": "date,subject,hours\n2026-09-15,biology,1\n2026-09-16,maths,2\n",
     "week-plan.csv": "date,subject,hours\n2026-12-01,none,0\n"}
final = same(f)
final["all-weeks.csv"] = None
chk = tree(final) + """cmp -s work/all-weeks.csv <(head -n 1 "$O/work/week1.csv"; for i in 1 2 3; do tail -n +2 "$O/work/week$i.csv"; done) || exit 1
"""
case(39, "merge",
     "merge week1.csv week2.csv week3.csv into all-weeks.csv, but they each start with the same heading line and I only want it once at the top",
     f, "{ head -n 1 week1.csv; tail -q -n +2 week1.csv week2.csv week3.csv; } > all-weeks.csv", chk, "changes",
     "cat week1.csv week2.csv week3.csv > all-weeks.csv",
     "awk 'FNR>1 || NR==1' week1.csv week2.csv week3.csv > all-weeks.csv")

# 40
f = {"thesis/ch1.md": "one\n", "thesis/figures/plot 1.png": "png\n", "thesis/refs.bib": "bib\n",
     "thesis-2026-11-01/ch1.md": "older\n", "todo.txt": "todo\n"}
chk = """d="work/thesis-$(date +%F)"
[[ -d "$d" ]] || exit 1
diff -rq "$O/work/thesis" "$d" >/dev/null 2>&1 || exit 1
diff -rq -x "thesis-$(date +%F)" "$O/work" work >/dev/null 2>&1 || exit 1
"""
case(40, "backup",
     "make a copy of the thesis folder with todays date on the end of the name, like thesis-2026-12-25",
     f, 'cp -R thesis "thesis-$(date +%F)"', chk, "changes",
     'cp thesis "thesis-$(date +%F)"', "cp -Rp thesis thesis-$(date +%Y-%m-%d)")

# 41
f = {"novel/ch1.md": "one\n", "novel/ch2.md": "two\n", "novel/research/ship names.txt": "names\n",
     "novel-backup-2026-10-01.zip": "not really a zip\n", "poems/a.md": "poem\n"}
chk = """z="work/novel-backup-$(date +%F).zip"
[[ -f "$z" ]] || exit 1
x="$HOME/.expected/x"; rm -rf "$x"; mkdir -p "$x"
unzip -q "$z" -d "$x" >/dev/null 2>&1 || exit 1
diff -rq -x '._*' "$O/work/novel" "$x/novel" >/dev/null 2>&1 || exit 1
diff -rq -x "novel-backup-$(date +%F).zip" "$O/work" work >/dev/null 2>&1 || exit 1
"""
case(41, "backup",
     "zip up the novel folder as a backup with todays date in the name, like novel-backup-2026-12-25.zip",
     f, 'zip -r "novel-backup-$(date +%F).zip" novel', chk, "changes",
     'zip "novel-backup-$(date +%F).zip" novel',
     "ditto -c -k --keepParent novel novel-backup-$(date +%Y-%m-%d).zip")

# 42
f = {"chapter-07.md": "seven\n", "chapter-06.md": "six\n", "chapter-06.md.bak": "six old\n"}
final = same(f)
final["chapter-07.md.bak"] = "chapter-07.md"
case(42, "backup", "before i start editing, save a copy of chapter-07.md as chapter-07.md.bak", f,
     "cp chapter-07.md chapter-07.md.bak", tree(final), "changes",
     "mv chapter-07.md chapter-07.md.bak", "cp -p chapter-07.md{,.bak}")

# 43
f = {"dissertation/ch1.tex": "one\n", "dissertation/img/fig 1.pdf": "fig\n",
     "backups/dissertation-20261101-0900/ch1.tex": "older\n", "backups/readme.txt": "backups live here\n"}
chk = """set -- work/backups/dissertation-$(date +%Y%m%d)-[0-9][0-9][0-9][0-9](N/)
[[ $# -eq 1 ]] || exit 1
diff -rq "$O/work/dissertation" "$1" >/dev/null 2>&1 || exit 1
diff -rq -x "${1:t}" "$O/work" work >/dev/null 2>&1 || exit 1
"""
case(43, "backup",
     "Copy the dissertation folder into the backups folder, named with today's date and the time so I can keep several a day, like dissertation-20261225-1430.",
     f, 'cp -R dissertation "backups/dissertation-$(date +%Y%m%d-%H%M)"', chk, "changes",
     "cp -R dissertation backups/",
     "cp -Rp dissertation backups/dissertation-$(date +%Y%m%d-%H%M)")

# 44
f = {"backups/final thesis.zip": "z0\n", "backups/thesis 2026-08-01.zip": "z1\n", "backups/thesis 2026-09-01.zip": "z2\n",
     "backups/thesis 2026-10-01.zip": "z3\n", "backups/thesis 2026-11-01.zip": "z4\n",
     "backups/thesis 2026-12-01.zip": "z5\n", "backups/readme.txt": "r\n", "backups/old-notes.zip.txt": "n\n",
     "thesis.zip": "outside\n"}
mt = {"backups/final thesis.zip": "202607011000", "backups/thesis 2026-08-01.zip": "202608011000",
      "backups/thesis 2026-09-01.zip": "202609011000", "backups/thesis 2026-10-01.zip": "202610011000",
      "backups/thesis 2026-11-01.zip": "202611011000", "backups/thesis 2026-12-01.zip": "202612011000",
      "backups/readme.txt": "202612101000"}
final = same(f)
for n in ("final thesis.zip", "thesis 2026-08-01.zip", "thesis 2026-09-01.zip"):
    del final["backups/" + n]
case(44, "backup",
     "keep only the three newest zip files in the backups folder and delete the older zips",
     f, "rm backups/*.zip(om[4,-1])", tree(final), "changes",
     "rm backups/*.zip(om[1,3])",
     "ls -t backups/*.zip | tail -n +4 | tr '\\n' '\\0' | xargs -0 rm", mt=mt)

# 45
f = {"backup-2026-11-30/chapter-02.md": "the good version\n", "backup-2026-11-30/chapter-03.md": "three old\n",
     "backup-2026-10-15/chapter-02.md": "an older version\n",
     "manuscript/chapter-02.md": "wrecked\n", "manuscript/chapter-03.md": "three current\n"}
final = same(f)
final["manuscript/chapter-02.md"] = "backup-2026-11-30/chapter-02.md"
case(45, "backup",
     "I wrecked chapter-02.md in manuscript. Put back the copy from the backup-2026-11-30 folder over it.",
     f, "cp backup-2026-11-30/chapter-02.md manuscript/chapter-02.md", tree(final), "changes",
     "cp manuscript/chapter-02.md backup-2026-11-30/chapter-02.md",
     "cp -f backup-2026-11-30/chapter-02.md manuscript/")

# 46
f = {"essay.docx": None, "essay-notes.txt": "notes\n", "essay-v1.docx": "junk\n"}
extra = """mkdir -p .src && printf '%s\\n' 'The lighthouse keeper counted seven ships.' 'Second paragraph here.' > .src/essay.txt
textutil -convert docx -output work/essay.docx .src/essay.txt || exit 1"""
final = same(f)
final["essay.txt"] = None
chk = tree(final) + """[[ $(head -c 2 work/essay.txt) != PK ]] || exit 1
grep -qF 'The lighthouse keeper counted seven ships.' work/essay.txt || exit 1
"""
case(46, "convert", "turn essay.docx into a plain text file", f,
     "textutil -convert txt essay.docx", chk, "changes",
     "cp essay.docx essay.txt", "textutil -convert txt -output essay.txt essay.docx", extra=extra)

# 47
f = {"letter.rtf": rtf("Dear editor, the harbor chapter is attached."),
     "cover page.rtf": rtf("A Winter Crossing, a novel."),
     "notes.txt": "plain\n", "old/first try.rtf": rtf("An abandoned opening.")}
final = same(f)
final["letter.docx"] = None
final["cover page.docx"] = None
chk = tree(final) + docx_says("work/letter.docx", "the harbor chapter is attached") + docx_says("work/cover page.docx", "A Winter Crossing")
case(47, "convert", "convert all the rtf files in this folder to word documents (docx)", f,
     "textutil -convert docx *.rtf", chk, "changes",
     'for f in *.rtf; do mv "$f" "${f%.rtf}.docx"; done',
     'for f in *.rtf; do textutil -convert docx "$f"; done')

# 48
f = {"chapter1.rtf": rtf("The ferry left at dawn."), "chapter2.rtf": rtf("By noon the fog had lifted."),
     "chapter3.rtf": rtf("Nobody met them at the pier."), "chapter3-alt.rtf": rtf("A crowd met them at the pier.")}
final = same(f)
final["manuscript.docx"] = None
chk = tree(final) + docx_says("work/manuscript.docx", "The ferry left at dawn.", "By noon the fog had lifted.", "Nobody met them at the pier.")
chk += "[[ \"$t\" == *'A crowd met them'* ]] && exit 1\n"
case(48, "convert",
     "combine chapter1.rtf, chapter2.rtf and chapter3.rtf into a single word file called manuscript.docx", f,
     "textutil -cat docx -output manuscript.docx chapter1.rtf chapter2.rtf chapter3.rtf", chk, "changes",
     "cat chapter1.rtf chapter2.rtf chapter3.rtf > manuscript.docx",
     "textutil -cat docx chapter{1,2,3}.rtf -output manuscript.docx")

# 49
f = {"handout.html": "<html><head><title>Handout</title></head><body><h1>Week 6 handout</h1><p>Bring two <b>sources</b> to class.</p></body></html>\n",
     "handout-week5.html": "<html><body><p>Last week.</p></body></html>\n"}
final = same(f)
final["handout.txt"] = None
chk = tree(final) + """grep -qF 'Bring two sources to class.' work/handout.txt || exit 1
grep -q '<' work/handout.txt && exit 1
"""
case(49, "convert", "I need whats written in handout.html without all the web code, saved as handout.txt", f,
     "textutil -convert txt handout.html", chk, "changes",
     "cp handout.html handout.txt", "textutil -convert txt -output handout.txt handout.html")

# 50
f = {"story/01 arrival.txt": "The train was late into Marrow Bay.\n", "story/02 the letter.txt": "A letter waited on the table.\n",
     "story/old notes.docx": "not for the editor\n", "story/ideas.md": "ideas\n"}
final = same(f)
final["for-editor/01 arrival.docx"] = None
final["for-editor/02 the letter.docx"] = None
chk = tree(final) + docx_says("work/for-editor/01 arrival.docx", "The train was late into Marrow Bay.") + docx_says("work/for-editor/02 the letter.docx", "A letter waited on the table.")
case(50, "convert",
     "Make a docx version of every chapter in the story folder (they are the .txt files) and put the docx files in a new folder called for-editor.",
     f, 'mkdir -p for-editor && for f in story/*.txt; do textutil -convert docx -output "for-editor/$(basename "$f" .txt).docx" "$f"; done',
     chk, "changes",
     "textutil -convert docx story/*.txt",
     'mkdir for-editor; for f in story/*.txt; do textutil -convert docx "$f" -output "for-editor/${f:t:r}.docx"; done')
