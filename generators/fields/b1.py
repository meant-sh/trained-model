"""Cases 1 to 25: CSV columns by header name with awk, and the positional contrasts."""
from lib import H, case, file_is, lines, number, pairs, sq

# 1 print one named column
case("csv-named", "show me just the email column from contacts.csv",
     {"contacts.csv": "id,name,email_verified,phone,email\n1,Ana Ruiz,yes,555-0101,ana@ruiz.example\n2,Bo Chen,no,555-0102,bo.chen@mail.example\n3,Cy Okafor,yes,555-0103,cy@okafor.example\n4,Di Marsh,no,555-0104,di@marsh.example",
      "contacts_old.csv": "email,id\nold@old.example,9"},
     "awk -F, '" + H([("c", "email")]) + "{print $c}' contacts.csv",
     lines(["ana@ruiz.example", "bo.chen@mail.example", "cy@okafor.example", "di@marsh.example"], headers=["email"]),
     "cut -d, -f3 contacts.csv",
     sq("select email from t", ("contacts.csv", "t")))

# 2 several named columns
case("csv-named", "print sku and price from inventory.csv",
     {"inventory.csv": "price_old,qty,sku,name,price\n12.00,4,A-100,widget,9.5\n3.25,10,B-220,gasket,3.75\n80.00,1,C-301,motor,74",
      "inventory.bak": "sku,price\nZ-1,1"},
     "awk -F, '" + H([("s", "sku"), ("p", "price")]) + "{print $s\",\"$p}' inventory.csv",
     lines(["A-100,9.5", "B-220,3.75", "C-301,74"], sep=True, headers=["sku,price"]),
     "cut -d, -f1,3 inventory.csv",
     sq("select sku, price from t", ("inventory.csv", "t"), pre=[".headers on"]).replace("9.50", "9.50"))

# 3 sum a named column (contrast set with 20 and 21)
case("csv-named", "total of the amount column in payments.csv",
     {"payments.csv": "date,amount_due,payee,amount\n2026-01-03,500,Northwind,120\n2026-01-09,75,Acme,75\n2026-01-15,900,Globex,310\n2026-02-01,40,Acme,40"},
     "awk -F, '" + H([("c", "amount")]) + "{s+=$c}END{print s}' payments.csv",
     number(545),
     "awk -F, 'NR>1{s+=$2}END{print s}' payments.csv",
     sq("select sum(amount) from t", ("payments.csv", "t")))

# 4 average
case("csv-named", "whats the average score in results.csv",
     {"results.csv": "student,max_score,score,grade\nlena,100,82,B\nomar,100,91,A\npriya,100,67,D\nsam,100,74,C"},
     "awk -F, '" + H([("c", "score")]) + "{s+=$c;n++}END{print s/n}' results.csv",
     number(78.5),
     "awk -F, '{s+=$3;n++}END{print s/n}' results.csv",
     sq("select avg(score) from t", ("results.csv", "t")))

# 5 min
case("csv-named", "Lowest temp_c in readings.csv?",
     {"readings.csv": "sensor,temp_f,humidity,temp_c\ns1,68,40,20\ns2,41,55,5\ns3,50,8,10\ns4,104,3,40"},
     "awk -F, '" + H([("c", "temp_c")]) + "NR==2||$c<m{m=$c}END{print m}' readings.csv",
     number(5),
     "cut -d, -f2 readings.csv | sort -n | head -n 1",
     sq("select min(temp_c) from t", ("readings.csv", "t")))

# 6 max
case("csv-named", "what is the highest salary in staff.csv",
     {"staff.csv": "name,salary_band,start_year,salary,bonus\nIvo,7,2019,98000,120000\nJun,9,2012,143000,5000\nKay,4,2023,61000,2000\nLiv,8,2015,99500,9000"},
     "awk -F, '" + H([("c", "salary")]) + "NR==2||$c>m{m=$c}END{print m}' staff.csv",
     number(143000),
     "sort -t, -k4 staff.csv | tail -n 1 | cut -d, -f5",
     sq("select max(salary) from t", ("staff.csv", "t")))

