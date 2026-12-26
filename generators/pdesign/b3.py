"""Batch 3: zipping deliveries and finding the biggest, newest and oldest assets."""
from lib import C

C("zip", "e", "zip the delivery folder into delivery.zip",
r'''
mk delivery/logo.png delivery/logo.svg 'delivery/brand guide.pdf' delivery/print/card.pdf drafts/logo-v0.png
keep delivery/logo.png delivery/print/card.pdf drafts/logo-v0.png
''',
"zip -r delivery.zip delivery",
r'''
zhas delivery.zip delivery/logo.png delivery/logo.svg 'delivery/brand guide.pdf' delivery/print/card.pdf
znot delivery.zip drafts
same
''', "changes",
"zip delivery.zip delivery",
"ditto -c -k --keepParent delivery delivery.zip")

C("zip", "m", "zip up client-handoff as handoff.zip but leave the .DS_Store files out of it",
r'''
mk client-handoff/index.html client-handoff/img/hero.jpg client-handoff/.DS_Store client-handoff/img/.DS_Store
keep client-handoff/index.html client-handoff/img/hero.jpg client-handoff/.DS_Store client-handoff/img/.DS_Store
''',
"zip -r handoff.zip client-handoff -x '*.DS_Store'",
r'''
zhas handoff.zip client-handoff/index.html client-handoff/img/hero.jpg
znot handoff.zip .DS_Store
same
''', "changes",
"zip -r handoff.zip client-handoff",
"find client-handoff -type f ! -name .DS_Store | zip handoff.zip -@")

C("zip", "h", "Make final.zip from the Final Assets folder. No .DS_Store, no __MACOSX stuff, and skip the .psd source files.",
r'''
mk 'Final Assets/logo.png' 'Final Assets/logo.psd' 'Final Assets/.DS_Store' 'Final Assets/__MACOSX/._logo.png' 'Final Assets/web/banner.jpg' 'Final Assets/web/banner.psd' 'Final Assets/web/.DS_Store'
keep 'Final Assets/logo.psd' 'Final Assets/web/banner.psd' 'Final Assets/.DS_Store' 'Final Assets/__MACOSX/._logo.png'
''',
"zip -r final.zip 'Final Assets' -x '*.DS_Store' '*__MACOSX*' '*.psd'",
r'''
zhas final.zip 'Final Assets/logo.png' 'Final Assets/web/banner.jpg'
znot final.zip .DS_Store __MACOSX .psd
same
''', "changes",
"zip -r final.zip 'Final Assets' -x '*.DS_Store' '*__MACOSX*'",
"zip -r final.zip 'Final Assets' -x '*/.DS_Store' -x '*/__MACOSX/*' -x '*.psd'")

C("zip", "m", "zip only the pngs under icons into icons-png.zip, including the ones in subfolders, no svgs",
r'''
mk icons/home.png icons/home.svg icons/nav/back.png icons/nav/back.svg 'icons/social media/x logo.png' icons/readme.txt
keep icons/home.svg icons/nav/back.svg icons/readme.txt
''',
"zip -r icons-png.zip icons -i '*.png'",
r'''
zhas icons-png.zip icons/home.png icons/nav/back.png 'icons/social media/x logo.png'
znot icons-png.zip .svg readme
same
''', "changes",
"zip icons-png.zip icons/*.png",
"find icons -name '*.png' | zip icons-png.zip -@")

C("zip", "e", "whats inside brand-kit.zip? dont unpack it",
r'''
mk brand-kit/logo.svg brand-kit/palette.ase brand-kit/fonts/Inter.otf
zip -qr brand-kit.zip brand-kit
rm -r brand-kit
''',
"unzip -l brand-kit.zip",
r'''
has logo.svg palette.ase Inter.otf
nex brand-kit logo.svg palette.ase
''', "reports",
"unzip brand-kit.zip",
"zipinfo -1 brand-kit.zip")

