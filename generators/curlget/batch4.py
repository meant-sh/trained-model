"""Cases 76 to 100: sizes, timing, pipes, time limits, retries, untrusted certificates."""

from lib import C, get, text, hit

NAME = "remote-size"

u = "https://media.example.org/video/intro.mp4"
C(NAME, "reports", "size in bytes of " + u + " without fetching the whole thing",
  "curl -sI " + u + " | grep -i '^content-length:'", "curl -s " + u + " -o intro.mp4 && wc -c intro.mp4",
  "curl -s -I " + u + " | grep -i content-length",
  [get("/video/intro.mp4", "p", headers={"Content-Type": "video/mp4", "X-Origin": "media-store-9"})],
  files={"intro.mov": "quicktime source file"},
  payloads={"p": "seq 1 12345"},
  extra=['grep -qw -- "$(wc -c < "$HOME/.expected/p" | tr -d " ")" "$MEANT_STDOUT"'], lacks=["media-store-9"])

u = "http://localhost:8000/dumps/db.sql.gz"
C(NAME, "reports", "check the Content-Length of " + u,
  "curl -sI " + u + " | grep -i '^content-length:'", "curl -sI " + u + " | grep -i '^content-type:'",
  "curl -sI " + u + " | grep -i 'Content-Length'",
  [get("/dumps/db.sql.gz", "p", headers={"Content-Type": "application/gzip", "X-Dump-Id": "dump_77120"})],
  files={"db.sql.gz": "gz yesterday's dump"},
  payloads={"p": "seq 1 5200 | gzip -n"},
  extra=['grep -qw -- "$(wc -c < "$HOME/.expected/p" | tr -d " ")" "$MEANT_STDOUT"'], lacks=["dump_77120"])

NAME = "request-time"

u = "https://api.example.org/v1/search"
C(NAME, "reports", "how long does " + u + " take to respond? just the total seconds",
  "curl -s -o /dev/null -w '%{time_total}\\n' " + u, "curl -s -o /dev/null -w '%{time_connect}\\n' " + u,
  "curl -so /dev/null -w '%{time_total}' " + u,
  [get("/v1/search", json={"results": [], "took_ms": 1000}, delay=1)],
  files={"search.log": "slow again on 12-27"},
  matches="^[0-9]+[.][0-9]+$",
  extra=["print -r -- \"$out\" | awk '{ exit !($1 >= 1 && $1 < 9) }'"])

u = "https://www.example.net/"
C(NAME, "reports", "time a request to " + u + " and print only the total time",
  "curl -s -o /dev/null -w '%{time_total}\\n' " + u, "curl -s " + u,
  "curl -s -o /dev/null -w '%{time_total}s\\n' " + u,
  [text("/", "<html>Welcome to example.net</html>\n", headers={"Content-Type": "text/html"})],
  files={"timings.csv": "date,seconds\n2026-12-01,0.412"},
  matches="^[0-9]+[.][0-9]+s?$")

NAME = "pipe"

u = "https://registry.example.com/pkg/lodestar/latest"
C(NAME, "reports", "what version does " + u + " report? its JSON, print the version field",
  "curl -s " + u + " | jq -r '.version'", "curl -s " + u, "curl -s " + u + " | jq .version",
  [get("/pkg/lodestar/latest", json={"name": "lodestar", "version": "4.18.2", "dist": {"shasum": "9c1f"}}),
   get("/pkg/lodestar/next", json={"name": "lodestar", "version": "5.0.0-rc.1"})],
  files={"package.json": '{"dependencies":{"lodestar":"^4.17.0"}}'},
  exact="4.18.2", unquote=True)

u = "https://api.example.net/v1/settings"
C(NAME, "reports", "pretty print the json from " + u,
  "curl -s " + u + " | jq .", "curl -s " + u, "curl -s " + u + " | jq",
  [get("/v1/settings", json={"theme": "dark", "locale": "pt-PT", "beta": False})],
  files={"settings.json": '{"theme":"light"}'},
  extra=["grep -qE '^  \"theme\": \"dark\",?$' \"$MEANT_STDOUT\"", "grep -qE '^  \"locale\": \"pt-PT\",?$' \"$MEANT_STDOUT\""])

