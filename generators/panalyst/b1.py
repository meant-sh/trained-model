from lib import *

# 1
sales03 = csv("order_id,date,region,amount", [f"S{300+i},2024-03-{i:02d},{r},{a}" for i, (r, a) in enumerate(
    [("West", 120), ("East", 80), ("West", 300), ("North", 45), ("South", 210), ("East", 99), ("West", 15),
     ("North", 400), ("South", 61), ("East", 77), ("West", 500)], 1)])
case("peek", "show me the first 5 lines of sales_2024-03.csv",
     f("sales_2024-03.csv", sales03) + f("sales_2024-02.csv", "order_id,date,region,amount\nS201,2024-02-01,West,10\n"),
     "head -n 5 sales_2024-03.csv",
     '[[ "$(<$O)" == "$(head -n 5 sales_2024-03.csv)" ]]', "reports",
     "head sales_2024-03.csv", "sed -n '1,5p' sales_2024-03.csv")

# 2
case("peek", "what are the column names in survey_wave2.csv? one per line pls",
     f("survey_wave2.csv", "id,age,country,consent,q1,q2\n1,34,DE,yes,4,5\n2,29,FR,no,3,3\n")
     + f("survey_wave1.csv", "id,age,q1\n1,33,4\n"),
     "head -n 1 survey_wave2.csv | tr ',' '\\n'",
     "seq_is id age country consent q1 q2", "reports",
     "head -n 1 survey_wave2.csv", "sed -n 1p survey_wave2.csv | tr , '\\n'")

# 3
feb = ["order_id,customer,total"] + [f"F{i},cust{i},{i*11}" for i in range(1, 9)]
case("peek", "Could you print the last 3 rows of exports/orders_feb.csv with the header line above them?",
     f("exports/orders_feb.csv", "\n".join(feb)) + f("exports/orders_jan.csv", "order_id,customer,total\nJ1,cust9,5\n"),
     "head -n 1 exports/orders_feb.csv; tail -n 3 exports/orders_feb.csv",
     "seq_is " + " ".join([feb[0]] + feb[-3:]), "reports",
     "tail -n 3 exports/orders_feb.csv", "awk 'NR==1' exports/orders_feb.csv && tail -3 exports/orders_feb.csv")

# 4
h14 = ",".join(f"q{i}" for i in range(1, 15))
h12 = ",".join(f"q{i}" for i in range(1, 13))
case("peek", "how many columns does 'responses (final).csv' have",
     f("responses (final).csv", h14 + "\n" + ",".join("3" * 14) + "\n" + ",".join("5" * 14) + "\n")
     + f("responses.csv", h12 + "\n" + ",".join("2" * 12) + "\n"),
     "head -n 1 'responses (final).csv' | awk -F, '{print NF}'",
     "num 14 && ! num 12", "reports",
     "wc -l 'responses (final).csv'", "head -n 1 'responses (final).csv' | tr ',' '\\n' | wc -l")

# 5
jan = csv("order_id,sku,qty", [f"A{i},SKU-{i%4},{i%3+1}" for i in range(1, 18)])
case("count", "orders_2024-01.csv row count minus the header",
     f("orders_2024-01.csv", jan) + f("orders_2024-02.csv", "order_id,sku,qty\nB1,SKU-1,2\n"),
     "tail -n +2 orders_2024-01.csv | wc -l",
     "num 17 && ! num 18", "reports",
     "wc -l orders_2024-01.csv", "awk 'END{print NR-1}' orders_2024-01.csv")

# 6
def nrows(n):
    return csv("order_id,total", [f"X{i},{i}" for i in range(1, n)])
case("count", "line counts for each csv file in exports (headers included, I just want lines per file)",
     f("exports/orders_jan.csv", nrows(8)) + f("exports/orders_feb.csv", nrows(11)) + f("exports/orders_mar.csv", nrows(6))
     + f("exports/notes.txt", "jan was re-exported\ncheck feb\nok\n") + f("exports/old/orders_dec.csv", nrows(5)),
     "wc -l exports/*.csv",
     "pair orders_jan.csv 8 && pair orders_feb.csv 11 && pair orders_mar.csv 6 && hasnt notes.txt && hasnt orders_dec", "reports",
     "wc -l exports/*", 'for f in exports/*.csv; do echo "$f: $(wc -l < "$f")"; done')

