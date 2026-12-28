"""Batch 3: request headers, bearer tokens, basic auth, and cookies."""

import base64

from lib import C, R, sent, out_json, out_has, out_is, file_has, jar

J = "application/json"


def basic(pair):
    """The Authorization header value curl sends for -u user:password."""
    return "Basic " + base64.b64encode(pair.encode()).decode("ascii")


# 56
C("header",
  "get https://api.example.com/v2/usage with the header X-Api-Key: key_demo_55",
  "curl -H 'X-Api-Key: key_demo_55' https://api.example.com/v2/usage",
  [sent("GET", "api.example.com", "/v2/usage", headers={"X-Api-Key": "key_demo_55"}),
   out_json({"calls": 1204, "limit": 5000})],
  [R("GET", "/v2/usage", json={"calls": 1204, "limit": 5000}, require={"headers": {"X-Api-Key": "key_demo_55"}})],
  wrong=["curl https://api.example.com/v2/usage",
         "curl 'https://api.example.com/v2/usage?X-Api-Key=key_demo_55'",
         "curl -H 'Authorization: Bearer key_demo_55' https://api.example.com/v2/usage",
         "curl -d 'X-Api-Key: key_demo_55' https://api.example.com/v2/usage"],
  alt=["curl -s --header 'X-Api-Key: key_demo_55' https://api.example.com/v2/usage",
       "curl -H x-api-key:key_demo_55 https://api.example.com/v2/usage"],
  kind="reports",
  files={"usage.csv": "day,calls\n", "key.txt": "key_demo_54\n"})

# 57
C("header",
  "Fetch https://data.example.org/export with two headers, Accept: text/csv and X-Tenant: acme.",
  "curl -H 'Accept: text/csv' -H 'X-Tenant: acme' https://data.example.org/export",
  [sent("GET", "data.example.org", "/export", headers={"Accept": "text/csv", "X-Tenant": "acme"}),
   out_is("id,name", "1,anvil", "2,rocket")],
  [R("GET", "/export", body="id,name\n1,anvil\n2,rocket\n", headers={"Content-Type": "text/csv"},
     require={"headers": {"Accept": "text/csv", "X-Tenant": "acme"}})],
  wrong=["curl -H 'Accept: text/csv' https://data.example.org/export",
         "curl -H 'Accept: text/csv, X-Tenant: acme' https://data.example.org/export",
         "curl -H 'Accept: text/csv' -H 'X-Tenant: acme' -o export https://data.example.org/export"],
  alt=["curl https://data.example.org/export -H 'X-Tenant: acme' -H 'Accept: text/csv'"],
  kind="reports",
  files={"export": "last week's export, keep\n", "export.csv": "id,name\n0,old\n", "acme.txt": "tenant notes\n"})

# 58
C("header",
  "ask https://content.example.net/articles/7 for json, i.e. send Accept: application/json",
  "curl -H 'Accept: application/json' https://content.example.net/articles/7",
  [sent("GET", "content.example.net", "/articles/7", headers={"Accept": "application/json"}),
   out_json({"id": 7, "title": "On tides"})],
  [R("GET", "/articles/7", json={"id": 7, "title": "On tides"}, require={"headers": {"Accept": "application/json"}},
     deny_status=406),
   R("POST", "/articles/7", status=405, body="no\n")],
  wrong=["curl https://content.example.net/articles/7",
         "curl -H 'Content-Type: application/json' https://content.example.net/articles/7",
         "curl --json '' https://content.example.net/articles/7"],
  alt=["curl -sH 'Accept: application/json' https://content.example.net/articles/7"],
  kind="reports",
  files={"7.html": "<h1>On tides</h1>\n", "articles.txt": "7 On tides\n"})

