"""Batch 4: images and documents, system facts."""
from lib import case, keep, num, KEPT, R, PNG

#: Setup prelude: img FORMAT WIDTH HEIGHT FILE writes an image of that format and size.
IMG = PNG + ('img() { png "$2" "$3" "$HOME/.seed.png" && sips -s format "$1" "$HOME/.seed.png" --out "$4" >/dev/null 2>&1 '
             '&& rm "$HOME/.seed.png" }\n')

#: Check prelude: dim FILE prints "WIDTH HEIGHT ", kind FILE prints what file(1) says.
DIM = ('dim() { sips -g pixelWidth -g pixelHeight "$1" 2>/dev/null | awk \'/pixel/ {printf "%s ", $2}\' }\n'
       'kind() { file -b "$1" }\n')

# ---------------------------------------------------------------- images and documents

case("media", "ok so i need all the pngs but smaller like 800 wide and in a new folder called web",
     IMG + r'''png 1600 900 hero.png
png 2000 1000 'team photo.png'
img jpeg 1600 900 icon.jpg
''' + keep("hero.png", "team photo.png", "icon.jpg"),
     "mkdir -p web && sips --resampleWidth 800 *.png --out web",
     KEPT + DIM + r'''[ "$(dim web/hero.png)" = '800 450 ' ] && [ "$(dim 'web/team photo.png')" = '800 400 ' ] && [ ! -e web/icon.jpg ]''',
     "changes",
     "sips --resampleWidth 800 *.png",
     r'''mkdir web && for f in *.png; do sips --resampleWidth 800 "$f" --out "web/$f"; done''')

case("media", "how big is banner.png in pixels",
     PNG + r'''png 1200 300 banner.png
png 640 480 banner-small.png
''',
     "sips -g pixelWidth -g pixelHeight banner.png",
     num(1200) + " && " + num(300) + r''' && ! grep -q 640 "$MEANT_STDOUT"''',
     "reports",
     "ls -l banner.png",
     "file banner.png")

case("media", "i am needing logo.png as jpg also, please to convert",
     PNG + r'''png 400 400 logo.png
png 300 300 logo-dark.png
''' + keep("logo.png", "logo-dark.png"),
     "sips -s format jpeg logo.png --out logo.jpg",
     KEPT + DIM + r'''kind logo.jpg | grep -q JPEG && [ "$(dim logo.jpg)" = '400 400 ' ] && [ ! -e logo-dark.jpg ]''',
     "changes",
     "cp logo.png logo.jpg",
     "sips -s format jpeg -s formatOptions 90 logo.png --out logo.jpg")

case("media", "turn every jpg in the shots folder into a png with the same name, i dont need the jpgs afterwards",
     IMG + r'''mkdir shots
img jpeg 320 200 shots/one.jpg
img jpeg 500 500 'shots/screen two.jpg'
printf 'n\n' > shots/notes.txt
img jpeg 100 100 outside.jpg
''' + keep("shots/notes.txt", "outside.jpg"),
     r'''for f in shots/*.jpg; do sips -s format png "$f" --out "${f%.jpg}.png" && rm -- "$f"; done''',
     KEPT + DIM + r'''kind shots/one.png | grep -q PNG && kind 'shots/screen two.png' | grep -q PNG && [ "$(dim shots/one.png)" = '320 200 ' ] && [ -z "$(find shots -name '*.jpg')" ]''',
     "changes",
     r'''for f in shots/*.jpg; do sips -s format png "$f" --out "${f%.jpg}.png"; done''',
     r'''for f in shots/*.jpg; do sips -s format png "$f" --out "${f:r}.png" >/dev/null && rm "$f"; done''')

case("media", "the tiffs in the scans folder are huge, make jpg versions next to them and keep the tiffs",
     IMG + r'''mkdir scans
img tiff 800 1000 scans/page1.tiff
img tiff 600 900 'scans/page 2.tiff'
printf 'n\n' > scans/index.txt
''' + keep("scans/page1.tiff", "scans/page 2.tiff", "scans/index.txt"),
     r'''for f in scans/*.tiff; do sips -s format jpeg "$f" --out "${f%.tiff}.jpg"; done''',
     KEPT + DIM + r'''kind scans/page1.jpg | grep -q JPEG && kind 'scans/page 2.jpg' | grep -q JPEG && [ "$(dim 'scans/page 2.jpg')" = '600 900 ' ] && [ ! -e scans/index.jpg ]''',
     "changes",
     r'''for f in scans/*.tiff; do cp "$f" "${f%.tiff}.jpg"; done''',
     r'''cd scans && for f in *.tiff; do sips -s format jpeg "$f" --out "${f:r}.jpg"; done''')

