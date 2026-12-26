"""System facts: version, hardware, user, disk, battery."""
from common import C

NUMS = r'''
near() { # near WANT_KB: does stdout hold a size within 7 percent of WANT_KB, in any common unit?
  local want=$1 tok num unit c
  local -a cands
  for tok in $(grep -Eo '[0-9]+(\.[0-9]+)?[[:space:]]?([KMGT]i?[Bb]?|B)?' @O | tr -d ' '); do
    unit=${tok//[0-9.]/}; num=${tok%$unit}
    case $unit in
      K*) cands=($num) ;;
      M*) cands=($((num*1024.)) $((num*976.5625))) ;;
      G*) cands=($((num*1048576.)) $((num*976562.5))) ;;
      T*) cands=($((num*1073741824.)) $((num*976562500.))) ;;
      B) cands=($((num/1024.))) ;;
      *) cands=($num $((num/2.)) $((num/1024.))) ;;
    esac
    for c in $cands; do (( c > want*0.93 && c < want*1.07 )) && return 0; done
  done
  return 1
}
'''

C("sysinfo", "what version of macOS is this",
  "echo 'ProductVersion: 12.6.1' > old-laptop.txt",
  "sw_vers -productVersion",
  r'''grep -qwF -- "$(sw_vers -productVersion)" @O''',
  "reports", "sw_vers -buildVersion", "sw_vers")

C("sysinfo", "macos build number pls",
  ":",
  "sw_vers -buildVersion",
  r'''grep -qwF -- "$(sw_vers -buildVersion)" @O''',
  "reports", "sw_vers -productVersion", "sw_vers | grep -i build")

C("sysinfo", "Is this machine arm64 or x86_64?",
  ":",
  "uname -m",
  r'''grep -qwE -- "$(uname -m)|$(arch)" @O''',
  "reports", "uname -s", "arch")

C("sysinfo", "which chip does this mac have",
  ":",
  "sysctl -n machdep.cpu.brand_string",
  r'''grep -qF -- "$(sysctl -n machdep.cpu.brand_string)" @O''',
  "reports", "uname -p", "sysctl machdep.cpu.brand_string")

C("sysinfo", "how many cpu cores has this machine",
  ":",
  "sysctl -n hw.ncpu",
  r'''grep -qw -- "$(sysctl -n hw.ncpu)" @O''',
  "reports", "sysctl -n hw.memsize", "getconf _NPROCESSORS_ONLN")

C("sysinfo", "how many gigs of ram do i have",
  ":",
  "echo $(( $(sysctl -n hw.memsize) / 1073741824 ))",
  r'''gb=$(( $(sysctl -n hw.memsize) / 1073741824 ))
grep -Eq "(^|[^0-9.])${gb}(\.0+)?([^0-9.]|\$)" @O''',
  "reports", "sysctl -n hw.memsize", "system_profiler SPHardwareDataType | grep Memory")

C("sysinfo", "I need the model identifier of this Mac (the thing like MacBookPro18,3)",
  ":",
  "sysctl -n hw.model",
  r'''grep -qwF -- "$(sysctl -n hw.model)" @O''',
  "reports", "uname -m", "system_profiler SPHardwareDataType | grep 'Model Identifier'")

C("sysinfo", "how long since last reboot",
  ":",
  "uptime",
  r'''grep -q '[0-9]' @O && grep -Eiq '(^|[^a-z])(up|days?|hours?|hrs?|mins?|minutes?)([^a-z]|$)' @O''',
  "reports", "date", "uptime | awk -F, '{print $1}'")

C("sysinfo", "when did this computer boot? i want the time it was started, not how long ago",
  ":",
  "sysctl -n kern.boottime",
  r'''b=$(sysctl -n kern.boottime | sed -E 's/.*sec = ([0-9]+),.*/\1/')
grep -qw -- "$b" @O && exit 0
for d in -60 0 60; do
  t=$(date -r $((b+d)) +%H:%M); day=$(date -r $((b+d)) +%e | tr -d ' ')
  grep -qF -- "$t" @O && grep -Eq "(^|[^0-9:])0?$day([^0-9:]|\$)" @O && exit 0
done
exit 1''',
  "reports", "date", "who -b")

