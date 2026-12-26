"""Image cases: sips conversions, resizing, edits, facts, folders, and PDF pages."""
from common import C, chk

WIDTH = """$(sips -g pixelWidth %s | awk '/pixelWidth/{print $2}')"""

# ---- convert ----

C("sips-convert", "changes", "logo.png as jpeg",
  """
mk 400 300 logo.png; mk 800 600 'logo@2x.png'; mk 200 150 logo-old.jpg jpeg
print 'brand assets, do not edit' > README.txt
""",
  "sips -s format jpeg logo.png --out logo.jpg",
  chk('o=$(first logo.jpg logo.jpeg)', '[ "$(fmt $o)" = jpeg ]', '[ "$(dim $o)" = 400x300 ]',
      "[ ! -e 'logo@2x.jpg' ]", 'kept'),
  "cp logo.png logo.jpg",
  "sips -s format jpeg logo.png --out logo.jpeg", img=True)

C("sips-convert", "changes", "banner.jpg needs to be a png too. keep the jpg",
  """
mk 1200 300 banner.jpg jpeg; mk 1200 300 banner-draft.jpg jpeg; mk 300 75 banner-small.png
""",
  "sips -s format png banner.jpg --out banner.png",
  chk('[ "$(fmt banner.png)" = png ]', '[ "$(dim banner.png)" = 1200x300 ]', '[ ! -e banner-draft.png ]', 'kept'),
  "mv banner.jpg banner.png",
  "sips --setProperty format png banner.jpg --out banner.png", img=True)

C("sips-convert", "changes", "IMG_0412.HEIC to jpg pls",
  """
mk 800 600 IMG_0412.HEIC heic; mk 600 800 IMG_0413.HEIC heic; mk 800 600 IMG_0411.jpg jpeg
""",
  "sips -s format jpeg IMG_0412.HEIC --out IMG_0412.jpg",
  chk('o=$(first IMG_0412.jpg IMG_0412.jpeg)', '[ "$(fmt $o)" = jpeg ]', '[ "$(dim $o)" = 800x600 ]',
      '[ ! -e IMG_0413.jpg ]', 'kept'),
  "sips -s format jpeg *.HEIC --out .",
  "sips -s format jpeg IMG_0412.HEIC --out IMG_0412.jpeg", img=True)

C("sips-convert", "changes", "The print shop wants a TIFF. Can you make one from 'scan 03.png'?",
  """
mk 600 800 'scan 03.png'; mk 600 800 'scan 02.png'; mk 300 400 'scan 03 (copy).png'
""",
  "sips -s format tiff 'scan 03.png' --out 'scan 03.tiff'",
  chk("o=$(first 'scan 03.tiff' 'scan 03.tif')", '[ "$(fmt "$o")" = tiff ]', '[ "$(dim "$o")" = 600x800 ]',
      "[ ! -e 'scan 02.tiff' ]", 'kept'),
  "sips -s format tiff scan 03.png --out scan 03.tiff",
  "sips -s format tiff 'scan 03.png' --out 'scan 03.tif'", img=True)

C("sips-convert", "changes", "make gif version of sticker.png",
  """
mk 256 256 sticker.png; mk 256 256 sticker-alt.png; print 'old' > sticker.txt
""",
  "sips -s format gif sticker.png --out sticker.gif",
  chk('[ "$(fmt sticker.gif)" = gif ]', '[ "$(dim sticker.gif)" = 256x256 ]', 'kept'),
  "sips -s format gif sticker.png",
  "sips -s format gif --out sticker.gif sticker.png", img=True)

C("sips-convert", "changes", "old-chart.bmp is huge, save it as png instead and get rid of the bmp",
  """
mk 640 480 old-chart.bmp bmp; mk 640 480 old-chart-2.bmp bmp; mk 320 240 new-chart.png
""",
  "sips -s format png old-chart.bmp --out old-chart.png && rm old-chart.bmp",
  chk('[ "$(fmt old-chart.png)" = png ]', '[ "$(dim old-chart.png)" = 640x480 ]', '[ ! -e old-chart.bmp ]',
      'kept ./old-chart.bmp'),
  "mv old-chart.bmp old-chart.png",
  "sips -s format png old-chart.bmp -o old-chart.png; rm old-chart.bmp", img=True)

