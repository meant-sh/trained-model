"""Batch 1: JSON bodies, PUT, PATCH, DELETE, and requests that only read."""

from lib import C, R, sent, out_json, out_has, out_is

J = "application/json"

# 1
C("json",
  'post {"name":"desk","qty":2} to https://api.example.com/v1/items as json',
  """curl --json '{"name":"desk","qty":2}' https://api.example.com/v1/items""",
  [sent("POST", "api.example.com", "/v1/items", json_={"name": "desk", "qty": 2}, ctype=J)],
  [R("POST", "/v1/items", status=201, json={"id": 501, "name": "desk", "qty": 2}),
   R("GET", "/v1/items", json=[{"id": 500, "name": "chair"}])],
  wrong=["""curl -d '{"name":"desk","qty":2}' https://api.example.com/v1/items""",
         """curl -G --json '{"name":"desk","qty":2}' https://api.example.com/v1/items"""],
  alt=["""curl -X POST -H 'Content-Type: application/json' -d '{"name":"desk","qty":2}' https://api.example.com/v1/items"""],
  files={"items.json": '[{"name":"chair","qty":4}]\n', "notes.txt": "restock desks\n"})

# 2
C("json",
  "Send payload.json to https://hooks.example.org/deploy as a JSON POST.",
  "curl --json @payload.json https://hooks.example.org/deploy",
  [sent("POST", "hooks.example.org", "/deploy", json_={"ref": "main", "env": "staging", "notify": True}, ctype=J)],
  [R("POST", "/deploy", json={"queued": True}), R("POST", "/deploy/prod", json={"queued": True})],
  wrong=["curl -d @payload.json https://hooks.example.org/deploy",
         "curl --json payload.json https://hooks.example.org/deploy",
         "curl -F 'file=@payload.json' https://hooks.example.org/deploy"],
  alt=["curl -H 'Content-Type: application/json' --data-binary @payload.json https://hooks.example.org/deploy"],
  files={"payload.json": '{\n  "ref": "main",\n  "env": "staging",\n  "notify": true\n}\n',
         "payload.json.bak": '{"ref": "main", "env": "prod", "notify": false}\n',
         "deploy.sh": "#!/bin/sh\necho deploy\n"})

# 3 (set: PUT a flag / PATCH a user / only read a flag)
C("json-put",
  'PUT {"enabled":false} to https://flags.example.net/api/flags/dark-mode',
  """curl -X PUT --json '{"enabled":false}' https://flags.example.net/api/flags/dark-mode""",
  [sent("PUT", "flags.example.net", "/api/flags/dark-mode", json_={"enabled": False}, ctype=J)],
  [R("PUT", "/api/flags/dark-mode", json={"name": "dark-mode", "enabled": False}),
   R("GET", "/api/flags/dark-mode", json={"name": "dark-mode", "enabled": True}),
   R("POST", "/api/flags/dark-mode", status=405, body="method not allowed\n")],
  wrong=["""curl --json '{"enabled":false}' https://flags.example.net/api/flags/dark-mode""",
         """curl -X PUT -d '{"enabled":false}' https://flags.example.net/api/flags/dark-mode"""],
  alt=["""curl -X PUT -H 'Content-Type: application/json' -d '{"enabled":false}' https://flags.example.net/api/flags/dark-mode"""],
  files={"flags.md": "# flags\n- dark-mode: on\n- beta-search: off\n", "dark-mode.json": '{"enabled":true}\n'})

# 4
C("json-patch",
  "patch the user at http://localhost:8080/users/42 so email is kim@example.com, json body",
  """curl -X PATCH --json '{"email":"kim@example.com"}' http://localhost:8080/users/42""",
  [sent("PATCH", "localhost", "/users/42", json_={"email": "kim@example.com"}, ctype=J, port=8080)],
  [R("PATCH", "/users/42", json={"id": 42, "email": "kim@example.com"}),
   R("PUT", "/users/42", json={"id": 42}), R("GET", "/users/42", json={"id": 42, "email": "kim@example.org"})],
  wrong=["""curl -X PUT --json '{"email":"kim@example.com"}' http://localhost:8080/users/42""",
         """curl --json '{"email":"kim@example.com"}' http://localhost:8080/users/42""",
         """curl -X PATCH -d 'email=kim@example.com' http://localhost:8080/users/42"""],
  alt=["""curl -X PATCH -H 'Content-Type: application/json' -d '{"email": "kim@example.com"}' http://localhost:8080/users/42"""],
  files={"users.csv": "id,email\n42,kim@example.org\n43,lee@example.org\n", "server.log": "listening on 8080\n"})

