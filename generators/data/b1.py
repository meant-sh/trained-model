"""Cases 1 to 25: CSV and TSV columns, filters and aggregates."""

from common import *

ORDERS_ROWS = [
    ["order_id", "customer", "region", "amount", "date", "status"],
    [1001, "acme", "west", 250, "2025-01-14", "shipped"],
    [1002, "Westfield Co", "east", 1200, "2025-01-20", "shipped"],
    [1003, "globex", "west", 75, "2025-02-02", "cancelled"],
    [1004, "initech", "north", 430, "2025-02-11", "pending"],
    [1005, "acme", "east", 90, "2025-02-17", "shipped"],
    [1006, "umbrella", "west", 610, "2025-03-03", "shipped"],
    [1007, "acme-labs", "south", 300, "2025-03-09", "pending"],
    [1008, "globex", "north", 45, "2025-03-21", "shipped"],
    [1009, "acme", "west", 520, "2025-04-02", "shipped"],
    [1010, "initech", "south", 980, "2024-03-15", "shipped"],
    [1011, "acme", "south", 130, "2025-03-30", "cancelled"],
    [1012, "westworld", "east", 800, "2025-01-05", "pending"],
]
ORDERS = T(ORDERS_ROWS)

EMP_ROWS = [
    ["id", "name", "dept", "salary", "start"],
    [1, "Ada Lopez", "engineering", 120000, "2019-03-01"],
    [2, "Ben Cho", "sales", 70000, "2021-07-15"],
    [3, "Cara Diaz", "engineering", 100000, "2020-11-02"],
    [4, "Dev Patel", "support", 52000, "2022-01-10"],
    [5, "Eli Stone", "sales", 90000, "2018-05-23"],
    [6, "Fay Wong", "design", 85000, "2023-09-04"],
    [7, "Gus Hale", "support", 48000, "2024-02-19"],
    [8, "Hana Ito", "engineering", 110000, "2017-08-30"],
]

PRODUCTS = T([
    ["sku", "name", "price"],
    ["A-100", "desk lamp", 99],
    ["A-200", "standing desk", 1200],
    ["B-310", "office chair", 450],
    ["B-420", "cable clips", 15],
    ["C-005", "monitor arm", 870],
])

READINGS_ROWS = [
    ["time", "sensor", "temp"],
    ["06:00", "roof", -3.5],
    ["08:00", "roof", 8],
    ["10:00", "lab", 19.9],
    ["11:00", "lab", 20],
    ["12:00", "hall", 22.5],
    ["13:00", "lab", 25],
    ["14:00", "attic", 25.1],
    ["15:00", "attic", 31],
]
READINGS = T(READINGS_ROWS, "\t")

# 1
rows = [
    ["id", "name", "phone", "email"],
    [1, "Ana Ruiz", "555-0101", "ana@ruiz.example"],
    [2, "Bo Lindqvist", "555-0102", "bo@lindqvist.example"],
    [3, "Chen Wei", "555-0103", "chen@wei.example"],
    [4, "Dara O Neill", "555-0104", "dara@oneill.example"],
    [5, "Emeka Obi", "555-0105", "emeka@obi.example"],
]
case(
    "csv-columns", "changes", "easy",
    "pull just the name and email columns out of contacts.csv into emails.csv",
    [
        mk("contacts.csv", T(rows)),
        mk("contacts_old.csv", "id,name,phone,email\n9,Zed Old,555-0199,zed@old.example\n"),
        mk("emails.txt", "notes about the newsletter\n"),
        exp("out", T([[r[1], r[3]] for r in rows])),
        keep("contacts.csv", "contacts_old.csv", "emails.txt"),
    ],
    "cut -d, -f2,4 contacts.csv > emails.csv",
    [same("emails.csv", "out"), unchanged()],
    "cut -d, -f1,2 contacts.csv > emails.csv",
    "awk -F, -v OFS=, '{print $2,$4}' contacts.csv > emails.csv",
)

