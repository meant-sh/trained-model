"""Cases 51 to 75: headers, row numbers, splitting, column edits, JSON reads and edits."""

import json

from common import *


def J(value, compact=False):
    """Serialize a value as JSON text ending in a newline."""
    if compact:
        return json.dumps(value, separators=(",", ":")) + "\n"
    return json.dumps(value, indent=2) + "\n"


# 51
TASKS = [["task", "owner"], ["write release notes", "gwen"], ["rotate api keys", "hugo"], ["update the changelog", "ines"], ["tag v2.1", "hugo"]]
case(
    "csv-header", "changes", "medium",
    "Number the rows of tasks.csv: add a new first column called n (1 for the first data row, 2 for the next...) and write it to tasks_numbered.csv",
    [
        mk("tasks.csv", T(TASKS)),
        exp("out", T([["n"] + TASKS[0]] + [[i] + r for i, r in enumerate(TASKS[1:], 1)])),
        keep("tasks.csv"),
    ],
    """awk -v OFS=, 'NR==1{print "n", $0; next} {print NR-1, $0}' tasks.csv > tasks_numbered.csv""",
    [same("tasks_numbered.csv", "out"), unchanged()],
    "nl -s, tasks.csv > tasks_numbered.csv",
    """{ echo "n,$(head -n 1 tasks.csv)"; tail -n +2 tasks.csv | awk '{print NR "," $0}'; } > tasks_numbered.csv""",
)

# 52
UP = [["sku", "qty"], ["K-11", 4], ["K-12", 0], ["K-19", 31]]
case(
    "csv-header", "changes", "easy",
    "upload.csv should not have the header line anymore, please remove it",
    [
        mk("upload.csv", T(UP)),
        mk("upload_template.csv", "sku,qty\n"),
        exp("out", T(UP[1:])),
        keep("upload_template.csv"),
    ],
    "sed -i '' '1d' upload.csv",
    [same("upload.csv", "out"), unchanged()],
    "tail -n +2 upload.csv > upload.csv",
    "tail -n +2 upload.csv > upload.tmp && mv upload.tmp upload.csv",
)

# 53
SHIP = [
    ["id", "carrier", "region", "weight"],
    ["s1", "dhl", "west", 12], ["s2", "ups", "east", 3], ["s3", "dhl", "north", 40],
    ["s4", "fedex", "west", 7], ["s5", "ups", "south", 19], ["s6", "dhl", "east", 22], ["s7", "fedex", "west", 1],
]
regions = ["west", "east", "north", "south"]
case(
    "csv-split", "changes", "hard",
    "split shipments.csv into one file per region (west.csv, east.csv and so on). each file should start with the header row",
    [mk("shipments.csv", T(SHIP)), mk("regions.txt", "west\neast\nnorth\nsouth\ncentral\n")]
    + [exp(r, T([SHIP[0]] + [x for x in SHIP[1:] if x[2] == r])) for r in regions]
    + [keep("shipments.csv", "regions.txt")],
    """awk -F, 'NR==1{h=$0; next} {f=$3 ".csv"; if(!(f in seen)){print h > f; seen[f]} print > f}' shipments.csv""",
    [same(r + ".csv", r) for r in regions] + ["[ ! -e central.csv ] || exit 1", unchanged()],
    """awk -F, 'NR>1{print > ($3 ".csv")}' shipments.csv""",
    """for r in $(tail -n +2 shipments.csv | cut -d, -f3 | sort -u); do { head -n 1 shipments.csv; awk -F, -v r="$r" '$3==r' shipments.csv; } > "$r.csv"; done""",
)

