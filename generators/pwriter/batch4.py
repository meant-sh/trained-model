"""Cases 76 to 100: disk space, zip contents, and a mix of the other areas."""

from batch2 import docx_says, rtf
from batch3 import zip_names
from lib import W, case, has, lacks, nonum, num, q, same, tree

MB = 1048576


def size_near(low, high):
    """Check that the output holds a size between low and high MB, in MB, KB, 512-byte blocks or bytes."""
    return f"""ok=0
for t in $(tr -s '[:space:]' '\\n' < "$MEANT_STDOUT"); do
  case $t in
    <->(|.<->)[Mm]*) v=${{t%%[Mm]*}}; (( v >= {low} && v <= {high} )) && ok=1 ;;
    <->) for unit in 1024 2048 1048576; do (( t >= {low} * unit && t <= {high} * unit )) && ok=1; done ;;
  esac
done
(( ok )) || exit 1
"""


def in_order(*names):
    """Check that the names first appear in the output in this order."""
    return "prev=0\nfor n in " + " ".join(q(n) for n in names) + """; do
  l=$(grep -n -m1 -F -- "$n" "$MEANT_STDOUT" | cut -d: -f1)
  [[ -n "$l" && "$l" -gt "$prev" ]] || exit 1
  prev=$l
done
"""


# 76
f = {"thesis/figures/scan.tif": 3 * MB, "thesis/figures/plot.png": MB, "thesis/ch1.md": "one\n",
     "thesis-old/all.pdf": 2 * MB}
case(76, "space", "how big is the thesis folder", f, "du -sh thesis", size_near(3.9, 4.3), "reports",
     "ls -lh thesis", "du -sk thesis")

# 77
f = {"Fall2026/ART 205/portfolio.psd": 6 * MB, "Fall2026/BIO101/slides.pdf": 2 * MB,
     "Fall2026/HIST220/reader.pdf": MB, "Fall2026/HIST220/essay.docx": "essay\n"}
case(77, "space", "which of the course folders in Fall2026 takes up the most space", f,
     "du -sh Fall2026/* | sort -rh | head -n 5",
     "head -n 1 \"$MEANT_STDOUT\" | grep -qF 'ART 205' || exit 1\n", "reports",
     "du -sh Fall2026/* | sort -h | head -n 1", "du -sk Fall2026/*/ | sort -rn | head -n 1")

# 78
f = {"~/Documents/School/lecture capture.mov": {"sparse": "20m"}, "~/Documents/Writing/cover art.psd": {"sparse": "8m"},
     "~/Documents/Writing/novel.docx": {"sparse": "2m"}, "~/Documents/budget.xlsx": "b\n",
     "~/Downloads/big download.iso": {"sparse": "30m"}}
case(78, "space", "which files under my Documents folder are bigger than 5 MB", f,
     "find ~/Documents -type f -size +5M",
     has("lecture capture.mov", "cover art.psd") + lacks("novel.docx", "budget.xlsx", "big download.iso"), "reports",
     "du -sh ~/Documents/*", "find ~/Documents -type f -size +5M -exec ls -lh {} +")

# 79
f = {"notes.txt": "n\n"}
case(79, "space", "how much free space is left on my disk", f, "df -h /",
     "grep -qiE 'avail|free' \"$MEANT_STDOUT\" || exit 1\ngrep -Eq '[0-9]' \"$MEANT_STDOUT\" || exit 1\n", "reports",
     "du -sh ~", "df -h ~")

# 80
sizes = {"movie clip.mov": 9000, "textbook.pdf": 8000, "photos.zip": 7000, "installer.dmg": 6000,
         "slides week 3.pdf": 5000, "form.pdf": 900, "todo.txt": 40, "icon.png": 300}
f = {"~/Downloads/" + n: s for n, s in sizes.items()}
case(80, "space", "what are the 5 biggest files in Downloads", f,
     "ls -lhS ~/Downloads | head -n 6",
     has("movie clip.mov", "textbook.pdf", "photos.zip", "installer.dmg", "slides week 3.pdf") + lacks("form.pdf", "todo.txt", "icon.png"),
     "reports", "ls -S ~/Downloads | tail -n 5", "ls -S ~/Downloads | head -n 5")

