from common import *
C = "checksum"; E = "encoding"; T = "date-time"; F = "file-info"; M = "system"

case(C, "sha256 of installer.pkg",
 S(r'''printf 'pkg payload build 5512\n' > installer.pkg
printf 'pkg payload build 5490\n' > installer-old.pkg'''),
 "shasum -a 256 installer.pkg",
 chk(KEEP, 'grep -qi "$(shasum -a 256 installer.pkg | cut -d" " -f1)" "$MEANT_STDOUT"',
     '! grep -qi "$(shasum -a 256 installer-old.pkg | cut -d" " -f1)" "$MEANT_STDOUT"'), "reports")

case(C, "whats the md5 checksum for firmware.bin",
 S(r'''printf 'firmware image rev C\n' > firmware.bin
printf 'firmware image rev B\n' > firmware-prev.bin'''),
 "md5 firmware.bin",
 chk(KEEP, 'grep -qi "$(md5 -q firmware.bin)" "$MEANT_STDOUT"', '! grep -qi "$(md5 -q firmware-prev.bin)" "$MEANT_STDOUT"'), "reports")

ISO = b"fake disk image, release 24.04\n"
H = sha256(ISO)
case(C, f"The download page says the sha256 of download.iso should be {H}. Check whether my copy matches.",
 S(r'''printf 'fake disk image, release 24.04\n' > download.iso
printf 'fake disk image, release 23.10\n' > download-old.iso'''),
 f'echo "{H}  download.iso" | shasum -a 256 -c',
 chk(KEEP, "grep -qiE 'ok|match|valid|same|yes|identical|correct' \"$MEANT_STDOUT\"", "! grep -qiE 'fail|mismatch|not |differ|wrong' \"$MEANT_STDOUT\""), "reports")

BAD = sha256(b"fake backup, tampered\n")
case(C, f"verify backup.tgz against this sha256 and tell me if it's good or not: {BAD}",
 S(r'''printf 'fake backup, original bytes\n' > backup.tgz
printf 'fake backup, tampered\n' > backup-copy.tgz'''),
 f'echo "{BAD}  backup.tgz" | shasum -a 256 -c',
 chk(KEEP, "cat \"$MEANT_STDOUT\" \"$MEANT_STDERR\" | grep -qiE 'fail|mismatch|not |differ|wrong|bad|\\bno\\b'",
     "! grep -qiE '\\bok\\b' \"$MEANT_STDOUT\""), "reports")

case(C, "Write a SHA256SUMS file inside dist covering every file in there, so that someone can cd into dist and run shasum -c SHA256SUMS on it.",
 S(r'''mkdir -p dist
printf 'tarball bytes\n' > dist/app-1.2.0.tar.gz
printf 'zip bytes\n' > dist/app-1.2.0.zip
printf 'Fixes: crash on launch\n' > 'dist/release notes.txt'
printf 'not part of dist\n' > build.log'''),
 "(cd dist && shasum -a 256 * > SHA256SUMS)",
 chk(KEEP, '[[ -s dist/SHA256SUMS ]]', '(cd dist && shasum -a 256 -c --status SHA256SUMS)',
     "grep -q 'app-1.2.0.tar.gz' dist/SHA256SUMS", "grep -q 'app-1.2.0.zip' dist/SHA256SUMS", "grep -q 'release notes.txt' dist/SHA256SUMS"))

B = b"setup program, build B\n"
case(C, f"one of the files in downloads has the md5 {md5(B)}. which one?",
 S(r'''mkdir -p downloads
printf 'setup program, build A\n' > downloads/setup-a.bin
printf 'setup program, build B\n' > downloads/setup-b.bin
printf 'setup program, final build\n' > 'downloads/setup final.bin' '''),
 f"md5 -r downloads/* | grep {md5(B)}",
 chk(KEEP, "grep -q 'setup-b.bin' \"$MEANT_STDOUT\"", "! grep -q 'setup-a.bin' \"$MEANT_STDOUT\"", "! grep -q 'setup final.bin' \"$MEANT_STDOUT\""), "reports")

