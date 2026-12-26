"""Batch 4: cleanup, duplicates, lists, the portfolio site and changes since the last delivery."""
from lib import C

C("clean", "e", "delete all the .DS_Store files under client-delivery",
r'''
mk client-delivery/.DS_Store client-delivery/logo.svg client-delivery/print/.DS_Store client-delivery/print/card.pdf client-delivery/DS_Store-notes.txt .DS_Store
keep client-delivery/logo.svg client-delivery/print/card.pdf client-delivery/DS_Store-notes.txt .DS_Store
''',
"find client-delivery -name .DS_Store -delete",
r'''
nex client-delivery/.DS_Store client-delivery/print/.DS_Store
same
''', "changes",
"rm client-delivery/.DS_Store",
"find client-delivery -type f -name '.DS_Store' -exec rm {} +")

C("clean", "h", "The client's usb stick left junk in usb-import: get rid of the files starting with ._ and the Thumbs.db files, in all subfolders.",
r'''
mk usb-import/._brief.pdf usb-import/brief.pdf usb-import/Thumbs.db usb-import/photos/._a.jpg usb-import/photos/a.jpg usb-import/photos/Thumbs.db usb-import/photos/_.sketch
keep usb-import/brief.pdf usb-import/photos/a.jpg usb-import/photos/_.sketch
''',
"find usb-import \\( -name '._*' -o -name Thumbs.db \\) -delete",
r'''
nex usb-import/._brief.pdf usb-import/Thumbs.db usb-import/photos/._a.jpg usb-import/photos/Thumbs.db
same
''', "changes",
"find usb-import -name '._*' -o -name Thumbs.db -delete",
"find usb-import -type f \\( -name '._*' -o -name 'Thumbs.db' \\) -exec rm {} +")

C("clean", "m", "remove the empty folders under exports",
r'''
mk exports/2x/a.png exports/1x/b.png
mkdir -p exports/unused exports/2x/tmp
keep exports/2x/a.png exports/1x/b.png
''',
"find exports -type d -empty -delete",
r'''
nex exports/unused exports/2x/tmp
ex exports/2x exports/1x
same
''', "changes",
"rmdir exports/*",
"find exports -depth -type d -empty -exec rmdir {} \\;")

C("clean", "m", "some exports failed and left 0 byte pngs. delete the empty pngs anywhere under exports",
r'''
mk exports/ok.png exports/sub/fine.png
mkdir -p exports/sub
: > exports/fail1.png
: > exports/sub/fail2.png
: > exports/.gitkeep
: > exports/blank.jpg
keep exports/ok.png exports/sub/fine.png exports/.gitkeep exports/blank.jpg
''',
"find exports -name '*.png' -size 0 -delete",
r'''
nex exports/fail1.png exports/sub/fail2.png
same
''', "changes",
"find exports -size 0 -delete",
"find exports -type f -name '*.png' -empty -exec rm {} +")

C("dupes", "h", "find the files under stock that are duplicates of each other (same content, the names differ)",
r'''
mkdir -p stock/sub
print -r -- "beach pixels" > stock/beach.jpg
print -r -- "beach pixels" > 'stock/beach (1).jpg'
print -r -- "beach pixels" > stock/sub/shore.jpg
print -r -- "forest one" > stock/forest.jpg
print -r -- "forest two" > stock/woodland.jpg
print -r -- "city" > stock/city.jpg
''',
"find stock -type f -exec md5 -r {} + | sort | awk '{c[$1]++; l[NR]=$0; h[NR]=$1} END{for (i=1;i<=NR;i++) if (c[h[i]]>1) print l[i]}'",
r'''
has stock/beach.jpg 'beach (1).jpg' shore.jpg
hasnt forest.jpg woodland.jpg city.jpg
''', "reports",
"find stock -type f -exec stat -f '%z %N' {} + | sort -n",
"find stock -type f -exec shasum {} + | sort | awk 'h==$1{if(!p)print prev; print; p=1; next} {h=$1; prev=$0; p=0}'")

