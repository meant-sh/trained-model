"""Cases 26 to 50: sums with conditions, sorting, duplicates, joins, conversions."""

from common import *
from b1 import ORDERS, EMP_ROWS, PRODUCTS

# 26
case(
    "csv-aggregate", "reports", "hard",
    "what's the total amount of acme's orders between jan 1 and mar 31 2025 in orders.csv",
    [mk("orders.csv", ORDERS)],
    """awk -F, '$2=="acme" && $5>="2025-01-01" && $5<="2025-03-31"{s+=$4} END{print s}' orders.csv""",
    [num(470), maxlines(1)],
    "grep acme orders.csv | awk -F, '{s+=$4} END{print s}'",
    """sqlite3 :memory: '.import --csv orders.csv o' "select sum(amount) from o where customer='acme' and date between '2025-01-01' and '2025-03-31'" """.strip(),
)

# 27
UNITS = T([
    ["date", "product", "units"],
    ["2025-05-01", "gadget", 20], ["2025-05-01", "widget", 22], ["2025-05-02", "gizmo", 30],
    ["2025-05-02", "sprocket", 25], ["2025-05-03", "gadget", 20], ["2025-05-03", "doohickey", 12],
    ["2025-05-04", "sprocket", 23], ["2025-05-04", "widget", 18], ["2025-05-05", "gadget", 15],
])
case(
    "csv-group", "reports", "hard",
    "units.csv has one line per day and product. Which 3 products sold the most units overall? Best seller first.",
    [mk("units.csv", UNITS)],
    "awk -F, 'NR>1{u[$2]+=$3} END{for(p in u) print u[p], p}' units.csv | sort -nr | head -n 3",
    [words_seq(["widget", "gadget", "gizmo", "doohickey", "sprocket"], ["gadget", "sprocket", "widget"]), maxlines(3)],
    "sort -t, -k3,3nr units.csv | head -n 3",
    "sqlite3 :memory: '.import --csv units.csv u' 'select product, sum(units) from u group by product order by 2 desc limit 3'",
)

# 28
SCORES = [["name", "score"], ["ravi", 71], ["sofia", 9], ["tomas", 100], ["ulla", 86], ["vera", 54]]
ranked = [SCORES[0]] + sorted(SCORES[1:], key=lambda r: -r[1])
case(
    "csv-sort", "changes", "easy",
    "sort scores.csv by score, highest first, into ranked.csv. header stays on top",
    [
        mk("scores.csv", T(SCORES)),
        mk("scores_old.csv", "name,score\nzane,1\n"),
        exp("out", T(ranked)),
        keep("scores.csv", "scores_old.csv"),
    ],
    "{ head -n 1 scores.csv; tail -n +2 scores.csv | sort -t, -k2,2nr; } > ranked.csv",
    [same("ranked.csv", "out"), unchanged()],
    "sort -t, -k2,2nr scores.csv > ranked.csv",
    "(sed -n 1p scores.csv && sed 1d scores.csv | sort -t, -k2 -rn) > ranked.csv",
)

# 29
EVENTS = [
    ["id", "title", "date"],
    [7, "Board meeting", "2025-06-12"],
    [3, "Offsite", "2025-02-28"],
    [9, "Launch party", "2025-11-03"],
    [1, "Kickoff", "2024-12-09"],
    [5, "Audit", "2025-06-02"],
]
case(
    "csv-sort", "changes", "medium",
    "Sort events.csv by the date column, earliest first. Keep the header as the first line and save it back to the same file.",
    [
        mk("events.csv", T(EVENTS)),
        mk("events_draft.csv", "id,title,date\n2,Maybe picnic,2025-07-01\n"),
        exp("out", T([EVENTS[0]] + sorted(EVENTS[1:], key=lambda r: r[2]))),
        keep("events_draft.csv"),
    ],
    "{ head -n 1 events.csv; tail -n +2 events.csv | sort -t, -k3,3; } > events.tmp && mv events.tmp events.csv",
    [same("events.csv", "out"), unchanged()],
    "sort -t, -k3 -o events.csv events.csv",
    "(sed -n 1p events.csv; sed 1d events.csv | sort -t, -k3) > e.tmp && mv e.tmp events.csv",
)

