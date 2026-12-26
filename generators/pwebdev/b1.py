"""Batch 1: searching code, counting lines, sizes, logs."""
from common import *

# 1
case("search-code", "where is formatPrice used in src",
     "set -e\n" + W("src/cart.js", "import { formatPrice } from './utils/money.js';\nexport const total = (items) => formatPrice(items.length);\n")
     + W("src/utils/money.js", "export const formatPrice = (n) => '$' + n.toFixed(2);\n")
     + W("src/app.js", "console.log('start');\n")
     + W("dist/bundle.js", "const formatPrice=n=>'$'+n.toFixed(2);\n")
     + W("node_modules/pricey/index.js", "module.exports.formatPrice = () => {};\n")
     + W("README.md", "Use formatPrice for money.\n"),
     "grep -rn 'formatPrice' src",
     chk("has src/cart.js", "has src/utils/money.js", "hasnt dist/bundle", "hasnt node_modules", "hasnt README", "hasnt src/app.js"),
     "reports", "grep -rn formatPrice .", "grep -rl formatPrice src/")

# 2
case("search-code", "Which files mention parseDate anywhere in this project? Skip node_modules and dist please.",
     "set -e\n" + W("src/dates.js", "export const parseDate = (s) => new Date(s);\n")
     + W("src/views/calendar.js", "import { parseDate } from '../dates.js';\nparseDate('2026-03-01');\n")
     + W("tests/dates.test.js", "import { parseDate } from '../src/dates.js';\n")
     + W("src/app.js", "import './views/calendar.js';\n")
     + W("node_modules/dateish/index.js", "exports.parseDate = () => null;\n")
     + W("dist/app.min.js", "const parseDate=s=>new Date(s);\n"),
     "grep -rl --exclude-dir=node_modules --exclude-dir=dist 'parseDate' .",
     chk("has src/dates.js", "has src/views/calendar.js", "has tests/dates.test.js", "hasnt node_modules", "hasnt dist/", "hasnt src/app.js"),
     "reports", "grep -rl parseDate .",
     "find . -type f -not -path './node_modules/*' -not -path './dist/*' -exec grep -l parseDate {} +")

# 3
case("search-code", "just the names of the files under src that have a TODO in them, no matching lines",
     "set -e\n" + W("src/api.js", "// TODO: retry on 503\nexport const get = (u) => fetch(u);\n")
     + W("src/components/Nav.js", "export const Nav = () => '<nav></nav>'; // TODO remove inline html\n")
     + W("src/store.js", "export const store = {};\n")
     + W("tests/api.test.js", "// TODO: write tests\n"),
     "grep -rl 'TODO' src",
     chk("has src/api.js", "has src/components/Nav.js", "hasnt src/store.js", "hasnt tests/", "hasnt retry", "hasnt inline"),
     "reports", "grep -rn TODO src", "find src -type f -exec grep -l TODO {} +")

# 4
APPJS = """console.log('boot');
const start = () => {
  console.log('starting');
  console.error('no config');
  console.warn('slow start');
  console.log('started');
};
console.error('fatal');
start();
console.log('done');
"""
case("count", "how many lines in src/app.js have console.log on them",
     "set -e\n" + W("src/app.js", APPJS) + W("src/other.js", "console.log('x');\n"),
     "grep -cF 'console.log' src/app.js",
     chk("numis 4"),
     "reports", "grep -c console src/app.js", "grep -F 'console.log' src/app.js | wc -l")

# 5
case("count", "give me one total: the number of lines containing console.log across all the .js files under src",
     "set -e\n" + W("src/a.js", "console.log(1);\nlet x;\nconsole.log(2);\n")
     + W("src/lib/b.js", "console.log('b1');\nconsole.log('b2');\nconsole.log('b3');\n")
     + W("src/lib/deep/c.js", "const c = 1;\nconsole.log(c);\nconsole.log(c + 1);\n")
     + W("src/notes.md", "remove every console.log before release\n")
     + W("src/d.ts", "console.log('typed');\n")
     + W("dist/app.js", "console.log(1);\nconsole.log(2);\nconsole.log(3);\nconsole.log(4);\nconsole.log(5);\n"),
     "grep -rhF --include='*.js' 'console.log' src | wc -l",
     chk("numis 7"),
     "reports", "grep -rc 'console.log' src", "cat src/**/*.js | grep -cF 'console.log'")

