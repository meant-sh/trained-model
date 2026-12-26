"""Cases 76 to 100: JSON lines, more JSON, property lists and SQLite."""

import json

from common import *
from b3 import J, EVL, USERS, PKG

# 76
LOG = [
    ("info", "service started"), ("error", "db connection refused"), ("info", "no error reported by upstream"),
    ("warn", "error budget at 80%"), ("error", "timeout talking to cache"), ("info", "retry succeeded"),
    ("error", "disk quota exceeded"), ("debug", "heartbeat"),
]
case(
    "jsonl", "reports", "medium",
    "how many lines in app.jsonl have level error",
    [mk("app.jsonl", "".join(json.dumps({"t": f"2025-04-02T08:{i:02d}:00Z", "level": l, "msg": m}) + "\n" for i, (l, m) in enumerate(LOG)))],
    """jq -c 'select(.level == "error")' app.jsonl | wc -l""",
    [num(3), maxlines(1)],
    "grep -c error app.jsonl",
    """jq -s 'map(select(.level == "error")) | length' app.jsonl""",
)

# 77
case(
    "jsonl", "reports", "medium",
    "which users show up in events.jsonl? each name once please",
    [mk("events.jsonl", EVL)],
    "jq -r .user events.jsonl | sort -u",
    [set_eq(["ana", "ben", "cy"])],
    "jq -r .user events.jsonl",
    "jq -s -r 'map(.user) | unique[]' events.jsonl",
)

# 78
CARTJ = {"currency": "EUR", "items": [{"name": "filter papers", "price": 4.5, "qty": 2}, {"name": "dripper", "price": 12, "qty": 1}, {"name": "beans 250g", "price": 3.25, "qty": 4}]}
case(
    "json-aggregate", "reports", "hard",
    "What does the cart in cart.json come to in total? Each item has a price and a qty.",
    [mk("cart.json", J(CARTJ))],
    "jq '[.items[] | .price * .qty] | add' cart.json",
    [num(34), maxlines(1)],
    "jq '[.items[].price] | add' cart.json",
    "jq '.items | map(.price * .qty) | add' cart.json",
)

# 79
case(
    "json-read", "reports", "medium",
    "print name and email for every entry of users.json, one user per line",
    [mk("users.json", J(USERS))],
    r"""jq -r '.[] | "\(.name)\t\(.email)"' users.json""",
    [f"out | grep -F -- {sq(u['name'])} | grep -Fq -- {sq(u['email'])} || exit 1" for u in USERS] + [maxlines(5)],
    "jq -r '.[].name' users.json",
    "jq -r '.[] | [.name, .email] | @csv' users.json",
)

# 80
REPOS = [{"name": "dotfiles", "stars": 12, "lang": "shell"}, {"name": "tinyhttp", "stars": 2301, "lang": "go"}, {"name": "zq", "stars": 980, "lang": "rust"}, {"name": "aardvark", "stars": 45, "lang": "c"}]
case(
    "json-aggregate", "reports", "medium",
    "which repo in repos.json has the most stars",
    [mk("repos.json", J(REPOS))],
    "jq -r 'max_by(.stars).name' repos.json",
    [has("tinyhttp"), hasnt("dotfiles"), hasnt("zq"), maxlines(1)],
    "jq -r 'sort_by(.stars) | first | .name' repos.json",
    "jq -r 'sort_by(.stars) | last | .name' repos.json",
)

# 81
case(
    "json-edit", "changes", "hard",
    "Drop the users that have active set to false from users.json, keep the rest exactly as they are. Save it to the same file.",
    [
        mk("users.json", J(USERS)),
        mk("users.backup.json", J(USERS)),
        exp("out", J([u for u in USERS if u["active"]])),
        keep("users.backup.json"),
    ],
    "jq 'map(select(.active))' users.json > users.tmp && mv users.tmp users.json",
    [json_same("users.json", "out"), unchanged()],
    "jq 'map(select(.active | not))' users.json > users.tmp && mv users.tmp users.json",
    "jq 'del(.[] | select(.active == false))' users.json > u.tmp && mv u.tmp users.json",
)