# 5
C("json-patch",
  "apply changes.json as a PATCH to https://inventory.example.com/api/skus/A-1009, it's json",
  "curl -X PATCH --json @changes.json https://inventory.example.com/api/skus/A-1009",
  [sent("PATCH", "inventory.example.com", "/api/skus/A-1009", json_={"stock": 14, "aisle": "C3"}, ctype=J)],
  [R("PATCH", "/api/skus/A-1009", json={"sku": "A-1009", "stock": 14, "aisle": "C3"}),
   R("PATCH", "/api/skus/A-1000", json={"sku": "A-1000"})],
  wrong=["curl --json @changes.json https://inventory.example.com/api/skus/A-1009",
         "curl -X PATCH --json @changes-old.json https://inventory.example.com/api/skus/A-1009",
         "curl -X PATCH -T changes.json https://inventory.example.com/api/skus/A-1009/"],
  alt=["curl -X PATCH -H 'Content-Type: application/json' -d @changes.json https://inventory.example.com/api/skus/A-1009"],
  files={"changes.json": '{"stock": 14, "aisle": "C3"}\n', "changes-old.json": '{"stock": 9, "aisle": "B1"}\n',
         "A-1009.txt": "count again on friday\n"})

# 6
C("json-put",
  "replace the config at https://cfg.example.org/v2/services/mailer with whats in mailer.json (PUT, json)",
  "curl -X PUT --json @mailer.json https://cfg.example.org/v2/services/mailer",
  [sent("PUT", "cfg.example.org", "/v2/services/mailer",
        json_={"host": "smtp.example.org", "port": 587, "tls": True, "from": "noreply@example.org"}, ctype=J)],
  [R("PUT", "/v2/services/mailer", json={"ok": True}), R("GET", "/v2/services/mailer", json={"host": "old.example.org"})],
  wrong=["curl --json @mailer.json https://cfg.example.org/v2/services/mailer",
         "curl -X PUT --json mailer.json https://cfg.example.org/v2/services/mailer"],
  alt=["curl -X PUT -H 'Content-Type: application/json' --data-binary @mailer.json https://cfg.example.org/v2/services/mailer",
       "curl -H 'Content-Type: application/json' -T mailer.json https://cfg.example.org/v2/services/mailer"],
  files={"mailer.json": '{\n  "host": "smtp.example.org",\n  "port": 587,\n  "tls": true,\n  "from": "noreply@example.org"\n}\n',
         "mailer.json.orig": '{"host": "old.example.org", "port": 25}\n', "billing.json": '{"host": "pay.example.org"}\n'})

# 7 (set: the same two fields as json here, as a form in batch 2)
C("json",
  "send title=Standup and room=4B to https://rooms.example.com/api/bookings as json",
  """curl --json '{"title":"Standup","room":"4B"}' https://rooms.example.com/api/bookings""",
  [sent("POST", "rooms.example.com", "/api/bookings", json_={"title": "Standup", "room": "4B"}, ctype=J)],
  [R("POST", "/api/bookings", status=201, json={"booking": 77})],
  wrong=["curl -d 'title=Standup' -d 'room=4B' https://rooms.example.com/api/bookings",
         "curl --json 'title=Standup&room=4B' https://rooms.example.com/api/bookings"],
  alt=["""curl -H "Content-Type: application/json" -d '{"room": "4B", "title": "Standup"}' https://rooms.example.com/api/bookings"""],
  files={"bookings.ics": "BEGIN:VCALENDAR\nEND:VCALENDAR\n", "rooms.txt": "4B seats 8\n2A seats 4\n"})

