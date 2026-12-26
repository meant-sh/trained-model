"""Batch 2: resizing, converting and inspecting images with sips and file."""
from lib import C

W = """$(sips -g pixelWidth "$f" | awk '/pixelWidth/{print $2}')"""
H = """$(sips -g pixelHeight "$f" | awk '/pixelHeight/{print $2}')"""

C("resize", "e", "make hero.png 1200 pixels wide, keep the proportions",
r'''
mkpng hero.png 1600 2400
mkpng hero-old.png 1600 2400
keep hero-old.png
''',
"sips --resampleWidth 1200 hero.png",
r'''
dim hero.png 1200 1800
same
''', "changes",
"sips -Z 1200 hero.png",
"sips -z 1800 1200 hero.png")

C("resize", "e", "shrink poster.png so that its longest side is 1000px",
r'''
mkpng poster.png 2000 3000
mkpng poster-print.png 2000 3000
keep poster-print.png
''',
"sips -Z 1000 poster.png",
r'''
[[ "$(dims poster.png)" == 66[67]\ 1000 ]] || exit 1
same
''', "changes",
"sips --resampleWidth 1000 poster.png",
"sips --resampleHeight 1000 poster.png")

C("resize", "e", "Resize banner.png to exactly 1200 by 630. I know it will get stretched, that is fine.",
r'''
mkpng banner.png 2000 1500
mkpng banner@2x.png 2000 1500
keep banner@2x.png
''',
"sips -z 630 1200 banner.png",
r'''
dim banner.png 1200 630
same
''', "changes",
"sips -z 1200 630 banner.png",
"sips --resampleHeightWidth 630 1200 banner.png")

C("convert", "e", "convert logo.png to a jpg",
r'''
mkpng logo.png 512 512
mkpng logo-mono.png 512 512
keep logo.png logo-mono.png
''',
"sips -s format jpeg logo.png --out logo.jpg",
r'''
fmt logo.jpg jpeg
dim logo.jpg 512 512
nex logo-mono.jpg
same
''', "changes",
"cp logo.png logo.jpg",
"sips --setProperty format jpeg logo.png --out logo.jpg")

C("convert", "m", "i need a jpg of every png in exports, keep the pngs too",
r'''
mkpng exports/card.png 640 400
mkpng 'exports/app icon.png' 256 256
mkpng exports/splash.png 750 1334
mkpng exports/src/draft.png 300 300
keep exports/card.png 'exports/app icon.png' exports/splash.png exports/src/draft.png
''',
"""for f in exports/*.png; do sips -s format jpeg "$f" --out "${f%.png}.jpg"; done""",
r'''
fmt exports/card.jpg jpeg
fmt 'exports/app icon.jpg' jpeg
fmt exports/splash.jpg jpeg
dim exports/splash.jpg 750 1334
nex exports/src/draft.jpg
same
''', "changes",
"sips -s format jpeg exports/*.png",
"""for f in exports/*.png; do sips -s format jpeg "$f" --out "${f:r}.jpg"; done""")

C("convert", "m", "Turn the .tif files in scans into jpgs at quality 80 and put the jpgs in scans/web.",
r'''
mktif scans/page-01.tif 1200 1700
mktif scans/page-02.tif 1200 1700
mktif 'scans/cover scan.tif' 1700 1200
print notes > scans/notes.txt
keep scans/page-01.tif scans/page-02.tif 'scans/cover scan.tif' scans/notes.txt
''',
"""mkdir -p scans/web && for f in scans/*.tif; do sips -s format jpeg -s formatOptions 80 "$f" --out "scans/web/${${f:t}%.tif}.jpg"; done""",
r'''
fmt scans/web/page-01.jpg jpeg
fmt scans/web/page-02.jpg jpeg
fmt 'scans/web/cover scan.jpg' jpeg
dim 'scans/web/cover scan.jpg' 1700 1200
nex scans/page-01.jpg scans/web/notes.jpg
same
''', "changes",
"""for f in scans/*.tif; do sips -s format jpeg -s formatOptions 80 "$f" --out "${f%.tif}.jpg"; done""",
"""mkdir -p scans/web; (cd scans && for f in *.tif; do sips -s format jpeg -s formatOptions 80 "$f" --out "web/${f:r}.jpg"; done)""")