# 54
TX = [["Corner Cafe", "card", "4.50"], ["Rent March", "transfer", "950.00"], ["City Parking", "card", "12.00"], ["Flea market", "cash", "20.00"], ["Gym Plus", "transfer", "35.00"], ["Ice cream", "cash", "3.20"]]
types = ["card", "transfer", "cash"]
case(
    "csv-split", "changes", "medium",
    "transactions.tsv is payee, type, amount separated by tabs, no header. Split it by type into by_type/card.tsv, by_type/cash.tsv etc.",
    [mk("transactions.tsv", T(TX, "\t")), mk("by_type/README", "one file per payment type\n")]
    + [exp(t, T([x for x in TX if x[1] == t], "\t")) for t in types]
    + [keep("transactions.tsv", "by_type/README")],
    r"""awk -F'\t' '{print > ("by_type/" $2 ".tsv")}' transactions.tsv""",
    [same(f"by_type/{t}.tsv", t) for t in types] + [unchanged()],
    """awk '{print > ("by_type/" $2 ".tsv")}' transactions.tsv""",
    r"""for t in $(cut -f2 transactions.tsv | sort -u); do awk -F'\t' -v t="$t" '$2==t' transactions.tsv > "by_type/$t.tsv"; done""",
)

# 55
AIR = [["name", "city", "country"], ["Schiphol", "Amsterdam", "nl"], ["Haneda", "Tokyo", "jp"], ["O'Hare", "Chicago", "us"], ["Jorge Chavez", "Lima", "pe"]]
case(
    "csv-edit", "changes", "medium",
    "make the country column (the 3rd one) of airports.csv uppercase, in place. the header and the other columns should stay as they are",
    [
        mk("airports.csv", T(AIR)),
        mk("airports_eu.csv", "name,city,country\nOrly,Paris,fr\n"),
        exp("out", T([AIR[0]] + [[r[0], r[1], r[2].upper()] for r in AIR[1:]])),
        keep("airports_eu.csv"),
    ],
    "awk -F, -v OFS=, 'NR>1{$3=toupper($3)} 1' airports.csv > airports.tmp && mv airports.tmp airports.csv",
    [same("airports.csv", "out"), unchanged()],
    "tr a-z A-Z < airports.csv > airports.tmp && mv airports.tmp airports.csv",
    """awk -F, 'NR==1{print; next} {print $1 "," $2 "," toupper($3)}' airports.csv > a.tmp && mv a.tmp airports.csv""",
)

# 56
GR = [["student", "assignment", "score", "status"], ["nora", "pending review essay", 0, "pending"], ["omar", "lab 3", 91, "graded"], ["pita", "lab 3", 0, "pending"], ["quin", "pending review essay", 78, "graded"]]
case(
    "csv-edit", "changes", "medium",
    "In grades.csv set status to done wherever it is pending. Only the status column (the last one), the assignment titles also contain that word.",
    [
        mk("grades.csv", T(GR)),
        mk("grades_2024.csv", "student,assignment,score,status\nrex,lab 1,0,pending\n"),
        exp("out", T([[r[0], r[1], r[2], "done" if r[3] == "pending" else r[3]] for r in GR])),
        keep("grades_2024.csv"),
    ],
    """awk -F, -v OFS=, '$4=="pending"{$4="done"} 1' grades.csv > grades.tmp && mv grades.tmp grades.csv""",
    [same("grades.csv", "out"), unchanged()],
    "sed -i '' 's/pending/done/g' grades.csv",
    "sed -i '' 's/,pending$/,done/' grades.csv",
)

# 57
CART = [["item", "qty", "price"], ["notebook", 3, 4], ["pen set", 2, 12], ["backpack", 1, 59], ["stickers", 10, 2]]
case(
    "csv-edit", "changes", "hard",
    "add a 4th column named total to cart.csv with qty times price for every row. update the file itself",
    [
        mk("cart.csv", T(CART)),
        mk("cart_saved.csv", "item,qty,price\nlamp,1,30\n"),
        exp("out", T([CART[0] + ["total"]] + [r + [r[1] * r[2]] for r in CART[1:]])),
        keep("cart_saved.csv"),
    ],
    """awk -F, -v OFS=, 'NR==1{print $0, "total"; next} {print $0, $2*$3}' cart.csv > cart.tmp && mv cart.tmp cart.csv""",
    [same("cart.csv", "out"), unchanged()],
    """awk -F, -v OFS=, 'NR==1{print $0, "total"; next} {print $0, $2+$3}' cart.csv > cart.tmp && mv cart.tmp cart.csv""",
    """awk -F, 'NR==1{print $0 ",total"} NR>1{print $0 "," $2*$3}' cart.csv > c.tmp && mv c.tmp cart.csv""",
)

