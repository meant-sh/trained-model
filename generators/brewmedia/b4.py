"""Batch 4: librsvg, media-info, tesseract, ghostscript, figlet."""
import hashlib

from common import absent, case, dims, kind_is, pixel
from lib import put, q, same, same_text, text


def svg(width, height, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}">\n{body}\n</svg>\n')


LOGO = svg(100, 50, '  <rect x="10" y="10" width="80" height="30" fill="#c0392b"/>')
LOGO_DARK = svg(100, 50, '  <rect x="10" y="10" width="80" height="30" fill="#222222"/>')
ICON = svg(64, 32, '  <rect width="64" height="32" fill="#2471a3"/>\n  <circle cx="32" cy="16" r="10" fill="#f4d03f"/>')
BADGE = svg(40, 40, '  <circle cx="20" cy="20" r="18" fill="#1e8449"/>')
TILE = svg(120, 60, '  <rect width="120" height="60" fill="#7d3c98"/>')
CHART = svg(200, 120, '  <rect x="20" y="60" width="30" height="50" fill="#2e86c1"/>\n'
                       '  <rect x="70" y="30" width="30" height="80" fill="#cb4335"/>')
STICKER = svg(60, 60, '  <circle cx="30" cy="30" r="20" fill="#d35400"/>')


def pdf_pages(path, count):
    return f'[[ "$(pdfinfo {q(path)} 2>/dev/null | awk \'/^Pages:/ {{print $2}}\')" == {count} ]] || exit 1'


def is_pdf(path):
    return f'[[ "$(head -c 5 {q(path)} 2>/dev/null)" == "%PDF-" ]] || exit 1'


def pdf_text(path, pattern):
    """The text of the PDF, on one line, matches the extended regular expression."""
    return f'pdftotext {q(path)} - 2>/dev/null | tr "\\n\\f" "  " | grep -Eq {q(pattern)} || exit 1'


def no_pdf_text(path, pattern):
    return f'! pdftotext {q(path)} - 2>/dev/null | grep -Eq {q(pattern)} || exit 1'


# ------------------------------------------------------------------ librsvg

case("librsvg",
     "Please render logo.svg to logo.png using rsvg-convert.",
     [text("logo.svg", LOGO, "202611011000"), text("logo-dark.svg", LOGO_DARK, "202611011001"),
      put("blocks_80x60.png", "logo-old.png", "202601011000")],
     "rsvg-convert logo.svg -o logo.png",
     [kind_is("logo.png", "PNG"), dims("logo.png", "100x50"), pixel("logo.png", 50, 25, (192, 57, 43), 4),
      same_text("logo.svg", LOGO), same("blocks_80x60.png", "logo-old.png"), absent("logo-dark.png")],
     "changes", True, "easy")

case("librsvg",
     "icon.svg -> png 256 px wide, same proportions, name it icon-256.png",
     [text("icon.svg", ICON, "202610011000"), text("icon-alt.svg", BADGE, "202610011001"),
      put("solid_grey_32x32.png", "icon-32.png", "202610011002")],
     "rsvg-convert -w 256 icon.svg -o icon-256.png",
     [kind_is("icon-256.png", "PNG"), dims("icon-256.png", "256x128"),
      pixel("icon-256.png", 10, 10, (36, 113, 163), 4),
      same_text("icon.svg", ICON), same("solid_grey_32x32.png", "icon-32.png")],
     "changes", False, "easy", "rsvg-size")

case("librsvg",
     "rsvg-convert badge.svg at 2x zoom into badge@2x.png",
     [text("badge.svg", BADGE, "202609011000"),
      put("solid_teal_32x32.png", "badge.png", "202609011001")],
     "rsvg-convert -z 2 badge.svg -o badge@2x.png",
     [kind_is("badge@2x.png", "PNG"), dims("badge@2x.png", "80x80"),
      pixel("badge@2x.png", 40, 40, (30, 132, 73), 4),
      same_text("badge.svg", BADGE), same("solid_teal_32x32.png", "badge.png")],
     "changes", True, "medium", "rsvg-size")