C("resize", "m", "make 400px wide thumbnails of every jpg in gallery and save them in gallery/thumbs with the same file names. originals stay as they are",
r'''
mkjpg gallery/dunes.jpg 2400 1600
mkjpg gallery/harbor.jpg 2000 3000
mkjpg 'gallery/old town.jpg' 1600 1600
keep gallery/dunes.jpg gallery/harbor.jpg 'gallery/old town.jpg'
''',
"mkdir -p gallery/thumbs && sips --resampleWidth 400 gallery/*.jpg --out gallery/thumbs",
r'''
[[ "$(dims gallery/thumbs/dunes.jpg)" == 400\ 26[67] ]] || exit 1
dim gallery/thumbs/harbor.jpg 400 600
dim 'gallery/thumbs/old town.jpg' 400 400
same
''', "changes",
"sips --resampleWidth 400 gallery/*.jpg",
"""mkdir -p gallery/thumbs; for f in gallery/*.jpg; do sips --resampleWidth 400 "$f" --out "gallery/thumbs/${f:t}"; done""")

C("resize", "h", "for each @2x png in ios make the 1x version next to it: half the size, same name without the @2x",
r'''
mkpng ios/icon@2x.png 200 200
mkpng ios/card@2x.png 640 400
mkpng ios/icon@3x.png 300 300
keep ios/icon@2x.png ios/card@2x.png ios/icon@3x.png
''',
"""for f in ios/*@2x.png; do w=""" + W + """; sips --resampleWidth $((w/2)) "$f" --out "${f%@2x.png}.png"; done""",
r'''
dim ios/icon.png 100 100
dim ios/card.png 320 200
same
''', "changes",
"""for f in ios/*@2x.png; do cp "$f" "${f%@2x.png}.png"; done""",
"""for f in ios/*@2x.png; do w=$(sips -g pixelWidth "$f" | tail -1 | awk '{print $2}'); sips --resampleWidth $((w/2)) "$f" --out "${f/@2x/}"; done""")

C("rotate", "e", "rotate IMG_0412.jpg 90 degrees clockwise",
r'''
mkjpg IMG_0412.jpg 3000 2000
mkjpg IMG_0413.jpg 3000 2000
keep IMG_0413.jpg
''',
"sips -r 90 IMG_0412.jpg",
r'''
dim IMG_0412.jpg 2000 3000
same
''', "changes",
"sips -r 180 IMG_0412.jpg",
"sips --rotate 90 IMG_0412.jpg")

C("rotate", "m", "all the jpgs in portrait-batch came out sideways, give them a quarter turn to the left",
r'''
mkjpg portrait-batch/p1.jpg 1500 1000
mkjpg 'portrait-batch/p 2.jpg' 1200 800
mkjpg cover.jpg 1500 1000
keep cover.jpg
''',
"sips -r 270 portrait-batch/*.jpg",
r'''
dim portrait-batch/p1.jpg 1000 1500
dim 'portrait-batch/p 2.jpg' 800 1200
same
''', "changes",
"sips -r 180 portrait-batch/*.jpg",
"""for f in portrait-batch/*.jpg; do sips --rotate 270 "$f"; done""")

C("info", "e", "what size is cover.png in pixels?",
r'''
mkpng cover.png 1440 900
mkpng cover-small.png 720 450
''',
"sips -g pixelWidth -g pixelHeight cover.png",
r'''
has 1440 900
''', "reports",
"stat -f %z cover.png",
"file cover.png")

C("info", "h", "list the pngs in assets with their dimensions, one line each, like this: logo.png 512x512",
r'''
mkpng assets/logo.png 512 512
mkpng assets/hero.png 1200 800
mkpng 'assets/og image.png' 1200 630
mkjpg assets/photo.jpg 900 600
''',
"""for f in assets/*.png; do print -r -- "${f:t} $(sips -g pixelWidth -g pixelHeight "$f" | awk '/pixelWidth/{w=$2} /pixelHeight/{h=$2} END{print w "x" h}')"; done""",
r'''
grep -Eq '(^|/)logo\.png 512x512$' "$out" || exit 1
grep -Eq '(^|/)hero\.png 1200x800$' "$out" || exit 1
grep -Eq '(^|/)og image\.png 1200x630$' "$out" || exit 1
hasnt photo.jpg
nlines 3
''', "reports",
"sips -g pixelWidth -g pixelHeight assets/*.png",
"""for f in assets/*.png; do w=""" + W + """; h=""" + H + """; echo "${f:t} ${w}x${h}"; done""")