# 58
BIG = [["row", "value"]] + [[i, i * 37 % 101] for i in range(1, 31)]
case(
    "csv-filter", "changes", "easy",
    "copy the header and the first 10 data rows of big.csv into sample.csv",
    [
        mk("big.csv", T(BIG)),
        mk("sample.csv", "row,value\n999,999\n"),
        exp("out", T(BIG[:11])),
        keep("big.csv"),
    ],
    "head -n 11 big.csv > sample.csv",
    [same("sample.csv", "out"), unchanged()],
    "head -n 10 big.csv > sample.csv",
    "sed -n '1,11p' big.csv > sample.csv",
)

# 59
COLS = ["id", "created_at", "email", "plan", "seats", "mrr", "churned_at"]
case(
    "csv-header", "reports", "easy",
    "what are the column names in wide.csv? one per line",
    [mk("wide.csv", ",".join(COLS) + "\n1,2025-01-01,a@b.example,pro,5,250,\n2,2025-01-04,c@d.example,free,1,0,2025-02-01\n")],
    r"""head -n 1 wide.csv | tr ',' '\n'""",
    [seq_eq(COLS)],
    "head -n 1 wide.csv",
    "awk -F, 'NR==1{for(i=1;i<=NF;i++) print $i}' wide.csv",
)

# 60
case(
    "csv-edit", "changes", "medium",
    "messy.csv has spaces before and after the commas. Strip those, but leave the spaces inside the values alone. Edit in place.",
    [
        mk("messy.csv", "name , city,  country\nAna Maria ,Sao Paulo , Brazil\nJan de Wit,  The Hague,Netherlands\nLi Na , Xi an ,China\n"),
        mk("messy_notes.txt", "a , b\n"),
        exp("out", "name,city,country\nAna Maria,Sao Paulo,Brazil\nJan de Wit,The Hague,Netherlands\nLi Na,Xi an,China\n"),
        keep("messy_notes.txt"),
    ],
    "sed -i '' -E 's/ *, */,/g' messy.csv",
    [same("messy.csv", "out"), unchanged()],
    "tr -d ' ' < messy.csv > messy.tmp && mv messy.tmp messy.csv",
    "awk -F' *, *' -v OFS=, '{$1=$1} 1' messy.csv > m.tmp && mv m.tmp messy.csv",
)

# 61
PKG = {
    "name": "relay-client", "version": "2.14.3", "private": True,
    "scripts": {"build": "tsc -p .", "version": "node scripts/bump.js", "test": "vitest run"},
    "dependencies": {"undici": "^6.19.2", "zod": "^3.23.8", "pino": "^9.2.0"},
    "devDependencies": {"typescript": "^5.5.3", "vitest": "^2.0.2"},
}
case(
    "json-read", "reports", "easy",
    "what version is in package.json",
    [mk("package.json", J(PKG)), mk("package-lock.json", J({"name": "relay-client", "version": "2.14.2", "lockfileVersion": 3}))],
    "jq -r .version package.json",
    [num("2.14.3") if False else "out | grep -Eq '(^|[^0-9.])2\\.14\\.3($|[^0-9.])' || exit 1", maxlines(1)],
    "grep version package.json",
    "plutil -extract version raw -o - package.json",
)

# 62
CONF = {"timeout": 10, "server": {"host": "0.0.0.0", "port": 8080, "timeout": 30}, "database": {"host": "db.internal", "port": 5432, "name": "relay"},
        "cache": {"host": "cache.internal", "port": 6379}, "client": {"timeout": 5}}
