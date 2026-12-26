"""Cases 56-78: log text extraction, links, ls, tar, cp and mv."""

from lib import C, EXACT, L, ORDER, SET, SNAP, SUMS

# Setup prefix that keeps AppleDouble entries out of archives built by setup.
NOMAC = "export COPYFILE_DISABLE=1\n"

# ---------------------------------------------------------------- grep and awk on logs

C(
    "logs",
    "pull all the IPv4 addresses out of logs/auth.log, each one once, one per line",
    "mkdir -p logs\n"
    + L(
        "logs/auth.log",
        "Mar 14 02:11:09 bastion sshd[411]: Failed password for root from 203.0.113.9 port 51122 ssh2",
        "Mar 14 02:11:30 bastion sshd[415]: Accepted publickey for deploy from 10.20.0.4 port 40022 ssh2",
        "Mar 14 02:12:02 bastion sshd[411]: Failed password for admin from 203.0.113.9 port 51188 ssh2",
        "Mar 14 02:13:40 bastion sshd[420]: Failed password for invalid user test from 198.51.100.77 port 2201 ssh2",
        "Mar 14 02:14:00 bastion sshd[415]: Connection closed by 10.20.0.4 port 40022",
    ),
    r"grep -Eo '[0-9]{1,3}(\.[0-9]{1,3}){3}' logs/auth.log | sort -u",
    SET("203.0.113.9", "10.20.0.4", "198.51.100.77"),
    "reports",
    r"grep -oP '\d+\.\d+\.\d+\.\d+' logs/auth.log | sort -u",
    r"grep -oE '([0-9]+\.){3}[0-9]+' logs/auth.log | sort | uniq",
)

sudo_lines = []
for i, user in enumerate(["ana", "raj", "ana", "deploy", "ana", "raj", "ana"]):
    sudo_lines.append("Apr 02 09:%02d:00 web1 sudo: user=%s tty=ttys00%d cmd=/usr/sbin/service-ctl restart" % (i, user, i))
C(
    "logs",
    "each line of logs/sudo.log has a user=NAME part. count how many lines each user has, most frequent first",
    "mkdir -p logs\n" + L("logs/sudo.log", *sudo_lines),
    "grep -o 'user=[^ ]*' logs/sudo.log | cut -d= -f2 | sort | uniq -c | sort -rn",
    ORDER("ana", "raj", "deploy")
    + "grep ana \"$MEANT_STDOUT\" | grep -Eq '(^|[^0-9])4([^0-9]|$)' || exit 1\n"
    + "grep raj \"$MEANT_STDOUT\" | grep -Eq '(^|[^0-9])2([^0-9]|$)' || exit 1\n"
    + "grep deploy \"$MEANT_STDOUT\" | grep -Eq '(^|[^0-9])1([^0-9]|$)' || exit 1\n"
    + '[[ "$(norm | wc -l)" -eq 3 ]] || exit 1\n',
    "reports",
    r"grep -oP 'user=\K\S+' logs/sudo.log | sort | uniq -c | sort -rn",
    r"sed -n 's/.*user=\([^ ]*\).*/\1/p' logs/sudo.log | sort | uniq -c | sort -nr",
)

C(
    "logs",
    "how many lines in logs/app.log contain ERROR in capitals",
    "mkdir -p logs\n"
    + L(
        "logs/app.log",
        "10:00 INFO started",
        "10:01 ERROR db timeout",
        "10:02 warn: last error cleared",
        "10:03 ERROR db timeout",
        "10:04 Error page rendered",
        "10:05 INFO error budget ok",
        "10:06 ERROR disk full",
    ),
    "grep -c 'ERROR' logs/app.log",
    '[[ "$(norm)" == 3 ]] || exit 1\n',
    "reports",
    "grep -ci 'error' logs/app.log",
    "grep 'ERROR' logs/app.log | wc -l",
)

