"""Cases 76 to 100: key=value and ini files by key, plist keys with plutil, and the last CSV contrasts."""
from lib import H, case, file_is, lines, number, pairs, q, sq

PB = "/usr/libexec/PlistBuddy"


def plist(body):
    """An XML property list whose top-level dict holds body."""
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n'
            '<plist version="1.0">\n<dict>\n' + body + "\n</dict>\n</plist>")


def pl_is(name, key, value, kind=None):
    """Check one plist key's raw value, and its type when kind is given."""
    out = "[[ \"$(plutil -extract " + q(key) + " raw " + q(name) + " 2>/dev/null)\" == " + q(value) + " ]] || exit 1\n"
    if kind:
        out += "[[ \"$(plutil -type " + q(key) + " " + q(name) + " 2>/dev/null)\" == " + kind + " ]] || exit 1\n"
    return out


# 76 key=value read (contrast set with 79)
case("keyvalue", "what is timeout set to in app.conf (its key=value lines)",
     {"app.conf": "# timeout=5\nconnect_timeout=10\ntimeout=30\nread_timeout=60\nretries=3", "app.conf.dist": "timeout=1"},
     "sed -n 's/^timeout=//p' app.conf",
     lines(["30"], headers=["timeout=30"]) ,
     "grep timeout app.conf | cut -d= -f2",
     "grep '^timeout=' app.conf | cut -d= -f2")

# 77 key=value set
case("keyvalue", "set max_connections to 200 in server.properties",
     {"server.properties": "#max_connections=50\ndb.max_connections=20\nlisten=0.0.0.0\nmax_connections=100\nmax_connections_per_ip=10", "server.properties.orig": "max_connections=100"},
     "sed -i '' 's/^max_connections=.*/max_connections=200/' server.properties",
     file_is("server.properties", "#max_connections=50\ndb.max_connections=20\nlisten=0.0.0.0\nmax_connections=200\nmax_connections_per_ip=10"),
     "sed -i '' 's/max_connections=.*/max_connections=200/' server.properties",
     "awk -F= '$1==\"max_connections\"{$0=\"max_connections=200\"}1' server.properties > sp.tmp && mv sp.tmp server.properties",
     kind="changes", targets=["server.properties"])

# 78 value that itself holds an equals sign
case("keyvalue", "print DATABASE_URL's value from .env",
     {".env": "# DATABASE_URL=postgres://old/db\nTEST_DATABASE_URL=postgres://t:t@localhost/test?sslmode=disable\nSECRET=abc=\nDATABASE_URL=postgres://app:pw@db.internal/prod?sslmode=require\nPORT=3000", ".env.example": "DATABASE_URL="},
     "sed -n 's/^DATABASE_URL=//p' .env",
     lines(["postgres://app:pw@db.internal/prod?sslmode=require"]),
     "grep DATABASE_URL .env | cut -d= -f2",
     "grep '^DATABASE_URL=' .env | cut -d= -f2-")

# 79 ini key inside a section (contrast set with 76)
case("keyvalue", "port in the [database] section of config.ini",
     {"config.ini": "[server]\nhost=0.0.0.0\nport=8080\n\n[database]\nhost=db.internal\nport=5432\nreport=off\n\n[cache]\nport=6379"},
     "awk -F= '/^\\[/{s=$0}s==\"[database]\"&&$1==\"port\"{print $2}' config.ini",
     lines(["5432"], headers=["port=5432"]),
     "grep '^port=' config.ini | head -n 1 | cut -d= -f2",
     "sed -n '/^\\[database\\]/,/^\\[/s/^port=//p' config.ini")

# 80 ini with spaces round the equals sign
case("keyvalue", "whats the user under [smtp] in mail.ini? entries look like key = value",
     {"mail.ini": "[imap]\nhost = imap.example.test\nuser = inbox@example.test\n\n[smtp]\nhost = smtp.example.test\nuser_agent = mailer 2.0\nuser = bounce@example.test\n\n[archive]\nuser = vault@example.test"},
     "awk -F' *= *' '/^\\[/{s=$0}s==\"[smtp]\"&&$1==\"user\"{print $2}' mail.ini",
     lines(["bounce@example.test"]),
     "grep user mail.ini | cut -d= -f2",
     "sed -n '/^\\[smtp\\]/,/^\\[/s/^user *= *//p' mail.ini")

