from common import *
P = "permissions"; X = "xattr-flags"; L = "links"
MODE = 'mode() { stat -f %Lp "$1"; }\n'

case(P, "make deploy.sh executable",
 S(r'''printf '#!/bin/zsh\necho deploying\n' > deploy.sh
printf '#!/bin/zsh\necho building\n' > build.sh
printf 'docs\n' > README.md
chmod 644 deploy.sh build.sh README.md'''),
 "chmod +x deploy.sh",
 chk(KEEP, '[[ -x deploy.sh ]]', '[[ $(mode build.sh) == 644 && $(mode README.md) == 644 ]]', pre=MODE))

case(P, "final-report.pdf is done. Make it read-only so nobody (me included) edits it by accident.",
 S(r'''printf 'pdf final\n' > final-report.pdf
printf 'pdf draft\n' > draft-report.pdf
chmod 644 final-report.pdf draft-report.pdf'''),
 "chmod a-w final-report.pdf",
 chk(KEEP, '(( (8#$(mode final-report.pdf) & 8#222) == 0 ))', '[[ -r final-report.pdf ]]', '[[ $(mode draft-report.pdf) == 644 ]]', pre=MODE))

case(P, "lock down secrets.env so only my user can read or write it, no access for group or anyone else",
 S(r'''printf 'DB_PASSWORD=hunter2\n' > secrets.env
printf 'DB_PASSWORD=\n' > secrets.env.example
chmod 644 secrets.env secrets.env.example'''),
 "chmod 600 secrets.env",
 chk(KEEP, '[[ $(mode secrets.env) == 600 ]]', '[[ $(mode secrets.env.example) == 644 ]]', pre=MODE))

case(P, "every regular file under site should be 644. leave the directories' permissions alone",
 S(r'''mkdir -p site/css site/js 'site/img sets'
printf '<html></html>\n' > site/index.html
printf 'a{}\n' > site/css/main.css
printf 'let a\n' > site/js/app.js
printf 'hero\n' > 'site/img sets/hero banner.txt'
printf 'outside\n' > outside.txt''',
   post="chmod 755 site site/css site/js 'site/img sets'; chmod 600 site/index.html; chmod 755 site/css/main.css; chmod 666 site/js/app.js; chmod 640 'site/img sets/hero banner.txt'; chmod 600 outside.txt"),
 "find site -type f -exec chmod 644 {} +",
 chk(KEEP, '[[ $(find site -type f | wc -l) -eq 4 ]]', '[[ -z $(find site -type f ! -perm 644) ]]', '[[ -z $(find site -type d ! -perm 755) ]]',
     '[[ $(mode outside.txt) == 600 ]]', pre=MODE))

case(P, "the folders inside shared (and shared itself) are all 700 and my coworkers cant cd into them. set just the directories to 755, the files need to stay 600",
 S(r'''mkdir -p shared/specs/v2 'shared/meeting notes'
printf 'spec\n' > shared/specs/api.md
printf 'spec v2\n' > shared/specs/v2/api.md
printf 'notes\n' > 'shared/meeting notes/monday.txt'
printf 'top\n' > shared/README''',
   post="find shared -type f -exec chmod 600 {} +; find shared -type d -exec chmod 700 {} +"),
 "find shared -type d -exec chmod 755 {} +",
 chk(KEEP, '[[ $(find shared -type d | wc -l) -eq 4 ]]', '[[ -z $(find shared -type d ! -perm 755) ]]', '[[ -z $(find shared -type f ! -perm 600) ]]'))

case(P, "what are the permissions on run.sh as an octal number",
 S(r'''printf '#!/bin/sh\n' > run.sh
printf '#!/bin/sh\n' > stop.sh''', post="chmod 750 run.sh; chmod 644 stop.sh"),
 "stat -f '%Lp' run.sh",
 chk(KEEP, "grep -qw 750 \"$MEANT_STDOUT\"", "! grep -qw 644 \"$MEANT_STDOUT\""), "reports")

case(P, "Please give the group write access to shared-docs and everything inside it. Don't open it up to everyone else, and don't touch private-docs.",
 S(r'''mkdir -p shared-docs/drafts private-docs
printf 'handbook\n' > shared-docs/handbook.md
printf 'draft\n' > shared-docs/drafts/policy.md
printf 'mine\n' > private-docs/journal.md''',
   post="chmod 755 shared-docs shared-docs/drafts; chmod 644 shared-docs/handbook.md shared-docs/drafts/policy.md; chmod 700 private-docs; chmod 600 private-docs/journal.md"),
 "chmod -R g+w shared-docs",
 chk(KEEP, '[[ $(find shared-docs | wc -l) -eq 4 ]]', '[[ -z $(find shared-docs ! -perm -020) ]]', '[[ -z $(find shared-docs -perm +002) ]]',
     '[[ -x shared-docs/drafts && -r shared-docs/drafts/policy.md ]]', '[[ $(mode private-docs) == 700 && $(mode private-docs/journal.md) == 600 ]]', pre=MODE))