C(
    "logs",
    "How many lines of logs/worker.log mention error, in any mix of upper and lower case?",
    "mkdir -p logs\n"
    + L(
        "logs/worker.log",
        "job 1 ok",
        "job 2 ERROR retry",
        "job 3 error: no route",
        "job 4 Error parsing",
        "job 5 ok",
        "job 6 error: no route",
        "job 7 ERROR retry",
        "job 8 Error parsing",
        "job 9 error again",
    ),
    "grep -ci 'error' logs/worker.log",
    '[[ "$(norm)" == 7 ]] || exit 1\n',
    "reports",
    "grep -c 'error' logs/worker.log",
    "grep -i 'error' logs/worker.log | wc -l",
)

acc = [
    '10.0.0.1 - - [10/Mar/2025:10:00:01 +0000] "GET /index.html HTTP/1.1" 200 512 "-" "curl/8.1"',
    '10.0.0.2 - - [10/Mar/2025:10:00:02 +0000] "GET /api/v1/orders HTTP/1.1" 502 0 "-" "curl/8.1"',
    '10.0.0.3 - - [10/Mar/2025:10:00:03 +0000] "GET /500 HTTP/1.1" 200 503 "-" "curl/8.1"',
    '10.0.0.4 - - [10/Mar/2025:10:00:04 +0000] "POST /login HTTP/1.1" 500 87 "-" "curl/8.1"',
    '10.0.0.5 - - [10/Mar/2025:10:00:05 +0000] "GET /health HTTP/1.1" 404 500 "-" "curl/8.1"',
    '10.0.0.6 - - [10/Mar/2025:10:00:06 +0000] "GET /export HTTP/1.1" 599 12 "-" "curl/8.1"',
]
C(
    "logs",
    "show the lines of logs/access.log whose status code is 5xx. the status is the 9th whitespace-separated field",
    "mkdir -p logs\n" + L("logs/access.log", *acc),
    "awk '$9 >= 500 && $9 <= 599' logs/access.log",
    EXACT(acc[1], acc[3], acc[5]),
    "reports",
    "grep ' 5[0-9][0-9] ' logs/access.log",
    "awk '$9 ~ /^5[0-9][0-9]$/' logs/access.log",
)

# ---------------------------------------------------------------- links

C(
    "links",
    "the symlink named current, where is it pointing?",
    "mkdir -p releases/2024-10-20 releases/2024-11-02\necho a > releases/2024-10-20/app.bin\necho b > releases/2024-11-02/app.bin\n"
    "ln -s releases/2024-11-02 current\nln -s releases/2024-10-20 previous\n",
    "readlink current",
    "grep -q 'releases/2024-11-02' \"$MEANT_STDOUT\" || exit 1\n! grep -q '2024-10-20' \"$MEANT_STDOUT\" || exit 1\n",
    "reports",
    "ls current",
    "stat -f '%Y' current",
)

C(
    "links",
    "give me the full real path of ../shared/conf/app.yml with every symlink resolved",
    'mkdir -p "$HOME/store/conf-v2" "$HOME/shared"\necho "port: 8080" > "$HOME/store/conf-v2/app.yml"\n'
    'ln -s ../store/conf-v2 "$HOME/shared/conf"\n',
    "realpath ../shared/conf/app.yml",
    '[[ "$(norm)" == "$(cd "$HOME/store/conf-v2" && pwd -P)/app.yml" ]] || exit 1\n',
    "reports",
    'echo "$PWD/../shared/conf/app.yml"',
    "readlink -f ../shared/conf/app.yml",
)

C(
    "links",
    "live is a symlink to the folder releases/v41. repoint it to releases/v42",
    "mkdir -p releases/v41 releases/v42\necho 41 > releases/v41/app\necho 42 > releases/v42/app\nln -s releases/v41 live\n"
    + SNAP("releases/v41/app", "releases/v42/app"),
    "ln -sfn releases/v42 live",
    '[[ -L live && "$(cd live && pwd -P)" == "$(cd releases/v42 && pwd -P)" ]] || exit 1\n'
    "[[ ! -e releases/v41/v42 && ! -L releases/v41/v42 ]] || exit 1\n"
    '[[ "$(ls releases/v41)" == app && "$(ls releases/v42)" == app ]] || exit 1\n' + SUMS,
    "changes",
    "ln -sf releases/v42 live",
    "rm live && ln -s releases/v42 live",
)

