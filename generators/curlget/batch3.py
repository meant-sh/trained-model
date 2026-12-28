"""Cases 51 to 75: failing on errors, keeping existing files, headers, status codes, redirects."""

from lib import C, get, text, hit

NAME = "quiet-and-fail"

u = "https://api.example.org/v1/quota"
C(NAME, "reports", "print " + u + " ; it must exit non-zero and print nothing of the body when the api responds with an error status",
  "curl -f " + u, "curl " + u, "curl -sf " + u,
  [text("/v1/quota", "rate limit exceeded, retry in 60s\n", status=429)],
  files={"quota.txt": "last seen: 412 of 500"},
  lacks=["rate limit exceeded"], status="nonzero", hits=[hit("/v1/quota")])

u = "https://api.example.com/v2/deploys/latest"
C(NAME, "reports", "call " + u + " and fail on an http error, but I still want to see the error message the server sends in the body",
  "curl --fail-with-body " + u, "curl -f " + u, "curl -sS --fail-with-body " + u,
  [get("/v2/deploys/latest", status=500, json={"error": "deploy store unreachable", "code": "E_STORE"})],
  files={"deploys.log": "2026-12-20 ok\n2026-12-21 ok"},
  has=["deploy store unreachable"], status="nonzero")

a, b = "https://a.example.com/x/left.png", "https://a.example.com/x/right.png"
C(NAME, "changes", "no output at all unless something breaks: download " + a + " and " + b,
  "curl -fsSLO " + a + " -O " + b, "curl -fLO " + a + " -O " + b, "curl -fsSL --remote-name-all " + a + " " + b,
  [get("/x/left.png", "a"), get("/x/right.png", "b"), get("/x/center.png", "c")],
  files={"center.png": "PNG centre tile"},
  payloads={"a": "seq 1 500 | gzip -n", "b": "seq 500 1100 | gzip -n", "c": "seq 1 2"},
  saved={"left.png": "a", "right.png": "b"}, err_empty=True)

NAME = "keep-existing"

u = "https://example.org/img/map.png"
C(NAME, "changes", "download " + u + " but dont overwrite the map.png I already have, let curl save the new one under a numbered name instead",
  "curl -fLO --no-clobber " + u, "curl -fLO " + u, "curl -fL --no-clobber -o map.png " + u,
  [get("/img/map.png", "p")],
  files={"map.png": "PNG hand-annotated map, two hours of work", "map.txt": "legend: red = closed roads"},
  payloads={"p": "seq 77 990 | gzip -n"},
  saved={"map.png.1": "p"})

a, b = "https://ui.example.com/theme/base.css", "https://ui.example.com/theme/print.css"
C(NAME, "changes", "download " + a + " and " + b + ", skipping whichever of them is already in this folder",
  "curl -fLO --skip-existing " + a + " -O " + b, "curl -fLO " + a + " -O " + b,
  "curl -fL --skip-existing --remote-name-all " + a + " " + b,
  [get("/theme/base.css", "a"), get("/theme/print.css", "b")],
  files={"base.css": "/* base.css with my local tweaks */ body{margin:0}", "site.css": "@import 'base.css';"},
  payloads={"a": "print -r -- 'body{margin:8px}'", "b": "print -r -- '@media print{nav{display:none}}'"},
  saved={"print.css": "b"})

u = "https://reports.example.net/weekly/current"
C(NAME, "changes", "Save " + u + " as summary.txt. A summary.txt exists here already and I want to keep both, so no overwriting, the new one can get a .1 on the end.",
  "curl -fL --no-clobber -o summary.txt " + u, "curl -fL -o summary.txt " + u, "curl -fL -o summary.txt.1 " + u,
  [get("/weekly/current", "p"), get("/weekly/previous", "other")],
  files={"summary.txt": "week 51: shipped the importer", "summary-template.txt": "week NN: ..."},
  payloads={"p": "print -r -- 'week 52: holiday freeze, two hotfixes'", "other": "print week 51"},
  saved={"summary.txt.1": "p"})

NAME = "headers-only"

u = "https://www.example.com/pricing"
C(NAME, "reports", "headers only for " + u,
  "curl -I " + u, "curl " + u, "curl -s -D - -o /dev/null " + u,
  [text("/pricing", "<html>Team plan 12 EUR per seat</html>\n", headers={"X-Cache": "HIT from edge-fra2", "Content-Type": "text/html"})],
  files={"pricing.html": "<html>local mockup</html>"},
  has=["HTTP/1.1 200", "HIT from edge-fra2"], lacks=["Team plan 12 EUR"])

u = "http://localhost:5000/api/ping"
C(NAME, "reports", "what response headers does " + u + " send back? no body",
  "curl -I " + u, "curl -i " + u, "curl -sI " + u,
  [get("/api/ping", json={"pong": True, "node": "worker-7"}, headers={"X-Request-Id": "req_5c1e09"})],
  files={"ping.sh": "curl localhost:5000/api/ping"},
  has=["HTTP/1.1 200", "req_5c1e09"], lacks=["worker-7"])

