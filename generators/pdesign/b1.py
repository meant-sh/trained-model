"""Batch 1: sorting and renaming exports, screenshots and RAW+JPEG pairs."""
from lib import C

C("sort", "e", "put every @2x png in exports into exports/2x",
r'''
mk exports/icon-home.png exports/icon-home@2x.png exports/icon-home@3x.png exports/icon-cart.png exports/icon-cart@2x.png exports/logo@2x.svg exports/2x/icon-old@2x.png exports/archive/icon-home@2x.png
keep exports/icon-home.png exports/icon-home@3x.png exports/icon-cart.png exports/logo@2x.svg exports/2x/icon-old@2x.png exports/archive/icon-home@2x.png
''',
"mkdir -p exports/2x && mv exports/*@2x.png exports/2x/",
r'''
is exports/2x/icon-home@2x.png "data exports/icon-home@2x.png"
is exports/2x/icon-cart@2x.png "data exports/icon-cart@2x.png"
nex exports/icon-home@2x.png exports/icon-cart@2x.png
same
''', "changes",
"mkdir -p exports/2x && mv exports/*@2x* exports/2x/",
"mkdir -p exports/2x && find exports -maxdepth 1 -name '*@2x.png' -exec mv {} exports/2x/ \\;")

C("sort", "e", "All the @3x files in handoff, whatever type they are, should go into handoff/3x please.",
r'''
mk handoff/tab-bar.png handoff/tab-bar@3x.png handoff/tab-bar@2x.png handoff/splash@3x.jpg handoff/wordmark@3x.pdf handoff/specs.txt handoff/old/tab-bar@3x.png
keep handoff/tab-bar.png handoff/tab-bar@2x.png handoff/specs.txt handoff/old/tab-bar@3x.png
''',
"mkdir -p handoff/3x && mv handoff/*@3x.* handoff/3x/",
r'''
is handoff/3x/tab-bar@3x.png "data handoff/tab-bar@3x.png"
ex handoff/3x/splash@3x.jpg handoff/3x/wordmark@3x.pdf
nex handoff/tab-bar@3x.png handoff/splash@3x.jpg handoff/wordmark@3x.pdf
same
''', "changes",
"mkdir -p handoff/3x && mv handoff/*@3x.png handoff/3x/",
"mkdir -p handoff/3x && find handoff -maxdepth 1 -type f -name '*@3x.*' -exec mv {} handoff/3x/ \\;")

C("sort", "h", "sort the pngs and jpgs here by scale: the @2x ones into a folder 2x, @3x into 3x, the plain ones into 1x. leave everything else where it is",
r'''
mk btn.png btn@2x.png btn@3x.png hero.jpg hero@2x.jpg README.txt tokens.json
keep README.txt tokens.json
''',
"mkdir -p 1x 2x 3x && mv *@2x.(png|jpg) 2x/ && mv *@3x.(png|jpg) 3x/ && mv *.(png|jpg) 1x/",
r'''
ex 1x/btn.png 1x/hero.jpg 2x/btn@2x.png 2x/hero@2x.jpg 3x/btn@3x.png
nex btn.png btn@2x.png btn@3x.png hero.jpg hero@2x.jpg 1x/README.txt 1x/tokens.json
same
''', "changes",
"mkdir -p 1x 2x 3x && mv *@2x.* 2x/ && mv *@3x.* 3x/ && mv *.* 1x/",
'mkdir -p 1x 2x 3x; for f in *.png *.jpg; do case "$f" in *@2x.*) mv "$f" 2x/ ;; *@3x.*) mv "$f" 3x/ ;; *) mv "$f" 1x/ ;; esac; done')

C("sort", "m", "move the pngs from new-exports into assets but dont overwrite anything thats already in assets",
r'''
mk new-exports/avatar.png new-exports/badge.png new-exports/chip.png new-exports/notes.md
mkdir -p assets
print -r -- "hand tuned badge" > assets/badge.png
print -r -- "existing" > assets/logo.png
keep assets/badge.png assets/logo.png new-exports/notes.md
''',
"mv -n new-exports/*.png assets/",
r'''
is assets/avatar.png "data new-exports/avatar.png"
is assets/chip.png "data new-exports/chip.png"
nex new-exports/avatar.png new-exports/chip.png
same
''', "changes",
"mv new-exports/*.png assets/",
'for f in new-exports/*.png; do [[ -e "assets/${f:t}" ]] || mv "$f" assets/; done')