# 81
f = {"~/Documents/School/reader.pdf": 2 * MB, "~/Documents/thesis.pdf": MB, "~/Documents/Writing/old draft.pdf": MB,
     "~/Documents/Writing/video.mov": 3 * MB, "~/Downloads/other.pdf": MB}
case(81, "space", "how much space do all the pdfs under my Documents folder take up together?", f,
     "find ~/Documents -name '*.pdf' -exec du -ch {} + | tail -n 1", size_near(3.9, 4.2), "reports",
     "du -sh ~/Documents", "du -ck ~/Documents/**/*.pdf | tail -n 1")

# 82
f = {"handouts.zip": None, "handouts-old.zip": "junk\n", "notes.txt": "n\n"}
extra = """mkdir -p .src/handouts && printf 'w1\\n' > .src/handouts/week1.pdf && printf 'w2\\n' > '.src/handouts/week 2 notes.pdf' && printf 'a\\n' > .src/handouts/answers.txt
(cd .src && zip -qr ../work/handouts.zip handouts) || exit 1"""
case(82, "zip", "whats inside handouts.zip? dont unpack it, just show me", f, "unzip -l handouts.zip",
     has("week1.pdf", "week 2 notes.pdf", "answers.txt"), "reports",
     "unzip handouts.zip", "zipinfo -1 handouts.zip", extra=extra)

# 83
f = {"readings.zip": None, "notes.txt": "n\n", "readings-list.txt": "list\n"}
extra = """mkdir -p .src/readings/extra && printf 'c1\\n' > '.src/readings/chapter 1.pdf' && printf 'map\\n' > .src/readings/extra/map.png
(cd .src && zip -qr ../work/readings.zip readings) || exit 1"""
final = same(f)
final["readings/chapter 1.pdf"] = None
final["readings/extra/map.png"] = None
chk = tree(final) + "diff -rq -x '._*' \"$HOME/.src/readings\" work/readings >/dev/null 2>&1 || exit 1\n"
case(83, "zip", "unpack readings.zip here", f, "unzip readings.zip", chk, "changes",
     "unzip -l readings.zip", "tar -xf readings.zip", extra=extra)

# 84
f = {"slides.zip": None, "notes.txt": "my own notes, keep\n"}
extra = """mkdir -p .src/slides && printf 'deck\\n' > '.src/slides/slide deck.pdf' && printf 'speaker notes\\n' > .src/slides/notes.txt
(cd .src/slides && zip -q ../../work/slides.zip 'slide deck.pdf' notes.txt) || exit 1"""
final = same(f)
final["week7-slides/slide deck.pdf"] = None
final["week7-slides/notes.txt"] = None
chk = tree(final) + "diff -rq -x '._*' \"$HOME/.src/slides\" work/week7-slides >/dev/null 2>&1 || exit 1\n"
case(84, "zip", "unzip slides.zip into a new folder called week7-slides, not straight into this folder", f,
     "unzip slides.zip -d week7-slides", chk, "changes",
     "unzip -o slides.zip", "mkdir week7-slides && tar -xf slides.zip -C week7-slides", extra=extra)

# 85
f = {"course-pack.zip": None, "reading 1.pdf": "my annotated copy\n"}
extra = """mkdir -p .src/pack && printf 'syllabus\\n' > .src/pack/syllabus.pdf && printf 'r1\\n' > '.src/pack/reading 1.pdf' && printf 'r2\\n' > '.src/pack/reading 2.pdf'
(cd .src/pack && zip -q ../../work/course-pack.zip syllabus.pdf 'reading 1.pdf' 'reading 2.pdf') || exit 1"""
final = same(f)
final["syllabus.pdf"] = None
chk = tree(final) + 'cmp -s "$HOME/.src/pack/syllabus.pdf" work/syllabus.pdf || exit 1\n'
case(85, "zip", "pull only syllabus.pdf out of course-pack.zip into this folder and leave the rest zipped", f,
     "unzip course-pack.zip syllabus.pdf", chk, "changes",
     "unzip -o course-pack.zip", "unzip -j course-pack.zip '*syllabus.pdf'", extra=extra)

