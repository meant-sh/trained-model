"""Cases 29-56: find, disk usage, xargs, gzip by age."""

from lib import AGO, C, EXACT, L, ORDER, SET, SNAP, SUMS


def sized(path, count, unit=1024):
    """Setup snippet: a file of count * unit zero bytes."""
    return "head -c %d /dev/zero > %s\n" % (count * unit, "'" + path + "'")


def at(stamp, path):
    """Setup snippet: fixed mtime."""
    return "touch -t %s '%s'\n" % (stamp, path)


# ---------------------------------------------------------------- find

C(
    "find",
    "which .log files under var/log haven't been modified in over 30 days",
    "mkdir -p var/log/nginx\nfor f in app.log cron.log old.log.gz notes.txt nginx/access.log nginx/error.log; do echo x > var/log/$f; done\n"
    + AGO("-40d", "var/log/app.log")
    + AGO("-20d", "var/log/cron.log")
    + AGO("-60d", "var/log/old.log.gz")
    + AGO("-80d", "var/log/notes.txt")
    + AGO("-90d", "var/log/nginx/access.log")
    + AGO("-5d", "var/log/nginx/error.log"),
    "find var/log -name '*.log' -mtime +30",
    SET("var/log/app.log", "var/log/nginx/access.log"),
    "reports",
    "find var/log -name '*.log' -mtime -30",
    "find var/log -type f -name '*.log' -mtime +30 -print",
)

C(
    "find",
    "Which .log files under srv/logs were last modified before March 1 2025?",
    "mkdir -p srv/logs/batch\nfor f in api.log worker.log legacy.txt batch/import.log batch/export.log; do echo x > srv/logs/$f; done\n"
    + at("202502100900", "srv/logs/api.log")
    + at("202503150900", "srv/logs/worker.log")
    + at("202401010000", "srv/logs/legacy.txt")
    + at("202412010900", "srv/logs/batch/import.log")
    + at("202504020900", "srv/logs/batch/export.log"),
    "find srv/logs -name '*.log' ! -newermt '2025-03-01'",
    SET("srv/logs/api.log", "srv/logs/batch/import.log"),
    "reports",
    "find srv/logs -name '*.log' -newermt '2025-03-01'",
    "find srv/logs -type f -name '*.log' -not -newermt '2025-03-01 00:00:00'",
)

C(
    "cleanup",
    "delete the .tmp files under cache/ that are older than 7 days, at any depth",
    "mkdir -p cache/sub\nfor f in a.tmp b.tmp e.tmp.keep sub/c.tmp sub/d.dat; do echo $f > cache/$f; done\n"
    + AGO("-10d", "cache/a.tmp")
    + AGO("-2d", "cache/b.tmp")
    + AGO("-30d", "cache/e.tmp.keep")
    + AGO("-30d", "cache/sub/c.tmp")
    + AGO("-30d", "cache/sub/d.dat")
    + SNAP("cache/b.tmp", "cache/e.tmp.keep", "cache/sub/d.dat"),
    "find cache -type f -name '*.tmp' -mtime +7 -delete",
    "[[ ! -e cache/a.tmp && ! -e cache/sub/c.tmp ]] || exit 1\n" + SUMS,
    "changes",
    "find cache -type f -name '*.tmp' -delete",
    "find cache -type f -name '*.tmp' -mtime +7 -exec rm {} +",
)

C(
    "cleanup",
    "remove .tmp files older than 7 days that sit directly in spool/ - leave anything in its subfolders alone",
    "mkdir -p spool/hold\nfor f in j1.tmp j2.tmp j4.dat hold/j3.tmp; do echo $f > spool/$f; done\n"
    + AGO("-9d", "spool/j1.tmp")
    + AGO("-1d", "spool/j2.tmp")
    + AGO("-20d", "spool/j4.dat")
    + AGO("-20d", "spool/hold/j3.tmp")
    + SNAP("spool/j2.tmp", "spool/j4.dat", "spool/hold/j3.tmp"),
    "find spool -maxdepth 1 -type f -name '*.tmp' -mtime +7 -delete",
    "[[ ! -e spool/j1.tmp ]] || exit 1\n" + SUMS,
    "changes",
    "find spool -type f -name '*.tmp' -mtime +7 -delete",
    "find spool -maxdepth 1 -type f -name '*.tmp' -mtime +7 -exec rm {} +",
)