C("dupes", "h", "brand has copies named like 'logo copy.png' and 'logo copy 2.png' next to logo.png. delete a copy only if it is identical to its original, keep the ones that differ",
r'''
mkdir -p brand
print -r -- "L" > brand/logo.png
print -r -- "L" > 'brand/logo copy.png'
print -r -- "L edited" > 'brand/logo copy 2.png'
print -r -- "I" > brand/icon.png
print -r -- "I" > 'brand/icon copy.png'
print -r -- "B" > 'brand/banner copy.png'
keep brand/logo.png 'brand/logo copy 2.png' brand/icon.png 'brand/banner copy.png'
''',
"""for f in brand/*' copy'*.png; do o="${f%% copy*}.png"; [[ -f "$o" ]] && cmp -s "$f" "$o" && rm "$f"; done""",
r'''
nex 'brand/logo copy.png' 'brand/icon copy.png'
same
''', "changes",
"rm brand/*' copy'*.png",
"""for f in brand/*\\ copy*.png; do o="${f%% copy*}.png"; if [[ -f "$o" && "$(md5 -q "$f")" == "$(md5 -q "$o")" ]]; then rm "$f"; fi; done""")

C("dupes", "e", "delete everything in brand-old that has ' copy' in its name (space then copy)",
r'''
mk 'brand-old/mark copy.svg' 'brand-old/mark copy 3.svg' brand-old/mark.svg brand-old/copyright.txt brand-old/hardcopy-scan.pdf
keep brand-old/mark.svg brand-old/copyright.txt brand-old/hardcopy-scan.pdf
''',
"rm brand-old/*' copy'*",
r'''
nex 'brand-old/mark copy.svg' 'brand-old/mark copy 3.svg'
same
''', "changes",
"rm brand-old/*copy*",
"find brand-old -maxdepth 1 -name '* copy*' -delete")

C("clean", "e", "android doesnt need the @3x pngs, delete them from android-export",
r'''
mk android-export/ic_home.png android-export/ic_home@2x.png android-export/ic_home@3x.png android-export/ic_menu@3x.png android-export/splash@3x.webp 'android-export/notes @3x.txt'
keep android-export/ic_home.png android-export/ic_home@2x.png android-export/splash@3x.webp 'android-export/notes @3x.txt'
''',
"rm android-export/*@3x.png",
r'''
nex android-export/ic_home@3x.png android-export/ic_menu@3x.png
same
''', "changes",
"rm android-export/*@3x*",
"find android-export -maxdepth 1 -name '*@3x.png' -delete")

C("clean", "m", "Move every file in Desktop that is not a png into Desktop/other. Files only, leave the folders alone.",
r'''
mk Desktop/a.png 'Desktop/b shot.png' Desktop/invoice.pdf 'Desktop/client notes.txt' Desktop/draft.sketch Desktop/projects/x.pdf
keep Desktop/a.png 'Desktop/b shot.png' Desktop/projects/x.pdf
''',
"mkdir -p Desktop/other && find Desktop -maxdepth 1 -type f ! -name '*.png' -exec mv {} Desktop/other/ \\;",
r'''
is Desktop/other/invoice.pdf "data Desktop/invoice.pdf"
ex 'Desktop/other/client notes.txt' Desktop/other/draft.sketch
nex Desktop/invoice.pdf 'Desktop/client notes.txt' Desktop/draft.sketch Desktop/other/projects Desktop/other/a.png
same
''', "changes",
"mkdir -p Desktop/other && mv Desktop/* Desktop/other/",
"""mkdir -p Desktop/other && for f in Desktop/*(.); do [[ "$f" == *.png ]] || mv "$f" Desktop/other/; done""")

C("clean", "m", "every shoot folder inside shoots has a previews folder in it, delete those previews folders",
r'''
mk shoots/2026-10-wedding/previews/p1.jpg shoots/2026-10-wedding/raw/a.CR3 shoots/2026-11-portrait/previews/p2.jpg shoots/2026-11-portrait/previews-keep/k.jpg shoots/2026-11-portrait/previews.txt
keep shoots/2026-10-wedding/raw/a.CR3 shoots/2026-11-portrait/previews-keep/k.jpg shoots/2026-11-portrait/previews.txt
''',
"rm -r shoots/*/previews",
r'''
nex shoots/2026-10-wedding/previews shoots/2026-11-portrait/previews
same
''', "changes",
"rm -r shoots/*/previews*",
"find shoots -type d -name previews -prune -exec rm -r {} +")

