"""Cases for bat, pandoc and shellcheck."""
from lib import OUT, build, case, check, has, hasnt, keep, norx, q, rx, same

# -------------------------------------------------------------------- bat

go = "".join("// step %02d of the pipeline\n" % i for i in range(1, 31))
files = {"main.go": go, "main_test.go": "// step 15 of the tests\n"}
case(
    "bat", True, "easy",
    "bat lines 10 to 20 of main.go",
    build(files),
    "bat -r 10:20 main.go",
    check(OUT, has("step 10 of"), has("step 15 of the pipeline"), has("step 20 of"), hasnt("step 09"), hasnt("step 21"), hasnt("tests")),
    "reports",
    wrong="bat -r 10 main.go",
    alt="sed -n '10,20p' main.go",
    group="bat-range",
)

docker = "".join("RUN echo layer-%02d\n" % i for i in range(1, 13))
files = {"Dockerfile": docker, "Dockerfile.dev": "RUN echo layer-dev\n"}
case(
    "bat", True, "easy",
    "with bat show just the first 5 lines of Dockerfile",
    build(files),
    "bat -r :5 Dockerfile",
    check(OUT, has("layer-01"), has("layer-05"), hasnt("layer-06"), hasnt("layer-dev")),
    "reports",
    wrong="bat -r 5: Dockerfile",
    alt="head -n 5 Dockerfile",
    group="bat-range",
)

notes = "milk\neggs\n\nflour and sugar\nbutter\n"
files = {"notes.txt": notes, "notes-old.txt": "salt\n"}
case(
    "bat", True, "easy",
    "bat notes.txt with the line numbers in front of each line and no other decoration",
    build(files),
    "bat -n notes.txt",
    check(
        OUT,
        rx(r"^[[:space:]]*1[^0-9a-z]+milk$"),
        rx(r"^[[:space:]]*2[^0-9a-z]+eggs$"),
        rx(r"^[[:space:]]*4[^0-9a-z]+flour and sugar$"),
        rx(r"^[[:space:]]*5[^0-9a-z]+butter$"),
        hasnt("salt"),
    ),
    "reports",
    wrong="bat -p notes.txt",
    alt="cat -n notes.txt",
)

mk = "all: build\n\nbuild:\n\tcc -o app main.c  \n    strip app\n"
files = {"rules.mk": mk}
case(
    "bat", False, "medium",
    "rules.mk fails with 'missing separator'. print it so that the invisible characters show up and I can tell the tabs from the spaces",
    build(files),
    "bat -A rules.mk",
    check(
        "raw=$(cat \"$MEANT_STDOUT\")",
        has("all:", "raw"),
        has("strip", "raw"),
        "[[ \"$raw\" == *$'\\t'* ]] && exit 1",
        "[[ $(grep -c '' \"$MEANT_STDOUT\") -ge 5 ]] || exit 1",
        keep(files, "rules.mk"),
    ),
    "reports",
    wrong="bat -p rules.mk",
    alt="cat -et rules.mk",
)

settings = '{\n  "theme": "dark",\n  "fontSize": 13,\n  "wrap": true\n}\n'
files = {"settings.txt": settings, "settings.bak": "{}\n"}
case(
    "bat", True, "hard",
    "bat settings.txt highlighted as json, and force the colours on because the output is being redirected",
    build(files),
    "bat -l json --color=always settings.txt",
    check(
        OUT,
        has('"theme"'),
        has("13"),
        # Counts the different 256-colour foreground codes (ESC [ 38;5;N m).
        # Plain text gets one colour, highlighted JSON gets several.
        "[[ $(grep -oE $'\\x1b\\\\[38;5;[0-9]+m' \"$MEANT_STDOUT\" | sort -u | wc -l) -ge 2 ]] || exit 1",
    ),
    "reports",
    wrong="bat --color=always settings.txt",
    alt="bat --language=json -f settings.txt",
)

old = "".join("marker_line_%02d = %d\n" % (i, i) for i in range(1, 41))
new = old.replace("marker_line_20 = 20\n", "retries = 5\n")
case(
    "bat", True, "hard",
    "with bat, show only the part of app.py that changed since the last commit",
    "git init -q -b main\n"
    + build({"app.py": old, "other.py": "x = 1\n"})
    + "git add -A\ngit -c user.name=Sam -c user.email=sam@example.com commit -q -m 'initial version'\n"
    + build({"app.py": new}, stamp="202403111200"),
    "bat -d app.py",
    check(OUT, has("retries = 5"), hasnt("marker_line_02"), hasnt("marker_line_38"), same("app.py", new)),
    "reports",
    wrong="bat app.py",
    alt="git diff app.py",
)

# ----------------------------------------------------------------- pandoc

