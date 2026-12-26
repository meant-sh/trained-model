"""Batch 2: the rest of the log and range reports, diffs, and the first replacements."""
from common import reports, changes, lines, q
from b1 import ACCESS, ACCESS2, pair


def first_is(message, count):
    """Check line: the first non-blank stdout line is the message with its count."""
    return (f"[[ \"$(grep -v '^[[:space:]]*$' \"$out\" | head -1 | sed 's/{message}//' | tr -d '[:space:]:')\" == {count} ]] || exit 1\n")


def counted(message, count):
    """Check line: some stdout line is the message with its count."""
    return f"[[ \"$(grep -F -- '{message}' \"$out\" | head -1 | sed 's/{message}//' | tr -d '[:space:]:')\" == {count} ]] || exit 1\n"


# 26
reports("logs", "requests per hour in access.log please (it is all one day). hour and count",
        {"access.log": ACCESS2},
        "awk -F'[:[]' '{print $3}' access.log | sort | uniq -c", "awk '{print $4}' access.log | sort | uniq -c",
        "cut -d: -f2 access.log | sort | uniq -c",
        check=pair(10, 6) + pair(11, 5) + pair(12, 5))
# 27
MSGS = ["disk full", "connection timeout", "disk full", "bad checksum", "disk full", "connection timeout", "disk full",
        "connection timeout", "disk full"]
ERRLOG = "".join(f"2026-02-11 08:{10 + 2 * i}:21 ERROR {m}\n2026-02-11 08:{11 + 2 * i}:40 INFO heartbeat\n" for i, m in enumerate(MSGS))
reports("logs", "what are the most frequent ERROR messages in app.log? counts, biggest first. every line starts with a date and a time then the level",
        {"app.log": ERRLOG},
        "grep ERROR app.log | cut -d' ' -f4- | sort | uniq -c | sort -rn", "grep ERROR app.log | sort | uniq -c | sort -rn",
        "awk '$3 == \"ERROR\" {sub(/^[^ ]+ [^ ]+ ERROR /, \"\"); c[$0]++} END {for (m in c) print c[m], m}' app.log | sort -rn",
        hasnt=["heartbeat"], check=first_is("disk full", 5) + counted("connection timeout", 3) + counted("bad checksum", 1))
# 28
reports("logs", "Add up the bytes sent in access.log. It's the last column.",
        {"access.log": ACCESS},
        "awk '{s += $NF} END {print s}' access.log", "wc -c access.log", "awk '{sum += $10} END {print sum}' access.log",
        check="grep -qE '(^|[^0-9])5236([^0-9]|$)' \"$out\" || exit 1\n")
# 29
reports("logs", "print everything in build.log from the line '=== TEST ===' up to the line '=== END TEST ==='",
        {"build.log": lines("compile ok c1", "link ok c2", "=== TEST ===", "t1 pass", "t2 pass", "t3 FAIL", "t4 pass", "t5 pass",
                            "=== END TEST ===", "package p1", "upload p2")},
        "sed -n '/=== TEST ===/,/=== END TEST ===/p' build.log", "grep -A3 '=== TEST ===' build.log",
        "awk '/=== TEST ===/,/=== END TEST ===/' build.log",
        has=["=== TEST ===", "t1 pass", "t3 FAIL", "t5 pass", "=== END TEST ==="], hasnt=["c1", "c2", "p1", "p2"])
# 30
reports("logs", "5 slowest requests in timings.log. the duration in ms is the last field on each line",
        {"timings.log": lines("GET /api/alpha 532", "GET /api/bravo 98", "POST /api/charlie 1532", "GET /api/delta 87", "GET /api/echo 2210",
                              "PUT /api/foxtrot 640", "GET /api/golf 99", "GET /api/hotel 705", "GET /api/india 45")},
        "sort -k3,3nr timings.log | head -5", "sort -k3 -r timings.log | head -5", "sort -rn -k3 timings.log | head -n 5",
        has=["alpha", "charlie", "echo", "foxtrot", "hotel"], hasnt=["bravo", "delta", "golf", "india"],
        check="grep -v '^[[:space:]]*$' \"$out\" | head -1 | grep -qF echo || exit 1\n")
# 31
reports("logs", "show the requests in access.log that came back with a 5xx status",
        {"access.log": lines('10.2.0.1 - - [04/Mar/2026:09:00:01 +0000] "GET /index HTTP/1.1" 200 512',
                             '10.2.0.2 - - [04/Mar/2026:09:00:05 +0000] "POST /checkout HTTP/1.1" 502 77',
                             '10.2.0.3 - - [04/Mar/2026:09:00:09 +0000] "GET /img/logo HTTP/1.1" 304 5120',
                             '10.2.0.5 - - [04/Mar/2026:09:00:15 +0000] "POST /api/pay HTTP/1.1" 500 31',
                             '10.2.0.5 - - [04/Mar/2026:09:00:55 +0000] "GET /v5/items HTTP/1.1" 404 503',
                             '10.2.0.6 - - [04/Mar/2026:09:01:02 +0000] "GET /health HTTP/1.1" 503 12')},
        "awk '$9 ~ /^5/' access.log", "grep ' 5' access.log", "awk '$9 >= 500 && $9 < 600' access.log",
        has=["/checkout", "/api/pay", "/health"], hasnt=["/index", "/img/logo", "/v5/items"])