# 82
PPL = [["Wanjiru", 34], ["Xavier", 27], ["Yuki", 41]]
case(
    "json-convert", "changes", "hard",
    "people.csv has a header (name,age) and then rows. Make people.json from it: an array of objects with name and age keys.",
    [
        mk("people.csv", T([["name", "age"]] + PPL)),
        exp("out", J([{"name": n, "age": a} for n, a in PPL])),
        keep("people.csv"),
    ],
    """tail -n +2 people.csv | jq -R -n '[inputs | split(",") | {name: .[0], age: (.[1] | tonumber)}]' > people.json""",
    [json_same("people.json", "out", "map(.age |= tonumber)"), unchanged()],
    r"""jq -R -s 'split("\n") | map(split(","))' people.csv > people.json""",
    "sqlite3 -json :memory: '.import --csv people.csv p' 'select * from p' > people.json",
)

# 83
INFO = '''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>CFBundleIdentifier</key>
	<string>com.example.relay</string>
	<key>CFBundleShortVersionString</key>
	<string>1.4.2</string>
	<key>CFBundleVersion</key>
	<string>87</string>
	<key>LSMinimumSystemVersion</key>
	<string>13.0</string>
</dict>
</plist>
'''
case(
    "plist", "reports", "easy",
    "what's the CFBundleShortVersionString in Info.plist",
    [mk("Info.plist", INFO)],
    "plutil -extract CFBundleShortVersionString raw Info.plist",
    ["out | grep -Eq '(^|[^0-9.])1\\.4\\.2($|[^0-9.])' || exit 1", maxlines(1)],
    "plutil -extract CFBundleVersion raw Info.plist",
    "plutil -p Info.plist | grep CFBundleShortVersionString",
)

# 84
PREFS = '''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>theme</key>
	<string>solarized</string>
	<key>fontSize</key>
	<integer>14</integer>
	<key>autosave</key>
	<true/>
	<key>recentFiles</key>
	<array>
		<string>notes.md</string>
		<string>todo.txt</string>
	</array>
</dict>
</plist>
'''
case(
    "plist", "changes", "medium",
    "convert prefs.plist to json as prefs.json. keep the plist file as it is",
    [
        mk("prefs.plist", PREFS),
        exp("out", J({"theme": "solarized", "fontSize": 14, "autosave": True, "recentFiles": ["notes.md", "todo.txt"]})),
        keep("prefs.plist"),
    ],
    "plutil -convert json -o prefs.json prefs.plist",
    [json_same("prefs.json", "out"), unchanged()],
    "plutil -convert json prefs.plist",
    "plutil -convert json -r prefs.plist -o prefs.json",
)

# 85
case(
    "json-read", "reports", "medium",
    "Which packages are listed under dependencies in package.json? Just the names, not the dev ones.",
    [mk("package.json", J(PKG))],
    "jq -r '.dependencies | keys[]' package.json",
    [set_eq(["undici", "zod", "pino"])],
    "jq -r '.dependencies[]' package.json",
    "jq -r '.dependencies | to_entries[] | .key' package.json",
)

# 86
case(
    "jsonl", "reports", "hard",
    "count the events in events.jsonl per action",
    [mk("events.jsonl", EVL)],
    "jq -r .action events.jsonl | sort | uniq -c",
    [pair("login", 3), pair("upload", 2), pair("logout", 2), pair("delete", 1), maxlines(6)],
    "jq -r .user events.jsonl | sort | uniq -c",
    "jq -s 'group_by(.action) | map({(.[0].action): length}) | add' events.jsonl",
)

