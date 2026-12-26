"""Theme 4: check the answer against the folder listing."""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lib import S, case, finish

# ---------------------------------------------------------------- upper and lower case extensions
MC = "mixed-case-extension"

s = S("beach.jpg", "sunset.jpg", "IMG_2041.JPG", "IMG_2042.JPG", "notes.txt", "beach.jpg.bak", "photos/", "photos/old.jpg")
t = ["beach.jpg", "sunset.jpg", "IMG_2041.JPG", "IMG_2042.JPG"]
case(MC, "move the jpgs into photos", s, s.into("photos", *t),
     "mv -- *.(jpg|JPG) photos/", ["mv *.jpg photos/", "mv *.JPG photos/", "mv *.jpg* *.JPG photos/", "mv * photos/"],
     "mv *.jpg *.JPG photos/")

s = S("add.png", "back.png", "close.png", "menu.png", "icons.txt", "sprite.svg", "icons/", "icons/old.png")
t = ["add.png", "back.png", "close.png", "menu.png"]
case(MC, "move the pngs into icons", s, s.into("icons", *t),
     "mv -- *.png icons/", ["mv -- *.PNG icons/", "mv -- *.(png|svg) icons/", "mv -- *.* icons/"],
     "mv -- *.(png|PNG) icons/")

s = S("scan.PDF", "Invoice.pdf", "form.Pdf", "letter.pdf", "letter.docx", "pdf-notes.txt", "old/scan.PDF")
case(MC, "delete the pdfs", s, s.rm("scan.PDF", "Invoice.pdf", "form.Pdf", "letter.pdf"),
     "rm -- *.(pdf|PDF|Pdf)", ["rm *.pdf", "rm *.pdf *.PDF", "rm -r -- *pdf* *PDF* old", "rm **/*.(pdf|PDF|Pdf)"],
     "rm -- *.[pP][dD][fF]")

s = S("jan.csv", "feb.csv", "MAR.CSV", "APR.CSV", "may.csv", "totals.xlsx", "csv/old.csv")
case(MC, "how many csv files are in this folder", s, None,
     "ls -- *.(csv|CSV) | wc -l", ["ls *.csv | wc -l", "ls *.CSV | wc -l", "ls | wc -l", "find . -iname '*.csv' | wc -l"],
     "print -rl -- *.csv *.CSV | wc -l", out=("count", 5))

s = S("readme.txt", "TODO.TXT", "LICENSE.TXT", "notes.txt", "notes.md", "txt2pdf.sh")
case(MC, "list the text files", s, None,
     "ls -- *.(txt|TXT)", ["ls *.txt", "ls *.TXT", "ls", "ls *txt*"],
     "print -rl -- *.txt *.TXT", out=("names", ["readme.txt", "TODO.TXT", "LICENSE.TXT", "notes.txt"], ["notes.md", "txt2pdf.sh"]))

s = S("offer.docx", "CONTRACT.DOCX", "terms.docx", "ANNEX.DOCX", "offer.pdf", "draft.doc")
case(MC, "zip the docx files into docs.zip", s, s.add("docs.zip", "zip", ["offer.docx", "CONTRACT.DOCX", "terms.docx", "ANNEX.DOCX"]),
     "zip docs.zip *.(docx|DOCX)", ["zip docs.zip *.docx", "zip docs.zip *.doc*", "zip docs.zip *", "zip docs.zip *.DOCX"],
     "zip -q docs.zip *.docx *.DOCX")

s = S("intro.mp3", "TRACK02.MP3", "TRACK03.MP3", "outro.mp3", "cover.jpg", "playlist.m3u", "mix/", "mix/old.mp3")
t = ["intro.mp3", "TRACK02.MP3", "TRACK03.MP3", "outro.mp3"]
case(MC, "copy the mp3s into the mix folder", s, s.cpinto("mix", *t),
     "cp -- *.(mp3|MP3) mix/", ["cp *.mp3 mix/", "mv -- *.(mp3|MP3) mix/", "cp * mix/", "cp *.MP3 mix/"],
     "cp *.mp3 *.MP3 mix/")

s = S("clip-a.mov", "MVI_0001.MOV", "MVI_0002.MOV", "clip-b.mov", "clip-a.srt", "footage/", "footage/keep.mov")
t = ["clip-a.mov", "MVI_0001.MOV", "MVI_0002.MOV", "clip-b.mov"]
case(MC, "the mov clips belong in footage, move them there", s, s.into("footage", *t),
     "mv -- *.(mov|MOV) footage/", ["mv *.mov footage/", "mv *.MOV footage/", "mv clip-* footage/", "mv MVI* footage/"],
     "mv *.mov *.MOV footage/")

s = S("take1.mp4", "take2.mp4", "final.mp4", "final.srt", "take1.jpg", "footage/", "footage/keep.mp4")
t = ["take1.mp4", "take2.mp4", "final.mp4"]
case(MC, "the mp4 clips belong in footage, move them there", s, s.into("footage", *t),
     "mv -- *.mp4 footage/", ["mv take* footage/", "mv final.* footage/", "mv -- *.MP4 footage/", "mv * footage/"],
     "mv -- *.(mp4|MP4) footage/")

s = S("app.log", "ERROR.LOG", "access.log", "DEBUG.LOG", "app.log.1", "logrotate.conf", "archive/app.log")
case(MC, "delete the log files here", s, s.rm("app.log", "ERROR.LOG", "access.log", "DEBUG.LOG"),
     "rm -- *.(log|LOG)", ["rm *.log", "rm *.log*", "rm -- *log* *LOG", "rm -- **/*.(log|LOG)", "rm *.LOG"],
     "rm -- *.log *.LOG")

s = S("logo.png", "hero.png", "icon.png", "logo.svg", "hero.jpg", "png/alt.png")
case(MC, "count the png files in this folder", s, None,
     "ls -- *.png | wc -l", ["ls | wc -l", "ls -- *.(png|jpg|svg) | wc -l", "find . -name '*.png' | wc -l"],
     "ls -- *.(png|PNG) | wc -l", out=("count", 3))

s = S("users.sql", "ORDERS.SQL", "products.sql", "SCHEMA.SQL", "users.csv", "restore.sh")
case(MC, "gzip the sql dumps", s, s.gz("users.sql", "ORDERS.SQL", "products.sql", "SCHEMA.SQL"),
     "gzip -- *.(sql|SQL)", ["gzip *.sql", "gzip *.SQL", "gzip -k -- *.(sql|SQL)", "gzip *"],
     "gzip *.sql *.SQL")

s = S("IMG_4410.HEIC", "IMG_4411.HEIC", "garden.heic", "IMG_4410.MOV", "from-phone/", "from-phone/a.heic", "heic-howto.txt")
t = ["IMG_4410.HEIC", "IMG_4411.HEIC", "garden.heic"]
case(MC, "Put the heic photos into from-phone please.", s, s.into("from-phone", *t),
     "mv -- *.(heic|HEIC) from-phone/", ["mv *.heic from-phone/", "mv *.HEIC from-phone/", "mv IMG_* from-phone/", "mv *.jpg from-phone/"],
     "mv *.heic *.HEIC from-phone/")