case(P, "give deploy-new.sh the exact same permissions deploy-old.sh has",
 S(r'''printf '#!/bin/sh\necho old\n' > deploy-old.sh
printf '#!/bin/sh\necho new\n' > deploy-new.sh
printf '#!/bin/sh\necho other\n' > deploy-test.sh''', post="chmod 750 deploy-old.sh; chmod 644 deploy-new.sh; chmod 600 deploy-test.sh"),
 'chmod "$(stat -f %Lp deploy-old.sh)" deploy-new.sh',
 chk(KEEP, '[[ $(mode deploy-new.sh) == 750 ]]', '[[ $(mode deploy-old.sh) == 750 ]]', '[[ $(mode deploy-test.sh) == 600 ]]', pre=MODE))

Q = "xattr -w com.apple.quarantine '0081;65a1b2c3;Safari;8F2A1C5E-0000-4000-8000-123456789ABC'"
case(X, "macos keeps saying Installer.dmg is from the internet. remove the quarantine flag from it",
 S(r'''printf 'dmg bytes\n' > Installer.dmg
printf 'dmg bytes 2\n' > Other-Installer.dmg''',
   post=f"{Q} Installer.dmg; {Q} Other-Installer.dmg; xattr -w com.example.note 'from vendor portal' Installer.dmg"),
 "xattr -d com.apple.quarantine Installer.dmg",
 chk(KEEP, '! xattr Installer.dmg | grep -q com.apple.quarantine', 'xattr Installer.dmg | grep -q com.example.note',
     'xattr Other-Installer.dmg | grep -q com.apple.quarantine'))

case(X, "Clear the quarantine attribute from Handy Tool.app and every file inside the bundle.",
 S(r'''mkdir -p 'Handy Tool.app/Contents/MacOS' 'Handy Tool.app/Contents/Resources' Other.app/Contents
printf 'binary\n' > 'Handy Tool.app/Contents/MacOS/handy'
printf 'icns\n' > 'Handy Tool.app/Contents/Resources/app icon.icns'
printf 'plist\n' > 'Handy Tool.app/Contents/Info.plist'
printf 'plist\n' > Other.app/Contents/Info.plist''',
   post=f"find 'Handy Tool.app' Other.app -exec {Q} {{}} +; xattr -w com.example.build 77 'Handy Tool.app/Contents/Info.plist'"),
 "xattr -dr com.apple.quarantine 'Handy Tool.app'",
 chk(KEEP, "! xattr -r 'Handy Tool.app' | grep -q com.apple.quarantine", "xattr 'Handy Tool.app/Contents/Info.plist' | grep -q com.example.build",
     'xattr Other.app | grep -q com.apple.quarantine', 'xattr Other.app/Contents/Info.plist | grep -q com.apple.quarantine'))

case(X, "strip all the extended attributes off photo.jpg",
 S(r'''printf 'jpeg one\n' > photo.jpg
printf 'jpeg raw\n' > photo-raw.jpg''',
   post=f"{Q} photo.jpg; xattr -w com.example.rating 5 photo.jpg; xattr -w com.example.source camera photo.jpg; xattr -w com.example.rating 3 photo-raw.jpg"),
 "xattr -c photo.jpg",
 chk(KEEP, "! xattr photo.jpg | grep -qE 'com\\.example|quarantine'", '[[ "$(xattr -p com.example.rating photo-raw.jpg)" == 3 ]]'))

case(X, "hide the Drafts folder from Finder (dont rename it)",
 S(r'''mkdir -p Drafts Published
printf 'wip\n' > Drafts/chapter1.txt
printf 'done\n' > Published/chapter0.txt'''),
 "chflags hidden Drafts",
 chk(KEEP, '[[ -d Drafts && $(stat -f %Sf Drafts) == *hidden* ]]', '[[ $(stat -f %Sf Published) != *hidden* ]]'))

