"""Batch 1: folder sizes, largest and smallest files, totals for one kind of file."""

from lib import C, size

M = 1048576
STAT_BIG = "-exec stat -f '%z %N' {} + | sort -rn"

# 1
C("folder-size", "easy", "how big is this folder",
  r'''
mk report.bin 1048576
mk data/raw.bin 1048576
mk .cache/blob 1048576
''',
  "du -sh .",
  size(3 * M),
  "du -sh *",
  "du -sk .")

# 2
C("folder-size", "easy", "whats the size of the Raw Footage folder",
  r'''
mk "Raw Footage/clip 1.mov" 2097152
mk "Raw Footage/clip 2.mov" 3145728
mk "Raw Footage old/clip 0.mov" 2097152
mk Raw/readme.bin 1048576
''',
  "du -sh 'Raw Footage'",
  size(5 * M) + " && hasnt 'Raw Footage old'",
  "du -sh Raw Footage",
  'du -sk "Raw Footage"')

# 3
C("folder-size", "medium", "Show the size of each subfolder here, biggest first.",
  r'''
mk music/album/track1.flac 1048576
mk music/album/track2.flac 1048576
mk photos/a.raw 1048576
mk docs/thesis.pdf 921600
mk tmp/x.tmp 40960
mk dump.sql 3145728
''',
  "du -sh */ | sort -rh",
  "before music photos && before photos docs && before docs tmp && re '[0-9]'",
  "du -sh */ | sort -r",
  "du -sk */ | sort -rn")

# 4
C("folder-size", "medium", "list the folders in here from smallest to largest, with how much space each takes",
  r'''
mk "Client Work/acme/logo.psd" 307200
mk "old site/index.html" 61440
mk exports/q1.csv 1048576
mk exports/q2.csv 524288
mk x/y 8192
''',
  "du -sk */ | sort -n",
  "before 'x' 'old site' && before 'old site' 'Client Work' && before 'Client Work' exports && re '[0-9]'",
  "du -sk */ | sort -rn",
  "du -sh */ | sort -h")

# 5
C("folder-size", "hard", "How much space does this project take up if you leave out node_modules?",
  r'''
mk src/app.js 524288
mk src/assets/bg.png 524288
mk packages/ui/dist/ui.js 1048576
mk node_modules/react/react.js 2097152
mk node_modules/lodash/lodash.js 1048576
mk packages/ui/node_modules/tslib/tslib.js 1048576
''',
  "du -sh -I node_modules .",
  size(2 * M),
  "du -sh .",
  "find . -name node_modules -prune -o -type f -exec stat -f %z {} + | awk '{s += $1} END {print s}'")

# 6
C("folder-size", "medium", "disk usage of each thing directly inside projects, one line each, sorted so the largest comes last",
  r'''
mk projects/api-server/handlers/users.go 524288
mk projects/api-server/handlers/orders.go 524288
mk projects/web-app/pages/index.tsx 307200
mk projects/cli-tool/cmd/main.go 81920
mk projects-old/big.tar 2097152
''',
  "du -h -d 1 projects | sort -h",
  "before cli-tool web-app && before web-app api-server && hasnt handlers && hasnt big.tar && re '[0-9]'",
  "du -h projects | sort -h",
  "du -sk projects/* | sort -n")

# 7
C("folder-size", "easy", "which subfolder in here is the biggest?",
  r'''
mk backups/2026-01.tar 2097152
mk backups/2026-02.tar 1048576
mk videos/clip.mp4 921600
mk inbox/mail.mbox 204800
tx readme.txt "see backups"
''',
  "du -sk */ | sort -rn | head -1",
  "lead backups videos inbox && re '[0-9]'",
  "du -sh */ | sort -r | head -1",
  "du -sh */ | sort -rh | head -1")

# 8
C("folder-size", "medium", "combined size of the logs and cache folders",
  r'''
mk logs/app.log 524288
mk logs/old/app.log.1 524288
mk cache/pages.db 2097152
mk data/main.db 4194304
''',
  "du -shc logs cache | tail -1",
  size(3 * M),
  "du -sh .",
  "du -sck logs cache | tail -1")

# 9
C("folder-size", "hard", "I need the exact number of bytes that all the files under logs add up to",
  r'''
mk logs/app.log 1234
mk logs/access.log 56789
mk logs/worker.log 100001
mk logs/.rotate-state 7
mk logs/archive/old.log 2500
mk logs.txt 4000
''',
  "find logs -type f -exec stat -f %z {} + | awk '{s += $1} END {print s}'",
  "num 160531",
  "du -sk logs",
  "find logs -type f -print0 | xargs -0 cat | wc -c")

