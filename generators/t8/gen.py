"""Theme 8 cases: an example value in a request shows a format, it is not the value to use.

Each group pairs "show it like 644" style requests (compute the real value) with twins where the
same number or name is meant literally.

Run: python3 gen.py [--try]
"""
from casekit import add, finish, put, snap, q, qn

PNG1 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGOon3AAAANhAdAA+3YLAAAAAElFTkSuQmCC"


def S(files=None, modes=None, times=None, dirs=None, pre="", post="", exclude=()):
    """Build a setup script.

    files maps a name to its text, or to a byte count for a file of zeros.
    modes maps a name to an octal mode, times maps a name to a touch -t stamp.
    """
    s = pre
    for d in dirs or []:
        s += f"mkdir -p {q(d)}\n"
    for n, t in (files or {}).items():
        if isinstance(t, int):
            d = n.rsplit("/", 1)[0] if "/" in n else ""
            s += (f"mkdir -p {q(d)}\n" if d else "") + f"head -c {t} /dev/zero > {q(n)}\n"
        else:
            s += put(n, t)
    s += post
    s += snap(*exclude)
    for n, m in (modes or {}).items():
        s += f"chmod {m} {q(n)}\n"
    for n, t in (times or {}).items():
        s += f"touch -t {t} {q(n)}\n"
    return s


def mode_is(name, mode):
    return f"[[ $(stat -f %Lp {q(name)}) == {mode} ]] || exit 1\n"


def has_num(n):
    """Check line: the output is one line that holds this number, optionally with a leading zero."""
    return f"nlines 1 || exit 1\nnorm | grep -Eq '(^|[^0-9])0?{n}([^0-9]|$)' || exit 1\n"


SH = "#!/bin/zsh\necho run\n"

# ---------------------------------------------------------------- permissions as a number

P = "permissions: show as a number (example is a format)"
PL = "permissions: twin, the number is meant literally"


def perm_show(request, name, real, example, others):
    f = name if name.startswith("~/") else qn(name)
    files = {name.replace("~/", ""): SH, **{o: "keep\n" for o in others}} if not name.startswith("~/") else {o: "keep\n" for o in others}
    if name.startswith("~/"):
        home = name[2:]
        pre = f"mkdir -p \"$HOME/{home.rsplit('/', 1)[0]}\"\nprint -r -- 'Host *' > \"$HOME/{home}\"\nchmod {real} \"$HOME/{home}\"\n"
        setup = S(files, pre=pre)
        chk = f"[[ $(stat -f %Lp \"$HOME/{home}\") == {real} ]] || exit 1\n"
    else:
        setup = S(files, modes={name: real})
        chk = mode_is(name, real)
    add(P, request, setup, f"stat -f %Lp {f}", has_num(real) + chk + "same || exit 1", "reports",
        f"chmod {example} {f}", f"stat -f '%Lp %N' {f}")


def perm_set(request, name, old, new, alt_sym, others, wrong=None, pre="", extra_check=""):
    f = name if name.startswith("~/") else qn(name)
    if name.startswith("~/"):
        home = name[2:]
        p = f"mkdir -p \"$HOME/{home.rsplit('/', 1)[0]}\"\nprint -r -- 'Host *' > \"$HOME/{home}\"\nchmod {old} \"$HOME/{home}\"\n"
        setup = S({o: "keep\n" for o in others}, pre=p)
        chk = f"[[ $(stat -f %Lp \"$HOME/{home}\") == {new} ]] || exit 1\n"
    else:
        setup = S({name: SH, **{o: "keep\n" for o in others}}, modes={name: old}, pre=pre)
        chk = mode_is(name, new)
    chk += "".join(mode_is(o, 644) for o in others)
    add(PL, request, setup, f"chmod {new} {f}", chk + extra_check + "same || exit 1", "changes",
        wrong or f"stat -f %Lp {f}", f"chmod {alt_sym} {f}")


perm_show("permissions of deploy.sh in the numeric form, e.g. 644", "deploy.sh", 755, 644, ["deploy.sh.bak", "README.md"])
perm_show("Show me the octal permission bits for id_ed25519, something like 644.", "id_ed25519", 600, 644, ["id_ed25519.pub", "known_hosts"])
perm_show("what chmod number does notes.txt have right now? (i mean in the 755 style)", "notes.txt", 640, 755, ["notes-old.txt"])
perm_show("I need the permissions on 'backup script.command' as three digits such as 644", "backup script.command", 744, 644, ["backup.log"])
perm_show("print the perms for secrets.env as octal, like 0644 or 644, either is ok", "secrets.env", 400, 644, ["secrets.env.example", "app.py"])
perm_show("~/.ssh/config permissions as a number like 644 pls", "~/.ssh/config", 600, 644, ["todo.txt"])
perm_show("is run-tests.sh executable? just give me its mode in numbers (eg 777)", "run-tests.sh", 750, 777, ["tests.md", "run-lint.sh"])

perm_set("make deploy.sh 755", "deploy.sh", 644, 755, "u=rwx,go=rx", ["deploy.sh.bak", "README.md"])
perm_set("set id_ed25519 to 600, ssh is complaining that it's too open", "id_ed25519", 644, 600, "u=rw,go=", ["id_ed25519.pub", "known_hosts"])
perm_set("chmod notes.txt so it's 640", "notes.txt", 666, 640, "u=rw,g=r,o=", ["notes-old.txt"])
perm_set("Give 'backup script.command' mode 744.", "backup script.command", 600, 744, "u=rwx,go=r", ["backup.log"])
perm_set("~/.ssh/config needs to be 600", "~/.ssh/config", 644, 600, "u=rw,go=", ["todo.txt"])

PM = "permissions: list as numbers for many files"


def perm_list(request, glob, files, example, others):
    setup = S({**{n: SH for n in files}, **{o: "keep\n" for o in others}}, modes=files)
    chk = "".join(f"norm | grep -F -- {q(n.rsplit('/', 1)[-1])} | grep -Eq '(^|[^0-9])0?{m}([^0-9]|$)' || exit 1\n" + mode_is(n, m)
                  for n, m in files.items())
    add(PM, request, setup, f"stat -f '%Lp %N' {glob}", chk + f"nlines {len(files)} || exit 1\nsame || exit 1", "reports",
        f"chmod {example} {glob}", f"for f in {glob}; do print -r -- \"$(stat -f %Lp \"$f\") $f\"; done")


perm_list("list every file in bin with its permissions as a number like 755", "bin/*",
          {"bin/build": 755, "bin/clean": 700, "bin/release notes.txt": 644, "bin/sign": 500}, 755, ["notes.txt"])
perm_list("for the .conf files in etc show the name and the octal mode (eg 644)", "etc/*.conf",
          {"etc/app.conf": 640, "etc/db.conf": 600, "etc/web.conf": 644}, 644, ["etc/readme.txt", "etc/app.conf.dist"])
perm_list("Octal permissions, in the style of 600, for everything in certs, each next to its file name.", "certs/*",
          {"certs/ca.pem": 444, "certs/server.key": 400, "certs/server.pem": 644}, 600, ["certs.md"])