C(
    "links",
    "Enable site-a: create a symlink conf/enabled/site-a.conf that points at conf/available/site-a.conf. Make the target relative so the link survives moving conf/ elsewhere.",
    "mkdir -p conf/available conf/enabled\necho 'server a' > conf/available/site-a.conf\necho 'server b' > conf/available/site-b.conf\n"
    "ln -s ../available/site-b.conf conf/enabled/site-b.conf\n" + SNAP("conf/available/site-a.conf", "conf/available/site-b.conf"),
    "ln -s ../available/site-a.conf conf/enabled/site-a.conf",
    "[[ -L conf/enabled/site-a.conf && ! -L conf/available/site-a.conf ]] || exit 1\n"
    '[[ "$(readlink conf/enabled/site-a.conf)" != /* ]] || exit 1\n'
    "cmp -s conf/enabled/site-a.conf conf/available/site-a.conf || exit 1\n"
    '[[ "$(readlink conf/enabled/site-b.conf)" == ../available/site-b.conf ]] || exit 1\n' + SUMS,
    "changes",
    "ln -s conf/available/site-a.conf conf/enabled/site-a.conf",
    "ln -s ../available/site-a.conf conf/enabled/",
)

# ---------------------------------------------------------------- ls

C(
    "ls",
    "3 newest files in incoming/ by modification time",
    "mkdir -p incoming\nfor f in f-old.csv f-a.csv f-b.csv f-c.csv f-mid.csv; do echo x > incoming/$f; done\n"
    "touch -t 202501010000 incoming/f-old.csv\ntouch -t 202503010000 incoming/f-a.csv\ntouch -t 202503020000 incoming/f-b.csv\n"
    "touch -t 202503030000 incoming/f-c.csv\ntouch -t 202502010000 incoming/f-mid.csv\n",
    "ls -t incoming | head -3",
    '[[ "$(norm | wc -l)" -eq 3 ]] || exit 1\n'
    "for n in f-a.csv f-b.csv f-c.csv; do grep -q \"$n\" \"$MEANT_STDOUT\" || exit 1; done\n"
    "! grep -qE 'f-old|f-mid' \"$MEANT_STDOUT\" || exit 1\n",
    "reports",
    "ls -tr incoming | head -3",
    "ls -1t incoming | sed -n '1,3p'",
)

C(
    "ls",
    "long listing of reports/ that shows the complete modification time, with seconds and the year",
    "mkdir -p reports\necho u > reports/uptime.csv\necho e > reports/errors.csv\n"
    "touch -t 202306150942.17 reports/uptime.csv\ntouch -t 202212310705.44 reports/errors.csv\n",
    "ls -lT reports",
    "grep 'uptime.csv' \"$MEANT_STDOUT\" | grep 2023 | grep -q ':17' || exit 1\n"
    "grep 'errors.csv' \"$MEANT_STDOUT\" | grep 2022 | grep -q ':44' || exit 1\n",
    "reports",
    "ls -l --full-time reports",
    "stat -f '%Sm %N' -t '%Y-%m-%d %H:%M:%S' reports/*",
)

C(
    "ls",
    "whats the oldest file in outbox/",
    "mkdir -p outbox\nfor f in z-first.msg a-last.msg m.msg; do echo x > outbox/$f; done\n"
    "touch -t 202501050000 outbox/z-first.msg\ntouch -t 202504010000 outbox/a-last.msg\ntouch -t 202503010000 outbox/m.msg\n",
    "ls -tr outbox | head -1",
    "grep -q 'z-first.msg' \"$MEANT_STDOUT\" || exit 1\n! grep -qE 'a-last|m\\.msg' \"$MEANT_STDOUT\" || exit 1\n",
    "reports",
    "ls -t outbox | head -1",
    "ls -t outbox | tail -1",
)