C("sort", "e", "Move the pngs from round3 into site/img and overwrite the old ones that are there.",
r'''
mk round3/masthead.png round3/footer.png round3/feedback.txt
mkdir -p site/img
print -r -- "stale masthead" > site/img/masthead.png
print -r -- "keep me" > site/img/favicon.ico
chmod 444 site/img/masthead.png
keep site/img/favicon.ico round3/feedback.txt
''',
"mv -f round3/*.png site/img/",
r'''
is site/img/masthead.png "data round3/masthead.png"
is site/img/footer.png "data round3/footer.png"
nex round3/masthead.png round3/footer.png
same
''', "changes",
"mv -n round3/*.png site/img/",
"mv -f round3/masthead.png round3/footer.png site/img/")

C("rename", "m", "remove the 'Export - ' from the front of every file name in this folder",
r'''
mk 'Export - home.png' 'Export - cart.png' 'Export - profile page.png' 'Exported notes.txt' 'old/Export - home.png'
keep 'Exported notes.txt' 'old/Export - home.png'
''',
"""for f in 'Export - '*; do mv "$f" "${f#Export - }"; done""",
r'''
is home.png "data Export - home.png"
is cart.png "data Export - cart.png"
is 'profile page.png' "data Export - profile page.png"
nex 'Export - home.png' 'Export - cart.png' 'Export - profile page.png'
same
''', "changes",
"""for f in Export*; do mv "$f" "${f#Export}"; done""",
"""for f in Export\\ -\\ *; do mv -- "$f" "${f:9}"; done""")

C("rename", "m", "add acme_ in front of the name of every svg in icons",
r'''
mk icons/arrow.svg icons/bell.svg 'icons/user circle.svg' icons/readme.md icons/png/arrow.svg icons/arrow.png
keep icons/readme.md icons/png/arrow.svg icons/arrow.png
''',
"""for f in icons/*.svg; do mv "$f" "icons/acme_${f:t}"; done""",
r'''
is icons/acme_arrow.svg "data icons/arrow.svg"
ex icons/acme_bell.svg 'icons/acme_user circle.svg'
nex icons/arrow.svg icons/bell.svg 'icons/user circle.svg' icons/acme_readme.md icons/acme_png
same
''', "changes",
"""for f in icons/*; do mv "$f" "icons/acme_${f:t}"; done""",
"""(cd icons && for f in *.svg; do mv "$f" "acme_$f"; done)""")

C("rename", "h", "number the .jpg files in selects in name order, 01_ 02_ 03_ and so on in front, keeping the old name after the number",
r'''
mk selects/arch.jpg selects/bridge.jpg 'selects/city night.jpg' selects/dune.jpg selects/notes.txt selects/arch.xmp
keep selects/notes.txt selects/arch.xmp
''',
"""i=1; for f in selects/*.jpg; do mv "$f" "selects/$(printf '%02d' $i)_${f:t}"; i=$((i+1)); done""",
r'''
is selects/01_arch.jpg "data selects/arch.jpg"
is selects/02_bridge.jpg "data selects/bridge.jpg"
is 'selects/03_city night.jpg' "data selects/city night.jpg"
is selects/04_dune.jpg "data selects/dune.jpg"
nex selects/arch.jpg selects/dune.jpg
same
''', "changes",
"""i=1; for f in selects/*.jpg; do mv "$f" "selects/${i}_${f:t}"; i=$((i+1)); done""",
"""n=0; for f in selects/*.jpg; do n=$((n+1)); mv "$f" "${f:h}/${(l:2::0:)n}_${f:t}"; done""")

