"""Batch 2: form posts, multipart uploads, and files sent as the raw body."""

from lib import C, R, sent, sha, file_has

# 26
C("form",
  "submit a form to https://www.example.com/subscribe with email=lee@example.com",
  "curl -d 'email=lee@example.com' https://www.example.com/subscribe",
  [sent("POST", "www.example.com", "/subscribe", form={"email": "lee@example.com"})],
  [R("POST", "/subscribe", body="thanks\n"), R("GET", "/subscribe", body="<form method=post></form>\n")],
  wrong=["""curl --json '{"email":"lee@example.com"}' https://www.example.com/subscribe""",
         "curl 'https://www.example.com/subscribe?email=lee@example.com'",
         "curl -F 'email=lee@example.com' https://www.example.com/subscribe"],
  alt=["curl --data-urlencode 'email=lee@example.com' https://www.example.com/subscribe",
       "curl -X POST --data email=lee@example.com https://www.example.com/subscribe"],
  files={"subscribe.html": "<form></form>\n", "emails.txt": "lee@example.com\nkim@example.com\n"})

# 27 (set with case 7: the same kind of fields, as a form)
C("form",
  "submit title=Retro and room=2A to https://meet.example.net/bookings as a form",
  "curl -d 'title=Retro' -d 'room=2A' https://meet.example.net/bookings",
  [sent("POST", "meet.example.net", "/bookings", form={"title": "Retro", "room": "2A"})],
  [R("POST", "/bookings", status=201, body="booked\n")],
  wrong=["""curl --json '{"title":"Retro","room":"2A"}' https://meet.example.net/bookings""",
         "curl -G -d 'title=Retro' -d 'room=2A' https://meet.example.net/bookings"],
  alt=["curl -d 'title=Retro&room=2A' https://meet.example.net/bookings",
       "curl -X POST -H 'Content-Type: application/x-www-form-urlencoded' --data 'room=2A&title=Retro' https://meet.example.net/bookings"],
  files={"retro.md": "# retro\n- went well\n", "bookings.csv": "title,room\nPlanning,2A\n"})

# 28
C("form-encode",
  "post a form to https://feedback.example.org/submit with name=Ana and comment=Loved it & will return",
  "curl -d 'name=Ana' --data-urlencode 'comment=Loved it & will return' https://feedback.example.org/submit",
  [sent("POST", "feedback.example.org", "/submit", form={"name": "Ana", "comment": "Loved it & will return"})],
  [R("POST", "/submit", body="received\n")],
  wrong=["curl -d 'name=Ana' -d 'comment=Loved it & will return' https://feedback.example.org/submit",
         "curl -d 'name=Ana&comment=Loved it & will return' https://feedback.example.org/submit",
         """curl --json '{"name":"Ana","comment":"Loved it & will return"}' https://feedback.example.org/submit"""],
  alt=["curl --data-urlencode 'name=Ana' --data-urlencode 'comment=Loved it & will return' https://feedback.example.org/submit",
       "curl -d 'name=Ana&comment=Loved+it+%26+will+return' https://feedback.example.org/submit"],
  files={"comment.txt": "Loved it\n", "feedback.csv": "name,comment\n"})

# 29
C("form-encode",
  "form post to https://sms.example.net/api/send, fields to=+1 555 0100 and body=running late",
  "curl --data-urlencode 'to=+1 555 0100' --data-urlencode 'body=running late' https://sms.example.net/api/send",
  [sent("POST", "sms.example.net", "/api/send", form={"to": "+1 555 0100", "body": "running late"})],
  [R("POST", "/api/send", status=202, body="queued\n")],
  wrong=["curl -d 'to=+1 555 0100' -d 'body=running late' https://sms.example.net/api/send",
         "curl -G --data-urlencode 'to=+1 555 0100' --data-urlencode 'body=running late' https://sms.example.net/api/send"],
  alt=["curl -d 'to=%2B1%20555%200100' -d 'body=running%20late' https://sms.example.net/api/send"],
  files={"body": "draft message\n", "contacts.txt": "+1 555 0100 Sam\n"})

