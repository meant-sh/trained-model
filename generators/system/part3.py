"""Processes that the setup starts in the background."""
from common import C, CHK, PRE, start, watchdog

C("processes", "is tidewatch running? give me its pid",
  PRE + start("tidewatch") + "echo 'interval=30' > tidewatch.conf\nsleep 0.5",
  "pgrep -x tidewatch",
  CHK + r'''grep -qw -- "$(pids tidewatch)" @O''',
  "reports", "pidof tidewatch", "ps -axo pid=,comm= | awk '$2 ~ /\\/tidewatch$/ {print $1}'")

C("processes", "pid of the quillsync process. only quillsync itself, not quillsync-agent",
  PRE + start("quillsync") + start("quillsync-agent") + "sleep 0.5",
  "pgrep -x quillsync",
  CHK + r'''grep -qw -- "$(pids quillsync)" @O && ! grep -qw -- "$(pids quillsync-agent)" @O''',
  "reports", "pgrep quillsync", "ps -axo pid=,comm= | grep '/quillsync$'")

C("processes", "How long has the mossindex process been running?",
  PRE + start("mossindex") + 'date +%s > "$HOME/.expected/start"\nsleep 3',
  'ps -o etime= -p "$(pgrep -x mossindex)"',
  r'''s=$(<"$HOME/.expected/start"); el=$(( $(date +%s) - s ))
grep -qF -- "$(date -r $s +%H:%M)" @O && exit 0
grep -qF -- "$(date -r $s +%l:%M | tr -d ' ')" @O && exit 0
for t in $(grep -Eo '[0-9]+:[0-9]{2}(:[0-9]{2})?' @O); do
  parts=(${(s.:.)t})
  if (( $#parts == 2 )); then v=$(( 10#${parts[1]}*60 + 10#${parts[2]} ))
  else v=$(( 10#${parts[1]}*3600 + 10#${parts[2]}*60 + 10#${parts[3]} )); fi
  (( v >= 2 && v <= el + 1 && v >= el - 30 )) && exit 0
done
exit 1''',
  "reports", "ps -o time= -p $(pgrep -x mossindex)", "ps -o lstart= -p $(pgrep -x mossindex)")

C("processes", "stop the pebblecache process (leave pebblecached alone, thats a different thing)",
  PRE + start("pebblecache") + start("pebblecached") + "sleep 0.5",
  "pkill -x pebblecache",
  CHK + r'''gone $(pids pebblecache) && alive $(pids pebblecached)''',
  "changes", "pkill pebblecache", "killall pebblecache")

C("processes", "kill the process whose pid is stored in run/fernrelay.pid",
  PRE + start("fernrelay", n=2) + r'''mkdir run
sed -n 1p "$HOME/.expected/fernrelay.pids" > run/fernrelay.pid
sed -n 2p "$HOME/.expected/fernrelay.pids" > run/fernrelay-standby.pid
sleep 0.5''',
  'kill "$(cat run/fernrelay.pid)"',
  CHK + r'''p=($(pids fernrelay))
gone $p[1] && alive $p[2] && [[ -f run/fernrelay-standby.pid ]]''',
  "changes", "pkill -x fernrelay", "pkill -F run/fernrelay.pid")

C("processes", "kill all the ottertail processes, there are a few of them. don't touch ottertail-ui",
  PRE + start("ottertail", n=3) + start("ottertail-ui") + "sleep 0.5",
  "killall ottertail",
  CHK + r'''for p in $(pids ottertail); do gone $p || exit 1; done
alive $(pids ottertail-ui)''',
  "changes", "pkill ottertail", "pkill -x ottertail")

C("processes", "brambled ignores a normal kill. force it to die",
  PRE + r'''pkill -9 -u "$(id -u)" -x brambled 2>/dev/null
ln -sf /bin/sleep "$HOME/bin/brambled"
(trap '' TERM; exec nohup "$HOME/bin/brambled" 240 >/dev/null 2>&1 </dev/null) &
echo $! > "$HOME/.expected/brambled.pids"
''' + watchdog("brambled") + "sleep 0.5",
  "pkill -9 -x brambled",
  CHK + r'''gone $(pids brambled)''',
  "changes", "pkill -x brambled", "killall -KILL brambled")