C("zip", "e", "unpack fonts-pack.zip into the fonts folder",
r'''
mk Sohne-Buch.otf Sohne-Halbfett.otf
zip -q fonts-pack.zip Sohne-Buch.otf Sohne-Halbfett.otf
rm Sohne-Buch.otf Sohne-Halbfett.otf
mk fonts/Inter-Regular.otf
keep fonts/Inter-Regular.otf fonts-pack.zip
''',
"unzip fonts-pack.zip -d fonts",
r'''
is fonts/Sohne-Buch.otf "data Sohne-Buch.otf"
ex fonts/Sohne-Halbfett.otf
nex Sohne-Buch.otf Sohne-Halbfett.otf
same
''', "changes",
"unzip fonts-pack.zip",
"ditto -x -k fonts-pack.zip fonts")

C("zip", "m", "I only need logo-dark.svg out of assets-v3.zip, please extract that one file and nothing else.",
r'''
mk assets-v3/logo-dark.svg assets-v3/logo-light.svg assets-v3/icons/menu.svg
zip -qr assets-v3.zip assets-v3
rm -r assets-v3
keep assets-v3.zip
''',
"unzip assets-v3.zip '*logo-dark.svg'",
r'''
f="$(find . -name logo-dark.svg | head -1)"
[[ -n "$f" ]] || exit 1
is "$f" "data assets-v3/logo-dark.svg"
[[ -z "$(find . -name logo-light.svg -o -name menu.svg)" ]] || exit 1
same
''', "changes",
"unzip assets-v3.zip",
"unzip -j assets-v3.zip '*/logo-dark.svg'")

C("zip", "m", "put the updated style-guide.pdf into the existing brand.zip, in place of the old one in there",
r'''
print -r -- "v1 guide" > style-guide.pdf
mk logo.svg palette.txt
touch -t 202611010900 style-guide.pdf logo.svg palette.txt
zip -q brand.zip style-guide.pdf logo.svg palette.txt
rm logo.svg palette.txt
print -r -- "v2 guide" > style-guide.pdf
touch -t 202611200900 style-guide.pdf
keep style-guide.pdf
''',
"zip brand.zip style-guide.pdf",
r'''
[[ "$(unzip -p brand.zip style-guide.pdf)" == "v2 guide" ]] || exit 1
[[ "$(unzip -p brand.zip logo.svg)" == "data logo.svg" ]] || exit 1
zhas brand.zip palette.txt
same
''', "changes",
"rm brand.zip && zip brand.zip style-guide.pdf",
"zip -u brand.zip style-guide.pdf")

C("delta", "h", "zip every file in delivery that changed after last-delivery.zip was made, call the new zip update.zip",
r'''
mk delivery/home-v1.png delivery/terms.txt delivery/home-v2.png delivery/print/flyer.pdf
touch -t 202611100900 delivery/home-v1.png delivery/terms.txt
print old > last-delivery.zip
touch -t 202611201200 last-delivery.zip
touch -t 202611251500 delivery/home-v2.png delivery/print/flyer.pdf
keep delivery/home-v1.png delivery/terms.txt delivery/home-v2.png delivery/print/flyer.pdf last-delivery.zip
''',
"find delivery -type f -newer last-delivery.zip | zip update.zip -@",
r'''
zhas update.zip delivery/home-v2.png delivery/print/flyer.pdf
znot update.zip home-v1.png terms.txt
same
''', "changes",
"zip -r update.zip delivery",
"find delivery -type f -newer last-delivery.zip -exec zip update.zip {} +")

C("zip", "m", "make portfolio.tar.gz from the portfolio folder but without node_modules",
r'''
mk portfolio/index.html portfolio/css/site.css portfolio/node_modules/pkg/index.js portfolio/img/work-01.jpg
keep portfolio/index.html portfolio/node_modules/pkg/index.js
''',
"tar -czf portfolio.tar.gz --exclude node_modules portfolio",
r'''
l="$(tar -tzf portfolio.tar.gz 2>/dev/null)" || exit 1
print -r -- "$l" | grep -qx 'portfolio/index.html' || exit 1
print -r -- "$l" | grep -qx 'portfolio/css/site.css' || exit 1
print -r -- "$l" | grep -qx 'portfolio/img/work-01.jpg' || exit 1
print -r -- "$l" | grep -q node_modules && exit 1
same
''', "changes",
"tar -czf portfolio.tar.gz portfolio",
"tar --exclude='portfolio/node_modules' -czf portfolio.tar.gz portfolio")

