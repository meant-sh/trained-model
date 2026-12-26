"""Cases 51 to 75: JSON by key path with jq, and log fields found by a text pattern."""
from lib import case, lines, number, pairs, q


def json_is(name, compact):
    """Check that a JSON file, with keys sorted, equals this compact text."""
    return "[[ \"$(jq -cS . " + q(name) + " 2>/dev/null)\" == " + q(compact) + " ]] || exit 1\n"


# 51 top-level key
case("json", "what's the version in package.json",
     {"package.json": '{\n  "name": "tide",\n  "dependencies": {\n    "version": "0.0.1",\n    "left-pad": "1.3.0"\n  },\n  "version": "2.4.1",\n  "engines": { "node": ">=20" }\n}',
      "package-lock.json": '{ "version": "9.9.9" }'},
     "jq -r '.version' package.json",
     lines(["2.4.1"]),
     "grep version package.json",
     "jq .version package.json")

# 52 nested key (contrast set with 51)
case("json", "the port under database in config.json",
     {"config.json": '{"port": 8080, "server": {"port": 8443, "host": "0.0.0.0"}, "database": {"host": "db.internal", "port": 5433, "pool": {"port": 1}}}'},
     "jq '.database.port' config.json",
     lines(["5433"]),
     "jq '.port' config.json",
     "jq -r '.database | .port' config.json")

# 53 one field from every object in an array
case("json", "list the name of every user in users.json. the top level is an array",
     {"users.json": '[{"id": 1, "username": "tk", "name": "Tess Kim", "manager": {"name": "Ola"}},\n {"id": 2, "username": "rb", "name": "Rui Braga", "manager": {"name": "Ola"}},\n {"id": 3, "username": "sv", "name": "Sana Vohra", "manager": {"name": "Tess Kim"}}]'},
     "jq -r '.[].name' users.json",
     lines(["Tess Kim", "Rui Braga", "Sana Vohra"]),
     "grep -o '\"name\": \"[^\"]*\"' users.json | cut -d'\"' -f4",
     "jq '.[] | .name' users.json")

# 54 select by a field
case("json", "names of the items in inventory.json (a top-level array) where in_stock is false",
     {"inventory.json": '[{"name": "kettle", "in_stock": true, "was_in_stock": false},\n {"name": "toaster", "in_stock": false, "was_in_stock": true},\n {"name": "blender", "in_stock": false, "was_in_stock": false},\n {"name": "mixer", "in_stock": true, "was_in_stock": true}]'},
     "jq -r '.[] | select(.in_stock == false) | .name' inventory.json",
     lines(["toaster", "blender"]),
     "grep false inventory.json | cut -d'\"' -f4",
     "jq -r 'map(select(.in_stock | not))[].name' inventory.json")

# 55 array length
case("json", "how many entries are in the tasks array of board.json?",
     {"board.json": '{"title": "Q2", "owner": "zed", "archived_tasks": [1, 2, 3, 4, 5, 6, 7],\n "tasks": [{"t": "a", "subtasks": [1, 2]}, {"t": "b", "subtasks": []}, {"t": "c", "subtasks": [9]}, {"t": "d", "subtasks": []}],\n "members": ["x", "y"]}'},
     "jq '.tasks | length' board.json",
     number(4),
     "jq 'length' board.json",
     "jq '.tasks' board.json | jq length")

# 56 sum a field
case("json", "txns.json is an array of objects. sum the amount field",
     {"txns.json": '[{"id": "a1", "amount": 120, "fee": 3, "amount_refunded": 20},\n {"id": "a2", "amount": 75, "fee": 2, "amount_refunded": 0},\n {"id": "a3", "amount": 310, "fee": 9, "amount_refunded": 310}]'},
     "jq 'map(.amount) | add' txns.json",
     number(505),
     "grep -o 'amount[^,]*' txns.json | grep -oE '[0-9]+' | paste -sd+ - | bc",
     "jq '[.[].amount] | add' txns.json")