# 2
rows = [
    ["id", "name", "ssn", "dept", "ext"],
    [11, "Marta Vidal", "078-05-1120", "finance", 4410],
    [12, "Noor Haddad", "219-09-9999", "legal", 4388],
    [13, "Ola Berg", "457-55-5462", "finance", 4102],
    [14, "Pim de Vries", "123-45-6789", "ops", 4977],
]
case(
    "csv-columns", "changes", "easy",
    "Drop the ssn column from staff.csv and save everything else as staff_public.csv.",
    [
        mk("staff.csv", T(rows)),
        mk("staff_2023.csv", "id,name,ssn,dept,ext\n1,Old Timer,000-00-0000,ops,1\n"),
        exp("out", T([[r[0], r[1], r[3], r[4]] for r in rows])),
        keep("staff.csv", "staff_2023.csv"),
    ],
    "cut -d, -f1,2,4,5 staff.csv > staff_public.csv",
    [same("staff_public.csv", "out"), unchanged()],
    "cut -d, -f3 staff.csv > staff_public.csv",
    "awk -F, -v OFS=, '{print $1,$2,$4,$5}' staff.csv > staff_public.csv",
)

# 3
rows = [
    ["sku", "qty", "name"],
    ["HB-08", 240, "Hex bolt M8"],
    ["WS-10", 1200, "Washer 10mm"],
    ["TR-02", 18, "Threaded rod 1m"],
    ["NY-06", 75, "Nylon nut M6"],
]
case(
    "csv-columns", "changes", "medium",
    "inventory.tsv is sku, qty, name. i want name first, then sku, then qty -> inventory_by_name.tsv",
    [
        mk("inventory.tsv", T(rows, "\t")),
        mk("inventory.csv", T(rows)),
        exp("out", T([[r[2], r[0], r[1]] for r in rows], "\t")),
        keep("inventory.tsv", "inventory.csv"),
    ],
    r"""awk -F'\t' -v OFS='\t' '{print $3,$1,$2}' inventory.tsv > inventory_by_name.tsv""",
    [same("inventory_by_name.tsv", "out"), unchanged()],
    "cut -f3,1,2 inventory.tsv > inventory_by_name.tsv",
    "paste <(cut -f3 inventory.tsv) <(cut -f1,2 inventory.tsv) > inventory_by_name.tsv",
)

# 4
rows = [
    ["id", "title", "owner", "notes", "priority"],
    [301, "Login loop on Safari", "kim", "customer is upset", "high"],
    [302, "Export times out", "raj", "see thread 88", "medium"],
    [303, "Typo on pricing page", "kim", "", "low"],
    [304, "Webhook retries twice", "sol", "ask infra first", "high"],
]
case(
    "csv-columns", "changes", "medium",
    "Remove the notes column from tickets.csv. Change the file itself please.",
    [
        mk("tickets.csv", T(rows)),
        mk("tickets_archive.csv", "id,title,owner,notes,priority\n1,Old bug,kim,keep these notes,low\n"),
        exp("out", T([[r[0], r[1], r[2], r[4]] for r in rows])),
        keep("tickets_archive.csv"),
    ],
    "cut -d, -f1-3,5 tickets.csv > tickets.tmp && mv tickets.tmp tickets.csv",
    [same("tickets.csv", "out"), unchanged()],
    "cut -d, -f1-3,5 tickets.csv > tickets.csv",
    "awk -F, -v OFS=, '{print $1,$2,$3,$5}' tickets.csv > t.csv && mv t.csv tickets.csv",
)

# 5
CLIENTS = '''name,company,city,seats
"Okafor, Chidi","Brightline, Inc.",Austin,12
Lena Park,Solo Studio,Portland,1
"Meyer, Jonas","Meyer & Sons, GmbH",Berlin,40
Priya Shah,"Northwind Traders, LLC",Chicago,7
Tom Bell,Bellweather,Leeds,3
'''
case(
    "csv-quoted", "changes", "hard",
    "clients.csv has quoted fields with commas inside them. Write only the company names to companies.txt, one per line, without the header.",
    [
        mk("clients.csv", CLIENTS),
        mk("companies_old.txt", "Initech\n"),
        exp("out", "Brightline, Inc.\nSolo Studio\nMeyer & Sons, GmbH\nNorthwind Traders, LLC\nBellweather\n"),
        keep("clients.csv", "companies_old.txt"),
    ],
    "sqlite3 :memory: '.import --csv clients.csv c' 'select company from c' > companies.txt",
    [same("companies.txt", "out", strip_quotes=True), unchanged()],
    "tail -n +2 clients.csv | cut -d, -f2 > companies.txt",
    "sqlite3 :memory: -cmd '.mode csv' -cmd '.import clients.csv c' 'select company from c' > companies.txt",
)