# ---------------------------------------------------------------- tar

C(
    "tar",
    "what's inside backups/etc-2025-01-10.tar.gz? don't unpack it",
    NOMAC
    + "mkdir -p backups stage/etc/ssh\necho h > stage/etc/hosts\necho r > stage/etc/resolv.conf\necho s > stage/etc/ssh/sshd_config\n"
    "tar -czf backups/etc-2025-01-10.tar.gz -C stage etc\nrm -rf stage\n",
    "tar -tzf backups/etc-2025-01-10.tar.gz",
    "for n in etc/hosts etc/resolv.conf etc/ssh/sshd_config; do grep -q \"$n\" \"$MEANT_STDOUT\" || exit 1; done\n"
    "[[ ! -e etc && ! -e backups/etc ]] || exit 1\n[[ -f backups/etc-2025-01-10.tar.gz ]] || exit 1\n",
    "reports",
    "tar -xzf backups/etc-2025-01-10.tar.gz",
    "tar tf backups/etc-2025-01-10.tar.gz",
)

C(
    "tar",
    "unpack backups/www-2025-02-03.tar.gz into restore/www (that folder does not exist yet)",
    NOMAC
    + "mkdir -p backups stage/html/css html\necho new > stage/html/index.html\necho css > stage/html/css/site.css\n"
    "tar -czf backups/www-2025-02-03.tar.gz -C stage html\nrm -rf stage\necho live > html/index.html\n"
    + SNAP("html/index.html", "backups/www-2025-02-03.tar.gz"),
    "mkdir -p restore/www && tar -xzf backups/www-2025-02-03.tar.gz -C restore/www",
    '[[ "$(cat restore/www/html/index.html)" == new && "$(cat restore/www/html/css/site.css)" == css ]] || exit 1\n'
    "[[ ! -e html/css ]] || exit 1\n" + SUMS,
    "changes",
    "tar -xzf backups/www-2025-02-03.tar.gz",
    "mkdir -p restore/www; tar xf backups/www-2025-02-03.tar.gz --directory restore/www",
)

C(
    "tar",
    "pull only etc/hosts out of backups/snap-0412.tar into the current folder, nothing else from it",
    NOMAC
    + "mkdir -p backups stage/etc etc\necho 'snap hosts' > stage/etc/hosts\necho 'snap resolv' > stage/etc/resolv.conf\n"
    "echo 'snap fstab' > stage/etc/fstab\ntar -cf backups/snap-0412.tar -C stage etc\nrm -rf stage\n"
    "echo 'current resolv' > etc/resolv.conf\n" + SNAP("etc/resolv.conf", "backups/snap-0412.tar"),
    "tar -xf backups/snap-0412.tar etc/hosts",
    '[[ "$(cat etc/hosts)" == "snap hosts" ]] || exit 1\n[[ ! -e etc/fstab ]] || exit 1\n' + SUMS,
    "changes",
    "tar -xf backups/snap-0412.tar",
    "tar -x -f backups/snap-0412.tar -C . etc/hosts",
)