C("sips-convert", "changes", "how do I turn vacation.jpg into a heic to save space? I still want the original",
  """
mk 1600 1200 vacation.jpg jpeg; mk 1600 1200 vacation-2.jpg jpeg
""",
  "sips -s format heic vacation.jpg --out vacation.heic",
  chk('[ "$(fmt vacation.heic)" = heic ]', '[ "$(dim vacation.heic)" = 1600x1200 ]', '[ ! -e vacation-2.heic ]', 'kept'),
  "cp vacation.jpg vacation.heic",
  "sips -s format heic vacation.jpg -o vacation.heic", img=True)

C("sips-convert", "changes", "export poster.tiff as poster.jpg with jpeg quality 60",
  """
mk 640 480 poster.tiff tiff; mk 640 480 poster-v1.tiff tiff
""",
  "sips -s format jpeg -s formatOptions 60 poster.tiff --out poster.jpg",
  chk('[ "$(fmt poster.jpg)" = jpeg ]', '[ "$(dim poster.jpg)" = 640x480 ]',
      'sips -s format jpeg -s formatOptions 60 $E/orig/poster.tiff --out $E/want.jpg >/dev/null 2>&1',
      'near poster.jpg $E/want.jpg', 'kept'),
  "sips -s format jpeg poster.tiff --out poster.jpg",
  "sips -s formatOptions 60 -s format jpeg poster.tiff -o poster.jpg", img=True)

C("sips-convert", "changes", "I need a JPEG of mockup.png at 85% quality, named mockup-web.jpg.",
  """
mk 800 600 mockup.png; mk 800 600 mockup-dark.png; mk 100 75 mockup-web.png
""",
  "sips -s format jpeg -s formatOptions 85 mockup.png --out mockup-web.jpg",
  chk('[ "$(fmt mockup-web.jpg)" = jpeg ]', '[ "$(dim mockup-web.jpg)" = 800x600 ]',
      'sips -s format jpeg -s formatOptions 85 $E/orig/mockup.png --out $E/want.jpg >/dev/null 2>&1',
      'near mockup-web.jpg $E/want.jpg', 'kept'),
  "sips -s format jpeg -s formatOptions low mockup.png --out mockup-web.jpg",
  "sips -s formatOptions 85 -s format jpeg mockup.png --out mockup-web.jpg", img=True)

# ---- resize ----

C("sips-resize", "changes", "shrink hero.png so its longest side is 800px and save taht as hero-800.png",
  """
mk 1600 1200 hero.png; mk 1600 400 hero-wide.png
""",
  "sips -Z 800 hero.png --out hero-800.png",
  chk('[ "$(dim hero-800.png)" = 800x600 ]', '[ "$(fmt hero-800.png)" = png ]', 'kept'),
  "sips -z 800 800 hero.png --out hero-800.png",
  "sips --resampleHeightWidthMax 800 hero.png --out hero-800.png", img=True)

C("sips-resize", "changes", "resize tall.jpg itself so neither side is over 500 px",
  """
mk 900 1500 tall.jpg jpeg; mk 900 1500 tall-backup.jpg jpeg; mk 900 1500 tall.png
""",
  "sips -Z 500 tall.jpg",
  chk('[ "$(dim tall.jpg)" = 300x500 ]', '[ "$(fmt tall.jpg)" = jpeg ]', 'kept ./tall.jpg'),
  "sips --resampleWidth 500 tall.jpg",
  "sips -Z 500 tall.jpg --out tall.jpg", img=True)

C("sips-resize", "changes", "make a 300 pixel wide copy of poster.png called poster-300.png, keep the proportions",
  """
mk 600 900 poster.png; mk 600 900 poster-b.png
""",
  "sips --resampleWidth 300 poster.png --out poster-300.png",
  chk('[ "$(dim poster-300.png)" = 300x450 ]', 'kept'),
  "sips -Z 300 poster.png --out poster-300.png",
  "sips -z 450 300 poster.png --out poster-300.png", img=True)