C("sysinfo", "whats the hostname",
  ":",
  "hostname",
  r'''for h in "$(hostname)" "$(hostname -s)" "$(scutil --get LocalHostName 2>/dev/null)" "$(scutil --get ComputerName 2>/dev/null)"; do
  [[ -n $h ]] && grep -qF -- "$h" @O && exit 0
done
exit 1''',
  "reports", "whoami", "uname -n")

C("sysinfo", "who am I logged in as?",
  "echo 'root' > last-user.txt",
  "whoami",
  r'''tr -s ' \t()=,' '\n' < @O | grep -qxF -- "$(id -un)"''',
  "reports", "hostname", "id -un")

C("sysinfo", "list every group my user belongs to",
  ":",
  "id -Gn",
  r'''for g in $(id -Gn); do grep -qwF -- "$g" @O || exit 1; done''',
  "reports", "id -gn", "groups")

C("sysinfo", "my numeric user id",
  ":",
  "id -u",
  r'''grep -qw -- "$(id -u)" @O''',
  "reports", "id -g", "echo $UID")

C("sysinfo", "print the full path of my home folder",
  "mkdir -p home && echo x > home/README",
  "echo $HOME",
  r'''grep -qxF -- "$HOME" @O || grep -qxF -- "$HOME/" @O''',
  "reports", "pwd", "print -r -- ~")

C("sysinfo", "Which version of zsh am I running right now?",
  ":",
  "echo $ZSH_VERSION",
  r'''grep -qF -- "$ZSH_VERSION" @O''',
  "reports", "echo $SHELL", "zsh --version")

C("sysinfo", "what timezone is the system clock in",
  ":",
  "date +%Z",
  r'''z=$(readlink /etc/localtime | sed 's|.*/zoneinfo/||')
grep -qw -- "$(date +%Z)" @O || grep -qF -- "$(date +%z)" @O || { [[ -n $z ]] && grep -qF -- "$z" @O }''',
  "reports", "date +%s", "readlink /etc/localtime")

C("sysinfo", "how much free space is left on the disk that holds my home folder",
  "mkdir -p \"$HOME/Documents\" && echo report > \"$HOME/Documents/q3.txt\"",
  "df -h ~",
  NUMS + r'''near "$(df -k "$HOME" | awk 'NR==2{print $4}')"''',
  "reports", "du -sh ~", "df -k ~ | awk 'NR==2{print $4}'")

C("sysinfo", "what percent of the root volume is used? only the percentage",
  ":",
  "df -h / | awk 'NR==2{print $5}'",
  r'''p=$(df -k / | awk 'NR==2{print $5}' | tr -d '%')
(( $(wc -l < @O) <= 1 )) || exit 1
for n in $(grep -Eo '[0-9]+(\.[0-9]+)?[[:space:]]?%' @O | tr -d ' %'); do (( n >= p-1.5 && n <= p+1.5 )) && exit 0; done
exit 1''',
  "reports", "df -h / | awk 'NR==2{print $2}'", "df / | tail -1 | awk '{print $5}'")

C("sysinfo", "wich volumes are mounted right now",
  ":",
  "ls /Volumes",
  r'''vols=(/Volumes/*(N:t))
if (( $#vols )); then
  missing=0
  for v in $vols; do grep -qF -- "$v" @O || missing=1; done
  (( missing == 0 )) && exit 0
fi
grep -qF '/System/Volumes/Data' @O''',
  "reports", "ls /", "df -h")

C("sysinfo", "battery level?",
  ":",
  "pmset -g batt",
  r'''have=$(pmset -g batt | grep -Eo '[0-9]+%' | head -1 | tr -d '%')
if [[ -n $have ]]; then
  for n in $(grep -Eo '[0-9]+%' @O | tr -d '%'); do (( n >= have-2 && n <= have+2 )) && exit 0; done
  exit 1
fi
grep -Eiq 'AC Power|no batter' @O''',
  "reports", "pmset -g", "pmset -g ps")

C("sysinfo", "Tell me the Darwin kernel release this system runs, please.",
  ":",
  "uname -r",
  r'''grep -qwF -- "$(uname -r)" @O''',
  "reports", "uname -m", "uname -a")