# 59
C("header",
  "GET https://trace.example.com/api/ping and send these headers: X-Request-Id: req-7781, X-Debug: 1, Accept-Language: de",
  "curl -H 'X-Request-Id: req-7781' -H 'X-Debug: 1' -H 'Accept-Language: de' https://trace.example.com/api/ping",
  [sent("GET", "trace.example.com", "/api/ping",
        headers={"X-Request-Id": "req-7781", "X-Debug": "1", "Accept-Language": "de"}),
   out_has("pong req-7781")],
  [R("GET", "/api/ping", body="pong req-7781\n",
     require={"headers": {"X-Request-Id": "req-7781", "X-Debug": "1", "Accept-Language": "de"}})],
  wrong=["curl -H 'X-Request-Id: req-7781' -H 'X-Debug: 1' https://trace.example.com/api/ping",
         "curl -H 'X-Request-Id: req-7781, X-Debug: 1, Accept-Language: de' https://trace.example.com/api/ping",
         "curl -d 'X-Request-Id=req-7781' -d 'X-Debug=1' -d 'Accept-Language=de' https://trace.example.com/api/ping"],
  alt=["curl --header 'Accept-Language: de' --header 'X-Debug: 1' --header 'X-Request-Id: req-7781' https://trace.example.com/api/ping"],
  kind="reports",
  files={"ping.log": "req-7780 ok\n", "trace.json": "{}\n"})

# 60
C("header",
  "GET https://api.example.org/v1/search?q=lamp&limit=5 sending X-Api-Key: key_demo_8",
  "curl -H 'X-Api-Key: key_demo_8' 'https://api.example.org/v1/search?q=lamp&limit=5'",
  [sent("GET", "api.example.org", "/v1/search", headers={"X-Api-Key": "key_demo_8"}, params={"q": "lamp", "limit": "5"}),
   out_json({"hits": ["desk lamp", "floor lamp"]})],
  [R("GET", "/v1/search", json={"hits": ["desk lamp", "floor lamp"]}, require={"headers": {"X-Api-Key": "key_demo_8"}})],
  wrong=["curl -H 'X-Api-Key: key_demo_8' https://api.example.org/v1/search?q=lamp&limit=5",
         "curl 'https://api.example.org/v1/search?q=lamp&limit=5'",
         "curl -H 'X-Api-Key: key_demo_8' -d 'q=lamp' -d 'limit=5' https://api.example.org/v1/search"],
  alt=["curl -H 'X-Api-Key: key_demo_8' -G -d q=lamp -d limit=5 https://api.example.org/v1/search",
       'curl "https://api.example.org/v1/search?q=lamp&limit=5" -H "X-Api-Key: key_demo_8"'],
  kind="reports",
  files={"search": "saved searches\n", "limit=5": "stray\n", "lamp.txt": "desk lamp\n"})

# 61
C("header",
  "request https://legacy.example.com/ping but without sending any Accept header at all",
  "curl -H 'Accept:' https://legacy.example.com/ping",
  [sent("GET", "legacy.example.com", "/ping", absent=["accept"]), out_has("legacy pong")],
  [R("GET", "/ping", body="legacy pong\n")],
  wrong=["curl https://legacy.example.com/ping",
         "curl -H 'Accept;' https://legacy.example.com/ping",
         "curl -H 'Accept: */*' https://legacy.example.com/ping"],
  alt=["curl --header Accept: https://legacy.example.com/ping", "curl -H 'Accept: ' https://legacy.example.com/ping"],
  kind="reports",
  files={"ping": "#!/bin/sh\n", "legacy.md": "the old box chokes on Accept\n"})

# 62
C("bearer",
  "GET https://api.example.com/v1/me, bearer token tok_demo_41",
  "curl -H 'Authorization: Bearer tok_demo_41' https://api.example.com/v1/me",
  [sent("GET", "api.example.com", "/v1/me", headers={"Authorization": "Bearer tok_demo_41"}),
   out_json({"login": "dpark", "plan": "team"})],
  [R("GET", "/v1/me", json={"login": "dpark", "plan": "team"}, require={"bearer": "tok_demo_41"})],
  wrong=["curl -u tok_demo_41 https://api.example.com/v1/me",
         "curl -H 'Authorization: tok_demo_41' https://api.example.com/v1/me",
         "curl -H 'Bearer: tok_demo_41' https://api.example.com/v1/me",
         "curl 'https://api.example.com/v1/me?token=tok_demo_41'"],
  alt=["curl --oauth2-bearer tok_demo_41 https://api.example.com/v1/me",
       'curl -s -H "Authorization: Bearer tok_demo_41" https://api.example.com/v1/me'],
  kind="reports",
  files={"me": "whoami notes\n", ".token": "tok_demo_40\n"})

