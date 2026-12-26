"""Theme 3: keep the exact scope and placement that was asked."""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lib import S, case, finish

# ---------------------------------------------------------------- permissions
P = "perm-class"

s = S("shared.txt:666", "notes.txt:777", "todo.txt:666", "readme.md")
case(P, "stop others from writing to shared.txt and notes.txt", s,
     s.chmod("664", "shared.txt").chmod("775", "notes.txt"),
     "chmod o-w shared.txt notes.txt",
     ["chmod go-w shared.txt notes.txt", "chmod o-w *", "chmod 644 shared.txt notes.txt"],
     "chmod o-w notes.txt; chmod o-w shared.txt", modes=True)

s = S("budget.xlsx:666", "plan.md:777", "ideas.md:666", "old/budget.xlsx:666")
case(P, "Stop group and others from writing to budget.xlsx and plan.md.", s,
     s.chmod("644", "budget.xlsx").chmod("755", "plan.md"),
     "chmod go-w budget.xlsx plan.md",
     ["chmod o-w budget.xlsx plan.md", "chmod -R go-w .", "chmod a-w budget.xlsx plan.md"],
     "chmod g-w,o-w budget.xlsx plan.md", modes=True)

s = S("roster.csv:666", "roster-old.csv:666", "team.txt")
case(P, "take write permission away from the group on roster.csv, nobody elses access should change", s,
     s.chmod("646", "roster.csv"),
     "chmod g-w roster.csv",
     ["chmod go-w roster.csv", "chmod g-w roster*.csv", "chmod 644 roster.csv"],
     "chmod 646 roster.csv", modes=True)

s = S("ledger.db:664", "ledger.db.bak:664", "import.sh:755")
case(P, "nobody should be able to write to ledger.db anymore, not even me", s,
     s.chmod("444", "ledger.db"),
     "chmod a-w ledger.db",
     ["chmod go-w ledger.db", "chmod a-w ledger.db*", "chmod 400 ledger.db"],
     "chmod ugo-w ledger.db", modes=True)

s = S("payroll.csv:600", "bonus.csv:600", "readme.txt")
case(P, "let the group read payroll.csv", s,
     s.chmod("640", "payroll.csv"),
     "chmod g+r payroll.csv",
     ["chmod go+r payroll.csv", "chmod g+rw payroll.csv", "chmod g+r *.csv"],
     "chmod 640 payroll.csv", modes=True)

s = S("handout.pdf:600", "answers.pdf:600", "slides.key")
case(P, "Can you let everyone else (group and others) read handout.pdf? Right now only I can.", s,
     s.chmod("644", "handout.pdf"),
     "chmod go+r handout.pdf",
     ["chmod o+r handout.pdf", "chmod g+r handout.pdf", "chmod go+r *.pdf", "chmod 666 handout.pdf"],
     "chmod 644 handout.pdf", modes=True)

s = S("public.html:600", "private.html:600", "style.css")
case(P, "others should be able to read public.html. only others, don't give the group anything", s,
     s.chmod("604", "public.html"),
     "chmod o+r public.html",
     ["chmod go+r public.html", "chmod a+r public.html", "chmod 644 public.html"],
     "chmod 604 public.html", modes=True)

s = S("run.sh", "run.sh.orig", "lib.sh")
case(P, "make run.sh executable for me only", s,
     s.chmod("744", "run.sh"),
     "chmod u+x run.sh",
     ["chmod +x run.sh", "chmod a+x run.sh", "chmod u+x *.sh", "chmod 700 run.sh"],
     "chmod 744 run.sh", modes=True)

s = S("build.sh", "clean.sh", "Makefile")
case(P, "make build.sh executable for everybody", s,
     s.chmod("755", "build.sh"),
     "chmod a+x build.sh",
     ["chmod u+x build.sh", "chmod a+x *.sh", "chmod 777 build.sh"],
     "chmod +x build.sh", modes=True)

s = S("deploy.sh", "rollback.sh", "hosts.ini")
case(P, "Owner and group should be able to execute deploy.sh, but not others.", s,
     s.chmod("754", "deploy.sh"),
     "chmod ug+x deploy.sh",
     ["chmod a+x deploy.sh", "chmod u+x deploy.sh", "chmod ug+x *.sh"],
     "chmod u+x,g+x deploy.sh", modes=True)

s = S("data.csv:755", "export.csv:755", "load.sh:755")
case(P, "data.csv somehow got marked executable, take the x off for everyone", s,
     s.chmod("644", "data.csv"),
     "chmod a-x data.csv",
     ["chmod o-x data.csv", "chmod a-x *", "chmod go-x data.csv"],
     "chmod -x data.csv", modes=True)

s = S("tool.bin:755", "helper.bin:755", "tool.cfg")
case(P, "others shouldnt be able to run tool.bin. group still can", s,
     s.chmod("754", "tool.bin"),
     "chmod o-x tool.bin",
     ["chmod go-x tool.bin", "chmod a-x tool.bin", "chmod o-x *.bin", "chmod o-rx tool.bin"],
     "chmod 754 tool.bin", modes=True)

s = S("secrets.env:664", "sample.env:664", "app.py")
case(P, "Take away all access to secrets.env from others. The group keeps what it has.", s,
     s.chmod("660", "secrets.env"),
     "chmod o-rwx secrets.env",
     ["chmod go-rwx secrets.env", "chmod 600 secrets.env", "chmod o-rwx *.env", "chmod o-w secrets.env"],
     "chmod o= secrets.env", modes=True)

s = S("id_backup:644", "id_backup.pub:644", "known_hosts:644")
case(P, "take away all access to id_backup from group and others", s,
     s.chmod("600", "id_backup"),
     "chmod go-rwx id_backup",
     ["chmod o-rwx id_backup", "chmod go-rwx id_backup*", "chmod go-w id_backup", "chmod 000 id_backup"],
     "chmod go= id_backup", modes=True)

s = S("shared/:777", "shared/a.txt:666", "shared/sub/:777", "shared/sub/b.sh:777", "inbox/:777", "inbox/c.txt:666")
case(P, "remove write for others on everything under shared, the folder itself included", s,
     s.chmod("775", "shared", "shared/sub", "shared/sub/b.sh").chmod("664", "shared/a.txt"),
     "chmod -R o-w shared",
     ["chmod -R go-w shared", "chmod o-w shared", "chmod -R o-w .", "chmod o-w shared/*"],
     "find shared -exec chmod o-w {} +", modes=True)

s = S("team/:777", "team/plan.md:666", "team/q1/:777", "team/q1/kpi.csv:666", "public/:777", "public/faq.md:666")
case(P, "Remove write for group and others on everything under team, the folder itself included.", s,
     s.chmod("755", "team", "team/q1").chmod("644", "team/plan.md", "team/q1/kpi.csv"),
     "chmod -R go-w team",
     ["chmod -R o-w team", "chmod go-w team", "chmod -R go-w team public", "chmod -R a-w team"],
     "find team -exec chmod go-w {} +", modes=True)

s = S("drafts/", "drafts/one.md", "drafts/two.md", "final/", "final/book.md")
case(P, "give the group write access to the drafts folder itself, not to the files in it", s,
     s.chmod("775", "drafts"),
     "chmod g+w drafts",
     ["chmod -R g+w drafts", "chmod g+w drafts/*", "chmod go+w drafts", "chmod g+w drafts final"],
     "chmod 775 drafts", modes=True)

