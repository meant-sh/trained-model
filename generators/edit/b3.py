"""Batch 3: harder replacements, inserting lines and deleting lines."""
from common import changes, lines

# 51
changes("replace", "rename getUser to fetchUser in every .js file under src, subfolders too",
        {"src/app.js": "const u = getUser(id);\n", "src/api/user list.js": "export function getUser() {}\n// getUser calls getUser\n",
         "src/api/v2/deep.js": "import { getUser } from '../user list';\n", "src/readme.md": "call getUser first\n",
         "vendor/x.js": "getUser();\n"},
        "find src -name '*.js' -exec sed -i '' 's/getUser/fetchUser/g' {} +", "sed -i '' 's/getUser/fetchUser/g' src/*.js",
        "grep -rl --null --include='*.js' getUser src | xargs -0 sed -i '' 's/getUser/fetchUser/g'",
        expect={"src/app.js": "const u = fetchUser(id);\n",
                "src/api/user list.js": "export function fetchUser() {}\n// fetchUser calls fetchUser\n",
                "src/api/v2/deep.js": "import { fetchUser } from '../user list';\n"})
# 52
changes("replace", "readme.txt spells it JAVASCRIPT, javascript and Javascript in different places. Make every one of them JavaScript.",
        {"readme.txt": lines("We love JAVASCRIPT.", "javascript is fine, Javascript too.", "Java is a different thing.")},
        "perl -pi -e 's/javascript/JavaScript/gi' readme.txt", "sed -i '' 's/javascript/JavaScript/g' readme.txt",
        "sed -i '' -e 's/JAVASCRIPT/JavaScript/g' -e 's/javascript/JavaScript/g' -e 's/Javascript/JavaScript/g' readme.txt",
        expect={"readme.txt": lines("We love JavaScript.", "JavaScript is fine, JavaScript too.", "Java is a different thing.")})
# 53
CRON = ["# m h dom mon dow command", "*/5 * * * * /usr/bin/true", "0 1 * * * /opt/a.sh", "0 2 * * * /opt/b.sh", "", "# backups",
        "30 4 * * 0 /usr/local/bin/backup.sh", "15 6 * * * /opt/c.sh", "0 7 * * 1 /opt/d.sh"]
NEWCRON = list(CRON)
NEWCRON[6] = "0 3 * * * /usr/local/bin/backup.sh"
changes("replace", "make line 7 of crontab.txt read: 0 3 * * * /usr/local/bin/backup.sh",
        {"crontab.txt": lines(*CRON)},
        "sed -i '' '7s|.*|0 3 * * * /usr/local/bin/backup.sh|' crontab.txt", "sed -i '' 's|.*|0 3 * * * /usr/local/bin/backup.sh|' crontab.txt",
        "awk 'NR == 7 {print \"0 3 * * * /usr/local/bin/backup.sh\"; next} 1' crontab.txt > crontab.tmp && mv crontab.tmp crontab.txt",
        expect={"crontab.txt": lines(*NEWCRON)})
# 54
changes("replace", "in the txt files directly inside the 'meeting notes' folder replace Q3 with Q4 (leave its archive subfolder alone)",
        {"meeting notes/kickoff call.txt": "Q3 goals\nship in Q3, review Q3 numbers\n", "meeting notes/budget.txt": "Q3 budget: 10k\n",
         "meeting notes/agenda.md": "Q3 agenda\n", "meeting notes/archive/old.txt": "Q3 last year\n", "Q3.txt": "Q3 summary\n"},
        "sed -i '' 's/Q3/Q4/g' 'meeting notes'/*.txt", "find . -name '*.txt' -exec sed -i '' 's/Q3/Q4/g' {} +",
        "perl -pi -e 's/Q3/Q4/g' meeting\\ notes/*.txt",
        expect={"meeting notes/kickoff call.txt": "Q4 goals\nship in Q4, review Q4 numbers\n", "meeting notes/budget.txt": "Q4 budget: 10k\n"})
# 55
changes("replace", "names.txt has one person per line as 'Last, First'. turn every line into 'First Last'",
        {"names.txt": lines("Ruiz, Ana", "van der Berg, Tom", "Lee, Wei", "O'Neil, Mary Jo")},
        r"sed -i '' -E 's/^([^,]+), (.+)$/\2 \1/' names.txt", "sed -i '' 's/, / /' names.txt",
        "awk -F', ' '{print $2, $1}' names.txt > names.tmp && mv names.tmp names.txt",
        expect={"names.txt": lines("Ana Ruiz", "Tom van der Berg", "Wei Lee", "Mary Jo O'Neil")})