# 6
case(
    "csv-filter", "reports", "easy",
    "which orders in orders.csv are from the west region?",
    [mk("orders.csv", ORDERS), mk("orders_2024.csv", "order_id,customer,region,amount,date,status\n900,acme,west,10,2024-06-01,shipped\n")],
    """awk -F, '$3=="west"' orders.csv""",
    [first_nums([1001, 1003, 1006, 1009])],
    "grep -i west orders.csv",
    "grep -E '^[^,]*,[^,]*,west,' orders.csv",
)

# 7
rows = [
    ["id", "rep", "item", "amount"],
    [1, "dana", "annual plan", 1500],
    [2, "lee", "add-on seats", 500],
    [3, "dana", "training day", 640],
    [4, "omar", "support pack", 75],
    [5, "lee", "annual plan", 2100],
    [6, "omar", "audit", 501],
    [7, "dana", "stickers", 9],
]
case(
    "csv-filter", "changes", "medium",
    "save the rows of sales.csv where amount is over 500 to big_sales.csv, keep the header line",
    [
        mk("sales.csv", T(rows)),
        mk("big_sales.csv", "stale export from last month\n"),
        mk("sales_q3.csv", "id,rep,item,amount\n1,dana,annual plan,9000\n"),
        exp("out", T([r for r in rows if r[0] == "id" or r[3] > 500])),
        keep("sales.csv", "sales_q3.csv"),
    ],
    "awk -F, 'NR==1 || $4>500' sales.csv > big_sales.csv",
    [same("big_sales.csv", "out"), unchanged()],
    "awk -F, 'NR==1 || $4>=500' sales.csv > big_sales.csv",
    "{ head -n 1 sales.csv; tail -n +2 sales.csv | awk -F, '$4+0>500'; } > big_sales.csv",
)

# 8
case(
    "csv-filter", "reports", "medium",
    "show me the rows in readings.tsv where temp is between 20 and 25, inclusive",
    [mk("readings.tsv", READINGS), mk("readings_old.tsv", "time\tsensor\ttemp\n09:00\tlab\t21\n")],
    r"""awk -F'\t' 'NR>1 && $3>=20 && $3<=25' readings.tsv""",
    [rows_eq(["11:00 lab 20", "12:00 hall 22.5", "13:00 lab 25"], drop=["time sensor temp"])],
    r"""awk -F'\t' 'NR>1 && $3>20 && $3<25' readings.tsv""",
    r"""tail -n +2 readings.tsv | awk -F'\t' '$3+0>=20 && $3+0<=25 {print}'""",
)

# 9
rows = [
    ["id", "guest", "note", "status"],
    [51, "Ines Costa", "late arrival", "confirmed"],
    [52, "Jon Reyes", "", "cancelled"],
    [53, "Kofi Mensah", "rebooked after cancelled flight", "confirmed"],
    [54, "Lia Novak", "asked twice", "cancelled"],
    [55, "Max Braun", "not cancelled yet, call back", "pending"],
    [56, "Nia Cole", "", "confirmed"],
]
case(
    "csv-filter", "changes", "medium",
    "delete all the cancelled bookings from bookings.csv",
    [
        mk("bookings.csv", T(rows)),
        mk("bookings.csv.bak", T(rows)),
        exp("out", T([r for r in rows if r[3] != "cancelled"])),
        keep("bookings.csv.bak"),
    ],
    "sed -i '' '/,cancelled$/d' bookings.csv",
    [same("bookings.csv", "out"), unchanged()],
    "sed -i '' '/cancelled/d' bookings.csv",
    """awk -F, '$4!="cancelled"' bookings.csv > bookings.tmp && mv bookings.tmp bookings.csv""",
)