# 7 count distinct
case("csv-named", "how many distinct values are there in the city column of customers.csv",
     {"customers.csv": "cust_id,city_code,name,city,state\n1,PDX,Ana,Portland,OR\n2,PWM,Ben,Portland,ME\n3,SEA,Cal,Seattle,WA\n4,PDX,Dee,Portland,OR\n5,BOI,Eli,Boise,ID\n6,SEA,Fay,Seattle,WA\n7,GEG,Gus,Spokane,WA"},
     "awk -F, '" + H([("c", "city")]) + "!seen[$c]++{n++}END{print n}' customers.csv",
     number(4),
     "cut -d, -f2 customers.csv | sort -u | wc -l",
     sq("select count(distinct city) from t", ("customers.csv", "t")))

# 8 group totals
case("csv-named", "total hours per project from timesheet.csv",
     {"timesheet.csv": "week,person,hours,project,project_lead\n1,ann,8,apollo,raj\n1,bob,5,zephyr,mia\n2,ann,6,zephyr,mia\n2,cat,7,apollo,raj\n3,bob,4,hermes,raj\n3,cat,9,apollo,raj"},
     "awk -F, '" + H([("g", "project"), ("c", "hours")]) + "{t[$g]+=$c}END{for(k in t)print k\",\"t[k]}' timesheet.csv",
     pairs({"apollo": 24, "zephyr": 11, "hermes": 4}, headers=["project,hours", "project,sum(hours)", "hours,project"]),
     "awk -F, 'NR>1{t[$5]+=$3}END{for(k in t)print k\",\"t[k]}' timesheet.csv",
     sq("select project, sum(hours) from t group by project", ("timesheet.csv", "t")))

# 9 filter equals (contrast set with 22)
T9 = "ticket,prev_status,owner,status,title\n101,open,kim,closed,login fails\n102,new,lee,open,open redirect in docs\n103,open,kim,reopened,crash on save\n104,triage,max,open,slow search\n105,open,lee,closed,typo"
case("csv-named", "rows of tickets.csv where status is open",
     {"tickets.csv": T9},
     "awk -F, '" + H([("c", "status")], keep=True) + "$c==\"open\"' tickets.csv",
     lines(["102,new,lee,open,open redirect in docs", "104,triage,max,open,slow search"], headers=[T9.split("\n")[0]]),
     "grep open tickets.csv",
     sq("select * from t where status = 'open'", ("tickets.csv", "t")))

# 10 filter contains
U10 = "uid,backup_email,plan,email\n1,ann@example.org,free,ann@corp.example\n2,bob@home.example,pro,bob@example.org\n3,cy@example.org,pro,cy@example.net\n4,dee@old.example,free,dee@mail.example.org"
case("csv-named", "lines in users.csv whose email contains example.org please",
     {"users.csv": U10},
     "awk -F, '" + H([("c", "email")], keep=True) + "index($c,\"example.org\")' users.csv",
     lines(["2,bob@home.example,pro,bob@example.org", "4,dee@old.example,free,dee@mail.example.org"], headers=[U10.split("\n")[0]]),
     "grep 'example.org' users.csv",
     "awk -F, '" + H([("c", "email")]) + "$c~/example\\.org/' users.csv")

# 11 exceeds
O11 = "order_id,unit_price,quantity,quantity_shipped,item\n9001,60,12,90,bolts\n9002,5,75,10,nuts\n9003,120,50,50,washers\n9004,2,300,0,rivets\n9005,55,8,8,pins"
case("csv-named", "orders.csv rows with quantity over 50",
     {"orders.csv": O11},
     "awk -F, '" + H([("c", "quantity")], keep=True) + "$c>50' orders.csv",
     lines(["9002,5,75,10,nuts", "9004,2,300,0,rivets"], headers=[O11.split("\n")[0]]),
     "awk -F, '$2>50' orders.csv",
     sq("select * from t where quantity > 50", ("orders.csv", "t")))

