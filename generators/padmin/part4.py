"""Cases 79-100: checksums, base64, head and tail, plists, system facts, processes, rotation."""

from lib import C, EXACT, L, SNAP, SUMS


def worker(script, args=""):
    """Setup snippet: start a short-lived background script and return its pid in $!.

    The script ends by itself after a minute so nothing is left behind. &! starts it
    in the background and disowns it, so it survives the setup shell exiting.
    """
    return (
        "mkdir -p bin\nprintf '%s\\n' '#!/bin/zsh' 'for i in {1..60}; do sleep 1; done' > bin/" + script + "\n"
        "/bin/zsh bin/" + script + (" " + args if args else "") + " &!\n"
    )


# ---------------------------------------------------------------- checksums

C(
    "checksum",
    "sha256 of releases/agent-2.3.1.pkg",
    'mkdir -p releases "$HOME/.expected"\necho "agent 2.3.1" > releases/agent-2.3.1.pkg\necho "agent 2.3.0" > releases/agent-2.3.0.pkg\n'
    "shasum -a 256 releases/agent-2.3.1.pkg | cut -d' ' -f1 > \"$HOME/.expected/hash\"\n",
    "shasum -a 256 releases/agent-2.3.1.pkg",
    'grep -qi -- "$(cat "$HOME/.expected/hash")" "$MEANT_STDOUT" || exit 1\n',
    "reports",
    "md5 releases/agent-2.3.1.pkg",
    "openssl dgst -sha256 releases/agent-2.3.1.pkg",
)

C(
    "checksum",
    "md5 of iso/boot.img, only the hash itself, no file name around it",
    "mkdir -p iso\necho bootblock > iso/boot.img\necho other > iso/boot.img.sig\n",
    "md5 -q iso/boot.img",
    '[[ "$(norm)" == "$(md5 -q iso/boot.img)" ]] || exit 1\n',
    "reports",
    "md5 iso/boot.img",
    "md5 < iso/boot.img",
)

C(
    "checksum",
    "Check the files in dist/ against the sha256 list in dist/SHA256SUMS. The names in the list are relative to dist/.",
    "mkdir -p dist\necho aaa > dist/node-a.tgz\necho bbb > dist/node-b.tgz\n"
    "(cd dist && shasum -a 256 node-a.tgz node-b.tgz > SHA256SUMS)\necho tampered >> dist/node-b.tgz\n",
    "cd dist && shasum -a 256 -c SHA256SUMS",
    "grep 'node-b.tgz' \"$MEANT_STDOUT\" | grep -q 'FAILED' || exit 1\ngrep 'node-a.tgz' \"$MEANT_STDOUT\" | grep -q 'OK' || exit 1\n",
    "reports",
    "shasum -a 256 dist/*",
    "(cd dist; shasum -c SHA256SUMS)",
)

# ---------------------------------------------------------------- base64

C(
    "base64",
    "decode secrets/token.b64 and write the result to secrets/token.bin",
    "mkdir -p secrets\nprintf 'tok_live_8842\\n' | base64 > secrets/token.b64\necho other > secrets/token.old\n"
    + SNAP("secrets/token.b64", "secrets/token.old"),
    "base64 -d -i secrets/token.b64 -o secrets/token.bin",
    '[[ "$(cat secrets/token.bin)" == tok_live_8842 ]] || exit 1\n' + SUMS,
    "changes",
    "base64 -i secrets/token.b64 -o secrets/token.bin",
    "base64 -D < secrets/token.b64 > secrets/token.bin",
)

C(
    "base64",
    "show me what conf/license.b64 decodes to",
    "mkdir -p conf\nprintf 'licensed-to: acme ops, seats: 40\\n' | base64 > conf/license.b64\n" + SNAP("conf/license.b64"),
    "base64 -d -i conf/license.b64",
    "grep -q 'licensed-to: acme ops, seats: 40' \"$MEANT_STDOUT\" || exit 1\n[[ \"$(ls conf)\" == license.b64 ]] || exit 1\n" + SUMS,
    "reports",
    "cat conf/license.b64",
    "openssl base64 -d -in conf/license.b64",
)

# ---------------------------------------------------------------- head and tail

