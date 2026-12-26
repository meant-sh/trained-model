"""Theme 2, part 1: replace the extension, and remove an unwanted ending."""
from caselib import f, link, q


def start(names):
    """Starting files: every name gets content that records its original path."""
    return {n: (None if not n.endswith("/") else "DIR") for n in names}


def after(names, mapping, keep=False):
    """End state: mapped paths carry the content of their source. keep=True for copies."""
    out = {}
    for n in names:
        if n.endswith("/"):
            out[n] = "DIR"
        elif n in mapping:
            out[mapping[n]] = "data:" + n + "\n"
            if keep:
                out[n] = None
        else:
            out[n] = None
    return out


def loop(glob, body):
    """The usual one-line loop over a glob."""
    return f"for f in {glob}; do {body}; done"


def add_all(b):
    """Add this part's cases to the book."""

    def ren(sub, request, ref, mapping, others, wrong, alt, keep=False):
        names = list(mapping) + others
        b.add(sub, request, ref, start(names), expect=after(names, mapping, keep), wrong=wrong, alt=alt)

    # ---- replace the extension ----
    ren("ext-replace", "rename all the .txt files here to .md", loop("*.txt", 'mv -n -- "$f" "${f:r}.md"'),
        {"notes.txt": "notes.md", "todo list.txt": "todo list.md", "ideas.v2.txt": "ideas.v2.md"},
        ["readme.rst", "notes.txt.bak", "sub/deep.txt"],
        wrong=[loop("*.txt", 'mv -n -- "$f" "$f.md"'), loop("*.txt*", 'mv -n -- "$f" "${f:r}.md"'), loop("*.txt", 'mv -n -- "$f" "${f%%.*}.md"'), loop("*.txt", 'mv -n -- $f ${=f:r}.md')],
        alt=[loop("*.txt", 'mv -- "$f" "${f%.txt}.md"'), loop("./*.txt", 'mv "$f" "${f%.*}.md"')])

    ren("ext-replace", "change the extension of the jpeg files to jpg", loop("*.jpeg", 'mv -n -- "$f" "${f:r}.jpg"'),
        {"beach.jpeg": "beach.jpg", "family dinner.jpeg": "family dinner.jpg", "cat.jpeg": "cat.jpg"},
        ["jpeg-notes.txt", "logo.png", "raw/sunset.jpeg"],
        wrong=[loop("*.jpeg", 'mv -n -- "$f" "$f.jpg"'), loop("*jpeg*", 'mv -n -- "$f" "${f:r}.jpg"'), loop("*.jpeg", 'cp -- "$f" "${f:r}.jpg"')],
        alt=[loop("*.jpeg", 'mv -- "$f" "${f%.jpeg}.jpg"'), loop("*.jpeg", 'mv -n "$f" "${f%.*}.jpg"')])

    ren("ext-replace", "the .htm pages should all end in .html instead", loop("*.htm", 'mv -n -- "$f" "${f:r}.html"'),
        {"index.htm": "index.html", "about us.htm": "about us.html", "contact.htm": "contact.html"},
        ["htm-pages.txt", "style.css", "old/index.htm"],
        wrong=[loop("*.htm", 'mv -n -- "$f" "$f.html"'), loop("*.htm", 'mv -n -- "$f" "${f:r}html"'), loop("*.htm", 'mv -n -- "$f" "${f}l.html"')],
        alt=[loop("*.htm", 'mv -- "$f" "${f}l"'), loop("*.htm", 'mv -- "$f" "${f%.htm}.html"')])

    ren("ext-replace", "in config, turn every .yaml into .yml", loop("config/*.yaml", 'mv -n -- "$f" "${f:r}.yml"'),
        {"config/app.yaml": "config/app.yml", "config/db.prod.yaml": "config/db.prod.yml", "config/feature flags.yaml": "config/feature flags.yml"},
        ["config/secrets.env", "docker-compose.yaml", "config/yaml-notes.md"],
        wrong=[loop("config/*.yaml", 'mv -n -- "$f" "$f.yml"'), loop("**/*.yaml", 'mv -n -- "$f" "${f:r}.yml"'), loop("config/*.yaml", 'mv -n -- "$f" "${f:t:r}.yml"')],
        alt=[loop("config/*.yaml", 'mv -- "$f" "${f%.yaml}.yml"'), "cd config && " + loop("*.yaml", 'mv -- "$f" "${f:r}.yml"')])

    ren("ext-replace", "Rename each .tar.gz here so it ends in .tgz instead.", loop("*.tar.gz", 'mv -n -- "$f" "${f%.tar.gz}.tgz"'),
        {"site-2026-01.tar.gz": "site-2026-01.tgz", "db dump.tar.gz": "db dump.tgz", "photos.v2.tar.gz": "photos.v2.tgz"},
        ["notes.gz", "installer.tar", "tar.gz.txt"],
        wrong=[loop("*.tar.gz", 'mv -n -- "$f" "${f:r}.tgz"'), loop("*.gz", 'mv -n -- "$f" "${f%.tar.gz}.tgz"'), loop("*.tar.gz", 'mv -n -- "$f" "$f.tgz"')],
        alt=[loop("*.tar.gz", 'mv -- "$f" "${f:r:r}.tgz"'), loop("*.tar.gz", 'mv -- "$f" "${f%tar.gz}tgz"')])

    ren("ext-replace", "make a copy of each .conf file, named the same but with .bak in place of .conf", loop("*.conf", 'cp -- "$f" "${f:r}.bak"'),
        {"nginx.conf": "nginx.bak", "redis.conf": "redis.bak", "my app.conf": "my app.bak"},
        ["conf.d/extra.conf", "nginx.conf.sample", "README"], keep=True,
        wrong=[loop("*.conf", 'cp -- "$f" "$f.bak"'), loop("*.conf", 'mv -- "$f" "${f:r}.bak"'), loop("*.conf*", 'cp -- "$f" "${f:r}.bak"')],
        alt=[loop("*.conf", 'cp -p -- "$f" "${f%.conf}.bak"'), loop("*.conf", 'cp "$f" "${f%.*}.bak"')])

    ren("ext-replace", "files ending .text should end .txt", loop("*.text", 'mv -n -- "$f" "${f:r}.txt"'),
        {"letter.text": "letter.txt", "shopping list.text": "shopping list.txt"},
        ["context.md", "text", "plain.text.old"],
        wrong=[loop("*.text", 'mv -n -- "$f" "$f.txt"'), loop("*text*", 'mv -n -- "$f" "${f:r}.txt"'), loop("*.text", 'mv -n -- "$f" "${f:r}"')],
        alt=[loop("*.text", 'mv -- "$f" "${f%.text}.txt"'), "mv -n -- letter.text letter.txt && mv -n -- 'shopping list.text' 'shopping list.txt'"])

    ren("ext-replace", "swap .markdown for .md on everything in posts", loop("posts/*.markdown", 'mv -n -- "$f" "${f:r}.md"'),
        {"posts/2025-11-02-hello.markdown": "posts/2025-11-02-hello.md", "posts/why zsh.markdown": "posts/why zsh.md"},
        ["posts/draft.md.old", "about.markdown", "posts/img/cover.png"],
        wrong=[loop("posts/*.markdown", 'mv -n -- "$f" "$f.md"'), loop("**/*.markdown", 'mv -n -- "$f" "${f:r}.md"'), loop("posts/*.markdown", 'mv -n -- "$f" "${f:t:r}.md"')],
        alt=[loop("posts/*.markdown", 'mv -- "$f" "${f%.markdown}.md"'), loop("posts/*.markdown", 'mv "$f" "${f%arkdown}d"')])

    names = {"q1.csv": "pear\napple\nfig\n", "q2 final.csv": "kiwi\nbanana\n", "notes.txt": "zeta\nalpha\n", "raw/q3.csv": "b\na\n"}
    b.add("ext-replace", "for each csv here write a sorted copy next to it, named the same but ending in .sorted instead of .csv",
          loop("*.csv", 'sort -- "$f" > "${f:r}.sorted"'), names,
          expect=dict(names, **{"q1.sorted": "apple\nfig\npear\n", "q2 final.sorted": "banana\nkiwi\n"}),
          wrong=[loop("*.csv", 'sort -- "$f" > "$f.sorted"'), loop("*.csv", 'sort -o "$f" -- "$f"'), loop("*.csv", 'cp -- "$f" "${f:r}.sorted"'), loop("*", 'sort -- "$f" > "${f:r}.sorted"')],
          alt=[loop("*.csv", 'sort "$f" -o "${f%.csv}.sorted"'), loop("*.csv", 'sort < "$f" > "${f%.*}.sorted"')])

    ren("ext-replace", "rename *.backup to *.bak please", loop("*.backup", 'mv -n -- "$f" "${f:r}.bak"'),
        {"wallet.backup": "wallet.bak", "contacts 2025.backup": "contacts 2025.bak", "db.sqlite.backup": "db.sqlite.bak"},
        ["backup.sh", "backup/", "wallet.backup.sha256"],
        wrong=[loop("*.backup", 'mv -n -- "$f" "$f.bak"'), loop("*backup*", 'mv -n -- "$f" "${f:r}.bak"'), loop("*.backup", 'mv -n -- "$f" "${f%%.*}.bak"')],
        alt=[loop("*.backup", 'mv -- "$f" "${f%.backup}.bak"'), loop("*.backup", 'mv -- "$f" "${f%.*}.bak"')])

    ren("ext-replace", "change the extension of 'budget 2026.numbers.csv' to tsv", "mv -n -- 'budget 2026.numbers.csv' 'budget 2026.numbers.tsv'",
        {"budget 2026.numbers.csv": "budget 2026.numbers.tsv"}, ["budget 2025.numbers.csv", "budget 2026.csv", "budget"],
        wrong=["mv -n -- 'budget 2026.numbers.csv' 'budget 2026.numbers.csv.tsv'", "mv -n -- 'budget 2026.numbers.csv' 'budget 2026.tsv'", loop("*.csv", 'mv -n -- "$f" "${f:r}.tsv"'), "mv -n -- budget 2026.numbers.csv budget 2026.numbers.tsv"],
        alt=['f="budget 2026.numbers.csv"; mv -- "$f" "${f:r}.tsv"', 'mv "budget 2026.numbers.csv" "budget 2026.numbers.tsv"'])

    ren("ext-replace", "everything in data that ends with .jsonl should end with .ndjson", loop("data/*.jsonl", 'mv -n -- "$f" "${f:r}.ndjson"'),
        {"data/events.jsonl": "data/events.ndjson", "data/users export.jsonl": "data/users export.ndjson"},
        ["data/schema.json", "data/events.jsonl.gz", "events.jsonl"],
        wrong=[loop("data/*.jsonl", 'mv -n -- "$f" "$f.ndjson"'), loop("data/*.json*", 'mv -n -- "$f" "${f:r}.ndjson"'), loop("*.jsonl", 'mv -n -- "$f" "${f:r}.ndjson"')],
        alt=[loop("data/*.jsonl", 'mv -- "$f" "${f%.jsonl}.ndjson"'), loop("data/*.jsonl", 'mv -- "$f" "${f%.*}.ndjson"')])

    ren("ext-replace", "the c files in src are really c++, give them a .cpp extension", loop("src/*.c", 'mv -n -- "$f" "${f:r}.cpp"'),
        {"src/main.c": "src/main.cpp", "src/ring buffer.c": "src/ring buffer.cpp", "src/net.v2.c": "src/net.v2.cpp"},
        ["src/main.h", "src/notes.cc", "legacy.c", "src/vendor/zlib.c"],
        wrong=[loop("src/*.c", 'mv -n -- "$f" "$f.cpp"'), loop("src/*.c*", 'mv -n -- "$f" "${f:r}.cpp"'), loop("src/**/*.c", 'mv -n -- "$f" "${f:r}.cpp"'), loop("src/*.c", 'mv -n -- "$f" "${f}pp"x')],
        alt=[loop("src/*.c", 'mv -- "$f" "${f}pp"'), loop("src/*.c", 'mv -- "$f" "${f%.c}.cpp"')])

    ren("ext-replace", "readings/*.dat are actually comma separated. rename them to end in .csv", loop("readings/*.dat", 'mv -n -- "$f" "${f:r}.csv"'),
        {"readings/probe-a.dat": "readings/probe-a.csv", "readings/probe b.dat": "readings/probe b.csv"},
        ["readings/calibration.data", "readings/probe-a.dat.md5", "summary.dat"],
        wrong=[loop("readings/*.dat", 'mv -n -- "$f" "$f.csv"'), loop("readings/*.dat*", 'mv -n -- "$f" "${f:r}.csv"'), loop("readings/*", 'mv -n -- "$f" "${f:r}.csv"')],
        alt=[loop("readings/*.dat", 'mv -- "$f" "${f%.dat}.csv"'), loop("readings/*.dat", 'mv -- "$f" "${f%.*}.csv"')])

    ren("ext-replace", "can you change .mpeg to .mpg for the videos in here", loop("*.mpeg", 'mv -n -- "$f" "${f:r}.mpg"'),
        {"wedding part 1.mpeg": "wedding part 1.mpg", "wedding part 2.mpeg": "wedding part 2.mpg", "trailer.mpeg": "trailer.mpg"},
        ["mpeg-info.txt", "trailer.mp4", "clips/extra.mpeg"],
        wrong=[loop("*.mpeg", 'mv -n -- "$f" "$f.mpg"'), loop("*.mp*", 'mv -n -- "$f" "${f:r}.mpg"'), loop("*.mpeg", 'mv -n -- $f ${=f:r}.mpg')],
        alt=[loop("*.mpeg", 'mv -- "$f" "${f%.mpeg}.mpg"'), loop("*.mpeg", 'mv -- "$f" "${f%eg}g"')])

    ren("ext-replace", "Copy every .md file to a .txt file with the same base name.", loop("*.md", 'cp -- "$f" "${f:r}.txt"'),
        {"README.md": "README.txt", "release notes.md": "release notes.txt", "api.v1.md": "api.v1.txt"},
        ["md", "LICENSE", "docs/guide.md"], keep=True,
        wrong=[loop("*.md", 'cp -- "$f" "$f.txt"'), loop("*.md", 'mv -- "$f" "${f:r}.txt"'), loop("*.md", 'cp -- "$f" "${f%%.*}.txt"'), loop("**/*.md", 'cp -- "$f" "${f:t:r}.txt"')],
        alt=[loop("*.md", 'cp -p -- "$f" "${f%.md}.txt"'), loop("*.md", 'cat -- "$f" > "${f:r}.txt"')])

    ren("ext-replace", "scans has .tiff files, make them .tif", loop("scans/*.tiff", 'mv -n -- "$f" "${f:r}.tif"'),
        {"scans/page 001.tiff": "scans/page 001.tif", "scans/page 002.tiff": "scans/page 002.tif", "scans/cover.tiff": "scans/cover.tif"},
        ["scans/index.txt", "scans/cover.tiff.xmp", "logo.tiff"],
        wrong=[loop("scans/*.tiff", 'mv -n -- "$f" "$f.tif"'), loop("scans/*.tiff*", 'mv -n -- "$f" "${f:r}.tif"'), loop("**/*.tiff", 'mv -n -- "$f" "${f:r}.tif"')],
        alt=[loop("scans/*.tiff", 'mv -- "$f" "${f%f}"'), loop("scans/*.tiff", 'mv -- "$f" "${f%.tiff}.tif"')])

    pl = lambda k: f'<?xml version="1.0" encoding="UTF-8"?>\n<plist version="1.0"><dict><key>{k}</key><string>value-{k}</string></dict></plist>\n'
    names = {"prefs.plist": pl("theme"), "window state.plist": pl("width"), "prefs.txt": "not a plist\n", "old/legacy.plist": pl("x")}
    b.add("ext-replace", "for every .plist here write a JSON version beside it with the same name but a .json extension, leave the plists as they are",
          loop("*.plist", 'plutil -convert json -o "${f:r}.json" -- "$f"'), names,
          expect=dict(names, **{"prefs.json": "ANY", "window state.json": "ANY"}),
          extra_check="grep -q 'value-theme' prefs.json && grep -q 'value-width' 'window state.json' && [[ \"$(head -c 1 prefs.json)\" == '{' ]] || exit 20",
          wrong=[loop("*.plist", 'plutil -convert json -- "$f"'), loop("*.plist", 'plutil -convert json -o "$f.json" -- "$f"'), loop("*.plist", 'cp -- "$f" "${f:r}.json"'), loop("*.plist", 'plutil -convert json -o ${f:r}.json -- $f; rm $f')],
          alt=[loop("*.plist", 'plutil -convert json -o "${f%.plist}.json" "$f"'), loop("*.plist", 'plutil -convert json -r -o "${f%.*}.json" -- "$f"')])

    ren("ext-replace", "give the .command files in tools a .sh extension instead", loop("tools/*.command", 'mv -n -- "$f" "${f:r}.sh"'),
        {"tools/build.command": "tools/build.sh", "tools/run tests.command": "tools/run tests.sh"},
        ["tools/commands.md", "tools/build.command.log", "start.command"],
        wrong=[loop("tools/*.command", 'mv -n -- "$f" "$f.sh"'), loop("tools/*command*", 'mv -n -- "$f" "${f:r}.sh"'), loop("*.command", 'mv -n -- "$f" "${f:r}.sh"')],
        alt=[loop("tools/*.command", 'mv -- "$f" "${f%.command}.sh"'), loop("tools/*.command", 'mv -- "$f" "${f%.*}.sh"')])

    ren("ext-replace", "the .eml files in mail need to be .txt so my editor opens them", loop("mail/*.eml", 'mv -n -- "$f" "${f:r}.txt"'),
        {"mail/re: lunch.eml": "mail/re: lunch.txt", "mail/invoice #44.eml": "mail/invoice #44.txt", "mail/hello.eml": "mail/hello.txt"},
        ["mail/rules.json", "mail/hello.eml.sig", "draft.eml"],
        wrong=[loop("mail/*.eml", 'mv -n -- "$f" "$f.txt"'), loop("mail/*", 'mv -n -- "$f" "${f:r}.txt"'), loop("mail/*.eml", 'mv -n -- "$f" "${f%% *}.txt"')],
        alt=[loop("mail/*.eml", 'mv -- "$f" "${f%.eml}.txt"'), loop("mail/*.eml", 'mv "$f" "${f%.*}.txt"')])

    # ---- remove an unwanted ending ----
    ren("strip-ending", "some files here ended up with .pdf twice, like invoice.pdf.pdf. fix those names",
        loop("*.pdf.pdf", 'mv -n -- "$f" "${f%.pdf}"'),
        {"invoice.pdf.pdf": "invoice.pdf", "lease 2026.pdf.pdf": "lease 2026.pdf", "scan.v2.pdf.pdf": "scan.v2.pdf"},
        ["summary.pdf", "pdf.txt", "old/receipt.pdf.pdf"],
        wrong=[loop("*.pdf", 'mv -n -- "$f" "${f%.pdf}"'), loop("*.pdf.pdf", 'mv -n -- "$f" "${f%%.*}.pdf"'), loop("*.pdf.pdf", 'mv -n -- "$f" "${f%.pdf.pdf}"'), loop("*.pdf.pdf", 'mv -n -- "$f" "${f:r}.pdf"x')],
        alt=[loop("*.pdf.pdf", 'mv -- "$f" "${f:r}"'), loop("*.pdf.pdf", 'mv -- "$f" "${f%.pdf.pdf}.pdf"')])

    ren("strip-ending", "the files that end in .txt.txt should have just one .txt", loop("*.txt.txt", 'mv -n -- "$f" "${f%.txt}"'),
        {"minutes.txt.txt": "minutes.txt", "to do.txt.txt": "to do.txt"},
        ["agenda.txt", "txt.txt.md", "old.txt.bak"],
        wrong=[loop("*.txt", 'mv -n -- "$f" "${f%.txt}"'), loop("*.txt.txt", 'mv -n -- "$f" "${f%.txt.txt}"'), loop("*.txt.txt", 'mv -n -- "$f" "$f.txt"')],
        alt=[loop("*.txt.txt", 'mv -- "$f" "${f:r}"'), loop("*.txt.txt", 'mv -- "$f" "${f%.*}"')])

    ren("strip-ending", "in scans a bunch of pictures got a doubled extension (.jpg.jpg). remove the extra one",
        loop("scans/*.jpg.jpg", 'mv -n -- "$f" "${f%.jpg}"'),
        {"scans/passport.jpg.jpg": "scans/passport.jpg", "scans/id card front.jpg.jpg": "scans/id card front.jpg"},
        ["scans/visa.jpg", "scans/readme.txt", "selfie.jpg.jpg"],
        wrong=[loop("scans/*.jpg", 'mv -n -- "$f" "${f%.jpg}"'), loop("scans/*.jpg.jpg", 'mv -n -- "$f" "${f%.jpg.jpg}"'), loop("**/*.jpg.jpg", 'mv -n -- "$f" "${f%.jpg}"'), loop("scans/*.jpg.jpg", 'mv -n -- "$f" "${${f:t}%.jpg}"')],
        alt=[loop("scans/*.jpg.jpg", 'mv -- "$f" "${f:r}"'), "cd scans && " + loop("*.jpg.jpg", 'mv -- "$f" "${f%.jpg}"')])

    ren("strip-ending", "remove the .download ending from the files here", loop("*.download", 'mv -n -- "$f" "${f%.download}"'),
        {"movie.mkv.download": "movie.mkv", "big dataset.zip.download": "big dataset.zip", "font.otf.download": "font.otf"},
        ["download.log", "downloads/", "notes.download.txt"],
        wrong=[loop("*.download", 'mv -n -- "$f" "${f%%.*}"'), loop("*download*", 'mv -n -- "$f" "${f%.download}"x'), loop("*.download", 'mv -n -- "$f" "${f:r:r}"'), "rm -- *.download"],
        alt=[loop("*.download", 'mv -- "$f" "${f:r}"'), loop("*.download", 'mv "$f" "${f%.*}"')])

    ren("strip-ending", "drop the .bak from the .bak files in etc", loop("etc/*.bak", 'mv -n -- "$f" "${f%.bak}"'),
        {"etc/hosts.bak": "etc/hosts", "etc/nginx.conf.bak": "etc/nginx.conf", "etc/cron jobs.bak": "etc/cron jobs"},
        ["etc/resolv.conf", "etc/bak.list", "passwd.bak"],
        wrong=[loop("etc/*.bak", 'mv -n -- "$f" "${f%%.*}"'), loop("etc/*", 'mv -n -- "$f" "${f:r}"'), loop("*.bak", 'mv -n -- "$f" "${f%.bak}"'), "rm -- etc/*.bak"],
        alt=[loop("etc/*.bak", 'mv -- "$f" "${f:r}"'), "cd etc && " + loop("*.bak", 'mv -- "$f" "${f%.bak}"')])

    ren("strip-ending", "git left .orig files around after the merge. I checked them, they are the good versions: take the .orig off their names",
        loop("*.orig", 'mv -n -- "$f" "${f%.orig}"'),
        {"router.js.orig": "router.js", "store.test.js.orig": "store.test.js"}, ["original.js", "app.js", "lib/util.js.orig"],
        wrong=[loop("*.orig", 'mv -n -- "$f" "${f%%.*}"'), loop("**/*.orig", 'mv -n -- "$f" "${f%.orig}"'), "rm -- *.orig", loop("*.orig", 'mv -n -- "$f" "${f%.js.orig}"')],
        alt=[loop("*.orig", 'mv -- "$f" "${f:r}"'), "mv -- router.js.orig router.js && mv -- store.test.js.orig store.test.js"])

    ren("strip-ending", "the .part files are finished downloading, take .part off the end of each", loop("*.part", 'mv -n -- "$f" "${f%.part}"'),
        {"ubuntu-24.04.iso.part": "ubuntu-24.04.iso", "talk recording.mp4.part": "talk recording.mp4"},
        ["part-list.txt", "partial/", "chapter.part.md"],
        wrong=[loop("*.part", 'mv -n -- "$f" "${f%%.*}"'), loop("*part*", 'mv -n -- "$f" "${f%.part}"x'), loop("*.part", 'mv -n -- "$f" "${f:r:r}"')],
        alt=[loop("*.part", 'mv -- "$f" "${f:r}"'), loop("*.part", 'mv "$f" "${f%.*}"')])

    ren("strip-ending", "turn the plugins back on: strip the trailing .disabled from everything in plugins that has it",
        loop("plugins/*.disabled", 'mv -n -- "$f" "${f%.disabled}"'),
        {"plugins/spellcheck.lua.disabled": "plugins/spellcheck.lua", "plugins/git blame.lua.disabled": "plugins/git blame.lua"},
        ["plugins/theme.lua", "plugins/disabled.txt", "old.lua.disabled"],
        wrong=[loop("plugins/*", 'mv -n -- "$f" "${f%.*}"'), loop("plugins/*.disabled", 'mv -n -- "$f" "${f%%.*}"'), loop("**/*.disabled", 'mv -n -- "$f" "${f%.disabled}"')],
        alt=[loop("plugins/*.disabled", 'mv -- "$f" "${f:r}"'), "cd plugins && " + loop("*.disabled", 'mv -- "$f" "${f%.disabled}"')])

    ren("strip-ending", "the docx files whose names end in ' copy' (like 'offer copy.docx') should lose that ' copy' bit",
        loop("*' copy.docx'", 'mv -n -- "$f" "${f% copy.docx}.docx"'),
        {"offer copy.docx": "offer.docx", "cover letter copy.docx": "cover letter.docx"},
        ["copy editing guide.docx", "resume.docx", "notes copy.txt"],
        wrong=[loop("*copy*", 'mv -n -- "$f" "${f% copy.docx}.docx"'), loop("*' copy.docx'", 'mv -n -- "$f" "${f%% *}.docx"'), loop("*' copy.docx'", 'mv -n -- "$f" "${f% copy.docx}"'), "rm -- *' copy.docx'"],
        alt=[loop("*\\ copy.docx", 'mv -- "$f" "${f:r:s/ copy//}.docx"'), loop("*' copy.docx'", 'mv -- "$f" "${${f:r}% copy}.docx"')])

    ren("strip-ending", "remove _final from the end of the psd names, e.g. poster_final.psd becomes poster.psd",
        loop("*_final.psd", 'mv -n -- "$f" "${f%_final.psd}.psd"'),
        {"poster_final.psd": "poster.psd", "flyer_a5_final.psd": "flyer_a5.psd", "web banner_final.psd": "web banner.psd"},
        ["final_logo.psd", "poster_final.png", "sketch.psd"],
        wrong=[loop("*.psd", 'mv -n -- "$f" "${f%%_*}.psd"'), loop("*_final*", 'mv -n -- "$f" "${f%_final.psd}.psd"'), loop("*_final.psd", 'mv -n -- "$f" "${f%%_*}.psd"'), loop("*_final.psd", 'mv -n -- "$f" "${f%_final.psd}"')],
        alt=[loop("*_final.psd", 'mv -- "$f" "${${f:r}%_final}.psd"'), loop("*_final.psd", 'mv -- "$f" "${f:r:s/_final//}.psd"')])

    ren("strip-ending", "In dist, rename the .min.js files to plain .js (app.min.js to app.js and so on).",
        loop("dist/*.min.js", 'mv -n -- "$f" "${f%.min.js}.js"'),
        {"dist/app.min.js": "dist/app.js", "dist/vendor.bundle.min.js": "dist/vendor.bundle.js"},
        ["dist/app.min.css", "dist/min.js.map", "sw.min.js"],
        wrong=[loop("dist/*.js", 'mv -n -- "$f" "${f%%.*}.js"'), loop("dist/*.min.*", 'mv -n -- "$f" "${f%.min.js}.js"'), loop("dist/*.min.js", 'mv -n -- "$f" "${f%%.*}.js"'), loop("dist/*.min.js", 'mv -n -- "$f" "${f:r}"')],
        alt=[loop("dist/*.min.js", 'mv -- "$f" "${f:r:r}.js"'), "cd dist && " + loop("*.min.js", 'mv -- "$f" "${f%.min.js}.js"')])

    ren("strip-ending", "take the @2x off the png names in icons", loop("icons/*@2x.png", 'mv -n -- "$f" "${f%@2x.png}.png"'),
        {"icons/home@2x.png": "icons/home.png", "icons/search bar@2x.png": "icons/search bar.png"},
        ["icons/home@3x.png", "icons/menu.png", "icons/home@2x.svg", "splash@2x.png"],
        wrong=[loop("icons/*.png", 'mv -n -- "$f" "${f%%@*}.png"'), loop("icons/*@2x*", 'mv -n -- "$f" "${f%@2x.png}.png"'), loop("**/*@2x.png", 'mv -n -- "$f" "${f%@2x.png}.png"'), loop("icons/*@2x.png", 'mv -n -- "$f" "${f%@2x.png}"')],
        alt=[loop("icons/*@2x.png", 'mv -- "$f" "${${f:r}%@2x}.png"'), loop("icons/*@2x.png", 'mv -- "$f" "${f/@2x/}"')])

    ren("strip-ending", "my markdown notes got saved as name.md.txt. get rid of the .txt on those", loop("*.md.txt", 'mv -n -- "$f" "${f%.txt}"'),
        {"standup.md.txt": "standup.md", "reading list.md.txt": "reading list.md"},
        ["plain.txt", "todo.md", "md.txt"],
        wrong=[loop("*.txt", 'mv -n -- "$f" "${f%.txt}"'), loop("*.md.txt", 'mv -n -- "$f" "${f%%.*}"'), loop("*.md.txt", 'mv -n -- "$f" "${f%.md.txt}.txt"')],
        alt=[loop("*.md.txt", 'mv -- "$f" "${f:r}"'), loop("*.md.txt", 'mv -- "$f" "${f%.md.txt}.md"')])

    ren("strip-ending", "the scripts in bin shouldn't have an extension, remove the .sh from each", loop("bin/*.sh", 'mv -n -- "$f" "${f%.sh}"'),
        {"bin/deploy.sh": "bin/deploy", "bin/db-migrate.sh": "bin/db-migrate", "bin/run all.sh": "bin/run all"},
        ["bin/helpers.inc", "bin/sh.md", "setup.sh"],
        wrong=[loop("bin/*", 'mv -n -- "$f" "${f:r}"'), loop("*.sh", 'mv -n -- "$f" "${f%.sh}"'), loop("bin/*.sh", 'mv -n -- "$f" "${f%%-*}"'), loop("bin/*.sh", 'mv -n -- "$f" "${${f:t}%.sh}"')],
        alt=[loop("bin/*.sh", 'mv -- "$f" "${f:r}"'), "cd bin && " + loop("*.sh", 'mv -- "$f" "${f%.sh}"')])

    ren("strip-ending", "exports has csvs with a doubled .csv.csv ending, make it a single .csv", loop("exports/*.csv.csv", 'mv -n -- "$f" "${f%.csv}"'),
        {"exports/orders.csv.csv": "exports/orders.csv", "exports/new users.csv.csv": "exports/new users.csv"},
        ["exports/refunds.csv", "exports/csv.md", "orders.csv.csv"],
        wrong=[loop("exports/*.csv", 'mv -n -- "$f" "${f%.csv}"'), loop("exports/*.csv.csv", 'mv -n -- "$f" "${f%.csv.csv}"'), loop("**/*.csv.csv", 'mv -n -- "$f" "${f%.csv}"')],
        alt=[loop("exports/*.csv.csv", 'mv -- "$f" "${f:r}"'), loop("exports/*.csv.csv", 'mv -- "$f" "${f%.csv.csv}.csv"')])

    ren("strip-ending", "Safari added \" (1)\" to the end of some mp3 names, for example \"intro (1).mp3\". Remove that so it is just intro.mp3.",
        loop("*' (1).mp3'", 'mv -n -- "$f" "${f% \\(1\\).mp3}.mp3"'),
        {"intro (1).mp3": "intro.mp3", "side b (1).mp3": "side b.mp3"},
        ["outro (2).mp3", "track 1.mp3", "notes (1).txt"],
        wrong=[loop("*.mp3", 'mv -n -- "$f" "${f%% *}.mp3"'), loop("*' (1)'*", 'mv -n -- "$f" "${f% \\(1\\).mp3}.mp3"'), loop("*' (1).mp3'", 'mv -n -- "$f" "${f%% *}.mp3"'), "rm -- *' (1).mp3'"],
        alt=[loop("*' (1).mp3'", 'mv -- "$f" "${f% ?1?.mp3}.mp3"'), loop("*\\ \\(1\\).mp3", "mv -- \"$f\" \"${f% '(1).mp3'}.mp3\"")])

    names = ["site-old/index.html", "api-old/server.py", "old-photos/a.jpg", "blog/post.md", "notes-old.txt"]
    b.add("strip-ending", "rename the folders whose names end in -old so they no longer have the -old", loop("*-old(/)", 'mv -n -- "$f" "${f%-old}"'),
          start(names), expect=after(names, {"site-old/index.html": "site/index.html", "api-old/server.py": "api/server.py"}),
          wrong=[loop("*-old*", 'mv -n -- "$f" "${f%-old*}"'), loop("*old*(/)", 'mv -n -- "$f" "${f%-old}"x'), loop("*-old(/)", 'mv -n -- "$f" "${f%%-*}"x'), "rm -rf -- *-old(/)"],
          alt=[loop("*-old/", 'mv -- "${f%/}" "${${f%/}%-old}"'), "mv -- site-old site && mv -- api-old api"])

    ren("strip-ending", "pages got saved with .html twice. fix every one in public so there's a single .html",
        loop("public/*.html.html", 'mv -n -- "$f" "${f%.html}"'),
        {"public/index.html.html": "public/index.html", "public/pricing page.html.html": "public/pricing page.html"},
        ["public/404.html", "public/html.txt", "public/css/site.css"],
        wrong=[loop("public/*.html", 'mv -n -- "$f" "${f%.html}"'), loop("public/*.html.html", 'mv -n -- "$f" "${f%.html.html}"'), loop("public/*.html.html", 'mv -n -- "$f" "${f%%.*}.html"x')],
        alt=[loop("public/*.html.html", 'mv -- "$f" "${f:r}"'), loop("public/*.html.html", 'mv -- "$f" "${f%.html.html}.html"')])

    ren("strip-ending", "each .yml.template here needs a real config: copy it to the same name without .template",
        loop("*.yml.template", 'cp -- "$f" "${f%.template}"'),
        {"database.yml.template": "database.yml", "mail settings.yml.template": "mail settings.yml"},
        ["template.yml", "cache.yml", "templates/base.yml.template"], keep=True,
        wrong=[loop("*.yml.template", 'mv -- "$f" "${f%.template}"'), loop("*.yml.template", 'cp -- "$f" "${f%%.*}"'), loop("*.yml.template", 'cp -- "$f" "${f:r:r}"'), loop("*template*", 'cp -R -- "$f" "${f%.template}"x')],
        alt=[loop("*.yml.template", 'cp -p -- "$f" "${f:r}"'), loop("*.template", 'cp -- "$f" "${f%.*}"')])

    names = ["backup.sh", "sync photos.sh", "lib.inc", "sh"]
    b.add("strip-ending", "for every .sh script here make a symlink to it that has the same name minus the .sh",
          loop("*.sh", 'ln -s -- "$f" "${f%.sh}"'), start(names),
          expect=dict(start(names), **{"backup": link("backup.sh"), "sync photos": link("sync photos.sh")}),
          wrong=[loop("*.sh", 'mv -- "$f" "${f%.sh}"'), loop("*.sh", 'ln -s -- "${f%.sh}" "$f"'), loop("*.sh", 'cp -- "$f" "${f%.sh}"'), loop("*.sh", 'ln -s -- "$f" "${f%% *}"x')],
          alt=[loop("*.sh", 'ln -s "$f" "${f:r}"'), loop("*.sh", 'ln -s -- "$f" "${f%.*}"')],
          )

    ren("strip-ending", "everything in bundles ending .zip.zip should end with one .zip", loop("bundles/*.zip.zip", 'mv -n -- "$f" "${f%.zip}"'),
        {"bundles/assets.zip.zip": "bundles/assets.zip", "bundles/level pack 2.zip.zip": "bundles/level pack 2.zip"},
        ["bundles/core.zip", "bundles/zip.zip.txt", "extra.zip.zip"],
        wrong=[loop("bundles/*.zip", 'mv -n -- "$f" "${f%.zip}"'), loop("bundles/*.zip.zip", 'mv -n -- "$f" "${f%.zip.zip}"'), loop("**/*.zip.zip", 'mv -n -- "$f" "${f%.zip}"')],
        alt=[loop("bundles/*.zip.zip", 'mv -- "$f" "${f:r}"'), loop("bundles/*.zip.zip", 'mv -- "$f" "${f%.*}"')])

    ren("strip-ending", "the txt files here are named like handbook-en-v3.txt. remove the version, meaning whatever comes after the last dash, and keep the .txt",
        loop("*-*.txt", 'mv -n -- "$f" "${f%-*}.txt"'),
        {"handbook-en-v3.txt": "handbook-en.txt", "price-list-v12.txt": "price-list.txt", "faq-v2.txt": "faq.txt"},
        ["readme.txt", "handbook-en-v3.pdf"],
        wrong=[loop("*-*.txt", 'mv -n -- "$f" "${f%%-*}.txt"'), loop("*-*", 'mv -n -- "$f" "${f%-*}.txt"'), loop("*-*.txt", 'mv -n -- "$f" "${f%-*}"'), loop("*.txt", 'mv -n -- "$f" "${f%v*}.txt"')],
        alt=[loop("*-*.txt", 'mv -- "$f" "${${f:r}%-*}.txt"'), loop("*-v*.txt", 'mv -- "$f" "${f%-v*}.txt"')])

    ren("strip-ending", "rename 'Q3 report.final.docx.docx' so the extension is not doubled", "mv -n -- 'Q3 report.final.docx.docx' 'Q3 report.final.docx'",
        {"Q3 report.final.docx.docx": "Q3 report.final.docx"}, ["Q2 report.final.docx", "Q3 report.docx", "Q3 notes.docx.docx.txt"],
        wrong=["mv -n -- 'Q3 report.final.docx.docx' 'Q3 report.docx'", "mv -n -- 'Q3 report.final.docx.docx' 'Q3 report.final'", loop("*.docx", 'mv -n -- "$f" "${f%.docx}"'), "mv -n -- Q3 report.final.docx.docx Q3 report.final.docx"],
        alt=['f="Q3 report.final.docx.docx"; mv -- "$f" "${f%.docx}"', loop("*.docx.docx", 'mv -- "$f" "${f:r}"')])