# 32
reports("logs", "how many different IPs requested /login in access.log (exactly /login, not /login/reset)",
        {"access.log": lines('10.3.0.1 - - [04/Mar/2026:09:00:01 +0000] "GET /login HTTP/1.1" 200 512',
                             '10.3.0.2 - - [04/Mar/2026:09:00:02 +0000] "POST /login HTTP/1.1" 302 0',
                             '10.3.0.1 - - [04/Mar/2026:09:00:03 +0000] "POST /login HTTP/1.1" 302 0',
                             '10.3.0.7 - - [04/Mar/2026:09:00:04 +0000] "GET /login/reset HTTP/1.1" 200 90',
                             '10.3.0.8 - - [04/Mar/2026:09:00:05 +0000] "GET /loginx HTTP/1.1" 404 9',
                             '10.3.0.3 - - [04/Mar/2026:09:00:06 +0000] "GET /login HTTP/1.1" 200 512',
                             '10.3.0.2 - - [04/Mar/2026:09:00:07 +0000] "GET /login HTTP/1.1" 200 512',
                             '10.3.0.9 - - [04/Mar/2026:09:00:08 +0000] "GET /home HTTP/1.1" 200 44')},
        "awk '$7 == \"/login\" {print $1}' access.log | sort -u | wc -l", "grep -c /login access.log",
        "grep ' /login ' access.log | cut -d' ' -f1 | sort | uniq | wc -l",
        check="[[ \"$(tr -d '[:space:]' < \"$out\")\" == 3 ]] || exit 1\n")
# 33
SERVER = "".join(f"12:{i:02d} {'DEBUG' if i % 3 == 0 else 'INFO'} event n{i:02d}\n" for i in range(1, 31))
reports("logs", "the last 10 non-DEBUG lines of server.log",
        {"server.log": SERVER},
        "grep -v DEBUG server.log | tail -10", "tail -10 server.log | grep -v DEBUG", "awk '!/DEBUG/' server.log | tail -n 10",
        has=["n16", "n17", "n19", "n20", "n22", "n23", "n25", "n26", "n28", "n29"], hasnt=["DEBUG", "n14", "n13"])

MAIN = "".join("\n" if i in (5, 11, 22) else f"v{i} = {i * 3}  # row-{i:03d}\n" for i in range(1, 81))
# 34
reports("range", "show lines 40 to 45 of main.py",
        {"main.py": MAIN}, "sed -n '40,45p' main.py", "head -45 main.py", "awk 'NR >= 40 && NR <= 45' main.py",
        has=["row-040", "row-041", "row-042", "row-043", "row-044", "row-045"], hasnt=["row-039", "row-046", "row-001"])
# 35
HOSTS = "".join(f"host-{i:02d}.example.test 10.9.0.{i}\n" for i in range(1, 31))
reports("range", "just line 17 of hosts.txt",
        {"hosts.txt": HOSTS}, "sed -n '17p' hosts.txt", "head -17 hosts.txt", "awk 'NR == 17' hosts.txt",
        check="[[ \"$(cat \"$out\")\" == 'host-17.example.test 10.9.0.17' ]] || exit 1\n")
# 36
TSV = "".join(f"run-{i:02d}\t{i * 7}\tok\n" for i in range(1, 21))
reports("range", "first 3 and last 3 lines of results.tsv",
        {"results.tsv": TSV}, "head -3 results.tsv; tail -3 results.tsv", "head -3 results.tsv",
        "awk 'NR <= 3 {print} {a[NR] = $0} END {for (i = NR - 2; i <= NR; i++) print a[i]}' results.tsv",
        has=["run-01", "run-02", "run-03", "run-18", "run-19", "run-20"], hasnt=["run-04", "run-17", "run-10"])
# 37
reports("range", "Can you show lines 20-25 of main.py with their line numbers? The file has some empty lines and they count.",
        {"main.py": MAIN}, "nl -ba main.py | sed -n '20,25p'", "nl main.py | sed -n '20,25p'",
        "awk 'NR >= 20 && NR <= 25 {print NR \": \" $0}' main.py",
        hasnt=["row-019", "row-026"],
        check="for n in 20 21 23 24 25; do grep -qE \"^[[:space:]]*${n}[^0-9].*row-0${n}\" \"$out\" || exit 1; done\n")
