"""Cases 1 to 25: downloads that keep the remote name, and downloads saved under a chosen name."""

from lib import C, get, text, hit

NAME = "download-remote-name"

u = "https://downloads.example.com/releases/v2.4.1/kestrel-2.4.1.tar.gz"
C(NAME, "changes", "download " + u,
  "curl -fLO " + u, "curl -fL " + u, "curl -fL -o kestrel-2.4.1.tar.gz " + u,
  [get("/releases/v2.4.1/kestrel-2.4.1.tar.gz", "new"), get("/releases/v2.4.0/kestrel-2.4.0.tar.gz", "old")],
  files={"notes.txt": "upgrade kestrel on friday", "kestrel-2.3.0.tar.gz": "old archive bytes 2.3.0"},
  payloads={"new": "seq 1 900 | gzip -n", "old": "seq 5 50"},
  saved={"kestrel-2.4.1.tar.gz": "new"})

u = "https://static.example.org/img/banner-wide.png"
C(NAME, "changes", "grab " + u + " pls",
  "curl -fLO " + u, "curl -fL -o banner.png " + u, "curl -LO " + u,
  [get("/img/banner-wide.png", "p"), get("/img/banner.png", "other")],
  files={"banner.png": "PNG small banner v1", "index.html": "<img src=banner.png>"},
  payloads={"p": "seq 100 420", "other": "seq 1 9"},
  saved={"banner-wide.png": "p"})

u = "https://files.example.net/datasets/2026/q3/sales.by.region.csv"
C(NAME, "changes", "can you fetch " + u + " into this folder?",
  "curl -fLO " + u, "curl -fL " + u + " > sales.csv", "curl -fL --remote-name " + u,
  [get("/datasets/2026/q3/sales.by.region.csv", "p")],
  files={"sales.csv": "region,total\nnorth,120\nsouth,95", "README.md": "# Q3 numbers"},
  payloads={"p": "printf '%s\\n' region,total north,412 south,388 east,290 west,301"},
  saved={"sales.by.region.csv": "p"})

u = "http://mirror.example.org/pub/fonts/inter-4.0.zip"
C(NAME, "changes", "dl " + u,
  "curl -fLO " + u, "curl -fL -o " + u, "curl -fsSLO " + u,
  [get("/pub/fonts/inter-4.0.zip", "p")],
  files={"inter-3.19.zip": "PK old font pack"},
  payloads={"p": "seq 1 1500 | gzip -n"},
  saved={"inter-4.0.zip": "p"})

u = "https://cdn.example.com/assets/js/vendor/chart.min.js"
C(NAME, "changes", "I need the file at " + u + " saved here",
  "curl -fLO " + u, "curl -fL -o chart.js " + u, "curl -fL -O " + u,
  [get("/assets/js/vendor/chart.min.js", "p"), get("/assets/js/vendor/chart.js", "other")],
  files={"chart.js": "// my wrapper around the chart library", "app.js": "import './chart.js'"},
  payloads={"p": "print -r -- '!function(){var c=\"chart 4.4.7 minified\"}();'", "other": "print unminified"},
  saved={"chart.min.js": "p"})

u = "https://docs.example.net/handbook/handbook.pdf"
C(NAME, "changes", "pull down a fresh copy of " + u + ", the handbook.pdf I have here is outdated",
  "curl -fLO " + u, "curl -fL " + u, "curl -fL -o handbook.pdf " + u,
  [get("/handbook/handbook.pdf", "p")],
  files={"handbook.pdf": "%PDF-1.4 handbook edition 2024", "handbook-notes.md": "p. 14: ask about leave policy"},
  payloads={"p": "seq 2026 3400"},
  saved={"handbook.pdf": "p"})