case(
    "json-read", "reports", "easy",
    "Which port does the database use according to config.json?",
    [mk("config.json", J(CONF))],
    "jq .database.port config.json",
    [num(5432), maxlines(1)],
    "jq .server.port config.json",
    "plutil -extract database.port raw -o - config.json",
)

# 63
SET = {"theme": "dark", "editor": {"tabSize": 2, "wrap": True}, "recent": ["a.txt", "b.txt"], "telemetry": False, "proxy": {"host": "", "port": 0}}
case(
    "json-read", "reports", "easy",
    "list the top level keys of settings.json",
    [mk("settings.json", J(SET))],
    "jq -r 'keys[]' settings.json",
    ["diff <(out | tr -d '[]\" ' | tr ',' '\\n' | grep -v '^$' | LC_ALL=C sort) <(printf '%s\\n' editor proxy recent telemetry theme) >/dev/null || exit 1"],
    """grep -oE '"[A-Za-z]+":' settings.json | tr -d '":'""",
    "jq -c keys settings.json",
)

# 64
USERS = [
    {"name": "Mira Okonkwo", "email": "mira@corp.example", "role": "admin", "active": True},
    {"name": "Noel Fraser", "email": "noel@corp.example", "role": "editor", "active": True},
    {"name": "Odile Petit", "email": "odile@corp.example", "role": "viewer", "active": False},
    {"name": "Pavel Novak", "email": "pavel@corp.example", "role": "admin", "active": False},
    {"name": "Quy Tran", "email": "quy@corp.example", "role": "editor", "active": True},
]
case(
    "json-filter", "reports", "medium",
    "names of the users in users.json whose role is admin",
    [mk("users.json", J(USERS))],
    """jq -r '.[] | select(.role=="admin") | .name' users.json""",
    [set_eq(["Mira Okonkwo", "Pavel Novak"])],
    "jq -r '.[].name' users.json",
    """jq 'map(select(.role == "admin"))[].name' users.json""",
)

# 65
TODOS = [
    {"id": 1, "title": "renew passport", "done": False, "urgent": True},
    {"id": 2, "title": "book dentist", "done": True, "urgent": False},
    {"id": 3, "title": "fix bike", "done": False, "urgent": False},
    {"id": 4, "title": "call landlord", "done": False, "urgent": True},
    {"id": 5, "title": "water plants", "done": True, "urgent": False},
    {"id": 6, "title": "file taxes", "done": False, "urgent": False},
    {"id": 7, "title": "back up laptop", "done": True, "urgent": False},
]
case(
    "json-count", "reports", "easy",
    "todos.json contains how many items in the array?",
    [mk("todos.json", J(TODOS))],
    "jq length todos.json",
    [num(7), maxlines(1)],
    "wc -l < todos.json",
    "jq -r '.[].id' todos.json | wc -l",
)

# 66
case(
    "json-count", "reports", "medium",
    "how many todos in todos.json are not done yet",
    [mk("todos.json", J(TODOS, compact=True))],
    "jq '[.[] | select(.done == false)] | length' todos.json",
    [num(4), maxlines(1)],
    "grep -o false todos.json | wc -l",
    "jq 'map(select(.done | not)) | length' todos.json",
)

# 67
COMPACT = {"id": 77, "title": "Quarterly report", "tags": ["finance", "q1"], "author": {"name": "Rui Sato", "city": "New York"}, "draft": False}
case(
    "json-format", "changes", "easy",
    "compact.json is all on one line. write a nicely indented version to pretty.json",
    [
        mk("compact.json", J(COMPACT, compact=True)),
        exp("out", J(COMPACT)),
        keep("compact.json"),
    ],
    "jq . compact.json > pretty.json",
    [json_same("pretty.json", "out"), '[ "$(wc -l < pretty.json)" -gt 5 ] || exit 1', unchanged()],
    "cp compact.json pretty.json",
    "plutil -convert json -r -o pretty.json compact.json",
)