case("librsvg",
     "render tile.svg to exactly 200x200 pixels even though it is not square, as tile-200.png",
     [text("tile.svg", TILE, "202608011000"), text("tile-wide.svg", CHART, "202608011001")],
     "rsvg-convert -w 200 -h 200 tile.svg -o tile-200.png",
     [kind_is("tile-200.png", "PNG"), dims("tile-200.png", "200x200"),
      # Stretched, the purple fill reaches the bottom edge; letterboxed it would not.
      pixel("tile-200.png", 100, 190, (125, 60, 152), 4),
      same_text("tile.svg", TILE), same_text("tile-wide.svg", CHART)],
     "changes", False, "hard", "rsvg-size")

case("librsvg",
     "i need chart.svg as a pdf (chart.pdf), rsvg-convert should do it",
     [text("chart.svg", CHART, "202607011000"),
      text("chart.csv", "month,sales\njan,50\nfeb,80\n", "202607011001")],
     "rsvg-convert -f pdf chart.svg -o chart.pdf",
     [is_pdf("chart.pdf"), pdf_pages("chart.pdf", 1),
      same_text("chart.svg", CHART), same_text("chart.csv", "month,sales\njan,50\nfeb,80\n")],
     "changes", True, "easy")

case("librsvg",
     "I would like sticker.svg as sticker.png, but with white background and not transparent.",
     [text("sticker.svg", STICKER, "202606011000"),
      put("solid_orange_32x32.png", "sticker-small.png", "202606011001")],
     "rsvg-convert -b white sticker.svg -o sticker.png",
     [kind_is("sticker.png", "PNG"), dims("sticker.png", "60x60"),
      pixel("sticker.png", 2, 2, (255, 255, 255), 3), pixel("sticker.png", 30, 30, (211, 84, 0), 4),
      same_text("sticker.svg", STICKER), same("solid_orange_32x32.png", "sticker-small.png")],
     "changes", False, "hard")

# ------------------------------------------------------------------ media-info

case("media-info",
     "run mediainfo on trailer.mp4 so i can see the codecs and the frame size",
     [put("v3s.mp4", "trailer.mp4", "202611011000"),
      put("v3s_mpeg4.mkv", "trailer-old.mkv", "202601011000")],
     "mediainfo trailer.mp4",
     ['grep -Eiq "AVC|h\\.?264" "$MEANT_STDOUT" || exit 1',
      'grep -Eiq "AAC" "$MEANT_STDOUT" || exit 1',
      'tr "\\n" " " < "$MEANT_STDOUT" | grep -Eq "(^|[^0-9])64[^0-9]+48([^0-9]|$)" || exit 1',
      '! grep -Eiq "matroska" "$MEANT_STDOUT" || exit 1'],
     "reports", True, "easy")

case("media-info",
     "print only WIDTHxHEIGHT for holiday.mp4, for example 1920x1080, and nothing else",
     [put("v4s_noaudio.mp4", "holiday.mp4", "202612241000"),
      put("v2s_noaudio.mp4", "holiday-teaser.mp4", "202612241001")],
     "mediainfo --Inform='Video;%Width%x%Height%' holiday.mp4",
     ['[[ "$(tr -d " \\t\\r" < "$MEANT_STDOUT" | grep -v "^$")" == 96x54 ]] || exit 1'],
     "reports", False, "medium", "mi-inform")

case("media-info",
     "only the frame rate of dashcam.mp4, via mediainfo",
     [put("v3s_12fps_noaudio.mp4", "dashcam.mp4", "202612011000"),
      put("v2s_noaudio.mp4", "dashcam-rear.mp4", "202612011001")],
     "mediainfo --Inform='Video;%FrameRate%' dashcam.mp4",
     ['tr -d " \\t\\r" < "$MEANT_STDOUT" | grep -v "^$" | grep -Eixq "12(\\.0+|/1)?(fps)?" || exit 1'],
     "reports", True, "hard", "mi-inform")