C("sips-resize", "changes", "portrait.jpg scaled to 400 tall, same proportions, into thumbs/ under the same filename",
  """
mkdir thumbs
mk 1200 800 portrait.jpg jpeg; mk 1200 800 landscape.jpg jpeg; mk 150 100 thumbs/landscape.jpg jpeg
""",
  "sips --resampleHeight 400 portrait.jpg --out thumbs/portrait.jpg",
  chk('[ "$(dim thumbs/portrait.jpg)" = 600x400 ]', '[ "$(fmt thumbs/portrait.jpg)" = jpeg ]', 'kept'),
  "sips -Z 400 portrait.jpg --out thumbs/portrait.jpg",
  "sips --resampleHeight 400 portrait.jpg --out thumbs", img=True)

C("sips-resize", "changes",
  "I need banner.png stretched to exactly 1200 wide by 300 high. Write it to banner-1200x300.png",
  """
mk 1000 500 banner.png; mk 1000 500 banner-old.png
""",
  "sips -z 300 1200 banner.png --out banner-1200x300.png",
  chk('[ "$(dim banner-1200x300.png)" = 1200x300 ]', 'kept'),
  "sips -z 1200 300 banner.png --out banner-1200x300.png",
  "sips --resampleHeightWidth 300 1200 banner.png --out banner-1200x300.png", img=True)

C("sips-resize", "changes", "scale map.png down to 50% and save as map-half.png",
  """
mk 900 600 map.png; mk 900 600 map-labels.png
""",
  "sips --resampleWidth $(( " + WIDTH % "map.png" + " / 2 )) map.png --out map-half.png",
  chk('[ "$(dim map-half.png)" = 450x300 ]', 'kept'),
  "sips -Z 50 map.png --out map-half.png",
  "sips -z 300 450 map.png --out map-half.png", img=True)

C("sips-resize", "changes",
  "big-render.png is way too large, make it a quarter of its current width and height. overwrite the file",
  """
mk 2000 1200 big-render.png; mk 2000 1200 big-render-final.png
""",
  "sips --resampleWidth $(( " + WIDTH % "big-render.png" + " / 4 )) big-render.png",
  chk('[ "$(dim big-render.png)" = 500x300 ]', '[ "$(fmt big-render.png)" = png ]', 'kept ./big-render.png'),
  "sips -Z 25 big-render.png",
  "sips -z 300 500 big-render.png", img=True)

C("sips-resize", "changes", "300px wide jpeg thumbnail of 'product shot.png', call it thumb.jpg",
  """
mk 1500 1000 'product shot.png'; mk 1500 1000 'product shot 2.png'; mk 80 80 thumb.png
""",
  "sips -s format jpeg --resampleWidth 300 'product shot.png' --out thumb.jpg",
  chk('[ "$(dim thumb.jpg)" = 300x200 ]', '[ "$(fmt thumb.jpg)" = jpeg ]', 'kept'),
  "sips -Z 300 'product shot.png' --out thumb.jpg",
  "sips --resampleWidth 300 -s format jpeg 'product shot.png' -o thumb.jpg", img=True)

# ---- edit ----

C("sips-edit", "changes", "rotate sideways.png 90 degrees clockwise, overwrite it",
  """
mk 800 600 sideways.png; mk 800 600 upright.png
""",
  "sips -r 90 sideways.png",
  chk('sips -r 90 $E/orig/sideways.png --out $E/want.png >/dev/null 2>&1', 'samepix sideways.png $E/want.png',
      'kept ./sideways.png'),
  "sips -r 270 sideways.png",
  "sips --rotate 90 sideways.png --out sideways.png", img=True)

C("sips-edit", "changes", "upside-down.png is upside down (rotated 180). write a corrected copy to fixed.png",
  """
mk 640 480 upside-down.png; mk 640 480 other.png
""",
  "sips -r 180 upside-down.png --out fixed.png",
  chk('sips -r 180 $E/orig/upside-down.png --out $E/want.png >/dev/null 2>&1', 'samepix fixed.png $E/want.png', 'kept'),
  "sips -f vertical upside-down.png --out fixed.png",
  "cp upside-down.png fixed.png && sips -r 180 fixed.png", img=True)

C("sips-edit", "changes", "turn scan.png a quarter turn to the left and save the result as scan-left.png",
  """
mk 600 800 scan.png; mk 600 800 scan-2.png
""",
  "sips -r 270 scan.png --out scan-left.png",
  chk('sips -r 270 $E/orig/scan.png --out $E/want.png >/dev/null 2>&1', 'samepix scan-left.png $E/want.png', 'kept'),
  "sips -r 90 scan.png --out scan-left.png",
  "sips -r -90 scan.png --out scan-left.png", img=True)