# 12 sort by a named column, header kept (contrast set with 45)
B12 = "title,pages,year,isbn\nDune,612,1965,9780441172719\nEmma,474,1815,9780141439587\nUlysses,730,1922,9780199535675\nBeloved,324,1987,9781400033416\nKindred,287,1979,9780807083697"
case("csv-named", "sort books.csv by year, keep the header on top",
     {"books.csv": B12},
     "awk -F, '" + H([("c", "year")], keep=True) + "{print $c\",\"$0 | \"sort -t, -k1,1n | cut -d, -f2-\"}' books.csv",
     lines([B12.split("\n")[i] for i in (0, 2, 3, 1, 5, 4)]),
     "sort -t, -k2,2n books.csv",
     sq("select * from t order by year", ("books.csv", "t"), pre=[".headers on"]))

# 13 drop a named column in place (contrast set with 44)
case("csv-edit", "remove the ssn column from employees.csv",
     {"employees.csv": "emp_no,name,ssn_last4,ssn,dept\n1,Ada Park,1234,111-22-1234,eng\n2,Raf Silva,9876,222-33-9876,ops\n3,Mei Tan,4455,333-44-4455,eng",
      "employees_2025.csv": "emp_no,ssn\n1,111-22-1234"},
     "awk -F, '" + "NR==1{for(i=1;i<=NF;i++)if($i==\"ssn\")c=i}{s=\"\";for(i=1;i<=NF;i++)if(i!=c){printf \"%s%s\",s,$i;s=\",\"};print \"\"}' employees.csv > employees.csv.tmp && mv employees.csv.tmp employees.csv",
     file_is("employees.csv", "emp_no,name,ssn_last4,dept\n1,Ada Park,1234,eng\n2,Raf Silva,9876,ops\n3,Mei Tan,4455,eng"),
     "cut -d, -f1,2,4,5 employees.csv > employees.csv.tmp && mv employees.csv.tmp employees.csv",
     "awk -F, -v OFS=, 'NR==1{for(i=1;i<=NF;i++)if($i==\"ssn\")c=i}{for(i=c;i<NF;i++)$i=$(i+1);NF--;print}' employees.csv > t.tmp && mv t.tmp employees.csv",
     kind="changes", targets=["employees.csv"])

# 14 rename a header
case("csv-edit", "rename the qty header to quantity in stock.csv",
     {"stock.csv": "part,qty_reserved,bin,qty\nqty-gauge,2,A1,14\nvalve,0,B7,3\nhose,5,C2,40",
      "stock notes.txt": "qty means on-hand count"},
     "awk -F, -v OFS=, 'NR==1{for(i=1;i<=NF;i++)if($i==\"qty\")$i=\"quantity\"}1' stock.csv > stock.csv.tmp && mv stock.csv.tmp stock.csv",
     file_is("stock.csv", "part,qty_reserved,bin,quantity\nqty-gauge,2,A1,14\nvalve,0,B7,3\nhose,5,C2,40"),
     "sed -i '' 's/qty/quantity/' stock.csv",
     "sed -i '' -E '1s/(^|,)qty(,|$)/\\1quantity\\2/' stock.csv",
     kind="changes", targets=["stock.csv"])

