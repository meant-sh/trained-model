"""Batch 3: permissions, file flags and extended attributes."""

CASES = [
    dict(
        cat="chmod", kind="changes",
        req="make deploy.sh executable, but only for me, not for group or anyone else",
        setup=r'''
print '#!/bin/zsh\necho deploy' > deploy.sh
cp deploy.sh deploy.sh.bak
chmod 644 deploy.sh deploy.sh.bak
''',
        ref="chmod u+x deploy.sh",
        alt="chmod 744 deploy.sh",
        wrong="chmod +x deploy.sh",
        check=r'''
mode deploy.sh 744
mode deploy.sh.bak 644
keep
''',
    ),
    dict(
        cat="chmod", kind="changes",
        req="bin/run needs to be runnable by everybody on this machine",
        setup=r'''
mkdir bin
print '#!/bin/sh\necho run' > bin/run
print '#!/bin/sh\necho old' > bin/run.bak
chmod 644 bin/run bin/run.bak
''',
        ref="chmod a+x bin/run",
        alt="chmod 755 bin/run",
        wrong="chmod u+x bin/run",
        check=r'''
mode bin/run 755
mode bin/run.bak 644
keep
''',
    ),
    dict(
        cat="chmod", kind="changes",
        req="Make final.pdf read-only: no one, me included, should have write permission, and everyone can still read it.",
        setup=r'''
print 'final' > final.pdf
print 'draft' > draft.pdf
chmod 644 final.pdf draft.pdf
''',
        ref="chmod a-w final.pdf",
        alt="chmod 444 final.pdf",
        wrong="chmod 400 final.pdf",
        check=r'''
mode final.pdf 444
mode draft.pdf 644
keep
''',
    ),
    dict(
        cat="chmod", kind="changes",
        req="secrets.txt should be private. only i can read and write it, nobody else gets anything",
        setup=r'''
print 'token=abc' > secrets.txt
print 'token=' > secrets.txt.example
chmod 644 secrets.txt secrets.txt.example
''',
        ref="chmod 600 secrets.txt",
        alt="chmod u=rw,go= secrets.txt",
        wrong="chmod 700 secrets.txt",
        check=r'''
mode secrets.txt 600
mode secrets.txt.example 644
keep
''',
    ),
    dict(
        cat="chmod", kind="changes",
        req="Take away all access for group and others on the keys folder and everything inside it. My own permissions should stay exactly as they are now.",
        setup=r'''
mkdir -p keys/old keys-public
print 'pem a' > keys/a.pem
print '#!/bin/sh' > keys/gen.sh
print 'pem b' > keys/old/b.pem
print 'pub' > keys-public/a.pub
chmod 755 keys keys-public; chmod 775 keys/old
chmod 644 keys/a.pem keys-public/a.pub; chmod 755 keys/gen.sh; chmod 664 keys/old/b.pem
''',
        ref="chmod -R go-rwx keys",
        alt="chmod -R go= keys",
        wrong="chmod go-rwx keys",
        check=r'''
mode keys 700; mode keys/old 700
mode keys/a.pem 600; mode keys/gen.sh 700; mode keys/old/b.pem 600
mode keys-public 755; mode keys-public/a.pub 644
keep
''',
    ),
    dict(
        cat="chmod", kind="changes",
        req="permissions under site are a mess. set every folder to 755 and every file to 644, recursively",
        setup=r'''
mkdir -p site/css site-old
print '<html>' > site/index.html
print 'a{}' > site/css/a.css
print '#!/bin/sh' > site/build.sh
print 'old' > site-old/x.html
chmod 600 site/index.html site-old/x.html; chmod 666 site/css/a.css; chmod 755 site/build.sh
chmod 777 site/css; chmod 700 site site-old
''',
        ref="find site -type d -exec chmod 755 {} + -o -type f -exec chmod 644 {} +",
        alt=r"find site -type d -exec chmod 755 {} \; ; find site -type f -exec chmod 644 {} \;",
        wrong="chmod -R u=rwX,go=rX site",
        check=r'''
mode site 755; mode site/css 755
mode site/index.html 644; mode site/css/a.css 644; mode site/build.sh 644
mode site-old 700; mode site-old/x.html 600
keep
''',
    ),
    dict(
        cat="chmod", kind="changes",
        req="remove write permission for group and others on everything in shared (the folder itself too), nothing else about the modes should change",
        setup=r'''
mkdir -p shared/sub
print a > shared/a.txt; print b > shared/b.txt; print '#!/bin/sh' > shared/run.sh
print key > shared/private.key; print c > shared/sub/c.txt
chmod 664 shared/a.txt; chmod 666 shared/b.txt shared/sub/c.txt; chmod 775 shared/run.sh shared/sub
chmod 600 shared/private.key; chmod 777 shared
''',
        ref="chmod -R go-w shared",
        alt="chmod -R g-w,o-w shared",
        wrong="chmod -R 755 shared",
        check=r'''
mode shared 755; mode shared/sub 755
mode shared/a.txt 644; mode shared/b.txt 644; mode shared/sub/c.txt 644
mode shared/run.sh 755; mode shared/private.key 600
keep
''',
    ),
    dict(
        cat="chmod", kind="changes",
        req="give new.sh the same permissions that template.sh has",
        setup=r'''
print '#!/bin/sh\necho template' > template.sh
print '#!/bin/sh\necho my new script' > new.sh
chmod 750 template.sh; chmod 644 new.sh
''',
        ref='chmod "$(stat -f %Lp template.sh)" new.sh',
        alt="chmod $(stat -f '%OLp' template.sh) new.sh",
        wrong="cp -p template.sh new.sh",
        check=r'''
mode new.sh 750
mode template.sh 750
keep
''',
    ),
    dict(
        cat="chmod", kind="changes",
        req="A few files under www are writable by everyone. Remove the write bit for others on those files. Leave directories alone, uploads is supposed to be open.",
        setup=r'''
mkdir -p www/uploads www/css
print '<?php' > www/index.php; print jpg > www/uploads/a.jpg
print 'b{}' > www/css/site.css; print '#!/bin/sh' > www/run.sh
chmod 666 www/index.php www/uploads/a.jpg; chmod 644 www/css/site.css; chmod 777 www/run.sh
chmod 777 www/uploads; chmod 755 www www/css
''',
        ref="find www -type f -perm -002 -exec chmod o-w {} +",
        alt=r"find www -type f -perm -o+w -exec chmod o-w {} \;",
        wrong="chmod -R o-w www",
        check=r'''
mode www/index.php 664; mode www/uploads/a.jpg 664; mode www/run.sh 775
mode www/css/site.css 644
mode www/uploads 777; mode www 755; mode www/css 755
keep
''',
    ),
    dict(
        cat="chmod", kind="reports",
        req="find the files below this folder that anyone can write to (world-writable). files only, not directories",
        setup=r'''
mkdir d
print a > a.txt; print b > b.txt; print c > c.sh; print e > d/e.cfg; print f > d/f.cfg
chmod 644 a.txt; chmod 666 b.txt; chmod 777 c.sh d; chmod 646 d/e.cfg; chmod 600 d/f.cfg
''',
        ref="find . -type f -perm -002",
        alt="find . -type f -perm -o=w",
        wrong="find . -type f -perm 666",
        check=r'''
has b.txt c.sh e.cfg
hasnt a.txt f.cfg
no grep -qxE '(\./)?d/?' "$OUT"
keep
''',
    ),
    dict(
        cat="chmod", kind="reports",
        req="whats the mode of run.sh as a number (like 644)",
        setup=r'''
print '#!/bin/sh' > run.sh
print 'x' > run.txt
chmod 750 run.sh; chmod 640 run.txt
''',
        ref="stat -f %Lp run.sh",
        alt="stat -f '%OLp %N' run.sh",
        wrong="ls -l run.sh",
        check=r'''
grep -qw 750 "$OUT"
hasnt 640
keep
''',
    ),
    dict(
        cat="chmod", kind="reports",
        req="Show the octal permissions next to the name for each file in conf.",
        setup=r'''
mkdir conf
print a > conf/app.conf; print b > conf/boot.sh; print c > conf/cert.key
chmod 644 conf/app.conf; chmod 755 conf/boot.sh; chmod 600 conf/cert.key
''',
        ref="stat -f '%Lp %N' conf/*",
        alt="for f in conf/*; do print -r -- \"$f $(stat -f %OLp \"$f\")\"; done",
        wrong="ls -l conf",
        check=r'''
grep -F app.conf "$OUT" | grep -qw 644
grep -F boot.sh "$OUT" | grep -qw 755
grep -F cert.key "$OUT" | grep -qw 600
keep
''',
    ),
    dict(
        cat="chmod", kind="changes",
        req="chmod +x all the .sh files under scripts, also the ones in subfolders. Other files should not become executable.",
        setup=r'''
mkdir -p scripts/lib
print '#!/bin/sh' > scripts/build.sh; print '#!/bin/sh' > scripts/lib/util.sh
print 'import os' > scripts/lib/helper.py; print 'readme' > scripts/README
chmod 644 scripts/build.sh scripts/lib/util.sh scripts/lib/helper.py scripts/README
''',
        ref="find scripts -name '*.sh' -exec chmod +x {} +",
        alt="chmod +x scripts/**/*.sh",
        wrong="chmod +x scripts/*.sh",
        check=r'''
mode scripts/build.sh 755; mode scripts/lib/util.sh 755
mode scripts/lib/helper.py 644; mode scripts/README 644
keep
''',
    ),
    dict(
        cat="chmod", kind="changes",
        req="the .txt and .md files directly in docs somehow are marked executable. remove the x from them, for everyone. build.sh has to stay executable",
        setup=r'''
mkdir -p docs/img
print a > docs/intro.txt; print b > docs/usage.md; print '#!/bin/sh' > docs/build.sh; print png > docs/img/x.png
chmod 755 docs/intro.txt docs/usage.md docs/build.sh docs docs/img; chmod 644 docs/img/x.png
''',
        ref="chmod a-x docs/*.txt docs/*.md",
        alt="chmod 644 docs/*.{txt,md}",
        wrong="chmod -R a-x docs",
        check=r'''
mode docs/intro.txt 644; mode docs/usage.md 644
mode docs/build.sh 755; mode docs 755; mode docs/img 755; mode docs/img/x.png 644
keep
''',
    ),
    dict(
        cat="chmod", kind="changes",
        req="let the group write to shared.xlsx too",
        setup=r'''
print 'cells' > shared.xlsx
print 'old cells' > shared-old.xlsx
chmod 644 shared.xlsx shared-old.xlsx
''',
        ref="chmod g+w shared.xlsx",
        alt="chmod 664 shared.xlsx",
        wrong="chmod a+w shared.xlsx",
        check=r'''
mode shared.xlsx 664
mode shared-old.xlsx 644
keep
''',
    ),
    dict(
        cat="chmod", kind="changes",
        req="ssh complains my key permissions are too open. fix ~/.ssh: the folder 700, id_ed25519 600, id_ed25519.pub 644",
        setup=r'''
mkdir "$HOME/.ssh"
print 'PRIVATE' > "$HOME/.ssh/id_ed25519"
print 'ssh-ed25519 AAAA sam' > "$HOME/.ssh/id_ed25519.pub"
print 'github.com ssh-ed25519 AAAA' > "$HOME/.ssh/known_hosts"
chmod 755 "$HOME/.ssh"; chmod 644 "$HOME/.ssh/id_ed25519" "$HOME/.ssh/known_hosts"; chmod 664 "$HOME/.ssh/id_ed25519.pub"
print 'unrelated' > note.txt
''',
        ref="chmod 700 ~/.ssh && chmod 600 ~/.ssh/id_ed25519 && chmod 644 ~/.ssh/id_ed25519.pub",
        alt='chmod 700 "$HOME/.ssh"; chmod 600 "$HOME/.ssh/id_ed25519"; chmod 644 "$HOME/.ssh/id_ed25519.pub"',
        wrong="chmod -R 600 ~/.ssh",
        check=r'''
mode "$HOME/.ssh" 700
mode "$HOME/.ssh/id_ed25519" 600
mode "$HOME/.ssh/id_ed25519.pub" 644
mode "$HOME/.ssh/known_hosts" 644
[[ "$(<"$HOME/.ssh/id_ed25519")" == PRIVATE ]]
keep
''',
    ),
    dict(
        cat="chmod", kind="reports",
        req="Which files in bin am I not able to execute? They are missing the x bit for the owner.",
        setup=r'''
mkdir bin
for n in deploy backup lint migrate; do print '#!/bin/sh' > bin/$n; done
chmod 755 bin/deploy bin/lint; chmod 644 bin/backup; chmod 600 bin/migrate
''',
        ref="find bin -type f ! -perm -100",
        alt='for f in bin/*(.); do [[ -x $f ]] || print -r -- $f; done',
        wrong="find bin -type f -perm -100",
        check=r'''
has backup migrate
hasnt deploy lint
keep
''',
    ),
    dict(
        cat="chmod", kind="changes",
        req="everyone should be able to read all of public and go into its folders. but plain files must not turn executable",
        setup=r'''
mkdir -p public/img
print '<html>' > public/index.html; print png > public/img/a.png
chmod 600 public/index.html; chmod 640 public/img/a.png; chmod 700 public public/img
''',
        ref="chmod -R a+rX public",
        alt="find public -type d -exec chmod a+rx {} + -o -type f -exec chmod a+r {} +",
        wrong="chmod -R a+rx public",
        check=r'''
mode public 755; mode public/img 755
mode public/index.html 644; mode public/img/a.png 644
keep
''',
    ),
    dict(
        cat="flags", kind="changes",
        req="hide the Scratch folder from Finder, without renaming it",
        setup=r'''
mkdir Scratch Scratchpad
print tmp > Scratch/tmp.txt
print pad > Scratchpad/pad.txt
''',
        ref="chflags hidden Scratch",
        alt="chflags -h hidden Scratch",
        wrong="mv Scratch .Scratch",
        check=r'''
[[ -d Scratch ]]
[[ "$(stat -f %Sf Scratch)" == *hidden* ]]
[[ "$(stat -f %Sf Scratchpad)" != *hidden* ]]
keep
''',
    ),
    dict(
        cat="flags", kind="changes",
        req="The Archive folder doesn't show in Finder because it has the hidden flag. Make it visible again. (\"Archive 2\" should stay hidden.)",
        setup=r'''
mkdir Archive 'Archive 2'
print a > Archive/a.txt
chflags hidden Archive 'Archive 2'
''',
        ref="chflags nohidden Archive",
        alt="chflags 0 Archive",
        wrong="chflags hidden Archive",
        check=r'''
[[ "$(stat -f %Sf Archive)" != *hidden* ]]
[[ "$(stat -f %Sf 'Archive 2')" == *hidden* ]]
keep
''',
    ),
    dict(
        cat="flags", kind="changes",
        req="lock contract.pdf like the Locked checkbox in Get Info does",
        setup=r'''
print 'signed' > contract.pdf
print 'draft' > contract-draft.pdf
''',
        ref="chflags uchg contract.pdf",
        alt="chflags uimmutable contract.pdf",
        wrong="chmod a-w contract.pdf",
        check=r'''
[[ "$(stat -f %Sf contract.pdf)" == *uchg* ]]
[[ "$(stat -f %Sf contract-draft.pdf)" != *uchg* ]]
keep
''',
    ),
    dict(
        cat="flags", kind="changes",
        req="unlock all the locked files in drafts, subfolders too. Don't change any other flags, and files outside drafts stay locked.",
        setup=r'''
mkdir -p drafts/old final
print a > drafts/a.md; print b > drafts/old/b.md; print c > drafts/c.md; print d > final/d.md
chflags uchg drafts/a.md drafts/old/b.md final/d.md
chflags hidden drafts/c.md
''',
        ref="chflags -R nouchg drafts",
        alt="find drafts -flags +uchg -exec chflags nouchg {} +",
        wrong="chmod -R u+w drafts",
        check=r'''
[[ -z "$(find drafts -flags +uchg)" ]]
[[ "$(stat -f %Sf drafts/c.md)" == *hidden* ]]
[[ "$(stat -f %Sf final/d.md)" == *uchg* ]]
keep
''',
    ),
    dict(
        cat="flags", kind="reports",
        req="which files in here (any depth) are locked?",
        setup=r'''
mkdir sub
print a > alpha.txt; print b > sub/bravo.doc; print c > charlie.txt; print d > delta.txt
chflags uchg alpha.txt sub/bravo.doc
chflags hidden delta.txt
''',
        ref="find . -flags +uchg",
        alt="ls -lOR | grep uchg",
        wrong="ls -lO",
        check=r'''
has alpha.txt bravo.doc
hasnt charlie.txt delta.txt
keep
''',
    ),
    dict(
        cat="xattr", kind="reports",
        req="what extended attributes does photo.jpg have",
        setup=r'''
print jpg > photo.jpg; print jpg2 > other.jpg
xattr -w com.example.rating 5 photo.jpg
xattr -w com.example.camera X100 photo.jpg
xattr -w com.example.secret 1 other.jpg
''',
        ref="xattr -l photo.jpg",
        alt="ls -l@ photo.jpg",
        wrong="ls -l photo.jpg",
        check=r'''
has com.example.rating com.example.camera
hasnt com.example.secret
keep
''',
    ),
    dict(
        cat="xattr", kind="changes",
        req="macOS says Tool.app is from an unidentified developer. Remove the quarantine attribute from Tool.app and everything in it, leave other attributes alone.",
        setup=r'''
mkdir -p Tool.app/Contents/MacOS Other.app
print '#!/bin/sh' > Tool.app/Contents/MacOS/tool
print '<plist/>' > Tool.app/Contents/Info.plist
print x > Other.app/x
Q='0081;65000000;Safari;'
xattr -w com.apple.quarantine "$Q" Tool.app
xattr -w com.apple.quarantine "$Q" Tool.app/Contents/MacOS/tool
xattr -w com.apple.quarantine "$Q" Tool.app/Contents/Info.plist
xattr -w com.apple.quarantine "$Q" Other.app/x
xattr -w com.example.keep 1 Tool.app/Contents/Info.plist
''',
        ref="xattr -dr com.apple.quarantine Tool.app",
        alt="xattr -r -d com.apple.quarantine Tool.app",
        wrong="xattr -d com.apple.quarantine Tool.app",
        check=r'''
no eval 'xattr -r Tool.app | grep -q quarantine'
[[ "$(xattr -p com.example.keep Tool.app/Contents/Info.plist)" == 1 ]]
xattr Other.app/x | grep -q quarantine
keep
''',
    ),
    dict(
        cat="xattr", kind="changes",
        req="clear the quarantine flag on installer.pkg (only that attribute, and only that file)",
        setup=r'''
print pkg > installer.pkg; print beta > installer-beta.pkg
xattr -w com.apple.quarantine '0081;65000000;Safari;' installer.pkg
xattr -w com.apple.quarantine '0081;65000000;Safari;' installer-beta.pkg
xattr -w com.example.sha abc123 installer.pkg
''',
        ref="xattr -d com.apple.quarantine installer.pkg",
        alt="xattr -rd com.apple.quarantine installer.pkg",
        wrong="xattr -c installer.pkg",
        check=r'''
no eval 'xattr installer.pkg | grep -q quarantine'
[[ "$(xattr -p com.example.sha installer.pkg)" == abc123 ]]
xattr installer-beta.pkg | grep -q quarantine
keep
''',
    ),
    dict(
        cat="xattr", kind="changes",
        req="Strip every extended attribute from all files in export, including the ones in subfolders.",
        setup=r'''
mkdir -p export/sub keep
print a > export/a.png; print b > export/sub/b.png; print c > keep/c.png
xattr -w com.example.author sam export/a.png
xattr -w com.example.rating 4 export/a.png
xattr -w com.example.author sam export/sub/b.png
xattr -w com.example.author sam keep/c.png
''',
        ref="xattr -cr export",
        alt="find export -exec xattr -c {} +",
        wrong="xattr -c export/*",
        check=r'''
no eval 'xattr -r export | grep -q com.example'
[[ "$(xattr -p com.example.author keep/c.png)" == sam ]]
keep
''',
    ),
    dict(
        cat="xattr", kind="reports",
        req="list the files under dl that still carry the com.apple.quarantine attribute",
        setup=r'''
mkdir -p dl/sub
print a > dl/a.dmg; print b > dl/b.zip; print c > dl/sub/c.pkg; print d > dl/d.txt
xattr -w com.apple.quarantine '0081;65000000;Safari;' dl/a.dmg
xattr -w com.apple.quarantine '0081;65000000;Safari;' dl/sub/c.pkg
xattr -w com.example.source web dl/b.zip
''',
        ref="find dl -type f -xattrname com.apple.quarantine",
        alt="xattr -rp com.apple.quarantine dl 2>/dev/null",
        wrong="find dl -type f -xattr",
        check=r'''
has a.dmg c.pkg
hasnt b.zip d.txt
keep
''',
    ),
]
