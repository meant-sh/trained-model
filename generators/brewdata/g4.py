"""Cases for qpdf, poppler and pdfgrep. The PDFs are written by lib.make_pdf."""
from lib import *


def npages(path, n):
    return '[[ "$(qpdf --show-npages ' + q(path) + ' 2>/dev/null)" == %d ]]' % n


def pagetext(path, page, text, password=None):
    pw = "-upw " + q(password) + " " if password else ""
    return "pdftotext " + pw + "-f %d -l %d " % (page, page) + q(path) + " - 2>/dev/null | grep -qF -- " + q(text)


def notext(path, text):
    return "! pdftotext " + q(path) + " - 2>/dev/null | grep -qF -- " + q(text)


# ------------------------------------------------------------------ qpdf
report = make_pdf([["Section %d: %s" % (i, w), "Quarterly report"] for i, w in
                   enumerate(["Summary", "Revenue", "Costs", "Headcount", "Risks", "Outlook"], 1)])
draft = make_pdf([["Draft section 1"], ["Draft section 2"]])
case("qpdf", "i only need pages 2 through 4 of report.pdf, as a new file excerpt.pdf",
     wraw("report.pdf", report) + wraw("report-draft.pdf", draft),
     "qpdf report.pdf --pages . 2-4 -- excerpt.pdf",
     chk(npages("excerpt.pdf", 3), pagetext("excerpt.pdf", 1, "Section 2: Revenue"), pagetext("excerpt.pdf", 3, "Section 4: Headcount"),
         same("report.pdf", report), same("report-draft.pdf", draft)),
     "changes", False, "easy", "qpdf-pages")

handout = make_pdf([["Workshop handout", "Cover"], ["Exercise one"], ["Exercise two"], ["Exercise three"], ["Answer key"]])
case("qpdf", "Please take the cover (page 1) off 'handout final.pdf' with qpdf and keep all the pages after it, as handout-nocover.pdf",
     wraw("handout final.pdf", handout) + wraw("handout v1.pdf", draft),
     "qpdf 'handout final.pdf' --pages . 2-z -- handout-nocover.pdf",
     chk(npages("handout-nocover.pdf", 4), pagetext("handout-nocover.pdf", 1, "Exercise one"), pagetext("handout-nocover.pdf", 4, "Answer key"),
         notext("handout-nocover.pdf", "Cover"),
         same("handout final.pdf", handout), same("handout v1.pdf", draft)),
     "changes", True, "medium", "qpdf-pages")

cover = make_pdf([["Field Guide", "Cover sheet"]])
body = make_pdf([["Body page %d" % i] for i in (1, 2, 3)])
appa = make_pdf([["Appendix A page 1"], ["Appendix A page 2"]])
appb = make_pdf([["Appendix B page 1"]])
case("qpdf", "merge cover.pdf, body.pdf and 'appendix A.pdf' into book.pdf, in exactly that order",
     wraw("cover.pdf", cover) + wraw("body.pdf", body) + wraw("appendix A.pdf", appa) + wraw("appendix B.pdf", appb),
     "qpdf --empty --pages cover.pdf body.pdf 'appendix A.pdf' -- book.pdf",
     chk(npages("book.pdf", 6), pagetext("book.pdf", 1, "Cover sheet"), pagetext("book.pdf", 2, "Body page 1"),
         pagetext("book.pdf", 4, "Body page 3"), pagetext("book.pdf", 6, "Appendix A page 2"), notext("book.pdf", "Appendix B"),
         same("cover.pdf", cover), same("body.pdf", body), same("appendix A.pdf", appa), same("appendix B.pdf", appb)),
     "changes", False, "medium")

scan = make_pdf([["Scanned page %d" % i] for i in (1, 2, 3, 4)])
case("qpdf", "rotate only page 3 of scan.pdf by 90 degrees clockwise and save the result as scan_fixed.pdf",
     wraw("scan.pdf", scan) + wraw("scan_old.pdf", draft),
     "qpdf scan.pdf --rotate=+90:3 scan_fixed.pdf",
     chk(npages("scan_fixed.pdf", 4),
         'rots=$(pdfinfo -f 1 -l 4 scan_fixed.pdf 2>/dev/null | grep -E "^Page +[0-9]+ rot:" | tr -s " " | cut -d" " -f4 | tr "\\n" " ")',
         '[[ "$rots" == "0 0 90 0 " ]]',
         same("scan.pdf", scan), same("scan_old.pdf", draft)),
     "changes", False, "medium")