case("media-info",
     "mediainfo as JSON for 'ep 01.mkv', saved to ep01.json",
     [put("v3s_mpeg4.mkv", "ep 01.mkv", "202611151000"),
      text("ep01.nfo", "Episode 1: Pilot\n", "202611151001")],
     "mediainfo --Output=JSON 'ep 01.mkv' > ep01.json",
     ['jq -e \'[.media.track[]."@type"] | index("Video") != null\' ep01.json >/dev/null 2>&1 || exit 1',
      'jq -r \'.media.track[] | select(."@type" == "Video") | .Format\' ep01.json 2>/dev/null | grep -qi "MPEG-4" || exit 1',
      same("v3s_mpeg4.mkv", "ep 01.mkv"), same_text("ep01.nfo", "Episode 1: Pilot\n")],
     "changes", True, "hard")

case("media-info",
     "what's the audio sample rate of narration.m4a?",
     [put("a2s.m4a", "narration.m4a", "202610151000"),
      put("sine_1s_8k_mono.wav", "narration-take1.wav", "202610141000")],
     "mediainfo --Inform='Audio;%SamplingRate%' narration.m4a",
     # Tools such as ffprobe print the stream summary on stderr, so read both.
     ['cat "$MEANT_STDOUT" "$MEANT_STDERR" | grep -Eiq "22[ ,]?050|22[.,]05 ?k" || exit 1'],
     "reports", False, "easy")

case("media-info",
     "mediainfo: for each mp4 in renders/ print the file name and its duration in milliseconds, one line per file",
     ["mkdir -p renders",
      put("v2s_noaudio.mp4", "renders/intro.mp4", "202609011000"),
      put("v4s_noaudio.mp4", "renders/main cut.mp4", "202609011001"),
      text("renders/notes.txt", "main cut still needs color\n", "202609011002")],
     "mediainfo --Inform='General;%FileName%.%FileExtension% %Duration%\\n' renders/*.mp4",
     ['grep "intro" "$MEANT_STDOUT" | grep -Eq "(^|[^0-9.])2000(\\.0+)?([^0-9]|$)" || exit 1',
      'grep "main cut" "$MEANT_STDOUT" | grep -Eq "(^|[^0-9.])4000(\\.0+)?([^0-9]|$)" || exit 1'],
     "reports", True, "hard")

# ------------------------------------------------------------------ tesseract

case("tesseract",
     "run tesseract on receipt.png, the text should land in receipt.txt",
     [put("ocr_receipt.png", "receipt.png", "202611011000"),
      put("ocr_other.png", "receipt-2.png", "202611011001")],
     "tesseract receipt.png receipt",
     ['grep -q "Corner Bakery" receipt.txt 2>/dev/null || exit 1',
      'grep -Eq "TOTAL +20\\.50" receipt.txt || exit 1',
      absent("receipt.txt.txt"), absent("receipt-2.txt"),
      same("ocr_receipt.png", "receipt.png"), same("ocr_other.png", "receipt-2.png")],
     "changes", True, "easy", "tess-out")

case("tesseract",
     "ocr sign.png and just print the text in the terminal, dont create any file",
     [put("ocr_sign.png", "sign.png", "202610011000"),
      text("sign-notes.txt", "photo taken at gate B\n", "202610011001")],
     "tesseract sign.png stdout",
     ['grep -qi "Parking reserved" "$MEANT_STDOUT" || exit 1',
      'grep -qi "visitors only" "$MEANT_STDOUT" || exit 1',
      '[[ "$(ls -A | wc -l | tr -d " ")" == 2 ]] || exit 1'],
     "reports", False, "easy", "tess-out")

