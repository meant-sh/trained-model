"""Document cases: textutil conversions, merges and text extraction."""
from common import C, chk, doc, raw

C("textutil", "changes", "notes.txt to rtf",
  raw("notes.txt", "Buy oat milk\nCall the plumber on Tuesday\n") + "\n" + raw("notes-old.txt", "Renew passport\n"),
  "textutil -convert rtf notes.txt",
  chk("[ \"$(head -c 5 notes.rtf)\" = '{\\rtf' ]", "txt notes.rtf | grep -q 'Call the plumber on Tuesday'",
      '[ ! -e notes-old.rtf ]', 'kept'),
  "cp notes.txt notes.rtf",
  "textutil -convert rtf notes.txt -output notes.rtf")

C("textutil", "changes", "Could you convert letter.rtf into a Word document?",
  doc("letter.rtf", "Dear Ms Okafor,\nThank you for the quick reply.\n") + "\n"
  + doc("letter-draft.rtf", "Dear Sir or Madam,\n"),
  "textutil -convert docx letter.rtf",
  chk('isdocx letter.docx', "txt letter.docx | grep -q 'Dear Ms Okafor'", '[ ! -e letter-draft.docx ]', 'kept'),
  "textutil -convert doc letter.rtf",
  "textutil -convert docx -output letter.docx letter.rtf")

C("textutil", "changes", "pull the plain text out of report.docx into report-text.txt",
  doc("report.docx", "Quarterly report\nRevenue rose four percent.\n") + "\n"
  + raw("report.txt", "my own handwritten summary, not generated\n"),
  "textutil -convert txt report.docx -output report-text.txt",
  chk("grep -q 'Revenue rose four percent.' report-text.txt", '[ "$(head -c 2 report-text.txt)" != PK ]', 'kept'),
  "textutil -convert txt report.docx",
  "textutil -convert txt -stdout report.docx > report-text.txt")

C("textutil", "changes", "strip page.html down to plain text and save it as page.txt",
  raw("page.html", "<html><head><title>Harbour</title></head><body><h1>Welcome to the harbour</h1>"
      "<p>Boats leave at <b>nine</b> sharp.</p></body></html>\n") + "\n"
  + raw("index.html", "<html><body><p>Home</p></body></html>\n"),
  "textutil -convert txt page.html",
  chk("grep -q 'Welcome to the harbour' page.txt", "grep -q 'Boats leave at nine sharp.' page.txt",
      "! grep -q '<' page.txt", '[ ! -e index.txt ]', 'kept'),
  "cp page.html page.txt",
  "textutil -convert txt page.html -output page.txt")

C("textutil", "changes", "make chapter.txt into an html file at site/chapter.html",
  "mkdir site\n" + raw("chapter.txt", "The tide came in early.\nNobody was ready.\n") + "\n"
  + raw("site/index.html", "<html><body>contents</body></html>\n"),
  "textutil -convert html chapter.txt -output site/chapter.html",
  chk("grep -qi '<html' site/chapter.html", "grep -q 'The tide came in early.' site/chapter.html",
      '[ ! -e chapter.html ]', 'kept'),
  "textutil -convert html chapter.txt",
  "textutil -convert html -output site/chapter.html chapter.txt")

C("textutil", "changes", "old-contract.doc is in the ancient word format, give me a docx of it",
  doc("old-contract.doc", "Agreement between Larch Ltd and Mr Peres.\nTerm: twelve months.\n") + "\n"
  + doc("old-invoice.doc", "Invoice 0091\n"),
  "textutil -convert docx old-contract.doc",
  chk('isdocx old-contract.docx', "txt old-contract.docx | grep -q 'Term: twelve months.'",
      '[ ! -e old-invoice.docx ]', 'kept'),
  "cp old-contract.doc old-contract.docx",
  "textutil -convert docx old-contract.doc -output old-contract.docx")

C("textutil", "changes", "merge intro.txt, body.txt and outro.txt (in that order) into one rtf called book.rtf",
  raw("intro.txt", "PROLOGUE the lighthouse\n") + "\n" + raw("body.txt", "MIDDLE the storm\n") + "\n"
  + raw("outro.txt", "ENDING the calm\n") + "\n" + raw("appendix.txt", "APPENDIX tide tables\n"),
  "textutil -cat rtf intro.txt body.txt outro.txt -output book.rtf",
  chk("[ \"$(head -c 5 book.rtf)\" = '{\\rtf' ]",
      "[ \"$(txt book.rtf | grep -oE 'PROLOGUE|MIDDLE|ENDING|APPENDIX' | tr '\\n' ' ')\" = 'PROLOGUE MIDDLE ENDING ' ]", 'kept'),
  "textutil -cat rtf *.txt -output book.rtf",
  "textutil -cat rtf -output book.rtf intro.txt body.txt outro.txt")