C("sips-edit", "changes", "mirror selfie.png left to right -> selfie-mirrored.png",
  """
mk 480 640 selfie.png; mk 480 640 selfie-raw.png
""",
  "sips -f horizontal selfie.png --out selfie-mirrored.png",
  chk('sips -f horizontal $E/orig/selfie.png --out $E/want.png >/dev/null 2>&1',
      'samepix selfie-mirrored.png $E/want.png', 'kept'),
  "sips -f vertical selfie.png --out selfie-mirrored.png",
  "sips --flip horizontal selfie.png -o selfie-mirrored.png", img=True)

C("sips-edit", "changes", "Flip reflection.png top to bottom. Change the file itself, no copy.",
  """
mk 500 400 reflection.png; mk 500 400 reflection-source.png
""",
  "sips -f vertical reflection.png",
  chk('sips -f vertical $E/orig/reflection.png --out $E/want.png >/dev/null 2>&1',
      'samepix reflection.png $E/want.png', 'kept ./reflection.png'),
  "sips -f horizontal reflection.png",
  "sips --flip vertical reflection.png", img=True)

C("sips-edit", "changes", "crop wide.png to a 400x400 square from the middle, call it square.png",
  """
mk 1200 600 wide.png; mk 1200 600 wide-2.png
""",
  "sips -c 400 400 wide.png --out square.png",
  chk('[ "$(dim square.png)" = 400x400 ]', 'sips -c 400 400 $E/orig/wide.png --out $E/want.png >/dev/null 2>&1',
      'samepix square.png $E/want.png', 'kept'),
  "sips -z 400 400 wide.png --out square.png",
  "sips --cropToHeightWidth 400 400 wide.png --out square.png", img=True)

C("sips-edit", "changes",
  "crop header.png to 800 wide and 200 high around the centre and write header-crop.png",
  """
mk 1000 600 header.png; mk 1000 600 footer.png
""",
  "sips -c 200 800 header.png --out header-crop.png",
  chk('[ "$(dim header-crop.png)" = 800x200 ]', 'sips -c 200 800 $E/orig/header.png --out $E/want.png >/dev/null 2>&1',
      'samepix header-crop.png $E/want.png', 'kept'),
  "sips -c 800 200 header.png --out header-crop.png",
  "sips --cropToHeightWidth 200 800 header.png --out header-crop.png", img=True)

C("sips-edit", "changes", "pad thumb.png out to 500x500 on a white background, as thumb-padded.png",
  """
mk 400 300 thumb.png; mk 400 300 thumb-b.png
""",
  "sips -p 500 500 --padColor FFFFFF thumb.png --out thumb-padded.png",
  chk('[ "$(dim thumb-padded.png)" = 500x500 ]',
      'sips -p 500 500 --padColor FFFFFF $E/orig/thumb.png --out $E/want.png >/dev/null 2>&1',
      'samepix thumb-padded.png $E/want.png', 'kept'),
  "sips -p 500 500 thumb.png --out thumb-padded.png",
  "sips --padToHeightWidth 500 500 --padColor FFFFFF thumb.png --out thumb-padded.png", img=True)

C("sips-edit", "changes", "set print.png to 300 dpi in the file. don't resample, pixel size stays",
  """
mk 1200 900 print.png; mk 1200 900 print-proof.png
""",
  "sips -s dpiWidth 300 -s dpiHeight 300 print.png",
  chk('[ "$(sips -g dpiWidth print.png | awk \'/dpiWidth/{print int($2)}\')" = 300 ]',
      '[ "$(sips -g dpiHeight print.png | awk \'/dpiHeight/{print int($2)}\')" = 300 ]',
      '[ "$(dim print.png)" = 1200x900 ]', 'kept ./print.png'),
  "sips -s dpiWidth 300 print.png",
  "sips -s dpiHeight 300 -s dpiWidth 300 print.png", img=True)

# ---- facts ----

C("sips-info", "reports", "how big is cover.png in pixels?",
  """
mk 1024 768 cover.png; mk 512 384 cover-small.png
""",
  "sips -g pixelWidth -g pixelHeight cover.png",
  chk('grep -q 1024 $O', 'grep -q 768 $O', '! grep -q 512 $O', 'kept'),
  "sips -g pixelWidth -g pixelHeight cover-small.png",
  "file cover.png", img=True)