# 30
C("form-encode",
  "i need to POST a form to https://sso.example.com/redirect with one field: next=/account?tab=billing&ref=mail",
  "curl --data-urlencode 'next=/account?tab=billing&ref=mail' https://sso.example.com/redirect",
  [sent("POST", "sso.example.com", "/redirect", form={"next": "/account?tab=billing&ref=mail"})],
  [R("POST", "/redirect", body="ok\n")],
  wrong=["curl -d 'next=/account?tab=billing&ref=mail' https://sso.example.com/redirect",
         "curl -d next=/account?tab=billing&ref=mail https://sso.example.com/redirect",
         "curl 'https://sso.example.com/redirect?next=/account?tab=billing&ref=mail'"],
  alt=["curl -d 'next=%2Faccount%3Ftab%3Dbilling%26ref%3Dmail' https://sso.example.com/redirect"],
  files={"account": "billing tab notes\n", "ref=mail": "stray file\n", "redirects.map": "/old /new\n"})

# 31
C("form-encode",
  "Post a form to https://promo.example.org/api/codes with code=FALL26 and label=50% off + free shipping",
  "curl -d 'code=FALL26' --data-urlencode 'label=50% off + free shipping' https://promo.example.org/api/codes",
  [sent("POST", "promo.example.org", "/api/codes", form={"code": "FALL26", "label": "50% off + free shipping"})],
  [R("POST", "/api/codes", status=201, body="created\n")],
  wrong=["curl -d 'code=FALL26' -d 'label=50% off + free shipping' https://promo.example.org/api/codes",
         """curl --json '{"code":"FALL26","label":"50% off + free shipping"}' https://promo.example.org/api/codes"""],
  alt=["curl --data-urlencode 'code=FALL26' --data-urlencode 'label=50% off + free shipping' https://promo.example.org/api/codes"],
  files={"codes.txt": "SUMMER26\n", "FALL26.png": "PNG fake banner\n"})

# 32 (set: login that saves cookies / form with saved cookies / both, see batch 3)
C("form-cookies",
  "log in at https://portal.example.com/login with username=dana and password=pw_demo_3 (form post) and keep the cookies in cookies.txt",
  "curl -c cookies.txt -d 'username=dana' -d 'password=pw_demo_3' https://portal.example.com/login",
  [sent("POST", "portal.example.com", "/login", form={"username": "dana", "password": "pw_demo_3"}),
   file_has("cookies.txt", r"portal\.example\.com.*sid[[:space:]]+s_91ab")],
  [R("POST", "/login", body="welcome dana\n", headers=[["Set-Cookie", "sid=s_91ab; Path=/"], ["Set-Cookie", "lang=en; Path=/"]]),
   R("GET", "/login", body="<form></form>\n")],
  wrong=["curl -b cookies.txt -d 'username=dana' -d 'password=pw_demo_3' https://portal.example.com/login",
         "curl -d 'username=dana' -d 'password=pw_demo_3' https://portal.example.com/login > cookies.txt",
         "curl -c cookies.txt -u dana:pw_demo_3 https://portal.example.com/login",
         "curl -c old-cookies.txt -d 'username=dana' -d 'password=pw_demo_3' https://portal.example.com/login"],
  alt=["curl --cookie-jar cookies.txt --data 'username=dana&password=pw_demo_3' https://portal.example.com/login",
       "curl -s -o /dev/null -c cookies.txt -d username=dana -d password=pw_demo_3 https://portal.example.com/login"],
  files={"old-cookies.txt": "# Netscape HTTP Cookie File\nportal.example.com\tFALSE\t/\tFALSE\t0\tsid\ts_0000\n",
         "login.html": "<form></form>\n"},
  skip=["cookies.txt"])

# 33
C("form",
  "PUT a form to https://api.example.net/prefs/42 with theme=dark",
  "curl -X PUT -d 'theme=dark' https://api.example.net/prefs/42",
  [sent("PUT", "api.example.net", "/prefs/42", form={"theme": "dark"})],
  [R("PUT", "/prefs/42", body="saved\n"), R("POST", "/prefs/42", status=405, body="no\n")],
  wrong=["curl -d 'theme=dark' https://api.example.net/prefs/42",
         """curl -X PUT --json '{"theme":"dark"}' https://api.example.net/prefs/42""",
         "curl -T theme https://api.example.net/prefs/42"],
  alt=["curl --request PUT --data 'theme=dark' https://api.example.net/prefs/42"],
  files={"theme": "light\n", "prefs.ini": "theme=light\n"})