# 81 key names only
case("keyvalue", "list the key names in settings.env (KEY=value per line, skip the comments)",
     {"settings.env": "# API_HOST=old.example.test\nAPI_HOST=api.example.test\n\nAPI_TOKEN=a1b2=c3\n# feature flags\nFEATURE_X=on\nLOG_LEVEL=info"},
     "grep -vE '^(#|$)' settings.env | cut -d= -f1",
     lines(["API_HOST", "API_TOKEN", "FEATURE_X", "LOG_LEVEL"]),
     "cut -d= -f1 settings.env",
     "sed -nE 's/^([A-Za-z_][A-Za-z0-9_]*)=.*/\\1/p' settings.env")

# 82 delete a key's line
case("keyvalue", "remove the LEGACY_MODE line from flags.env",
     {"flags.env": "NEW_UI=1\n# LEGACY_MODE=1 was the default before v3\nLEGACY_MODE_V2=0\nLEGACY_MODE=1\nUSE_LEGACY_MODE=0\nDARK=1", "flags.env.bak": "LEGACY_MODE=1"},
     "sed -i '' '/^LEGACY_MODE=/d' flags.env",
     file_is("flags.env", "NEW_UI=1\n# LEGACY_MODE=1 was the default before v3\nLEGACY_MODE_V2=0\nUSE_LEGACY_MODE=0\nDARK=1"),
     "sed -i '' '/LEGACY_MODE/d' flags.env",
     "grep -v '^LEGACY_MODE=' flags.env > flags.tmp && mv flags.tmp flags.env",
     kind="changes", targets=["flags.env"])

# 83 set a key inside one ini section
case("keyvalue", "change level to debug in the [logging] section of svc.ini",
     {"svc.ini": "[server]\nlevel=3\nport=80\n[logging]\nfile=/var/log/svc.log\nlevel=info\n[audit]\nlevel=warn", "svc.ini.sample": "[logging]\nlevel=info"},
     "sed -i '' '/^\\[logging\\]/,/^\\[/s/^level=.*/level=debug/' svc.ini",
     file_is("svc.ini", "[server]\nlevel=3\nport=80\n[logging]\nfile=/var/log/svc.log\nlevel=debug\n[audit]\nlevel=warn"),
     "sed -i '' 's/^level=.*/level=debug/' svc.ini",
     "awk '/^\\[/{s=$0}s==\"[logging]\"&&/^level=/{$0=\"level=debug\"}1' svc.ini > svc.tmp && mv svc.tmp svc.ini",
     kind="changes", targets=["svc.ini"])

# 84 section names
case("keyvalue", "which sections does tox.ini have",
     {"tox.ini": "[tox]\nenvlist = py312, lint\n\n[testenv]\ndeps = pytest\ncommands = pytest tests[fast]\n\n[testenv:lint]\ndeps = ruff\ncommands = ruff check src\n\n[flake8]\nmax-line-length = 100"},
     "grep '^\\[' tox.ini",
     lines(["tox", "testenv", "testenv:lint", "flake8"]).replace("tr -d '\\r\"'", "tr -d '\\r\"[]'"),
     "grep '\\[' tox.ini",
     "sed -n 's/^\\[\\(.*\\)\\]$/\\1/p' tox.ini")

# 85 plist key
case("plist", "what's the CFBundleVersion in Info.plist",
     {"Info.plist": plist("<key>CFBundleShortVersionString</key><string>3.2.0</string>\n<key>CFBundleInfoDictionaryVersion</key><string>6.0</string>\n<key>CFBundleVersion</key><string>4471</string>\n<key>CFBundleName</key><string>Tidepool</string>")},
     "plutil -extract CFBundleVersion raw Info.plist",
     lines(["4471"]),
     "grep -A1 Version Info.plist",
     PB + " -c 'Print :CFBundleVersion' Info.plist")

# 86 nested plist key
case("plist", "Width inside Window in prefs.plist",
     {"prefs.plist": plist("<key>Width</key><integer>80</integer>\n<key>Sidebar</key><dict><key>Width</key><integer>220</integer></dict>\n<key>Window</key><dict><key>Height</key><integer>900</integer><key>Width</key><integer>1440</integer></dict>")},
     "plutil -extract Window.Width raw prefs.plist",
     lines(["1440"]),
     "plutil -extract Width raw prefs.plist",
     PB + " -c 'Print :Window:Width' prefs.plist")

# 87 set an integer
case("plist", "set Port to 9090 in server.plist",
     {"server.plist": plist("<key>AdminPort</key><integer>8080</integer>\n<key>Host</key><string>localhost:8080</string>\n<key>Port</key><integer>8080</integer>"),
      "server.plist.default": "Port 8080"},
     "plutil -replace Port -integer 9090 server.plist",
     pl_is("server.plist", "Port", "9090", "integer") + pl_is("server.plist", "AdminPort", "8080", "integer") + pl_is("server.plist", "Host", "localhost:8080"),
     "sed -i '' 's/8080/9090/' server.plist",
     PB + " -c 'Set :Port 9090' server.plist",
     kind="changes", targets=["server.plist"])

