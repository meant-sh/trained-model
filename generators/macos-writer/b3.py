from common import *
I = "images"; D = "documents"; AU = "audio"; PL = "plist"

case(I, "convert logo.png to a jpeg",
 S(r'''mkimg 240 160 png logo.png
mkimg 120 80 jpeg logo-old.jpg
printf 'brand colours\n' > logo-notes.txt''', pre=BMP),
 "sips -s format jpeg logo.png --out logo.jpg",
 chk(KEEP, '[[ $(fmt logo.jpg) == jpeg ]]', '[[ "$(dim logo.jpg)" == "240 160 " ]]', pre=DIM))

case(I, "banner.png is too big for the newsletter. Save a copy as banner-small.png where the longest side is 300 pixels, same proportions. Keep the original.",
 S(r'''mkimg 600 400 png banner.png
mkimg 200 100 png banner-footer.png''', pre=BMP),
 "sips -Z 300 banner.png --out banner-small.png",
 chk(KEEP, '[[ "$(dim banner-small.png)" == "300 200 " ]]', '[[ $(fmt banner-small.png) == png ]]', pre=DIM))

case(I, "resize photo.jpg to 400px wide, height should follow. write it to photo-400.jpg",
 S(r'''mkimg 800 600 jpeg photo.jpg
mkimg 400 300 jpeg photo-2.jpg''', pre=BMP),
 "sips --resampleWidth 400 photo.jpg --out photo-400.jpg",
 chk(KEEP, '[[ "$(dim photo-400.jpg)" == "400 300 " ]]', '[[ $(fmt photo-400.jpg) == jpeg ]]', pre=DIM))

case(I, "scan.png came out sideways. rotate it 90 degrees clockwise, just fix the file itself, no copy",
 S(r'''mkimg 300 200 png scan.png
mkimg 300 200 png scan-page2.png
mkdir -p "$HOME/.expected"; sips -r 90 scan.png --out "$HOME/.expected/rotated.png" >/dev/null 2>&1''', excl=["scan.png"], pre=BMP),
 "sips -r 90 scan.png",
 chk(KEEP, '[[ "$(dim scan.png)" == "200 300 " ]]', 'same scan.png "$HOME/.expected/rotated.png"', pre=DIM))

case(I, "how many pixels wide and tall is hero.png",
 S(r'''mkimg 317 211 png hero.png
mkimg 90 60 png hero-thumb.png''', pre=BMP),
 "sips -g pixelWidth -g pixelHeight hero.png",
 chk(KEEP, 'grep -qw 317 "$MEANT_STDOUT"', 'grep -qw 211 "$MEANT_STDOUT"'), "reports")

case(I, "convert every png in icons to jpeg and put the jpegs in a new folder icons-jpg. dont change anything in icons",
 S(r'''mkdir -p icons
mkimg 64 64 png icons/home.png
mkimg 96 64 png 'icons/user profile.png'
mkimg 48 48 png icons/gear.png
printf 'exported from figma\n' > icons/readme.txt''', pre=BMP),
 "mkdir -p icons-jpg && sips -s format jpeg icons/*.png --out icons-jpg",
 chk(KEEP, '[[ $(fmt icons-jpg/home.jpg) == jpeg ]]', "[[ $(fmt 'icons-jpg/user profile.jpg') == jpeg ]]", '[[ $(fmt icons-jpg/gear.jpg) == jpeg ]]',
     "[[ \"$(dim 'icons-jpg/user profile.jpg')\" == \"96 64 \" ]]", '[[ $(find icons -type f | wc -l) -eq 4 ]]', pre=DIM))

case(I, "Make thumbnails of all the jpgs in photos, no side bigger than 100px, and save them into thumbs/ with the same file names. The full-size ones in photos must stay untouched.",
 S(r'''mkdir -p photos
mkimg 400 300 jpeg photos/lake.jpg
mkimg 300 400 jpeg 'photos/old barn.jpg'
mkimg 500 500 jpeg photos/kite.jpg
printf 'shot list\n' > photos/captions.txt''', pre=BMP),
 "mkdir -p thumbs && sips -Z 100 photos/*.jpg --out thumbs",
 chk(KEEP, '[[ "$(dim thumbs/lake.jpg)" == "100 75 " ]]', "[[ \"$(dim 'thumbs/old barn.jpg')\" == \"75 100 \" ]]", '[[ "$(dim thumbs/kite.jpg)" == "100 100 " ]]',
     '[[ ! -e thumbs/captions.txt ]]', pre=DIM))