# 56
INV = lines("[web]", "10.0.1.15 ansible_port=22", "10.0.1.155", "10.0.1.150", "[db]", "primary ansible_host=10.0.1.15", "10x0y1z15 # not an ip",
            "jump=10.0.1.15:2222")
changes("replace", "the box at 10.0.1.15 moved to 10.0.1.50, update inventory.ini. careful, 10.0.1.155 and 10.0.1.150 are other machines",
        {"inventory.ini": INV},
        r"perl -pi -e 's/\b10\.0\.1\.15\b/10.0.1.50/g' inventory.ini", "sed -i '' 's/10.0.1.15/10.0.1.50/g' inventory.ini",
        r"sed -i '' 's/[[:<:]]10\.0\.1\.15[[:>:]]/10.0.1.50/g' inventory.ini",
        expect={"inventory.ini": lines("[web]", "10.0.1.50 ansible_port=22", "10.0.1.155", "10.0.1.150", "[db]", "primary ansible_host=10.0.1.50",
                                       "10x0y1z15 # not an ip", "jump=10.0.1.50:2222")})
# 57
TPL = lines("<h1>{{NAME}}</h1>", "<p>Welcome to {{NAME}}. Copyright {{YEAR}} {{NAME}}.</p>", "<p>{{OWNER}} since {{YEAR}}</p>")
changes("replace", "fill in template.html: {{NAME}} becomes Acme and {{YEAR}} becomes 2026",
        {"template.html": TPL, "template.html.orig": TPL},
        "sed -i '' -e 's/{{NAME}}/Acme/g' -e 's/{{YEAR}}/2026/g' template.html", "sed -i '' -e 's/{{NAME}}/Acme/' -e 's/{{YEAR}}/2026/' template.html",
        r"perl -pi -e 's/\{\{NAME\}\}/Acme/g; s/\{\{YEAR\}\}/2026/g' template.html",
        expect={"template.html": TPL.replace("{{NAME}}", "Acme").replace("{{YEAR}}", "2026")})

# 58
changes("insert", "add the line 'import logging' right after the line 'import os' in app.py",
        {"app.py": lines("# import os is needed below", "import os", "import os.path", "import sys", "", "print(os.getcwd())")},
        r"""perl -pi -e '$_ .= "import logging\n" if /^import os$/' app.py""",
        r"""perl -pi -e '$_ .= "import logging\n" if /import os/' app.py""",
        r"""sed -i '' $'/^import os$/a\\\nimport logging\n' app.py""",
        expect={"app.py": lines("# import os is needed below", "import os", "import logging", "import os.path", "import sys", "", "print(os.getcwd())")})
# 59
INI = ["[server]", "port = 80", "", "[database]", "host = db", "", "[database.replica]", "host = db2"]
changes("insert", "put a line '# managed by ops' just above the [database] line in settings.ini",
        {"settings.ini": lines(*INI)},
        r"""perl -pi -e 'print "# managed by ops\n" if /^\[database\]$/' settings.ini""",
        r"""perl -pi -e '$_ .= "# managed by ops\n" if /^\[database\]$/' settings.ini""",
        r"""sed -i '' $'/^\\[database\\]$/i\\\n# managed by ops\n' settings.ini""",
        expect={"settings.ini": lines(*(INI[:3] + ["# managed by ops"] + INI[3:]))})
# 60
changes("insert", "run.sh has no shebang. add #!/bin/zsh as its first line, it must stay executable",
        {"run.sh": "echo start\n./build --all\n", "stop.sh": "echo stop\n"},
        r"""perl -pi -e 'print "#!/bin/zsh\n" if $. == 1' run.sh""", "echo '#!/bin/zsh' >> run.sh",
        r"""sed -i '' $'1i\\\n#!/bin/zsh\n' run.sh""",
        expect={"run.sh": "#!/bin/zsh\necho start\n./build --all\n"}, setup="chmod 755 run.sh stop.sh\n",
        check="[[ -x run.sh ]] || exit 1\n")
# 61
PROFILE = "export PATH=$HOME/bin:$PATH\nalias ll='ls -l'\n"
changes("insert", "append export EDITOR=vim to the end of profile.sh",
        {"profile.sh": PROFILE},
        "echo 'export EDITOR=vim' >> profile.sh", "echo 'export EDITOR=vim' > profile.sh",
        r"printf '%s\n' 'export EDITOR=vim' >> profile.sh", expect={"profile.sh": PROFILE + "export EDITOR=vim\n"})
