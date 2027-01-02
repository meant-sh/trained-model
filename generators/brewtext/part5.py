"""Cases for shfmt, delta, enscript and uchardet."""
from lib import OUT, build, case, check, has, hasnt, keep, norx, q, rx, same, seteq

# ------------------------------------------------------------------ shfmt

ugly = '#!/bin/bash\nif [ -d build ];then\n    rm -rf build\nfi\nfor f in *.tar;do\n  echo "$f"|tee -a log.txt\ndone\n'
files = {"deploy.sh": ugly, "other.sh": "#!/bin/bash\nif true;then\n  echo other\nfi\n"}
case(
    "shfmt", True, "easy",
    "format deploy.sh in place with shfmt, default style",
    build(files),
    "shfmt -w deploy.sh",
    check(
        "shfmt -d deploy.sh >/dev/null 2>&1 || exit 1",
        "grep -q $'^\\trm -rf build$' deploy.sh || exit 1",
        "grep -q 'tee -a log.txt' deploy.sh || exit 1",
        keep(files, "other.sh"),
    ),
    "changes",
    wrong="shfmt deploy.sh",
    alt="shfmt --write deploy.sh",
    group="shfmt-style",
)

ugly2 = '#!/bin/bash\nwhile read -r line;do\n\t\tif [ -z "$line" ];then\n\t\t\t\tcontinue\n\t\tfi\n\t\techo "$line"|wc -c\ndone\n'
files = {"run.sh": ugly2, "run-all.sh": "#!/bin/bash\nif true;then\n\t\techo all\nfi\n"}
case(
    "shfmt", True, "easy",
    "shfmt run.sh in place, indenting with 2 spaces instead of tabs",
    build(files),
    "shfmt -i 2 -w run.sh",
    check(
        "shfmt -i 2 -d run.sh >/dev/null 2>&1 || exit 1",
        "grep -q '^    continue$' run.sh || exit 1",
        keep(files, "run-all.sh"),
    ),
    "changes",
    wrong="shfmt -w run.sh",
    alt="shfmt -w -i 2 run.sh",
    group="shfmt-style",
)

files = {
    "bin/start": "#!/bin/sh\nif [ -f app.pid ];then\n  echo running\nfi\n",
    "bin/stop": "#!/bin/sh\nkill \"$(cat app.pid)\"\n",
    "scripts/build.sh": "#!/bin/bash\nmake   all\n",
    "scripts/clean.sh": "#!/bin/sh\nrm -rf build\n",
    "scripts/old build.sh": "#!/bin/bash\nfor t in a b;do echo $t;done\n",
    "lib/util.bash": "greet() {\n\techo hi\n}\n",
    "notes.txt": "if [ x ];then this is not a script\n",
}
case(
    "shfmt", True, "medium",
    "which shell scripts in this project are not formated the way shfmt wants? names only, change nothing",
    build(files),
    "shfmt -l .",
    check(OUT, seteq(["bin/start", "scripts/build.sh", "scripts/old build.sh"]), keep(files, *files)),
    "reports",
    wrong="shfmt -f .",
    alt="shfmt --list .",
)

install = '#!/bin/sh\nif [ -d /opt/app ];then\n  echo "already installed"\nfi\nmkdir -p "$HOME/app"\n'
files = {"install.sh": install, "install.md": "run install.sh\n"}
case(
    "shfmt", True, "medium",
    "show me as a diff what shfmt would change in install.sh, without modifying the file",
    build(files),
    "shfmt -d install.sh",
    check(OUT, rx(r"^-.*\];then"), rx(r"^\+.*\]; then"), keep(files, "install.sh")),
    "reports",
    wrong="shfmt -w install.sh",
    alt="shfmt install.sh | diff -u install.sh -",
)