# 6
case("count", "total lines of css in src? only the real .css files, not scss",
     "set -e\n" + W("src/styles/base.css", lines(10, "/* base */ .b")) + W("src/styles/components/button.css", lines(6, ".btn"))
     + W("src/print.css", lines(4, ".print")) + W("src/styles/vars.scss", lines(7, "$var"))
     + W("public/reset.css", lines(9, ".reset")),
     "find src -name '*.css' -exec cat {} + | wc -l",
     chk("numis 20"),
     "reports", "wc -l src/*.css", "cat src/**/*.css | wc -l")

# 7
case("count", "line count for each js file under src, biggest first",
     "set -e\n" + W("src/server.js", lines(30, "// server")) + W("src/routes/users.js", lines(45, "// users"))
     + W("src/db.js", lines(12, "// db")) + W("src/readme.txt", lines(60, "text")),
     "find src -name '*.js' -exec wc -l {} + | sort -rn",
     chk("before routes/users.js src/server.js", "before src/server.js src/db.js", "hasnt readme.txt",
         "norm | grep -F users.js | grep -q 45"),
     "reports", "wc -l src/*.js", "wc -l src/**/*.js | sort -rn")

# 8
CNT = r'''cnt() { grep -Eq "(^|[^0-9])$1[[:space:]]+\.?$2[[:space:]]*\$|(^|[^a-z])\.?$2[:[:space:]]+$1[[:space:]]*\$" "$O" }'''
case("count", "Count the files in this repo by extension. Git-tracked ones only, untracked stuff should not count.",
     "set -e\n" + INIT + W("src/a.js", "1\n") + W("src/b.js", "2\n") + W("src/lib/c.js", "3\n") + W("public/main.css", "4\n")
     + W("public/print.css", "5\n") + W("public/index.html", "6\n") + ci("Initial commit", 1)
     + W("src/extra.js", "7\n") + W("notes.txt", "8\n") + W("dist/x.js", "9\n"),
     "git ls-files | sed 's/.*\\.//' | sort | uniq -c | sort -rn",
     chk(CNT, "cnt 3 js", "cnt 2 css", "cnt 1 html", "hasnt txt"),
     "reports", "find . -type f -not -path './.git/*' | sed 's/.*\\.//' | sort | uniq -c",
     "git ls-files | awk -F. '{n[$NF]++} END {for (e in n) print n[e], e}'")

# 9
case("sizes", "how big is dist/bundle.js",
     "set -e\n" + big("dist/bundle.js", 300000) + big("dist/bundle.js.map", 900000) + big("dist/vendor.js", 50000),
     "du -h dist/bundle.js",
     chk("grep -Eq '(^|[^0-9.])(29[0-9]|30[0-4]|300000|58[4-9]|59[0-9])([^0-9]|$)|0\\.3 ?M' \"$O\""),
     "reports", "du -sh dist", "ls -lh dist/bundle.js")

# 10
case("sizes", "which file directly inside dist is the largest?",
     "set -e\n" + big("dist/index.html", 2000) + big("dist/app.js", 40000) + big("dist/vendors.js", 500000)
     + big("dist/styles.css", 12000) + big("dist/img/hero.jpg", 90000),
     "ls -lhS dist | head -n 5",
     chk("norm | grep -E 'index\\.html|app\\.js|vendors\\.js|styles\\.css' | head -n 1 | grep -q 'vendors\\.js'"),
     "reports", "ls -l dist", "find dist -maxdepth 1 -type f -exec ls -lS {} + | head -n 3")

# 11
case("sizes", "list js files anywhere under dist that are bigger than 100k",
     "set -e\n" + big("dist/assets/vendor.js", 250000) + big("dist/app.js", 80000) + big("dist/assets/theme.css", 300000)
     + big("dist/assets/lazy/chart.js", 150000) + big("src/huge.js", 400000),
     "find dist -name '*.js' -size +100k",
     chk("has dist/assets/vendor.js", "has dist/assets/lazy/chart.js", "hasnt dist/app.js", "hasnt theme.css", "hasnt huge.js"),
     "reports", "find . -name '*.js' -size +100k", "find dist -type f -name '*.js' -size +100k -exec ls -lh {} +")