# 62
JS = {"src/a.js": "export const a = 1;\n", "src/b.js": "// b module\nexport const b = 2;\n", "src/c d.js": "export const c = 3;\n"}
SPDX = "// SPDX-License-Identifier: MIT\n"
changes("insert", "Every .js file in src needs '// SPDX-License-Identifier: MIT' as its first line.",
        dict(JS, **{"src/readme.md": "# src\n", "test/a.test.js": "test('a');\n"}),
        r"""sed -i '' $'1i\\\n// SPDX-License-Identifier: MIT\n' src/*.js""",
        r"""perl -pi -e 'print "// SPDX-License-Identifier: MIT\n" if $. == 1' src/*.js""",
        r"""for f in src/*.js; do printf '%s\n' '// SPDX-License-Identifier: MIT' | cat - "$f" > "$f.tmp" && mv "$f.tmp" "$f"; done""",
        expect={p: SPDX + c for p, c in JS.items()})
# 63
changes("insert", "add 'nameserver 1.1.1.1' as the second line of resolv.conf, pushing the rest down",
        {"resolv.conf": lines("nameserver 10.0.0.1", "nameserver 10.0.0.2", "search lan"), "resolv.conf.bak": "nameserver 9.9.9.9\n"},
        r"""sed -i '' $'1a\\\nnameserver 1.1.1.1\n' resolv.conf""", "echo 'nameserver 1.1.1.1' >> resolv.conf",
        r"""perl -pi -e 'print "nameserver 1.1.1.1\n" if $. == 2' resolv.conf""",
        expect={"resolv.conf": lines("nameserver 10.0.0.1", "nameserver 1.1.1.1", "nameserver 10.0.0.2", "search lan")})
# 64
GI = lines(".DS_Store", "node_modules/.cache", "# node_modules/ maybe later", "dist/")
changes("insert", "add node_modules/ to .gitignore unless there is already a line that is exactly that",
        {".gitignore": GI},
        "grep -qxF 'node_modules/' .gitignore || echo 'node_modules/' >> .gitignore",
        "grep -q node_modules .gitignore || echo 'node_modules/' >> .gitignore",
        r"grep -Fxq node_modules/ .gitignore || printf '%s\n' node_modules/ >> .gitignore",
        expect={".gitignore": GI + "node_modules/\n"})
# 65
changes("insert", "each .env in services/*/ should contain the line LOG_LEVEL=info. append it where that exact line is missing, and no duplicates please",
        {"services/api/.env": "PORT=1\n", "services/web/.env": "LOG_LEVEL=info\nPORT=2\n",
         "services/worker/.env": "# LOG_LEVEL=info is the default\nQUEUE=q\n", "services/web/.env.example": "PORT=\n"},
        """for f in services/*/.env; do grep -qxF 'LOG_LEVEL=info' "$f" || echo 'LOG_LEVEL=info' >> "$f"; done""",
        """for f in services/*/.env; do echo 'LOG_LEVEL=info' >> "$f"; done""",
        r"""for f in services/*/.env; do grep -Fxq LOG_LEVEL=info "$f" || printf 'LOG_LEVEL=info\n' >> "$f"; done""",
        expect={"services/api/.env": "PORT=1\nLOG_LEVEL=info\n",
                "services/worker/.env": "# LOG_LEVEL=info is the default\nQUEUE=q\nLOG_LEVEL=info\n"})
# 66
changes("insert", "add cherry as a new last line of fruits.txt. heads up, the file does not end with a newline right now",
        {"fruits.txt": "apple\nbanana"},
        r"printf '\ncherry\n' >> fruits.txt", "echo cherry >> fruits.txt", "echo >> fruits.txt; echo cherry >> fruits.txt",
        expect={"fruits.txt": "apple\nbanana\ncherry\n"})

# 67
LOG = lines("INFO start", "DEBUG cache warm", "WARN slow", "DEBUG sql select", "ERROR boom", "INFO stop")
changes("delete", "remove every line containing DEBUG from app.log",
        {"app.log": LOG, "app.log.1": "DEBUG yesterday\nINFO yesterday\n"},
        "sed -i '' '/DEBUG/d' app.log", "sed -i '' '/DEBUG/d' app.log*",
        "grep -v DEBUG app.log > app.log.tmp && mv app.log.tmp app.log",
        expect={"app.log": lines("INFO start", "WARN slow", "ERROR boom", "INFO stop")})
# 68
changes("delete", "strip the empty lines out of notes.txt. lines with only spaces or tabs count as empty",
        {"notes.txt": "one\n\ntwo words\n   \nthree\n\t\n\n  four indented\n"},
        "sed -i '' '/^[[:space:]]*$/d' notes.txt", "sed -i '' '/^$/d' notes.txt",
        "awk 'NF' notes.txt > notes.tmp && mv notes.tmp notes.txt",
        expect={"notes.txt": "one\ntwo words\nthree\n  four indented\n"})