# 10
C("largest-files", "medium", "5 largest files anywhere under this folder",
  r'''
mk media/intro.mov 900000
mk "media/raw/take 2.mov" 800000
mk db/dump.sql 700000
mk lib/vendor/blob.bin 600000
mk docs/manual.pdf 500000
mk backup.tar 400000
mk huge.txt 30000
mk notes.md 2000
mk a.txt 100
''',
  "find . -type f " + STAT_BIG + " | head -5",
  "has intro.mov && has 'take 2.mov' && has dump.sql && has blob.bin && has manual.pdf && hasnt backup.tar && hasnt notes.md && before intro.mov 'take 2.mov' && before dump.sql manual.pdf",
  "ls -lS | head -5",
  "find . -type f -exec ls -lS {} + | head -5")

# 11
C("largest-files", "easy", "what's the single biggest file in here, subfolders included",
  r'''
mk archive.zip 300000
mk vm/disks/disk0.img 2000000
mk vm/disks/disk0.img.lock 12
mk vm/config.plist 900
mk music/song.mp3 250000
''',
  "find . -type f " + STAT_BIG + " | head -1",
  "has disk0.img && nore 'disk0\\.img\\.lock' && lead disk0.img archive.zip song.mp3",
  "ls -S | head -1",
  "ls -S **/*(.) | head -1")

# 12
C("smallest-files", "medium", "the three smallest files under assets please",
  r'''
mk assets/icons/dot.png 70
mk "assets/fonts/tiny subset.woff" 120
mk assets/x.svg 200
mk assets/logo.png 5000
mk assets/img/hero.jpg 90000
mk stub.txt 10
''',
  "find assets -type f -exec stat -f '%z %N' {} + | sort -n | head -3",
  "has dot.png && has 'tiny subset.woff' && has x.svg && hasnt logo.png && hasnt hero.jpg && hasnt stub.txt",
  "find . -type f -exec stat -f '%z %N' {} + | sort -n | head -3",
  "ls -Sr assets/**/*(.) | head -3")

# 13
C("largest-files", "medium", "biggest file sitting directly in this folder, ignore whatever is in subfolders",
  r'''
mk slides.key 400000
mk budget.xlsx 90000
mk todo.txt 300
mk renders/final.mov 3000000
mk renders/draft.mov 1000000
''',
  "find . -maxdepth 1 -type f " + STAT_BIG + " | head -1",
  "lead slides.key budget.xlsx todo.txt && hasnt final.mov && hasnt draft.mov",
  "find . -type f " + STAT_BIG + " | head -1",
  "ls -S *(.) | head -1")

# 14
C("largest-files", "medium", "Which log file under var is the largest?",
  r'''
mk var/crash/core.dump 900000
mk var/log/app.log 50000
mk var/log/nginx/access.log 400000
mk var/log/nginx/error.log 3000
mk debug.log 800000
''',
  "find var -name '*.log' " + STAT_BIG + " | head -1",
  "lead access.log app.log error.log && hasnt core.dump && hasnt debug.log",
  "find var -type f " + STAT_BIG + " | head -1",
  "ls -S var/**/*.log | head -1")

# 15
C("largest-files", "hard", "top 2 biggest PDFs anywhere in Documents, with their sizes",
  r'''
mk "Documents/Taxes/2024 return.pdf" 800000
mk Documents/manual.pdf 500000
mk Documents/scan.pdf 300000
mk Documents/Taxes/receipt.pdf 100000
mk Documents/slides.key 2000000
mk Downloads/ebook.pdf 5000000
''',
  "find Documents -name '*.pdf' -exec ls -lhS {} + | head -2",
  "has '2024 return.pdf' && has manual.pdf && hasnt scan.pdf && hasnt receipt.pdf && hasnt slides.key && hasnt ebook.pdf && before '2024 return.pdf' manual.pdf && re '781K|800000|784'",
  "ls -lhS Documents/*.pdf | head -2",
  "find Documents -name '*.pdf' " + STAT_BIG + " | head -2")

# 16
C("smallest-files", "medium", "smallest png in assets, could be at any depth",
  r'''
mk assets/logo.png 40000
mk assets/ui/icons/check.png 310
mk assets/ui/icons/close.png 450
mk assets/ui/sprite.svg 90
mk assets/ui/icons/check.png.bak 20
mk favicon.png 100
''',
  "find assets -name '*.png' -exec stat -f '%z %N' {} + | sort -n | head -1",
  "lead check.png close.png logo.png && hasnt sprite.svg && hasnt check.png.bak && hasnt favicon.png",
  "ls -S assets/**/*.png | head -1",
  "ls -Sr assets/**/*.png | head -1")

