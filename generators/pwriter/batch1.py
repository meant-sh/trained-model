"""Cases 1 to 25: organising, renaming and counting."""

from lib import W, case, has, lacks, nonum, num, q, same, tree

# 1
f = {
    "week1 slides.pdf": "slides one\n", "syllabus.pdf": "syllabus\n",
    "reading list (final).pdf": "list\n", "notes.txt": "my notes\n",
    "essay.docx": "essay\n", "old/archive.pdf": "old archive\n", "pdf-tips.txt": "tips\n",
}
final = same(f)
for n in ("week1 slides.pdf", "syllabus.pdf", "reading list (final).pdf"):
    del final[n]
    final["readings/" + n] = n
case(1, "organize", "put all the pdfs in here into a new folder called readings", f,
     "mkdir readings && mv *.pdf readings/", tree(final), "changes",
     r"mkdir readings && find . -name '*.pdf' -exec mv {} readings/ \;",
     'mkdir -p readings; for f in ./*.pdf; do mv "$f" readings/; done')

# 2
f = {
    "Econ/ch1 summary.pdf": "econ one\n", "Econ/week2/problem set.pdf": "problems\n",
    "Stats/formulas.pdf": "formulas\n", "cover.pdf": "cover\n",
    "Stats/formulas.txt": "plain formulas\n", "Econ/notes.md": "notes\n",
}
final = same(f)
for n in ("Econ/ch1 summary.pdf", "Econ/week2/problem set.pdf", "Stats/formulas.pdf", "cover.pdf"):
    del final[n]
    final["all-pdfs/" + n.split("/")[-1]] = n
case(2, "organize",
     "gather every pdf from this folder and from all the folders inside it into one new folder named all-pdfs", f,
     "mkdir all-pdfs && mv **/*.pdf all-pdfs/", tree(final), "changes",
     "mkdir all-pdfs && mv *.pdf all-pdfs/",
     r"mkdir -p all-pdfs && find . -name '*.pdf' -not -path './all-pdfs/*' -exec mv {} all-pdfs/ \;")

# 3
f = {
    "BIO101_lecture_01.pdf": "bio lecture\n", "BIO101 lab report.docx": "lab\n",
    "HIST220-essay-draft.docx": "essay\n", "HIST220 reading list.pdf": "reading\n",
    "MATH140_problem_set_3.pdf": "problems\n", "MATH140/old notes.txt": "old\n",
    "bio-notes.txt": "loose\n", "README.txt": "readme\n",
}
final = same(f)
for n in list(final):
    for c in ("BIO101", "HIST220", "MATH140"):
        if n.startswith(c) and "/" not in n:
            del final[n]
            final[c + "/" + n] = n
case(3, "organize",
     "Sort these into folders by course: everything whose name starts with BIO101 goes in a BIO101 folder, and the same for HIST220 and MATH140.",
     f, 'for c in BIO101 HIST220 MATH140; do mkdir -p "$c" && mv "$c"?* "$c"/; done', tree(final), "changes",
     "mkdir BIO101 HIST220 MATH140 && mv BIO101?* BIO101/ && mv HIST220?* HIST220/ && mv MATH140?* MATH140/",
     "mkdir -p BIO101 HIST220 MATH140; mv BIO101?* BIO101/; mv HIST220?* HIST220/; mv MATH140?* MATH140/")

# 4
f = {
    "lease scan.pdf": "lease\n", "IMG_2231.jpg": "img\n", "budget.xlsx": "budget\n",
    "talk notes.md": "talk\n", "ticket.pdf": "ticket\n", "2026-03/old receipt.pdf": "receipt\n",
}
mt = {"lease scan.pdf": "202603141000", "IMG_2231.jpg": "202603020900", "budget.xlsx": "202604201500",
      "talk notes.md": "202606051200", "ticket.pdf": "202604010800"}
final = {"2026-03/old receipt.pdf": "2026-03/old receipt.pdf"}
for n, m in mt.items():
    final[f"{m[:4]}-{m[4:6]}/{n}"] = n
