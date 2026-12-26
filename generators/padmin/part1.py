"""Cases 1-28: config edits with sed, permissions and stat, dates."""

import calendar

from lib import AGO, C, EDIT, EXACT, L, MODE, SET, SNAP, SUMS

# ---------------------------------------------------------------- sed edits

s, c = EDIT(
    "conf/nginx.conf",
    ["user www;", "worker_processes 2;", "events {", "    worker_connections 2048;", "}"],
    ["user www;", "worker_processes 8;", "events {", "    worker_connections 2048;", "}"],
)
C(
    "sed-edit",
    'in conf/nginx.conf change "worker_processes 2" to "worker_processes 8", edit the file itself',
    s + "cp conf/nginx.conf conf/nginx.conf.dist\n" + SNAP("conf/nginx.conf.dist"),
    "sed -i '' 's/worker_processes 2/worker_processes 8/' conf/nginx.conf",
    c + SUMS,
    "changes",
    "sed -i 's/worker_processes 2/worker_processes 8/' conf/nginx.conf",
    "perl -pi -e 's/worker_processes 2/worker_processes 8/' conf/nginx.conf",
)

s, c = EDIT(
    "etc/sshd_config.local",
    [
        "# sshd local overrides",
        "Port 2222",
        "  # indented note stays",
        "PermitRootLogin no # set by ops",
        "#PasswordAuthentication yes",
        "AllowUsers deploy",
    ],
    ["Port 2222", "  # indented note stays", "PermitRootLogin no # set by ops", "AllowUsers deploy"],
)
C(
    "sed-edit",
    "Delete every line of etc/sshd_config.local whose very first character is a #. Change the file in place.",
    s + L("etc/sshd_config", "# main", "Port 22") + SNAP("etc/sshd_config"),
    "sed -i '' '/^#/d' etc/sshd_config.local",
    c + SUMS,
    "changes",
    "sed -i '' '/#/d' etc/sshd_config.local",
    "grep -v '^#' etc/sshd_config.local > etc/sshd_config.local.new && mv etc/sshd_config.local.new etc/sshd_config.local",
)

s, c = EDIT(
    "etc/ntp.conf",
    ["# ntp servers", "server 10.1.0.1 iburst", "#server 10.1.0.2", "server 10.1.0.3 # backup", "driftfile /var/db/ntp.drift"],
    ["server 10.1.0.1 iburst", "server 10.1.0.3 # backup", "driftfile /var/db/ntp.drift"],
)
C(
    "sed-edit",
    "remove the lines beginning with # from etc/ntp.conf and leave the untouched original beside it as etc/ntp.conf.orig",
    s + 'cp etc/ntp.conf "$HOME/.expected/orig"\n' + L("etc/chrony.conf", "# chrony", "pool 10.1.0.9") + SNAP("etc/chrony.conf"),
    "sed -i.orig '/^#/d' etc/ntp.conf",
    c + 'cmp -s etc/ntp.conf.orig "$HOME/.expected/orig" || exit 1\n' + SUMS,
    "changes",
    "sed -i '' '/^#/d' etc/ntp.conf",
    "cp etc/ntp.conf etc/ntp.conf.orig && sed -i '' '/^#/d' etc/ntp.conf",
)

s, c = EDIT(
    "conf/sshd_extra.conf",
    ["ListenAddress 0.0.0.0", "Port 2222", "PermitRootLogin no", "# Port 2222 used to be 22"],
    ["ListenAddress 0.0.0.0", "Port 2222", "MaxSessions 4", "PermitRootLogin no", "# Port 2222 used to be 22"],
)
C(
    "sed-edit",
    'add a new line "MaxSessions 4" directly below the line that reads exactly "Port 2222" in conf/sshd_extra.conf',
    s,
    r"""sed -i '' $'/^Port 2222$/a\\\nMaxSessions 4\n' conf/sshd_extra.conf""",
    c,
    "changes",
    "echo 'MaxSessions 4' >> conf/sshd_extra.conf",
    r"""perl -pi -e '$_ .= "MaxSessions 4\n" if /^Port 2222$/' conf/sshd_extra.conf""",
)