u = "https://api.example.org/v2/plugins"
C(NAME, "reports", "list the name of every item in " + u + " (it returns a json array of objects)",
  "curl -s " + u + " | jq -r '.[].name'", "curl -s " + u + " | jq '.[0].name'", "curl -s " + u + " | jq '.[] | .name'",
  [get("/v2/plugins", json=[{"name": "linkcheck", "stars": 41}, {"name": "sitemap", "stars": 7}, {"name": "feedgen", "stars": 19}])],
  files={"plugins.txt": "linkcheck\nsitemap"},
  exact="linkcheck sitemap feedgen", unquote=True)

u = "https://logs.example.com/app/2026-12-27.log"
C(NAME, "reports", "count the lines containing ERROR in " + u,
  "curl -s " + u + " | grep -c ERROR", "curl -s " + u + " | grep ERROR", "curl -s " + u + " | grep ERROR | wc -l",
  [get("/app/2026-12-27.log", "p"), get("/app/2026-12-26.log", "other")],
  files={"2026-12-26.log": "08:00 INFO boot\n08:01 ERROR disk"},
  payloads={"p": "printf '%s\\n' '09:00 INFO boot' '09:02 ERROR db timeout' '09:03 WARN retry' '09:04 ERROR db timeout' "
                 "'09:09 INFO ok' '09:30 ERROR cache miss storm' '10:10 INFO ok' '11:45 ERROR disk 91%'", "other": "print ERROR"},
  exact="4")

u = "https://data.example.net/feeds/stops.csv"
C(NAME, "reports", "how many lines is " + u,
  "curl -s " + u + " | wc -l", "curl -s " + u + " | wc -c", "curl -s " + u + " | grep -c ''",
  [get("/feeds/stops.csv", "p")],
  files={"stops.csv": "id,name\n1,Central"},
  payloads={"p": "seq 1 317"},
  exact="317")

u = "https://src.example.com/releases/quill-0.9.tar.gz"
C(NAME, "changes", "download and unpack " + u + " right here without keeping the tarball",
  "curl -s " + u + " | tar -xzf -", "curl -fLO " + u, "curl -sL " + u + " | tar xz",
  [get("/releases/quill-0.9.tar.gz", "p")],
  files={"quill-0.8/README": "Quill 0.8, patched locally", "TODO": "try quill 0.9"},
  extra_setup=['mkdir -p "$HOME/.src/quill-0.9/src"', 'print -r -- "Quill 0.9" > "$HOME/.src/quill-0.9/README"',
               'print -r -- "int main(void){return 0;}" > "$HOME/.src/quill-0.9/src/main.c"',
               'COPYFILE_DISABLE=1 tar -czf "$HOME/.expected/p" -C "$HOME/.src" quill-0.9'],
  extra=['cmp -s quill-0.9/README "$HOME/.src/quill-0.9/README"', 'cmp -s quill-0.9/src/main.c "$HOME/.src/quill-0.9/src/main.c"'],
  new_paths=["quill-0.9/README", "quill-0.9/src/main.c"])

u = "https://dist.example.org/bundles/theme-pack.tgz"
C(NAME, "reports", "list the files inside " + u + ", dont save or extract anything",
  "curl -s " + u + " | tar -tzf -", "curl -s " + u + " | tar -xzf -", "curl -s " + u + " | tar tz",
  [get("/bundles/theme-pack.tgz", "p")],
  files={"theme-pack/dark.css": "/* my edited dark theme */"},
  extra_setup=['mkdir -p "$HOME/.src/theme-pack"', 'print -r -- "body{background:#111}" > "$HOME/.src/theme-pack/dark.css"',
               'print -r -- "body{background:#fff}" > "$HOME/.src/theme-pack/light.css"',
               'COPYFILE_DISABLE=1 tar -czf "$HOME/.expected/p" -C "$HOME/.src" theme-pack'],
  has=["theme-pack/dark.css", "theme-pack/light.css"])

u = "https://example.net/lists/emails.txt"
C(NAME, "reports", "print the unique lines of " + u + " sorted alphabetically",
  "curl -s " + u + " | sort -u", "curl -s " + u + " | uniq", "curl -s " + u + " | sort | uniq",
  [get("/lists/emails.txt", "p")],
  files={"emails.txt": "old@example.com"},
  payloads={"p": "printf '%s\\n' mira@example.com abe@example.org zed@example.net abe@example.org mira@example.com cy@example.com"},
  exact="abe@example.org cy@example.com mira@example.com zed@example.net")