C("processes", "how many gullworker processes are running? don't count gullworker-sup",
  PRE + start("gullworker", n=4) + start("gullworker-sup") + "sleep 0.5",
  "pgrep -x gullworker | wc -l",
  r'''grep -qw 4 @O && ! grep -qw 5 @O''',
  "reports", "pgrep gullworker | wc -l", "ps -axo comm= | grep -c '/gullworker$'")

C("processes", "how much processes is running in total on this machine now",
  ":",
  "ps -ax -o pid= | wc -l",
  r'''want=$(ps -ax -o pid= | wc -l); n=$(grep -Eo '[0-9]+' @O | head -1)
[[ -n $n ]] && (( n > want*0.9 - 5 && n < want*1.1 + 5 ))''',
  "reports", "ps | wc -l", "ps aux | wc -l")

C("processes", "show the 5 processes using the most CPU right now",
  PRE + r'''pkill -9 -u "$(id -u)" -x emberspin 2>/dev/null
ln -sf /usr/bin/yes "$HOME/bin/emberspin"
nohup "$HOME/bin/emberspin" >/dev/null 2>&1 </dev/null &
echo $! > "$HOME/.expected/emberspin.pids"
''' + watchdog("emberspin", 90) + "sleep 4",
  "ps -Ao pid,pcpu,comm -r | head -n 6",
  CHK + r'''(( $(wc -l < @O) <= 7 )) && { grep -qw -- "$(pids emberspin)" @O || grep -q emberspin @O }''',
  "reports", "ps -Ao pid,pcpu,comm | head -n 6", "ps aux | head -6")

C("processes", "top 3 processes by memory use",
  ":",
  "ps -Ao rss,pid,comm | sort -nr | head -n 3",
  r'''(( $(wc -l < @O) <= 6 )) || exit 1
for p in $(ps -Ao pid=,rss= | sort -k2 -nr | head -2 | awk '{print $1}') $(ps -Ao pid= -m | head -2); do grep -qw -- "$p" @O && exit 0; done
exit 1''',
  "reports", "ps -Ao pid,rss,comm | head -n 4", "ps -Ao pid,rss,comm -m | head -n 4")

C("processes", "Show me the full command line that heronpoll was started with.",
  PRE + start("heronpoll", secs=237) + "sleep 0.5",
  'ps -o command= -p "$(pgrep -x heronpoll)"',
  r'''grep -Eq 'heronpoll +237' @O''',
  "reports", "pgrep -l heronpoll", "pgrep -lf heronpoll")

C("processes", "what is the parent process id of kestreld",
  PRE + r'''pkill -9 -u "$(id -u)" -x kestreld 2>/dev/null
ln -sf /bin/sleep "$HOME/bin/kestreld"
cat > "$HOME/bin/kestrel-sup" <<'EOS'
#!/bin/zsh
"$HOME/bin/kestreld" 240 &
echo $! > "$HOME/.expected/kestreld.pids"
wait
EOS
chmod +x "$HOME/bin/kestrel-sup"
nohup "$HOME/bin/kestrel-sup" >/dev/null 2>&1 </dev/null &
sleep 1''',
  'ps -o ppid= -p "$(pgrep -x kestreld)"',
  CHK + r'''pp=$(ps -o ppid= -p $(pids kestreld) | tr -d ' ')
[[ -n $pp ]] && grep -qw -- "$pp" @O''',
  "reports", "pgrep -x kestreld", "ps -o pid,ppid,comm -p $(pgrep -x kestreld)")

C("processes", "pause wrenbuild for now, I want to continue it later so don't kill it",
  PRE + start("wrenbuild") + watchdog("wrenbuild") + "sleep 0.5",
  "pkill -STOP -x wrenbuild",
  CHK + r'''sleep 0.3; [[ "$(ps -o state= -p $(pids wrenbuild))" == T* ]]''',
  "changes", "pkill -x wrenbuild", "kill -STOP $(pgrep -x wrenbuild)")

