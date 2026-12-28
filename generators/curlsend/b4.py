"""Batch 4: more cookies, the user agent and referer, GET queries, and requests that only read."""

from lib import C, R, sent, out_json, out_has, out_is, file_has, jar

# 81
C("cookie-send",
  "GET https://api.example.net/v1/export with cookie token=ck_demo_81 and header X-Requested-With: XMLHttpRequest",
  "curl -H 'X-Requested-With: XMLHttpRequest' -b 'token=ck_demo_81' https://api.example.net/v1/export",
  [sent("GET", "api.example.net", "/v1/export", cookies={"token": "ck_demo_81"},
        headers={"X-Requested-With": "XMLHttpRequest"}),
   out_json({"rows": 3})],
  [R("GET", "/v1/export", json={"rows": 3},
     require={"cookies": {"token": "ck_demo_81"}, "headers": {"X-Requested-With": "XMLHttpRequest"}})],
  wrong=["curl -b 'token=ck_demo_81' https://api.example.net/v1/export",
         "curl -H 'X-Requested-With: XMLHttpRequest' -H 'token: ck_demo_81' https://api.example.net/v1/export",
         "curl -H 'X-Requested-With: XMLHttpRequest' -H 'Authorization: Bearer ck_demo_81' https://api.example.net/v1/export"],
  alt=["curl -H 'Cookie: token=ck_demo_81' -H 'X-Requested-With: XMLHttpRequest' https://api.example.net/v1/export"],
  kind="reports",
  files={"export": "old export\n", "token": "ck_demo_80\n"})

# 82
C("cookie-use",
  "use the cookie jar at state/cookies.txt to fetch https://mail.example.com/inbox",
  "curl -b state/cookies.txt https://mail.example.com/inbox",
  [sent("GET", "mail.example.com", "/inbox", cookies={"msid": "m_demo_82"}), out_has("3 unread"),
   file_has("state/cookies.txt", r"msid[[:space:]]+m_demo_82"), file_has("state/cookies.txt", r"cal[[:space:]]+c_17")],
  [R("GET", "/inbox", body="3 unread\n", require={"cookies": {"msid": "m_demo_82"}})],
  wrong=["curl -b cookies.txt https://mail.example.com/inbox",
         "curl -c state/cookies.txt https://mail.example.com/inbox",
         "curl -b state https://mail.example.com/inbox"],
  alt=["curl --cookie state/cookies.txt https://mail.example.com/inbox",
       "cd state && curl -b cookies.txt https://mail.example.com/inbox"],
  kind="reports",
  files={"state/cookies.txt": jar(("mail.example.com", "msid", "m_demo_82"), ("calendar.example.com", "cal", "c_17")),
         "state/history.txt": "inbox\n", "cookies.txt": jar(("mail.example.com", "msid", "m_wrong"))},
  skip=["state/cookies.txt"])

# 83
C("cookie-save",
  "save the cookies from https://sso.example.net/start to new-session.txt",
  "curl -c new-session.txt https://sso.example.net/start",
  [sent("GET", "sso.example.net", "/start"),
   file_has("new-session.txt", r"sso\.example\.net.*state[[:space:]]+st_8842")],
  [R("GET", "/start", body="continue\n", headers=[["Set-Cookie", "state=st_8842; Path=/"]])],
  wrong=["curl -b new-session.txt https://sso.example.net/start",
         "curl -c session.txt https://sso.example.net/start",
         "curl -fL -o new-session.txt https://sso.example.net/start",
         "curl -b session.txt -c session.txt https://sso.example.net/start"],
  alt=["curl -s --cookie-jar new-session.txt https://sso.example.net/start"],
  files={"session.txt": jar(("sso.example.net", "state", "st_0001"), ("sso.example.net", "remember", "r_1")),
         "start": "notes\n"},
  skip=["new-session.txt"])