C("sips-info", "reports", "mystery.dat won't open anywhere. What image format is it really?",
  """
mk 320 240 mystery.dat jpeg; mk 320 240 known.png
""",
  "file mystery.dat",
  chk("grep -Eiq 'jpe?g' $O", 'kept'),
  "ls -l mystery.dat",
  "sips -g format mystery.dat", img=True)

C("sips-info", "reports", "whats the dpi on flyer.tiff",
  """
mk 640 480 flyer.tiff tiff; sips -s dpiWidth 150 -s dpiHeight 150 flyer.tiff >/dev/null 2>&1
mk 640 480 flyer-web.png
""",
  "sips -g dpiWidth -g dpiHeight flyer.tiff",
  chk("grep -Eq '(^|[^0-9])150' $O", 'kept'),
  "sips -g dpiWidth -g dpiHeight flyer-web.png",
  "sips -g all flyer.tiff", img=True)

C("sips-info", "reports", "list the pngs in shots/ that are wider than 1000 pixels",
  """
mkdir shots
mk 1440 900 'shots/home page.png'; mk 800 600 shots/login.png; mk 1000 800 shots/settings.png
mk 2000 300 shots/ribbon.png; mk 3000 2000 shots/photo.jpg jpeg; mk 600 1400 shots/tall.png
""",
  """for f in shots/*.png; do [ "$(sips -g pixelWidth "$f" | awk '/pixelWidth/{print $2}')" -gt 1000 ] && echo "$f"; done""",
  chk("grep -q 'home page.png' $O", 'grep -q ribbon.png $O', "! grep -Eq 'login|settings|photo|tall' $O", 'kept'),
  """for f in shots/*.png; do [ "$(sips -g pixelWidth "$f" | awk '/pixelWidth/{print $2}')" -ge 1000 ] && echo "$f"; done""",
  """sips -g pixelWidth shots/*.png | awk '/^\\//{f=$0} /pixelWidth/ && $2>1000{print f}'""", img=True)

C("sips-info", "reports", "Print the width and height of every jpg in gallery, please.",
  """
mkdir gallery
mk 640 480 gallery/beach.jpg jpeg; mk 333 500 gallery/city.jpg jpeg; mk 1280 720 'gallery/night market.jpg' jpeg
mk 222 111 gallery/map.png; print 'captions' > gallery/captions.txt
""",
  "sips -g pixelWidth -g pixelHeight gallery/*.jpg",
  chk('grep -q beach $O', 'grep -q city $O', "grep -q 'night market' $O",
      'for n in 640 480 333 500 1280 720; do grep -q $n $O || exit 1; done', '! grep -q 222 $O', 'kept'),
  "ls -l gallery/*.jpg",
  "file gallery/*.jpg", img=True)

C("sips-info", "reports", "does overlay.png have an alpha channel",
  """
print -r -- '%s' | base64 -d > overlay.png
mk 16 12 flat.png
""" % __import__("pnglib").b64(__import__("pnglib").base_rgba()),
  "sips -g hasAlpha overlay.png",
  chk("grep -Eiq 'yes|rgba' $O", 'kept'),
  "sips -g hasAlpha flat.png",
  "file overlay.png", img=True)

# ---- folders ----

C("sips-batch", "changes", "I want jpeg copies of every png in shots, in a new folder called shots-jpg",
  """
mkdir shots
mk 800 600 shots/home.png; mk 640 480 shots/login.png; mk 400 300 'shots/sign up.png'
mk 320 240 shots/old.jpg jpeg; print 'todo: retake login' > shots/notes.txt
""",
  "mkdir shots-jpg && sips -s format jpeg shots/*.png --out shots-jpg",
  chk('for n in home login "sign up"; do o=$(first "shots-jpg/$n.jpg" "shots-jpg/$n.jpeg") || exit 1; [ "$(fmt "$o")" = jpeg ] || exit 1; done',
      '[ "$(dim "$(first shots-jpg/home.jpg shots-jpg/home.jpeg)")" = 800x600 ]',
      '[ "$(find shots-jpg -type f | wc -l)" -eq 3 ]', 'kept'),
  "mkdir shots-jpg && cp shots/*.png shots-jpg",
  """mkdir -p shots-jpg; for f in shots/*.png; do sips -s format jpeg "$f" --out "shots-jpg/${f:t:r}.jpg"; done""",
  img=True)