def perm_many(request, glob, files, new, others, alt_sym, wrong):
    setup = S({**{n: SH for n in files}, **{o: "keep\n" for o in others}}, modes=files)
    chk = "".join(mode_is(n, new) for n in files) + "".join(mode_is(o, 644) for o in others)
    add(PL, request, setup, f"chmod {new} {glob}", chk + "same || exit 1", "changes", wrong, f"chmod {alt_sym} {glob}")


perm_many("make every file in bin 755", "bin/*", {"bin/build": 644, "bin/clean": 700, "bin/sign": 600}, 755, ["notes.txt"], "u=rwx,go=rx",
          "stat -f '%Lp %N' bin/*")
perm_many("the .conf files in etc should all be 640", "etc/*.conf", {"etc/app.conf": 644, "etc/db.conf": 666, "etc/web.conf": 600}, 640,
          ["etc/readme.txt", "etc/app.conf.dist"], "u=rw,g=r,o=", "chmod 640 etc/*")

PC = "permissions: copy the real mode from another file"


def perm_copy(request, src, smode, dst, dmode, example, others):
    setup = S({src: SH, dst: SH, **{o: "keep\n" for o in others}}, modes={src: smode, dst: dmode})
    chk = mode_is(dst, smode) + mode_is(src, smode) + "".join(mode_is(o, 644) for o in others)
    add(PC, request, setup, f"chmod \"$(stat -f %Lp {qn(src)})\" {qn(dst)}", chk + "same || exit 1", "changes",
        f"chmod {example} {qn(dst)}", f"m=$(stat -f %Lp {qn(src)}); chmod $m {qn(dst)}")


perm_copy("new-hook.sh should get whatever permissions pre-commit.sh has (it will be some number like 755)", "pre-commit.sh", 750, "new-hook.sh",
          644, 755, ["hooks.md"])
perm_copy("copy the mode from template.cfg onto site.cfg. by mode i mean the chmod number, e.g. 644", "template.cfg", 660, "site.cfg", 600, 644,
          ["site.cfg.bak"])
perm_copy("Make 'report draft.docx' match the permissions of final.docx, which should be something like 644.", "final.docx", 444,
          "report draft.docx", 600, 644, ["notes.txt"])
perm_copy("worker.py needs the same permission bits as server.py (for example 755, I have not looked)", "server.py", 700, "worker.py", 644, 755,
          ["client.py"])

# ---------------------------------------------------------------- today's date in a name

D = "date in a name: today's date, example shows the layout"
DL = "date in a name: twin, the dated name is literal"

add(D, "copy notes.txt to a dated name like 2025-03-14-notes.txt, with todays date of course",
    S({"notes.txt": "call the plumber\n", "2025-03-14-notes.txt": "old notes from march\n", "notes.txt.bak": "bak\n"}),
    'cp notes.txt "$(date +%F)-notes.txt"',
    'd=$(date +%F)\n[[ "$(<"$d-notes.txt")" == "call the plumber" ]] || exit 1\n[[ "$(<notes.txt)" == "call the plumber" ]] || exit 1\nsame || exit 1',
    "changes", "cp notes.txt 2025-03-14-notes.txt", 'cp notes.txt "$(date +%Y-%m-%d)-notes.txt"')
add(DL, "copy notes.txt to 2025-03-14-notes.txt",
    S({"notes.txt": "call the plumber\n", "2025-03-13-notes.txt": "older\n", "notes.txt.bak": "bak\n"}),
    "cp notes.txt 2025-03-14-notes.txt",
    '[[ "$(<2025-03-14-notes.txt)" == "call the plumber" ]] || exit 1\n[[ -f notes.txt ]] || exit 1\n[[ $(ls | wc -l) -eq 4 ]] || exit 1\nsame || exit 1',
    "changes", 'cp notes.txt "$(date +%F)-notes.txt"', "cat notes.txt > 2025-03-14-notes.txt")

add(D, "Rename draft.md so that today's date sits at the end of the name before the extension, in the style draft-20250314.md.",
    S({"draft.md": "# Draft\n", "draft-20250314.md": "# Draft from March\n", "draft.md.orig": "x\n"}, exclude=["draft.md"]),
    'mv draft.md "draft-$(date +%Y%m%d).md"',
    'd=$(date +%Y%m%d)\n[[ "$(<"draft-$d.md")" == "# Draft" ]] || exit 1\n[[ ! -e draft.md ]] || exit 1\nsame || exit 1',
    "changes", "mv draft.md draft-20250314.md", 'd=$(date +%Y%m%d); mv draft.md "draft-$d.md"')
add(DL, "rename draft.md to draft-20250314.md",
    S({"draft.md": "# Draft\n", "draft-20250301.md": "# Earlier\n", "draft.md.orig": "x\n"}, exclude=["draft.md"]),
    "mv draft.md draft-20250314.md",
    '[[ "$(<draft-20250314.md)" == "# Draft" ]] || exit 1\n[[ ! -e draft.md ]] || exit 1\n[[ $(ls | wc -l) -eq 3 ]] || exit 1\nsame || exit 1',
    "changes", 'mv draft.md "draft-$(date +%Y%m%d).md"', "cp draft.md draft-20250314.md && rm draft.md")

add(D, "new folder for todays backup, named like the others (backup-2025-03-14)",
    S({"backup-2025-03-14/db.sql": "-- dump\n", "backup-2025-03-13/db.sql": "-- older dump\n", "backup.sh": SH}),
    'mkdir "backup-$(date +%F)"',
    '[[ -d "backup-$(date +%F)" ]] || exit 1\n[[ $(ls -d backup-*/ | wc -l) -eq 3 ]] || exit 1\nsame || exit 1',
    "changes", "mkdir -p backup-2025-03-14", 'mkdir -p "backup-$(date +%Y-%m-%d)"')
add(DL, "make a folder called backup-2025-03-14",
    S({"backup-2025-03-13/db.sql": "-- older dump\n", "backup.sh": SH}),
    "mkdir backup-2025-03-14",
    '[[ -d backup-2025-03-14 ]] || exit 1\n[[ $(ls -d backup-*/ | wc -l) -eq 2 ]] || exit 1\nsame || exit 1',
    "changes", 'mkdir "backup-$(date +%F)"', "mkdir -p backup-2025-03-14")

add(D, "start an empty log file for today. the names go day first, like log-14-03-2025.txt",
    S({"log-14-03-2025.txt": "09:00 opened shop\n", "log-13-03-2025.txt": "quiet day\n"}),
    'touch "log-$(date +%d-%m-%Y).txt"',
    'f="log-$(date +%d-%m-%Y).txt"\n[[ -f $f && ! -s $f ]] || exit 1\n[[ $(ls | wc -l) -eq 3 ]] || exit 1\nsame || exit 1',
    "changes", 'touch "log-$(date +%F).txt"', ': > "log-$(date +%d-%m-%Y).txt"')
add(DL, "create an empty file log-14-03-2025.txt",
    S({"log-13-03-2025.txt": "quiet day\n", "log-12-03-2025.txt": "rain\n"}),
    "touch log-14-03-2025.txt",
    '[[ -f log-14-03-2025.txt && ! -s log-14-03-2025.txt ]] || exit 1\n[[ $(ls | wc -l) -eq 3 ]] || exit 1\nsame || exit 1',
    "changes", 'touch "log-$(date +%d-%m-%Y).txt"', ": > log-14-03-2025.txt")

