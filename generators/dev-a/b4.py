from lib import *

PERM = '[[ "$(stat -f %%Lp %s)" == %d ]]'
DIM = '[[ "$(sips -g pixel%s %s | awk \'/pixel/{print $2}\')" == %s ]]'

# 76
f = {'config.json': '{"theme":"MY CUSTOM"}', 'README.md': 'local readme'}
case('archive', 'medium', 'changes', 'unzip update.zip here but dont overwrite files i already have',
     'mkdir -p stage/lib\nprintf \'{"theme":"default"}\' > stage/config.json\nprintf "app v2" > stage/app.js\n'
     'printf "util v2" > stage/lib/util.js\n(cd stage && zip -rq ../update.zip .)\nrm -rf stage\n' + mk(f),
     'unzip -n update.zip', [has('app.js', 'app v2'), has('lib/util.js', 'util v2'), '[[ -f update.zip ]]'] + keep(f),
     wrong='unzip -o update.zip', alt='unzip -nq update.zip -d .')

# 77
f = {'access.log': 'GET / 200\nGET /about 200\nGET /missing 404\n', 'error.log': 'boom\n'}
case('archive', 'medium', 'changes', 'compress access.log with gzip but keep the original file too',
     mk(f), 'gzip -k access.log',
     ['[[ "$(gunzip -c access.log.gz)" == %s ]]' % q(f['access.log'].rstrip('\n')), '[[ ! -e error.log.gz ]]'] + keep(f),
     wrong='gzip access.log', alt='gzip -c access.log > access.log.gz')

# 78
f = {'changelog.md': '## 2.0\n- new things\n', 'notes.md': 'private notes\n'}
case('archive', 'medium', 'changes', 'add changelog.md to the release.zip that already exists',
     'printf a > a.txt\nprintf b > b.txt\nzip -q release.zip a.txt b.txt\nrm a.txt b.txt\n' + mk(f),
     'zip -q release.zip changelog.md',
     ['[[ "$(unzip -Z1 release.zip | sort | tr "\\n" " ")" == "a.txt b.txt changelog.md " ]]',
      '[[ "$(unzip -p release.zip a.txt)" == a ]]'] + keep(f),
     wrong='zip -qm release.zip changelog.md', alt='zip -u release.zip changelog.md')

# 79
f = {'index.html': '<h1>my newer local edits</h1>'}
case('archive', 'hard', 'changes',
     'get just config/settings.yml out of site-backup.tar.gz, nothing else from it',
     'mkdir -p stage/config\nprintf "theme: dark" > stage/config/settings.yml\nprintf "token: s3cr3t" > stage/config/secrets.yml\n'
     'printf "<h1>old backup</h1>" > stage/index.html\ntar -czf site-backup.tar.gz -C stage config index.html\nrm -rf stage\n' + mk(f),
     'tar -xzf site-backup.tar.gz config/settings.yml',
     [has('config/settings.yml', 'theme: dark'), '[[ ! -e config/secrets.yml && -f site-backup.tar.gz ]]'] + keep(f),
     wrong='tar -xzf site-backup.tar.gz', alt="tar -xf site-backup.tar.gz --include 'config/settings.yml'")

# 80
f = {'deploy.sh': '#!/bin/sh\necho deploy\n', 'other.sh': '#!/bin/sh\necho other\n'}
case('perms', 'easy', 'changes', 'make deploy.sh executable',
     mk(f) + 'chmod 644 deploy.sh other.sh\n', 'chmod +x deploy.sh', ['[[ -x deploy.sh && ! -x other.sh ]]'] + keep(f),
     wrong='chmod +x *.sh', alt='chmod 755 deploy.sh')