s1, c1 = EDIT(
    "sites/a.conf",
    ["upstream 10.0.4.17:8080;", "backup 10.0.4.18;"],
    ["upstream 10.0.9.30:8080;", "backup 10.0.4.18;"],
)
s2, c2 = EDIT(
    "sites/eu/b.conf",
    ["server 10.0.4.17;", "allow 10.0.4.17; deny all;"],
    ["server 10.0.9.30;", "allow 10.0.9.30; deny all;"],
)
C(
    "sed-edit",
    "replace 10.0.4.17 with 10.0.9.30 in every .conf file under sites/, subfolders too",
    s1
    + s2
    + "mkdir -p sites/eu/old\n"
    + L("sites/eu/old/c.conf.bak", "server 10.0.4.17;")
    + L("sites/notes.txt", "old ip was 10.0.4.17")
    + SNAP("sites/eu/old/c.conf.bak", "sites/notes.txt"),
    r"find sites -name '*.conf' -exec sed -i '' 's/10\.0\.4\.17/10.0.9.30/g' {} +",
    c1 + c2 + SUMS,
    "changes",
    r"sed -i '' 's/10\.0\.4\.17/10.0.9.30/g' sites/*.conf",
    r"grep -rl --include='*.conf' '10\.0\.4\.17' sites | xargs sed -i '' 's/10\.0\.4\.17/10.0.9.30/g'",
)

s1, c1 = EDIT(
    "vhosts/app.conf",
    ["db_host=db-old.internal", "replica=db-old.internal", "cache=redis.internal"],
    ["db_host=db-new.internal", "replica=db-new.internal", "cache=redis.internal"],
)
s2, c2 = EDIT("vhosts/api.conf", ["DB=db-old.internal:5432"], ["DB=db-new.internal:5432"])
C(
    "sed-edit",
    "Swap db-old.internal for db-new.internal in the .conf files sitting directly in vhosts/, not the ones in its subfolders.",
    s1
    + s2
    + "mkdir -p vhosts/disabled\n"
    + L("vhosts/disabled/legacy.conf", "db_host=db-old.internal")
    + L("vhosts/readme.txt", "db-old.internal is going away")
    + SNAP("vhosts/disabled/legacy.conf", "vhosts/readme.txt"),
    r"sed -i '' 's/db-old\.internal/db-new.internal/g' vhosts/*.conf",
    c1 + c2 + SUMS,
    "changes",
    r"find vhosts -name '*.conf' -exec sed -i '' 's/db-old\.internal/db-new.internal/g' {} +",
    r"find vhosts -maxdepth 1 -name '*.conf' -exec sed -i '' 's/db-old\.internal/db-new.internal/g' {} +",
)

s, c = EDIT(
    "etc/sshd_config",
    ["#PermitRootLogin yes", "#PermitRootLogin no", "#PubkeyAuthentication yes", "UsePAM no"],
    ["#PermitRootLogin yes", "PermitRootLogin no", "#PubkeyAuthentication yes", "UsePAM no"],
)
C(
    "sed-edit",
    "uncomment the line '#PermitRootLogin no' in etc/sshd_config and nothing else",
    s,
    "sed -i '' 's/^#PermitRootLogin no$/PermitRootLogin no/' etc/sshd_config",
    c,
    "changes",
    "sed -i '' 's/^#//' etc/sshd_config",
    "perl -pi -e 's/^#(PermitRootLogin no)$/$1/' etc/sshd_config",
)

C(
    "sed-edit",
    "etc/hosts.import came from a windows box, strip the carriage returns from the line ends in place",
    'mkdir -p etc "$HOME/.expected"\n'
    "printf '10.2.0.5 db1\\r\\n10.2.0.6 db2\\r\\n10.2.0.7 cache r1\\r\\n' > etc/hosts.import\n"
    "printf '10.2.0.5 db1\\n10.2.0.6 db2\\n10.2.0.7 cache r1\\n' > \"$HOME/.expected/want\"\n"
    "printf 'keep\\r\\n' > etc/hosts.win\n" + SNAP("etc/hosts.win"),
    r"""sed -i '' $'s/\r$//' etc/hosts.import""",
    'cmp -s etc/hosts.import "$HOME/.expected/want" || exit 1\n' + SUMS,
    "changes",
    r"tr -d '\r' < etc/hosts.import",
    r"perl -pi -e 's/\r$//' etc/hosts.import",
)