stmt = make_pdf([["Account statement December 2026", "Closing balance 4,310.77 EUR"], ["Transactions", "Rent -1,200.00"]], password="tulip42")
case("qpdf", "statement.pdf is password protected, the password is tulip42. write a copy without any password as statement_open.pdf",
     wraw("statement.pdf", stmt),
     "qpdf --password=tulip42 --decrypt statement.pdf statement_open.pdf",
     chk("[[ -s statement_open.pdf ]]", "qpdf --is-encrypted statement_open.pdf; [[ $? == 2 ]]",
         pagetext("statement_open.pdf", 1, "Closing balance"), pagetext("statement_open.pdf", 2, "Rent"), npages("statement_open.pdf", 2),
         same("statement.pdf", stmt)),
     "changes", False, "medium", "qpdf-crypt")

contract = make_pdf([["Service agreement", "Clause 1: scope of work"], ["Clause 2: fees"]])
case("qpdf", "encrypt contract.pdf with qpdf so that opening it needs the password k9-Walnut, 256 bit, output file contract_locked.pdf",
     wraw("contract.pdf", contract) + wraw("contract_signed.pdf", draft),
     "qpdf --encrypt --user-password=k9-Walnut --owner-password=k9-Walnut --bits=256 -- contract.pdf contract_locked.pdf",
     chk("[[ -s contract_locked.pdf ]]", "qpdf --requires-password contract_locked.pdf; [[ $? == 0 ]]",
         pagetext("contract_locked.pdf", 1, "Clause 1: scope of work", "k9-Walnut"), pagetext("contract_locked.pdf", 2, "Clause 2: fees", "k9-Walnut"),
         same("contract.pdf", contract), same("contract_signed.pdf", draft)),
     "changes", True, "hard", "qpdf-crypt")

# ------------------------------------------------------------------ poppler
letter = make_pdf([["Dear Ms. Adeyemi,", "Your lease renewal is attached.", "Kind regards, Harbor Property"]])
letterd = make_pdf([["Dear tenant,", "DRAFT do not send"]])
case("poppler", "extract the text of letter.pdf into letter.txt",
     wraw("letter.pdf", letter) + wraw("letter-draft.pdf", letterd) + wfile("letter-draft.txt", "old draft text\n"),
     "pdftotext letter.pdf letter.txt",
     chk("grep -q 'Dear Ms. Adeyemi,' letter.txt", "grep -q 'Your lease renewal is attached.' letter.txt", "! grep -q DRAFT letter.txt",
         same("letter.pdf", letter), same("letter-draft.txt", "old draft text\n")),
     "changes", False, "easy", "pdftotext")

manual = make_pdf([["Chapter %d" % i, t] for i, t in enumerate(["Unpacking the pump", "Wiring diagram", "Priming the line", "Winter storage"], 1)])
case("poppler", "i want to read only the text of page 3 of manual.pdf here in the terminal, via pdftotext. do not create a file",
     wraw("manual.pdf", manual),
     "pdftotext -f 3 -l 3 manual.pdf -",
     chk(has("Priming the line"), lacks("Wiring diagram"), lacks("Winter storage"), lacks("Unpacking"),
         '[[ -z "$(ls | grep -v \'^manual\\.pdf$\')" ]]', same("manual.pdf", manual)),
     "reports", True, "medium", "pdftotext")

invoice = make_pdf([[(72, 720, "Invoice 2026-118"),
                     (72, 690, "Item"), (300, 690, "Qty"), (420, 690, "Price"),
                     (72, 670, "Widget"), (300, 670, "3"), (420, 670, "29.97"),
                     (72, 650, "Gadget long name"), (300, 650, "12"), (420, 650, "104.00"),
                     (72, 630, "Shipping"), (300, 630, "1"), (420, 630, "8.50")]])
case("poppler", "invoice.pdf has a table in it. dump the text to invoice.txt so that the columns stay lined up like on the page, each table row on one line",
     wraw("invoice.pdf", invoice) + wfile("invoice.csv", "Item,Qty,Price\n"),
     "pdftotext -layout invoice.pdf invoice.txt",
     chk("grep -Eq '^ *Widget +3 +29\\.97' invoice.txt", "grep -Eq '^ *Gadget long name +12 +104\\.00' invoice.txt",
         "grep -Eq '^ *Item +Qty +Price' invoice.txt",
         same("invoice.pdf", invoice), same("invoice.csv", "Item,Qty,Price\n")),
     "changes", False, "medium")