# 10
rows = [
    ["email", "name", "plan", "joined"],
    ["prof.k@uni.example", "K Adeyemi", "free", "2025-01-03"],
    ["lin@shop.example", "Lin Yao", "pro", "2025-01-09"],
    ["promo-team@brand.example", "Brand Co", "enterprise", "2025-01-11"],
    ["sam@home.example", "Sam Probst", "pro", "2025-02-01"],
    ["tess@lab.example", "Tess Ward", "promo", "2025-02-14"],
    ["uma@home.example", "Uma Rao", "pro", "2025-02-20"],
    ["vik@shop.example", "Vik Shah", "free", "2025-03-02"],
    ["wes@pro-tools.example", "Wes Hunt", "free", "2025-03-05"],
    ["xi@lab.example", "Xi Chen", "pro", "2025-03-19"],
]
case(
    "csv-aggregate", "reports", "easy",
    "how many rows in signups.csv have plan = pro",
    [mk("signups.csv", T(rows))],
    """awk -F, '$3=="pro"{n++} END{print n}' signups.csv""",
    [num(4), maxlines(1)],
    "grep -c pro signups.csv",
    "cut -d, -f3 signups.csv | grep -cx pro",
)

# 11
rows = [
    ["id", "name", "joined"],
    ["M2024", "Agnes Holm", "2023-11-30"],
    ["M2031", "Bashir Amin", "2024-01-08"],
    ["M2077", "Colm Daly", "2024-12-31"],
    ["M2102", "Dita Kraus", "2025-01-01"],
    ["M2140", "Eun-ji Seo", "2024-06-17"],
    ["M2188", "Farid Zaman", "2022-04-20"],
]
case(
    "csv-filter", "reports", "medium",
    "list the names of people in members.csv who joined in 2024",
    [mk("members.csv", T(rows))],
    "awk -F, '$3 ~ /^2024-/ {print $2}' members.csv",
    [set_eq(["Bashir Amin", "Colm Daly", "Eun-ji Seo"])],
    "grep 2024 members.csv | cut -d, -f2",
    "grep -E ',2024-[0-9]{2}-[0-9]{2}$' members.csv | cut -d, -f2",
)

# 12
LISTINGS = '''id,address,price,beds
1,"12 Oak St, Springfield",285000,3
2,"7 Hill Rd, Unit 4, Dover",310000,2
3,45 Elm Ave,150000,1
4,"900 Lake Dr, Salem",299999,4
5,"3 Pine Ct, Troy",300000,3
6,88 Main St,95000,2
'''
case(
    "csv-quoted", "changes", "hard",
    "From listings.csv (addresses are quoted and contain commas) keep only the homes priced under 300000 and write them to cheap.csv with the header.",
    [
        mk("listings.csv", LISTINGS),
        mk("cheap_notes.txt", "call the agent about Elm Ave\n"),
        exp("out", "".join(l + "\n" for i, l in enumerate(LISTINGS.splitlines()) if i in (0, 1, 3, 4, 6))),
        keep("listings.csv", "cheap_notes.txt"),
    ],
    "sqlite3 -csv -header :memory: '.import --csv listings.csv l' 'select * from l where price+0 < 300000' > cheap.csv",
    [csv_same("cheap.csv", "out"), unchanged()],
    "awk -F, 'NR==1 || $3<300000' listings.csv > cheap.csv",
    "sqlite3 :memory: '.import --csv listings.csv l' '.mode csv' '.headers on' 'select * from l where cast(price as integer) < 300000' > cheap.csv",
)

