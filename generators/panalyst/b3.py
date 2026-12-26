from lib import *

# 51
ct = ["name,email,phone", "Ana Ruiz,ana@lab.org,555-0101", "Bo Lind,bo@uni.edu,555-0102", "A. Ruiz,ana@lab.org,555-0199",
      "Cy Mori,cy@lab.org,555-0103", "Bo L.,bo@uni.edu,555-0102", "Di Okoye,di@uni.edu,555-0104"]
case("dedupe", "dedupe contacts.csv on the email column, keeping the first row for each email, and write it to contacts_dedup.csv",
     f("contacts.csv", "\n".join(ct)) + exp("c", "\n".join([ct[0], ct[1], ct[2], ct[4], ct[6]])),
     "awk -F, '" + HP + ' !seen[$c["email"]]++\' contacts.csv > contacts_dedup.csv',
     "is contacts_dedup.csv c && same_except ./contacts_dedup.csv", "changes",
     "sort -u contacts.csv > contacts_dedup.csv", "awk -F, '!s[$2]++' contacts.csv > contacts_dedup.csv")

# 52
case("dedupe", "how many rows in ledger.csv are exact repeats of an earlier row (a row that shows up 3 times counts as 2 repeats)",
     f("ledger.csv", "date,account,debit\n2024-01-03,4000,120\n2024-01-04,4100,80\n2024-01-03,4000,120\n2024-01-05,4200,15\n"
                     "2024-01-04,4100,80\n2024-01-03,4000,120\n2024-01-08,4000,300\n"),
     "awk 'seen[$0]++' ledger.csv | wc -l",
     "num 3 && nlines 1", "reports",
     "sort ledger.csv | uniq -d | wc -l",
     "echo $(( $(wc -l < ledger.csv) - $(sort -u ledger.csv | wc -l) ))")

# 53
case("dedupe", "some files under downloads are exact copies of each other. list every file whose content is identical to another file's",
     f("downloads/export.csv", "id,v\n1,2\n3,4\n") + f("downloads/export (1).csv", "id,v\n1,2\n3,4\n")
     + f("downloads/old/export_copy.csv", "id,v\n1,2\n3,4\n") + f("downloads/report.csv", "id,v\n1,2\n3,5\n")
     + f("downloads/old/notes.txt", "re-download the export\n"),
     "find downloads -type f -exec shasum {} + | sort | awk '{n[$1]++; l[NR]=$0; h[NR]=$1} END{for(i=1;i<=NR;i++)if(n[h[i]]>1)print l[i]}'",
     "has downloads/export.csv && has 'export (1).csv' && has export_copy.csv && hasnt report.csv && hasnt notes.txt", "reports",
     "find downloads -type f -exec shasum {} + | sort",
     "find downloads -type f -exec md5 -r {} + | sort | awk '{c[$1]++; l[NR]=$0; h[NR]=$1} END{for(i=1;i<=NR;i++)if(c[h[i]]>1)print l[i]}'")

# 54
case("convert", "members.tsv uses tabs, I am needing the same as comma separated in members.csv",
     f("members.tsv", "id\tname\tjoined\n1\tAna\t2021\n2\tBo\t2023\n") + exp("m", "id,name,joined\n1,Ana,2021\n2,Bo,2023"),
     "tr '\\t' ',' < members.tsv > members.csv",
     "is members.csv m && same_except ./members.csv", "changes",
     "mv members.tsv members.csv", "sed $'s/\\t/,/g' members.tsv > members.csv")

# 55
case("convert", "results.json is an array of objects. write a results.csv with a header and the columns id, name, score",
     f("results.json", '[{"id":1,"name":"Ana","team":"red","score":88.5},{"id":2,"name":"Bo","team":"blue","score":71},{"id":3,"name":"Cy","team":"red","score":93.25}]')
     + exp("r", "id,name,score\n1,Ana,88.5\n2,Bo,71\n3,Cy,93.25"),
     """jq -r '["id","name","score"], (.[] | [.id, .name, .score]) | @csv' results.json > results.csv""",
     '[[ "$(tr -d \'"\\r\' < results.csv)" == "$(<$HOME/.expected/r)" ]] && same_except ./results.csv', "changes",
     "jq -r '.[] | [.id, .name, .score] | @csv' results.json > results.csv",
     """jq -r '"id,name,score", (.[] | "\\(.id),\\(.name),\\(.score)")' results.json > results.csv""")