# 81
f = {'keys/id_key': 'PRIVATE', 'keys/id_key.pub': 'PUBLIC'}
case('perms', 'medium', 'changes',
     'make keys/id_key readable and writable by me only, nobody else should have any access to it',
     mk(f) + 'chmod 644 keys/id_key keys/id_key.pub\n', 'chmod 600 keys/id_key',
     [PERM % ('keys/id_key', 600), PERM % ('keys/id_key.pub', 644), PERM % ('keys', 755)] + keep(f),
     wrong='chmod 600 keys/*', alt='chmod u=rw,go= keys/id_key')

# 82
case('perms', 'medium', 'reports', 'what are the permissions on upload.sh as a number, like 644',
     mk({'upload.sh': '#!/bin/sh\n', 'other.sh': '#!/bin/sh\n'}) + 'chmod 750 upload.sh\nchmod 644 other.sh\n',
     'stat -f %Lp upload.sh', ["grep -Eq '(^|[^0-9])0?750([^0-9]|$)' " + O, on('644')],
     wrong='ls -l upload.sh', alt="stat -f '%OLp' upload.sh")

# 83
f = {'public/index.html': 'home', 'public/css/site.css': 'css', 'public/img/logo.svg': 'svg', 'public/js/app.js': 'js',
     'private/key.pem': 'KEY'}
case('perms', 'hard', 'changes', 'set every folder under public to 755 and every file under it to 644',
     mk(f) + 'chmod 700 public/css\nchmod 777 public/img public/css/site.css\nchmod 600 public/index.html private/key.pem\n'
     'chmod 666 public/img/logo.svg\nchmod 700 private\n',
     'find public -type d -exec chmod 755 {} + && find public -type f -exec chmod 644 {} +',
     ['[[ -z "$(find public -type d ! -perm 755)" ]]', '[[ -z "$(find public -type f ! -perm 644)" ]]',
      PERM % ('private/key.pem', 600), PERM % ('private', 700)] + keep(f),
     wrong='chmod -R 755 public',
     alt='find public -type d -exec chmod 755 {} \\; ; find public -type f -exec chmod 644 {} \\;')

# 84
f = {'shared/a.txt': 'a', 'shared/run.sh': '#!/bin/sh\n', 'shared/sub/b.txt': 'b', 'outside.txt': 'o'}
case('perms', 'hard', 'changes',
     'take away write permission for "others" on the shared folder and everything inside it, dont change any other permission bits',
     mk(f) + 'chmod 777 shared shared/run.sh\nchmod 666 shared/a.txt outside.txt\nchmod 775 shared/sub\nchmod 646 shared/sub/b.txt\n',
     'chmod -R o-w shared',
     [PERM % ('shared', 775), PERM % ('shared/a.txt', 664), PERM % ('shared/run.sh', 775), PERM % ('shared/sub', 775),
      PERM % ('shared/sub/b.txt', 644), PERM % ('outside.txt', 666)] + keep(f),
     wrong='chmod -R 755 shared', alt='find shared -exec chmod o-w {} +')

# 85
case('perms', 'easy', 'reports', 'who owns the file data.db',
     mk({'data.db': 'SQLite'}), 'stat -f %Su data.db', ['grep -qw "$(id -un)" ' + O],
     wrong='stat -f %Sg data.db', alt='ls -l data.db')

# 86
case('media', 'easy', 'reports', 'what are the pixel dimensions of banner.png',
     b64file('banner.png', png(640, 360)) + b64file('icon.png', png(64, 64)),
     'sips -g pixelWidth -g pixelHeight banner.png', ['grep -qw 640 ' + O, 'grep -qw 360 ' + O],
     wrong='ls -l banner.png', alt='file banner.png')

# 87
case('media', 'medium', 'changes',
     'make a copy of hero.png thats 200 pixels wide with the same proportions, call it hero-small.png and leave the original alone',
     b64file('hero.png', png(600, 800)), 'sips --resampleWidth 200 hero.png --out hero-small.png',
     [DIM % ('Width', 'hero-small.png', '200'), DIM % ('Height', 'hero-small.png', '26[67]'),
      DIM % ('Width', 'hero.png', '600'), DIM % ('Height', 'hero.png', '800')],
     wrong='sips -Z 200 hero.png --out hero-small.png',
     alt='cp hero.png hero-small.png && sips --resampleWidth 200 hero-small.png')

