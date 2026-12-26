"""Theme 2, part 2: the first part of a name, adding to the whole name, removing a prefix, inserting before the extension."""
from caselib import f, link
from part1 import start, after, loop


def add_all(b):
    """Add this part's cases to the book."""

    def ren(sub, request, ref, mapping, others, wrong, alt, keep=False):
        names = list(mapping) + others
        b.add(sub, request, ref, start(names), expect=after(names, mapping, keep), wrong=wrong, alt=alt)

    into = lambda expr: f'mkdir -p -- "{expr}" && mv -n -- "$f" "{expr}/"'

    # ---- the first part of the name ----
    ren("first-part", "the md files here are named like 2025-03-14-standup.md. rename each one to just its date, the first 10 characters, and keep the .md",
        loop("*.md", 'mv -n -- "$f" "${f:0:10}.md"'),
        {"2025-03-14-standup.md": "2025-03-14.md", "2025-03-17-retro notes.md": "2025-03-17.md", "2025-04-02-planning-q2.md": "2025-04-02.md"},
        ["2025-03-14-budget.xlsx", "archive/2024-12-01-standup.md"],
        wrong=[loop("*.md", 'mv -n -- "$f" "${f%%-*}.md"'), loop("*.md", 'mv -n -- "$f" "${f%-*}.md"'), loop("*", 'mv -n -- "$f" "${f:0:10}.md"'), loop("*.md", 'mv -n -- "$f" "${f:0:10}"')],
        alt=[loop("*.md", 'mv -- "$f" "${f[1,10]}.md"'), loop("*.md", 'mv -- "$f" "$(print -rn -- "$f" | cut -c1-10).md"')])

    ren("first-part", "these jpgs are named like 2023_lisbon_014.jpg. make a folder for each year (the first 4 characters) and move every jpg into its year folder",
        loop("*.jpg", into("${f:0:4}")),
        {"2023_lisbon_014.jpg": "2023/2023_lisbon_014.jpg", "2023_porto 2.jpg": "2023/2023_porto 2.jpg", "2024_oslo_001.jpg": "2024/2024_oslo_001.jpg", "2025_lima_007.jpg": "2025/2025_lima_007.jpg"},
        ["2024_oslo.gpx", "index.html"],
        wrong=[loop("*.jpg", into("${f%_*}")), loop("*.jpg", into("${f:r}")), loop("*", into("${f:0:4}")), loop("*.jpg", 'mkdir -p -- "${f:0:4}"')],
        alt=[loop("*.jpg", into("${f%%_*}")), loop("*.jpg", 'mkdir -p "${f[1,4]}"; mv -- "$f" "${f[1,4]}/$f"')])

    ren("first-part", "The pdfs are named client_month.pdf, for example acme_march.pdf. Sort them into folders named after the client, which is the part before the first underscore.",
        loop("*_*.pdf", into("${f%%_*}")),
        {"acme_march.pdf": "acme/acme_march.pdf", "acme_april_revised.pdf": "acme/acme_april_revised.pdf", "globex_march.pdf": "globex/globex_march.pdf", "initech_q1 summary.pdf": "initech/initech_q1 summary.pdf"},
        ["template.pdf", "acme_logo.png"],
        wrong=[loop("*_*.pdf", into("${f%_*}")), loop("*_*.pdf", into("${f:r}")), loop("*_*", into("${f%%_*}")), loop("*_*.pdf", 'mv -n -- "$f" "${f%%_*}"')],
        alt=[loop("*_*.pdf", 'mkdir -p "${f%%_*}"; mv -- "$f" "${f%%_*}/$f"'), loop("*_*.pdf", 'd=${f%%_*}; mkdir -p -- "$d" && mv -- "$f" "$d"')])

    ren("first-part", "rename each pdf here to just its invoice number, the part before the first dash, plus .pdf",
        loop("*-*.pdf", 'mv -n -- "$f" "${f%%-*}.pdf"'),
        {"INV0042-acme-march.pdf": "INV0042.pdf", "INV0043-globex late-fee.pdf": "INV0043.pdf", "INV0051-initech.pdf": "INV0051.pdf"},
        ["INV0042-acme-march.xlsx", "NOTES-2026.txt", "statements/INV0001-old.pdf"],
        wrong=[loop("*-*.pdf", 'mv -n -- "$f" "${f%-*}.pdf"'), loop("*-*", 'mv -n -- "$f" "${f%%-*}.pdf"'), loop("*-*.pdf", 'mv -n -- "$f" "${f%%-*}"'), loop("*-*.pdf", 'mv -n -- "$f" "${f:r}.pdf"x')],
        alt=[loop("*.pdf", 'mv -- "$f" "${f%%-*}.pdf"'), loop("*-*.pdf", 'mv -- "$f" "${f:0:7}.pdf"')])

    ren("first-part", "shorten the jpg names in camera to their first 8 characters (that is the date), keeping .jpg",
        loop("camera/*.jpg", 'mv -n -- "$f" "camera/${${f:t}:0:8}.jpg"'),
        {"camera/20250314_101502_HDR.jpg": "camera/20250314.jpg", "camera/20250316_184455.jpg": "camera/20250316.jpg", "camera/20250401_070001 (1).jpg": "camera/20250401.jpg"},
        ["camera/20250314_101502.mov", "camera/index.txt", "20250101_000000.jpg"],
        wrong=[loop("camera/*.jpg", 'mv -n -- "$f" "${f:0:8}.jpg"'), loop("camera/*", 'mv -n -- "$f" "camera/${${f:t}:0:8}.jpg"'), loop("camera/*.jpg", 'mv -n -- "$f" "${${f:t}:0:8}.jpg"'), loop("**/*.jpg", 'mv -n -- "$f" "${f:h}/${${f:t}:0:8}.jpg"')],
        alt=["cd camera && " + loop("*.jpg", 'mv -- "$f" "${f:0:8}.jpg"'), loop("camera/*.jpg", 'mv -- "$f" "${f%%_*}.jpg"')])

    names = ["OPS-101_disk full.txt", "OPS-117_cert_renewal.txt", "NET-9_vpn drops.txt", "README.md", "closed/OPS-1_old.txt"]
    b.add("first-part", "print just the ticket id of each .txt file here, i.e. the part of its name before the first underscore",
          loop("*.txt", 'print -r -- "${f%%_*}"'), start(names),
          out=dict(regex=["^OPS-101$", "^OPS-117$", "^NET-9$"], nogrep=["disk", "cert", "vpn", "README", "OPS-1_"]),
          wrong=[loop("*.txt", 'mv -n -- "$f" "${f%%_*}"'), loop("*.txt", 'print -r -- "${f%_*}"'), loop("*.txt", 'print -r -- "${f:r}"'), "ls"],
          alt=["print -rl -- *.txt(:s/_*//) | sed 's/_.*//'", "ls -- *.txt | cut -d_ -f1"])

    ren("first-part", "rename every pdf in applicants to only the surname, which is the first word of its name. keep .pdf",
        loop("applicants/*.pdf", 'mv -n -- "$f" "${f%% *}.pdf"'),
        {"applicants/Okafor Ada cv.pdf": "applicants/Okafor.pdf", "applicants/Lindqvist Per resume 2026.pdf": "applicants/Lindqvist.pdf", "applicants/Tanaka Yui cv final.pdf": "applicants/Tanaka.pdf"},
        ["applicants/shortlist notes.txt", "Okafor Ada offer.pdf"],
        wrong=[loop("applicants/*.pdf", 'mv -n -- "$f" "${f% *}.pdf"'), loop("applicants/*", 'mv -n -- "$f" "${f%% *}.pdf"'), loop("applicants/*.pdf", 'mv -n -- "$f" "${f%% *}"')],
        alt=["cd applicants && " + loop("*.pdf", 'mv -- "$f" "${f%% *}.pdf"'), loop("applicants/*.pdf", 'mv -- "$f" "${f:h}/${${f:t}%% *}.pdf"')])

    names = ["site.2026-01.tar.gz", "db.tar.gz", "media.raw.v2.tar.gz", "notes.txt"]
    b.add("first-part", "for each .tar.gz here make an empty folder named after the part of the archive name before the first dot",
          loop("*.tar.gz", 'mkdir -p -- "${f%%.*}"'), start(names),
          expect=dict(start(names), **{"site/": "DIR", "db/": "DIR", "media/": "DIR"}),
          wrong=[loop("*.tar.gz", 'mkdir -p -- "${f:r}"'), loop("*.tar.gz", 'mkdir -p -- "${f%.tar.gz}"'), loop("*", 'mkdir -p -- "${f%%.*}"'), loop("*.tar.gz", 'mv -- "$f" "${f%%.*}"')],
          alt=[loop("*.tar.gz", 'mkdir "${f%%.*}"'), "mkdir -p -- *.tar.gz(:s/.*//) 2>/dev/null; " + loop("*.tar.gz", 'mkdir -p -- "${f%%.*}"')])

    ren("first-part", "copy each txt in tickets into the flat folder, named with only the ticket id (the part before the first underscore) and .txt",
        loop("tickets/*.txt", 'cp -- "$f" "flat/${${f:t}%%_*}.txt"'),
        {"tickets/HELP-204_printer on fire.txt": "flat/HELP-204.txt", "tickets/HELP-219_reset_2fa.txt": "flat/HELP-219.txt", "tickets/IT-7_new laptop.txt": "flat/IT-7.txt"},
        ["flat/HELP-001.txt", "tickets/HELP-204_photo.png", "tickets/README.md", "HELP-300_stray.txt"], keep=True,
        wrong=[loop("tickets/*.txt", 'cp -- "$f" "flat/${${f:t}%_*}.txt"'), loop("tickets/*.txt", 'mv -- "$f" "flat/${${f:t}%%_*}.txt"'), loop("tickets/*.txt", 'cp -- "$f" flat/'), loop("tickets/*", 'cp -- "$f" "flat/${${f:t}%%_*}.txt"')],
        alt=["cd tickets && " + loop("*.txt", 'cp -- "$f" "../flat/${f%%_*}.txt"'), loop("tickets/*.txt", 't=${f:t}; cp -p -- "$f" "flat/${t%%_*}.txt"')])

    ren("first-part", "the first three letters of each csv name here are an airport code. move every csv into a folder named after its code",
        loop("*.csv", into("${f:0:3}")),
        {"LISarrivals.csv": "LIS/LISarrivals.csv", "LIS_departures jan.csv": "LIS/LIS_departures jan.csv", "OPO-arrivals.csv": "OPO/OPO-arrivals.csv", "FAO.csv": "FAO/FAO.csv"},
        ["LIS notes.txt", "codes.json"],
        wrong=[loop("*.csv", into("${f%%_*}")), loop("*.csv", into("${f:r}")), loop("*", into("${f:0:3}")), loop("*.csv", into("${f:0:4}"))],
        alt=[loop("*.csv", 'mkdir -p "${f[1,3]}"; mv -- "$f" "${f[1,3]}/"'), loop("*.csv", 'd=${f:0:3}; mkdir -p -- "$d" && mv -- "$f" "$d/$f"')])

    ren("first-part", "shorten the episode names in show to just the code at the front (the first 6 characters, like S01E04), keep .mkv",
        loop("show/*.mkv", 'mv -n -- "$f" "show/${${f:t}:0:6}.mkv"'),
        {"show/S01E04 - The Long Night.mkv": "show/S01E04.mkv", "show/S01E05-Homecoming.mkv": "show/S01E05.mkv", "show/S02E01.Pilot.Again.mkv": "show/S02E01.mkv"},
        ["show/S01E04 - The Long Night.srt", "show/poster.jpg", "S01E01 - sample.mkv"],
        wrong=[loop("show/*.mkv", 'mv -n -- "$f" "${f:0:6}.mkv"'), loop("show/*.mkv", 'mv -n -- "$f" "${f%% *}.mkv"'), loop("show/*", 'mv -n -- "$f" "show/${${f:t}:0:6}.mkv"'), loop("show/*.mkv", 'mv -n -- "$f" "show/${${f:t}%%.*}.mkv"')],
        alt=["cd show && " + loop("*.mkv", 'mv -- "$f" "${f:0:6}.mkv"'), loop("show/*.mkv", 't=${f:t}; mv -- "$f" "${f:h}/${t[1,6]}.mkv"')])

    names = ["node-22.4.0/bin/node", "python-3.13.1/bin/python3", "go-1.23-rc1/bin/go", "notes-tools.txt", "cache/x"]
    b.add("first-part", "for each versioned folder here (node-22.4.0 and so on) make a symlink named just after the tool, the bit before the first dash, pointing at that folder",
          loop("*-*(/)", 'ln -s -- "$f" "${f%%-*}"'), start(names),
          expect=dict(start(names), **{"node": link("node-22.4.0"), "python": link("python-3.13.1"), "go": link("go-1.23-rc1")}),
          wrong=[loop("*-*(/)", 'ln -s -- "$f" "${f%-*}"'), loop("*-*(/)", 'mv -- "$f" "${f%%-*}"'), loop("*-*", 'ln -s -- "$f" "${f%%-*}"'), loop("*-*(/)", 'ln -s -- "${f%%-*}" "$f"')],
          alt=["ln -s node-22.4.0 node && ln -s python-3.13.1 python && ln -s go-1.23-rc1 go", loop("*-*(/)", 'ln -s "$f" "${f%%-*}"')])

    ren("first-part", "txt files here look like alpha-2026-01-final.txt. rename each to the part before the first dash, plus .txt",
        loop("*-*.txt", 'mv -n -- "$f" "${f%%-*}.txt"'),
        {"alpha-2026-01-final.txt": "alpha.txt", "beta-2025-12-draft.txt": "beta.txt", "gamma ray-2026-02.txt": "gamma ray.txt"},
        ["delta.txt", "alpha-2026-01-final.pdf"],
        wrong=[loop("*-*.txt", 'mv -n -- "$f" "${f%-*}.txt"'), loop("*-*", 'mv -n -- "$f" "${f%%-*}.txt"'), loop("*-*.txt", 'mv -n -- "$f" "${f%%-*}"'), loop("*-*.txt", 'mv -n -- $f ${=f%%-*}.txt')],
        alt=[loop("*-*.txt", 'mv -- "$f" "${f%%-*}.${f:e}"'), loop("*.txt", '[[ $f == *-* ]] && mv -- "$f" "${f%%-*}.txt"')])

    ren("strip-ending", "csv files here look like sensor_a_20260110.csv. cut off the date, which is everything after the last underscore, and keep .csv",
        loop("*_*.csv", 'mv -n -- "$f" "${f%_*}.csv"'),
        {"sensor_a_20260110.csv": "sensor_a.csv", "sensor_b_20260111.csv": "sensor_b.csv", "weather station_20260110.csv": "weather station.csv"},
        ["baseline.csv", "field_notes.txt", "sensor_a_20260110.json"],
        wrong=[loop("*_*.csv", 'mv -n -- "$f" "${f%%_*}.csv"'), loop("*_*", 'mv -n -- "$f" "${f%_*}.csv"'), loop("*_*.csv", 'mv -n -- "$f" "${f%_*}"'), loop("*.csv", 'mv -n -- "$f" "${f:0:8}.csv"')],
        alt=[loop("*_*.csv", 'mv -- "$f" "${${f:r}%_*}.csv"'), loop("*_[0-9]*.csv", 'mv -- "$f" "${f%_*}.${f:e}"')])

    ren("first-part", "the flac files in album start with a two digit track number. rename each to only that number plus .flac",
        loop("album/*.flac", 'mv -n -- "$f" "album/${${f:t}:0:2}.flac"'),
        {"album/01 Intro.flac": "album/01.flac", "album/02 - Slow Burn.flac": "album/02.flac", "album/10_Outro (live).flac": "album/10.flac"},
        ["album/cover.jpg", "album/01 Intro.cue", "03 Bonus.flac"],
        wrong=[loop("album/*.flac", 'mv -n -- "$f" "${f:0:2}.flac"'), loop("album/*.flac", 'mv -n -- "$f" "${f%% *}.flac"'), loop("album/*", 'mv -n -- "$f" "album/${${f:t}:0:2}.flac"'), loop("album/*.flac", 'mv -n -- "$f" "album/${${f:t}:0:3}.flac"')],
        alt=["cd album && " + loop("*.flac", 'mv -- "$f" "${f:0:2}.flac"'), loop("album/[0-9][0-9]*.flac", 't=${f:t}; mv -- "$f" "album/${t[1,2]}.flac"')])

    ren("first-part", "rename each .pub key in keys to just the user name, which is the part before the @, and keep .pub",
        loop("keys/*@*.pub", 'mv -n -- "$f" "${f%%@*}.pub"'),
        {"keys/alice@laptop.pub": "keys/alice.pub", "keys/bob@build-server.example.com.pub": "keys/bob.pub", "keys/chen@work@vpn.pub": "keys/chen.pub"},
        ["keys/README", "keys/alice@laptop", "dana@desktop.pub"],
        wrong=[loop("keys/*@*.pub", 'mv -n -- "$f" "${f%@*}.pub"'), loop("keys/*@*", 'mv -n -- "$f" "${f%%@*}.pub"'), loop("keys/*@*.pub", 'mv -n -- "$f" "${f%%@*}"'), loop("**/*@*.pub", 'mv -n -- "$f" "${f%%@*}.pub"')],
        alt=["cd keys && " + loop("*.pub", 'mv -- "$f" "${f%%@*}.pub"'), loop("keys/*.pub", 'mv -- "$f" "${f%%@*}.${f:e}"')])

    ren("first-part", "the sql dumps are named table__date__kind.sql (two underscores between the parts). rename each one to table.sql",
        loop("*__*.sql", 'mv -n -- "$f" "${f%%__*}.sql"'),
        {"users__2026-01-05__full.sql": "users.sql", "order_items__2026-01-05__full.sql": "order_items.sql", "audit_log__2026-01-04__schema.sql": "audit_log.sql"},
        ["restore_all.sql", "notes__private.txt", "users__2026-01-05__full.sql.md5"],
        wrong=[loop("*__*.sql", 'mv -n -- "$f" "${f%%_*}.sql"'), loop("*__*.sql", 'mv -n -- "$f" "${f%__*}.sql"'), loop("*__*", 'mv -n -- "$f" "${f%%__*}.sql"'), loop("*.sql", 'mv -n -- "$f" "${f%%_*}.sql"')],
        alt=[loop("*__*.sql", 'mv -- "$f" "${f%%__*}.${f:e}"'), loop("*__*__*.sql", 'mv -- "$f" "${f%__*__*}.sql"')])

    ren("first-part", "The first 5 characters of each docx name are a project code. Make a folder per code and move the docx files into them.",
        loop("*.docx", into("${f:0:5}")),
        {"PRJ07 kickoff notes.docx": "PRJ07/PRJ07 kickoff notes.docx", "PRJ07-budget.docx": "PRJ07/PRJ07-budget.docx", "PRJ12_scope.docx": "PRJ12/PRJ12_scope.docx", "OPS03risk register.docx": "OPS03/OPS03risk register.docx"},
        ["PRJ07 timeline.xlsx", "codes.txt"],
        wrong=[loop("*.docx", into("${f%% *}")), loop("*.docx", into("${f:r}")), loop("*", into("${f:0:5}")), loop("*.docx", into("${f:0:3}"))],
        alt=[loop("*.docx", 'mkdir -p "${f[1,5]}"; mv -- "$f" "${f[1,5]}/"'), loop("*.docx", 'd=${f:0:5}; mkdir -p -- "$d" && mv -- "$f" "$d/$f"')])

    ren("first-part", "conf files here have dotted names such as web.prod.eu.conf. rename each to only the part before the first dot plus .conf, so web.conf",
        loop("*.*.conf", 'mv -n -- "$f" "${f%%.*}.conf"'),
        {"web.prod.eu.conf": "web.conf", "db.staging.conf": "db.conf", "queue worker.prod.conf": "queue worker.conf"},
        ["cache.conf", "todo.txt", "web.prod.eu.pem"],
        wrong=[loop("*.conf", 'mv -n -- "$f" "${f:r}.conf"x'), loop("*.*.conf", 'mv -n -- "$f" "${f:r:r}.conf"'), loop("*.*", 'mv -n -- "$f" "${f%%.*}.conf"'), loop("*.*.conf", 'mv -n -- "$f" "${f%%.*}"')],
        alt=[loop("*.conf", 'mv -n -- "$f" "${f%%.*}.conf"'), loop("*.*.conf", 'mv -- "$f" "${f%%.*}.${f:e}"')])

    ren("first-part", "group the logs by host. the host is the start of each .log name up to the first dot. one folder per host, logs moved inside",
        loop("*.log", into("${f%%.*}")),
        {"web01.2026-01-03.log": "web01/web01.2026-01-03.log", "web01.2026-01-04.log": "web01/web01.2026-01-04.log", "db-primary.2026-01-03.error.log": "db-primary/db-primary.2026-01-03.error.log"},
        ["web01.2026-01-03.log.gz", "hosts.txt"],
        wrong=[loop("*.log", into("${f:r}")), loop("*.log", into("${f%.*.log}")), loop("*.log*", into("${f%%.*}")), loop("*.log", into("${f:0:3}"))],
        alt=[loop("*.log", 'mkdir -p "${f%%.*}"; mv -- "$f" "${f%%.*}/$f"'), loop("*.log", 'd=${f%%.*}; mkdir -p -- "$d" && mv -- "$f" "$d"')])

    names = ["20260103_morning swim.mov", "20260109_bike_loop.mov", "20260109_bike_loop.gpx", "notes.txt"]
    b.add("first-part", "create an empty .txt note for every mov here, named with the first 8 characters of the mov's name",
          loop("*.mov", 'touch -- "${f:0:8}.txt"'), start(names),
          expect=dict(start(names), **{"20260103.txt": "", "20260109.txt": ""}),
          wrong=[loop("*.mov", 'touch -- "${f:r}.txt"'), loop("*.mov", 'mv -- "$f" "${f:0:8}.txt"'), loop("*", 'touch -- "${f:0:8}.txt"'), loop("*.mov", 'touch -- "$f.txt"')],
          alt=[loop("*.mov", ': > "${f%%_*}.txt"'), loop("*.mov", 'touch "${f[1,8]}.txt"')])

    ren("first-part", "contact cards here are named like jane+newsletter.vcf. rename each to only what comes before the first plus sign, with .vcf",
        loop("*+*.vcf", 'mv -n -- "$f" "${f%%+*}.vcf"'),
        {"jane+newsletter.vcf": "jane.vcf", "omar+work+old.vcf": "omar.vcf", "li wei+family.vcf": "li wei.vcf"},
        ["pat.vcf", "jane+newsletter.txt"],
        wrong=[loop("*+*.vcf", 'mv -n -- "$f" "${f%+*}.vcf"'), loop("*+*", 'mv -n -- "$f" "${f%%+*}.vcf"'), loop("*+*.vcf", 'mv -n -- "$f" "${f%%+*}"')],
        alt=[loop("*+*.vcf", 'mv -- "$f" "${f%%+*}.${f:e}"'), loop("*.vcf", '[[ $f == *+* ]] && mv -- "$f" "${f%%+*}.vcf"')])

    ren("first-part", "file each epub here into a folder named with the first character of its file name",
        loop("*.epub", into("${f:0:1}")),
        {"austen-emma.epub": "a/austen-emma.epub", "asimov foundation.epub": "a/asimov foundation.epub", "borges-ficciones.epub": "b/borges-ficciones.epub", "woolf_orlando.epub": "w/woolf_orlando.epub"},
        ["catalog.opf", "borges-notes.txt"],
        wrong=[loop("*.epub", into("${f%%-*}")), loop("*.epub", into("${f:r}")), loop("*", into("${f:0:1}")), loop("*.epub", 'mkdir -p -- "${f:0:1}"')],
        alt=[loop("*.epub", 'mkdir -p "${f[1]}"; mv -- "$f" "${f[1]}/"'), loop("*.epub", 'd=${f:0:1}; mkdir -p -- "$d" && mv -- "$f" "$d/$f"')])

    ren("strip-ending", "make a folder for each pdf here, named like the pdf but without the .pdf, and move the pdf into its folder",
        loop("*.pdf", into("${f%.pdf}")),
        {"lease-2026.pdf": "lease-2026/lease-2026.pdf", "car insurance.pdf": "car insurance/car insurance.pdf", "tax.2025.final.pdf": "tax.2025.final/tax.2025.final.pdf"},
        ["lease-2026.docx", "pdf-index.txt"],
        wrong=[loop("*.pdf", into("${f%%-*}")), loop("*.pdf", into("${f%%.*}")), loop("*", into("${f:r}")), loop("*.pdf", into("$f.d"))],
        alt=[loop("*.pdf", into("${f:r}")), loop("*.pdf", 'd=${f%.*}; mkdir -p -- "$d" && mv -- "$f" "$d/$f"')])

    names = ["acme-website-2024/index.html", "globex-app-v2/main.swift", "initech-rebrand/logo.svg", "shared/fonts.css", "acme-notes.txt"]
    b.add("first-part", "rename each folder that has dashes in its name to only the client name, which is the part before the first dash",
          loop("*-*(/)", 'mv -n -- "$f" "${f%%-*}"'), start(names),
          expect=after(names, {"acme-website-2024/index.html": "acme/index.html", "globex-app-v2/main.swift": "globex/main.swift", "initech-rebrand/logo.svg": "initech/logo.svg"}),
          wrong=[loop("*-*(/)", 'mv -n -- "$f" "${f%-*}"'), loop("*-*", 'mv -n -- "$f" "${f%%-*}"'), loop("*(/)", 'mv -n -- "$f" "${f:0:4}"'), loop("*-*(/)", 'mkdir -p -- "${f%%-*}"')],
          alt=["mv -- acme-website-2024 acme && mv -- globex-app-v2 globex && mv -- initech-rebrand initech", loop("*-*/", 'd=${f%/}; mv -- "$d" "${d%%-*}"')])

    ren("first-part", "copy each json here into a folder named after the first two characters of its name, that is the country code. create the folders as needed",
        loop("*.json", 'mkdir -p -- "${f:0:2}" && cp -- "$f" "${f:0:2}/"'),
        {"pt_holidays.json": "pt/pt_holidays.json", "pt-rates 2026.json": "pt/pt-rates 2026.json", "no_holidays.json": "no/no_holidays.json", "jp.json": "jp/jp.json"},
        ["pt_holidays.yaml", "README"], keep=True,
        wrong=[loop("*.json", into("${f:0:2}")), loop("*.json", 'mkdir -p -- "${f%%_*}" && cp -- "$f" "${f%%_*}/"'), loop("*", 'mkdir -p -- "${f:0:2}" && cp -- "$f" "${f:0:2}/"'), loop("*.json", 'cp -- "$f" "${f:0:2}"')],
        alt=[loop("*.json", 'mkdir -p "${f[1,2]}"; cp -p -- "$f" "${f[1,2]}/$f"'), loop("*.json", 'd=${f:0:2}; mkdir -p -- "$d" && cp -- "$f" "$d"')])

    # ---- add to the whole name ----
    ren("add-to-whole", "add .bak to the end of every .conf file here", loop("*.conf", 'mv -n -- "$f" "$f.bak"'),
        {"sshd.conf": "sshd.conf.bak", "pf rules.conf": "pf rules.conf.bak", "dns.local.conf": "dns.local.conf.bak"},
        ["conf.txt", "sshd.conf.sample", "includes/extra.conf"],
        wrong=[loop("*.conf", 'mv -n -- "$f" "${f:r}.bak"'), loop("*.conf*", 'mv -n -- "$f" "$f.bak"'), loop("*.conf", 'mv -n -- "$f" "${f%%.*}.bak"'), loop("*.conf", 'cp -- "$f" "$f.bak"')],
        alt=[loop("*.conf", 'mv -- "$f" "${f}.bak"'), loop("./*.conf", 'mv "$f" "$f".bak')])

    ren("add-to-whole", "make a backup copy of each .ini here: the same name with .bak added at the end", loop("*.ini", 'cp -- "$f" "$f.bak"'),
        {"php.ini": "php.ini.bak", "desktop settings.ini": "desktop settings.ini.bak"},
        ["ini-notes.md", "php.ini.default", "conf/site.ini"], keep=True,
        wrong=[loop("*.ini", 'cp -- "$f" "${f:r}.bak"'), loop("*.ini", 'mv -- "$f" "$f.bak"'), loop("*.ini*", 'cp -- "$f" "$f.bak"'), loop("**/*.ini", 'cp -- "$f" "$f.bak"')],
        alt=[loop("*.ini", 'cp -p -- "$f" "${f}.bak"'), loop("*.ini", 'cat -- "$f" > "$f.bak"')])

    ren("add-to-whole", "add .txt to README, LICENSE and AUTHORS", loop("README LICENSE AUTHORS", 'mv -n -- "$f" "$f.txt"'),
        {"README": "README.txt", "LICENSE": "LICENSE.txt", "AUTHORS": "AUTHORS.txt"},
        ["Makefile", "README.old", "CHANGES"],
        wrong=[loop("*", 'mv -n -- "$f" "$f.txt"'), loop("README LICENSE AUTHORS", 'mv -n -- "$f" "${f:r}txt"'), loop("README*", 'mv -n -- "$f" "$f.txt"'), "touch README.txt LICENSE.txt AUTHORS.txt"],
        alt=["mv -- README README.txt && mv -- LICENSE LICENSE.txt && mv -- AUTHORS AUTHORS.txt", loop("README LICENSE AUTHORS", 'mv "$f" "${f}.txt"')])

    ren("add-to-whole", "switch off the addons: add .disabled to the end of the name of every file in addons",
        loop("addons/*", 'mv -n -- "$f" "$f.disabled"'),
        {"addons/minimap.lua": "addons/minimap.lua.disabled", "addons/auto loot.lua": "addons/auto loot.lua.disabled", "addons/chat.v2.lua": "addons/chat.v2.lua.disabled"},
        ["core.lua", "addons.txt"],
        wrong=[loop("addons/*", 'mv -n -- "$f" "${f:r}.disabled"'), loop("*", 'mv -n -- "$f" "$f.disabled"'), "mv -n -- addons addons.disabled", loop("addons/*", 'mv -n -- "$f" "${f%%.*}.disabled"')],
        alt=[loop("addons/*(.)", 'mv -- "$f" "${f}.disabled"'), "cd addons && " + loop("*", 'mv -- "$f" "$f.disabled"')])

    ren("add-to-whole", "the files in scripts have no extension. add .sh to each of them", loop("scripts/*", 'mv -n -- "$f" "$f.sh"'),
        {"scripts/deploy": "scripts/deploy.sh", "scripts/db-migrate": "scripts/db-migrate.sh", "scripts/run all tests": "scripts/run all tests.sh"},
        ["Makefile", "build"],
        wrong=[loop("*", 'mv -n -- "$f" "$f.sh"'), loop("scripts/*", 'mv -n -- "$f" "${f%%-*}.sh"'), "mv -n -- scripts scripts.sh"],
        alt=[loop("scripts/*(.)", 'mv -- "$f" "${f}.sh"'), "cd scripts && " + loop("*", 'mv -- "$f" "$f.sh"')])

    ren("add-to-whole", "add .old to the end of all the .log files", loop("*.log", 'mv -n -- "$f" "$f.old"'),
        {"install.log": "install.log.old", "sync errors.log": "sync errors.log.old", "app.2026-01.log": "app.2026-01.log.old"},
        ["log.txt", "install.log.gz", "archive/boot.log"],
        wrong=[loop("*.log", 'mv -n -- "$f" "${f:r}.old"'), loop("*.log*", 'mv -n -- "$f" "$f.old"'), loop("**/*.log", 'mv -n -- "$f" "$f.old"'), loop("*.log", 'mv -n -- "$f" "${f%%.*}.log.old"')],
        alt=[loop("*.log", 'mv -- "$f" "${f}.old"'), loop("*.log", 'mv "$f" "$f".old')])

    ren("add-to-whole", "put .orig on the end of main.c and util.c", loop("main.c util.c", 'mv -n -- "$f" "$f.orig"'),
        {"main.c": "main.c.orig", "util.c": "util.c.orig"}, ["main.h", "util.c.rej", "net.c"],
        wrong=[loop("*.c", 'mv -n -- "$f" "$f.orig"'), loop("main.c util.c", 'mv -n -- "$f" "${f:r}.orig"'), loop("main.* util.*", 'mv -n -- "$f" "$f.orig"'), "mv -n -- main.c util.c.orig"],
        alt=["mv -- main.c main.c.orig && mv -- util.c util.c.orig", loop("main util", 'mv -- "$f.c" "$f.c.orig"')])

    names = ["invoices/a.pdf", "receipts/b.pdf", "bank statements/c.pdf", "summary.xlsx", "notes.txt"]
    b.add("add-to-whole", "add -2025 to the end of each folder name here", loop("*(/)", 'mv -n -- "$f" "$f-2025"'), start(names),
          expect=after(names, {"invoices/a.pdf": "invoices-2025/a.pdf", "receipts/b.pdf": "receipts-2025/b.pdf", "bank statements/c.pdf": "bank statements-2025/c.pdf"}),
          wrong=[loop("*", 'mv -n -- "$f" "$f-2025"'), loop("*(/)", 'mv -n -- "$f" "${f%% *}-2025"'), loop("*(/)", 'mkdir -- "$f-2025"'), loop("*/*", 'mv -n -- "$f" "$f-2025"')],
          alt=[loop("*/", 'mv -- "${f%/}" "${f%/}-2025"'), "mv -- invoices invoices-2025 && mv -- receipts receipts-2025 && mv -- 'bank statements' 'bank statements-2025'"])

    ren("add-to-whole", "the camera dumped files with no extension into raw. they are jpegs, so add .jpg to each one", loop("raw/*", 'mv -n -- "$f" "$f.jpg"'),
        {"raw/DSC00412": "raw/DSC00412.jpg", "raw/DSC00413": "raw/DSC00413.jpg", "raw/pano 1": "raw/pano 1.jpg"},
        ["DSC00001", "raw.txt"],
        wrong=[loop("*", 'mv -n -- "$f" "$f.jpg"'), loop("raw/*", 'mv -n -- "$f" "${f:0:8}.jpg"'), "mv -n -- raw raw.jpg"],
        alt=[loop("raw/*(.)", 'mv -- "$f" "${f}.jpg"'), "cd raw && " + loop("*", 'mv -- "$f" "$f.jpg"')])

    names = {"guests.txt": "zoe\nadam\nmia\n", "seating plan.txt": "t2\nt1\n", "menu.md": "soup\nbread\n", "old/guests.txt": "b\na\n"}
    b.add("add-to-whole", "for each txt here write a sorted copy next to it whose name is the full original name plus .sorted, like guests.txt.sorted",
          loop("*.txt", 'sort -- "$f" > "$f.sorted"'), names,
          expect=dict(names, **{"guests.txt.sorted": "adam\nmia\nzoe\n", "seating plan.txt.sorted": "t1\nt2\n"}),
          wrong=[loop("*.txt", 'sort -- "$f" > "${f:r}.sorted"'), loop("*.txt", 'sort -o "$f" -- "$f"'), loop("*", 'sort -- "$f" > "$f.sorted"'), loop("*.txt", 'cp -- "$f" "$f.sorted"')],
          alt=[loop("*.txt", 'sort "$f" -o "$f.sorted"'), loop("*.txt", 'sort < "$f" > "${f}.sorted"')])

    ren("add-to-whole", "add .part to the end of the .iso files, they are not finished yet", loop("*.iso", 'mv -n -- "$f" "$f.part"'),
        {"debian-13.iso": "debian-13.iso.part", "win 11 arm.iso": "win 11 arm.iso.part"},
        ["iso-checksums.txt", "debian-13.iso.sig", "done/fedora.iso"],
        wrong=[loop("*.iso", 'mv -n -- "$f" "${f:r}.part"'), loop("*.iso*", 'mv -n -- "$f" "$f.part"'), loop("*.iso", 'mv -n -- "$f" "${f%%-*}.part"'), loop("**/*.iso", 'mv -n -- "$f" "$f.part"')],
        alt=[loop("*.iso", 'mv -- "$f" "${f}.part"'), "mv -- debian-13.iso debian-13.iso.part && mv -- 'win 11 arm.iso' 'win 11 arm.iso.part'"])

    names = ["site/index.html", "db/dump.sql", "site-assets/logo.png", "db.txt"]
    b.add("add-to-whole", "add .backup to the end of the names of the two folders site and db", loop("site db", 'mv -n -- "$f" "$f.backup"'), start(names),
          expect=after(names, {"site/index.html": "site.backup/index.html", "db/dump.sql": "db.backup/dump.sql"}),
          wrong=[loop("site* db*", 'mv -n -- "$f" "$f.backup"'), loop("*(/)", 'mv -n -- "$f" "$f.backup"'), loop("site db", 'cp -R -- "$f" "$f.backup"'), "mkdir site.backup db.backup"],
          alt=["mv -- site site.backup && mv -- db db.backup", loop("site db", 'mv "$f" "${f}.backup"')])

    ren("add-to-whole", "append .tmpl to every html file in layouts", loop("layouts/*.html", 'mv -n -- "$f" "$f.tmpl"'),
        {"layouts/base.html": "layouts/base.html.tmpl", "layouts/blog post.html": "layouts/blog post.html.tmpl"},
        ["layouts/site.css", "layouts/partials/nav.html", "index.html"],
        wrong=[loop("layouts/*.html", 'mv -n -- "$f" "${f:r}.tmpl"'), loop("layouts/*", 'mv -n -- "$f" "$f.tmpl"'), loop("**/*.html", 'mv -n -- "$f" "$f.tmpl"'), loop("layouts/*.html", 'mv -n -- "$f" "${f:t}.tmpl"')],
        alt=[loop("layouts/*.html", 'mv -- "$f" "${f}.tmpl"'), "cd layouts && " + loop("*.html", 'mv -- "$f" "$f.tmpl"')])

    ren("add-to-whole", "add .locked to the end of 'tax return 2025.pdf'", "mv -n -- 'tax return 2025.pdf' 'tax return 2025.pdf.locked'",
        {"tax return 2025.pdf": "tax return 2025.pdf.locked"}, ["tax return 2024.pdf", "tax return 2025.numbers", "tax"],
        wrong=["mv -n -- 'tax return 2025.pdf' 'tax return 2025.locked'", "mv -n -- tax return 2025.pdf tax return 2025.pdf.locked", loop("*.pdf", 'mv -n -- "$f" "$f.locked"'), "cp -- 'tax return 2025.pdf' 'tax return 2025.pdf.locked'"],
        alt=['f="tax return 2025.pdf"; mv -- "$f" "$f.locked"', 'mv "tax return 2025.pdf" "tax return 2025.pdf.locked"'])

    ren("add-to-whole", "put draft- in front of the name of every .md file here", loop("*.md", 'mv -n -- "$f" "draft-$f"'),
        {"proposal.md": "draft-proposal.md", "meeting notes.md": "draft-meeting notes.md", "faq.v2.md": "draft-faq.v2.md"},
        ["proposal.pdf", "md-style.txt", "published/launch.md"],
        wrong=[loop("*.md", 'mv -n -- "$f" "${f:r}-draft.md"'), loop("*", 'mv -n -- "$f" "draft-$f"'), loop("**/*.md", 'mv -n -- "$f" "${f:h}/draft-${f:t}"'), loop("*.md", 'mv -n -- "$f" "draft-${f:r}"')],
        alt=[loop("*.md", 'mv -- "$f" "draft-${f}"'), loop("./*.md", 'mv -- "$f" "./draft-${f:t}"')])

    ren("add-to-whole", "prefix each jpg in trip with rome_", loop("trip/*.jpg", 'mv -n -- "$f" "trip/rome_${f:t}"'),
        {"trip/colosseum.jpg": "trip/rome_colosseum.jpg", "trip/trevi at night.jpg": "trip/rome_trevi at night.jpg", "trip/IMG_0412.jpg": "trip/rome_IMG_0412.jpg"},
        ["trip/itinerary.pdf", "trip/video.mov", "selfie.jpg"],
        wrong=[loop("trip/*.jpg", 'mv -n -- "$f" "rome_$f"'), loop("trip/*", 'mv -n -- "$f" "trip/rome_${f:t}"'), loop("trip/*.jpg", 'mv -n -- "$f" "rome_${f:t}"'), loop("**/*.jpg", 'mv -n -- "$f" "${f:h}/rome_${f:t}"')],
        alt=["cd trip && " + loop("*.jpg", 'mv -- "$f" "rome_$f"'), loop("trip/*.jpg", 'mv -- "$f" "${f:h}/rome_${f:t}"')])

    ren("add-to-whole", "add 2025- to the start of each pdf name here", loop("*.pdf", 'mv -n -- "$f" "2025-$f"'),
        {"annual report.pdf": "2025-annual report.pdf", "audit.pdf": "2025-audit.pdf", "q4.board.pdf": "2025-q4.board.pdf"},
        ["audit.xlsx", "2024/audit.pdf"],
        wrong=[loop("*.pdf", 'mv -n -- "$f" "${f:r}-2025.pdf"'), loop("*", 'mv -n -- "$f" "2025-$f"'), loop("*.pdf", 'mv -n -- "$f" "$f-2025"'), loop("**/*.pdf", 'mv -n -- "$f" "${f:h}/2025-${f:t}"')],
        alt=[loop("*.pdf", 'mv -- "$f" "2025-${f}"'), "mv -- audit.pdf 2025-audit.pdf && mv -- 'annual report.pdf' '2025-annual report.pdf' && mv -- q4.board.pdf 2025-q4.board.pdf"])

    ren("add-to-whole", "sass partials need a leading underscore. put one in front of every .scss file name in styles",
        loop("styles/*.scss", 'mv -n -- "$f" "styles/_${f:t}"'),
        {"styles/buttons.scss": "styles/_buttons.scss", "styles/nav bar.scss": "styles/_nav bar.scss"},
        ["styles/main.css", "styles/vendor/reset.scss", "theme.scss"],
        wrong=[loop("styles/*.scss", 'mv -n -- "$f" "_$f"'), loop("styles/*", 'mv -n -- "$f" "styles/_${f:t}"'), loop("**/*.scss", 'mv -n -- "$f" "${f:h}/_${f:t}"'), loop("styles/*.scss", 'mv -n -- "$f" "${f:r}_.scss"')],
        alt=["cd styles && " + loop("*.scss", 'mv -- "$f" "_$f"'), loop("styles/*.scss", 'mv -- "$f" "${f:h}/_${f:t}"')])

    ren("add-to-whole", "hide notes.txt and todo.txt by putting a dot at the front of their names", loop("notes.txt todo.txt", 'mv -n -- "$f" ".$f"'),
        {"notes.txt": ".notes.txt", "todo.txt": ".todo.txt"}, ["notes.md", "todo.txt.bak", "plan.txt"],
        wrong=[loop("*.txt", 'mv -n -- "$f" ".$f"'), loop("notes.txt todo.txt", 'mv -n -- "$f" "$f."'), loop("notes* todo*", 'mv -n -- "$f" ".$f"'), "rm -- notes.txt todo.txt"],
        alt=["mv -- notes.txt .notes.txt && mv -- todo.txt .todo.txt", loop("notes todo", 'mv -- "$f.txt" ".$f.txt"')])

    names = ["2023 taxes/w2.pdf", "old laptop/disk.img", "school/essay.doc", "archived-list.txt", "inbox.txt"]
    b.add("add-to-whole", "put archived- at the start of the name of every folder here", loop("*(/)", 'mv -n -- "$f" "archived-$f"'), start(names),
          expect=after(names, {"2023 taxes/w2.pdf": "archived-2023 taxes/w2.pdf", "old laptop/disk.img": "archived-old laptop/disk.img", "school/essay.doc": "archived-school/essay.doc"}),
          wrong=[loop("*", 'mv -n -- "$f" "archived-$f"'), loop("*(/)", 'mv -n -- "$f" "$f-archived"'), loop("*/*", 'mv -n -- "$f" "archived-$f"'), "mkdir archived && mv -- *(/) archived/"],
          alt=[loop("*/", 'mv -- "${f%/}" "archived-${f%/}"'), "mv -- '2023 taxes' 'archived-2023 taxes' && mv -- 'old laptop' 'archived-old laptop' && mv -- school archived-school"])

    # ---- remove a prefix ----
    ren("strip-prefix", "remove the IMG_ at the start of each jpg name", loop("IMG_*.jpg", 'mv -n -- "$f" "${f#IMG_}"'),
        {"IMG_4401.jpg": "4401.jpg", "IMG_4402 edited.jpg": "4402 edited.jpg", "IMG_IMG_77.jpg": "IMG_77.jpg"},
        ["IMG_4401.mov", "DSC_IMG_1.jpg", "IMG_list.txt"],
        wrong=[loop("IMG_*", 'mv -n -- "$f" "${f#IMG_}"'), loop("IMG_*.jpg", 'mv -n -- "$f" "${f##*IMG_}"'), loop("*IMG_*.jpg", 'mv -n -- "$f" "${f/IMG_/}"'), loop("IMG_*.jpg", 'mv -n -- "$f" "${f%IMG_}"x')],
        alt=[loop("IMG_*.jpg", 'mv -- "$f" "${f:4}"'), loop("IMG_*.jpg", 'mv -- "$f" "${f/#IMG_/}"')])

    ren("strip-prefix", "drop the leading 'Copy of ' from the file names here", loop("'Copy of '*", 'mv -n -- "$f" "${f#Copy of }"'),
        {"Copy of budget.xlsx": "budget.xlsx", "Copy of Copy of plan.docx": "Copy of plan.docx", "Copy of team photo.png": "team photo.png"},
        ["Hard Copy of deed.pdf", "copy of notes.txt", "roster.xlsx"],
        wrong=[loop("*'Copy of '*", 'mv -n -- "$f" "${f/Copy of /}"'), loop("'Copy of '*", 'mv -n -- "$f" "${f##*Copy of }"'), loop("'Copy of '*", 'mv -n -- "$f" "${f##* }"'), "rm -- 'Copy of '*"],
        alt=[loop("Copy\\ of\\ *", 'mv -- "$f" "${f:8}"'), loop("'Copy of '*", 'mv -- "$f" "${f/#Copy of /}"')])

    ren("strip-prefix", "strip draft- from the front of the md file names", loop("draft-*.md", 'mv -n -- "$f" "${f#draft-}"'),
        {"draft-roadmap.md": "roadmap.md", "draft-press release.md": "press release.md", "draft-draft-bio.md": "draft-bio.md"},
        ["draft-roadmap.pdf", "final-draft-speech.md", "notes.md"],
        wrong=[loop("draft-*", 'mv -n -- "$f" "${f#draft-}"'), loop("*draft-*.md", 'mv -n -- "$f" "${f/draft-/}"'), loop("draft-*.md", 'mv -n -- "$f" "${f##*draft-}"'), loop("draft-*.md", 'mv -n -- "$f" "${f%%-*}.md"')],
        alt=[loop("draft-*.md", 'mv -- "$f" "${f:6}"'), loop("draft-*.md", 'mv -- "$f" "${f/#draft-/}"')])

    ren("strip-prefix", "the wav files in stems start with a two digit number and an underscore, like 03_bass.wav. take that numbering off the front",
        loop("stems/[0-9][0-9]_*.wav", 'mv -n -- "$f" "stems/${${f:t}#*_}"'),
        {"stems/03_bass.wav": "stems/bass.wav", "stems/11_lead_vox.wav": "stems/lead_vox.wav", "stems/12_room mic.wav": "stems/room mic.wav"},
        ["stems/click.wav", "stems/03_bass.mid", "01_master.wav"],
        wrong=[loop("stems/[0-9][0-9]_*.wav", 'mv -n -- "$f" "stems/${${f:t}##*_}"'), loop("stems/*", 'mv -n -- "$f" "stems/${${f:t}#*_}"'), loop("stems/[0-9][0-9]_*.wav", 'mv -n -- "$f" "${f#*_}"'), loop("stems/[0-9][0-9]_*.wav", 'mv -n -- "$f" "stems/${${f:t}%%_*}.wav"')],
        alt=["cd stems && " + loop("[0-9][0-9]_*.wav", 'mv -- "$f" "${f:3}"'), loop("stems/[0-9][0-9]_*.wav", 'mv -- "$f" "${f:h}/${${f:t}:3}"')])

    # ---- insert before the extension ----
    ren("insert-before-ext", "add -draft to each docx name, before the extension, so plan.docx becomes plan-draft.docx",
        loop("*.docx", 'mv -n -- "$f" "${f:r}-draft.docx"'),
        {"plan.docx": "plan-draft.docx", "cover letter.docx": "cover letter-draft.docx", "spec.v3.docx": "spec.v3-draft.docx"},
        ["plan.pdf", "docx-tips.txt", "sent/offer.docx"],
        wrong=[loop("*.docx", 'mv -n -- "$f" "$f-draft"'), loop("*.docx", 'mv -n -- "$f" "draft-$f"'), loop("*.docx", 'mv -n -- "$f" "${f%%.*}-draft.docx"'), loop("*", 'mv -n -- "$f" "${f:r}-draft.docx"')],
        alt=[loop("*.docx", 'mv -- "$f" "${f%.docx}-draft.docx"'), loop("*.docx", 'mv -- "$f" "${f:r}-draft.${f:e}"')])

    ren("insert-before-ext", "the pngs in thumbs should have _small at the end of the name, but before .png",
        loop("thumbs/*.png", 'mv -n -- "$f" "${f:r}_small.png"'),
        {"thumbs/hero.png": "thumbs/hero_small.png", "thumbs/team photo.png": "thumbs/team photo_small.png"},
        ["thumbs/hero.webp", "thumbs/sizes.txt", "hero.png"],
        wrong=[loop("thumbs/*.png", 'mv -n -- "$f" "${f}_small"'), loop("thumbs/*", 'mv -n -- "$f" "${f:r}_small.png"'), loop("**/*.png", 'mv -n -- "$f" "${f:r}_small.png"'), loop("thumbs/*.png", 'mv -n -- "$f" "${f:t:r}_small.png"')],
        alt=[loop("thumbs/*.png", 'mv -- "$f" "${f%.png}_small.png"'), "cd thumbs && " + loop("*.png", 'mv -- "$f" "${f:r}_small.${f:e}"')])

    ren("insert-before-ext", "make a copy of each .key file here with ' backup' added to the name before the extension (talk.key gives 'talk backup.key')",
        loop("*.key", 'cp -- "$f" "${f:r} backup.key"'),
        {"talk.key": "talk backup.key", "all hands q1.key": "all hands q1 backup.key"},
        ["talk.pdf", "key.txt", "old/talk.key"], keep=True,
        wrong=[loop("*.key", 'cp -- "$f" "$f backup"'), loop("*.key", 'mv -- "$f" "${f:r} backup.key"'), loop("*.key", 'cp -- "$f" "${f:r}.backup.key"'), loop("*.key", 'cp -- "$f" "${f%% *} backup.key"')],
        alt=[loop("*.key", 'cp -p -- "$f" "${f%.key} backup.key"'), loop("*.key", 'cp -- "$f" "${f:r} backup.${f:e}"')])

    ren("insert-before-ext", "every file in assets needs -v2 at the end of its name but before its extension, whatever the extension is",
        loop("assets/*", 'mv -n -- "$f" "${f:r}-v2.${f:e}"'),
        {"assets/logo.svg": "assets/logo-v2.svg", "assets/hero image.png": "assets/hero image-v2.png", "assets/intro.final.mp4": "assets/intro.final-v2.mp4"},
        ["logo.svg", "assets.md"],
        wrong=[loop("assets/*", 'mv -n -- "$f" "$f-v2"'), loop("assets/*", 'mv -n -- "$f" "${f%%.*}-v2.${f:e}"'), loop("*", 'mv -n -- "$f" "${f:r}-v2.${f:e}"'), loop("assets/*", 'mv -n -- "$f" "${f:r}-v2"')],
        alt=[loop("assets/*.*", 'mv -- "$f" "${f%.*}-v2.${f##*.}"'), "cd assets && " + loop("*", 'mv -- "$f" "${f:r}-v2.${f:e}"')])

    ren("insert-before-ext", "rename the css files in build so that .min comes right before .css, e.g. site.css to site.min.css",
        loop("build/*.css", 'mv -n -- "$f" "${f:r}.min.css"'),
        {"build/site.css": "build/site.min.css", "build/print styles.css": "build/print styles.min.css"},
        ["build/site.js", "build/site.css.map", "site.css"],
        wrong=[loop("build/*.css", 'mv -n -- "$f" "$f.min"'), loop("build/*.css*", 'mv -n -- "$f" "${f:r}.min.css"'), loop("**/*.css", 'mv -n -- "$f" "${f:r}.min.css"'), loop("build/*.css", 'mv -n -- "$f" "${f:r}.min"')],
        alt=[loop("build/*.css", 'mv -- "$f" "${f%.css}.min.css"'), "cd build && " + loop("*.css", 'mv -- "$f" "${f:r}.min.${f:e}"')])

    ren("insert-before-ext", "add -2025 to each pdf name here, before the .pdf", loop("*.pdf", 'mv -n -- "$f" "${f:r}-2025.pdf"'),
        {"statement.pdf": "statement-2025.pdf", "donation receipts.pdf": "donation receipts-2025.pdf", "form.1099.pdf": "form.1099-2025.pdf"},
        ["statement.csv", "pdfs/", "statement.pdf.sig"],
        wrong=[loop("*.pdf", 'mv -n -- "$f" "$f-2025"'), loop("*.pdf", 'mv -n -- "$f" "2025-$f"'), loop("*.pdf*", 'mv -n -- "$f" "${f:r}-2025.pdf"'), loop("*.pdf", 'mv -n -- "$f" "${f%%.*}-2025.pdf"')],
        alt=[loop("*.pdf", 'mv -- "$f" "${f%.pdf}-2025.pdf"'), loop("*.pdf", 'mv -- "$f" "${f:r}-2025.${f:e}"')])

    ren("add-to-whole", "before i edit them, copy every png in art to the same full name with .orig stuck on the end",
        loop("art/*.png", 'cp -- "$f" "$f.orig"'),
        {"art/sprite sheet.png": "art/sprite sheet.png.orig", "art/tiles.v2.png": "art/tiles.v2.png.orig"},
        ["art/palette.gpl", "art/src/tiles.png", "icon.png"], keep=True,
        wrong=[loop("art/*.png", 'cp -- "$f" "${f:r}.orig"'), loop("art/*.png", 'mv -- "$f" "$f.orig"'), loop("art/*", 'cp -R -- "$f" "$f.orig"'), loop("**/*.png", 'cp -- "$f" "$f.orig"')],
        alt=[loop("art/*.png", 'cp -p -- "$f" "${f}.orig"'), "cd art && " + loop("*.png", 'cp -- "$f" "$f.orig"')])