notes_md = "# Meeting notes\n\nAttendees:\n\n- Priya\n- Tomasz\n\nNext meeting is on **Thursday**.\n"
files = {"notes.md": notes_md, "notes-old.md": "# Old notes\n", "notes.txt": "scratch\n"}
case(
    "pandoc", False, "easy",
    "convert notes.md to html",
    build(files),
    "pandoc notes.md -o notes.html",
    check(
        "[[ -f notes.html ]] || exit 1",
        "grep -q '<h1' notes.html || exit 1",
        "grep -q 'Meeting notes' notes.html || exit 1",
        "grep -q '<li>Priya' notes.html || exit 1",
        "grep -q '<strong>Thursday</strong>' notes.html || exit 1",
        keep(files, "notes.md", "notes-old.md", "notes.txt"),
    ),
    "changes",
    wrong="pandoc notes.md",
    alt="pandoc -f markdown -t html notes.md > notes.html",
    group="pandoc-html",
)

report_md = "## Revenue\n\nRevenue grew by 12 percent.\n\n## Costs\n\nCosts were flat.\n"
files = {"report.md": report_md, "report-q2.md": "## Old\n"}
case(
    "pandoc", False, "medium",
    "Turn report.md into a complete standalone web page, report.html, whose title is Q3 Report.",
    build(files),
    "pandoc -s --metadata title='Q3 Report' report.md -o report.html",
    check(
        "grep -qi '<html' report.html || exit 1",
        "grep -q '<title>Q3 Report</title>' report.html || exit 1",
        "grep -q 'Revenue grew by 12 percent' report.html || exit 1",
        keep(files, "report.md", "report-q2.md"),
    ),
    "changes",
    wrong="pandoc report.md -o report.html",
    alt="pandoc --standalone -M title='Q3 Report' -o report.html report.md",
    group="pandoc-html",
)

guide_md = "---\ntitle: User guide\n---\n\n# Installation\n\nUnpack the archive.\n\n# Configuration\n\nEdit the settings file.\n\n# Troubleshooting\n\nRead the log.\n"
files = {"guide.md": guide_md, "guide-draft.md": "# Draft\n"}
case(
    "pandoc", True, "medium",
    "pandoc guide.md to a standalone guide.html that has a table of contents",
    build(files),
    "pandoc -s --toc guide.md -o guide.html",
    check(
        "grep -qi '<html' guide.html || exit 1",
        "grep -q 'href=\"#installation\"' guide.html || exit 1",
        "grep -q 'href=\"#troubleshooting\"' guide.html || exit 1",
        "grep -q 'Unpack the archive' guide.html || exit 1",
        keep(files, "guide.md", "guide-draft.md"),
    ),
    "changes",
    wrong="pandoc -s guide.md -o guide.html",
    alt="pandoc --standalone --table-of-contents -o guide.html guide.md",
    group="pandoc-html",
)

page = '<html><head><title>Release</title></head><body>\n<h1>Release notes</h1>\n<p>This build is <strong>stable</strong>. Read the <a href="https://example.com/docs">docs</a>.</p>\n<ul><li>faster startup</li><li>smaller download</li></ul>\n</body></html>\n'
files = {"page.html": page, "page-old.html": "<p>old</p>\n"}
case(
    "pandoc", True, "medium",
    "use pandoc to convert page.html to github flavored markdown, saved as page.md",
    build(files),
    "pandoc -f html -t gfm page.html -o page.md",
    check(
        "grep -q '^# Release notes' page.md || exit 1",
        "grep -qF '**stable**' page.md || exit 1",
        "grep -qF '[docs](https://example.com/docs)' page.md || exit 1",
        "grep -qE '^[-*] faster startup' page.md || exit 1",
        "grep -q '<' page.md && exit 1",
        keep(files, "page.html", "page-old.html"),
    ),
    "changes",
    wrong="pandoc page.html -o page.txt",
    alt="pandoc page.html -t gfm > page.md",
)

proposal = "# Budget overview\n\nWe ask for **two** new laptops.\n\n- one for design\n- one for support\n"
files = {"proposal.md": proposal, "proposal-v1.md": "# Old budget\n"}
case(
    "pandoc", False, "easy",
    "i need proposal.md as a word document",
    build(files),
    "pandoc proposal.md -o proposal.docx",
    check(
        "doc=$(unzip -p proposal.docx word/document.xml 2>/dev/null)",
        has("Budget overview", "doc"),
        has("one for support", "doc"),
        hasnt("# Budget", "doc"),
        hasnt("**", "doc"),
        keep(files, "proposal.md", "proposal-v1.md"),
    ),
    "changes",
    wrong="textutil -convert docx proposal.md",
    alt="pandoc -f markdown -t docx -o proposal.docx proposal.md",
)

memo = "Memo for all staff\n\nThe office closes at noon on Friday.\nPlease lock the supply room.\n"
case(
    "pandoc", False, "medium",
    "what does memo.docx say? print it as plain text",
    build({"memo.txt": memo, "agenda.txt": "Agenda for Monday\n"})
    + "textutil -convert docx memo.txt -output memo.docx\ntextutil -convert docx agenda.txt -output agenda.docx\nrm memo.txt agenda.txt\n",
    "pandoc -t plain memo.docx",
    check(OUT, has("Memo for all staff"), has("closes at noon on Friday"), has("lock the supply room"), hasnt("Agenda"), hasnt("<")),
    "reports",
    wrong="pandoc -t html memo.docx",
    alt="pandoc memo.docx -t plain",
)