C("clean", "e", "empty out tmp-exports but keep the folder itself",
r'''
mk tmp-exports/a.png tmp-exports/sub/b.png other-exports/c.png
keep other-exports/c.png
''',
"find tmp-exports -mindepth 1 -delete",
r'''
[[ -d tmp-exports && -z "$(ls -A tmp-exports)" ]] || exit 1
same
''', "changes",
"rm -rf tmp-exports",
"rm -rf tmp-exports/*")

C("list", "e", "make a text file contact.txt listing all the jpgs in proofs, one per line",
r'''
mk proofs/p01.jpg proofs/p02.jpg proofs/p03.jpg 'proofs/group shot.jpg' proofs/p05.jpg proofs/cover.png proofs/notes.txt
keep proofs/p01.jpg proofs/cover.png proofs/notes.txt
''',
"ls proofs/*.jpg > contact.txt",
r'''
ex contact.txt
out=contact.txt
has p01.jpg p02.jpg p03.jpg 'group shot.jpg' p05.jpg
hasnt cover.png notes.txt
nlines 5
same
''', "changes",
"ls proofs > contact.txt",
"(cd proofs && ls *.jpg) > contact.txt")

C("list", "m", "write manifest.csv for the delivery folder: one line per file as filename,size in bytes",
r'''
sz delivery/logo.svg 1234
sz 'delivery/brand guide.pdf' 20480
sz delivery/icon.png 512
keep delivery/logo.svg 'delivery/brand guide.pdf' delivery/icon.png
''',
"stat -f '%N,%z' delivery/* > manifest.csv",
r'''
ex manifest.csv
grep -Eq '(^|/)"?logo\.svg"?,1234$' manifest.csv || exit 1
grep -Eq '(^|/)"?brand guide\.pdf"?,20480$' manifest.csv || exit 1
grep -Eq '(^|/)"?icon\.png"?,512$' manifest.csv || exit 1
same
''', "changes",
"ls -l delivery > manifest.csv",
"""for f in delivery/*; do print -r -- "${f:t},$(stat -f %z "$f")"; done > manifest.csv""")

C("list", "h", "list the jpgs in selects with the day each was last modified in front, like '2026-11-03 name.jpg', sorted by that date",
r'''
mk selects/cliff.jpg selects/alley.jpg 'selects/b roll.jpg' selects/cliff.xmp
touch -t 202611031000 selects/cliff.jpg
touch -t 202611091000 selects/alley.jpg
touch -t 202610281000 'selects/b roll.jpg'
touch -t 202609010000 selects/cliff.xmp
''',
"stat -f '%Sm %N' -t '%Y-%m-%d' selects/*.jpg | sort",
r'''
grep -Eq '^2026-10-28 (selects/)?b roll\.jpg$' "$out" || exit 1
grep -Eq '^2026-11-03 (selects/)?cliff\.jpg$' "$out" || exit 1
grep -Eq '^2026-11-09 (selects/)?alley\.jpg$' "$out" || exit 1
before 'b roll.jpg' cliff.jpg
before cliff.jpg alley.jpg
hasnt cliff.xmp
''', "reports",
"ls -lt selects/*.jpg",
"""for f in selects/*.jpg; do print -r -- "$(date -r "$(stat -f %m "$f")" +%Y-%m-%d) ${f:t}"; done | sort""")

C("list", "h", "I have otf and ttf of the same fonts in Fonts. Print just the font names without extension, sorted, each name once.",
r'''
mk Fonts/Inter-Bold.otf Fonts/Inter-Bold.ttf Fonts/Inter-Regular.otf Fonts/Sohne-Buch.otf Fonts/Sohne-Buch.ttf Fonts/LICENSE.txt
''',
"print -l Fonts/*.(otf|ttf)(:t:r) | sort -u",
r'''
[[ "$(cat "$out")" == $'Inter-Bold\nInter-Regular\nSohne-Buch' ]] || exit 1
''', "reports",
"ls Fonts | sed -E 's/\\.[a-z]+$//'",
"""for f in Fonts/*.otf Fonts/*.ttf; do print -r -- "${${f:t}:r}"; done | sort -u""")