C("sips-batch", "changes",
  "Resize all the JPEGs in photos to at most 1024 on the long side and put the results in the web folder. The originals stay as they are.",
  """
mkdir photos web
mk 2000 1500 photos/dsc_0001.jpg jpeg; mk 1500 2000 photos/dsc_0002.jpg jpeg; mk 2048 1024 'photos/pano 1.jpg' jpeg
mk 2000 1500 photos/raw.png; print '<html></html>' > web/index.html
""",
  "sips -Z 1024 photos/*.jpg --out web",
  chk('[ "$(dim web/dsc_0001.jpg)" = 1024x768 ]', '[ "$(dim web/dsc_0002.jpg)" = 768x1024 ]',
      '[ "$(dim "web/pano 1.jpg")" = 1024x512 ]', '[ "$(find web -type f | wc -l)" -eq 4 ]', 'kept'),
  "sips -Z 1024 photos/*.jpg",
  """for f in photos/*.jpg; do sips -Z 1024 "$f" --out "web/${f:t}"; done""", img=True)

C("sips-batch", "changes",
  "make 200px-max thumbnails of the jpgs in gallery into thumbs/, but skip any that already have a thumbnail there",
  """
mkdir gallery thumbs
mk 1200 800 gallery/beach.jpg jpeg; mk 1200 800 gallery/city.jpg jpeg; mk 800 1200 gallery/forest.jpg jpeg
mk 150 100 thumbs/city.jpg jpeg
""",
  """for f in gallery/*.jpg; do [ -e "thumbs/${f:t}" ] || sips -Z 200 "$f" --out "thumbs/${f:t}"; done""",
  chk('[ "$(dim thumbs/beach.jpg)" = 200x133 ]', '[ "$(dim thumbs/forest.jpg)" = 133x200 ]',
      '[ "$(dim thumbs/city.jpg)" = 150x100 ]', 'kept'),
  "sips -Z 200 gallery/*.jpg --out thumbs",
  """for f in gallery/*.jpg; do [[ -f thumbs/$f:t ]] && continue; sips -Z 200 "$f" --out thumbs; done""", img=True)

C("sips-batch", "changes", "all the pngs in scans came out upside down, rotate them 180 in place",
  """
mkdir -p scans/archive
mk 600 800 scans/p1.png; mk 600 800 scans/p2.png; mk 800 600 'scans/p 3.png'
mk 600 800 scans/cover.jpg jpeg; mk 600 800 scans/archive/old.png
""",
  "sips -r 180 scans/*.png",
  chk('for n in p1 p2 "p 3"; do sips -r 180 "$E/orig/scans/$n.png" --out $E/want.png >/dev/null 2>&1; samepix "scans/$n.png" $E/want.png || exit 1; done',
      "kept ./scans/p1.png ./scans/p2.png './scans/p 3.png'"),
  "sips -r 180 scans/**/*.png",
  """for f in scans/*.png; do sips -r 180 "$f"; done""", img=True)

C("sips-batch", "changes",
  "convert the HEICs in 'iPhone import' to jpg, next to the originals. keep the heic files",
  """
mkdir 'iPhone import'
mk 800 600 'iPhone import/IMG_2001.HEIC' heic; mk 600 800 'iPhone import/IMG_2002.HEIC' heic
mk 640 480 'iPhone import/IMG 2003 edited.HEIC' heic; print 'not really a movie' > 'iPhone import/clip.mov'
""",
  """for f in 'iPhone import'/*.HEIC; do sips -s format jpeg "$f" --out "${f:r}.jpg"; done""",
  chk('cd "iPhone import"',
      'for n in IMG_2001 IMG_2002 "IMG 2003 edited"; do o=$(first "$n.jpg" "$n.jpeg") || exit 1; [ "$(fmt "$o")" = jpeg ] || exit 1; done',
      '[ "$(dim "$(first IMG_2002.jpg IMG_2002.jpeg)")" = 600x800 ]', 'cd ..', 'kept'),
  "sips -s format jpeg iPhone import/*.HEIC --out .",
  "sips -s format jpeg 'iPhone import'/*.HEIC --out 'iPhone import'", img=True)