# 30
PEOPLE = [["Anna Zeller", 35], ["Bo Young", 8], ["Cy Abbott", 102], ["Di Marsh", 41], ["Ed Quinn", 19]]
case(
    "csv-sort", "reports", "easy",
    "show people.tsv sorted by age, youngest first (name then tab then age, no header)",
    [mk("people.tsv", T(PEOPLE, "\t"))],
    r"""sort -t$'\t' -k2,2n people.tsv""",
    [rows_eq([f"{n} {a}" for n, a in sorted(PEOPLE, key=lambda r: r[1])], ordered=True)],
    "sort -k2 people.tsv",
    r"""awk -F'\t' '{print $2 "\t" $0}' people.tsv | sort -n | cut -f2-""",
)

# 31
PAY = [["id", "date", "amount"], ["p1", "03/15/2024", 40], ["p2", "11/02/2023", 75], ["p3", "01/09/2025", 20],
       ["p4", "12/25/2023", 60], ["p5", "03/02/2024", 15], ["p6", "07/30/2024", 90]]
key = lambda r: (r[1][6:], r[1][:2], r[1][3:5])
case(
    "csv-sort", "changes", "hard",
    "payments.csv has dates like 03/15/2024 (month/day/year) in the 2nd column. Sort it oldest first into payments_by_date.csv, header stays first.",
    [
        mk("payments.csv", T(PAY)),
        exp("out", T([PAY[0]] + sorted(PAY[1:], key=key))),
        keep("payments.csv"),
    ],
    "{ head -n 1 payments.csv; tail -n +2 payments.csv | sort -t, -k2.7,2.10n -k2.1,2.2n -k2.4,2.5n; } > payments_by_date.csv",
    [same("payments_by_date.csv", "out"), unchanged()],
    "{ head -n 1 payments.csv; tail -n +2 payments.csv | sort -t, -k2,2; } > payments_by_date.csv",
    """{ head -n 1 payments.csv; tail -n +2 payments.csv | awk -F'[,/]' '{print $4 $2 $3 "," $0}' | sort | cut -d, -f2-; } > payments_by_date.csv""",
)

# 32
case(
    "csv-sort", "reports", "hard",
    "print employees.csv ordered by dept a-z and inside each dept by salary from high to low",
    [mk("employees.csv", T(EMP_ROWS))],
    "tail -n +2 employees.csv | sort -t, -k3,3 -k4,4nr",
    [first_nums([6, 1, 8, 3, 5, 2, 4, 7], ordered=True)],
    "tail -n +2 employees.csv | sort -t, -k3,3 -k4,4n",
    "sqlite3 :memory: '.import --csv employees.csv e' 'select * from e order by dept, salary+0 desc'",
)

# 33
STOCK = [["bolts", "north", 5], ["nuts", "north", 40], ["rivets", "south", 120], ["anchors", "east", 9], ["clamps", "south", 33]]
case(
    "csv-sort", "changes", "medium",
    "stock.tsv: reorder the lines by the 3rd column (qty), biggest number first. overwrite the file, there is no header",
    [
        mk("stock.tsv", T(STOCK, "\t")),
        mk("stock_last_week.tsv", T(STOCK[:2], "\t")),
        exp("out", T(sorted(STOCK, key=lambda r: -r[2]), "\t")),
        keep("stock_last_week.tsv"),
    ],
    r"""sort -t$'\t' -k3,3nr -o stock.tsv stock.tsv""",
    [same("stock.tsv", "out"), unchanged()],
    r"""sort -t$'\t' -k3,3r -o stock.tsv stock.tsv""",
    r"""sort -t$'\t' -k3,3nr stock.tsv > stock.tmp && mv stock.tmp stock.tsv""",
)

