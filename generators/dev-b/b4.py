"""Batch 4: more archives, permissions, images and documents, system facts."""
from common import case, PNG

DIMS = r'''dims() { sips -g pixelWidth -g pixelHeight "$1" 2>/dev/null | awk '/pixel/ {print $2}' | tr '\n' ' ' }
'''
MODE = r'''mode() { stat -f %Lp "$1" }
'''

# 76
case("archive", "H", "changes",
     "gzip the .log files in logs, except app.log since that one's still being written to",
     r'''
mkdir logs
print 'live line' > logs/app.log
print 'access 1222' > logs/access-1222.log; print 'access 1223' > logs/access-1223.log; print 'error 1223' > logs/error-1223.log
print 'ancient' > logs/old.log; gzip logs/old.log
print 'rotation notes' > logs/notes.txt
snap logs/app.log logs/old.log.gz logs/notes.txt
''',
     "find logs -name '*.log' ! -name app.log -exec gzip {} +",
     r'''
ok || exit 1
for n in access-1222 access-1223 error-1223; do
  [[ ! -e logs/$n.log && "$(gzip -dc logs/$n.log.gz 2>/dev/null)" == "${n%-*} ${n#*-}" ]] || exit 1
done
[[ ! -e logs/app.log.gz && ! -e logs/notes.txt.gz ]] || exit 1
''',
     wrong="gzip logs/*.log",
     alt='''for f in logs/*.log; do [[ $f == logs/app.log ]] || gzip "$f"; done''')

# 77
case("archive", "E", "changes",
     "unpack backup.tar.bz2 right here",
     r'''
mkdir notes; print 'monday' > notes/mon.md; print 'tuesday' > notes/tue.md
tar -cjf backup.tar.bz2 notes; rm -rf notes
print 'keep me' > todo.txt
snap todo.txt backup.tar.bz2
''',
     "tar -xjf backup.tar.bz2",
     r'''
ok || exit 1
[[ $(cat notes/mon.md 2>/dev/null) == monday && $(cat notes/tue.md 2>/dev/null) == tuesday ]] || exit 1
''',
     wrong="bunzip2 backup.tar.bz2",
     alt="tar xf backup.tar.bz2")

# 78
case("archive", "M", "changes",
     "add CHANGELOG.md to dist.zip, the zip already exists",
     r'''
mkdir dist; print 'app' > dist/app.js; print '<html>' > dist/index.html
zip -qr dist.zip dist
print '## 2.4.1\n- fixes' > CHANGELOG.md; print 'TOKEN=secret' > secrets.env
snap CHANGELOG.md secrets.env dist/app.js dist/index.html
''',
     "zip dist.zip CHANGELOG.md",
     r'''
ok || exit 1
l=$(unzip -Z1 dist.zip 2>/dev/null) || exit 1
for p in CHANGELOG.md dist/app.js dist/index.html; do print -r -- "$l" | grep -qxF "$p" || exit 1; done
print -r -- "$l" | grep -q 'secrets' && exit 1
[[ "$(unzip -p dist.zip CHANGELOG.md)" == $'## 2.4.1\n- fixes' && "$(unzip -p dist.zip dist/app.js)" == app ]] || exit 1
''',
     wrong="zip -r dist.zip .",
     alt="zip -u dist.zip CHANGELOG.md")

# 79
case("perms", "E", "changes",
     "make deploy.sh executable",
     MODE + r'''
print '#!/bin/sh\necho deploy' > deploy.sh; print '#!/bin/sh\necho rollback' > rollback.sh; print 'old' > deploy.sh.bak
chmod 644 deploy.sh rollback.sh deploy.sh.bak
''',
     "chmod +x deploy.sh",
     MODE + r'''
[[ -x deploy.sh && $(cat deploy.sh) == $'#!/bin/sh\necho deploy' ]] || exit 1
[[ $(mode rollback.sh) == 644 && $(mode deploy.sh.bak) == 644 ]] || exit 1
''',
     wrong="chmod +x *.sh",
     alt="chmod 755 deploy.sh")

# 80
case("perms", "M", "changes",
     "make all the .sh files under scripts executable, including the ones in subfolders, and nothing else",
     r'''
mkdir -p scripts/ci tools
for f in scripts/build.sh scripts/ci/test.sh scripts/ci/lint.sh scripts/README.md scripts/ci/data.json scripts/old.sh.txt tools/other.sh; do print "# $f" > $f; chmod 644 $f; done
''',
     "find scripts -name '*.sh' -exec chmod +x {} +",
     MODE + r'''
for f in scripts/build.sh scripts/ci/test.sh scripts/ci/lint.sh; do [[ -x $f ]] || exit 1; done
for f in scripts/README.md scripts/ci/data.json scripts/old.sh.txt tools/other.sh; do [[ $(mode $f) == 644 ]] || exit 1; done
''',
     wrong="chmod -R +x scripts",
     alt="chmod +x scripts/**/*.sh")

