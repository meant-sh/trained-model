"""Cases for yq, miller and node."""
from lib import *

# ------------------------------------------------------------------ yq
compose = """services:
  web:
    image: nginx:1.27-alpine
    ports:
      - "8080:80"
  worker:
    image: acme/worker:4.2.0
  db:
    image: postgres:16.4
"""
override = """services:
  web:
    image: nginx:dev
"""
case("yq", "whats the image of the web service in docker-compose.yml",
     wfile("docker-compose.yml", compose) + wfile("docker-compose.override.yml", override),
     "yq '.services.web.image' docker-compose.yml",
     chk(OUTQ, '[[ "$out" == "nginx:1.27-alpine" ]]'),
     "reports", False, "easy")

api = """# owner: platform team
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
spec:
  replicas: 2 # scaled down for the holidays
  strategy:
    rollingUpdate:
      maxSurge: 2
  template:
    spec:
      containers:
        - name: api
          image: acme/api:7.3.1
"""
worker = """apiVersion: apps/v1
kind: Deployment
metadata:
  name: worker
spec:
  replicas: 2
"""
case("yq", "set spec.replicas to 5 in deploy/api.yaml, and don't lose the comments in it",
     wfile("deploy/api.yaml", api) + wfile("deploy/worker.yaml", worker) + wfile("deploy/api.yaml.orig", api),
     "yq -i '.spec.replicas = 5' deploy/api.yaml",
     chk('[[ "$(yq \'.spec.replicas\' deploy/api.yaml)" == 5 ]]',
         "grep -q 'scaled down for the holidays' deploy/api.yaml",
         "grep -q '^# owner: platform team' deploy/api.yaml",
         '[[ "$(yq \'.spec.strategy.rollingUpdate.maxSurge\' deploy/api.yaml)" == 2 ]]',
         '[[ "$(yq \'.spec.template.spec.containers[0].image\' deploy/api.yaml)" == "acme/api:7.3.1" ]]',
         '[[ "$(yq \'.metadata.name\' deploy/api.yaml)" == api ]]',
         same("deploy/worker.yaml", worker), same("deploy/api.yaml.orig", api)),
     "changes", False, "medium", "yq-inplace")

values = """# chart defaults
replicaCount: 1
image:
  repository: acme/billing
  tag: 1.8.2
resources:
  limits:
    cpu: 500m
"""
case("yq", "Show me what charts/values.yaml would look like with replicaCount set to 3. Use yq, only print it, the file itself must stay as it is.",
     wfile("charts/values.yaml", values) + wfile("charts/values.staging.yaml", values.replace("1.8.2", "1.9.0-rc1")),
     "yq '.replicaCount = 3' charts/values.yaml",
     chk('[[ "$(yq \'.replicaCount\' "$MEANT_STDOUT")" == 3 ]]',
         '[[ "$(yq \'.image.tag\' "$MEANT_STDOUT")" == "1.8.2" ]]',
         '[[ "$(yq \'.resources.limits.cpu\' "$MEANT_STDOUT")" == 500m ]]',
         same("charts/values.yaml", values),
         same("charts/values.staging.yaml", values.replace("1.8.2", "1.9.0-rc1"))),
     "reports", True, "medium", "yq-inplace")

ci = """name: CI
on:
  push:
    branches:
      - main
jobs:
  test:
    runs-on: macos-15
    steps:
      - uses: actions/checkout@v4
      - run: make lint
      - run: make test
"""
case("yq", "convert .github/workflows/ci.yml to json and save it as ci.json in this folder",
     wfile(".github/workflows/ci.yml", ci) + wfile(".github/workflows/release.yml", ci.replace("CI", "Release")) + wfile("ci.json.md", "notes about the ci export\n"),
     "yq -o=json '.' .github/workflows/ci.yml > ci.json",
     chk("jq -e '.name == \"CI\" and (.jobs.test.steps | length) == 3 and .jobs.test.steps[2].run == \"make test\" and .jobs.test[\"runs-on\"] == \"macos-15\"' ci.json >/dev/null",
         "jq -e '(.on.push.branches // .[\"true\"].push.branches) == [\"main\"]' ci.json >/dev/null",
         same(".github/workflows/ci.yml", ci), same("ci.json.md", "notes about the ci export\n")),
     "changes", False, "easy")