u = "https://example.com/robots.txt"
C(NAME, "changes", "get me " + u + " as a file",
  "curl -fLO " + u, "curl " + u, "curl -fL -o robots.txt " + u,
  [get("/robots.txt", "p")],
  files={"sitemap.xml": "<urlset></urlset>"},
  payloads={"p": "printf '%s\\n' 'User-agent: *' 'Disallow: /private/' 'Sitemap: https://example.com/sitemap.xml'"},
  saved={"robots.txt": "p"})

u = "http://localhost:8080/builds/nightly/setup_x64.pkg"
C(NAME, "changes", "download the installer from " + u,
  "curl -fLO " + u, "curl -fL -o setup.pkg " + u, "curl -fLO --no-progress-meter " + u,
  [get("/builds/nightly/setup_x64.pkg", "p"), get("/builds/stable/setup_x64.pkg", "stable")],
  files={"setup_x86.pkg": "xar! 32 bit installer"},
  payloads={"p": "seq 7000 8200 | gzip -n", "stable": "seq 1 5"},
  saved={"setup_x64.pkg": "p"})

u = "https://archive.example.org/logs/2026-11-30/access.log.gz"
C(NAME, "changes", "save " + u + " to the current directory, same filename",
  "curl -fLO " + u, "curl -fL -o access.log " + u, "curl -fL -o ./access.log.gz " + u,
  [get("/logs/2026-11-30/access.log.gz", "p"), get("/logs/2026-11-29/access.log.gz", "other")],
  files={"access.log": "10.0.0.4 GET /index.html 200", "error.log.gz": "gz error log"},
  payloads={"p": "seq 1 2400 | gzip -n", "other": "seq 1 3"},
  saved={"access.log.gz": "p"})

u = "https://get.example.net/cli/latest/meadow-cli_darwin_arm64.tar.xz"
C(NAME, "changes", "Hello, please to download " + u + " for me. Thank you",
  "curl -fLO " + u, "curl -fL " + u + " -o meadow-cli.tar.xz", "curl -fL " + u + " -O",
  [get("/cli/latest/meadow-cli_darwin_arm64.tar.xz", "p")],
  files={"meadow-cli_darwin_amd64.tar.xz": "xz intel build", "install.md": "unpack, then move meadow to ~/bin"},
  payloads={"p": "seq 300 1900 | gzip -n"},
  saved={"meadow-cli_darwin_arm64.tar.xz": "p"})

u = "https://go.example.com/dl/report-final.pdf"
C(NAME, "changes", u + " redirects to some CDN. download it, keeping the name report-final.pdf",
  "curl -fLO " + u, "curl -O " + u, "curl -fL -o report-final.pdf " + u,
  [get("/dl/report-final.pdf", redirect="https://cdn-eu.example.net/blobs/9f3a77"), get("/blobs/9f3a77", "p")],
  files={"report-draft.pdf": "%PDF-1.7 draft, do not send"},
  payloads={"p": "seq 40 990"},
  saved={"report-final.pdf": "p"})

u = "https://data.example.org/exports/users_2026-12.ndjson"
C(NAME, "changes", "wget " + u,
  "curl -fLO " + u, "curl -fL " + u, "curl -fL -o users_2026-12.ndjson " + u,
  [get("/exports/users_2026-12.ndjson", "p"), get("/exports/users_2026-11.ndjson", "other")],
  files={"users_2026-11.ndjson": '{"id":1,"name":"ana"}\n{"id":2,"name":"bo"}'},
  payloads={"p": "printf '{\"id\":%s}\\n' 1 2 3 4 5 6 7", "other": "print stale"},
  saved={"users_2026-12.ndjson": "p"})

u = "https://media.example.com/podcasts/ep-112/audio.final.mp3"
C(NAME, "changes", "downlaod " + u,
  "curl -fLO " + u, "curl -fL -o audio.mp3 " + u, "curl -L -O " + u,
  [get("/podcasts/ep-112/audio.final.mp3", "p"), get("/podcasts/ep-111/audio.final.mp3", "other")],
  files={"audio.mp3": "ID3 episode 111 rough cut", "shownotes-112.txt": "guest: R. Okafor"},
  payloads={"p": "seq 112 2112 | gzip -n", "other": "seq 1 4"},
  saved={"audio.final.mp3": "p"})