C("sips-batch", "changes", "all bmp files here should become png, then the bmps can go",
  """
mkdir sub
mk 320 240 chart.bmp bmp; mk 200 200 icon.bmp bmp; mk 400 100 'title bar.bmp' bmp
mk 100 100 keep.png; mk 320 240 sub/nested.bmp bmp
""",
  """for f in *.bmp; do sips -s format png "$f" --out "${f:r}.png" && rm "$f"; done""",
  chk('for n in chart icon "title bar"; do [ "$(fmt "$n.png")" = png ] || exit 1; [ ! -e "$n.bmp" ] || exit 1; done',
      '[ "$(dim "title bar.png")" = 400x100 ]', "kept ./chart.bmp ./icon.bmp './title bar.bmp'"),
  """for f in *.bmp; do mv "$f" "${f:r}.png"; done""",
  "sips -s format png *.bmp --out . && rm *.bmp", img=True)

C("sips-batch", "changes",
  "Under archive/ there are .tiff files at various depths. Give each one a png version right beside it, and leave the tiffs alone.",
  """
mkdir -p archive/2019/q3
mk 300 200 archive/a.tiff tiff; mk 200 300 archive/2019/b.tiff tiff; mk 240 240 'archive/2019/q3/c final.tiff' tiff
print 'index of scans' > archive/2019/notes.txt
""",
  """find archive -name '*.tiff' -exec sh -c 'sips -s format png "$1" --out "${1%.tiff}.png"' _ {} \\;""",
  chk('for n in archive/a archive/2019/b "archive/2019/q3/c final"; do [ "$(fmt "$n.png")" = png ] || exit 1; done',
      '[ "$(dim archive/2019/b.png)" = 200x300 ]', 'kept'),
  "sips -s format png archive/*.tiff --out archive",
  """for f in archive/**/*.tiff; do sips -s format png "$f" --out "${f:r}.png"; done""", img=True)

C("sips-batch", "changes",
  "any jpg in this folder wider than 1000px should be shrunk to 1000 wide, in place. don't touch the smaller ones",
  """
mk 2000 500 pano.jpg jpeg; mk 1500 1000 dsc1.jpg jpeg; mk 800 600 small.jpg jpeg
mk 1000 750 exact.jpg jpeg; mk 1500 1000 big.png
""",
  """for f in *.jpg; do [ "$(sips -g pixelWidth "$f" | awk '/pixelWidth/{print $2}')" -gt 1000 ] && sips --resampleWidth 1000 "$f"; done""",
  chk('[ "$(dim pano.jpg)" = 1000x250 ]', '[[ "$(dim dsc1.jpg)" == 1000x66[67] ]]', 'kept ./pano.jpg ./dsc1.jpg'),
  "sips --resampleWidth 1000 *.jpg",
  """for f in *.jpg; do w=$(sips -g pixelWidth "$f" | awk 'END{print $2}'); (( w > 1000 )) && sips -Z 1000 "$f"; done""",
  img=True)

# ---- pdf ----

C("sips-pdf", "changes", "make a pdf out of signed-form.png (signed-form.pdf)",
  """
mk 600 800 signed-form.png; mk 600 800 blank-form.png
""",
  "sips -s format pdf signed-form.png --out signed-form.pdf",
  chk('[ "$(head -c 5 signed-form.pdf)" = %PDF- ]', '[ ! -e blank-form.pdf ]', 'kept'),
  "cp signed-form.png signed-form.pdf",
  "sips -s format pdf signed-form.png -o signed-form.pdf", img=True)

C("sips-pdf", "changes", "can you render invoice.pdf as a png image? name it invoice.png",
  """
mk 600 800 $E/inv.png; sips -s format pdf $E/inv.png --out invoice.pdf >/dev/null 2>&1
sips -s format pdf $E/inv.png --out invoice-2.pdf >/dev/null 2>&1
""",
  "sips -s format png invoice.pdf --out invoice.png",
  chk('[ "$(fmt invoice.png)" = png ]', '[ "$(dim invoice.png)" = 600x800 ]', '[ ! -e invoice-2.png ]', 'kept'),
  "cp invoice.pdf invoice.png",
  "sips -s format png invoice.pdf -o invoice.png", img=True)
