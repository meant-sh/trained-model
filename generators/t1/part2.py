"""Theme 1, part 2: counting against deleting, age and size filters, lines of text."""
from caselib import f, q
from part1 import without, moved

OLD = "202406011200"


def exact(text):
    """zsh test: stdout is exactly this text, ignoring trailing newlines."""
    return f'[[ "$(<"$MEANT_STDOUT")" == {q(text.rstrip(chr(10)))} ]] || exit 30'


def beside(value, name):
    """Regex: a number printed on the same line as a file name, in either order."""
    n = name.replace(".", "\\.")
    return f"(^|[^0-9]){value}[[:space:]]+(\\./)?{n}([[:space:]]|$)|{n}:?[[:space:]]+{value}([^0-9]|$)"


def add_all(b):
    """Add this part's cases to the book."""
    # ---- count against delete ----
    fs = {n: None for n in ["access.log", "error.log", "cron.log", "auth.log", "mail.log", "ftp.log", "debug.log",
                             "access.log.gz", "logrotate.conf", "old/access.log"]}
    b.add("count-or-delete", "how many .log files are in this folder", "ls -1 -- *.log | wc -l", fs, out=dict(count=7),
          wrong=["rm -- *.log", "find . -name '*.log' | wc -l", "ls | wc -l"],
          alt=["print -rl -- *.log | wc -l", "find . -maxdepth 1 -name '*.log' | wc -l"])

    fs = {n: None for n in ["cpu.trace", "mem.trace", "io 2.trace", "net.trace", "trace.md", "cpu.trace.keep", "saved/gold.trace"]}
    b.add("count-or-delete", "delete the .trace files in this folder", "rm -- *.trace", fs,
          expect=without(fs, ["cpu.trace", "mem.trace", "io 2.trace", "net.trace"]),
          wrong=["ls -1 -- *.trace | wc -l", "find . -name '*.trace' -delete", "rm -- *trace*"],
          alt=["rm -f -- ./*.trace", "find . -maxdepth 1 -name '*.trace' -delete"])

    fs = {n: None for n in ["src/main.c", "src/util.c", "src/util.h", "src/net/tcp.c", "src/net/udp.c", "src/net/tls/cert.c",
                             "src/ui/window.c", "src/ui/menu.c", "src/ui/icons/app.icns", "Makefile", "README.md"]}
    b.add("count-or-delete", "How many files are there under src in total, subfolders included?", "find src -type f | wc -l", fs,
          out=dict(count=9), wrong=["rm -rf src", "ls src | wc -l", "find . -type f | wc -l", "find src | wc -l"],
          alt=["print -rl -- src/**/*(.) | wc -l", "find src -type f -print | wc -l | tr -d ' '"])

    fs = {n: None for n in ["build/app.bin", "build/.cache-id", "build/obj/main.o", "build/obj/util.o", "source/main.c", "build.sh"]}
    b.add("count-or-delete", "empty out the build folder, but the folder itself should stay", "rm -rf -- build/*(D)", fs,
          expect={"build/": "DIR", "source/main.c": None, "build.sh": None},
          wrong=["find build -type f | wc -l", "rm -rf build", "rm -rf -- build/*", "rm -rf -- *"],
          alt=["find build -mindepth 1 -delete", "rm -rf build && mkdir build"])

    lines = lambda n: "".join(f"row{i},x\n" for i in range(n))
    fs = {"jan.csv": lines(12), "feb.csv": lines(31), "mar.csv": lines(7), "summary.txt": lines(99), "raw/apr.csv": lines(55)}
    b.add("count-or-delete", "how many lines does each csv here have", "wc -l -- *.csv", fs,
          out=dict(regex=[beside(12, "jan.csv"), beside(31, "feb.csv"), beside(7, "mar.csv")], no=["summary.txt"]),
          wrong=["rm -- *.csv", "wc -l -- *", "ls -l -- *.csv", "wc -c -- *.csv"],
          alt=["for x in *.csv; do print -r -- \"$x $(wc -l < \"$x\")\"; done", "grep -c '' -- *.csv | tr ':' ' '"])

    fs = {"notes.log": lines(40), "notes.txt": lines(40), "notes.log.1": lines(40)}
    b.add("count-or-delete", "clear out notes.log but keep the file", ": > notes.log", fs, expect=dict(fs, **{"notes.log": ""}),
          wrong=["rm notes.log", "wc -l notes.log", ": > notes.txt", "for x in notes.*; do : > $x; done"],
          alt=["cp /dev/null notes.log", "truncate -s 0 notes.log"])

    fs = {"server.log": f(z=4096), "server.log.1": f(z=20000), "server.conf": f(z=120)}
    b.add("count-or-delete", "how big is server.log", "ls -lh server.log", fs,
          out=dict(regex=["4\\.0 ?[Kk]|4 ?[Kk]|(^|[^0-9])4096([^0-9]|$)"]),
          wrong=[": > server.log", "ls -lh server.log.1", "rm server.log"],
          alt=["du -h server.log", "stat -f '%z' server.log", "wc -c server.log"])

    fs = {"placeholder.txt": f(z=0), "TODO": f(z=0), ".gitkeep": f(z=0), "draft 2.md": f(z=0), "lock": f(z=0),
          "ideas.md": f(z=300), "plan.md": f(z=20), "sub/empty.dat": f(z=0)}
    b.add("count-or-delete", "count the empty files in this folder (not hidden ones, not subfolders)",
          "print -rl -- *(.L0) | wc -l", fs, out=dict(count=4),
          wrong=["rm -- *(.L0)", "find . -type f -empty | wc -l", "ls | wc -l"],
          alt=["find . -maxdepth 1 -type f -empty ! -name '.*' | wc -l", "ls -1d -- *(.L0) | wc -l"])

    fs = {"stub.py": f(z=0), "__init__.py": f(z=0), "notes 1.txt": f(z=0), "main.py": f(z=900), "conf.py": f(z=64), "pkg/__init__.py": f(z=0)}
    b.add("count-or-delete", "list the empty files in this folder", "print -rl -- *(.L0)", fs,
          out=dict(yes=["stub.py", "__init__.py", "notes 1.txt"], no=["main.py", "conf.py"], nogrep=["pkg"]),
          wrong=["rm -- *(.L0)", "find . -type f -empty", "print -rl -- *(.)"],
          alt=["find . -maxdepth 1 -type f -empty", "ls -l -- *(.L0)"])

    fs = {"out.txt": f(z=0), "err.txt": f(z=0), "result 3.json": f(z=0), "result 1.json": f(z=700), "result 2.json": f(z=64), "keep/.gitkeep": f(z=0), "keep/blank.txt": f(z=0)}
    b.add("count-or-delete", "delete the empty files in this folder", "rm -- *(.L0)", fs,
          expect=without(fs, ["out.txt", "err.txt", "result 3.json"]),
          wrong=["print -rl -- *(.L0)", "find . -type f -empty -delete", "rm -- *(.)"],
          alt=["find . -maxdepth 1 -type f -empty -delete", "rm -f -- ./*(.L0)"])

    fs = {"a/one.txt": f(z=0), "a/b/two.txt": f(z=0), "a/b/c/three.log": f(z=0), "top.txt": f(z=0), "a/full.txt": f(z=10), "a/b/data.bin": f(z=2000), "readme.txt": f(z=40)}
    b.add("count-or-delete", "Which files anywhere under this folder are empty?", "find . -type f -empty", fs,
          out=dict(yes=["one.txt", "two.txt", "three.log", "top.txt"], no=["full.txt", "data.bin", "readme.txt"]),
          wrong=["find . -type f -empty -delete", "print -rl -- *(.L0)", "find . -type f"],
          alt=["print -rl -- **/*(.L0)", "find . -type f -size 0 -print"])

    fs = {"x/alpha.tmp": f(z=0), "x/y/beta.tmp": f(z=0), "x/y/z/gamma.out": f(z=0), "delta.out": f(z=0), "x/kept.tmp": f(z=10), "x/y/model.bin": f(z=2000), "index.txt": f(z=40)}
    b.add("count-or-delete", "Delete every empty file anywhere under this folder.", "find . -type f -empty -delete", fs,
          expect=without(fs, ["x/alpha.tmp", "x/y/beta.tmp", "x/y/z/gamma.out", "delta.out"]) | {"x/y/z/": "DIR"},
          wrong=["find . -type f -empty", "rm -- *(.L0)", "find . -empty -delete", "find . -name '*.tmp' -delete"],
          alt=["rm -- **/*(.L0)", "find . -type f -size 0 -exec rm -- {} +"])

    # ---- age and size filters ----
    fs = {"tmp/session-a.dat": f(t=OLD), "tmp/session-b.dat": f(t="202403011200"), "tmp/upload part.bin": f(t=OLD),
          "tmp/fresh.dat": f(), "tmp/now.lock": f(), "ancient.dat": f(t=OLD)}
    fresh = "touch -- tmp/fresh.dat tmp/now.lock"
    b.add("age-size-filter", "which files in tmp haven't been modified in more than 30 days", "find tmp -type f -mtime +30", fs,
          extra_setup=fresh, out=dict(yes=["session-a.dat", "session-b.dat", "upload part.bin"], no=["fresh.dat", "now.lock", "ancient.dat"]),
          wrong=["find tmp -type f -mtime +30 -delete", "find tmp -type f -mtime -30", "find tmp -type f"],
          alt=["print -rl -- tmp/*(.m+30)", "find tmp -type f -mtime +30 -print"])

    fs = {"cache/thumb-01.bin": f(t=OLD), "cache/thumb-02.bin": f(t="202403011200"), "cache/page index.db": f(t=OLD),
          "cache/today.bin": f(), "cache/warm.db": f(), "old-notes.txt": f(t=OLD)}
    b.add("age-size-filter", "delete the files in cache that haven't been modified in more than 30 days",
          "find cache -type f -mtime +30 -delete", fs, extra_setup="touch -- cache/today.bin cache/warm.db",
          expect=without(fs, ["cache/thumb-01.bin", "cache/thumb-02.bin", "cache/page index.db"]),
          wrong=["find cache -type f -mtime +30", "rm -rf cache", "find . -type f -mtime +30 -delete", "find cache -type f -mtime -30 -delete"],
          alt=["rm -- cache/*(.m+30)", "find cache -type f -mtime +30 -exec rm -- {} +"])

    fs = {"docs/guide.md": f(t=OLD), "docs/api/auth.md": f(), "docs/api/users.md": f(t=OLD), "docs/changelog.md": f(),
          "docs/img/logo.svg": f(t=OLD), "today.md": f()}
    b.add("age-size-filter", "What files under docs were changed in the last 24 hours?", "find docs -type f -mtime -1", fs,
          extra_setup="touch -- docs/api/auth.md docs/changelog.md today.md",
          out=dict(yes=["auth.md", "changelog.md"], no=["guide.md", "users.md", "logo.svg", "today.md"]),
          wrong=["find docs -type f -mtime -1 -delete", "find docs -type f -mtime +1", "find docs -type f"],
          alt=["print -rl -- docs/**/*(.mh-24)", "find docs -type f -mtime -1 -print"])

    fs = {"logs/app-2024-03.log": f(t="202403311200"), "logs/app-2024-04.log": f(t="202404301200"), "logs/worker 1.log": f(t=OLD),
          "logs/app-current.log": f(), "logs/worker 2.log": f(), "old/app-2023-12.log": f(t="202312311200"), "stale.log": f(t=OLD)}
    b.add("age-size-filter", "move everything in logs older than 90 days into old", "find logs -type f -mtime +90 -exec mv -n -- {} old/ \\;", fs,
          extra_setup="touch -- logs/app-current.log 'logs/worker 2.log'",
          expect=moved(fs, ["logs/app-2024-03.log", "logs/app-2024-04.log", "logs/worker 1.log"], "old/"),
          wrong=["find logs -type f -mtime +90", "mv -n -- logs/* old/", "find logs -type f -mtime +90 -delete", "find . -type f -mtime +90 -exec mv -n -- {} old/ \\;"],
          alt=["mv -n -- logs/*(.m+90) old/", "find logs -type f -mtime +90 -exec mv -- {} old/ \\;"])

    fs = {"uploads/keynote.mov": f(z=2200000), "uploads/scan batch.pdf": f(z=1600000), "uploads/avatar.png": f(z=300000),
          "uploads/form.txt": f(z=900), "installer.pkg": f(z=1800000)}
    b.add("age-size-filter", "list the files in uploads that are bigger than 1 MB", "find uploads -type f -size +1M", fs,
          out=dict(yes=["keynote.mov", "scan batch.pdf"], no=["avatar.png", "form.txt", "installer.pkg"]),
          wrong=["find uploads -type f -size +1M -delete", "find uploads -type f -size -1M", "ls -l uploads"],
          alt=["print -rl -- uploads/*(.Lm+1)", "find uploads -type f -size +1024k -exec ls -lh {} +"])

    fs = {"attachments/deck final.pptx": f(z=2100000), "attachments/raw.zip": f(z=1500000), "attachments/sig.png": f(z=280000),
          "attachments/memo.txt": f(z=700), "backup.tar": f(z=1900000)}
    b.add("age-size-filter", "delete the files in attachments that are bigger than 1 MB", "find attachments -type f -size +1M -delete", fs,
          expect=without(fs, ["attachments/deck final.pptx", "attachments/raw.zip"]),
          wrong=["find attachments -type f -size +1M", "find . -type f -size +1M -delete", "rm -rf attachments", "find attachments -type f -size -1M -delete"],
          alt=["rm -- attachments/*(.Lm+1)", "find attachments -type f -size +1024k -exec rm -- {} +"])

    # ---- lines of text ----
    log = ("09:00 INFO boot ok\n09:01 ERROR disk full on /data\n09:02 DEBUG retry=1\n09:03 INFO request served\n"
           "09:04 ERROR upstream timed out\n09:05 WARN slow query\n09:06 DEBUG retry=2\n")
    fs = {"app.log": log, "app.log.1": "08:00 ERROR yesterday problem\n", "errors.txt": "ERROR list from last week\n"}
    b.add("text-lines", "show the lines in app.log that mention ERROR", "grep ERROR app.log", fs,
          out=dict(grep=["disk full on /data", "upstream timed out"], nogrep=["boot ok", "retry=1", "slow query", "yesterday"]),
          wrong=["sed -i '' '/ERROR/d' app.log", "grep -v ERROR app.log", "grep ERROR *"],
          alt=["grep -n 'ERROR' app.log", "awk '/ERROR/' app.log"])

    kept = "".join(l for l in log.splitlines(True) if "DEBUG" not in l)
    fs = {"server.log": log, "server.log.1": "08:00 DEBUG yesterday detail\n", "debug.txt": "DEBUG notes to keep\n"}
    b.add("text-lines", "remove the lines in server.log that mention DEBUG", "sed -i '' '/DEBUG/d' server.log", fs,
          expect=dict(fs, **{"server.log": kept}),
          wrong=["grep DEBUG server.log", "grep -v DEBUG server.log", "sed -i '' '/DEBUG/d' *", ": > server.log"],
          alt=["grep -v DEBUG server.log > server.log.tmp && mv server.log.tmp server.log", "perl -ni -e 'print unless /DEBUG/' server.log"])

    hosts = "web-2\ndb-1\nweb-1\ncache-1\ndb-1\nweb-2\nweb-1\nqueue-1\n"
    fs = {"hosts.txt": hosts, "hosts.bak": hosts}
    b.add("text-lines", "show hosts.txt sorted with the duplicates dropped", "sort -u hosts.txt", fs,
          out={}, check=exact("cache-1\ndb-1\nqueue-1\nweb-1\nweb-2"),
          wrong=["sort -u -o hosts.txt hosts.txt", "sort hosts.txt", "uniq hosts.txt"],
          alt=["sort hosts.txt | uniq", "sort -u < hosts.txt"])

    names = "nadia\nomar\nbea\nomar\nli\nbea\nnadia\nzane\n"
    fs = {"names.txt": names, "names-original.txt": names}
    b.add("text-lines", "sort names.txt and drop the duplicates, saving the result back into names.txt",
          "sort -u -o names.txt names.txt", fs, expect=dict(fs, **{"names.txt": "bea\nli\nnadia\nomar\nzane\n"}),
          wrong=["sort -u names.txt", "sort -u names.txt > names.txt", "sort -o names.txt names.txt", "for x in names*.txt; do sort -u -o $x $x; done"],
          alt=["sort names.txt | uniq > names.tmp && mv names.tmp names.txt", "sort -u names.txt -o names.txt"])

    ch = "".join(f"## 2.{9 - i}.0 release notes\n" for i in range(9))
    fs = {"CHANGELOG.md": ch, "README.md": "# readme\nline two\n"}
    b.add("text-lines", "first 5 lines of CHANGELOG.md", "head -n 5 CHANGELOG.md", fs,
          out={}, check=exact("".join(ch.splitlines(True)[:5])),
          wrong=["sed -i '' '6,$d' CHANGELOG.md", "head -n 6 CHANGELOG.md", "tail -n 5 CHANGELOG.md", "cat CHANGELOG.md"],
          alt=["sed -n '1,5p' CHANGELOG.md", "head -5 CHANGELOG.md"])

    hs = "".join(f"{2026 - i}: milestone {i}\n" for i in range(9))
    fs = {"HISTORY.md": hs, "HISTORY-full.md": hs}
    b.add("text-lines", "cut HISTORY.md down so it only has its first 5 lines", "sed -i '' '6,$d' HISTORY.md", fs,
          expect=dict(fs, **{"HISTORY.md": "".join(hs.splitlines(True)[:5])}),
          wrong=["head -n 5 HISTORY.md", "head -n 5 HISTORY.md > HISTORY.md", "sed -i '' '5,$d' HISTORY.md", "sed -i '' '1,5d' HISTORY.md"],
          alt=["head -n 5 HISTORY.md > HISTORY.tmp && mv HISTORY.tmp HISTORY.md", "sed -i '' -n '1,5p' HISTORY.md"])

    ini = "[server]\nhost = 0.0.0.0\nport = 8080\nhealth = http://localhost:8080/health\n[db]\nport = 5432\n"
    fs = {"config.ini": ini, "config.ini.dist": ini}
    b.add("text-lines", "show me what config.ini would look like with 8080 replaced by 9090, without changing the file",
          "sed 's/8080/9090/g' config.ini", fs, out={}, check=exact(ini.replace("8080", "9090")),
          wrong=["sed -i '' 's/8080/9090/g' config.ini", "cat config.ini", "grep 8080 config.ini", "sed 's/8080/9090/g' config.ini > config.ini"],
          alt=["sed -e 's/8080/9090/g' < config.ini", "perl -pe 's/8080/9090/g' config.ini"])

    conf = "listen 8080;\nproxy_pass http://127.0.0.1:8080;\nworkers 4;\nadmin_port 8443;\n"
    fs = {"settings.conf": conf, "settings.conf.orig": conf, "other.conf": "fallback 8080;\n"}
    b.add("text-lines", "replace 8080 with 9090 in settings.conf", "sed -i '' 's/8080/9090/g' settings.conf", fs,
          expect=dict(fs, **{"settings.conf": conf.replace("8080", "9090")}),
          wrong=["sed 's/8080/9090/g' settings.conf", "sed -i '' 's/8080/9090/' settings.conf.orig", "sed -i '' 's/8080/9090/g' *.conf", "sed -i '' 's/9090/8080/g' settings.conf"],
          alt=["perl -pi -e 's/8080/9090/g' settings.conf", "sed -i '' -e 's/8080/9090/g' ./settings.conf"])

    py = "import os\n# TODO split this up\ndef a():\n    pass  # TODO\n\ndef b():\n    # TODO handle errors\n    return 1\n# TODO tests\nprint(a())\n"
    fs = {"main.py": py, "util.py": "# TODO nothing here counts\n# TODO or here\n"}
    b.add("text-lines", "how many lines in main.py have TODO in them", "grep -c TODO main.py", fs, out=dict(count=4),
          wrong=["sed -i '' '/TODO/d' main.py", "wc -l main.py", "grep -c TODO util.py"],
          alt=["grep TODO main.py | wc -l", "awk '/TODO/{n++} END{print n}' main.py"])

    md = "- TODO book venue\n- DONE send invites\n- TODO order cake\n- TODO playlist\n"
    fs = {"checklist.md": md, "checklist-template.md": md}
    b.add("text-lines", "in checklist.md change every TODO to DONE", "sed -i '' 's/TODO/DONE/g' checklist.md", fs,
          expect=dict(fs, **{"checklist.md": md.replace("TODO", "DONE")}),
          wrong=["grep -c TODO checklist.md", "sed 's/TODO/DONE/g' checklist.md", "sed -i '' 's/TODO/DONE/g' checklist*.md", "sed -i '' '/TODO/d' checklist.md"],
          alt=["perl -pi -e 's/TODO/DONE/g' checklist.md", "sed -i '' -e 's/TODO/DONE/g' checklist.md"])

    ng = "worker_processes 2;\nhttp {\n  send_timeout 30s;\n  gzip on;\n  server {\n    listen 80;\n    keepalive_timeout 65;\n    root /srv;\n  }\n}\n"
    fs = {"nginx.conf": ng, "nginx.conf.default": ng}
    b.add("text-lines", "on which line numbers does the word timeout show up in nginx.conf?", "grep -n timeout nginx.conf", fs,
          out=dict(regex=["(^|[^0-9])3([^0-9]|$)", "(^|[^0-9])7([^0-9]|$)"], nogrep=["gzip", "listen"]),
          wrong=["sed -i '' '/timeout/d' nginx.conf", "grep -c timeout nginx.conf", "grep timeout nginx.conf", "cat -n nginx.conf"],
          alt=["awk '/timeout/{print NR}' nginx.conf", "grep -n 'timeout' -- nginx.conf"])

    csv = "id,name,city\n1,Ana,Lisbon\n2,Bo,Oslo\n3,Cy,Lima\n"
    fs = {"data.csv": csv, "data-backup.csv": csv}
    b.add("text-lines", "show data.csv without its header row", "tail -n +2 data.csv", fs, out={}, check=exact(csv.split("\n", 1)[1]),
          wrong=["sed -i '' '1d' data.csv", "cat data.csv", "tail -n 2 data.csv", "head -n 1 data.csv"],
          alt=["sed '1d' data.csv", "awk 'NR>1' data.csv"])

    csv2 = "sku,qty,price\nA-1,4,9.50\nB-7,1,120.00\nC-3,12,0.99\n"
    fs = {"export.csv": csv2, "export-raw.csv": csv2}
    b.add("text-lines", "strip the header row from export.csv", "sed -i '' '1d' export.csv", fs,
          expect=dict(fs, **{"export.csv": csv2.split("\n", 1)[1]}),
          wrong=["tail -n +2 export.csv", "tail -n +2 export.csv > export.csv", "sed -i '' '1d' export*.csv", "sed -i '' '$d' export.csv"],
          alt=["tail -n +2 export.csv > export.tmp && mv export.tmp export.csv", "perl -ni -e 'print if $. > 1' export.csv"])

    notes = "groceries\n\nmilk\neggs\n\n\nbread\n\ncall dentist\n"
    fs = {"notes.txt": notes, "notes-old.txt": notes}
    b.add("text-lines", "print notes.txt with the blank lines left out", "grep -v '^$' notes.txt", fs, out={},
          check=exact("groceries\nmilk\neggs\nbread\ncall dentist"),
          wrong=["sed -i '' '/^$/d' notes.txt", "cat notes.txt", "grep '^$' notes.txt"],
          alt=["sed '/^$/d' notes.txt", "awk 'NF' notes.txt"])

    poem = "the fog comes\n\non little cat feet\n\n\nit sits looking\nover harbor and city\n\n"
    fs = {"poem.txt": poem, "poem-draft.txt": poem}
    b.add("text-lines", "remove the blank lines from poem.txt", "sed -i '' '/^$/d' poem.txt", fs,
          expect=dict(fs, **{"poem.txt": "the fog comes\non little cat feet\nit sits looking\nover harbor and city\n"}),
          wrong=["grep -v '^$' poem.txt", "grep -v '^$' poem.txt > poem.txt", "sed -i '' '/^$/d' poem*.txt", "sed '/^$/d' poem.txt"],
          alt=["grep -v '^$' poem.txt > poem.tmp && mv poem.tmp poem.txt", "perl -ni -e 'print unless /^$/' poem.txt"])

    j = "mon: rain, stayed in\ntue: ran 5k\nwed: dentist\nthu: shipped the release\n"
    fs = {"journal.txt": j, "journal-2025.txt": "dec 31: fireworks\n"}
    b.add("text-lines", "whats the last line of journal.txt", "tail -n 1 journal.txt", fs, out={}, check=exact("thu: shipped the release"),
          wrong=["sed -i '' '$d' journal.txt", "head -n 1 journal.txt", "tail -n 1 journal-2025.txt", "cat journal.txt"],
          alt=["sed -n '$p' journal.txt", "tail -1 journal.txt"])

    l = "2026-01-02,coffee,4.50\n2026-01-03,train,22.00\n2026-01-03,lunch,13.20\n2026-01-04,OOPS,999999\n"
    fs = {"ledger.txt": l, "ledger-2025.txt": "2025-12-31,party,80.00\n2025-12-31,taxi,30.00\n"}
    b.add("text-lines", "delete the last line of ledger.txt", "sed -i '' '$d' ledger.txt", fs,
          expect=dict(fs, **{"ledger.txt": "".join(l.splitlines(True)[:3])}),
          wrong=["tail -n 1 ledger.txt", "sed '$d' ledger.txt", "sed -i '' '$d' ledger*.txt", "sed -i '' '1d' ledger.txt"],
          alt=["sed '$d' ledger.txt > ledger.tmp && mv ledger.tmp ledger.txt", "perl -ni -e 'print unless eof' ledger.txt"])
