"""Batch 1: finding text in files, and the first log reports."""
from common import reports, lines, q


def near(name, number):
    """Check line: some stdout line names the file and carries the number as a whole number."""
    return f"grep -F -- {q(name)} \"$out\" | sed 's/{name.replace('.', '[.]')}//' | grep -qE '(^|[^0-9]){number}([^0-9]|$)' || exit 1\n"


def pair(a, b):
    """Check line: some stdout line is exactly the two values, in either order."""
    return f"grep -qE '^[[:space:]]*({a}[[:space:]:=,|-]+{b}|{b}[[:space:]:=,|-]+{a})[[:space:]]*$' \"$out\" || exit 1\n"


# 1
reports("find", "which files under src mention parseConfig",
        {"src/main.js": "const c = parseConfig(path);\n", "src/lib/loader.js": "export function parseConfig(p) {}\n",
         "src/legacy.js": "// parseconfig was removed\nfunction parse_config() {}\n",
         "docs/notes.md": "parseConfig is documented here\n", "src/index.html": "<p>hello</p>\n"},
        "grep -rl parseConfig src", "grep -rli parseconfig .", "find src -type f -exec grep -l 'parseConfig' {} +",
        has=["src/main.js", "src/lib/loader.js"], hasnt=["legacy.js", "notes.md", "index.html"])
# 2
reports("find", "any file in here or below that says todo? upper or lower case doesnt matter, just the file names",
        {"notes.txt": "TODO: call the bank\n", "plan.md": "# Todo list\n- paint\n", "done.txt": "nothing left to do\n",
         "sub/later.txt": "todo later: taxes\n", "sub/photo.txt": "to do list photo\n"},
        "grep -rli todo .", "grep -rl todo .", "find . -type f -exec grep -li todo {} +",
        has=["notes.txt", "plan.md", "sub/later.txt"], hasnt=["done.txt", "photo.txt"])
# 3
reports("find", "List the files in this folder where the word log appears on its own. login, catalog and logger should not count.",
        {"a.txt": "write to the log file\n", "b.txt": "login failed twice\n", "c.txt": "catalog of logger things\n",
         "d.txt": "rotate it, then check the log.\n", "e.txt": "blog post draft\n"},
        "grep -lw log *", "grep -l log *", "grep -l '[[:<:]]log[[:>:]]' *",
        has=["a.txt", "d.txt"], hasnt=["b.txt", "c.txt", "e.txt"])
# 4
reports("find", "where do we call price[0].total( exactly? need file name and line number",
        {"cart.js": "function sum(price) {\n  // first item\n  const t = price[0].total();\n  return t;\n}\n",
         "other.js": "let x = price0xtotal(1);\nlet y = price0.total(2);\n", "readme.txt": "prices and totals\n"},
        "grep -rnF 'price[0].total(' .", "grep -rn 'price[0].total(' .", r"grep -rn 'price\[0\]\.total(' .",
        has=["cart.js"], hasnt=["other.js", "readme.txt"],
        check="grep -qE 'cart[.]js[^0-9]*3[^0-9]' \"$out\" || exit 1\n")
# 5
reports("find", "find TIMEOUT_MS but only in the python files, whole tree. file names are enough",
        {"app.py": "TIMEOUT_MS = 500\n", "util/net.py": "from app import TIMEOUT_MS\n", "util/io.py": "BUFFER = 4096\n",
         "config.json": '{"TIMEOUT_MS": 500}\n', "README.md": "Set TIMEOUT_MS to tune.\n", "build/app.pyc.txt": "TIMEOUT_MS\n"},
        "grep -rl --include='*.py' TIMEOUT_MS .", "grep -rl TIMEOUT_MS .", "find . -name '*.py' -exec grep -l TIMEOUT_MS {} +",
        has=["app.py", "util/net.py"], hasnt=["config.json", "README.md", "pyc", "io.py"])