# 17
C("type-total", "medium", "total size of all the jpg files under here",
  r'''
mk a.jpg 524288
mk trips/b.jpg 262144
mk "trips/day 2/c.jpg" 786432
mk cover.png 1048576
mk jpg-notes.txt 4096
''',
  "find . -name '*.jpg' -exec stat -f %z {} + | awk '{s += $1} END {print s}'",
  size(1572864),
  "du -ch *.jpg | tail -1",
  "find . -name '*.jpg' -exec du -ch {} + | tail -1")

# 18
C("type-total", "hard", "how much room do the photos take? count .jpg and .JPG, some cameras write it uppercase",
  r'''
mk IMG_001.JPG 1048576
mk IMG_002.jpg 1048576
mk card/IMG_003.JPG 524288
mk card/IMG_003.xmp 4096
mk video.MOV 2097152
''',
  "find . -iname '*.jpg' -exec stat -f %z {} + | awk '{s += $1} END {print s}'",
  size(2621440),
  "find . -name '*.jpg' -exec stat -f %z {} + | awk '{s += $1} END {print s}'",
  "find . -iname '*.jpg' -exec du -ck {} + | tail -1")

# 19
C("type-total", "easy", "how big are the .log files in logs altogether",
  r'''
mk logs/mon.log 204800
mk logs/tue.log 204800
mk logs/wed.log 204800
mk logs/last-week.log.gz 1048576
mk logs/README 4096
''',
  "du -ch logs/*.log | tail -1",
  size(614400),
  "du -sh logs",
  "cat logs/*.log | wc -c")

# 20
C("type-total", "medium", "How many megabytes of .mov files are there in footage?",
  r'''
mk footage/a.mov 1048576
mk "footage/day two/b.mov" 3145728
mk footage/c.mp4 2097152
mk footage/a.mov.txt 4096
mk trailer.mov 1048576
''',
  "find footage -name '*.mov' -exec du -cm {} + | tail -1",
  size(4 * M, bare_mb=True),
  "du -sm footage",
  "find footage -name '*.mov' -exec stat -f %z {} + | awk '{s += $1} END {print s / 1048576 \" MB\"}'")

# 21
C("type-total", "hard", "total bytes used by the music in Music, I mean the mp3 and flac files only",
  r'''
mk Music/rock/one.mp3 3000001
mk Music/rock/two.mp3 2500000
mk "Music/jazz/blue train.flac" 4100000
mk Music/jazz/cover.jpg 90000
mk Music/playlist.m3u 300
mk ringtone.mp3 50000
''',
  r"find Music \( -name '*.mp3' -o -name '*.flac' \) -exec stat -f %z {} + | awk '{s += $1} END {print s}'",
  "num 9600001",
  "find Music -name '*.mp3' -o -name '*.flac' -exec stat -f %z {} + | awk '{s += $1} END {print s}'",
  "cat Music/**/*.(mp3|flac) | wc -c")

# 22
C("file-size", "easy", "size of backup.tar.gz in bytes",
  r'''
mk backup.tar.gz 48213
mk backup.tar 51200
mk backup.tar.gz.sig 512
''',
  "stat -f %z backup.tar.gz",
  "num 48213",
  "stat -f %z backup.tar",
  "wc -c < backup.tar.gz")

# 23
C("file-size", "easy", "how large is Final Cut.mov",
  r'''
mk "Final Cut.mov" 2097152
mk "Final Cut (old).mov" 1048576
mk Final 5000
''',
  "ls -lh 'Final Cut.mov'",
  size(2 * M),
  "du -sh .",
  'du -h "Final Cut.mov"')

# 24
C("folder-size", "easy", "which one is bigger, node_modules or vendor",
  r'''
mk node_modules/a/index.js 409600
mk node_modules/b/index.js 409600
mk vendor/bundle/gems.tar 1572864
mk src/main.rb 4096
''',
  "du -sk node_modules vendor | sort -rn | head -1",
  "has vendor && re '[0-9]' && { hasnt node_modules || [[ $(grep -c . \"$out\") -ge 2 ]]; }",
  "du -sh node_modules vendor | sort -r | head -1",
  "du -sh node_modules vendor | sort -rh | head -1")

# 25
C("count", "medium", "does src or tests have more files in it? show the count for both",
  r'''
for i in 1 2 3 4 5 6; do tx src/mod$i.py "x = $i"; done
for i in 1 2 3 4 5; do tx src/core/c$i.py "y = $i"; done
for i in 1 2 3; do tx src/core/io/io$i.py "z = $i"; done
for i in 1 2 3 4 5 6; do tx tests/test_$i.py "t = $i"; done
for i in 1 2 3; do tx tests/fixtures/f$i.json "{}"; done
tx setup.py "pass"
''',
  'for d in src tests; do echo "$d $(find "$d" -type f | wc -l)"; done',
  "pair 14 src && pair 9 tests",
  "ls src tests | wc -l",
  "find src tests -type f | cut -d/ -f1 | sort | uniq -c")