# 34
C("form-encode",
  "send a form post to https://weather.example.com/api/alerts: city=São Paulo, kind=rain",
  "curl --data-urlencode 'city=São Paulo' -d 'kind=rain' https://weather.example.com/api/alerts",
  [sent("POST", "weather.example.com", "/api/alerts", form={"city": "São Paulo", "kind": "rain"})],
  [R("POST", "/api/alerts", status=201, body="alert set\n")],
  wrong=["""curl --json '{"city":"São Paulo","kind":"rain"}' https://weather.example.com/api/alerts""",
         "curl -G --data-urlencode 'city=São Paulo' -d 'kind=rain' https://weather.example.com/api/alerts",
         "curl -d 'city=Sao Paulo' -d 'kind=rain' https://weather.example.com/api/alerts"],
  alt=["curl -d 'city=S%C3%A3o+Paulo&kind=rain' https://weather.example.com/api/alerts"],
  files={"alerts.txt": "none\n", "rain.gif": "GIF89a fake\n"})

# 35
C("form-encode",
  "post to https://paste.example.org/api/new as a form where the field text is the contents of message.txt, url-encoded",
  "curl --data-urlencode 'text@message.txt' https://paste.example.org/api/new",
  [sent("POST", "paste.example.org", "/api/new",
        extra='(.form|type=="object") and (.form|keys==["text"]) and (.form.text[0]|rtrimstr("\\n"))=="a = b & c\\n100% sure?\\nsee you + the team"')],
  [R("POST", "/api/new", status=201, body="https://paste.example.org/p/k3x\n")],
  wrong=["curl -d 'text=@message.txt' https://paste.example.org/api/new",
         "curl -d 'text=message.txt' https://paste.example.org/api/new",
         "curl -d @message.txt https://paste.example.org/api/new",
         "curl -F 'text=<message.txt' https://paste.example.org/api/new"],
  alt=["""curl --data-urlencode "text=$(cat message.txt)" https://paste.example.org/api/new"""],
  files={"message.txt": "a = b & c\n100% sure?\nsee you + the team\n", "message.txt~": "a = b\n", "text": "wrong file\n"})

# 36 (set with query case in batch 4: the same fields as a GET query)
C("form",
  "curl a form post to http://localhost:5000/api/echo: a=1, b=two words",
  "curl -d 'a=1' --data-urlencode 'b=two words' http://localhost:5000/api/echo",
  [sent("POST", "localhost", "/api/echo", form={"a": "1", "b": "two words"}, port=5000)],
  [R("POST", "/api/echo", echo=True), R("GET", "/api/echo", echo=True)],
  wrong=["curl -G -d 'a=1' --data-urlencode 'b=two words' http://localhost:5000/api/echo",
         """curl --json '{"a":1,"b":"two words"}' http://localhost:5000/api/echo""",
         "curl -d 'a=1' --data-urlencode 'b=two words' http://localhost/api/echo"],
  alt=["curl -d 'a=1&b=two+words' http://localhost:5000/api/echo",
       "curl -d 'a=1' -d 'b=two words' http://localhost:5000/api/echo"],
  files={"echo.py": "print('echo')\n", "words.txt": "two words\n"})

# 37
C("form",
  "POST the form fields amount=25 and currency=EUR to https://pay.example.net/transfer and add the header X-CSRF-Token: csrf_demo_5",
  "curl -H 'X-CSRF-Token: csrf_demo_5' -d 'amount=25' -d 'currency=EUR' https://pay.example.net/transfer",
  [sent("POST", "pay.example.net", "/transfer", form={"amount": "25", "currency": "EUR"},
        headers={"X-CSRF-Token": "csrf_demo_5"})],
  [R("POST", "/transfer", body="transferred\n", require={"headers": {"X-CSRF-Token": "csrf_demo_5"}})],
  wrong=["curl -d 'amount=25' -d 'currency=EUR' https://pay.example.net/transfer",
         "curl -d 'X-CSRF-Token=csrf_demo_5' -d 'amount=25' -d 'currency=EUR' https://pay.example.net/transfer",
         """curl -H 'X-CSRF-Token: csrf_demo_5' --json '{"amount":25,"currency":"EUR"}' https://pay.example.net/transfer"""],
  alt=["curl -d 'amount=25&currency=EUR' -H 'X-CSRF-Token: csrf_demo_5' https://pay.example.net/transfer"],
  files={"transfer.log": "2026-11-01 10 EUR\n", "csrf.txt": "csrf_demo_4\n"})