# 34
CATALOG = PRODUCTS + "C-110,footrest,640\n"
names = ["desk lamp", "standing desk", "office chair", "cable clips", "monitor arm", "footrest"]
case(
    "csv-sort", "reports", "medium",
    "Show the 3 cheapest rows from catalog.csv, cheapest first.",
    [mk("catalog.csv", CATALOG)],
    "tail -n +2 catalog.csv | sort -t, -k3,3n | head -n 3",
    [words_seq(names, ["cable clips", "desk lamp", "office chair"])],
    "sort -t, -k3,3n catalog.csv | head -n 3",
    "sed 1d catalog.csv | sort -n -t, -k3 | sed 3q",
)

# 35
MAIL = ["email,name", "zoe@a.example,Zoe", "amir@b.example,Amir", "zoe@a.example,Zoe", "mila@c.example,Mila", "amir@b.example,Amir", "ben@d.example,Ben", "zoe@a.example,Zoe"]
seen, uniq = set(), []
for l in MAIL:
    if l not in seen:
        seen.add(l); uniq.append(l)
case(
    "csv-dedupe", "changes", "medium",
    "emails.csv has repeated lines, get rid of the repeats but dont change the order",
    [
        mk("emails.csv", "\n".join(MAIL) + "\n"),
        mk("emails_sent.csv", "email,name\nzoe@a.example,Zoe\nzoe@a.example,Zoe\n"),
        exp("out", "\n".join(uniq) + "\n"),
        keep("emails_sent.csv"),
    ],
    "awk '!seen[$0]++' emails.csv > emails.tmp && mv emails.tmp emails.csv",
    [same("emails.csv", "out"), unchanged()],
    "sort -u -o emails.csv emails.csv",
    "awk '!($0 in a){a[$0]; print}' emails.csv > x.tmp && mv x.tmp emails.csv",
)

# 36
TAGS = ["python", "zsh", "awk", "python", "sql", "awk", "zsh", "json", "python"]
case(
    "csv-dedupe", "changes", "easy",
    "tags.txt, every distinct line once and sorted, into unique_tags.txt",
    [
        mk("tags.txt", "\n".join(TAGS) + "\n"),
        mk("tags_ignore.txt", "perl\n"),
        exp("out", "\n".join(sorted(set(TAGS))) + "\n"),
        keep("tags.txt", "tags_ignore.txt"),
    ],
    "sort -u tags.txt > unique_tags.txt",
    [same("unique_tags.txt", "out"), unchanged()],
    "uniq tags.txt > unique_tags.txt",
    "sort tags.txt | uniq > unique_tags.txt",
)

# 37
CUST = [
    ["id", "email", "name", "updated"],
    [1, "kai@north.example", "Kai", "2025-01-02"],
    [2, "lou@south.example", "Lou", "2025-01-05"],
    [3, "kai@north.example", "Kai N.", "2025-02-11"],
    [4, "mo@east.example", "Mo", "2025-02-12"],
    [5, "lou@south.example", "Louise", "2025-03-01"],
    [6, "kai@north.example", "Kai", "2025-03-09"],
]
case(
    "csv-dedupe", "changes", "hard",
    "customers.csv has the same email on several rows. Keep only the first row for each email and write the result to customers_dedup.csv.",
    [
        mk("customers.csv", T(CUST)),
        exp("out", T([CUST[0], CUST[1], CUST[2], CUST[4]])),
        keep("customers.csv"),
    ],
    "awk -F, '!seen[$2]++' customers.csv > customers_dedup.csv",
    [same_sorted("customers_dedup.csv", "out"), unchanged()],
    "awk '!seen[$0]++' customers.csv > customers_dedup.csv",
    "awk -F, '!($2 in s){s[$2]; print}' customers.csv > customers_dedup.csv",
)

# 38
HOSTS = ["web01,10.0.0.5", "db01,10.0.0.9", "web02,10.0.0.6", "db01,10.0.0.9", "cache01,10.0.0.7", "web01,10.0.0.5", "web01,10.0.1.5"]
case(
    "csv-dedupe", "reports", "medium",
    "which lines appear more than once in hosts.csv?",
    [mk("hosts.csv", "\n".join(HOSTS) + "\n")],
    "sort hosts.csv | uniq -d",
    [set_eq(["web01,10.0.0.5", "db01,10.0.0.9"])],
    "uniq -d hosts.csv",
    "awk 'seen[$0]++ == 1' hosts.csv",
)