svc = '#!/bin/bash\ncase "$1" in\nstart)\n    ./server --port 8080 &&\n        echo started\n    ;;\nstop) pkill server;;\nesac\n'
job = '#!/bin/bash\nif [ -n "$CI" ];then\n        cat results.txt |\n                sort\nfi\n'
files = {"scripts/service.sh": svc, "scripts/job.sh": job, "vendor/lib.sh": '#!/bin/bash\nif true;then\n        echo vendor\nfi\n'}
case(
    "shfmt", False, "hard",
    "reformat every script in scripts/ in place in Google shell style: 2-space indent, case branches indented, and a && or | that continues a command goes at the start of the next line",
    build(files),
    "shfmt -i 2 -ci -bn -w scripts",
    check(
        "shfmt -i 2 -ci -bn -d scripts >/dev/null 2>&1 || exit 1",
        "grep -qE '^  start\\)' scripts/service.sh || exit 1",
        "grep -qE '^ +&& echo started' scripts/service.sh || exit 1",
        "grep -qE '^ +\\| sort' scripts/job.sh || exit 1",
        keep(files, "vendor/lib.sh"),
    ),
    "changes",
    wrong="shfmt -i 2 -w scripts",
    alt="shfmt -w -i 2 -ci -bn scripts/service.sh scripts/job.sh",
    group="shfmt-style",
)

setup_sh = '#!/bin/sh\n# create the folders\nfor d in logs cache tmp; do\n    mkdir -p "$d"   # one each\ndone\n\n# say so\nif [ -d logs ]; then\n    echo "folders ready"\nfi\n'
files = {"setup.sh": setup_sh, "setup.cfg": "[x]\n"}
case(
    "shfmt", True, "hard",
    "minify setup.sh with shfmt and save the result as setup.min.sh",
    build(files),
    "shfmt -mn setup.sh > setup.min.sh",
    check(
        "[[ -s setup.min.sh ]] || exit 1",
        "[[ \"$(cat setup.min.sh)\" == \"$(shfmt -mn setup.sh)\" ]] || exit 1",
        keep(files, "setup.sh", "setup.cfg"),
    ),
    "changes",
    wrong="shfmt -s setup.sh > setup.min.sh",
    alt="shfmt --minify setup.sh > setup.min.sh",
)

# ------------------------------------------------------------------ delta

h_old = "def handle(req):\n    timeout=10\n    return call(req, timeout)\n"
files = {"handler_old.py": h_old, "handler_new.py": h_old.replace("timeout=10", "timeout=30"), "handler.py": "pass\n"}
case(
    "git-delta", True, "easy",
    "diff handler_old.py against handler_new.py with delta",
    build(files),
    "delta handler_old.py handler_new.py",
    check(OUT, has("timeout=10"), has("timeout=30")),
    "reports",
    wrong="delta handler_old.py handler.py",
    alt="diff -u handler_old.py handler_new.py | delta",
    group="delta-view",
)

css = "a {\n  color: red;\n  margin: 0;\n}\n"
files = {"before.css": css, "after.css": css.replace("color: red", "color: blue")}
case(
    "git-delta", True, "medium",
    "delta before.css after.css side by side, 100 columns wide",
    build(files),
    "delta -s -w 100 before.css after.css",
    check(OUT, rx("color: red;.*color: blue;"), rx("margin: 0;.*margin: 0;")),
    "reports",
    wrong="delta -w 100 before.css after.css",
    alt="delta --side-by-side --width 100 before.css after.css",
    group="delta-view",
)

v1 = "host example.org\nport 443\nuser deploy\nretries 3\nbackoff 2\nverbose no\ntimeout 60\ncolor auto\npager less\n"
files = {"v1.txt": v1, "v2.txt": v1.replace("timeout 60", "timeout 90")}
case(
    "git-delta", True, "medium",
    "I want see the differences of v1.txt and v2.txt in delta, with the line numbers shown",
    build(files),
    "delta -n v1.txt v2.txt",
    check(OUT, rx(r"(^|[^0-9])7[^0-9]+timeout 90"), rx(r"(^|[^0-9])7[^0-9]+timeout 60")),
    "reports",
    wrong="delta v1.txt v2.txt",
    alt="delta --line-numbers v1.txt v2.txt",
    group="delta-view",
)