# 56
case("convert", "legacy_export.txt shows weird characters. what encoding is it",
     "printf 'Kunde;Stra\\337e\\nM\\374ller;Hauptstra\\337e 4\\n' > legacy_export.txt\nprintf 'plain ascii\\n' > modern_export.txt\n",
     "file -I legacy_export.txt",
     "grep -qiE 'iso-8859|latin' \"$O\"", "reports",
     "wc -c legacy_export.txt", "file --mime-encoding legacy_export.txt")

# 57
case("convert", "lowercase everything in the email column of leads.csv and save as leads_clean.csv. names and the rest stay as they are",
     f("leads.csv", "name,email,source\nAna Ruiz,Ana.Ruiz@Example.COM,Web\nBO LIND,bo@Uni.edu,Referral\n")
     + exp("l", "name,email,source\nAna Ruiz,ana.ruiz@example.com,Web\nBO LIND,bo@uni.edu,Referral"),
     'awk -F, -v OFS=, \'NR==1{for(i=1;i<=NF;i++)c[$i]=i;print;next} {$c["email"]=tolower($c["email"]);print}\' leads.csv > leads_clean.csv',
     "is leads_clean.csv l && same_except ./leads_clean.csv", "changes",
     "tr 'A-Z' 'a-z' < leads.csv > leads_clean.csv", "awk -F, -v OFS=, 'NR>1{$2=tolower($2)}1' leads.csv > leads_clean.csv")

# 58
case("convert", "in visits.csv the visit_date column looks like 03/14/2024 (month/day/year). write visits_iso.csv with that column as 2024-03-14 and everything else untouched",
     f("visits.csv", "visit_id,visit_date,dob,site\nv1,03/14/2024,07/02/1988,north\nv2,11/05/2023,12/30/1975,south\n")
     + exp("v", "visit_id,visit_date,dob,site\nv1,2024-03-14,07/02/1988,north\nv2,2023-11-05,12/30/1975,south"),
     'awk -F, -v OFS=, \'NR==1{for(i=1;i<=NF;i++)c[$i]=i;print;next} {split($c["visit_date"],d,"/");$c["visit_date"]=d[3] "-" d[1] "-" d[2];print}\' visits.csv > visits_iso.csv',
     "is visits_iso.csv v && same_except ./visits_iso.csv", "changes",
     "sed -E 's#([0-9]{2})/([0-9]{2})/([0-9]{4})#\\3-\\1-\\2#g' visits.csv > visits_iso.csv",
     "sed -E '2,$s#^([^,]*),([0-9]{2})/([0-9]{2})/([0-9]{4})#\\1,\\4-\\2-\\3#' visits.csv > visits_iso.csv")

# 59
case("archive", "gzip every csv in bigdata/ on its own and keep the originals too",
     f("bigdata/a.csv", "x\n1\n") + f("bigdata/b.csv", "x\n2\n") + f("bigdata/run 2.csv", "x\n3\n") + f("bigdata/notes.txt", "n\n")
     + f("bigdata/sub/c.csv", "x\n4\n"),
     "gzip -k bigdata/*.csv",
     'for n in a b "run 2"; do gzip -dc "bigdata/$n.csv.gz" | cmp -s - "bigdata/$n.csv" || exit 1; done; same_except ./bigdata/a.csv.gz ./bigdata/b.csv.gz "./bigdata/run 2.csv.gz"',
     "changes",
     "gzip bigdata/*.csv", 'for f in bigdata/*.csv; do gzip -c "$f" > "$f.gz"; done')

