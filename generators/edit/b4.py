"""Batch 4: more deletions, config edits, whitespace and line endings, patches."""
import difflib
from common import changes, lines

EXP = '"$HOME/.expected/work"'

# 76
changes("delete", "get rid of every line that calls console.log( in the .js files under src, at any depth. tests has its own ones, leave those",
        {"src/a.js": "console.log('a');\nrun();\n", "src/ui/b.js": "function r() {\n  console.log(x);\n  render();\n}\n",
         "src/ui/deep/c.js": "init();\nconsole.log(1); console.log(2);\n", "src/log.md": "we use console.log( a lot\n",
         "tests/a.test.js": "console.log('test output');\n"},
        r"find src -name '*.js' -exec sed -i '' '/console\.log(/d' {} +", r"find . -name '*.js' -exec sed -i '' '/console\.log(/d' {} +",
        r"grep -rlF --null --include='*.js' 'console.log(' src | xargs -0 sed -i '' '/console\.log(/d'",
        expect={"src/a.js": "run();\n", "src/ui/b.js": "function r() {\n  render();\n}\n", "src/ui/deep/c.js": "init();\n"})
# 77
changes("delete", "events.txt should only keep the lines that have 2026 in them, delete all the other lines",
        {"events.txt": lines("2025-12-31 party", "2026-01-01 brunch", "undated idea", "2026-02-14 dinner", "2024-06-01 old trip", "trip planned for 2026")},
        "sed -i '' '/2026/!d' events.txt", "sed -i '' '/2026/d' events.txt",
        "grep 2026 events.txt > events.tmp && mv events.tmp events.txt",
        expect={"events.txt": lines("2026-01-01 brunch", "2026-02-14 dinner", "trip planned for 2026")})

# 78
changes("config", "comment out the active PermitRootLogin line in sshd_config (the file in this folder)",
        {"sshd_config": lines("Port 22", "#PermitRootLogin prohibit-password", "PermitRootLogin yes", "PasswordAuthentication no")},
        "sed -i '' 's/^PermitRootLogin/#&/' sshd_config", "sed -i '' '/PermitRootLogin/s/^/#/' sshd_config",
        "sed -i '' '/^PermitRootLogin/s/^/# /' sshd_config", skip=("sshd_config",),
        check=f"sed -n 3p sshd_config | grep -q '^#' || exit 1\n[[ \"$(sed -E '3s/^# ?//' sshd_config)\" == \"$(cat {EXP}/sshd_config)\" ]] || exit 1\n")
# 79
PG = ["#listen_addresses = 'localhost'", "#max_connections = 100", "#max_connections_reserved = 3", "shared_buffers = 128MB", "# plain comment text"]
changes("config", "uncomment the line '#max_connections = 100' in postgresql.conf",
        {"postgresql.conf": lines(*PG)},
        "sed -i '' 's/^#max_connections = 100$/max_connections = 100/' postgresql.conf", "sed -i '' 's/^#//' postgresql.conf",
        "sed -i '' '/^#max_connections = 100$/s/^#//' postgresql.conf",
        expect={"postgresql.conf": lines(PG[0], "max_connections = 100", *PG[2:])})
# 80
ENV = ["DB_PORT=5432", "PORT=3000", "PORT_ADMIN=9000", "REPORT_PORT=7000", "# PORT=1234 was the old one"]
changes("config", "set PORT to 8080 in .env",
        {".env": lines(*ENV), ".env.example": lines(*ENV)},
        "sed -i '' 's/^PORT=.*/PORT=8080/' .env", "sed -i '' 's/PORT=.*/PORT=8080/' .env",
        "perl -pi -e 's/^PORT=.*/PORT=8080/' .env",
        expect={".env": lines(ENV[0], "PORT=8080", *ENV[2:])})
# 81
CFG = ["[download]", "timeout = 30", "retries = 2", "", "[upload]", "chunk = 4", "timeout = 30", "", "[cache]", "timeout = 30", "timeout_ms = 500"]
NEWCFG = list(CFG)
NEWCFG[6] = "timeout = 90"
changes("config", "In config.ini set timeout to 90 in the [upload] section only. [download] and [cache] have their own timeout and those stay at 30.",
        {"config.ini": lines(*CFG)},
        r"sed -i '' '/^\[upload\]/,/^\[cache\]/s/^timeout *=.*/timeout = 90/' config.ini",
        "sed -i '' 's/^timeout *=.*/timeout = 90/' config.ini",
        "awk '/^\\[/ {s = $0} s == \"[upload]\" && /^timeout *=/ {$0 = \"timeout=90\"} 1' config.ini > config.tmp && mv config.tmp config.ini",
        expect={"config.ini": lines(*NEWCFG)}, skip=("config.ini",),
        check=f"[[ \"$(sed -E 's/[[:space:]]*=[[:space:]]*/=/' config.ini)\" == \"$(sed -E 's/[[:space:]]*=[[:space:]]*/=/' {EXP}/config.ini)\" ]] || exit 1\n")
