"""Batch 2: replacing names, env and config edits, cleaning, permissions, archives."""
from common import *

# 26
case("replace", "rename getUser to fetchUser in all the js files under src",
     "set -e\n" + W("src/api.js", "export const getUser = (id) => fetch('/u/' + id);\n")
     + W("src/user list.js", "import { getUser } from './api.js';\ngetUser(1); getUser(2);\n")
     + W("src/views/profile.js", "import { getUser } from '../api.js';\n")
     + W("src/readme.md", "Call getUser to load a user.\n") + W("dist/app.js", "const getUser=i=>fetch('/u/'+i);\n")
     + W("node_modules/sdk/index.js", "exports.getUser = () => {};\n")
     + snap("src/readme.md", "dist/app.js", "node_modules/sdk/index.js"),
     "find src -name '*.js' -exec sed -i '' 's/getUser/fetchUser/g' {} +",
     chk("! grep -rq --include='*.js' getUser src",
         "[[ $(cat src/api.js 'src/user list.js' src/views/profile.js | grep -o fetchUser | wc -l) -eq 5 ]]", "sums"),
     "changes", "grep -rl getUser . | xargs sed -i '' 's/getUser/fetchUser/g'", "sed -i '' 's/getUser/fetchUser/g' src/**/*.js")

# 27
CART = """let total = 0;
const totalPrice = (items) => items.length;
export const add = (n) => { total = total + n; return total; };
const grandTotal = total * 1.2;
"""
case("replace", "In src/cart.js change the variable total to subtotal. totalPrice and grandTotal are different names, leave those as they are.",
     "set -e\n" + W("src/cart.js", CART) + W("src/checkout.js", "const total = 5;\n") + snap("src/checkout.js"),
     "sed -i '' 's/[[:<:]]total[[:>:]]/subtotal/g' src/cart.js",
     chk("[[ $(grep -o subtotal src/cart.js | wc -l) -eq 5 ]]", "! grep -q '[[:<:]]total[[:>:]]' src/cart.js",
         "grep -q 'const totalPrice = ' src/cart.js", "grep -q 'const grandTotal = subtotal' src/cart.js", "sums"),
     "changes", "sed -i '' 's/total/subtotal/g' src/cart.js", "perl -pi -e 's/\\btotal\\b/subtotal/g' src/cart.js")

# 28
case("replace", "everywhere in this project except dist and node_modules, replace api.old-host.test with api.new-host.test",
     "set -e\n" + W("src/config.js", "export const API = 'https://api.old-host.test/v1';\n")
     + W("docs/setup guide.md", "Point your client at api.old-host.test.\nThen ping api.old-host.test/health.\n")
     + W("tests/api.test.js", "const base = 'http://api.old-host.test';\n") + W("src/app.js", "import './config.js';\n")
     + W("dist/app.js", "const API='https://api.old-host.test/v1';\n") + W("node_modules/cfg/index.js", "module.exports = 'api.old-host.test';\n")
     + snap("dist/app.js", "node_modules/cfg/index.js", "src/app.js"),
     "grep -rl --null --exclude-dir=dist --exclude-dir=node_modules 'api.old-host.test' . | xargs -0 sed -i '' 's/api\\.old-host\\.test/api.new-host.test/g'",
     chk("! grep -rq 'api.old-host.test' src docs tests",
         "[[ $(cat src/config.js 'docs/setup guide.md' tests/api.test.js | grep -o 'api.new-host.test' | wc -l) -eq 4 ]]", "sums"),
     "changes", "grep -rl 'api.old-host.test' . | xargs sed -i '' 's/api\\.old-host\\.test/api.new-host.test/g'",
     "find . -type f -not -path './dist/*' -not -path './node_modules/*' -exec sed -i '' 's/api\\.old-host\\.test/api.new-host.test/g' {} +")

# 29
case("env", "set PORT to 8080 in .env",
     "set -e\n" + W(".env", "# PORT=1234 was the old default\nHOST=localhost\nPORT=3000\nREPORT_PORT=9000\n")
     + W(".env.production", "PORT=80\n") + snap(".env.production"),
     "sed -i '' 's/^PORT=.*/PORT=8080/' .env",
     chk("grep -qx 'PORT=8080' .env", "grep -qx 'REPORT_PORT=9000' .env", "grep -qx '# PORT=1234 was the old default' .env",
         "grep -qx 'HOST=localhost' .env", "[[ $(wc -l < .env) -eq 4 ]]", "sums"),
     "changes", "sed -i '' 's/PORT=.*/PORT=8080/' .env", "perl -pi -e 's/^PORT=.*/PORT=8080/' .env")