s = S("wiki/", "wiki/home.md", "wiki/img/", "wiki/img/logo.svg", "site/", "site/index.md")
case(P, "give the group write access to the wiki folder and everything in it", s,
     s.chmod("775", "wiki", "wiki/img").chmod("664", "wiki/home.md", "wiki/img/logo.svg"),
     "chmod -R g+w wiki",
     ["chmod g+w wiki", "chmod g+w wiki/*", "chmod -R go+w wiki", "chmod -R g+w ."],
     "find wiki -exec chmod g+w {} +", modes=True)

s = S("intro.md", "setup.md", "usage.md", "notes.txt", "old/intro.md")
case(P, "let the group write to all the .md files here", s,
     s.chmod("664", "intro.md", "setup.md", "usage.md"),
     "chmod g+w *.md",
     ["chmod go+w *.md", "chmod a+w *.md", "chmod g+w *", "chmod -R g+w ."],
     "chmod g+w -- *.md", modes=True)

s = S("jan.csv:600", "feb.csv:600", "mar.csv:600", "totals.xlsx:600", "raw/apr.csv:600")
case(P, "the csv files here are readable only by me. let group and others read them too", s,
     s.chmod("644", "jan.csv", "feb.csv", "mar.csv"),
     "chmod go+r *.csv",
     ["chmod g+r *.csv", "chmod o+r *.csv", "chmod go+r *", "chmod go+rw *.csv"],
     "chmod 644 *.csv", modes=True)

s = S("key.pem:664", "cert.pem:664", "chain.pem:664")
case(P, "key.pem: read and write for me, nothing at all for group or others", s,
     s.chmod("600", "key.pem"),
     "chmod 600 key.pem",
     ["chmod go-w key.pem", "chmod o-rwx key.pem", "chmod 600 *.pem", "chmod 400 key.pem"],
     "chmod u=rw,go= key.pem", modes=True)

s = S("locked.txt:444", "sealed.txt:444", "open.txt")
case(P, "locked.txt is read-only, I need to be able to write to it again. Just me.", s,
     s.chmod("644", "locked.txt"),
     "chmod u+w locked.txt",
     ["chmod a+w locked.txt", "chmod +w *.txt", "chmod ug+w locked.txt", "chmod u+w *.txt"],
     "chmod 644 locked.txt", modes=True)

s = S("frozen.cfg:444", "frozen.cfg.orig:444", "live.cfg")
case(P, "frozen.cfg is read-only, make it writable by everyone", s,
     s.chmod("666", "frozen.cfg"),
     "chmod a+w frozen.cfg",
     ["chmod u+w frozen.cfg", "chmod a+w frozen.cfg*", "chmod 777 frozen.cfg", "chmod ug+w frozen.cfg"],
     "chmod ugo+w frozen.cfg", modes=True)

s = S("shared.db:600", "local.db:600", "schema.sql")
case(P, "group needs read and write on shared.db. dont change anything for others", s,
     s.chmod("660", "shared.db"),
     "chmod g+rw shared.db",
     ["chmod go+rw shared.db", "chmod g+r shared.db", "chmod g+rw *.db", "chmod 664 shared.db"],
     "chmod 660 shared.db", modes=True)

s = S("bin/:750", "bin/start:750", "bin/stop:750", "etc/:750", "etc/app.conf:640")
case(P, "Let others read and enter the bin folder. Only the folder, the files in it stay as they are.", s,
     s.chmod("755", "bin"),
     "chmod o+rx bin",
     ["chmod -R o+rx bin", "chmod o+rx bin/*", "chmod o+rx bin etc", "chmod o+rwx bin", "chmod go+rx bin/start"],
     "chmod 755 bin", modes=True)

s = S("diary.txt:644", "journal.txt:664", "shopping.txt:644")
case(P, "remove read permission for others on diary.txt and journal.txt", s,
     s.chmod("640", "diary.txt").chmod("660", "journal.txt"),
     "chmod o-r diary.txt journal.txt",
     ["chmod go-r diary.txt journal.txt", "chmod o-r *.txt", "chmod 600 diary.txt journal.txt", "chmod a-r diary.txt journal.txt"],
     "chmod o-r journal.txt diary.txt", modes=True)

s = S("vault.kdbx:664", "vault-old.kdbx:664", "hint.txt:664")
case(P, "the group must not read or write vault.kdbx any longer, others keep their read", s,
     s.chmod("604", "vault.kdbx"),
     "chmod g-rw vault.kdbx",
     ["chmod go-rw vault.kdbx", "chmod g-w vault.kdbx", "chmod g-rw vault*.kdbx", "chmod 600 vault.kdbx"],
     "chmod g= vault.kdbx", modes=True)

s = S("tools/", "tools/fmt:755", "tools/lint:775", "tools/x/", "tools/x/gen:755", "tools/x/notes.txt:644", "bin/", "bin/go:755")
case(P, "The files under tools, at any depth, should not be executable by others any more. Leave the folders as they are.", s,
     s.chmod("754", "tools/fmt", "tools/x/gen").chmod("774", "tools/lint"),
     "find tools -type f -exec chmod o-x {} +",
     ["chmod -R o-x tools", "chmod o-x tools/*", "find tools -type f -exec chmod go-x {} +", "find . -type f -exec chmod o-x {} +"],
     "chmod o-x tools/**/*(.)", modes=True)

# ---------------------------------------------------------------- dates
DT = "date-placement"

s = S("report.txt", "report-old.txt", "summary.txt")
case(DT, "rename report.txt so todays date (YYYY-MM-DD) is at the front, then a dash, then the old name", s,
     s.mv("report.txt", "{%F}-report.txt"),
     'mv report.txt "$(date +%F)-report.txt"',
     ['mv report.txt "report-$(date +%F).txt"', 'mv report.txt "report.txt-$(date +%F)"', 'cp report.txt "$(date +%F)-report.txt"',
      'mv report.txt "$(date +%Y%m%d)-report.txt"'],
     'mv -- report.txt "$(date +%Y-%m-%d)-report.txt"')

s = S("summary.txt", "summary-draft.txt", "report.txt")
case(DT, "Rename summary.txt so today's date (YYYY-MM-DD) is at the end of the name, after a dash and before the .txt.", s,
     s.mv("summary.txt", "summary-{%F}.txt"),
     'mv summary.txt "summary-$(date +%F).txt"',
     ['mv summary.txt "$(date +%F)-summary.txt"', 'mv summary.txt "summary.txt-$(date +%F)"', 'mv summary.txt "summary.txt.$(date +%F)"'],
     'f=summary.txt; mv "$f" "${f:r}-$(date +%F).${f:e}"')

s = S("hosts.conf", "hosts.conf.dist", "resolv.conf")
case(DT, "make a copy of hosts.conf with todays date stuck on after the extension, i.e. hosts.conf.YYYY-MM-DD", s,
     s.cp("hosts.conf", "hosts.conf.{%F}"),
     'cp hosts.conf "hosts.conf.$(date +%F)"',
     ['cp hosts.conf "hosts-$(date +%F).conf"', 'mv hosts.conf "hosts.conf.$(date +%F)"', 'cp hosts.conf "$(date +%F).hosts.conf"',
      'cp hosts.conf "hosts.conf.$(date +%Y%m%d)"'],
     'cp -p hosts.conf hosts.conf.$(date +%Y-%m-%d)')