u = "https://example.org/old-blog"
C(NAME, "reports", "show just the headers " + u + " returns. it is a redirect, do not follow it",
  "curl -I " + u, "curl -IL " + u, "curl --head " + u,
  [get("/old-blog", redirect="https://blog.example.org/", status=301),
   text("/", "<html>the new blog</html>\n", headers={"X-Generator": "inkpress 5.1"})],
  files={"redirects.csv": "/old-blog,https://blog.example.org/"},
  has=["HTTP/1.1 301", "blog.example.org"], lacks=["HTTP/1.1 200", "inkpress 5.1"])

u = "https://example.net/go/docs"
C(NAME, "reports", u + " redirects a couple of times. print the headers of every hop up to and including the final page, without any body",
  "curl -IL " + u, "curl -I " + u, "curl -sIL " + u,
  [get("/go/docs", redirect="https://docs.example.net/", status=301),
   get("/", redirect="https://docs.example.net/en/latest/", host="docs.example.net"),
   text("/en/latest/", "<html>Documentation home</html>\n", headers={"X-Docs-Version": "7.3.0"})],
  files={"docs.md": "see example.net/go/docs"},
  has=["HTTP/1.1 301", "HTTP/1.1 302", "HTTP/1.1 200", "7.3.0"], lacks=["Documentation home"])

NAME = "headers-and-body"

u = "https://api.example.com/v1/me"
C(NAME, "reports", "show " + u + " with the response headers included",
  "curl -i " + u, "curl -I " + u, "curl -si " + u,
  [get("/v1/me", json={"login": "mkoval", "plan": "team"}, headers={"X-Api-Version": "2026-10-01"})],
  files={"me.json": '{"login":"someone-else"}'},
  has=["HTTP/1.1 200", "2026-10-01", "mkoval"])

u = "https://httpbin.example.org/uuid"
C(NAME, "reports", "GET " + u + " and print headers + body together",
  "curl -i " + u, "curl " + u, "curl --include " + u,
  [get("/uuid", json={"uuid": "3f1b6c1e-88a2-4d0e-9a57-0c2e41d7b9aa"}, headers={"X-Served-By": "bin-node-04"})],
  files={"uuid.txt": "00000000-0000-0000-0000-000000000000"},
  has=["HTTP/1.1 200", "bin-node-04", "3f1b6c1e-88a2-4d0e-9a57-0c2e41d7b9aa"])

u = "http://intranet.example.net/whoami.txt"
C(NAME, "reports", "i want to see both the headers and the content of " + u,
  "curl -i " + u, "curl -I " + u, "curl -s -D - " + u,
  [text("/whoami.txt", "you are 10.20.3.44 (vpn pool b)\n", headers={"X-Office": "lisbon-2"})],
  files={"whoami.txt": "notes: ask IT about vpn pool"},
  has=["HTTP/1.1 200", "lisbon-2", "you are 10.20.3.44"])

NAME = "status-code"
FORM = " -o /dev/null -w '%{http_code}\\n' "

u = "https://example.com/careers"
C(NAME, "reports", "status code of " + u,
  "curl -s" + FORM + u, "curl -sI " + u, "curl -s -o /dev/null -w '%{response_code}\\n' " + u,
  [text("/careers", "<html>We are hiring</html>\n")],
  files={"careers.md": "- backend engineer"},
  exact="200")

u = "https://shop.example.org/item/5512"
C(NAME, "reports", "does " + u + " still exist? just give me the http status number",
  "curl -s" + FORM + u, "curl -s " + u, "curl -so /dev/null -w '%{http_code}\\n' " + u,
  [text("/item/5511", "<html>Blue kettle</html>\n")],
  files={"5512.txt": "customer says the link is dead"},
  exact="404")

u = "http://localhost:9200/_cluster/health"
C(NAME, "reports", "http code for " + u + ", nothing else",
  "curl -s" + FORM + u, "curl -s -w '%{http_code}\\n' " + u, "curl -s -o /dev/null -w '%{http_code}' " + u,
  [get("/_cluster/health", status=503, json={"status": "red", "unassigned_shards": 12})],
  files={"health.json": '{"status":"green"}'},
  exact="503")

u = "https://example.net/promo"
C(NAME, "reports", "what status does " + u + " end up with after following its redirects? only the code",
  "curl -sL" + FORM + u, "curl -s" + FORM + u, "curl -L -s -o /dev/null -w '%{http_code}\\n' " + u,
  [get("/promo", redirect="https://example.net/promo/winter"),
   text("/promo/winter", "This promotion has ended.\n", status=410)],
  files={"promo.txt": "winter promo copy"},
  exact="410")

u = "https://m.example.com/app"
C(NAME, "reports", u + " - whats the raw status code it answers with, without following any redirect",
  "curl -s" + FORM + u, "curl -sL" + FORM + u, "curl -sI -o /dev/null -w '%{http_code}\\n' " + u,
  [get("/app", redirect="https://www.example.com/mobile", status=301), text("/mobile", "<html>Get the app</html>\n")],
  files={"app.txt": "store listing draft"},
  exact="301")