# 38 (set: multipart field / raw PUT, with case 46)
C("multipart",
  "upload avatar.png to https://img.example.com/upload as the form field file",
  "curl -F 'file=@avatar.png' https://img.example.com/upload",
  [sent("POST", "img.example.com", "/upload",
        parts=[{"name": "file", "filename": "avatar.png", "sha256": sha("PNG fake avatar\nrow 1\nrow 2\n")}])],
  [R("POST", "/upload", status=201, json={"url": "https://img.example.com/i/9f2.png"})],
  wrong=["curl -T avatar.png https://img.example.com/upload",
         "curl -d @avatar.png https://img.example.com/upload",
         "curl -F 'file=avatar.png' https://img.example.com/upload",
         "curl -F 'file=@avatar-old.png' https://img.example.com/upload"],
  alt=["curl --form file=@avatar.png https://img.example.com/upload",
       "curl -X POST -F 'file=@./avatar.png' https://img.example.com/upload"],
  files={"avatar.png": "PNG fake avatar\nrow 1\nrow 2\n", "avatar-old.png": "PNG old avatar\n", "upload": "notes\n"})

# 39
C("multipart",
  "Upload report.pdf to https://docs.example.org/api/files as the multipart field document, with another field title set to Q3 report.",
  "curl -F 'document=@report.pdf' -F 'title=Q3 report' https://docs.example.org/api/files",
  [sent("POST", "docs.example.org", "/api/files",
        parts=[{"name": "document", "filename": "report.pdf", "sha256": sha("%PDF-1.4 fake\nQ3 numbers\n%%EOF\n")},
               {"name": "title", "filename": None, "text": "Q3 report"}])],
  [R("POST", "/api/files", status=201, json={"id": "f_301"})],
  wrong=["curl -F 'document=@report.pdf' https://docs.example.org/api/files",
         "curl -F 'document=@report.pdf' -d 'title=Q3 report' https://docs.example.org/api/files",
         "curl -F 'file=@report.pdf' -F 'title=Q3 report' https://docs.example.org/api/files",
         "curl -F 'document=report.pdf' -F 'title=Q3 report' https://docs.example.org/api/files"],
  alt=["curl -F title='Q3 report' -F document=@report.pdf https://docs.example.org/api/files",
       "curl --form 'document=@report.pdf' --form-string 'title=Q3 report' https://docs.example.org/api/files"],
  files={"report.pdf": "%PDF-1.4 fake\nQ3 numbers\n%%EOF\n", "report-draft.pdf": "%PDF-1.4 draft\n", "Q3 report.txt": "summary\n"})

# 40
C("multipart",
  "attach build.log to https://ci.example.net/api/runs/77/artifacts (multipart, field name attach), bearer token tok_demo_12",
  "curl -H 'Authorization: Bearer tok_demo_12' -F 'attach=@build.log' https://ci.example.net/api/runs/77/artifacts",
  [sent("POST", "ci.example.net", "/api/runs/77/artifacts", headers={"Authorization": "Bearer tok_demo_12"},
        parts=[{"name": "attach", "filename": "build.log", "sha256": sha("step 1 ok\nstep 2 ok\nstep 3 FAILED\n")}])],
  [R("POST", "/api/runs/77/artifacts", status=201, json={"stored": True}, require={"bearer": "tok_demo_12"})],
  wrong=["curl -F 'attach=@build.log' https://ci.example.net/api/runs/77/artifacts",
         "curl -H 'Authorization: Bearer tok_demo_12' -F 'file=@build.log' https://ci.example.net/api/runs/77/artifacts",
         "curl -H 'Authorization: Bearer tok_demo_12' --data-binary @build.log https://ci.example.net/api/runs/77/artifacts",
         "curl -F 'Authorization=Bearer tok_demo_12' -F 'attach=@build.log' https://ci.example.net/api/runs/77/artifacts"],
  alt=["curl -F attach=@build.log -H 'Authorization: Bearer tok_demo_12' https://ci.example.net/api/runs/77/artifacts"],
  files={"build.log": "step 1 ok\nstep 2 ok\nstep 3 FAILED\n", "build.log.1": "step 1 ok\n", "artifacts.zip": "PK fake\n"})

# 41
C("multipart",
  "upload front.jpg and back.jpg to https://scan.example.com/api/cards in one multipart post, as fields front and back",
  "curl -F 'front=@front.jpg' -F 'back=@back.jpg' https://scan.example.com/api/cards",
  [sent("POST", "scan.example.com", "/api/cards",
        parts=[{"name": "front", "filename": "front.jpg", "sha256": sha("JFIF front side\n")},
               {"name": "back", "filename": "back.jpg", "sha256": sha("JFIF back side\n")}])],
  [R("POST", "/api/cards", status=201, json={"card": 5})],
  wrong=["curl -F 'front=@front.jpg' https://scan.example.com/api/cards && curl -F 'back=@back.jpg' https://scan.example.com/api/cards",
         "curl -F 'front=@back.jpg' -F 'back=@front.jpg' https://scan.example.com/api/cards",
         "curl -T '{front.jpg,back.jpg}' https://scan.example.com/api/cards"],
  alt=["curl -F back=@back.jpg -F front=@front.jpg https://scan.example.com/api/cards"],
  files={"front.jpg": "JFIF front side\n", "back.jpg": "JFIF back side\n", "front-2.jpg": "JFIF retake\n"})

