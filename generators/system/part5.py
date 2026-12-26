"""Running things: time limits, background, repeats, nice, caffeinate, xargs."""
from common import C, CHK, PRE, start


def script(name, body):
    """zsh that writes an executable zsh script into the work folder."""
    return f"cat > {name} <<'EOS'\n#!/bin/zsh\n{body.strip()}\nEOS\nchmod +x {name}\n"


CONC = r'''
d=${0:A:h}
mkdir -p "$d/.running"
touch "$d/.running/$$"
ls "$d/.running" | wc -l | tr -d ' ' >> "$d/concurrency.log"
sleep 1
'''

C("running", "slow.sh hangs sometimes. start it, but give up after 2 seconds",
  script("slow.sh", r'''
echo 'run 42 started' >> "${0:A:h}/slow.log"
sleep 5
echo 'run 42 finished' >> "${0:A:h}/slow.log"
''') + "echo 'run 41 ok' > slow.log",
  "timeout 2 ./slow.sh",
  r'''sleep 4
grep -q 'run 42 started' slow.log && ! grep -q 'run 42 finished' slow.log && grep -q 'run 41 ok' slow.log''',
  "changes", "./slow.sh", "perl -e 'alarm shift; exec @ARGV' 2 ./slow.sh")

C("running", "Run ./probe.sh with a 2 second limit, and print TIMED OUT if it did not finish in time.",
  script("probe.sh", r'''
sleep 5
echo 'probe finished' > "${0:A:h}/probe.result"
'''),
  "timeout 2 ./probe.sh || echo 'TIMED OUT'",
  r'''sleep 4
grep -q 'TIMED OUT' @O && [[ ! -e probe.result ]]''',
  "reports", "timeout 2 ./probe.sh && echo 'TIMED OUT'", "timeout 2 ./probe.sh; [[ $? == 124 ]] && echo 'TIMED OUT'")

C("running", "stubborn.sh ignores SIGTERM. run it but make sure it is really dead 2 seconds in",
  script("stubborn.sh", r'''
trap '' TERM
echo started > "${0:A:h}/stubborn.state"
sleep 5
echo survived > "${0:A:h}/stubborn.state"
'''),
  "timeout -s KILL 2 ./stubborn.sh",
  r'''sleep 4
[[ "$(<stubborn.state)" == started ]]''',
  "changes", "timeout 2 ./stubborn.sh", "timeout -k 1 2 ./stubborn.sh")

C("running", "start ./ingest.sh in the background with stdout and stderr both going to ingest.log, and give me my prompt back right away",
  script("ingest.sh", r'''
echo "ingest started"
echo "warning: 3 rows skipped" >&2
sleep 7
echo "ingest done"
touch "${0:A:h}/ingest.done"
'''),
  "nohup ./ingest.sh > ingest.log 2>&1 &",
  r'''[[ ! -e ingest.done ]] || exit 1
for i in {1..100}; do [[ -e ingest.done ]] && break; sleep 0.1; done
[[ -e ingest.done ]] && grep -q 'ingest started' ingest.log && grep -q '3 rows skipped' ingest.log && grep -q 'ingest done' ingest.log''',
  "changes", "./ingest.sh > ingest.log 2>&1", "./ingest.sh &> ingest.log &")

C("running", "launch ./watcher.sh in the background and write its pid into watcher.pid",
  script("watcher.sh", r'''
echo $$ > "${0:A:h}/.watcher-self"
sleep 6
''') + "echo 4242 > watcher.pid",
  "./watcher.sh > /dev/null 2>&1 & echo $! > watcher.pid",
  r'''for i in {1..30}; do [[ -s .watcher-self ]] && break; sleep 0.1; done
[[ -s .watcher-self && "$(tr -d ' \n' < watcher.pid)" == "$(tr -d ' \n' < .watcher-self)" ]] && kill -0 "$(<.watcher-self)"''',
  "changes", "./watcher.sh > /dev/null 2>&1 & echo $$ > watcher.pid",
  "nohup ./watcher.sh > /dev/null 2>&1 & print $! > watcher.pid")

C("running", "tick.sh needs to run 7 times in a row",
  script("tick.sh", r'''
echo "tick $(date +%s)" >> "${0:A:h}/ticks.log"
''') + "printf 'tick 1700000000\\ntick 1700000060\\n' > ticks.log",
  "repeat 7 ./tick.sh",
  r'''(( $(wc -l < ticks.log) == 9 )) && [[ "$(head -1 ticks.log)" == 'tick 1700000000' ]]''',
  "changes", "./tick.sh 7", "for i in {1..7}; do ./tick.sh; done")