# 6
reports("find", "Search this project for lodash.merge with line numbers, but please skip node_modules.",
        {"src/index.js": "import _ from 'lodash';\nconst out = lodash.merge(a, b);\n", "lib/util.js": "// helper\n\n\nmodule.exports = lodash.merge;\n",
         "node_modules/lodash/merge.js": "// lodash.merge implementation\n", "node_modules/x/readme.md": "uses lodash.merge\n",
         "src/other.js": "const lodashXmerge = 1;\n"},
        r"grep -rn --exclude-dir=node_modules 'lodash\.merge' .", "grep -rn 'lodash.merge' .",
        "grep -rnF --exclude-dir=node_modules lodash.merge .",
        has=["src/index.js", "lib/util.js"], hasnt=["node_modules", "other.js"],
        check="grep -qE 'index[.]js[^0-9]*2[^0-9]' \"$out\" || exit 1\ngrep -qE 'util[.]js[^0-9]*4[^0-9]' \"$out\" || exit 1\n")
# 7
reports("find", "which files contain the string deadbeef? ignore whatever is inside .git",
        {"src/mem.c": "#define MAGIC 0xdeadbeef\n", "test/mem_test.c": "assert(m == 0xdeadbeef);\n", "src/io.c": "#define MAGIC 0xcafe\n",
         ".git/packed-refs": "deadbeef00000000000000000000000000000000 refs/heads/main\n", ".git/HEAD": "ref: refs/heads/main\n",
         ".git/logs/HEAD": "0000 deadbeef Sam <s@example.com> commit: init\n"},
        "grep -rl --exclude-dir=.git deadbeef .", "grep -rl deadbeef .",
        "find . -path ./.git -prune -o -type f -exec grep -l deadbeef {} +",
        has=["src/mem.c", "test/mem_test.c"], hasnt=[".git", "io.c"])
# 8
reports("find", "how many lines in each .log file here have WARN in them",
        {"api.log": "WARN slow\nINFO ok\nWARN retry WARN again\nERROR x\nWARN cache\n", "worker.log": "INFO a\nWARN b\n",
         "db.log": "INFO up\nINFO down\n", "notes.txt": "WARN\nWARN\nWARN\nWARN\nWARN\n"},
        "grep -c WARN *.log", "grep -c WARN *", 'for f in *.log; do echo "$f $(grep -c WARN "$f")"; done',
        hasnt=["notes.txt"], check=near("api.log", 3) + near("worker.log", 1))
# 9
reports("find", "Which of the .sh scripts in bin are missing 'set -e'?",
        {"bin/build.sh": "#!/bin/sh\nset -e\nmake\n", "bin/deploy.sh": "#!/bin/sh\nrsync -a out/ host:\n",
         "bin/clean.sh": "#!/bin/sh\nrm -rf out\n", "bin/test.sh": "#!/bin/sh\nset -eu\nmake test\n",
         "bin/readme.txt": "scripts live here\n", "tools/extra.sh": "#!/bin/sh\necho hi\n"},
        "grep -L 'set -e' bin/*.sh", "grep -l 'set -e' bin/*.sh",
        "for f in bin/*.sh; do grep -q 'set -e' \"$f\" || echo \"$f\"; done",
        has=["deploy.sh", "clean.sh"], hasnt=["build.sh", "test.sh", "readme.txt", "extra.sh"])
# 10
reports("find", "which markdown files anywhere under docs talk about \"rate limit\"",
        {"docs/api guide.md": "Every key has a rate limit of 60/min.\n", "docs/old/limits.md": "The rate limit was 30.\n",
         "docs/intro.md": "We rate things. There is a limit.\n", "docs/faq.txt": "What is the rate limit?\n",
         "rate": "not a doc\n", "limit": "the rate limit file\n"},
        "grep -rl --include='*.md' 'rate limit' docs", "grep -rl rate limit docs",
        "find docs -name '*.md' -exec grep -l 'rate limit' {} +",
        has=["docs/api guide.md", "docs/old/limits.md"], hasnt=["intro.md", "faq.txt"])