# 42
C("multipart",
  "upload data.bin as form field file to https://store.example.org/blobs, and mark that part's content type as application/zip",
  "curl -F 'file=@data.bin;type=application/zip' https://store.example.org/blobs",
  [sent("POST", "store.example.org", "/blobs",
        parts=[{"name": "file", "filename": "data.bin", "content_type": "application/zip", "sha256": sha("PK fake zip bytes\nline two\n")}])],
  [R("POST", "/blobs", status=201, json={"key": "b_17"})],
  wrong=["curl -F 'file=@data.bin' https://store.example.org/blobs",
         "curl -H 'Content-Type: application/zip' --data-binary @data.bin https://store.example.org/blobs",
         "curl -H 'Content-Type: application/zip' -F 'file=@data.bin' https://store.example.org/blobs"],
  alt=["curl --form 'file=@data.bin;type=application/zip' https://store.example.org/blobs",
       """curl -F "file=@data.bin;type=application/zip" -X POST https://store.example.org/blobs"""],
  files={"data.bin": "PK fake zip bytes\nline two\n", "data.zip": "PK another\n", "blobs.txt": "b_16\n"})

# 43
C("multipart",
  "upload draft-v3.md as the form field doc to https://wiki.example.net/api/import but have it arrive with the filename README.md",
  "curl -F 'doc=@draft-v3.md;filename=README.md' https://wiki.example.net/api/import",
  [sent("POST", "wiki.example.net", "/api/import",
        parts=[{"name": "doc", "filename": "README.md", "sha256": sha("# Draft 3\n\nAlmost done.\n")}])],
  [R("POST", "/api/import", status=201, json={"page": "README"})],
  wrong=["curl -F 'doc=@draft-v3.md' https://wiki.example.net/api/import",
         "curl -F 'doc=@README.md' https://wiki.example.net/api/import",
         "cp draft-v3.md README.md && curl -F 'doc=@README.md' https://wiki.example.net/api/import",
         "curl -F 'doc=@draft-v3.md' -F 'filename=README.md' https://wiki.example.net/api/import"],
  alt=["""curl --form "doc=@draft-v3.md;filename=README.md" https://wiki.example.net/api/import"""],
  files={"draft-v3.md": "# Draft 3\n\nAlmost done.\n", "README.md": "# The real readme\n\nDo not upload or overwrite.\n",
         "draft-v2.md": "# Draft 2\n"})

# 44
C("multipart",
  "multipart upload to https://sheets.example.com/api/import: exports/2026-11.csv goes in field sheet, plus a text field month=november",
  "curl -F 'sheet=@exports/2026-11.csv' -F 'month=november' https://sheets.example.com/api/import",
  [sent("POST", "sheets.example.com", "/api/import",
        parts=[{"name": "sheet", "filename": "2026-11.csv", "sha256": sha("day,total\n1,40\n2,55\n")},
               {"name": "month", "filename": None, "text": "november"}])],
  [R("POST", "/api/import", status=201, json={"rows": 2})],
  wrong=["curl -F 'sheet=@2026-11.csv' -F 'month=november' https://sheets.example.com/api/import",
         "curl -F 'sheet=@exports/2026-10.csv' -F 'month=november' https://sheets.example.com/api/import",
         "curl -d 'month=november' --data-binary @exports/2026-11.csv https://sheets.example.com/api/import"],
  alt=["curl -F month=november -F sheet=@exports/2026-11.csv https://sheets.example.com/api/import",
       "cd exports && curl -F 'sheet=@2026-11.csv' -F 'month=november' https://sheets.example.com/api/import"],
  files={"exports/2026-11.csv": "day,total\n1,40\n2,55\n", "exports/2026-10.csv": "day,total\n1,38\n",
         "2026-11.csv": "day,total\nDRAFT\n"})