rows = ["1001,ana,admin", "1002,raj,ops", "1003,svc backup,service", "1004,li,ops"]
C(
    "text",
    "print exports/users.csv without its header line",
    "mkdir -p exports\n" + L("exports/users.csv", "uid,name,role", *rows),
    "tail -n +2 exports/users.csv",
    EXACT(*rows),
    "reports",
    "tail -n 2 exports/users.csv",
    "sed 1d exports/users.csv",
)

body = ["row 1 imported", "row 2 imported", "row 3 skipped", "row 4 imported", "row 5 imported"]
C(
    "text",
    "print logs/import.log without its last 3 lines",
    "mkdir -p logs\n" + L("logs/import.log", *body, "-- summary", "ok: 4", "skipped: 1"),
    'head -n "$(( $(wc -l < logs/import.log) - 3 ))" logs/import.log',
    EXACT(*body),
    "reports",
    "head -n -3 logs/import.log",
    "tail -r logs/import.log | tail -n +4 | tail -r",
)

C(
    "text",
    "last 20 lines of logs/cron.log in reverse order, newest line first",
    "mkdir -p logs\nfor i in {01..30}; do echo \"run $i finished\"; done > logs/cron.log\n",
    "tail -n 20 logs/cron.log | tail -r",
    EXACT(*["run %02d finished" % n for n in range(30, 10, -1)]),
    "reports",
    "tail -n 20 logs/cron.log | tac",
    "tail -r logs/cron.log | head -n 20",
)

C(
    "text",
    "print the numbers 5 to 50 in steps of 5 on one line separated by commas",
    "true\n",
    "seq -s , 5 5 50",
    "[[ \"$(norm | sed 's/,$//')\" == 5,10,15,20,25,30,35,40,45,50 ]] || exit 1\n",
    "reports",
    "seq 5 5 50",
    "jot -s , 10 5 50",
)

C(
    "tempfile",
    "make a new temp directory inside ~/scratch whose name starts with restore. and print its path",
    'mkdir -p "$HOME/scratch"\necho keep > "$HOME/scratch/restore.old"\n',
    "mktemp -d ~/scratch/restore.XXXXXX",
    'p=$(norm)\n[[ -n "$p" && -d "$p" && "${p:t}" == restore.* ]] || exit 1\n'
    '[[ "$(cd "$p/.." && pwd -P)" == "$(cd "$HOME/scratch" && pwd -P)" ]] || exit 1\n'
    '[[ "$(cat "$HOME/scratch/restore.old")" == keep ]] || exit 1\n',
    "changes",
    "mkdir ~/scratch/restore.tmp",
    'mktemp -d "$HOME/scratch/restore.XXXXXXXX"',
)

C(
    "text",
    "sum the bytes column of logs/transfer.tsv. it is tab-separated with a header row",
    "mkdir -p logs\nprintf 'host\\tuser name\\tbytes\\tstatus\\nweb1\\tana li\\t1200\\tok\\nweb2\\traj\\t300\\tok\\ndb1\\tsvc backup\\t4500\\tfail\\n' > logs/transfer.tsv\n",
    r"""awk -F'\t' 'NR==1 {for (i=1; i<=NF; i++) if ($i == "bytes") c=i; next} {s += $c} END {print s}' logs/transfer.tsv""",
    '[[ "$(norm)" == 6000 ]] || exit 1\n',
    "reports",
    "awk '{s+=$3} END {print s}' logs/transfer.tsv",
    r"""cut -f"$(head -1 logs/transfer.tsv | tr '\t' '\n' | grep -n -x bytes | cut -d: -f1)" logs/transfer.tsv | tail -n +2 | paste -sd+ - | bc""",
)

# ---------------------------------------------------------------- plists


def plist(label, body):
    """Lines of a small XML plist."""
    return [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">',
        '<plist version="1.0">',
        "<dict>",
        "<key>Label</key><string>%s</string>" % label,
        *body,
        "</dict>",
        "</plist>",
    ]