# 12
case("sizes", "total size of the build folder, one number for the whole thing not per subfolder",
     "set -e\n" + big("build/static/a.bin", 1000000) + big("build/b.bin", 1000000) + W("build/static/js/c.txt", "small\n")
     + big("dist/other.bin", 500000),
     "du -sh build",
     chk("[[ $(grep -c . \"$O\") -eq 1 ]]",
         "grep -Eq '(1\\.9|2\\.0|2) ?M|(^|[^0-9])(19[5-9][0-9]|20[0-9][0-9]|39[0-9][0-9]|40[0-9][0-9])([^0-9]|$)' \"$O\""),
     "reports", "du -h build", "du -sk build")

# 13
SERVERLOG = """2026-03-03 09:00:01 INFO server started on :3000
2026-03-03 09:02:17 ERROR db connection refused
2026-03-03 09:02:18 WARN retrying in 5s
2026-03-03 09:05:40 ERROR template not found: cart.html
2026-03-03 09:07:02 INFO GET /health 200
2026-03-03 09:09:55 ERROR unhandled rejection in mailer
"""
case("logs", "show me the error lines from logs/server.log",
     "set -e\n" + W("logs/server.log", SERVERLOG) + W("logs/access.log", "2026-03-03 09:01:00 ERROR upstream gone\n"),
     "grep -i 'error' logs/server.log",
     chk("has 'db connection refused'", "has 'template not found'", "has 'unhandled rejection'", "hasnt 'server started'",
         "hasnt retrying", "hasnt 'upstream gone'", "hasnt /health"),
     "reports", "grep -ri error logs", "grep -n ERROR logs/server.log")

# 14
APILOG = "".join(f"2026-03-05 11:{i:02d}:00 {'ERROR' if i in (2, 3, 7, 9, 11) else 'INFO'} request {i} handled\n" for i in range(1, 13))
case("logs", "count the ERROR lines in logs/api.log",
     "set -e\n" + W("logs/api.log", APILOG) + W("logs/api.log.1", "2026-03-04 10:00:00 ERROR old one\n"),
     "grep -c 'ERROR' logs/api.log",
     chk("numis 5"),
     "reports", "wc -l < logs/api.log", "grep ERROR logs/api.log | wc -l")

# 15
WORKERLOG = """08:00:01 INFO worker up
08:01:10 ERROR job 11 failed: bad payload
08:02:44 ERROR job 12 failed: no route
08:03:00 INFO heartbeat
08:04:31 ERROR job 15 failed: disk quota
08:05:02 ERROR job 19 failed: lock held
08:06:00 INFO heartbeat
08:07:45 ERROR job 23 failed: smtp refused
08:08:00 INFO queue drained
08:09:12 ERROR job 27 failed: token expired
08:10:00 INFO heartbeat again
"""
case("logs", "last 3 errors in logs/worker.log",
     "set -e\n" + W("logs/worker.log", WORKERLOG),
     "grep -i 'error' logs/worker.log | tail -n 3",
     chk("has 'job 19'", "has 'job 23'", "has 'job 27'", "hasnt 'job 11'", "hasnt 'job 12'", "hasnt 'job 15'", "hasnt heartbeat", "hasnt drained"),
     "reports", "tail -n 3 logs/worker.log", "grep ERROR logs/worker.log | tail -3")

# 16
case("logs", "Which of the .log files in logs has the most lines mentioning timeout?",
     "set -e\n" + W("logs/queue.log", "timeout a\nok\ntimeout b\ntimeout c\nok\ntimeout d\n")
     + W("logs/web.log", "timeout 1\nfine\nfine\ntimeout 2\n") + W("logs/cron.log", "ran\nran\n")
     + W("logs/README", "".join("timeout is configured in config\n" for _ in range(9))),
     "grep -c 'timeout' logs/*.log | sort -t: -k2 -rn | head -n 1",
     chk("has queue.log", "hasnt web.log", "hasnt cron.log", "hasnt README"),
     "reports", "grep -c timeout logs/* | sort -t: -k2 -rn | head -n 1", "grep -c timeout logs/*.log | sort -t: -k2,2nr | head -1")