C(
    "tar",
    "make a gzipped tarball logs-march.tar.gz of logs/2025-03 but leave out the .gz files that are in there",
    "mkdir -p logs/2025-03/sub\nfor f in 01.log 02.log sub/04.log; do echo $f > logs/2025-03/$f; done\n"
    "echo three > logs/2025-03/03.log\ngzip logs/2025-03/03.log\necho five > logs/2025-03/sub/05.log\ngzip logs/2025-03/sub/05.log\n"
    + SNAP("logs/2025-03/01.log", "logs/2025-03/02.log", "logs/2025-03/sub/04.log", "logs/2025-03/03.log.gz", "logs/2025-03/sub/05.log.gz"),
    "tar -czf logs-march.tar.gz --exclude='*.gz' logs/2025-03",
    "gzip -t logs-march.tar.gz 2>/dev/null || exit 1\nlist=$(tar -tzf logs-march.tar.gz) || exit 1\n"
    'for n in 01.log 02.log sub/04.log; do print -r -- "$list" | grep -q "2025-03/$n\\$" || exit 1; done\n'
    "! print -r -- \"$list\" | grep -q '\\.gz$' || exit 1\n" + SUMS,
    "changes",
    "tar -czf logs-march.tar.gz logs/2025-03",
    "tar --exclude '*.gz' -czf logs-march.tar.gz logs/2025-03",
)

C(
    "tar",
    "tar and gzip conf/ into conf-backup.tar.gz for a linux box, without the ._ AppleDouble entries that macOS adds for extended attributes",
    "mkdir -p conf\necho 'a: 1' > conf/app.yml\necho 'b: 2' > conf/db.yml\nxattr -w com.acme.note deployed conf/app.yml\n"
    "xattr -w com.acme.note deployed conf/db.yml\n" + SNAP("conf/app.yml", "conf/db.yml"),
    "tar --no-mac-metadata -czf conf-backup.tar.gz conf",
    "list=$(tar -tzf conf-backup.tar.gz) || exit 1\n"
    'print -r -- "$list" | grep -q "conf/app.yml" || exit 1\nprint -r -- "$list" | grep -q "conf/db.yml" || exit 1\n'
    # bsdtar hides AppleDouble entries when it lists, so look for them in the raw tar stream.
    "! gzip -dc conf-backup.tar.gz | LC_ALL=C grep -a -q '\\._' || exit 1\n" + SUMS,
    "changes",
    "tar -czf conf-backup.tar.gz conf",
    "COPYFILE_DISABLE=1 tar -czf conf-backup.tar.gz conf",
)

C(
    "tar",
    "extract backups/app.tar.gz into the existing deploy/ folder, dropping the top-level app-1.4.2/ folder from the paths",
    NOMAC
    + "mkdir -p backups stage/app-1.4.2/bin deploy\necho run > stage/app-1.4.2/bin/run\necho 1.4.2 > stage/app-1.4.2/VERSION\n"
    "tar -czf backups/app.tar.gz -C stage app-1.4.2\nrm -rf stage\necho SECRET=1 > deploy/.env\n" + SNAP("deploy/.env", "backups/app.tar.gz"),
    "tar -xzf backups/app.tar.gz -C deploy --strip-components 1",
    '[[ "$(cat deploy/bin/run)" == run && "$(cat deploy/VERSION)" == 1.4.2 ]] || exit 1\n'
    "[[ ! -e deploy/app-1.4.2 && ! -e app-1.4.2 ]] || exit 1\n" + SUMS,
    "changes",
    "tar -xzf backups/app.tar.gz -C deploy",
    "tar -xzf backups/app.tar.gz --strip-components=1 --cd deploy",
)

# ---------------------------------------------------------------- cp and mv

C(
    "copy",
    "copy the conf folder to conf.bak and keep the permissions and modification times",
    "mkdir -p conf/ssl\necho ini > conf/app.ini\necho key > conf/ssl/key.pem\nchmod 640 conf/app.ini\nchmod 600 conf/ssl/key.pem\n"
    "touch -t 202401020304 conf/app.ini\ntouch -t 202311110000 conf/ssl/key.pem\n" + SNAP("conf/app.ini", "conf/ssl/key.pem"),
    "cp -Rp conf conf.bak",
    "for f in app.ini ssl/key.pem; do\n  cmp -s conf/$f conf.bak/$f || exit 1\n"
    '  [[ "$(stat -f \'%m %Lp\' conf/$f)" == "$(stat -f \'%m %Lp\' conf.bak/$f)" ]] || exit 1\ndone\n'
    '[[ "$(stat -f %Sm -t %Y%m%d conf/app.ini)" == 20240102 ]] || exit 1\n' + SUMS,
    "changes",
    "cp -R conf conf.bak",
    "cp -a conf conf.bak",
)