C("rename", "h", "Rename the .jpg files in finals to wedding-001.jpg, wedding-002.jpg and so on, oldest file first.",
r'''
mk finals/toast.jpg finals/arrival.jpg 'finals/first dance.jpg' finals/cake.png
touch -t 202610101000 finals/toast.jpg
touch -t 202610101400 finals/arrival.jpg
touch -t 202610101200 'finals/first dance.jpg'
touch -t 202610100900 finals/cake.png
keep finals/cake.png
''',
"""i=1; for f in finals/*.jpg(Om); do mv "$f" "finals/wedding-$(printf '%03d' $i).jpg"; i=$((i+1)); done""",
r'''
is finals/wedding-001.jpg "data finals/toast.jpg"
is finals/wedding-002.jpg "data finals/first dance.jpg"
is finals/wedding-003.jpg "data finals/arrival.jpg"
nex finals/toast.jpg finals/arrival.jpg 'finals/first dance.jpg' finals/wedding-004.jpg
same
''', "changes",
"""i=1; for f in finals/*.jpg; do mv "$f" "finals/wedding-$(printf '%03d' $i).jpg"; i=$((i+1)); done""",
"""i=0; ls -tr finals/*.jpg | while IFS= read -r f; do i=$((i+1)); mv "$f" "finals/wedding-$(printf '%03d' $i).jpg"; done""")

C("rename", "m", "lowercase all the file names in assets, e.g. IMG_2031.JPG should become img_2031.jpg",
r'''
mk assets/IMG_2031.JPG assets/Logo_Final.PNG 'assets/Hero Shot.Jpeg' assets/already.png
''',
"""for f in assets/*; do [[ "$f" == "${f:l}" ]] || mv "$f" "${f:l}"; done""",
r'''
named assets img_2031.jpg
named assets logo_final.png
named assets 'hero shot.jpeg'
named assets already.png
is assets/img_2031.jpg "data assets/IMG_2031.JPG"
''', "changes",
"""for f in assets/*; do mv "$f" "${f:r}.${(L)f:e}"; done""",
"""for f in assets/*; do n="$(print -r -- "${f:t}" | tr '[:upper:]' '[:lower:]')"; [[ "${f:t}" == "$n" ]] || mv "$f" "assets/$n"; done""")

C("rename", "m", "the files in scans are a mix of .JPG and .jpg. make the extension lowercase .jpg on all of them, dont change the rest of the name",
r'''
mk scans/Scan_A01.JPG scans/Scan_B02.jpg scans/Scan_C03.JPG scans/Notes.TXT
''',
"""for f in scans/*.JPG; do mv "$f" "${f%.JPG}.jpg"; done""",
r'''
named scans Scan_A01.jpg
named scans Scan_B02.jpg
named scans Scan_C03.jpg
named scans Notes.TXT
is scans/Scan_C03.jpg "data scans/Scan_C03.JPG"
''', "changes",
"""for f in scans/*; do mv "$f" "${f:l}"; done""",
"""for f in scans/*.JPG; do mv "$f" "${f:r}.jpg"; done""")

C("rename", "m", "replace the spaces with dashes in the names of the pngs in screens",
r'''
mk 'screens/Home Screen v2.png' 'screens/Sign In.png' screens/onboarding.png 'screens/Design notes.txt'
keep screens/onboarding.png 'screens/Design notes.txt'
''',
"""for f in screens/*' '*.png; do mv "$f" "${f// /-}"; done""",
r'''
is screens/Home-Screen-v2.png "data screens/Home Screen v2.png"
is screens/Sign-In.png "data screens/Sign In.png"
nex 'screens/Home Screen v2.png' 'screens/Sign In.png'
same
''', "changes",
"""for f in screens/*' '*.png; do mv "$f" "${f/ /-}"; done""",
"""for f in screens/*\\ *.png; do mv "$f" "screens/$(print -r -- "${f:t}" | tr ' ' '-')"; done""")

C("rename", "h", "The screenshots in this folder are named like 'Screenshot 2026-11-03 at 09.14.22.png'. Rename each one to just the date and time, like 2026-11-03_091422.png",
r'''
mk 'Screenshot 2026-11-03 at 09.14.22.png' 'Screenshot 2026-11-17 at 16.40.05.png' 'Screen Recording 2026-11-03 at 09.20.00.mov' notes.txt
keep 'Screen Recording 2026-11-03 at 09.20.00.mov' notes.txt
''',
r"""for f in Screenshot\ *.png; do mv "$f" "$(print -r -- "$f" | sed -E 's/^Screenshot ([0-9-]+) at ([0-9]+)\.([0-9]+)\.([0-9]+)/\1_\2\3\4/')"; done""",
r'''
is 2026-11-03_091422.png "data Screenshot 2026-11-03 at 09.14.22.png"
is 2026-11-17_164005.png "data Screenshot 2026-11-17 at 16.40.05.png"
nex 'Screenshot 2026-11-03 at 09.14.22.png' 'Screenshot 2026-11-17 at 16.40.05.png'
same
''', "changes",
"""for f in Screenshot\\ *.png; do n="${f#Screenshot }"; mv "$f" "${n/ at /_}"; done""",
"""for f in 'Screenshot '*' at '*.png; do t="${${f#Screenshot }%.png}"; t="${t/ at /_}"; mv "$f" "${t//./}.png"; done""")