case(4, "organize",
     "sort every file in here into folders by the month it was last changed, with folder names like 2026-03",
     f, 'for f in *(.); do d=$(stat -f %Sm -t %Y-%m "$f"); mkdir -p "$d" && mv "$f" "$d"/; done',
     tree(final), "changes",
     'for f in *(.); do d=$(stat -f %Sm -t %Y "$f"); mkdir -p "$d" && mv "$f" "$d"/; done',
     'for f in *; do [[ -f $f ]] || continue; m=$(date -r "$f" +%Y-%m); mkdir -p "$m"; mv "$f" "$m"/; done', mt=mt)

# 5
f = {
    "scan_20250314_001.jpg": "a\n", "scan_20250314_002.jpg": "b\n", "scan_20251102_001.jpg": "c\n",
    "scan_20260102_001.jpg": "d\n", "scan_20241231_2025.jpg": "e\n", "receipt 2025.jpg": "f\n",
}
final = same(f)
for n in list(final):
    if n.startswith("scan_2025"):
        del final[n]
        final["2025-scans/" + n] = n
case(5, "organize",
     "move the scans from 2025 into a folder called 2025-scans. the names look like scan_20250314_001.jpg, with the date after scan_",
     f, "mkdir -p 2025-scans && mv scan_2025* 2025-scans/", tree(final), "changes",
     "mkdir -p 2025-scans && mv *2025*.jpg 2025-scans/",
     "mkdir 2025-scans; mv scan_2025[0-9][0-9][0-9][0-9]_* 2025-scans")

# 6
f = {
    "Fall2026/BIO101/syllabus.pdf": "bio syllabus\n", "Fall2026/BIO101/syllabus-old.pdf": "bio old\n",
    "Fall2026/HIST220/syllabus.pdf": "hist syllabus\n", "Fall2026/HIST220/essay.docx": "essay\n",
    "Fall2026/ART 205/syllabus.pdf": "art syllabus\n", "Spring2026/CHEM110/syllabus.pdf": "chem syllabus\n",
}
final = same(f)
for c in ("BIO101", "HIST220", "ART 205"):
    final[f"syllabi/{c}.pdf"] = f"Fall2026/{c}/syllabus.pdf"
case(6, "organize",
     "Inside Fall2026 every course folder has a file called syllabus.pdf. Copy each one into a new folder here called syllabi, named after its course, like BIO101.pdf",
     f, 'mkdir -p syllabi && for d in Fall2026/*/; do cp "$d"syllabus.pdf "syllabi/$(basename "$d").pdf"; done',
     tree(final), "changes",
     "mkdir -p syllabi && cp Fall2026/*/syllabus.pdf syllabi/",
     'mkdir syllabi; for f in Fall2026/*/syllabus.pdf; do cp "$f" "syllabi/${${f:h}:t}.pdf"; done')

# 7
f = {"Fall2026/Lectures/week1.md": "w1\n", "Fall2026/Assignments/hw1.docx": "hw\n", "todo.txt": "todo\n"}
chk = tree(same(f)) + "".join(f"[[ -d work/Spring2027/{d} ]] || exit 1\n" for d in ("Lectures", "Assignments", "Readings"))
chk += '[[ $(find work/Spring2027 -mindepth 1 | wc -l) -eq 3 ]] || exit 1\n'
case(7, "organize",
     "make the folders for next term: Lectures, Assignments and Readings, all inside a folder Spring2027",
     f, "mkdir -p Spring2027/{Lectures,Assignments,Readings}", chk, "changes",
     "mkdir Spring2027/Lectures Spring2027/Assignments Spring2027/Readings",
     "mkdir Spring2027 && cd Spring2027 && mkdir Lectures Assignments Readings")

# 8
f = {
    "drafts/ch1.md": "draft one\n", "drafts/ch2.md": "draft two NEW\n", "drafts/ch3 notes.md": "draft three\n",
    "final/ch2.md": "final two KEEP\n", "final/title.md": "title\n",
}
final = {"final/ch1.md": "drafts/ch1.md", "drafts/ch2.md": "drafts/ch2.md", "final/ch3 notes.md": "drafts/ch3 notes.md",
         "final/ch2.md": "final/ch2.md", "final/title.md": "final/title.md"}