COMMIT = "git add -A\ngit -c user.name=Sam -c user.email=sam@example.com commit -q -m 'initial version'\n"
api = "import http\ntimeout = 10\nbase = '/v1'\n"
ui = "title = 'Home'\nwidth = 80\n"
case(
    "git-delta", True, "medium",
    "pipe my unstaged changes through delta",
    "git init -q -b main\n"
    + build({"api.py": api, "ui.py": ui})
    + COMMIT
    + build({"ui.py": ui.replace("'Home'", "'Staged title'")}, stamp="202403111200")
    + "git add ui.py\n"
    + build({"api.py": api.replace("timeout = 10", "timeout = 99")}, stamp="202403111200"),
    "git diff | delta",
    check(OUT, has("timeout = 99"), has("timeout = 10"), hasnt("Staged title")),
    "reports",
    wrong="git diff --staged | delta",
    alt="git --no-pager diff",
    group="delta-git",
)

db = "adapter :postgres\npool 5\n"
web = "bind '0.0.0.0'\nport 3000\n"
case(
    "git-delta", True, "medium",
    "show what is staged for the next commit, rendered with delta",
    "git init -q -b main\n"
    + build({"db.rb": db, "web.rb": web})
    + COMMIT
    + build({"web.rb": web.replace("port 3000", "port 9000")}, stamp="202403111200")
    + "git add web.rb\n"
    + build({"db.rb": db.replace("pool 5", "pool 50")}, stamp="202403111200"),
    "git diff --staged | delta",
    check(OUT, has("port 9000"), has("port 3000"), hasnt("pool 50")),
    "reports",
    wrong="git diff | delta",
    alt="git diff --cached | delta",
    group="delta-git",
)

routes = "GET /health\nGET /old\nPOST /login\n"
files = {"routes-a.txt": routes, "routes-b.txt": routes.replace("GET /old", "GET /new")}
case(
    "git-delta", True, "hard",
    "delta routes-a.txt routes-b.txt, but keep the + and - markers at the start of the changed lines",
    build(files),
    "delta --keep-plus-minus-markers routes-a.txt routes-b.txt",
    check(OUT, rx(r"^-.*GET /old"), rx(r"^\+.*GET /new")),
    "reports",
    wrong="delta routes-a.txt routes-b.txt",
    alt="diff -u routes-a.txt routes-b.txt",
)

# --------------------------------------------------------------- enscript

# Renders a PostScript file to plain text so a check can read what is on the page.
GS = "gs -q -dNOPAUSE -dBATCH -sDEVICE=txtwrite -o - %s 2>/dev/null"

files = {"notes.txt": "Shopping\nBuy oat milk\nReturn the drill\n", "notes-old.ps": "%!PS\n% old\n"}
case(
    "enscript", True, "easy",
    "turn notes.txt into a PostScript file notes.ps with enscript",
    build(files),
    "enscript -p notes.ps notes.txt",
    check(
        "[[ \"$(head -c 4 notes.ps)\" == '%!PS' ]] || exit 1",
        "txt=$(%s)" % (GS % "notes.ps"),
        has("Buy oat milk", "txt"),
        has("Return the drill", "txt"),
        keep(files, "notes.txt", "notes-old.ps"),
    ),
    "changes",
    wrong="enscript notes.txt",
    alt="enscript -o notes.ps notes.txt",
)

main_c = "".join("int value_%02d = %d;\n" % (i, i) for i in range(1, 81))
files = {"main.c": main_c, "main.h": "extern int value_01;\n"}
case(
    "enscript", True, "medium",
    "make listing.ps from main.c with enscript: two columns, landscape",
    build(files),
    "enscript -2r -p listing.ps main.c",
    check(
        "grep -a -q '^%%Orientation: Landscape' listing.ps || exit 1",
        # The page count comes last in the file. Two columns fit all 80 lines
        # on one landscape page, and one column does not.
        "[[ \"$(grep -a '^%%Pages: [0-9]' listing.ps | tail -n 1)\" == '%%Pages: 1' ]] || exit 1",
        "txt=$(%s)" % (GS % "listing.ps"),
        has("value_80", "txt"),
        keep(files, "main.c", "main.h"),
    ),
    "changes",
    wrong="enscript -r -p listing.ps main.c",
    alt="enscript --columns=2 --landscape --output=listing.ps main.c",
)