# 15 add a computed column
case("csv-edit", "add a total column to lines.csv that is price times qty",
     {"lines.csv": "line,qty,desc,list_price,price\n1,3,cable,5,4\n2,10,clip,1,0.5\n3,2,panel,150,125",
      "lines_summary.csv": "total\n267"},
     "awk -F, '" + "NR==1{for(i=1;i<=NF;i++){if($i==\"price\")p=i;if($i==\"qty\")n=i};print $0\",total\";next}{print $0\",\"$p*$n}' lines.csv > lines.csv.tmp && mv lines.csv.tmp lines.csv",
     file_is("lines.csv", "line,qty,desc,list_price,price,total\n1,3,cable,5,4,12\n2,10,clip,1,0.5,5\n3,2,panel,150,125,250"),
     "awk -F, 'NR==1{print $0\",total\";next}{print $0\",\"$2*$4}' lines.csv > lines.csv.tmp && mv lines.csv.tmp lines.csv",
     "awk -F, -v OFS=, 'NR==1{for(i=1;i<=NF;i++){if($i==\"price\")p=i;if($i==\"qty\")n=i};$(NF+1)=\"total\";print;next}{$(NF+1)=$p*$n;print}' lines.csv > x && mv x lines.csv",
     kind="changes", targets=["lines.csv"])

# 16 top N by a named column
case("csv-named", "names of the 3 players with the most points in scores.csv",
     {"scores.csv": "rank_last_week,player,games,points,penalty_points\n1,mori,12,88,40\n2,vega,30,97,2\n3,okoye,9,120,0\n4,lindt,25,45,99\n5,arce,14,101,7\n6,zhou,11,9,3"},
     "awk -F, '" + H([("c", "points"), ("p", "player")]) + "{print $c\",\"$p}' scores.csv | sort -t, -k1,1nr | head -n 3 | cut -d, -f2",
     lines(["okoye", "arce", "vega"]),
     "sort -t, -k3,3nr scores.csv | head -n 3 | cut -d, -f2",
     sq("select player from t order by points desc limit 3", ("scores.csv", "t")))

# 17 join two files on a named key
case("csv-join", "please join people.csv with salaries.csv by emp_id, I want see the name and the salary for each",
     {"people.csv": "name,office,emp_id\nNoor,Lisbon,E7\nPablo,Quito,E2\nQuinn,Oslo,E5\nRhea,Lisbon,E9",
      "salaries.csv": "emp_id,grade,salary\nE2,3,51000\nE5,5,78000\nE7,4,64000\nE9,3,52500"},
     sq("select name, salary from p join s using (emp_id)", ("people.csv", "p"), ("salaries.csv", "s")),
     lines(["Noor,64000", "Pablo,51000", "Quinn,78000", "Rhea,52500"], sep=True, sort=True, headers=["name,salary"]),
     "paste -d, people.csv salaries.csv | cut -d, -f1,6",
     "awk -F, 'NR==FNR{if(FNR==1){for(i=1;i<=NF;i++){if($i==\"emp_id\")k=i;if($i==\"salary\")v=i};next}s[$k]=$v;next}FNR==1{for(i=1;i<=NF;i++){if($i==\"emp_id\")k=i;if($i==\"name\")n=i};next}{print $n\",\"s[$k]}' salaries.csv people.csv")

# 18 positional: the request gives the position (contrast set with 1)
case("csv-position", "print the third column of data.csv",
     {"data.csv": "ts,host,latency,third,ok\n10:00,web1,120,x,1\n10:01,web2,95,y,1\n10:02,web1,310,z,0",
      "data.csv.orig": "a,b,c\n1,2,3"},
     "cut -d, -f3 data.csv",
     lines(["120", "95", "310"], headers=["latency"]),
     "awk -F, '" + H([("c", "third")]) + "{print $c}' data.csv",
     "awk -F, '{print $3}' data.csv")

# 19 positional: last field
case("csv-position", "last field of each line in routes.csv",
     {"routes.csv": "LIS,MAD,625\nOSL,ARN,CPH,1040\nYUL,480\nNRT,HND,ICN,PUS,2210"},
     "awk -F, '{print $NF}' routes.csv",
     lines(["625", "1040", "480", "2210"]),
     "cut -d, -f3 routes.csv",
     "sed 's/.*,//' routes.csv")