case(8, "organize",
     "move everything from drafts into final but dont replace anything thats already in final",
     f, "mv -n drafts/* final/", tree(final), "changes",
     "mv drafts/* final/",
     'for f in drafts/*; do [ -e "final/${f:t}" ] || mv "$f" final/; done')

# 9
f = {
    "revised/essay1.docx": "essay one v2\n", "revised/essay2.docx": "essay two v2\n", "revised/works cited.docx": "cited v2\n",
    "submitted/essay2.docx": "essay two v1\n", "submitted/cover sheet.pdf": "cover\n",
}
final = {"submitted/essay1.docx": "revised/essay1.docx", "submitted/essay2.docx": "revised/essay2.docx",
         "submitted/works cited.docx": "revised/works cited.docx", "submitted/cover sheet.pdf": "submitted/cover sheet.pdf"}
case(9, "organize",
     "Move all the files in revised over to submitted, and where one with the same name is already there, use the revised one.",
     f, "mv revised/* submitted/", tree(final), "changes",
     "mv -n revised/* submitted/",
     "cp revised/* submitted/ && rm revised/*")

# 10
f = {"chapter one draft.docx": "the real one\n", "chapter one draft (old).docx": "old\n", "chapter one.docx": "other\n"}
final = same(f)
del final["chapter one draft.docx"]
final["01-opening.docx"] = "chapter one draft.docx"
case(10, "rename", "rename chapter one draft.docx to 01-opening.docx", f,
     'mv "chapter one draft.docx" 01-opening.docx', tree(final), "changes",
     "mv chapter one draft.docx 01-opening.docx",
     "mv -- 'chapter one draft.docx' ./01-opening.docx")

# 11
f = {"lecture 1.txt": "l1\n", "ideas.txt": "ideas\n", "todo.txt.bak": "bak\n", "summary.md": "sum\n",
     "sub/idea.txt": "nested\n"}
final = same(f)
for n in ("lecture 1.txt", "ideas.txt"):
    del final[n]
    final[n[:-4] + ".md"] = n
case(11, "rename", "all the .txt notes in this folder should end in .md instead", f,
     'for f in *.txt; do mv "$f" "${f%.txt}.md"; done', tree(final), "changes",
     'for f in **/*.txt; do mv "$f" "${f%.txt}.md"; done',
     'for f in ./*.txt; do mv -- "$f" "${f:r}.md"; done')

# 12
f = {"intro.docx": "intro\n", "chapter 2.docx": "two\n", "notes.doc": "doc\n", "docx guide.txt": "guide\n",
     "old/ending.docx": "ending\n"}
final = same(f)
for n in ("intro.docx", "chapter 2.docx"):
    del final[n]
    final["draft-" + n] = n
case(12, "rename", "put draft- in front of the name of every docx file in here", f,
     'for f in *.docx; do mv "$f" "draft-$f"; done', tree(final), "changes",
     'for f in *; do mv "$f" "draft-$f"; done',
     'for f in ./*.docx(.); do mv -- "$f" "./draft-${f:t}"; done')

# 13
f = {"lab report 1.docx": "lab\n", "reading notes week 2.md": "notes\n", "plain.txt": "plain\n",
     "archive/keep me.txt": "keep\n"}
final = same(f)
for n in ("lab report 1.docx", "reading notes week 2.md"):
    del final[n]
    final[n.replace(" ", "_")] = n
case(13, "rename", "Replace the spaces in the names of the files in this folder with underscores please", f,
     r'for f in *\ *; do mv "$f" "${f// /_}"; done', tree(final), "changes",
     r'for f in **/*\ *; do mv "$f" "${f// /_}"; done',
     "for f in *' '*(.); do mv -- \"$f\" \"${f:gs/ /_}\"; done")

# 14
f = {"intro.md": "intro\n", "setup.md": "setup\n", "journey.md": "journey\n", "return.md": "return\n",
     "notes.md": "notes\n"}