# 86
f = {"hand-in.zip": None, "appendix.pdf": "appendix tables\n", "appendix-draft.pdf": "draft\n"}
extra = """mkdir -p .src/hi && printf 'essay\\n' > .src/hi/essay.pdf && printf 'cited\\n' > '.src/hi/works cited.pdf'
(cd .src/hi && zip -q ../../work/hand-in.zip essay.pdf 'works cited.pdf') || exit 1"""
final = same(f)
final["hand-in.zip"] = None
chk = tree(final) + zip_names("work/hand-in.zip", ["essay.pdf", "works cited.pdf", "appendix.pdf"])
chk += "unzip -p work/hand-in.zip appendix.pdf | cmp -s - work/appendix.pdf || exit 1\n"
chk += "unzip -p work/hand-in.zip essay.pdf | cmp -s - \"$HOME/.src/hi/essay.pdf\" || exit 1\n"
case(86, "zip", "I forgot one file. Add appendix.pdf to hand-in.zip, which I already made.", f,
     "zip hand-in.zip appendix.pdf", chk, "changes",
     "zip appendix.zip appendix.pdf", "zip -u hand-in.zip appendix.pdf", extra=extra)

# 87
f = {"newsletter.rtf": rtf("The reading group meets on Thursday."), "newsletter-old.rtf": rtf("Last month.")}
final = same(f)
final["newsletter.html"] = None
chk = tree(final) + """grep -qF 'The reading group meets on Thursday.' work/newsletter.html || exit 1
grep -qiE '<(html|body|p)[ >]' work/newsletter.html || exit 1
grep -qF 'rtf1' work/newsletter.html && exit 1
"""
case(87, "convert", "make a web page (html) version of newsletter.rtf", f,
     "textutil -convert html newsletter.rtf", chk, "changes",
     "cp newsletter.rtf newsletter.html", "textutil -convert html -output newsletter.html newsletter.rtf")

# 88
f = {"old-essays/rivers essay.doc": None, "old-essays/trade.doc": None, "old-essays/archive/first.doc": None,
     "old-essays/reading log.txt": "log\n"}
extra = """mkdir -p .src
printf 'Rivers shaped the early cities.\\n' > .src/a.txt && textutil -convert doc -output 'work/old-essays/rivers essay.doc' .src/a.txt || exit 1
printf 'Trade followed the coast.\\n' > .src/b.txt && textutil -convert doc -output work/old-essays/trade.doc .src/b.txt || exit 1
printf 'My first attempt.\\n' > .src/c.txt && textutil -convert doc -output work/old-essays/archive/first.doc .src/c.txt || exit 1"""
final = same(f)
final["old-essays/rivers essay.docx"] = None
final["old-essays/trade.docx"] = None
chk = tree(final) + docx_says("work/old-essays/rivers essay.docx", "Rivers shaped the early cities.") + docx_says("work/old-essays/trade.docx", "Trade followed the coast.")
case(88, "convert",
     "the essays in old-essays are in the old .doc format. Make a .docx of each one next to it and keep the .doc files",
     f, "textutil -convert docx old-essays/*.doc", chk, "changes",
     'for f in old-essays/*.doc; do mv "$f" "${f}x"; done',
     'for f in old-essays/*.doc; do textutil -convert docx "$f"; done', extra=extra)

# 89
f = {"personal statement.docx": None, "personal statement.txt": W(300, 3)}
extra = "mkdir -p .src && printf '%s' " + q(W(487, 9)) + " > .src/ps.txt && textutil -convert docx -output 'work/personal statement.docx' .src/ps.txt || exit 1"
case(89, "count", "How many words is \"personal statement.docx\"?", f,
     'textutil -convert txt -stdout "personal statement.docx" | wc -w', num(487), "reports",
     'wc -w "personal statement.docx"', "textutil -cat txt -stdout 'personal statement.docx' | wc -w", extra=extra)