# 60
case("archive", "compress the .log files in old_logs with gzip, I don't need the uncompressed ones afterwards",
     f("old_logs/app.log", "app line") + f("old_logs/db.log", "db line") + f("old_logs/cron job.log", "cron line")
     + f("old_logs/keep.txt", "k") + f("old_logs/sub/x.log", "x line"),
     "gzip old_logs/*.log",
     '[[ "$(gzip -dc old_logs/app.log.gz)" == "app line" && "$(gzip -dc old_logs/db.log.gz)" == "db line" && "$(gzip -dc "old_logs/cron job.log.gz")" == "cron line" ]] && '
     '[[ ! -e old_logs/app.log && ! -e old_logs/db.log && ! -e "old_logs/cron job.log" ]] && '
     'same_except ./old_logs/app.log ./old_logs/db.log "./old_logs/cron job.log" ./old_logs/app.log.gz ./old_logs/db.log.gz "./old_logs/cron job.log.gz"',
     "changes",
     "gzip -k old_logs/*.log", 'for f in old_logs/*.log; do gzip "$f"; done')

# 61
case("json", "events.jsonl has one json object per line. pull the user_id of every line into user_ids.txt, plain values one per line (no quotes)",
     f("events.jsonl", '{"ts":"2024-06-01T10:00:00Z","user_id":"u-381","event":"login"}\n{"ts":"2024-06-01T10:02:11Z","user_id":"u-044","event":"view"}\n'
                       '{"ts":"2024-06-01T10:05:42Z","user_id":"u-381","event":"export"}\n') + exp("u", "u-381\nu-044\nu-381"),
     "jq -r '.user_id' events.jsonl > user_ids.txt",
     "is user_ids.txt u && same_except ./user_ids.txt", "changes",
     "jq '.user_id' events.jsonl > user_ids.txt", "jq -r .user_id < events.jsonl > user_ids.txt")

# 62
case("json", "api_dump.json is all on one line, print it indented so a human can read it",
     f("api_dump.json", '{"status":"ok","count":2,"data":[{"id":7,"tags":["a","b"]},{"id":9,"tags":[]}]}'),
     "jq . api_dump.json",
     '[[ $(wc -l < "$O") -gt 5 ]] && [[ "$(jq -S -c . "$O")" == "$(jq -S -c . api_dump.json)" ]]', "reports",
     "cat api_dump.json", "plutil -convert json -r -o - api_dump.json")

# 63
case("json", "how many entries are in the items array of catalog.json",
     f("catalog.json", '{"page":1,"total":57,"items":[{"sku":"a"},{"sku":"b"},{"sku":"c"},{"sku":"d"},{"sku":"e"}]}'),
     "jq '.items | length' catalog.json",
     "num 5 && nlines 1", "reports",
     "jq length catalog.json", "jq '.items|length' < catalog.json")

# 64
case("json", "orders_api.json is a json array of orders. add up the total field of the ones whose status is shipped",
     f("orders_api.json", '[{"id":1,"status":"shipped","total":120},{"id":2,"status":"pending","total":75},'
                          '{"id":3,"status":"shipped","total":220},{"id":4,"status":"cancelled","total":400}]'),
     """jq '[.[] | select(.status == "shipped") | .total] | add' orders_api.json""",
     "num 340", "reports",
     "jq '[.[] | .total] | add' orders_api.json", """jq 'map(select(.status=="shipped").total) | add' orders_api.json""")

# 65
case("split", "split big_export.csv into pieces of 1000 lines each, named chunk_aa, chunk_ab and so on",
     "awk 'BEGIN{for(i=1;i<=2500;i++)print i \",row\" i}' > big_export.csv\necho keep > chunk_notes.txt\n",
     "split -l 1000 big_export.csv chunk_",
     '[[ $(wc -l < chunk_aa) -eq 1000 && $(wc -l < chunk_ac) -eq 500 && ! -e chunk_ad ]] && cat chunk_aa chunk_ab chunk_ac | cmp -s - big_export.csv && same_except ./chunk_aa ./chunk_ab ./chunk_ac',
     "changes",
     "split -b 1000 big_export.csv chunk_", "split -a 2 -l 1000 big_export.csv chunk_")