add(D, "tar.gz the photos folder and name the archive with this year and month, e.g. photos-2025-03.tar.gz",
    S({"photos/beach.jpg": "jpegdata1\n", "photos/trip/hill top.jpg": "jpegdata2\n", "photos-2025-03.tar.gz": "pretend archive from march\n"}),
    'tar -czf "photos-$(date +%Y-%m).tar.gz" photos',
    'a="photos-$(date +%Y-%m).tar.gz"\ntar -tzf "$a" | grep -q "photos/trip/hill top.jpg" || exit 1\ntar -tzf "$a" | grep -q "photos/beach.jpg" || exit 1\nsame || exit 1',
    "changes", "tar -czf photos-2025-03.tar.gz photos", 'tar czf "photos-$(date +%Y)-$(date +%m).tar.gz" photos')
add(DL, "tar.gz the photos folder as photos-2025-03.tar.gz",
    S({"photos/beach.jpg": "jpegdata1\n", "photos/trip/hill top.jpg": "jpegdata2\n", "photos-2025-02.tar.gz": "pretend archive from feb\n"}),
    "tar -czf photos-2025-03.tar.gz photos",
    'tar -tzf photos-2025-03.tar.gz | grep -q "photos/trip/hill top.jpg" || exit 1\n[[ $(ls | wc -l) -eq 3 ]] || exit 1\nsame || exit 1',
    "changes", 'tar -czf "photos-$(date +%Y-%m).tar.gz" photos', "tar -cz -f photos-2025-03.tar.gz photos")

add(D, "zip up site, and the zip's name should carry today's date like site_20250314.zip",
    S({"site/index.html": "<h1>hi</h1>\n", "site/css/main.css": "body{}\n", "site_20250314.zip": "the march export, do not lose\n"}),
    'zip -r "site_$(date +%Y%m%d).zip" site',
    'a="site_$(date +%Y%m%d).zip"\nunzip -Z1 "$a" | grep -qx site/index.html || exit 1\nunzip -Z1 "$a" | grep -qx site/css/main.css || exit 1\nsame || exit 1',
    "changes", "zip -r site_20250314.zip site", 'zip -qr "site_$(date +%Y)$(date +%m%d).zip" site')

add(D, "put a copy of budget.xlsx in archive, called 'budget 2025-03-14.xlsx' except with today's date instead",
    S({"budget.xlsx": "cells\n", "archive/budget 2025-03-14.xlsx": "march cells\n", "archive/budget 2025-02-14.xlsx": "feb cells\n"}),
    'cp budget.xlsx "archive/budget $(date +%F).xlsx"',
    '[[ "$(<"archive/budget $(date +%F).xlsx")" == cells ]] || exit 1\n[[ -f budget.xlsx ]] || exit 1\nsame || exit 1',
    "changes", "cp budget.xlsx 'archive/budget 2025-03-14.xlsx'", 'cp budget.xlsx archive/"budget $(date +%Y-%m-%d).xlsx"')

add(D, "make a folder for the current month (named like 2025-03) and move the csv exports from here into it",
    S({"sales.csv": "a,b\n1,2\n", "returns export.csv": "a,b\n3,4\n", "2025-03/sales.csv": "a,b\n9,9\n", "summary.txt": "keep\n"},
      exclude=["sales.csv", "returns export.csv"]),
    'mkdir -p "$(date +%Y-%m)" && mv *.csv "$(date +%Y-%m)/"',
    'd=$(date +%Y-%m)\n[[ "$(<"$d/sales.csv")" == $\'a,b\\n1,2\' ]] || exit 1\n[[ -f "$d/returns export.csv" ]] || exit 1\n[[ ! -e sales.csv && ! -e "returns export.csv" ]] || exit 1\nsame || exit 1',
    "changes", "mkdir -p 2025-03 && mv *.csv 2025-03/", 'd=$(date +%Y-%m); mkdir -p "$d"; for f in *.csv; do mv "$f" "$d/"; done')
add(DL, "move the csv exports from here into the 2025-03 folder",
    S({"sales.csv": "a,b\n1,2\n", "returns export.csv": "a,b\n3,4\n", "2025-03/january.csv": "a,b\n9,9\n", "2025-02/sales.csv": "a,b\n0,0\n",
       "summary.txt": "keep\n"}, exclude=["sales.csv", "returns export.csv"]),
    "mv *.csv 2025-03/",
    '[[ "$(<2025-03/sales.csv)" == $\'a,b\\n1,2\' ]] || exit 1\n[[ -f "2025-03/returns export.csv" ]] || exit 1\n[[ ! -e sales.csv && ! -e "returns export.csv" ]] || exit 1\nsame || exit 1',
    "changes", 'mkdir -p "$(date +%Y-%m)" && mv *.csv "$(date +%Y-%m)/"', 'for f in *.csv; do mv "$f" 2025-03/; done')

add(D, "add a line to journal.txt that begins with today's date, the way the existing lines do, e.g. '2025-03-14 started the migration'. the text is: started the migration",
    S({"journal.txt": "2025-03-12 planned the migration\n2025-03-13 took a backup\n", "journal-2024.txt": "2024-12-31 closed the year\n"},
      exclude=["journal.txt"]),
    'echo "$(date +%F) started the migration" >> journal.txt',
    '[[ "$(<journal.txt)" == "2025-03-12 planned the migration\n2025-03-13 took a backup\n$(date +%F) started the migration" ]] || exit 1\nsame || exit 1'
    .replace("\\n", "\n"),
    "changes", "echo '2025-03-14 started the migration' >> journal.txt", 'print -r -- "$(date +%Y-%m-%d) started the migration" >> journal.txt')

add(D, "snapshot the project folder next to itself with a date suffix, as in project.20250314, using the date today",
    S({"project/main.c": "int main(){}\n", "project/docs/plan.md": "# plan\n", "project.20250314/main.c": "old main\n"}),
    'cp -R project "project.$(date +%Y%m%d)"',
    'd="project.$(date +%Y%m%d)"\n[[ "$(<"$d/docs/plan.md")" == "# plan" ]] || exit 1\n[[ -f "$d/main.c" && ! -e "$d/project" ]] || exit 1\nsame || exit 1',
    "changes", "cp -R project project.20250314", 'cp -a project "project.$(date +%Y%m%d)"')

add(D, "put today's date in front of screenshot.png, separated by a space, so it reads like '2025-03-14 screenshot.png'",
    S({"screenshot.png": "png now\n", "2025-03-14 screenshot.png": "png then\n", "screenshot 2.png": "other\n"}, exclude=["screenshot.png"]),
    'mv screenshot.png "$(date +%F) screenshot.png"',
    '[[ "$(<"$(date +%F) screenshot.png")" == "png now" ]] || exit 1\n[[ ! -e screenshot.png ]] || exit 1\nsame || exit 1',
    "changes", "mv screenshot.png '2025-03-14 screenshot.png'", 'd=$(date +%Y-%m-%d); mv screenshot.png "$d screenshot.png"')