# 39
REF = [["user", "referrer"], ["u1", "newsletter"], ["u2", "bing"], ["u3", "newsletter"], ["u4", "friend"], ["u5", "bing"],
       ["u6", "newsletter"], ["u7", "podcast"], ["u8", "newsletter"], ["u9", "friend"]]
case(
    "csv-group", "reports", "medium",
    "Which referrer shows up most often in referrals.csv, and how many times?",
    [mk("referrals.csv", T(REF))],
    "tail -n +2 referrals.csv | cut -d, -f2 | sort | uniq -c | sort -nr | head -n 1",
    [pair("newsletter", 4), maxlines(1)],
    "tail -n +2 referrals.csv | cut -d, -f2 | sort | uniq -c | head -n 1",
    "awk -F, 'NR>1{c[$2]++} END{for(r in c) if(c[r]>m){m=c[r]; b=r} print b, m}' referrals.csv",
)

# 40
CUS = [["customer_id", "name"], ["c3", "Hollis Farm"], ["c1", "Amber Bakery"], ["c2", "Dune Cycles"]]
PUR = [["order_id", "customer_id", "amount"], ["o1", "c2", 40], ["o2", "c1", 15], ["o3", "c3", 220], ["o4", "c2", 65], ["o5", "c1", 30]]
lookup = {r[0]: r[1] for r in CUS}
case(
    "csv-join", "changes", "hard",
    "Add each customer's name as a last column to purchases.csv by looking up customer_id in customers.csv. Save the result as purchases_named.csv.",
    [
        mk("purchases.csv", T(PUR)),
        mk("customers.csv", T(CUS)),
        exp("out", T([r + [lookup[r[1]]] for r in PUR])),
        keep("purchases.csv", "customers.csv"),
    ],
    "awk -F, -v OFS=, 'NR==FNR{n[$1]=$2; next} {print $0, n[$2]}' customers.csv purchases.csv > purchases_named.csv",
    [same_sorted("purchases_named.csv", "out"), unchanged()],
    "paste -d, purchases.csv customers.csv > purchases_named.csv",
    "{ echo 'order_id,customer_id,amount,name'; join -t, -1 2 -2 1 -o 1.1,1.2,1.3,2.2 <(tail -n +2 purchases.csv | sort -t, -k2,2) <(tail -n +2 customers.csv | sort -t, -k1,1); } > purchases_named.csv",
)

# 41
STAFF = [["e07", "Irene"], ["e02", "Jamal"], ["e11", "Keiko"], ["e05", "Lars"], ["e09", "Moana"]]
OFF = [["e05", "Lisbon"], ["e11", "Osaka"], ["e02", "Denver"], ["e13", "Cairo"], ["e07", "Lyon"]]
case(
    "csv-join", "reports", "medium",
    "staff.tsv has id and name, offices.tsv has id and office. show name and office for the ids that are in both",
    [mk("staff.tsv", T(STAFF, "\t")), mk("offices.tsv", T(OFF, "\t"))],
    r"""join -t $'\t' <(sort staff.tsv) <(sort offices.tsv)""",
    [
        "out | grep -F Irene | grep -Fq Lyon || exit 1",
        "out | grep -F Jamal | grep -Fq Denver || exit 1",
        "out | grep -F Keiko | grep -Fq Osaka || exit 1",
        "out | grep -F Lars | grep -Fq Lisbon || exit 1",
        hasnt("Moana"), hasnt("Cairo"), maxlines(5),
    ],
    "paste staff.tsv offices.tsv",
    r"""awk -F'\t' 'NR==FNR{o[$1]=$2; next} $1 in o{print $2 "\t" o[$1]}' offices.tsv staff.tsv""",
)