C(
    "find",
    "wich files under data/ are bigger then 5 MB",
    "mkdir -p 'data/old dumps'\n"
    + sized("data/core.dump", 6144)
    + sized("data/old dumps/heap 2.bin", 8192)
    + sized("data/trace.log", 4096)
    + "echo hi > data/small.txt\n",
    "find data -type f -size +5M",
    SET("data/core.dump", "data/old dumps/heap 2.bin"),
    "reports",
    "find data -type f -size +5",
    "find data -type f -size +5120k",
)

C(
    "find",
    "list the 3 biggest files anywhere under archive/ together with their sizes",
    "mkdir -p archive/2023 archive/2022\n"
    + sized("archive/a.tar", 300)
    + sized("archive/2023/b.tar", 500)
    + sized("archive/2023/c.tar", 100)
    + sized("archive/2022/d e.tar", 700)
    + sized("archive/2022/f.tar", 50),
    "find archive -type f -exec stat -f '%z %N' {} + | sort -rn | head -3",
    '[[ "$(norm | wc -l)" -eq 3 ]] || exit 1\n'
    "for n in 'd e.tar' b.tar a.tar; do grep -qF -- \"$n\" \"$MEANT_STDOUT\" || exit 1; done\n"
    "! grep -qE 'c\\.tar|f\\.tar' \"$MEANT_STDOUT\" || exit 1\n",
    "reports",
    "find archive -type f -printf '%s %p\\n' | sort -rn | head -3",
    "find archive -type f -exec ls -lS {} + | head -3",
)

C(
    "find",
    "print just the file names, without the folder part, of all .yml files under playbooks/",
    "mkdir -p playbooks/roles/web playbooks/roles/db\n"
    "for f in site.yml README roles/web/main.yml roles/db/tasks.yml roles/db/vars.yaml; do echo x > playbooks/$f; done\n",
    r"find playbooks -name '*.yml' -exec basename {} \;",
    SET("site.yml", "main.yml", "tasks.yml"),
    "reports",
    "find playbooks -name '*.yml'",
    "find playbooks -name '*.yml' | sed 's|.*/||'",
)

C(
    "find",
    "empty files under queue/ ?",
    "mkdir -p queue/failed queue/emptydir\n: > queue/a.job\necho payload > queue/b.job\n: > queue/failed/c.job\n",
    "find queue -type f -empty",
    SET("queue/a.job", "queue/failed/c.job"),
    "reports",
    "find queue -empty",
    "find queue -type f -size 0",
)

C(
    "cleanup",
    "get rid of the empty folders under releases/ (keep empty files)",
    "mkdir -p releases/v1 releases/v2 releases/v3/tmp releases/v4\necho bin > releases/v1/app.bin\n"
    "echo n > releases/v3/notes.txt\n: > releases/v4/.keep\n" + SNAP("releases/v1/app.bin", "releases/v3/notes.txt", "releases/v4/.keep"),
    "find releases -type d -empty -delete",
    "[[ ! -e releases/v2 && ! -e releases/v3/tmp ]] || exit 1\n" + SUMS,
    "changes",
    "find releases -empty -delete",
    r"find releases -depth -type d -empty -exec rmdir {} \;",
)

C(
    "find",
    "how many files are there under spool/mail counting all levels (files only, not folders)",
    "mkdir -p spool/mail/in spool/mail/out/deep\nfor f in a b c in/d in/e out/f out/deep/g; do echo m > spool/mail/$f; done\n",
    "find spool/mail -type f | wc -l",
    '[[ "$(norm)" == 7 ]] || exit 1\n',
    "reports",
    "ls spool/mail | wc -l",
    "find spool/mail -type f -print | grep -c ''",
)

C(
    "find",
    "which files under homes/ were changed in the last 2 hours",
    "mkdir -p homes/ana homes/raj\nfor f in ana/.zshrc ana/notes.txt raj/todo.txt raj/old.txt; do echo x > homes/$f; done\n"
    + AGO("-30M", "homes/ana/.zshrc")
    + AGO("-5H", "homes/ana/notes.txt")
    + AGO("-90M", "homes/raj/todo.txt")
    + AGO("-3d", "homes/raj/old.txt"),
    "find homes -type f -mmin -120",
    SET("homes/ana/.zshrc", "homes/raj/todo.txt"),
    "reports",
    "find homes -type f -mtime -2",
    "find homes -type f -mtime -2h",
)

