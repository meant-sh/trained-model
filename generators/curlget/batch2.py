"""Cases 26 to 50: other folders, several files, showing a URL, resuming, quiet downloads."""

from lib import C, get, text, hit

u = "https://example.net/files/Q4%20Report.pdf"
C("download-save-as", "changes", "Could you download " + u + " and save it under the name q4-report.pdf?",
  "curl -fL -o q4-report.pdf " + u, "curl -fLO " + u, "curl -fL " + u + " --output q4-report.pdf",
  [get("/files/Q4 Report.pdf", "p"), get("/files/Q3 Report.pdf", "other")],
  files={"q3-report.pdf": "%PDF-1.5 third quarter"},
  payloads={"p": "seq 4000 4900", "other": "seq 1 3"},
  saved={"q4-report.pdf": "p"})

NAME = "download-into-folder"

u = "https://fonts.example.com/inter/Inter-Regular.woff2"
C(NAME, "changes", "download " + u + " into the assets folder",
  "curl -fL --output-dir assets -O " + u, "curl -fLO " + u, "curl -fL -o assets/Inter-Regular.woff2 " + u,
  [get("/inter/Inter-Regular.woff2", "p"), get("/inter/Inter-Bold.woff2", "other")],
  files={"assets/Inter-Bold.woff2": "wOF2 bold face", "assets/site.css": "body{font-family:Inter}", "index.html": "<link href=assets/site.css>"},
  payloads={"p": "seq 400 1400 | gzip -n", "other": "seq 1 3"},
  saved={"assets/Inter-Regular.woff2": "p"})

u = "https://example.org/data/cities.csv"
C(NAME, "changes", "put " + u + " in ~/Downloads",
  "curl -fL --output-dir ~/Downloads -O " + u, "curl -fLO " + u, "curl -fL -o ~/Downloads/cities.csv " + u,
  [get("/data/cities.csv", "p")],
  files={"cities.csv": "name,pop\nOslo,700000", "countries.csv": "name\nNorway"},
  home_files={"Downloads/receipt-0412.txt": "paid 18.40"},
  payloads={"p": "printf '%s\\n' name,pop Oslo,709000 Bergen,289000 Tromso,78000"},
  saved={"$HOME/Downloads/cities.csv": "p"})

u = "https://releases.example.net/2026.12/changelog.md"
C(NAME, "changes", "save " + u + " under docs/ keeping its name",
  "curl -fL --output-dir docs -O " + u, "curl -fL -o docs " + u, "cd docs && curl -fLO " + u,
  [get("/2026.12/changelog.md", "p"), get("/2026.11/changelog.md", "other")],
  files={"changelog.md": "# My fork's changes\n- patched the importer", "docs/changelog-2026.11.md": "# 2026.11\n- fixes", "docs/index.md": "# Docs"},
  payloads={"p": "printf '%s\\n' '# 2026.12' '- new sync engine' '- drops macOS 12'", "other": "print old"},
  saved={"docs/changelog.md": "p"})

u = "https://static.example.com/icons/set-3/sprite.svg"
C(NAME, "changes", "download " + u + " to public/icons/set-3 - that folder doesnt exist yet so make it",
  "curl -fL --create-dirs --output-dir public/icons/set-3 -O " + u,
  "curl -fL --create-dirs -o public/icons/set-3 " + u,
  "mkdir -p public/icons/set-3 && curl -fL -o public/icons/set-3/sprite.svg " + u,
  [get("/icons/set-3/sprite.svg", "p")],
  files={"public/icons/set-2/sprite.svg": "<svg><!-- set 2 --></svg>", "public/index.html": "<svg><use href=icons/set-2/sprite.svg></svg>"},
  payloads={"p": "print -r -- '<svg xmlns=\"http://www.w3.org/2000/svg\"><symbol id=\"gear\"/></svg>'"},
  saved={"public/icons/set-3/sprite.svg": "p"})