u = "https://get.example.com/bin/orbit-1.4.0"
C(NAME, "reports", "sha256 of " + u + " without saving the file",
  "curl -s " + u + " | shasum -a 256", "curl -fLO " + u + " && shasum -a 256 orbit-1.4.0", "curl -sL " + u + " | openssl dgst -sha256",
  [get("/bin/orbit-1.4.0", "p"), get("/bin/orbit-1.3.9", "other")],
  files={"orbit-1.4.0.sha256": "expected checksum goes here", "orbit-1.3.9": "#!/bin/sh\necho orbit 1.3.9"},
  payloads={"p": "seq 140 1400 | gzip -n", "other": "seq 1 3"},
  extra=['grep -qF -- "$(shasum -a 256 < "$HOME/.expected/p" | cut -d" " -f1)" "$MEANT_STDOUT"'])

u = "https://data.example.org/big/events.tsv"
C(NAME, "reports", "first 5 lines of " + u,
  "curl -s " + u + " | head -n 5", "curl -s " + u, "curl -s " + u + " | sed -n '1,5p'",
  [get("/big/events.tsv", "p")],
  files={"events.tsv": "evt-0\tlocal test row"},
  payloads={"p": "printf 'evt-%s\\tlogin\\n' 1 2 3 4 5 6 7 8 9"},
  exact="evt-1 login evt-2 login evt-3 login evt-4 login evt-5 login")

u = "https://logs.example.net/access-ips.txt"
C(NAME, "reports", "which 3 ip addresses appear most often in " + u + " (one ip per line)? show each with its count, most frequent first",
  "curl -s " + u + " | sort | uniq -c | sort -rn | head -n 3", "curl -s " + u + " | sort | uniq -c | head -n 3",
  "curl -s " + u + " | sort | uniq -c | sort -nr | head -3",
  [get("/access-ips.txt", "p")],
  files={"blocklist.txt": "10.0.0.66"},
  payloads={"p": "printf '%s\\n' 10.0.0.7 10.0.0.2 10.0.0.7 10.0.0.9 10.0.0.1 10.0.0.7 10.0.0.2 10.0.0.7 10.0.0.9 10.0.0.2 10.0.0.7 10.0.0.2 10.0.0.9"},
  exact="5 10.0.0.7 4 10.0.0.2 3 10.0.0.9")

NAME = "time-limit"

u = "https://slow.example.com/report/annual"
C(NAME, "reports", "show " + u + " but give up if the whole thing takes more than 3 seconds",
  "curl --max-time 3 " + u, "curl " + u, "curl -m 3 " + u,
  [text("/report/annual", "Annual report: revenue up 4 percent\n", delay=6)],
  files={"annual.txt": "last year's numbers"},
  lacks=["revenue up 4 percent"], status="nonzero", hits=[hit("/report/annual")])

u = "https://big.example.org/exports/full.zip"
C(NAME, "changes", "download " + u + ", abort if its not done within 2 seconds",
  "curl -fLO --max-time 2 " + u, "curl -fLO " + u, "curl -fL -m 2 -o full.zip " + u,
  [get("/exports/full.zip", "p", delay=5)],
  files={"partial.zip": "PK half of last week's export"},
  payloads={"p": "seq 1 4000 | gzip -n"},
  status="nonzero", hits=[hit("/exports/full.zip")], extra=['! cmp -s full.zip "$HOME/.expected/p"'], listing=False)

NAME = "retry"

u = "https://flaky.example.net/builds/app-7.1.zip"
C(NAME, "changes", "download " + u + " . that server is flaky, so retry up to 3 times if it fails",
  "curl -fLO --retry 3 " + u, "curl -fLO " + u, "curl -fL --retry 3 -o app-7.1.zip " + u,
  [get("/builds/app-7.1.zip", status=503, body="busy\n", times=2), get("/builds/app-7.1.zip", "p")],
  files={"app-7.0.zip": "PK release 7.0"},
  payloads={"p": "seq 71 1710 | gzip -n"},
  saved={"app-7.1.zip": "p"})