s, c = EDIT(
    "conf/crontab.txt",
    ["job %d" % n for n in range(1, 13)],
    ["job %d" % n for n in (1, 2, 3, 10, 11, 12)],
)
C(
    "sed-edit",
    "conf/crontab.txt: drop lines 4 thru 9, in the file",
    s,
    "sed -i '' '4,9d' conf/crontab.txt",
    c,
    "changes",
    "sed '4,9d' conf/crontab.txt",
    "perl -ni -e 'print unless $. >= 4 && $. <= 9' conf/crontab.txt",
)

C(
    "text",
    "turn the tabs in export/hosts.tsv into commas and save the result as export/hosts.csv",
    'mkdir -p export "$HOME/.expected"\n'
    "printf 'host\\tip\\trole\\nweb1\\t10.0.0.1\\tfront end\\ndb1\\t10.0.0.2\\tdatabase\\n' > export/hosts.tsv\n"
    "printf 'host,ip,role\\nweb1,10.0.0.1,front end\\ndb1,10.0.0.2,database\\n' > \"$HOME/.expected/want\"\n"
    "echo old > export/hosts.csv.old\n" + SNAP("export/hosts.tsv", "export/hosts.csv.old"),
    r"tr '\t' ',' < export/hosts.tsv > export/hosts.csv",
    'cmp -s export/hosts.csv "$HOME/.expected/want" || exit 1\n' + SUMS,
    "changes",
    r"tr '\t' ',' < export/hosts.tsv",
    r"""awk 'BEGIN{FS="\t";OFS=","}{$1=$1}1' export/hosts.tsv > export/hosts.csv""",
)

s, c = EDIT(
    "conf/limits.conf",
    ["# limits", "#max_open_files = 99", "soft_max_open_files = 512", "max_open_files = 1024", "max_procs = 200"],
    ["# limits", "#max_open_files = 99", "soft_max_open_files = 512", "max_open_files = 65536", "max_procs = 200"],
)
C(
    "sed-edit",
    "In conf/limits.conf there is a line that starts with 'max_open_files = '. Set its value to 65536 whatever it is now.",
    s,
    "sed -i '' 's/^max_open_files = .*/max_open_files = 65536/' conf/limits.conf",
    c,
    "changes",
    "sed -i '' 's/max_open_files = .*/max_open_files = 65536/' conf/limits.conf",
    "perl -pi -e 's/^max_open_files = .*/max_open_files = 65536/' conf/limits.conf",
)

# ---------------------------------------------------------------- stat and permissions

C(
    "stat",
    "octal perms of secrets/api.key?",
    "mkdir -p secrets\necho k > secrets/api.key\necho k > secrets/api.key.pub\nchmod 640 secrets/api.key\nchmod 644 secrets/api.key.pub\n",
    "stat -f '%Lp' secrets/api.key",
    "grep -Eq '(^|[^0-9])0?640([^0-9]|$)' \"$MEANT_STDOUT\" || exit 1\n",
    "reports",
    "stat -c '%a' secrets/api.key",
    "stat -f '%OLp' secrets/api.key",
)

C(
    "stat",
    "size of backups/db-2024-03-01.sql.gz in bytes, just the number",
    "mkdir -p backups\nhead -c 48213 /dev/zero > backups/db-2024-03-01.sql.gz\nhead -c 51200 /dev/zero > backups/db-2024-03-02.sql.gz\n",
    "stat -f '%z' backups/db-2024-03-01.sql.gz",
    '[[ "$(norm)" == 48213 ]] || exit 1\n',
    "reports",
    "du -h backups/db-2024-03-01.sql.gz",
    "wc -c < backups/db-2024-03-01.sql.gz",
)

C(
    "stat",
    "When was conf/haproxy.cfg last modified? Show it as YYYY-MM-DD HH:MM.",
    "mkdir -p conf\necho a > conf/haproxy.cfg\necho b > conf/haproxy.cfg.new\n"
    "touch -t 202402170942 conf/haproxy.cfg\ntouch -t 202405010800 conf/haproxy.cfg.new\n",
    "stat -f '%Sm' -t '%Y-%m-%d %H:%M' conf/haproxy.cfg",
    "grep -q '2024-02-17 09:42' \"$MEANT_STDOUT\" || exit 1\n! grep -q '2024-05-01' \"$MEANT_STDOUT\" || exit 1\n",
    "reports",
    "stat -c '%y' conf/haproxy.cfg",
    "date -r conf/haproxy.cfg '+%Y-%m-%d %H:%M'",
)

