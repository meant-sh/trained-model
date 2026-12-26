from lib import *

# 26
om = ["order_id,customer,status,note",
      "M-01,Ana,paid,", "M-02,Bo,refunded,damaged", "M-03,Cy,paid,refunded twice last year",
      "M-04,Di,partially_refunded,one item", "M-05,Eli,refunded,", "M-06,Fay,pending,", "M-07,Gus,refunded,late"]
case("filter", "pull the rows where status is refunded out of orders_march.csv into refunds.csv, keep the header",
     f("orders_march.csv", "\n".join(om)) + f("orders_april.csv", "order_id,customer,status,note\nA-01,Ana,refunded,\n")
     + exp("r", "\n".join([om[0], om[2], om[5], om[7]])),
     "awk -F, '" + HP + ' $c["status"]=="refunded"\' orders_march.csv > refunds.csv',
     "is refunds.csv r && same_except ./refunds.csv", "changes",
     "grep refunded orders_march.csv > refunds.csv",
     "{ head -n 1 orders_march.csv; awk -F, '$3==\"refunded\"' orders_march.csv; } > refunds.csv")

# 27
case("filter", "only the email and plan colums of subscribers.csv, print them",
     f("subscribers.csv", csv("id,name,email,signup,plan", [
         "1,Ana,ana@x.io,2024-01-03,pro", "2,Bo,bo@y.org,2024-01-09,free", "3,Cy,cy@z.net,2024-02-11,team"])),
     'awk -F, \'NR==1{for(i=1;i<=NF;i++)c[$i]=i} {print $c["email"] "," $c["plan"]}\' subscribers.csv',
     '[[ "$(norm | tr -s \',\\t \' \',\' | grep -v \'^email,plan$\')" == "$(print -l ana@x.io,pro bo@y.org,free cy@z.net,team)" ]]',
     "reports",
     "cut -d, -f1,2 subscribers.csv", "awk -F, -v OFS='\\t' '{print $3,$5}' subscribers.csv")

# 28
tx = ["tx_id,date,customer,amount", "T1,2024-04-02,Acme,1500", "T2,2024-04-19,Birch,980", "T3,2024-05-06,Cobalt,12000",
      "T4,2024-05-21,Dune,75", "T5,2024-06-03,Elm,2200", "T6,2024-06-28,Fir,640"]
case("filter", "the 3 biggest transactions by amount in tx_q2.csv, biggest first, whole rows",
     f("tx_q2.csv", "\n".join(tx)) + f("tx_q1.csv", "tx_id,date,customer,amount\nT0,2024-01-02,Acme,99999\n"),
     "awk -F, '" + H + '{print $c["amount"] "," $0}\' tx_q2.csv | sort -t, -k1,1nr | head -n 3 | cut -d, -f2-',
     "seq_is T3,2024-05-06,Cobalt,12000 T5,2024-06-03,Elm,2200 T1,2024-04-02,Acme,1500", "reports",
     "sort -t, -k4 -r tx_q2.csv | head -n 3", "tail -n +2 tx_q2.csv | sort -t, -k4,4nr | head -n 3")

# 29
case("filter", "Which reps appear in sales_emea.csv? I'd like a sorted list without repeats.",
     f("sales_emea.csv", csv("date,rep,country,amount", [
         "2024-03-01,Marta,ES,400", "2024-03-02,Jonas,SE,150", "2024-03-02,Aiko,DE,900", "2024-03-05,Marta,PT,220",
         "2024-03-07,Jonas,NO,610", "2024-03-09,Marta,ES,75"])),
     "awk -F, '" + H + '{print $c["rep"]}\' sales_emea.csv | sort -u',
     "seq_is Aiko Jonas Marta", "reports",
     "cut -d, -f3 sales_emea.csv | sort -u", "tail -n +2 sales_emea.csv | cut -d, -f2 | sort -u")

# 30
al = ['10.0.0.1 - - [14/Mar/2024:10:01:02 +0000] "GET /api/orders HTTP/1.1" 500 512 "-" "curl/8"',
      '10.0.0.2 - - [14/Mar/2024:10:04:40 +0000] "GET /index.html HTTP/1.1" 200 500 "-" "Mozilla/5.0"',
      '10.0.0.3 - - [13/Mar/2024:23:59:10 +0000] "POST /api/pay HTTP/1.1" 500 87 "-" "curl/8"',
      '10.0.0.4 - - [14/Mar/2024:11:20:00 +0000] "GET /errors/500 HTTP/1.1" 404 120 "-" "Mozilla/5.0"',
      '10.0.0.5 - - [14/Mar/2024:13:45:19 +0000] "POST /api/pay HTTP/1.1" 500 91 "-" "python-requests/2"',
      '10.0.0.1 - - [15/Mar/2024:08:00:00 +0000] "GET /api/orders HTTP/1.1" 200 733 "-" "curl/8"']