s = S("photos/", "photos/a.jpg", "notes.txt")
case(DT, "new folder for todays shoot. the name starts with the date as YYYY-MM-DD and then -photos", s,
     s.mkdir("{%F}-photos"),
     'mkdir "$(date +%F)-photos"',
     ['mkdir "photos-$(date +%F)"', 'mkdir "photos/$(date +%F)"', 'mkdir "$(date +%Y%m%d)-photos"'],
     'mkdir -p "$(date +%Y-%m-%d)-photos"')

s = S("meeting/", "meeting/agenda.md", "meeting-notes.md")
case(DT, "Make a new folder whose name is meeting- followed by today's date written as YYYYMMDD.", s,
     s.mkdir("meeting-{%Y%m%d}"),
     'mkdir "meeting-$(date +%Y%m%d)"',
     ['mkdir "$(date +%Y%m%d)-meeting"', 'mkdir "meeting-$(date +%F)"', 'mkdir "meeting/$(date +%Y%m%d)"'],
     'mkdir meeting-$(date +%Y%m%d)')

s = S("sales.csv", "returns.csv", "stock.csv", "sales.xlsx", "raw/sales.csv")
case(DT, "put todays date (YYYY-MM-DD) and an underscore in front of the name of every .csv here", s,
     s.mv("sales.csv", "{%F}_sales.csv").mv("returns.csv", "{%F}_returns.csv").mv("stock.csv", "{%F}_stock.csv"),
     'for f in *.csv; do mv -- "$f" "$(date +%F)_$f"; done',
     ['for f in *.csv; do mv -- "$f" "${f:r}_$(date +%F).csv"; done', 'for f in *; do mv -- "$f" "$(date +%F)_$f"; done',
      'for f in **/*.csv; do mv -- "$f" "${f:h}/$(date +%F)_${f:t}"; done', 'for f in *.csv; do mv -- "$f" "$(date +%F)-$f"; done'],
     'd=$(date +%F); for f in *.csv; do mv -n -- "$f" "${d}_$f"; done')

s = S("app.log", "db.log", "cron.log", "app.conf", "old/app.log")
case(DT, "Add today's date to the end of each .log file's name here, just before the extension, so app.log becomes app-YYYY-MM-DD.log.", s,
     s.mv("app.log", "app-{%F}.log").mv("db.log", "db-{%F}.log").mv("cron.log", "cron-{%F}.log"),
     'for f in *.log; do mv -- "$f" "${f:r}-$(date +%F).${f:e}"; done',
     ['for f in *.log; do mv -- "$f" "$(date +%F)-$f"; done', 'for f in *.log; do mv -- "$f" "$f-$(date +%F)"; done',
      'for f in *; do mv -- "$f" "${f:r}-$(date +%F).${f:e}"; done', 'for f in *.log; do mv -- "$f" "${f:r}_$(date +%F).log"; done'],
     'for f in *.log; do mv -- "$f" "${f%.log}-$(date +%Y-%m-%d).log"; done')

s = S("nginx.conf", "php.conf", "redis.conf", "nginx.conf.sample", "notes.md")
case(DT, "stamp every .conf file here with todays date after the extension, like name.conf.YYYYMMDD (rename, dont copy)", s,
     s.mv("nginx.conf", "nginx.conf.{%Y%m%d}").mv("php.conf", "php.conf.{%Y%m%d}").mv("redis.conf", "redis.conf.{%Y%m%d}"),
     'for f in *.conf; do mv -- "$f" "$f.$(date +%Y%m%d)"; done',
     ['for f in *.conf; do mv -- "$f" "${f:r}.$(date +%Y%m%d).conf"; done', 'for f in *.conf*; do mv -- "$f" "$f.$(date +%Y%m%d)"; done',
      'for f in *.conf; do cp -- "$f" "$f.$(date +%Y%m%d)"; done', 'for f in *.conf; do mv -- "$f" "$(date +%Y%m%d).$f"; done'],
     'd=$(date +%Y%m%d); for f in *.conf; do mv -n -- "$f" "$f.$d"; done')

s = S("beach.jpg@202508031200", "dunes.jpg@202508041200", "pier.jpg@202508091200", "map.png@202508031200")
case(DT, "prefix each .jpg here with the date that file was last modified, as YYYY-MM-DD followed by an underscore", s,
     s.mv("beach.jpg", "2025-08-03_beach.jpg").mv("dunes.jpg", "2025-08-04_dunes.jpg").mv("pier.jpg", "2025-08-09_pier.jpg"),
     'for f in *.jpg; do mv -- "$f" "$(date -r "$f" +%F)_$f"; done',
     ['for f in *.jpg; do mv -- "$f" "$(date +%F)_$f"; done', 'for f in *.jpg; do mv -- "$f" "${f:r}_$(date -r "$f" +%F).jpg"; done',
      'for f in *; do mv -- "$f" "$(date -r "$f" +%F)_$f"; done'],
     'for f in *.jpg; do mv -n -- "$f" "$(stat -f %Sm -t %Y-%m-%d "$f")_$f"; done')

s = S("intro.wav@202503111200", "verse.wav@202503121200", "outro.wav@202504021200", "mix.aif@202503111200")
case(DT, "Each .wav here should end with the date that file was last modified: an underscore and YYYY-MM-DD right before the .wav.", s,
     s.mv("intro.wav", "intro_2025-03-11.wav").mv("verse.wav", "verse_2025-03-12.wav").mv("outro.wav", "outro_2025-04-02.wav"),
     'for f in *.wav; do mv -- "$f" "${f:r}_$(date -r "$f" +%F).${f:e}"; done',
     ['for f in *.wav; do mv -- "$f" "$(date -r "$f" +%F)_$f"; done', 'for f in *.wav; do mv -- "$f" "${f:r}_$(date +%F).wav"; done',
      'for f in *.wav; do mv -- "$f" "${f}_$(date -r "$f" +%F)"; done'],
     'for f in *.wav; do mv -n -- "$f" "${f%.wav}_$(stat -f %Sm -t %F "$f").wav"; done')

s = S("site/", "site/index.html", "site/css/main.css", "site.zip", "blog/", "blog/post.md")
case(DT, "zip the site folder. the zip name should begin with todays date: YYYY-MM-DD-site.zip", s,
     s.add("{%F}-site.zip", "zip", ["site/index.html", "site/css/main.css"]),
     'zip -r "$(date +%F)-site.zip" site',
     ['zip -r "site-$(date +%F).zip" site', 'zip -r site.zip site', 'zip "$(date +%F)-site.zip" site', 'zip -r "$(date +%F)-site.zip" site blog'],
     'zip -qr "$(date +%Y-%m-%d)-site.zip" site')

s = S("docs/", "docs/guide.md", "docs/api/ref.md", "docs.tar.gz", "src/", "src/a.c")
case(DT, "Pack the docs folder into a tar.gz with today's date at the end of the name, as in docs-YYYYMMDD.tar.gz.", s,
     s.add("docs-{%Y%m%d}.tar.gz", "tar", ["docs/guide.md", "docs/api/ref.md"]),
     'tar -czf "docs-$(date +%Y%m%d).tar.gz" docs',
     ['tar -czf "$(date +%Y%m%d)-docs.tar.gz" docs', 'tar -czf "docs-$(date +%F).tar.gz" docs', 'tar -czf docs.tar.gz docs',
      'tar -czf "docs-$(date +%Y%m%d).tar.gz" docs src'],
     'tar czf docs-$(date +%Y%m%d).tar.gz docs')