C(
    "find",
    "what files under etc/ are newer than the marker file etc/.last-deploy",
    "mkdir -p etc/conf.d\nfor f in .last-deploy app.conf db.conf conf.d/cache.conf conf.d/old.conf; do echo x > etc/$f; done\n"
    + at("202503101200", "etc/.last-deploy")
    + at("202503111000", "etc/app.conf")
    + at("202503091000", "etc/db.conf")
    + at("202503121000", "etc/conf.d/cache.conf")
    + at("202501010000", "etc/conf.d/old.conf"),
    "find etc -type f -newer etc/.last-deploy",
    SET("etc/app.conf", "etc/conf.d/cache.conf"),
    "reports",
    "find etc -type f ! -newer etc/.last-deploy",
    "find etc -newer etc/.last-deploy -type f -print",
)

C(
    "links",
    "please give me list of the broken symlinks under opt/, I mean these where the target is missing",
    "mkdir -p opt/bin opt/lib\necho t > opt/lib/tool-1.2\nln -s ../lib/tool-1.2 opt/bin/tool\n"
    "ln -s ../lib/legacy-0.9 opt/bin/legacy\nln -s releases/r7 opt/current\n",
    r"find opt -type l ! -exec test -e {} \; -print",
    SET("opt/bin/legacy", "opt/current"),
    "reports",
    "find opt -xtype l",
    "find -L opt -type l",
)

# ---------------------------------------------------------------- disk usage

C(
    "disk",
    "how big is the var/lib/docker-cache folder in total",
    "mkdir -p var/lib/docker-cache/blobs var/lib/other\n"
    + sized("var/lib/docker-cache/layer0.bin", 1024)
    + sized("var/lib/docker-cache/blobs/a.bin", 1024)
    + sized("var/lib/docker-cache/blobs/b.bin", 1024)
    + sized("var/lib/other/x.bin", 2048),
    "du -sh var/lib/docker-cache",
    "grep -Eq '(^|[^0-9.])(3(\\.[01])?M|3072|6144|3145728)' \"$MEANT_STDOUT\" || exit 1\n",
    "reports",
    "ls -lh var/lib/docker-cache",
    "du -sk var/lib/docker-cache",
)

C(
    "disk",
    "show the size of each folder directly inside srv/, human readable, biggest first",
    "mkdir -p srv/logs srv/db srv/www\n"
    + sized("srv/logs/a.log", 1024)
    + sized("srv/logs/b.log", 1024)
    + sized("srv/logs/c.log", 1024)
    + sized("srv/db/main.db", 900)
    + sized("srv/www/index.html", 12)
    + "echo readme > srv/README\n",
    "du -sh srv/*/ | sort -rh",
    ORDER("logs", "db", "www") + "grep -Eq '[0-9][KMG]' \"$MEANT_STDOUT\" || exit 1\n",
    "reports",
    "du -sh srv/*/ | sort -rn",
    "du -h -d 1 srv | sort -hr",
)

C(
    "disk",
    "How much free space is left on the disk that holds my home folder? Human readable please.",
    "true\n",
    "df -h ~",
    "dev=$(df \"$HOME\" | awk 'NR==2{print $1}')\ngrep -qF -- \"$dev\" \"$MEANT_STDOUT\" || exit 1\n"
    "grep -Eq '[0-9](\\.[0-9]+)?[KMGT]i?' \"$MEANT_STDOUT\" || exit 1\n",
    "reports",
    "du -sh ~",
    'df -H "$HOME"',
)

C(
    "disk",
    "top 5 largest things directly in var/ (files or folders), sizes in KB, biggest first",
    "mkdir -p var/cache var/spool var/log var/run\n"
    + sized("var/cache/c.bin", 700)
    + sized("var/spool/s.bin", 500)
    + sized("var/core.1", 900)
    + sized("var/log/l.log", 300)
    + sized("var/run/r.pid", 4)
    + sized("var/tmp.dat", 100)
    + sized("var/lock", 8),
    "du -sk var/* | sort -rn | head -5",
    '[[ "$(norm | wc -l)" -eq 5 ]] || exit 1\n' + ORDER("core.1", "cache", "spool", "var/log", "tmp.dat"),
    "reports",
    "du -sk var/* | sort -n | head -5",
    "du -sk var/* | sort -k1,1nr | head -n 5",
)

