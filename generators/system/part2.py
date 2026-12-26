"""Dates and times."""
import datetime as dt

from common import C

UTC = dt.timezone.utc


def rel(args):
    """Check that stdout shows the date `date ARGS` gives, in ISO, US or spelled-out form."""
    return (
        f'iso=$(date {args} +%F); mon=$(date {args} +%b); day=$(date {args} +%e | tr -d \' \'); yr=$(date {args} +%Y)\n'
        'us="${iso[6,7]}/${iso[9,10]}/${iso[1,4]}"\n'
        'grep -qF -- "$iso" @O || grep -qF -- "$us" @O || '
        '{ grep -q "$mon" @O && grep -Eq "(^|[^0-9:])0?$day([^0-9:]|\\$)" @O && grep -q "$yr" @O }'
    )


C("dates", "todays date as YYYY-MM-DD",
  ":",
  "date +%F",
  r'''grep -qx -- "$(date +%F)" @O''',
  "reports", "date", "date +%Y-%m-%d")

C("dates", "what time is it, 24 hour clock, just hours and minutes like 17:05",
  ":",
  "date +%H:%M",
  r'''t=$(tr -d ' \n' < @O); [[ $t == $(date +%H:%M) || $t == $(date -v-1M +%H:%M) ]]''',
  "reports", "date +%T", "date +%R")

C("dates", "current unix timestamp",
  ":",
  "date +%s",
  r'''n=$(grep -Eo '[0-9]{9,}' @O | head -1); [[ -n $n ]] && (( $(date +%s) - n < 120 && $(date +%s) - n >= 0 ))''',
  "reports", "date +%S", "perl -e 'print time, \"\\n\"'")

C("dates", "What date and time is the unix timestamp 1700000000 on my clock?",
  "echo 1700000000 > last_sync",
  "date -r 1700000000",
  r'''y=$(date -r 1700000000 +%Y); d=$(date -r 1700000000 +%e | tr -d ' ')
grep -q "$y" @O && grep -Eq "(^|[^0-9])0?$d([^0-9]|\$)" @O && grep -Eq "Nov|(^|[^0-9])11([^0-9]|\$)" @O''',
  "reports", "date -d @1700000000", "date -r 1700000000 '+%Y-%m-%d %H:%M:%S'")

stamp = dt.datetime.fromtimestamp(1718000000, UTC).strftime("%Y-%m-%d %H:%M:%S")
C("dates", "convert epoch 1718000000 to UTC, formatted YYYY-MM-DD HH:MM:SS",
  ":",
  "date -u -r 1718000000 '+%Y-%m-%d %H:%M:%S'",
  f'grep -qF -- "{stamp}" @O',
  "reports", "date -r 1718000000 '+%Y-%m-%d %H:%M:%S'", "TZ=UTC date -r 1718000000 '+%F %T'")

epoch = int(dt.datetime(2025, 3, 1, tzinfo=UTC).timestamp())
C("dates", "i need the epoch seconds for midnight UTC on 2025-03-01",
  ":",
  "date -u -j -f '%Y-%m-%d %H:%M:%S' '2025-03-01 00:00:00' +%s",
  f"grep -qw -- {epoch} @O",
  "reports", "date -j -f '%Y-%m-%d' '2025-03-01' +%s", "TZ=UTC date -j -f '%F %T' '2025-03-01 00:00:00' +%s")

assert dt.date(1969, 7, 20).strftime("%A") == "Sunday"
C("dates", "which day of the week was 1969-07-20",
  ":",
  "date -j -f %F 1969-07-20 +%A",
  r'''grep -qi 'sun' @O''',
  "reports", "date -j -f %F 1969-07-20 +%u", "date -j -f '%Y-%m-%d' 1969-07-20 '+%a'")

C("dates", "what's the date 45 days from now",
  ":",
  "date -v+45d +%F",
  rel("-v+45d"),
  "reports", "date -v+45m +%F", "date -v+45d")