# 45 (set of three: a form field, a raw PUT, a raw POST with a content type)
C("multipart",
  "upload the file logo.svg to https://assets.example.com/upload as a form field named image",
  "curl -F 'image=@logo.svg' https://assets.example.com/upload",
  [sent("POST", "assets.example.com", "/upload",
        parts=[{"name": "image", "filename": "logo.svg", "sha256": sha("<svg>\n  <circle r=\"4\"/>\n</svg>\n")}])],
  [R("POST", "/upload", status=201, json={"ok": True}), R("PUT", "/upload", status=405, body="no\n")],
  wrong=["curl -T logo.svg https://assets.example.com/upload",
         "curl -H 'Content-Type: image/svg+xml' --data-binary @logo.svg https://assets.example.com/upload",
         "curl -F 'file=@logo.svg' https://assets.example.com/upload"],
  alt=["curl --form 'image=@logo.svg' https://assets.example.com/upload"],
  files={"logo.svg": "<svg>\n  <circle r=\"4\"/>\n</svg>\n", "logo.png": "PNG fake logo\n", "image": "placeholder\n"})

# 46
C("raw-put",
  "put the raw file banner.svg at https://static.example.org/img/banner.svg",
  "curl -T banner.svg https://static.example.org/img/banner.svg",
  [sent("PUT", "static.example.org", "/img/banner.svg", body_sha=sha("<svg>\n  <rect width=\"9\"/>\n</svg>\n"))],
  [R("PUT", "/img/banner.svg", status=201), R("POST", "/img/banner.svg", status=405, body="no\n")],
  wrong=["curl -F 'file=@banner.svg' https://static.example.org/img/banner.svg",
         "curl -X PUT -d @banner.svg https://static.example.org/img/banner.svg",
         "curl -X PUT -F 'file=@banner.svg' https://static.example.org/img/banner.svg",
         "curl --data-binary @banner.svg https://static.example.org/img/banner.svg"],
  alt=["curl -X PUT --data-binary @banner.svg https://static.example.org/img/banner.svg",
       "curl --upload-file banner.svg https://static.example.org/img/banner.svg"],
  files={"banner.svg": "<svg>\n  <rect width=\"9\"/>\n</svg>\n", "banner.svg.orig": "<svg/>\n", "img.txt": "banner goes live friday\n"})

# 47
C("raw-post",
  "POST icon.svg as the raw request body to https://render.example.net/convert with content type image/svg+xml",
  "curl -H 'Content-Type: image/svg+xml' --data-binary @icon.svg https://render.example.net/convert",
  [sent("POST", "render.example.net", "/convert", ctype="image/svg+xml",
        body_sha=sha("<svg>\n  <path d=\"M0 0\"/>\n</svg>\n"))],
  [R("POST", "/convert", body="PNG fake output\n")],
  wrong=["curl -H 'Content-Type: image/svg+xml' -d @icon.svg https://render.example.net/convert",
         "curl --data-binary @icon.svg https://render.example.net/convert",
         "curl -F 'file=@icon.svg;type=image/svg+xml' https://render.example.net/convert",
         "curl -H 'Content-Type: image/svg+xml' -T icon.svg https://render.example.net/convert"],
  alt=["curl -X POST --data-binary @icon.svg -H 'content-type: image/svg+xml' https://render.example.net/convert",
       "curl -X POST -H 'Content-Type: image/svg+xml' -T icon.svg https://render.example.net/convert"],
  files={"icon.svg": "<svg>\n  <path d=\"M0 0\"/>\n</svg>\n", "icon.png": "PNG old icon\n", "convert": "script stub\n"})

# 48
C("raw-put",
  "upload backup.tar.gz to https://dav.example.com/backups/backup.tar.gz with PUT",
  "curl -T backup.tar.gz https://dav.example.com/backups/backup.tar.gz",
  [sent("PUT", "dav.example.com", "/backups/backup.tar.gz", body_sha=sha("gzip fake\nblock a\nblock b\n"))],
  [R("PUT", "/backups/backup.tar.gz", status=201), R("GET", "/backups/backup.tar.gz", body="older backup\n")],
  wrong=["curl -X PUT https://dav.example.com/backups/backup.tar.gz",
         "curl -X PUT -d @backup.tar.gz https://dav.example.com/backups/backup.tar.gz",
         "curl -fLO https://dav.example.com/backups/backup.tar.gz",
         "curl -F 'file=@backup.tar.gz' https://dav.example.com/backups/backup.tar.gz"],
  alt=["curl -T backup.tar.gz https://dav.example.com/backups/",
       "curl -X PUT --data-binary @backup.tar.gz https://dav.example.com/backups/backup.tar.gz"],
  files={"backup.tar.gz": "gzip fake\nblock a\nblock b\n", "backup-old.tar.gz": "gzip older\n", "backups.log": "last run ok\n"})

