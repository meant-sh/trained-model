from lib import *

FIRST_OR_LAST = "{ grep -v '^total' %s | head -1; tail -1 %s } | " % (O, O)

# 26
case('find', 'hard', 'reports', 'which folder directly inside projects is using the most disk space',
     'mkdir -p projects/api projects/mobile/assets projects/web\necho small > projects/api/a.txt\n'
     'head -c 3000000 /dev/zero > projects/mobile/assets/img.bin\nhead -c 1000000 /dev/zero > projects/web/bundle.bin\n'
     'head -c 5000000 /dev/zero > projects/dump.sql\n',
     'du -sk projects/*/ | sort -n | tail -1', [FIRST_OR_LAST + 'grep -q mobile', on('dump.sql')],
     wrong='du -sh projects/* | sort -h | tail -1', alt='du -sk projects/*/ | sort -rn | head -1')

# 27
log = ''.join('2026-03-01 10:00:%02d event %02d\n' % (i, i) for i in range(1, 21))
case('find', 'easy', 'reports', 'show me the last 5 lines of server.log',
     mk({'server.log': log, 'server.log.old': 'event 99\n'}), 'tail -n 5 server.log',
     [oh('event %02d' % i) for i in range(16, 21)] + [on('event 15'), on('event 99')],
     wrong='head -5 server.log', alt='tail -5 server.log')

# 28
case('find', 'medium', 'reports', 'find the files bigger than 1 MB anywhere under this folder',
     'mkdir -p media db\necho hi > notes.txt\nhead -c 2500000 /dev/zero > media/clip.mov\n'
     'head -c 1600000 /dev/zero > db/dump.sql\nhead -c 900000 /dev/zero > media/thumb.jpg\n',
     'find . -type f -size +1M', [oh('clip.mov'), oh('dump.sql'), on('thumb.jpg'), on('notes.txt')],
     wrong='find . -type f -size +1', alt='find . -type f -size +1024k')

# 29
f = {'a/report.pdf': 'PDF quarterly numbers 2026', 'b/report-copy.pdf': 'PDF quarterly numbers 2026',
     'c/other.pdf': 'PDF something else entirely', 'd/logo.png': 'PNG blue logo', 'e/logo.png': 'PNG red logo'}
case('find', 'hard', 'reports',
     'are there duplicate files under here? show me the files whose contents are identical to another file',
     mk(f),
     "find . -type f -exec md5 -r {} + | sort | awk '{c[$1]++; l[$1]=l[$1] $0 \"\\n\"} END{for(h in c) if(c[h]>1) printf \"%s\", l[h]}'",
     [oh('a/report.pdf'), oh('b/report-copy.pdf'), on('other.pdf'), on('logo.png')],
     wrong='find . -type f | xargs -n1 basename | sort | uniq -d',
     alt="find . -type f -exec shasum {} + | sort | awk 'NR>1 && $1==p {print q; print $2} {p=$1; q=$2}'")

# 30
py = lambda n: ''.join('x%d = %d\n' % (i, i) for i in range(n))
f = {'src/a.py': py(10), 'src/pkg/b.py': py(7), 'src/c.txt': py(5), 'tests/t.py': py(4)}
case('find', 'medium', 'reports',
     'how many lines of python are there in total in the src folder, including its subfolders',
     mk(f), "find src -name '*.py' -exec cat {} + | wc -l", [num(17)],
     wrong='wc -l src/*.py', alt='cat src/**/*.py | wc -l')

# 31
case('find', 'easy', 'reports', 'what kind of file is mystery.bin',
     b64file('mystery.bin', png(40, 30)) + 'echo text > mystery.txt\n', 'file mystery.bin', ["grep -qi png %s" % O],
     wrong='ls -l mystery.bin', alt='file -b mystery.bin')

# 32
sizes = {'data/raw.bin': 900000, 'media/a.mov': 700000, 'media/sub/b.mov': 500000, 'logs/x.log': 300000,
         'y.zip': 200000, 'z.dat': 100000}
case('find', 'hard', 'reports',
     'show the 5 biggest files anywhere under this folder with their sizes, biggest first',
     'mkdir -p data media/sub logs\necho tiny > small.txt\n'
     + ''.join('head -c %d /dev/zero > %s\n' % (s, p) for p, s in sizes.items()),
     'find . -type f -exec du -k {} + | sort -rn | head -5',
     ['[[ "$(grep -oE \'(raw\\.bin|a\\.mov|b\\.mov|x\\.log|y\\.zip|z\\.dat|small\\.txt)\' %s | tr "\\n" " ")" == '
      '"raw.bin a.mov b.mov x.log y.zip " ]]' % O, "grep -Eq '[0-9]' %s" % O],
     wrong='ls -lS | head -5', alt='find . -type f -exec ls -lS {} + | head -5')