# 63
C("bearer",
  "list the project names from https://tracker.example.org/api/projects, one per line. it returns a json array of objects with a name field and needs bearer token tok_demo_63",
  "curl -s -H 'Authorization: Bearer tok_demo_63' https://tracker.example.org/api/projects | jq -r '.[].name'",
  [sent("GET", "tracker.example.org", "/api/projects", headers={"Authorization": "Bearer tok_demo_63"}),
   out_is("apollo", "borealis", "cinder")],
  [R("GET", "/api/projects", require={"bearer": "tok_demo_63"},
     json=[{"id": 1, "name": "apollo"}, {"id": 2, "name": "borealis"}, {"id": 3, "name": "cinder"}])],
  wrong=["curl -s https://tracker.example.org/api/projects | jq -r '.[].name'",
         "curl -s -H 'Authorization: Bearer tok_demo_63' https://tracker.example.org/api/projects",
         "curl -s -H 'Authorization: Bearer tok_demo_63' https://tracker.example.org/api/projects | jq '.[].name'",
         "curl -s -u tok_demo_63 https://tracker.example.org/api/projects | jq -r '.[].name'"],
  alt=["curl -s --oauth2-bearer tok_demo_63 https://tracker.example.org/api/projects | jq -r 'map(.name)[]'"],
  kind="reports",
  files={"projects.txt": "apollo\n", "name": "placeholder\n"})

# 64
C("bearer",
  "hit https://ml.example.net/v1/models with Authorization bearer tok_demo_64 and also Accept: application/x-ndjson",
  "curl -H 'Authorization: Bearer tok_demo_64' -H 'Accept: application/x-ndjson' https://ml.example.net/v1/models",
  [sent("GET", "ml.example.net", "/v1/models",
        headers={"Authorization": "Bearer tok_demo_64", "Accept": "application/x-ndjson"}),
   out_has('{"id":"small-1"}')],
  [R("GET", "/v1/models", body='{"id":"small-1"}\n{"id":"large-2"}\n', headers={"Content-Type": "application/x-ndjson"},
     require={"bearer": "tok_demo_64", "headers": {"Accept": "application/x-ndjson"}})],
  wrong=["curl -H 'Authorization: Bearer tok_demo_64' https://ml.example.net/v1/models",
         "curl -H 'Accept: application/x-ndjson' https://ml.example.net/v1/models",
         "curl -H 'Authorization: bearer tok_demo_64, Accept: application/x-ndjson' https://ml.example.net/v1/models"],
  alt=["curl -H 'Accept: application/x-ndjson' --oauth2-bearer tok_demo_64 https://ml.example.net/v1/models"],
  kind="reports",
  files={"models": "small-0\n", "models.ndjson": '{"id":"old"}\n'})

# 65
C("basic",
  "fetch https://reports.example.net/daily.csv as user viewer with password pw_demo_65, just print it",
  "curl -u viewer:pw_demo_65 https://reports.example.net/daily.csv",
  [sent("GET", "reports.example.net", "/daily.csv", headers={"Authorization": basic("viewer:pw_demo_65")}),
   out_is("day,visits", "mon,410", "tue,388")],
  [R("GET", "/daily.csv", body="day,visits\nmon,410\ntue,388\n", headers={"Content-Type": "text/csv"},
     require={"basic": "viewer:pw_demo_65"})],
  wrong=["curl https://reports.example.net/daily.csv",
         "curl -H 'Authorization: Bearer pw_demo_65' https://reports.example.net/daily.csv",
         "curl -u viewer:pw_demo_65 -O https://reports.example.net/daily.csv",
         "curl -u viewer https://reports.example.net/daily.csv"],
  alt=["curl --user viewer:pw_demo_65 https://reports.example.net/daily.csv",
       "curl -s https://viewer:pw_demo_65@reports.example.net/daily.csv"],
  kind="reports",
  files={"daily.csv": "day,visits\nsun,120\n", "weekly.csv": "week,visits\n"})

# 66
C("basic-prompt",
  "get https://intranet.example.com/wiki/home as user maria and let it ask me for the password",
  "curl -u maria https://intranet.example.com/wiki/home",
  [sent("GET", "intranet.example.com", "/wiki/home",
        extra='(.headers.authorization//"") | startswith("Basic ") and (ltrimstr("Basic ")|@base64d|startswith("maria:"))')],
  [R("GET", "/wiki/home", body="<h1>Wiki</h1>\n")],
  wrong=["curl https://intranet.example.com/wiki/home",
         "curl -H 'Authorization: Bearer maria' https://intranet.example.com/wiki/home",
         "curl -u :maria https://intranet.example.com/wiki/home"],
  alt=["curl --user maria https://intranet.example.com/wiki/home"],
  kind="reports",
  files={"home.html": "<h1>Old</h1>\n", "maria.txt": "todo\n"})