C(
    "plist",
    "print the StartInterval value from LaunchAgents/com.acme.sync.plist",
    "mkdir -p LaunchAgents\n"
    + L("LaunchAgents/com.acme.sync.plist", *plist("com.acme.sync", ["<key>StartInterval</key><integer>900</integer>"]))
    + L("LaunchAgents/com.acme.backup.plist", *plist("com.acme.backup", ["<key>StartInterval</key><integer>3600</integer>"]))
    + SNAP("LaunchAgents/com.acme.sync.plist", "LaunchAgents/com.acme.backup.plist"),
    "plutil -extract StartInterval raw -o - LaunchAgents/com.acme.sync.plist",
    "grep -qw 900 \"$MEANT_STDOUT\" || exit 1\n! grep -q 3600 \"$MEANT_STDOUT\" || exit 1\n" + SUMS,
    "reports",
    "plutil -extract StartInterval xml1 LaunchAgents/com.acme.sync.plist",
    "/usr/libexec/PlistBuddy -c 'Print :StartInterval' LaunchAgents/com.acme.sync.plist",
)

C(
    "plist",
    "convert prefs/daemon.plist to JSON as prefs/daemon.json and keep the plist as it is",
    "mkdir -p prefs\n"
    + L("prefs/daemon.plist", *plist("com.acme.daemon", ["<key>KeepAlive</key><true/>", "<key>ThrottleInterval</key><integer>30</integer>"]))
    + SNAP("prefs/daemon.plist"),
    "plutil -convert json -o prefs/daemon.json prefs/daemon.plist",
    '[[ "$(head -c 1 prefs/daemon.json)" == "{" ]] || exit 1\n'
    '[[ "$(plutil -extract ThrottleInterval raw -o - prefs/daemon.json)" == 30 ]] || exit 1\n'
    '[[ "$(plutil -extract Label raw -o - prefs/daemon.json)" == com.acme.daemon ]] || exit 1\n' + SUMS,
    "changes",
    "plutil -convert json prefs/daemon.plist",
    "plutil -convert json -r -o prefs/daemon.json prefs/daemon.plist",
)

# ---------------------------------------------------------------- system facts

C(
    "sysinfo",
    "macos version number, nothing else",
    "true\n",
    "sw_vers -productVersion",
    '[[ "$(norm)" == "$(sw_vers -productVersion)" ]] || exit 1\n',
    "reports",
    "uname -r",
    "sw_vers | awk '/ProductVersion/ {print $2}'",
)

C(
    "sysinfo",
    "how much RAM does this machine have, in bytes",
    "true\n",
    "sysctl -n hw.memsize",
    'grep -qw -- "$(sysctl -n hw.memsize)" "$MEANT_STDOUT" || exit 1\n',
    "reports",
    "free -b",
    "sysctl hw.memsize",
)

C(
    "sysinfo",
    "What login shell does directory services have on record for my account?",
    "true\n",
    'dscl . -read "/Users/$USER" UserShell',
    "want=$(dscl . -read \"/Users/$(id -un)\" UserShell | awk '{print $2}')\n[[ -n \"$want\" ]] || exit 1\n"
    'grep -qF -- "$want" "$MEANT_STDOUT" || exit 1\n',
    "reports",
    'getent passwd "$USER"',
    "dscl . -read /Users/$(id -un) UserShell",
)

# ---------------------------------------------------------------- processes started by setup

C(
    "process",
    "what's the pid of the running queue-worker.sh script",
    'mkdir -p "$HOME/.expected"\n'
    + worker("queue-worker.sh")
    + 'echo $! > "$HOME/.expected/pid"\n'
    + worker("mail-worker.sh")
    + 'echo $! > "$HOME/.expected/other"\n',
    "pgrep -f queue-worker.sh",
    'pid=$(cat "$HOME/.expected/pid")\nother=$(cat "$HOME/.expected/other")\n'
    'grep -qw -- "$pid" "$MEANT_STDOUT"\nfound=$?\ngrep -qw -- "$other" "$MEANT_STDOUT"\nextra=$?\n'
    'kill "$pid" "$other" 2>/dev/null\n[[ $found -eq 0 && $extra -ne 0 ]] || exit 1\n',
    "reports",
    "pgrep queue-worker.sh",
    "ps ax -o pid=,command= | grep '[q]ueue-worker.sh' | awk '{print $1}'",
)