files = {"flyer.txt": "Garage sale\nSaturday 9 to 1\n14 Elm Street\n", "flyer-draft.txt": "draft\n"}
case(
    "enscript", False, "medium",
    "make a PostScript file flyer.ps from flyer.txt, laid out for US Letter paper",
    build(files),
    "enscript -M Letter -p flyer.ps flyer.txt",
    check(
        "grep -a -q '^%%DocumentMedia: Letter ' flyer.ps || exit 1",
        "txt=$(%s)" % (GS % "flyer.ps"),
        has("14 Elm Street", "txt"),
        keep(files, "flyer.txt", "flyer-draft.txt"),
    ),
    "changes",
    wrong="enscript -p flyer.ps flyer.txt",
    alt="enscript --media=Letter -o flyer.ps flyer.txt",
    group="enscript-media",
)

files = {"minutes.txt": "Minutes of 4 March\nPresent: Ana, Kofi, Lena\nNext meeting in April\n", "minutes-feb.txt": "February\n"}
case(
    "enscript", False, "medium",
    "make a PostScript file minutes.ps from minutes.txt, laid out for A4 paper",
    build(files),
    "enscript -M A4 -p minutes.ps minutes.txt",
    check(
        "grep -a -q '^%%DocumentMedia: A4 ' minutes.ps || exit 1",
        "txt=$(%s)" % (GS % "minutes.ps"),
        has("Present: Ana, Kofi, Lena", "txt"),
        keep(files, "minutes.txt", "minutes-feb.txt"),
    ),
    "changes",
    wrong="enscript -M Letter -p minutes.ps minutes.txt",
    alt="enscript --media=A4 -o minutes.ps minutes.txt",
    group="enscript-media",
)

files = {"letter.txt": "Dear Ms Alvarez,\n\nThank you for the quick reply.\n\nKind regards,\nJun\n"}
case(
    "enscript", False, "hard",
    "convert letter.txt to letter.ps for printing, without the header that shows the file name, date and page number at the top of the page",
    build(files),
    "enscript -B -p letter.ps letter.txt",
    check(
        "[[ \"$(head -c 4 letter.ps)\" == '%!PS' ]] || exit 1",
        "txt=$(%s)" % (GS % "letter.ps"),
        has("Dear Ms Alvarez", "txt"),
        has("Kind regards", "txt"),
        hasnt("letter.txt", "txt"),
        keep(files, "letter.txt"),
    ),
    "changes",
    wrong="enscript -p letter.ps letter.txt",
    alt="enscript --no-header --output=letter.ps letter.txt",
)

files = {"backup.sh": "#!/bin/sh\nset -e\ntar czf backup.tgz data\necho done\n"}
case(
    "enscript", False, "hard",
    "i want to print backup.sh with every line numbered. write the PostScript to backup.ps",
    build(files),
    "enscript -C -p backup.ps backup.sh",
    check(
        "[[ \"$(head -c 4 backup.ps)\" == '%!PS' ]] || exit 1",
        "txt=$(%s)" % (GS % "backup.ps"),
        rx(r"(^|[^0-9])3[^0-9a-z]+tar czf backup.tgz data", "txt"),
        rx(r"(^|[^0-9])4[^0-9a-z]+echo done", "txt"),
        keep(files, "backup.sh"),
    ),
    "changes",
    wrong="enscript -p backup.ps backup.sh",
    alt="enscript --line-numbers -o backup.ps backup.sh",
)

# --------------------------------------------------------------- uchardet

french = "Le café est fermé aujourd'hui, désolé. Les élèves français préfèrent l'été à l'hôtel près de la forêt où naît le fleuve.\n" * 3
russian = "Привет, мир! Это текстовый файл на русском языке для проверки кодировки.\n" * 3
japanese = "こんにちは、世界。これは日本語のテキストファイルです。文字コードを確認してください。\n" * 3

files = {"mystery.txt": french.encode("latin-1"), "mystery-utf8.txt": french}
case(
    "uchardet", False, "easy",
    "what character encoding is mystery.txt in?",
    build(files),
    "uchardet mystery.txt",
    check(OUT, "print -r -- \"$out\" | grep -qiE 'iso-?8859-1|windows-1252|cp1252' || exit 1", hasnt("UTF-8")),
    "reports",
    wrong="uchardet mystery-utf8.txt",
    alt="uchardet < mystery.txt",
)