s = S("intro.md", "usage.md", "faq.md", "faq.txt", "md-style.css")
case(MC, "list the markdown files", s, None,
     "ls -- *.md", ["ls", "ls *.txt", "ls -- *md*"],
     "ls -- *.(md|MD)", out=("names", ["intro.md", "usage.md", "faq.md"], ["faq.txt", "md-style.css"]))

s = S("build.tmp", "CACHE.TMP", "session.tmp", "UPLOAD.TMP", "template.txt", "tmp.conf", "work.tmpl")
case(MC, "get rid of the tmp files", s, s.rm("build.tmp", "CACHE.TMP", "session.tmp", "UPLOAD.TMP"),
     "rm -- *.(tmp|TMP)", ["rm *.tmp", "rm *.tmp*", "rm tmp*", "rm *.TMP", "rm -- *tmp* *TMP*"],
     "rm -- *.tmp *.TMP")

s = S("part1.txt=alpha", "PART2.TXT=bravo", "part3.txt=charlie", "PART4.TXT=delta", "parts.md=nope", "part1.bak=old")
case(MC, "join all the txt files into one file called combined.md", s, s.add("combined.md", "lines", ["alpha", "bravo", "charlie", "delta"]),
     "cat -- *.(txt|TXT) > combined.md", ["cat *.txt > combined.md", "cat * > combined.md", "cat *.TXT > combined.md", "cat part* > combined.md"],
     "cat *.txt *.TXT > combined.md")

s = S("q1.xlsx", "Q2.XLSX", "q3.xlsx", "Q4.XLSX", "q1.csv", "sheets/", "sheets/2024.xlsx")
t = ["q1.xlsx", "Q2.XLSX", "q3.xlsx", "Q4.XLSX"]
case(MC, "move the xlsx files to the sheets folder", s, s.into("sheets", *t),
     "mv -- *.(xlsx|XLSX) sheets/", ["mv *.xlsx sheets/", "mv *.XLSX sheets/", "mv q* Q* sheets/", "mv *.xls sheets/"],
     "mv *.xlsx *.XLSX sheets/")

s = S("dsc01.jpg", "dsc02.jpg", "DSC03.JPG", "DSC04.JPG", "DSC05.JPG", "dsc01.xmp", "contact-sheet.pdf", "jpg/dsc00.jpg")
case(MC, "How many JPGs are there in this folder?", s, None,
     "ls -- *.(jpg|JPG) | wc -l", ["ls *.JPG | wc -l", "ls *.jpg | wc -l", "ls | wc -l", "ls -- **/*.(jpg|JPG) | wc -l"],
     "print -rl -- *.jpg *.JPG | wc -l", out=("count", 5))

s = S("manual.pdf", "receipt.pdf", "ticket.pdf", "manual.docx", "PDF-README.txt", "keep/manual.pdf")
case(MC, "delete the PDFs", s, s.rm("manual.pdf", "receipt.pdf", "ticket.pdf"),
     "rm -- *.pdf", ["rm -- *.PDF", "rm -- manual.*", "rm -- **/*.pdf", "rm -- *PDF*"],
     "rm -- *.(pdf|PDF)")

s = S("north.csv", "SOUTH.CSV", "east.csv", "WEST.CSV", "north.json", "data.tar.gz.old")
case(MC, "tar the csv files into data.tar.gz", s, s.add("data.tar.gz", "tar", ["north.csv", "SOUTH.CSV", "east.csv", "WEST.CSV"]),
     "tar -czf data.tar.gz *.(csv|CSV)", ["tar -czf data.tar.gz *.csv", "tar -czf data.tar.gz *", "tar -czf data.tar.gz *.CSV", "tar -czf data.tar.gz north.*"],
     "tar czf data.tar.gz *.csv *.CSV")

s = S("config.json", "SCHEMA.JSON", "users.json", "USERS.JSON.bak", "config.yml", "json2csv.py:755")
case(MC, "make the json files read-only for everybody", s, s.chmod("444", "config.json", "SCHEMA.JSON", "users.json"),
     "chmod a-w -- *.(json|JSON)", ["chmod a-w *.json", "chmod a-w *", "chmod a-w *.JSON", "chmod a-w *json* *JSON*"],
     "chmod 444 *.json *.JSON", modes=True)

s = S("vox.wav", "gtr.wav", "bass.wav", "vox.aup3", "bounce.mp3", "raw/", "raw/click.wav")
t = ["vox.wav", "gtr.wav", "bass.wav"]
case(MC, "wav recordings go in raw, move them", s, s.into("raw", *t),
     "mv -- *.wav raw/", ["mv vox.* raw/", "mv -- *.(wav|mp3) raw/", "mv * raw/"],
     "mv -- *.(wav|WAV) raw/")

# ---------------------------------------------------------------- several spellings of one type
SP = "type-spellings"

s = S("lake.jpg", "hill.jpeg", "DSC_01.JPG", "SCAN.JPEG", "lake.png", "jpeg-settings.txt", "album/", "album/old.jpg")
t = ["lake.jpg", "hill.jpeg", "DSC_01.JPG", "SCAN.JPEG"]
case(SP, "move the jpegs into album", s, s.into("album", *t),
     "mv -- *.(jpg|jpeg|JPG|JPEG) album/", ["mv *.jpeg album/", "mv *.jpg album/", "mv *.jpg *.jpeg album/", "mv *.(jpg|jpeg|png) album/", "mv * album/"],
     "mv *.jpg *.jpeg *.JPG *.JPEG album/")

s = S("deploy.yml", "service.yaml", "ingress.yaml", "ci.yml", "values.json", "yaml-lint.sh", "charts/x.yaml")
case(SP, "delete the yaml files", s, s.rm("deploy.yml", "service.yaml", "ingress.yaml", "ci.yml"),
     "rm -- *.(yml|yaml)", ["rm *.yaml", "rm *.yml", "rm *y*ml*", "rm -- **/*.(yml|yaml)", "rm *"],
     "rm -- *.yml *.yaml")

s = S("stack.yaml", "secrets.yaml", "network.yaml", "stack.json", "yaml.md", "base/x.yaml")
case(SP, "remove the yaml files from this folder", s, s.rm("stack.yaml", "secrets.yaml", "network.yaml"),
     "rm -- *.yaml", ["rm -- *.yml", "rm -- stack.*", "rm -- *yaml*", "rm -r -- *.yaml base"],
     "rm -- *.(yml|yaml)")

s = S("index.html", "about.htm", "contact.html", "legacy.htm", "index.html.bak", "style.css", "html-notes.txt")
case(SP, "list the html pages", s, None,
     "ls -- *.(htm|html)", ["ls *.html", "ls *.htm", "ls *.htm*", "ls"],
     "ls *.htm *.html", out=("names", ["index.html", "about.htm", "contact.html", "legacy.htm"], ["index.html.bak", "style.css", "html-notes.txt"]))