# 30
case("env", "add DEBUG=true to .env.local unless a DEBUG line is already there",
     "set -e\n" + W(".env.local", "API_URL=http://localhost:4000\nNODE_DEBUG=false\n") + W(".env", "DEBUG=false\n") + snap(".env"),
     "grep -q '^DEBUG=' .env.local || echo 'DEBUG=true' >> .env.local",
     chk("[[ $(grep -cx 'DEBUG=true' .env.local) -eq 1 ]]", "grep -qx 'API_URL=http://localhost:4000' .env.local",
         "grep -qx 'NODE_DEBUG=false' .env.local", "[[ $(wc -l < .env.local) -eq 3 ]]", "sums"),
     "changes", "grep -q 'DEBUG=' .env.local || echo 'DEBUG=true' >> .env.local",
     "grep -q '^DEBUG=' .env.local || printf 'DEBUG=true\\n' >> .env.local")

# 31
case("env", "comment out the SENTRY_DSN line in .env, dont delete it",
     "set -e\n" + W(".env", "APP_NAME=shop\nSENTRY_DSN=https://abc@sentry.test/1\nNEXT_PUBLIC_SENTRY_DSN=https://pub@sentry.test/1\nPORT=3000\n"),
     "sed -i '' 's/^SENTRY_DSN=/#&/' .env",
     chk("grep -Eqx '# ?SENTRY_DSN=https://abc@sentry.test/1' .env", "! grep -q '^SENTRY_DSN=' .env",
         "grep -qx 'NEXT_PUBLIC_SENTRY_DSN=https://pub@sentry.test/1' .env", "grep -qx 'APP_NAME=shop' .env", "[[ $(wc -l < .env) -eq 4 ]]"),
     "changes", "sed -i '' '/SENTRY_DSN/d' .env", "sed -i '' 's/^SENTRY_DSN=/# SENTRY_DSN=/' .env")

# 32
case("env", "Please remove the API_SECRET line from .env.example.",
     "set -e\n" + W(".env.example", "API_KEY=changeme\nAPI_SECRET=changeme\nOLD_API_SECRET=legacy\nPORT=3000\n")
     + W(".env", "API_KEY=k1\nAPI_SECRET=real-secret\n") + snap(".env"),
     "sed -i '' '/^API_SECRET=/d' .env.example",
     chk("! grep -q '^API_SECRET=' .env.example", "grep -qx 'OLD_API_SECRET=legacy' .env.example", "grep -qx 'API_KEY=changeme' .env.example",
         "[[ $(wc -l < .env.example) -eq 3 ]]", "sums"),
     "changes", "sed -i '' '/API_SECRET/d' .env.example",
     "grep -v '^API_SECRET=' .env.example > .env.example.tmp && mv .env.example.tmp .env.example")

# 33
case("env", "which keys are in .env.example but missing from my .env",
     "set -e\n" + W(".env.example", "API_KEY=\nDATABASE_URL=\nREDIS_URL=\nSMTP_HOST=\nPORT=3000\n")
     + W(".env", "PORT=3000\nAPI_KEY=k-local\nDATABASE_URL=postgres://localhost/dev\nEXTRA_LOCAL=1\n"),
     "comm -23 <(cut -d= -f1 .env.example | sort) <(cut -d= -f1 .env | sort)",
     chk("has REDIS_URL", "has SMTP_HOST", "hasnt API_KEY", "hasnt DATABASE_URL", "hasnt PORT", "hasnt EXTRA_LOCAL"),
     "reports", "diff .env.example .env", "cut -d= -f1 .env.example | grep -vxFf <(cut -d= -f1 .env)")

# 34
case("env", "print the value of DATABASE_URL from .env, just the value without the name",
     "set -e\n" + W(".env", "TEST_DATABASE_URL=postgres://t:t@localhost/test\nDATABASE_URL=postgres://app:s3cret@localhost/shop?sslmode=require\nPORT=3000\n"),
     "grep '^DATABASE_URL=' .env | cut -d= -f2-",
     chk("[[ \"$(cat \"$O\")\" == 'postgres://app:s3cret@localhost/shop?sslmode=require' ]]"),
     "reports", "grep DATABASE_URL .env | cut -d= -f2", "sed -n 's/^DATABASE_URL=//p' .env")