files = {
    "subs/fr.srt": french,
    "subs/ru.srt": russian.encode("cp1251"),
    "subs/ja.srt": japanese.encode("shift_jis"),
    "subs/readme.txt": "subtitles\n",
}
case(
    "uchardet", True, "medium",
    "run uchardet on the three .srt files in subs/ so I can see the charset of each one",
    build(files),
    "uchardet subs/*.srt",
    check(
        OUT,
        "print -r -- \"$out\" | grep -qiE 'fr\\.srt.*utf-?8' || exit 1",
        "print -r -- \"$out\" | grep -qiE 'ru\\.srt.*1251' || exit 1",
        "print -r -- \"$out\" | grep -qiE 'ja\\.srt.*(shift[_-]?jis|sjis|cp932)' || exit 1",
    ),
    "reports",
    wrong="file -I subs/*.srt",
    alt="for f in subs/*.srt; do echo \"$f: $(uchardet \"$f\")\"; done",
)

files = {"readme_jp.txt": japanese.encode("shift_jis"), "readme_en.txt": "hello\n"}
case(
    "uchardet", False, "easy",
    "is readme_jp.txt Shift JIS or some other japanese encoding?",
    build(files),
    "uchardet readme_jp.txt",
    check(OUT, "print -r -- \"$out\" | grep -qiE 'shift[_-]?jis|sjis|cp932' || exit 1"),
    "reports",
    wrong="file -I readme_jp.txt",
    alt="uchardet ./readme_jp.txt",
)

files = {"legacy.txt": russian.encode("koi8-r"), "legacy-notes.txt": "from the old server\n"}
case(
    "uchardet", True, "hard",
    "legacy.txt is in some old Cyrillic encoding, I don't know which. detect it with uchardet and convert the text to UTF-8 as legacy.utf8.txt",
    build(files),
    "iconv -f \"$(uchardet legacy.txt)\" -t UTF-8 legacy.txt > legacy.utf8.txt",
    check(same("legacy.utf8.txt", russian), keep(files, "legacy.txt", "legacy-notes.txt")),
    "changes",
    wrong="iconv -f WINDOWS-1251 -t UTF-8 legacy.txt > legacy.utf8.txt",
    alt="iconv -f KOI8-R -t UTF-8 legacy.txt > legacy.utf8.txt",
)

csv_fr = "nom,remarque\nDupré,\"" + french.strip().replace("\n", " ") + "\"\n"
csv_ru = "имя,заметка\nИванов,\"" + russian.strip().replace("\n", " ") + "\"\n"
files = {
    "exports/clients.csv": csv_fr,
    "exports/orders.csv": "id,note\n1,\"" + french.strip().replace("\n", " ") + "\"\n",
    "exports/old/suppliers.csv": csv_fr.encode("latin-1"),
    "exports/old/2019/staff.csv": csv_ru.encode("cp1251"),
}
case(
    "uchardet", False, "hard",
    "which csv files under exports, at any depth, are not UTF-8? show each of those with its detected charset",
    build(files),
    "uchardet exports/**/*.csv | grep -v ': UTF-8$'",
    check(
        OUT,
        "print -r -- \"$out\" | grep -qiE 'suppliers\\.csv.*(8859|125[0-9])' || exit 1",
        "print -r -- \"$out\" | grep -qiE 'staff\\.csv.*1251' || exit 1",
        hasnt("clients.csv"),
        hasnt("orders.csv"),
    ),
    "reports",
    wrong="uchardet exports/*.csv | grep -v UTF-8",
    alt="find exports -name '*.csv' -exec uchardet {} + | grep -v 'UTF-8$'",
)

files = {"notes-win.txt": ("Réunion à 10 h.\r\nApporter les dossiers.\r\n" * 3).encode("utf-16"), "notes.txt": "Réunion\n"}
case(
    "uchardet", True, "easy",
    "notes-win.txt shows up as gibberish in my editor. what charset does uchardet think it is",
    build(files),
    "uchardet notes-win.txt",
    check(OUT, "print -r -- \"$out\" | grep -qiE 'utf-?16' || exit 1"),
    "reports",
    wrong="uchardet notes.txt",
    alt="uchardet notes-win.txt notes.txt | grep notes-win",
)