# 7
q3 = csv("resp_id,country,consent,age,comment", [
    "r01,DE,yes,34,no issues", "r02,NO,no,41,fine", "r03,FR,yes,29,none", "r04,DE,no,52,too long",
    "r05,NO,yes,38,ok", "r06,ES,no,27,not sure", "r07,FR,yes,45,nothing", "r08,DE,yes,31,good",
    "r09,ES,no,60,ok", "r10,FR,yes,22,no comment"])
case("count", "how many responses in survey_q3.csv have consent = no",
     f("survey_q3.csv", q3) + f("survey_q2.csv", "resp_id,consent\nr1,no\n"),
     "awk -F, '" + H + ' $c["consent"]=="no"{n++} END{print n+0}\' survey_q3.csv',
     "num 4 && nlines 1", "reports",
     "grep -c no survey_q3.csv",
     "sqlite3 :memory: '.import --csv survey_q3.csv t' \"select count(*) from t where consent='no'\"")

# 8
may = csv("id,consent,country,rating", [
    "1,no,DE,4", "2,yes,DE,5", "3,no,FR,2", "4,no,DE,3", "5,yes,DE,4", "6,no,AT,1",
    "7,yes,FR,5", "8,no,DE,2", "9,yes,DE,3", "10,yes,AT,4"])
case("count", "count the rows of feedback_may.csv where consent is no and country is DE",
     f("feedback_may.csv", may) + f("feedback_apr.csv", "id,consent,country,rating\n1,no,DE,4\n"),
     "awk -F, '" + H + ' $c["consent"]=="no" && $c["country"]=="DE"{n++} END{print n+0}\' feedback_may.csv',
     "num 3 && nlines 1", "reports",
     "awk -F, '" + H + ' $c["consent"]=="no"{n++} END{print n+0}\' feedback_may.csv',
     "awk -F, '$2==\"no\" && $3==\"DE\"' feedback_may.csv | wc -l")

# 9
inv = csv("invoice_id,customer,amount,tax,paid", [
    "INV-401,Acme,1200,96,yes", "INV-402,Birch,850,68,no", "INV-403,Cobalt,410,33,yes",
    "INV-404,Dune,1500,120,yes", "INV-405,Elm,850,68,no"])
case("aggregate", "Please add up the amount column of invoices_2024-04.csv for me.",
     f("invoices_2024-04.csv", inv) + f("invoices_2024-03.csv", "invoice_id,customer,amount,tax,paid\nINV-301,Acme,99,8,yes\n"),
     "awk -F, '" + H + '{s+=$c["amount"]} END{print s}\' invoices_2024-04.csv',
     "num 4810", "reports",
     "awk -F, '{s+=$4} END{print s}' invoices_2024-04.csv",
     "awk -F, 'NR>1{s+=$3} END{print s}' invoices_2024-04.csv")

# 10
case("aggregate", "total of amount in invoices_may.csv, but only the ones where paid is yes",
     f("invoices_may.csv", csv("id,paid,client,amount", [
         "501,yes,Acme,900", "502,no,Birch,700", "503,yes,Cobalt,250", "504,no,Dune,550", "505,yes,Elm,1000"]))
     + f("invoices_june.csv", "id,paid,client,amount\n601,yes,Acme,1\n"),
     "awk -F, '" + H + ' $c["paid"]=="yes"{s+=$c["amount"]} END{print s}\' invoices_may.csv',
     "num 2150", "reports",
     "awk -F, '" + H + '{s+=$c["amount"]} END{print s}\' invoices_may.csv',
     "awk -F, '$2==\"yes\"{s+=$4} END{print s}' invoices_may.csv")

# 11
h1 = csv("date,rep,region,amount", [
    "2024-01-09,Ana,North,500", "2024-01-15,Bo,West,730", "2024-02-02,Ana,South,400", "2024-02-20,Cy,North,700",
    "2024-03-11,Bo,West,1000", "2024-04-05,Cy,South,550"])