# 68
case(
    "json-format", "changes", "easy",
    "minify data.json into data.min.json",
    [
        mk("data.json", J(COMPACT)),
        mk("data.min.js", "console.log(1)\n"),
        exp("out", J(COMPACT)),
        keep("data.json", "data.min.js"),
    ],
    "jq -c . data.json > data.min.json",
    [json_same("data.min.json", "out"), '[ "$(wc -l < data.min.json)" -le 1 ] || exit 1', unchanged()],
    r"""tr -d ' \n' < data.json > data.min.json""",
    "jq --compact-output '.' < data.json > data.min.json",
)

# 69
APP = {"name": "relay", "debug": True, "port": 8080, "features": {"debug": True, "beta": False}}
APP2 = json.loads(json.dumps(APP)); APP2["debug"] = False
case(
    "json-edit", "changes", "medium",
    "set debug to false in app.json (the top level one, not the one under features)",
    [
        mk("app.json", J(APP)),
        mk("app.example.json", J(APP)),
        exp("out", J(APP2)),
        keep("app.example.json"),
    ],
    "jq '.debug = false' app.json > app.tmp && mv app.tmp app.json",
    [json_same("app.json", "out"), unchanged()],
    """sed -i '' 's/"debug": true/"debug": false/' app.json""",
    "plutil -replace debug -bool false app.json",
)

# 70
CONF2 = json.loads(json.dumps(CONF)); CONF2["server"]["timeout"] = 60
case(
    "json-edit", "changes", "medium",
    "In config.json change the timeout under server to 60. There are other timeout settings in that file, don't touch them.",
    [
        mk("config.json", J(CONF)),
        mk("config.prod.json", J(CONF)),
        exp("out", J(CONF2)),
        keep("config.prod.json"),
    ],
    "jq '.server.timeout = 60' config.json > config.tmp && mv config.tmp config.json",
    [json_same("config.json", "out"), unchanged()],
    "jq '.timeout = 60' config.json > config.tmp && mv config.tmp config.json",
    "plutil -replace server.timeout -integer 60 config.json",
)

# 71
DEP = {"service": "billing", "environments": ["dev", "prod"], "replicas": {"dev": 1, "prod": 4}}
DEP2 = json.loads(json.dumps(DEP)); DEP2["environments"].append("staging")
case(
    "json-edit", "changes", "medium",
    "add staging to the environments list in deploy.json",
    [
        mk("deploy.json", J(DEP)),
        mk("deploy.old.json", J(DEP)),
        exp("out", J(DEP2)),
        keep("deploy.old.json"),
    ],
    """jq '.environments += ["staging"]' deploy.json > deploy.tmp && mv deploy.tmp deploy.json""",
    [json_same("deploy.json", "out", ".environments |= sort"), unchanged()],
    """jq '.environments = ["staging"]' deploy.json > deploy.tmp && mv deploy.tmp deploy.json""",
    "plutil -insert environments -string staging -append deploy.json",
)

# 72
SECRET = {"endpoint": "https://api.relay.example/v2", "region": "eu-west-1", "retries": 3, "apiKey": "sk_live_51Hx0aQ2eZvKYlo2C"}
SECRET2 = {k: v for k, v in SECRET.items() if k != "apiKey"}
case(
    "json-edit", "changes", "medium",
    "take the apiKey field out of service.json, I am about to share that file",
    [
        mk("service.json", J(SECRET)),
        mk("service.local.json", J(SECRET)),
        exp("out", J(SECRET2)),
        keep("service.local.json"),
    ],
    "jq 'del(.apiKey)' service.json > service.tmp && mv service.tmp service.json",
    [json_same("service.json", "out"), "grep -q sk_live service.json && exit 1", unchanged()],
    "sed -i '' '/apiKey/d' service.json",
    "plutil -remove apiKey service.json",
)