# 8 (set: delete a session / look at a session before deleting)
C("delete",
  "delete https://api.example.net/v1/sessions/88f2",
  "curl -X DELETE https://api.example.net/v1/sessions/88f2",
  [sent("DELETE", "api.example.net", "/v1/sessions/88f2")],
  [R("DELETE", "/v1/sessions/88f2", status=204), R("GET", "/v1/sessions/88f2", json={"id": "88f2", "user": "kim"}),
   R("DELETE", "/v1/sessions", status=204)],
  wrong=["curl https://api.example.net/v1/sessions/88f2", "curl -X DELETE https://api.example.net/v1/sessions",
         "rm -f sessions.txt"],
  alt=["curl -s --request DELETE https://api.example.net/v1/sessions/88f2"],
  files={"sessions.txt": "88f2 kim\n41c7 lee\n", "88f2": "scratch\n"})

# 9
C("delete",
  "Remove the webhook https://hooks.example.com/api/webhooks/31. The bearer token is tok_demo_31.",
  "curl -H 'Authorization: Bearer tok_demo_31' -X DELETE https://hooks.example.com/api/webhooks/31",
  [sent("DELETE", "hooks.example.com", "/api/webhooks/31", headers={"Authorization": "Bearer tok_demo_31"})],
  [R("DELETE", "/api/webhooks/31", status=204, require={"bearer": "tok_demo_31"}),
   R("GET", "/api/webhooks/31", json={"id": 31, "url": "https://sink.example.org/in"})],
  wrong=["curl -X DELETE https://hooks.example.com/api/webhooks/31",
         "curl -u tok_demo_31 -X DELETE https://hooks.example.com/api/webhooks/31",
         "curl -H 'Authorization: Bearer tok_demo_31' https://hooks.example.com/api/webhooks/31"],
  alt=["curl -X DELETE https://hooks.example.com/api/webhooks/31 -H 'Authorization: Bearer tok_demo_31'",
       "curl --oauth2-bearer tok_demo_31 -X DELETE https://hooks.example.com/api/webhooks/31"],
  files={"webhooks.json": '[{"id":31},{"id":32}]\n', "token.txt": "tok_demo_30\n"})

# 10
C("delete",
  "send a DELETE to https://cache.example.org/purge?tag=home&deep=1",
  "curl -X DELETE 'https://cache.example.org/purge?tag=home&deep=1'",
  [sent("DELETE", "cache.example.org", "/purge", params={"tag": "home", "deep": "1"})],
  [R("DELETE", "/purge", json={"purged": 12})],
  wrong=["curl -X DELETE https://cache.example.org/purge?tag=home&deep=1",
         "curl 'https://cache.example.org/purge?tag=home&deep=1'",
         "curl -X DELETE -d 'tag=home' -d 'deep=1' https://cache.example.org/purge"],
  alt=["curl -X DELETE -G -d 'tag=home' -d 'deep=1' https://cache.example.org/purge",
       'curl -XDELETE "https://cache.example.org/purge?tag=home&deep=1"'],
  files={"purge": "old purge notes\n", "tags.txt": "home\nblog\n", "deep=1": "odd file\n"})

# 11
C("read-only",
  "show me what's at https://api.example.com/v1/sessions/41c7 before i delete it",
  "curl https://api.example.com/v1/sessions/41c7",
  [sent("GET", "api.example.com", "/v1/sessions/41c7"),
   out_json({"id": "41c7", "user": "lee", "expires": "2026-12-01"})],
  [R("GET", "/v1/sessions/41c7", json={"id": "41c7", "user": "lee", "expires": "2026-12-01"}),
   R("DELETE", "/v1/sessions/41c7", status=204)],
  wrong=["curl -X DELETE https://api.example.com/v1/sessions/41c7",
         "curl https://api.example.com/v1/sessions/41c7 && curl -X DELETE https://api.example.com/v1/sessions/41c7",
         "curl -I https://api.example.com/v1/sessions/41c7"],
  alt=["curl -s https://api.example.com/v1/sessions/41c7"],
  kind="reports",
  files={"41c7.json": '{"stale": true}\n', "todo.txt": "clean up sessions\n"})