C(
    "disk",
    "add up the sizes in bytes of all the .gz files in backups/ and print the total",
    "mkdir -p backups\nhead -c 1000 /dev/zero > backups/a.sql.gz\nhead -c 2500 /dev/zero > backups/b.sql.gz\n"
    "head -c 4096 /dev/zero > 'backups/c old.sql.gz'\nhead -c 9999 /dev/zero > backups/d.sql\n",
    "stat -f '%z' backups/*.gz | awk '{s+=$1} END {print s}'",
    '[[ "$(norm)" == 7596 ]] || exit 1\n',
    "reports",
    "du -ch backups/*.gz | tail -1",
    "cat backups/*.gz | wc -c",
)

C(
    "disk",
    "du-report.txt has human sizes in the first column (1.5G, 20M, 300K and so on). sort it biggest first",
    L("du-report.txt", "20M\t/var/log", "1.5G\t/var/lib", "300K\t/etc", "4.0K\t/tmp", "512M\t/home"),
    "sort -rh du-report.txt",
    EXACT("1.5G\t/var/lib", "512M\t/home", "20M\t/var/log", "300K\t/etc", "4.0K\t/tmp"),
    "reports",
    "sort -rn du-report.txt",
    "sort -h du-report.txt | tail -r",
)

C(
    "disk",
    "biggest folder directly under home/",
    "mkdir -p home/ana home/raj home/svc-backup\n"
    + sized("home/ana/mail.mbox", 600)
    + sized("home/raj/vm.img", 2048)
    + sized("home/svc-backup/state", 100),
    "du -sk home/*/ | sort -rn | head -1",
    "grep -q 'raj' \"$MEANT_STDOUT\" || exit 1\n! grep -qE 'ana|svc-backup' \"$MEANT_STDOUT\" || exit 1\n",
    "reports",
    "du -sk home/*/ | sort -n | head -1",
    "du -sh home/*/ | sort -rh | head -n 1",
)

C(
    "disk",
    "disk usage of logs/ in total but don't count the .gz files in it",
    "mkdir -p logs/old\n"
    + sized("logs/app.log", 1024)
    + sized("logs/old/app.log.1", 1024)
    + sized("logs/old/app.log.2.gz", 3072)
    + sized("logs/app.log.3.gz", 2048),
    "du -sh -I '*.gz' logs",
    "grep -Eq '(^|[^0-9.])(2(\\.[01])?M|2048|4096|2097152)' \"$MEANT_STDOUT\" || exit 1\n",
    "reports",
    "du -sh --exclude='*.gz' logs",
    "du -sk -I '*.gz' logs",
)

C(
    "ls",
    "list the files in dumps/ sorted by size, largest first, with human-readable sizes",
    "mkdir -p dumps\n" + sized("dumps/a-small.sql", 40) + sized("dumps/b-huge.sql", 3072) + sized("dumps/c-mid.sql", 500),
    "ls -lhS dumps",
    ORDER("b-huge.sql", "c-mid.sql", "a-small.sql") + "grep -Eq '[0-9][KMG]' \"$MEANT_STDOUT\" || exit 1\n",
    "reports",
    "ls -lh dumps",
    "du -h dumps/* | sort -rh",
)

# ---------------------------------------------------------------- xargs and lists of names

C(
    "xargs",
    "delete every file listed in old-artifacts.txt. it has one path per line and some of the paths contain spaces",
    "mkdir -p build 'dist/old pkg' pkg\n"
    + L("old-artifacts.txt", "build/app-1.0.tar", "build/release notes.txt", "dist/old pkg/agent.pkg")
    + "for f in build/app-1.0.tar 'build/release notes.txt' 'dist/old pkg/agent.pkg' build/release notes.txt build/app-2.0.tar dist/old pkg/agent.pkg; do echo \"$f\" > \"$f\"; done\n"
    + SNAP("build/release", "notes.txt", "build/app-2.0.tar", "dist/old", "pkg/agent.pkg", "old-artifacts.txt"),
    r"tr '\n' '\0' < old-artifacts.txt | xargs -0 rm",
    "[[ ! -e build/app-1.0.tar && ! -e 'build/release notes.txt' && ! -e 'dist/old pkg/agent.pkg' ]] || exit 1\n" + SUMS,
    "changes",
    "xargs rm < old-artifacts.txt",
    'while IFS= read -r f; do rm -- "$f"; done < old-artifacts.txt',
)