u = "https://raw.example.net/acme/tools/main/scripts/bootstrap.sh"
C(NAME, "changes", "need " + u + " in this dir",
  "curl -fLO " + u, "curl -fL " + u + " | sh", "curl -fL -o bootstrap.sh " + u,
  [get("/acme/tools/main/scripts/bootstrap.sh", "p")],
  files={"bootstrap.sh.bak": "#!/bin/sh\necho old bootstrap", "Makefile": "setup:\n\tsh bootstrap.sh"},
  payloads={"p": "printf '%s\\n' '#!/bin/sh' 'echo bootstrap ran > bootstrap.ran'"},
  saved={"bootstrap.sh": "p"})

u = "https://api.example.com/v3/schema/openapi.yaml"
C(NAME, "changes", "fetch the schema file " + u + " and keep it next to my other yaml files",
  "curl -fLO " + u, "curl -fL -o openapi.old.yaml " + u, "curl -fL -o openapi.yaml " + u,
  [get("/v3/schema/openapi.yaml", "p"), get("/v2/schema/openapi.yaml", "other")],
  files={"docker-compose.yaml": "services:\n  api:\n    image: acme/api:3", "openapi.old.yaml": "openapi: 3.0.0\ninfo:\n  version: 2.9"},
  payloads={"p": "printf '%s\\n' 'openapi: 3.1.0' 'info:' '  version: 3.4' 'paths: {}'", "other": "print v2"},
  saved={"openapi.yaml": "p"})

u = "https://packages.example.org/deb/pool/main/t/tern/tern_1.8.2-1_all.deb"
C(NAME, "changes", "How do I download " + u + " ?",
  "curl -fLO " + u, "curl -fL " + u, "curl -fLO '" + u + "'",
  [get("/deb/pool/main/t/tern/tern_1.8.2-1_all.deb", "p")],
  files={"tern_1.8.1-1_all.deb": "!<arch> debian-binary 1.8.1"},
  payloads={"p": "seq 182 1820 | gzip -n"},
  saved={"tern_1.8.2-1_all.deb": "p"})

u = "https://img.example.org/gallery/2026/IMG_4471.HEIC"
C(NAME, "changes", u + " download",
  "curl -fLO " + u, "curl -fL -o IMG_4471.heic " + u, "curl -fL -o IMG_4471.HEIC " + u,
  [get("/gallery/2026/IMG_4471.HEIC", "p"), get("/gallery/2026/IMG_4470.HEIC", "other")],
  files={"IMG_4470.HEIC": "heic photo 4470", "captions.txt": "4470 harbour at dusk\n4471 the ferry"},
  payloads={"p": "seq 4471 5471", "other": "seq 1 2"},
  saved={"IMG_4471.HEIC": "p"})

u = "https://ci.example.com/artifacts/build-8812/coverage.xml"
C(NAME, "changes", "store a local copy of " + u,
  "curl -fLO " + u, "curl -fL " + u + " > coverage-old.xml", "curl -fL " + u + " > coverage.xml",
  [get("/artifacts/build-8812/coverage.xml", "p"), get("/artifacts/build-8811/coverage.xml", "other")],
  files={"coverage-old.xml": '<coverage line-rate="0.71"/>', "junit.xml": "<testsuite tests=\"48\"/>"},
  payloads={"p": "print -r -- '<coverage line-rate=\"0.83\" build=\"8812\"/>'", "other": "print 8811"},
  saved={"coverage.xml": "p"})