# 67
C("basic-prompt",
  "basic auth as deploy against https://registry.example.org/v2/_catalog - don't put a password on the command line, I'll type it when asked",
  "curl -u deploy https://registry.example.org/v2/_catalog",
  [sent("GET", "registry.example.org", "/v2/_catalog",
        extra='(.headers.authorization//"") | startswith("Basic ") and (ltrimstr("Basic ")|@base64d|startswith("deploy:"))')],
  [R("GET", "/v2/_catalog", json={"repositories": ["web", "worker"]})],
  wrong=["curl https://registry.example.org/v2/_catalog",
         "curl -H 'Authorization: Basic deploy' https://registry.example.org/v2/_catalog",
         "curl --oauth2-bearer deploy https://registry.example.org/v2/_catalog"],
  alt=["curl -s -u deploy https://registry.example.org/v2/_catalog"],
  kind="reports",
  files={"_catalog": "cached copy\n", "deploy.key": "not a real key\n"})

# 68
C("basic",
  """POST {"name":"nightly"} as JSON to https://jenkins.example.net/api/jobs, basic auth ci / pw_demo_68""",
  """curl -u ci:pw_demo_68 --json '{"name":"nightly"}' https://jenkins.example.net/api/jobs""",
  [sent("POST", "jenkins.example.net", "/api/jobs", json_={"name": "nightly"}, ctype=J,
        headers={"Authorization": basic("ci:pw_demo_68")})],
  [R("POST", "/api/jobs", status=201, json={"job": "nightly"}, require={"basic": "ci:pw_demo_68"})],
  wrong=["""curl --json '{"name":"nightly"}' https://jenkins.example.net/api/jobs""",
         """curl -u ci:pw_demo_68 -d '{"name":"nightly"}' https://jenkins.example.net/api/jobs""",
         """curl -u 'ci / pw_demo_68' --json '{"name":"nightly"}' https://jenkins.example.net/api/jobs""",
         """curl --json '{"name":"nightly","user":"ci","password":"pw_demo_68"}' https://jenkins.example.net/api/jobs"""],
  alt=["""curl -H 'Content-Type: application/json' -d '{"name":"nightly"}' --user ci:pw_demo_68 https://jenkins.example.net/api/jobs"""],
  files={"nightly.groovy": "pipeline {}\n", "jobs.txt": "weekly\n"})

# 69
C("basic",
  "Print https://vault.example.com/status using basic auth. User is ops, password is p@ss w0rd!demo",
  "curl -u 'ops:p@ss w0rd!demo' https://vault.example.com/status",
  [sent("GET", "vault.example.com", "/status", headers={"Authorization": basic("ops:p@ss w0rd!demo")}),
   out_json({"sealed": False, "version": "1.9"})],
  [R("GET", "/status", json={"sealed": False, "version": "1.9"}, require={"basic": "ops:p@ss w0rd!demo"})],
  wrong=["curl -u ops:p@ss w0rd!demo https://vault.example.com/status",
         "curl 'https://ops:p@ss w0rd!demo@vault.example.com/status'",
         "curl -u ops https://vault.example.com/status"],
  alt=["""curl --user "ops:p@ss w0rd!demo" https://vault.example.com/status"""],
  kind="reports",
  files={"status": "local status file\n", "w0rd!demo": "odd name, keep\n"})

# 70 (set of three: bearer / basic / a named header)
C("bearer",
  "call https://billing.example.com/api/invoices with the bearer token tok_demo_70",
  "curl -H 'Authorization: Bearer tok_demo_70' https://billing.example.com/api/invoices",
  [sent("GET", "billing.example.com", "/api/invoices", headers={"Authorization": "Bearer tok_demo_70"}),
   out_json([{"no": "INV-9", "due": 120}])],
  [R("GET", "/api/invoices", json=[{"no": "INV-9", "due": 120}], require={"bearer": "tok_demo_70"})],
  wrong=["curl -u tok_demo_70 https://billing.example.com/api/invoices",
         "curl -H 'X-Auth-Token: tok_demo_70' https://billing.example.com/api/invoices",
         "curl -H 'Authorization: Basic tok_demo_70' https://billing.example.com/api/invoices"],
  alt=["curl --oauth2-bearer tok_demo_70 https://billing.example.com/api/invoices"],
  kind="reports",
  files={"invoices": "paper copies in drawer\n", "INV-9.pdf": "%PDF fake\n"})