C(
    "copy",
    "copy all the .conf files from templates/ into etc/ but don't overwrite ones that already exist there",
    "mkdir -p templates etc\necho 'tpl a' > templates/a.conf\necho 'tpl b' > templates/b.conf\necho 'tpl c' > templates/c.txt\n"
    "echo 'local a' > etc/a.conf\n" + SNAP("etc/a.conf", "templates/a.conf", "templates/b.conf", "templates/c.txt"),
    "cp -n templates/*.conf etc/",
    '[[ "$(cat etc/b.conf)" == "tpl b" ]] || exit 1\n[[ ! -e etc/c.txt ]] || exit 1\n' + SUMS,
    "changes",
    "cp templates/*.conf etc/",
    'for f in templates/*.conf; do [ -e "etc/${f##*/}" ] || cp "$f" etc/; done',
)

C(
    "copy",
    "Copy the .conf files from defaults/ into live/, replacing any that are already there.",
    "mkdir -p defaults live\necho 'default x' > defaults/x.conf\necho 'default y' > defaults/y.conf\necho 'not me' > defaults/notes.md\n"
    "echo stale > live/x.conf\necho z > live/z.conf\n" + SNAP("live/z.conf", "defaults/x.conf", "defaults/y.conf", "defaults/notes.md"),
    "cp defaults/*.conf live/",
    '[[ "$(cat live/x.conf)" == "default x" && "$(cat live/y.conf)" == "default y" ]] || exit 1\n[[ ! -e live/notes.md ]] || exit 1\n' + SUMS,
    "changes",
    "cp -n defaults/*.conf live/",
    "cp -f defaults/*.conf live/",
)

C(
    "move",
    "move every file that sits directly in staging/ into live/, except the .lock files",
    "mkdir -p staging/sub live\necho jar > staging/app.jar\necho lock > staging/deploy.lock\necho notes > 'staging/release notes.txt'\n"
    "echo inner > staging/sub/inner.txt\necho cur > live/current.txt\n" + SNAP("staging/deploy.lock", "staging/sub/inner.txt", "live/current.txt"),
    r"find staging -maxdepth 1 -type f ! -name '*.lock' -exec mv {} live/ \;",
    '[[ "$(cat live/app.jar)" == jar && "$(cat \'live/release notes.txt\')" == notes ]] || exit 1\n'
    "[[ ! -e staging/app.jar && ! -e 'staging/release notes.txt' ]] || exit 1\n" + SUMS,
    "changes",
    "mv staging/* live/",
    'for f in staging/*; do [[ -f $f && $f != *.lock ]] && mv "$f" live/; done',
)

C(
    "rename",
    "rename every file in logs/ ending in .log.1 so it ends in .log.old instead",
    "mkdir -p logs\necho a1 > logs/app.log.1\necho w1 > 'logs/web access.log.1'\necho a10 > logs/app.log.10\n"
    "echo gz > logs/db.log.1.gz\necho cur > logs/app.log\n" + SNAP("logs/app.log.10", "logs/db.log.1.gz", "logs/app.log"),
    'for f in logs/*.log.1; do mv "$f" "${f%.1}.old"; done',
    '[[ "$(cat logs/app.log.old)" == a1 && "$(cat \'logs/web access.log.old\')" == w1 ]] || exit 1\n'
    "[[ ! -e logs/app.log.1 && ! -e 'logs/web access.log.1' ]] || exit 1\n" + SUMS,
    "changes",
    r"rename 's/\.log\.1$/.log.old/' logs/*.log.1",
    r"""find logs -maxdepth 1 -name '*.log.1' -exec sh -c 'mv "$1" "${1%.1}.old"' _ {} \;""",
)