u = "http://reports.example.net:9000/dump/inventory.json"
C(NAME, "changes", "theres a json dump at " + u + " , download it here",
  "curl -fLO " + u, "curl -s " + u + " | jq .", "curl -fL -o inventory.json " + u,
  [get("/dump/inventory.json", "p", headers={"Content-Type": "application/json"})],
  files={"inventory.schema.json": '{"type":"array"}', "inventory.csv": "sku,qty\nA-1,4"},
  payloads={"p": "print -r -- '[{\"sku\":\"A-1\",\"qty\":4},{\"sku\":\"B-7\",\"qty\":0}]'"},
  saved={"inventory.json": "p"})

NAME = "download-save-as"

u = "https://example.org/latest"
C(NAME, "changes", "download " + u + " and save it as release-notes.html",
  "curl -fL -o release-notes.html " + u, "curl -fLO " + u, "curl -fL " + u + " > release-notes.html",
  [get("/latest", "p")],
  files={"release-notes-old.html": "<h1>1.0</h1>"},
  payloads={"p": "print -r -- '<h1>Release 2.0</h1><p>Faster sync.</p>'"},
  saved={"release-notes.html": "p"})

u = "https://api.example.com/v1/export?format=csv&year=2026"
C(NAME, "changes", "save " + u + " to export-2026.csv",
  "curl -fL -o export-2026.csv '" + u + "'", "curl -fL -o export-2026.csv " + u,
  'curl -fL --output export-2026.csv "' + u + '"',
  [get("/v1/export", "p")],
  files={"export-2025.csv": "id,total\n1,10", "export": "not a csv, a notes file"},
  payloads={"p": "printf '%s\\n' id,total 1,44 2,61 3,17"},
  saved={"export-2026.csv": "p"},
  hits=[hit("/v1/export", '.params.format == ["csv"] and .params.year == ["2026"]')])

u = "http://localhost:3000/api/config"
C(NAME, "changes", "fetch " + u + " and write it to config.backup.json (dont touch config.json)",
  "curl -fL -o config.backup.json " + u, "curl -fL -o config.json " + u, "curl -fsSL " + u + " -o config.backup.json",
  [get("/api/config", "p", headers={"Content-Type": "application/json"})],
  files={"config.json": '{"port": 3000, "debug": true}'},
  payloads={"p": "print -r -- '{\"port\":3000,\"debug\":false,\"region\":\"eu\"}'"},
  saved={"config.backup.json": "p"})

u = "https://dl.example.net/v/1.9/tool"
C(NAME, "changes", "download " + u + " and call it tool-1.9",
  "curl -fL -o tool-1.9 " + u, "curl -fLO " + u, "curl -fLo tool-1.9 " + u,
  [get("/v/1.9/tool", "p"), get("/v/1.8/tool", "other")],
  files={"tool": "#!/bin/sh\necho tool 1.8", "tool-1.8": "#!/bin/sh\necho tool 1.8"},
  payloads={"p": "printf '%s\\n' '#!/bin/sh' 'echo tool 1.9'", "other": "print 1.8"},
  saved={"tool-1.9": "p"})

u = "https://status.example.com/"
C(NAME, "changes", "put the page " + u + " in a file named status.html",
  "curl -fL -o status.html " + u, "curl -fLO " + u, "curl -fL " + u + " > status.html",
  [get("/", "p", headers={"Content-Type": "text/html"})],
  files={"status.txt": "checked monday: all green"},
  payloads={"p": "print -r -- '<html><body>All systems operational</body></html>'"},
  saved={"status.html": "p"})

u = "https://lists.example.org/en/words-2026.txt"
C(NAME, "changes", "replace my old words.txt with the list at " + u,
  "curl -fL -o words.txt " + u, "curl -fLO " + u, "curl -fL " + u + " > words.txt",
  [get("/en/words-2026.txt", "p")],
  files={"words.txt": "apple\nbanana", "words-custom.txt": "zyzzyva"},
  payloads={"p": "printf '%s\\n' apple banana cherry damson elderberry"},
  saved={"words.txt": "p"})