# 13
case(
    "csv-aggregate", "reports", "easy",
    "sum of the amount colum in expenses.csv",
    [mk("expenses.csv", "date,category,amount,note\n2025-03-01,food,12.50,lunch\n2025-03-02,travel,40,train\n2025-03-02,food,7.25,coffee x2\n2025-03-04,tools,120,keyboard\n2025-03-05,food,33.75,team dinner\n")],
    "awk -F, 'NR>1{s+=$3} END{print s}' expenses.csv",
    [num(213.5), maxlines(1)],
    "awk -F, '{s+=$4} END{print s}' expenses.csv",
    "tail -n +2 expenses.csv | cut -d, -f3 | paste -sd+ - | bc",
)

# 14
case(
    "csv-aggregate", "reports", "easy",
    "what's the average score in scores.tsv?",
    [mk("scores.tsv", "name\tscore\nimani\t88\njorge\t92\nkatya\t75\nluca\t60\nmei\t95\n")],
    r"""awk -F'\t' 'NR>1{s+=$2; n++} END{print s/n}' scores.tsv""",
    [num(82), maxlines(1)],
    r"""awk -F'\t' '{s+=$2} END{print s/NR}' scores.tsv""",
    r"""tail -n +2 scores.tsv | awk -F'\t' '{s+=$2} END{print s/NR}'""",
)

# 15
case(
    "csv-aggregate", "reports", "easy",
    "highest price in products.csv?",
    [mk("products.csv", PRODUCTS)],
    "awk -F, 'NR>1 && $3>m{m=$3} END{print m}' products.csv",
    [num(1200), maxlines(1)],
    "cut -d, -f3 products.csv | sort | tail -n 1",
    "tail -n +2 products.csv | cut -d, -f3 | sort -n | tail -n 1",
)

# 16
case(
    "csv-aggregate", "reports", "medium",
    "Which product is the cheapest one in pricelist.csv?",
    [mk("pricelist.csv", PRODUCTS)],
    "tail -n +2 pricelist.csv | sort -t, -k3,3n | head -n 1 | cut -d, -f2",
    [has("cable clips"), hasnt("standing desk"), maxlines(1)],
    "tail -n +2 pricelist.csv | sort -t, -k3 | head -n 1 | cut -d, -f2",
    """awk -F, 'NR==2 || (NR>2 && $3<m){m=$3; n=$2} END{print n}' pricelist.csv""",
)

# 17
totals = {}
for r in ORDERS_ROWS[1:]:
    totals[r[2]] = totals.get(r[2], 0) + r[3]
case(
    "csv-group", "reports", "medium",
    "total amount per region in orders.csv",
    [mk("orders.csv", ORDERS)],
    "awk -F, 'NR>1{t[$3]+=$4} END{for(r in t) print r, t[r]}' orders.csv",
    [pair(k, v) for k, v in totals.items()] + [maxlines(6)],
    "tail -n +2 orders.csv | cut -d, -f3 | sort | uniq -c",
    "sqlite3 :memory: '.import --csv orders.csv o' 'select region, sum(amount) from o group by region'",
)

# 18
case(
    "csv-group", "reports", "medium",
    "Count how many orders there are for each status in orders.csv",
    [mk("orders.csv", ORDERS)],
    "tail -n +2 orders.csv | cut -d, -f6 | sort | uniq -c",
    [pair("shipped", 7), pair("cancelled", 2), pair("pending", 3), maxlines(5)],
    "grep -c shipped orders.csv",
    "awk -F, 'NR>1{c[$6]++} END{for(s in c) print s, c[s]}' orders.csv",
)

# 19
case(
    "csv-aggregate", "reports", "easy",
    "how many different countrys are in visitors.csv",
    [mk("visitors.csv", "ip,page,country\n10.0.0.1,/,de\n10.0.0.2,/pricing,fr\n10.0.0.3,/,de\n10.0.0.4,/docs,jp\n10.0.0.5,/,br\n10.0.0.6,/pricing,fr\n10.0.0.7,/,de\n10.0.0.8,/docs,jp\n10.0.0.9,/,br\n")],
    "tail -n +2 visitors.csv | cut -d, -f3 | sort -u | wc -l",
    [num(4), maxlines(1)],
    "cut -d, -f3 visitors.csv | sort -u | wc -l",
    "awk -F, 'NR>1 && !s[$3]++{n++} END{print n}' visitors.csv",
)