SHOP = '''sqlite3 shop.db <<'EOF_SQL'
create table customers (id integer primary key, name text, email text, city text);
create table products (id integer primary key, name text, price real);
create table orders (id integer primary key, customer_id integer, total real, status text, placed_on text);
insert into customers values
 (1,'Ana Ruiz','ana@ruiz.example','Madrid'),
 (2,'Ben Cho','ben@cho.example','Berlin'),
 (3,'Cara Diaz','cara@diaz.example','Berlin'),
 (4,'Dev Patel','dev@patel.example','Mumbai'),
 (5,'Eli Stone','eli@stone.example','Berlin'),
 (6,'Fay Wong','fay@wong.example','Bern');
insert into products values
 (1,'Kettle, 1.7L',39.5),(2,'Toaster',25),(3,'Espresso machine',349),(4,'Milk frother',18.75),(5,'Grinder',89);
insert into orders values
 (1040,1,64.5,'paid','2025-02-27'),
 (1041,2,349,'paid','2025-03-01'),
 (1042,2,25,'pending','2025-03-09'),
 (1043,3,107.75,'paid','2025-03-15'),
 (1044,5,18.75,'refunded','2025-03-31'),
 (1045,1,89,'paid','2025-04-01'),
 (1046,4,39.5,'pending','2025-03-20'),
 (1047,2,43.75,'paid','2024-03-11');
EOF_SQL
sqlite3 shop_test.db "create table fixtures (id integer primary key, label text); insert into fixtures values (1,'seed');"'''

# 87
case(
    "sqlite", "reports", "easy",
    "wich tables exist in shop.db",
    [SHOP],
    "sqlite3 shop.db .tables",
    ["diff <(out | tr -s ' \\t' '\\n\\n' | setcanon | LC_ALL=C sort) <(printf '%s\\n' customers orders products) >/dev/null || exit 1"],
    "sqlite3 shop_test.db .tables",
    """sqlite3 shop.db "select name from sqlite_master where type='table'" """.strip(),
)

# 88
case(
    "sqlite", "reports", "easy",
    "How many rows does the customers table in shop.db have?",
    [SHOP],
    "sqlite3 shop.db 'select count(*) from customers'",
    [num(6), maxlines(1)],
    "sqlite3 shop.db 'select count(*) from orders'",
    "sqlite3 shop.db 'select * from customers' | wc -l",
)

# 89
case(
    "sqlite", "reports", "medium",
    "emails of the customers in shop.db who live in Berlin",
    [SHOP],
    """sqlite3 shop.db "select email from customers where city = 'Berlin'" """.strip(),
    [set_eq(["ben@cho.example", "cara@diaz.example", "eli@stone.example"])],
    """sqlite3 shop.db "select email from customers where city like 'Ber%'" """.strip(),
    """sqlite3 shop.db 'select email from customers where city = "Berlin" order by email'""",
)

# 90
case(
    "sqlite", "reports", "medium",
    "in shop.db, add up the total column of the orders that have status paid",
    [SHOP],
    """sqlite3 shop.db "select sum(total) from orders where status = 'paid'" """.strip(),
    [num(654), maxlines(1)],
    "sqlite3 shop.db 'select sum(total) from orders'",
    """sqlite3 shop.db "select total from orders where status = 'paid'" | paste -sd+ - | bc""",
)

# 91
case(
    "sqlite", "changes", "medium",
    "export the products table from shop.db to products.csv, with a header row",
    [
        SHOP,
        mk("products_old.csv", "id,name,price\n9,Old kettle,5\n"),
        exp("out", 'id,name,price\n1,"Kettle, 1.7L",39.5\n2,Toaster,25.0\n3,Espresso machine,349.0\n4,Milk frother,18.75\n5,Grinder,89.0\n'),
        keep("shop.db", "shop_test.db", "products_old.csv"),
    ],
    "sqlite3 -csv -header shop.db 'select * from products' > products.csv",
    ["[ -s products.csv ] || exit 1", "diff <(csvdump products.csv | sed -E 's/\\.0($|\\|)/\\1/g') <(csvdump \"$E/out\" | sed -E 's/\\.0($|\\|)/\\1/g') >/dev/null || exit 1", unchanged()],
    "sqlite3 -csv shop.db 'select * from products' > products.csv",
    "sqlite3 shop.db '.headers on' '.mode csv' '.once products.csv' 'select * from products'",
)