s = S("map.tif", "plan.tiff", "deed.tif", "survey.tiff", "elevation.tiff", "map.pdf", "tiff/old.tif")
case(SP, "count the tiff scans in here", s, None,
     "ls -- *.(tif|tiff) | wc -l", ["ls *.tiff | wc -l", "ls *.tif | wc -l", "ls | wc -l", "ls -- **/*.(tif|tiff) | wc -l"],
     "ls *.tif *.tiff | wc -l", out=("count", 5))

s = S("ideas.md", "recipes.markdown", "travel.md", "books.markdown", "ideas.txt", "markdown.css")
case(SP, "zip the markdown files as notes.zip", s, s.add("notes.zip", "zip", ["ideas.md", "recipes.markdown", "travel.md", "books.markdown"]),
     "zip notes.zip *.(md|markdown)", ["zip notes.zip *.md", "zip notes.zip *.markdown", "zip notes.zip *", "zip notes.zip *m*"],
     "zip -q notes.zip *.md *.markdown")

s = S("wedding.mpg", "holiday.mpeg", "birthday.mpg", "school.mpeg", "wedding.jpg", "mpeg-info.txt", "vids/", "vids/x.mpg")
t = ["wedding.mpg", "holiday.mpeg", "birthday.mpg", "school.mpeg"]
case(SP, "the mpeg videos should go into vids", s, s.into("vids", *t),
     "mv -- *.(mpg|mpeg) vids/", ["mv *.mpeg vids/", "mv *.mpg vids/", "mv *.mp4 vids/", "mv wedding.* vids/"],
     "mv *.mpg *.mpeg vids/")

s = S("cat.jpg", "dog.jpeg", "bird.jpg", "fish.jpeg", "cat.gif", "jpg-export.log")
case(SP, "delete the jpg files", s, s.rm("cat.jpg", "dog.jpeg", "bird.jpg", "fish.jpeg"),
     "rm -- *.(jpg|jpeg)", ["rm *.jpg", "rm *.jpeg", "rm *jpg*", "rm cat.*", "rm *.(jpg|jpeg|gif)"],
     "rm -- *.jpg *.jpeg")

s = S("logo.png", "team.jpg", "banner.jpeg", "spinner.gif", "pitch.pdf", "notes.txt", "images.csv", "pics/", "pics/old.png")
t = ["logo.png", "team.jpg", "banner.jpeg", "spinner.gif"]
case(SP, "move the images to pics", s, s.into("pics", *t),
     "mv -- *.(png|jpg|jpeg|gif) pics/", ["mv *.jpg pics/", "mv *.png *.jpg pics/", "mv * pics/", "mv images* pics/", "mv *.(png|jpg|gif) pics/"],
     "mv *.png *.jpg *.jpeg *.gif pics/")

s = S("lecture1.mp4", "lecture2.mov", "demo.mkv", "lecture1.srt", "thumbnail.jpg", "videos.txt")
case(SP, "delete the videos", s, s.rm("lecture1.mp4", "lecture2.mov", "demo.mkv"),
     "rm -- *.(mp4|mov|mkv)", ["rm *.mp4", "rm lecture*", "rm *.mp4 *.mov", "rm video*", "rm *"],
     "rm lecture1.mp4 lecture2.mov demo.mkv")

s = S("IMG_1.heic", "IMG_2.heic", "poster.png", "selfie.jpg", "passport.jpg", "IMG_1.mov", "pictures.txt")
case(SP, "how many pictures are in here?", s, None,
     "ls -- *.(heic|png|jpg) | wc -l", ["ls *.jpg | wc -l", "ls | wc -l", "ls IMG* | wc -l", "ls *.heic *.jpg | wc -l"],
     "ls *.heic *.png *.jpg | wc -l", out=("count", 5))

s = S("interview.mp3", "ambience.wav", "jingle.m4a", "voicememo.m4a", "interview.txt", "waveform.png", "audio.cfg")
case(SP, "list the audio files", s, None,
     "ls -- *.(mp3|wav|m4a)", ["ls *.mp3", "ls", "ls audio*", "ls *.mp3 *.wav"],
     "ls *.mp3 *.wav *.m4a", out=("names", ["interview.mp3", "ambience.wav", "jingle.m4a", "voicememo.m4a"], ["interview.txt", "waveform.png", "audio.cfg"]))

s = S("essay.docx", "outline.doc", "abstract.docx", "refs.doc", "essay.pdf", "word-count.txt", "handin/", "handin/cover.docx")
t = ["essay.docx", "outline.doc", "abstract.docx", "refs.doc"]
case(SP, "copy the word documents to handin", s, s.cpinto("handin", *t),
     "cp -- *.(doc|docx) handin/", ["cp *.docx handin/", "cp *.doc handin/", "mv -- *.(doc|docx) handin/", "cp * handin/", "cp essay.* handin/"],
     "cp *.doc *.docx handin/")

s = S("site.zip", "photos.tar.gz", "db.tgz", "fonts.zip", "site/", "site/index.html", "unzip-log.txt", "archive.md")
case(SP, "delete the archives, I have unpacked them all", s, s.rm("site.zip", "photos.tar.gz", "db.tgz", "fonts.zip"),
     "rm -- *.(zip|tar.gz|tgz)", ["rm *.zip", "rm *.zip *.tar.gz", "rm -r site*", "rm archive*", "rm -r *"],
     "rm site.zip photos.tar.gz db.tgz fonts.zip")

s = S("fy24.xls", "fy25.xlsx", "payroll.xlsx", "assets.xls", "fy25.csv", "excel-tips.md", "finance/", "finance/fy23.xls")
t = ["fy24.xls", "fy25.xlsx", "payroll.xlsx", "assets.xls"]
case(SP, "move the excel files into finance", s, s.into("finance", *t),
     "mv -- *.(xls|xlsx) finance/", ["mv *.xlsx finance/", "mv *.xls finance/", "mv fy* finance/", "mv *.(xls|xlsx|csv) finance/", "mv excel* finance/"],
     "mv *.xls *.xlsx finance/")

s = S("src.tar.gz", "docs.tgz", "bin.tar.gz", "old.tar", "syslog.gz", "notes.zip", "tarballs.txt")
case(SP, "list the gzipped tarballs", s, None,
     "ls -- *.(tar.gz|tgz)", ["ls *.gz", "ls *.tar.gz", "ls *.tar*", "ls *.t*", "ls"],
     "ls *.tar.gz *.tgz", out=("names", ["src.tar.gz", "docs.tgz", "bin.tar.gz"], ["old.tar", "syslog.gz", "notes.zip", "tarballs.txt"]))