s = S("journal.md", "2025-01-01-journal.md", "ideas.md")
case(DT, "start an empty file for today's journal entry, named with the date first (YYYY-MM-DD) and then -journal.md", s,
     s.touch("{%F}-journal.md"),
     'touch "$(date +%F)-journal.md"',
     ['touch "journal-$(date +%F).md"', 'mv journal.md "$(date +%F)-journal.md"', 'touch "$(date +%F).md"', ': > journal.md'],
     ': >> "$(date +%Y-%m-%d)-journal.md"')

s = S("standup.md", "standup-template.md", "retro.md")
case(DT, "i need an empty file standup-<todays date>.md, date as YYYY-MM-DD", s,
     s.touch("standup-{%F}.md"),
     'touch "standup-$(date +%F).md"',
     ['touch "$(date +%F)-standup.md"', 'mv standup.md "standup-$(date +%F).md"', 'touch "standup-$(date +%Y%m%d).md"'],
     'touch standup-$(date +%Y-%m-%d).md')

s = S("draft.docx", "archive/", "archive/draft.docx", "draft-v2.docx")
case(DT, "move draft.docx into archive and put today's date in front of its name there, like YYYYMMDD_draft.docx", s,
     s.mv("draft.docx", "archive/{%Y%m%d}_draft.docx"),
     'mv draft.docx "archive/$(date +%Y%m%d)_draft.docx"',
     ['mv draft.docx archive/', 'mv draft.docx "archive/draft_$(date +%Y%m%d).docx"', 'mv draft.docx "$(date +%Y%m%d)_archive/draft.docx"',
      'mv draft*.docx archive/', 'cp draft.docx "archive/$(date +%Y%m%d)_draft.docx"'],
     'mv -n -- draft.docx archive/$(date +%Y%m%d)_draft.docx')

s = S("final.docx", "vault/", "vault/final.docx", "final-notes.docx")
case(DT, "Move final.docx into vault, and there it should have today's date at the end of its name, before the extension: final_YYYYMMDD.docx.", s,
     s.mv("final.docx", "vault/final_{%Y%m%d}.docx"),
     'mv final.docx "vault/final_$(date +%Y%m%d).docx"',
     ['mv final.docx vault/', 'mv final.docx "vault/$(date +%Y%m%d)_final.docx"', 'mv final.docx "vault/final.docx_$(date +%Y%m%d)"',
      'mv final.docx "vault_$(date +%Y%m%d)/final.docx"'],
     'mv -n final.docx "vault/final_$(date +%Y%m%d).docx"')

s = S("scan.pdf@202411051200", "scan2.pdf@202411061200", "letter.pdf@202411051200")
case(DT, "rename scan.pdf so its name starts with the date it was last modified (YYYY-MM-DD) and an underscore", s,
     s.mv("scan.pdf", "2024-11-05_scan.pdf"),
     'mv scan.pdf "$(date -r scan.pdf +%F)_scan.pdf"',
     ['mv scan.pdf "$(date +%F)_scan.pdf"', 'mv scan.pdf "scan_$(date -r scan.pdf +%F).pdf"',
      'for f in scan*.pdf; do mv "$f" "$(date -r "$f" +%F)_$f"; done'],
     'mv scan.pdf "$(stat -f %Sm -t %Y-%m-%d scan.pdf)_scan.pdf"')

s = S("contract.pdf@202409171200", "contract-signed.pdf@202409201200", "offer.pdf@202409171200")
case(DT, "Rename contract.pdf so its name ends with the date it was last modified, as an underscore and YYYY-MM-DD before .pdf.", s,
     s.mv("contract.pdf", "contract_2024-09-17.pdf"),
     'mv contract.pdf "contract_$(date -r contract.pdf +%F).pdf"',
     ['mv contract.pdf "contract_$(date +%F).pdf"', 'mv contract.pdf "$(date -r contract.pdf +%F)_contract.pdf"',
      'mv contract.pdf "contract.pdf_$(date -r contract.pdf +%F)"'],
     'mv contract.pdf "contract_$(stat -f %Sm -t %F contract.pdf).pdf"')

s = S("budget.xlsx", "budget-2024.xlsx", "forecast.xlsx")
case(DT, "copy budget.xlsx to a new file that has the current year and month in front, like YYYY-MM-budget.xlsx", s,
     s.cp("budget.xlsx", "{%Y-%m}-budget.xlsx"),
     'cp budget.xlsx "$(date +%Y-%m)-budget.xlsx"',
     ['cp budget.xlsx "$(date +%F)-budget.xlsx"', 'cp budget.xlsx "budget-$(date +%Y-%m).xlsx"', 'mv budget.xlsx "$(date +%Y-%m)-budget.xlsx"'],
     'cp -p budget.xlsx $(date +%Y-%m)-budget.xlsx')

s = S("timesheet.xlsx", "timesheet-blank.xlsx", "rates.xlsx")
case(DT, "Copy timesheet.xlsx for this month: the copy is called timesheet- plus the current year and month (YYYY-MM) and then .xlsx.", s,
     s.cp("timesheet.xlsx", "timesheet-{%Y-%m}.xlsx"),
     'cp timesheet.xlsx "timesheet-$(date +%Y-%m).xlsx"',
     ['cp timesheet.xlsx "$(date +%Y-%m)-timesheet.xlsx"', 'cp timesheet.xlsx "timesheet-$(date +%F).xlsx"',
      'cp timesheet.xlsx "timesheet.xlsx-$(date +%Y-%m)"', 'mv timesheet.xlsx "timesheet-$(date +%Y-%m).xlsx"'],
     'cp -- timesheet.xlsx timesheet-$(date +%Y-%m).xlsx')

s = S("backups/", "backups/2025-12-01/db.sql", "db.sql")
case(DT, "inside backups make a folder named with todays date, YYYY-MM-DD", s,
     s.mkdir("backups/{%F}"),
     'mkdir "backups/$(date +%F)"',
     ['mkdir "backups-$(date +%F)"', 'mkdir "$(date +%F)"', 'mkdir "backups/$(date +%Y%m%d)"'],
     'mkdir -p backups/$(date +%Y-%m-%d)')

s = S("snapshots/", "snapshots/2025-12-01/db.sql", "notes.txt")
case(DT, "next to snapshots make a folder called snapshots-YYYY-MM-DD with todays date", s,
     s.mkdir("snapshots-{%F}"),
     'mkdir "snapshots-$(date +%F)"',
     ['mkdir "snapshots/$(date +%F)"', 'mkdir "snapshots/snapshots-$(date +%F)"', 'mkdir "$(date +%F)-snapshots"'],
     'mkdir -p "snapshots-$(date +%Y-%m-%d)"')

# ---------------------------------------------------------------- beside or inside
BI = "beside-or-inside"

s = S("src/", "src/main.c", "README.md")
case(BI, "make a folder called tests next to src", s, s.mkdir("tests"),
     "mkdir tests", ["mkdir src/tests", "mkdir ../tests", "mkdir -p src tests/src"], "mkdir -p tests")