# 38
CHANGELOG = "".join(f"- entry-{i:03d} fixed something\n" for i in range(1, 51))
reports("range", "show CHANGELOG.md starting from line 31 to the end",
        {"CHANGELOG.md": CHANGELOG}, "tail -n +31 CHANGELOG.md", "tail -31 CHANGELOG.md", "sed -n '31,$p' CHANGELOG.md",
        has=["entry-031", "entry-040", "entry-050"], hasnt=["entry-030", "entry-020", "entry-001"])
# 39
reports("patch", "whats different between config.old.yml and config.new.yml, as a unified diff (old first)",
        {"config.old.yml": lines("name: web", "timeout: 30", "retries: 3", "region: eu"),
         "config.new.yml": lines("name: web", "timeout: 60", "retries: 3", "region: eu", "cache: true")},
        "diff -u config.old.yml config.new.yml", "diff -u config.new.yml config.old.yml",
        "git diff --no-index config.old.yml config.new.yml",
        has=["@@"], check="grep -q '^-timeout: 30' \"$out\" || exit 1\ngrep -q '^+timeout: 60' \"$out\" || exit 1\n"
                          "grep -q '^+cache: true' \"$out\" || exit 1\n")
# 40
reports("patch", "compare a.txt with b.txt but ignore differences that are only spacing",
        {"a.txt": lines("name = web", "host = local", "port = 8080", "mode = fast"),
         "b.txt": lines("name  =  web", "host = local   ", "port = 8081", "mode = fast")},
        "diff -w a.txt b.txt", "diff a.txt b.txt", "diff -ub a.txt b.txt",
        has=["8080", "8081"], check="! grep -qE '^[<>+-].*(name|host)' \"$out\" || exit 1\n")

# 41
UTILS = lines("def foo_bar(x):", "    return x", "", "y = foo_bar(1) + foo_bar(2)", "print(foo_bar(y))")
changes("replace", "change every foo_bar to fooBar in utils.py",
        {"utils.py": UTILS, "utils_test.py": "from utils import foo_bar\nassert foo_bar(1) == 1\n"},
        "sed -i '' 's/foo_bar/fooBar/g' utils.py", "sed -i '' 's/foo_bar/fooBar/' utils.py",
        "perl -pi -e 's/foo_bar/fooBar/g' utils.py", expect={"utils.py": UTILS.replace("foo_bar", "fooBar")})
# 42
A_YML = lines("api:", "  url: http://staging.example.test/v2", "  docs: http://staging.example.test/docs http://staging.example.test",
              "  mirror: http://staging-example.test/v2")
B_YML = lines("web:", "  backend: http://staging.example.test", "  cdn: https://cdn.example.test")
changes("replace", "replace http://staging.example.test with https://api.example.test in all the .yml files in deploy",
        {"deploy/a.yml": A_YML, "deploy/b.yml": B_YML, "deploy/notes.txt": "old host was http://staging.example.test\n",
         "other/c.yml": "url: http://staging.example.test\n"},
        r"sed -i '' 's|http://staging\.example\.test|https://api.example.test|g' deploy/*.yml",
        r"sed -i '' 's|http://staging\.example\.test|https://api.example.test|g' deploy/*",
        r"perl -pi -e 's{http://staging\.example\.test}{https://api.example.test}g' deploy/*.yml",
        expect={"deploy/a.yml": A_YML.replace("http://staging.example.test", "https://api.example.test"),
                "deploy/b.yml": B_YML.replace("http://staging.example.test", "https://api.example.test")})
# 43
C1 = lines("upstream = http://10.0.0.1/api/v1/users", "health = /api/v1/ping", "docs = /api/v3/docs")
C2 = lines("proxy_pass /api/v1;", "# api/v1 is deprecated")
changes("replace", "Replace api/v1 with api/v2 in every .conf file here and keep the originals as .bak files.",
        {"gateway.conf": C1, "edge.conf": C2, "routes.txt": "api/v1 routes are listed here\n"},
        "sed -i.bak 's|api/v1|api/v2|g' *.conf", "sed -i '' 's|api/v1|api/v2|g' *.conf",
        "perl -pi.bak -e 's{api/v1}{api/v2}g' *.conf",
        expect={"gateway.conf": C1.replace("api/v1", "api/v2"), "edge.conf": C2.replace("api/v1", "api/v2"),
                "gateway.conf.bak": C1, "edge.conf.bak": C2})