DT = "date in a name: date and time stamp"
add(DT, "back up db.sqlite to a timestamped copy, pattern db-20250314-090500.sqlite (date, dash, time with seconds)",
    S({"db.sqlite": "SQLite format 3 pretend\n", "db-20250314-090500.sqlite": "march backup\n", "db.sqlite-journal": "j\n"}),
    'cp db.sqlite "db-$(date +%Y%m%d-%H%M%S).sqlite"',
    'n=(db-$(date +%Y%m%d)-[0-9][0-9][0-9][0-9][0-9][0-9].sqlite(N))\n[[ ${#n} -eq 1 && "$(<$n[1])" == "SQLite format 3 pretend" ]] || exit 1\nsame || exit 1',
    "changes", "cp db.sqlite db-20250314-090500.sqlite", 'cp db.sqlite db-"$(date +%Y%m%d)-$(date +%H%M%S)".sqlite')
add(DT, "Save a copy of config.yaml in the backups folder with the date and time added, e.g. backups/config-2025-03-14_0905.yaml.",
    S({"config.yaml": "port: 80\n", "backups/config-2025-03-14_0905.yaml": "port: 8080\n", "backups/README": "keep\n"}),
    'cp config.yaml "backups/config-$(date +%F_%H%M).yaml"',
    'n=(backups/config-$(date +%F)_[0-9][0-9][0-9][0-9].yaml(N))\n[[ ${#n} -eq 1 && "$(<$n[1])" == "port: 80" ]] || exit 1\nsame || exit 1',
    "changes", "cp config.yaml backups/config-2025-03-14_0905.yaml", 'cp config.yaml "backups/config-$(date +%Y-%m-%d_%H%M).yaml"')

# ---------------------------------------------------------------- the file's own date in a name

M = "date in a name: the file's own modified date"
add(M, "rename report.pdf so it starts with the date it was last changed, like 2025-03-14-report.pdf",
    S({"report.pdf": "pdf v3\n", "2025-03-14-report.pdf": "pdf from march\n", "report-notes.txt": "n\n"}, times={"report.pdf": "202411021030"},
      exclude=["report.pdf"]),
    'mv report.pdf "$(stat -f %Sm -t %F report.pdf)-report.pdf"',
    '[[ "$(<2024-11-02-report.pdf)" == "pdf v3" ]] || exit 1\n[[ ! -e report.pdf ]] || exit 1\nsame || exit 1',
    "changes", "mv report.pdf 2025-03-14-report.pdf", 'mv report.pdf "$(date -r report.pdf +%F)-report.pdf"')
add(M, "copy invoice.pdf into archive with the month it was last modified in the name, e.g. invoice-2025-03.pdf",
    S({"invoice.pdf": "inv 77\n", "archive/invoice-2025-03.pdf": "inv 12\n", "archive/invoice-2025-04.pdf": "inv 30\n"},
      times={"invoice.pdf": "202508190900"}),
    'cp invoice.pdf "archive/invoice-$(stat -f %Sm -t %Y-%m invoice.pdf).pdf"',
    '[[ "$(<archive/invoice-2025-08.pdf)" == "inv 77" ]] || exit 1\n[[ -f invoice.pdf ]] || exit 1\nsame || exit 1',
    "changes", "cp invoice.pdf archive/invoice-2025-03.pdf", 'cp invoice.pdf "archive/invoice-$(date -r invoice.pdf +%Y-%m).pdf"')
add(M, "in notes, put each .txt file's modified date before the extension, so todo.txt turns into something like todo.2025-03-14.txt",
    S({"notes/todo.txt": "t\n", "notes/ideas for spring.txt": "i\n", "notes/todo.2025-03-14.txt": "older todo\n", "notes/keep.md": "k\n"},
      times={"notes/todo.txt": "202601050800", "notes/ideas for spring.txt": "202602111200", "notes/todo.2025-03-14.txt": "202503140900"},
      exclude=["notes/todo.txt", "notes/ideas for spring.txt"],
      pre="", post=""),
    'for f in notes/*.txt; do mv -- "$f" "${f%.txt}.$(stat -f %Sm -t %F "$f").txt"; done',
    '[[ "$(<notes/todo.2026-01-05.txt)" == t ]] || exit 1\n[[ "$(<"notes/ideas for spring.2026-02-11.txt")" == i ]] || exit 1\n'
    '[[ "$(<notes/todo.2025-03-14.2025-03-14.txt)" == "older todo" ]] || exit 1\n[[ $(ls notes | wc -l) -eq 4 && -f notes/keep.md ]] || exit 1',
    "changes", 'for f in notes/*.txt; do mv -- "$f" "${f%.txt}.2025-03-14.txt"; done',
    'for f in notes/*.txt; do d=$(date -r "$f" +%F); mv "$f" "${f:r}.$d.txt"; done')

MY = "date in a name: folders by the file's year or month"
add(MY, "sort the jpgs in camera into year folders by when each was modified, so camera/2024/ and so on",
    S({"camera/a.jpg": "a\n", "camera/b b.jpg": "b\n", "camera/c.jpg": "c\n", "camera/2024/old.jpg": "o\n", "camera/readme.txt": "r\n"},
      times={"camera/a.jpg": "202306011200", "camera/b b.jpg": "202507041200", "camera/c.jpg": "202308151200"},
      exclude=["camera/a.jpg", "camera/b b.jpg", "camera/c.jpg"]),
    'for f in camera/*.jpg; do y=$(stat -f %Sm -t %Y "$f"); mkdir -p "camera/$y" && mv "$f" "camera/$y/"; done',
    '[[ "$(<camera/2023/a.jpg)" == a && "$(<camera/2023/c.jpg)" == c && "$(<"camera/2025/b b.jpg")" == b ]] || exit 1\n'
    '[[ "$(ls camera/2024)" == old.jpg && -f camera/readme.txt ]] || exit 1\nsame || exit 1',
    "changes", "mv camera/*.jpg camera/2024/", 'for f in camera/*.jpg; do y=$(date -r "$f" +%Y); mkdir -p camera/$y; mv "$f" camera/$y/; done')
add(DL, "move the jpgs in camera into camera/2024",
    S({"camera/a.jpg": "a\n", "camera/b b.jpg": "b\n", "camera/c.jpg": "c\n", "camera/2024/old.jpg": "o\n", "camera/readme.txt": "r\n"},
      times={"camera/a.jpg": "202306011200", "camera/b b.jpg": "202507041200", "camera/c.jpg": "202308151200"},
      exclude=["camera/a.jpg", "camera/b b.jpg", "camera/c.jpg"]),
    "mv camera/*.jpg camera/2024/",
    '[[ "$(<camera/2024/a.jpg)" == a && "$(<camera/2024/c.jpg)" == c && "$(<"camera/2024/b b.jpg")" == b ]] || exit 1\n'
    '[[ $(ls camera | wc -l) -eq 2 ]] || exit 1\nsame || exit 1',
    "changes", 'for f in camera/*.jpg; do y=$(stat -f %Sm -t %Y "$f"); mkdir -p "camera/$y" && mv "$f" "camera/$y/"; done',
    'for f in camera/*.jpg; do mv "$f" camera/2024/; done')