case(E, "base64 encode logo.png into logo.b64",
 S(r'''printf '\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x10 pixels pixels pixels \xff\xfe\x00 end\n' > logo.png
printf 'aGVsbG8=\n' > logo-old.b64'''),
 "base64 -i logo.png -o logo.b64",
 chk(KEEP, '[[ -s logo.b64 ]]', 'base64 -d -i logo.b64 | cmp -s - logo.png'))

case(E, "payload.b64 is a base64 encoded file, decode it back into payload.bin",
 S(r'''printf 'BINARY\x00\x01\x02 payload with\ttabs and \xfa\xfb bytes\n' > payload.bin
mkdir -p "$HOME/.expected"; shasum -a 256 payload.bin > "$HOME/.expected/out"
base64 -i payload.bin -o payload.b64; rm payload.bin
printf 'other\n' > payload-notes.txt'''),
 "base64 -d -i payload.b64 -o payload.bin",
 chk(KEEP, KEEPOUT))

case(E, "I need the base64 of admin:s3cret for a Basic auth header. Make sure no trailing newline sneaks into what gets encoded.",
 S(r'''printf 'curl notes\n' > notes.txt'''),
 "printf '%s' 'admin:s3cret' | base64",
 chk(KEEP, "grep -q 'YWRtaW46czNjcmV0' \"$MEANT_STDOUT\"", "! grep -q 'YWRtaW46czNjcmV0Cg' \"$MEANT_STDOUT\""), "reports")

case(E, "hex dump of just the first 32 bytes of blob.bin",
 S(r'''printf '\x89PNG\r\n\x1a\nHEADERDATA-0123ENDOFHDRZZZZZZZZZZZZZZZZ tail of the file\n' > blob.bin
printf 'ZZZZ\n' > blob-other.bin'''),
 "xxd -l 32 blob.bin",
 chk(KEEP, "h=$(tr -d ' \\n' < \"$MEANT_STDOUT\" | tr 'A-F' 'a-f')", "[[ $h == *89504e470d0a1a0a* ]]", "[[ $h == *454e444f46484452* ]]", "[[ $h != *5a5a5a5a* ]]"), "reports")

# ---- dates
case(T, "what's the date 45 days from today, as YYYY-MM-DD",
 S("printf 'renewal reminder\\n' > notes.txt"),
 "date -v+45d +%Y-%m-%d",
 chk(KEEP, 'grep -q "$(date -v+45d +%Y-%m-%d)" "$MEANT_STDOUT"', '[[ $(grep -c . "$MEANT_STDOUT") -eq 1 ]]'), "reports")

case(T, "what day of the week was july 4 2019",
 S("printf 'trivia night\\n' > notes.txt"),
 "date -j -f '%Y-%m-%d' 2019-07-04 +%A",
 chk(KEEP, 'grep -qi "thu" "$MEANT_STDOUT"', '! grep -qiE "mon|tue|wed|fri|sat|sun" "$MEANT_STDOUT"'), "reports")

case(T, "show a calendar for February 2028",
 S("printf 'leap year?\\n' > notes.txt"),
 "cal 2 2028",
 chk(KEEP, 'grep -q "February 2028" "$MEANT_STDOUT"', 'grep -qw 29 "$MEANT_STDOUT"', '! grep -q "March" "$MEANT_STDOUT"'), "reports")

case(T, "set the modification time of invoice.pdf to March 3 2021 at 9:30 in the morning",
 S(r'''printf 'pdf invoice 0311\n' > invoice.pdf
printf 'pdf invoice 0412\n' > invoice-0412.pdf'''),
 "touch -t 202103030930 invoice.pdf",
 chk(KEEP, '[[ $(stat -f %Sm -t %Y%m%d%H%M invoice.pdf) == 202103030930 ]]', '[[ $(stat -f %Sm -t %Y%m%d%H%M invoice-0412.pdf) == 202405141030 ]]'))