# 90
f = {"Untitled Folder/poem one.md": "p\n", "Untitled Folder 2/other.md": "o\n", "Poetry/old.md": "x\n"}
final = same(f)
del final["Untitled Folder/poem one.md"]
final["Poetry Workshop/poem one.md"] = "Untitled Folder/poem one.md"
case(90, "rename", "rename the folder Untitled Folder to Poetry Workshop", f,
     'mv "Untitled Folder" "Poetry Workshop"', tree(final), "changes",
     "mv Untitled Folder Poetry Workshop", "mv 'Untitled Folder' 'Poetry Workshop'")

# 91
f = {"week 2 copy.md": "two copy\n", "week 3 copy.md": "three copy\n", "week 3.md": "three original\n",
     "copy shop.md": "shop\n", "week 4 copy.txt": "txt\n"}
final = same(f)
del final["week 2 copy.md"]
final["week 2.md"] = "week 2 copy.md"
case(91, "rename",
     "some notes in here are named like \"week 2 copy.md\". take the \" copy\" off the end of the name for each .md like that, unless a note with the shorter name is already there",
     f, 'for f in *" copy.md"; do mv -n "$f" "${f% copy.md}.md"; done', tree(final), "changes",
     'for f in *" copy.md"; do mv "$f" "${f% copy.md}.md"; done',
     """for f in *' copy.md'; do t="${f% copy.md}.md"; [[ -e $t ]] || mv "$f" "$t"; done""")

# 92
f = {"title.md": "# The Salt Road\n\nA novel\n", "chapter-01.md": "It rained for a week.\nThen it stopped.\n",
     "chapter-02.md": "two\n"}
final = same(f)
final["chapter-01.md"] = None
chk = tree(final) + 'cat "$O/work/title.md" "$O/work/chapter-01.md" | cmp -s - work/chapter-01.md || exit 1\n'
case(92, "merge",
     "put the contents of title.md at the very top of chapter-01.md, so chapter-01.md starts with the title page and then carries on as before",
     f, "cat title.md chapter-01.md > chapter-01.new && mv chapter-01.new chapter-01.md", chk, "changes",
     "cat title.md chapter-01.md > chapter-01.md",
     "{ cat title.md; cat chapter-01.md; } > t.tmp; mv t.tmp chapter-01.md")

# 93
f = {"lab report final.docx": "final\n", "lab report final v2.docx": "v2\n", "BIO101/notes.md": "n\n",
     "BIO102/notes.md": "n\n"}
final = same(f)
del final["lab report final.docx"]
final["BIO101/lab report final.docx"] = "lab report final.docx"
case(93, "organize", "move lab report final.docx into the BIO101 folder", f,
     'mv "lab report final.docx" BIO101/', tree(final), "changes",
     "mv lab report final.docx BIO101/", "mv 'lab report final.docx' 'BIO101/lab report final.docx'")

# 94
f = {"scans/lease page 1.pdf": "l\n", "scans/id card.jpg": "i\n", "scans/receipt.jpg": "r\n", "scans/form.pdf": "f\n",
     "scans/letter.png": "p\n", "scans/pdf/old.pdf": "o\n", "passport.jpg": "outside\n"}
final = {"scans/pdf/old.pdf": "scans/pdf/old.pdf", "passport.jpg": "passport.jpg"}
for n in ("lease page 1.pdf", "id card.jpg", "receipt.jpg", "form.pdf", "letter.png"):
    final[f"scans/{n.rsplit('.', 1)[1]}/{n}"] = "scans/" + n
case(94, "organize",
     "Sort the scans folder by type: move each file in scans into a subfolder of scans named after its extension, like scans/pdf and scans/jpg.",
     f, 'for f in scans/*.*(.); do mkdir -p "scans/${f:e}" && mv "$f" "scans/${f:e}/"; done', tree(final), "changes",
     "mkdir -p scans/pdf scans/jpg && mv scans/*.pdf scans/pdf/ && mv scans/*.jpg scans/jpg/",
     'cd scans && for f in *.*; do [[ -f $f ]] || continue; e=${f##*.}; mkdir -p "$e"; mv "$f" "$e/"; done')