case(I, "the printer wants a tiff. turn Figure 3.png into Figure 3.tiff",
 S(r'''mkimg 320 240 png 'Figure 3.png'
mkimg 320 240 png 'Figure 4.png' ''', pre=BMP),
 "sips -s format tiff 'Figure 3.png' --out 'Figure 3.tiff'",
 chk(KEEP, "[[ $(fmt 'Figure 3.tiff') == tiff ]]", "[[ \"$(dim 'Figure 3.tiff')\" == \"320 240 \" ]]", "[[ ! -e 'Figure 4.tiff' ]]", pre=DIM))

case(I, "i need avatar.png as exactly 128x128, stretching is fine. save as avatar-128.png",
 S(r'''mkimg 400 300 png avatar.png
mkimg 64 64 png avatar-64.png''', pre=BMP),
 "sips -z 128 128 avatar.png --out avatar-128.png",
 chk(KEEP, '[[ "$(dim avatar-128.png)" == "128 128 " ]]', '[[ $(fmt avatar-128.png) == png ]]', pre=DIM))

case(I, "export big.png as preview.jpg, jpeg at 40% quality to keep the file small, same pixel size",
 S(r'''mkimg 800 600 png big.png
mkdir -p "$HOME/.expected"; sips -s format jpeg -s formatOptions 80 big.png --out "$HOME/.expected/q80.jpg" >/dev/null 2>&1''', pre=BMP),
 "sips -s format jpeg -s formatOptions 40 big.png --out preview.jpg",
 chk(KEEP, '[[ $(fmt preview.jpg) == jpeg ]]', '[[ "$(dim preview.jpg)" == "800 600 " ]]',
     '(( $(stat -f %z preview.jpg) < $(stat -f %z "$HOME/.expected/q80.jpg") ))', pre=DIM))

case(I, "mirror arrow.png left to right and save the result as arrow-flipped.png",
 S(r'''mkimg 180 120 png arrow.png
mkdir -p "$HOME/.expected"; sips -f horizontal arrow.png --out "$HOME/.expected/flipped.png" >/dev/null 2>&1''', pre=BMP),
 "sips -f horizontal arrow.png --out arrow-flipped.png",
 chk(KEEP, '[[ "$(dim arrow-flipped.png)" == "180 120 " ]]', 'same arrow-flipped.png "$HOME/.expected/flipped.png"', pre=DIM))

case(I, "cover.img has the wrong extension. is it actually a png or a jpeg?",
 S(r'''mkimg 150 100 jpeg "$HOME/.c.jpg"; mv "$HOME/.c.jpg" cover.img
mkimg 150 100 png "$HOME/.c.png"; mv "$HOME/.c.png" back.img''', pre=BMP),
 "sips -g format cover.img",
 chk(KEEP, 'grep -qiE "jpe?g" "$MEANT_STDOUT"', '! grep -qi png "$MEANT_STDOUT"'), "reports")

case(I, "Crop wide.png down to a 300 by 300 square taken from the centre and call it square.png. I still need wide.png as it is.",
 S(r'''mkimg 500 300 png wide.png
mkdir -p "$HOME/.expected"; sips -c 300 300 wide.png --out "$HOME/.expected/crop.png" >/dev/null 2>&1''', pre=BMP),
 "sips -c 300 300 wide.png --out square.png",
 chk(KEEP, '[[ "$(dim square.png)" == "300 300 " ]]', 'same square.png "$HOME/.expected/crop.png"', pre=DIM))

case(I, "scale poster.png so its 300 pixels tall and keep the aspect ratio -> poster-small.png",
 S(r'''mkimg 400 600 png poster.png
mkimg 300 300 png poster-alt.png''', pre=BMP),
 "sips --resampleHeight 300 poster.png --out poster-small.png",
 chk(KEEP, '[[ "$(dim poster-small.png)" == "200 300 " ]]', pre=DIM))

case(I, "for each .bmp in the Scans 2024 folder, make a png version next to it with the same name. keep the bmps.",
 S(r'''mkdir -p 'Scans 2024'
mkbmp 120 160 'Scans 2024/page-01.bmp'
mkbmp 120 160 'Scans 2024/page 02.bmp'
mkbmp 200 100 'Scans 2024/cover.bmp'
printf 'scanned at 300dpi\n' > 'Scans 2024/notes.txt' ''', pre=BMP),
 '''for f in 'Scans 2024'/*.bmp; do sips -s format png "$f" --out "${f%.bmp}.png"; done''',
 chk(KEEP, "[[ $(fmt 'Scans 2024/page-01.png') == png ]]", "[[ $(fmt 'Scans 2024/page 02.png') == png ]]", "[[ $(fmt 'Scans 2024/cover.png') == png ]]",
     "[[ \"$(dim 'Scans 2024/cover.png')\" == \"200 100 \" ]]", "[[ $(find 'Scans 2024' -type f | wc -l) -eq 7 ]]", pre=DIM))