C("list", "m", "list all the folders under portfolio (folders only, no files) but skip node_modules and whatever is inside it",
r'''
mk portfolio/css/site.css portfolio/img/gallery/a.jpg portfolio/js/app.js portfolio/node_modules/pkg/lib/x.js portfolio/index.html
''',
"find portfolio -type d -not -path '*/node_modules*'",
r'''
has portfolio/css portfolio/img/gallery portfolio/js
hasnt node_modules index.html site.css
''', "reports",
"find portfolio -type d",
"find portfolio -name node_modules -prune -o -type d -print")

C("list", "e", "show the svgs in icons sorted by size, smallest first",
r'''
sz icons/menu.svg 300
sz icons/close.svg 100
sz icons/search.svg 900
sz icons/logo.png 50
''',
"ls -lSr icons/*.svg",
r'''
before close.svg menu.svg
before menu.svg search.svg
hasnt logo.png
''', "reports",
"ls -lS icons/*.svg",
"stat -f '%z %N' icons/*.svg | sort -n")

C("list", "h", "svgs are in icons/svg and pngs in icons/png. which icon names exist as svg but have no png yet?",
r'''
mk icons/svg/home.svg icons/svg/cart.svg icons/svg/user.svg icons/svg/bell.svg icons/png/home.png icons/png/cart.png icons/png/legacy.png
''',
"comm -23 <(ls icons/svg | sed 's/\\.svg$//' | sort) <(ls icons/png | sed 's/\\.png$//' | sort)",
r'''
has user bell
hasnt home cart legacy
''', "reports",
"comm -13 <(ls icons/svg | sed 's/\\.svg$//' | sort) <(ls icons/png | sed 's/\\.png$//' | sort)",
"""for f in icons/svg/*.svg; do n="${${f:t}%.svg}"; [[ -e "icons/png/$n.png" ]] || print -r -- "$n"; done""")

C("site", "h", "which files in site/img are not mentioned anywhere in site/index.html?",
r'''
mk site/img/hero.jpg site/img/team.jpg site/img/unused-banner.png 'site/img/old logo.png'
print -r -- '<img src="img/hero.jpg"><img src="img/team.jpg"><p>banner and logo text</p>' > site/index.html
''',
"""for f in site/img/*; do grep -qF -- "${f:t}" site/index.html || print -r -- "$f"; done""",
r'''
has unused-banner.png 'old logo.png'
hasnt hero.jpg team.jpg
''', "reports",
"""for f in site/img/*; do grep -qF -- "${f:t}" site/index.html && print -r -- "$f"; done""",
"""for f in site/img/*; do if ! grep -q -F -- "$(basename "$f")" site/index.html; then echo "$f"; fi; done""")

C("site", "m", "where is the old logo still used? list the html and css files under site that mention logo-2019.png",
r'''
mkdir -p site/css site/js site/blog
print -r -- '<img src="logo-2019.png">' > site/index.html
print -r -- '<p>about</p>' > site/about.html
print -r -- '.brand{background:url(../logo-2019.png)}' > site/css/main.css
print -r -- 'preload("logo-2019.png")' > site/js/app.js
print -r -- '<img src="../logo-2019.png">' > site/blog/post.html
''',
"grep -rl --include='*.html' --include='*.css' 'logo-2019.png' site",
r'''
has index.html main.css post.html
hasnt about.html app.js
''', "reports",
"grep -rl 'logo-2019.png' site",
"find site \\( -name '*.html' -o -name '*.css' \\) -exec grep -l 'logo-2019\\.png' {} +")

