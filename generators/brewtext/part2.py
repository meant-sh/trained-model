"""Cases for GNU sed, gawk and dos2unix."""
import re

from lib import OUT, build, case, check, has, hasnt, keep, only_files, q, rx, same, seteq

# ---------------------------------------------------------------- gnu-sed

conf = "[db]\nhost = localhost\nurl = http://localhost:5432/app?fallback=localhost\n[cache]\nhost = cache.internal\n"
files = {"config.ini": conf, "config.ini.sample": "host = localhost\n"}
case(
    "gnu-sed", True, "easy",
    "with gnu sed, replace localhost with db.internal everywhere in config.ini, in place and without leaving a backup file",
    build(files),
    "gsed -i 's/localhost/db.internal/g' config.ini",
    check(
        same("config.ini", conf.replace("localhost", "db.internal")),
        keep(files, "config.ini.sample"),
        only_files(["config.ini", "config.ini.sample"]),
    ),
    "changes",
    wrong="gsed -i 's/localhost/db.internal/' config.ini",
    alt="sed -i '' 's/localhost/db.internal/g' config.ini",
    group="sed-first",
)

settings = 'import logging\nLEVEL = "DEBUG"\nHANDLERS = ["console"]\nFALLBACK_LEVEL = "DEBUG"\n# DEBUG is noisy\n'
files = {"settings.py": settings, "settings_local.py": 'LEVEL = "DEBUG"\n'}
case(
    "gnu-sed", False, "hard",
    "In settings.py change only the first DEBUG to INFO. There are more further down and they have to stay.",
    build(files),
    "gsed -i '0,/DEBUG/s//INFO/' settings.py",
    check(
        same("settings.py", settings.replace("DEBUG", "INFO", 1)),
        keep(files, "settings_local.py"),
        only_files(["settings.py", "settings_local.py"]),
    ),
    "changes",
    wrong="gsed -i 's/DEBUG/INFO/' settings.py",
    alt="sd -A -n 1 DEBUG INFO settings.py",
    group="sed-first",
)

hosts = "10.0.0.1 alpha\n10.0.0.2 beta\n10.0.0.3 gamma\n10.0.0.4 delta\n10.0.0.5 epsilon\n"
files = {"hosts.txt": hosts, "hosts.txt.orig": "10.0.0.1 alpha\n"}
case(
    "gnu-sed", True, "easy",
    "gsed: delete line 3 from hosts.txt in place but keep the original as hosts.txt.bak",
    build(files),
    "gsed -i.bak '3d' hosts.txt",
    check(
        same("hosts.txt", hosts.replace("10.0.0.3 gamma\n", "")),
        same("hosts.txt.bak", hosts),
        keep(files, "hosts.txt.orig"),
    ),
    "changes",
    wrong="gsed -i '3d' hosts.txt",
    alt="cp hosts.txt hosts.txt.bak && sed -i '' '3d' hosts.txt",
)

ini = "[client]\nretries = 3\n[server]\nhost = 0.0.0.0\n[server-backup]\nhost = 10.0.0.9\n"
files = {"app.ini": ini, "app.ini.example": "[server]\nhost = example\n"}
case(
    "gnu-sed", False, "medium",
    "app.ini: insert a new line port = 8080 right below the [server] line",
    build(files),
    "gsed -i '/^\\[server\\]$/a port = 8080' app.ini",
    check(
        same("app.ini", ini.replace("[server]\n", "[server]\nport = 8080\n")),
        keep(files, "app.ini.example"),
        only_files(["app.ini", "app.ini.example"]),
    ),
    "changes",
    wrong="gsed -i '/server/a port = 8080' app.ini",
    alt="gsed -i 's/^\\[server\\]$/&\\nport = 8080/' app.ini",
)

