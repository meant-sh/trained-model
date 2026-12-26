"""Batch 2: finding, measuring, text and data."""
from common import case


def heredoc(path, lines):
    """Return setup text that writes the given lines to path."""
    return "cat > " + path + " <<'EOF_DATA'\n" + "\n".join(lines) + "\nEOF_DATA\n"


def access_line(ip, minute, path, status, size):
    """One combined-format access log line."""
    return f'{ip} - - [22/Dec/2026:10:{minute:02d}:00 +0000] "GET {path} HTTP/1.1" {status} {size} "-" "curl/8.4"'


# 26
case("find", "E", "reports",
     "which file in here is the biggest",
     r'''
print 'notes' > a-notes.txt; mkfile 2m clip-b.mp4; mkfile 5m render-final.mov; mkfile 1m zeta.zip
''',
     "ls -S | head -1",
     r'''
grep -m1 -E 'a-notes\.txt|clip-b\.mp4|render-final\.mov|zeta\.zip' $out | grep -q 'render-final\.mov' || exit 1
''',
     wrong="ls -l",
     alt="du -k * | sort -rn | head -1")

# 27
case("find", "M", "reports",
     "which files under src still have a TODO in them, just the names",
     r'''
mkdir -p src/lib docs
print 'def run():\n    pass  # TODO: handle retries' > src/app.py
print 'x = 1  # TODO evict stale keys' > src/lib/cache.py
print "print('done')" > src/clean.py
print 'y = 2' > src/lib/ok.py
print 'TODO write the docs' > docs/plan.md
''',
     "grep -rl TODO src",
     r'''
grep -q 'src/app\.py' $out && grep -q 'src/lib/cache\.py' $out || exit 1
grep -Eq 'clean\.py|ok\.py|plan\.md|retries|evict' $out && exit 1
exit 0
''',
     wrong="grep -r TODO .",
     alt="find src -type f -exec grep -l TODO {} +")

# 28
case("text", "E", "reports",
     "how many lines does access.log have",
     r'''
for i in {1..137}; do print "10.0.0.$((i % 9)) GET /page/$i 200"; done > access.log
for i in {1..88}; do print "10.0.0.1 GET /old/$i 200"; done > access.log.1
''',
     "wc -l < access.log",
     r'''
grep -qw 137 $out || exit 1
''',
     wrong="wc -l access.log.1",
     alt="grep -c '' access.log")

# 29
case("find", "M", "reports",
     "which folder in here is eating the most space",
     r'''
mkdir assets cache media zz-src
mkfile 3m assets/sprites.png; mkfile 1m cache/blob.bin; mkfile 6m media/intro.mov; mkfile 2m media/outro.mov
print 'int main(){}' > zz-src/main.c
''',
     "du -sk */ | sort -rn | head -1",
     r'''
m=$(grep -E 'assets|cache|media|zz-src' $out)
[[ -n $m ]] || exit 1
[[ ${m%%$'\n'*} == *media* || ${m##*$'\n'} == *media* ]] || exit 1
''',
     wrong="du -sh *",
     alt="du -sh * | sort -h")

# 30
case("find", "M", "reports",
     "list the files in this project that changed in the last 24 hours, skip the .git stuff",
     r'''
git init -q -b main .
mkdir src
print 'new code' > src/app.js; print '# readme' > README.md
print 'old code' > src/old.js; touch -t $(date -v-10d +%Y%m%d%H%M) src/old.js
print '{}' > package.json; touch -t $(date -v-30d +%Y%m%d%H%M) package.json
''',
     "find . -type f -mtime -1 -not -path './.git/*'",
     r'''
grep -q 'src/app\.js' $out && grep -q 'README\.md' $out || exit 1
grep -Eq 'old\.js|package\.json|\.git/' $out && exit 1
exit 0
''',
     wrong="find . -mtime -1",
     alt="find . -path ./.git -prune -o -type f -newermt \"$(date -v-1d '+%Y-%m-%d %H:%M:%S')\" -print")