# 20
case(
    "csv-aggregate", "reports", "medium",
    "what departments are there in employees.tsv? alphabetical, each one once",
    [mk("employees.tsv", T(EMP_ROWS, "\t"))],
    "tail -n +2 employees.tsv | cut -f3 | sort -u",
    [seq_eq(["design", "engineering", "sales", "support"])],
    "cut -f3 employees.tsv | sort -u",
    r"""awk -F'\t' 'NR>1{print $3}' employees.tsv | sort | uniq""",
)

# 21
case(
    "csv-group", "reports", "hard",
    "average salary for each dept in employees.tsv",
    [mk("employees.tsv", T(EMP_ROWS, "\t"))],
    r"""awk -F'\t' 'NR>1{s[$3]+=$4; n[$3]++} END{for(d in s) print d, s[d]/n[d]}' employees.tsv""",
    [pair("engineering", 110000), pair("sales", 80000), pair("support", 50000), pair("design", 85000), maxlines(6)],
    r"""awk -F'\t' 'NR>1{s[$3]+=$4} END{for(d in s) print d, s[d]}' employees.tsv""",
    "sqlite3 :memory: '.mode tabs' '.import employees.tsv e' 'select dept, avg(salary) from e group by dept'",
)

# 22
case(
    "csv-group", "reports", "hard",
    "who's our biggest customer by total spend in orders.csv?",
    [mk("orders.csv", ORDERS)],
    "awk -F, 'NR>1{t[$2]+=$4} END{for(c in t) print t[c], c}' orders.csv | sort -nr | head -n 1",
    [has("initech"), hasnt("Westfield"), maxlines(1)],
    "sort -t, -k4,4nr orders.csv | head -n 1",
    "sqlite3 :memory: '.import --csv orders.csv o' 'select customer from o group by customer order by sum(amount) desc limit 1'",
)

# 23
case(
    "csv-aggregate", "reports", "medium",
    "lowest and highest temp in readings.tsv pls",
    [mk("readings.tsv", READINGS)],
    r"""awk -F'\t' 'NR==2{min=max=$3} NR>1{if($3<min) min=$3; if($3>max) max=$3} END{print min, max}' readings.tsv""",
    ["out | grep -Eq -- '(^|[^0-9.])-3\\.50*($|[^0-9])' || exit 1", num(31), maxlines(2)],
    "cut -f3 readings.tsv | sort | sed -n '1p;$p'",
    "tail -n +2 readings.tsv | cut -f3 | sort -n | sed -n '1p;$p'",
)

# 24
INVOICES = '''invoice,client,amount,terms
INV-01,"Hart, Lee & Co",1200,"net 30, 2% 10"
INV-02,Plainfield,350,net 15
INV-03,"Ng, Wu, and Tan LLP",2750,"net 60, 1.5% 10"
INV-04,"Osei, K.",90,net 15
'''
case(
    "csv-quoted", "reports", "hard",
    "Sum the amount column of invoices.csv. Careful, some client names are quoted and have commas in them.",
    [mk("invoices.csv", INVOICES)],
    "sqlite3 :memory: '.import --csv invoices.csv i' 'select sum(amount) from i'",
    [num(4390), maxlines(1)],
    "awk -F, 'NR>1{s+=$3} END{print s}' invoices.csv",
    "sqlite3 :memory: -cmd '.mode csv' -cmd '.import invoices.csv i' 'select total(amount) from i'",
)

# 25
rows = [["email", "since"]] + [[f"reader{i:02d}@mail.example", f"2025-02-{i:02d}"] for i in range(1, 15)]
case(
    "csv-aggregate", "reports", "easy",
    "How many records are in subscribers.csv, not counting the header?",
    [mk("subscribers.csv", T(rows)), mk("subscribers_unsub.csv", "email,since\nx@mail.example,2024-01-01\n")],
    "tail -n +2 subscribers.csv | wc -l",
    [num(14), maxlines(1)],
    "wc -l subscribers.csv",
    "awk 'END{print NR-1}' subscribers.csv",
)