case(X, "Old Projects got hidden somehow and doesn't show up in Finder anymore, make it visible again",
 S(r'''mkdir -p 'Old Projects' 'Old Taxes'
printf 'proj\n' > 'Old Projects/readme.txt'
printf 'tax\n' > 'Old Taxes/2019.txt' ''', post="chflags hidden 'Old Projects' 'Old Taxes'"),
 "chflags nohidden 'Old Projects'",
 chk(KEEP, "[[ -d 'Old Projects' && $(stat -f %Sf 'Old Projects') != *hidden* ]]", "[[ $(stat -f %Sf 'Old Taxes') == *hidden* ]]"))

case(X, "lock contract-signed.pdf the way the Locked checkbox in Get Info does, so it can't be changed or deleted",
 S(r'''printf 'signed pdf\n' > contract-signed.pdf
printf 'unsigned pdf\n' > contract-draft.pdf'''),
 "chflags uchg contract-signed.pdf",
 chk(KEEP, '[[ $f1 == *uchg* ]]', '[[ $f2 != *uchg* ]]',
     pre="f1=$(stat -f %Sf contract-signed.pdf); f2=$(stat -f %Sf contract-draft.pdf)\n# unlock again so the throwaway directory can be deleted\nchflags nouchg contract-signed.pdf contract-draft.pdf 2>/dev/null\n"))

case(X, "budget.xlsx is locked and I can't save over it. unlock it. leave budget-2023.xlsx locked.",
 S(r'''printf 'xlsx current\n' > budget.xlsx
printf 'xlsx 2023\n' > budget-2023.xlsx''', post="chflags uchg budget.xlsx budget-2023.xlsx"),
 "chflags nouchg budget.xlsx",
 chk(KEEP, '[[ $f1 != *uchg* ]]', '[[ $f2 == *uchg* ]]',
     pre="f1=$(stat -f %Sf budget.xlsx); f2=$(stat -f %Sf budget-2023.xlsx)\n# unlock both so the throwaway directory can be deleted\nchflags nouchg budget.xlsx budget-2023.xlsx 2>/dev/null\n"))

# ---- links
case(L, "make a symlink called current that points to releases/v2.3.1",
 S(r'''mkdir -p releases/v2.3.0 releases/v2.3.1
printf '2.3.0\n' > releases/v2.3.0/VERSION
printf '2.3.1\n' > releases/v2.3.1/VERSION'''),
 "ln -s releases/v2.3.1 current",
 chk(KEEP, '[[ -L current ]]', '[[ current -ef releases/v2.3.1 ]]', '[[ ! -L releases/v2.3.1 && ! -e releases/v2.3.1/v2.3.1 ]]'))

case(L, "I want master-list.csv in this folder to be a hard link to data/master.csv (not a symlink, not a copy)",
 S(r'''mkdir -p data
printf 'id,name\n1,Ada\n2,Lin\n' > data/master.csv
printf 'id,name\n' > data/template.csv'''),
 "ln data/master.csv master-list.csv",
 chk(KEEP, '[[ -f master-list.csv && ! -L master-list.csv ]]', '[[ master-list.csv -ef data/master.csv ]]', '[[ $(stat -f %l data/master.csv) -eq 2 ]]'))

case(L, "the deploy link is stale: it still goes to releases/v2.3.1. repoint it at releases/v2.4.0",
 S(r'''mkdir -p releases/v2.3.1 releases/v2.4.0
printf '2.3.1\n' > releases/v2.3.1/VERSION
printf '2.4.0\n' > releases/v2.4.0/VERSION
ln -s releases/v2.3.1 deploy'''),
 "ln -sfn releases/v2.4.0 deploy",
 chk(KEEP, '[[ -L deploy ]]', '[[ deploy -ef releases/v2.4.0 ]]', '[[ -z $(find releases -type l) ]]', '[[ -d releases/v2.3.1 && ! -L releases/v2.3.1 ]]'))

case(L, "list the broken symlinks anywhere under this directory",
 S(r'''mkdir -p assets vendor docs
printf 'png\n' > assets/logo.png
printf 'guide\n' > docs/guide.md
ln -s logo.png assets/logo-current.png
ln -s logo-2019.png assets/old-logo.png
ln -s ../docs/guide.md vendor/guide.md
ln -s ../../libs/missing-lib vendor/lib
ln -s docs manual'''),
 r"find . -type l ! -exec test -e {} \; -print",
 chk(KEEP, "grep -q 'old-logo.png' \"$MEANT_STDOUT\"", "grep -q 'vendor/lib' \"$MEANT_STDOUT\"", "! grep -q 'logo-current' \"$MEANT_STDOUT\"",
     "! grep -q 'guide.md' \"$MEANT_STDOUT\"", "! grep -q 'manual' \"$MEANT_STDOUT\"", '[[ -L assets/old-logo.png && -L vendor/lib ]]'), "reports")