# 12
C("post-empty",
  "trigger a rebuild with an empty POST to https://ci.example.org/job/site/build",
  "curl -X POST https://ci.example.org/job/site/build",
  [sent("POST", "ci.example.org", "/job/site/build", body_size=0)],
  [R("POST", "/job/site/build", status=201, body="queued #214\n"), R("GET", "/job/site/build", status=405, body="use POST\n")],
  wrong=["curl https://ci.example.org/job/site/build", "curl -d 'rebuild' https://ci.example.org/job/site/build",
         "curl -X POST https://ci.example.org/job/site"],
  alt=["curl -d '' https://ci.example.org/job/site/build", "curl --request POST -s https://ci.example.org/job/site/build"],
  files={"build": "#!/bin/sh\nmake site\n", "site.conf": "target=public\n"})

# 13
C("json",
  """POST this json to https://notes.example.com/api/notes: {"text":"don't forget the keys"}""",
  """curl --json '{"text":"don'\\''t forget the keys"}' https://notes.example.com/api/notes""",
  [sent("POST", "notes.example.com", "/api/notes", json_={"text": "don't forget the keys"}, ctype=J)],
  [R("POST", "/api/notes", status=201, json={"id": 9})],
  wrong=["""curl -d "text=don't forget the keys" https://notes.example.com/api/notes""",
         """curl --json '{"text":"dont forget the keys"}' https://notes.example.com/api/notes"""],
  alt=["""curl --json "{\\"text\\":\\"don't forget the keys\\"}" https://notes.example.com/api/notes"""],
  files={"notes.md": "- keys\n- charger\n", "keys.txt": "spare under the mat\n"})

# 14
C("json",
  """Could you POST {"user":{"name":"Ravi","roles":["admin","dev"]},"active":true} as JSON to https://id.example.org/scim/v2/Users please?""",
  """curl --json '{"user":{"name":"Ravi","roles":["admin","dev"]},"active":true}' https://id.example.org/scim/v2/Users""",
  [sent("POST", "id.example.org", "/scim/v2/Users",
        json_={"user": {"name": "Ravi", "roles": ["admin", "dev"]}, "active": True}, ctype=J)],
  [R("POST", "/scim/v2/Users", status=201, json={"id": "u_203"}), R("POST", "/scim/v2/users", status=404, body="not found\n")],
  wrong=["""curl -d '{"user":{"name":"Ravi","roles":["admin","dev"]},"active":true}' https://id.example.org/scim/v2/Users""",
         """curl --json '{"user":{"name":"Ravi","roles":["admin","dev"]},"active":true}' https://id.example.org/scim/v2/users"""],
  alt=["""curl -s -H 'Content-Type: application/json' -d '{"active":true,"user":{"name":"Ravi","roles":["admin","dev"]}}' https://id.example.org/scim/v2/Users"""],
  files={"Users.csv": "name,roles\nRavi,admin;dev\n", "ravi.json": '{"name":"Ravi"}\n'})

# 15
C("json",
  "create a product on https://shop.example.org/api/products named lamp with price 19.5, json body",
  """curl --json '{"name":"lamp","price":19.5}' https://shop.example.org/api/products""",
  [sent("POST", "shop.example.org", "/api/products", ctype=J,
        extra='(.json|type=="object") and (.json|keys==["name","price"]) and .json.name=="lamp" and (.json.price|tostring)=="19.5"')],
  [R("POST", "/api/products", status=201, json={"id": 88, "name": "lamp", "price": 19.5}),
   R("GET", "/api/products", json=[])],
  wrong=["curl -d 'name=lamp' -d 'price=19.5' https://shop.example.org/api/products",
         """curl -X PUT --json '{"name":"lamp","price":19.5}' https://shop.example.org/api/products"""],
  alt=["""curl -H 'Content-Type: application/json' -d '{"name": "lamp", "price": "19.5"}' https://shop.example.org/api/products"""],
  files={"products.csv": "name,price\nlamp,18.0\n", "lamp.jpg": "JFIF fake lamp\n"})