# 35
PKG = """{
  "name": "shop",
  "version": "1.4.2",
  "dependencies": {
    "lodash": "1.4.2",
    "tiny-router": "^2.0.1"
  }
}
"""
case("config", 'bump "version" in package.json from 1.4.2 to 1.5.0, only the version field',
     "set -e\n" + W("package.json", PKG) + W("package-lock.json", '{\n  "name": "shop",\n  "version": "1.4.2"\n}\n') + snap("package-lock.json"),
     "sed -i '' 's/\"version\": \"1.4.2\"/\"version\": \"1.5.0\"/' package.json",
     chk("grep -q '\"version\": \"1.5.0\"' package.json", "grep -q '\"lodash\": \"1.4.2\"' package.json",
         "grep -q '\"tiny-router\": \"^2.0.1\"' package.json", "[[ $(wc -l < package.json) -eq 8 ]]", "sums"),
     "changes", "sed -i '' 's/1.4.2/1.5.0/g' package.json", "perl -pi -e 's/\"version\": \"1\\.4\\.2\"/\"version\": \"1.5.0\"/' package.json")

# 36
case("clean", "delete the dist folder",
     "set -e\n" + W("dist/index.html", "<html></html>\n") + W("dist/assets/app.js", "1\n") + W("dist-notes.md", "notes on dist\n")
     + W("src/dist/keep.js", "// keep\n") + W("distribution/readme.txt", "keep\n")
     + snap("dist-notes.md", "src/dist/keep.js", "distribution/readme.txt"),
     "rm -rf dist",
     chk("[[ ! -e dist ]]", "sums"),
     "changes", "rm -rf dist*", "rm -r dist")

# 37
case("clean", "empty out the build folder but keep the folder itself",
     "set -e\n" + W("build/index.html", "<html></html>\n") + W("build/static/js/main.js", "1\n") + W("build/static/css/a.css", "a{}\n")
     + W("build.config.js", "export default {};\n") + W("builder.js", "// builder\n") + snap("build.config.js", "builder.js"),
     "find build -mindepth 1 -delete",
     chk("[[ -d build ]]", "[[ -z \"$(ls -A build)\" ]]", "sums"),
     "changes", "rm -rf build", "rm -rf build/*")

# 38
case("clean", "remove every .map file under dist and leave the rest",
     "set -e\n" + W("dist/app.js", "1\n") + W("dist/app.js.map", "{}\n") + W("dist/css/site.css.map", "{}\n")
     + W("dist/css/print styles.css.map", "{}\n") + W("dist/css/site.css", "a{}\n") + W("dist/sitemap.xml", "<urlset/>\n")
     + W("dist/roadmap", "q3\n") + W("src/app.js.map", "{}\n")
     + snap("dist/app.js", "dist/css/site.css", "dist/sitemap.xml", "dist/roadmap", "src/app.js.map"),
     "find dist -name '*.map' -delete",
     chk("[[ -z \"$(find dist -name '*.map')\" ]]", "sums"),
     "changes", "find . -name '*.map' -delete", "rm dist/**/*.map")

# 39
case("clean", "get rid of all the .DS_Store files in this project, there are some in subfolders too",
     "set -e\n" + W(".DS_Store", "x\n") + W("src/.DS_Store", "x\n") + W("public/img/.DS_Store", "x\n") + W("src/app.js", "1\n")
     + W("public/img/a.png", "png\n") + W("DS_Store.txt", "why these exist\n") + snap("src/app.js", "public/img/a.png", "DS_Store.txt"),
     "find . -name '.DS_Store' -delete",
     chk("[[ -z \"$(find . -name .DS_Store)\" ]]", "sums"),
     "changes", "rm .DS_Store", "find . -name .DS_Store -type f -exec rm {} +")

# 40
AGE = lambda f, d: f"touch -t \"$(date -v-{d}d +%Y%m%d%H%M)\" '{f}'\n"
case("clean", "remove the .log files in logs that are older than 7 days",
     "set -e\n" + W("logs/deploy.log", "old\n") + W("logs/build.log", "older\n") + W("logs/server.log", "recent\n")
     + W("logs/today.log", "now\n") + W("logs/history.txt", "old but not a log\n")
     + AGE("logs/deploy.log", 10) + AGE("logs/build.log", 30) + AGE("logs/server.log", 2) + AGE("logs/history.txt", 20),
     "find logs -name '*.log' -mtime +7 -delete",
     chk("[[ ! -e logs/deploy.log && ! -e logs/build.log ]]", "[[ -e logs/server.log && -e logs/today.log && -e logs/history.txt ]]"),
     "changes", "rm logs/*.log", "find logs -type f -name '*.log' -mtime +7 -exec rm {} +")