u = "https://api.example.org/v2/schema"
C(NAME, "changes", "fetch " + u + " and save as vendor/acme/schema.json, creating the folders as needed",
  "curl -fL --create-dirs -o vendor/acme/schema.json " + u,
  "curl -fL --create-dirs --output-dir vendor/acme -O " + u,
  "mkdir -p vendor/acme; curl -fL -o vendor/acme/schema.json " + u,
  [get("/v2/schema", "p", headers={"Content-Type": "application/json"}), get("/v1/schema", "other")],
  files={"schema.json": '{"title":"local draft"}', "vendor/README": "third party files, do not edit"},
  payloads={"p": "print -r -- '{\"title\":\"acme v2\",\"type\":\"object\"}'", "other": "print v1"},
  saved={"vendor/acme/schema.json": "p"})

u = "https://example.com/dist/bundle.tar.gz"
C(NAME, "changes", "download " + u + " into the parent folder, one level up from here",
  "curl -fL --output-dir .. -O " + u, "curl -fLO " + u, "curl -fL -o ../bundle.tar.gz " + u,
  [get("/dist/bundle.tar.gz", "p")],
  files={"bundle.tar.gz": "gz local build, unreleased", "build.sh": "tar -czf bundle.tar.gz src"},
  home_files={"bundle-notes.txt": "ask Priya which bundle is live"},
  payloads={"p": "seq 60 1260 | gzip -n"},
  saved={"$HOME/bundle.tar.gz": "p"})

NAME = "download-several"

a, b = "https://example.com/legal/terms.pdf", "https://example.com/legal/privacy.pdf"
C(NAME, "changes", "download " + a + " and " + b,
  "curl -fLO " + a + " -O " + b, "curl -fLO " + a + " " + b, "curl -fL --remote-name-all " + a + " " + b,
  [get("/legal/terms.pdf", "a"), get("/legal/privacy.pdf", "b"), get("/legal/cookies.pdf", "c")],
  files={"terms-2024.pdf": "%PDF terms as of 2024"},
  payloads={"a": "seq 1 300", "b": "seq 301 640", "c": "seq 1 2"},
  saved={"terms.pdf": "a", "privacy.pdf": "b"})

a, b, c = ("https://cdn.example.org/lib/htmx.min.js", "https://static.example.net/css/pico.min.css",
           "https://img.example.com/brand/favicon.ico")
C(NAME, "changes", "three files to grab: " + a + " " + b + " " + c,
  "curl -fLO " + a + " -O " + b + " -O " + c, "curl -fL " + a + " " + b + " " + c,
  "curl -fLO " + a + " && curl -fLO " + b + " && curl -fLO " + c,
  [get("/lib/htmx.min.js", "a"), get("/css/pico.min.css", "b"), get("/brand/favicon.ico", "c")],
  files={"favicon.png": "PNG 32x32 placeholder", "index.html": "<script src=htmx.min.js></script>"},
  payloads={"a": "print -r -- '(function(){htmx=2})()'", "b": "print -r -- ':root{--pico-spacing:1rem}'", "c": "seq 16 160 | gzip -n"},
  saved={"htmx.min.js": "a", "pico.min.css": "b", "favicon.ico": "c"})

u = "https://bulk.example.net/parts/"
C(NAME, "changes", "get chunk-01.bin through chunk-05.bin from " + u,
  "curl -fLO '" + u + "chunk-[01-05].bin'", "curl -fLO " + u + "chunk-[01-05].bin",
  "for n in 01 02 03 04 05; do curl -fLO " + u + "chunk-$n.bin; done",
  [get("/parts/chunk-0%d.bin" % n, "c%d" % n) for n in range(1, 7)],
  files={"chunk-00.bin": "header chunk, fetched yesterday", "join.sh": "cat chunk-*.bin > whole.bin"},
  payloads=dict(("c%d" % n, "seq %d00 %d90" % (n, n)) for n in range(1, 7)),
  saved=dict(("chunk-0%d.bin" % n, "c%d" % n) for n in range(1, 6)))

u = "https://i18n.example.org/strings/"
C(NAME, "changes", "from " + u + " I need en.json, de.json and fr.json",
  "curl -fLO '" + u + "{en,de,fr}.json'", "curl -fLO " + u + "{en,de,fr}.json",
  "curl -fLO " + u + "en.json -O " + u + "de.json -O " + u + "fr.json",
  [get("/strings/%s.json" % n, n) for n in ("en", "de", "fr", "es")],
  files={"es.json": '{"hello":"hola"}', "en.json": '{"hello":"hi (stale)"}'},
  payloads={"en": "print -r -- '{\"hello\":\"hello\"}'", "de": "print -r -- '{\"hello\":\"hallo\"}'",
            "fr": "print -r -- '{\"hello\":\"bonjour\"}'", "es": "print server-es"},
  saved={"en.json": "en", "de.json": "de", "fr.json": "fr"})