files = {
    "chapters/00-draft.md": "# Scrapped ideas\n\nDo not publish this part.\n",
    "chapters/01-intro.md": "# Introduction\n\nWelcome aboard.\n",
    "chapters/02-setup.md": "# Setup\n\nPlug in the device.\n",
    "chapters/03-usage.md": "# Usage\n\nPress the green button.\n",
}
case(
    "pandoc", True, "hard",
    "pandoc: combine chapters/01-intro.md, chapters/02-setup.md and chapters/03-usage.md, in that order, into one epub called handbook.epub with the title Handbook",
    build(files),
    "pandoc --metadata title=Handbook -o handbook.epub chapters/01-intro.md chapters/02-setup.md chapters/03-usage.md",
    check(
        "opf=$(unzip -p handbook.epub '*.opf' 2>/dev/null)",
        # The title element may carry attributes, so allow anything up to the >.
        rx("<dc:title[^>]*>Handbook</dc:title>", "opf"),
        "body=$(unzip -p handbook.epub '*.xhtml' 2>/dev/null)",
        has("Welcome aboard", "body"),
        has("Plug in the device", "body"),
        has("Press the green button", "body"),
        hasnt("Do not publish", "body"),
        keep(files, *files),
    ),
    "changes",
    wrong="pandoc --metadata title=Handbook -o handbook.epub chapters/*.md",
    alt="pandoc -M title=Handbook chapters/01-intro.md chapters/02-setup.md chapters/03-usage.md -o handbook.epub",
)

# ------------------------------------------------------------- shellcheck

files = {"deploy.sh": "#!/bin/bash\nTARGET=$1\nrm -rf $TARGET/build\n", "deploy.md": "how to deploy\n"}
case(
    "shellcheck", False, "easy",
    "can you lint deploy.sh for the usual shell scripting mistakes?",
    build(files),
    "shellcheck deploy.sh",
    check(OUT, has("SC2086"), keep(files, "deploy.sh")),
    "reports",
    wrong="zsh -n deploy.sh",
    alt="shellcheck -f gcc deploy.sh",
)

files = {
    "backup.sh": "#!/bin/bash\ncp $1 /tmp/backup\n",
    "count.sh": "#!/bin/bash\nlimit=5\nif [ \"$1\" > 5 ]; then\n  echo big\nfi\n",
    "notes.txt": "not a script\n",
}
case(
    "shellcheck", True, "medium",
    "run shellcheck on all the .sh files here but show only the error severity findings, I don't care about warnings or style notes",
    build(files),
    "shellcheck -S error *.sh",
    check(OUT, has("SC2071"), hasnt("SC2034"), hasnt("SC2086")),
    "reports",
    wrong="shellcheck *.sh",
    alt="shellcheck --severity=error backup.sh count.sh",
)

files = {"build.sh": "#!/bin/sh\ncd $1\nmake\n", "build.log": "ok\n"}
case(
    "shellcheck", False, "medium",
    "lint build.sh and print the findings gcc style, one per line as file:line:column: message",
    build(files),
    "shellcheck -f gcc build.sh",
    check(OUT, rx(r"^build\.sh:[0-9]+:[0-9]+: (note|warning|error): .*SC2086")),
    "reports",
    wrong="shellcheck build.sh",
    alt="shellcheck --format=gcc build.sh",
)

files = {"run.sh": "#!/bin/bash\nname=world\ncount=3\necho Hello $1\n", "run.txt": "notes\n"}
case(
    "shellcheck", False, "medium",
    "check run.sh for problems but leave the SC2086 findings out of the report",
    build(files),
    "shellcheck -e SC2086 run.sh",
    check(OUT, has("SC2034"), hasnt("SC2086")),
    "reports",
    wrong="shellcheck run.sh",
    alt="shellcheck --exclude=SC2086 run.sh",
)

files = {"helpers.inc": "files=(*.txt)\nfor f in \"${files[@]}\"; do\n  cp $f backup/\ndone\n", "helpers.md": "docs\n"}
case(
    "shellcheck", True, "medium",
    "helpers.inc has no shebang line. shellcheck it as a bash script.",
    build(files),
    "shellcheck -s bash helpers.inc",
    check(OUT, has("SC2086"), hasnt("SC2148"), hasnt("SC3030")),
    "reports",
    wrong="shellcheck helpers.inc",
    alt="shellcheck --shell=bash helpers.inc",
    group="shellcheck-shell",
)

files = {"portable.inc": "greet() {\n  if [[ -n \"$1\" ]]; then\n    echo \"hi $1\"\n  fi\n}\n", "portable.md": "docs\n"}
case(
    "shellcheck", True, "medium",
    "check portable.inc with shellcheck as plain POSIX sh. it has no shebang",
    build(files),
    "shellcheck -s sh portable.inc",
    check(OUT, has("SC3010"), hasnt("SC2148")),
    "reports",
    wrong="shellcheck -s bash portable.inc",
    alt="shellcheck --shell=sh portable.inc",
    group="shellcheck-shell",
)