case("filter", "access.log is in the usual apache combined format. show the requests from 14/Mar/2024 that came back with status 500",
     f("access.log", "\n".join(al)) + exp("a", al[0] + "\n" + al[4]),
     "awk '$9==500 && $4 ~ /14\\/Mar\\/2024/' access.log",
     "out_is a", "reports",
     "grep '14/Mar/2024' access.log | grep 500", "grep '\\[14/Mar/2024' access.log | awk '$9==500'")

# 31
ap = ["2024-05-02T08:59:58 INFO start batch", "2024-05-02T09:00:01 INFO load 09 files", "2024-05-02T09:15:33 WARN slow query",
      "2024-05-02T09:59:59 INFO done", "2024-05-02T10:00:00 INFO idle", "2024-05-02T11:12:00 INFO job took 09:10 minutes",
      "2024-05-03T09:20:00 INFO start batch"]
case("filter", "show the lines of app.log from 2024-05-02 between 09:00 and 09:59, every line starts with a timestamp like 2024-05-02T09:15:33",
     f("app.log", "\n".join(ap)) + exp("a", "\n".join(ap[1:4])),
     "grep '^2024-05-02T09:' app.log",
     "out_is a", "reports",
     "grep '09:' app.log", "awk '/^2024-05-02T09:/' app.log")

# 32
case("filter", "inventory.tsv is tab separated. list the sku of every row whose qty is 0",
     f("inventory.tsv", "sku\tname\tqty\tbin\nK-100\tbeaker 0.5l\t12\t0\nK-101\tpipette\t0\t4\nK-102\tgloves\t10\t7\n"
                        "K-103\ttubing\t0\t0\nK-104\tslides\t30\t2\nK-105\tfilter 0 grade\t0\t9\n"),
     "awk -F'\\t' '" + H + ' $c["qty"]==0{print $c["sku"]}\' inventory.tsv',
     "lines_are K-101 K-103 K-105", "reports",
     "grep -w 0 inventory.tsv | cut -f1", "awk -F'\\t' '$3==\"0\"{print $1}' inventory.tsv")

# 33
case("filter", "find every csv under data, at any depth, that contains the customer id C-10482. just file names",
     f("data/customers.csv", "id,name\nC-10481,Ana\nC-10482,Bo\n") + f("data/2024/q1/orders.csv", "order,cust\n1,C-10482\n")
     + f("data/2024/q2/orders.csv", "order,cust\n2,C-20000\n") + f("data/notes.txt", "ask about C-10482\n")
     + f("data/2024/q1/orders.csv.bak", "order,cust\n1,C-10482\n"),
     "grep -rl --include='*.csv' 'C-10482' data",
     "lines_are data/customers.csv data/2024/q1/orders.csv", "reports",
     "grep -l 'C-10482' data/*.csv", "find data -name '*.csv' -exec grep -l 'C-10482' {} +")

# 34
case("filter", "drop the internal_notes column from partners.csv and save the result as partners_public.csv",
     f("partners.csv", csv("id,name,internal_notes,country,tier", [
         "1,Northwind,slow payer,US,gold", "2,Lumen,,DE,silver", "3,Kestrel,renegotiate in Q3,FR,gold"]))
     + exp("p", "id,name,country,tier\n1,Northwind,US,gold\n2,Lumen,DE,silver\n3,Kestrel,FR,gold"),
     'awk -F, \'NR==1{for(i=1;i<=NF;i++)if($i=="internal_notes")d=i} {o="";s="";for(i=1;i<=NF;i++)if(i!=d){o=o s $i;s=","}print o}\' partners.csv > partners_public.csv',
     "is partners_public.csv p && same_except ./partners_public.csv", "changes",
     "cut -d, -f1-3 partners.csv > partners_public.csv", "cut -d, -f1,2,4,5 partners.csv > partners_public.csv")