# 33
f = {'draft.md': 'fresh', 'img/new.png': 'fresh png', 'old.md': 'old', 'week.md': 'few days old'}
case('find', 'medium', 'reports', 'which files under here were modified in the last 24 hours',
     mk(f) + 'touch -t $(date -v-3H +%Y%m%d%H%M) img/new.png\ntouch -t 202503010900 old.md\n'
     'touch -t $(date -v-3d +%Y%m%d%H%M) week.md\n',
     'find . -type f -mtime -1', [oh('draft.md'), oh('new.png'), on('old.md'), on('week.md')],
     wrong='find . -type f -mtime -7', alt='find . -type f -mtime -24h')

# 34
orders = 'order_id,customer,total\n' + ''.join('A%d,cust%c,%d.50\n' % (1000 + i, 97 + i % 26, 100 + i) for i in range(1, 37))
case('text', 'medium', 'reports', 'how many rows of data are in orders.csv, not counting the header line',
     mk({'orders.csv': orders, 'orders-2025.csv': 'order_id,customer,total\nB1,x,1\n'}),
     'sed 1d orders.csv | wc -l', [num(36)], wrong='wc -l orders.csv', alt='tail -n +2 orders.csv | wc -l')

# 35
cfg = ('api: http://old.example.com/v1\nmirrors: [http://old.example.com/a, http://old.example.com/b]\n'
       'docs: http://docs.example.com\ntimeout: 30\n')
f = {'config.yml': cfg, 'config.yml.sample': 'api: http://old.example.com/v1\n'}
case('text', 'medium', 'changes',
     'replace every http://old.example.com with https://new.example.com in config.yml',
     mk(f), "sed -i '' 's|http://old.example.com|https://new.example.com|g' config.yml",
     [has('config.yml', cfg.replace('http://old.example.com', 'https://new.example.com'))] + keep(f, 'config.yml.sample'),
     wrong="sed -i '' 's|http://old.example.com|https://new.example.com|' config.yml",
     alt="perl -pi -e 's{http://old\\.example\\.com}{https://new.example.com}g' config.yml")

# 36
users = ('name,email\nAna,ana@gmail.com\nBen,ben@acme.io\nCho,cho@gmail.com\nDee,dee@yahoo.com\nEli,eli@gmail.com\n'
         'Fay,fay@acme.io\nGus,gus@gmail.com\nHal,hal@acme.io\nIda,ida@gmail.com\n')
DOMAINS = '[[ "$(grep -oE \'(gmail\\.com|acme\\.io|yahoo\\.com)\' %s | tr "\\n" " ")" == "gmail.com acme.io yahoo.com " ]]' % O
case('text', 'hard', 'reports',
     'list the email domains in users.csv with how many users each one has, most common first',
     mk({'users.csv': users}), "cut -d, -f2 users.csv | tail -n +2 | cut -d@ -f2 | sort | uniq -c | sort -rn",
     [DOMAINS, "grep -F gmail.com %s | grep -qw 5" % O, "grep -F acme.io %s | grep -qw 3" % O],
     wrong="cut -d, -f2 users.csv | cut -d@ -f2 | sort | uniq -c | sort -n",
     alt="awk -F'[,@]' 'NR>1{c[$3]++} END{for(d in c) print c[d], d}' users.csv | sort -rn")

# 37
f = {'names.txt': 'mara\nzed\nbasil\nolive\nanton\n'}
case('text', 'easy', 'changes', 'sort names.txt alphabetically and save the result as sorted.txt',
     mk(f), 'sort names.txt > sorted.txt', [has('sorted.txt', 'anton\nbasil\nmara\nolive\nzed\n')] + keep(f),
     wrong='sort -r names.txt > sorted.txt', alt='sort -o sorted.txt names.txt')