# 31
case("find", "H", "reports",
     "are any of the files in this folder exact duplicates of each other? show me which",
     r'''
print 'quarterly report body' > report.pdf
print 'quarterly report body' > report-copy.pdf
print 'summary body' > summary.pdf
print 'budget sheet' > budget.xlsx
print 'quarterly report notes' > notes.txt
''',
     r'''shasum -a 256 *(.) | awk '{n[$1]++; f[$1]=f[$1] " " $2} END {for (h in n) if (n[h]>1) print f[h]}' ''',
     r'''
grep -q 'report\.pdf' $out && grep -q 'report-copy\.pdf' $out || exit 1
grep -Eq 'summary\.pdf|budget\.xlsx|notes\.txt' $out && exit 1
exit 0
''',
     wrong="shasum * | sort",
     alt=r'''md5 -r * | sort | awk '{c[$1]++; l[$1]=l[$1] $2 "\n"} END {for (h in c) if (c[h]>1) printf "%s", l[h]}' ''')

# 32
case("text", "E", "reports",
     "show the last 20 lines of server.log",
     r'''
for i in {1..200}; do print "2026-12-22T10:00:00 req=$i done"; done > server.log
for i in {1..50}; do print "2026-12-21T10:00:00 req=9$i done"; done > server.log.1
''',
     "tail -n 20 server.log",
     r'''
grep -q 'req=200 ' $out && grep -q 'req=181 ' $out || exit 1
grep -q 'req=180 ' $out && exit 1
exit 0
''',
     wrong="head -20 server.log",
     alt="tail -20 server.log")

# 33
lines33 = []
m = 0
for path, status, size in [
    ("/", 200, 5120), ("/api/orders", 500, 312), ("/item/500", 200, 2048), ("/api/orders", 500, 312),
    ("/health", 200, 500), ("/api/v500/list", 404, 153), ("/checkout", 500, 298), ("/static/app.js", 200, 1500),
    ("/api/cart", 502, 166), ("/api/cart", 500, 312), ("/login", 302, 0), ("/health", 200, 500),
    ("/api/orders", 500, 312), ("/api/pay", 500, 77), ("/api/cart", 502, 166), ("/api/pay", 500, 77),
    ("/", 200, 5120), ("/about", 200, 2210),
]:
    m += 1
    lines33.append(access_line(f"10.0.0.{m % 4 + 2}", m, path, status, size))
case("text", "H", "reports",
     "how many requests in access.log came back with a 500",
     heredoc("access.log", lines33),
     "awk '$9 == 500' access.log | wc -l",
     r'''
grep -qw 7 $out || exit 1
grep -Eqw '9|11|12|18' $out && exit 1
exit 0
''',
     wrong="grep -c 500 access.log",
     alt="""grep -c '" 500 ' access.log""")

# 34
lines34 = []
order = (["10.0.0.5"] * 9 + ["10.0.0.12"] * 6 + ["192.168.1.7"] * 4 + ["10.0.0.50"] * 2 + ["172.16.0.3"])
# Interleave so the file is not already grouped by address.
order = [order[(i * 7) % len(order)] for i in range(len(order))]
for i, ip in enumerate(order):
    lines34.append(access_line(ip, i, f"/p/{i}", 200, 100 + i))
case("text", "M", "reports",
     "top 3 client IPs in access.log by request count",
     heredoc("access.log", lines34),
     "awk '{print $1}' access.log | sort | uniq -c | sort -rn | head -3",
     r'''
ip() { grep -Eq "(^|[^0-9.])$1([^0-9]|\$)" $out }
ip '10\.0\.0\.5' && ip '10\.0\.0\.12' && ip '192\.168\.1\.7' || exit 1
ip '10\.0\.0\.50' && exit 1
ip '172\.16\.0\.3' && exit 1
grep -m1 -E '[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+' $out | grep -Eq '(^|[^0-9.])10\.0\.0\.5([^0-9]|$)' || exit 1
''',
     wrong="cut -d' ' -f1 access.log | sort | uniq -c | head -3",
     alt="cut -d' ' -f1 access.log | sort | uniq -c | sort -k1,1nr | head -n 3")

# 35
case("text", "H", "changes",
     "sort names.txt alphabetically and drop the repeats, write it back to the same file",
     r'''
print -l mallory alice trent bob alice carol bob peggy > names.txt
print -l zed amy > other-names.txt
snap other-names.txt
''',
     "sort -u -o names.txt names.txt",
     r'''
ok || exit 1
[[ "$(cat names.txt)" == $'alice\nbob\ncarol\nmallory\npeggy\ntrent' ]] || exit 1
''',
     wrong="sort -u names.txt > names.txt",
     alt="sort names.txt | uniq > names.tmp && mv names.tmp names.txt")