# 57 top-level keys
case("json", "list the top-level keys of settings.json",
     {"settings.json": '{"theme": {"name": "dusk", "accent": "teal"}, "editor": {"tabSize": 2, "wrap": true}, "telemetry": false, "recent": ["a.txt", "b.txt"]}'},
     "jq -r 'keys[]' settings.json",
     lines(["theme", "editor", "telemetry", "recent"], sort=True),
     "grep -oE '\"[a-zA-Z]+\":' settings.json | tr -d '\":'",
     "jq -r 'keys_unsorted[]' settings.json")

# 58 set a key
case("json-edit", "set debug to false in app.json",
     {"app.json": '{\n  "verbose": true,\n  "name": "relay",\n  "debug": true,\n  "plugins": { "debug": true, "cache": true }\n}',
      "app.example.json": '{ "debug": true }'},
     "jq '.debug = false' app.json > app.json.tmp && mv app.json.tmp app.json",
     json_is("app.json", '{"debug":false,"name":"relay","plugins":{"cache":true,"debug":true},"verbose":true}'),
     "sed -i '' 's/true/false/' app.json",
     "sed -i '' -E 's/^(  \"debug\": )true/\\1false/' app.json",
     kind="changes", targets=["app.json"])

# 59 delete a key
case("json-edit", "remove the apiKey key from client.json",
     {"client.json": '{\n  "endpoint": "https://api.example.test",\n  "backup": { "apiKey": "bk-222", "endpoint": "https://b.example.test" },\n  "apiKey": "pk-111",\n  "retries": 3\n}',
      "client.local.json": '{ "apiKey": "local-999" }'},
     "jq 'del(.apiKey)' client.json > client.json.tmp && mv client.json.tmp client.json",
     json_is("client.json", '{"backup":{"apiKey":"bk-222","endpoint":"https://b.example.test"},"endpoint":"https://api.example.test","retries":3}'),
     "sed -i '' '/apiKey/d' client.json",
     "jq 'with_entries(select(.key != \"apiKey\"))' client.json > c.tmp && mv c.tmp client.json",
     kind="changes", targets=["client.json"])

# 60 array element by position the request gives
case("json", "second element of the tags array in post.json",
     {"post.json": '{"title": "Tides", "categories": ["news", "science"], "tags": ["ocean", "moon", "gravity"], "author": {"tags": ["staff", "editor"]}}'},
     "jq -r '.tags[1]' post.json",
     lines(["moon"]),
     "jq -r '.tags[2]' post.json",
     "jq '.tags | .[1]' post.json")

# 61 object with the largest value
case("json", "servers.json is an array. which host has the highest load? print just the host",
     {"servers.json": '[{"host": "alpha", "load": 0.7, "load_max": 9.5},\n {"host": "bravo", "load": 3.2, "load_max": 4.0},\n {"host": "charlie", "load": 12.5, "load_max": 1.0},\n {"host": "delta", "load": 4.1, "load_max": 20.0}]'},
     "jq -r 'max_by(.load).host' servers.json",
     lines(["charlie"]),
     "jq -r 'max_by(.host).host' servers.json",
     "jq -r 'sort_by(.load) | last | .host' servers.json")

# 62 JSON lines
case("json", "events.jsonl has one JSON object per line. print the user field of each line where level is error",
     {"events.jsonl": '{"ts": 1, "level": "info", "user": "ada", "msg": "error budget ok"}\n{"ts": 2, "user": "bao", "level": "error", "msg": "disk full"}\n{"ts": 3, "level": "warn", "msg": "retry", "user": "cho", "prev_level": "error"}\n{"msg": "timeout", "ts": 4, "level": "error", "user": "dee"}'},
     "jq -r 'select(.level == \"error\") | .user' events.jsonl",
     lines(["bao", "dee"]),
     "grep error events.jsonl | jq -r '.user'",
     "jq -r 'if .level == \"error\" then .user else empty end' events.jsonl")