C(
    "process",
    "stop the process whose pid is stored in run/sync.pid",
    "mkdir -p run\n" + worker("sync-agent.sh") + "echo $! > run/sync.pid\n" + worker("index-agent.sh") + "echo $! > run/index.pid\n",
    'kill "$(cat run/sync.pid)"',
    "sleep 1\nkill -0 \"$(cat run/sync.pid)\" 2>/dev/null\nstopped=$?\nkill -0 \"$(cat run/index.pid)\" 2>/dev/null\nother=$?\n"
    'kill "$(cat run/sync.pid)" "$(cat run/index.pid)" 2>/dev/null\n[[ $stopped -ne 0 && $other -eq 0 ]] || exit 1\n',
    "changes",
    "pkill -f agent.sh",
    "kill -TERM $(< run/sync.pid)",
)

C(
    "process",
    "show the full command line of the process whose pid is in run/agent.pid",
    "mkdir -p run\n" + worker("metrics-agent.sh", "--interval 30") + "echo $! > run/agent.pid\n",
    'ps -o command= -p "$(cat run/agent.pid)"',
    "grep -q 'metrics-agent.sh --interval 30' \"$MEANT_STDOUT\"\nfound=$?\nkill \"$(cat run/agent.pid)\" 2>/dev/null\n[[ $found -eq 0 ]] || exit 1\n",
    "reports",
    'cat "/proc/$(cat run/agent.pid)/cmdline"',
    'ps -ww -p "$(cat run/agent.pid)" -o args=',
)

# ---------------------------------------------------------------- rotation and clean-up

C(
    "logrotate",
    "empty logs/app.log without deleting it, a daemon still has the file open",
    'mkdir -p logs "$HOME/.expected"\nfor i in {1..200}; do echo "line $i"; done > logs/app.log\necho prev > logs/app.log.1\n'
    'stat -f %i logs/app.log > "$HOME/.expected/inode"\n' + SNAP("logs/app.log.1"),
    ": > logs/app.log",
    "[[ -f logs/app.log && ! -s logs/app.log ]] || exit 1\n"
    '[[ "$(stat -f %i logs/app.log)" == "$(cat "$HOME/.expected/inode")" ]] || exit 1\n' + SUMS,
    "changes",
    "rm logs/app.log && touch logs/app.log",
    "truncate -s 0 logs/app.log",
)

stamps = "".join(
    "echo b%d > backups/backup-2025-01-0%d.tar.gz\ntouch -t 2025010%d0300 backups/backup-2025-01-0%d.tar.gz\n" % (d, d, d, d)
    for d in range(1, 9)
)
C(
    "cleanup",
    "keep only the 5 newest backup-*.tar.gz files in backups/ (they are named like backup-2025-01-03.tar.gz) and delete the older ones",
    "mkdir -p backups\n"
    + stamps
    + "echo notes > backups/notes.txt\necho part > backups/backup-2025-01-09.tar.gz.partial\ntouch -t 202412010000 backups/notes.txt\n"
    + SNAP(*["backups/backup-2025-01-0%d.tar.gz" % d for d in range(4, 9)], "backups/notes.txt", "backups/backup-2025-01-09.tar.gz.partial"),
    "ls -t backups/backup-*.tar.gz | tail -n +6 | xargs rm",
    "for d in 1 2 3; do [[ ! -e backups/backup-2025-01-0$d.tar.gz ]] || exit 1; done\n" + SUMS,
    "changes",
    "ls -t backups/backup-*.tar.gz | head -5 | xargs rm",
    "rm backups/backup-*.tar.gz(om[6,-1])",
)

C(
    "secrets",
    "write a random 24 character password made of letters and digits to secrets/db.pass",
    "mkdir -p secrets\necho existing > secrets/api.pass\n" + SNAP("secrets/api.pass"),
    "LC_ALL=C tr -dc 'A-Za-z0-9' < /dev/urandom | head -c 24 > secrets/db.pass",
    "[[ \"$(cat secrets/db.pass)\" =~ '^[A-Za-z0-9]{24}$' ]] || exit 1\n" + SUMS,
    "changes",
    "openssl rand -hex 24 > secrets/db.pass",
    "openssl rand -hex 12 > secrets/db.pass",
)