# 42
case(
    "csv-join", "reports", "hard",
    "which ids from all_users.csv are missing in active.csv",
    [
        mk("all_users.csv", "id,email\nu101,a@x.example\nu102,b@x.example\nu103,c@x.example\nu104,d@x.example\nu105,e@x.example\nu106,f@x.example\n"),
        mk("active.csv", "id,last_seen\nu105,2025-03-01\nu101,2025-03-04\nu199,2025-03-02\nu103,2025-02-27\n"),
    ],
    "awk -F, 'NR==FNR{a[$1]; next} FNR>1 && !($1 in a){print $1}' active.csv all_users.csv",
    [set_eq(["u102", "u104", "u106"])],
    "comm -13 <(tail -n +2 all_users.csv | cut -d, -f1 | sort) <(tail -n +2 active.csv | cut -d, -f1 | sort)",
    "comm -23 <(tail -n +2 all_users.csv | cut -d, -f1 | sort) <(tail -n +2 active.csv | cut -d, -f1 | sort)",
)

# 43
NAMES = ["Rosa Diaz", "Sven Olsen", "Tariq Aziz", "Uma Patel"]
PHONES = ["555-0142", "555-0177", "555-0103", "555-0190"]
case(
    "csv-join", "changes", "easy",
    "put names.txt and phones.txt side by side with a comma between them, as directory.csv",
    [
        mk("names.txt", "\n".join(NAMES) + "\n"),
        mk("phones.txt", "\n".join(PHONES) + "\n"),
        mk("phones_old.txt", "555-0000\n"),
        exp("out", "".join(f"{n},{p}\n" for n, p in zip(NAMES, PHONES))),
        keep("names.txt", "phones.txt", "phones_old.txt"),
    ],
    "paste -d, names.txt phones.txt > directory.csv",
    [same("directory.csv", "out"), unchanged()],
    "cat names.txt phones.txt > directory.csv",
    r"""paste names.txt phones.txt | tr '\t' ',' > directory.csv""",
)

# 44
H = "day,visits,signups\n"
JAN, FEB, MAR, APR = "2025-01-10,400,12\n2025-01-24,380,9\n", "2025-02-07,455,15\n", "2025-03-07,510,21\n2025-03-21,498,17\n", "2025-04-04,600,30\n"
case(
    "csv-join", "changes", "medium",
    "Combine jan.csv, feb.csv and mar.csv into q1.csv. They all have the same header, I want it only once at the top.",
    [
        mk("jan.csv", H + JAN), mk("feb.csv", H + FEB), mk("mar.csv", H + MAR), mk("apr.csv", H + APR),
        exp("out", H + JAN + FEB + MAR),
        keep("jan.csv", "feb.csv", "mar.csv", "apr.csv"),
    ],
    "{ head -n 1 jan.csv; tail -q -n +2 jan.csv feb.csv mar.csv; } > q1.csv",
    [same("q1.csv", "out"), unchanged()],
    "cat jan.csv feb.csv mar.csv > q1.csv",
    "awk 'NR==1 || FNR>1' jan.csv feb.csv mar.csv > q1.csv",
)

# 45
DATA = [["city", "country", "population"], ["Porto", "Portugal", 231800], ["Graz", "Austria", 291134], ["Gent", "Belgium", 265086]]
case(
    "csv-convert", "changes", "easy",
    "data.csv to tab seperated please, name it data.tsv",
    [
        mk("data.csv", T(DATA)),
        mk("data_old.tsv", "city\tcountry\n"),
        exp("out", T(DATA, "\t")),
        keep("data.csv", "data_old.tsv"),
    ],
    r"""tr ',' '\t' < data.csv > data.tsv""",
    [same("data.tsv", "out"), unchanged()],
    "tr ',' ' ' < data.csv > data.tsv",
    r"""awk -F, -v OFS='\t' '{$1=$1} 1' data.csv > data.tsv""",
)