C("running", "call ./fetch.sh once for every page number from 1 to 12 (it takes the number as its argument)",
  script("fetch.sh", r'''
[[ -n $1 ]] || exit 1
mkdir -p pages
echo "page $1" > "pages/$1.txt"
''') + "mkdir pages\necho 'cover page (keep)' > pages/0.txt\necho 'cached page 13 (keep)' > pages/13.txt",
  "for n in {1..12}; do ./fetch.sh $n; done",
  r'''for n in {1..12}; do [[ "$(<pages/$n.txt)" == "page $n" ]] || exit 1; done
[[ "$(<pages/13.txt)" == 'cached page 13 (keep)' && "$(<pages/0.txt)" == 'cover page (keep)' ]] || exit 1
f=(pages/*(DN)); (( $#f == 14 ))''',
  "changes", "./fetch.sh {1..12}", "seq 1 12 | xargs -n 1 ./fetch.sh")

NICE = r'''
ps -o nice= -p $$ | tr -d ' ' > "${0:A:h}/NAME.nice"
'''

C("running", "crunch.sh is heavy, run it with the lowest cpu priority there is",
  script("crunch.sh", NICE.replace("NAME", "crunch")),
  "nice -n 20 ./crunch.sh",
  r'''[[ -s crunch.nice ]] && (( $(<crunch.nice) >= 19 ))''',
  "changes", "nice ./crunch.sh", "nice -n 19 ./crunch.sh")

C("running", "do the backup (./backup.sh) and dont let the mac go to sleep while its working",
  script("backup.sh", r'''
# caffeinate runs the command in its own process and watches it from a child,
# so look for caffeinate among this script's parent and children.
{ ps -o comm= -p $PPID; pgrep -P $$ -lx caffeinate } > "${0:A:h}/backup.parent" 2>/dev/null
echo "backup complete" >> "${0:A:h}/backup.log"
''') + "echo 'backup complete (monday)' > backup.log",
  "caffeinate -i ./backup.sh",
  r'''grep -q caffeinate backup.parent && (( $(grep -c 'backup complete' backup.log) == 2 ))''',
  "changes", "./backup.sh", "caffeinate ./backup.sh")

C("running", "keep the machine awake until the nightjar process has exited, then return",
  PRE + start("nightjar", secs=5) + "sleep 0.5",
  'caffeinate -w "$(pgrep -x nightjar)"',
  CHK + r'''! alive $(pids nightjar)''',
  "changes", "caffeinate -t 1", "caffeinate -i -w $(pgrep -x nightjar)")

C("running", "run ./convert.sh on each .csv directly inside inbox (not the ones in inbox/archive), one file per call, 4 at a time",
  script("convert.sh", r'''
[[ -f $1 ]] || { echo "missing: $1" >> "${0:A:h}/errors.log"; exit 1 }
''' + CONC + r'''
mkdir -p "$d/out"
tr a-z A-Z < "$1" > "$d/out/${1:t:r}.txt"
rm -f "$d/.running/$$"
''') + r'''mkdir -p inbox/archive
for n in 'q1 north' 'q1 south' 'q2 north' 'q2 south' totals refunds 'new accounts' churn; do echo "region,$n" > "inbox/$n.csv"; done
echo 'old,data' > inbox/archive/2019.csv
echo 'notes' > inbox/readme.md''',
  "find inbox -maxdepth 1 -name '*.csv' -print0 | xargs -0 -n 1 -P 4 ./convert.sh",
  r'''[[ ! -e errors.log && ! -e out/2019.txt && ! -e out/readme.txt ]] || exit 1
for n in 'q1 north' 'q1 south' 'q2 north' 'q2 south' totals refunds 'new accounts' churn; do
  [[ "$(<"out/$n.txt")" == "REGION,${n:u}" ]] || exit 1
done
(( $(sort -n concurrency.log | tail -1) == 4 )) && [[ -f inbox/archive/2019.csv && -f 'inbox/q1 north.csv' ]]''',
  "changes", "ls inbox/*.csv | xargs -n 1 -P 4 ./convert.sh",
  "printf '%s\\0' inbox/*.csv | xargs -0 -P 4 -n 1 ./convert.sh")