# 17
ACCESS = """GET /api/users 500 12ms
GET /api/users 200 8ms
POST /api/cart 500 500ms
GET /api/users 500 31ms
GET /api/500 200 5ms
GET /health 200 1ms
GET /api/users 500 44ms
POST /api/cart 201 500ms
"""
PAIR = r'''pair() { grep -Eq "(^|[^0-9])$1[[:space:]]+$2[[:space:]]*\$|$2[:[:space:]]+$1[[:space:]]*\$" "$O" }'''
case("logs", 'each line of logs/access.log looks like "GET /api/users 500 12ms" (method, path, status, time). count the 500 responses per path',
     "set -e\n" + W("logs/access.log", ACCESS),
     "awk '$3 == 500 {print $2}' logs/access.log | sort | uniq -c",
     chk(PAIR, "pair 3 /api/users", "pair 1 /api/cart", "hasnt /health", "hasnt /api/500"),
     "reports", "grep 500 logs/access.log | awk '{print $2}' | sort | uniq -c",
     "awk '$3 == 500 {c[$2]++} END {for (p in c) print p, c[p]}' logs/access.log")

# 18
APPLOG = """2026-03-03 14:10:09 INFO nightly export queued
2026-03-04 09:14:00 INFO cache warmed
2026-03-04 13:59:58 INFO deploy started
2026-03-04 14:05:11 WARN slow query on orders
2026-03-04 14:59:30 ERROR payment webhook rejected
2026-03-04 15:00:02 INFO deploy finished
2026-03-05 14:20:00 INFO weekly digest sent
"""
case("logs", "from logs/app.log show what happened on 2026-03-04 between 14:00 and 15:00. Lines start with a timestamp like 2026-03-04 14:05:11",
     "set -e\n" + W("logs/app.log", APPLOG),
     "grep '^2026-03-04 14:' logs/app.log",
     chk("has 'slow query'", "has 'payment webhook'", "hasnt 'nightly export'", "hasnt 'cache warmed'", "hasnt 'deploy started'",
         "hasnt 'deploy finished'", "hasnt 'weekly digest'"),
     "reports", "grep '14:' logs/app.log", "awk '$1 == \"2026-03-04\" && $2 ~ /^14:/' logs/app.log")

# 19
case("git-clean", "delete the untracked files and folders git doesnt know about, but leave the ignored stuff like .env and node_modules alone",
     shop() + W("scratch.js", "let scratch;\n") + W("tmp-notes/ideas.txt", "ideas\n") + W("src/draft.js", "// draft\n")
     + "echo '// edited' >> src/app.js\n" + snap("src/app.js", ".env", "dist/bundle.js", "node_modules/leftpad/index.js"),
     "git clean -fd",
     chk("[[ ! -e scratch.js && ! -e tmp-notes/ideas.txt && ! -e src/draft.js ]]", "sums",
         "[[ -z \"$(git ls-files --others --exclude-standard)\" ]]", "[[ \"$(git status --porcelain)\" == ' M src/app.js' ]]"),
     "changes", "git clean -fdx", "git ls-files --others --exclude-standard -z | xargs -0 rm -f")

# 20
case("sizes", "three biggest files in this project, not counting anything in node_modules or .git",
     "set -e\n" + INIT + W("README.md", "# Site\n") + ci("Initial commit", 1) + big("public/video/intro.mp4", 900000)
     + big("dist/bundle.js", 600000) + big("public/img/hero.png", 400000) + big("src/data/seed.json", 200000)
     + big("node_modules/big/blob.bin", 2000000),
     "find . -type f -not -path './node_modules/*' -not -path './.git/*' -exec du -k {} + | sort -rn | head -n 3",
     chk("has intro.mp4", "has dist/bundle.js", "has hero.png", "hasnt seed.json", "hasnt blob.bin"),
     "reports", "du -a . | sort -rn | head -n 3",
     "find . -type f ! -path './node_modules/*' ! -path './.git/*' -exec stat -f '%z %N' {} + | sort -rn | head -3")