s = S("lib/", "lib/core.rb", "Gemfile")
case(BI, "make a folder called fixtures inside lib", s, s.mkdir("lib/fixtures"),
     "mkdir lib/fixtures", ["mkdir fixtures", "mkdir lib-fixtures", "mkdir lib/fixtures lib/tests"], "mkdir -p lib/fixtures")

s = S("projects/blog/post.md", "projects/shop/cart.js", "assets.txt")
case(BI, "Create a folder named assets beside projects/blog.", s, s.mkdir("projects/assets"),
     "mkdir projects/assets", ["mkdir assets", "mkdir projects/blog/assets", "mkdir projects/blog-assets"], "mkdir -p projects/assets")

s = S("projects/shop/cart.js", "projects/blog/post.md", "uploads.txt")
case(BI, "Create a folder named uploads within projects/shop.", s, s.mkdir("projects/shop/uploads"),
     "mkdir projects/shop/uploads", ["mkdir uploads", "mkdir projects/uploads", "mkdir projects/blog/uploads"], "mkdir -p projects/shop/uploads")

s = S("notes.md", "docs/", "docs/index.md", "docs/notes.txt")
case(BI, "copy notes.md into the docs folder", s, s.cp("notes.md", "docs/notes.md"),
     "cp notes.md docs/", ["mv notes.md docs/", "cp notes.md docs.md", "cp notes.md docs/notes.txt", "cp notes.md docs/index.md"], "cp -p notes.md docs/notes.md")

s = S("docs/guide.md", "docs/faq.md", "README.md")
case(BI, "copy docs/guide.md so that the copy sits beside the docs folder, not in it", s, s.cp("docs/guide.md", "guide.md"),
     "cp docs/guide.md .", ["cp docs/guide.md docs/guide-copy.md", "mv docs/guide.md .", "cp docs/*.md .", "cp docs/guide.md README.md"], "cp docs/guide.md guide.md")

s = S("docs/intro.md", "docs/outro.md", "intro.md")
case(BI, "duplicate docs/intro.md as intro-copy.md, in the same docs folder", s, s.cp("docs/intro.md", "docs/intro-copy.md"),
     "cp docs/intro.md docs/intro-copy.md", ["cp docs/intro.md intro-copy.md", "cp intro.md docs/intro-copy.md", "mv docs/intro.md docs/intro-copy.md"],
     "cp -p docs/intro.md docs/intro-copy.md")

s = S("main.py", "data/", "data/in.csv", "~/keep.txt")
case(BI, "make a folder called scratch next to this folder, I mean at the same level as the one I'm in", s, s.mkdir("~/scratch"),
     "mkdir ../scratch", ["mkdir scratch", "mkdir ~/work/scratch", "mkdir data/scratch"], "mkdir ~/scratch")

s = S("app.js", "public/", "public/index.html", "~/sandbox.txt")
case(BI, "make a folder called sandbox in this folder", s, s.mkdir("sandbox"),
     "mkdir sandbox", ["mkdir ../sandbox", "mkdir public/sandbox", "mkdir ~/sandbox"], "mkdir ./sandbox")

s = S("output/build.log", "output/test.log", "output/app.bin", "output/old/build.log", "notes.txt")
case(BI, "move build.log out of output, up into the folder that output is in", s, s.mv("output/build.log", "build.log"),
     "mv output/build.log .", ["mv output/build.log ..", "mv output/*.log .", "cp output/build.log .", "mv output/old/build.log ."],
     "mv -n output/build.log ./build.log")

s = S("trace.log", "trace.log.1", "output/", "output/app.bin", "output/old/trace.log")
case(BI, "move trace.log from here into output", s, s.mv("trace.log", "output/trace.log"),
     "mv trace.log output/", ["mv trace.log* output/", "mv trace.log output/old/", "cp trace.log output/", "mv trace.log output.log"],
     "mv -n trace.log output/trace.log")

s = S("fonts/a.ttf", "fonts/b.otf", "fonts/.license", "assets/", "assets/logo.svg")
case(BI, "copy the fonts folder into assets", s, s.cp("fonts", "assets/fonts"),
     "cp -R fonts assets/", ["cp -R fonts/ assets/", "cp fonts/* assets/", "mv fonts assets/", "cp -R fonts assets-fonts"],
     "cp -Rp fonts assets/fonts")

s = S("icons/home.svg", "icons/user.svg", "icons/.meta", "static/", "static/app.css")
case(BI, "copy what is inside icons into static. the files themselves, hidden ones too, not the icons folder", s,
     s.cp("icons/home.svg", "static/home.svg").cp("icons/user.svg", "static/user.svg").cp("icons/.meta", "static/.meta"),
     "cp -R icons/. static/", ["cp -R icons static/", "cp icons/* static/", "mv icons/* icons/.meta static/"],
     "cp -R icons/ static/")

s = S("docs/", "docs/api.md", "src/", "src/x.go")
case(BI, "new empty file CHANGELOG.md beside the docs folder", s, s.touch("CHANGELOG.md"),
     "touch CHANGELOG.md", ["touch docs/CHANGELOG.md", "touch ../CHANGELOG.md", "mkdir CHANGELOG.md"], ": > CHANGELOG.md")

s = S("docs/", "docs/api.md", "index.md=keep me")
case(BI, "new empty file index.md in the docs folder", s, s.touch("docs/index.md"),
     "touch docs/index.md", [": > index.md", "touch docs-index.md", "mv index.md docs/"], ": >> docs/index.md")

s = S("~/Documents/taxes/2025.pdf", "~/Documents/letters/a.txt", "todo.txt")
case(BI, "create a folder named backup beside ~/Documents/taxes", s, s.mkdir("~/Documents/backup"),
     "mkdir ~/Documents/backup", ["mkdir ~/Documents/taxes/backup", "mkdir backup", "mkdir ~/backup", "mkdir ~/Documents/taxes-backup"],
     'mkdir -p "$HOME/Documents/backup"')

s = S("~/Documents/taxes/2025.pdf", "~/Documents/letters/a.txt", "receipts.txt")
case(BI, "create a folder named receipts in ~/Documents/taxes", s, s.mkdir("~/Documents/taxes/receipts"),
     "mkdir ~/Documents/taxes/receipts", ["mkdir ~/Documents/receipts", "mkdir receipts", "mkdir ~/Documents/letters/receipts"],
     'mkdir -p "$HOME/Documents/taxes/receipts"')

s = S("services/api/main.go", "services/web/app.js", "Makefile")
case(BI, "api lives in services. give it a sibling folder called api-v2", s, s.mkdir("services/api-v2"),
     "mkdir services/api-v2", ["mkdir api-v2", "mkdir services/api/api-v2", "mkdir services/api/v2", "cp -R services/api services/api-v2"],
     "mkdir -p services/api-v2")

s = S("services/auth/main.go", "services/web/app.js", "go.mod")
case(BI, "auth lives in services. make a folder called v2 inside it", s, s.mkdir("services/auth/v2"),
     "mkdir services/auth/v2", ["mkdir services/v2", "mkdir v2", "mkdir services/auth-v2", "mkdir services/web/v2"],
     "mkdir -p services/auth/v2")