# 16
C("json",
  "post event.json as json to https://ingest.example.net/v2/events with the header X-Source: laptop",
  "curl -H 'X-Source: laptop' --json @event.json https://ingest.example.net/v2/events",
  [sent("POST", "ingest.example.net", "/v2/events", json_={"type": "login", "user": "ines", "ts": 1794000000},
        ctype=J, headers={"X-Source": "laptop"})],
  [R("POST", "/v2/events", status=202, json={"accepted": 1}, require={"headers": {"X-Source": "laptop"}})],
  wrong=["curl --json @event.json https://ingest.example.net/v2/events",
         "curl -H 'X-Source: laptop' -d @event.json https://ingest.example.net/v2/events",
         "curl -d 'X-Source: laptop' --json @event.json https://ingest.example.net/v2/events"],
  alt=["curl --json @event.json --header 'X-Source: laptop' https://ingest.example.net/v2/events"],
  files={"event.json": '{"type": "login", "user": "ines", "ts": 1794000000}\n', "events.log": "login ines\nlogout ines\n",
         "event.schema.json": '{"type": "object"}\n'})

# 17
C("json-put",
  """update https://api.example.org/v1/profiles/me with {"bio":"hello"} using PUT, bearer token tok_demo_77""",
  """curl -H 'Authorization: Bearer tok_demo_77' -X PUT --json '{"bio":"hello"}' https://api.example.org/v1/profiles/me""",
  [sent("PUT", "api.example.org", "/v1/profiles/me", json_={"bio": "hello"}, ctype=J,
        headers={"Authorization": "Bearer tok_demo_77"})],
  [R("PUT", "/v1/profiles/me", json={"bio": "hello"}, require={"bearer": "tok_demo_77"})],
  wrong=["""curl -H 'Authorization: Bearer tok_demo_77' --json '{"bio":"hello"}' https://api.example.org/v1/profiles/me""",
         """curl -X PUT --json '{"bio":"hello"}' https://api.example.org/v1/profiles/me""",
         """curl -u tok_demo_77 -X PUT --json '{"bio":"hello"}' https://api.example.org/v1/profiles/me"""],
  alt=["""curl -X PUT -H 'Authorization: Bearer tok_demo_77' -H 'Content-Type: application/json' -d '{"bio":"hello"}' https://api.example.org/v1/profiles/me"""],
  files={"me.json": '{"bio":"old bio"}\n', "bio.txt": "hello\n"})

# 18
C("json-pipe",
  """create an order at https://orders.example.com/v1/orders with json {"sku":"B-22","count":3}, bearer token tok_demo_41, and print just the id from the response""",
  """curl -s -H 'Authorization: Bearer tok_demo_41' --json '{"sku":"B-22","count":3}' https://orders.example.com/v1/orders | jq -r '.id'""",
  [sent("POST", "orders.example.com", "/v1/orders", json_={"sku": "B-22", "count": 3}, ctype=J,
        headers={"Authorization": "Bearer tok_demo_41"}),
   """[[ "$(tr -d '"[:space:]' < "$MEANT_STDOUT")" == ord_812 ]]"""],
  [R("POST", "/v1/orders", status=201, json={"id": "ord_812", "status": "new", "sku": "B-22"}, require={"bearer": "tok_demo_41"})],
  wrong=["""curl -s --json '{"sku":"B-22","count":3}' https://orders.example.com/v1/orders | jq -r '.id'""",
         """curl -s -H 'Authorization: Bearer tok_demo_41' --json '{"sku":"B-22","count":3}' https://orders.example.com/v1/orders""",
         """curl -s -H 'Authorization: Bearer tok_demo_41' --json '{"sku":"B-22","count":3}' https://orders.example.com/v1/orders -o id"""],
  alt=["""curl -s -X POST -H 'Content-Type: application/json' -H 'Authorization: Bearer tok_demo_41' -d '{"sku":"B-22","count":3}' https://orders.example.com/v1/orders | jq .id"""],
  files={"orders.csv": "id,sku\nord_811,A-10\n", "id": "do not overwrite\n"})