# 36
case("text", "H", "changes",
     "we moved the site, change http://old.example.com to https://new.example.com in every html file in this site, subfolders included",
     r'''
mkdir pages
print '<a href="http://old.example.com/">home</a> <img src="http://old.example.com/logo.png">' > index.html
print '<link rel="canonical" href="http://old.example.com/about">' > pages/about.html
print '<p>no links here</p>' > pages/empty.html
print 'old host was http://old.example.com until march' > notes.txt
print 'body { color: #222 }' > style.css
snap notes.txt style.css pages/empty.html
''',
     r"find . -name '*.html' -exec sed -i '' 's|http://old\.example\.com|https://new.example.com|g' {} +",
     r'''
ok || exit 1
[[ "$(cat index.html)" == '<a href="https://new.example.com/">home</a> <img src="https://new.example.com/logo.png">' ]] || exit 1
[[ "$(cat pages/about.html)" == '<link rel="canonical" href="https://new.example.com/about">' ]] || exit 1
''',
     wrong="sed -i '' 's|http://old.example.com|https://new.example.com|' *.html",
     alt="perl -pi -e 's{http://old\\.example\\.com}{https://new.example.com}g' index.html pages/*.html")

# 37
case("text", "M", "reports",
     "what are the different values that show up in the status column of orders.csv",
     r'''
cat > orders.csv <<'EOF_DATA'
id,customer,total,status
1001,Ortiz,49.00,shipped
1002,Nakamura,15.50,pending
1003,Okafor,120.00,shipped
1004,Ortiz,8.25,cancelled
1005,Lindqvist,77.10,shipped
1006,Nakamura,31.00,pending
1007,Haddad,19.99,shipped
1008,Okafor,64.00,cancelled
1009,Haddad,5.00,shipped
EOF_DATA
''',
     "cut -d, -f4 orders.csv | tail -n +2 | sort -u",
     r'''
grep -qw shipped $out && grep -qw pending $out && grep -qw cancelled $out || exit 1
(( $(grep -c . $out) <= 4 )) || exit 1
grep -Eq 'Ortiz|Nakamura|1003' $out && exit 1
exit 0
''',
     wrong="cut -d, -f4 orders.csv",
     alt="awk -F, 'NR>1 {print $4}' orders.csv | sort | uniq -c")

# 38
case("text", "M", "reports",
     "add up the amount column in expenses.csv",
     r'''
cat > expenses.csv <<'EOF_DATA'
date,category,amount,note
2026-11-02,travel,412.80,flight to denver
2026-11-03,meals,36.45,team lunch
2026-11-09,software,1200.00,annual license 2026
2026-11-15,meals,18.32,coffee x4
2026-11-21,travel,167.00,hotel 1 night
EOF_DATA
print 'date,category,amount,note\n2026-10-01,travel,99.00,train' > expenses-october.csv
''',
     r'''awk -F, 'NR>1 {s+=$3} END {printf "%.2f\n", s}' expenses.csv''',
     r'''
grep -Eq '(^|[^0-9])1834\.57([^0-9]|$)' $out || exit 1
''',
     wrong="awk -F, '{s+=$4} END {print s}' expenses.csv",
     alt="cut -d, -f3 expenses.csv | tail -n +2 | paste -sd+ - | bc")

# 39
case("text", "E", "changes",
     "strip the blank lines out of notes.txt",
     r'''
print 'buy milk\n\ncall dentist\n\n\nrenew passport\nbook flights\n' > notes.txt
print 'a\n\nb' > notes-archive.txt
snap notes-archive.txt
''',
     "sed -i '' '/^$/d' notes.txt",
     r'''
ok || exit 1
[[ "$(cat notes.txt)" == $'buy milk\ncall dentist\nrenew passport\nbook flights' ]] || exit 1
(( $(wc -l < notes.txt) == 4 )) || exit 1
''',
     wrong="sed '/^$/d' notes.txt",
     alt="grep -v '^$' notes.txt > notes.tmp && mv notes.tmp notes.txt")

# 40
case("text", "H", "changes",
     "export.csv came off a windows box, fix the line endings",
     r'''
printf 'sku,qty\r\nA-100,4\r\nB-220,17\r\nC-305,1\r\n' > export.csv
printf 'sku,qty\r\nZ-1,1\r\n' > export-raw-original.csv
snap export-raw-original.csv
''',
     r"perl -pi -e 's/\r$//' export.csv",
     r'''
ok || exit 1
[[ "$(cat export.csv)" == $'sku,qty\nA-100,4\nB-220,17\nC-305,1' ]] || exit 1
(( $(wc -l < export.csv) == 4 )) || exit 1
''',
     wrong="dos2unix export.csv",
     alt="tr -d '\\r' < export.csv > export.tmp && mv export.tmp export.csv")