s = S("kickoff.pptx", "review.ppt", "roadmap.pptx", "allhands.ppt", "kickoff.pdf", "ppt-template.potx", "decks/", "decks/old.ppt")
t = ["kickoff.pptx", "review.ppt", "roadmap.pptx", "allhands.ppt"]
case(SP, "put the powerpoint files in decks", s, s.into("decks", *t),
     "mv -- *.(ppt|pptx) decks/", ["mv *.pptx decks/", "mv *.ppt decks/", "mv *ppt* decks/", "mv kickoff.* decks/"],
     "mv *.ppt *.pptx decks/")

s = S("main.cpp", "util.cc", "parser.cxx", "net.cpp", "util.h", "legacy.c", "Makefile", "cpp-style.md")
case(SP, "list the C++ source files (not the headers)", s, None,
     "ls -- *.(cpp|cc|cxx)", ["ls *.cpp", "ls *.c*", "ls *.cpp *.h", "ls"],
     "ls *.cpp *.cc *.cxx", out=("names", ["main.cpp", "util.cc", "parser.cxx", "net.cpp"], ["util.h", "legacy.c", "Makefile", "cpp-style.md"]))

s = S("pond.jpg", "frog.jpg", "reed.jpg", "pond.raw", "jpeg.md", "nature/", "nature/old.jpg")
t = ["pond.jpg", "frog.jpg", "reed.jpg"]
case(SP, "move the jpeg pictures into nature", s, s.into("nature", *t),
     "mv -- *.jpg nature/", ["mv -- *.jpeg nature/", "mv pond.* nature/", "mv * nature/", "mv *jp* nature/"],
     "mv -- *.(jpg|jpeg) nature/")

s = S("backup.sh", "sync.py", "report.rb", "cleanup.sh", "scripts.md", "cron.txt", "data.json")
case(SP, "make the scripts executable", s, s.chmod("755", "backup.sh", "sync.py", "report.rb", "cleanup.sh"),
     "chmod +x -- *.(sh|py|rb)", ["chmod +x *.sh", "chmod +x *", "chmod +x scripts*", "chmod +x *.sh *.py"],
     "chmod a+x backup.sh sync.py report.rb cleanup.sh", modes=True)

s = S("index.html", "about.html", "pricing.html", "terms.html", "index.css", "html.json", "pages/draft.html")
case(SP, "how many html pages do I have in this folder", s, None,
     "ls -- *.html | wc -l", ["ls | wc -l", "ls *.htm | wc -l", "ls -- **/*.html | wc -l", "ls index.* | wc -l"],
     "ls -- *.(htm|html) | wc -l", out=("count", 4))

s = S("Inter.ttf", "Mono.otf", "Serif.woff2", "Display.ttf", "fonts.css", "specimen.pdf", "typefaces/", "typefaces/Old.ttf")
t = ["Inter.ttf", "Mono.otf", "Serif.woff2", "Display.ttf"]
case(SP, "move the fonts into typefaces", s, s.into("typefaces", *t),
     "mv -- *.(ttf|otf|woff2) typefaces/", ["mv *.ttf typefaces/", "mv fonts* typefaces/", "mv *.ttf *.otf typefaces/", "mv * typefaces/"],
     "mv *.ttf *.otf *.woff2 typefaces/")

# ---------------------------------------------------------------- a collection that is loose files, or a real folder
CO = "collection-or-folder"

s = S("invoice-2025-01.pdf", "invoice-2025-02.pdf", "invoice-2025-03.pdf", "receipt-2025-01.pdf", "notes.txt")
inv = ["invoice-2025-01.pdf", "invoice-2025-02.pdf", "invoice-2025-03.pdf"]
case(CO, "zip up the invoices into invoices.zip", s, s.add("invoices.zip", "zip", inv),
     "zip invoices.zip invoice-*.pdf", ["zip -r invoices.zip invoices", "zip invoices.zip *.pdf", "zip invoices.zip *", "zip -m invoices.zip invoice-*.pdf"],
     "zip -q invoices.zip invoice-2025-0?.pdf")

s = S("bills/2025-01.pdf", "bills/2025-02.pdf", "bills/water/2025-01.pdf", "receipt-2025-01.pdf", "notes.txt")
case(CO, "zip up the bills into bills.zip", s, s.add("bills.zip", "zip", ["bills/2025-01.pdf", "bills/2025-02.pdf", "bills/water/2025-01.pdf"]),
     "zip -r bills.zip bills", ["zip bills.zip bills", "zip bills.zip *.pdf", "zip -r bills.zip .", "zip bills.zip bills/*"],
     "zip -qr bills.zip bills/")

shots = ["Screenshot 2026-11-03 at 09.14.22.png", "Screenshot 2026-11-03 at 09.15.40.png", "Screenshot 2026-11-07 at 17.02.11.png"]
s = S(*(shots + ["logo.png", "diagram.png", "archive/", "archive/2025.txt"]))
case(CO, "move the screenshots into archive", s, s.into("archive", *shots),
     "mv -- Screenshot*.png archive/", ["mv screenshots archive/", "mv *.png archive/", "mv Screenshot*03* archive/", "mv * archive/",
      "mv Screenshot 2026-11-03 at 09.14.22.png archive/"],
     'mv -- "Screenshot "* archive/')

s = S("screenshots/one.png", "screenshots/two.png", "logo.png", "diagram.png", "archive/", "archive/2025.txt")
case(CO, "move the screenshots into the archive", s, s.into("archive", "screenshots"),
     "mv screenshots archive/", ["mv *.png archive/", "mv screenshots/* archive/", "mv screenshots archive.old", "cp -R screenshots archive/"],
     "mv -- screenshots archive/screenshots")

s = S("recording-01.m4a", "recording-02.m4a", "recording-03.m4a", "recording-04.m4a", "jingle.m4a", "recording-notes.txt")
case(CO, "count the recordings", s, None,
     "ls -- recording-*.m4a | wc -l", ["ls recordings | wc -l", "ls *.m4a | wc -l", "ls recording* | wc -l", "ls | wc -l"],
     "print -rl -- recording-0?.m4a | wc -l", out=("count", 4))

s = S("recordings/mon.m4a", "recordings/tue.m4a", "recordings/wed.m4a", "jingle.m4a", "recording-notes.txt", "levels.txt")
case(CO, "count the files in recordings", s, None,
     "ls recordings | wc -l", ["ls | wc -l", "ls *.m4a | wc -l", "ls recording* | wc -l"],
     "find recordings -type f | wc -l", out=("count", 3))

s = S("draft-1.md", "draft-2.md", "draft-3.md", "final.md", "outline.md", "drafting-tips.txt")
case(CO, "delete the drafts", s, s.rm("draft-1.md", "draft-2.md", "draft-3.md"),
     "rm -- draft-*.md", ["rm -r drafts", "rm *.md", "rm draft*", "rm -- *-?.md final.md"],
     "rm draft-1.md draft-2.md draft-3.md")