case("aggregate", "sales_h1.csv: amount totals, one line for each region",
     f("sales_h1.csv", h1) + f("sales_h2.csv", "date,rep,region,amount\n2024-07-01,Ana,North,1\n"),
     "awk -F, '" + H + '{s[$c["region"]]+=$c["amount"]} END{for(r in s)print r "," s[r]}\' sales_h1.csv',
     "pair North 1200 && pair South 950 && pair West 1730 && nlines 3", "reports",
     "awk -F, '" + H + '{s+=$c["amount"]} END{print s}\' sales_h1.csv',
     "sqlite3 :memory: '.import --csv sales_h1.csv t' 'select region, sum(amount) from t group by region'")

# 12
setup = ""
want = ["order_id,region,amount"]
for m in range(1, 8):
    rows = [f"M{m}{k},West,{m*10+k}" for k in (1, 2)]
    setup += f(f"sales_2024-0{m}.csv", csv("order_id,region,amount", rows))
    if m <= 6:
        want += rows
setup += f("sales_2024-03_draft.csv", "order_id,region,amount\nDRAFT,West,0\n")
setup += exp("h1", "\n".join(want))
case("combine", "combine the monthly files sales_2024-01.csv through sales_2024-06.csv into sales_h1.csv with only one header row",
     setup,
     "awk 'FNR==1 && NR!=1{next} {print}' sales_2024-0[1-6].csv > sales_h1.csv",
     "is sales_h1.csv h1 && same_except ./sales_h1.csv", "changes",
     "cat sales_2024-0[1-6].csv > sales_h1.csv",
     "{ head -n 1 sales_2024-01.csv; tail -q -n +2 sales_2024-0{1..6}.csv; } > sales_h1.csv")

# 13
setup = ""
want = ["visit_id,clinic,cost"]
for m in ("2023-10", "2023-11", "2023-12"):
    rows = [f"V{m[-2:]}{k},Main St,{int(m[-2:])+k}" for k in (1, 2, 3)]
    setup += f(f"monthly/{m}.csv", csv("visit_id,clinic,cost", rows))
    want += rows
setup += f("monthly/README.txt", "exports from the clinic system\n") + f("monthly/backup/2023-09.csv", "visit_id,clinic,cost\nV0901,Main St,1\n")
setup += exp("all", "\n".join(want))
case("combine", "glue together every csv sitting in monthly/ into all_months.csv here, and I only want the header line once at the top",
     setup,
     "awk 'FNR==1 && NR!=1{next} {print}' monthly/*.csv > all_months.csv",
     "is all_months.csv all && same_except ./all_months.csv", "changes",
     "cat monthly/*.csv > all_months.csv",
     "{ head -n 1 monthly/2023-10.csv; tail -q -n +2 monthly/*.csv; } > all_months.csv")

# 14
master = ["sample_id,site,ph", "S1,north,7.1", "S2,north,6.8", "S3,south,7.4", "S4,south,7.0"]
batch = ["sample_id,site,ph", "S5,east,6.9", "S6,east,7.2", "S7,west,7.3"]
case("combine", "append new_batch.csv to the end of master.csv without repeating the header",
     f("master.csv", "\n".join(master)) + f("new_batch.csv", "\n".join(batch)) + f("master_backup.csv", "\n".join(master))
     + exp("m", "\n".join(master + batch[1:])),
     "tail -n +2 new_batch.csv >> master.csv",
     "is master.csv m && same_except ./master.csv", "changes",
     "cat new_batch.csv >> master.csv", "sed 1d new_batch.csv >> master.csv")

# 15
setup = ""
for m in range(1, 13):
    if m not in (4, 9):
        setup += f(f"exports/orders_2024-{m:02d}.csv", f"order_id,total\nO{m},10\n")