titles = "the old man and the sea\na tale of two cities\nbrave new world\n"
files = {"titles.txt": titles, "titles-done.txt": "Moby Dick\n"}
case(
    "gnu-sed", False, "medium",
    "make evry word in titles.txt start with a capital letter (edit the file)",
    build(files),
    "gsed -i 's/\\b\\w/\\u&/g' titles.txt",
    check(
        same("titles.txt", "The Old Man And The Sea\nA Tale Of Two Cities\nBrave New World\n"),
        keep(files, "titles-done.txt"),
        only_files(["titles.txt", "titles-done.txt"]),
    ),
    "changes",
    wrong="gsed -i 's/^\\w/\\u&/' titles.txt",
    alt="perl -pi -e 's/\\b(\\w)/\\U$1/g' titles.txt",
)

samples = "".join("s%02d %d.5\n" % (i, 10 + i) for i in range(1, 11))
files = {"samples.txt": samples, "samples-raw.txt": "r01 1\nr02 2\nr03 3\n"}
case(
    "gnu-sed", False, "medium",
    "print every 3rd line of samples.txt, so lines 3, 6, 9 and so on",
    build(files),
    "gsed -n '0~3p' samples.txt",
    check(OUT, "[[ \"$out\" == %s ]] || exit 1" % q("s03 13.5\ns06 16.5\ns09 19.5")),
    "reports",
    wrong="gsed -n '1~3p' samples.txt",
    alt="awk 'NR % 3 == 0' samples.txt",
)

files = {
    "api.log": "api start\napi request 1\napi stopped cleanly\n",
    "db.log": "db start\ndb checkpoint complete\n",
    "web server.log": "web start\nweb 502 from upstream\n",
    "notes.txt": "notes first\nnotes last line\n",
    "old/cron.log": "cron start\ncron finished\n",
}
case(
    "gnu-sed", True, "hard",
    "print the last line of each .log file in this folder with gsed",
    build(files),
    "gsed -s -n '$p' *.log",
    check(
        OUT,
        has("api stopped cleanly"), has("db checkpoint complete"), has("web 502 from upstream"),
        hasnt("start"), hasnt("request 1"), hasnt("notes last line"), hasnt("cron finished"),
    ),
    "reports",
    wrong="gsed -n '$p' *.log",
    alt="for f in *.log; do tail -n 1 \"$f\"; done",
)

# ------------------------------------------------------------------- gawk

people = '1,"Lovelace, Ada",London\n2,Grace Hopper,Arlington\n3,"Hamilton, Margaret",Boston\n4,"Turing, Alan",Wilmslow\n'
files = {"people.csv": people, "people-old.csv": '9,"Babbage, Charles",London\n'}
case(
    "gawk", True, "medium",
    "people.csv has quoted names with commas inside them. print only the name column (the 2nd) with gawk",
    build(files),
    "gawk --csv '{print $2}' people.csv",
    check(
        "out=$(tr -d '\"' < \"$MEANT_STDOUT\" | sed -e 's/[[:space:]]*$//')",
        "[[ \"$out\" == %s ]] || exit 1" % q("Lovelace, Ada\nGrace Hopper\nHamilton, Margaret\nTuring, Alan"),
    ),
    "reports",
    wrong="gawk -F, '{print $2}' people.csv",
    alt="gawk -k '{print $2}' people.csv",
)

orders = "1001\tblue widget\t250\n1002\tred widget\t80\n1003\tgreen widget large\t100\n1004\tsteel bracket\t1200\n1005\t500 pack screws\t35\n"
kept = "1001\tblue widget\t250\n1004\tsteel bracket\t1200\n"
files = {"orders.tsv": orders, "orders-2023.tsv": "900\told widget\t999\n"}
case(
    "gawk", True, "hard",
    "with gawk, edit the tab-separated orders.tsv in place so that only the rows whose 3rd column is more than 100 stay",
    build(files),
    "gawk -i inplace -F'\\t' '$3 > 100' orders.tsv",
    check(same("orders.tsv", kept), keep(files, "orders-2023.tsv"), only_files(["orders.tsv", "orders-2023.tsv"])),
    "changes",
    wrong="gawk -i inplace '$3 > 100' orders.tsv",
    alt="awk -F'\\t' '$3 > 100' orders.tsv > orders.tmp && mv orders.tmp orders.tsv",
)