final = {"01-intro.md": "intro.md", "02-setup.md": "setup.md", "03-journey.md": "journey.md",
         "04-return.md": "return.md", "notes.md": "notes.md"}
case(14, "rename",
     "number my chapters so they stay in order. the files are intro.md, setup.md, journey.md and return.md, in that order, and they should become 01-intro.md, 02-setup.md and so on",
     f, 'n=1; for f in intro setup journey return; do mv "$f.md" "$(printf \'%02d\' $n)-$f.md"; n=$((n+1)); done',
     tree(final), "changes",
     'n=1; for f in *.md; do mv "$f" "$(printf \'%02d\' $n)-$f"; n=$((n+1)); done',
     "mv intro.md 01-intro.md && mv setup.md 02-setup.md && mv journey.md 03-journey.md && mv return.md 04-return.md")

# 15
f = {f"ch{i}.md": f"chapter {i}\n" for i in range(1, 13)}
f["ch1-notes.md"] = "notes\n"
final = same(f)
for i in range(1, 10):
    del final[f"ch{i}.md"]
    final[f"ch0{i}.md"] = f"ch{i}.md"
case(15, "rename",
     "The chapter files are called ch1.md up to ch12.md. Make the numbers two digits so they sort properly: ch01.md, ch02.md and so on.",
     f, 'for i in {1..9}; do mv "ch$i.md" "ch0$i.md"; done', tree(final), "changes",
     'for f in ch*.md; do mv "$f" "ch0${f#ch}"; done',
     'for f in ch[1-9].md; do mv "$f" "ch0${f#ch}"; done')

# 16
f = {"Passport.JPG": "p\n", "Lease p1.JPG": "l\n", "receipt.jpg": "r\n", "IMG_0042.JPEG": "i\n"}
final = {"Passport.jpg": "Passport.JPG", "Lease p1.jpg": "Lease p1.JPG", "receipt.jpg": "receipt.jpg",
         "IMG_0042.JPEG": "IMG_0042.JPEG"}
case(16, "rename", "some of the scans in here end in .JPG in capitals, change those to lowercase .jpg", f,
     'for f in *.JPG; do mv "$f" "${f%.JPG}.jpg"; done', tree(final), "changes",
     'for f in *.JPG; do mv "$f" "${f:l}"; done',
     'for f in ./*.JPG; do mv -- "$f" "${f:r}.jpg"; done')

# 17
f = {"chapter-03.md": W(1840, 1), "chapter-03-old.md": W(1722, 2), "chapter-02.md": W(1500, 3)}
case(17, "count", "how many words is chapter-03.md", f, "wc -w chapter-03.md", num(1840), "reports",
     "wc -l chapter-03.md", "wc -w < chapter-03.md")

# 18
f = {"manuscript/01-arrival.md": W(1210, 1), "manuscript/02-the-house.md": W(985, 2),
     "manuscript/03-winter.md": W(1432, 3), "manuscript/outline.txt": W(150, 4),
     "manuscript/cut/removed.md": W(400, 5)}
case(18, "count",
     "whats the total word count of all the chapters in the manuscript folder? the chapters are the .md files",
     f, "cat manuscript/*.md | wc -w", num(3627), "reports",
     "cat manuscript/* | wc -w", "wc -w manuscript/*.md")

# 19
f = {"book/ch1-departure.md": W(2100, 1), "book/ch2-crossing.md": W(950, 2), "book/ch3-island.md": W(1675, 3),
     "book/ch4-storm.md": W(1310, 4), "book/plan.txt": W(80, 5)}
chk = num(2100) + num(950) + num(1675) + num(1310) + """prev=0
for n in ch2-crossing ch4-storm ch3-island ch1-departure; do
  l=$(grep -n -m1 -F -- "$n" "$MEANT_STDOUT" | cut -d: -f1)
  [[ -n "$l" && "$l" -gt "$prev" ]] || exit 1
  prev=$l
done
"""
case(19, "count",
     "show me the word count for each chapter in book (the .md files), sorted from shortest to longest",
     f, "wc -w book/*.md | sort -n", chk, "reports",
     "wc -w book/*.md",
     'for f in book/*.md; do echo "$(wc -w < "$f") $f"; done | sort -n')