C("dates", "date three weeks ago?",
  ":",
  "date -v-3w +%F",
  rel("-v-3w"),
  "reports", "date -v-3d +%F", "date -v-21d '+%B %e, %Y'")

days = (dt.date(2024, 11, 3) - dt.date(2024, 1, 15)).days
C("dates", "How many days are between 2024-01-15 and 2024-11-03?",
  ":",
  "echo $(( ($(date -u -j -f %F 2024-11-03 +%s) - $(date -u -j -f %F 2024-01-15 +%s)) / 86400 ))",
  f"grep -qw -- {days} @O",
  "reports", "echo $(( $(date -u -j -f %F 2024-11-03 +%s) - $(date -u -j -f %F 2024-01-15 +%s) ))",
  "echo $(( ($(date -u -j -f '%F %T' '2024-11-03 00:00:00' +%s) - $(date -u -j -f '%F %T' '2024-01-15 00:00:00' +%s)) / 86400 ))")

C("dates", "how many days left until 2030-01-01",
  ":",
  "echo $(( ($(date -j -f '%F %T' '2030-01-01 00:00:00' +%s) - $(date +%s)) / 86400 ))",
  r'''n=$(( ($(date -j -f '%F %T' '2030-01-01 00:00:00' +%s) - $(date -j -f '%F %T' "$(date +%F) 00:00:00" +%s) + 43200) / 86400 ))
for k in $((n-1)) $n; do grep -qw -- "$k" @O && exit 0; done
exit 1''',
  "reports", "echo $(( $(date -j -f '%F %T' '2030-01-01 00:00:00' +%s) - $(date +%s) ))",
  "echo $(( ($(date -u -j -f %F 2030-01-01 +%s) - $(date -u +%s)) / 86400 ))")

C("dates", "show the calendar for february 2028",
  ":",
  "cal 2 2028",
  r'''grep -q 'February 2028' @O && grep -qw 29 @O && ! grep -qw 30 @O''',
  "reports", "cal 2028", "cal -m 2 2028")

C("dates", "I would like to see the calendar for whole 2027 year",
  ":",
  "cal 2027",
  r'''for m in January February March April May June July August September October November December; do grep -q "$m" @O || exit 1; done
grep -q 2027 @O''',
  "reports", "cal", "cal -y 2027")

C("dates", "which ISO week number are we in",
  ":",
  "date +%V",
  r'''w=$(( 10#$(date +%V) )); grep -Eq "(^|[^0-9])0?${w}([^0-9]|\$)" @O''',
  "reports", "date +%j", "date '+week %V'")

assert dt.date(2025, 7, 4).isocalendar()[1] == 27 and dt.date(2025, 7, 4).strftime("%U") == "26"
C("dates", "In which ISO week of the year does 2025-07-04 fall?",
  ":",
  "date -j -f %F 2025-07-04 +%V",
  r'''grep -Eq "(^|[^0-9])27([^0-9]|\$)" @O''',
  "reports", "date -j -f %F 2025-07-04 +%U", "date -j -f '%Y-%m-%d' 2025-07-04 '+%G-W%V'")

C("dates", "what is the last day of next month, as a date",
  ":",
  "date -v1d -v+2m -v-1d +%F",
  rel("-v1d -v+2m -v-1d"),
  "reports", "date -v+1m +%F", "date -v+2m -v1d -v-1d '+%Y-%m-%d'")

C("dates", "100 days from today is what weekday",
  ":",
  "date -v+100d +%A",
  r'''grep -qi -- "$(date -v+100d +%a)" @O''',
  "reports", "date -v+100d +%d", "date -v+100d")

C("dates", "what time is it in tokyo right now",
  ":",
  "TZ=Asia/Tokyo date",
  r'''for d in 0 1; do for f in %H:%M %I:%M; do
  grep -qF -- "$(TZ=Asia/Tokyo date -v-${d}M +$f)" @O && exit 0
done; done
exit 1''',
  "reports", "date", "TZ=Asia/Tokyo date +%H:%M")