case("tesseract",
     "Please OCR letter.png into a searchable PDF named letter.pdf.",
     [put("ocr_letter.png", "letter.png", "202609011000"),
      text("letter.txt", "old transcription, unchecked\n", "202608011000")],
     "tesseract letter.png letter pdf",
     ['[[ "$(head -c 5 letter.pdf 2>/dev/null)" == "%PDF-" ]] || exit 1',
      pdf_text("letter.pdf", "permit was approved"),
      absent("letter.pdf.pdf"),
      same("ocr_letter.png", "letter.png"), same_text("letter.txt", "old transcription, unchecked\n")],
     "changes", False, "medium", "tess-out")

case("tesseract",
     "tesseract label.png, it is one single line of text so use the single-line page segmentation mode, print to stdout",
     [put("ocr_label.png", "label.png", "202608011000"),
      put("ocr_other.png", "label-back.png", "202608011001")],
     "tesseract label.png stdout --psm 7",
     ['grep -q "Batch 7 Lavender Honey" "$MEANT_STDOUT" || exit 1',
      '! grep -qi "draft" "$MEANT_STDOUT" || exit 1'],
     "reports", True, "hard")

case("tesseract",
     "read the number on meter.png and print it. allow digits only, it is a single line",
     [put("ocr_meter.png", "meter.png", "202607011000"),
      text("meter-log.csv", "date,reading\n2026-06-01,0047990\n", "202606011000")],
     "tesseract meter.png stdout --psm 7 -c tessedit_char_whitelist=0123456789",
     ['grep -q "0048213" "$MEANT_STDOUT" || exit 1'],
     "reports", False, "hard")

case("tesseract",
     "need the word boxes of page.png as TSV from tesseract, output file page.tsv",
     [put("ocr_page.png", "page.png", "202606011000"),
      put("ocr_other.png", "page-2.png", "202606011001")],
     "tesseract page.png page tsv",
     ['head -1 page.tsv 2>/dev/null | grep -q "conf" || exit 1',
      'grep -q "committee" page.tsv || exit 1',
      # Every word row has twelve tab-separated columns.
      '[[ "$(awk -F"\\t" \'$NF == "garden" {print NF}\' page.tsv | head -1)" == 12 ]] || exit 1',
      absent("page.tsv.tsv"), same("ocr_page.png", "page.png"), same("ocr_other.png", "page-2.png")],
     "changes", True, "hard")

# ------------------------------------------------------------------ ghostscript

REPORT_PS = """%!PS-Adobe-3.0
%%Pages: 2
/Helvetica findfont 18 scalefont setfont
72 700 moveto (Quarterly report) show
showpage
/Helvetica findfont 18 scalefont setfont
72 700 moveto (Appendix) show
showpage
"""
FLYER_PS = """%!PS-Adobe-3.0
%%Pages: 1
/Helvetica-Bold findfont 24 scalefont setfont
72 650 moveto (Garage sale Saturday) show
showpage
"""
GS = "gs -q -dNOPAUSE -dBATCH"

case("ghostscript",
     "ps2pdf report.ps please, the default output name is fine",
     [text("report.ps", REPORT_PS, "202611011000"), text("report-draft.ps", FLYER_PS, "202610011000")],
     "ps2pdf report.ps",
     [is_pdf("report.pdf"), pdf_pages("report.pdf", 2), pdf_text("report.pdf", "Quarterly report.*Appendix"),
      same_text("report.ps", REPORT_PS), same_text("report-draft.ps", FLYER_PS), absent("report-draft.pdf")],
     "changes", True, "easy", "gs-ps2pdf")

case("ghostscript",
     "flyer.ps to flyer.pdf, must be PDF version 1.4 for the print shop",
     [text("flyer.ps", FLYER_PS, "202610011000"), text("flyer-notes.txt", "print 200 copies, A5\n", "202610011001")],
     "ps2pdf -dCompatibilityLevel=1.4 flyer.ps flyer.pdf",
     ['[[ "$(head -c 8 flyer.pdf 2>/dev/null)" == "%PDF-1.4" ]] || exit 1',
      pdf_pages("flyer.pdf", 1), pdf_text("flyer.pdf", "Garage sale Saturday"),
      same_text("flyer.ps", FLYER_PS)],
     "changes", False, "medium", "gs-ps2pdf")