# 35
case("aggregate", "What is the mean of the score column in exam_results.csv?",
     f("exam_results.csv", csv("student,section,score", [
         "s1,1,80", "s2,1,65", "s3,2,90", "s4,2,55", "s5,1,70", "s6,2,75", "s7,1,85", "s8,2,60"])),
     "awk -F, '" + H + '{s+=$c["score"];n++} END{print s/n}\' exam_results.csv',
     "num '72\\.50*'", "reports",
     "awk -F, '" + H + '{s+=$c["section"];n++} END{print s/n}\' exam_results.csv',
     "sqlite3 :memory: '.import --csv exam_results.csv t' 'select avg(score) from t'")

# 36
st = ["paid"] * 6 + ["pending"] * 3 + ["cancelled"] * 2 + ["refunded"]
order = [0, 6, 1, 9, 2, 7, 11, 3, 10, 4, 8, 5]
case("aggregate", "orders_week12.csv, count of orders for each value of status, most common on top",
     f("orders_week12.csv", csv("order_id,status,total", [f"W{k},{st[i]},50" for k, i in enumerate(order, 1)])),
     "awk -F, '" + H + '{print $c["status"]}\' orders_week12.csv | sort | uniq -c | sort -rn',
     "rank 1 paid 6 && rank 2 pending 3 && rank 3 cancelled 2 && rank 4 refunded 1 && nlines 4", "reports",
     "cut -d, -f2 orders_week12.csv | uniq -c",
     "awk -F, 'NR>1{n[$2]++} END{for(s in n)print n[s], s}' orders_week12.csv | sort -rn")

# 37
ips = ["192.168.1.10"] * 6 + ["192.168.1.22"] * 5 + ["172.16.0.5"] * 4 + ["172.16.0.9"] * 3 + ["192.168.7.7"] * 2 + ["172.20.3.3"]
seq = [ips[(i * 8) % 21] for i in range(21)]
case("aggregate", "top 5 ip addresses by number of requests in access_0312.log, the ip is the first field on each line",
     f("access_0312.log", "\n".join(f'{ip} - - [12/Mar/2024:10:00:{i:02d} +0000] "GET /p HTTP/1.1" 200 64' for i, ip in enumerate(seq))),
     "awk '{print $1}' access_0312.log | sort | uniq -c | sort -rn | head -n 5",
     "rank 1 192.168.1.10 6 && rank 2 192.168.1.22 5 && rank 3 172.16.0.5 4 && rank 4 172.16.0.9 3 && rank 5 192.168.7.7 2 && nlines 5",
     "reports",
     "awk '{print $1}' access_0312.log | sort | uniq -c | sort -rn",
     "cut -d' ' -f1 access_0312.log | sort | uniq -c | sort -rn | head -5")

# 38
case("aggregate", "units sold per product in sales_2024-02.csv, West region only",
     f("sales_2024-02.csv", csv("region,product,units,amount", [
         "West,widget,5,50", "East,widget,9,90", "West,gadget,4,120", "West,widget,7,70", "East,gizmo,3,45",
         "West,gadget,3,90", "North,gadget,8,240"])),
     "awk -F, '" + H + ' $c["region"]=="West"{u[$c["product"]]+=$c["units"]} END{for(p in u)print p "," u[p]}\' sales_2024-02.csv',
     "pair widget 12 && pair gadget 7 && nlines 2", "reports",
     "awk -F, '" + H + '{u[$c["product"]]+=$c["units"]} END{for(p in u)print p "," u[p]}\' sales_2024-02.csv',
     "awk -F, '$1==\"West\"{u[$2]+=$3} END{for(p in u)print p, u[p]}' sales_2024-02.csv")

# 39
conv = [1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0]
case("aggregate", "what percentage of the rows in ab_test.csv have converted = 1",
     f("ab_test.csv", csv("user,variant,converted", [f"u{i},{'AB'[i%2]},{v}" for i, v in enumerate(conv, 1)])),
     "awk -F, '" + H + '{n++; if($c["converted"]==1)k++} END{printf "%.1f\\n", 100*k/n}\' ab_test.csv',
     "grep -Eq '(^|[^0-9.])37\\.50*([^0-9]|$)' \"$O\"", "reports",
     "awk -F, '" + H + ' $c["converted"]==1{k++} END{print k}\' ab_test.csv',
     "sqlite3 :memory: '.import --csv ab_test.csv t' 'select 100.0*sum(converted)/count(*) from t'")