C("zip", "m", "how many files are in shoot-proofs.zip? files only, folders dont count",
r'''
mk proofs/day1/a.jpg proofs/day1/b.jpg proofs/day1/c.jpg proofs/day2/d.jpg proofs/day2/e.jpg proofs/day2/f.jpg proofs/index.txt
find proofs -exec touch -t 202611031000 {} +
zip -qr shoot-proofs.zip proofs
rm -r proofs
''',
"unzip -Z1 shoot-proofs.zip | grep -vc '/$'",
r'''
[[ "$(tr -d '[:space:]' < "$out")" == 7 ]] || exit 1
''', "reports",
"unzip -Z1 shoot-proofs.zip | wc -l",
"zipinfo -1 shoot-proofs.zip | grep -v '/$' | wc -l")

C("find", "e", "which file in exports is the biggest",
r'''
sz exports/hero-master.psd 900000
sz exports/hero.png 300000
sz exports/icon.png 20000
sz exports/banner.jpg 500000
''',
"ls -S exports | head -1",
r'''
first hero-master.psd
''', "reports",
"ls -S exports | tail -1",
"ls -lhS exports | head -5")

C("find", "m", "What is the biggest file anywhere under archive, subfolders included?",
r'''
sz archive/2025/q1/shoot.tif 800000
sz archive/2025/cover.psd 400000
sz archive/top.zip 600000
sz archive/2024/reel.mov 700000
''',
"find archive -type f -exec stat -f '%z %N' {} + | sort -rn | head -1",
r'''
first shoot.tif
''', "reports",
"ls -S archive | head -1",
"find archive -type f -exec ls -lS {} + | head -1")

C("find", "m", "top 5 largest files under renders with their sizes, biggest first",
r'''
sz renders/a/scene-01.exr 900000
sz renders/a/scene-02.exr 700000
sz renders/b/scene-03.exr 800000
sz renders/b/deep/scene-04.exr 600000
sz renders/preview.mp4 500000
sz renders/thumb.jpg 100000
sz renders/notes.txt 1000
''',
"find renders -type f -exec du -h {} + | sort -rh | head -5",
r'''
nlines 5
first scene-01.exr
before scene-01.exr scene-03.exr
before scene-03.exr scene-02.exr
before scene-02.exr scene-04.exr
before scene-04.exr preview.mp4
hasnt thumb.jpg notes.txt
''', "reports",
"find renders -type f -exec du -h {} + | sort -rh | head -3",
"find renders -type f -exec stat -f '%z %N' {} + | sort -rn | head -5")

C("find", "e", "newest file in Desktop-dump?",
r'''
mk Desktop-dump/brief.pdf 'Desktop-dump/final FINAL v3.key' Desktop-dump/moodboard.png Desktop-dump/zz-old.txt
touch -t 202611020900 Desktop-dump/brief.pdf
touch -t 202612011730 'Desktop-dump/final FINAL v3.key'
touch -t 202611150800 Desktop-dump/moodboard.png
touch -t 202601010000 Desktop-dump/zz-old.txt
''',
"ls -t Desktop-dump | head -1",
r'''
first 'final FINAL v3.key'
''', "reports",
"ls -tr Desktop-dump | head -1",
"ls -lt Desktop-dump | sed -n 2p")

C("find", "m", "show me the 3 most recently changed pngs under exports, in any subfolder",
r'''
mk exports/a/nav.png 'exports/b/tab bar.png' exports/hero.png exports/a/old-icon.png exports/latest.jpg
touch -t 202612101200 exports/a/nav.png
touch -t 202612091200 'exports/b/tab bar.png'
touch -t 202612081200 exports/hero.png
touch -t 202610011200 exports/a/old-icon.png
touch -t 202612111200 exports/latest.jpg
''',
"ls -t exports/**/*.png | head -3",
r'''
has nav.png 'tab bar.png' hero.png
hasnt old-icon.png latest.jpg
''', "reports",
"ls -t exports/*.png | head -3",
"find exports -name '*.png' -exec ls -t {} + | head -3")

C("find", "m", "list the files in renders that are bigger than 5 MB",
r'''
mkdir -p renders/sub
mkfile -n 6m renders/walk.mov
mkfile -n 5m renders/exact.mov
mkfile -n 4m renders/short.mov
mkfile -n 9m renders/sub/long.mov
''',
"find renders -type f -size +5M",
r'''
has walk.mov long.mov
hasnt exact.mov short.mov
''', "reports",
"find renders -type f -size +5k",
"find renders -type f -size +5120k")