C("site", "h", "swap brandmark-old.png for brandmark.svg in every html file under www, only html, leave the css and js as they are",
r'''
mkdir -p www/css www/js www/work
print -r -- '<img src="brandmark-old.png"><link rel="icon" href="brandmark-old.png">' > www/index.html
print -r -- '<img src="../brandmark-old.png"> <p>case study</p>' > www/work/case.html
print -r -- '.b{background:url(../brandmark-old.png)}' > www/css/main.css
print -r -- 'preload("brandmark-old.png")' > www/js/app.js
keep www/css/main.css www/js/app.js
''',
"find www -name '*.html' -exec sed -i '' 's/brandmark-old\\.png/brandmark.svg/g' {} +",
r'''
is www/index.html '<img src="brandmark.svg"><link rel="icon" href="brandmark.svg">'
is www/work/case.html '<img src="../brandmark.svg"> <p>case study</p>'
[[ -z "$(find www -name '*-e' -o -name '*.bak')" ]] || exit 1
same
''', "changes",
"grep -rl 'brandmark-old.png' www | xargs sed -i '' 's/brandmark-old\\.png/brandmark.svg/g'",
"sed -i '' 's/brandmark-old\\.png/brandmark.svg/g' www/**/*.html")

C("site", "m", "list the hex colours used in tokens.css, each one once",
r'''
cat > tokens.css <<'CSS'
:root {
  --ink: #1a1a2e;
  --accent: #e94560;
  --paper: #fff;
  --deep: #0f3460;
}
.card { color: #1a1a2e; border-color: #0f3460; }
CSS
''',
"grep -oE '#[0-9a-fA-F]{3,8}' tokens.css | sort -u",
r'''
has '#1a1a2e' '#e94560' '#fff' '#0f3460'
nlines 4
''', "reports",
"grep -oE '#[0-9a-fA-F]{3,8}' tokens.css",
"grep -Eo '#[0-9A-Fa-f]+' tokens.css | sort | uniq")

C("delta", "m", "what is different between delivery-v1 and delivery-v2? just which files, not the contents",
r'''
mk delivery-v1/logo.svg delivery-v1/old-flyer.pdf
mkdir -p delivery-v2
cp delivery-v1/logo.svg delivery-v2/logo.svg
print -r -- "hero one" > delivery-v1/hero.jpg
print -r -- "hero two" > delivery-v2/hero.jpg
print -r -- "new" > delivery-v2/new-icon.png
''',
"diff -rq delivery-v1 delivery-v2",
r'''
has hero.jpg new-icon.png old-flyer.pdf
hasnt logo.svg 'hero one' 'hero two'
''', "reports",
"ls delivery-v1 delivery-v2",
"diff -r --brief delivery-v1 delivery-v2")

C("delta", "h", "which files are in round2 that were not in round1? only the new names, I don't care about ones that just changed",
r'''
mk round1/a-cover.png round1/c-back.png round2/a-cover.png round2/d-insert.png round2/e-sticker.png
print -r -- "spread v1" > round1/b-spread.png
print -r -- "spread v2" > round2/b-spread.png
''',
"comm -13 <(ls round1) <(ls round2)",
r'''
has d-insert.png e-sticker.png
hasnt a-cover b-spread c-back
''', "reports",
"diff -rq round1 round2",
"diff -rq round1 round2 | grep '^Only in round2'")

C("delta", "m", "list the files under final that changed after I sent delivery-2026-11-20.zip, go by the date of that zip",
r'''
mk final/menu-a4.pdf final/menu-web.png final/social/story.png final/social/post.png
print z > delivery-2026-11-20.zip
touch -t 202611151000 final/menu-a4.pdf final/social/post.png
touch -t 202611201800 delivery-2026-11-20.zip
touch -t 202611221000 final/menu-web.png
touch -t 202612011000 final/social/story.png
''',
"find final -type f -newer delivery-2026-11-20.zip",
r'''
has menu-web.png story.png
hasnt menu-a4.pdf post.png
''', "reports",
"find final -type f",
"find final -newer delivery-2026-11-20.zip -type f -print")