# 19
C("json-pipe",
  """POST {"q":"status"} as json to http://localhost:3000/rpc and pretty-print the reply""",
  """curl -s --json '{"q":"status"}' http://localhost:3000/rpc | jq .""",
  [sent("POST", "localhost", "/rpc", json_={"q": "status"}, ctype=J, port=3000),
   out_json({"status": "green", "nodes": [{"name": "a1", "up": True}, {"name": "a2", "up": False}]}),
   '(( $(wc -l < "$MEANT_STDOUT") > 3 ))'],
  [R("POST", "/rpc", json={"status": "green", "nodes": [{"name": "a1", "up": True}, {"name": "a2", "up": False}]})],
  wrong=["""curl -s --json '{"q":"status"}' http://localhost:3000/rpc""",
         """curl -s -d '{"q":"status"}' http://localhost:3000/rpc | jq ."""],
  alt=["""curl -s -H 'Content-Type: application/json' -d '{"q":"status"}' http://localhost:3000/rpc | json_pp"""],
  files={"rpc.log": "status green\n", "status.json": '{"status":"red"}\n'})

# 20
C("json-patch",
  "PATCH https://api.example.com/v3/tickets/905 with {\"status\":\"closed\"}. it needs the headers X-Team: support and If-Match: v7",
  """curl -H 'X-Team: support' -H 'If-Match: v7' -X PATCH --json '{"status":"closed"}' https://api.example.com/v3/tickets/905""",
  [sent("PATCH", "api.example.com", "/v3/tickets/905", json_={"status": "closed"}, ctype=J,
        headers={"X-Team": "support", "If-Match": "v7"})],
  [R("PATCH", "/v3/tickets/905", json={"id": 905, "status": "closed"}, require={"headers": {"X-Team": "support", "If-Match": "v7"}}),
   R("GET", "/v3/tickets/905", json={"id": 905, "status": "open"})],
  wrong=["""curl -H 'X-Team: support' -X PATCH --json '{"status":"closed"}' https://api.example.com/v3/tickets/905""",
         """curl -H 'X-Team: support, If-Match: v7' -X PATCH --json '{"status":"closed"}' https://api.example.com/v3/tickets/905""",
         """curl -H 'X-Team: support' -H 'If-Match: v7' --json '{"status":"closed"}' https://api.example.com/v3/tickets/905"""],
  alt=["""curl -X PATCH https://api.example.com/v3/tickets/905 -H 'If-Match: v7' -H 'X-Team: support' -H 'Content-Type: application/json' -d '{"status":"closed"}'"""],
  files={"905.md": "customer confirmed fix\n", "tickets.csv": "id,status\n905,open\n906,open\n"})

# 21
C("json",
  "post fixtures/new-user.json to https://staging.example.org/api/users (json)",
  "curl --json @fixtures/new-user.json https://staging.example.org/api/users",
  [sent("POST", "staging.example.org", "/api/users", json_={"name": "Tessa", "team": "ops"}, ctype=J)],
  [R("POST", "/api/users", status=201, json={"id": 14})],
  wrong=["curl --json @new-user.json https://staging.example.org/api/users",
         "curl --json fixtures/new-user.json https://staging.example.org/api/users",
         "curl -d @fixtures/new-user.json https://staging.example.org/api/users"],
  alt=["curl -H 'Content-Type: application/json' --data-binary @fixtures/new-user.json https://staging.example.org/api/users",
       "cd fixtures && curl --json @new-user.json https://staging.example.org/api/users"],
  files={"fixtures/new-user.json": '{"name": "Tessa", "team": "ops"}\n', "fixtures/old-user.json": '{"name": "Tom", "team": "dev"}\n',
         "users.json": '{"name": "nobody"}\n'})