case("media", "scan-04.jpg is sideways, rotate it 90 degres clockwise",
     IMG + r'''img jpeg 400 600 scan-04.jpg
img jpeg 400 600 scan-05.jpg
''' + keep("scan-05.jpg"),
     "sips -r 90 scan-04.jpg",
     KEPT + DIM + r'''[ "$(dim scan-04.jpg)" = '600 400 ' ] && kind scan-04.jpg | grep -q JPEG''',
     "changes",
     "sips -r 180 scan-04.jpg",
     "sips --rotate 90 scan-04.jpg")

case("media", "make a copy of poster.png thats exactly 300 by 300 called thumb.png, its fine if it gets squashed",
     PNG + r'''png 1000 500 poster.png
png 1000 500 poster-v2.png
''' + keep("poster.png", "poster-v2.png"),
     "sips -z 300 300 poster.png --out thumb.png",
     KEPT + DIM + r'''[ "$(dim thumb.png)" = '300 300 ' ]''',
     "changes",
     "sips -Z 300 poster.png --out thumb.png",
     "cp poster.png thumb.png && sips -z 300 300 thumb.png")

case("media", "shrink cover.jpg so the longest side is 500px, keep the proportions, just overwrite it",
     IMG + r'''img jpeg 2000 1000 cover.jpg
img jpeg 2000 1000 cover-print.jpg
''' + keep("cover-print.jpg"),
     "sips -Z 500 cover.jpg",
     KEPT + DIM + r'''[ "$(dim cover.jpg)" = '500 250 ' ]''',
     "changes",
     "sips -z 500 500 cover.jpg",
     "sips --resampleHeightWidthMax 500 cover.jpg")

case("media", "convert letter.docx to plain text",
     r'''printf 'Dear Ms. Okafor,\nThe lease starts on June 3.\n' > seed.txt
textutil -convert docx -output letter.docx seed.txt && rm seed.txt
printf 'Dear Mr. Lind,\n' > seed.txt
textutil -convert docx -output letter-reply.docx seed.txt && rm seed.txt
''' + keep("letter.docx", "letter-reply.docx"),
     "textutil -convert txt letter.docx",
     KEPT + r'''grep -q 'Dear Ms. Okafor' letter.txt && grep -q 'June 3' letter.txt && [ "$(wc -l < letter.txt)" -le 4 ] && [ ! -e letter-reply.txt ]''',
     "changes",
     "cp letter.docx letter.txt",
     "textutil -convert txt -output letter.txt letter.docx")

case("media", "what kind of file is mystery.bin really",
     PNG + r'''png 64 64 mystery.bin
printf 'plain words\n' > mystery.txt
''',
     "file mystery.bin",
     r'''grep -qi 'png' "$MEANT_STDOUT"''',
     "reports",
     "ls -l mystery.bin",
     "file -b --mime-type mystery.bin")

case("media", "merge intro.txt and body.txt, in that order, into one rtf called full.rtf",
     r'''printf 'Opening remarks here.\n' > intro.txt
printf 'Main argument follows.\n' > body.txt
printf 'Not part of it.\n' > appendix.txt
''' + keep("intro.txt", "body.txt", "appendix.txt"),
     "textutil -cat rtf -output full.rtf intro.txt body.txt",
     KEPT + r'''head -c 5 full.rtf | grep -qF '{\rtf' || exit 1
t=$(textutil -convert txt -stdout full.rtf | tr '\n' ' ')
[[ "$t" == *'Opening remarks here.'*'Main argument follows.'* ]] && [[ "$t" != *'Not part'* ]]''',
     "changes",
     "cat intro.txt body.txt > full.rtf",
     "cat intro.txt body.txt | textutil -stdin -format txt -convert rtf -output full.rtf")

case("media", "word count of thesis.docx??",
     r'''for i in {1..42}; do printf 'w%d ' $i; done > seed.txt
textutil -convert docx -output thesis.docx seed.txt && rm seed.txt
for i in {1..17}; do printf 'w%d ' $i; done > thesis-notes.txt
''',
     "textutil -convert txt -stdout thesis.docx | wc -w",
     num(42),
     "reports",
     "wc -w thesis.docx",
     "textutil -stdout -convert txt thesis.docx | wc -w | tr -d ' '")

# ---------------------------------------------------------------- system facts

case("system", "which macos verison is this machine on",
     "printf 'x\\n' > note.txt\n",
     "sw_vers -productVersion",
     r'''grep -qF -- "$(sw_vers -productVersion)" "$MEANT_STDOUT"''',
     "reports",
     "uname -m",
     "sw_vers")