settings = """{"editor": {"tabSize": 2, "rulers": [80, 120]}, "files": {"exclude": ["dist", "node_modules"]}, "telemetry": false}
"""
oldyml = "editor:\n  tabSize: 8\n"
case("yq", "yq: turn settings.json into block-style YAML and write it to settings.yaml",
     wfile("settings.json", settings) + wfile("settings.yml", oldyml),
     "yq -P -oy '.' settings.json > settings.yaml",
     chk("[[ -s settings.yaml ]]",
         '[[ "$(yq -o=json \'.\' settings.yaml | jq -S -c .)" == "$(jq -S -c . settings.json)" ]]',
         "grep -q '^editor:' settings.yaml",
         "grep -Eq '^ +tabSize: 2' settings.yaml",
         same("settings.json", settings), same("settings.yml", oldyml)),
     "changes", True, "medium")

base = """db:
  host: localhost
  port: 5432
  pool: 10
log:
  level: debug
features:
  beta: false
"""
prod = """db:
  host: prod-db.internal
log:
  level: warn
"""
dev = """db:
  host: dev-db.internal
  pool: 2
"""
case("yq", "Could you merge base.yaml and override.prod.yaml into merged.yaml with yq? The prod values should win, and nested keys that prod does not mention have to stay as they are in base.",
     wfile("base.yaml", base) + wfile("override.prod.yaml", prod) + wfile("override.dev.yaml", dev),
     "yq eval-all '. as $item ireduce ({}; . * $item)' base.yaml override.prod.yaml > merged.yaml",
     chk('[[ "$(yq \'.db.host\' merged.yaml)" == prod-db.internal ]]',
         '[[ "$(yq \'.db.pool\' merged.yaml)" == 10 ]]',
         '[[ "$(yq \'.db.port\' merged.yaml)" == 5432 ]]',
         '[[ "$(yq \'.log.level\' merged.yaml)" == warn ]]',
         '[[ "$(yq \'.features.beta\' merged.yaml)" == false ]]',
         '[[ "$(yq \'. | length\' merged.yaml)" == 3 ]]',
         same("base.yaml", base), same("override.prod.yaml", prod), same("override.dev.yaml", dev)),
     "changes", True, "hard")

app = """name: storefront
debug: true
port: 3000
"""
jobs = """name: nightly jobs
debug: false
logging:
  debug: true
  sink: stderr
"""
old = """name: storefront-v1
debug: true
"""
readme = "debug: set to true while testing, remove before release\n"
case("yq", "remove the top level debug key from each .yaml file directly inside conf/. leave conf/archive alone",
     wfile("conf/app.yaml", app) + wfile("conf/jobs.yaml", jobs) + wfile("conf/archive/old.yaml", old) + wfile("conf/readme.txt", readme),
     "for f in conf/*.yaml; do yq -i 'del(.debug)' \"$f\"; done",
     chk('[[ "$(yq \'has("debug")\' conf/app.yaml)" == false ]]',
         '[[ "$(yq \'has("debug")\' conf/jobs.yaml)" == false ]]',
         '[[ "$(yq \'.logging.debug\' conf/jobs.yaml)" == true ]]',
         '[[ "$(yq \'.logging.sink\' conf/jobs.yaml)" == stderr ]]',
         '[[ "$(yq \'.port\' conf/app.yaml)" == 3000 ]]',
         '[[ "$(yq \'.name\' conf/jobs.yaml)" == "nightly jobs" ]]',
         same("conf/archive/old.yaml", old), same("conf/readme.txt", readme)),
     "changes", False, "medium")

# ------------------------------------------------------------------ miller
orders = """order_id,customer,total
A1,Bauer,87
A2,"Lopez, Ana",1000.25
A3,Nwosu,9.5
A4,Tran,120
A5,Ibrahim,87.5
"""
orders_old = "order_id,customer,total\nZ9,Old,1\n"
case("miller", "sort orders.csv by the total column, biggest first (as numbers, not as text) and save that to orders_sorted.csv",
     wfile("orders.csv", orders) + wfile("orders_sorted_2025.csv", orders_old),
     "mlr --csv sort -nr total orders.csv > orders_sorted.csv",
     chk('[[ "$(head -n 1 orders_sorted.csv | tr -d \'\\r\')" == "order_id,customer,total" ]]',
         '[[ "$(tail -n +2 orders_sorted.csv | cut -d, -f1 | tr \'\\n\' \' \')" == "A2 A4 A5 A1 A3 " ]]',
         "grep -q 'Lopez, Ana' orders_sorted.csv",
         same("orders.csv", orders), same("orders_sorted_2025.csv", orders_old)),
     "changes", False, "easy")