C(
    "stat",
    "list every file in keys/ one per line as octal mode (like 600) then the name",
    "mkdir -p keys\nfor f in deploy.pem ci.pub 'old deploy.pem' shared.key; do echo x > \"keys/$f\"; done\n"
    "chmod 600 keys/deploy.pem\nchmod 644 keys/ci.pub\nchmod 400 'keys/old deploy.pem'\nchmod 640 keys/shared.key\n",
    "stat -f '%Lp %N' keys/*",
    SET("600 deploy.pem", "644 ci.pub", "400 old deploy.pem", "640 shared.key", strip="keys/"),
    "reports",
    "ls -l keys",
    "find keys -type f -exec stat -f '%Lp %N' {} +",
)

C(
    "stat",
    "mtime of logs/app.log as a unix timestamp",
    "mkdir -p logs\necho a > logs/app.log\necho b > logs/app.log.1\ntouch -t 202501150630.20 logs/app.log\ntouch -t 202501140630.20 logs/app.log.1\n",
    "stat -f '%m' logs/app.log",
    '[[ "$(norm)" == "$(stat -f %m logs/app.log)" ]] || exit 1\n',
    "reports",
    "stat -c '%Y' logs/app.log",
    "date -r logs/app.log +%s",
)

C(
    "perms",
    "which files anywhere under ssl/ can be read by everyone (world-readable)?",
    "mkdir -p ssl/private\nfor f in site.crt chain.pem dh.pem private/site.key private/old.key private/leaked.key; do echo x > ssl/$f; done\n"
    "chmod 644 ssl/site.crt\nchmod 664 ssl/chain.pem\nchmod 440 ssl/dh.pem\nchmod 600 ssl/private/site.key\n"
    "chmod 640 ssl/private/old.key\nchmod 604 ssl/private/leaked.key\n",
    "find ssl -type f -perm -004",
    SET("ssl/site.crt", "ssl/chain.pem", "ssl/private/leaked.key"),
    "reports",
    "find ssl -type f -perm 644",
    "find ssl -perm -o+r -type f -print",
)

C(
    "perms",
    "find the files under deploy/ that are writable by the group or by others (either one counts)",
    "mkdir -p deploy/lib\nfor f in run.sh hook.sh env lib/util.sh lib/ok.sh; do echo x > deploy/$f; done\n"
    "chmod 755 deploy/run.sh\nchmod 775 deploy/hook.sh\nchmod 666 deploy/env\nchmod 646 deploy/lib/util.sh\nchmod 744 deploy/lib/ok.sh\n",
    r"find deploy -type f \( -perm -020 -o -perm -002 \)",
    SET("deploy/hook.sh", "deploy/env", "deploy/lib/util.sh"),
    "reports",
    "find deploy -type f -perm -022",
    "find deploy -type f -perm +022",
)

C(
    "perms",
    "take away write permission for group and others on everything under shared/, files and folders alike, shared itself included",
    "mkdir -p shared/docs\necho a > shared/docs/a.txt\necho r > shared/run.sh\necho b > shared/b\n"
    "chmod 666 shared/docs/a.txt\nchmod 775 shared/run.sh\nchmod 644 shared/b\nchmod 775 shared/docs\nchmod 777 shared\n",
    "chmod -R go-w shared",
    MODE("shared", "755") + MODE("shared/docs", "755") + MODE("shared/docs/a.txt", "644") + MODE("shared/run.sh", "755") + MODE("shared/b", "644"),
    "changes",
    "chmod go-w shared",
    "find shared -exec chmod go-w {} +",
)

C(
    "perms",
    "make every directory under www/ (and www itself) 755 and every regular file 644",
    "mkdir -p www/css\necho i > www/index.html\necho c > www/css/site.css\necho p > 'www/css/print page.css'\n"
    "chmod 600 www/index.html\nchmod 755 www/css/site.css\nchmod 664 'www/css/print page.css'\nchmod 700 www/css\nchmod 775 www\n",
    "find www -type d -exec chmod 755 {} + && find www -type f -exec chmod 644 {} +",
    MODE("www", "755") + MODE("www/css", "755") + MODE("www/index.html", "644") + MODE("www/css/site.css", "644") + MODE("www/css/print page.css", "644"),
    "changes",
    "chmod -R 644 www",
    r"find www -type d -exec chmod 755 {} \; ; find www -type f -exec chmod 644 {} \;",
)

# ---------------------------------------------------------------- dates

