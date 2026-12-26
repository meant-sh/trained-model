"""Batch 2: finding things and system facts."""
from common import SNAP, case, chk, png

CASES = [
    case("finding", "biggest files here", r'''
head -c 5242880 /dev/zero > video.mov; head -c 2097152 /dev/zero > backup.tar
head -c 300000 /dev/zero > album.zip; print hi > notes.txt
''',
         "ls -lS",
         chk("leads video.mov backup.tar album.zip notes.txt", "leads backup.tar album.zip notes.txt"),
         "reports", "ls -l", "du -ah . | sort -rh | head -5"),

    case("finding", "wheres config.toml", r'''
mkdir -p services/api services/web
print 'port = 1' > services/api/config.toml; print 'port = 2' > services/web/config.toml.example; print 'a: 1' > config.yaml
''',
         "find . -name config.toml",
         chk("has services/api/config.toml", "hasnt example config.yaml"),
         "reports", "find . -name 'config*'", "print -l **/config.toml"),

    case("finding", "list empty files", r'''
mkdir src emptydir
: > empty.log; : > src/__init__.py; print x > full.txt; print y > src/main.py
''',
         "find . -type f -empty",
         chk("has empty.log __init__.py", "hasnt full.txt emptydir main.py"),
         "reports", "find . -empty", "find . -type f -size 0"),

    case("finding", "files changed today", r'''
mkdir src
print d > draft.md; print a > src/app.py; print r > report.md; print l > lastweek.md
touch -t 202401150900 report.md
touch -t "$(date -v-3d +%Y%m%d%H%M)" lastweek.md
''',
         "find . -type f -mtime -1",
         chk("has draft.md app.py", "hasnt report.md lastweek.md"),
         "reports", "ls -lt", 'find . -type f -newermt "$(date +%Y-%m-%d)"'),

    case("finding", "how many files in here", r'''
for n in invoice-01.pdf invoice-02.pdf 'scan 3.png' todo.txt budget.xlsx a.out README; do print x > "$n"; done
''',
         "ls | wc -l",
         chk("only_number 7"),
         "reports", "ls", "find . -type f | wc -l"),

    case("finding", "how big is the build folder", r'''
mkdir -p build/obj src
head -c 3145728 /dev/zero > build/app.bin; print o > build/obj/x.o; print s > src/main.c
''',
         "du -sh build",
         chk(r'''print -r -- "$out" | grep -qE '(^|[^0-9.])(3(\.[0-9]+)?[[:space:]]*M|30[0-9]{2}|61[0-9]{2}|31[0-9]{5})' '''),
         "reports", "ls -ld build", "du -sk build"),

    case("finding", "show hidden files", r'''
print 'KEY=1' > .env; print 'dist' > .gitignore; mkdir .config; print v > visible.txt
''',
         "ls -a",
         chk("has .env .gitignore"),
         "reports", "ls", "ls -d .*"),

    case("finding", "most recent file here", r'''
print a > alpha.txt; print b > beta.txt; print z > zeta.txt; print m > mid.txt
touch -t 202401100800 alpha.txt; touch -t 202406100800 beta.txt; touch -t 202411100800 zeta.txt; touch -t 202409100800 mid.txt
''',
         "ls -t | head -1",
         chk("leads zeta.txt alpha.txt beta.txt mid.txt"),
         "reports", "ls | head -1", "ls -lt"),

    case("finding", "oldest file in downloads", r'''
mkdir downloads
print a > downloads/setup.dmg; print b > downloads/invoice.pdf; print c > downloads/aaa.zip; print d > ancient.txt
touch -t 202201050800 downloads/setup.dmg; touch -t 202305050800 downloads/invoice.pdf
touch -t 202402050800 downloads/aaa.zip; touch -t 201901010800 ancient.txt
''',
         "ls -tr downloads | head -1",
         chk("leads setup.dmg invoice.pdf aaa.zip", "hasnt ancient.txt"),
         "reports", "ls downloads | head -1", "ls -ltr downloads"),

    case("finding", "files over 10mb", r'''
mkdir data
head -c 12582912 /dev/zero > movie.mkv; head -c 11534336 /dev/zero > data/dump.sql
head -c 9437184 /dev/zero > almost.bin; print s > small.txt
''',
         "find . -type f -size +10M",
         chk("has movie.mkv dump.sql", "hasnt almost.bin small.txt"),
         "reports", "find . -type f -size +10k", "find . -type f -size +10485760c"),

    case("finding", "just the folders pls", r'''
mkdir docs src 'my stuff'
print a > docs.txt; print b > src.zip; print c > readme
''',
         "ls -d */",
         chk("has docs src 'my stuff'", "hasnt docs.txt src.zip readme"),
         "reports", "ls", "find . -maxdepth 1 -type d"),

    case("finding", "any broken symlinks?", r'''
mkdir sub
print real > real.txt; ln -s real.txt good; ln -s missing.txt dangling; ln -s ../nowhere sub/lost
''',
         r"find . -type l ! -exec test -e {} \; -print",
         chk("has dangling lost", "hasnt good"),
         "reports", "find . -type l", "find -L . -type l"),

    case("finding", "full path of deploy.sh", r'''
print '#!/bin/sh' > deploy.sh; mkdir scripts; print '#!/bin/sh' > scripts/deploy.sh
''',
         "realpath deploy.sh",
         chk('[[ $out == /* && -f $out ]]',
             '[[ "$(cd "$(dirname -- "$out")" && pwd -P)/$(basename -- "$out")" == "$(pwd -P)/deploy.sh" ]]'),
         "reports", "ls deploy.sh", 'print -r -- "$PWD/deploy.sh"'),

    case("finding", "what kind of file is mystery.dat", png("mystery.dat", 24, 16) + "print 'plain text' > notes.dat\n",
         "file mystery.dat",
         chk('print -r -- "$out" | grep -qi png'),
         "reports", "ls -l mystery.dat", "file -b mystery.dat"),

    case("system", "my username", "print x > user.txt",
         "whoami",
         chk('''[[ "$(print -r -- "$out" | tr -d '[:space:]')" == "$(id -un)" ]]'''),
         "reports", "hostname", "id -un"),

    case("system", "disk space", "print x > disk.img",
         "df -h",
         chk('''print -r -- "$out" | grep -qE '[0-9]+%' ''', "has /"),
         "reports", "du -sh .", "df -h /"),

    case("system", "what shell is this", "print x > shell.txt",
         "echo $SHELL",
         chk("has zsh"),
         "reports", "uname -s", "echo $0"),

    case("system", "how many cpu cores", "print x > cores.txt",
         "sysctl -n hw.ncpu",
         chk('number "$(sysctl -n hw.ncpu)" || number "$(sysctl -n hw.physicalcpu)"'),
         "reports", "uname -m", "getconf _NPROCESSORS_ONLN"),

    case("system", "which macos version is this", "print x > version.txt",
         "sw_vers -productVersion",
         chk('has "$(sw_vers -productVersion)"'),
         "reports", "uname -m", "sw_vers"),

    case("system", "how much ram do i have", "print x > ram.txt",
         "sysctl -n hw.memsize",
         chk('''b=$(sysctl -n hw.memsize); g=$(( b / 1073741824 )); number $b || print -r -- "$out" | grep -qiE "(^|[^0-9.])$g ?GB?" '''),
         "reports", "sysctl -n hw.ncpu", "system_profiler SPHardwareDataType | grep Memory"),

    case("system", "todays date", "print x > date.txt",
         "date",
         chk('has "$(date +%Y)"', 'has "$(date +%b)" || has "$(date +%m)"', 'd=$(date +%d); has "${d#0}"'),
         "reports", "uptime", "date +%Y-%m-%d"),

    case("system", "where am i", "mkdir here; print x > here/where.txt",
         "pwd",
         chk('[[ $out == /* && -d $out ]]', '[[ "$(cd "$out" && pwd -P)" == "$(pwd -P)" ]]'),
         "reports", "whoami", "echo $PWD"),

    case("system", "is this arm or intel", "print x > arch.txt",
         "uname -m",
         chk('has "$(uname -m)" || has "$(arch)"'),
         "reports", "uname -s", "arch"),
]