# 11
reports("find", "how many times does ERROR show up in server.log in total? some lines have it more than once so dont just count lines",
        {"server.log": lines("10:00 ERROR disk ERROR retry", "10:01 INFO fine", "10:02 ERROR net", "10:03 error lowercase",
                             "10:04 ERROR a ERROR b ERROR c", "10:05 WARN x", "10:06 ERROR y", "10:07 ERROR z", "10:08 ERROR last"),
         "server.log.1": "ERROR\nERROR\n"},
        "grep -o ERROR server.log | wc -l", "grep -c ERROR server.log", "grep -ow ERROR server.log | wc -l | tr -d ' '",
        check="[[ \"$(tr -d '[:space:]' < \"$out\")\" == 9 ]] || exit 1\n")
# 12
reports("find", "show me the lines in nginx.conf that mention either listen or server_name, with their line numbers",
        {"nginx.conf": lines("server {", "    root /var/www;", "    listen 8080;", "    index index.html;", "    server_name example.test;", "}"),
         "nginx.conf.default": "listen 80;\n"},
        "grep -nE 'listen|server_name' nginx.conf", "grep -n 'listen|server_name' nginx.conf",
        "grep -n -e listen -e server_name nginx.conf",
        has=["listen 8080;", "server_name example.test;"], hasnt=["root /var/www", "index.html", "listen 80;"],
        check="grep -qE '^[[:space:]]*3[^0-9].*listen' \"$out\" || exit 1\ngrep -qE '^[[:space:]]*5[^0-9].*server_name' \"$out\" || exit 1\n")
# 13
reports("find", "print app.conf minus the comment lines (the # ones) and minus the blank lines",
        {"app.conf": lines("# main settings", "name = shop", "", "  # indented note", "color = #ff0000", "   ", "port = 8000", "#port = 9000")},
        r"grep -vE '^[[:space:]]*(#|$)' app.conf", "grep -v '#' app.conf", r"sed -E '/^[[:space:]]*(#|$)/d' app.conf",
        has=["name = shop", "color = #ff0000", "port = 8000"], hasnt=["main settings", "indented note", "9000"],
        check="! grep -q '^[[:space:]]*$' \"$out\" || exit 1\n")
# 14
reports("find", "crash.log has a line with 'panic:' somewhere. show it with 2 lines before and after",
        {"crash.log": lines("boot step-01", "load step-02", "mount step-03", "start step-04", "panic: nil map step-05",
                            "trace step-06", "trace step-07", "exit step-08", "done step-09")},
        "grep -C 2 'panic:' crash.log", "grep 'panic:' crash.log", "grep -B2 -A2 panic: crash.log",
        has=["step-03", "step-04", "step-05", "step-06", "step-07"], hasnt=["step-02", "step-08"])
# 15
reports("find", "I need the files that have both 'import React' and 'useState' in them, anywhere in this tree. Some names have spaces.",
        {"src/App.jsx": "import React from 'react';\nconst [a, b] = useState(0);\n",
         "src/My Widget.jsx": "import React, { useState } from 'react';\n",
         "src/Hooks.js": "export const useCount = () => useState(0);\n", "src/Legacy.jsx": "import React from 'react';\nclass X {}\n",
         "src/plain.css": "body {}\n"},
        "grep -rl --null 'import React' . | xargs -0 grep -l useState", "grep -rlE 'import React|useState' .",
        r"find . -type f -exec grep -q 'import React' {} \; -exec grep -l useState {} \;",
        has=["src/App.jsx", "src/My Widget.jsx"], hasnt=["Hooks.js", "Legacy.jsx", "plain.css"])
# 16
reports("find", "total number of lines with FIXME across all the .c and .h files under src, just one number",
        {"src/a.c": "// FIXME one\nint x;\n// FIXME two\n", "src/a.h": "// FIXME three\n", "src/deep/b.c": "/* FIXME four */\n/* FIXME five FIXME */\n",
         "src/deep/b.h": "// FIXME six\n// FIXME seven\n", "src/notes.txt": "FIXME eight\nFIXME nine\n", "test/t.c": "// FIXME ten\n"},
        "grep -rh --include='*.c' --include='*.h' FIXME src | wc -l", "grep -rc FIXME src",
        r"find src \( -name '*.c' -o -name '*.h' \) -exec cat {} + | grep -c FIXME",
        check="[[ \"$(tr -d '[:space:]' < \"$out\")\" == 7 ]] || exit 1\n")
