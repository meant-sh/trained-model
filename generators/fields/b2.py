"""Cases 26 to 50: quoted CSV through sqlite3, more named-column work, stated delimiters and positions."""
from lib import H, case, file_is, lines, number, pairs, sq

# 26 quoted CSV, one column
case("csv-quoted", "addresses.csv has quoted fields with commas inside them. give me the city column",
     {"addresses.csv": 'id,street,city_code,city,country\n1,"12 Elm St, Apt 4",SPR,Springfield,US\n2,"Rua A, 9",LIS,Lisbon,PT\n3,"Unit 2, 88 Hay Rd",PER,Perth,AU\n4,7 Oak Ave,BOI,Boise,US'},
     sq("select city from t", ("addresses.csv", "t")),
     lines(["Springfield", "Lisbon", "Perth", "Boise"], headers=["city"]),
     "awk -F, '" + H([("c", "city")]) + "{print $c}' addresses.csv",
     sq("select city from t", ("addresses.csv", "t"), pre=[".headers on"]))

# 27 quoted CSV, sum
case("csv-quoted", "Sum revenue in deals.csv. Company names are quoted and some contain commas.",
     {"deals.csv": 'company,revenue_target,stage,revenue\n"Hart, Lowe and Co",9000,won,4200\nBrightside,1000,won,800\n"Ng, Patel LLP",7000,lost,0\n"Vale, Inc.",2500,won,2600'},
     sq("select sum(revenue) from t", ("deals.csv", "t")),
     number(7600),
     "awk -F, '" + H([("c", "revenue")]) + "{s+=$c}END{print s}' deals.csv",
     sq("select total(revenue) from t", ("deals.csv", "t"), mode="csv"))

# 28 quoted CSV, filter equals
case("csv-quoted", "from clients.csv (quoted csv, names look like \"Doe, Jane\") show the rows where country is NZ",
     {"clients.csv": 'client,billing_country,country,tier\n"Doe, Jane",NZ,AU,gold\n"Tane, Ari",AU,NZ,basic\n"Ruiz, NZ Holdings",US,US,gold\n"Webb, Sam",NZ,NZ,silver'},
     sq("select * from t where country = 'NZ'", ("clients.csv", "t")),
     lines(['"Tane, Ari",AU,NZ,basic', '"Webb, Sam",NZ,NZ,silver'], headers=["client,billing_country,country,tier"]),
     "grep NZ clients.csv",
     sq("select * from t where country = 'NZ'", ("clients.csv", "t"), pre=[".headers on"]))

# 29 quoted CSV, rows per group
case("csv-quoted", "count the rows per category in products.csv; the descriptions are quoted with commas inside",
     {"products.csv": 'sku,description,category,subcategory\nP1,"Lamp, desk, black",lighting,desk\nP2,"Bulb, LED",lighting,bulbs\nP3,"Chair, office",furniture,seating\nP4,"Desk, standing, oak",furniture,desk\nP5,"Cord, 2m",lighting,parts\nP6,Rug,decor,floor'},
     sq("select category, count(*) from t group by category", ("products.csv", "t")),
     pairs({"lighting": 3, "furniture": 2, "decor": 1}, headers=["category,count(*)", "category,count"]),
     "awk -F, 'NR>1{n[$3]++}END{for(k in n)print k\",\"n[k]}' products.csv",
     sq("select count(*), category from t group by category order by 1 desc", ("products.csv", "t")))

# 30 quoted CSV, top N
case("csv-quoted", "the three biggest by population in towns.csv. names are quoted and have commas in them. just the names",
     {"towns.csv": 'name,area_km2,population,population_1990\n"Vila Real, Norte",378,49000,99000\n"Faro, Algarve",202,67000,50000\n"Braga, Minho",183,193000,141000\n"Elvas, Alentejo",631,20000,24000\n"Tomar, Centro",351,36000,43000'},
     sq("select name from t order by population desc limit 3", ("towns.csv", "t")),
     lines(["Braga, Minho", "Faro, Algarve", "Vila Real, Norte"]),
     "sort -t, -k3,3nr towns.csv | head -n 3 | cut -d, -f1",
     "sqlite3 :memory: -cmd '.mode csv' -cmd '.import towns.csv t' -cmd '.mode list' 'select name from t order by population desc limit 3'")