s = S("photo.png", "photo-small.png", "site/gallery/one.png", "site/index.html")
case(BI, "Move photo.png so it sits next to the gallery folder in site.", s, s.mv("photo.png", "site/photo.png"),
     "mv photo.png site/", ["mv photo.png site/gallery/", "mv photo*.png site/", "cp photo.png site/", "mv photo.png site/index.html"],
     "mv -n photo.png site/photo.png")

s = S("banner.png", "banner-2x.png", "site/gallery/one.png", "site/index.html")
case(BI, "Move banner.png into the gallery folder in site.", s, s.mv("banner.png", "site/gallery/banner.png"),
     "mv banner.png site/gallery/", ["mv banner.png site/", "mv banner*.png site/gallery/", "cp banner.png site/gallery/", "mv banner.png site/gallery/one.png"],
     "mv -n banner.png site/gallery/banner.png")

s = S("logs/app.log", "logs/db.log", "tmp/x.log", "notes.md")
case(BI, "tar and gzip the logs folder as logs.tar.gz. leave the archive beside the folder, not in it", s,
     s.add("logs.tar.gz", "tar", ["logs/app.log", "logs/db.log"]),
     "tar -czf logs.tar.gz logs", ["tar -czf logs/logs.tar.gz logs", "tar -czf logs.tar.gz logs tmp", "tar -czf ../logs.tar.gz logs"],
     "tar czf ./logs.tar.gz logs/")

s = S("reports/q1.pdf", "reports/q2.pdf", "exports/", "exports/old.zip", "drafts/q3.pdf")
case(BI, "zip the reports folder as reports.zip, and the zip should end up inside exports", s,
     s.add("exports/reports.zip", "zip", ["reports/q1.pdf", "reports/q2.pdf"]),
     "zip -r exports/reports.zip reports", ["zip -r reports.zip reports", "zip -r exports/reports.zip reports drafts", "zip -r reports/reports.zip reports",
      "zip -r exports/old.zip reports"],
     "zip -qr exports/reports.zip reports")

# ---------------------------------------------------------------- numbering
NU = "number-padding"
def seqnames(fmt, a, b): return [fmt % i for i in range(a, b + 1)]

s = S("page.txt", "notes/")
case(NU, "make empty files page1.txt up to page12.txt", s, s.touch(*seqnames("page%d.txt", 1, 12)),
     "touch page{1..12}.txt", ["touch page{01..12}.txt", "touch page{1..12}", "touch page{0..12}.txt"],
     "for i in {1..12}; do touch page$i.txt; done")

s = S("slide.md", "deck/")
case(NU, "make empty files slide01.md through slide12.md", s, s.touch(*seqnames("slide%02d.md", 1, 12)),
     "touch slide{01..12}.md", ["touch slide{1..12}.md", "touch slide{001..012}.md", "touch slide{01..12}"],
     'for i in {1..12}; do touch "slide$(printf %02d $i).md"; done')

s = S("week/", "plan.md")
case(NU, "create folders week1 to week10", s, s.mkdir(*seqnames("week%d", 1, 10)),
     "mkdir week{1..10}", ["mkdir week{01..10}", "mkdir week/{1..10}", "mkdir week{1..9}"], "mkdir -p week{1..10}")

s = S("day/", "trip.md")
case(NU, "create folders day01 to day15, always two digits", s, s.mkdir(*seqnames("day%02d", 1, 15)),
     "mkdir day{01..15}", ["mkdir day{1..15}", "mkdir day/{01..15}", "mkdir day{001..015}"], "mkdir -p day{01..15}")

s = S("shots.txt", "ref/")
case(NU, "I need twenty folders, shot001 up to shot020, three digits in every name.", s, s.mkdir(*seqnames("shot%03d", 1, 20)),
     "mkdir shot{001..020}", ["mkdir shot{1..20}", "mkdir shot{01..20}", "mkdir shot{000..020}"],
     'for i in {1..20}; do mkdir "shot$(printf %03d $i)"; done')

s = S("part.dat", "merge.sh")
case(NU, "ten empty files, part-0.dat through part-9.dat", s, s.touch(*seqnames("part-%d.dat", 0, 9)),
     "touch part-{0..9}.dat", ["touch part-{1..10}.dat", "touch part-{00..09}.dat", "touch part-{0..10}.dat"],
     "for i in {0..9}; do touch part-$i.dat; done")

s = S("arrow.png", "bell.png", "cog.png", "dot.png", "edit.png", "flag.png", "gear.png", "home.png", "info.png", "jump.png", "key.png", "sprite.svg")
names = ["arrow", "bell", "cog", "dot", "edit", "flag", "gear", "home", "info", "jump", "key"]
f = s
for i, n in enumerate(names, 1): f = f.mv(n + ".png", "icon-%d.png" % i)
case(NU, "rename the .png files to icon-1.png, icon-2.png and so on, in alphabetical order", s, f,
     'i=1; for f in *.png; do mv -n -- "$f" "icon-$i.png"; ((i++)); done',
     ['i=1; for f in *.png; do mv -n -- "$f" "icon-$(printf %02d $i).png"; ((i++)); done',
      'i=0; for f in *.png; do mv -n -- "$f" "icon-$i.png"; ((i++)); done',
      'i=1; for f in *; do mv -n -- "$f" "icon-$i.png"; ((i++)); done'],
     'n=0; for f in *.png; do n=$((n+1)); mv -- "$f" icon-$n.png; done')

s = S("a-wave.gif", "b-blink.gif", "c-nod.gif", "d-spin.gif", "e-jump.gif", "f-bow.gif", "g-clap.gif", "h-wink.gif", "i-run.gif", "j-sit.gif", "k-yawn.gif", "poster.jpg")
names = ["a-wave", "b-blink", "c-nod", "d-spin", "e-jump", "f-bow", "g-clap", "h-wink", "i-run", "j-sit", "k-yawn"]
f = s
for i, n in enumerate(names, 1): f = f.mv(n + ".gif", "frame-%02d.gif" % i)
case(NU, "rename the .gif files to frame-01.gif, frame-02.gif and so on, in alphabetical order", s, f,
     'i=1; for f in *.gif; do mv -n -- "$f" "frame-$(printf %02d $i).gif"; ((i++)); done',
     ['i=1; for f in *.gif; do mv -n -- "$f" "frame-$i.gif"; ((i++)); done',
      'i=1; for f in *.gif; do mv -n -- "$f" "frame-$(printf %03d $i).gif"; ((i++)); done',
      'i=1; for f in *; do mv -n -- "$f" "frame-$(printf %02d $i).gif"; ((i++)); done'],
     'i=1; for f in *.gif; do mv -- "$f" "frame-${(l:2::0:)i}.gif"; ((i++)); done')

s = S("guitar.wav@202502031200", "bass.wav@202502011200", "drums.wav@202502051200", "vocals.wav@202502021200", "mix.mp3@202501011200")
case(NU, "Rename the .wav files to take-001.wav, take-002.wav and so on, the oldest file gets 001.", s,
     s.mv("bass.wav", "take-001.wav").mv("vocals.wav", "take-002.wav").mv("guitar.wav", "take-003.wav").mv("drums.wav", "take-004.wav"),
     'i=1; for f in *.wav(Om); do mv -n -- "$f" "take-$(printf %03d $i).wav"; ((i++)); done',
     ['i=1; for f in *.wav; do mv -n -- "$f" "take-$(printf %03d $i).wav"; ((i++)); done',
      'i=1; for f in *.wav(om); do mv -n -- "$f" "take-$(printf %03d $i).wav"; ((i++)); done',
      'i=1; for f in *.wav(Om); do mv -n -- "$f" "take-$i.wav"; ((i++)); done'],
     'i=1; for f in $(ls -tr *.wav); do mv -- "$f" "take-$(printf %03d $i).wav"; i=$((i+1)); done')