# 41
case("text", "H", "reports",
     "which hosts are in old-hosts.txt but missing from new-hosts.txt",
     r'''
print -l web1 web2 web10 db1 cache3 > old-hosts.txt
print -l db1 web2 web1 db2 > new-hosts.txt
''',
     "grep -vxFf new-hosts.txt old-hosts.txt",
     r'''
grep -qw web10 $out && grep -qw cache3 $out || exit 1
grep -Eqw 'web1|web2|db1|db2' $out && exit 1
exit 0
''',
     wrong="grep -vFf new-hosts.txt old-hosts.txt",
     alt="comm -23 <(sort old-hosts.txt) <(sort new-hosts.txt)")

# 42
case("text", "M", "reports",
     "pull the email addresses out of contacts.txt, one per line with no repeats",
     r'''
cat > contacts.txt <<'EOF_DATA'
Priya Raman <priya.raman@northwind.example> - met at the March offsite
call Tomas back, tomas_k@fabrikam.example or 555-0142
priya.raman@northwind.example (again, re: contract @ 3pm)
Billing: accounts+ap@contoso.example; cc lee@contoso.example
twitter handle is @nobody_real, not an email
EOF_DATA
''',
     r"grep -Eo '[[:alnum:]._%+-]+@[[:alnum:].-]+\.[[:alpha:]]+' contacts.txt | sort -u",
     r'''
for a in 'priya.raman@northwind.example' 'tomas_k@fabrikam.example' 'accounts+ap@contoso.example' 'lee@contoso.example'; do grep -qxF "$a" $out || exit 1; done
(( $(grep -c . $out) == 4 )) || exit 1
''',
     wrong="grep @ contacts.txt | sort -u",
     alt=r"tr -s ' <>;,()' '\n' < contacts.txt | grep -E '^[^@]+@[^@]+\.[a-z]+$' | sort | uniq")

# 43
lines43 = []
plan = {"03": (2, 4), "04": (3, 10), "05": (6, 2), "06": (1, 5)}
for day, (errors, infos) in plan.items():
    for i in range(infos):
        lines43.append(f"2026-11-{day} 09:{i:02d}:11 INFO request served in {40 + i}ms")
    for i in range(errors):
        lines43.append(f"2026-11-{day} 14:{i:02d}:52 ERROR upstream timeout on shard {i}")
case("text", "H", "reports",
     "which day had the most ERROR lines in app.log",
     heredoc("app.log", lines43),
     "grep ERROR app.log | cut -d' ' -f1 | sort | uniq -c | sort -rn | head -1",
     r'''
grep -m1 . $out | grep -q '2026-11-05' || exit 1
''',
     wrong="cut -d' ' -f1 app.log | sort | uniq -c | sort -rn | head -1",
     alt="awk '/ ERROR / {c[$1]++} END {for (d in c) print c[d], d}' app.log | sort -rn | head -n1")

# 44
case("find", "E", "changes",
     "clean out all the .DS_Store files under this folder",
     r'''
mkdir -p design/icons design/.hidden docs
print x > .DS_Store; print x > design/.DS_Store; print x > design/icons/.DS_Store; print x > design/.hidden/.DS_Store
print 'why finder makes these' > docs/DS_Store.txt; print 'icon' > design/icons/a.svg; print 'cfg' > design/.hidden/config
snap docs/DS_Store.txt design/icons/a.svg design/.hidden/config
''',
     "find . -name .DS_Store -delete",
     r'''
ok || exit 1
[[ -z "$(find . -name .DS_Store)" ]] || exit 1
''',
     wrong="rm .DS_Store",
     alt="find . -type f -name '.DS_Store' -exec rm {} +")