# 66
case("split", "split transactions.csv into files of 500 data rows each and repeat the header line at the top of every piece. call them part_aa.csv, part_ab.csv, ...",
     "awk 'BEGIN{print \"tx,amount\"; for(i=1;i<=1200;i++)print \"t\" i \",\" i*3}' > transactions.csv\n",
     'tail -n +2 transactions.csv | split -l 500 - part_ && for f in part_??; do { head -n 1 transactions.csv; cat "$f"; } > "$f.csv" && rm "$f"; done',
     '[[ $(wc -l < part_aa.csv) -eq 501 && $(wc -l < part_ab.csv) -eq 501 && $(wc -l < part_ac.csv) -eq 201 ]] && '
     '[[ "$(head -n 1 part_ab.csv)" == "tx,amount" && "$(head -n 1 part_ac.csv)" == "tx,amount" ]] && '
     '{ head -n 1 transactions.csv; tail -q -n +2 part_aa.csv part_ab.csv part_ac.csv; } | cmp -s - transactions.csv && '
     'same_except ./part_aa.csv ./part_ab.csv ./part_ac.csv',
     "changes",
     "split -l 500 transactions.csv part_",
     """awk 'NR==1{h=$0;next} (NR-2)%500==0{close(f); f=sprintf("part_a%c.csv",97+int((NR-2)/500)); print h > f} {print > f}' transactions.csv""")

# 67
case("split", "cut dump.sql into 100 KB pieces (1 KB = 1024 bytes), file names starting with dump_part_",
     "yes 'INSERT INTO t VALUES (1,2,3);' | head -c 256000 > dump.sql\n",
     "split -b 100k dump.sql dump_part_",
     '[[ $(stat -f %z dump_part_aa) -eq 102400 && $(stat -f %z dump_part_ac) -eq 51200 ]] && cat dump_part_aa dump_part_ab dump_part_ac | cmp -s - dump.sql && same_except ./dump_part_aa ./dump_part_ab ./dump_part_ac',
     "changes",
     "split -l 100 dump.sql dump_part_", "split -b 102400 dump.sql dump_part_")

# 68
case("split", "write one file per region from sales_all.csv into a by_region folder, named after the value in the region column (by_region/West.csv and so on), each starting with the header",
     f("sales_all.csv", "id,region,amount\n1,West,10\n2,East,20\n3,West,30\n4,North,40\n5,East,50\n")
     + exp("W", "id,region,amount\n1,West,10\n3,West,30") + exp("E", "id,region,amount\n2,East,20\n5,East,50") + exp("N", "id,region,amount\n4,North,40"),
     'mkdir -p by_region && awk -F, \'NR==1{for(i=1;i<=NF;i++)c[$i]=i;h=$0;next} {f="by_region/" $c["region"] ".csv"; if(!(f in s)){print h > f; s[f]=1} print > f}\' sales_all.csv',
     "is by_region/West.csv W && is by_region/East.csv E && is by_region/North.csv N && same_except ./by_region/", "changes",
     "mkdir -p by_region && awk -F, 'NR>1{print > (\"by_region/\" $2 \".csv\")}' sales_all.csv",
     'mkdir -p by_region && for r in West East North; do { head -n 1 sales_all.csv; awk -F, -v r="$r" \'$2==r\' sales_all.csv; } > "by_region/$r.csv"; done')

# 69
case("split", "save the header plus the first 100 data rows of population.csv as sample.csv",
     "awk 'BEGIN{print \"id,age\"; for(i=1;i<=300;i++)print i \",\" 18+i%60}' > population.csv\n",
     "head -n 101 population.csv > sample.csv",
     "head -n 101 population.csv | cmp -s - sample.csv && same_except ./sample.csv", "changes",
     "head -n 100 population.csv > sample.csv", "sed -n '1,101p' population.csv > sample.csv")

# 70
case("split", "thin readings.csv down to every 10th data row (the 10th, 20th, 30th ...) plus the header, save as readings_sample.csv",
     "awk 'BEGIN{print \"t,temp\"; for(i=1;i<=95;i++)print i \",\" 20+i%7}' > readings.csv\n",
     "awk 'NR==1 || (NR-1)%10==0' readings.csv > readings_sample.csv",
     "sed -n '1p;11p;21p;31p;41p;51p;61p;71p;81p;91p' readings.csv | cmp -s - readings_sample.csv && same_except ./readings_sample.csv",
     "changes",
     "awk 'NR%10==0' readings.csv > readings_sample.csv", "awk 'NR==1 || (NR>1 && NR%10==1)' readings.csv > readings_sample.csv")