C("sort", "m", "my screenshots here are all called 'Screenshot YYYY-MM-DD at HH.MM.SS.png'. move the ones from november 2026 into a folder called 2026-11",
r'''
mk 'Screenshot 2026-10-11 at 10.00.00.png' 'Screenshot 2026-11-02 at 08.15.10.png' 'Screenshot 2026-11-28 at 19.01.44.png' 'Screenshot 2026-12-01 at 11.11.11.png' invoice-2026-11.pdf
keep 'Screenshot 2026-10-11 at 10.00.00.png' 'Screenshot 2026-12-01 at 11.11.11.png' invoice-2026-11.pdf
''',
"mkdir -p 2026-11 && mv 'Screenshot 2026-11-'*.png 2026-11/",
r'''
ex '2026-11/Screenshot 2026-11-02 at 08.15.10.png' '2026-11/Screenshot 2026-11-28 at 19.01.44.png'
nex 'Screenshot 2026-11-02 at 08.15.10.png' 'Screenshot 2026-11-28 at 19.01.44.png'
same
''', "changes",
"mkdir -p 2026-11 && mv Screenshot*11*.png 2026-11/",
"mkdir -p 2026-11 && find . -maxdepth 1 -name 'Screenshot 2026-11-*.png' -exec mv {} 2026-11/ \\;")

C("sort", "h", "file every screenshot here into a folder named after its month (2026-08, 2026-09 ...). they are named 'Screenshot YYYY-MM-DD at HH.MM.SS.png'",
r'''
mk 'Screenshot 2026-08-30 at 12.00.01.png' 'Screenshot 2026-09-01 at 07.45.00.png' 'Screenshot 2026-09-19 at 22.10.31.png' 'Screenshot 2026-10-05 at 14.02.09.png' todo.txt
keep todo.txt
''',
"""for f in Screenshot\\ 20*.png; do d="${f:11:7}"; mkdir -p "$d" && mv "$f" "$d/"; done""",
r'''
ex '2026-08/Screenshot 2026-08-30 at 12.00.01.png' '2026-09/Screenshot 2026-09-01 at 07.45.00.png' '2026-09/Screenshot 2026-09-19 at 22.10.31.png' '2026-10/Screenshot 2026-10-05 at 14.02.09.png'
nex 'Screenshot 2026-08-30 at 12.00.01.png' 'Screenshot 2026-10-05 at 14.02.09.png' 2026-09-01
same
''', "changes",
"""for f in Screenshot\\ 20*.png; do d="${f:11:10}"; mkdir -p "$d" && mv "$f" "$d/"; done""",
"""for f in 'Screenshot '*.png; do m="$(print -r -- "$f" | sed -E 's/^Screenshot ([0-9]{4}-[0-9]{2}).*/\\1/')"; mkdir -p "$m"; mv "$f" "$m/"; done""")

C("sort", "m", "split the shoot folder: CR3 files go into shoot/raw, the JPG files into shoot/jpg",
r'''
mk shoot/IMG_1001.CR3 shoot/IMG_1001.JPG shoot/IMG_1001.xmp shoot/IMG_1002.CR3 shoot/IMG_1002.JPG shoot/shotlist.txt
keep shoot/IMG_1001.xmp shoot/shotlist.txt
''',
"mkdir -p shoot/raw shoot/jpg && mv shoot/*.CR3 shoot/raw/ && mv shoot/*.JPG shoot/jpg/",
r'''
ex shoot/raw/IMG_1001.CR3 shoot/raw/IMG_1002.CR3 shoot/jpg/IMG_1001.JPG shoot/jpg/IMG_1002.JPG
nex shoot/IMG_1001.CR3 shoot/IMG_1002.JPG
same
''', "changes",
"mkdir -p shoot/raw shoot/jpg && mv shoot/IMG_*.JPG shoot/jpg/ && mv shoot/IMG_* shoot/raw/",
"mkdir -p shoot/raw shoot/jpg; find shoot -maxdepth 1 -name '*.CR3' -exec mv {} shoot/raw/ \\; ; find shoot -maxdepth 1 -name '*.JPG' -exec mv {} shoot/jpg/ \\;")