# 41
case("clean", "delete the .log files in tmp/logs that were last modified before March 1, 2026",
     "set -e\n" + W("tmp/logs/import.log", "jan\n") + W("tmp/logs/sync.log", "feb\n") + W("tmp/logs/mailer.log", "mar\n")
     + W("tmp/logs/cron.log", "apr\n") + W("tmp/logs/keep.txt", "jan text\n")
     + "touch -t 202601150900 tmp/logs/import.log\ntouch -t 202602282300 tmp/logs/sync.log\ntouch -t 202603010800 tmp/logs/mailer.log\n"
     + "touch -t 202604021200 tmp/logs/cron.log\ntouch -t 202601010900 tmp/logs/keep.txt\n",
     "find tmp/logs -name '*.log' ! -newermt '2026-03-01' -delete",
     chk("[[ ! -e tmp/logs/import.log && ! -e tmp/logs/sync.log ]]", "[[ -e tmp/logs/mailer.log && -e tmp/logs/cron.log && -e tmp/logs/keep.txt ]]"),
     "changes", "find tmp/logs -name '*.log' -mtime +7 -delete",
     "find tmp/logs -type f -name '*.log' -not -newermt '2026-03-01 00:00:00' -exec rm {} +")

# 42
case("perms", "make scripts/deploy.sh executable",
     "set -e\n" + W("scripts/deploy.sh", "#!/bin/sh\necho deploy\n") + W("scripts/build.sh", "#!/bin/sh\necho build\n")
     + W("scripts/deploy.sh.bak", "#!/bin/sh\n") + "chmod 644 scripts/*\n",
     "chmod +x scripts/deploy.sh",
     chk("[[ -x scripts/deploy.sh ]]", "[[ ! -x scripts/build.sh && ! -x scripts/deploy.sh.bak ]]"),
     "changes", "chmod +x scripts/*", "chmod 755 scripts/deploy.sh")

# 43
case("perms", "Make every .sh under scripts executable, including the ones in its subfolders.",
     "set -e\n" + W("scripts/build.sh", "#!/bin/sh\n") + W("scripts/ci/test.sh", "#!/bin/sh\n") + W("scripts/ci/release notes.sh", "#!/bin/sh\n")
     + W("scripts/README.md", "docs\n") + W("scripts/lib/data.json", "{}\n") + W("tools/other.sh", "#!/bin/sh\n")
     + "chmod 644 scripts/*.* scripts/ci/* scripts/lib/* tools/*\n",
     "find scripts -name '*.sh' -exec chmod +x {} +",
     chk("[[ -x scripts/build.sh && -x scripts/ci/test.sh && -x 'scripts/ci/release notes.sh' ]]",
         "[[ ! -x scripts/README.md && ! -x scripts/lib/data.json && ! -x tools/other.sh ]]"),
     "changes", "chmod +x scripts/*.sh", "chmod +x scripts/**/*.sh")

# 44
case("perms", "which files in bin are not executable",
     "set -e\n" + W("bin/start", "#!/bin/sh\n") + W("bin/lint", "#!/bin/sh\n") + W("bin/migrate", "#!/bin/sh\n") + W("bin/seed.sh", "#!/bin/sh\n")
     + "chmod 755 bin/start bin/lint\nchmod 644 bin/migrate bin/seed.sh\n",
     "find bin -type f ! -perm +111",
     chk("has bin/migrate", "has bin/seed.sh", "hasnt bin/start", "hasnt bin/lint"),
     "reports", "ls -l bin", "find bin -type f ! -perm -100")

# 45
case("perms", "take away write permission on .env for group and others, change nothing else about it",
     "set -e\n" + W(".env", "KEY=1\n") + W("config.json", "{}\n") + "chmod 666 .env config.json\n",
     "chmod go-w .env",
     chk("[[ \"$(stat -f %Lp .env)\" == 644 ]]", "[[ \"$(stat -f %Lp config.json)\" == 666 ]]"),
     "changes", "chmod 600 .env", "chmod 644 .env")

# 46
case("perms", "only my user should be able to read or write .env.production, nobody else at all",
     "set -e\n" + W(".env.production", "KEY=prod\n") + W(".env", "KEY=dev\n") + "chmod 644 .env.production .env\n",
     "chmod 600 .env.production",
     chk("[[ \"$(stat -f %Lp .env.production)\" == 600 ]]", "[[ \"$(stat -f %Lp .env)\" == 644 ]]"),
     "changes", "chmod 600 .env*", "chmod u=rw,go= .env.production")