latency = """host,region,latency_ms
h1,eu,120
h2,eu,80
h3,us,50
h4,ap,200
h5,eu,100
h6,us,70
h7,ap,250
h8,ap,300
h9,ap,250
"""
case("miller", "mean and max of latency_ms for each region in latency.csv",
     wfile("latency.csv", latency) + wfile("latency_old.csv", latency.replace("120", "999")),
     "mlr --icsv --opprint stats1 -a mean,max -f latency_ms -g region latency.csv",
     chk(near("eu", "100"), near("eu", "120"), near("us", "60"), near("us", "70"),
         near("ap", "250"), near("ap", "300"), lacks("999")),
     "reports", False, "medium")

tickets = """id,status,priority,title
T-1,open,1,Login page typo
T-2,closed,5,Crash on export
T-3,open,3,"Slow search, again"
T-4,reopened,4,Broken avatar
T-5,open,2,Footer link
T-8,open,10,Data loss on sync
T-9,open,4,Wrong totals
"""
case("miller", "rows of tickets.csv where status is open and priority is greater than 2, still as csv with the header line",
     wfile("tickets.csv", tickets),
     "mlr --csv filter '$status == \"open\" && $priority > 2' tickets.csv",
     chk('[[ "$(head -n 1 "$MEANT_STDOUT" | tr -d \'\\r\')" == "id,status,priority,title" ]]',
         '[[ "$(tail -n +2 "$MEANT_STDOUT" | cut -d, -f1 | sort | tr \'\\n\' \' \')" == "T-3 T-8 T-9 " ]]',
         has("Slow search, again")),
     "reports", False, "medium", "mlr-filter")

issues = """key,state,votes,summary
X-1,closed,2,Dark mode flicker
X-2,open,1,Emoji picker
X-3,closed,12,Offline mode
X-4,closed,5,Keyboard shortcuts
X-5,closed,0,"Typos, many"
X-6,open,3,Font size
"""
case("miller", "Using mlr, give me the rows of issues.csv whose state is closed and that have fewer than 5 votes, as JSON",
     wfile("issues.csv", issues),
     "mlr --icsv --ojson filter '$state == \"closed\" && $votes < 5' issues.csv",
     chk("jq -e -s 'flatten | map(.key) | sort == [\"X-1\",\"X-5\"]' \"$MEANT_STDOUT\" >/dev/null",
         "jq -e -s 'flatten | map(select(.key == \"X-5\"))[0].summary == \"Typos, many\"' \"$MEANT_STDOUT\" >/dev/null"),
     "reports", True, "medium", "mlr-filter")

signups = """name,country,plan
"Kim, Lee",DE,pro
Anna,FR,free
Jonas,DE,free
"Silva, Rui",BR,pro
Marie,FR,pro
Uwe,DE,pro
Kenji,JP,free
Lena,DE,free
Caio,BR,free
Luc,FR,free
Ida,DE,pro
"""
case("miller", "how many signups per country are there in signups.csv? most common country first",
     wfile("signups.csv", signups),
     "mlr --icsv --opprint count-distinct -f country then sort -nr count signups.csv",
     chk("grep -E '(^|[^A-Za-z])DE([^A-Za-z]|$)' \"$MEANT_STDOUT\" | grep -Eq '(^|[^0-9])5([^0-9]|$)'",
         "grep -E '(^|[^A-Za-z])FR([^A-Za-z]|$)' \"$MEANT_STDOUT\" | grep -Eq '(^|[^0-9])3([^0-9]|$)'",
         "grep -E '(^|[^A-Za-z])BR([^A-Za-z]|$)' \"$MEANT_STDOUT\" | grep -Eq '(^|[^0-9])2([^0-9]|$)'",
         "grep -E '(^|[^A-Za-z])JP([^A-Za-z]|$)' \"$MEANT_STDOUT\" | grep -Eq '(^|[^0-9])1([^0-9]|$)'",
         "perl -0777 -ne 'exit(!/\\bDE\\b.*\\bFR\\b.*\\bBR\\b.*\\bJP\\b/s)' \"$MEANT_STDOUT\""),
     "reports", False, "medium")