# 20 no header, position given (contrast set with 3)
case("csv-position", "sum the second column of nums.csv, it has no header row",
     {"nums.csv": "a,14,3\nb,6,100\nc,25,7\nd,5,1"},
     "awk -F, '{s+=$2}END{print s}' nums.csv",
     number(50),
     "awk -F, 'NR>1{s+=$2}END{print s}' nums.csv",
     "cut -d, -f2 nums.csv | paste -sd+ - | bc")

# 21 header present, position given (contrast set with 3)
case("csv-position", "add up the 4th column in ledger.csv (skip the header line)",
     {"ledger.csv": "entry,debit,credit,net,memo\n1,100,0,100,deposit\n2,0,30,-30,fee\n3,250,0,250,sale\n4,0,45,-45,refund"},
     "awk -F, 'NR>1{s+=$4}END{print s}' ledger.csv",
     number(275),
     "awk -F, 'NR>1{s+=$2}END{print s}' ledger.csv",
     "tail -n +2 ledger.csv | cut -d, -f4 | paste -sd+ - | bc")

# 22 no header, filter by position (contrast set with 9)
case("csv-position", "rows in hosts.csv where the 2nd field is down, no header in that file",
     {"hosts.csv": "down-under-1,up,syd\nedge-4,down,fra\ncore-2,up,downtown\ncache-9,down,iad\nlb-1,degraded,iad"},
     "awk -F, '$2==\"down\"' hosts.csv",
     lines(["edge-4,down,fra", "cache-9,down,iad"]),
     "grep down hosts.csv",
     "grep -E '^[^,]*,down,' hosts.csv")

# 23 tab separated, named column
case("delimiter", "sum the bytes column in transfer.tsv (tab separated)",
     {"transfer.tsv": "file name\tbytes_sent\tpeer\tbytes\nq1 report.pdf\t100\tnas\t2048\nphoto 01.jpg\t100\tnas\t512\nnotes.txt\t50\tlaptop\t40"},
     "awk -F'\\t' '" + H([("c", "bytes")]) + "{s+=$c}END{print s}' transfer.tsv",
     number(2600),
     "awk 'NR>1{s+=$4}END{print s}' transfer.tsv",
     sq("select sum(bytes) from t", ("transfer.tsv", "t"), mode="tabs"))

# 24 semicolon stated
case("delimiter", "the file export.csv uses semicolons. print the Betrag column",
     {"export.csv": "Datum;Betrag_Brutto;Empfaenger;Betrag;Waehrung\n01.03.2026;119,00;Stadtwerke;100,00;EUR\n04.03.2026;23,80;Baecker, Sohn;20,00;EUR\n09.03.2026;595,00;Miete;500,00;EUR"},
     "awk -F';' '" + H([("c", "Betrag")]) + "{print $c}' export.csv",
     lines(["100,00", "20,00", "500,00"], headers=["Betrag"]),
     "awk -F, '" + H([("c", "Betrag")]) + "{print $c}' export.csv",
     "awk 'BEGIN{FS=\";\"}NR==1{for(i=1;i<=NF;i++)if($i==\"Betrag\")c=i}{print $c}' export.csv")

# 25 pipe stated
case("delimiter", "members.txt is pipe-delimited with a header; list the values of the tier column",
     {"members.txt": "member|tier_since|tier|notes\nHale, R.|2021|gold|vip\nIto, S.|2024|basic|\nJain, T.|2019|gold|late fees\nKerr, U.|2025|silver|"},
     "awk -F'|' '" + H([("c", "tier")]) + "{print $c}' members.txt",
     lines(["gold", "basic", "gold", "silver"], headers=["tier"]),
     "cut -d'|' -f2 members.txt",
     "awk -F'|' 'NR==1{for(i=1;i<=NF;i++)if($i==\"tier\")c=i}NR>1{print $c}' members.txt")