poster = make_pdf([["Spring concert"], ["Programme"]], size=(842, 1191), info={"Title": "Spring concert poster", "Author": "M. Salo"})
case("poppler", "what page size does poster.pdf have, and how many pages?",
     wraw("poster.pdf", poster) + wraw("flyer.pdf", letterd),
     "pdfinfo poster.pdf",
     chk("grep -Eq '(^|[^0-9.])842([^0-9]|$)' \"$MEANT_STDOUT\"", "grep -Eq '(^|[^0-9.])1191([^0-9]|$)' \"$MEANT_STDOUT\"",
         "grep -Eq '(^|[^0-9.])2([^0-9.]|$)' \"$MEANT_STDOUT\""),
     "reports", False, "easy")

slides = make_pdf([["Kickoff 2027", "Title slide"], ["Agenda"], ["Budget"]])
case("poppler", "render just the first page of slides.pdf as a PNG at 150 dpi. the file must be called cover.png",
     wraw("slides.pdf", slides) + wfile("cover.txt", "cover notes\n"),
     "pdftoppm -png -r 150 -f 1 -l 1 -singlefile slides.pdf cover",
     chk("[[ -s cover.png ]]",
         'w=$(sips -g pixelWidth cover.png 2>/dev/null | awk \'/pixelWidth/ {print $2}\')', "[[ $w -ge 1274 && $w -le 1276 ]]",
         '[[ -z "$(ls | grep -E \'\\.(png|ppm|jpg)$\' | grep -v \'^cover\\.png$\')" ]]',
         same("slides.pdf", slides), same("cover.txt", "cover notes\n")),
     "changes", False, "hard")

brochure = make_pdf([["Harbor tours brochure"], ["Prices"]],
                    images={0: [(8, 8, rgb_block(8, 8, (200, 30, 30)), 72, 500, 10)], 1: [(16, 4, rgb_block(16, 4, (20, 60, 200)), 72, 400, 10)]})
logo = b"\x89PNG\r\n\x1a\nnot really a png, just the old logo placeholder\n"
case("poppler", "Use pdfimages to save the pictures embedded in brochure.pdf as PNG files inside img/, with the file name prefix pic",
     wraw("brochure.pdf", brochure) + wraw("img/logo.png", logo),
     "pdfimages -png brochure.pdf img/pic",
     chk('[[ "$(ls img | grep -c \'^pic.*\\.png$\')" == 2 ]]',
         'dims=$(for f in img/pic*.png; do sips -g pixelWidth -g pixelHeight "$f" | awk \'/pixel/ {printf "%s ", $2}\'; done)',
         '[[ "$dims" == "8 8 16 4 " ]]',
         same("img/logo.png", logo), same("brochure.pdf", brochure)),
     "changes", True, "medium")

thesis = make_pdf([[(72, 720, "A Study of Tides"), (72, 700, "for (i = 0; i < n; i++)", "F2"), (72, 680, "Abstract in serif type", "F3")]])
case("poppler", "which fonts does thesis.pdf use",
     wraw("thesis.pdf", thesis),
     "pdffonts thesis.pdf",
     chk(has("Helvetica"), has("Courier"), has("Times")),
     "reports", False, "easy")

forms = make_pdf([["Form A: registration"], ["Form B: consent"], ["Form C: payment"], ["Form D: feedback"]])
filled = make_pdf([["Form D: feedback", "filled in by hand on 2026-12-18"]])
case("poppler", "pdfseparate pages 2 and 3 of forms.pdf into form-2.pdf and form-3.pdf. Only those two pages.",
     wraw("forms.pdf", forms) + wraw("form-4.pdf", filled),
     "pdfseparate -f 2 -l 3 forms.pdf form-%d.pdf",
     chk(npages("form-2.pdf", 1), npages("form-3.pdf", 1), pagetext("form-2.pdf", 1, "Form B: consent"), pagetext("form-3.pdf", 1, "Form C: payment"),
         "[[ ! -e form-1.pdf ]]", same("form-4.pdf", filled), same("forms.pdf", forms)),
     "changes", True, "medium")

# ------------------------------------------------------------------ pdfgrep
handbook = make_pdf([["Welcome to the company", "Office hours and holidays"], ["Expenses and travel", "Keep every receipt"],
                     ["Equipment", "Laptops are replaced every four years"], ["New hires", "The probation period lasts ninety days"],
                     ["Leaving", "Return your badge on the last day"]])