# 31 quoted CSV, sorted with header
M31 = ['title,votes,rating,year', '"Run, Lola, Run",900,7.6,1998', 'Heat,50,8.3,1995', '"Yes, Madam",1200,6.6,1985', '"Me, Myself",75,9.1,2000']
case("csv-quoted", "sort movies.csv by rating high to low with the header kept. titles are quoted and may contain commas",
     {"movies.csv": "\n".join(M31)},
     sq("select * from t order by rating desc", ("movies.csv", "t"), pre=[".headers on"]),
     lines([M31[0], M31[4], M31[2], M31[1], M31[3]]),
     "sort -t, -k3,3nr movies.csv",
     "sqlite3 -csv -header :memory: -cmd '.import movies.csv t' 'select * from t order by rating desc'")

# 32 quoted CSV, count where equal
case("csv-quoted", "how many rows in survey.csv have answer equal to yes? its a quoted csv and the comments have commas",
     {"survey.csv": 'respondent,comment,answer,would_recommend\nr1,"yes, but slow",no,yes\nr2,"fine, thanks",yes,yes\nr3,"no, never",yes,no\nr4,"ok",maybe,yes\nr5,"yes",no,no\nr6,"great, fast, cheap",yes,yes'},
     sq("select count(*) from t where answer = 'yes'", ("survey.csv", "t")),
     number(3),
     "grep -c yes survey.csv",
     sq("select count(*) from t where answer = 'yes'", ("survey.csv", "t"), pre=[".headers on"]))

# 33 quoted CSV, distinct values
case("csv-quoted", "unique values of the dept column in roster.csv. Fields are quoted and some contain commas",
     {"roster.csv": '"person","dept_prev","dept","site"\n"Abe, K.","sales","R&D","Kyoto"\n"Bly, N.","R&D","sales","Leeds"\n"Cho, M.","ops","R&D","Kyoto"\n"Dix, O.","legal","sales","Leeds"\n"Eck, P.","sales","finance, tax","Bonn"'},
     sq("select distinct dept from t", ("roster.csv", "t")),
     lines(["R&D", "sales", "finance, tax"], sort=True, headers=["dept"]),
     "cut -d, -f3 roster.csv | sort -u",
     sq("select dept from t group by dept", ("roster.csv", "t")))

# 34 join and total
case("csv-join", "orders.csv and customers.csv share customer_id. I need the total order amount per customer name",
     {"orders.csv": "order_no,amount,customer_id\n1,40,c3\n2,15,c1\n3,60,c3\n4,5,c2\n5,25,c1",
      "customers.csv": "customer_id,segment,name\nc1,retail,Mira\nc2,retail,Otto\nc3,trade,Pia"},
     sq("select name, sum(amount) from o join c using (customer_id) group by name", ("orders.csv", "o"), ("customers.csv", "c")),
     pairs({"Mira": 40, "Otto": 5, "Pia": 100}, headers=["name,sum(amount)", "name,total", "name,amount"]),
     sq("select customer_id, sum(amount) from o group by customer_id", ("orders.csv", "o")),
     sq("select c.name, sum(o.amount) as total from customers c join orders o on o.customer_id = c.customer_id group by c.name", ("orders.csv", "orders"), ("customers.csv", "customers")))

# 35 average per group
case("csv-named", "average rating per genre in shows.csv",
     {"shows.csv": "show,genre_id,rating,episodes,genre\nArc,2,8,10,drama\nBolt,5,6,24,comedy\nCove,2,9,8,drama\nDune Sea,7,7,6,scifi\nEcho,5,9,12,comedy\nFjord,2,4,10,drama"},
     "awk -F, '" + H([("g", "genre"), ("c", "rating")]) + "{s[$g]+=$c;n[$g]++}END{for(k in s)print k\",\"s[k]/n[k]}' shows.csv",
     pairs({"drama": 7, "comedy": 7.5, "scifi": 7}, headers=["genre,avg(rating)", "genre,rating", "genre,avg"]),
     "awk -F, 'NR>1{s[$2]+=$3;n[$2]++}END{for(k in s)print k\",\"s[k]/n[k]}' shows.csv",
     sq("select genre, avg(rating) from t group by genre", ("shows.csv", "t")))