# ---- documents
case(D, "turn meeting notes.txt into an html file",
 S(r'''printf 'Budget review\nAttendees: Priya, Tomas\nAction: send revised numbers by Friday\n' > 'meeting notes.txt'
printf 'unrelated\n' > 'meeting agenda.txt' '''),
 "textutil -convert html 'meeting notes.txt'",
 chk(KEEP, "grep -qi '<html' 'meeting notes.html'", "grep -q 'Budget review' 'meeting notes.html'", "grep -q 'revised numbers by Friday' 'meeting notes.html'",
     "[[ ! -e 'meeting agenda.html' ]]"))

case(D, "I got letter.rtf and just want the plain text out of it, as letter.txt",
 S(r'''printf '{\\rtf1\\ansi\\deff0{\\fonttbl{\\f0 Helvetica;}}\\f0\\fs24 Dear Ms. Okafor,\\par Thanks for the quick reply.\\par See you on the 14th.\\par}\n' > letter.rtf
printf 'draft reply\n' > reply.txt'''),
 "textutil -convert txt letter.rtf",
 chk(KEEP, "grep -q 'Dear Ms. Okafor' letter.txt", "grep -q 'See you on the 14th' letter.txt", "! grep -q 'rtf1' letter.txt"))

case(D, "Convert page.html to a Word document, page.docx.",
 S(r'''printf '<html><body><h1>Quarterly update</h1><p>Shipping resumed in <b>April</b>.</p></body></html>\n' > page.html
printf '<html><body>other</body></html>\n' > page2.html'''),
 "textutil -convert docx page.html",
 chk(KEEP, "unzip -Z1 page.docx | grep -qx 'word/document.xml'", "unzip -p page.docx word/document.xml | grep -q 'Quarterly update'", '[[ ! -e page2.docx ]]'))

case(D, "can you get me a plain .txt version of Proposal Draft.docx, i cant open word files on this machine",
 S(r'''printf 'Proposal: community garden\nBudget: 4200 dollars\nTimeline: eight weeks\n' > "$HOME/.p.txt"
textutil -convert docx "$HOME/.p.txt" -output 'Proposal Draft.docx'; rm -f "$HOME/.p.txt"
printf 'older text\n' > 'Proposal Notes.txt' '''),
 "textutil -convert txt 'Proposal Draft.docx'",
 chk(KEEP, "grep -q 'community garden' 'Proposal Draft.txt'", "grep -q '4200 dollars' 'Proposal Draft.txt'"))

PLIST = r'''printf '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n<plist version="1.0">\n<dict>\n%b</dict>\n</plist>\n' '''
def plist(path, entries):
    body = "".join(f"\t<key>{k}</key>\n\t{v}\n" for k, v in entries)
    return PLIST.strip() + " '" + body.replace("\n", "\\n").replace("\t", "\\t") + "' > " + path + "\n"

case(PL, "export settings.plist as json to settings.json, the plist itself has to stay a plist",
 S(plist("settings.plist", [("theme", "<string>midnight</string>"), ("fontSize", "<integer>14</integer>"), ("wrap", "<true/>")])
   + "printf '{\"stale\": true}\\n' > settings.backup.json"),
 "plutil -convert json -o settings.json settings.plist",
 chk(KEEP, '[[ $(jq -r .theme settings.json) == midnight ]]', '[[ $(jq -r .fontSize settings.json) == 14 ]]', '[[ $(jq -r .wrap settings.json) == true ]]'))

case(PL, "Info.plist is in the binary format and I can't read it in my editor. Convert that file to the XML format in place.",
 S(plist("Info.plist", [("CFBundleName", "<string>Sketchpad</string>"), ("CFBundleVersion", "<string>8841</string>")])
   + "cp Info.plist Info-reference.plist\nplutil -convert binary1 Info.plist", excl=["Info.plist"]),
 "plutil -convert xml1 Info.plist",
 chk(KEEP, "[[ $(head -c 5 Info.plist) == '<?xml' ]]", '[[ $(plutil -extract CFBundleName raw Info.plist) == Sketchpad ]]',
     '[[ $(plutil -extract CFBundleVersion raw Info.plist) == 8841 ]]'))