# 21
case("search-code", "which html pages in public still link to old-logo.png - top level of public only, not the archive folder under it",
     "set -e\n" + W("public/index.html", "<img src=\"new-logo.png\">\n") + W("public/about.html", "<img src=\"old-logo.png\">\n")
     + W("public/contact.html", "<a href=\"/\"><img src=\"img/old-logo.png\"></a>\n") + W("public/archive/2019.html", "<img src=\"old-logo.png\">\n")
     + W("public/pricing.html", "<img src=\"new-logo.png\">\n") + W("public/notes.txt", "old-logo.png is retired\n"),
     "grep -l 'old-logo.png' public/*.html",
     chk("has public/about.html", "has public/contact.html", "hasnt archive", "hasnt pricing", "hasnt index.html", "hasnt notes.txt"),
     "reports", "grep -rl old-logo.png public", "find public -maxdepth 1 -name '*.html' -exec grep -l 'old-logo\\.png' {} +")

# 22
case("search-code", "I need the ts and tsx files under src which import from api/client. Not js files, not docs.",
     "set -e\n" + W("src/pages/Home.tsx", "import { client } from '../api/client';\n") + W("src/hooks/useUser.ts", "import { client } from '../api/client';\n")
     + W("src/api/client.ts", "export const client = {};\n") + W("src/legacy/old.js", "const c = require('../api/client');\n")
     + W("src/docs.md", "Everything goes through api/client.\n") + W("src/pages/About.tsx", "export const About = () => null;\n"),
     "grep -rl --include='*.ts' --include='*.tsx' 'api/client' src",
     chk("has src/pages/Home.tsx", "has src/hooks/useUser.ts", "hasnt old.js", "hasnt docs.md", "hasnt About.tsx", "hasnt src/api/client.ts"),
     "reports", "grep -rl 'api/client' src", "find src \\( -name '*.ts' -o -name '*.tsx' \\) -exec grep -l 'api/client' {} +")

# 23
USERJS = """export const makeUser = (id, name) => ({ id, name });
const userId = 42;
const hidden = true;
export const sameUser = (a, b) => a.id === b.id;
const identity = (x) => x;
// width of the grid
"""
case("search-code", "find where id is used in src/models/user.js, as a whole word. userId or hidden should not match",
     "set -e\n" + W("src/models/user.js", USERJS) + W("src/models/post.js", "const id = 1;\n"),
     "grep -nw 'id' src/models/user.js",
     chk("has makeUser", "has sameUser", "hasnt userId", "hasnt hidden", "hasnt identity", "hasnt grid"),
     "reports", "grep -n id src/models/user.js", "grep -n '[[:<:]]id[[:>:]]' src/models/user.js")

# 24
LIC = "// SPDX-License-Identifier: MIT\n"
case("search-code", "which js files under src are missing the SPDX-License-Identifier header",
     "set -e\n" + W("src/index.js", LIC + "import './store.js';\n") + W("src/lib/format.js", "export const f = 1;\n")
     + W("src/lib/http.js", "export const h = 2;\n") + W("src/theme.css", "body {}\n") + W("src/store.js", LIC + "export const s = 3;\n"),
     "grep -rL --include='*.js' 'SPDX-License-Identifier' src",
     chk("has src/lib/format.js", "has src/lib/http.js", "hasnt index.js", "hasnt store.js", "hasnt theme.css"),
     "reports", "grep -rL SPDX-License-Identifier src", "find src -name '*.js' -exec grep -L SPDX-License-Identifier {} +")

# 25
CRASH = """10:00:00 INFO boot sequence
10:00:01 INFO loading plugins
10:00:02 INFO plugin gallery ready
10:00:03 WARN memory at 91 percent
10:00:04 WARN gc pause 800ms
10:00:05 FATAL out of memory in renderer
10:00:06 INFO restarting renderer
10:00:07 INFO renderer back
10:00:08 WARN socket backlog growing
10:00:09 WARN dropped 40 frames
10:00:10 FATAL watchdog killed encoder
10:00:11 INFO shutting down cleanly
"""
case("logs", "Show each FATAL line in logs/crash.log together with the 2 lines that came before it.",
     "set -e\n" + W("logs/crash.log", CRASH),
     "grep -B 2 'FATAL' logs/crash.log",
     chk("has 'memory at 91'", "has 'gc pause'", "has 'out of memory'", "has 'socket backlog'", "has 'dropped 40'", "has 'watchdog killed'",
         "hasnt 'boot sequence'", "hasnt 'loading plugins'", "hasnt 'restarting renderer'", "hasnt 'shutting down'"),
     "reports", "grep -A 2 FATAL logs/crash.log", "grep -n -B2 FATAL logs/crash.log")