C("find", "m", "any psd over 200 megs in projects? look in the subfolders too",
r'''
mkdir -p projects/acme projects/zine
mkfile -n 250m projects/acme/poster.psd
mkfile -n 150m projects/acme/flyer.psd
mkfile -n 300m projects/zine/scan.tif
mkfile -n 210m 'projects/zine/cover final.psd'
''',
"find projects -name '*.psd' -size +200M",
r'''
has poster.psd 'cover final.psd'
hasnt flyer.psd scan.tif
''', "reports",
"find projects -size +200M",
"find projects -type f -name '*.psd' -size +204800k")

C("find", "m", "whats eating the space here? size of each folder, biggest first",
r'''
sz archive/old.zip 200000
sz exports/all.png 1000000
sz masters/master.psd 3000000
print hi > notes.txt
''',
"du -sh */ | sort -rh",
r'''
before masters exports
before exports archive
''', "reports",
"du -sh */",
"du -sk * | sort -rn")

C("find", "e", "how big is the Raw Captures folder",
r'''
sz 'Raw Captures/C0001.dng' 1048576
sz 'Raw Captures/C0002.dng' 1048576
sz Raw/other.dng 300000
sz Captures/other.dng 500000
''',
"du -sh 'Raw Captures'",
r'''
grep -Eq '(^|[^0-9.])(2(\.[0-9])?M|20[4-9][0-9])([^0-9]|$)' "$out" || exit 1
''', "reports",
"du -sh Raw Captures",
"du -sk 'Raw Captures'")

C("age", "m", "which screenshots in Desktop are more than 30 days old? their names all start with Screenshot",
r'''
mk 'Desktop/Screenshot login bug.png' 'Desktop/Screenshot old palette.png' 'Desktop/Screenshot new nav.png' 'Desktop/Screenshot mid review.png' Desktop/old-report.pdf
touch -t "$(date -v-45d +%Y%m%d%H%M)" 'Desktop/Screenshot login bug.png'
touch -t "$(date -v-40d +%Y%m%d%H%M)" 'Desktop/Screenshot old palette.png'
touch -t "$(date -v-3d +%Y%m%d%H%M)" 'Desktop/Screenshot new nav.png'
touch -t "$(date -v-20d +%Y%m%d%H%M)" 'Desktop/Screenshot mid review.png'
touch -t "$(date -v-90d +%Y%m%d%H%M)" Desktop/old-report.pdf
''',
"find Desktop -name 'Screenshot*' -mtime +30",
r'''
has 'Screenshot login bug.png' 'Screenshot old palette.png'
hasnt 'new nav' 'mid review' old-report
''', "reports",
"find Desktop -name 'Screenshot*' -mtime -30",
"print -l Desktop/Screenshot*(m+30)")

C("age", "m", "delete the screenshots in Desk that are older than 2 weeks (they all start with 'Screen Shot')",
r'''
mk 'Desk/Screen Shot A.png' 'Desk/Screen Shot B.png' 'Desk/Screen Shot C.png' 'Desk/Screen Shot D.png' 'Desk/contract scan.pdf'
touch -t "$(date -v-30d +%Y%m%d%H%M)" 'Desk/Screen Shot A.png'
touch -t "$(date -v-20d +%Y%m%d%H%M)" 'Desk/Screen Shot B.png'
touch -t "$(date -v-5d +%Y%m%d%H%M)" 'Desk/Screen Shot C.png'
touch -t "$(date -v-1d +%Y%m%d%H%M)" 'Desk/Screen Shot D.png'
touch -t "$(date -v-60d +%Y%m%d%H%M)" 'Desk/contract scan.pdf'
keep 'Desk/Screen Shot C.png' 'Desk/Screen Shot D.png' 'Desk/contract scan.pdf'
''',
"find Desk -name 'Screen Shot*' -mtime +14 -delete",
r'''
nex 'Desk/Screen Shot A.png' 'Desk/Screen Shot B.png'
same
''', "changes",
"find Desk -mtime +14 -delete",
"find Desk -type f -name 'Screen Shot*' -mtime +14 -exec rm {} +")