# 17
reports("find", "which lines of the Makefile use -O2",
        {"Makefile": lines("CC = cc", "CFLAGS = -O2 -Wall", "debug: CFLAGS = -O0 -g", "release: CFLAGS += -O2 -DNDEBUG", "all: main.o"),
         "2": "Makefile mentioned here\n"},
        "grep -e -O2 Makefile", "grep -O2 Makefile", "grep -- -O2 Makefile",
        has=["CFLAGS = -O2 -Wall", "CFLAGS += -O2 -DNDEBUG"], hasnt=["-O0", "CC = cc", "main.o"])
# 18
reports("find", 'which json files under data have   "status": "failed"   in them?',
        {"data/run1.json": '{"id": 1, "status": "failed"}\n', "data/2026/run7.json": '{\n  "id": 7,\n  "status": "failed"\n}\n',
         "data/run2.json": '{"id": 2, "status": "ok", "message": "never failed"}\n', "data/run3.txt": '"status": "failed"\n',
         "data/run4.json": '{"status":  "passed", "failed": 0}\n'},
        "grep -rl --include='*.json' '\"status\": \"failed\"' data", "grep -rl --include='*.json' failed data",
        "find data -name '*.json' -exec grep -lF '\"status\": \"failed\"' {} +",
        has=["data/run1.json", "data/2026/run7.json"], hasnt=["run2", "run3", "run4"])
# 19
reports("find", "do any of the rotated logs (the .gz ones) mention OutOfMemory? which ones",
        {"current.log": "java.lang.OutOfMemoryError now\n", "app.log.1": "all quiet\n",
         "app.log.2": "start\njava.lang.OutOfMemoryError: heap\nstop\n", "app.log.3": "out of memory? no\n",
         "app.log.4": "OutOfMemory killer ran\n"},
        "zgrep -l OutOfMemory *.gz", "grep -l OutOfMemory *",
        'for f in *.gz; do gunzip -c "$f" | grep -q OutOfMemory && echo "$f"; done',
        has=["app.log.2.gz", "app.log.4.gz"], hasnt=["app.log.1.gz", "app.log.3.gz", "current.log"],
        setup="gzip -n app.log.1 app.log.2 app.log.3 app.log.4\n")
# 20
reports("find", "pull out every email address that appears in contacts.txt, one per line, no repeats",
        {"contacts.txt": lines("Ana Ruiz <ana.ruiz@example.com> called twice", "send invoices to billing@shop.example.org please",
                               "no address on this line, just @ a sign", "ana.ruiz@example.com again; cc: lee_w+work@mail.example.net",
                               "Tom (tom@example.com) and billing@shop.example.org")},
        r"grep -oE '[[:alnum:]._%+-]+@[[:alnum:].-]+\.[[:alpha:]]{2,}' contacts.txt | sort -u",
        "grep -E '@' contacts.txt | sort -u",
        r"grep -Eo '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]+' contacts.txt | sort | uniq",
        check="[[ \"$(tr -d ' \\t' < \"$out\" | sort)\" == $'ana.ruiz@example.com\\nbilling@shop.example.org\\nlee_w+work@mail.example.net\\ntom@example.com' ]] || exit 1\n")

APP_LOG = lines(
    "2026-03-04 13:59:58 ERROR early failure e01", "2026-03-04 14:00:07 INFO request ok i02",
    "2026-03-04 14:05:41 ERROR db connection refused e03", "2026-03-04 14:30:00 WARN slow query w04",
    "2026-03-04 14:44:19 ERROR upstream 502 e05", "2026-03-04 14:59:59 ERROR queue full e06",
    "2026-03-04 15:01:14 ERROR late failure e07", "2026-03-04 16:14:00 INFO request ok i08",
    "2026-03-05 14:20:00 ERROR next day failure e09")