# 36 count rows where a named column equals
case("csv-named", "how many rows in jobs.csv have state failed",
     {"jobs.csv": "job,last_state,runner,state,note\nj1,failed,r1,ok,\nj2,ok,r2,failed,failed twice\nj3,failed,r1,failed,\nj4,ok,r3,ok,never failed\nj5,failed,r2,ok,"},
     "awk -F, '" + H([("c", "state")]) + "$c==\"failed\"{n++}END{print n+0}' jobs.csv",
     number(2),
     "grep -c failed jobs.csv",
     sq("select count(*) from t where state = 'failed'", ("jobs.csv", "t")))

# 37 below a value, print another named column
case("csv-named", "list the name of every item in catalog.csv where stock is below 10",
     {"catalog.csv": "item_no,stock_min,name,stock,price\n1,20,trowel,8,9\n2,5,rake,31,4\n3,2,hose reel,9,7\n4,50,gloves,120,3\n5,1,wheelbarrow,0,89"},
     "awk -F, '" + H([("c", "stock"), ("n", "name")]) + "$c<10{print $n}' catalog.csv",
     lines(["trowel", "hose reel", "wheelbarrow"]),
     "awk -F, 'NR>1&&$2<10{print $3}' catalog.csv",
     sq("select name from t where stock < 10", ("catalog.csv", "t")))

# 38 two conditions
S38 = "rep,region,amount,quota,region_prev\nann,west,1500,1000,east\nben,east,2000,1000,west\ncyd,west,900,1000,west\ndov,west,1000,2500,north\neve,northwest,4000,1000,west"
case("csv-named", "Show me rows from sales.csv where region is west and amount is at least 1000.",
     {"sales.csv": S38},
     "awk -F, '" + H([("r", "region"), ("a", "amount")], keep=True) + "$r==\"west\"&&$a>=1000' sales.csv",
     lines(["ann,west,1500,1000,east", "dov,west,1000,2500,north"], headers=[S38.split("\n")[0]]),
     "grep west sales.csv | awk -F, '$3>=1000'",
     sq("select * from t where region = 'west' and amount >= 1000", ("sales.csv", "t")))

# 39 filtered rows into a new file
case("csv-edit", "save the rows of leads.csv where source is referral into referral.csv, with the header",
     {"leads.csv": "lead,first_source,contact,source\nL1,referral,ivy@a.example,web\nL2,web,jon@b.example,referral\nL3,ad,kat@c.example,referral\nL4,referral,leo@d.example,ad",
      "referrals_2025.csv": "lead,source\nX1,referral"},
     "awk -F, '" + H([("c", "source")], keep=True) + "$c==\"referral\"' leads.csv > referral.csv",
     file_is("referral.csv", "lead,first_source,contact,source\nL2,web,jon@b.example,referral\nL3,ad,kat@c.example,referral"),
     "grep referral leads.csv > referral.csv",
     "{ head -n 1 leads.csv; awk -F, '" + H([("c", "source")]) + "$c==\"referral\"' leads.csv; } > referral.csv",
     kind="changes", targets=["referral.csv"])

# 40 copy without a named column
case("csv-edit", "make a copy of patients.csv without the dob column, call it patients_nodob.csv",
     {"patients.csv": "mrn,dob_verified,dob,ward\n5001,y,1980-02-11,A\n5002,n,1975-10-30,C\n5003,y,2001-06-05,A"},
     "awk -F, '" + "NR==1{for(i=1;i<=NF;i++)if($i==\"dob\")c=i}{s=\"\";for(i=1;i<=NF;i++)if(i!=c){printf \"%s%s\",s,$i;s=\",\"};print \"\"}' patients.csv > patients_nodob.csv",
     file_is("patients_nodob.csv", "mrn,dob_verified,ward\n5001,y,A\n5002,n,C\n5003,y,A"),
     "cut -d, -f1,3,4 patients.csv > patients_nodob.csv",
     "awk -F, -v OFS=, 'NR==1{for(i=1;i<=NF;i++)if($i==\"dob\")c=i}{for(i=c;i<NF;i++)$i=$(i+1);NF--;print}' patients.csv > patients_nodob.csv",
     kind="changes", targets=["patients_nodob.csv"])