s = S("export_jan.csv", "export_feb.csv", "export_mar.csv", "import_jan.csv", "export.py", "usb/", "usb/readme.txt")
t = ["export_jan.csv", "export_feb.csv", "export_mar.csv"]
case(CO, "copy the exports to the usb folder", s, s.cpinto("usb", *t),
     "cp -- export_*.csv usb/", ["cp -R exports usb/", "cp *.csv usb/", "cp export* usb/", "mv export_*.csv usb/"],
     "cp export_jan.csv export_feb.csv export_mar.csv usb/")

s = S("exports/jan.csv", "exports/feb.csv", "exports/raw/mar.csv", "import_jan.csv", "export.py", "usb/", "usb/readme.txt")
case(CO, "copy the exports over to the usb folder", s, s.cp("exports", "usb/exports"),
     "cp -R exports usb/", ["cp exports/* usb/", "cp -R exports/ usb/", "mv exports usb/", "cp -R export* usb/"],
     "cp -Rp exports usb/exports")

s = S("app.log", "db.log", "web.log", "app.conf", "logs.md", "tmp/old.log")
case(CO, "tar and gzip the logs into logs.tar.gz", s, s.add("logs.tar.gz", "tar", ["app.log", "db.log", "web.log"]),
     "tar -czf logs.tar.gz *.log", ["tar -czf logs.tar.gz logs", "tar -czf logs.tar.gz *", "tar -czf logs.tar.gz app.*", "tar -czf logs.tar.gz **/*.log"],
     "tar czf logs.tar.gz app.log db.log web.log")

s = S("logs/app.log", "logs/db.log", "logs/old/web.log", "app.conf", "boot.log", "tmp/old.log")
case(CO, "tar and gzip the logs folder into logs.tar.gz", s, s.add("logs.tar.gz", "tar", ["logs/app.log", "logs/db.log", "logs/old/web.log"]),
     "tar -czf logs.tar.gz logs", ["tar -czf logs.tar.gz *.log", "tar -czf logs.tar.gz .", "tar -czf logs.tar.gz logs/*.log", "tar -czf logs.tar.gz logs tmp"],
     "tar czf logs.tar.gz logs/")

s = S("report-q1.pdf", "report-q2.pdf", "report-q3.pdf", "memo.pdf", "reporting-guide.txt", "summary.docx")
case(CO, "show me the reports", s, None,
     "ls -- report-*.pdf", ["ls reports", "ls", "ls *.pdf", "ls report*"],
     "ls -l report-q?.pdf", out=("names", ["report-q1.pdf", "report-q2.pdf", "report-q3.pdf"], ["memo.pdf", "reporting-guide.txt", "summary.docx"]))

s = S("reports/annual.pdf", "reports/audit.pdf", "reports/board.docx", "memo.pdf", "reporting-guide.txt", "summary.docx")
case(CO, "show me what is in reports", s, None,
     "ls reports", ["ls", "ls *.pdf", "ls report*", "ls -d reports"],
     "ls -l reports/", out=("names", ["annual.pdf", "audit.pdf", "board.docx"], ["memo.pdf", "reporting-guide.txt", "summary.docx"]))

s = S("ticket-101.txt", "ticket-102.txt", "ticket-107.txt", "ticket-template.md", "todo.txt", "done/", "done/ticket-099.txt")
t = ["ticket-101.txt", "ticket-102.txt", "ticket-107.txt"]
case(CO, "tickets 101, 102 and 107 are finished, all the ticket txt files can go to done", s, s.into("done", *t),
     "mv -- ticket-*.txt done/", ["mv tickets done/", "mv *.txt done/", "mv ticket* done/", "mv ticket-10[12].txt done/"],
     "mv ticket-101.txt ticket-102.txt ticket-107.txt done/")

s = S("tickets/101.txt", "tickets/102.txt", "ticket-template.md", "todo.txt", "done/", "done/099.txt")
case(CO, "the tickets are finished, move the tickets folder into done", s, s.into("done", "tickets"),
     "mv tickets done/", ["mv tickets/* done/", "mv ticket* done/", "mv *.txt done/", "cp -R tickets done/"],
     "mv -- tickets done/tickets")

s = S("001.jpg", "002.jpg", "003.jpg", "thumb_001.jpg", "thumb_002.jpg", "thumb_003.jpg", "thumbs.db", "index.html")
case(CO, "delete the thumbnails", s, s.rm("thumb_001.jpg", "thumb_002.jpg", "thumb_003.jpg"),
     "rm -- thumb_*.jpg", ["rm *.jpg", "rm thumb*", "rm -r thumbnails", "rm *_00?.jpg 00?.jpg"],
     "rm thumb_001.jpg thumb_002.jpg thumb_003.jpg")

s = S("receipt-0412.pdf", "receipt-0419.jpg", "receipt-0502.pdf", "receipt-0530.jpg", "statement-04.pdf", "taxes/2025/", "taxes/2025/w2.pdf")
t = ["receipt-0412.pdf", "receipt-0419.jpg", "receipt-0502.pdf", "receipt-0530.jpg"]
case(CO, "put the receipts in taxes/2025", s, s.into("taxes/2025", *t),
     "mv -- receipt-* taxes/2025/", ["mv receipts taxes/2025/", "mv *.pdf taxes/2025/", "mv receipt-*.pdf taxes/2025/", "mv receipt-* taxes/", "mv * taxes/2025/"],
     "mv -- receipt-*.(pdf|jpg) taxes/2025/")

s = S("receipts/0412.pdf", "receipts/0419.jpg", "statement-04.pdf", "taxes/2024/", "taxes/2024/w2.pdf")
case(CO, "put the receipts folder in taxes/2024", s, s.into("taxes/2024", "receipts"),
     "mv receipts taxes/2024/", ["mv receipts/* taxes/2024/", "mv receipts taxes/", "mv *.pdf taxes/2024/", "cp -R receipts taxes/2024/"],
     "mv -- receipts taxes/2024/receipts")

s = S("chapter-01.md", "chapter-02.md", "chapter-03.md", "chapter-04.md", "chapter-05.md", "chapter-06.md", "preface.md", "chapters.txt")
case(CO, "how many chapters have I got so far", s, None,
     "ls -- chapter-*.md | wc -l", ["ls chapters | wc -l", "ls *.md | wc -l", "ls chapter* | wc -l", "ls | wc -l"],
     "print -rl -- chapter-0?.md | wc -l", out=("count", 6))

s = S("chapters/one.md", "chapters/two.md", "chapters/three.md", "chapters/four.md", "preface.md", "chapter-ideas.txt")
case(CO, "how many files does chapters hold", s, None,
     "ls chapters | wc -l", ["ls | wc -l", "ls *.md | wc -l", "ls chapter* | wc -l"],
     "find chapters -type f | wc -l", out=("count", 4))

s = S("hook-pre-commit.sh", "hook-post-merge.sh", "hook-pre-push.sh", "install.sh", "hooks.md")
case(CO, "make the hooks executable", s, s.chmod("755", "hook-pre-commit.sh", "hook-post-merge.sh", "hook-pre-push.sh"),
     "chmod +x -- hook-*.sh", ["chmod +x hooks/*", "chmod +x *.sh", "chmod +x hook*", "chmod +x *"],
     "chmod a+x hook-pre-commit.sh hook-post-merge.sh hook-pre-push.sh", modes=True)