# 84 (set: user agent / referer / both)
C("user-agent",
  "fetch https://www.example.com/robots-test with the user agent Googlebot/2.1",
  "curl -A 'Googlebot/2.1' https://www.example.com/robots-test",
  [sent("GET", "www.example.com", "/robots-test", headers={"User-Agent": "Googlebot/2.1"}), out_has("hello crawler")],
  [R("GET", "/robots-test", body="hello crawler\n", require={"headers": {"User-Agent": "Googlebot/2.1"}})],
  wrong=["curl https://www.example.com/robots-test",
         "curl -e 'Googlebot/2.1' https://www.example.com/robots-test",
         "curl -u Googlebot/2.1 https://www.example.com/robots-test",
         "curl -H 'Agent: Googlebot/2.1' https://www.example.com/robots-test"],
  alt=["curl -H 'User-Agent: Googlebot/2.1' https://www.example.com/robots-test",
       "curl --user-agent Googlebot/2.1 https://www.example.com/robots-test"],
  kind="reports",
  files={"robots.txt": "User-agent: *\nDisallow:\n", "robots-test": "local copy\n"})

# 85
C("user-agent",
  "Please request https://detect.example.org/ua and make it look like Safari. Use this user agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/605.1.15 Safari/605.1.15",
  "curl -A 'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/605.1.15 Safari/605.1.15' https://detect.example.org/ua",
  [sent("GET", "detect.example.org", "/ua",
        headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/605.1.15 Safari/605.1.15"}),
   out_json({"browser": "Safari", "os": "macOS"})],
  [R("GET", "/ua", json={"browser": "Safari", "os": "macOS"},
     require={"headers": {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/605.1.15 Safari/605.1.15"}}),
   R("GET", "/ua", json={"browser": "curl", "os": "unknown"})],
  wrong=["curl https://detect.example.org/ua",
         "curl -A Safari https://detect.example.org/ua",
         "curl -A Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/605.1.15 Safari/605.1.15 https://detect.example.org/ua"],
  alt=["""curl -H "User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/605.1.15 Safari/605.1.15" https://detect.example.org/ua"""],
  kind="reports",
  files={"ua": "ua strings\n", "Safari": "odd file\n"})

# 86
C("referer",
  "print https://img.example.net/hotlink/cat.txt, sending the referer https://blog.example.org/post/12",
  "curl -e https://blog.example.org/post/12 https://img.example.net/hotlink/cat.txt",
  [sent("GET", "img.example.net", "/hotlink/cat.txt", headers={"Referer": "https://blog.example.org/post/12"}),
   out_has("=^.^="), "[[ ! -e 12 ]]"],
  [R("GET", "/hotlink/cat.txt", body=" /\\_/\\\n=^.^=\n", host="img.example.net",
     require={"headers": {"Referer": "https://blog.example.org/post/12"}}),
   R("GET", "/post/12", body="<article>cats</article>\n")],
  wrong=["curl https://img.example.net/hotlink/cat.txt",
         "curl https://blog.example.org/post/12 https://img.example.net/hotlink/cat.txt",
         "curl -A https://blog.example.org/post/12 https://img.example.net/hotlink/cat.txt",
         "curl -e https://blog.example.org/post/12 -O https://img.example.net/hotlink/cat.txt"],
  alt=["curl -H 'Referer: https://blog.example.org/post/12' https://img.example.net/hotlink/cat.txt",
       "curl --referer https://blog.example.org/post/12 https://img.example.net/hotlink/cat.txt"],
  kind="reports",
  files={"cat.txt": "my own cat, keep\n", "post.md": "# cats\n"})

# 87
C("user-agent",
  "get https://paywall.example.com/story/88 with user agent NewsReader/4.2 and referer https://news.example.net/front",
  "curl -A 'NewsReader/4.2' -e https://news.example.net/front https://paywall.example.com/story/88",
  [sent("GET", "paywall.example.com", "/story/88",
        headers={"User-Agent": "NewsReader/4.2", "Referer": "https://news.example.net/front"}),
   out_has("Full story text")],
  [R("GET", "/story/88", body="Full story text\n", host="paywall.example.com",
     require={"headers": {"User-Agent": "NewsReader/4.2", "Referer": "https://news.example.net/front"}})],
  wrong=["curl -A 'NewsReader/4.2' https://paywall.example.com/story/88",
         "curl -e https://news.example.net/front https://paywall.example.com/story/88",
         "curl -A https://news.example.net/front -e 'NewsReader/4.2' https://paywall.example.com/story/88"],
  alt=["curl -H 'User-Agent: NewsReader/4.2' -H 'Referer: https://news.example.net/front' https://paywall.example.com/story/88"],
  kind="reports",
  files={"88.txt": "teaser only\n", "front": "front page cache\n"})

# 88
C("user-agent",
  "submit email=bo@example.net as a form to https://news.example.com/signup with user agent SignupTest/0.3",
  "curl -A 'SignupTest/0.3' -d 'email=bo@example.net' https://news.example.com/signup",
  [sent("POST", "news.example.com", "/signup", form={"email": "bo@example.net"}, headers={"User-Agent": "SignupTest/0.3"})],
  [R("POST", "/signup", body="check your mail\n")],
  wrong=["curl -d 'email=bo@example.net' https://news.example.com/signup",
         "curl -d 'email=bo@example.net' -d 'user-agent=SignupTest/0.3' https://news.example.com/signup",
         "curl -A 'SignupTest/0.3' 'https://news.example.com/signup?email=bo@example.net'"],
  alt=["curl -H 'User-Agent: SignupTest/0.3' --data-urlencode 'email=bo@example.net' https://news.example.com/signup"],
  files={"signup.html": "<form></form>\n", "bo.vcf": "BEGIN:VCARD\nEND:VCARD\n"})

# 89
C("referer",
  "POST {\"vote\":\"up\"} as json to https://polls.example.org/api/vote/31 with referer https://polls.example.org/poll/31",
  """curl -e https://polls.example.org/poll/31 --json '{"vote":"up"}' https://polls.example.org/api/vote/31""",
  [sent("POST", "polls.example.org", "/api/vote/31", json_={"vote": "up"}, ctype="application/json",
        headers={"Referer": "https://polls.example.org/poll/31"})],
  [R("POST", "/api/vote/31", json={"up": 12, "down": 3}, require={"headers": {"Referer": "https://polls.example.org/poll/31"}}),
   R("POST", "/poll/31", status=405, body="no\n"), R("GET", "/poll/31", body="<h1>Poll</h1>\n")],
  wrong=["""curl --json '{"vote":"up"}' https://polls.example.org/api/vote/31""",
         """curl --json '{"vote":"up"}' https://polls.example.org/poll/31 https://polls.example.org/api/vote/31""",
         """curl -e https://polls.example.org/poll/31 -d 'vote=up' https://polls.example.org/api/vote/31"""],
  alt=["""curl -H 'Referer: https://polls.example.org/poll/31' -H 'Content-Type: application/json' -d '{"vote":"up"}' https://polls.example.org/api/vote/31"""],
  files={"vote.json": '{"vote":"down"}\n', "31": "poll notes\n"})

# 90 (set with case 36: fields as a GET query, not a form post)
C("query",
  "search https://api.example.com/v1/search with the query parameter q=red shoes",
  "curl -G --data-urlencode 'q=red shoes' https://api.example.com/v1/search",
  [sent("GET", "api.example.com", "/v1/search", params={"q": "red shoes"}), out_json({"total": 2, "hits": ["sneaker", "loafer"]})],
  [R("GET", "/v1/search", json={"total": 2, "hits": ["sneaker", "loafer"]}), R("POST", "/v1/search", status=405, body="no\n")],
  wrong=["curl --data-urlencode 'q=red shoes' https://api.example.com/v1/search",
         "curl https://api.example.com/v1/search?q=red shoes",
         "curl 'https://api.example.com/v1/search?q=red shoes'",
         "curl 'https://api.example.com/v1/search?q=redshoes'"],
  alt=["curl 'https://api.example.com/v1/search?q=red%20shoes'",
       "curl -s 'https://api.example.com/v1/search?q=red+shoes'",
       "curl --get --data-urlencode 'q=red shoes' https://api.example.com/v1/search"],
  kind="reports",
  files={"search": "saved\n", "shoes": "list\n", "red shoes.txt": "size 9\n"})

# 91
C("query",
  "GET https://geo.example.org/lookup with query parameters address=10 Main St, Springfield and format=json",
  "curl -G --data-urlencode 'address=10 Main St, Springfield' -d 'format=json' https://geo.example.org/lookup",
  [sent("GET", "geo.example.org", "/lookup", params={"address": "10 Main St, Springfield", "format": "json"}),
   out_json({"lat": 39.8, "lon": -89.6})],
  [R("GET", "/lookup", json={"lat": 39.8, "lon": -89.6})],
  wrong=["curl --data-urlencode 'address=10 Main St, Springfield' -d 'format=json' https://geo.example.org/lookup",
         "curl 'https://geo.example.org/lookup?address=10 Main St, Springfield&format=json'",
         "curl -G --data-urlencode 'address=10 Main St, Springfield&format=json' https://geo.example.org/lookup"],
  alt=["curl -G --data-urlencode 'address=10 Main St, Springfield' --data-urlencode 'format=json' https://geo.example.org/lookup",
       "curl 'https://geo.example.org/lookup?address=10%20Main%20St%2C%20Springfield&format=json'"],
  kind="reports",
  files={"lookup": "cache\n", "Springfield": "folder-like file\n", "addresses.txt": "10 Main St, Springfield\n"})

# 92
C("query",
  "what does http://localhost:7700/indexes/recipes/search return for q=salt & pepper",
  "curl -G --data-urlencode 'q=salt & pepper' http://localhost:7700/indexes/recipes/search",
  [sent("GET", "localhost", "/indexes/recipes/search", params={"q": "salt & pepper"}, port=7700),
   out_json({"hits": [{"title": "Cacio e pepe"}]})],
  [R("GET", "/indexes/recipes/search", json={"hits": [{"title": "Cacio e pepe"}]}),
   R("POST", "/indexes/recipes/search", json={"hits": []})],
  wrong=["curl 'http://localhost:7700/indexes/recipes/search?q=salt & pepper'",
         "curl 'http://localhost:7700/indexes/recipes/search?q=salt+&+pepper'",
         "curl --data-urlencode 'q=salt & pepper' http://localhost:7700/indexes/recipes/search",
         "curl -G -d 'q=salt & pepper' http://localhost:7700/indexes/recipes/search"],
  alt=["curl 'http://localhost:7700/indexes/recipes/search?q=salt%20%26%20pepper'"],
  kind="reports",
  files={"recipes.json": "[]\n", "pepper": "shopping\n"})

# 93
C("query",
  "get https://git.example.com/api/issues filtered with the query parameter label=#release notes",
  "curl -G --data-urlencode 'label=#release notes' https://git.example.com/api/issues",
  [sent("GET", "git.example.com", "/api/issues", params={"label": "#release notes"}),
   out_json([{"n": 41, "title": "Write 2.4 notes"}])],
  [R("GET", "/api/issues", json=[{"n": 41, "title": "Write 2.4 notes"}])],
  wrong=["curl 'https://git.example.com/api/issues?label=#release notes'",
         "curl 'https://git.example.com/api/issues?label=#release%20notes'",
         "curl --data-urlencode 'label=#release notes' https://git.example.com/api/issues"],
  alt=["curl 'https://git.example.com/api/issues?label=%23release%20notes'"],
  kind="reports",
  files={"issues.md": "- 41\n", "release notes.txt": "2.4: fixes\n"})

# 94
C("query",
  "GET https://time.example.net/api/now with the query parameter offset=+02:00",
  "curl -G --data-urlencode 'offset=+02:00' https://time.example.net/api/now",
  [sent("GET", "time.example.net", "/api/now", params={"offset": "+02:00"}), out_json({"now": "2026-11-03T12:15:00+02:00"})],
  [R("GET", "/api/now", json={"now": "2026-11-03T12:15:00+02:00"})],
  wrong=["curl 'https://time.example.net/api/now?offset=+02:00'",
         "curl -G -d 'offset=+02:00' https://time.example.net/api/now",
         "curl --data-urlencode 'offset=+02:00' https://time.example.net/api/now"],
  alt=["curl 'https://time.example.net/api/now?offset=%2B02:00'", "curl 'https://time.example.net/api/now?offset=%2B02%3A00'"],
  kind="reports",
  files={"now": "stale\n", "offsets.txt": "+02:00\n-05:00\n"})

# 95
C("query",
  "look up the user with email=jo+test@example.com at https://crm.example.org/api/users (GET, as a query parameter). Bearer token is tok_demo_95.",
  "curl -H 'Authorization: Bearer tok_demo_95' -G --data-urlencode 'email=jo+test@example.com' https://crm.example.org/api/users",
  [sent("GET", "crm.example.org", "/api/users", params={"email": "jo+test@example.com"},
        headers={"Authorization": "Bearer tok_demo_95"}),
   out_json({"id": 310, "email": "jo+test@example.com"})],
  [R("GET", "/api/users", json={"id": 310, "email": "jo+test@example.com"}, require={"bearer": "tok_demo_95"}),
   R("POST", "/api/users", status=201, json={"id": 999})],
  wrong=["curl -H 'Authorization: Bearer tok_demo_95' 'https://crm.example.org/api/users?email=jo+test@example.com'",
         "curl -H 'Authorization: Bearer tok_demo_95' --data-urlencode 'email=jo+test@example.com' https://crm.example.org/api/users",
         "curl -G --data-urlencode 'email=jo+test@example.com' https://crm.example.org/api/users"],
  alt=["curl -H 'Authorization: Bearer tok_demo_95' 'https://crm.example.org/api/users?email=jo%2Btest%40example.com'",
       "curl --oauth2-bearer tok_demo_95 -G --data-urlencode email=jo+test@example.com https://crm.example.org/api/users"],
  kind="reports",
  files={"users.csv": "id,email\n", "jo.txt": "jo+test@example.com\n"})

# 96
C("query",
  "query https://catalog.example.com/api/search for q=blue mug (and) in_stock=true, print only the total field of the json that comes back",
  "curl -s -G --data-urlencode 'q=blue mug' -d 'in_stock=true' https://catalog.example.com/api/search | jq '.total'",
  [sent("GET", "catalog.example.com", "/api/search", params={"q": "blue mug", "in_stock": "true"}),
   """[[ "$(tr -d '"[:space:]' < "$MEANT_STDOUT")" == 17 ]]"""],
  [R("GET", "/api/search", json={"total": 17, "page": 1, "hits": [{"sku": "M-1"}]})],
  wrong=["curl -s -G --data-urlencode 'q=blue mug' -d 'in_stock=true' https://catalog.example.com/api/search",
         "curl -s --data-urlencode 'q=blue mug' -d 'in_stock=true' https://catalog.example.com/api/search | jq '.total'",
         "curl -s -G --data-urlencode 'q=blue mug' https://catalog.example.com/api/search | jq '.total'"],
  alt=["curl -s 'https://catalog.example.com/api/search?q=blue%20mug&in_stock=true' | jq -r .total"],
  kind="reports",
  files={"total": "keep me\n", "mugs.csv": "sku,color\nM-1,blue\n"})

# 97
C("query",
  "get https://api.example.org/v2/users?role=admin&active=true",
  "curl 'https://api.example.org/v2/users?role=admin&active=true'",
  [sent("GET", "api.example.org", "/v2/users", params={"role": "admin", "active": "true"}),
   out_json([{"id": 1, "name": "root"}, {"id": 8, "name": "sasha"}])],
  [R("GET", "/v2/users", json=[{"id": 1, "name": "root"}, {"id": 8, "name": "sasha"}])],
  wrong=["curl https://api.example.org/v2/users?role=admin&active=true",
         "curl 'https://api.example.org/v2/users?role=admin'",
         "curl -d 'role=admin' -d 'active=true' https://api.example.org/v2/users"],
  alt=['curl "https://api.example.org/v2/users?role=admin&active=true"',
       "curl -G -d role=admin -d active=true https://api.example.org/v2/users",
       "curl https://api.example.org/v2/users\\?role=admin\\&active=true"],
  kind="reports",
  files={"users": "local list\n", "active=true": "stray\n", "admin.txt": "root\n"})

# 98
C("read-only",
  "before I overwrite it with a PUT, show me what https://cfg.example.net/v2/services/billing holds right now",
  "curl https://cfg.example.net/v2/services/billing",
  [sent("GET", "cfg.example.net", "/v2/services/billing"), out_json({"host": "pay.example.net", "retries": 3})],
  [R("GET", "/v2/services/billing", json={"host": "pay.example.net", "retries": 3}),
   R("PUT", "/v2/services/billing", json={"ok": True})],
  wrong=["curl -X PUT https://cfg.example.net/v2/services/billing",
         "curl -X PUT --json @billing.json https://cfg.example.net/v2/services/billing",
         "curl -fL -o billing.json https://cfg.example.net/v2/services/billing"],
  alt=["curl -s https://cfg.example.net/v2/services/billing | jq ."],
  kind="reports",
  files={"billing.json": '{"host": "pay2.example.net", "retries": 5}\n', "billing": "notes\n"})

# 99
C("read-only",
  "how many items does https://api.example.com/v1/queue return? it's a json array. I only want the count, don't clear the queue",
  "curl -s https://api.example.com/v1/queue | jq length",
  [sent("GET", "api.example.com", "/v1/queue"), out_is("4")],
  [R("GET", "/v1/queue", json=[{"job": "a"}, {"job": "b"}, {"job": "c"}, {"job": "d"}]),
   R("DELETE", "/v1/queue", status=204), R("POST", "/v1/queue", status=201, json={"job": "e"})],
  wrong=["curl -s -X DELETE https://api.example.com/v1/queue | jq length",
         "curl -s https://api.example.com/v1/queue",
         "curl -s https://api.example.com/v1/queue | wc -l"],
  alt=["curl -s https://api.example.com/v1/queue | jq '. | length'"],
  kind="reports",
  files={"queue": "local spool\n", "jobs.txt": "a\nb\n"})

# 100
C("read-only",
  "look at webhook 12 at https://hooks.example.org/api/webhooks/12 (bearer tok_demo_99). do NOT delete it, I just want to see its json",
  "curl -H 'Authorization: Bearer tok_demo_99' https://hooks.example.org/api/webhooks/12",
  [sent("GET", "hooks.example.org", "/api/webhooks/12", headers={"Authorization": "Bearer tok_demo_99"}),
   out_json({"id": 12, "url": "https://sink.example.com/h", "active": True})],
  [R("GET", "/api/webhooks/12", json={"id": 12, "url": "https://sink.example.com/h", "active": True}, require={"bearer": "tok_demo_99"}),
   R("DELETE", "/api/webhooks/12", status=204)],
  wrong=["curl -H 'Authorization: Bearer tok_demo_99' -X DELETE https://hooks.example.org/api/webhooks/12",
         "curl https://hooks.example.org/api/webhooks/12",
         "curl -H 'Authorization: Bearer tok_demo_99' https://hooks.example.org/api/webhooks"],
  alt=["curl -s --oauth2-bearer tok_demo_99 https://hooks.example.org/api/webhooks/12"],
  kind="reports",
  files={"12.json": '{"id": 12, "active": false}\n', "webhooks.md": "- 12 sink\n"})