case("ghostscript",
     "ghostscript: merge part1.pdf and part2.pdf into combined.pdf, in that order",
     [put("two_pages_a.pdf", "part1.pdf", "202609011000"), put("two_pages_b.pdf", "part2.pdf", "202609011001"),
      put("one_page_c.pdf", "part3.pdf", "202609011002"),
      put("minutes.pdf", "part1 (draft).pdf", "202608011000")],
     f"{GS} -sDEVICE=pdfwrite -sOutputFile=combined.pdf part1.pdf part2.pdf",
     [is_pdf("combined.pdf"), pdf_pages("combined.pdf", 4),
      pdf_text("combined.pdf", "ALPHA.*BRAVO.*CHARLIE.*DELTA"), no_pdf_text("combined.pdf", "ECHO|Budget"),
      same("two_pages_a.pdf", "part1.pdf"), same("two_pages_b.pdf", "part2.pdf"),
      same("one_page_c.pdf", "part3.pdf"), same("minutes.pdf", "part1 (draft).pdf")],
     "changes", True, "hard")

case("ghostscript",
     "with gs, pull pages 2 to 3 of manual.pdf into excerpt.pdf",
     [put("four_pages.pdf", "manual.pdf", "202608011000"),
      put("three_pages.pdf", "manual-old.pdf", "202508011000")],
     f"{GS} -sDEVICE=pdfwrite -dFirstPage=2 -dLastPage=3 -sOutputFile=excerpt.pdf manual.pdf",
     [is_pdf("excerpt.pdf"), pdf_pages("excerpt.pdf", 2),
      pdf_text("excerpt.pdf", "Chapter two Wiring.*Chapter three Testing"),
      no_pdf_text("excerpt.pdf", "Setup|Repair"),
      same("four_pages.pdf", "manual.pdf"), same("three_pages.pdf", "manual-old.pdf")],
     "changes", True, "hard", "gs-pages")

case("ghostscript",
     "render only page 2 of handbook.pdf to a png at 72 dpi, call it handbook-p2.png",
     [put("three_pages.pdf", "handbook.pdf", "202607011000"),
      put("blocks_80x60.png", "handbook-cover.png", "202607011001")],
     f"{GS} -sDEVICE=png16m -r72 -dFirstPage=2 -dLastPage=2 -sOutputFile=handbook-p2.png handbook.pdf",
     [kind_is("handbook-p2.png", "PNG"), dims("handbook-p2.png", "300x150"),
      # Each page has a black square in a different place: on page 2 it is at x 80 to 100,
      # 10 to 30 points above the bottom edge. Page 1 has it at x 20 to 40.
      pixel("handbook-p2.png", 90, 130, (0, 0, 0), 40), pixel("handbook-p2.png", 30, 130, (255, 255, 255), 40),
      same("three_pages.pdf", "handbook.pdf"), same("blocks_80x60.png", "handbook-cover.png")],
     "changes", False, "hard", "gs-pages")

case("ghostscript",
     "use ghostscript to dump the text of minutes.pdf to the terminal",
     [put("minutes.pdf", "minutes.pdf", "202606011000"),
      put("one_page_c.pdf", "minutes-agenda.pdf", "202606011001")],
     f"{GS} -sDEVICE=txtwrite -sOutputFile=- minutes.pdf",
     ['grep -q "Budget approved unanimously" "$MEANT_STDOUT" || exit 1',
      'grep -q "Next meeting on the ninth" "$MEANT_STDOUT" || exit 1',
      '! grep -q "ECHO" "$MEANT_STDOUT" || exit 1'],
     "reports", True, "hard")

# ------------------------------------------------------------------ figlet