# 40
setup = ""
want = ["source,store,revenue"]
for name, rows in (("north", ["N1,300", "N2,120"]), ("south", ["S1,410"]), ("east", ["E1,95", "E2,260"]), ("west", ["W1,1"])):
    setup += f(name + ".csv", csv("store,revenue", rows))
    if name != "west":
        want += [f"{name}.csv,{r}" for r in rows]
case("combine", "merge north.csv, south.csv and east.csv into regions_all.csv in that order: one header line, plus a new first column named source that holds the file name each row came from",
     setup + exp("r", "\n".join(want)),
     "awk -v OFS=, 'FNR==1{if(NR==1)print \"source\",$0;next} {print FILENAME,$0}' north.csv south.csv east.csv > regions_all.csv",
     "is regions_all.csv r && same_except ./regions_all.csv", "changes",
     "awk 'FNR==1 && NR!=1{next} {print}' north.csv south.csv east.csv > regions_all.csv",
     '{ echo "source,$(head -n 1 north.csv)"; for f in north.csv south.csv east.csv; do tail -n +2 "$f" | sed "s/^/$f,/"; done; } > regions_all.csv')

# 41
case("combine", "body_noheader.csv is missing its header, it is in header.txt. make me complete.csv with header first then the body",
     f("header.txt", "patient,visit,weight_kg") + f("body_noheader.csv", "p1,1,70.2\np2,1,81.0\np1,2,69.8\n")
     + exp("c", "patient,visit,weight_kg\np1,1,70.2\np2,1,81.0\np1,2,69.8"),
     "cat header.txt body_noheader.csv > complete.csv",
     "is complete.csv c && same_except ./complete.csv", "changes",
     "cat body_noheader.csv header.txt > complete.csv", "{ cat header.txt; cat body_noheader.csv; } > complete.csv")

# 42
case("combine", "ids.txt and scores.txt line up row by row. put them side by side with a comma in between, into id_scores.csv",
     f("ids.txt", "a17\nb02\nc44\n") + f("scores.txt", "0.81\n0.47\n0.93\n") + exp("s", "a17,0.81\nb02,0.47\nc44,0.93"),
     "paste -d, ids.txt scores.txt > id_scores.csv",
     "is id_scores.csv s && same_except ./id_scores.csv", "changes",
     "paste ids.txt scores.txt > id_scores.csv",
     "awk 'NR==FNR{a[FNR]=$0;next}{print a[FNR] \",\" $0}' ids.txt scores.txt > id_scores.csv")

# 43
case("missing", "which of the csv files directly in reports/ are completely empty (0 bytes)? ignore the archive subfolder",
     f("reports/2024-01.csv", "a,b\n1,2\n") + f("reports/2024-03.csv", "a,b\n3,4\n")
     + "mkdir -p reports/archive\n: > reports/2024-02.csv\n: > reports/2024-05.csv\n: > reports/archive/2023-12.csv\n: > reports/todo.txt\n",
     "find reports -maxdepth 1 -name '*.csv' -empty",
     "base_are 2024-02.csv 2024-05.csv", "reports",
     "find reports -empty", "find reports -maxdepth 1 -type f -name '*.csv' -size 0")

# 44
case("missing", "which csv files in monthly/ have just the header and no data rows",
     f("monthly/jan.csv", "id,v\n1,2\n2,3\n3,4\n") + f("monthly/feb.csv", "id,v\n") + f("monthly/mar.csv", "id,v\n1,2\n2,2\n")
     + f("monthly/apr.csv", "id,v\n") + f("monthly/readme.txt", "exports\n"),
     'for f in monthly/*.csv; do [[ $(wc -l < "$f") -eq 1 ]] && echo "$f"; done',
     "base_are apr.csv feb.csv", "reports",
     "wc -l monthly/*.csv", "wc -l monthly/*.csv | awk '$1==1{print $2}'")

# 45
setup = "mkdir daily\n"
for d in (1, 2, 4, 5, 6, 9, 10, 11):
    setup += f"echo '{{}}' > daily/extract_2024-03-{d:02d}.json\n"
setup += "echo '{}' > daily/extract_2024-02-07.json\necho '{}' > daily/extract_2024-03-03.json.part\n"
case("missing", "daily/ has files named extract_YYYY-MM-DD.json. which dates from 2024-03-01 to 2024-03-10 have no file?",
     setup,
     'for d in {01..10}; do [[ -e daily/extract_2024-03-$d.json ]] || echo "2024-03-$d"; done',
     "nlines 3 && has 2024-03-03 && has 2024-03-07 && has 2024-03-08", "reports",
     "ls daily",
     'for d in 01 02 03 04 05 06 07 08 09 10; do test -e "daily/extract_2024-03-$d.json" || echo "extract_2024-03-$d.json"; done')