# 71
C("basic",
  "call https://ledger.example.org/api/entries with basic auth, user audit and password pw_demo_71",
  "curl -u audit:pw_demo_71 https://ledger.example.org/api/entries",
  [sent("GET", "ledger.example.org", "/api/entries", headers={"Authorization": basic("audit:pw_demo_71")}),
   out_json([{"entry": 1, "amt": -40}])],
  [R("GET", "/api/entries", json=[{"entry": 1, "amt": -40}], require={"basic": "audit:pw_demo_71"})],
  wrong=["curl -H 'Authorization: Bearer pw_demo_71' https://ledger.example.org/api/entries",
         "curl -H 'Authorization: Basic audit:pw_demo_71' https://ledger.example.org/api/entries",
         "curl -d 'user=audit' -d 'password=pw_demo_71' https://ledger.example.org/api/entries"],
  alt=["curl https://audit:pw_demo_71@ledger.example.org/api/entries"],
  kind="reports",
  files={"entries.csv": "entry,amt\n", "audit.md": "q4 audit\n"})

# 72
C("header",
  "call https://stock.example.net/api/levels with the header X-Auth-Token: tok_demo_72",
  "curl -H 'X-Auth-Token: tok_demo_72' https://stock.example.net/api/levels",
  [sent("GET", "stock.example.net", "/api/levels", headers={"X-Auth-Token": "tok_demo_72"}),
   out_json({"bolts": 900, "nuts": 40})],
  [R("GET", "/api/levels", json={"bolts": 900, "nuts": 40}, require={"headers": {"X-Auth-Token": "tok_demo_72"}})],
  wrong=["curl -H 'Authorization: Bearer tok_demo_72' https://stock.example.net/api/levels",
         "curl -u X-Auth-Token:tok_demo_72 https://stock.example.net/api/levels",
         "curl -b 'X-Auth-Token=tok_demo_72' https://stock.example.net/api/levels"],
  alt=["curl --header 'X-Auth-Token: tok_demo_72' https://stock.example.net/api/levels"],
  kind="reports",
  files={"levels.txt": "bolts 880\n", "stock.db": "SQLite fake\n"})

# 73
C("cookie-send",
  "request https://shop.example.com/cart with the cookie session=abc123",
  "curl -b 'session=abc123' https://shop.example.com/cart",
  [sent("GET", "shop.example.com", "/cart", cookies={"session": "abc123"}), out_json({"items": 2, "total": 31.5})],
  [R("GET", "/cart", json={"items": 2, "total": 31.5}, require={"cookies": {"session": "abc123"}})],
  wrong=["curl -c 'session=abc123' https://shop.example.com/cart",
         "curl -b session https://shop.example.com/cart",
         "curl -H 'session: abc123' https://shop.example.com/cart",
         "curl -d 'session=abc123' https://shop.example.com/cart"],
  alt=["curl -H 'Cookie: session=abc123' https://shop.example.com/cart",
       "curl --cookie session=abc123 https://shop.example.com/cart"],
  kind="reports",
  files={"session": "# Netscape HTTP Cookie File\nshop.example.com\tFALSE\t/\tFALSE\t0\tsession\tzzz999\n",
         "cart.html": "<ul></ul>\n"})

# 74
C("cookie-send",
  "send the cookies theme=dark and lang=fr to https://www.example.org/home",
  "curl -b 'theme=dark; lang=fr' https://www.example.org/home",
  [sent("GET", "www.example.org", "/home", cookies={"theme": "dark", "lang": "fr"}), out_has("Bonjour")],
  [R("GET", "/home", body="<p>Bonjour (dark)</p>\n", require={"cookies": {"theme": "dark", "lang": "fr"}}),
   R("POST", "/home", status=405, body="no\n")],
  wrong=["curl -b 'theme=dark' https://www.example.org/home",
         "curl -d 'theme=dark' -d 'lang=fr' https://www.example.org/home",
         "curl -b 'theme=dark, lang=fr' https://www.example.org/home",
         "curl -c 'theme=dark; lang=fr' https://www.example.org/home"],
  alt=["curl -H 'Cookie: theme=dark; lang=fr' https://www.example.org/home",
       'curl --cookie "theme=dark;lang=fr" https://www.example.org/home'],
  kind="reports",
  files={"home": "bookmark\n", "theme.css": "body{}\n"})