C("delta", "h", "bring sent up to date with working: copy over everything from working that is new or changed. nothing gets deleted from sent, and I want the files directly in sent, not in a sent/working folder",
r'''
mkdir -p working sent
print -r -- "home v2" > working/home.png
print -r -- "about" > working/about.png
print -r -- "case" > 'working/case study.png'
print -r -- "home v1" > sent/home.png
print -r -- "inv" > sent/invoice.pdf
touch -t 202611010900 sent/home.png sent/invoice.pdf
touch -t 202611200900 working/home.png working/about.png 'working/case study.png'
keep working/home.png working/about.png 'working/case study.png' sent/invoice.pdf
''',
"rsync -a working/ sent/",
r'''
is sent/home.png "home v2"
is sent/about.png "about"
is 'sent/case study.png' "case"
nex sent/working
same
''', "changes",
"rsync -a working sent/",
"cp -R working/ sent/")

GIT = r'''
git init -q -b main
mkdir -p css img
print -r -- "<h1>v1</h1>" > index.html
print -r -- "body{}" > css/site.css
print -r -- "hero" > img/hero.jpg
git add -A
gc 2026-11-02T10:00:00 "Launch site"
'''

C("git", "m", "this folder is my portfolio repo. which files changed since the tag v1-delivered?",
GIT + r'''
git tag v1-delivered
print -r -- "<h1>v2</h1>" > index.html
print -r -- "team" > img/team.jpg
git add -A
gc 2026-11-10T10:00:00 "Add team photo"
print -r -- "body{margin:0}" > css/site.css
git add -A
gc 2026-11-12T10:00:00 "Tidy css"
''',
"git diff --name-only v1-delivered",
r'''
has index.html img/team.jpg css/site.css
hasnt hero.jpg
''', "reports",
"git diff --name-only HEAD~1",
"git diff --name-only v1-delivered..HEAD")

C("git", "m", "Export the site exactly as it was at the tag launch into launch.zip (this folder is the git repo). Later work and untracked files must not be in it.",
GIT + r'''
git tag launch
print -r -- "<p>draft</p>" > drafts.html
git add -A
gc 2026-11-15T10:00:00 "Add drafts page"
print -r -- "private" > notes.txt
''',
"git archive -o launch.zip launch",
r'''
zhas launch.zip index.html css/site.css img/hero.jpg
znot launch.zip drafts.html notes.txt .git
[[ "$(git rev-parse HEAD)" == "$(git rev-parse main)" && -z "$(git status --porcelain -- index.html drafts.html)" ]] || exit 1
is notes.txt private
''', "changes",
"zip -r launch.zip .",
"git archive --format=zip --output=launch.zip launch")

C("git", "m", "i wrecked img/hero.jpg in my site repo here. put back the committed version of just that file, my other edits must stay",
GIT + r'''
print -r -- "oops" > img/hero.jpg
print -r -- "<h1>work in progress</h1>" > index.html
print -r -- "todo" > new.txt
''',
"git restore img/hero.jpg",
r'''
is img/hero.jpg hero
is index.html "<h1>work in progress</h1>"
is new.txt todo
''', "changes",
"git checkout .",
"git checkout -- img/hero.jpg")

C("git", "h", "commit only the new photos in img/gallery with the message 'Add spring gallery'. my half finished edit to index.html is not ready, keep it out of the commit",
GIT + r'''
mkdir -p img/gallery
print -r -- "g1" > img/gallery/g1.jpg
print -r -- "g2" > 'img/gallery/g 2.jpg'
print -r -- "<h1>half done</h1>" > index.html
''',
"git add img/gallery && git commit -m 'Add spring gallery'",
r'''
[[ "$(git log -1 --format=%s)" == "Add spring gallery" ]] || exit 1
[[ "$(git rev-list --count HEAD)" == 2 ]] || exit 1
[[ "$(git show --name-only --format= HEAD | sort | tr '\n' '|')" == *'g1.jpg|'* ]] || exit 1
[[ "$(git show --name-only --format= HEAD | grep -c .)" == 2 ]] || exit 1
git status --porcelain | grep -q '^ M index.html$' || exit 1
is index.html "<h1>half done</h1>"
''', "changes",
"git add -A && git commit -m 'Add spring gallery'",
"""git add -- img/gallery/*.jpg && git commit -q -m "Add spring gallery" """)