# 41 sorted by a named column into a file
R41 = ["runner,bib,duration,duration_goal", "ines,12,3125,2000", "joao,7,2890,9999", "kofi,31,4410,3000", "luz,4,2950,2900"]
case("csv-edit", "sort runs.csv by duration longest first and write it to sorted.csv, header stays first",
     {"runs.csv": "\n".join(R41), "sorted_old.csv": "runner\nnobody"},
     "awk -F, '" + H([("c", "duration")], keep=True) + "{print $c\",\"$0 | \"sort -t, -k1,1nr | cut -d, -f2-\"}' runs.csv > sorted.csv",
     file_is("sorted.csv", "\n".join([R41[0], R41[3], R41[1], R41[4], R41[2]])),
     "sort -t, -k2,2nr runs.csv > sorted.csv",
     "{ head -n 1 runs.csv; awk -F, '" + H([("c", "duration")]) + "{print $c\",\"$0}' runs.csv | sort -t, -k1,1nr | cut -d, -f2-; } > sorted.csv",
     kind="changes", targets=["sorted.csv"])

# 42 rename a header in a TSV
case("csv-edit", "in samples.tsv, which is tab separated, rename the column conc to concentration",
     {"samples readme.txt": "conc is the measured concentration", "samples.tsv": "sample id\tconc_unit\tconc\tnotes\nS 01\tmg/L\t4.2\tconc ok\nS 02\tmg/L\t0.9\t\nS 03\tug/L\t310\tre-run"},
     "awk -F'\\t' -v OFS='\\t' 'NR==1{for(i=1;i<=NF;i++)if($i==\"conc\")$i=\"concentration\"}1' samples.tsv > samples.tsv.tmp && mv samples.tsv.tmp samples.tsv",
     file_is("samples.tsv", "sample id\tconc_unit\tconcentration\tnotes\nS 01\tmg/L\t4.2\tconc ok\nS 02\tmg/L\t0.9\t\nS 03\tug/L\t310\tre-run"),
     "sed -i '' 's/conc/concentration/' samples.tsv",
     "sed -i '' -E $'1s/(^|\\t)conc(\\t|$)/\\\\1concentration\\\\2/' samples.tsv",
     kind="changes", targets=["samples.tsv"])

# 43 computed column from two named columns
case("csv-edit", "add a column named margin to items.csv equal to price minus cost",
     {"items.csv": "cost_center,item,price,weight,cost\n10,anvil,90,40,55\n10,tongs,24,2,9\n20,bellows,130,6,131",
      "items.csv.bak": "item,margin\nanvil,0"},
     "awk -F, '" + "NR==1{for(i=1;i<=NF;i++){if($i==\"price\")p=i;if($i==\"cost\")k=i};print $0\",margin\";next}{print $0\",\"$p-$k}' items.csv > items.csv.tmp && mv items.csv.tmp items.csv",
     file_is("items.csv", "cost_center,item,price,weight,cost,margin\n10,anvil,90,40,55,35\n10,tongs,24,2,9,15\n20,bellows,130,6,131,-1"),
     "awk -F, 'NR==1{print $0\",margin\";next}{print $0\",\"$3-$1}' items.csv > items.csv.tmp && mv items.csv.tmp items.csv",
     "awk 'BEGIN{FS=OFS=\",\"}NR==1{for(i=1;i<=NF;i++){if($i==\"price\")p=i;if($i==\"cost\")k=i};print $0,\"margin\";next}{print $0,$p-$k}' items.csv > new.csv && mv new.csv items.csv",
     kind="changes", targets=["items.csv"])

# 44 positional drop (contrast set with 13)
case("csv-position", "delete the 2nd column from grid.csv",
     {"grid.csv": "x,second,y,z\n1,9,2,3\n4,9,5,6\n7,9,8,9", "grid_final.csv": "x,y\n0,0"},
     "cut -d, -f1,3- grid.csv > grid.csv.tmp && mv grid.csv.tmp grid.csv",
     file_is("grid.csv", "x,y,z\n1,2,3\n4,5,6\n7,8,9"),
     "cut -d, -f2 grid.csv > grid.csv.tmp && mv grid.csv.tmp grid.csv",
     "awk -F, '{print $1\",\"$3\",\"$4}' grid.csv > g && mv g grid.csv",
     kind="changes", targets=["grid.csv"])