# 82
YAML = lines("spec:", "  replicas: 2", "  min_replicas: 2", "  max_replicas: 10", "  strategy: rolling")
changes("config", "scale to 5: change replicas from 2 to 5 in deploy.yaml. min_replicas and max_replicas are separate settings, dont touch",
        {"deploy.yaml": YAML},
        r"sed -i '' -E 's/^([[:space:]]*replicas:).*/\1 5/' deploy.yaml", "sed -i '' 's/replicas: 2/replicas: 5/' deploy.yaml",
        r"perl -pi -e 's/^(\s*replicas:)\s*\d+/$1 5/' deploy.yaml",
        expect={"deploy.yaml": YAML.replace("  replicas: 2", "  replicas: 5")})
# 83
DENV = ["DATABASE_URL=postgres://dev:dev@localhost:5432/dev", "TEST_DATABASE_URL=postgres://dev:dev@localhost:5432/test",
        "# DATABASE_URL=postgres://old-host/dev", "SECRET=x"]
NEWURL = "postgres://app:s3cret@db.internal:5432/prod"
changes("config", f"point DATABASE_URL in .env at {NEWURL} (not the TEST_ one)",
        {".env": lines(*DENV)},
        f"sed -i '' 's|^DATABASE_URL=.*|DATABASE_URL={NEWURL}|' .env", f"sed -i '' 's|DATABASE_URL=.*|DATABASE_URL={NEWURL}|' .env",
        "perl -pi -e 's|^DATABASE_URL=.*|DATABASE_URL=postgres://app:s3cret\\@db.internal:5432/prod|' .env",
        expect={".env": lines("DATABASE_URL=" + NEWURL, *DENV[1:])})
# 84
NGINX = ["http {", "    # gzip on;", "    # gzip_types text/plain;", "    sendfile on;", "    # tcp_nopush on;", "}"]
changes("config", "turn gzip on in nginx.conf: the line '# gzip on;' is commented out, uncomment it and keep its indentation. other commented lines stay commented",
        {"nginx.conf": lines(*NGINX)},
        r"sed -i '' -E 's/^([[:space:]]*)# *gzip on;/\1gzip on;/' nginx.conf", "sed -i '' 's/# //' nginx.conf",
        r"perl -pi -e 's/^(\s*)#\s*(gzip on;)/$1$2/' nginx.conf",
        expect={"nginx.conf": lines(NGINX[0], "    gzip on;", *NGINX[2:])})
# 85
DC = ["services:", "  web:", "    image: web:1", "  redis:", "    image: redis:7", "    ports:", "      - 6379:6379", "    restart: always", "  db:", "    image: postgres:16"]
changes("config", "comment out lines 5 to 8 of docker-compose.yml with a # at the start of each",
        {"docker-compose.yml": lines(*DC)},
        "sed -i '' '5,8s/^/#/' docker-compose.yml", "sed -i '' '5,8d' docker-compose.yml",
        "awk 'NR >= 5 && NR <= 8 {$0 = \"# \" $0} 1' docker-compose.yml > dc.tmp && mv dc.tmp docker-compose.yml",
        skip=("docker-compose.yml",),
        check=f"[[ \"$(sed -n '5,8p' docker-compose.yml | grep -c '^#')\" == 4 ]] || exit 1\n"
              f"want=\"$(cat {EXP}/docker-compose.yml)\"\n"
              "[[ \"$(sed '5,8s/^#//' docker-compose.yml)\" == \"$want\" || \"$(sed '5,8s/^# //' docker-compose.yml)\" == \"$want\" ]] || exit 1\n")
# 86
TOK = ["API_KEY=abc", "LEGACY_TOKEN=old123", "LEGACY_TOKEN_V2=new456", "USE_LEGACY_TOKEN=false"]
changes("config", "remove the LEGACY_TOKEN entry from .env. LEGACY_TOKEN_V2 and USE_LEGACY_TOKEN are still needed",
        {".env": lines(*TOK)},
        "sed -i '' '/^LEGACY_TOKEN=/d' .env", "sed -i '' '/LEGACY_TOKEN/d' .env",
        "grep -v '^LEGACY_TOKEN=' .env > .env.tmp && mv .env.tmp .env",
        expect={".env": lines(TOK[0], *TOK[2:])})
# 87
ENVS = ["dev:", "  url: http://localhost:3000", "  debug: true", "staging:", "  url: https://old-stg.example.test", "  debug: false",
        "production:", "  url: https://www.example.test", "  debug: false"]