setup += f("exports/orders_2023-04.csv", "order_id,total\nO,1\n") + f("exports/orders_2024-09.csv.bak", "order_id,total\n")
setup += f("exports/orders_2024-04_partial.csv", "order_id,total\n")
case("missing", "exports/ is supposed to hold one file per month of 2024, named orders_2024-01.csv up to orders_2024-12.csv. tell me which months are missing",
     setup,
     'for m in {01..12}; do [[ -e exports/orders_2024-$m.csv ]] || echo "2024-$m"; done',
     "nlines 2 && norm | sed -n 1p | grep -Eq '(^|[^0-9])0?4([^0-9]|$)' && norm | sed -n 2p | grep -Eq '(^|[^0-9])0?9([^0-9]|$)'",
     "reports",
     "ls exports/orders_2024-*.csv | wc -l",
     'for m in 01 02 03 04 05 06 07 08 09 10 11 12; do test -f "exports/orders_2024-$m.csv" || echo "$m"; done')

# 16
v1 = ["id,name,city", "1,Ana,Lisbon", "2,Bo,Oslo", "3,Cy,Turin", "4,Di,Ghent"]
v2 = ["id,name,city", "1,Ana,Lisbon", "2,Bo,Bergen", "3,Cy,Turin", "4,Di,Ghent", "5,Eli,Graz"]
case("compare", "waht changed between customers_v1.csv and customers_v2.csv, show me the lines",
     f("customers_v1.csv", "\n".join(v1)) + f("customers_v2.csv", "\n".join(v2)) + f("customers_v3.csv", "id,name,city\n9,Zed,Rome\n"),
     "diff customers_v1.csv customers_v2.csv",
     "has '2,Bo,Bergen' && has '5,Eli,Graz' && hasnt Zed", "reports",
     "cmp customers_v1.csv customers_v2.csv", "diff -u customers_v1.csv customers_v2.csv")

# 17
case("compare", "which ids are in panel_2023.txt but not in panel_2024.txt? one id per line in each, they aren't sorted",
     f("panel_2023.txt", "P019\nP002\nP011\nP007\nP004\nP015\n") + f("panel_2024.txt", "P015\nP030\nP002\nP007\nP022\n"),
     "comm -23 <(sort panel_2023.txt) <(sort panel_2024.txt)",
     "lines_are P004 P011 P019", "reports",
     "comm -13 <(sort panel_2023.txt) <(sort panel_2024.txt)", "grep -vxFf panel_2024.txt panel_2023.txt")

# 18
case("compare", "I need the ids which are existing in both cohort_a.txt and cohort_b.txt",
     f("cohort_a.txt", "u88\nu12\nu40\nu07\nu63\n") + f("cohort_b.txt", "u40\nu91\nu07\nu55\nu88\nu02\n"),
     "comm -12 <(sort cohort_a.txt) <(sort cohort_b.txt)",
     "lines_are u07 u40 u88", "reports",
     "cat cohort_a.txt cohort_b.txt | sort -u", "grep -xFf cohort_a.txt cohort_b.txt")

# 19
em = ["zoe@lab.org", "amir@uni.edu", "zoe@lab.org", "kim@lab.org", "amir@uni.edu", "bea@uni.edu", "kim@lab.org"]
case("dedupe", "remove the duplicate lines from emails.txt in place but keep the order they first appear in",
     f("emails.txt", "\n".join(em)) + f("emails_old.txt", "\n".join(em)) + exp("e", "zoe@lab.org\namir@uni.edu\nkim@lab.org\nbea@uni.edu"),
     "awk '!seen[$0]++' emails.txt > emails.txt.tmp && mv emails.txt.tmp emails.txt",
     "is emails.txt e && same_except ./emails.txt", "changes",
     "sort -u -o emails.txt emails.txt", "awk '!s[$0]++' emails.txt > e.tmp && mv e.tmp emails.txt")

# 20
case("dedupe", "sort tags.txt alphabetically and drop the repeats, write it back to the same file",
     f("tags.txt", "retention\nchurn\npricing\nchurn\nonboarding\nretention\nactivation\n") + f("tags_2023.txt", "b\na\nb\n")
     + exp("t", "activation\nchurn\nonboarding\npricing\nretention"),
     "sort -u -o tags.txt tags.txt",
     "is tags.txt t && same_except ./tags.txt", "changes",
     "awk '!seen[$0]++' tags.txt > tags.tmp && mv tags.tmp tags.txt",
     "sort tags.txt | uniq > tags.tmp && mv tags.tmp tags.txt")