# 46
ids = [i for i in range(40, 0, -1) if i not in (7, 19, 33)]
case("missing", "the id column of wave1.csv should run from 1 to 40, which ids are missing?",
     f("wave1.csv", csv("age,id,answer", [f"{20 + i % 30},{i},{'yn'[i % 2]}" for i in ids])),
     "awk -F, '" + H + '{s[$c["id"]]=1} END{for(i=1;i<=40;i++)if(!(i in s))print i}\' wave1.csv',
     "lines_are 7 19 33", "reports",
     "comm -23 <(seq 1 40 | sort) <(tail -n +2 wave1.csv | cut -d, -f1 | sort)",
     "comm -23 <(seq 1 40 | sort) <(tail -n +2 wave1.csv | cut -d, -f2 | sort)")

# 47
case("compare", "is data_clean.csv byte for byte the same as 'data_clean (copy).csv'?",
     f("data_clean.csv", "id,v\n1,10\n2,20\n3,30\n") + f("data_clean (copy).csv", "id,v\n1,10\n2,25\n3,30\n"),
     "cmp data_clean.csv 'data_clean (copy).csv'",
     '! grep -q "No such file" "$MEANT_STDERR" && { [[ $MEANT_STATUS -eq 1 ]] || grep -qiE "differ|not (the )?same|not identical" "$O" }',
     "reports",
     "ls -l data_clean.csv 'data_clean (copy).csv'", "diff -q data_clean.csv 'data_clean (copy).csv'")

# 48
old = ["id,item,qty", "1,bolt,40", "2,nut,55", "3,washer,12", "4,rivet,9"]
new = ["id,item,qty", "4,rivet,9", "7,anchor,3", "1,bolt,40", "5,shim,21", "3,washer,12", "2,nut,55", "6,clip,8"]
case("compare", "export_new.csv has the same rows as export_old.csv plus some new ones, but the row order changed. save only the rows that are new into added_rows.csv",
     f("export_old.csv", "\n".join(old)) + f("export_new.csv", "\n".join(new)) + exp("a", "5,shim,21\n6,clip,8\n7,anchor,3"),
     "grep -vxFf export_old.csv export_new.csv > added_rows.csv",
     '[[ "$(sort added_rows.csv)" == "$(<$HOME/.expected/a)" ]] && same_except ./added_rows.csv', "changes",
     "diff export_old.csv export_new.csv > added_rows.csv",
     "comm -13 <(sort export_old.csv) <(sort export_new.csv) > added_rows.csv")

# 49
case("compare", "compare just the header rows of q1_export.csv and q2_export.csv - which columns were added or removed",
     f("q1_export.csv", "id,email,plan,region\n1,a@x.io,pro,EU\n") + f("q2_export.csv", "id,email,signup_source,plan\n1,a@x.io,ad,pro\n"),
     "diff <(head -n 1 q1_export.csv | tr ',' '\\n') <(head -n 1 q2_export.csv | tr ',' '\\n')",
     "grep -Eq '^[<>+-]?[[:space:]]*signup_source$' \"$O\" && grep -Eq '^[<>+-]?[[:space:]]*region$' \"$O\"", "reports",
     "diff q1_export.csv q2_export.csv",
     "comm -3 <(head -n 1 q1_export.csv | tr ',' '\\n' | sort) <(head -n 1 q2_export.csv | tr ',' '\\n' | sort)")

# 50
setup = "git init -q -b main\nprint 'load()' > clean.py\nprint 'h()' > helpers.py\ngit add -A\n" + commit("Add cleaning script", "2024-05-06T09:00:00")
setup += "print 'load()\\ndrop_na()' > clean.py\ngit add clean.py\nprint 'load()\\ndrop_na()\\ntrim_ws()' > clean.py\nprint 'h()\\nzzz_other()' > helpers.py\n"
case("git", "show everything I changed in clean.py since the last commit, staged or not",
     setup,
     "git diff HEAD -- clean.py",
     "grep -q '^+drop_na' \"$O\" && grep -q '^+trim_ws' \"$O\" && hasnt zzz_other", "reports",
     "git diff clean.py", "git diff HEAD clean.py")