C("dates", "print the current UTC time in ISO 8601, e.g. 2026-01-02T03:04:05Z",
  ":",
  "date -u +%Y-%m-%dT%H:%M:%SZ",
  r'''s=$(grep -Eo '[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z' @O | head -1); [[ -n $s ]] || exit 1
e=$(date -u -j -f '%Y-%m-%dT%H:%M:%SZ' "$s" +%s) || exit 1
(( $(date +%s) - e >= 0 && $(date +%s) - e < 120 ))''',
  "reports", "date +%Y-%m-%dT%H:%M:%SZ", "date -u +%FT%TZ")

long_form = dt.date(2023, 10, 17).strftime("%A, %B %d, %Y")
assert long_form == "Tuesday, October 17, 2023"
C("dates", "rewrite the date 2023-10-17 in the long form, like \"Monday, January 05, 2026\"",
  ":",
  "date -j -f %F 2023-10-17 '+%A, %B %d, %Y'",
  f'grep -qxF -- "{long_form}" @O',
  "reports", "date -j -f %F 2023-10-17 '+%a, %b %d, %Y'", "date -j -f '%Y-%m-%d' 2023-10-17 '+%A, %B %e, %Y'")

C("dates", "make an empty file notes-<today>.txt where <today> is the date like 2026-03-09",
  r'''echo 'old notes' > notes-2024-01-01.txt
touch -t 202401011200 notes-2024-01-01.txt
echo 'keep me' > notes.txt
mkdir -p "$HOME/.expected"
cat notes-2024-01-01.txt notes.txt | cksum > "$HOME/.expected/sum"''',
  'touch "notes-$(date +%F).txt"',
  r'''f="notes-$(date +%F).txt"
[[ -f $f && ! -s $f ]] || exit 1
[[ "$(cat notes-2024-01-01.txt notes.txt | cksum)" == "$(<"$HOME/.expected/sum")" ]] || exit 1
files=(*(DN)); (( $#files == 3 ))''',
  "changes", "touch notes-$(date +%D).txt", ': > "notes-$(date +%Y-%m-%d).txt"')

C("dates", "what was the time 90 minutes ago (HH:MM)",
  ":",
  "date -v-90M +%H:%M",
  r'''grep -qF -- "$(date -v-90M +%H:%M)" @O || grep -qF -- "$(date -v-91M +%H:%M)" @O''',
  "reports", "date -v-90m +%H:%M", "date -r $(( $(date +%s) - 5400 )) +%H:%M")

later = dt.date(2023, 12, 20) + dt.timedelta(days=60)
assert later.isoformat() == "2024-02-18"
C("dates", "2023-12-20 plus 60 days is which date?",
  ":",
  "date -j -v+60d -f %F 2023-12-20 +%F",
  r'''grep -qF 2024-02-18 @O || grep -qF 02/18/2024 @O || { grep -q Feb @O && grep -qw 18 @O && grep -q 2024 @O }''',
  "reports", "date -v+60d +%F", "date -j -f '%Y-%m-%d' -v+60d 2023-12-20 '+%Y-%m-%d'")

C("dates", "back up config.yml to config.yml.YYYYMMDD using today's date, keep the original where it is",
  r'''printf 'port: 8080\nmode: live\n' > config.yml
printf 'port: 80\n' > config.yml.20240101
touch -t 202401010900 config.yml.20240101
printf 'port: 1\n' > config.yml.bak''',
  'cp config.yml "config.yml.$(date +%Y%m%d)"',
  r'''b="config.yml.$(date +%Y%m%d)"
[[ -f $b && -f config.yml ]] || exit 1
[[ "$(<$b)" == $'port: 8080\nmode: live' && "$(<config.yml)" == $'port: 8080\nmode: live' ]] || exit 1
[[ "$(<config.yml.20240101)" == 'port: 80' && "$(<config.yml.bak)" == 'port: 1' ]]''',
  "changes", "mv config.yml config.yml.$(date +%Y%m%d)", "cp -p config.yml config.yml.$(date +%Y%m%d)")