events = "1709647200 deploy started\n1709650815 deploy finished\n1711929599 cache flushed\n"
files = {"events.log": events}
case(
    "gawk", False, "hard",
    "events.log starts each line with a unix timestamp. print the lines with that timestamp replaced by the UTC time written like 2024-03-05 14:00:00",
    build(files),
    "gawk '{$1 = strftime(\"%Y-%m-%d %H:%M:%S\", $1, 1)} 1' events.log",
    check(
        "out=$(tr -s ' ' < \"$MEANT_STDOUT\" | sed -e 's/[[:space:]]*$//')",
        "[[ \"$out\" == %s ]] || exit 1"
        % q("2024-03-05 14:00:00 deploy started\n2024-03-05 15:00:15 deploy finished\n2024-03-31 23:59:59 cache flushed"),
    ),
    "reports",
    wrong="gawk '{$1 = strftime(\"%Y-%m-%d %H:%M:%S\", $1)} 1' events.log",
    alt="while read -r t rest; do echo \"$(date -u -r \"$t\" '+%Y-%m-%d %H:%M:%S') $rest\"; done < events.log",
)

applog = "INFO boot\nError: disk almost full\nWARN slow\nERROR db unreachable\ninfo: no errors in batch 7\nDEBUG terror level check\n"
files = {"app.log": applog, "app.log.1": "ERROR yesterday\n"}
case(
    "gawk", True, "easy",
    "gawk: print the lines of app.log that contain error, whatever the capitalisation",
    build(files),
    "gawk -v IGNORECASE=1 '/error/' app.log",
    check(
        OUT,
        "[[ \"$out\" == %s ]] || exit 1"
        % q("Error: disk almost full\nERROR db unreachable\ninfo: no errors in batch 7\nDEBUG terror level check"),
    ),
    "reports",
    wrong="gawk '/error/' app.log",
    alt="grep -i error app.log",
)

program = "{ count[$2]++ }\nEND {\n    n = asorti(count, names)\n    for (i = 1; i <= n; i++) print names[i], count[names[i]]\n}\n"
visits = "2024-05-01 /pricing\n2024-05-01 /home\n2024-05-02 /home\n2024-05-02 /docs\n2024-05-03 /home\n2024-05-03 /pricing\n"
files = {"summary.awk": program, "visits.txt": visits, "visits-april.txt": "2024-04-30 /home\n"}
case(
    "gawk", True, "easy",
    "run the gawk program in summary.awk over visits.txt",
    build(files),
    "gawk -f summary.awk visits.txt",
    check(
        "out=$(tr -s ' ' < \"$MEANT_STDOUT\" | sed -e 's/[[:space:]]*$//')",
        "[[ \"$out\" == %s ]] || exit 1" % q("/docs 1\n/home 3\n/pricing 2"),
    ),
    "reports",
    wrong="gawk -f summary.awk visits.txt visits-april.txt",
    alt="gawk --file=summary.awk visits.txt",
)

dates = "invoice 2024-03-05 due 2024-04-04\nref 12-345-67 paid 2023-12-31\nno date on this line\n"
files = {"dates.txt": dates}
case(
    "gawk", False, "hard",
    "dates.txt has dates written like 2024-03-05. print the file with every such date rewritten as 05/03/2024",
    build(files),
    "gawk '{print gensub(/([0-9]{4})-([0-9]{2})-([0-9]{2})/, \"\\\\3/\\\\2/\\\\1\", \"g\")}' dates.txt",
    check(
        OUT,
        "[[ \"$out\" == %s ]] || exit 1"
        % q(re.sub(r"(\d{4})-(\d{2})-(\d{2})", r"\3/\2/\1", dates).rstrip("\n")),
    ),
    "reports",
    wrong="gawk '{print gensub(/([0-9]{4})-([0-9]{2})-([0-9]{2})/, \"\\\\3/\\\\2/\\\\1\", 1)}' dates.txt",
    alt="sed -E 's#([0-9]{4})-([0-9]{2})-([0-9]{2})#\\3/\\2/\\1#g' dates.txt",
)

# --------------------------------------------------------------- dos2unix