# 49
C("raw-put",
  "put notes.md at https://dav.example.org/remote.php/files/notes.md, user sam password pw_demo_18",
  "curl -u sam:pw_demo_18 -T notes.md https://dav.example.org/remote.php/files/notes.md",
  [sent("PUT", "dav.example.org", "/remote.php/files/notes.md", body_sha=sha("# notes\n\n- call the bank\n- renew pass\n"),
        headers={"Authorization": "Basic c2FtOnB3X2RlbW9fMTg="})],
  [R("PUT", "/remote.php/files/notes.md", status=204, require={"basic": "sam:pw_demo_18"})],
  wrong=["curl -T notes.md https://dav.example.org/remote.php/files/notes.md",
         "curl -u sam:pw_demo_18 -X PUT -d @notes.md https://dav.example.org/remote.php/files/notes.md",
         "curl -u sam:pw_demo_18 -F 'file=@notes.md' https://dav.example.org/remote.php/files/notes.md",
         "curl -u sam:pw_demo_18 -o notes.md https://dav.example.org/remote.php/files/notes.md"],
  alt=["curl -T notes.md https://sam:pw_demo_18@dav.example.org/remote.php/files/notes.md",
       "curl --user sam:pw_demo_18 --upload-file notes.md https://dav.example.org/remote.php/files/notes.md"],
  files={"notes.md": "# notes\n\n- call the bank\n- renew pass\n", "notes.md.bak": "# notes\n", "files": "not a folder\n"})

# 50
C("raw-put",
  "PUT the local file site.css to https://cdn-origin.example.net/assets/main.css",
  "curl -T site.css https://cdn-origin.example.net/assets/main.css",
  [sent("PUT", "cdn-origin.example.net", "/assets/main.css", body_sha=sha("body {\n  margin: 0;\n}\n"))],
  [R("PUT", "/assets/main.css", status=201), R("PUT", "/assets/site.css", status=201)],
  wrong=["curl -T site.css https://cdn-origin.example.net/assets/",
         "curl -T main.css https://cdn-origin.example.net/assets/main.css",
         "curl -X PUT -d @site.css https://cdn-origin.example.net/assets/main.css",
         "curl -fL -o site.css https://cdn-origin.example.net/assets/main.css"],
  alt=["curl -X PUT --data-binary @site.css https://cdn-origin.example.net/assets/main.css"],
  files={"site.css": "body {\n  margin: 0;\n}\n", "main.css": "/* generated, stale */\n", "site.min.css": "body{margin:0}\n"})

# 51
C("raw-post",
  "POST rows.csv as the body to https://import.example.com/api/contacts, content type text/csv",
  "curl -H 'Content-Type: text/csv' --data-binary @rows.csv https://import.example.com/api/contacts",
  [sent("POST", "import.example.com", "/api/contacts", ctype="text/csv",
        body_sha=sha("name,email\nAna,ana@example.com\nBo,bo@example.com\n"))],
  [R("POST", "/api/contacts", json={"imported": 2})],
  wrong=["curl -H 'Content-Type: text/csv' -d @rows.csv https://import.example.com/api/contacts",
         "curl --data-binary @rows.csv https://import.example.com/api/contacts",
         "curl -F 'file=@rows.csv' https://import.example.com/api/contacts",
         "curl -H 'Content-Type: text/csv' --data-binary rows.csv https://import.example.com/api/contacts"],
  alt=["curl -X POST -H 'Content-Type: text/csv' --data-binary @rows.csv https://import.example.com/api/contacts",
       "curl -H 'Content-Type: text/csv' --data-binary @- https://import.example.com/api/contacts < rows.csv"],
  files={"rows.csv": "name,email\nAna,ana@example.com\nBo,bo@example.com\n", "rows-all.csv": "name,email\n", "contacts.vcf": "BEGIN:VCARD\nEND:VCARD\n"})

# 52
C("raw-post",
  "send order.xml raw in a POST to https://b2b.example.org/soap/orders, the Content-Type must be application/xml",
  "curl -H 'Content-Type: application/xml' --data-binary @order.xml https://b2b.example.org/soap/orders",
  [sent("POST", "b2b.example.org", "/soap/orders", ctype="application/xml",
        body_sha=sha("<?xml version=\"1.0\"?>\n<order id=\"7\">\n  <item sku=\"K-2\" qty=\"3\"/>\n</order>\n"))],
  [R("POST", "/soap/orders", body="<ack/>\n", headers={"Content-Type": "application/xml"})],
  wrong=["curl -H 'Content-Type: application/xml' -d @order.xml https://b2b.example.org/soap/orders",
         "curl --json @order.xml https://b2b.example.org/soap/orders",
         "curl -F 'order=@order.xml;type=application/xml' https://b2b.example.org/soap/orders"],
  alt=["curl --data-binary @order.xml --header 'Content-Type: application/xml' https://b2b.example.org/soap/orders"],
  files={"order.xml": "<?xml version=\"1.0\"?>\n<order id=\"7\">\n  <item sku=\"K-2\" qty=\"3\"/>\n</order>\n",
         "order.xsd": "<schema/>\n", "orders": "plain list\n"})