# 45 positional sort, no header (contrast set with 12)
T45 = ["pear,red,30,1", "fig,blue,4,22", "plum,red,112,3", "lime,green,25,40", "kiwi,blue,9,5"]
case("csv-position", "sort table.csv numerically by the 3rd column. there is no header",
     {"table.csv": "\n".join(T45)},
     "sort -t, -k3,3n table.csv",
     lines([T45[1], T45[4], T45[3], T45[0], T45[2]]),
     "sort -t, -k3 table.csv",
     "awk -F, '{print $3\",\"$0}' table.csv | sort -n | cut -d, -f2-")

# 46 whitespace fields, position given
T46 = ["mara 310 b", "noel 95 a", "odin 1200 c", "pete 47 a"]
case("csv-position", "sort scores.txt by the second field, biggest first (fields are separated by spaces)",
     {"scores.txt": "\n".join(T46)},
     "sort -k2,2nr scores.txt",
     lines([T46[2], T46[0], T46[1], T46[3]]),
     "sort -k2,2r scores.txt",
     "sort -t' ' -rn -k2,2 scores.txt")

# 47 semicolon, sum a named column
case("delimiter", "umsatz.csv is semicolon separated. Sum the column called netto",
     {"umsatz.csv": "monat;brutto;netto_vorjahr;netto;kommentar\njan;1190;900;1000;gut, stabil\nfeb;595;700;500;schwach\nmrz;2380;1500;2000;stark, Messe"},
     "awk -F';' '" + H([("c", "netto")]) + "{s+=$c}END{print s}' umsatz.csv",
     number(3500),
     "awk -F';' 'NR>1{s+=$2}END{print s}' umsatz.csv",
     "awk -F';' 'NR==1{for(i=1;i<=NF;i++)if($i==\"netto\")c=i}NR>1{s+=$c}END{print s}' umsatz.csv")

# 48 pipe, filter equals
T48 = "id|owner|title|previous_owner\n1|dana|fix build, again|eli\n2|eli|write docs|dana\n3|dana|rotate keys|dana\n4|dana-m|triage|sam"
case("delimiter", "tasks.psv uses | between fields. Show the rows where owner is dana",
     {"tasks.psv": T48},
     "awk -F'|' '" + H([("c", "owner")], keep=True) + "$c==\"dana\"' tasks.psv",
     lines(["1|dana|fix build, again|eli", "3|dana|rotate keys|dana"], headers=[T48.split("\n")[0]]),
     "grep dana tasks.psv",
     "awk -F'|' 'NR==1{for(i=1;i<=NF;i++)if($i==\"owner\")c=i}NR>1&&$c==\"dana\"' tasks.psv")

# 49 tabs, positions given
case("delimiter", "first and third tab-separated fields of visits.tsv",
     {"visits.tsv": "2026-03-01\tfront desk\tAmy Wu\t14\n2026-03-01\tlab\tBen Oz\t3\n2026-03-02\tfront desk\tCal Ito\t22"},
     "cut -f1,3 visits.tsv",
     lines(["2026-03-01\tAmy Wu", "2026-03-01\tBen Oz", "2026-03-02\tCal Ito"]),
     "awk '{print $1, $3}' visits.tsv",
     "awk -F'\\t' '{print $1\"\\t\"$3}' visits.tsv")

# 50 colon separated, position given
case("delimiter", "accounts.txt is colon separated like a passwd file. print the 7th field of every line",
     {"accounts.txt": "root:*:0:0:System Administrator:/var/root:/bin/sh\nmia:*:501:20:Mia Hall:/Users/mia:/bin/zsh\n_www:*:70:70:World Wide Web Server:/Library/WebServer:/usr/bin/false"},
     "cut -d: -f7 accounts.txt",
     lines(["/bin/sh", "/bin/zsh", "/usr/bin/false"]),
     "cut -d: -f6 accounts.txt",
     "awk -F: '{print $7}' accounts.txt")