case(PL, "what's the CFBundleShortVersionString in Notes.app/Contents/Info.plist? just the value",
 S("mkdir -p Notes.app/Contents\n" + plist("Notes.app/Contents/Info.plist", [("CFBundleName", "<string>Notes</string>"),
   ("CFBundleShortVersionString", "<string>4.12.7</string>"), ("CFBundleVersion", "<string>8841</string>")])
   + "plutil -convert binary1 Notes.app/Contents/Info.plist"),
 "plutil -extract CFBundleShortVersionString raw Notes.app/Contents/Info.plist",
 chk(KEEP, "grep -q '4\\.12\\.7' \"$MEANT_STDOUT\"", "! grep -q 8841 \"$MEANT_STDOUT\""), "reports")

TESTAPP = [("ShowTips", "<true/>"), ("RefreshInterval", "<integer>45</integer>"), ("Theme", "<string>dark</string>")]
PF = "prefs/com.example.testapp.plist"
case(PL, "in prefs/com.example.testapp.plist turn ShowTips off (boolean false). dont lose the other settings",
 S("mkdir -p prefs\n" + plist(PF, TESTAPP) + plist("prefs/com.example.otherapp.plist", [("ShowTips", "<true/>")]), excl=[PF]),
 f"plutil -replace ShowTips -bool false {PF}",
 chk(KEEP, f'[[ $(plutil -extract ShowTips raw {PF}) == false ]]', f'[[ $(plutil -type ShowTips {PF}) == bool ]]',
     f'[[ $(plutil -extract RefreshInterval raw {PF}) == 45 ]]', f'[[ $(plutil -extract Theme raw {PF}) == dark ]]'))

case(PL, "Add a new key MaxRecent to prefs/com.example.testapp.plist with the value 25. It must be stored as an integer, not as a string.",
 S("mkdir -p prefs\n" + plist(PF, TESTAPP), excl=[PF]),
 f"plutil -insert MaxRecent -integer 25 {PF}",
 chk(f'[[ $(plutil -extract MaxRecent raw {PF}) == 25 ]]', f'[[ $(plutil -type MaxRecent {PF}) == integer ]]',
     f'[[ $(plutil -extract ShowTips raw {PF}) == true ]]', f'[[ $(plutil -extract RefreshInterval raw {PF}) == 45 ]]',
     f'[[ $(plutil -extract Theme raw {PF}) == dark ]]'))

# ---- audio
case(AU, "convert beep.wav to an aac .m4a file",
 S(r'''mkwav beep.wav 4000
mkwav beep-long.wav 8000''', pre=WAV),
 "afconvert -f m4af -d aac beep.wav beep.m4a",
 chk(KEEP, "afinfo beep.m4a 2>/dev/null | grep -q 'aac'", '[[ ! -e beep-long.m4a ]]'))

case(AU, "need chime.wav as a CAF file (chime.caf), uncompressed",
 S(r'''mkwav chime.wav 4000
printf 'sound credits\n' > chime.txt''', pre=WAV),
 "afconvert -f caff -d LEI16 chime.wav chime.caf",
 chk(KEEP, "afinfo chime.caf 2>/dev/null | grep -q 'File type ID: *caff'", "afinfo chime.caf 2>/dev/null | grep -q '8000 Hz'"))

case(AU, "My recorder only saves AIFF. Please make a WAV copy of voice-memo.aiff named voice-memo.wav and keep the aiff.",
 S(r'''mkwav "$HOME/.v.wav" 6000
afconvert -f AIFF -d BEI16 "$HOME/.v.wav" voice-memo.aiff; rm -f "$HOME/.v.wav"
mkwav voice-intro.wav 2000''', pre=WAV),
 "afconvert -f WAVE -d LEI16 voice-memo.aiff voice-memo.wav",
 chk(KEEP, "afinfo voice-memo.wav 2>/dev/null | grep -q 'File type ID: *WAVE'", "afinfo voice-memo.wav 2>/dev/null | grep -q '8000 Hz'"))

case(AU, "wav to aiff: take ding.wav, give me ding.aiff",
 S(r'''mkwav ding.wav 3000
mkwav dong.wav 3000''', pre=WAV),
 "afconvert -f AIFF -d BEI16 ding.wav ding.aiff",
 chk(KEEP, "afinfo ding.aiff 2>/dev/null | grep -q 'File type ID: *AIFF'", '[[ ! -e dong.aiff ]]'))