# 21
reports("logs", "show the ERROR lines from app.log between 14:00 and 15:00 on march 4th 2026",
        {"app.log": APP_LOG},
        "awk '$1 == \"2026-03-04\" && $2 >= \"14:00:00\" && $2 < \"15:00:00\" && $3 == \"ERROR\"' app.log",
        "grep ERROR app.log", "grep '^2026-03-04 14:' app.log | grep ERROR",
        has=["e03", "e05", "e06"], hasnt=["e01", "i02", "w04", "e07", "e09"])

IPS = ["10.0.0.5", "192.168.1.20", "10.0.0.5", "172.16.0.9", "10.0.0.1", "10.0.0.5", "192.168.1.20", "8.8.8.8",
       "10.0.0.5", "172.16.0.9", "192.168.1.20", "10.0.0.2", "10.0.0.5", "10.0.0.1", "172.16.0.9", "192.168.1.20", "10.0.0.5"]
ACCESS = "".join(f'{ip} - - [04/Mar/2026:10:{i:02d}:11 +0000] "GET /page{i} HTTP/1.1" 200 {300 + i}\n' for i, ip in enumerate(IPS))
# 22
reports("logs", "top 3 client IPs in access.log by number of requests",
        {"access.log": ACCESS},
        "awk '{print $1}' access.log | sort | uniq -c | sort -rn | head -3",
        "awk '{print $1}' access.log | sort | uniq -c | head -3",
        "cut -d' ' -f1 access.log | sort | uniq -c | sort -nr | head -n 3",
        has=["10.0.0.5", "192.168.1.20", "172.16.0.9"], hasnt=["10.0.0.1", "10.0.0.2", "8.8.8.8"],
        check="grep -v '^[[:space:]]*$' \"$out\" | head -1 | grep -qF 10.0.0.5 || exit 1\n")

CODES = [200, 200, 404, 200, 500, 200, 404, 200, 301, 200, 404, 200, 500, 200, 404, 200]
ACCESS2 = "".join(f'10.1.0.{i % 4 + 1} - - [04/Mar/2026:1{i % 3}:{i:02d}:07 +0000] "GET /p/{chr(97 + i)} HTTP/1.1" {c} {1000 + 37 * i}\n'
                  for i, c in enumerate(CODES))
# 23
reports("logs", "break down access.log by http status code, how many of each",
        {"access.log": ACCESS2},
        "awk '{print $9}' access.log | sort | uniq -c", "awk '{print $1}' access.log | sort | uniq -c",
        "awk '{c[$9]++} END {for (s in c) print s, c[s]}' access.log",
        check=pair(200, 9) + pair(404, 4) + pair(500, 2) + pair(301, 1))
# 24
DEPLOY = "".join(lines(f"09:{i:02d} deploy step s{i:02d}", f"09:{i:02d} rollback requested id=R{i:02d}") for i in range(1, 9))
DEPLOY += lines("10:00 deploy finished", "10:01 health check ok", "10:02 notify sent", "10:03 idle", "10:04 idle", "10:05 idle")
reports("logs", "last 5 lines in deploy.log that mention rollback",
        {"deploy.log": DEPLOY},
        "grep rollback deploy.log | tail -5", "tail -5 deploy.log | grep rollback", "grep rollback deploy.log | tail -n 5",
        has=["R04", "R05", "R06", "R07", "R08"], hasnt=["R03", "R01", "idle", "deploy step"])
# 25
MSG = lines("L1 short one", "L2 " + "b" * 60, "L3 " + "c" * 90, "L4 tiny", "L5 " + "e" * 77, "L6 " + "f" * 76, "L7 " + "g" * 78)
reports("logs", "print the lines of messages.txt that are longer than 80 characters",
        {"messages.txt": MSG},
        "awk 'length > 80' messages.txt", "awk 'length >= 80' messages.txt", "grep -E '^.{81,}$' messages.txt",
        has=["L3", "L7"], hasnt=["L1", "L2", "L4", "L5", "L6"])