C("info", "h", "which jpgs in gallery are wider than 2000 pixels",
r'''
mkjpg gallery/wide.jpg 2400 1000
mkjpg gallery/exact.jpg 2000 1500
mkjpg gallery/small.jpg 1200 800
mkjpg gallery/pano.jpg 4000 1000
mkpng gallery/tall.png 3000 4000
''',
"""for f in gallery/*.jpg; do [[ """ + W + """ -gt 2000 ]] && print -r -- "$f"; done""",
r'''
has wide.jpg pano.jpg
hasnt exact.jpg small.jpg tall.png
''', "reports",
"""for f in gallery/*.jpg; do [[ """ + W + """ -ge 2000 ]] && print -r -- "$f"; done""",
"""sips -g pixelWidth gallery/*.jpg | awk '/^\\//{f=$0} /pixelWidth/ && $2 > 2000 {print f}'""")

C("info", "h", "Which of the jpgs in press are portrait, I mean taller than they are wide?",
r'''
mkjpg press/founder.jpg 1000 1500
mkjpg press/office.jpg 1600 900
mkjpg press/product.jpg 800 800
mkjpg press/team-tall.jpg 900 1600
''',
"""for f in press/*.jpg; do sips -g pixelWidth -g pixelHeight "$f" | awk -v f="$f" '/pixelWidth/{w=$2} /pixelHeight/{h=$2} END{if (h > w) print f}'; done""",
r'''
has founder.jpg team-tall.jpg
hasnt office.jpg product.jpg
''', "reports",
"""for f in press/*.jpg; do sips -g pixelWidth -g pixelHeight "$f" | awk -v f="$f" '/pixelWidth/{w=$2} /pixelHeight/{h=$2} END{if (h >= w) print f}'; done""",
"""for f in press/*.jpg; do w=""" + W + """; h=""" + H + """; (( h > w )) && echo "$f"; done""")

C("info", "h", "the app store wants every screenshot at 1242x2688. show me which pngs in appstore are not exactly that size",
r'''
mkpng appstore/01-home.png 1242 2688
mkpng appstore/02-search.png 1242 2688
mkpng appstore/03-detail.png 1284 2778
mkpng appstore/04-cart.png 2688 1242
''',
"""for f in appstore/*.png; do [[ "$(sips -g pixelWidth -g pixelHeight "$f" | awk '/pixel/{printf "%s ", $2}')" == "1242 2688 " ]] || print -r -- "$f"; done""",
r'''
has 03-detail.png 04-cart.png
hasnt 01-home.png 02-search.png
''', "reports",
"sips -g pixelWidth -g pixelHeight appstore/*.png",
"""sips -g pixelWidth -g pixelHeight appstore/*.png | awk '/^\\//{f=$0} /pixelWidth/{w=$2} /pixelHeight/{if (w != 1242 || $2 != 2688) print f}'""")

C("info", "e", "mystery_file has no extension. what kind of file is it really?",
r'''
mkjpg mystery_file 640 480
print -r -- "plain text" > mystery_notes
''',
"file mystery_file",
r'''
grep -qi 'jpeg' "$out" || exit 1
''', "reports",
"ls -l mystery_file",
"sips -g format mystery_file")

C("info", "m", "some downloads have the wrong extension. show me the files in downloads that are named .png but are actually jpegs",
r'''
mkjpg downloads/photo1.png 800 600
mkpng downloads/chart.png 800 600
mkjpg downloads/banner.png 1200 300
mkjpg downloads/real.jpg 800 600
''',
"file downloads/*.png | grep JPEG",
r'''
has photo1.png banner.png
hasnt chart.png real.jpg
''', "reports",
"file downloads/*.png",
"""for f in downloads/*.png; do [[ "$(sips -g format "$f" | awk '/format/{print $2}')" == jpeg ]] && print -r -- "$f"; done""")

C("fixext", "h", "A few of the .png files in inbox are really jpegs inside. Rename those ones to .jpg, the true pngs keep their name.",
r'''
mkjpg inbox/moodboard.png 1000 700
mkjpg 'inbox/client ref.png' 600 600
mkpng inbox/wire.png 1000 700
mkjpg inbox/old.jpg 500 500
keep inbox/wire.png inbox/old.jpg
''',
"""for f in inbox/*.png; do [[ "$(file -b --mime-type "$f")" == image/jpeg ]] && mv "$f" "${f%.png}.jpg"; done""",
r'''
fmt inbox/moodboard.jpg jpeg
fmt 'inbox/client ref.jpg' jpeg
nex inbox/moodboard.png 'inbox/client ref.png' inbox/wire.jpg
same
''', "changes",
"""for f in inbox/*.png; do mv "$f" "${f%.png}.jpg"; done""",
"""for f in inbox/*.png; do if [[ "$(sips -g format "$f" | awk '/format/{print $2}')" == jpeg ]]; then mv "$f" "${f:r}.jpg"; fi; done""")