C(
    "grep",
    "which .sh files under scripts/ mention TODO-OPS? only the file names. some names have spaces",
    "mkdir -p scripts/lib\necho '# TODO-OPS rotate keys' > scripts/backup.sh\necho 'echo hi # TODO-OPS' > 'scripts/rotate logs.sh'\n"
    "echo 'echo clean' > scripts/lib/common.sh\necho 'TODO-OPS write docs' > scripts/notes.md\necho '# TODO-OPS ipv6' > scripts/lib/net.sh\n",
    "grep -rl --include='*.sh' 'TODO-OPS' scripts",
    SET("scripts/backup.sh", "scripts/rotate logs.sh", "scripts/lib/net.sh"),
    "reports",
    "find scripts -name '*.sh' | xargs grep -l TODO-OPS",
    "find scripts -name '*.sh' -print0 | xargs -0 grep -l 'TODO-OPS'",
)

C(
    "xargs",
    "to-archive.list has file names, one per line. move each of those from incoming/ into archived/",
    "mkdir -p incoming archived\n"
    + L("to-archive.list", "jan report.csv", "feb.csv")
    + "echo jan > 'incoming/jan report.csv'\necho feb > incoming/feb.csv\necho mar > incoming/mar.csv\necho dec > archived/dec.csv\n"
    + SNAP("incoming/mar.csv", "archived/dec.csv", "to-archive.list"),
    "xargs -I {} mv incoming/{} archived/ < to-archive.list",
    "[[ \"$(cat 'archived/jan report.csv')\" == jan && \"$(cat archived/feb.csv)\" == feb ]] || exit 1\n"
    "[[ ! -e 'incoming/jan report.csv' && ! -e incoming/feb.csv ]] || exit 1\n" + SUMS,
    "changes",
    "mv incoming/* archived/",
    'while IFS= read -r f; do mv "incoming/$f" archived/; done < to-archive.list',
)

C(
    "logrotate",
    "compress every .log under archive/2024 with gzip, subfolders included",
    "mkdir -p archive/2024/q1 archive/2023\necho jan > archive/2024/jan.log\necho feb > archive/2024/q1/feb.log\n"
    "echo notes > archive/2024/q1/notes.txt\necho dec > archive/2024/dec.log\ngzip archive/2024/dec.log\necho old > archive/2023/old.log\n"
    + SNAP("archive/2024/q1/notes.txt", "archive/2024/dec.log.gz", "archive/2023/old.log"),
    "find archive/2024 -name '*.log' -exec gzip {} +",
    '[[ "$(gzip -dc archive/2024/jan.log.gz)" == jan && "$(gzip -dc archive/2024/q1/feb.log.gz)" == feb ]] || exit 1\n'
    "[[ ! -e archive/2024/jan.log && ! -e archive/2024/q1/feb.log ]] || exit 1\n" + SUMS,
    "changes",
    "gzip archive/2024/*.log",
    "find archive/2024 -type f -name '*.log' -print0 | xargs -0 gzip",
)

C(
    "logrotate",
    "gzip the .log files in var/log/app that are more than 14 days old",
    "mkdir -p var/log/app\necho t > var/log/app/today.log\necho w > var/log/app/week.log\necho m > var/log/app/month.log\n"
    "echo o > 'var/log/app/old report.log'\necho x > var/log/app/month.txt\n"
    + AGO("-1d", "var/log/app/today.log")
    + AGO("-10d", "var/log/app/week.log")
    + AGO("-30d", "var/log/app/month.log")
    + AGO("-60d", "var/log/app/old report.log")
    + AGO("-30d", "var/log/app/month.txt")
    + SNAP("var/log/app/today.log", "var/log/app/week.log", "var/log/app/month.txt"),
    "find var/log/app -name '*.log' -mtime +14 -exec gzip {} +",
    '[[ "$(gzip -dc var/log/app/month.log.gz)" == m && "$(gzip -dc \'var/log/app/old report.log.gz\')" == o ]] || exit 1\n'
    "[[ ! -e var/log/app/month.log && ! -e 'var/log/app/old report.log' ]] || exit 1\n" + SUMS,
    "changes",
    "gzip var/log/app/*.log",
    "find var/log/app -type f -name '*.log' -mtime +14 -print0 | xargs -0 gzip",
)