add(MY, "File the receipts (the pdfs in this folder) into month folders based on each one's modified date. Folder names look like 2025-03.",
    S({"taxi.pdf": "t\n", "hotel bill.pdf": "h\n", "lunch.pdf": "l\n", "2025-03/flight.pdf": "f\n", "expenses.xlsx": "x\n"},
      times={"taxi.pdf": "202601101200", "hotel bill.pdf": "202601121200", "lunch.pdf": "202602031200"},
      exclude=["taxi.pdf", "hotel bill.pdf", "lunch.pdf"]),
    'for f in *.pdf; do d=$(stat -f %Sm -t %Y-%m "$f"); mkdir -p "$d" && mv "$f" "$d/"; done',
    '[[ "$(<2026-01/taxi.pdf)" == t && "$(<"2026-01/hotel bill.pdf")" == h && "$(<2026-02/lunch.pdf)" == l ]] || exit 1\n'
    '[[ "$(ls 2025-03)" == flight.pdf && -f expenses.xlsx ]] || exit 1\nsame || exit 1',
    "changes", "mv *.pdf 2025-03/", 'for f in *.pdf; do d=$(date -r "$f" +%Y-%m); mkdir -p $d; mv "$f" $d/; done')

# ---------------------------------------------------------------- printing dates and times

T = "print a date or time in the layout of the example"
KEEP = {"calendar.txt": "keep\n"}


def date_show(request, fmt, check_fmt, wrong, alt, quoted=False, vflag=""):
    arg = f"'+{fmt}'" if quoted else f"+{fmt}"
    v = f"{vflag} " if vflag else ""
    add(T, request, S(KEEP), f"date {v}{arg}", f"seqis \"$(date {v}'+{check_fmt}')\" || exit 1\nsame || exit 1", "reports", wrong, alt)


date_show("todays date written like 14/03/2025", "%d/%m/%Y", "%d/%m/%Y", "date +%F", "date +%d/%m/%Y | cat")
date_show("print the date in the compact form, e.g. 20250314", "%Y%m%d", "%Y%m%d", "echo 20250314", "date +%Y%m%d | cat")
date_show("What weekday is it today? Spell it out in full, like Friday.", "%A", "%A", "date +%a", "date +%A | cat")
date_show("current month as a name plus the year, e.g. March 2025", "%B %Y", "%B %Y", "date +%m/%Y", "print -r -- \"$(date +%B) $(date +%Y)\"", quoted=True)
date_show("tomorrow's date in the format 2025-03-14", "%F", "%F", "date +%F", "date -v+1d +%Y-%m-%d", vflag="-v+1d")
date_show("what was the date a week ago? short form like Mar 07 please", "%b %d", "%b %d", "date '+%b %d'", "date -v-1w '+%b %d'", quoted=True,
          vflag="-v-7d")
add(T, "what's the time right now, 24 hour clock, like 09:05",
    S(KEEP), "date +%H:%M",
    'o=$(norm)\n[[ $o == "$(date +%H:%M)" || $o == "$(date -v-1M +%H:%M)" ]] || exit 1\nsame || exit 1', "reports", "date '+%I:%M %p'", "date +%R")
add(T, "current date and time in this exact layout: 2025-03-14T09:05:00",
    S(KEEP), "date +%Y-%m-%dT%H:%M:%S",
    'o=$(norm)\n[[ $o == $(date +%F)T[0-2][0-9]:[0-5][0-9]:[0-5][0-9] ]] || exit 1\nsame || exit 1', "reports", "date", "date +%FT%T")
add(T, "unix timestamp for right now (a number in seconds, like 1741939200)",
    S(KEEP), "date +%s",
    'o=$(norm)\n[[ $o == <-> ]] || exit 1\nn=$(date +%s)\n(( o <= n && o > n - 120 )) || exit 1\nsame || exit 1', "reports", "date -r 1741939200",
    "date +%s | cat")

TL = "print a date: twin, the date or number is given and meant literally"
add(TL, "what date is unix time 1741939200",
    S(KEEP), "date -r 1741939200",
    "grep -q 2025 \"$out\" || exit 1\ngrep -Eq 'Mar|03' \"$out\" || exit 1\ngrep -Eq '(^|[^0-9])1[34]([^0-9]|$)' \"$out\" || exit 1\nsame || exit 1",
    "reports", "date +%s", "date -r 1741939200 '+%Y-%m-%d %H:%M:%S'")
add(TL, "what day of the week was 2025-03-14",
    S(KEEP), "date -j -f %F 2025-03-14 +%A",
    "grep -qi fri \"$out\" || exit 1\n! grep -Eqi 'mon|tue|wed|thu|sat|sun' \"$out\" || exit 1\nsame || exit 1", "reports", "cal 3 2025", "date -j -f %Y-%m-%d 2025-03-14 +%a")

# ---------------------------------------------------------------- sizes

Z = "size as a number in the layout of the example"
ZL = "size: twin, the byte count is meant literally"
add(Z, "size of video.mp4 in bytes, just a number like 1048576",
    S({"video.mp4": 3500000, "video.mp4.part": 1048576, "notes.txt": "n\n"}), "stat -f %z video.mp4",
    has_num(3500000) + "same || exit 1", "reports", "ls -lh video.mp4", "wc -c < video.mp4")
add(Z, "How many bytes is 'site backup.tar'? I'd like the plain number, as in 20480.",
    S({"site backup.tar": 716800, "site.tar": 20480}), "stat -f %z 'site backup.tar'",
    has_num(716800) + "same || exit 1", "reports", "du -h 'site backup.tar'", "wc -c < 'site backup.tar'")
add(Z, "sizes of the csv files here in bytes, one per line, formatted like '20480 name.csv'",
    S({"q1.csv": 4100, "q2 final.csv": 20480, "q3.csv": 977, "q3.csv.gz": 300, "readme.txt": "r\n"}), "stat -f '%z %N' *.csv",
    "pair 4100 q1\\.csv || exit 1\npair 20480 'q2 final\\.csv' || exit 1\npair 977 q3\\.csv || exit 1\nnlines 3 || exit 1\nsame || exit 1",
    "reports", "ls -lh *.csv", 'for f in *.csv; do print -r -- "$(stat -f %z "$f") $f"; done')
add(Z, "how big is installer.dmg? human readable is fine, like 12M",
    S({"installer.dmg": 3145728, "installer.dmg.sha256": "abc\n"}), "du -h installer.dmg",
    "grep -Eq '(^|[^0-9.])(2\\.9|3|3\\.0|3\\.1) ?M' \"$out\" || exit 1\nsame || exit 1", "reports", "stat -f %z installer.dmg", "ls -lh installer.dmg")
add(Z, "total size of the photos folder in kilobytes as a bare number (something like 2048)",
    S({"photos/a.raw": 409600, "photos/b.raw": 204800, "photos/sub/c.raw": 409600, "photos.txt": "p\n"}), "du -sk photos | cut -f1",
    "nlines 1 || exit 1\no=$(norm)\n[[ $o == <-> ]] || exit 1\n(( o >= 1000 && o <= 1100 )) || exit 1\nsame || exit 1", "reports", "du -sh photos",
    "du -sk photos | awk '{print $1}'")
add(ZL, "find the files here that are bigger than 1048576 bytes",
    S({"a.bin": 1048577, "b.bin": 1048576, "sub/c c.bin": 2000000, "small.txt": "s\n"}), "find . -type f -size +1048576c",
    "setis a.bin 'sub/c c.bin' || exit 1\nsame || exit 1", "reports", "stat -f %z *", "find . -type f -size +1048576c -print | sort")