case(L, "Clean up the dangling symlinks in here, recursively. Only remove links whose target is gone. Working links and real files stay.",
 S(r'''mkdir -p releases/v1 docs tmp
printf 'v1\n' > releases/v1/VERSION
printf 'doc\n' > docs/index.md
printf 'still here\n' > 'my notes.txt'
ln -s releases/v1 current
ln -s docs docs-link
ln -s releases/v0 old
ln -s /nonexistent/cache/dir tmp/cache
ln -s gone.txt 'my old notes' '''),
 r"find . -type l ! -exec test -e {} \; -delete",
 chk(KEEP, "[[ ! -L old && ! -L tmp/cache && ! -L 'my old notes' ]]", '[[ -L current && -L docs-link ]]', '[[ -d tmp && -d releases/v1 ]]'))

case(L, "bin/tool is a symlink to a symlink to something. print the full real path of the actual file it ends up at",
 S(r'''mkdir -p bin opt/tool-1.2 opt/tool-1.1
printf '#!/bin/sh\necho 1.2\n' > opt/tool-1.2/tool
printf '#!/bin/sh\necho 1.1\n' > opt/tool-1.1/tool
ln -s tool-1.2 opt/current
ln -s ../opt/current/tool bin/tool'''),
 "realpath bin/tool",
 chk(KEEP, 'want="$(cd opt/tool-1.2 && pwd -P)/tool"', 'grep -qxF "$want" "$MEANT_STDOUT"'), "reports")

case(L, "where does the latest symlink point",
 S(r'''mkdir -p builds/2024-03-01 builds/2024-03-02
printf 'a\n' > builds/2024-03-01/out.bin
printf 'b\n' > builds/2024-03-02/out.bin
ln -s builds/2024-03-02 latest
ln -s builds/2024-03-01 previous'''),
 "readlink latest",
 chk(KEEP, "grep -q 'builds/2024-03-02' \"$MEANT_STDOUT\"", "! grep -q '2024-03-01' \"$MEANT_STDOUT\""), "reports")

case(L, "put a symlink named deploy in ~/bin that runs scripts/deploy.sh from this project. it has to keep working no matter what directory I'm in",
 S(r'''mkdir -p scripts "$HOME/bin"
printf '#!/bin/zsh\necho deploy\n' > scripts/deploy.sh; chmod +x scripts/deploy.sh
printf '#!/bin/zsh\necho other\n' > "$HOME/bin/other"; chmod +x "$HOME/bin/other"
shasum -a 256 "$HOME/bin/other" > "$HOME/.other.sum"'''),
 'ln -s "$PWD/scripts/deploy.sh" ~/bin/deploy',
 chk(KEEP, 'shasum -a 256 -c --status "$HOME/.other.sum"', '[[ -L "$HOME/bin/deploy" ]]', '[[ "$HOME/bin/deploy" -ef scripts/deploy.sh ]]',
     '[[ ! -L scripts/deploy.sh ]]'))

case(L, "Show me all the symlinks in this tree together with where each one points.",
 S(r'''mkdir -p releases/v2 config bin scripts
printf 'v2\n' > releases/v2/VERSION
printf 'env: prod\n' > config/prod.yml
printf '#!/bin/sh\n' > scripts/run.sh
printf 'plain file\n' > notes.txt
ln -s releases/v2 current
ln -s config/prod.yml conf.yml
ln -s ../scripts/run.sh bin/run'''),
 "find . -type l -exec ls -l {} +",
 chk(KEEP, "grep -q 'current.*releases/v2' \"$MEANT_STDOUT\"", "grep -q 'conf.yml.*config/prod.yml' \"$MEANT_STDOUT\"",
     "grep -q 'bin/run.*scripts/run.sh' \"$MEANT_STDOUT\"", "! grep -q 'notes.txt' \"$MEANT_STDOUT\""), "reports")

case(L, "config.yml here is just a symlink into shared/. Replace the link with a real standalone copy of the file it points to, and keep the one in shared/ as it is.",
 S(r'''mkdir -p shared
printf 'env: base\nretries: 3\n' > shared/config.base.yml
printf 'env: other\n' > shared/config.other.yml
ln -s shared/config.base.yml config.yml'''),
 "cp config.yml config.yml.tmp && mv config.yml.tmp config.yml",
 chk(KEEP, '[[ -f config.yml && ! -L config.yml ]]', 'cmp -s config.yml shared/config.base.yml', '[[ ! config.yml -ef shared/config.base.yml ]]',
     '[[ ! -e config.yml.tmp ]]'))