C("age", "m", "List everything in Captures that was last modified before November 1, 2026.",
r'''
mk Captures/moodboard.png Captures/wireframe.png Captures/comp.png Captures/final.png
touch -t 202610150900 Captures/moodboard.png
touch -t 202610312359 Captures/wireframe.png
touch -t 202611011200 Captures/comp.png
touch -t 202612010800 Captures/final.png
''',
"find Captures -type f ! -newermt '2026-11-01'",
r'''
has moodboard.png wireframe.png
hasnt comp.png final.png
''', "reports",
"find Captures -type f -newermt '2026-11-01'",
"find Captures -type f -not -newermt '2026-11-01 00:00:00'")

C("age", "h", "which font files (otf or ttf) anywhere under Fonts were modified in the last 7 days",
r'''
mk Fonts/Sohne-Buch.otf Fonts/Inter-Var.ttf Fonts/Old-Grotesk.otf Fonts/Legacy.ttf Fonts/new-license.txt Fonts/client/Brand-Bold.otf
touch -t "$(date -v-2d +%Y%m%d%H%M)" Fonts/Sohne-Buch.otf
touch -t "$(date -v-5d +%Y%m%d%H%M)" Fonts/Inter-Var.ttf
touch -t "$(date -v-60d +%Y%m%d%H%M)" Fonts/Old-Grotesk.otf
touch -t "$(date -v-100d +%Y%m%d%H%M)" Fonts/Legacy.ttf
touch -t "$(date -v-1d +%Y%m%d%H%M)" Fonts/new-license.txt
touch -t "$(date -v-3d +%Y%m%d%H%M)" Fonts/client/Brand-Bold.otf
''',
"find Fonts -type f \\( -name '*.otf' -o -name '*.ttf' \\) -mtime -7",
r'''
has Sohne-Buch.otf Inter-Var.ttf Brand-Bold.otf
hasnt Old-Grotesk Legacy new-license
''', "reports",
"find Fonts -name '*.otf' -o -name '*.ttf' -mtime -7",
"print -l Fonts/**/*.(otf|ttf)(.m-7)")

C("count", "e", "how many .jpg files are directly in shoot (not in its subfolders)",
r'''
mk shoot/f1.jpg shoot/f2.jpg shoot/f3.jpg shoot/f4.jpg shoot/f5.jpg shoot/edits/f1.jpg shoot/edits/f2.jpg shoot/f1.CR3 shoot/f2.CR3 shoot/f3.CR3
''',
"ls shoot/*.jpg | wc -l",
r'''
[[ "$(tr -d '[:space:]' < "$out")" == 5 ]] || exit 1
''', "reports",
"find shoot -name '*.jpg' | wc -l",
"find shoot -maxdepth 1 -name '*.jpg' | wc -l")

C("count", "e", "count all the .CR3 files under 2026-shoots, every subfolder included",
r'''
mk 2026-shoots/jan/a.CR3 2026-shoots/jan/b.CR3 2026-shoots/feb/day1/c.CR3 2026-shoots/feb/day1/d.CR3 2026-shoots/feb/day1/e.CR3 2026-shoots/cover.CR3 2026-shoots/jan/a.JPG 2026-shoots/feb/day1/c.JPG
''',
"find 2026-shoots -name '*.CR3' | wc -l",
r'''
[[ "$(tr -d '[:space:]' < "$out")" == 6 ]] || exit 1
''', "reports",
"ls 2026-shoots/*.CR3 | wc -l",
"print -l 2026-shoots/**/*.CR3 | wc -l")

C("count", "m", "how many files of each extension are there under assets? one line per type with the count",
r'''
mk assets/a.png assets/b.png assets/ui/c.png assets/ui/d.png assets/logo.svg assets/ui/mark.svg assets/p1.jpg assets/p2.jpg assets/shots/p3.jpg assets/spec.pdf
''',
"find assets -type f | sed -E 's/.*\\.//' | sort | uniq -c",
r'''
pair 4 png
pair 2 svg
pair 3 jpg
pair 1 pdf
''', "reports",
"find assets -type f | sed -E 's/.*\\.//' | sort -u",
"find assets -type f | awk -F. '{n[$NF]++} END{for (e in n) print e, n[e]}'")