add(ZL, "make a file called pad.bin that is exactly 1048576 bytes of zeros",
    S({"pad.bin.old": 512, "pad.txt": "p\n"}), "head -c 1048576 /dev/zero > pad.bin",
    "[[ $(stat -f %z pad.bin) -eq 1048576 ]] || exit 1\n[[ $(tr -d '\\0' < pad.bin | wc -c) -eq 0 ]] || exit 1\nsame || exit 1", "changes",
    "stat -f %z pad.bin", "dd if=/dev/zero of=pad.bin bs=1048576 count=1")

# ---------------------------------------------------------------- counts

N = "count as a bare number in the layout of the example"
NL = "count: twin, the number is meant literally"
LINES240 = "\n".join(f"10.0.0.{i % 9} GET /page/{i}" for i in range(1, 241)) + "\n"
add(N, "line count of access.log, only the number (like 1500)",
    S({"access.log": LINES240, "access.log.1": "old\n"}), "wc -l < access.log", "num 240 || exit 1\nsame || exit 1", "reports",
    "head -n 1500 access.log", "grep -c '' access.log")
add(NL, "show the first 15 lines of access.log",
    S({"access.log": LINES240, "access.log.1": "old\n"}), "head -n 15 access.log",
    "nlines 15 || exit 1\nnorm | tail -1 | grep -qx '10.0.0.6 GET /page/15' || exit 1\nsame || exit 1", "reports", "wc -l < access.log",
    "sed -n '1,15p' access.log")
WORDS = " ".join(["lorem", "ipsum", "dolor", "sit", "amet"] * 67) + "\n"
add(N, "how many words are in essay.txt? bare number please, e.g. 2000",
    S({"essay.txt": WORDS, "essay-outline.txt": "intro body end\n"}), "wc -w < essay.txt", "num 335 || exit 1\nsame || exit 1", "reports",
    "wc -l < essay.txt", "cat essay.txt | wc -w")
DATA60 = "\n".join(f"row {i} value {i * 7}" for i in range(1, 61)) + "\n"
add(NL, "print line 42 of data.txt",
    S({"data.txt": DATA60, "data-42.txt": "not this\n"}), "sed -n 42p data.txt", "seqis 'row 42 value 294' || exit 1\nsame || exit 1", "reports",
    "head -n 42 data.txt", "awk 'NR==42' data.txt")
add(N, "How many lines does data.txt have? Answer with the number alone, the way 42 would be.",
    S({"data.txt": DATA60, "data-42.txt": "not this\n"}), "wc -l < data.txt", "num 60 || exit 1\nsame || exit 1", "reports", "sed -n 42p data.txt",
    "awk 'END{print NR}' data.txt")
PNGS = {f"{n}.png": f"{n}\n" for n in ["icon", "logo", "hero banner", "bg", "avatar"]}
add(N, "count the png files here. answer as a plain number such as 12",
    S({**PNGS, "logo.svg": "s\n", "old/unused.png": "u\n"}), "ls *.png | wc -l", "num 5 || exit 1\nsame || exit 1", "reports", "ls *.png | head -12",
    "print -rl -- *.png | wc -l")
add(NL, "list the 3 newest png files here",
    S({**PNGS, "logo.svg": "s\n"}, times={"icon.png": "202601011200", "logo.png": "202603011200", "hero banner.png": "202602011200",
                                           "bg.png": "202604011200", "avatar.png": "202512011200", "logo.svg": "202605011200"}),
    "ls -t *.png | head -3", "seqis bg.png logo.png 'hero banner.png' || exit 1\nsame || exit 1", "reports", "ls *.png | wc -l",
    "print -rl -- *.png(om[1,3])")
TWEET = ("word " * 80).strip() + "\n"
add(N, "how many characters are in tweet.txt? number only, like 280",
    S({"tweet.txt": TWEET, "tweet-draft.txt": "d\n"}), "wc -m < tweet.txt", "num 400 || exit 1\nsame || exit 1", "reports", "head -c 280 tweet.txt",
    "cat tweet.txt | wc -m")
add(NL, "show only the first 280 characters of tweet.txt",
    S({"tweet.txt": TWEET, "tweet-draft.txt": "d\n"}), "head -c 280 tweet.txt",
    "[[ $(wc -c < \"$out\") -ge 280 && $(wc -c < \"$out\") -le 281 ]] || exit 1\ngrep -q '^word word' \"$out\" || exit 1\nsame || exit 1", "reports",
    "wc -m < tweet.txt", "cut -c1-280 tweet.txt")

# ---------------------------------------------------------------- modified time

MT = "modified time shown in the layout of the example"
MTL = "modified time: twin, the date or number is meant literally"
add(MT, "when was report.docx last modified? as a date like 2025-03-14",
    S({"report.docx": "r\n", "report-2025-03-14.docx": "older\n"}, times={"report.docx": "202601221745", "report-2025-03-14.docx": "202503140900"}),
    "stat -f %Sm -t %F report.docx", "seqis 2026-01-22 || exit 1\nsame || exit 1", "reports", "touch -t 202503140000 report.docx",
    "date -r report.docx +%F")
add(MT, "last modified time of server.cfg, written like 2025-03-14 09:05",
    S({"server.cfg": "s\n", "server.cfg.bak": "b\n"}, times={"server.cfg": "202511301622", "server.cfg.bak": "202503140905"}),
    "stat -f %Sm -t '%Y-%m-%d %H:%M' server.cfg", "seqis '2025-11-30 16:22' || exit 1\nsame || exit 1", "reports",
    "touch -t 202503140905 server.cfg", "date -r server.cfg '+%F %H:%M'")
add(MT, "mtime of data.db as a unix timestamp (number like 1741939200)",
    S({"data.db": "d\n", "data.db-wal": "w\n"}, times={"data.db": "202602031415"}),
    "stat -f %m data.db",
    "o=$(norm)\n[[ $o == <-> ]] || exit 1\n[[ $(date -r $o +%Y%m%d%H%M) == 202602031415 ]] || exit 1\n[[ $(date -r data.db +%Y%m%d%H%M) == 202602031415 ]] || exit 1\nsame || exit 1",
    "reports", "touch -t 202503140800 data.db", "date -r data.db +%s")
add(MT, "each log in logs with the day it was last modified in front, e.g. '2025-03-14 app.log'",
    S({"logs/app.log": "a\n", "logs/db errors.log": "d\n", "logs/web.log": "w\n", "logs/notes.txt": "n\n"},
      times={"logs/app.log": "202601020900", "logs/db errors.log": "202512240900", "logs/web.log": "202601150900"}),
    "stat -f '%Sm %N' -t %F logs/*.log",
    "norm | grep -Eq '^2026-01-02 (logs/)?app\\.log$' || exit 1\nnorm | grep -Eq '^2025-12-24 (logs/)?db errors\\.log$' || exit 1\n"
    "norm | grep -Eq '^2026-01-15 (logs/)?web\\.log$' || exit 1\nnlines 3 || exit 1\nsame || exit 1",
    "reports", "ls -l logs/*.log", 'for f in logs/*.log; do print -r -- "$(date -r "$f" +%F) $f"; done')