case(T, "edited.jpg should carry the same modified timestamp as original.jpg. I exported it today and now it sorts wrong in my photo folder. Don't change the picture, only the date.",
 S(r'''printf 'jpeg original\n' > original.jpg
printf 'jpeg edited with more contrast\n' > edited.jpg
printf 'jpeg other\n' > other.jpg''', post="touch -t 202211051745.30 original.jpg"),
 "touch -r original.jpg edited.jpg",
 chk(KEEP, '[[ $(stat -f %m edited.jpg) == $(stat -f %m original.jpg) ]]', '[[ $(stat -f %Sm -t %Y%m%d%H%M%S original.jpg) == 20221105174530 ]]',
     '[[ $(stat -f %Sm -t %Y%m%d%H%M other.jpg) == 202405141030 ]]'))

# ---- file info and sizes
case(F, "exact size of clip.mov in bytes",
 S(r'''head -c 734003 /dev/zero > clip.mov
head -c 2048 /dev/zero > clip-preview.mov'''),
 "stat -f %z clip.mov",
 chk(KEEP, 'grep -qw 734003 "$MEANT_STDOUT"', '! grep -qw 2048 "$MEANT_STDOUT"'), "reports")

case(F, "Which one of the folders in here takes up the most disk space? Print only that one.",
 S(r'''mkdir -p docs music videos
printf 'small\n' > docs/readme.txt
head -c 300000 /dev/zero | tr '\0' 'm' > music/track.raw
head -c 1500000 /dev/zero | tr '\0' 'v' > videos/clip.raw
head -c 40000 /dev/zero | tr '\0' 'x' > loose-file.raw'''),
 "du -sk */ | sort -n | tail -n 1",
 chk(KEEP, 'grep -q videos "$MEANT_STDOUT"', '! grep -qE "docs|music|loose" "$MEANT_STDOUT"'), "reports")

case(F, "how much free space is left on the disk this folder lives on",
 S("printf 'x\\n' > notes.txt"),
 "df -h .",
 chk(KEEP, 'grep -q "$(df . | awk \'NR==2{print $1}\')" "$MEANT_STDOUT"', 'grep -qE "[0-9]+%" "$MEANT_STDOUT"', '[[ $(grep -c . "$MEANT_STDOUT") -le 2 ]]'), "reports")

case(F, "split big.csv into pieces of 1000 lines each, named part_aa, part_ab and so on",
 S(r'''seq 1 2500 | sed 's/$/,widget,in stock/' > big.csv
printf 'acme, globex\n' > partners.txt'''),
 "split -l 1000 big.csv part_",
 chk(KEEP, '[[ $(wc -l < part_aa) -eq 1000 && $(wc -l < part_ab) -eq 1000 && $(wc -l < part_ac) -eq 500 ]]', 'cat part_a? | cmp -s - big.csv',
     '[[ ! -e part_ad ]]'))

case(F, "create a file called pad.bin thats exactly 5 megabytes (5242880 bytes) of zeros",
 S(r'''head -c 1024 /dev/zero > pad-small.bin
printf 'padding files for the upload test\n' > README.txt'''),
 "dd if=/dev/zero of=pad.bin bs=1048576 count=5",
 chk(KEEP, '[[ $(stat -f %z pad.bin) -eq 5242880 ]]', '[[ $(tr -d "\\0" < pad.bin | wc -c) -eq 0 ]]'))

# ---- system
case(M, "which macOS version am I on? just the number",
 S("printf 'x\\n' > notes.txt"),
 "sw_vers -productVersion",
 chk(KEEP, 'grep -qxF "$(sw_vers -productVersion)" "$MEANT_STDOUT"'), "reports")

case(M, "Run ./sync.sh and don't let the Mac go to sleep until it has finished.",
 S(r'''printf '#!/bin/zsh\n# records whether a caffeinate process is holding the system awake for this run\n{ pgrep -x caffeinate -P $PPID; pgrep -x caffeinate -g 0; } > "$HOME/.awake" 2>/dev/null\necho synced > sync-done.txt\n' > sync.sh
chmod +x sync.sh
printf 'do not run me\n' > sync-old.sh''', excl=["sync-done.txt"]),
 "caffeinate -i ./sync.sh",
 chk(KEEP, "grep -q synced sync-done.txt", '[[ -s "$HOME/.awake" ]]'))