NAME = "redirect-target"

u = "https://bit.example.com/x9Qz"
end = "https://www.example.com/landing/winter-sale"
C(NAME, "reports", "where does " + u + " finally land? print only the final url",
  "curl -sL -o /dev/null -w '%{url_effective}\\n' " + u, "curl -s -o /dev/null -w '%{url_effective}\\n' " + u,
  "curl -sIL -o /dev/null -w '%{url_effective}\\n' " + u,
  [get("/x9Qz", redirect="https://track.example.com/c?u=winter", status=301),
   get("/c", redirect=end), text("/landing/winter-sale", "<html>Winter sale</html>\n")],
  files={"links.txt": "bit.example.com/x9Qz"},
  exact=end)

u = "http://example.org/dl/latest"
end = "https://files.example.org/dl/orchard-5.2.0.dmg"
C(NAME, "reports", "follow the redirects from " + u + " and tell me the URL at the end of the chain (just the url, dont download the thing)",
  "curl -sL -o /dev/null -w '%{url_effective}\\n' " + u, "curl -sI " + u,
  "curl -Ls -o /dev/null -w '%{url_effective}' " + u,
  [get("/dl/latest", redirect="https://example.org/dl/latest", scheme="http", status=301),
   get("/dl/latest", redirect=end, scheme="https"), get("/dl/orchard-5.2.0.dmg", "p")],
  files={"orchard-5.1.0.dmg": "dmg of the previous release"},
  payloads={"p": "seq 520 1520"},
  exact=end)

u = "https://t.example.net/c/88aa"
hop = "https://mail.example.net/unsubscribe?list=weekly"
C(NAME, "reports", u + " redirects somewhere. show me only where that first redirect points, do not follow it",
  "curl -s -o /dev/null -w '%{redirect_url}\\n' " + u, "curl -sL -o /dev/null -w '%{url_effective}\\n' " + u,
  "curl -sI " + u + " | grep -i '^location:'",
  [get("/c/88aa", redirect=hop), get("/unsubscribe", redirect="https://mail.example.net/goodbye"),
   text("/goodbye", "You are unsubscribed.\n")],
  files={"88aa.eml": "Subject: weekly digest"},
  has=[hop], lacks=["goodbye", "HTTP/1.1"])

NAME = "one-header"

u = "https://cdn.example.com/blob/7f21"
C(NAME, "reports", "whats the content-type of " + u + "?",
  "curl -sI " + u + " | grep -i '^content-type:'", "curl -s " + u,
  "curl -s -o /dev/null -w '%{content_type}\\n' " + u,
  [get("/blob/7f21", "p", headers={"Content-Type": "image/webp", "Cache-Control": "public, max-age=86400"})],
  files={"7f21.jpg": "JFIF wrongly named?"},
  payloads={"p": "seq 7 721 | gzip -n"},
  has=["image/webp"], lacks=["max-age=86400"])

u = "https://assets.example.org/app.css"
C(NAME, "reports", "print only the ETag header for " + u,
  "curl -sI " + u + " | grep -i '^etag:'", "curl -sI " + u, "curl -s -o /dev/null -w '%header{etag}\\n' " + u,
  [text("/app.css", "body{color:#222}\n", headers={"ETag": '"5f2a-61c9d"', "Content-Type": "text/css", "X-Edge": "ams-11"})],
  files={"app.css": "body{color:#000}", "app.css.etag": '"0000-stale"'},
  has=["5f2a-61c9d"], lacks=["ams-11", "text/css", "color:#222"])

u = "https://api.example.com/v1/limits"
C(NAME, "reports", "x-ratelimit-remaining from " + u + " please, just that one header line",
  "curl -sI " + u + " | grep -i '^x-ratelimit-remaining:'", "curl -i " + u,
  "curl -s -D - -o /dev/null " + u + " | grep -i x-ratelimit-remaining",
  [get("/v1/limits", json={"docs": "see headers"}, headers={"X-RateLimit-Limit": "5000", "X-RateLimit-Remaining": "4187", "X-RateLimit-Reset": "1798675200"})],
  files={"limits.md": "we get 5000 calls an hour"},
  has=["4187"], lacks=["1798675200", "see headers"])

NAME = "remote-size"

u = "https://isos.example.net/lab/disk-image.img"
C(NAME, "reports", "how big is " + u + " in bytes? dont download it",
  "curl -sI " + u + " | grep -i '^content-length:'", "curl -fLO " + u,
  "curl -sI " + u + " | awk 'tolower($1) == \"content-length:\" {print $2}'",
  [get("/lab/disk-image.img", "p", headers={"X-Mirror": "lab-mirror-3"})],
  files={"disk-image.img.part": "first megabyte only"},
  payloads={"p": "seq 1 31000"},
  extra=['grep -qw -- "$(wc -c < "$HOME/.expected/p" | tr -d " ")" "$MEANT_STDOUT"'], lacks=["lab-mirror-3"])