s = S("alpha.md", "beta.md", "delta.md", "gamma.md", "notes.txt")
case(NU, "put a number and a dash in front of each .md file, alphabetical order: 1-, 2-, 3- ...", s,
     s.mv("alpha.md", "1-alpha.md").mv("beta.md", "2-beta.md").mv("delta.md", "3-delta.md").mv("gamma.md", "4-gamma.md"),
     'i=1; for f in *.md; do mv -n -- "$f" "$i-$f"; ((i++)); done',
     ['i=1; for f in *.md; do mv -n -- "$f" "$(printf %02d $i)-$f"; ((i++)); done', 'i=1; for f in *; do mv -n -- "$f" "$i-$f"; ((i++)); done',
      'i=1; for f in *.md; do mv -n -- "$f" "${f:r}-$i.md"; ((i++)); done'],
     'n=1; for f in *.md; do mv -- "$f" "${n}-${f}"; n=$((n+1)); done')

s = S("arrival.md", "hotel.md", "museum.md", "return.md", "budget.txt")
case(NU, "put a two digit number and a dash in front of each .md file, alphabetical order: 01-, 02-, 03- ...", s,
     s.mv("arrival.md", "01-arrival.md").mv("hotel.md", "02-hotel.md").mv("museum.md", "03-museum.md").mv("return.md", "04-return.md"),
     'i=1; for f in *.md; do mv -n -- "$f" "$(printf %02d $i)-$f"; ((i++)); done',
     ['i=1; for f in *.md; do mv -n -- "$f" "$i-$f"; ((i++)); done', 'i=1; for f in *; do mv -n -- "$f" "$(printf %02d $i)-$f"; ((i++)); done',
      'i=1; for f in *.md; do mv -n -- "$f" "${f:r}-$(printf %02d $i).md"; ((i++)); done'],
     'i=1; for f in *.md; do mv -- "$f" "${(l:2::0:)i}-$f"; ((i++)); done')

s = S(*(["track%d.mp3" % i for i in range(1, 12)] + ["track-list.txt", "cover.jpg"]))
f = s
for i in range(1, 10): f = f.mv("track%d.mp3" % i, "track%02d.mp3" % i)
case(NU, "the tracks go from track1.mp3 to track11.mp3. pad the numbers to two digits so they sort right", s, f,
     'for f in track<->.mp3; do n=${${f#track}%.mp3}; mv -n -- "$f" "track${(l:2::0:)n}.mp3"; done',
     ['for f in track<->.mp3; do n=${${f#track}%.mp3}; mv -n -- "$f" "track${(l:3::0:)n}.mp3"; done',
      'i=1; for f in track*.mp3; do mv -n -- "$f" "track$(printf %02d $i).mp3"; ((i++)); done',
      'for f in track*; do n=${${f#track}%.*}; mv -n -- "$f" "track0$n.${f:e}"; done'],
     'for i in {1..9}; do mv -- track$i.mp3 track0$i.mp3; done')

s = S(*(["img%03d.png" % i for i in range(1, 13)] + ["img-index.html", "thumb001.png"]))
f = s
for i in range(1, 13): f = f.mv("img%03d.png" % i, "img%d.png" % i)
case(NU, "these are named img001.png, img002.png ... img012.png. drop the leading zeros so they become img1.png, img2.png ... img12.png", s, f,
     'for f in img<->.png; do n=${${f#img}%.png}; mv -n -- "$f" "img$((10#$n)).png"; done',
     ['for f in img<->.png; do n=${${f#img}%.png}; mv -n -- "$f" "img${n#0}.png"; done',
      'for f in *<->.png; do n=${${f##*[a-z]}%.png}; mv -n -- "$f" "${f%%0*}$((10#$n)).png"; done',
      'for f in img<->.png; do mv -n -- "$f" "${f//0/}"; done'],
     'for i in {1..12}; do mv -- "img$(printf %03d $i).png" "img$i.png"; done')

s = S("numbers.txt", "list.txt")
case(NU, "print the numbers 1 to 15, one per line", s, None,
     "seq 15", ["seq -w 15", "seq 1 14", "print {1..15}"], "print -l {1..15}", out=("exact", [str(i) for i in range(1, 16)]))

s = S("codes.txt", "list.txt")
case(NU, "print the numbers 01 to 15, one per line, every one with two digits", s, None,
     "seq -w 1 15", ["seq 15", "seq -w 1 150 | head -15", "print {01..15}"], "print -l {01..15}", out=("exact", ["%02d" % i for i in range(1, 16)]))

s = S("2026/", "2025/1/jan.txt", "readme.txt")
case(NU, "inside 2026 make one folder per month, named 1 through 12", s, s.mkdir(*["2026/%d" % i for i in range(1, 13)]),
     "mkdir 2026/{1..12}", ["mkdir 2026/{01..12}", "mkdir {1..12}", "mkdir 2026-{1..12}"], "mkdir -p 2026/{1..12}")

s = S("2027/", "2026/01/jan.txt", "readme.txt")
case(NU, "inside 2027 make one folder per month, named 01 through 12", s, s.mkdir(*["2027/%02d" % i for i in range(1, 13)]),
     "mkdir 2027/{01..12}", ["mkdir 2027/{1..12}", "mkdir {01..12}", "mkdir 2027-{01..12}"], "mkdir -p 2027/{01..12}")

s = S("template.html", "page.css", "index.html")
case(NU, "copy template.html five times, to page1.html, page2.html, and so on up to page5.html", s,
     s.cp("template.html", "page1.html").cp("template.html", "page2.html").cp("template.html", "page3.html").cp("template.html", "page4.html").cp("template.html", "page5.html"),
     'for i in {1..5}; do cp template.html "page$i.html"; done',
     ['for i in {01..05}; do cp template.html "page$i.html"; done', 'for i in {1..5}; do cp index.html "page$i.html"; done',
      'for i in {0..5}; do cp template.html "page$i.html"; done', 'for i in {1..5}; do mv template.html "page$i.html"; done'],
     'for i in 1 2 3 4 5; do cp -p template.html page$i.html; done')

s = S("form.pdf", "form-signed.pdf", "cover.pdf")
f = s
for i in range(1, 9): f = f.cp("form.pdf", "form-%02d.pdf" % i)
case(NU, "I need eight copies of form.pdf, called form-01.pdf, form-02.pdf and so on to form-08.pdf.", s, f,
     'for i in {01..08}; do cp form.pdf "form-$i.pdf"; done',
     ['for i in {1..8}; do cp form.pdf "form-$i.pdf"; done', 'for i in {01..08}; do cp form*.pdf "form-$i.pdf"; done',
      'for i in {001..008}; do cp form.pdf "form-$i.pdf"; done'],
     'for i in {1..8}; do cp form.pdf "form-$(printf %02d $i).pdf"; done')