# 92
APPDB = '''sqlite3 app.db <<'EOF_SQL'
create table users (id integer primary key, email text);
create table sessions (id integer primary key, user_id integer);
insert into users values (1,'ana@corp.example'),(2,'qa1@test.local'),(3,'contest@fun.example'),(4,'qa2@test.local'),(5,'tester@corp.example'),(6,'latest@test.local.example');
insert into sessions values (1,1),(2,3),(3,5);
EOF_SQL'''
case(
    "sqlite", "changes", "medium",
    "delete the users whose email ends with @test.local from the users table in app.db",
    [APPDB],
    """sqlite3 app.db "delete from users where email like '%@test.local'" """.strip(),
    ['[ "$(sqlite3 app.db \'select group_concat(id) from (select id from users order by id)\')" = "1,3,5,6" ] || exit 1',
     '[ "$(sqlite3 app.db \'select count(*) from sessions\')" = 3 ] || exit 1'],
    """sqlite3 app.db "delete from users where email like '%test%'" """.strip(),
    """echo "delete from users where substr(email, -11) = '@test.local';" | sqlite3 app.db""",
)

# 93
case(
    "sqlite", "changes", "medium",
    "mark order 1042 as shipped in shop.db",
    [
        SHOP,
        """mkdir -p "$HOME/.expected"\nsqlite3 shop.db "select id, customer_id, total, placed_on, case when id = 1042 then 'shipped' else status end from orders order by id" > "$HOME/.expected/orders"\nsqlite3 shop.db 'select * from customers; select * from products' > "$HOME/.expected/rest\"""",
        keep("shop_test.db"),
    ],
    """sqlite3 shop.db "update orders set status = 'shipped' where id = 1042" """.strip(),
    ['diff <(sqlite3 shop.db "select id, customer_id, total, placed_on, status from orders order by id") "$E/orders" >/dev/null || exit 1',
     "diff <(sqlite3 shop.db 'select * from customers; select * from products') \"$E/rest\" >/dev/null || exit 1", unchanged()],
    """sqlite3 shop.db "update orders set status = 'shipped'" """.strip(),
    """echo "UPDATE orders SET status='shipped' WHERE id=1042;" | sqlite3 shop.db""",
)

# 94
CRM = '''sqlite3 crm.db "create table contacts (id integer primary key, name text); insert into contacts values (1,'Existing One'),(2,'Existing Two');"'''
case(
    "sqlite", "changes", "hard",
    "load leads.csv into a new table called leads in crm.db. the first line of the csv is the column names",
    [
        CRM,
        mk("leads.csv", 'id,name,email\n1,Zora Banks,zora@lead.example\n2,"Okoro, Ada",ada@lead.example\n3,Milan Kovac,milan@lead.example\n4,Tess Arden,tess@lead.example\n'),
        keep("leads.csv"),
    ],
    "sqlite3 crm.db '.import --csv leads.csv leads'",
    ['[ "$(sqlite3 crm.db \'select name from leads where id = 2\' 2>/dev/null)" = "Okoro, Ada" ] || exit 1',
     '[ "$(sqlite3 crm.db \'select count(*) from leads\')" = 4 ] || exit 1',
     '[ "$(sqlite3 crm.db \'select group_concat(name) from contacts\')" = "Existing One,Existing Two" ] || exit 1', unchanged()],
    "sqlite3 crm.db '.import leads.csv leads'",
    "sqlite3 crm.db -cmd '.mode csv' '.import leads.csv leads'",
)