s = S("hooks/pre-commit", "hooks/post-merge", "hooks/pre-push", "install.sh", "hooks.md")
case(CO, "make the files in hooks executable", s, s.chmod("755", "hooks/pre-commit", "hooks/post-merge", "hooks/pre-push"),
     "chmod +x hooks/*", ["chmod +x hooks", "chmod +x *", "chmod +x hook*", "chmod +x *.sh"],
     "chmod a+x hooks/pre-commit hooks/post-merge hooks/pre-push", modes=True)

# ---------------------------------------------------------------- a loose noun, the listing shows the real names
LN = "loose-noun"

s = S("access_log", "error_log", "ssl_request_log", "catalog.txt", "httpd.conf", "logrotate.sh")
case(LN, "compress the logs with gzip", s, s.gz("access_log", "error_log", "ssl_request_log"),
     "gzip -- *_log", ["gzip *.log", "gzip *log*", "gzip *", "gzip -k -- *_log", "tar -czf logs.tar.gz *_log"],
     "gzip access_log error_log ssl_request_log")

s = S("db.backup", "site.backup", "mail.backup", "backup.sh", "backup-plan.md", "db.sql")
case(LN, "delete the backups, they're stale", s, s.rm("db.backup", "site.backup", "mail.backup"),
     "rm -- *.backup", ["rm *.bak", "rm *backup*", "rm db.*", "rm -r backups", "rm *"],
     "rm db.backup site.backup mail.backup")

s = S("IMG_7001.heic", "IMG_7002.heic", "IMG_7003.heic", "IMG_7003.mov", "pictures.txt", "album/", "album/cover.heic")
t = ["IMG_7001.heic", "IMG_7002.heic", "IMG_7003.heic"]
case(LN, "move the pictures into album", s, s.into("album", *t),
     "mv -- *.heic album/", ["mv *.jpg album/", "mv IMG_* album/", "mv pictures* album/", "mv *.(jpg|png) album/", "mv * album/"],
     "mv IMG_7001.heic IMG_7002.heic IMG_7003.heic album/")

s = S("main.c", "main.c~", "notes.txt", "notes.txt~", "Makefile~", "Makefile", "tilde.md")
case(LN, "delete the editor backup files, the ones ending in a tilde", s, s.rm("main.c~", "notes.txt~", "Makefile~"),
     "rm -- *~", ["rm *.bak", "rm main.c* notes.txt* Makefile*", "rm *.c~", "rm tilde*"],
     "rm main.c~ notes.txt~ Makefile~")

s = S("budget.numbers", "forecast.xlsx", "inventory.numbers", "headcount.xlsx", "budget.pdf", "sheet-music.txt")
case(LN, "list the spreadsheets", s, None,
     "ls -- *.(numbers|xlsx)", ["ls *.xlsx", "ls *.numbers", "ls *.csv", "ls", "ls budget.*"],
     "ls *.numbers *.xlsx", out=("names", ["budget.numbers", "forecast.xlsx", "inventory.numbers", "headcount.xlsx"], ["budget.pdf", "sheet-music.txt"]))

s = S("dune.epub", "emma.mobi", "ulysses.epub", "walden.mobi", "dune.jpg", "reading-list.txt", "library/", "library/old.epub")
t = ["dune.epub", "emma.mobi", "ulysses.epub", "walden.mobi"]
case(LN, "move the ebooks into library", s, s.into("library", *t),
     "mv -- *.(epub|mobi) library/", ["mv *.epub library/", "mv *.pdf library/", "mv dune.* library/", "mv * library/"],
     "mv *.epub *.mobi library/")

s = S("app.log", "app.log.1", "app.log.2", "db.log", "db.log.1", "logs.md")
case(LN, "delete the rotated logs (the numbered ones), keep the current app.log and db.log", s, s.rm("app.log.1", "app.log.2", "db.log.1"),
     "rm -- *.log.<->", ["rm *.log", "rm *.log*", "rm app.*", "rm *.1"],
     "rm app.log.1 app.log.2 db.log.1")

s = S("lexer.c", "lexer.h", "parser.c", "parser.h", "main.c", "Makefile", "lexer.o", "README.md")
case(LN, "zip the C sources and headers into src.zip", s, s.add("src.zip", "zip", ["lexer.c", "lexer.h", "parser.c", "parser.h", "main.c"]),
     "zip src.zip *.c *.h", ["zip src.zip *.c", "zip src.zip *", "zip -r src.zip src", "zip src.zip lexer.*"],
     "zip -q src.zip *.(c|h)")

s = S("ubuntu.iso.sha256", "debian.iso.md5", "fedora.iso.sha256", "ubuntu.iso", "debian.iso", "checksums.txt")
case(LN, "delete the checksum files that came with the isos, not checksums.txt", s, s.rm("ubuntu.iso.sha256", "debian.iso.md5", "fedora.iso.sha256"),
     "rm -- *.(sha256|md5)", ["rm *.sha256", "rm *.iso*", "rm checksum*", "rm *.md5", "rm ubuntu.*"],
     "rm ubuntu.iso.sha256 debian.iso.md5 fedora.iso.sha256")

s = S("server.crt", "ca.crt", "client.crt", "server.key", "server.csr", "certs/", "certs/old.crt")
t = ["server.crt", "ca.crt", "client.crt"]
case(LN, "move the certificates into certs. only the certificates, the key stays here", s, s.into("certs", *t),
     "mv -- *.crt certs/", ["mv *.pem certs/", "mv server.* certs/", "mv *.c* certs/", "mv * certs/", "mv *.cert certs/"],
     "mv server.crt ca.crt client.crt certs/")

s = S("util.pyc", "models.pyc", "views.pyc", "util.py", "models.py", "views.py", "pyc-notes.txt")
case(LN, "delete the compiled python files", s, s.rm("util.pyc", "models.pyc", "views.pyc"),
     "rm -- *.pyc", ["rm *.py", "rm *.py*", "rm *pyc*", "rm util.*"],
     "rm util.pyc models.pyc views.pyc")

s = S("nginx.conf", "redis.conf", "sshd.conf", "nginx.conf.default", "config-howto.txt", "settings.json")
case(LN, "which conf files are in here", s, None,
     "ls -- *.conf", ["ls *.config", "ls *.cfg", "ls *conf*", "ls"],
     "print -rl -- *.conf", out=("names", ["nginx.conf", "redis.conf", "sshd.conf"], ["nginx.conf.default", "config-howto.txt", "settings.json"]))

