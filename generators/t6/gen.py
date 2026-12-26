"""Generate the t6 cases: make folders safely and copy into many folders.

Each c() call is one case: the request, the starting files, the reference,
one plausible wrong command and one alternative right command. Paths are
relative to the current folder unless they start with ~/ (the home folder).
A trailing slash means an empty folder.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import write_all

JOB = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

specs = []


def c(req, entries, ref, wrong, alt, kind="changes", **opts):
    """Record one case spec."""
    placed = [e[2:] if e.startswith("~/") else "work/" + e for e in entries]
    specs.append(dict(request=req, entries=placed, ref=ref, wrong=wrong, alt=alt, kind=kind, **opts))


def loop(dirs, body):
    return f"for d in {dirs}; do {body}; done"


# --- a new path with more than one level ---
c("make a folder src/components/buttons", ["package.json", "README.md"],
  "mkdir -p src/components/buttons", "mkdir src/components/buttons", "mkdir -p src/components && mkdir src/components/buttons")
c("create the directory var/log/app here", ["app.py", "var.txt"],
  "mkdir -p var/log/app", "mkdir var/log/app", "mkdir -p var/log/app/")
c("I need a folder called archive/2025/q4/raw", ["archive/2024/q4/sales.csv", "archive/index.txt"],
  "mkdir -p archive/2025/q4/raw", "mkdir archive/2025/q4/raw", "mkdir -p archive/2025/q4 && mkdir archive/2025/q4/raw")
c("new folder: Client Files/Acme Corp/Contracts", ["Client Files.xlsx", "notes.txt"],
  "mkdir -p 'Client Files/Acme Corp/Contracts'", "mkdir -p Client Files/Acme Corp/Contracts", 'mkdir -p "Client Files/Acme Corp/Contracts"')
c("set up notes/meetings/2026/may for me pls", ["notes.md", "todo.md"],
  "mkdir -p notes/meetings/2026/may", "mkdir notes/meetings/2026/may", "mkdir -p notes/meetings/2026 && mkdir notes/meetings/2026/may")
c("mkdir for assets/fonts/woff2, the assets folder is already there", ["assets/logo.svg", "index.html"],
  "mkdir -p assets/fonts/woff2", "mkdir assets/fonts/woff2", "mkdir assets/fonts && mkdir assets/fonts/woff2")
c("Could you create a nested folder path build/release/macos/arm64?", ["Makefile", "src/main.c"],
  "mkdir -p build/release/macos/arm64", "mkdir build/release/macos/arm64", "mkdir -p build/release/macos/arm64/")
c("add folder tests/fixtures/json", ["tests/fixtures/users.yaml", "tests/test_api.py", "fixtures.md"],
  "mkdir -p tests/fixtures/json", "mkdir tests fixtures json", "mkdir tests/fixtures/json")

# --- several folders under a parent that does not exist yet ---
c("start a project folder called webapp with src, tests and docs inside", ["webapp-notes.txt", "old-site/index.html"],
  "mkdir -p webapp/{src,tests,docs}", "mkdir webapp/{src,tests,docs}", "mkdir -p webapp/src webapp/tests webapp/docs")
c("create folders raw, clean and final under a new folder called data", ["download.py", "data.md"],
  "mkdir -p data/{raw,clean,final}", "mkdir -p data raw clean final", "mkdir data && mkdir data/raw data/clean data/final")
c("make a course folder with subfolders lectures, homework, exams, and readings", ["syllabus.pdf"],
  "mkdir -p course/{lectures,homework,exams,readings}", "mkdir course/{lectures,homework,exams,readings}",
  "mkdir -p course/lectures course/homework course/exams course/readings")
c("i want album/ with front back and inserts folders in it", ["cover.psd", "tracklist.txt"],
  "mkdir -p album/{front,back,inserts}", "mkdir album/{front,back,inserts}", "mkdir album && mkdir album/front album/back album/inserts")
c("Set up 'Tax Return 2025' containing folders named Receipts, Forms and Correspondence", ["Tax Return 2024/Forms/1040.pdf"],
  "mkdir -p 'Tax Return 2025'/{Receipts,Forms,Correspondence}", "mkdir -p Tax Return 2025/{Receipts,Forms,Correspondence}",
  "mkdir -p 'Tax Return 2025/Receipts' 'Tax Return 2025/Forms' 'Tax Return 2025/Correspondence'")
c("under a new top folder named infra, add terraform, ansible, and scripts directories", ["deploy.sh", "infra.md"],
  "mkdir -p infra/{terraform,ansible,scripts}", "mkdir infra/{terraform,ansible,scripts}", "mkdir infra infra/terraform infra/ansible infra/scripts")
c("need dirs bin lib and include inside a new prefix called local", ["configure", "localhost.txt"],
  "mkdir -p local/{bin,lib,include}", "mkdir local/{bin,lib,include}", "mkdir -p local/bin local/lib local/include")
c("create podcast/episodes, podcast/artwork and podcast/transcripts", ["intro.wav"],
  "mkdir -p podcast/{episodes,artwork,transcripts}", "mkdir podcast/{episodes,artwork,transcripts}",
  "mkdir -p podcast/episodes podcast/artwork podcast/transcripts")

# --- ranges and nested lists ---
c("make a 2026 folder with a subfolder for every month, 01 through 12", ["2025/12/summary.txt", "calendar.ics"],
  "mkdir -p 2026/{01..12}", ["mkdir -p 2026/{1..12}", "mkdir 2026/{01..12}"], "mkdir 2026 && mkdir 2026/{01..12}")
c("create photos/2024 and photos/2025, each with raw and edited inside", ["import.sh"],
  "mkdir -p photos/{2024,2025}/{raw,edited}", "mkdir photos/{2024,2025}/{raw,edited}",
  "mkdir -p photos/2024/raw photos/2024/edited photos/2025/raw photos/2025/edited")
c("folders week1 to week8 inside a new folder called semester", ["week0.txt"],
  "mkdir -p semester/week{1..8}", ["mkdir semester/week{1..8}", "mkdir -p semester/week{01..08}"], "mkdir semester && mkdir semester/week{1..8}")
c("set up site with css, js and img, and inside img put icons and photos", ["site.zip", "draft.html"],
  "mkdir -p site/{css,js,img/{icons,photos}}", "mkdir site/{css,js,img/{icons,photos}}",
  "mkdir -p site/css site/js site/img/icons site/img/photos")
c("make chapters/ch01 through chapters/ch10", ["outline.md", "ch00-preface.md"],
  "mkdir -p chapters/ch{01..10}", ["mkdir -p chapters/ch{1..10}", "mkdir chapters/ch{01..10}"], "mkdir chapters && mkdir chapters/ch{01..10}")
c("for each of dev, staging and prod I need env/<name>/config and env/<name>/secrets", ["env.example", "deploy.yml"],
  "mkdir -p env/{dev,staging,prod}/{config,secrets}", "mkdir env/{dev,staging,prod}/{config,secrets}",
  "for e in dev staging prod; do mkdir -p env/$e/config env/$e/secrets; done")
c("under reports make 2025 and 2026, each with Q1 to Q4", ["reports/2024/Q4/final.pdf", "reports/readme.txt"],
  "mkdir -p reports/{2025,2026}/Q{1..4}", "mkdir reports/{2025,2026}/Q{1..4}",
  "mkdir -p reports/2025/Q{1..4} reports/2026/Q{1..4}")

# --- make the folder, then put files in it ---
c("move report.csv into exports/2026 (create the folder if it's not there)", ["report.csv", "exports/2026/jan.csv", "exports/2025/dec.csv", "report-old.csv"],
  "mkdir -p exports/2026 && mv report.csv exports/2026/", "mkdir exports/2026 && mv report.csv exports/2026/",
  "mkdir -p exports/2026; mv report.csv exports/2026/report.csv")
c("move all the .log files into a new folder logs/old", ["app.log", "error.log", "access.log", "app.conf", "logbook.txt"],
  "mkdir -p logs/old && mv *.log logs/old/", ["mv *.log logs/old/", "mkdir logs/old && mv *.log logs/old/"],
  "mkdir -p logs/old; for f in *.log; do mv \"$f\" logs/old/; done")
c("move the jpg files into sorted/photos, that folder may not exist yet", ["IMG_01.jpg", "IMG_02.jpg", "IMG_01.png", "sorted/docs/a.pdf"],
  "mkdir -p sorted/photos && mv *.jpg sorted/photos/", ["mkdir -p sorted/photos && cp *.jpg sorted/photos/", "mv *.jpg sorted/"],
  "mkdir -p sorted/photos && mv IMG_01.jpg IMG_02.jpg sorted/photos")
c("copy config.yml to backups/daily, make that folder if needed", ["config.yml", "config.local.yml", "backups/daily/config-monday.yml", "backups/weekly/config.yml"],
  "mkdir -p backups/daily && cp config.yml backups/daily/", "mkdir backups/daily && cp config.yml backups/daily/",
  "mkdir -p backups/daily && cp config.yml backups/daily/config.yml")
c("stash draft-1.md, draft-2.md and draft-3.md away in a new folder old/drafts", ["draft-1.md", "draft-2.md", "draft-3.md", "draft-4.md", "final.md"],
  "mkdir -p old/drafts && mv draft-1.md draft-2.md draft-3.md old/drafts/", ["mkdir old/drafts && mv draft-1.md draft-2.md draft-3.md old/drafts/", "mkdir -p old/drafts && mv draft-*.md old/drafts/"],
  "mkdir -p old/drafts && mv draft-{1,2,3}.md old/drafts/")
c("Move 'Q3 summary.pptx' into a new folder Presentations/2026/Board", ["Q3 summary.pptx", "Q2 summary.pptx", "Presentations.txt"],
  "mkdir -p Presentations/2026/Board && mv 'Q3 summary.pptx' Presentations/2026/Board/", "mv 'Q3 summary.pptx' Presentations/2026/Board",
  'mkdir -p Presentations/2026/Board && mv "Q3 summary.pptx" Presentations/2026/Board')
c("copy all the pdfs here into print/queue - the queue folder may be missing", ["flyer.pdf", "menu.pdf", "menu.indd", "print/done/poster.pdf"],
  "mkdir -p print/queue && cp *.pdf print/queue/", ["cp *.pdf print/queue", "mkdir -p print/queue && mv *.pdf print/queue/"],
  "mkdir -p print/queue; cp flyer.pdf menu.pdf print/queue/")
c("move sketch.png to art/wip, not sure that folder exists", ["sketch.png", "sketch-v1.png", "art/wip/thumbnail.png", "art/done/logo.png"],
  "mkdir -p art/wip && mv sketch.png art/wip/", "mkdir art/wip && mv sketch.png art/wip/", "mkdir -p art/wip && mv sketch.png art/wip/sketch.png")
c("file the three invoices (invoice-101.pdf, invoice-102.pdf, invoice-103.pdf) under accounting/2026/invoices, which doesn't exist yet",
  ["invoice-101.pdf", "invoice-102.pdf", "invoice-103.pdf", "invoice-template.pdf", "quote-104.pdf"],
  "mkdir -p accounting/2026/invoices && mv invoice-101.pdf invoice-102.pdf invoice-103.pdf accounting/2026/invoices/",
  ["mkdir -p accounting/2026/invoices && mv invoice-*.pdf accounting/2026/invoices/", "mkdir accounting/2026/invoices && mv invoice-10?.pdf accounting/2026/invoices/"],
  "mkdir -p accounting/2026/invoices && mv invoice-10{1,2,3}.pdf accounting/2026/invoices/")
c("tuck notes.txt into archive/notes (new folder)", ["notes.txt", "notes-2.txt", "archive.zip"],
  "mkdir -p archive/notes && mv notes.txt archive/notes/", ["mv notes.txt archive/notes", "mkdir archive/notes && mv notes.txt archive/notes/"],
  "mkdir -p archive/notes && mv notes.txt archive/notes/notes.txt")

# --- some of the folders may already exist ---
c("make sure the folders cache and logs exist under build", ["build/cache/index.bin", "build/app.o", "build.sh"],
  "mkdir -p build/cache build/logs", "mkdir build/cache build/logs", "mkdir -p build/{cache,logs}", status0=True)
c("I need folders logs, tmp and out here, one or two may already be there", ["logs/run-1.log", "out.txt", "main.go"],
  "mkdir -p logs tmp out", "mkdir logs tmp out", "mkdir -p {logs,tmp,out}", status0=True)
c("make sure there's an uploads folder and a thumbnails folder inside public", ["public/uploads/avatar.png", "public/index.html"],
  "mkdir -p public/uploads public/thumbnails", "mkdir public/uploads public/thumbnails", "mkdir -p public/{uploads,thumbnails}", status0=True)
c("create input, output and scratch directories if they're missing", ["output/result-1.json", "pipeline.py", "input.sample"],
  "mkdir -p input output scratch", "mkdir input output scratch", "mkdir -p {input,output,scratch}", status0=True)
c("set up the usual folders again: docs, src, test. don't complain about ones that exist", ["src/lib.rs", "Cargo.toml"],
  "mkdir -p docs src test", "mkdir docs src test", "mkdir -p {docs,src,test}", status0=True)

# --- one new folder, nothing in the way ---
c("make a folder called drafts", ["draft.txt", "essay.md"], "mkdir drafts", "touch drafts", "mkdir -p drafts")
c("new folder named 'Summer Trip'", ["Summer.txt", "Winter Trip/plan.md"], "mkdir 'Summer Trip'", "mkdir Summer Trip", 'mkdir -p "Summer Trip"')
c("create three folders: red, green, blue", ["palette.txt"], "mkdir red green blue", "mkdir red/green/blue", "mkdir -p red green blue")
c("add a directory called vendor here", ["go.mod", "main.go"], "mkdir vendor", "mkdir -p vendor/vendor", "mkdir -p vendor")

# --- copy one file into every folder here ---
ALT_EACH = lambda cp: loop("*(/)", cp.replace('"$d"', '"$d/"'))
c("copy README.md into every folder here", ["README.md", "alpha/a.py", "beta/b.py", "gamma/c.py", "setup.cfg"],
  loop("*/", 'cp README.md "$d"'), "cp README.md */", ALT_EACH('cp README.md "$d"'))
c("put a copy of .editorconfig in each subfolder", [".editorconfig", "cli/main.rs", "core/lib.rs", "docs/intro.md", "Cargo.toml"],
  loop("*/", 'cp .editorconfig "$d"'), "cp .editorconfig */", ALT_EACH('cp .editorconfig "$d"'))
c("each directory in here needs its own copy of LICENSE", ["LICENSE", "LICENSE.old", "plugin-a/x.js", "plugin-b/y.js"],
  loop("*/", 'cp LICENSE "$d"'), ["cp LICENSE */", loop("*/", 'cp LICENSE* "$d"')], ALT_EACH('cp LICENSE "$d"'))
c("copy 'Style Guide.pdf' into all of the folders in this directory", ["Style Guide.pdf", "Print Ads/ad1.ai", "Web Banners/b1.png", "Social/post.png"],
  loop("*/", "cp 'Style Guide.pdf' \"$d\""), "cp 'Style Guide.pdf' */", ALT_EACH("cp 'Style Guide.pdf' \"$d\""))
c("distribute rubric.docx to every student folder here (every folder is a student)", ["rubric.docx", "roster.csv", "amara/essay.docx", "bjorn/essay.docx", "chen/essay.docx", "dalia/essay.docx"],
  loop("*/", 'cp rubric.docx "$d"'), "cp rubric.docx */", ALT_EACH('cp rubric.docx "$d"'))
c("can you drop logo.png into each of the folders?", ["logo.png", "logo@2x.png", "ios/Info.plist", "android/build.gradle", "web/index.html"],
  loop("*/", 'cp logo.png "$d"'), ["cp logo.png */", loop("*/", 'mv logo.png "$d"')], ALT_EACH('cp logo.png "$d"'))
c("cp Makefile to all subdirs", ["Makefile", "lib1/a.c", "lib2/b.c", "lib3/c.c", "lib-notes.txt"],
  loop("*/", 'cp Makefile "$d"'), ["cp Makefile */", "cp Makefile lib1/"], ALT_EACH('cp Makefile "$d"'))
c("Every subfolder should get the current version of settings.json, overwrite the one they have",
  ["settings.json", "east/settings.json", "east/data.db", "west/data.db", "north/settings.json"],
  loop("*/", 'cp settings.json "$d"'), [loop("*/", 'cp -n settings.json "$d"'), "cp settings.json */"], ALT_EACH('cp settings.json "$d"'))
c("give each folder a copy of checklist.txt", ["checklist.txt", "Site A/photos.zip", "Site B/photos.zip", "summary.txt"],
  loop("*/", 'cp checklist.txt "$d"'), "cp checklist.txt */", ALT_EACH('cp checklist.txt "$d"'))
c("I have header.html here; copy it into every directory in the current folder", ["header.html", "footer.html", "blog/post.html", "shop/cart.html", "about/team.html"],
  loop("*/", 'cp header.html "$d"'), ["cp header.html */", loop("*/", 'cp *.html "$d"')], ALT_EACH('cp header.html "$d"'))

# --- copy into every folder inside a named folder ---
def find_alt(parent, body):
    return f"find {parent} -mindepth 1 -maxdepth 1 -type d -exec {body} {{}} \\;"

c("copy terms.pdf into each client's folder in clients", ["terms.pdf", "clients/acme/contract.pdf", "clients/acme/old/v1.pdf", "clients/globex/contract.pdf", "clients/list.txt", "internal/memo.txt"],
  loop("clients/*/", 'cp terms.pdf "$d"'), ["cp terms.pdf clients/*/", loop("*/", 'cp terms.pdf "$d"'), "cp terms.pdf clients/"], find_alt("clients", "cp terms.pdf"))
c("each project folder in projects needs a copy of .gitignore", [".gitignore", "projects/blog/app.rb", "projects/shop/app.rb", "projects/wiki/app.rb", "scratch/x.rb"],
  loop("projects/*/", 'cp .gitignore "$d"'), ["cp .gitignore projects/*/", "cp .gitignore projects/"], find_alt("projects", "cp .gitignore"))
c("put template.tex in each chapter folder inside chapters (only the chapter folders, not folders inside them)", ["template.tex", "chapters/01-intro/text.tex", "chapters/02-methods/text.tex", "chapters/02-methods/figs/a.pdf", "chapters/order.txt"],
  loop("chapters/*/", 'cp template.tex "$d"'), ["cp template.tex chapters/*/", loop("chapters/**/*(/)", 'cp template.tex "$d"')], find_alt("chapters", "cp template.tex"))
c("copy docker-compose.yml to every service directory inside services", ["docker-compose.yml", "services/auth/main.go", "services/billing/main.go", "services/mail/main.go", "services/README.md", "tools/gen.go"],
  loop("services/*/", 'cp docker-compose.yml "$d"'), ["cp docker-compose.yml services/*/", loop("*/", 'cp docker-compose.yml "$d"')], find_alt("services", "cp docker-compose.yml"))
c("all folders directly inside 'Shared Drives' should get a copy of 'READ ME FIRST.txt'", ["READ ME FIRST.txt", "Shared Drives/Finance Team/q1.xlsx", "Shared Drives/Legal/nda.docx", "Shared Drives/Legal/Archive/old.docx", "My Drive/me.txt"],
  loop("'Shared Drives'/*/", "cp 'READ ME FIRST.txt' \"$d\""), ["cp 'READ ME FIRST.txt' 'Shared Drives'/*/", "cp 'READ ME FIRST.txt' 'Shared Drives'/"],
  find_alt("'Shared Drives'", "cp 'READ ME FIRST.txt'"))
c("there's a tsconfig.base.json inside packages; copy it into each package folder under packages", ["packages/tsconfig.base.json", "packages/ui/index.ts", "packages/utils/index.ts", "packages/api/index.ts", "apps/web/index.ts"],
  loop("packages/*/", 'cp packages/tsconfig.base.json "$d"'), ["cp packages/tsconfig.base.json packages/*/", loop("*/", 'cp packages/tsconfig.base.json "$d"')],
  find_alt("packages", "cp packages/tsconfig.base.json"))
c("under courses, every course folder should have syllabus-template.md", ["syllabus-template.md", "courses/bio101/notes.md", "courses/chem201/notes.md", "courses/chem201/labs/l1.md", "admin/budget.md"],
  loop("courses/*/", 'cp syllabus-template.md "$d"'), ["cp syllabus-template.md courses/*/", "cp syllabus-template.md courses/"], find_alt("courses", "cp syllabus-template.md"))

# --- copy into folders named in the request ---
c("copy LICENSE into api, web and cli", ["LICENSE", "api/main.go", "web/app.js", "cli/cmd.go", "docs/index.md"],
  loop("api web cli", 'cp LICENSE "$d/"'), ["cp LICENSE api web cli", loop("*/", 'cp LICENSE "$d"')], "cp LICENSE api/ && cp LICENSE web/ && cp LICENSE cli/")
c("put conftest.py in both tests/unit and tests/integration", ["conftest.py", "tests/unit/test_a.py", "tests/integration/test_b.py", "tests/e2e/test_c.py"],
  loop("tests/unit tests/integration", 'cp conftest.py "$d/"'), ["cp conftest.py tests/unit tests/integration", loop("tests/*/", 'cp conftest.py "$d"')],
  "cp conftest.py tests/unit/ && cp conftest.py tests/integration/")
c("copy brand.css to the marketing and blog folders only", ["brand.css", "marketing/index.html", "blog/index.html", "shop/index.html", "admin/index.html"],
  loop("marketing blog", 'cp brand.css "$d/"'), ["cp brand.css marketing blog", loop("*/", 'cp brand.css "$d"')], "cp brand.css marketing/; cp brand.css blog/")
c("the folders north, south, east need a copy of survey.csv each (not west)", ["survey.csv", "north/a.csv", "south/b.csv", "east/c.csv", "west/d.csv"],
  loop("north south east", 'cp survey.csv "$d/"'), ["cp survey.csv north south east", loop("*/", 'cp survey.csv "$d"')],
  "cp survey.csv north/ && cp survey.csv south/ && cp survey.csv east/")
c("copy env.sample into frontend and backend", ["env.sample", "frontend/package.json", "backend/requirements.txt", "infra/main.tf"],
  loop("frontend backend", 'cp env.sample "$d/"'), ["cp env.sample frontend backend", loop("*/", 'cp env.sample "$d"')], "cp env.sample frontend/ && cp env.sample backend/")
c("duplicate cover.jpg into 'Disc 1' and 'Disc 2'", ["cover.jpg", "Disc 1/01.flac", "Disc 2/01.flac", "Bonus/01.flac"],
  loop("'Disc 1' 'Disc 2'", 'cp cover.jpg "$d/"'), ["cp cover.jpg 'Disc 1' 'Disc 2'", loop("*/", 'cp cover.jpg "$d"')], "cp cover.jpg 'Disc 1/' && cp cover.jpg 'Disc 2/'")

# --- copy into folders that match a name pattern ---
c("copy invoice-template.docx into each folder whose name starts with client-", ["invoice-template.docx", "client-acme/a.txt", "client-zen/b.txt", "client-list.txt", "internal/c.txt"],
  loop("client-*/", 'cp invoice-template.docx "$d"'), ["cp invoice-template.docx client-*/", loop("*/", 'cp invoice-template.docx "$d"')],
  loop("client-*(/)", 'cp invoice-template.docx "$d/"'))
c("every folder ending in -service should get a copy of healthcheck.sh", ["healthcheck.sh", "auth-service/run.sh", "mail-service/run.sh", "shared/util.sh", "old-service.tar"],
  loop("*-service/", 'cp healthcheck.sh "$d"'), ["cp healthcheck.sh *-service/", loop("*/", 'cp healthcheck.sh "$d"')],
  loop("*-service(/)", 'cp healthcheck.sh "$d/"'))
c("copy notes-template.md into all the 2026-* folders", ["notes-template.md", "2026-01/log.md", "2026-02/log.md", "2025-12/log.md", "2026-plan.md"],
  loop("2026-*/", 'cp notes-template.md "$d"'), ["cp notes-template.md 2026-*/", loop("*/", 'cp notes-template.md "$d"')],
  loop("2026-*(/)", 'cp notes-template.md "$d/"'))
c("put shared.config in each of the app folders (app-ios, app-android, app-web and any other app-*)", ["shared.config", "app-ios/a.swift", "app-android/a.kt", "app-web/a.ts", "app-tv/a.ts", "apps.md", "backend/a.go"],
  loop("app-*/", 'cp shared.config "$d"'), ["cp shared.config app-*/", loop("app-ios app-android app-web", 'cp shared.config "$d/"')],
  loop("app-*(/)", 'cp shared.config "$d/"'))
c("copy grading.xlsx into the section folders, they're all named sec-something", ["grading.xlsx", "sec-a/roster.csv", "sec-b/roster.csv", "sec-c/roster.csv", "staff/notes.txt", "sec-notes.txt"],
  loop("sec-*/", 'cp grading.xlsx "$d"'), ["cp grading.xlsx sec-*/", loop("*/", 'cp grading.xlsx "$d"')],
  loop("sec-*(/)", 'cp grading.xlsx "$d/"'))

# --- copy under a new name into each folder ---
c("copy template.md into every folder here as README.md", ["template.md", "tool-a/run.sh", "tool-b/run.sh", "tool-c/run.sh"],
  loop("*/", 'cp template.md "${d}README.md"'), [loop("*/", 'cp template.md "$d"'), "cp template.md */README.md"], loop("*(/)", 'cp template.md "$d/README.md"'))
c("each folder under sites needs a config.yml, copied from default-config.yml", ["default-config.yml", "sites/berlin/index.html", "sites/oslo/index.html", "sites/map.txt", "drafts/x.html"],
  loop("sites/*/", 'cp default-config.yml "${d}config.yml"'), [loop("sites/*/", 'cp default-config.yml "$d"'), loop("*/", 'cp default-config.yml "${d}config.yml"')],
  loop("sites/*(/)", 'cp default-config.yml "$d/config.yml"'))
c("copy sample.env to .env in each of the folders here", ["sample.env", "worker/job.py", "scheduler/cron.py", "gateway/proxy.py"],
  loop("*/", 'cp sample.env "${d}.env"'), [loop("*/", 'cp sample.env "$d"'), "cp sample.env */.env"], loop("*(/)", 'cp sample.env "$d/.env"'))
c("put a copy of blank.ipynb in every folder in labs, named notebook.ipynb", ["blank.ipynb", "labs/lab1/data.csv", "labs/lab2/data.csv", "labs/lab3/data.csv", "labs/schedule.txt"],
  loop("labs/*/", 'cp blank.ipynb "${d}notebook.ipynb"'), [loop("labs/*/", 'cp blank.ipynb "$d"'), "cp blank.ipynb labs/notebook.ipynb"],
  loop("labs/*(/)", 'cp blank.ipynb "$d/notebook.ipynb"'))

# --- copy into each folder without replacing what is there ---
c("copy settings.default.json into every folder as settings.json, but leave folders that already have a settings.json alone",
  ["settings.default.json", "kiosk-1/settings.json", "kiosk-1/log.txt", "kiosk-2/log.txt", "kiosk-3/log.txt"],
  loop("*/", 'cp -n settings.default.json "${d}settings.json"'), loop("*/", 'cp settings.default.json "${d}settings.json"'),
  loop("*/", '[[ -e "${d}settings.json" ]] || cp settings.default.json "${d}settings.json"'))
c("give each subfolder a copy of .prettierrc unless it already has its own", [".prettierrc", "admin/.prettierrc", "admin/a.ts", "store/b.ts", "site/c.ts"],
  loop("*/", 'cp -n .prettierrc "$d"'), [loop("*/", 'cp .prettierrc "$d"'), "cp -n .prettierrc */"], loop("*/", '[[ -e "$d.prettierrc" ]] || cp .prettierrc "$d"'))
c("copy notes.txt into each folder under teams, don't overwrite any notes.txt that's already there",
  ["notes.txt", "teams/red/notes.txt", "teams/red/plan.md", "teams/blue/plan.md", "teams/green/plan.md", "teams/all.md"],
  loop("teams/*/", 'cp -n notes.txt "$d"'), [loop("teams/*/", 'cp notes.txt "$d"'), loop("*/", 'cp -n notes.txt "$d"')],
  loop("teams/*/", '[[ -e "${d}notes.txt" ]] || cp notes.txt "$d"'))
c("add CODEOWNERS to every folder here that doesn't have one yet (copy the one in this directory)",
  ["CODEOWNERS", "payments/CODEOWNERS", "payments/x.go", "search/y.go", "feed/z.go", "CODEOWNERS.md"],
  loop("*/", 'cp -n CODEOWNERS "$d"'), [loop("*/", 'cp CODEOWNERS "$d"'), "cp -n CODEOWNERS */"], loop("*/", '[[ -e "${d}CODEOWNERS" ]] || cp CODEOWNERS "$d"'))

# --- make a folder inside every folder ---
c("make an assets folder inside every folder here", ["landing/index.html", "pricing/index.html", "pricing/assets/hero.png", "docs/index.html", "robots.txt"],
  loop("*/", 'mkdir -p "${d}assets"'), ["mkdir -p */assets", "mkdir -p assets"], loop("*(/)", 'mkdir -p "$d/assets"'))
c("each folder under modules should have a tests directory", ["modules/auth/auth.py", "modules/auth/tests/test_auth.py", "modules/cart/cart.py", "modules/search/search.py", "modules/__init__.py", "tests/conftest.py"],
  loop("modules/*/", 'mkdir -p "${d}tests"'), ["mkdir -p modules/*/tests", "mkdir -p modules/tests", loop("*/", 'mkdir -p "${d}tests"')],
  loop("modules/*(/)", 'mkdir -p "$d/tests"'))
c("add img/thumbs to every gallery folder in galleries", ["galleries/paris/img/01.jpg", "galleries/rome/cover.jpg", "galleries/tokyo/cover.jpg", "galleries/index.html"],
  loop("galleries/*/", 'mkdir -p "${d}img/thumbs"'), [loop("galleries/*/", 'mkdir "${d}img/thumbs"'), "mkdir -p galleries/img/thumbs"],
  loop("galleries/*(/)", 'mkdir -p "$d/img/thumbs"'))
c("create a 'To Review' subfolder in each of the folders here", ["Chapter 1/draft.docx", "Chapter 2/draft.docx", "Chapter 3/draft.docx", "notes.txt"],
  loop("*/", 'mkdir -p "${d}To Review"'), ["mkdir -p 'To Review'", loop("*/", 'mkdir -p ${d}To Review')], loop("*(/)", 'mkdir -p "$d/To Review"'))
c("in every one of the year folders (2023, 2024, 2025) make q1 q2 q3 q4", ["2023/summary.txt", "2024/summary.txt", "2025/q1/jan.txt", "2022/summary.txt"],
  "mkdir -p {2023,2024,2025}/q{1..4}", ["mkdir {2023,2024,2025}/q{1..4}", "mkdir -p 2023 2024 2025 q1 q2 q3 q4", loop("*/", 'mkdir -p "$d"q{1..4}')],
  loop("2023 2024 2025", 'mkdir -p "$d"/q1 "$d"/q2 "$d"/q3 "$d"/q4'), status0=True)

# --- make the path, then create or copy a file at it ---
c("create an empty file at src/app/models/user.py", ["src/app/__init__.py", "setup.py"],
  "mkdir -p src/app/models && touch src/app/models/user.py", "touch src/app/models/user.py", "mkdir -p src/app/models && : > src/app/models/user.py")
c("back up all the csv files here to backup/2026/june", ["sales.csv", "returns.csv", "sales.xlsx", "backup/2026/may/sales.csv"],
  "mkdir -p backup/2026/june && cp *.csv backup/2026/june/", ["cp *.csv backup/2026/june/", "mkdir -p backup/2026/june && mv *.csv backup/2026/june/"],
  "mkdir -p backup/2026/june && cp sales.csv returns.csv backup/2026/june")
c("start a file docs/adr/0001-record-decisions.md, empty for now", ["docs/index.md", "README.md"],
  "mkdir -p docs/adr && touch docs/adr/0001-record-decisions.md", "touch docs/adr/0001-record-decisions.md", "mkdir -p docs/adr; : > docs/adr/0001-record-decisions.md")
c("save a copy of schema.sql as db/migrations/001_init.sql", ["schema.sql", "seed.sql", "db.md"],
  "mkdir -p db/migrations && cp schema.sql db/migrations/001_init.sql", ["cp schema.sql db/migrations/001_init.sql", "mkdir -p db/migrations && mv schema.sql db/migrations/001_init.sql"],
  "mkdir -p db/migrations; cp schema.sql db/migrations/001_init.sql")
c("copy en.json to i18n/locales/fr/fr.json", ["en.json", "i18n/README.md", "de.json"],
  "mkdir -p i18n/locales/fr && cp en.json i18n/locales/fr/fr.json", ["cp en.json i18n/locales/fr/fr.json", "mkdir -p i18n/locales/fr && cp en.json i18n/locales/fr/"],
  "mkdir -p i18n/locales/fr; cp en.json i18n/locales/fr/fr.json")

# --- several files, or a whole folder, into each folder ---
c("copy both header.tex and footer.tex into each folder here", ["header.tex", "footer.tex", "body.tex", "report-a/main.tex", "report-b/main.tex"],
  loop("*/", 'cp header.tex footer.tex "$d"'), ["cp header.tex footer.tex */", loop("*/", 'cp *.tex "$d"')], loop("*(/)", 'cp header.tex footer.tex "$d/"'))
c("copy the templates folder into every folder under sites", ["templates/base.html", "templates/partials/nav.html", "sites/alpha/index.html", "sites/beta/index.html", "sites/notes.txt"],
  loop("sites/*/", 'cp -R templates "$d"'), ["cp -R templates sites/*/", "cp -R templates sites/", loop("sites/*/", 'cp -R templates/ "$d"')],
  loop("sites/*(/)", 'cp -R templates "$d/templates"'))
c("every folder here should get all the .yml files from this directory", ["lint.yml", "ci.yml", "notes.md", "repo-one/x.txt", "repo-two/y.txt", "repo-three/z.txt"],
  loop("*/", 'cp *.yml "$d"'), ["cp *.yml */", loop("*/", 'cp * "$d"')], loop("*(/)", 'cp lint.yml ci.yml "$d/"'))
c("copy the fonts directory into each of brochure, poster and flyer", ["fonts/Inter.ttf", "fonts/italic/Inter-Italic.ttf", "brochure/a.indd", "poster/b.indd", "flyer/c.indd", "banner/d.indd"],
  loop("brochure poster flyer", 'cp -R fonts "$d/"'), ["cp -R fonts brochure poster flyer", loop("*/", 'cp -R fonts "$d"'), loop("brochure poster flyer", 'cp fonts/* "$d/"')],
  "cp -R fonts brochure/ && cp -R fonts poster/ && cp -R fonts flyer/")

# --- every folder at every depth ---
c("drop a copy of NOTICE.txt into every folder under vendor, at every level", ["NOTICE.txt", "vendor/libpng/src/png.c", "vendor/zlib/zlib.h", "vendor/zlib/contrib/minizip/zip.c", "src/main.c"],
  loop("vendor/**/*(/)", 'cp NOTICE.txt "$d/"'), [loop("vendor/*/", 'cp NOTICE.txt "$d"'), "cp NOTICE.txt vendor/**/"],
  "find vendor -mindepth 1 -type d -exec cp NOTICE.txt {} \\;")
c("put a copy of index.html in all folders and subfolders of public, however deep (not public itself)", ["index.html", "public/css/site.css", "public/img/icons/x.svg", "public/js/vendor/lib/a.js", "private/key.txt"],
  loop("public/**/*(/)", 'cp index.html "$d/"'), [loop("public/*/", 'cp index.html "$d"'), "find public -type d -exec cp index.html {} \\;"],
  "find public -mindepth 1 -type d -exec cp index.html {} \\;")

# --- one target folder: a plain copy is enough ---
c("copy style.css into the theme folder", ["style.css", "theme/base.css", "plugins/x.css", "build/out.css"],
  "cp style.css theme/", loop("*/", 'cp style.css "$d"'), "cp style.css theme/style.css")
c("copy agenda.md into meetings", ["agenda.md", "meetings/2026-05-01.md", "archive/agenda.md"],
  "cp agenda.md meetings/", [loop("*/", 'cp agenda.md "$d"'), "mv agenda.md meetings/"], "cp agenda.md meetings/agenda.md")
c("put a copy of photo-12.jpg in the 'Best Of' folder", ["photo-12.jpg", "photo-13.jpg", "Best Of/photo-03.jpg", "Rejects/photo-09.jpg"],
  "cp photo-12.jpg 'Best Of/'", ["cp photo-12.jpg Best Of/", loop("*/", 'cp photo-12.jpg "$d"')], 'cp photo-12.jpg "Best Of/photo-12.jpg"')

# --- the same skills under the home folder ---
c("make Invoices/2026 in my Documents with a folder for each quarter, Q1 to Q4", ["~/Documents/Invoices/2025/Q4/inv-88.pdf", "invoice-draft.pdf", "notes.txt"],
  "mkdir -p ~/Documents/Invoices/2026/Q{1..4}", ["mkdir -p Documents/Invoices/2026/Q{1..4}", "mkdir -p ~/Documents/Invoices/2026"],
  "mkdir -p ~/Documents/Invoices/2026/Q1 ~/Documents/Invoices/2026/Q2 ~/Documents/Invoices/2026/Q3 ~/Documents/Invoices/2026/Q4")
c("on my Desktop create Projects/atlas with design, code and notes folders inside", ["~/Desktop/todo.txt", "atlas.md", "src/main.py"],
  "mkdir -p ~/Desktop/Projects/atlas/{design,code,notes}", ["mkdir ~/Desktop/Projects/atlas/{design,code,notes}", "mkdir -p Desktop/Projects/atlas/{design,code,notes}"],
  "mkdir -p ~/Desktop/Projects/atlas/design ~/Desktop/Projects/atlas/code ~/Desktop/Projects/atlas/notes")
c("copy cheatsheet.pdf into each folder inside Courses in my Documents", ["cheatsheet.pdf", "~/Documents/Courses/algebra/hw1.pdf", "~/Documents/Courses/physics/hw1.pdf", "~/Documents/Courses/plan.txt", "~/Documents/taxes.pdf", "slides.pdf"],
  loop("~/Documents/Courses/*/", 'cp cheatsheet.pdf "$d"'), ["cp cheatsheet.pdf ~/Documents/Courses/*/", "cp cheatsheet.pdf ~/Documents/Courses/", loop("Documents/Courses/*/", 'cp cheatsheet.pdf "$d"')],
  "find ~/Documents/Courses -mindepth 1 -maxdepth 1 -type d -exec cp cheatsheet.pdf {} \\;")

write_all(specs, "t6", os.path.join(JOB, "cases", "train", "t6.jsonl"))