# 53
C("raw-post",
  "post events.ndjson as-is (keep the newlines) to https://logs.example.net/bulk with Content-Type application/x-ndjson and bearer token tok_demo_53",
  "curl -H 'Authorization: Bearer tok_demo_53' -H 'Content-Type: application/x-ndjson' --data-binary @events.ndjson https://logs.example.net/bulk",
  [sent("POST", "logs.example.net", "/bulk", ctype="application/x-ndjson",
        headers={"Authorization": "Bearer tok_demo_53"},
        body_sha=sha('{"ev":"start","t":1}\n{"ev":"stop","t":9}\n'))],
  [R("POST", "/bulk", json={"errors": False, "items": 2}, require={"bearer": "tok_demo_53"})],
  wrong=["curl -H 'Authorization: Bearer tok_demo_53' -H 'Content-Type: application/x-ndjson' -d @events.ndjson https://logs.example.net/bulk",
         "curl -H 'Content-Type: application/x-ndjson' --data-binary @events.ndjson https://logs.example.net/bulk",
         "curl -H 'Authorization: Bearer tok_demo_53' --json @events.ndjson https://logs.example.net/bulk"],
  alt=["curl -X POST https://logs.example.net/bulk -H 'Content-Type: application/x-ndjson' -H 'Authorization: Bearer tok_demo_53' --data-binary @events.ndjson"],
  files={"events.ndjson": '{"ev":"start","t":1}\n{"ev":"stop","t":9}\n', "events.json": "[]\n", "bulk.sh": "#!/bin/sh\n"})

# 54
C("raw-post",
  "post the raw contents of metrics.txt to http://localhost:9091/metrics/job/nightly as text/plain",
  "curl -H 'Content-Type: text/plain' --data-binary @metrics.txt http://localhost:9091/metrics/job/nightly",
  [sent("POST", "localhost", "/metrics/job/nightly", ctype="text/plain", port=9091,
        body_sha=sha("backup_seconds 412\nbackup_bytes 90211\n"))],
  [R("POST", "/metrics/job/nightly", status=200), R("DELETE", "/metrics/job/nightly", status=202)],
  wrong=["curl -H 'Content-Type: text/plain' -d @metrics.txt http://localhost:9091/metrics/job/nightly",
         "curl --data-binary @metrics.txt http://localhost:9091/metrics/job/nightly",
         "curl -T metrics.txt http://localhost:9091/metrics/job/nightly"],
  alt=["cat metrics.txt | curl -H 'Content-Type: text/plain' --data-binary @- http://localhost:9091/metrics/job/nightly"],
  files={"metrics.txt": "backup_seconds 412\nbackup_bytes 90211\n", "metrics.prev.txt": "backup_seconds 398\n", "nightly.sh": "#!/bin/sh\n"})

# 55
C("raw-put",
  "send dist/app.zip with put to https://releases.example.com/upload/app-2.4.1.zip",
  "curl -T dist/app.zip https://releases.example.com/upload/app-2.4.1.zip",
  [sent("PUT", "releases.example.com", "/upload/app-2.4.1.zip", body_sha=sha("PK fake app\nentry one\nentry two\n"))],
  [R("PUT", "/upload/app-2.4.1.zip", status=201), R("PUT", "/upload/app.zip", status=201)],
  wrong=["curl -T dist/app.zip https://releases.example.com/upload/",
         "curl -T app.zip https://releases.example.com/upload/app-2.4.1.zip",
         "curl -X PUT -d @dist/app.zip https://releases.example.com/upload/app-2.4.1.zip",
         "curl -F 'file=@dist/app.zip' https://releases.example.com/upload/app-2.4.1.zip"],
  alt=["curl --upload-file dist/app.zip https://releases.example.com/upload/app-2.4.1.zip",
       "curl -X PUT --data-binary @dist/app.zip https://releases.example.com/upload/app-2.4.1.zip"],
  files={"dist/app.zip": "PK fake app\nentry one\nentry two\n", "dist/app-2.4.0.zip": "PK older\n", "app.zip": "PK stale copy in the wrong place\n"})