# 88 remove a key
case("plist", "delete the DebugMenu key from app.plist",
     {"app.plist": plist("<key>Legacy</key><dict><key>DebugMenu</key><true/></dict>\n<key>DebugMenu</key>\n<true/>\n<key>DebugMenuShortcut</key><string>cmd-d</string>\n<key>Theme</key><string>light</string>")},
     "plutil -remove DebugMenu app.plist",
     "plutil -lint -s app.plist || exit 1\nplutil -extract DebugMenu raw app.plist >/dev/null 2>&1 && exit 1\n"
     + pl_is("app.plist", "Legacy.DebugMenu", "true") + pl_is("app.plist", "DebugMenuShortcut", "cmd-d") + pl_is("app.plist", "Theme", "light"),
     "sed -i '' '/DebugMenu/d' app.plist",
     PB + " -c 'Delete :DebugMenu' app.plist",
     kind="changes", targets=["app.plist"])

# 89 add a string key
case("plist", "add a key Owner with the value Dana Lee to meta.plist",
     {"meta.plist": plist("<key>Project</key><string>Harbor</string>\n<key>Owners</key><array><string>Sam Roe</string></array>")},
     "plutil -insert Owner -string 'Dana Lee' meta.plist",
     pl_is("meta.plist", "Owner", "Dana Lee", "string") + pl_is("meta.plist", "Project", "Harbor") + pl_is("meta.plist", "Owners.0", "Sam Roe") + pl_is("meta.plist", "Owners", "1"),
     "plutil -insert Owners.0 -string 'Dana Lee' meta.plist",
     PB + " -c 'Add :Owner string Dana Lee' meta.plist",
     kind="changes", targets=["meta.plist"])

# 90 read a binary plist
case("plist", "sync.plist is a binary plist, print it in a readable form",
     {"sync.plist": plist("<key>Interval</key><integer>900</integer>\n<key>Server</key><string>sync.example.test</string>\n<key>Paused</key><false/>")},
     "plutil -p sync.plist",
     "grep -q 'Interval' \"$MEANT_STDOUT\" || exit 1\ngrep -qw '900' \"$MEANT_STDOUT\" || exit 1\ngrep -q 'sync\\.example\\.test' \"$MEANT_STDOUT\" || exit 1\n",
     "cat sync.plist",
     "plutil -convert xml1 -o - sync.plist",
     extra="plutil -convert binary1 sync.plist")

# 91 array size
case("plist", "how many items are in the Hosts array of net.plist?",
     {"net.plist": plist("<key>Name</key><string>office</string>\n<key>DNS</key><array><string>10.0.0.2</string><string>10.0.0.3</string></array>\n<key>Hosts</key><array><string>nas.local</string><string>printer.local</string><string>cam 1.local</string></array>")},
     "plutil -extract Hosts raw net.plist",
     number(3),
     "grep -o '<string>' net.plist | wc -l",
     "plutil -extract Hosts json -o - net.plist | jq length")

# 92 set a boolean
case("plist", "turn AutoUpdate off in updater.plist",
     {"updater.plist": plist("<key>AutoUpdateBeta</key>\n<true/>\n<key>AutoUpdate</key>\n<true/>\n<key>Channel</key><string>stable</string>")},
     "plutil -replace AutoUpdate -bool false updater.plist",
     pl_is("updater.plist", "AutoUpdate", "false", "bool") + pl_is("updater.plist", "AutoUpdateBeta", "true", "bool") + pl_is("updater.plist", "Channel", "stable"),
     "sed -i '' 's/<true\\/>/<false\\/>/' updater.plist",
     PB + " -c 'Set :AutoUpdate false' updater.plist",
     kind="changes", targets=["updater.plist"])

# 93 header name with a space
case("csv-named", "sum the \"Unit Price\" column in invoice.csv",
     {"invoice.csv": "Item,Units,List Price,Unit Price,Unit\nrope,3,12,10,m\ntarp,1,45,40,ea\nstakes,20,2,1.5,ea"},
     "awk -F, 'NR==1{for(i=1;i<=NF;i++)if($i==\"Unit Price\")c=i;next}{s+=$c}END{print s}' invoice.csv",
     number(51.5),
     "awk -F, 'NR>1{s+=$3}END{print s}' invoice.csv",
     sq('select sum("Unit Price") from t', ("invoice.csv", "t")))