lines = """sku,qty,unit_price
A-100,3,2.50
B-220,10,0.99
C-305,1,120
"""
lines25 = "sku,qty,unit_price\nOLD-1,2,4\n"
case("miller", "add a column named total to lines.csv holding qty times unit_price, using miller, and change the file in place",
     wfile("lines.csv", lines) + wfile("lines_2025.csv", lines25),
     "mlr -I --csv put '$total = $qty * $unit_price' lines.csv",
     chk('[[ "$(head -n 1 lines.csv | tr -d \'\\r\')" == "sku,qty,unit_price,total" ]]',
         "awk -F, 'NR>1 { d = $2*$3 - $4; if ($4 == \"\" || d*d > 1e-6) bad = 1; n++ } END { exit !(n == 3 && !bad) }' lines.csv",
         "grep -q '^A-100,3,2.50,' lines.csv",
         same("lines_2025.csv", lines25)),
     "changes", True, "medium")

users = """id,name,email
7,Ada,ada@example.org
12,Grace,grace@example.org
31,Linus,linus@example.org
"""
uorders = """order_id,user_id,amount
O-1,12,40
O-2,7,15
O-3,12,99
O-4,31,7
O-5,99,300
"""
case("miller", "mlr join: attach the name from users.csv (its key column is id) to the rows of purchases.csv (key column user_id). Purchases without a matching user are dropped. Write joined.csv",
     wfile("users.csv", users) + wfile("purchases.csv", uorders),
     "mlr --csv join -j user_id -l id -r user_id -f users.csv purchases.csv > joined.csv",
     chk("[[ -s joined.csv ]]",
         '[[ "$(mlr --icsv --ojson cat joined.csv | jq -r \'.[] | "\\(.order_id):\\(.name):\\(.amount)"\' | sort | tr \'\\n\' \' \')" == "O-1:Grace:40 O-2:Ada:15 O-3:Grace:99 O-4:Linus:7 " ]]',
         same("users.csv", users), same("purchases.csv", uorders)),
     "changes", True, "hard")

# ------------------------------------------------------------------ node
pkg = """{
  "name": "invoice-kit",
  "version": "4.12.0-rc.1",
  "engines": { "node": ">=20" },
  "dependencies": { "left-pad": "1.3.0" }
}
"""
corepkg = '{\n  "name": "@invoice-kit/core",\n  "version": "0.3.7"\n}\n'
case("node", "node one-liner to print just the version from package.json",
     wfile("package.json", pkg) + wfile("packages/core/package.json", corepkg),
     "node -p \"require('./package.json').version\"",
     chk(OUTQ, '[[ "$out" == "4.12.0-rc.1" ]]'),
     "reports", True, "easy")

pkg2 = """{
  "name": "invoice-kit",
  "version": "0.9.3",
  "scripts": {
    "test": "node --test"
  }
}
"""
case("node", "Use npm to add a script called lint to package.json. It should run: eslint src --max-warnings 0",
     wfile("package.json", pkg2) + wfile("src/index.js", "module.exports = {};\n"),
     "npm pkg set scripts.lint='eslint src --max-warnings 0'",
     chk("jq -e '.scripts.lint == \"eslint src --max-warnings 0\" and .scripts.test == \"node --test\" and .name == \"invoice-kit\" and .version == \"0.9.3\" and (.scripts | length) == 2' package.json >/dev/null",
         same("src/index.js", "module.exports = {};\n")),
     "changes", True, "medium")

pkg3 = """{
  "name": "tide-tables",
  "version": "2.7.9",
  "license": "MIT"
}
"""
lock3 = """{
  "name": "tide-tables",
  "version": "2.7.9",
  "lockfileVersion": 3,
  "requires": true,
  "packages": {
    "": {
      "name": "tide-tables",
      "version": "2.7.9",
      "license": "MIT"
    }
  }
}
"""
case("node", "bump the minor version in package.json (it is 2.7.9 now) but dont make a git commit or a tag for it",
     wfile("package.json", pkg3) + wfile("package-lock.json", lock3) + wfile("index.js", "console.log('tide');\n") +
     "git init -q -b main\ngit config user.name Sam\ngit config user.email sam@example.com\ngit add -A\n"
     "GIT_AUTHOR_DATE='2026-12-01T10:00:00' GIT_COMMITTER_DATE='2026-12-01T10:00:00' git commit -q -m 'Release 2.7.9'\ngit tag v2.7.9\n",
     "npm version minor --no-git-tag-version",
     chk("jq -e '.version == \"2.8.0\" and .name == \"tide-tables\" and .license == \"MIT\"' package.json >/dev/null",
         '[[ "$(git rev-list --count HEAD)" == 1 ]]',
         '[[ "$(git tag | tr \'\\n\' \' \')" == "v2.7.9 " ]]',
         same("index.js", "console.log('tide');\n")),
     "changes", False, "hard")