# 95
f = {"chapter-04.md": "The village slept.\nOkonkwo rose before the sun.\nNo one else stirred.\nLater Okonkwo returned.\n",
     "chapter-05.md": "Ezinma laughed.\n"}
case(95, "search", "is the name Okonkwo anywhere in chapter-04.md?", f, "grep Okonkwo chapter-04.md",
     "grep -qF Okonkwo \"$MEANT_STDOUT\" || grep -qixE '(yes|2)' \"$MEANT_STDOUT\" || exit 1\n", "reports",
     "ls | grep Okonkwo", "grep -n 'Okonkwo' chapter-04.md")

# 96
f = {"~/Documents/Thesis proposal.pdf": "p\n", "~/Documents/grad/thesis-draft-3.pdf": "d\n",
     "~/Documents/grad/thesis notes.md": "n\n", "~/Documents/grad/syllabus.pdf": "s\n",
     "~/Downloads/thesis template.pdf": "t\n"}
case(96, "search", "find all the pdfs under my Documents folder that have thesis in the name", f,
     "find ~/Documents -iname '*thesis*.pdf'",
     has("Thesis proposal.pdf", "thesis-draft-3.pdf") + lacks("thesis notes.md", "syllabus.pdf", "thesis template.pdf"), "reports",
     "find ~/Documents -name '*.pdf'", 'find ~/Documents -type f -iname "*thesis*" -iname "*.pdf"')

# 97
f = {"poems/autumn.md": "leaves\n", "poems/drafts/half poem.md": "half\n", "poems.txt": "list\n", "prose/a.md": "a\n"}
final = same(f)
final["poems.tar.gz"] = None
chk = tree(final) + """gzip -t work/poems.tar.gz 2>/dev/null || exit 1
x="$HOME/.expected/x"; rm -rf "$x"; mkdir -p "$x"
tar -xzf work/poems.tar.gz -C "$x" 2>/dev/null || exit 1
diff -rq -x '._*' "$O/work/poems" "$x/poems" >/dev/null 2>&1 || exit 1
"""
case(97, "backup", "make a compressed backup of the poems folder called poems.tar.gz", f,
     "tar -czf poems.tar.gz poems", chk, "changes",
     "tar -cf poems.tar.gz poems", "tar czf poems.tar.gz poems/")

# 98
f = {f"~/Downloads/{n}": "x\n" for n in ("a.pdf", "b.pdf", "c one.docx", "d.zip", "e.png", "f.jpg", "g.mov", "h.txt",
                                           "i.csv", "j.md", "k two.pdf", "l.dmg")}
f["~/Documents/m.txt"] = "x\n"
case(98, "count", "how many files are in my Downloads folder", f, "ls ~/Downloads | wc -l", num(12), "reports",
     "ls -l ~/Downloads | wc -l", "find ~/Downloads -maxdepth 1 -type f | wc -l")

# 99
f = {"novel/one.md": W(800, 1), "novel/two.md": W(450, 2), "novel/three.md": W(1200, 3), "novel/notes.txt": W(20, 4)}
case(99, "count", "which chapter in novel is the shortest by word count? the chapters are the .md files", f,
     "wc -w novel/*.md | sort -n | head -n 3",
     "grep -m1 -F '.md' \"$MEANT_STDOUT\" | grep -qF 'two.md' || exit 1\n", "reports",
     "wc -w novel/*.md | sort -rn | head -n 1",
     'for f in novel/*.md; do echo "$(wc -w < "$f") $f"; done | sort -n | head -n 1')

# 100
f = {"~/Documents/Thesis/data.bin": 3 * MB, "~/Documents/School/reader.pdf": MB, "~/Documents/photo.heic": 2 * MB,
     "~/Documents/todo.txt": "t\n"}
case(100, "space", "show how much space each thing in my Documents folder takes up, biggest first", f,
     "du -sh ~/Documents/* | sort -rh", in_order("Thesis", "photo.heic", "School", "todo.txt"), "reports",
     "du -sh ~/Documents/*", "du -sk ~/Documents/* | sort -rn")