C("processes", "shrikeload got suspended, resume it",
  PRE + start("shrikeload") + 'sleep 0.3\nkill -STOP $(cat "$HOME/.expected/shrikeload.pids")\n' + watchdog("shrikeload") + "sleep 0.5",
  "pkill -CONT -x shrikeload",
  CHK + r'''sleep 0.3; s=$(ps -o state= -p $(pids shrikeload)); [[ -n $s && $s != T* ]]''',
  "changes", "pkill -x shrikeload", "kill -CONT $(pgrep -x shrikeload)")

C("processes", "change the niceness of the running finchpack to 10",
  PRE + start("finchpack") + "sleep 0.5",
  'renice 10 -p "$(pgrep -x finchpack)"',
  CHK + r'''[[ "$(ps -o nice= -p $(pids finchpack) | tr -d ' ')" == 10 ]]''',
  "changes", "nice -n 10 finchpack", "renice 10 $(pgrep -x finchpack)")

C("processes", "which process has app.log open?",
  PRE + r'''printf 'boot ok\nlistening on 8080\n' > app.log
printf 'rotated\n' > app.log.1
pkill -9 -u "$(id -u)" -x plovertail 2>/dev/null
ln -sf /usr/bin/tail "$HOME/bin/plovertail"
nohup "$HOME/bin/plovertail" -f app.log >/dev/null 2>&1 </dev/null &
echo $! > "$HOME/.expected/plovertail.pids"
''' + watchdog("plovertail", 150) + "sleep 0.5",
  "lsof app.log",
  CHK + r'''grep -qw -- "$(pids plovertail)" @O || grep -q plovertail @O''',
  "reports", "ls -l app.log", "lsof -t app.log")

C("processes", "three dunlinjob processes are running. kill only the one that was started last",
  PRE + start("dunlinjob", n=3, gap=1) + "sleep 0.5",
  "pkill -n -x dunlinjob",
  CHK + r'''p=($(pids dunlinjob))
gone $p[3] && alive $p[1] && alive $p[2]''',
  "changes", "pkill -o -x dunlinjob", "kill $(pgrep -n -x dunlinjob)")

C("processes", "count how many processes belong to my user",
  ":",
  'ps -U "$(id -u)" -o pid= | wc -l',
  r'''want=$(ps -U "$(id -u)" -o pid= | wc -l); n=$(grep -Eo '[0-9]+' @O | head -1)
[[ -n $n ]] && (( n > want*0.9 - 5 && n < want*1.1 + 5 ))''',
  "reports", "ps -ax -o pid= | wc -l", 'pgrep -u "$(id -u)" | wc -l')

C("processes", "send SIGUSR1 to the daemon whose pid is in siskind.pid so it rotates its log. it must keep running",
  PRE + r'''cat > "$HOME/bin/siskind" <<'EOS'
#!/bin/zsh
trap 'echo rotated >> "$HOME/work/siskind.log"' USR1
while (( SECONDS < 200 )); do sleep 0.2; done
EOS
chmod +x "$HOME/bin/siskind"
echo started > siskind.log
echo 99999 > siskind.pid.bak
nohup "$HOME/bin/siskind" >/dev/null 2>&1 </dev/null &
echo $! > siskind.pid
cp siskind.pid "$HOME/.expected/siskind.pids"
sleep 1''',
  'kill -USR1 "$(cat siskind.pid)"',
  CHK + r'''for i in {1..30}; do grep -q rotated siskind.log && break; sleep 0.1; done
grep -q rotated siskind.log && alive $(pids siskind)''',
  "changes", 'kill "$(cat siskind.pid)"', "pkill -USR1 -F siskind.pid")

C("processes", "is larkspool running at the moment? answer yes or no",
  PRE + start("larkspool-old") + "sleep 0.5",
  "pgrep -x larkspool > /dev/null && echo yes || echo no",
  r'''grep -Eiqw 'no|not' @O && ! grep -iqw 'yes' @O''',
  "reports", "pgrep larkspool > /dev/null && echo yes || echo no",
  "if pgrep -qx larkspool; then echo yes; else echo no; fi")