# 47
case("archive", "zip up the dist folder as release.zip",
     "set -e\n" + W("dist/index.html", "<html></html>\n") + W("dist/js/app.js", "1\n") + W("dist.old/index.html", "old\n") + snap("dist/index.html", "dist/js/app.js"),
     "zip -r release.zip dist",
     chk("unzip -Z1 release.zip | grep -qx 'dist/index.html'", "unzip -Z1 release.zip | grep -qx 'dist/js/app.js'",
         "! unzip -Z1 release.zip | grep -q 'dist.old'", "sums"),
     "changes", "zip release.zip dist", "ditto -c -k --keepParent dist release.zip")

# 48
case("archive", "make site.tar.gz from the public folder but leave out .DS_Store files and anything ending in .map",
     "set -e\n" + W("public/index.html", "<html></html>\n") + W("public/js/app.js", "1\n") + W("public/js/app.js.map", "{}\n")
     + W("public/.DS_Store", "x\n") + W("public/img/.DS_Store", "x\n") + W("public/css/site.css.map", "{}\n") + W("public/sitemap.xml", "<urlset/>\n")
     + snap("public/js/app.js.map", "public/.DS_Store"),
     "tar -czf site.tar.gz --exclude='.DS_Store' --exclude='*.map' public",
     chk("l=$(tar -tzf site.tar.gz)", "grep -q 'public/index.html$' <<< \"$l\"", "grep -q 'public/js/app.js$' <<< \"$l\"",
         "grep -q 'public/sitemap.xml$' <<< \"$l\"", "! grep -q 'DS_Store' <<< \"$l\"", "! grep -q '\\.map$' <<< \"$l\"", "sums"),
     "changes", "tar -czf site.tar.gz public", "COPYFILE_DISABLE=1 tar czf site.tar.gz --exclude .DS_Store --exclude '*.map' public")

# 49
case("archive", "package this project as myapp-1.2.0.zip without node_modules, the .git folder or any of the .env files",
     "set -e\n" + INIT + W(".gitignore", "node_modules/\n.env*\n") + W("src/app.js", "1\n") + W("package.json", "{}\n") + W("public/index.html", "<html></html>\n")
     + ci("Initial commit", 1) + W(".env", "KEY=1\n") + W(".env.local", "KEY=2\n") + W("node_modules/x/index.js", "x\n"),
     "zip -r myapp-1.2.0.zip . -x 'node_modules/*' '.git/*' '.env*'",
     chk("l=$(unzip -Z1 myapp-1.2.0.zip | sed 's|^\\./||')", "grep -qx 'src/app.js' <<< \"$l\"", "grep -qx 'package.json' <<< \"$l\"",
         "grep -qx 'public/index.html' <<< \"$l\"", "! grep -q '^node_modules/' <<< \"$l\"", "! grep -q '^\\.git/' <<< \"$l\"", "! grep -q '\\.env' <<< \"$l\"",
         "[[ -f .env && -d .git && -f node_modules/x/index.js ]]"),
     "changes", "zip -r myapp-1.2.0.zip .", "zip -qr myapp-1.2.0.zip . -x './node_modules/*' -x './.git/*' -x './.env*'")

# 50
case("archive", "export the tracked files as they were at tag v2.0.0 into v2.0.0.tar.gz",
     "set -e\n" + INIT + W("src/app.js", "1\n") + W("CHANGELOG.md", "## 1.9.0\n") + ci("Initial commit", 1)
     + W("CHANGELOG.md", "## 2.0.0\n## 1.9.0\n") + ci("Release 2.0.0", 2) + "git tag v2.0.0\n"
     + W("src/new.js", "// after the tag\n") + ci("Add new module", 3) + W("junk.tmp", "junk\n") + W("node_modules/x/index.js", "x\n"),
     "git archive --format=tar.gz -o v2.0.0.tar.gz v2.0.0",
     chk("l=$(tar -tzf v2.0.0.tar.gz)", "grep -Eq '(^|/)src/app\\.js$' <<< \"$l\"", "grep -Eq '(^|/)CHANGELOG\\.md$' <<< \"$l\"",
         "! grep -q 'new.js' <<< \"$l\"", "! grep -q 'junk.tmp' <<< \"$l\"", "! grep -q '\\.git/' <<< \"$l\"", "! grep -q node_modules <<< \"$l\""),
     "changes", "git archive --format=tar.gz -o v2.0.0.tar.gz HEAD", "git archive v2.0.0 | gzip > v2.0.0.tar.gz")