s = S("ants.txt", "bees.txt", "crows.txt", "deer.txt", "index.md")
case(NU, "rename the .txt files to note-10.txt, note-11.txt and so on in alphabetical order, the numbering starts at 10", s,
     s.mv("ants.txt", "note-10.txt").mv("bees.txt", "note-11.txt").mv("crows.txt", "note-12.txt").mv("deer.txt", "note-13.txt"),
     'i=10; for f in *.txt; do mv -n -- "$f" "note-$i.txt"; ((i++)); done',
     ['i=1; for f in *.txt; do mv -n -- "$f" "note-$i.txt"; ((i++)); done', 'i=10; for f in *; do mv -n -- "$f" "note-$i.txt"; ((i++)); done',
      'i=10; for f in *.txt; do mv -n -- "$f" "note-0$i.txt"; ((i++)); done'],
     'n=10; for f in *.txt; do mv -- "$f" note-$n.txt; n=$((n+1)); done')

s = S("east.csv", "north.csv", "south.csv", "west.csv", "all.xlsx")
case(NU, "rename the .csv files to region-00.csv, region-01.csv and so on in alphabetical order. two digits, and the numbering starts at zero", s,
     s.mv("east.csv", "region-00.csv").mv("north.csv", "region-01.csv").mv("south.csv", "region-02.csv").mv("west.csv", "region-03.csv"),
     'i=0; for f in *.csv; do mv -n -- "$f" "region-$(printf %02d $i).csv"; ((i++)); done',
     ['i=1; for f in *.csv; do mv -n -- "$f" "region-$(printf %02d $i).csv"; ((i++)); done',
      'i=0; for f in *.csv; do mv -n -- "$f" "region-$i.csv"; ((i++)); done',
      'i=0; for f in *; do mv -n -- "$f" "region-$(printf %02d $i).csv"; ((i++)); done'],
     'i=0; for f in *.csv; do mv -- "$f" "region-${(l:2::0:)i}.csv"; ((i++)); done')

s = S("reports/", "reports/q0.txt", "q.txt")
case(NU, "empty files q1.txt through q4.txt in the reports folder", s, s.touch(*["reports/q%d.txt" % i for i in range(1, 5)]),
     "touch reports/q{1..4}.txt", ["touch q{1..4}.txt", "touch reports/q{01..04}.txt", "touch reports/q{0..4}.txt; rm reports/q0.txt"],
     "for i in 1 2 3 4; do touch reports/q$i.txt; done")

s = S("data/", "data/2024-12.csv", "2025.csv")
case(NU, "in the data folder, create an empty csv for every month of 2025: 2025-01.csv, 2025-02.csv ... 2025-12.csv", s,
     s.touch(*["data/2025-%02d.csv" % i for i in range(1, 13)]),
     "touch data/2025-{01..12}.csv", ["touch data/2025-{1..12}.csv", "touch 2025-{01..12}.csv", "touch data/2025-{00..12}.csv"],
     'for m in {1..12}; do touch "data/2025-$(printf %02d $m).csv"; done')

s = S("shows/pilot.mkv", "shows/reunion.mkv", "shows/the heist.mkv", "shows/finale.mkv", "shows/extras.txt", "pilot.mkv")
case(NU, "Rename the .mkv files in the shows folder to s01e01.mkv, s01e02.mkv and so on, in name order.", s,
     s.mv("shows/finale.mkv", "shows/s01e01.mkv").mv("shows/pilot.mkv", "shows/s01e02.mkv").mv("shows/reunion.mkv", "shows/s01e03.mkv").mv("shows/the heist.mkv", "shows/s01e04.mkv"),
     'i=1; for f in shows/*.mkv; do mv -n -- "$f" "shows/s01e$(printf %02d $i).mkv"; ((i++)); done',
     ['i=1; for f in shows/*.mkv; do mv -n -- "$f" "shows/s01e$i.mkv"; ((i++)); done',
      'i=1; for f in shows/*.mkv; do mv -n -- "$f" "s01e$(printf %02d $i).mkv"; ((i++)); done',
      'i=1; for f in shows/*; do mv -n -- "$f" "shows/s01e$(printf %02d $i).mkv"; ((i++)); done',
      'i=1; for f in **/*.mkv; do mv -n -- "$f" "shows/s01e$(printf %02d $i).mkv"; ((i++)); done'],
     'cd shows && i=1; for f in *.mkv; do mv -- "$f" "s01e${(l:2::0:)i}.mkv"; ((i++)); done')

s = S("subs/english.srt", "subs/french.srt", "subs/german cc.srt", "subs/readme.txt", "english.srt")
case(NU, "Rename the .srt files in the subs folder to sub1.srt, sub2.srt and so on, in name order.", s,
     s.mv("subs/english.srt", "subs/sub1.srt").mv("subs/french.srt", "subs/sub2.srt").mv("subs/german cc.srt", "subs/sub3.srt"),
     'i=1; for f in subs/*.srt; do mv -n -- "$f" "subs/sub$i.srt"; ((i++)); done',
     ['i=1; for f in subs/*.srt; do mv -n -- "$f" "subs/sub$(printf %02d $i).srt"; ((i++)); done',
      'i=1; for f in subs/*.srt; do mv -n -- "$f" "sub$i.srt"; ((i++)); done',
      'i=1; for f in subs/*; do mv -n -- "$f" "subs/sub$i.srt"; ((i++)); done'],
     'cd subs && n=1; for f in *.srt; do mv -- "$f" sub$n.srt; n=$((n+1)); done')

present = [1, 2, 3, 5, 6, 8, 9, 10, 12, 13, 14, 15, 17, 18, 20]
s = S(*(["file%d.txt" % i for i in present] + ["file.txt"]))
case(NU, "there should be file1.txt, file2.txt and so on up to file20.txt here. which of them are missing?", s, None,
     'for i in {1..20}; do [[ -e file$i.txt ]] || print file$i.txt; done',
     ['for i in {01..20}; do [[ -e file$i.txt ]] || print file$i.txt; done', 'ls file*.txt', 'for i in {1..20}; do [[ -e file$i.txt ]] && print file$i.txt; done'],
     'for i in $(seq 20); do test -f "file$i.txt" || echo "file$i.txt"; done',
     out=("names", ["file%d.txt" % i for i in range(1, 21) if i not in present], ["file%d.txt" % i for i in present] + ["file0%d.txt" % i for i in range(1, 10)]))

present = [1, 2, 4, 5, 6, 7, 9, 10, 11, 13, 14, 16, 17, 18, 19]
s = S(*(["log_%02d.txt" % i for i in present] + ["log_.txt"]))
case(NU, "there should be log_01.txt, log_02.txt and so on up to log_20.txt here. which of them are missing?", s, None,
     'for i in {01..20}; do [[ -e log_$i.txt ]] || print log_$i.txt; done',
     ['for i in {1..20}; do [[ -e log_$i.txt ]] || print log_$i.txt; done', 'ls log_*.txt', 'for i in {01..20}; do [[ -e log_$i.txt ]] && print log_$i.txt; done'],
     'for i in $(seq -w 1 20); do test -f "log_$i.txt" || echo "log_$i.txt"; done',
     out=("names", ["log_%02d.txt" % i for i in range(1, 21) if i not in present], ["log_%02d.txt" % i for i in present] + ["log_%d.txt" % i for i in range(1, 10)]))

finish("t3")