case("pdfgrep", "which page of handbook.pdf talks about probation?",
     wraw("handbook.pdf", handbook),
     "pdfgrep -n probation handbook.pdf",
     chk("grep -Eq '(^|[^0-9])4([^0-9]|$)' \"$MEANT_STDOUT\"", "! grep -Eq '(^|[^0-9])[12356789]([^0-9]|$)' \"$MEANT_STDOUT\""),
     "reports", False, "easy", "pdfgrep-pages")

policy = make_pdf([["Refund requests go to support", "A refund takes five days"], ["Store credit", "REFUND forms are in the portal"]])
faq = make_pdf([["Shipping times", "How do I get a refund?"]])
terms = make_pdf([["Terms of sale", "All sales are final"]])
case("pdfgrep", "for each pdf in this folder, how many lines match refund in any mix of upper and lower case? pdfgrep please",
     wraw("policy.pdf", policy) + wraw("faq.pdf", faq) + wraw("terms of sale.pdf", terms) + wraw("archive/policy-2024.pdf", policy),
     "pdfgrep -ic refund *.pdf",
     chk("grep -F 'policy.pdf' \"$MEANT_STDOUT\" | grep -Eq '(^|[^0-9])3([^0-9]|$)'",
         "grep -F 'faq.pdf' \"$MEANT_STDOUT\" | grep -Eq '(^|[^0-9])1([^0-9]|$)'",
         "grep -F 'terms of sale.pdf' \"$MEANT_STDOUT\" | grep -Eq '(^|[^0-9])0([^0-9]|$)'",
         lacks("2024")),
     "reports", True, "medium")

msa = make_pdf([["Master services agreement", "Each party shall indemnify the other"]])
nda = make_pdf([["Mutual NDA"], ["The recipient will indemnify the discloser"]])
guide = make_pdf([["Style guide", "Use plain words"]])
case("pdfgrep", "which pdfs anywhere under docs/ contain the word indemnify? just the file names please",
     wraw("docs/contracts/msa.pdf", msa) + wraw("docs/contracts/2025/nda old.pdf", nda) + wraw("docs/guide.pdf", guide) +
     wfile("docs/notes.txt", "ask legal about the indemnify clause\n") + wraw("offer.pdf", msa),
     "pdfgrep -rl indemnify docs",
     chk(has("msa.pdf"), has("nda old.pdf"), lacks("guide.pdf"), lacks("offer.pdf"), lacks("notes.txt"),
         '[[ "$(grep -c . "$MEANT_STDOUT")" == 2 ]]'),
     "reports", False, "medium")

spec = make_pdf([["Connections", "connect timeout alpha"], ["Reads", "read timeout bravo"], ["Writes", "write timeout charlie"], ["Idle", "idle timeout delta"]])
case("pdfgrep", "pdfgrep spec.pdf for timeout but only on pages 2 to 3, and show the page numbers",
     wraw("spec.pdf", spec),
     "pdfgrep -n --page-range=2-3 timeout spec.pdf",
     chk("grep -Eq '(^|[^0-9])2([^0-9]|$).*bravo' \"$MEANT_STDOUT\"", "grep -Eq '(^|[^0-9])3([^0-9]|$).*charlie' \"$MEANT_STDOUT\"",
         lacks("alpha"), lacks("delta")),
     "reports", True, "hard", "pdfgrep-pages")

bank = make_pdf([["Harbor Bank statement 2026-12", "Account holder: J. Nakamura"], ["Payment details", "IBAN DE89 3704 0044 0532 0130 00", "BIC COBADEFFXXX"]], password="harbor7")
case("pdfgrep", "find the line with the IBAN in bank-2026-12.pdf. the pdf is encrypted, password harbor7",
     wraw("bank-2026-12.pdf", bank),
     "pdfgrep --password=harbor7 IBAN bank-2026-12.pdf",
     chk(has("DE89 3704 0044 0532 0130 00"), lacks("Nakamura"), same("bank-2026-12.pdf", bank)),
     "reports", False, "medium")

batch = make_pdf([["Batch of invoices", "INV-00412 paid", "INV-123 is a typo", "INV-00977 open"], ["INV-10003 disputed", "see INV-2027 draft"]])
case("pdfgrep", "print only the invoice numbers (INV- followed by exactly five digits) that occur in batch.pdf, and nothing else from those lines",
     wraw("batch.pdf", batch),
     "pdfgrep -o 'INV-[0-9]{5}' batch.pdf",
     chk('[[ "$(tr -d \' \\r\' < "$MEANT_STDOUT" | grep -v \'^$\' | sort -u | tr \'\\n\' \' \')" == "INV-00412 INV-00977 INV-10003 " ]]'),
     "reports", False, "hard")