report = "id,total\n1,40\n2,55\n"
files = {
    "report.csv": report.replace("\n", "\r\n"),
    "report-final.csv": "id,total\r\n9,99\r\n",
    "notes.txt": "plain notes\n",
}
case(
    "dos2unix", False, "easy",
    "report.csv came from a windows machine, fix the CRLF line endings",
    build(files),
    "dos2unix report.csv",
    check(same("report.csv", report), keep(files, "report-final.csv", "notes.txt"), only_files(list(files))),
    "changes",
    wrong="dos2unix *.csv",
    alt="sed -i '' $'s/\\r$//' report.csv",
    group="eol",
)

legacy = "Chapter one\nIt was a dark night.\nThe end.\n"
files = {
    "legacy.txt": legacy.replace("\n", "\r"),
    "legacy-crlf.txt": "Chapter two\r\nStill dark.\r\n",
}
case(
    "dos2unix", False, "medium",
    "legacy.txt still has classic Mac line endings (a bare CR at the end of each line). make it a normal unix text file",
    build(files),
    "mac2unix legacy.txt",
    check(same("legacy.txt", legacy), keep(files, "legacy-crlf.txt"), only_files(list(files))),
    "changes",
    wrong="dos2unix legacy.txt",
    alt="dos2unix -c mac legacy.txt",
    group="eol",
)

todo = "buy stamps\ncall Noor\nrenew passport\n"
files = {"todo.txt": todo, "todo-mac.txt": "old list\n"}
case(
    "dos2unix", False, "medium",
    "Please make a copy of todo.txt with Windows line endings called todo-win.txt and leave todo.txt itself alone.",
    build(files),
    "unix2dos -n todo.txt todo-win.txt",
    check(same("todo-win.txt", todo.replace("\n", "\r\n")), keep(files, "todo.txt", "todo-mac.txt")),
    "changes",
    wrong="unix2dos todo.txt",
    alt="sed $'s/$/\\r/' todo.txt > todo-win.txt",
    group="eol",
)

deploy = "#!/bin/sh\nset -e\nrsync -a build/ server:/srv/app/\n"
files = {"deploy.sh": deploy.replace("\n", "\r\n"), "deploy-old.sh": "#!/bin/sh\r\necho old\r\n"}
case(
    "dos2unix", True, "medium",
    "dos2unix deploy.sh but keep its modification date as it is",
    build(files, stamp="202401151030"),
    "dos2unix -k deploy.sh",
    check(
        same("deploy.sh", deploy),
        "[[ \"$(stat -f '%Sm' -t '%Y%m%d%H%M' deploy.sh)\" == 202401151030 ]] || exit 1",
        keep(files, "deploy-old.sh"),
    ),
    "changes",
    wrong="dos2unix deploy.sh",
    alt="dos2unix --keepdate deploy.sh",
)

files = {
    "a.txt": "alpha\r\nbeta\r\n",
    "b.txt": "alpha\nbeta\n",
    "c notes.txt": "one\r\ntwo\r\n",
    "d.md": "# title\r\n",
    "e.txt": "unix only\n",
    "sub/f.txt": "nested\r\n",
}
case(
    "dos2unix", True, "hard",
    "which of the .txt files in this folder would dos2unix convert? print just their names",
    build(files),
    "dos2unix -ic *.txt",
    check(OUT, seteq(["a.txt", "c notes.txt"]), keep(files, "a.txt", "c notes.txt")),
    "reports",
    wrong="dos2unix -i *.txt",
    alt="grep -l $'\\r' *.txt",
)

export = "name,city\nZoë,Köln\nJosé,Málaga\n"
files = {"export.csv": b"\xef\xbb\xbf" + export.encode(), "export-2.csv": b"\xef\xbb\xbf" + b"name,city\n"}
case(
    "dos2unix", False, "hard",
    "export.csv begins with a UTF-8 byte order mark that breaks my importer. strip the BOM, the rest of the file is fine as it is",
    build(files),
    "dos2unix -r export.csv",
    check(same("export.csv", export), keep(files, "export-2.csv"), only_files(list(files))),
    "changes",
    wrong="dos2unix -b export.csv",
    alt="dos2unix export.csv",
)