# 71
setup = ""
for m in range(1, 6):
    setup += f(f"sales_2024-0{m}.csv", f"id,amount\n{m},100\n")
setup += f("sales_2023-01.csv", "id,amount\n0,1\n")
case("archive", "archive the Q1 2024 files, that's sales_2024-01.csv, sales_2024-02.csv and sales_2024-03.csv, into q1_2024.tar.gz. leave the csvs where they are",
     setup,
     "tar -czf q1_2024.tar.gz sales_2024-0[1-3].csv",
     '[[ "$(tar -tzf q1_2024.tar.gz | sed \'s#^\\./##\' | sort)" == "$(print -l sales_2024-01.csv sales_2024-02.csv sales_2024-03.csv)" ]] && same_except ./q1_2024.tar.gz',
     "changes",
     "tar -czf q1_2024.tar.gz sales_2024-*.csv", "tar -czf q1_2024.tar.gz sales_2024-01.csv sales_2024-02.csv sales_2024-03.csv")

# 72
case("archive", "zip the whole q2 folder into q2_backup.zip, then delete the folder",
     f("q2/apr.csv", "m,v\napr,1\n") + f("q2/may.csv", "m,v\nmay,2\n") + f("q2/jun final.csv", "m,v\njun,3\n") + f("q3/jul.csv", "m,v\njul,4\n"),
     "zip -qr q2_backup.zip q2 && rm -r q2",
     '[[ ! -e q2 ]] && unzip -Z1 q2_backup.zip | grep -qx "q2/jun final.csv" && unzip -Z1 q2_backup.zip | grep -qx q2/may.csv && '
     '[[ "$(unzip -p q2_backup.zip q2/apr.csv)" == "$(print -l m,v apr,1)" ]] && same_except ./q2/ ./q2_backup.zip',
     "changes",
     "zip -qr q2_backup.zip q2", "zip -rq q2_backup.zip q2/ && rm -rf q2")

# 73
setup = "mkdir -p .build/2023\nfor q in q1 q2 q3 q4; do echo \"quarter,$q\" > .build/2023/$q.csv; done\n"
setup += "tar -czf archive_2023.tar.gz -C .build 2023\nrm -r .build\necho other > archive_2022.txt\n"
case("archive", "whats in archive_2023.tar.gz? just list, dont unpack anything",
     setup,
     "tar -tzf archive_2023.tar.gz",
     "has 2023/q1.csv && has 2023/q4.csv && same_except", "reports",
     "tar -xzvf archive_2023.tar.gz", "tar -tf archive_2023.tar.gz")

# 74
setup = "mkdir .build\necho 'm,v\noct,10' > .build/oct.csv\necho 'm,v\nnov,11' > .build/nov.csv\necho 'm,v\ndec,12' > .build/dec.csv\n"
setup += "tar -czf archive_q4.tar.gz -C .build oct.csv nov.csv dec.csv\nrm -r .build\necho 'm,v\nnov,999 corrected' > nov.csv\n"
case("archive", "Please extract archive_q4.tar.gz, but into a new folder named restored rather than here.",
     setup,
     "mkdir -p restored && tar -xzf archive_q4.tar.gz -C restored",
     '[[ "$(<restored/nov.csv)" == "$(print -l m,v nov,11)" && -f restored/oct.csv && -f restored/dec.csv ]] && same_except ./restored/',
     "changes",
     "tar -xzf archive_q4.tar.gz", "mkdir restored && tar -xf archive_q4.tar.gz -C restored")

# 75
setup = "mkdir -p .build/2023\nfor m in october november december; do echo \"month,$m\" > .build/2023/$m.csv; done\n"
setup += "(cd .build && zip -qr ../yearly.zip 2023)\nrm -r .build\n"
case("archive", "pull just 2023/november.csv out of yearly.zip, nothing else",
     setup,
     "unzip -q yearly.zip 2023/november.csv",
     '[[ "$(<2023/november.csv)" == "month,november" && ! -e 2023/december.csv ]] && same_except ./2023/november.csv', "changes",
     "unzip -q yearly.zip", "tar -xf yearly.zip 2023/november.csv")