# 75 (set of three: save the cookies / use the saved cookies / both)
C("cookie-save",
  "fetch https://app.example.net/start and save whatever cookies it sets into jar.txt",
  "curl -c jar.txt https://app.example.net/start",
  [sent("GET", "app.example.net", "/start"), file_has("jar.txt", r"app\.example\.net.*visit[[:space:]]+v_3391")],
  [R("GET", "/start", body="started\n", headers=[["Set-Cookie", "visit=v_3391; Path=/"], ["Set-Cookie", "ab=b; Path=/"]])],
  wrong=["curl -b jar.txt https://app.example.net/start",
         "curl -i https://app.example.net/start > jar.txt",
         "curl -c jar https://app.example.net/start",
         "curl -o jar.txt https://app.example.net/start"],
  alt=["curl --cookie-jar jar.txt https://app.example.net/start",
       "curl -s -o /dev/null -c jar.txt https://app.example.net/start"],
  files={"jar": "not a cookie file\n", "start.sh": "#!/bin/sh\n"},
  skip=["jar.txt"])

# 76
C("cookie-use",
  "get https://app.example.com/dashboard using the cookies saved in cookies.txt",
  "curl -b cookies.txt https://app.example.com/dashboard",
  [sent("GET", "app.example.com", "/dashboard", cookies={"sid": "s_demo_76"}), out_has("Dashboard for nora"),
   file_has("cookies.txt", r"app\.example\.com.*sid[[:space:]]+s_demo_76"),
   file_has("cookies.txt", r"mail\.example\.org.*inbox[[:space:]]+i_204")],
  [R("GET", "/dashboard", body="<h1>Dashboard for nora</h1>\n", require={"cookies": {"sid": "s_demo_76"}})],
  wrong=["curl -c cookies.txt https://app.example.com/dashboard",
         "curl -b 'cookies.txt=1' https://app.example.com/dashboard",
         "curl -H 'Cookie: cookies.txt' https://app.example.com/dashboard",
         "curl -b cookies.txt.old https://app.example.com/dashboard"],
  alt=["curl --cookie cookies.txt https://app.example.com/dashboard",
       "curl -b ./cookies.txt -s https://app.example.com/dashboard"],
  kind="reports",
  files={"cookies.txt": jar(("app.example.com", "sid", "s_demo_76"), ("mail.example.org", "inbox", "i_204")),
         "cookies.txt.old": jar(("app.example.com", "sid", "s_expired")), "dashboard.png": "PNG fake\n"},
  skip=["cookies.txt"])

# 77
C("cookie-both",
  "request https://members.example.org/refresh with the cookies from session.jar and write the updated cookies back to the same file",
  "curl -b session.jar -c session.jar https://members.example.org/refresh",
  [sent("GET", "members.example.org", "/refresh", cookies={"sid": "s_old_77"}),
   file_has("session.jar", r"members\.example\.org.*sid[[:space:]]+s_new_77"),
   "! grep -q s_old_77 session.jar",
   file_has("session.jar", r"files\.example\.com.*share[[:space:]]+sh_55")],
  [R("GET", "/refresh", body="refreshed\n", headers=[["Set-Cookie", "sid=s_new_77; Path=/"]],
     require={"cookies": {"sid": "s_old_77"}})],
  wrong=["curl -c session.jar https://members.example.org/refresh",
         "curl -b session.jar https://members.example.org/refresh",
         "curl -b session.jar -c session.jar.new https://members.example.org/refresh",
         "curl -b 'sid=s_old_77' https://members.example.org/refresh > session.jar"],
  alt=["curl --cookie session.jar --cookie-jar session.jar https://members.example.org/refresh",
       "curl -s -c session.jar -b session.jar https://members.example.org/refresh"],
  files={"session.jar": jar(("members.example.org", "sid", "s_old_77"), ("files.example.com", "share", "sh_55")),
         "session.jar.bak": jar(("members.example.org", "sid", "s_older")), "members.csv": "id\n1\n"},
  skip=["session.jar"])