# 38
f = {'emails.txt': 'zoe@x.io\nadam@x.io\nzoe@x.io\nmia@x.io\nadam@x.io\nbob@x.io\n', 'emails-backup.txt': 'zoe@x.io\nzoe@x.io\n'}
case('text', 'hard', 'changes',
     'remove the duplicate lines from emails.txt, keep the first of each and keep them in the same order',
     mk(f), "awk '!seen[$0]++' emails.txt > emails.tmp && mv emails.tmp emails.txt",
     [has('emails.txt', 'zoe@x.io\nadam@x.io\nmia@x.io\nbob@x.io\n')] + keep(f, 'emails-backup.txt'),
     wrong='sort -u emails.txt -o emails.txt', alt="perl -ni -e 'print unless $s{$_}++' emails.txt")

# 39
sales = ('date,region,amount\n2026-01-03,north,500\n2026-01-04,south,320\n2026-01-09,north,700\n2026-01-11,east,150\n'
         '2026-01-15,south,940\n2026-01-20,west,410\n2026-01-22,east,1790\n')
case('text', 'medium', 'reports', 'add up the amount column in sales.csv',
     mk({'sales.csv': sales}), "awk -F, 'NR>1{s+=$3} END{print s}' sales.csv", [num(4810)],
     wrong="awk -F, '{s+=$2} END{print s}' sales.csv", alt="tail -n +2 sales.csv | cut -d, -f3 | paste -sd+ - | bc")

# 40
REGION = "grep -i %s %s | grep -Eq '(^|[^0-9])%d([^0-9]|$)'"
case('text', 'hard', 'reports', 'whats the total amount for each region in sales.csv',
     mk({'sales.csv': sales}), "awk -F, 'NR>1{s[$2]+=$3} END{for(r in s) print r, s[r]}' sales.csv",
     [REGION % (r, O, t) for r, t in (('north', 1200), ('south', 1260), ('east', 1940), ('west', 410))],
     wrong="awk -F, 'NR>1{s[$2]++} END{for(r in s) print r, s[r]}' sales.csv",
     alt='for r in north south east west; do echo $r $(grep ",$r," sales.csv | cut -d, -f3 | paste -sd+ - | bc); done')

# 41
applog = ('10:00 INFO start\n10:01 ERROR db timeout\n10:02 WARN slow query\n10:03 ERROR disk full\n10:04 INFO done\n'
          '10:05 ERROR auth failed\n')
case('text', 'easy', 'reports', 'show the lines in app.log that contain ERROR',
     mk({'app.log': applog, 'other.log': '09:00 ERROR from another log\n'}), 'grep ERROR app.log',
     [oh('db timeout'), oh('disk full'), oh('auth failed'), on('WARN slow'), on('INFO start'), on('another log')],
     wrong='grep ERROR *.log', alt="awk '/ERROR/' app.log")

# 42 and 43 share one access log
rows = [('10.0.0.7', 200), ('10.0.0.2', 404), ('10.0.0.7', 200), ('10.0.0.9', 500), ('10.0.0.2', 200),
        ('10.0.0.7', 404), ('10.0.0.4', 200), ('10.0.0.9', 200), ('10.0.0.7', 500), ('10.0.0.2', 404), ('10.0.0.7', 200)]
access = ''.join('%s - - [02/Mar/2026:10:00:%02d +0000] "GET /page/%c HTTP/1.1" %d %d\n' % (ip, i, 97 + i, st, 5120 + 37 * i)
                 for i, (ip, st) in enumerate(rows))
STATUS = "grep -w %d %s | grep -Eq '(^|[^0-9])%d([^0-9]|$)'"
case('text', 'medium', 'reports', 'how many times does each http status code appear in access.log',
     mk({'access.log': access}), "awk '{print $9}' access.log | sort | uniq -c",
     [STATUS % (200, O, 6), STATUS % (404, O, 3), STATUS % (500, O, 2), '[[ "$(grep -c . %s)" == 3 ]]' % O],
     wrong="awk '{print $9}' access.log | uniq -c", alt="awk '{c[$9]++} END{for(s in c) print s, c[s]}' access.log")

# 43
case('text', 'hard', 'reports', 'show the top 3 ip addresses by number of requests in access.log',
     mk({'access.log': access}), "awk '{print $1}' access.log | sort | uniq -c | sort -rn | head -3",
     ['[[ "$(grep -oE \'10\\.0\\.0\\.[0-9]+\' %s | tr "\\n" " ")" == "10.0.0.7 10.0.0.2 10.0.0.9 " ]]' % O],
     wrong="cut -d' ' -f1 access.log | sort | uniq -c | head -3",
     alt="cut -d' ' -f1 access.log | sort | uniq -c | sort -k1,1nr | head -n 3")