pkg4 = """{
  "name": "harbor-site",
  "version": "1.0.0",
  "private": true,
  "scripts": {
    "build": "node scripts/build.js",
    "build:docs": "node scripts/docs.js",
    "clean": "rm -rf dist"
  }
}
"""
buildjs = """const fs = require('fs');
const pages = fs.readdirSync('src').filter((f) => f.endsWith('.html'));
fs.mkdirSync('dist', { recursive: true });
fs.writeFileSync('dist/site.txt', 'built harbor-site with ' + pages.length + ' pages\\n');
"""
docsjs = """const fs = require('fs');
fs.mkdirSync('dist', { recursive: true });
fs.writeFileSync('dist/docs.txt', 'docs\\n');
"""
case("node", "run this project's build script",
     wfile("package.json", pkg4) + wfile("scripts/build.js", buildjs) + wfile("scripts/docs.js", docsjs) +
     wfile("src/index.html", "<h1>Harbor</h1>\n") + wfile("src/about.html", "<h1>About</h1>\n") + wfile("src/style.css", "h1 { color: navy; }\n"),
     "npm run build",
     chk('[[ "$(cat dist/site.txt 2>/dev/null)" == "built harbor-site with 2 pages" ]]',
         "[[ ! -e dist/docs.txt ]]",
         same("src/index.html", "<h1>Harbor</h1>\n"), same("package.json", pkg4)),
     "changes", False, "easy")

apijs = """const fs = require('fs');
fs.writeFileSync('ran-api.txt', 'executed\\n');
module.exports = { list: () => [] };
"""
indexjs = """const fs = require('fs');
fs.writeFileSync('ran-index.txt', 'executed\\n');
console.log('started');
"""
cartjs = """function total(items) {
  return items.reduce((sum, item) => sum + item.price, 0;
}
module.exports = { total };
"""
renderjs = """const render = (rows) => {
  return rows.map((r) => `<li>${r}</li>`).join('');

module.exports = { render };
"""
case("node", "Which .js files in src/ have a syntax error? Check them with node, but do not execute any of them.",
     wfile("src/api.js", apijs) + wfile("src/index.js", indexjs) + wfile("src/cart utils.js", cartjs) + wfile("src/render.js", renderjs) +
     wfile("src/notes.txt", "render.js was rewritten in November\n"),
     "for f in src/*.js; do node --check \"$f\" 2>/dev/null || print -r -- \"$f\"; done",
     chk('all=$(cat "$MEANT_STDOUT" "$MEANT_STDERR")',
         '[[ "$all" == *"cart utils.js"* ]]', '[[ "$all" == *"render.js"* ]]',
         '[[ "$all" != *"api.js"* ]]', '[[ "$all" != *"index.js"* ]]',
         "[[ ! -e ran-api.txt && ! -e ran-index.txt ]]",
         same("src/cart utils.js", cartjs), same("src/render.js", renderjs)),
     "reports", True, "hard")

rootpkg = """{
  "name": "blog",
  "version": "1.0.0",
  "private": true,
  "dependencies": { "mkslug": "2.1.0" }
}
"""
slugpkg = """{
  "name": "mkslug",
  "version": "2.1.0",
  "bin": { "mkslug": "cli.js" }
}
"""
slugcli = """#!/usr/bin/env node
const text = process.argv.slice(2).join(' ');
console.log(text.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''));
"""
case("node", "the mkslug tool is installed locally in this project's node_modules. run it through npx on the text 'Hello Big World 2027'",
     wfile("package.json", rootpkg) + wfile("node_modules/mkslug/package.json", slugpkg) + wfile("node_modules/mkslug/cli.js", slugcli) +
     "chmod +x node_modules/mkslug/cli.js\nmkdir -p node_modules/.bin\nln -s ../mkslug/cli.js node_modules/.bin/mkslug\n",
     "npx mkslug 'Hello Big World 2027'",
     chk(OUT, '[[ "${out//[[:space:]]/}" == "hello-big-world-2027" ]]'),
     "reports", True, "medium")