# 78 (set with case 32: a form post with saved cookies)
C("form-cookies",
  "post qty=3 to https://shop.example.net/cart/add as a form, with my cookies from shop-cookies.txt",
  "curl -b shop-cookies.txt -d 'qty=3' https://shop.example.net/cart/add",
  [sent("POST", "shop.example.net", "/cart/add", form={"qty": "3"}, cookies={"cart": "c_778", "sid": "s_demo_78"}),
   file_has("shop-cookies.txt", r"cart[[:space:]]+c_778"), file_has("shop-cookies.txt", r"sid[[:space:]]+s_demo_78")],
  [R("POST", "/cart/add", body="added\n", require={"cookies": {"sid": "s_demo_78"}})],
  wrong=["curl -c shop-cookies.txt -d 'qty=3' https://shop.example.net/cart/add",
         "curl -d 'qty=3' https://shop.example.net/cart/add",
         "curl -b shop-cookies.txt 'https://shop.example.net/cart/add?qty=3'",
         "curl -d 'qty=3' -d @shop-cookies.txt https://shop.example.net/cart/add"],
  alt=["curl --cookie shop-cookies.txt --data qty=3 https://shop.example.net/cart/add",
       "curl -X POST -b shop-cookies.txt -d 'qty=3' https://shop.example.net/cart/add"],
  files={"shop-cookies.txt": jar(("shop.example.net", "sid", "s_demo_78"), ("shop.example.net", "cart", "c_778")),
         "cookies.txt": jar(("shop.example.net", "sid", "s_someone_else")), "cart.json": "[]\n"},
  skip=["shop-cookies.txt"])

# 79 (set with cases 32 and 78: a login that sends the saved cookies and stores the new ones)
C("form-cookies",
  "log in again: form post user=li and pass=pw_demo_79 to https://forum.example.com/login, send the cookies in forum.jar and store the new ones there too",
  "curl -b forum.jar -c forum.jar -d 'user=li' -d 'pass=pw_demo_79' https://forum.example.com/login",
  [sent("POST", "forum.example.com", "/login", form={"user": "li", "pass": "pw_demo_79"}, cookies={"device": "d_41"}),
   file_has("forum.jar", r"forum\.example\.com.*auth[[:space:]]+a_9c2"),
   file_has("forum.jar", r"forum\.example\.com.*device[[:space:]]+d_41")],
  [R("POST", "/login", body="hello li\n", headers=[["Set-Cookie", "auth=a_9c2; Path=/"]],
     require={"cookies": {"device": "d_41"}})],
  wrong=["curl -c forum.jar -d 'user=li' -d 'pass=pw_demo_79' https://forum.example.com/login",
         "curl -b forum.jar -d 'user=li' -d 'pass=pw_demo_79' https://forum.example.com/login",
         "curl -b forum.jar -c forum.jar -u li:pw_demo_79 https://forum.example.com/login"],
  alt=["curl -c forum.jar -b forum.jar --data 'user=li&pass=pw_demo_79' https://forum.example.com/login"],
  files={"forum.jar": jar(("forum.example.com", "device", "d_41")), "forum.txt": "threads to read\n", "login": "stub\n"},
  skip=["forum.jar"])

# 80
C("cookie-save",
  """POST {"user":"omar","pin":"4821"} as json to https://auth.example.org/session and store the cookies in auth-cookies.txt""",
  """curl -c auth-cookies.txt --json '{"user":"omar","pin":"4821"}' https://auth.example.org/session""",
  [sent("POST", "auth.example.org", "/session", json_={"user": "omar", "pin": "4821"}, ctype=J),
   file_has("auth-cookies.txt", r"auth\.example\.org.*token[[:space:]]+t_omar_1")],
  [R("POST", "/session", status=201, json={"ok": True}, headers=[["Set-Cookie", "token=t_omar_1; Path=/; HttpOnly"]])],
  wrong=["""curl -b auth-cookies.txt --json '{"user":"omar","pin":"4821"}' https://auth.example.org/session""",
         """curl -c auth-cookies.txt -d 'user=omar' -d 'pin=4821' https://auth.example.org/session""",
         """curl --json '{"user":"omar","pin":"4821"}' https://auth.example.org/session -o auth-cookies.txt"""],
  alt=["""curl -H 'Content-Type: application/json' -d '{"user":"omar","pin":"4821"}' --cookie-jar auth-cookies.txt https://auth.example.org/session"""],
  files={"cookies.txt": jar(("auth.example.org", "token", "t_stale")), "session.json": '{"user":"omar"}\n'},
  skip=["auth-cookies.txt"])