C("textutil", "changes", "combine all the rtf files in chapters/ into a single chapters.docx, in filename order",
  "mkdir chapters\n" + doc("chapters/01-arrival.rtf", "ARRIVAL at the station\n") + "\n"
  + doc("chapters/02-storm.rtf", "STORM over the bay\n") + "\n"
  + doc("chapters/10-epilogue.rtf", "EPILOGUE years later\n") + "\n"
  + raw("chapters/notes.txt", "SCRATCH ideas, not part of the book\n"),
  "textutil -cat docx chapters/*.rtf -output chapters.docx",
  chk('isdocx chapters.docx',
      "[ \"$(txt chapters.docx | grep -oE 'ARRIVAL|STORM|EPILOGUE|SCRATCH' | tr '\\n' ' ')\" = 'ARRIVAL STORM EPILOGUE ' ]", 'kept'),
  "textutil -cat docx chapters/* -output chapters.docx",
  "textutil -cat docx chapters/01-arrival.rtf chapters/02-storm.rtf chapters/10-epilogue.rtf -output chapters.docx")

C("textutil", "changes", "join part1.docx and part2.docx into a single plain text file, combined.txt",
  doc("part1.docx", "FIRST half of the minutes\n") + "\n" + doc("part2.docx", "SECOND half of the minutes\n") + "\n"
  + doc("part3-draft.docx", "THIRD is not ready\n"),
  "textutil -cat txt part1.docx part2.docx -output combined.txt",
  chk('[ "$(head -c 2 combined.txt)" != PK ]',
      "[ \"$(grep -oE 'FIRST|SECOND|THIRD' combined.txt | tr '\\n' ' ')\" = 'FIRST SECOND ' ]", 'kept'),
  "cat part1.docx part2.docx > combined.txt",
  "{ textutil -convert txt -stdout part1.docx; textutil -convert txt -stdout part2.docx } > combined.txt")

C("textutil", "reports", "show me the text in memo.docx",
  doc("memo.docx", "Friday deadline moved to the 14th.\nBring the signed forms.\n") + "\n"
  + raw("memo.txt", "my reply, still drafting\n"),
  "textutil -convert txt -stdout memo.docx",
  chk("grep -q 'Friday deadline moved to the 14th.' $O", "grep -q 'Bring the signed forms.' $O", 'kept'),
  "textutil -convert txt memo.docx",
  "textutil -stdout -cat txt memo.docx")

C("textutil", "changes", "the .doc files in legacy/ - make docx versions of all of them in converted/",
  "mkdir legacy converted\n" + doc("legacy/minutes-jan.doc", "January minutes\n") + "\n"
  + doc("legacy/minutes feb.doc", "February minutes\n") + "\n" + doc("legacy/budget.doc", "Budget lines\n") + "\n"
  + raw("legacy/readme.txt", "scanned from the old server\n") + "\n" + raw("converted/.keep", ""),
  """for f in legacy/*.doc; do textutil -convert docx "$f" -output "converted/${f:t:r}.docx"; done""",
  chk('for n in minutes-jan "minutes feb" budget; do isdocx "converted/$n.docx" || exit 1; done',
      "txt 'converted/minutes feb.docx' | grep -q 'February minutes'",
      '[ "$(find legacy -type f | wc -l)" -eq 4 ]', '[ ! -e converted/readme.docx ]', 'kept'),
  "textutil -convert docx legacy/*.doc",
  "textutil -convert docx legacy/*.doc && mv legacy/*.docx converted/")

C("textutil", "changes", "plain-text versions of all the rtf files in this folder please, next to them",
  "mkdir drafts\n" + doc("agenda.rtf", "Agenda: budget, hiring\n") + "\n" + doc("speech notes.rtf", "Open with a joke\n") + "\n"
  + doc("drafts/rejected.rtf", "Never mind\n") + "\n" + raw("todo.txt", "water the plants\n"),
  "textutil -convert txt *.rtf",
  chk("grep -q 'Agenda: budget, hiring' agenda.txt", "grep -q 'Open with a joke' 'speech notes.txt'",
      '[ ! -e drafts/rejected.txt ]', 'kept'),
  "textutil -convert txt **/*.rtf",
  """for f in *.rtf; do textutil -convert txt "$f" -output "${f:r}.txt"; done""")

WORDS = "We propose a three month pilot in two regions with weekly check ins and a final review by the steering group in June\n"
assert len(WORDS.split()) == 23
C("textutil", "reports", "how many words are in proposal.docx",
  doc("proposal.docx", WORDS) + "\n" + raw("proposal-notes.txt", "one two three four five\n"),
  "textutil -convert txt -stdout proposal.docx | wc -w",
  chk("grep -Eq '(^|[^0-9])23([^0-9]|$)' $O", 'kept'),
  "wc -w proposal.docx",
  "textutil -convert txt -stdout proposal.docx | wc -w | tr -d ' '")