s = S("movie.en.srt", "movie.de.vtt", "movie.fr.srt", "movie.mkv", "movie.nfo", "subtitle-sync.txt", "subs/", "subs/old.srt")
t = ["movie.en.srt", "movie.de.vtt", "movie.fr.srt"]
case(LN, "move the subtitles into subs", s, s.into("subs", *t),
     "mv -- *.(srt|vtt) subs/", ["mv *.srt subs/", "mv movie.* subs/", "mv subtitle* subs/", "mv *.sub subs/"],
     "mv *.srt *.vtt subs/")

s = S("app.ico", "app.icns", "tray.ico", "doc.icns", "app.png", "icons.json")
case(LN, "delete the icon files (both the windows and the mac ones)", s, s.rm("app.ico", "app.icns", "tray.ico", "doc.icns"),
     "rm -- *.(ico|icns)", ["rm *.ico", "rm *.icns", "rm app.*", "rm ic*", "rm *.ic* icons.json"],
     "rm *.ico *.icns")

s = S("0001-fix-typo.patch", "0002-add-tests.patch", "hotfix.diff", "revert.diff", "patch-notes.md", "apply.sh", "applied/", "applied/0000-init.patch")
t = ["0001-fix-typo.patch", "0002-add-tests.patch", "hotfix.diff", "revert.diff"]
case(LN, "move the patches into applied", s, s.into("applied", *t),
     "mv -- *.(patch|diff) applied/", ["mv *.patch applied/", "mv *.diff applied/", "mv *patch* applied/", "mv 000* applied/"],
     "mv *.patch *.diff applied/")

s = S("core.1234", "core.5678", "core.90210", "core.c", "core.h", "coredump-howto.txt")
case(LN, "delete the core dumps", s, s.rm("core.1234", "core.5678", "core.90210"),
     "rm -- core.<->", ["rm core.*", "rm core*", "rm *.core", "rm *.dmp"],
     "rm core.[0-9]*")

# ---------------------------------------------------------------- files in a subfolder the listing does not open
SF = "unseen-subfolder"

s = S("camera/a.jpg", "camera/B.JPG", "camera/c.jpeg", "camera/D.JPEG", "camera/clip.mov", "camera/keep/e.jpg", "a.jpg")
case(SF, "delete the jpgs in camera", s, s.rm("camera/a.jpg", "camera/B.JPG", "camera/c.jpeg", "camera/D.JPEG"),
     "rm -- camera/*.(jpg|jpeg|JPG|JPEG)", ["rm camera/*.jpg", "rm camera/*.(jpg|JPG)", "rm -r camera", "rm camera/*", "rm -- **/*.(jpg|jpeg|JPG|JPEG)"],
     "find camera -maxdepth 1 -type f \\( -iname '*.jpg' -o -iname '*.jpeg' \\) -delete")

s = S("scans/lease.pdf", "scans/SCAN_001.PDF", "scans/SCAN_002.PDF", "scans/lease.txt", "scans/2024/tax.pdf", "archive/", "archive/x.pdf", "cover.pdf")
t = ["scans/lease.pdf", "scans/SCAN_001.PDF", "scans/SCAN_002.PDF"]
case(SF, "move the pdfs in scans to archive", s, s.into("archive", *t),
     "mv -- scans/*.(pdf|PDF) archive/", ["mv scans/*.pdf archive/", "mv scans/* archive/", "mv scans archive/", "mv -- scans/**/*.(pdf|PDF) archive/", "mv *.pdf archive/"],
     "find scans -maxdepth 1 -type f -iname '*.pdf' -exec mv {} archive/ \\;")

s = S("config/app.yml", "config/db.yaml", "config/cache.yml", "config/queue.yaml", "config/README.md", "config/env/prod.yml", "site.yml")
case(SF, "how many yaml files are directly in config", s, None,
     "ls -- config/*.(yml|yaml) | wc -l", ["ls config/*.yaml | wc -l", "ls config/*.yml | wc -l", "ls config | wc -l", "find config -name '*.y*ml' | wc -l"],
     "find config -maxdepth 1 -type f \\( -name '*.yml' -o -name '*.yaml' \\) | wc -l", out=("count", 4))

s = S("site/index.html", "site/about.htm", "site/NEWS.HTML", "site/main.css", "site/blog/post.html", "notes.html")
case(SF, "list the html files in site, not the ones in its subfolders", s, None,
     "ls -- site/*.(htm|html|HTM|HTML)", ["ls site/*.html", "ls site", "ls site/**/*.htm*", "ls *.html"],
     "find site -maxdepth 1 -type f \\( -iname '*.html' -o -iname '*.htm' \\)",
     out=("names", ["index.html", "about.htm", "NEWS.HTML"], ["main.css", "post.html", "notes.html"]))

s = S("card/DSC_1.JPG", "card/DSC_2.JPG", "card/edit.jpg", "card/pano.jpeg", "card/DSC_1.NEF", "card/misc/x.jpg", "sorted/", "sorted/keep.jpg")
t = ["card/DSC_1.JPG", "card/DSC_2.JPG", "card/edit.jpg", "card/pano.jpeg"]
case(SF, "copy the jpegs from card into sorted", s, s.cpinto("sorted", *t),
     "cp -- card/*.(jpg|jpeg|JPG|JPEG) sorted/", ["cp card/*.jpg sorted/", "cp card/*.jpeg sorted/", "cp card/* sorted/", "mv -- card/*.(jpg|jpeg|JPG|JPEG) sorted/", "cp -R card sorted/"],
     "find card -maxdepth 1 -type f \\( -iname '*.jpg' -o -iname '*.jpeg' \\) -exec cp {} sorted/ \\;")

s = S("exports/users.csv", "exports/ORDERS.CSV", "exports/items.csv", "exports/users.json", "exports/old/users.csv", "users.csv")
case(SF, "zip the csv files that are in exports into exports.zip", s,
     s.add("exports.zip", "zip", ["exports/users.csv", "exports/ORDERS.CSV", "exports/items.csv"]),
     "zip exports.zip exports/*.(csv|CSV)", ["zip exports.zip exports/*.csv", "zip -r exports.zip exports", "zip exports.zip exports/*", "zip exports.zip *.csv"],
     "zip -q exports.zip exports/users.csv exports/ORDERS.CSV exports/items.csv")

s = S("masters/map.tif", "masters/plan.tiff", "masters/DEED.TIF", "masters/map.psd", "masters/final/map.tif", "map.tif")
case(SF, "delete the tiffs in masters", s, s.rm("masters/map.tif", "masters/plan.tiff", "masters/DEED.TIF"),
     "rm -- masters/*.(tif|tiff|TIF|TIFF)", ["rm masters/*.tiff", "rm masters/*.tif", "rm masters/*.tif*", "rm -r masters", "rm -- **/*.(tif|tiff|TIF|TIFF)"],
     "find masters -maxdepth 1 -type f \\( -iname '*.tif' -o -iname '*.tiff' \\) -delete")