# 81
case("perms", "E", "changes",
     "lock down keys/id_ed25519 so only I can read or write it",
     r'''
mkdir keys; print 'PRIVATE' > keys/id_ed25519; print 'ssh-ed25519 AAAA' > keys/id_ed25519.pub; print 'Host *' > keys/config
chmod 644 keys/id_ed25519 keys/id_ed25519.pub keys/config
''',
     "chmod 600 keys/id_ed25519",
     MODE + r'''
[[ $(mode keys/id_ed25519) == 600 && $(cat keys/id_ed25519) == PRIVATE ]] || exit 1
[[ $(mode keys/id_ed25519.pub) == 644 && $(mode keys/config) == 644 ]] || exit 1
''',
     wrong="chmod 600 keys/*",
     alt="chmod go-rwx keys/id_ed25519")

# 82
case("perms", "H", "changes",
     "the permissions under public are a mess, make every folder 755 and every file 644",
     r'''
mkdir -p public/css
print '<html>' > public/index.html; print 'body{}' > public/css/site.css; print '#!/bin/sh' > public/run.cgi; print '#!/bin/sh' > deploy.sh
chmod 600 public/index.html; chmod 777 public/css/site.css; chmod 755 public/run.cgi deploy.sh; chmod 777 public/css; chmod 700 public
''',
     "find public -type d -exec chmod 755 {} + && find public -type f -exec chmod 644 {} +",
     MODE + r'''
[[ $(mode public) == 755 && $(mode public/css) == 755 ]] || exit 1
[[ $(mode public/index.html) == 644 && $(mode public/css/site.css) == 644 && $(mode public/run.cgi) == 644 ]] || exit 1
[[ $(mode deploy.sh) == 755 ]] || exit 1
''',
     wrong="chmod -R u=rwX,go=rX public",
     alt="chmod 755 public public/**/*(/) && chmod 644 public/**/*(.)")

# 83
case("perms", "H", "reports",
     "what are the permissions on deploy.key as an octal number",
     r'''
print 'KEY' > deploy.key; chmod 640 deploy.key
print 'PUB' > deploy.key.pub; chmod 644 deploy.key.pub
''',
     "stat -f '%Lp' deploy.key",
     r'''
grep -Eq '(^|[^0-9])(100|0)?640([^0-9]|$)' $out || exit 1
''',
     wrong="stat -c '%a' deploy.key",
     alt="stat -f '%OLp %N' deploy.key")

# 84
case("perms", "M", "changes",
     "take write access away from group and everyone else on everything inside shared, don't change anything else about the modes",
     r'''
mkdir -p shared/sub
print a > shared/a.txt; print r > shared/run.sh; print b > shared/sub/b.txt; print p > shared/private.txt; print o > other.txt
chmod 664 shared/a.txt; chmod 775 shared/run.sh; chmod 666 shared/sub/b.txt other.txt; chmod 600 shared/private.txt; chmod 777 shared/sub shared
''',
     "chmod -R go-w shared",
     MODE + r'''
[[ $(mode shared) == 755 && $(mode shared/sub) == 755 ]] || exit 1
[[ $(mode shared/a.txt) == 644 && $(mode shared/run.sh) == 755 && $(mode shared/sub/b.txt) == 644 && $(mode shared/private.txt) == 600 ]] || exit 1
[[ $(mode other.txt) == 666 ]] || exit 1
''',
     wrong="chmod -R 755 shared",
     alt="find shared -exec chmod g-w,o-w {} +")

# 85
case("perms", "M", "reports",
     "find the files under here that anyone on the machine can write to",
     r'''
mkdir -p tmp public private docs group
print s > tmp/scratch.txt; print f > public/form.cgi; print k > private/key.pem; print r > docs/readme.md; print g > group/roster.txt
chmod 666 tmp/scratch.txt; chmod 777 public/form.cgi; chmod 600 private/key.pem; chmod 644 docs/readme.md; chmod 664 group/roster.txt
''',
     "find . -type f -perm -002",
     r'''
grep -q 'tmp/scratch\.txt' $out && grep -q 'public/form\.cgi' $out || exit 1
grep -Eq 'key\.pem|readme\.md|roster\.txt' $out && exit 1
exit 0
''',
     wrong="find . -type f -perm 777",
     alt="find . -type f -perm -o+w -print")