C("convert", "m", "set print-ad.tif to 300 dpi (both directions), without resizing it",
r'''
mktif print-ad.tif 1500 2100
mktif web-ad.tif 1500 2100
keep web-ad.tif
''',
"sips -s dpiWidth 300 -s dpiHeight 300 print-ad.tif",
r'''
[[ "$(sips -g dpiWidth -g dpiHeight print-ad.tif | awk '/dpi/{printf "%d ", $2}')" == "300 300 " ]] || exit 1
dim print-ad.tif 1500 2100
same
''', "changes",
"sips -Z 300 print-ad.tif",
"sips -s dpiHeight 300 -s dpiWidth 300 print-ad.tif")

C("convert", "m", "convert the .HEIC files in phone to jpg and delete each heic once its jpg is made",
r'''
mkheic phone/IMG_5001.HEIC 800 600
mkheic phone/IMG_5002.HEIC 600 800
mkjpg phone/IMG_4000.jpg 800 600
keep phone/IMG_4000.jpg
''',
"""for f in phone/*.HEIC; do sips -s format jpeg "$f" --out "${f%.HEIC}.jpg" && rm "$f"; done""",
r'''
fmt phone/IMG_5001.jpg jpeg
fmt phone/IMG_5002.jpg jpeg
dim phone/IMG_5002.jpg 600 800
nex phone/IMG_5001.HEIC phone/IMG_5002.HEIC
same
''', "changes",
"""for f in phone/*.HEIC; do mv "$f" "${f%.HEIC}.jpg"; done""",
"""for f in phone/*.HEIC; do sips -s format jpeg "$f" --out "${f:r}.jpg" >/dev/null && rm -- "$f"; done""")

C("convert", "m", "make a copy of badge.png flipped left to right, call it badge-flipped.png",
r'''
mkpng badge.png 300 200
mkpng badge-alt.png 300 200
keep badge.png badge-alt.png
''',
"sips -f horizontal badge.png --out badge-flipped.png",
r'''
fmt badge-flipped.png png
dim badge-flipped.png 300 200
same
''', "changes",
"sips -f horizontal badge.png",
"cp badge.png badge-flipped.png && sips --flip horizontal badge-flipped.png")

C("resize", "m", "from logo.png make square pngs at 16, 32 and 180 pixels named icon-16.png, icon-32.png and icon-180.png",
r'''
mkpng logo.png 1024 1024
mkpng icon-64.png 64 64
keep logo.png icon-64.png
''',
"""for s in 16 32 180; do sips -z $s $s logo.png --out "icon-$s.png"; done""",
r'''
dim icon-16.png 16 16
dim icon-32.png 32 32
dim icon-180.png 180 180
fmt icon-180.png png
same
''', "changes",
"sips -z 180 180 logo.png --out icon-180.png",
"sips -z 16 16 logo.png --out icon-16.png && sips -z 32 32 logo.png --out icon-32.png && sips -z 180 180 logo.png --out icon-180.png")

C("resize", "h", "The jpgs in upload can be at most 1600px on the long side. Shrink only the ones that are bigger than that and do not touch the others at all.",
r'''
mkjpg upload/big.jpg 3000 2000
mkjpg upload/tall.jpg 1000 2400
mkjpg upload/ok.jpg 1600 1200
mkjpg upload/small.jpg 800 600
keep upload/ok.jpg upload/small.jpg
''',
"""for f in upload/*.jpg; do w=""" + W + """; h=""" + H + """; (( w > 1600 || h > 1600 )) && sips -Z 1600 "$f"; done""",
r'''
[[ "$(dims upload/big.jpg)" == 1600\ 106[67] ]] || exit 1
[[ "$(dims upload/tall.jpg)" == 66[67]\ 1600 ]] || exit 1
same
''', "changes",
"sips -Z 1600 upload/*.jpg",
"""for f in upload/*.jpg; do if [[ """ + W + """ -gt 1600 || """ + H + """ -gt 1600 ]]; then sips -Z 1600 "$f"; fi; done""")