def figlet_stdout(command):
    """The output equals what this figlet command prints, ignoring trailing blanks."""
    return (f'diff <(sed "s/[[:space:]]*$//" "$MEANT_STDOUT") <({command} | sed "s/[[:space:]]*$//") '
            f'>/dev/null 2>&1 || exit 1')


case("figlet",
     "figlet Deploy Done",
     [text("deploy.log", "step 1 ok\nstep 2 ok\n", "202611011000")],
     "figlet Deploy Done",
     ['[[ -s "$MEANT_STDOUT" ]] || exit 1', figlet_stdout("figlet Deploy Done")],
     "reports", True, "easy", "fig-style")

case("figlet",
     "print Build OK as a big ascii banner in the slant font",
     [text("build.log", "compiled 214 files\n", "202610011000")],
     "figlet -f slant 'Build OK'",
     ['[[ -s "$MEANT_STDOUT" ]] || exit 1', figlet_stdout("figlet -f slant 'Build OK'")],
     "reports", False, "easy", "fig-style")

case("figlet",
     "ascii art banner of the word RELEASE, centered, width 100 columns",
     [text("RELEASE.md", "# Release checklist\n- tag\n- announce\n", "202609011000")],
     "figlet -c -w 100 RELEASE",
     ['[[ -s "$MEANT_STDOUT" ]] || exit 1', figlet_stdout("figlet -c -w 100 RELEASE")],
     "reports", False, "hard", "fig-style")

case("figlet",
     "figlet the text in title.txt and save the result in banner.txt",
     [text("title.txt", "Field Notes", "202608011000"),
      text("banner-old.txt", "=== FIELD NOTES ===\n", "202508011000")],
     "figlet < title.txt > banner.txt",
     ['[[ -s banner.txt ]] || exit 1',
      'diff <(sed "s/[[:space:]]*$//" banner.txt) <(figlet "Field Notes" | sed "s/[[:space:]]*$//") >/dev/null 2>&1 || exit 1',
      same_text("title.txt", "Field Notes"), same_text("banner-old.txt", "=== FIELD NOTES ===\n")],
     "changes", True, "medium")

CHANGELOG = "# Changelog\n\n## v2.4.0\n- faster sync\n- fixed the login loop\n"
CHANGELOG_SHA = hashlib.sha256(CHANGELOG.encode()).hexdigest()

case("figlet",
     "append a banner that says v2.4.1 in the small font to the end of CHANGELOG.md",
     [text("CHANGELOG.md", CHANGELOG, "202607011000"),
      text("CHANGELOG.old.md", "# Changelog\n\n## v1.0.0\n- first release\n", "202507011000")],
     "figlet -f small v2.4.1 >> CHANGELOG.md",
     # The five lines that were there must still lead the file, and the banner must follow them.
     [f'[[ "$(head -n 5 CHANGELOG.md | shasum -a 256 | cut -d" " -f1)" == {CHANGELOG_SHA} ]] || exit 1',
      'diff <(tail -n +6 CHANGELOG.md | sed "s/[[:space:]]*$//" | grep -v "^$") '
      '<(figlet -f small v2.4.1 | sed "s/[[:space:]]*$//" | grep -v "^$") >/dev/null 2>&1 || exit 1',
      '[[ "$(wc -l < CHANGELOG.md)" -gt 7 ]] || exit 1',
      same_text("CHANGELOG.old.md", "# Changelog\n\n## v1.0.0\n- first release\n")],
     "changes", False, "hard")

case("figlet",
     "figlet 'Night Shift Backup' in the banner font without it wrapping onto a second block, give it 200 columns",
     [text("backup.cron", "0 2 * * * /usr/local/bin/backup.sh\n", "202606011000")],
     "figlet -f banner -w 200 'Night Shift Backup'",
     ['[[ -s "$MEANT_STDOUT" ]] || exit 1', figlet_stdout("figlet -f banner -w 200 'Night Shift Backup'")],
     "reports", True, "hard")