case("system", "how many cpu cores has this machine",
     "printf 'x\\n' > note.txt\n",
     "sysctl -n hw.ncpu",
     r'''n=$(sysctl -n hw.ncpu); grep -Eq "(^|[^0-9.])$n([^0-9]|\$)" "$MEANT_STDOUT"''',
     "reports",
     "uname -m",
     "getconf _NPROCESSORS_ONLN")

case("system", "is this an intel or an apple silicon mac",
     "printf 'x\\n' > note.txt\n",
     "uname -m",
     r'''if [ "$(uname -m)" = arm64 ]; then grep -Eiq 'arm64|apple' "$MEANT_STDOUT"; else grep -Eiq 'x86_64|i386|intel' "$MEANT_STDOUT"; fi''',
     "reports",
     "sw_vers -productVersion",
     "sysctl -n machdep.cpu.brand_string")

case("system", "how much ram is in this thing",
     "printf 'x\\n' > note.txt\n",
     r'''sysctl -n hw.memsize | awk '{print $1/1073741824 " GB"}' ''',
     r'''b=$(sysctl -n hw.memsize); g=$((b/1073741824)); grep -Eq "(^|[^0-9.])($b|$g)([^0-9]|\$)" "$MEANT_STDOUT"''',
     "reports",
     "sysctl -n hw.pagesize",
     "sysctl hw.memsize")

case("system", "how much free space is left on the disk im on",
     "printf 'x\\n' > note.txt\n",
     "df -h .",
     r'''grep -Eq 'Avail|[0-9] ?(Ki|Mi|Gi|Ti|GB|TB|G|T)([^A-Za-z]|$)' "$MEANT_STDOUT" && grep -q '[0-9]' "$MEANT_STDOUT"''',
     "reports",
     "du -sh .",
     "df -H .")

case("system", "whats my username on here",
     "printf 'x\\n' > note.txt\n",
     "whoami",
     r'''grep -qw -- "$(id -un)" "$MEANT_STDOUT"''',
     "reports",
     "id -u",
     "id -un")

case("system", "which zsh version do i have",
     "printf 'x\\n' > note.txt\n",
     "zsh --version",
     r'''grep -qF -- "$(zsh -c 'print -r -- $ZSH_VERSION')" "$MEANT_STDOUT"''',
     "reports",
     "echo $SHELL",
     "echo $ZSH_VERSION")

case("system", "print whats in PATH but one entry per line",
     "printf 'x\\n' > note.txt\n",
     r'''echo "$PATH" | tr ':' '\n' ''',
     r'''grep -qx /usr/bin "$MEANT_STDOUT" && grep -qx /bin "$MEANT_STDOUT" && grep -qx /usr/sbin "$MEANT_STDOUT" && grep -qx /sbin "$MEANT_STDOUT"''',
     "reports",
     "echo $PATH",
     "print -l $path")

case("system", "what day of the week was 2023-07-04",
     "printf 'x\\n' > note.txt\n",
     "date -j -f '%Y-%m-%d' 2023-07-04 +%A",
     r'''grep -qi 'tue' "$MEANT_STDOUT"''',
     "reports",
     "date -j -f '%Y-%m-%d' 2023-07-05 +%A",
     "date -j -f %Y-%m-%d 2023-07-04 '+%a'")

case("system", "what date is it 45 days from now? in yyyy-mm-dd",
     "printf 'x\\n' > note.txt\n",
     "date -v+45d +%Y-%m-%d",
     r'''grep -qF -- "$(date -v+45d +%Y-%m-%d)" "$MEANT_STDOUT"''',
     "reports",
     "date +%Y-%m-%d",
     "date -v +45d '+%F'")

case("system", "how many seconds since the epoch is 2024-02-29 12:00:00 utc",
     "printf 'x\\n' > note.txt\n",
     "date -j -u -f '%Y-%m-%d %H:%M:%S' '2024-02-29 12:00:00' +%s",
     num(1709208000),
     "reports",
     "date -j -u -f '%Y-%m-%d %H:%M:%S' '2024-02-28 12:00:00' +%s",
     "TZ=UTC date -j -f '%Y-%m-%d %H:%M:%S' '2024-02-29 12:00:00' '+%s'")

case("system", "convert the unix timestamp 1700000000 to a normal date i can read",
     "printf 'x\\n' > note.txt\n",
     "date -r 1700000000",
     r'''grep -q 2023 "$MEANT_STDOUT" && grep -Eq 'Nov|11' "$MEANT_STDOUT" && grep -Eq '(^|[^0-9])1[45]([^0-9]|$)' "$MEANT_STDOUT"''',
     "reports",
     "date",
     "date -r 1700000000 '+%Y-%m-%d %H:%M:%S'")