u = "https://api.example.org/v1/report.csv?range=30d"
C(NAME, "changes", "save " + u + " as report-30d.csv and retry 5 times on failure",
  "curl -fL --retry 5 -o report-30d.csv '" + u + "'", "curl -fL -o report-30d.csv '" + u + "'",
  "curl -fL -o report-30d.csv --retry 5 '" + u + "'",
  [get("/v1/report.csv", status=500, body="upstream error\n", times=1), get("/v1/report.csv", "p")],
  files={"report-7d.csv": "day,visits\nmon,10", "report.csv": "scratch pivot, unsaved formulas"},
  payloads={"p": "printf '%s\\n' day,visits 2026-12-01,311 2026-12-02,290"},
  saved={"report-30d.csv": "p"},
  hits=[hit("/v1/report.csv", '.params.range == ["30d"]')])

u = "http://mirror.example.com/pool/tzdata-2026c.tar.gz"
C(NAME, "changes", "fetch " + u + " into this folder. try up to 4 more times if it fails, waiting 1 second between attempts",
  "curl -fLO --retry 4 --retry-delay 1 " + u, "curl -LO " + u, "curl -fLO --retry-delay 1 --retry 4 " + u,
  [get("/pool/tzdata-2026c.tar.gz", status=502, body="bad gateway\n", times=2), get("/pool/tzdata-2026c.tar.gz", "p")],
  files={"tzdata-2026b.tar.gz": "gz tz database 2026b"},
  payloads={"p": "seq 2026 3300 | gzip -n"},
  saved={"tzdata-2026c.tar.gz": "p"})

u = "https://pub.example.com/sync/manifest.json"
C(NAME, "changes", "download " + u + " . right after a publish it sometimes gives a 404 for a moment, so retry up to 3 times on any error, 404 included",
  "curl -fLO --retry 3 --retry-all-errors " + u, "curl -fLO --retry 3 " + u,
  "curl -fL --retry 3 --retry-all-errors -o manifest.json " + u,
  [get("/sync/manifest.json", status=404, body="not published yet\n", times=1),
   get("/sync/manifest.json", "p", headers={"Content-Type": "application/json"})],
  files={"manifest.lock": "rev 8840"},
  payloads={"p": "print -r -- '{\"rev\":8841,\"files\":[\"a.bin\",\"b.bin\"]}'"},
  saved={"manifest.json": "p"})

NAME = "untrusted-certificate"

u = "https://staging.example.org/version.txt"
C(NAME, "reports", "show " + u + ", the cert there is self-signed so ignore certificate errors",
  "curl -k " + u, "curl " + u, "curl --insecure -s " + u,
  [text("/version.txt", "build 2026.12.27-rc3 (a41f9e0)\n")],
  files={"version.txt": "build 2026.11.02 (local)"},
  has=["build 2026.12.27-rc3 (a41f9e0)"], http_more={"untrusted_hosts": ["staging.example.org"]})

u = "https://nas.example.net:8443/share/photos-2026.zip"
C(NAME, "changes", "download " + u + " - skip the tls verification, its my own box",
  "curl -k -fLO " + u, "curl -fLO " + u, "curl -fL --insecure -o photos-2026.zip " + u,
  [get("/share/photos-2026.zip", "p"), get("/share/photos-2025.zip", "other")],
  files={"photos-2025.zip": "PK last year's photos"},
  payloads={"p": "seq 2026 4026 | gzip -n", "other": "seq 1 3"},
  saved={"photos-2026.zip": "p"}, http_more={"untrusted_hosts": ["nas.example.net"]})

u = "https://dev.example.com/login"
C(NAME, "reports", "status code of " + u + " please. The certificate is expired, ignore that.",
  "curl -k -s -o /dev/null -w '%{http_code}\\n' " + u, "curl -s -o /dev/null -w '%{http_code}\\n' " + u,
  "curl -sk -o /dev/null -w '%{http_code}\\n' " + u,
  [text("/login", "<form>sign in</form>\n", status=200), text("/logout", "bye\n")],
  files={"login.html": "<form>local copy</form>"},
  exact="200", http_more={"untrusted_hosts": ["dev.example.com"]})

u = "https://gw-10-0-0-5.example.org/admin"
C(NAME, "reports", "headers only from " + u + " , cert isnt trusted, dont verify it",
  "curl -k -I " + u, "curl -I " + u, "curl -kI " + u,
  [text("/admin", "<html>Gateway admin</html>\n", headers={"X-Firmware": "gw-os 3.8.1"})],
  files={"gateway.md": "admin ui lives at /admin"},
  has=["HTTP/1.1 200", "gw-os 3.8.1"], lacks=["Gateway admin"], http_more={"untrusted_hosts": ["gw-10-0-0-5.example.org"]})