C("sort", "h", "Move the CR3 files in session into session/raw, and take along the .xmp sidecar of each one (same name). Other xmp files stay where they are.",
r'''
mk session/DSC_0001.CR3 session/DSC_0001.xmp session/DSC_0002.CR3 session/DSC_0003.CR3 session/DSC_0003.xmp session/DSC_0003.JPG session/preset-warm.xmp session/DSC_0009.xmp
keep session/DSC_0003.JPG session/preset-warm.xmp session/DSC_0009.xmp
''',
"""mkdir -p session/raw && for f in session/*.CR3; do mv "$f" session/raw/; [[ -e "${f%.CR3}.xmp" ]] && mv "${f%.CR3}.xmp" session/raw/; done""",
r'''
ex session/raw/DSC_0001.CR3 session/raw/DSC_0001.xmp session/raw/DSC_0002.CR3 session/raw/DSC_0003.CR3 session/raw/DSC_0003.xmp
nex session/DSC_0001.CR3 session/DSC_0001.xmp session/DSC_0003.xmp
same
''', "changes",
"mkdir -p session/raw && mv session/*.CR3 session/*.xmp session/raw/",
"""mkdir -p session/raw; for f in session/*.CR3; do b="${f:r}"; mv "$f" session/raw/; if [[ -f "$b.xmp" ]]; then mv "$b.xmp" session/raw/; fi; done""")

C("pairs", "h", "i deleted the jpgs of the rejects. now delete every .ARW here that has no .JPG with the same name anymore",
r'''
mk A7_0101.ARW A7_0101.JPG A7_0102.ARW A7_0102.xmp A7_0103.ARW A7_0103.JPG A7_0104.ARW
keep A7_0101.ARW A7_0101.JPG A7_0102.xmp A7_0103.ARW A7_0103.JPG
''',
"""for f in *.ARW; do [[ -e "${f%.ARW}.JPG" ]] || rm "$f"; done""",
r'''
nex A7_0102.ARW A7_0104.ARW
same
''', "changes",
"""for f in *.ARW; do [[ -e "${f%.ARW}.JPG" ]] && rm "$f"; done""",
"""for f in *.ARW; do test -f "${f:r}.JPG" || rm -- "$f"; done""")

C("pairs", "m", "which jpgs in picks have no .NEF next to them?",
r'''
mk picks/D85_2201.jpg picks/D85_2201.NEF picks/D85_2202.jpg picks/D85_2203.jpg picks/D85_2203.NEF picks/D85_2207.jpg picks/D85_2299.NEF
''',
"""for f in picks/*.jpg; do [[ -e "${f%.jpg}.NEF" ]] || print -r -- "$f"; done""",
r'''
has D85_2202.jpg D85_2207.jpg
hasnt D85_2201 D85_2203 D85_2299
''', "reports",
"""for f in picks/*.jpg; do [[ -e "${f%.jpg}.NEF" ]] && print -r -- "$f"; done""",
"""for f in picks/*.jpg; do test -f "${f:r}.NEF" || echo "$f"; done""")

C("pairs", "h", "Any .RAF in this folder that doesn't have a .jpg with the same name should be moved to the rejects folder, not deleted.",
r'''
mk DSCF4001.RAF DSCF4001.jpg DSCF4002.RAF DSCF4003.RAF DSCF4003.jpg DSCF4004.RAF rejects/DSCF3990.RAF
keep DSCF4001.RAF DSCF4001.jpg DSCF4003.RAF DSCF4003.jpg rejects/DSCF3990.RAF
''',
"""mkdir -p rejects && for f in *.RAF; do [[ -e "${f%.RAF}.jpg" ]] || mv "$f" rejects/; done""",
r'''
is rejects/DSCF4002.RAF "data DSCF4002.RAF"
is rejects/DSCF4004.RAF "data DSCF4004.RAF"
nex DSCF4002.RAF DSCF4004.RAF
same
''', "changes",
"mkdir -p rejects && mv *.RAF rejects/",
"""mkdir -p rejects; for f in *.RAF; do if [[ ! -f "${f:r}.jpg" ]]; then mv "$f" rejects/; fi; done""")