# 95
case(
    "sqlite", "reports", "hard",
    "For shop.db: how many orders has each customer placed? Show the customer's name with the count.",
    [SHOP],
    "sqlite3 shop.db 'select c.name, count(*) from customers c join orders o on o.customer_id = c.id group by c.id'",
    [pair("Ana Ruiz", 2), pair("Ben Cho", 3), pair("Cara Diaz", 1), pair("Dev Patel", 1), pair("Eli Stone", 1), maxlines(7)],
    "sqlite3 shop.db 'select customer_id, count(*) from orders group by customer_id'",
    "sqlite3 shop.db 'select name, (select count(*) from orders where customer_id = customers.id) from customers'",
)

# 96
case(
    "sqlite", "reports", "easy",
    "what columns does the orders table have in shop.db",
    [SHOP],
    "sqlite3 shop.db '.schema orders'",
    [f"out | grep -qw -- {c} || exit 1" for c in ("id", "customer_id", "total", "status", "placed_on")] + [hasnt("email"), hasnt("price")],
    "sqlite3 shop.db '.schema customers'",
    "sqlite3 shop.db 'pragma table_info(orders)'",
)

# 97
case(
    "sqlite", "changes", "hard",
    "From shop.db write the name and email of every customer who has at least one order to buyers.tsv: tab separated, no header, sorted by name, each customer once.",
    [
        SHOP,
        exp("out", "Ana Ruiz\tana@ruiz.example\nBen Cho\tben@cho.example\nCara Diaz\tcara@diaz.example\nDev Patel\tdev@patel.example\nEli Stone\teli@stone.example\n"),
        keep("shop.db", "shop_test.db"),
    ],
    r"""sqlite3 -separator $'\t' shop.db 'select name, email from customers where id in (select customer_id from orders) order by name' > buyers.tsv""",
    [same("buyers.tsv", "out", tsv_quotes=True), unchanged()],
    r"""sqlite3 -separator $'\t' shop.db 'select c.name, c.email from customers c join orders o on o.customer_id = c.id order by c.name' > buyers.tsv""",
    "sqlite3 -tabs shop.db 'select distinct c.name, c.email from customers c join orders o on o.customer_id = c.id order by c.name' > buyers.tsv",
)

# 98
case(
    "sqlite", "reports", "medium",
    "shop.db: the product with the most high price, what is its name",
    [SHOP],
    "sqlite3 shop.db 'select name from products order by price desc limit 1'",
    [has("Espresso machine"), maxlines(1)],
    "sqlite3 shop.db 'select name from products order by price limit 1'",
    "sqlite3 shop.db 'select name from products where price = (select max(price) from products)'",
)

# 99
case(
    "sqlite", "changes", "medium",
    "dump the whole shop.db database as sql statements into shop.sql",
    [SHOP, keep("shop.db", "shop_test.db")],
    "sqlite3 shop.db .dump > shop.sql",
    ["[ -s shop.sql ] || exit 1", 'sqlite3 "$HOME/.tmp/restore.db" < shop.sql >/dev/null 2>&1',
     '[ "$(sqlite3 "$HOME/.tmp/restore.db" \'select (select count(*) from customers) || "," || (select count(*) from products) || "," || (select sum(total) from orders)\' 2>/dev/null)" = "6,5,737.25" ] || exit 1',
     unchanged()],
    "sqlite3 shop.db .schema > shop.sql",
    "sqlite3 shop.db '.output shop.sql' '.dump'",
)

# 100
case(
    "sqlite", "reports", "medium",
    "how many orders were placed in march 2025? its in shop.db, orders table, placed_on column",
    [SHOP],
    """sqlite3 shop.db "select count(*) from orders where placed_on between '2025-03-01' and '2025-03-31'" """.strip(),
    [num(5), maxlines(1)],
    """sqlite3 shop.db "select count(*) from orders where placed_on like '%-03-%'" """.strip(),
    """sqlite3 shop.db "select count(*) from orders where strftime('%Y-%m', placed_on) = '2025-03'" """.strip(),
)