# 46
EXPORT = [["full name", "job title", "team"], ["Nadia Karim", "staff engineer", "platform"], ["Oto Lima", "product designer", "growth"], ["Pia Holt", "data analyst", "growth"]]
case(
    "csv-convert", "changes", "easy",
    "export.tsv is tab delimited, I need a comma separated copy named export.csv",
    [
        mk("export.tsv", T(EXPORT, "\t")),
        exp("out", T(EXPORT)),
        keep("export.tsv"),
    ],
    r"""tr '\t' ',' < export.tsv > export.csv""",
    [same("export.csv", "out"), unchanged()],
    "tr ' ' ',' < export.tsv > export.csv",
    r"""awk -F'\t' -v OFS=, '{$1=$1} 1' export.tsv > export.csv""",
)

# 47
ADDR = '''name,address,zip
Quinn Vale,"14 Mill Ln, Apt 2",94110
"Reyes, Ana","Calle 9, 44",28004
Sid Moor,5 High St,LS1 4AP
'''
ADDR_TSV = "name\taddress\tzip\nQuinn Vale\t14 Mill Ln, Apt 2\t94110\nReyes, Ana\tCalle 9, 44\t28004\nSid Moor\t5 High St\tLS1 4AP\n"
case(
    "csv-quoted", "changes", "hard",
    "Convert addresses.csv to a tab separated file addresses.tsv. Some fields are in double quotes with commas inside, those commas must stay and the quotes should go.",
    [
        mk("addresses.csv", ADDR),
        exp("out", ADDR_TSV),
        keep("addresses.csv"),
    ],
    r"""sqlite3 -separator $'\t' -header :memory: '.import --csv addresses.csv a' 'select * from a' > addresses.tsv""",
    [same("addresses.tsv", "out", tsv_quotes=True), unchanged()],
    r"""tr ',' '\t' < addresses.csv > addresses.tsv""",
    r"""sqlite3 :memory: '.import --csv addresses.csv a' '.mode list' '.separator "\t"' '.headers on' 'select * from a' > addresses.tsv""",
)

# 48
MEM = [["id", "name", "tier"], [1, "Vale Sports", "gold"], [2, "Wren & Co", "silver"], [3, "Yew Tree Inn", "gold"]]
case(
    "csv-convert", "changes", "easy",
    "members.psv uses | between the fields. make members.csv with commas instead",
    [
        mk("members.psv", T(MEM, "|")),
        mk("members_2022.psv", "id|name|tier\n"),
        exp("out", T(MEM)),
        keep("members.psv", "members_2022.psv"),
    ],
    "tr '|' ',' < members.psv > members.csv",
    [same("members.csv", "out"), unchanged()],
    "sed 's/|/,/' members.psv > members.csv",
    "sed 's/|/,/g' members.psv > members.csv",
)

# 49
ROSTER = [["player", "position", "number"], ["Abel Santos", "goalkeeper", 1], ["Bruno Keller", "left back", 3], ["Caio Lima", "striker", 9], ["Dmitri Orlov", "midfield", 10]]
case(
    "csv-convert", "reports", "medium",
    "Display roster.csv as a table with the columns lined up",
    [mk("roster.csv", T(ROSTER))],
    "column -s, -t roster.csv",
    [rows_eq([" ".join(str(f) for f in r) for r in ROSTER], ordered=True), "out | grep -q , && exit 1",
     "out | grep -Eq '^Abel Santos {2,}goalkeeper' || exit 1"],
    "cat roster.csv",
    "column -t -s , < roster.csv",
)

# 50
RES = [[1, "aiko", 88], [2, "bram", 73], [3, "cleo", 95]]
case(
    "csv-header", "changes", "medium",
    "results.csv is missing its header. put id,name,score as the first line of the file",
    [
        mk("results.csv", T(RES)),
        mk("results_final.csv", "id,name,score\n1,aiko,90\n"),
        exp("out", "id,name,score\n" + T(RES)),
        keep("results_final.csv"),
    ],
    "printf 'id,name,score\\n' | cat - results.csv > results.tmp && mv results.tmp results.csv",
    [same("results.csv", "out"), unchanged()],
    "echo 'id,name,score' >> results.csv",
    "{ echo 'id,name,score'; cat results.csv; } > r.tmp && mv r.tmp results.csv",
)