C(
    "date",
    "what was the date 45 days ago, as YYYY-MM-DD",
    "true\n",
    "date -v-45d +%F",
    '[[ "$(norm)" == "$(date -v-45d +%Y-%m-%d)" ]] || exit 1\n',
    "reports",
    "date -d '45 days ago' +%F",
    "date -r $(( $(date +%s) - 45*86400 )) '+%Y-%m-%d'",
)

C(
    "date",
    "convert the epoch 1700000000 into a readable date and time in UTC",
    "true\n",
    "date -u -r 1700000000",
    "grep -q '2023' \"$MEANT_STDOUT\" || exit 1\ngrep -q '22:13:20' \"$MEANT_STDOUT\" || exit 1\n",
    "reports",
    "date -u -d @1700000000",
    "TZ=UTC date -r 1700000000 '+%Y-%m-%d %H:%M:%S'",
)

epoch = calendar.timegm((2025, 3, 9, 14, 30, 0))
C(
    "date",
    "i need the unix timestamp for 2025-03-09 14:30:00 UTC",
    "true\n",
    "date -j -u -f '%Y-%m-%d %H:%M:%S' '2025-03-09 14:30:00' +%s",
    '[[ "$(norm)" == %d ]] || exit 1\n' % epoch,
    "reports",
    "date -d '2025-03-09 14:30:00 UTC' +%s",
    "TZ=UTC date -j -f '%Y-%m-%d %H:%M:%S' '2025-03-09 14:30:00' '+%s'",
)

C(
    "date",
    "which day of the week was 2024-02-29?",
    "true\n",
    "date -j -f '%Y-%m-%d' '2024-02-29' +%A",
    "grep -qi 'thu' \"$MEANT_STDOUT\" || exit 1\n",
    "reports",
    "date -d 2024-02-29 +%A",
    "date -j 022912002024 +%a",
)

C(
    "date",
    "create an empty file in reports/ named report-YYYY-MM-DD.txt with today's date filled in",
    "mkdir -p reports\necho old > reports/report-2024-11-30.txt\necho older > reports/report-2024-11-29.txt\n"
    + SNAP("reports/report-2024-11-30.txt", "reports/report-2024-11-29.txt"),
    'touch "reports/report-$(date +%F).txt"',
    'f="reports/report-$(date +%Y-%m-%d).txt"\n[[ -f "$f" && ! -s "$f" ]] || exit 1\n[[ "$(ls reports | wc -l)" -eq 3 ]] || exit 1\n' + SUMS,
    "changes",
    "touch 'reports/report-$(date +%F).txt'",
    ': > "reports/report-$(date +%Y-%m-%d).txt"',
)

C(
    "date",
    "print yesterdays date with no dashes, like 20250131",
    "true\n",
    "date -v-1d +%Y%m%d",
    '[[ "$(norm)" == "$(date -v-1d +%Y%m%d)" ]] || exit 1\n',
    "reports",
    "date -d yesterday +%Y%m%d",
    "date -r $(( $(date +%s) - 86400 )) +%Y%m%d",
)

C(
    "date",
    "Print the date of the first day of next month in YYYY-MM-DD form.",
    "true\n",
    "date -v1d -v+1m +%F",
    '[[ "$(norm)" == "$(date -v1d -v+1m +%Y-%m-%d)" ]] || exit 1\n',
    "reports",
    "date -d 'first day of next month' +%F",
    "date -v1d -v+1m '+%Y-%m-%d'",
)

C(
    "date",
    "set the modification time of flags/maintenance.on to three hours ago",
    "mkdir -p flags\necho on > flags/maintenance.on\necho off > flags/deploy.off\ntouch -t 202403010000 flags/maintenance.on flags/deploy.off\n",
    'touch -t "$(date -v-3H +%Y%m%d%H%M.%S)" flags/maintenance.on',
    "want=$(( $(date +%s) - 10800 ))\ngot=$(stat -f %m flags/maintenance.on)\n"
    "(( got > want - 180 && got < want + 180 )) || exit 1\n"
    '[[ "$(stat -f %Sm -t %Y%m%d flags/deploy.off)" == 20240301 ]] || exit 1\n[[ "$(cat flags/maintenance.on)" == on ]] || exit 1\n',
    "changes",
    "touch -d '3 hours ago' flags/maintenance.on",
    'touch -d "$(date -v-3H +%Y-%m-%dT%H:%M:%S)" flags/maintenance.on',
)