# 44
HOSTSCFG = lines("db-1 enabled", "web-1 enabled", "db-2 enabled", "web-db-3 enabled", "cache-1 disabled", "db-4 enabled")
changes("replace", "in hosts.cfg change enabled to disabled but only on the lines that start with db-",
        {"hosts.cfg": HOSTSCFG},
        "sed -i '' '/^db-/s/enabled/disabled/' hosts.cfg", "sed -i '' 's/enabled/disabled/' hosts.cfg",
        "awk '/^db-/ {sub(/enabled/, \"disabled\")} 1' hosts.cfg > hosts.cfg.tmp && mv hosts.cfg.tmp hosts.cfg",
        expect={"hosts.cfg": lines("db-1 disabled", "web-1 enabled", "db-2 disabled", "web-db-3 enabled", "cache-1 disabled", "db-4 disabled")})
# 45
changes("replace", "replace only the very first TBD in release-notes.md with 2026-03-04, the later ones stay",
        {"release-notes.md": lines("# Release 2.0", "", "Date: TBD", "Owner: TBD", "Notes: TBD and TBD")},
        "perl -pi -e '$n++ if !$n && s/TBD/2026-03-04/' release-notes.md", "sed -i '' 's/TBD/2026-03-04/' release-notes.md",
        "sed -i '' '1,/TBD/s/TBD/2026-03-04/' release-notes.md",
        expect={"release-notes.md": lines("# Release 2.0", "", "Date: 2026-03-04", "Owner: TBD", "Notes: TBD and TBD")})
# 46
SQL = lines("SELECT id, order_id, name", "FROM orders", "WHERE id = 5 AND idx > 2 AND valid = 1", "ORDER BY id;")
changes("replace", "rename the column id to user_id in query.sql. whole word only, order_id idx and valid must not change",
        {"query.sql": SQL},
        "sed -i '' 's/[[:<:]]id[[:>:]]/user_id/g' query.sql", "sed -i '' 's/id/user_id/g' query.sql",
        r"perl -pi -e 's/\bid\b/user_id/g' query.sql",
        expect={"query.sql": lines("SELECT user_id, order_id, name", "FROM orders", "WHERE user_id = 5 AND idx > 2 AND valid = 1", "ORDER BY user_id;")})
# 47
PATHS = lines("PATH=/usr/local/bin:/usr/bin:/bin", "TOOL=/usr/local/bin/tool --prefix /usr/local/bin", "LIB=/usr/local/lib")
changes("replace", "in paths.env change /usr/local/bin to /opt/tools/bin everywhere",
        {"paths.env": PATHS, "paths.env.sample": PATHS},
        "sed -i '' 's|/usr/local/bin|/opt/tools/bin|g' paths.env", "sed -i '' 's|/usr/local/bin|/opt/tools/bin|g' paths.env*",
        "perl -pi -e 's#/usr/local/bin#/opt/tools/bin#g' paths.env",
        expect={"paths.env": PATHS.replace("/usr/local/bin", "/opt/tools/bin")})
# 48
CRED = lines("Written by Tom and Jerry", "Music: Tom and Jerry, with Ann and Bob", "Thanks to Jerry and Tom")
changes("replace", "credits.txt says 'Tom and Jerry' in a couple of places, make it 'Tom & Jerry'",
        {"credits.txt": CRED},
        r"sed -i '' 's/Tom and Jerry/Tom \& Jerry/g' credits.txt", "sed -i '' 's/Tom and Jerry/Tom & Jerry/g' credits.txt",
        "perl -pi -e 's/Tom and Jerry/Tom & Jerry/g' credits.txt",
        expect={"credits.txt": CRED.replace("Tom and Jerry", "Tom & Jerry")})
# 49
PKG = lines("{", '  "name": "shop",', '  "version": "1.4.2",', '  "dependencies": {', '    "left-pad": "1.4.2",', '    "x": "1x4y2"', "  }", "}")
changes("replace", 'bump "version": "1.4.2" to "version": "1.5.0" in package.json. there is a dependency pinned at 1.4.2 too, leave that',
        {"package.json": PKG, "package-lock.json": '{"version": "1.4.2"}\n'},
        r"""sed -i '' 's/"version": "1\.4\.2"/"version": "1.5.0"/' package.json""", "sed -i '' 's/1.4.2/1.5.0/g' package.json",
        r"""perl -pi -e 's/"version": "1\.4\.2"/"version": "1.5.0"/' package.json""",
        expect={"package.json": PKG.replace('"version": "1.4.2"', '"version": "1.5.0"')})
# 50
FAQ = lines("We don't ship on weekends.", "Please don't email twice, we don't mind waiting.", "Donations are welcome.")
changes("replace", "change don't to do not in faq.txt",
        {"faq.txt": FAQ},
        """sed -i '' "s/don't/do not/g" faq.txt""", """sed -i '' "s/don't/do not/" faq.txt""",
        """perl -pi -e "s/don't/do not/g" faq.txt""", expect={"faq.txt": FAQ.replace("don't", "do not")})