# 88
case('media', 'medium', 'changes', 'convert logo.png to a jpg, keep the png',
     b64file('logo.png', png(120, 80)) + b64file('logo-dark.png', png(120, 80, 20)),
     'sips -s format jpeg logo.png --out logo.jpg',
     ['file logo.jpg | grep -q JPEG', 'file logo.png | grep -q PNG', '[[ ! -e logo-dark.jpg ]]', 'file logo-dark.png | grep -q PNG'],
     wrong='cp logo.png logo.jpg', alt='sips -s format jpeg logo.png -o logo.jpg')

# 89
f = {'shots/notes.txt': 'which shots to retake'}
case('media', 'hard', 'changes',
     'convert all the pngs in the shots folder to jpgs in a new folder called jpg, and keep the pngs',
     mk(f) + b64file('shots/home.png', png(200, 100)) + b64file('shots/cart.png', png(100, 200)),
     'mkdir -p jpg && for f in shots/*.png; do sips -s format jpeg "$f" --out "jpg/${f:t:r}.jpg"; done',
     ['file jpg/home.jpg | grep -q JPEG', 'file jpg/cart.jpg | grep -q JPEG', 'file shots/home.png | grep -q PNG',
      'file shots/cart.png | grep -q PNG', DIM % ('Width', 'jpg/home.jpg', '200'),
      '[[ "$(ls -A jpg | wc -l | tr -d " ")" == 2 ]]'] + keep(f),
     wrong='mkdir -p jpg && for f in shots/*.png; do cp "$f" "jpg/${f:t:r}.jpg"; done',
     alt='mkdir jpg; for f in shots/*.png; do sips -s format jpeg $f --out jpg/$(basename $f .png).jpg; done')

# 90
f = {'notes.txt': 'Meeting moved to Thursday at noon.\nBring the signed forms.\n'}
case('media', 'easy', 'changes', 'convert notes.txt to a word document',
     mk(f), 'textutil -convert docx notes.txt',
     ['[[ -f notes.docx ]]', "file notes.docx | grep -Eqi 'word|zip|ooxml'",
      "textutil -convert txt -stdout notes.docx | grep -q 'Thursday at noon'"] + keep(f),
     wrong='cp notes.txt notes.docx', alt='textutil -convert docx -output notes.docx notes.txt')

# 91
case('media', 'medium', 'changes',
     'make a thumbnail of photo.png thats at most 100 pixels on its longest side, save it as thumb.png, dont change photo.png',
     b64file('photo.png', png(1000, 500)), 'sips -Z 100 photo.png --out thumb.png',
     [DIM % ('Width', 'thumb.png', '100'), DIM % ('Height', 'thumb.png', '50'), DIM % ('Width', 'photo.png', '1000')],
     wrong='sips -Z 100 photo.png', alt='sips --resampleWidth 100 photo.png --out thumb.png')

# 92
plist = ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" '
         '"http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n<plist version="1.0">\n<dict>\n\t<key>name</key>\n'
         '\t<string>studio-display</string>\n\t<key>scale</key>\n\t<integer>2</integer>\n</dict>\n</plist>\n')
f = {'settings.plist': plist}
case('media', 'medium', 'changes', 'turn settings.plist into a json file called settings.json, keep the plist as it is',
     mk(f), 'plutil -convert json -o settings.json settings.plist',
     ['[[ "$(plutil -extract name raw -o - settings.json)" == studio-display ]]', "head -c 1 settings.json | grep -q '{'"] + keep(f),
     wrong='plutil -convert json settings.plist', alt='cp settings.plist settings.json && plutil -convert json settings.json')