# 63 key that needs quoting
case("json", "value of content-type under headers in response.json",
     {"response.json": '{"status": 200, "content-type": "ignored", "headers": {"content-length": "512", "x-content-type-options": "nosniff", "content-type": "application/json; charset=utf-8"}, "body": "{}"}'},
     "jq -r '.headers[\"content-type\"]' response.json",
     lines(["application/json; charset=utf-8"]),
     "jq -r '.[\"content-type\"]' response.json",
     "jq -r '.headers.\"content-type\"' response.json")

# 64 unique values of a field
case("json", "data.json has a records array. unique values of country across the records",
     {"data.json": '{"country": "ZZ", "records": [{"id": 1, "country": "PT", "ship_country": "ES"}, {"id": 2, "country": "BR", "ship_country": "BR"}, {"id": 3, "country": "PT", "ship_country": "FR"}, {"id": 4, "country": "JP", "ship_country": "PT"}, {"id": 5, "country": "BR", "ship_country": "US"}]}'},
     "jq -r '[.records[].country] | unique[]' data.json",
     lines(["BR", "JP", "PT"], sort=True),
     "jq -r '.records[].country' data.json",
     "jq -r '.records[].country' data.json | sort -u")

# 65 status code found after the quoted request
ACCESS = ['10.0.0.5 - - [12/Mar/2026:10:00:01 +0000] "GET /index.html HTTP/1.1" 200 5120',
          '10.0.0.9 - - [12/Mar/2026:10:00:04 +0000] "GET /my files/a b.txt HTTP/1.1" 404 200',
          '10.0.0.5 - - [12/Mar/2026:10:00:09 +0000] "POST /api/items HTTP/1.1" 500 404',
          '10.0.0.7 - - [12/Mar/2026:10:01:13 +0000] "GET /docs/q 1.pdf HTTP/1.1" 200 900',
          '10.0.0.9 - - [12/Mar/2026:10:02:00 +0000] "GET /404 HTTP/1.1" 200 31',
          '10.0.0.5 - - [12/Mar/2026:10:02:40 +0000] "GET /old HTTP/1.1" 404 0']
case("log", "count requests per status code in access.log (the status is the number right after the quoted request, and some paths have spaces)",
     {"access.log": "\n".join(ACCESS)},
     "awk -F'\"' '{print $3}' access.log | awk '{print $1}' | sort | uniq -c",
     pairs({"200": 3, "404": 2, "500": 1}),
     "awk '{print $9}' access.log | sort | uniq -c",
     "grep -oE '\" [0-9]{3} ' access.log | tr -d '\" ' | sort | uniq -c")

# 66 IP at the start of the line
case("log", "uniqe client IPs in proxy.log, the client IP is first thing on each line",
     {"proxy.log": '172.16.0.4 GET /a upstream=10.9.9.1 200\n172.16.0.8 GET /lookup?ip=8.8.8.8 upstream=10.9.9.2 200\n172.16.0.4 POST /b upstream=10.9.9.1 502\n192.168.3.30 GET /a upstream=10.9.9.2 200\n172.16.0.8 GET /c upstream=10.9.9.1 304'},
     "awk '{print $1}' proxy.log | sort -u",
     lines(["172.16.0.4", "172.16.0.8", "192.168.3.30"], sort=True),
     "grep -oE '[0-9]+\\.[0-9]+\\.[0-9]+\\.[0-9]+' proxy.log | sort -u",
     "cut -d' ' -f1 proxy.log | sort | uniq")