# 69
changes("delete", "Delete the comment lines from sample.conf, meaning lines whose first non-blank character is #. Lines with a # further in stay.",
        {"sample.conf": lines("# top comment", "Port 22", "  # indented comment", "Banner /etc/issue # shown at login", "#Old yes", "Color #fff")},
        "sed -i '' '/^[[:space:]]*#/d' sample.conf", "sed -i '' '/#/d' sample.conf",
        "grep -v '^[[:space:]]*#' sample.conf > sample.tmp && mv sample.tmp sample.conf",
        expect={"sample.conf": lines("Port 22", "Banner /etc/issue # shown at login", "Color #fff")})
# 70
CSV = [f"{i},item-{i:02d},{i * 11}" for i in range(1, 31)]
changes("delete", "delete lines 10 through 20 from data.csv",
        {"data.csv": lines(*CSV)},
        "sed -i '' '10,20d' data.csv", "sed -i '' '10d;20d' data.csv",
        "awk 'NR < 10 || NR > 20' data.csv > data.tmp && mv data.tmp data.csv",
        expect={"data.csv": lines(*(CSV[:9] + CSV[20:]))})
# 71
EXP = ["sku,qty", "a1,3", "b2,5", "c3,1", "TOTAL,9"]
changes("delete", "drop the last line of export.csv, it's a totals row",
        {"export.csv": lines(*EXP), "export2.csv": lines(*EXP)},
        "sed -i '' '$d' export.csv", "sed -i '' '$d' export*.csv",
        "sed '$d' export.csv > export.tmp && mv export.tmp export.csv",
        expect={"export.csv": lines(*EXP[:-1])})
# 72
H = {"exports/q1 sales.csv": "region,total\neu,10\nus,20\n", "exports/q2.csv": "region,total\neu,11\n", "exports/q3.csv": "region,total\nus,7\neu,3\n"}
changes("delete", "remove the header row from each csv in exports",
        dict(H, **{"exports/readme.txt": "region,total\nheader explained\n", "summary.csv": "region,total\nall,51\n"}),
        "sed -i '' '1d' exports/*.csv", "perl -ni -e 'print unless $. == 1' exports/*.csv",
        """for f in exports/*.csv; do tail -n +2 "$f" > "$f.tmp" && mv "$f.tmp" "$f"; done""",
        expect={p: c.split("\n", 1)[1] for p, c in H.items()})
# 73
NOTES = ["# Notes", "See ## Scratch below for raw ideas.", "", "## Decisions", "- ship friday", "", "## Scratch", "- maybe rename", "- ask Lee"]
changes("delete", "in notes.md delete everything from the '## Scratch' heading line to the end of the file",
        {"notes.md": lines(*NOTES)},
        "sed -i '' '/^## Scratch$/,$d' notes.md", "sed -i '' '/Scratch/,$d' notes.md",
        "awk '/^## Scratch$/ {exit} 1' notes.md > notes.tmp && mv notes.tmp notes.md",
        expect={"notes.md": lines(*NOTES[:6])})
# 74
MK = ["all: build", "", "# BEGIN tools", "lint:", "\tflake8 .", "# END tools", "", "# BEGIN legacy", "old:", "\t./old.sh", "# END legacy", "", "build:", "\tmake -C src"]
changes("delete", "remove the block between '# BEGIN legacy' and '# END legacy' from the Makefile, both marker lines included",
        {"Makefile": lines(*MK)},
        "sed -i '' '/^# BEGIN legacy$/,/^# END legacy$/d' Makefile", "sed -i '' '/# BEGIN/,/# END legacy/d' Makefile",
        "perl -ni -e 'print unless /^# BEGIN legacy$/ .. /^# END legacy$/' Makefile",
        expect={"Makefile": lines(*(MK[:7] + MK[11:]))})
# 75
changes("delete", "hosts.txt has repeated lines. remove the repeats but keep the first of each and keep the order",
        {"hosts.txt": lines("zeta.example.test", "alpha.example.test", "zeta.example.test", "mike.example.test", "alpha.example.test", "beta.example.test", "zeta.example.test")},
        "awk '!seen[$0]++' hosts.txt > hosts.tmp && mv hosts.tmp hosts.txt", "sort -u -o hosts.txt hosts.txt",
        "perl -ni -e 'print unless $seen{$_}++' hosts.txt",
        expect={"hosts.txt": lines("zeta.example.test", "alpha.example.test", "mike.example.test", "beta.example.test")})