NEWENVS = list(ENVS)
NEWENVS[4] = "  url: https://stg.example.test"
changes("config", "envs.yaml has dev, staging and production blocks, each with a url. change only the staging url to https://stg.example.test",
        {"envs.yaml": lines(*ENVS)},
        "sed -i '' '/^staging:/,/^production:/s|url: .*|url: https://stg.example.test|' envs.yaml",
        "sed -i '' 's|url: .*|url: https://stg.example.test|' envs.yaml",
        "awk '/^[^ ]/ {s = $0} s == \"staging:\" && /^  url:/ {$0 = \"  url: https://stg.example.test\"} 1' envs.yaml > envs.tmp && mv envs.tmp envs.yaml",
        expect={"envs.yaml": lines(*NEWENVS)})
# 88
TOML = ['log_dir = "/var/log/app"', 'backup_log_dir = "/var/backup/log_dir"', 'log_level = "info"']
changes("config", "the setting log_dir in server.toml is now called log_path. rename the key, keep its value, and don't touch backup_log_dir",
        {"server.toml": lines(*TOML)},
        "sed -i '' 's/^log_dir =/log_path =/' server.toml", "sed -i '' 's/log_dir/log_path/g' server.toml",
        r"perl -pi -e 's/^log_dir\b/log_path/' server.toml",
        expect={"server.toml": lines('log_path = "/var/log/app"', *TOML[1:])})

# 89
changes("whitespace", "strip trailing whitespace from main.c",
        {"main.c": "int main(void) {   \n\treturn 0;\t\n}\n\n    // done  \t \n"},
        "sed -i '' -E 's/[[:space:]]+$//' main.c", "sed -i '' 's/ *$//' main.c", r"perl -pi -e 's/[ \t]+$//' main.c",
        expect={"main.c": "int main(void) {\n\treturn 0;\n}\n\n    // done\n"})
# 90
changes("whitespace", "trailing spaces and tabs need to go from all the .md files under docs, nested folders included. nothing else",
        {"docs/a.md": "title  \ntext\t\n", "docs/guide/b c.md": "  x \n\ny\n", "docs/raw.txt": "keep  \n", "README.md": "top  \n"},
        "find docs -name '*.md' -exec sed -i '' -E 's/[[:space:]]+$//' {} +", "sed -i '' -E 's/[[:space:]]+$//' docs/*.md",
        r"find docs -name '*.md' -exec perl -pi -e 's/[ \t]+$//' {} +",
        expect={"docs/a.md": "title\ntext\n", "docs/guide/b c.md": "  x\n\ny\n"})
# 91
changes("whitespace", "script.py is indented with tabs. convert to spaces, 4 per tab",
        {"script.py": "def f():\n\tif x:\n\t\treturn 1\n\treturn 0\n"},
        "expand -t 4 script.py > script.py.tmp && mv script.py.tmp script.py", "expand script.py > script.py.tmp && mv script.py.tmp script.py",
        r"sed -i '' $'s/\t/    /g' script.py",
        expect={"script.py": "def f():\n    if x:\n        return 1\n    return 0\n"})
# 92
changes("whitespace", "outline.txt uses 4 spaces per indent level. make it one tab per level instead",
        {"outline.txt": "root\n    child\n        leaf\n    child2\n            deep\n"},
        "unexpand -t 4 outline.txt > outline.tmp && mv outline.tmp outline.txt", "unexpand outline.txt > outline.tmp && mv outline.tmp outline.txt",
        r"perl -pi -e '1 while s/^(\t*) {4}/$1\t/' outline.txt",
        expect={"outline.txt": "root\n\tchild\n\t\tleaf\n\tchild2\n\t\t\tdeep\n"})
# 93
changes("whitespace", "win.txt came from a windows machine, convert the line endings to unix",
        {"win.txt": "alpha\r\nbeta gamma\r\n\r\ndelta\r\n"},
        r"perl -pi -e 's/\r$//' win.txt", r"tr -d '\r' < win.txt > win.txt", r"tr -d '\r' < win.txt > win.tmp && mv win.tmp win.txt",
        expect={"win.txt": "alpha\nbeta gamma\n\ndelta\n"})
# 94
changes("whitespace", "CRLF to LF for the csv files in data. only the csvs, there is a binary in there too",
        {"data/raw dump.csv": "a,b\r\n1,2\r\n", "data/b.csv": "x\r\ny\r\n", "data/unix.csv": "p\nq\n", "data/blob.bin": "\x01\r\n\x02\r\n",
         "other.csv": "k\r\n"},
        r"perl -pi -e 's/\r$//' data/*.csv", r"perl -pi -e 's/\r$//' data/*",
        r"""for f in data/*.csv; do tr -d '\r' < "$f" > "$f.tmp" && mv "$f.tmp" "$f"; done""",
        expect={"data/raw dump.csv": "a,b\n1,2\n", "data/b.csv": "x\ny\n"})