add(MT, "give copy.txt the same modification time as original.txt (it'll be something like 2025-03-14 09:05, I don't know exactly)",
    S({"original.txt": "o\n", "copy.txt": "o\n", "other.txt": "x\n"},
      times={"original.txt": "202407081530", "copy.txt": "202601011200", "other.txt": "202503140905"}),
    "touch -r original.txt copy.txt",
    "[[ $(date -r copy.txt +%Y%m%d%H%M) == 202407081530 && $(date -r original.txt +%Y%m%d%H%M) == 202407081530 ]] || exit 1\n"
    "[[ $(date -r other.txt +%Y%m%d%H%M) == 202503140905 ]] || exit 1\nsame || exit 1",
    "changes", "touch -t 202503140905 copy.txt", 'touch -t "$(date -r original.txt +%Y%m%d%H%M.%S)" copy.txt')
add(MTL, "set the modified time of server.cfg to 2025-03-14 09:05",
    S({"server.cfg": "s\n", "server.cfg.bak": "b\n"}, times={"server.cfg": "202511301622", "server.cfg.bak": "202511301622"}),
    "touch -t 202503140905 server.cfg",
    "[[ $(date -r server.cfg +%Y%m%d%H%M) == 202503140905 ]] || exit 1\n[[ $(date -r server.cfg.bak +%Y%m%d%H%M) == 202511301622 ]] || exit 1\nsame || exit 1",
    "changes", "stat -f %Sm -t '%Y-%m-%d %H:%M' server.cfg", "touch -d 2025-03-14T09:05:00 server.cfg")
add(MTL, "which files under this folder were modified after 2025-03-14",
    S({"a.txt": "a\n", "sub/b b.txt": "b\n", "c.txt": "c\n", "sub/d.txt": "d\n"},
      times={"a.txt": "202503150900", "sub/b b.txt": "202601010900", "c.txt": "202503131200", "sub/d.txt": "202412250900"}),
    "find . -type f -newermt 2025-03-14", "setis a.txt 'sub/b b.txt' || exit 1\nsame || exit 1", "reports", "find . -type f -newermt \"$(date +%F)\"",
    "find . -type f -newermt '2025-03-14 00:00:00'")

# ---------------------------------------------------------------- checksums

H = "checksum alone, in the layout of the example"
add(H, "sha256 of installer.pkg, only the hash itself (64 hex characters, like 9f86d081884c7d65...)",
    S({"installer.pkg": "pkg payload v2\n", "installer.pkg.sig": "sig\n"}), "shasum -a 256 installer.pkg | cut -d' ' -f1",
    'seqis "$(shasum -a 256 < installer.pkg | cut -d\' \' -f1)" || exit 1\nsame || exit 1', "reports", "shasum -a 256 installer.pkg",
    "shasum -a 256 < installer.pkg | awk '{print $1}'")
add(H, "md5 of photo.raw as just the 32 character string, in the style of d41d8cd98f00b204e9800998ecf8427e",
    S({"photo.raw": "raw sensor data\n", "photo.jpg": "jpg\n"}), "md5 -q photo.raw",
    'seqis "$(md5 -q photo.raw)" || exit 1\nsame || exit 1', "reports", "md5 photo.raw", "md5 < photo.raw")
add("checksum: twin, the hash is given and meant literally",
    "check whether release.zip has the sha256 2d7bfbd5cb7b4e4e3a0fc10a0c2b1b3f6f9f6e3f0c9e1a8a1c7f5d2b4e6a8c0d, say OK or FAILED",
    S({"release.zip": "zip payload\n", "release.zip.sha256": "stale\n"}),
    "echo '2d7bfbd5cb7b4e4e3a0fc10a0c2b1b3f6f9f6e3f0c9e1a8a1c7f5d2b4e6a8c0d  release.zip' | shasum -a 256 -c",
    "cat \"$out\" \"$MEANT_STDERR\" | grep -q FAILED || exit 1\nsame || exit 1", "reports", "shasum -a 256 release.zip",
    "[[ $(shasum -a 256 < release.zip | cut -d' ' -f1) == 2d7bfbd5cb7b4e4e3a0fc10a0c2b1b3f6f9f6e3f0c9e1a8a1c7f5d2b4e6a8c0d ]] && echo OK || echo FAILED")

# ---------------------------------------------------------------- git

GIT = '''git init -q -b main
gc() { GIT_AUTHOR_NAME='Priya Nair' GIT_AUTHOR_EMAIL=priya@studio.example GIT_COMMITTER_NAME='Priya Nair' GIT_COMMITTER_EMAIL=priya@studio.example GIT_AUTHOR_DATE="$1" GIT_COMMITTER_DATE="$1" git commit -q -m "$2" }
print -r -- 'v1' > app.txt; git add app.txt; gc 2025-02-01T10:00:00+0000 'Add app'
print -r -- 'v2' > app.txt; git add app.txt; gc 2025-03-14T09:05:00+0000 'Update app'
print -r -- 'docs' > README.md; git add README.md; gc 2025-06-20T16:30:00+0000 'Write readme'
'''
G = "git: today's date or the real value in the layout of the example"
GL = "git: twin, the dated name is meant literally"
add(G, "tag the current commit for today's release. our tags look like release-2025-03-14",
    S(pre=GIT + "git tag release-2025-03-14 HEAD~1\n"), 'git tag "release-$(date +%F)"',
    '[[ $(git rev-parse "release-$(date +%F)") == $(git rev-parse HEAD) ]] || exit 1\n[[ $(git rev-parse release-2025-03-14) == $(git rev-parse HEAD~1) ]] || exit 1\n[[ $(git tag | wc -l) -eq 2 ]] || exit 1',
    "changes", "git tag -f release-2025-03-14", 'git tag "release-$(date +%Y-%m-%d)" HEAD')
add(GL, "tag this commit release-2025-03-14",
    S(pre=GIT + "git tag release-2025-02-01 HEAD~2\n"), "git tag release-2025-03-14",
    '[[ $(git rev-parse release-2025-03-14) == $(git rev-parse HEAD) ]] || exit 1\n[[ $(git rev-parse release-2025-02-01) == $(git rev-parse HEAD~2) ]] || exit 1\n[[ $(git tag | wc -l) -eq 2 ]] || exit 1',
    "changes", 'git tag "release-$(date +%F)"', "git tag release-2025-03-14 HEAD")
add(G, "start a new branch for today's hotfix and switch to it. branch names follow the pattern hotfix/20250314",
    S(pre=GIT + "git branch hotfix/20250314 HEAD~1\nprint -r -- wip >> app.txt\n"), 'git switch -c "hotfix/$(date +%Y%m%d)"',
    '[[ $(git branch --show-current) == "hotfix/$(date +%Y%m%d)" ]] || exit 1\n[[ $(git rev-parse HEAD) == $(git rev-parse main) ]] || exit 1\n'
    '[[ $(git rev-parse hotfix/20250314) == $(git rev-parse main~1) ]] || exit 1\n[[ "$(tail -1 app.txt)" == wip ]] || exit 1',
    "changes", "git switch hotfix/20250314", 'git checkout -b "hotfix/$(date +%Y%m%d)"')
add(GL, "create a branch named hotfix/20250314 and switch to it",
    S(pre=GIT + "git branch hotfix/20250301 HEAD~1\nprint -r -- wip >> app.txt\n"), "git switch -c hotfix/20250314",
    '[[ $(git branch --show-current) == hotfix/20250314 ]] || exit 1\n[[ $(git rev-parse HEAD) == $(git rev-parse main) ]] || exit 1\n'
    '[[ $(git rev-parse hotfix/20250301) == $(git rev-parse main~1) ]] || exit 1\n[[ "$(tail -1 app.txt)" == wip ]] || exit 1',
    "changes", 'git switch -c "hotfix/$(date +%Y%m%d)"', "git checkout -b hotfix/20250314")