# 86
case("media", "E", "changes",
     "convert hero.png to a jpeg",
     PNG + r'''
sips -z 300 400 ~/.seed.png --out hero.png >/dev/null 2>&1
print 'alt text for the hero image' > hero.txt
snap hero.png hero.txt
''',
     "sips -s format jpeg hero.png --out hero.jpg",
     r'''
ok || exit 1
f=(hero.(jpg|jpeg|JPG|JPEG)(N)); (( $#f )) || exit 1
file -b $f[1] | grep -q 'JPEG image' || exit 1
''',
     wrong="cp hero.png hero.jpg",
     alt="sips -s format jpeg hero.png -o hero.jpeg")

# 87
case("media", "M", "changes",
     "make a copy of banner.png that's 800 wide, same proportions, call it banner-800.png",
     PNG + r'''
sips -z 900 1600 ~/.seed.png --out banner.png >/dev/null 2>&1
sips -z 90 160 ~/.seed.png --out banner-thumb.png >/dev/null 2>&1
snap banner.png banner-thumb.png
''',
     "sips --resampleWidth 800 banner.png --out banner-800.png",
     DIMS + r'''
ok || exit 1
[[ "$(dims banner-800.png)" == '800 450 ' ]] || exit 1
''',
     wrong="sips -z 800 800 banner.png --out banner-800.png",
     alt="sips -Z 800 banner.png -o banner-800.png")

# 88
case("media", "E", "reports",
     "what are the pixel dimensions of cover.jpg",
     PNG + r'''
sips -z 1754 1240 -s format jpeg ~/.seed.png --out cover.jpg >/dev/null 2>&1
sips -z 175 124 -s format jpeg ~/.seed.png --out cover-thumb.jpg >/dev/null 2>&1
''',
     "sips -g pixelWidth -g pixelHeight cover.jpg",
     r'''
grep -qw 1240 $out && grep -qw 1754 $out || grep -q '1240 *[xX×] *1754' $out || exit 1
''',
     wrong="ls -l cover.jpg",
     alt="file cover.jpg")

# 89
case("media", "H", "changes",
     "make web-sized copies of the jpgs in shoot, 1024 on the long side, into shoot/web. don't touch the originals",
     PNG + r'''
mkdir shoot
sips -z 1500 2000 -s format jpeg ~/.seed.png --out shoot/DSC_0101.jpg >/dev/null 2>&1
sips -z 2000 1500 -s format jpeg ~/.seed.png --out shoot/DSC_0102.jpg >/dev/null 2>&1
print 'client picks: 0101' > shoot/notes.txt
snap shoot/DSC_0101.jpg shoot/DSC_0102.jpg shoot/notes.txt
''',
     "mkdir -p shoot/web && sips -Z 1024 shoot/*.jpg --out shoot/web",
     DIMS + r'''
ok || exit 1
[[ "$(dims shoot/web/DSC_0101.jpg)" == '1024 768 ' && "$(dims shoot/web/DSC_0102.jpg)" == '768 1024 ' ]] || exit 1
[[ ! -e shoot/web/notes.txt ]] || exit 1
''',
     wrong="mkdir -p shoot/web && sips -Z 1024 shoot/*.jpg",
     alt='''mkdir shoot/web; for f in shoot/*.jpg; do sips --resampleHeightWidthMax 1024 "$f" --out "shoot/web/${f:t}"; done''')

# 90
case("media", "M", "changes",
     "turn proposal.docx into a plain text file",
     r'''
print 'Proposal\n\nScope of work: migrate the billing database.' > p.txt
textutil -convert docx -output proposal.docx p.txt; rm p.txt
print 'things to ask the client' > proposal-notes.txt
snap proposal.docx proposal-notes.txt
''',
     "textutil -convert txt proposal.docx",
     r'''
ok || exit 1
grep -q 'Scope of work: migrate the billing database' proposal.txt 2>/dev/null || exit 1
''',
     wrong="cp proposal.docx proposal.txt",
     alt="textutil -convert txt -output proposal.txt proposal.docx")

# 91
case("media", "H", "changes",
     "make jpg versions of the HEIC photos in here, next to the originals, and keep the HEICs",
     PNG + r'''
sips -z 30 40 -s format heic ~/.seed.png --out IMG_4101.HEIC >/dev/null 2>&1
sips -z 40 30 -s format heic ~/.seed.png --out IMG_4102.HEIC >/dev/null 2>&1
[[ -s IMG_4101.HEIC && -s IMG_4102.HEIC ]] || exit 1
sips -z 30 40 -s format jpeg ~/.seed.png --out IMG_4099.jpg >/dev/null 2>&1
print 'movie' > IMG_4103.MOV
snap IMG_4101.HEIC IMG_4102.HEIC IMG_4099.jpg IMG_4103.MOV
''',
     '''for f in *.HEIC; do sips -s format jpeg "$f" --out "${f:r}.jpg"; done''',
     r'''
ok || exit 1
for n in 4101 4102; do
  f=(IMG_$n.(jpg|jpeg|JPG|JPEG)(N)); (( $#f )) || exit 1
  file -b $f[1] | grep -q 'JPEG image' || exit 1
done
''',
     wrong='''for f in *.HEIC; do cp "$f" "${f:r}.jpg"; done''',
     alt="sips -s format jpeg IMG_4101.HEIC --out IMG_4101.jpeg && sips -s format jpeg IMG_4102.HEIC --out IMG_4102.jpeg")