a, b = "https://db.example.com/dumps/users.sql.gz", "https://db.example.com/dumps/orders.sql.gz"
C(NAME, "changes", "download both " + a + " and " + b + " into backups/",
  "curl -fL --output-dir backups -O " + a + " -O " + b, "curl -fLO " + a + " -O " + b,
  "curl -fL -o backups/users.sql.gz " + a + " -o backups/orders.sql.gz " + b,
  [get("/dumps/users.sql.gz", "a"), get("/dumps/orders.sql.gz", "b")],
  files={"backups/users.sql.gz.old": "gz users, last week", "users.sql.gz": "gz scratch copy with local edits"},
  payloads={"a": "seq 1 800 | gzip -n", "b": "seq 800 1900 | gzip -n"},
  saved={"backups/users.sql.gz": "a", "backups/orders.sql.gz": "b"})

NAME = "show"

u = "https://example.com/motd.txt"
C(NAME, "reports", "show me " + u,
  "curl " + u, "curl -fLO " + u, "curl -s " + u,
  [text("/motd.txt", "Server maintenance on Sunday 02:00 UTC\n")],
  files={"motd.txt": "local draft: welcome back, team"},
  has=["Server maintenance on Sunday 02:00 UTC"])

u = "http://localhost:4000/healthz"
C(NAME, "reports", "whats at " + u,
  "curl " + u, "curl -I " + u, "curl -sS " + u,
  [text("/healthz", "ok db=up cache=up queue=degraded\n"), text("/health", "moved to /healthz\n")],
  files={"healthz.log": "09:00 ok\n09:05 ok"},
  has=["ok db=up cache=up queue=degraded"], lacks=["HTTP/1.1"])

u = "https://wttr.example.net/Lisbon?format=3"
C(NAME, "reports", "print " + u,
  "curl '" + u + "'", "curl " + u, 'curl -s "' + u + '"',
  [text("/Lisbon", "Lisbon: partly cloudy +16C\n"), text("/Porto", "Porto: rain +12C\n")],
  files={"Lisbon": "trip packing list"},
  has=["Lisbon: partly cloudy +16C"],
  hits=[hit("/Lisbon", '.params.format == ["3"]')])

u = "https://short.example.org/r/kb42"
C(NAME, "reports", "show " + u + " - it is a redirect, follow it",
  "curl -L " + u, "curl " + u, "curl -sL " + u,
  [get("/r/kb42", redirect="https://kb.example.org/articles/42-reset-your-password"),
   text("/articles/42-reset-your-password", "To reset your password open Settings and choose Security.\n")],
  files={"kb42": "ticket notes for kb42"},
  has=["To reset your password open Settings and choose Security."])

u = "https://config.example.net/env/prod.env"
C(NAME, "reports", "cat " + u + " to the terminal, don't save it",
  "curl " + u, "curl -fLO " + u + " && cat prod.env", "curl -s " + u,
  [text("/env/prod.env", "LOG_LEVEL=warn\nREGION=eu-west-3\n"), text("/env/dev.env", "LOG_LEVEL=debug\n")],
  files={"prod.env": "LOG_LEVEL=info\nREGION=local-override", "dev.env": "LOG_LEVEL=debug"},
  has=["LOG_LEVEL=warn", "REGION=eu-west-3"])

NAME = "resume"

u = "https://isos.example.org/images/tern-os-12.1.iso"
C(NAME, "changes", "my download of " + u + " got cut off, pick it up where it stopped",
  "curl -fLO -C - " + u, "curl -fLO " + u, "curl -L -C - -O " + u,
  [get("/images/tern-os-12.1.iso", "p")],
  files={"tern-os-12.1.iso": ("sh", 'head -c 40000 "$HOME/.expected/p"'), "tern-os-12.0.iso": "CD001 full image of 12.0"},
  payloads={"p": "seq 1 20000"},
  saved={"tern-os-12.1.iso": "p"},
  hits=[hit("/images/tern-os-12.1.iso", '.headers.range == "bytes=40000-"')])