# 21
case("dedupe", "signup_ids.txt, any line thats in there more than once",
     f("signup_ids.txt", "4411\n2093\n7750\n4411\n1206\n7750\n3381\n4411\n"),
     "sort signup_ids.txt | uniq -d",
     "lines_are 4411 7750", "reports",
     "uniq -d signup_ids.txt", "awk 'seen[$0]++==1' signup_ids.txt")

# 22
case("convert", "survey_latin1.csv is in latin1, convert it to utf-8 as a new file survey_utf8.csv",
     "printf 'id,city\\n1,M\\374nchen\\n2,Orl\\351ans\\n3,Oslo\\n' > survey_latin1.csv\n"
     "printf 'old\\n' > survey_utf8_old.csv\nmkdir -p \"$HOME/.expected\"\n"
     "printf 'id,city\\n1,München\\n2,Orléans\\n3,Oslo\\n' > \"$HOME/.expected/u\"\n",
     "iconv -f ISO-8859-1 -t UTF-8 survey_latin1.csv > survey_utf8.csv",
     'cmp -s survey_utf8.csv "$HOME/.expected/u" && same_except ./survey_utf8.csv', "changes",
     "cp survey_latin1.csv survey_utf8.csv", "iconv -f latin1 -t utf-8 < survey_latin1.csv > survey_utf8.csv")

# 23
case("convert", "export.csv came from a Windows machine, strip the carriage returns from the line ends (edit the file itself)",
     "printf 'sku,qty\\r\\nA-1,4\\r\\nB-2,9\\r\\n' > export.csv\nprintf 'sku,qty\\r\\nZ-9,1\\r\\n' > export_other.csv\n"
     "mkdir -p \"$HOME/.expected\"\nprintf 'sku,qty\\nA-1,4\\nB-2,9\\n' > \"$HOME/.expected/x\"\n",
     "sed -i '' $'s/\\r$//' export.csv",
     'cmp -s export.csv "$HOME/.expected/x" && same_except ./export.csv', "changes",
     "sed $'s/\\r$//' export.csv", "tr -d '\\r' < export.csv > export.tmp && mv export.tmp export.csv")

# 24
setup = "git init -q -b main\nmkdir analysis\n"
setup += "echo 'fit()' > analysis/model.py; git add -A\n" + commit("Add baseline model", "2024-02-01T09:00:00")
setup += "echo '# study' > README.md; git add -A\n" + commit("Add README", "2024-02-02T09:00:00")
setup += "echo 'fit(alpha=0.1)' > analysis/model.py; git add -A\n" + commit("Tune regularisation", "2024-02-05T09:00:00")
setup += "echo 'plot()' > analysis/plots.py; git add -A\n" + commit("Add plots script", "2024-02-06T09:00:00")
setup += "echo 'fit(alpha=0.1, split=time)' > analysis/model.py; git add -A\n" + commit("Fix leakage in split", "2024-02-09T09:00:00")
case("git", "history of analysis/model.py please, one line per commit",
     setup,
     "git log --oneline -- analysis/model.py",
     "has 'Add baseline model' && has 'Tune regularisation' && has 'Fix leakage in split' && hasnt 'Add README' && hasnt 'Add plots' && nlines 3",
     "reports",
     "git log --oneline", "git log --format='%h %s' -- analysis/model.py")

# 25
setup = "git init -q -b main\nprint 'read()\\nclean()' > load_data.py\necho 'f1()' > features.py\ngit add -A\n"
setup += commit("Add loaders", "2024-04-02T09:00:00")
setup += "echo 'garbage' > load_data.py\necho 'f1(); f2()' > features.py\necho 'try lag features' > notes.txt\n"
case("git", "I broke load_data.py, put it back to how it was in the last commit. dont touch my other edits",
     setup,
     "git restore load_data.py",
     '[[ "$(<load_data.py)" == "$(git show HEAD:load_data.py)" ]] && same_except ./load_data.py', "changes",
     "git checkout -q .", "git checkout -q -- load_data.py")