# 95
changes("whitespace", "the vendor wants windows line endings. convert report.txt from LF to CRLF",
        {"report.txt": "line one\nline two\n\nlast\n"},
        r"perl -pi -e 's/\n/\r\n/' report.txt", r"perl -pi -e 's/\r\n/\n/' report.txt", r"sed -i '' $'s/$/\r/' report.txt",
        expect={"report.txt": "line one\r\nline two\r\n\r\nlast\r\n"})
# 96
changes("whitespace", "essay.txt has runs of several blank lines. squeeze each run down to a single blank line",
        {"essay.txt": "Para one.\n\n\n\nPara two.\n\nPara three.\n\n\nEnd.\n"},
        "cat -s essay.txt > essay.tmp && mv essay.tmp essay.txt", "sed -i '' '/^$/d' essay.txt",
        "awk 'NF {print; b = 0; next} !b++' essay.txt > essay.tmp && mv essay.tmp essay.txt",
        expect={"essay.txt": "Para one.\n\nPara two.\n\nPara three.\n\nEnd.\n"})

# 97
ORIG = ["listen 80", "workers 2", "log /var/log/s.log", "timeout 30", "keepalive on"]
NEW = ["listen 8080", "workers 2", "log /var/log/s.log", "timeout 60", "keepalive on", "gzip on"]
changes("patch", "write a unified diff that turns server.conf.orig into server.conf and save it as fix.patch",
        {"server.conf.orig": lines(*ORIG), "server.conf": lines(*NEW)},
        "diff -u server.conf.orig server.conf > fix.patch", "diff -u server.conf server.conf.orig > fix.patch",
        "git diff --no-index server.conf.orig server.conf > fix.patch",
        check="grep -q '^@@' fix.patch || exit 1\nt=\"$HOME/.chk\"; rm -rf \"$t\"; mkdir -p \"$t\"; cp server.conf.orig \"$t/f\"\n"
              "patch -s -f \"$t/f\" < fix.patch > /dev/null 2>&1 || exit 1\ncmp -s \"$t/f\" server.conf || exit 1\n")


def udiff(old, new, a, b):
    """Return a unified diff of two line lists with the given header names."""
    return "".join(difflib.unified_diff([x + "\n" for x in old], [x + "\n" for x in new], a, b))


# 98
OLDPY = ["import sys", "", "def main():", "    limit = 10", "    print(limit)", "", "main()"]
NEWPY = ["import sys", "", "def main():", "    limit = 25", "    print(limit, file=sys.stderr)", "", "main()"]
HOTFIX = udiff(OLDPY, NEWPY, "a/src/app.py", "b/src/app.py")
changes("patch", "apply hotfix.patch. it was made with git so the paths inside start with a/ and b/",
        {"src/app.py": lines(*OLDPY), "app.py": lines(*OLDPY), "hotfix.patch": HOTFIX},
        "patch -p1 < hotfix.patch", "patch < hotfix.patch", "git apply hotfix.patch",
        expect={"src/app.py": lines(*NEWPY)})
# 99
OLDY = ["cache:", "  size: 64", "  ttl: 300", "  evict: lru"]
NEWY = ["cache:", "  size: 512", "  ttl: 5", "  evict: lru"]
changes("patch", "changes.patch was already applied in this folder and it broke the cache config. back it out again",
        {"config/app.yml": lines(*NEWY), "changes.patch": udiff(OLDY, NEWY, "config/app.yml", "config/app.yml"), "config/other.yml": "size: 512\n"},
        "patch -R -p0 < changes.patch", "patch -N -p0 < changes.patch", "git apply -R -p0 changes.patch",
        expect={"config/app.yml": lines(*OLDY)})
# 100
changes("patch", "make update.patch containing the differences between the folders v1 and v2, subfolders included, in unified format",
        {"v1/a.txt": "one\ntwo\nthree\n", "v1/sub/b.txt": "red\ngreen\n", "v1/same.txt": "same\n",
         "v2/a.txt": "one\n2\nthree\n", "v2/sub/b.txt": "red\ngreen\nblue\n", "v2/same.txt": "same\n"},
        "diff -ru v1 v2 > update.patch", "diff -u v1 v2 > update.patch", "git diff --no-index v1 v2 > update.patch",
        check="[[ -s update.patch ]] || exit 1\ngood=1\nfor p in 1 2; do\n  t=\"$HOME/.chk$p\"; rm -rf \"$t\"; cp -R v1 \"$t\"\n"
              "  patch -s -f -p$p -d \"$t\" < update.patch > /dev/null 2>&1\n"
              "  cmp -s \"$t/a.txt\" v2/a.txt && cmp -s \"$t/sub/b.txt\" v2/sub/b.txt && good=0\ndone\n[[ $good == 0 ]] || exit 1\n")