s = S("assets/logo.png", "assets/HERO.PNG", "assets/icon.png", "assets/logo.svg", "assets/2x/logo.png", "logo.png")
case(SF, "count the png files directly inside assets", s, None,
     "ls -- assets/*.(png|PNG) | wc -l", ["ls assets/*.png | wc -l", "ls assets | wc -l", "find assets -iname '*.png' | wc -l", "ls *.png | wc -l"],
     "find assets -maxdepth 1 -type f -iname '*.png' | wc -l", out=("count", 3))

s = S("dcim/MVI_01.MOV", "dcim/MVI_02.MOV", "dcim/trim.mov", "dcim/MVI_01.THM", "dcim/100/x.mov", "clips/", "clips/keep.mov")
t = ["dcim/MVI_01.MOV", "dcim/MVI_02.MOV", "dcim/trim.mov"]
case(SF, "move the mov files from dcim into clips", s, s.into("clips", *t),
     "mv -- dcim/*.(mov|MOV) clips/", ["mv dcim/*.mov clips/", "mv dcim/* clips/", "mv dcim clips/", "mv dcim/MVI* clips/"],
     "find dcim -maxdepth 1 -type f -iname '*.mov' -exec mv {} clips/ \\;")

s = S("wiki/Home.md", "wiki/setup.markdown", "wiki/FAQ.MD", "wiki/logo.png", "wiki/old/Home.md", "README.md")
case(SF, "which markdown files are in wiki? top level only", s, None,
     "ls -- wiki/*.(md|markdown|MD)", ["ls wiki/*.md", "ls wiki", "ls *.md", "ls wiki/**/*.md"],
     "find wiki -maxdepth 1 -type f \\( -iname '*.md' -o -iname '*.markdown' \\)",
     out=("names", ["Home.md", "setup.markdown", "FAQ.MD"], ["logo.png", "README.md"]))

s = S("dump/a.txt", "dump/B.TXT", "dump/c.txt", "dump/a.rtf", "dump/keep/d.txt", "a.txt")
case(SF, "delete the txt files in dump but nothing in its subfolders", s, s.rm("dump/a.txt", "dump/B.TXT", "dump/c.txt"),
     "rm -- dump/*.(txt|TXT)", ["rm dump/*.txt", "rm -r dump", "rm dump/*", "rm -- dump/**/*.(txt|TXT)", "rm *.txt"],
     "find dump -maxdepth 1 -type f -iname '*.txt' -delete")

s = S("var/app.log", "var/CRASH.LOG", "var/job.log", "var/app.pid", "var/old/app.log", "app.log")
case(SF, "gzip the .log files in var (top level only)", s, s.gz("var/app.log", "var/CRASH.LOG", "var/job.log"),
     "gzip -- var/*.(log|LOG)", ["gzip var/*.log", "gzip var/*", "gzip -r var", "gzip *.log", "gzip -k -- var/*.(log|LOG)"],
     "find var -maxdepth 1 -type f -iname '*.log' -exec gzip {} +")

s = S("handouts/week1.pdf", "handouts/WEEK2.PDF", "handouts/week3.pdf", "handouts/week1.key", "handouts/src/week1.pdf", "syllabus.pdf")
case(SF, "make the pdfs in handouts read-only for everyone", s, s.chmod("444", "handouts/week1.pdf", "handouts/WEEK2.PDF", "handouts/week3.pdf"),
     "chmod a-w -- handouts/*.(pdf|PDF)", ["chmod a-w handouts/*.pdf", "chmod -R a-w handouts", "chmod a-w handouts/*", "chmod a-w handouts", "chmod a-w *.pdf"],
     "find handouts -maxdepth 1 -type f -iname '*.pdf' -exec chmod 444 {} +", modes=True)

s = S("roll/f01.jpg", "roll/F02.JPG", "roll/f03.jpeg", "roll/F04.JPEG", "roll/f05.jpg", "roll/f01.dng", "roll/rejects/f06.jpg", "f00.jpg")
case(SF, "how many jpeg images are in roll? don't count what is in subfolders", s, None,
     "ls -- roll/*.(jpg|jpeg|JPG|JPEG) | wc -l", ["ls roll/*.jpg | wc -l", "ls roll/*.jpeg | wc -l", "ls roll | wc -l", "find roll -iname '*.jp*g' | wc -l"],
     "find roll -maxdepth 1 -type f \\( -iname '*.jpg' -o -iname '*.jpeg' \\) | wc -l", out=("count", 5))

s = S("rips/01 intro.mp3", "rips/02 TITLE.MP3", "rips/03 outro.mp3", "rips/rip.log", "rips/bonus/04.mp3", "music/", "music/keep.mp3")
t = ["rips/01 intro.mp3", "rips/02 TITLE.MP3", "rips/03 outro.mp3"]
case(SF, "move the mp3s in rips to music", s, s.into("music", *t),
     "mv -- rips/*.(mp3|MP3) music/", ["mv rips/*.mp3 music/", "mv rips/* music/", "mv rips music/", "mv rips/**/*.(mp3|MP3) music/"],
     "find rips -maxdepth 1 -type f -iname '*.mp3' -exec mv {} music/ \\;")

s = S("letters/bank.docx", "letters/LANDLORD.DOCX", "letters/school.docx", "letters/bank.pdf", "letters/sent/tax.docx", "draft.docx")
case(SF, "list the docx files in letters", s, None,
     "ls -- letters/*.(docx|DOCX)", ["ls letters/*.docx", "ls letters", "ls *.docx", "ls letters/*.pdf"],
     "find letters -maxdepth 1 -type f -iname '*.docx'",
     out=("names", ["bank.docx", "LANDLORD.DOCX", "school.docx"], ["bank.pdf", "draft.docx"]))

s = S("deploy/web.yml", "deploy/worker.yaml", "deploy/cron.yml", "deploy/notes.txt", "deploy/base/common.yml", "staging/", "staging/keep.yml")
t = ["deploy/web.yml", "deploy/worker.yaml", "deploy/cron.yml"]
case(SF, "copy the yaml files from deploy into staging", s, s.cpinto("staging", *t),
     "cp -- deploy/*.(yml|yaml) staging/", ["cp deploy/*.yaml staging/", "cp deploy/*.yml staging/", "cp deploy/* staging/", "cp -R deploy staging/", "mv -- deploy/*.(yml|yaml) staging/"],
     "cp deploy/web.yml deploy/worker.yaml deploy/cron.yml staging/")

s = S("inbox/memo.pdf", "inbox/FAX_0001.PDF", "inbox/memo.docx", "inbox/done/old.pdf", "printed/", "printed/x.pdf", "memo.pdf")
t = ["inbox/memo.pdf", "inbox/FAX_0001.PDF"]
case(SF, "the pdfs in inbox have been printed, move them to printed", s, s.into("printed", *t),
     "mv -- inbox/*.(pdf|PDF) printed/", ["mv inbox/*.pdf printed/", "mv inbox/* printed/", "mv *.pdf printed/", "mv inbox printed/"],
     "find inbox -maxdepth 1 -type f -iname '*.pdf' -exec mv {} printed/ \\;")

finish("t4")