# 44
f = {'notes.md': '# Title\n\nfirst para\n\n\nsecond para\n- item\n\nend\n', 'notes-old.md': 'a\n\nb\n'}
case('text', 'medium', 'changes', 'delete all the blank lines from notes.md',
     mk(f), "sed -i '' '/^$/d' notes.md",
     [has('notes.md', '# Title\nfirst para\nsecond para\n- item\nend\n')] + keep(f, 'notes-old.md'),
     wrong="grep -v '^$' notes.md > notes.md", alt="grep -v '^$' notes.md > notes.tmp && mv notes.tmp notes.md")

# 45
f = {'jan.csv': 'day,sales\n1,10\n2,12\n', 'feb.csv': 'day,sales\n1,20\n2,22\n', 'mar.csv': 'day,sales\n1,30\n',
     'apr.csv': 'day,sales\n1,40\n'}
case('text', 'hard', 'changes',
     'combine jan.csv feb.csv and mar.csv into q1.csv with only one header line at the top',
     mk(f), '{ head -1 jan.csv; tail -q -n +2 jan.csv feb.csv mar.csv; } > q1.csv',
     [has('q1.csv', 'day,sales\n1,10\n2,12\n1,20\n2,22\n1,30\n')] + keep(f),
     wrong='cat jan.csv feb.csv mar.csv > q1.csv', alt="awk 'FNR>1 || NR==1' jan.csv feb.csv mar.csv > q1.csv")

# 46
essay = ('The harbor was quiet when the first boats came back.\nNobody on the pier expected them before noon, '
         'and yet there they were,\nlow in the water and heavy with fish.\n')
case('text', 'easy', 'reports', 'count the words in essay.txt',
     mk({'essay.txt': essay}), 'wc -w < essay.txt', [num(len(essay.split()))],
     wrong='wc -l < essay.txt', alt='cat essay.txt | wc -w')

# 47
f = {'old.txt': 'apple\nbanana\ncherry\ndate\n', 'new.txt': 'banana\nelderberry\napple\nfig\ncherry\n'}
case('text', 'medium', 'reports', 'show the lines that are in new.txt but not in old.txt',
     mk(f), 'grep -Fxvf old.txt new.txt', [oh('elderberry'), oh('fig'), on('date'), on('banana'), on('apple')],
     wrong='diff old.txt new.txt', alt='comm -13 <(sort old.txt) <(sort new.txt)')

# 48
ini = ('[server]\nhost = 0.0.0.0\nport = 8080\ntimeout = 30\n\n[database]\nhost = db.internal\nport = 5432\ntimeout = 30\n\n'
       '[cache]\nttl = 300\ntimeout = 30\n')
want = ini.replace('port = 5432\ntimeout = 30', 'port = 5432\ntimeout = 60')
case('text', 'hard', 'changes',
     'in settings.ini set timeout to 60 in the [database] section only, the other sections stay as they are',
     mk({'settings.ini': ini}), "sed -i '' '/^\\[database\\]/,/^\\[/ s/^timeout = .*/timeout = 60/' settings.ini",
     [has('settings.ini', want)],
     wrong="sed -i '' 's/^timeout = 30/timeout = 60/' settings.ini",
     alt="awk '/^\\[/{s=$0} s==\"[database]\" && /^timeout/{$0=\"timeout = 60\"} 1' settings.ini > s.tmp && mv s.tmp settings.ini")

# 49
f = {'contacts.csv': 'name,email,phone\nAna,ana@ex.org,555-0101\nBen,ben@ex.org,555-0102\nCho,cho@ex.org,555-0103\n'}
case('text', 'medium', 'changes', 'pull the email column out of contacts.csv into emails.txt, without the header',
     mk(f), 'tail -n +2 contacts.csv | cut -d, -f2 > emails.txt',
     [has('emails.txt', 'ana@ex.org\nben@ex.org\ncho@ex.org\n')] + keep(f),
     wrong='cut -d, -f2 contacts.csv > emails.txt', alt="awk -F, 'NR>1{print $2}' contacts.csv > emails.txt")

# 50
f = {'.gitignore': 'dist/\n.env\n', 'README.md': 'readme\n'}
case('text', 'easy', 'changes', 'add the line node_modules/ to the end of .gitignore',
     mk(f), "echo 'node_modules/' >> .gitignore", [has('.gitignore', 'dist/\n.env\nnode_modules/\n')] + keep(f, 'README.md'),
     wrong='echo node_modules/ > .gitignore', alt="printf 'node_modules/\\n' >> .gitignore")