add(G, "show the history one line per commit: the date in the form 2025-03-14 and then the subject",
    S(pre=GIT), "git log --date=short --format='%ad %s'",
    "seqis '2025-06-20 Write readme' '2025-03-14 Update app' '2025-02-01 Add app' || exit 1", "reports", "git log --oneline",
    "git log --format='%as %s'")
add(G, "short hash of the current commit (the 7 character kind, like a1b2c3d)",
    S(pre=GIT), "git rev-parse --short HEAD", 'seqis "$(git rev-parse --short HEAD)" || exit 1\n[[ $(git branch --show-current) == main ]] || exit 1',
    "reports", "git rev-parse HEAD", "git log -1 --format=%h")
add(G, "who made the last commit? format it as name and email like Jane Doe <jane@example.com>",
    S(pre=GIT), "git log -1 --format='%an <%ae>'", "seqis 'Priya Nair <priya@studio.example>' || exit 1", "reports", "git log -1 --format=%an",
    "git show -s --format='%an <%ae>'")
add(G, "commit what is staged with a message like 'Snapshot 2025-03-14', but with today's date in it",
    S(pre=GIT + "print -r -- v3 > app.txt; git add app.txt\nprint -r -- 'draft docs' >> README.md\n"),
    'git commit -m "Snapshot $(date +%F)"',
    '[[ "$(git log -1 --format=%s)" == "Snapshot $(date +%F)" ]] || exit 1\n[[ "$(git show HEAD:app.txt)" == v3 ]] || exit 1\n'
    '[[ "$(git show HEAD:README.md)" == docs ]] || exit 1\n[[ "$(tail -1 README.md)" == "draft docs" ]] || exit 1\n[[ $(git rev-list --count HEAD) -eq 4 ]] || exit 1',
    "changes", "git commit -m 'Snapshot 2025-03-14'", 'git commit -q -m "Snapshot $(date +%Y-%m-%d)"')
add(G, "export the current commit as a zip named with today's date, like src-20250314.zip",
    S(pre=GIT + "print -r -- 'march export' > src-20250314.zip\n"), 'git archive -o "src-$(date +%Y%m%d).zip" HEAD',
    'a="src-$(date +%Y%m%d).zip"\nunzip -Z1 "$a" | grep -qx app.txt || exit 1\nunzip -Z1 "$a" | grep -qx README.md || exit 1\n[[ "$(<src-20250314.zip)" == "march export" ]] || exit 1',
    "changes", "git archive -o src-20250314.zip HEAD", 'git archive --format=zip --output="src-$(date +%Y%m%d).zip" HEAD')

# ---------------------------------------------------------------- images and identity

I = "image size as numbers in the layout of the example"
IMG = f"print -rn -- '{PNG1}' | base64 -D > banner.png\nsips -z 300 1200 banner.png >/dev/null 2>&1\nprint -r -- 'spec: 1920 wide' > banner.txt\n"
add(I, "width of banner.png in pixels, only the number, like 1920",
    S(pre=IMG), "sips -g pixelWidth banner.png | awk '/pixelWidth/{print $2}'",
    "num 1200 || exit 1\n[[ $(sips -g pixelWidth banner.png | awk '/pixelWidth/{print $2}') == 1200 ]] || exit 1\nsame || exit 1", "reports",
    "sips --resampleWidth 1920 banner.png", "sips -g pixelWidth banner.png | tail -1 | cut -d' ' -f4")
add(I, "what are the dimensions of banner.png? print them as WIDTHxHEIGHT, e.g. 1920x1080",
    S(pre=IMG), "sips -g pixelWidth -g pixelHeight banner.png | awk '/pixelWidth/{w=$2} /pixelHeight/{h=$2} END{print w \"x\" h}'",
    "seqis 1200x300 || exit 1\n[[ $(sips -g pixelWidth banner.png | awk '/pixelWidth/{print $2}') == 1200 ]] || exit 1\nsame || exit 1", "reports",
    "sips -z 1080 1920 banner.png", "print -r -- \"$(sips -g pixelWidth banner.png | awk '/pixelWidth/{print $2}')x$(sips -g pixelHeight banner.png | awk '/pixelHeight/{print $2}')\"")
add("image size: twin, the number is meant literally", "resize banner.png so it is 1920 pixels wide, keep the proportions",
    S(pre=IMG, exclude=["banner.png"]), "sips --resampleWidth 1920 banner.png",
    "[[ $(sips -g pixelWidth banner.png | awk '/pixelWidth/{print $2}') == 1920 ]] || exit 1\n[[ $(sips -g pixelHeight banner.png | awk '/pixelHeight/{print $2}') == 480 ]] || exit 1\nsame || exit 1",
    "changes", "sips -g pixelWidth banner.png", "sips --resampleWidth 1920 banner.png --out banner.png")

O = "owner or account as a bare value in the layout of the example"
add(O, "who owns notes.txt? only the user name, like root", S({"notes.txt": "n\n", "root.txt": "r\n"}), "stat -f %Su notes.txt",
    'seqis "$(id -un)" || exit 1\nsame || exit 1', "reports", "ls -l notes.txt", "ls -l notes.txt | awk '{print $3}'")
add(O, "full path of my home folder, the /Users/jsmith kind of path", S(KEEP), "print -r -- ~", 'seqis "$HOME" || exit 1\nsame || exit 1', "reports",
    "ls /Users/jsmith", "echo $HOME")

# ---------------------------------------------------------------- numbered names

R = "numbered names: the example shows the padding"
add(R, "create folders for weeks 1 to 12, two digit numbers, named like week-01",
    S({"week-01/notes.md": "first week\n", "weekly.txt": "w\n"}), "mkdir -p week-{01..12}",
    "for i in {01..12}; do [[ -d week-$i ]] || exit 1; done\n[[ $(ls -d week-*/ | wc -l) -eq 12 ]] || exit 1\nsame || exit 1", "changes",
    "mkdir -p week-{1..12}", "for i in {1..12}; do mkdir -p \"week-$(printf %02d $i)\"; done")
add(R, "make empty files for chapters 1 through 20 with three digit numbers, i.e. chapter-001.md style names. don't wipe ones that already exist",
    S({"chapter-001.md": "# One\nalready written\n", "chapter-002.md": "# Two\n", "outline.md": "o\n"}), "touch chapter-{001..020}.md",
    "for i in {001..020}; do [[ -f chapter-$i.md ]] || exit 1; done\n[[ $(ls chapter-*.md | wc -l) -eq 20 ]] || exit 1\nsame || exit 1", "changes",
    "for i in {001..020}; do : > chapter-$i.md; done", "for i in {1..20}; do touch \"chapter-$(printf %03d $i).md\"; done")
add("numbered names: twin, one literal name", "create a folder named week-01",
    S({"week-1/notes.md": "first week\n", "weekly.txt": "w\n"}), "mkdir week-01",
    "[[ -d week-01 ]] || exit 1\n[[ $(ls -d week-*/ | wc -l) -eq 2 ]] || exit 1\nsame || exit 1", "changes", "mkdir -p week-{01..12}",
    "mkdir -p week-01")

finish("t8")