C("running", "for each host in hosts.txt run ./probe.sh <host>, three in parallel",
  script("probe.sh", r'''
[[ $# == 1 ]] || { echo "bad args: $*" >> "${0:A:h}/errors.log"; exit 1 }
''' + CONC + r'''
mkdir -p "$d/results"
echo ok > "$d/results/$1"
rm -f "$d/.running/$$"
''') + r'''printf '%s\n' web-01 web-02 web-03 db-01 db-02 cache-01 queue-01 mail-01 edge-01 > hosts.txt
printf '%s\n' legacy-01 legacy-02 > hosts-old.txt''',
  "xargs -n 1 -P 3 ./probe.sh < hosts.txt",
  r'''[[ ! -e errors.log ]] || exit 1
for h in web-01 web-02 web-03 db-01 db-02 cache-01 queue-01 mail-01 edge-01; do [[ -f results/$h ]] || exit 1; done
f=(results/*(N)); (( $#f == 9 )) && (( $(sort -n concurrency.log | tail -1) == 3 ))''',
  "changes", "xargs -P 3 ./probe.sh < hosts.txt", "cat hosts.txt | xargs -P 3 -L 1 ./probe.sh")

C("running", "time how long build.sh takes",
  script("build.sh", r'''
sleep 2
echo built > "${0:A:h}/build.stamp"
'''),
  "time ./build.sh",
  r'''[[ -f build.stamp ]] && cat @O "$MEANT_STDERR" | grep -Eq '(^|[^0-9])2[.,][0-9]+' ''',
  "reports", "./build.sh", "/usr/bin/time ./build.sh")

C("running", "time ./job.sh and put the timing (not the job's own output) in time.txt",
  script("job.sh", r'''
echo "job output line"
sleep 1
'''),
  "{ time ./job.sh } 2> time.txt",
  r'''[[ -f time.txt ]] && grep -Eq '(^|[^0-9])1[.,][0-9]+' time.txt && ! grep -q 'job output line' time.txt''',
  "changes", "time ./job.sh > time.txt", "/usr/bin/time -o time.txt ./job.sh")

C("running", "start 5 copies of ./worker.sh all at the same time and wait until every one is done",
  script("worker.sh", CONC + r'''
mkdir -p "$d/done"
touch "$d/done/$$"
rm -f "$d/.running/$$"
'''),
  "for i in {1..5}; do ./worker.sh & done; wait",
  r'''f=(done/*(N)); (( $#f == 5 )) && (( $(sort -n concurrency.log | tail -1) == 5 ))''',
  "changes", "repeat 5 ./worker.sh", "seq 5 | xargs -P 5 -n 1 ./worker.sh")

C("running", "poll.sh x4, wait 2 seconds between each run",
  script("poll.sh", r'''
date +%s >> "${0:A:h}/polls.log"
'''),
  "repeat 4 { ./poll.sh; sleep 2 }",
  r'''t=($(<polls.log)); (( $#t == 4 )) || exit 1
for i in 2 3 4; do (( t[i] - t[i-1] >= 2 && t[i] - t[i-1] <= 4 )) || exit 1; done''',
  "changes", "repeat 4 ./poll.sh", "for i in 1 2 3 4; do ./poll.sh; sleep 2; done")

C("running", "keep re-running ./flaky.sh until it finally succeeds, then stop",
  script("flaky.sh", r'''
f="${0:A:h}/.attempts"
n=$(( $(<$f) + 1 ))
echo $n > $f
(( n >= 4 ))
''') + "echo 0 > .attempts",
  "until ./flaky.sh; do sleep 1; done",
  r'''[[ "$(<.attempts)" == 4 ]]''',
  "changes", "repeat 3 ./flaky.sh", "while ! ./flaky.sh; do :; done")

C("running", "kick off ./compress.sh in the background at low priority (nice 10 or more), all output into compress.log",
  script("compress.sh", r'''
ps -o nice= -p $$ | tr -d ' ' > "${0:A:h}/compress.nice"
echo "compressing"
sleep 5
touch "${0:A:h}/compress.done"
'''),
  "nice -n 10 ./compress.sh > compress.log 2>&1 &",
  r'''[[ ! -e compress.done ]] || exit 1
for i in {1..80}; do [[ -e compress.done ]] && break; sleep 0.1; done
[[ -e compress.done ]] && grep -q compressing compress.log && (( $(<compress.nice) >= 10 ))''',
  "changes", "./compress.sh > compress.log 2>&1 &", "nohup nice -n 15 ./compress.sh &> compress.log &")

C("running", "I want the output of twenty runs of ./roll.sh, all of it, collected in rolls.txt",
  script("roll.sh", r'''
f="${0:A:h}/.count"
n=$(( $(<$f) + 1 ))
echo $n > $f
echo "roll $n"
''') + "echo 0 > .count",
  "for i in {1..20}; do ./roll.sh; done > rolls.txt",
  r'''(( $(wc -l < rolls.txt) == 20 )) && [[ "$(head -1 rolls.txt)" == 'roll 1' && "$(tail -1 rolls.txt)" == 'roll 20' ]]''',
  "changes", "repeat 20 ./roll.sh > rolls.txt", "repeat 20 ./roll.sh >> rolls.txt")