# 93
info = plist.replace('<key>name</key>\n\t<string>studio-display</string>\n\t<key>scale</key>\n\t<integer>2</integer>',
                     '<key>CFBundleName</key>\n\t<string>Sketchpad</string>\n\t<key>CFBundleShortVersionString</key>\n'
                     '\t<string>3.1.4</string>\n\t<key>CFBundleVersion</key>\n\t<string>482</string>')
case('media', 'hard', 'reports', 'read the value of CFBundleVersion from Info.plist',
     mk({'Info.plist': info}) + 'plutil -convert binary1 Info.plist\n',
     'plutil -extract CFBundleVersion raw -o - Info.plist', ["grep -Eq '(^|[^0-9.])482([^0-9.]|$)' " + O, on('3.1.4')],
     wrong='grep -A1 CFBundleVersion Info.plist', alt="/usr/libexec/PlistBuddy -c 'Print :CFBundleVersion' Info.plist")

# 94
case('system', 'easy', 'reports', 'what version of macos is this',
     'true\n', 'sw_vers -productVersion', ['grep -qF -- "$(sw_vers -productVersion)" ' + O],
     wrong='uname -m', alt='sw_vers')

# 95
case('system', 'easy', 'reports', 'how many cpu cores does this machine have',
     'true\n', 'sysctl -n hw.ncpu',
     ['n=$(sysctl -n hw.ncpu)', 'p=$(sysctl -n hw.physicalcpu)', 'grep -Eq "(^|[^0-9])($n|$p)([^0-9]|$)" ' + O],
     wrong='uname -m', alt='getconf _NPROCESSORS_ONLN')

# 96
case('system', 'medium', 'reports', 'how much ram does this mac have, in GB',
     'true\n', 'echo $(( $(sysctl -n hw.memsize) / 1073741824 ))',
     ['g=$(( $(sysctl -n hw.memsize) / 1073741824 ))', 'grep -Eq "(^|[^0-9.])$g(\\.0+)?([^0-9]|$)" ' + O],
     wrong='sysctl -n hw.memsize', alt='system_profiler SPHardwareDataType | grep Memory')

# 97
case('system', 'easy', 'reports', 'is this an intel mac or an apple silicon one',
     'true\n', 'uname -m',
     ['case "$(uname -m)" in arm64) grep -Eiq "arm64|apple" %s;; *) grep -Eiq "x86_64|intel" %s;; esac' % (O, O)],
     wrong='sw_vers -productName', alt='sysctl -n machdep.cpu.brand_string')

# 98
case('system', 'medium', 'reports', 'what day of the week was march 11 2025',
     'true\n', "date -j -f '%Y-%m-%d' 2025-03-11 +%A", ['grep -qi tue ' + O],
     wrong='cal 3 2025', alt='date -j 031112002025 +%a')

# 99
case('system', 'medium', 'reports', 'what will the date be 45 days from today, as yyyy-mm-dd',
     'true\n', 'date -v+45d +%F', ['grep -qF -- "$(date -v+45d +%Y-%m-%d)" ' + O],
     wrong="date -d '+45 days' +%F", alt="date -v+45d '+%Y-%m-%d'")

# 100
UNITS = '1 2 1024 0.001 0.000001 0.0009765625 0.00000095367 0.00000000093132 0.001024 0.000001048576 0.000000001073741824'
case('system', 'medium', 'reports', 'how much free space is left on the disk this folder is on',
     'head -c 300000 /dev/zero > filler.bin\n', 'df -h .',
     ["a=$(df -k . | awk 'NR==2{print $4}')",
      "grep -oE '[0-9]+(\\.[0-9]+)?' %s | awk -v k=\"$a\" 'BEGIN{n=split(\"%s\",m,\" \")} "
      "{for(i=1;i<=n;i++){u=k*m[i]; if($1>=u*0.97 && $1<=u*1.03) f=1}} END{exit !f}'" % (O, UNITS)],
     wrong='du -sh .', alt="df -k . | awk 'NR==2{print $4}'")