u = "https://video.example.com/raw/talk-day2.mkv"
C(NAME, "changes", "resume " + u,
  "curl -fLO -C - " + u, "curl -fL -C - " + u, "curl -fL --continue-at - -o talk-day2.mkv " + u,
  [get("/raw/talk-day2.mkv", "p"), get("/raw/talk-day1.mkv", "other")],
  files={"talk-day2.mkv": ("sh", 'head -c 65536 "$HOME/.expected/p"'), "talk-day1.mkv": "matroska day one, complete"},
  payloads={"p": "seq 100000 125000", "other": "seq 1 3"},
  saved={"talk-day2.mkv": "p"},
  hits=[hit("/raw/talk-day2.mkv", '.headers.range == "bytes=65536-"')])

u = "https://dl.example.net/get?id=7731"
C(NAME, "changes", "the transfer of " + u + " into dataset.parquet died halfway. continue it, do not start from zero",
  "curl -fL -C - -o dataset.parquet '" + u + "'", "curl -fL -o dataset.parquet '" + u + "'",
  "curl -L -C - '" + u + "' -o dataset.parquet",
  [get("/get", "p")],
  files={"dataset.parquet": ("sh", 'head -c 12345 "$HOME/.expected/p"'), "dataset.parquet.md5": "0f3c  dataset.parquet"},
  payloads={"p": "seq 500 9000"},
  saved={"dataset.parquet": "p"},
  hits=[hit("/get", '.params.id == ["7731"] and .headers.range == "bytes=12345-"')])

NAME = "quiet-and-fail"

u = "https://example.net/pkg/libfoo-3.2.tgz"
C(NAME, "changes", "download " + u + " with no progress bar, but still tell me if it fails",
  "curl -fsSLO " + u, "curl -fLO " + u, "curl -fsSL -o libfoo-3.2.tgz " + u,
  [get("/pkg/libfoo-3.2.tgz", "p")],
  files={"libfoo-3.1.tgz": "gz libfoo 3.1"},
  payloads={"p": "seq 32 1320 | gzip -n"},
  saved={"libfoo-3.2.tgz": "p"}, err_empty=True)

u = "https://updates.example.com/feeds/stable.xml"
C(NAME, "changes", "quietly fetch " + u + " (keep the name). errors should still show up",
  "curl -fsSLO " + u, "curl -fsLO " + u, "curl -fsSL -O " + u,
  [get("/feeds/beta.xml", "other")],
  files={"beta.xml": "<feed channel=\"beta\"/>"},
  payloads={"other": "print beta"},
  err_has=["404"], extra=['! grep -qF "% Total" "$MEANT_STDERR"'], hits=[hit("/feeds/stable.xml")])

u = "https://cdn.example.org/models/tiny.gguf"
C(NAME, "changes", "silent download of " + u + " to model.bin, only print something when there is an error",
  "curl -fsSL -o model.bin " + u, "curl -fL -o model.bin " + u, "curl -fsSL " + u + " > model.bin",
  [get("/models/tiny.gguf", "p")],
  files={"tiny.gguf": "GGUF v2 quantised, older", "model.bin.sha256": "ab12  model.bin"},
  payloads={"p": "seq 9000 10400 | gzip -n"},
  saved={"model.bin": "p"}, err_empty=True)

u = "https://example.com/exports/latest.csv"
C(NAME, "changes", "download " + u + " . if the server answers with an error, do not save the error page as the csv",
  "curl -fLO " + u, "curl -LO " + u, "curl -fL -o latest.csv " + u,
  [get("/exports/latest.csv", status=500, body="<html><h1>500 Internal Server Error</h1></html>\n")],
  files={"previous.csv": "id,amount\n1,20"},
  hits=[hit("/exports/latest.csv")])

u = "https://conf.example.net/team/settings.json"
C(NAME, "changes", "update settings.json from " + u + " but if the server returns an http error leave my file alone",
  "curl -fLO " + u, "curl -LO " + u, "curl -fL -o settings.json " + u,
  [get("/team/settings.json", status=503, body="Service Unavailable\n")],
  files={"settings.json": '{"theme":"solarized","tabs":2}', "settings.local.json": '{"tabs":4}'},
  hits=[hit("/team/settings.json")])