# 73
DEF = {"server": {"host": "0.0.0.0", "port": 8080, "tls": {"enabled": False, "cert": "/etc/relay/cert.pem"}}, "logging": {"level": "info", "file": "app.log"}, "retries": 3}
OVR = {"server": {"port": 9090, "tls": {"enabled": True}}, "logging": {"level": "debug"}}
MRG = {"server": {"host": "0.0.0.0", "port": 9090, "tls": {"enabled": True, "cert": "/etc/relay/cert.pem"}}, "logging": {"level": "debug", "file": "app.log"}, "retries": 3}
case(
    "json-merge", "changes", "hard",
    "Merge overrides.json on top of defaults.json and write the result to merged.json. Values from overrides win, nested objects should be merged key by key and not replaced whole.",
    [
        mk("defaults.json", J(DEF)), mk("overrides.json", J(OVR)), mk("merged.json", "{}\n"),
        exp("out", J(MRG)),
        keep("defaults.json", "overrides.json"),
    ],
    "jq -s '.[0] * .[1]' defaults.json overrides.json > merged.json",
    [json_same("merged.json", "out"), unchanged()],
    "jq -s '.[0] + .[1]' defaults.json overrides.json > merged.json",
    "jq --slurpfile o overrides.json '. * $o[0]' defaults.json > merged.json",
)

# 74
P1 = [{"id": 1, "city": "Oslo"}, {"id": 2, "city": "Riga"}]
P2 = [{"id": 3, "city": "Bern"}, {"id": 4, "city": "Kyiv"}, {"id": 5, "city": "Rome"}]
case(
    "json-merge", "changes", "medium",
    "part1.json and part2.json each hold a json array. join them into a single array in all.json, part1 items first",
    [
        mk("part1.json", J(P1)), mk("part2.json", J(P2)), mk("part3.json", J([{"id": 6, "city": "Vigo"}])),
        exp("out", J(P1 + P2)),
        keep("part1.json", "part2.json", "part3.json"),
    ],
    "jq -s 'add' part1.json part2.json > all.json",
    [json_same("all.json", "out"), unchanged()],
    "cat part1.json part2.json > all.json",
    "jq -s '.[0] + .[1]' part1.json part2.json > all.json",
)

# 75
EV = [
    {"ts": "2025-03-01T09:00:00Z", "user": "ana", "action": "login", "ip": "10.0.0.1"},
    {"ts": "2025-03-01T09:05:12Z", "user": "ben", "action": "login", "ip": "10.0.0.2"},
    {"ts": "2025-03-01T09:07:40Z", "user": "ana", "action": "upload", "ip": "10.0.0.1"},
    {"ts": "2025-03-01T09:30:00Z", "user": "cy", "action": "login", "ip": "10.0.0.3"},
    {"ts": "2025-03-01T09:31:15Z", "user": "ben", "action": "logout", "ip": "10.0.0.2"},
    {"ts": "2025-03-01T10:02:09Z", "user": "ana", "action": "upload", "ip": "10.0.0.1"},
    {"ts": "2025-03-01T10:15:00Z", "user": "cy", "action": "delete", "ip": "10.0.0.3"},
    {"ts": "2025-03-01T10:20:44Z", "user": "ana", "action": "logout", "ip": "10.0.0.1"},
]
EVL = "".join(json.dumps(e) + "\n" for e in EV)
case(
    "jsonl", "changes", "hard",
    "Turn events.jsonl (one json object per line) into events.csv with the columns ts,user,action and a header line.",
    [
        mk("events.jsonl", EVL),
        exp("out", "ts,user,action\n" + "".join(f"{e['ts']},{e['user']},{e['action']}\n" for e in EV)),
        keep("events.jsonl"),
    ],
    "{ echo 'ts,user,action'; jq -r '[.ts, .user, .action] | @csv' events.jsonl; } > events.csv",
    [csv_same("events.csv", "out"), unchanged()],
    "jq -r '[.ts, .user, .action] | @csv' events.jsonl > events.csv",
    """{ echo ts,user,action; jq -r '[.ts, .user, .action] | join(",")' events.jsonl; } > events.csv""",
)