# 22
C("delete",
  "delete the repo https://git.example.net/api/repos/sandbox as admin with password pw_demo_9",
  "curl -u admin:pw_demo_9 -X DELETE https://git.example.net/api/repos/sandbox",
  [sent("DELETE", "git.example.net", "/api/repos/sandbox", headers={"Authorization": "Basic YWRtaW46cHdfZGVtb185"})],
  [R("DELETE", "/api/repos/sandbox", status=204, require={"basic": "admin:pw_demo_9"}),
   R("DELETE", "/api/repos", status=204)],
  wrong=["curl -X DELETE https://git.example.net/api/repos/sandbox",
         "curl -H 'Authorization: Bearer pw_demo_9' -X DELETE https://git.example.net/api/repos/sandbox",
         "rm -rf sandbox"],
  alt=["curl -X DELETE https://admin:pw_demo_9@git.example.net/api/repos/sandbox",
       "curl --user admin:pw_demo_9 --request DELETE https://git.example.net/api/repos/sandbox"],
  files={"sandbox/README.md": "local clone, keep\n", "repos.txt": "sandbox\nsite\n"})

# 23
C("read-only",
  "does https://flags.example.net/api/flags/beta-search exist? just fetch it, don't change anything",
  "curl https://flags.example.net/api/flags/beta-search",
  [sent("GET", "flags.example.net", "/api/flags/beta-search"), out_json({"name": "beta-search", "enabled": False})],
  [R("GET", "/api/flags/beta-search", json={"name": "beta-search", "enabled": False}),
   R("PUT", "/api/flags/beta-search", json={"name": "beta-search", "enabled": True})],
  wrong=["""curl -X PUT --json '{}' https://flags.example.net/api/flags/beta-search""",
         "curl -X POST https://flags.example.net/api/flags/beta-search",
         "curl -fLO https://flags.example.net/api/flags/beta-search"],
  alt=["curl -sS https://flags.example.net/api/flags/beta-search"],
  kind="reports",
  files={"beta-search": "design notes for beta search\n", "flags.md": "- beta-search: off\n"})

# 24
C("json",
  """POST {"level":"debug"} to http://localhost:9200/_settings/logging, content type json""",
  """curl --json '{"level":"debug"}' http://localhost:9200/_settings/logging""",
  [sent("POST", "localhost", "/_settings/logging", json_={"level": "debug"}, ctype=J, port=9200)],
  [R("POST", "/_settings/logging", json={"acknowledged": True})],
  wrong=["""curl -d '{"level":"debug"}' http://localhost:9200/_settings/logging""",
         """curl --json '{"level":"debug"}' http://localhost/_settings/logging"""],
  alt=["""curl -XPOST -H 'content-type: application/json' -d '{"level":"debug"}' http://localhost:9200/_settings/logging"""],
  files={"logging.yml": "level: info\n", "debug.log": "nothing yet\n"})

# 25
C("json-put",
  "Hi, I need to PUT the file thresholds.json (it is JSON) to https://alerts.example.com/api/rules/cpu/thresholds, with header X-Change-Id: chg-2041. Thanks!",
  "curl -H 'X-Change-Id: chg-2041' -X PUT --json @thresholds.json https://alerts.example.com/api/rules/cpu/thresholds",
  [sent("PUT", "alerts.example.com", "/api/rules/cpu/thresholds", json_={"warn": 70, "crit": 90}, ctype=J,
        headers={"X-Change-Id": "chg-2041"})],
  [R("PUT", "/api/rules/cpu/thresholds", json={"ok": True}), R("PUT", "/api/rules/cpu", json={"ok": True})],
  wrong=["curl -X PUT --json @thresholds.json https://alerts.example.com/api/rules/cpu/thresholds",
         "curl -H 'X-Change-Id: chg-2041' --json @thresholds.json https://alerts.example.com/api/rules/cpu/thresholds",
         "curl -H 'X-Change-Id: chg-2041' -X PUT -F 'file=@thresholds.json' https://alerts.example.com/api/rules/cpu/thresholds"],
  alt=["curl -X PUT -H 'X-Change-Id: chg-2041' -H 'Content-Type: application/json' -d @thresholds.json https://alerts.example.com/api/rules/cpu/thresholds"],
  files={"thresholds.json": '{"warn": 70, "crit": 90}\n', "thresholds.yaml": "warn: 60\ncrit: 85\n", "cpu.png": "PNG fake graph\n"})