# 94 two named columns from a TSV
case("delimiter", "gene and pvalue columns from results.tsv, tab separated file",
     {"results.tsv": "probe id\tgene_old\tpvalue_adj\tgene\tlogFC\tpvalue\np 1\tBRCC1\t0.04\tBRCA1\t2.1\t0.004\np 2\tTP35\t0.2\tTP53\t-1.3\t0.03\np 3\tEGF\t0.9\tEGFR\t0.2\t0.61"},
     "awk -F'\\t' '" + H([("g", "gene"), ("p", "pvalue")]) + "{print $g\"\\t\"$p}' results.tsv",
     lines(["BRCA1,0.004", "TP53,0.03", "EGFR,0.61"], sep=True, headers=["gene,pvalue"]),
     "cut -f2,3 results.tsv",
     sq("select gene, pvalue from t", ("results.tsv", "t"), mode="tabs"))

# 95 positions given: swap
case("csv-position", "print pairs.csv with the first two columns swapped",
     {"pairs.csv": "last,first,team\nOrtiz,Ana,blue\nBanda,Kofi,red\nSato,Ren,blue"},
     "awk -F, -v OFS=, '{t=$1;$1=$2;$2=t}1' pairs.csv",
     lines(["first,last,team", "Ana,Ortiz,blue", "Kofi,Banda,red", "Ren,Sato,blue"], sep=True),
     "awk -F, '{print $2\",\"$1}' pairs.csv",
     "sed -E 's/^([^,]*),([^,]*)/\\2,\\1/' pairs.csv")

# 96 number of columns
case("csv-header", "how many colums does wide.csv have",
     {"wide.csv": "id,a,b,c,d,e,f,g,h\n1,0,0,0,0,0,0,0,0\n2,0,0,0,0,0,0,0,0\n3,0,0,0,0,0,0,0,0"},
     "head -n 1 wide.csv | awk -F, '{print NF}'",
     number(9),
     "wc -l < wide.csv",
     "head -n 1 wide.csv | tr , '\\n' | wc -l")

# 97 position of a named column
case("csv-header", "what number column is email in signup.csv",
     {"signup.csv": "email_opt_in,created,work_email,email,plan\ny,2026-01-02,a@corp.example,a@home.example,free"},
     "head -n 1 signup.csv | tr , '\\n' | grep -nx email | cut -d: -f1",
     number(4) + "[[ $(grep -c . \"$MEANT_STDOUT\") -eq 1 ]] || exit 1\n",
     "head -n 1 signup.csv | tr , '\\n' | grep -n email | cut -d: -f1",
     "awk -F, 'NR==1{for(i=1;i<=NF;i++)if($i==\"email\")print i}' signup.csv")

# 98 header names
case("csv-header", "list the column names of metrics.csv one per line",
     {"metrics.csv": "timestamp,cpu_pct,mem_mb,disk io,net_kbps\n1700000000,12,900,3,44\n1700000060,15,910,2,40"},
     "head -n 1 metrics.csv | tr , '\\n'",
     lines(["timestamp", "cpu_pct", "mem_mb", "disk io", "net_kbps"]),
     "head -n 1 metrics.csv",
     "awk -F, 'NR==1{for(i=1;i<=NF;i++)print $i}' metrics.csv")

# 99 another column from the row with the largest value
case("csv-named", "who has the highest balance in accounts.csv? print the owner",
     {"accounts.csv": "acct,balance_limit,owner,branch,balance\n77,90000,Wren,north,1200\n12,500,Xavi,south,8800\n40,100000,Yuki,north,950\n63,2000,Zora,east,10450\n8,7000,Abel,east,9999"},
     "awk -F, '" + H([("c", "balance"), ("o", "owner")]) + "NR==2||$c>m{m=$c;w=$o}END{print w}' accounts.csv",
     lines(["Zora"]),
     "sort -t, -k2,2nr accounts.csv | head -n 1 | cut -d, -f3",
     sq("select owner from t order by balance desc limit 1", ("accounts.csv", "t")))

# 100 no header, layout stated
case("csv-position", "hours.txt has three whitespace-separated fields per line and no header: name, dept, hours. total hours per dept",
     {"hours.txt": "ola   eng    12\npim   ops     7\nquy   eng     9\nrex   sales   4\nsol   ops    11"},
     "awk '{t[$2]+=$3}END{for(k in t)print k, t[k]}' hours.txt",
     pairs({"eng": 21, "ops": 18, "sales": 4}),
     "awk 'NR>1{t[$2]+=$3}END{for(k in t)print k, t[k]}' hours.txt",
     "awk '{t[$2]+=$NF}END{for(k in t)printf \"%s\\t%d\\n\",k,t[k]}' hours.txt")