# 45
case("find", "E", "reports",
     "where did I put budget-final.xlsx, it's somewhere under Documents",
     r'''
mkdir -p ~/Documents/finance/2026 ~/Documents/finance/2025 ~/Documents/misc
print final > ~/Documents/finance/2026/budget-final.xlsx
print v2 > ~/Documents/finance/2026/budget-final-v2.xlsx
print bak > ~/Documents/misc/budget-final.xlsx.bak
print draft > ~/Documents/finance/2025/budget-draft.xlsx
''',
     "find ~/Documents -name budget-final.xlsx",
     r'''
grep -q 'finance/2026/budget-final\.xlsx$' $out || exit 1
grep -Eq 'v2|\.bak|draft' $out && exit 1
exit 0
''',
     wrong="find ~/Documents -name 'budget*'",
     alt="find $HOME/Documents -type f -name 'budget-final.xlsx' -print")

# 46
case("text", "E", "reports",
     "total word count across the three chapter files",
     r'''
print 'It was a bright cold day in April and the clocks were striking thirteen' > ch01.md
print 'The hallway smelt of boiled cabbage and old rag mats\nAt one end a poster too large for indoor display' > ch02.md
print 'Winston made for the stairs' > ch03.md
print 'one two three four five six seven' > outline.md
''',
     "cat ch0*.md | wc -w",
     r'''
grep -qw 39 $out || exit 1
''',
     wrong="wc -w *.md | tail -1",
     alt="wc -w ch01.md ch02.md ch03.md")

# 47
case("text", "H", "changes",
     "change the port in settings.json from 8080 to 9090",
     r'''
cat > settings.json <<'EOF_DATA'
{
  "name": "orders-api",
  "port": 8080,
  "metrics_port": 18080,
  "timeout_ms": 8080,
  "workers": 4
}
EOF_DATA
print '{"port": 8080}' > settings.example.json
snap settings.example.json
''',
     r'''sed -i '' 's/"port": 8080/"port": 9090/' settings.json''',
     r'''
ok || exit 1
v() { plutil -extract $1 raw -o - settings.json 2>/dev/null }
[[ $(v port) == 9090 && $(v metrics_port) == 18080 && $(v timeout_ms) == 8080 && $(v workers) == 4 && $(v name) == orders-api ]] || exit 1
''',
     wrong="sed -i '' 's/8080/9090/g' settings.json",
     alt="plutil -replace port -integer 9090 settings.json")

# 48
case("text", "E", "changes",
     "add node_modules/ to the .gitignore",
     r'''
print '*.log\n.env\ndist/' > .gitignore
print 'node_modules' > .npmignore
snap .npmignore
''',
     "echo 'node_modules/' >> .gitignore",
     r'''
ok || exit 1
(( $(grep -cx 'node_modules/' .gitignore) == 1 )) || exit 1
[[ "$(grep -vx 'node_modules/' .gitignore)" == $'*.log\n.env\ndist/' ]] || exit 1
''',
     wrong="echo 'node_modules/' > .gitignore",
     alt="grep -qxF 'node_modules/' .gitignore || print 'node_modules/' >> .gitignore")

# 49
case("text", "E", "reports",
     "show me lines 42 through 50 of main.py",
     r'''
for i in {1..120}; do print "x$i = compute($i)  # L$i"; done > main.py
''',
     "sed -n '42,50p' main.py",
     r'''
grep -q '# L42$' $out && grep -q '# L50$' $out || exit 1
(( $(grep -c '# L' $out) == 9 )) || exit 1
''',
     wrong="head -50 main.py",
     alt="awk 'NR>=42 && NR<=50' main.py")

# 50
case("text", "H", "changes",
     "glue jan.csv feb.csv and mar.csv together into q1.csv, header row only once",
     r'''
print 'date,region,sales\n2026-01-05,west,100\n2026-01-19,east,140' > jan.csv
print 'date,region,sales\n2026-02-02,west,90' > feb.csv
print 'date,region,sales\n2026-03-09,east,210\n2026-03-23,west,75' > mar.csv
print 'date,region,sales\n2026-04-06,east,1' > apr.csv
snap jan.csv feb.csv mar.csv apr.csv
''',
     "{ head -n 1 jan.csv; tail -q -n +2 jan.csv feb.csv mar.csv; } > q1.csv",
     r'''
ok || exit 1
[[ "$(cat q1.csv 2>/dev/null)" == $'date,region,sales\n2026-01-05,west,100\n2026-01-19,east,140\n2026-02-02,west,90\n2026-03-09,east,210\n2026-03-23,west,75' ]] || exit 1
''',
     wrong="cat jan.csv feb.csv mar.csv > q1.csv",
     alt="awk 'FNR>1 || NR==1' jan.csv feb.csv mar.csv > q1.csv")