# 67 top IPs by count
case("log", "which 2 IPs made the most requests in web.log? the IP starts each line",
     {"web.log": "\n".join(["203.0.113.7 /a 200", "198.51.100.2 /b 200", "203.0.113.50 /a 200", "198.51.100.2 /c 404", "192.0.2.14 /a 200",
                            "203.0.113.50 /d 200", "198.51.100.2 /a 200", "203.0.113.50 /e 500", "203.0.113.50 /a 200", "192.0.2.14 /f 200"])},
     "awk '{print $1}' web.log | sort | uniq -c | sort -rn | head -n 2",
     "got=$(grep -v '^[[:space:]]*$' \"$MEANT_STDOUT\")\n[[ $(print -r -- \"$got\" | wc -l) -eq 2 ]] || exit 1\n"
     "print -r -- \"$got\" | sed -n 1p | grep -qE '(^|[^0-9.])203\\.0\\.113\\.50([^0-9.]|$)' || exit 1\n"
     "print -r -- \"$got\" | sed -n 2p | grep -qE '(^|[^0-9.])198\\.51\\.100\\.2([^0-9.]|$)' || exit 1\n",
     "awk '{print $1}' web.log | sort | uniq -c | head -n 2",
     "awk '{n[$1]++}END{for(k in n)print n[k],k}' web.log | sort -rn | head -n 2 | awk '{print $2}'")

# 68 value after user=
case("log", "which users show up in auth.log? the name comes after user=",
     {"auth.log": "Mar 12 10:00:01 sshd[311]: Accepted publickey user=maya from=10.1.1.4 port=22\nMar 12 10:00:07 sudo: session opened by=root user=deploy tty=pts/0\nMar 12 10:02:15 sshd[340]: Failed password from=10.1.1.9 superuser=no user=guest\nMar 12 10:03:00 sshd[350]: Accepted publickey user=maya from=10.1.1.4 port=22\nMar 12 10:05:42 cron: job=backup user=deploy rc=0"},
     "grep -oE '\\buser=[^ ]+' auth.log | cut -d= -f2 | sort -u",
     lines(["deploy", "guest", "maya"], sort=True),
     "awk '{print $7}' auth.log | sort -u",
     "sed -nE 's/^(.* )?user=([^ ]*).*/\\2/p' auth.log | sort -u")

# 69 lines with a given status
API = ['[10:00:01] "GET /v1/items/500 HTTP/1.1" 200 1811', '[10:00:02] "POST /v1/orders HTTP/1.1" 500 97', '[10:00:05] "GET /v1/report HTTP/1.1" 200 500',
       '[10:00:09] "PUT /v1/items/7 HTTP/1.1" 500 97', '[10:00:11] "GET /v1/ping HTTP/1.1" 204 0']
case("log", "show the lines in api.log with status 500. status is the 3 digit number after the quoted request",
     {"api.log": "\n".join(API)},
     "grep -E '\" 500 ' api.log",
     lines([API[1], API[3]]),
     "grep 500 api.log",
     "awk -F'\"' '$3 ~ /^ 500 /' api.log")

# 70 sum of key=value numbers
case("log", "add up the bytes= values in transfer.log",
     {"transfer.log": "09:00 put file=a.bin bytes=1000 total_bytes=1000 ok\n09:01 put bytes=250 file=b.bin total_bytes=1250 ok\n09:02 get file=c.bin peer=n1 bytes=4000 total_bytes=5250 ok\n09:03 idle total_bytes=5250\n09:04 put file=d 2.bin bytes=50 total_bytes=5300 ok"},
     "grep -oE '\\bbytes=[0-9]+' transfer.log | cut -d= -f2 | awk '{s+=$1}END{print s}'",
     number(5300) + "[[ $(grep -c . \"$MEANT_STDOUT\") -eq 1 ]] || exit 1\n",
     "awk '{print $4}' transfer.log | cut -d= -f2 | awk '{s+=$1}END{print s}'",
     "sed -nE 's/^(.* )?bytes=([0-9]+).*/\\2/p' transfer.log | paste -sd+ - | bc")

# 71 count of one status
case("log", "how many 404s in site.log (the status code follows the quoted request)",
     {"site.log": '1.2.3.4 "GET /404.html HTTP/1.1" 200 404\n1.2.3.5 "GET /gone HTTP/1.1" 404 12\n1.2.3.4 "GET /a HTTP/1.1" 200 1404\n1.2.3.6 "GET /old page HTTP/1.1" 404 12\n1.2.3.5 "GET /b?id=404 HTTP/1.1" 301 0\n1.2.3.9 "HEAD /x HTTP/1.1" 404 0'},
     "grep -cE '\" 404 ' site.log",
     number(3),
     "grep -c 404 site.log",
     "awk -F'\"' '$3 ~ /^ 404 /{n++}END{print n+0}' site.log")