# 20
f = {"thesis/chapters/1-intro.txt": W(1200, 1), "thesis/chapters/2-method.txt": W(900, 2),
     "thesis/chapters/3-results.txt": W(1500, 3), "thesis/chapters/notes.md": W(300, 4),
     "thesis/appendix.txt": W(600, 5)}
case(20, "count",
     "Roughly how many pages is my thesis so far if a page is 300 words? The chapters are the .txt files in thesis/chapters.",
     f, "echo $(( $(cat thesis/chapters/*.txt | wc -w) / 300 ))", num(12), "reports",
     "wc -w thesis/chapters/*.txt",
     "cat thesis/chapters/*.txt | wc -w | awk '{print $1/300}'")

# 21
f = {f"notes/lecture-{i:02d}.md": f"lecture {i}\n" for i in range(1, 8)}
f["notes/readme.txt"] = "readme\n"
f["notes/archive/old.md"] = "old\n"
case(21, "count", "how many lecture notes do i have in notes? they all end in .md", f,
     "ls notes/*.md | wc -l", num(7), "reports",
     "ls notes | wc -l", "find notes -maxdepth 1 -name '*.md' | wc -l")

# 22
refs = ""
for i in range(1, 15):
    refs += f"Author {i}. Title of work number {i}. Press, 20{i:02d}.\n"
    if i % 3 == 0:
        refs += "\n"
refs += "\n"
f = {"refs.txt": refs, "refs-old.txt": "Author. Title.\n"}
case(22, "count", "how many lines in refs.txt actually have something on them? dont count the empty ones", f,
     "grep -c . refs.txt", num(14), "reports",
     "wc -l refs.txt", "grep -cv '^$' refs.txt")

# 23
f = {
    "draft/part1.md": "Whereas the first road was long, whereas the second was short.\nNothing here.\nAnd whereas again.\n",
    "draft/part2.md": "WHEREAS one. Whereas two, whereas three.\nThe whereases pile up.\n",
    "draft/notes.txt": "whereas whereas\n",
}
case(23, "count",
     "how many times do I use the word whereas across the chapter files in draft (the .md ones)? any capitalisation counts",
     f, "cat draft/*.md | grep -oiw whereas | wc -l", num(6), "reports",
     "grep -ci whereas draft/*.md",
     "grep -oiw 'whereas' draft/*.md | wc -l")

# 24
abstract = W(212, 7)
f = {"abstract.txt": abstract, "abstract-long.txt": W(400, 8)}
case(24, "count", "how many characters is abstract.txt? the limit is 1500", f,
     "wc -m abstract.txt", num(len(abstract)), "reports",
     "wc -w abstract.txt", "wc -c < abstract.txt")

# 25
f = {}
for c, n in (("BIO101", 3), ("HIST220", 1), ("ART 205", 4)):
    for i in range(n):
        f[f"Fall2026/{c}/reading {i + 1}.pdf"] = "pdf\n"
    f[f"Fall2026/{c}/notes.md"] = "notes\n"
f["Fall2026/PHIL 110/essay.docx"] = "essay\n"
f["Fall2026/plan.pdf"] = "plan\n"
chk = ""
for c, n in (("BIO101", 3), ("HIST220", 1), ("ART 205", 4), ("PHIL 110", 0)):
    chk += f"grep -F -- {q(c)} \"$MEANT_STDOUT\" | sed {q('s/' + c + '//')} | grep -Eq '(^|[^0-9])'{n}'([^0-9]|$)' || exit 1\n"
case(25, "count", "for every course folder in Fall2026 show how many pdfs it has", f,
     'for d in Fall2026/*/; do echo "$d $(find "$d" -name \'*.pdf\' | wc -l)"; done', chk, "reports",
     "ls Fall2026/*/*.pdf | wc -l",
     'for d in Fall2026/*(/); do n=($d/*.pdf(N)); echo "${d:t}: ${#n}"; done')