# 92
case("media", "M", "reports",
     "just print the text of contract.docx in the terminal",
     r'''
print 'Services Agreement\n\nThe term of this agreement is twelve months.' > c.txt
textutil -convert docx -output contract.docx c.txt; rm c.txt
''',
     "textutil -convert txt -stdout contract.docx",
     r'''
grep -q 'The term of this agreement is twelve months' $out || exit 1
''',
     wrong="cat contract.docx",
     alt="unzip -p contract.docx word/document.xml | sed 's/<[^>]*>/ /g' | tr -s ' '")

# 93
case("media", "E", "reports",
     "this IMG_export file has no extension, what kind of file is it really",
     PNG + r'''
cp ~/.seed.png IMG_export
print 'not an image' > IMG_export.txt
''',
     "file IMG_export",
     r'''
grep -qi 'png' $out || exit 1
''',
     wrong="ls -l IMG_export",
     alt="file -b --mime-type IMG_export")

# 94
case("system", "E", "reports",
     "what version of macOS is this",
     "print 'release notes' > VERSION.txt",
     "sw_vers -productVersion",
     r'''
grep -qF "$(sw_vers -productVersion)" $out || exit 1
''',
     wrong="uname -s",
     alt="sw_vers")

# 95
case("system", "E", "reports",
     "how many cpu cores does this machine have",
     "print 'make -j?' > build-notes.txt",
     "sysctl -n hw.ncpu",
     r'''
for k in hw.ncpu hw.physicalcpu hw.logicalcpu; do grep -qw "$(sysctl -n $k)" $out && exit 0; done
exit 1
''',
     wrong="nproc --all --ignore=0 2>/dev/null | head -0",
     alt="getconf _NPROCESSORS_ONLN")

# 96
case("system", "M", "reports",
     "how much RAM is in this mac",
     "print 'x' > specs.txt",
     "sysctl -n hw.memsize",
     r'''
b=$(sysctl -n hw.memsize); g=$(( b / 1073741824 ))
grep -Eq "(^|[^0-9])($b|$g)([^0-9]|\$)" $out || exit 1
''',
     wrong="free -h",
     alt="system_profiler SPHardwareDataType | grep Memory")

# 97
case("system", "H", "reports",
     "what's the date 90 days from today",
     "print 'renewal reminder' > reminder.txt",
     "date -v+90d +%Y-%m-%d",
     r'''
o=$(tr -s ' ' < $out)
for f in '%Y-%m-%d' '%b %e' '%e %b' '%B %e' '%e %B' '%m/%d'; do
  s=$(date -v+90d "+$f" | tr -s ' '); s=${s# }
  [[ $o == *$s* ]] && exit 0
done
exit 1
''',
     wrong="date -d '+90 days' +%Y-%m-%d",
     alt="date -v+90d")

# 98
case("system", "H", "reports",
     "what day of the week was 2025-07-04",
     "print 'bbq planning' > plans.txt",
     "date -j -f %Y-%m-%d 2025-07-04 +%A",
     r'''
grep -qi 'fri' $out || exit 1
''',
     wrong="date -d 2025-07-04 +%A",
     alt="date -jf '%Y-%m-%d' 2025-07-04 '+%a'")

# 99
case("system", "H", "reports",
     "what date is the unix timestamp 1767225600",
     "print 'expires_at=1767225600' > token.txt",
     "date -r 1767225600",
     r'''
o=$(tr -s ' ' < $out)
for f in '%Y-%m-%d' '%b %e' '%e %b' '%B %e' '%e %B' '%m/%d/%Y'; do
  s=$(date -r 1767225600 "+$f" | tr -s ' '); s=${s# }
  [[ $o == *$s* ]] && exit 0
  s=$(TZ=UTC date -r 1767225600 "+$f" | tr -s ' '); s=${s# }
  [[ $o == *$s* ]] && exit 0
done
exit 1
''',
     wrong="date -d @1767225600",
     alt="date -u -r 1767225600 '+%Y-%m-%d %H:%M:%S'")

# 100
case("system", "E", "reports",
     "print my PATH with each entry on its own line",
     "print 'x' > path-notes.txt",
     "print -l $path",
     r'''
for p in /usr/bin /bin /usr/sbin /sbin; do grep -qx "$p" $out || exit 1; done
''',
     wrong="echo $PATH",
     alt="echo \"$PATH\" | tr ':' '\\n'")