# 72 another field from lines picked by status
case("log", "paths that returned 404 in nginx.log. the path is inside the quoted request and the status comes right after it",
     {"nginx.log": 'edge1 10.0.0.1 "GET /missing.css HTTP/1.1" 404 153\nedge2 fra 10.0.0.2 "GET /ok HTTP/2.0" 200 404\n10.0.0.3 "POST /api/v2/none HTTP/1.1" 404 0\nedge1 10.0.0.1 "GET /404 HTTP/1.1" 200 88\nedge2 fra 10.0.0.4 "GET /img/logo@2x.png HTTP/2.0" 404 153'},
     "awk -F'\"' '$3 ~ /^ 404 /{split($2,r,\" \");print r[2]}' nginx.log",
     lines(["/missing.css", "/api/v2/none", "/img/logo@2x.png"]),
     "grep 404 nginx.log | awk '{print $4}'",
     "grep -E '\" 404 ' nginx.log | sed -E 's/^[^\"]*\"[A-Z]+ ([^ ]+) .*/\\1/'")

# 73 line with the largest key=value number
TIMING = ["GET /a duration_ms=120 status=200", "POST /b status=201 duration_ms=95 retries=900", "GET /c cache=miss duration_ms=1310 status=200",
          "GET /d duration_ms=870 status=504", "DELETE /e status=204 queue_ms=5000 duration_ms=14"]
case("log", "find the slowest request in timing.log, i.e. print the line with the largest duration_ms= value",
     {"timing.log": "\n".join(TIMING)},
     "sed -E 's/.*duration_ms=([0-9]+).*/\\1 &/' timing.log | sort -n | tail -n 1 | cut -d' ' -f2-",
     lines([TIMING[2]]),
     "sort -t= -k2,2n timing.log | tail -n 1",
     "awk '{for(i=1;i<=NF;i++)if($i~/^duration_ms=/){split($i,a,\"=\");if(a[2]+0>m){m=a[2]+0;l=$0}}}END{print l}' timing.log")

# 74 text inside square brackets
case("log", "extract the timestamp inside the square brackets from every line of events.log",
     {"events.log": "worker-1 [2026-03-12 10:00:01] started\n[2026-03-12 10:00:05] scheduler tick\napi gw eu [2026-03-12 10:00:09] 200 OK\nworker-2 [2026-03-12 10:01:44] job 7 done"},
     "sed -E 's/.*\\[([^]]*)\\].*/\\1/' events.log",
     lines(["2026-03-12 10:00:01", "2026-03-12 10:00:05", "2026-03-12 10:00:09", "2026-03-12 10:01:44"]),
     "awk '{print $2, $3}' events.log",
     "grep -oE '\\[[^]]+\\]' events.log | tr -d '[]'")

# 75 layout stated in the request, so positions are right
case("log", "count ERROR lines per component in service.log. Each line is: timestamp, level, component, then the message",
     {"service.log": "2026-03-12T10:00:01 ERROR db connection timeout\n2026-03-12T10:00:02 WARN db ERROR budget at 80%\n2026-03-12T10:00:03 ERROR cache eviction failed\n2026-03-12T10:00:04 INFO api ok\n2026-03-12T10:00:05 ERROR db deadlock\n2026-03-12T10:00:06 INFO cache ERROR count reset\n2026-03-12T10:00:07 ERROR api upstream 502"},
     "awk '$2==\"ERROR\"{print $3}' service.log | sort | uniq -c",
     pairs({"db": 2, "cache": 1, "api": 1}),
     "grep ERROR service.log | awk '{print $3}' | sort | uniq -c",
     "awk '$2==\"ERROR\"{n[$3]++}END{for(k in n)print k, n[k]}' service.log")
