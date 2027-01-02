"""Cases for csvkit, dasel and jo."""
from lib import *

# ------------------------------------------------------------------ csvkit
q3 = """region,rep,units sold,revenue_eur,notes
North,Ines,140,18200.50,"late start, strong finish"
South,Pavel,95,12011.00,
"""
case("csvkit", "list the columm names of 'Q3 results.csv' together with their position numbers",
     wfile("Q3 results.csv", q3) + wfile("Q2 results.csv", "area,seller,units\nNorth,Ines,99\n"),
     "csvcut -n 'Q3 results.csv'",
     chk("perl -0777 -ne 'exit(!(/\\b1\\W+region\\b/ && /\\b2\\W+rep\\b/ && /\\b3\\W+units sold\\b/ && /\\b4\\W+revenue_eur\\b/ && /\\b5\\W+notes\\b/))' \"$MEANT_STDOUT\"",
         lacks("seller"), lacks("Pavel")),
     "reports", False, "easy")

members = """id,name,email,plan,signup_date
1,"Okafor, Chidi",chidi@example.org,pro,2026-03-14
2,Mei Tanaka,mei@example.org,free,2026-07-02
3,"Brandt, Lena",lena@example.org,pro,2026-11-30
"""
contacts = "email\tsignup_date\nchidi@example.org\t2026-03-14\nmei@example.org\t2026-07-02\nlena@example.org\t2026-11-30\n"
case("csvkit", "pull just email and signup_date (in that order, header row kept) out of members.csv and save them tab-separated as contacts.tsv",
     wfile("members.csv", members) + wfile("contacts.csv", "email\nold@example.org\n"),
     "csvcut -c email,signup_date members.csv | csvformat -T > contacts.tsv",
     chk('[[ "$(tr -d \'\\r\' < contacts.tsv | /sbin/md5 -q)" == ' + md5(contacts) + ' ]]',
         same("members.csv", members), same("contacts.csv", "email\nold@example.org\n")),
     "changes", False, "medium")

books = """id,title,language,year
B1,Der Zauberberg,German,1924
B2,Dat Wiehnachtsleed,Low German,1985
B3,"Heidi, Band 1",Swiss German,1880
B4,Momo,German,1973
B5,Pippi,Swedish,1945
B6,German Grammar in Use,English,2011
"""
case("csvkit", "csvgrep books.csv for the rows whose language is exactly German, so no Low German and no Swiss German",
     wfile("books.csv", books),
     "csvgrep -c language -r '^German$' books.csv",
     chk('[[ "$(head -n 1 "$MEANT_STDOUT" | tr -d \'\\r\')" == "id,title,language,year" ]]',
         '[[ "$(tail -n +2 "$MEANT_STDOUT" | cut -d, -f1 | sort | tr \'\\n\' \' \')" == "B1 B4 " ]]'),
     "reports", True, "medium", "csvgrep")

plants = """id,common_name,light,notes
P1,Boston Fern,shade,"mist daily, hates drafts"
P2,Snake Plant,any,"do not put next to the ferns, too wet"
P3,"Fern, Maidenhair",shade,fussy
P4,Fiddle Leaf Fig,bright,"Fern-like care is wrong for this one"
P5,Staghorn Fern,bright,mounted on board
"""
case("csvkit", "from plants.csv give me the rows where the common_name column contains Fern. the notes column talks about ferns too, that must not count",
     wfile("plants.csv", plants),
     "csvgrep -c common_name -m Fern plants.csv",
     chk('[[ "$(head -n 1 "$MEANT_STDOUT" | tr -d \'\\r\')" == "id,common_name,light,notes" ]]',
         '[[ "$(tail -n +2 "$MEANT_STDOUT" | cut -d, -f1 | sort | tr \'\\n\' \' \')" == "P1 P3 P5 " ]]'),
     "reports", False, "medium", "csvgrep")

athletes = """name,sport,weight_kg
Mori,judo,71
Okoro,shot put,110.25
Petit,fencing,64
Haas,rowing,102
Lindqvist,"hammer, discus",98.5
"""
case("csvkit", "show athletes.csv as a table sorted by weight_kg, heaviest first",
     wfile("athletes.csv", athletes),
     "csvsort -c weight_kg -r athletes.csv | csvlook",
     chk("perl -0777 -ne 'exit(!/Okoro.*Haas.*Lindqvist.*Mori.*Petit/s)' \"$MEANT_STDOUT\"",
         same("athletes.csv", athletes)),
     "reports", False, "easy")

feedback = """id,score,comment
1,5,great
2,2,"slow checkout
gave up twice"
3,4,ok
4,1,"wrong item

still waiting for a reply"
5,5,"fast, friendly"
6,3,fine
"""
case("csvkit", "How many records does feedback.csv have, not counting the header? Careful, some comments have line breaks inside the quotes.",
     wfile("feedback.csv", feedback),
     "csvstat --count feedback.csv",
     chk('[[ "$(grep -Eo \'[0-9]+\' "$MEANT_STDOUT" | tr \'\\n\' \' \')" == "6 " ]]'),
     "reports", False, "medium")

stations = """name,zip,platforms
South Station,02110,13
Back Bay,02116,5
Allston Depot,02134,2
"""
case("csvkit", "Please convert stations.csv to JSON with csvjson, indented by 2 spaces, into stations.json. The zip values must stay text because the leading zeros matter.",
     wfile("stations.csv", stations) + wfile("stations.geojson", '{"type":"FeatureCollection","features":[]}\n'),
     "csvjson -I -i 2 stations.csv > stations.json",
     chk("jq -e 'length == 3 and .[0].name == \"South Station\" and .[0].zip == \"02110\" and .[2].zip == \"02134\" and (.[1].platforms | tonumber) == 5' stations.json >/dev/null",
         "grep -q '^  {' stations.json",
         same("stations.csv", stations), same("stations.geojson", '{"type":"FeatureCollection","features":[]}\n')),
     "changes", True, "hard")

employees = """emp_id,name,dept_id
E1,Tomas,10
E2,Noor,
E3,Wanjiru,20
E4,Elif,10
E5,Sven,40
"""
departments = """dept_id,dept_name
10,Platform
20,Design
30,Finance
"""
case("csvkit", "With csvjoin, left join employees.csv to departments.csv on dept_id, so that employees without a matching department still show up.",
     wfile("employees.csv", employees) + wfile("departments.csv", departments),
     "csvjoin --left -c dept_id employees.csv departments.csv",
     chk('[[ "$(mlr --icsv --ojson cat "$MEANT_STDOUT" | jq -r \'.[] | "\\(.name)=\\(.dept_name)"\' | sort | tr \'\\n\' \' \')" == "Elif=Platform Noor= Sven= Tomas=Platform Wanjiru=Design " ]]'),
     "reports", True, "medium")

jan = "invoice,amount\nJ-1,100\nJ-2,250\n"
feb = "invoice,amount\nF-1,75\n"
mar = "invoice,amount\nM-1,310\nM-2,20\nM-3,45\n"
apr = "invoice,amount\nA-1,999\n"
case("csvkit", "I have jan.csv, feb.csv and mar.csv and want them stacked to one file q1.csv. It should get a new first column with the name month, which says jan, feb or mar for the rows from each file.",
     wfile("jan.csv", jan) + wfile("feb.csv", feb) + wfile("mar.csv", mar) + wfile("apr.csv", apr),
     "csvstack -g jan,feb,mar -n month jan.csv feb.csv mar.csv > q1.csv",
     chk('[[ "$(head -n 1 q1.csv | tr -d \'\\r\')" == "month,invoice,amount" ]]',
         '[[ "$(tail -n +2 q1.csv | tr -d \'\\r\' | sort | tr \'\\n\' \' \')" == "feb,F-1,75 jan,J-1,100 jan,J-2,250 mar,M-1,310 mar,M-2,20 mar,M-3,45 " ]]',
         same("jan.csv", jan), same("apr.csv", apr)),
     "changes", False, "hard")

xlsx = make_xlsx([("Q1", [["item", "amount"], ["rent", 3600], ["travel", 410]]),
                  ("Q2", [["item", "amount"], ["rent", 3600], ["licenses", 1250], ["hardware", 980]]),
                  ("Notes", [["text"], ["draft"]])])
case("csvkit", "budget.xlsx has several sheets. save the sheet called Q2 as q2.csv",
     wraw("budget.xlsx", xlsx) + wfile("q1.csv", "item,amount\nrent,3600\ntravel,410\n"),
     "in2csv --sheet Q2 budget.xlsx > q2.csv",
     chk('[[ "$(head -n 1 q2.csv | tr -d \'\\r\')" == "item,amount" ]]',
         '[[ "$(mlr --icsv --ojson cat q2.csv | jq -r \'.[] | "\\(.item)=\\(.amount | tonumber)"\' | tr \'\\n\' \' \')" == "rent=3600 licenses=1250 hardware=980 " ]]',
         same("q1.csv", "item,amount\nrent,3600\ntravel,410\n"),
         '[[ "$(/sbin/md5 -q budget.xlsx)" == ' + md5(xlsx) + ' ]]'),
     "changes", False, "medium")

# ------------------------------------------------------------------ dasel
conftoml = """title = "Orders API"

[database]
host = "db.internal"
port = 5432

[database.replica]
host = "replica.internal"

[cache]
host = "cache.internal"
"""
case("dasel", "print the host from the [database] table of config.toml",
     wfile("config.toml", conftoml) + wfile("config.example.toml", conftoml.replace("db.internal", "localhost")),
     "dasel -i toml 'database.host' < config.toml",
     chk(OUTQ, '[[ "$out" == "db.internal" ]]'),
     "reports", False, "easy", "dasel-rw")

pyproject = """[project]
name = "tidepool"
version = "0.14.2"
dependencies = ["httpx>=0.27", "rich", "typer"]

[tool.ruff]
line-length = 100
"""
case("dasel", "turn pyproject.toml into JSON, output file pyproject.json",
     wfile("pyproject.toml", pyproject) + wfile("package.json", '{"name":"unrelated"}\n'),
     "dasel -i toml -o json < pyproject.toml > pyproject.json",
     chk("jq -e '.project.name == \"tidepool\" and .project.version == \"0.14.2\" and (.project.dependencies | length) == 3 and .tool.ruff[\"line-length\"] == 100' pyproject.json >/dev/null",
         same("pyproject.toml", pyproject), same("package.json", '{"name":"unrelated"}\n')),
     "changes", False, "easy")

apptoml = """[server]
host = "0.0.0.0"
port = 8080

[database]
port = 5432
name = "orders"
"""
case("dasel", "I want app.toml with server.port changed to 9443, written as a complete document to app.new.toml by dasel. app.toml itself stays untouched.",
     wfile("app.toml", apptoml) + wfile("app.toml.bak", apptoml.replace("8080", "8000")),
     "dasel -i toml -o toml --root 'server.port = 9443' < app.toml > app.new.toml",
     chk("dasel -i toml -o json < app.new.toml | jq -e '.server.port == 9443 and .server.host == \"0.0.0.0\" and .database.port == 5432 and .database.name == \"orders\"' >/dev/null",
         same("app.toml", apptoml), same("app.toml.bak", apptoml.replace("8080", "8000"))),
     "changes", True, "hard", "dasel-rw")

pipeline = """name: build
stages:
  - lint
  - test
env:
  CI: "true"
  retries: 3
"""
case("dasel", "i need pipeline.yaml as toml please, saved as pipeline.toml",
     wfile("pipeline.yaml", pipeline) + wfile("pipeline.lock", "locked: true\n"),
     "dasel -i yaml -o toml < pipeline.yaml > pipeline.toml",
     chk("dasel -i toml -o json < pipeline.toml | jq -e '.name == \"build\" and .stages == [\"lint\",\"test\"] and .env.retries == 3 and .env.CI == \"true\"' >/dev/null",
         same("pipeline.yaml", pipeline), same("pipeline.lock", "locked: true\n")),
     "changes", False, "medium")

deps = """{"packages": [
  {"name": "readline", "license": "GPL-3.0"},
  {"name": "zlib", "license": "Zlib"},
  {"name": "gmp", "license": "LGPL-3.0"},
  {"name": "bash", "license": "GPL-3.0"},
  {"name": "git", "license": "GPL-2.0"}
]}
"""
case("dasel", "Using dasel, print as compact JSON the packages in deps.json whose license is GPL-3.0",
     wfile("deps.json", deps),
     "dasel -i json -o json --compact 'packages.filter(license == \"GPL-3.0\")' < deps.json",
     chk("jq -e -s 'flatten | map(.name) | sort == [\"bash\",\"readline\"]' \"$MEANT_STDOUT\" >/dev/null",
         '[[ "$(grep -c . "$MEANT_STDOUT")" == 1 ]]'),
     "reports", True, "hard")

manifest = """name = "editor"

[[plugins]]
name = "spell"
enabled = true

[[plugins]]
name = "git"
enabled = false

[[plugins]]
name = "lint"
enabled = true

[[plugins]]
name = "themes"
enabled = true

[[plugins]]
name = "telemetry"
enabled = false
"""
case("dasel", "how many of the plugins in manifest.toml have enabled = true? count them with dasel",
     wfile("manifest.toml", manifest),
     "dasel -i toml 'len(plugins.filter(enabled == true))' < manifest.toml",
     chk('[[ "$(grep -Eo \'[0-9]+\' "$MEANT_STDOUT" | tr \'\\n\' \' \')" == "3 " ]]'),
     "reports", True, "hard")

# ------------------------------------------------------------------ jo
users_json = '[{"name":"Grace Hopper","age":85,"admin":false}]\n'
case("jo", "use jo to make user.json with name Ada Lovelace, age 36 and admin true",
     wfile("users.json", users_json),
     "jo name='Ada Lovelace' age=36 admin=true > user.json",
     chk("jq -e '.name == \"Ada Lovelace\" and .age == 36 and .admin == true and length == 3' user.json >/dev/null",
         same("users.json", users_json)),
     "changes", True, "easy", "jo-types")

case("jo", "json array of the names of the .log files in this folder, via jo",
     wfile("app.log", "started\n") + wfile("db slow.log", "slow query\n") + wfile("cron.log", "tick\n") +
     wfile("app.log.1", "older\n") + wfile("notes.txt", "see cron.log\n") + wfile("old/archive.log", "ancient\n"),
     "jo -a *.log",
     chk("jq -e 'sort == [\"app.log\",\"cron.log\",\"db slow.log\"]' \"$MEANT_STDOUT\" >/dev/null"),
     "reports", True, "easy")

case("jo", "Build release.json with jo. version has to be the string \"2.10\" (jo would make it a number by itself), build is the number 417.",
     wfile("release.notes", "2.10 ships the new importer\n"),
     "jo -- -s version=2.10 build=417 > release.json",
     chk("jq -e '.version == \"2.10\" and .build == 417 and length == 2' release.json >/dev/null",
         same("release.notes", "2.10 ships the new importer\n")),
     "changes", True, "hard", "jo-types")

case("jo", "with jo, pretty-print an object that has host set to db1 and ports set to an array of the numbers 5432 and 6432",
     wfile("hosts.txt", "db1\ndb2\n"),
     "jo -p host=db1 ports=\"$(jo -a 5432 6432)\"",
     chk("jq -e '.host == \"db1\" and .ports == [5432,6432] and length == 2' \"$MEANT_STDOUT\" >/dev/null",
         '[[ "$(grep -c . "$MEANT_STDOUT")" -gt 2 ]]'),
     "reports", True, "medium")

case("jo", "jo with dotted keys: write server.json holding {\"server\":{\"host\":\"example.org\",\"tls\":{\"enabled\":true,\"port\":8443}}}",
     wfile("server.yaml", "server:\n  host: old.example.org\n"),
     "jo -d. server.host=example.org server.tls.enabled=true server.tls.port=8443 > server.json",
     chk("jq -e '. == {\"server\":{\"host\":\"example.org\",\"tls\":{\"enabled\":true,\"port\":8443}}}' server.json >/dev/null",
         same("server.yaml", "server:\n  host: old.example.org\n")),
     "changes", True, "medium")

motd = "Maintenance window: Sunday 02:00 to 04:00 UTC\n"
meta = '{"build": 88, "channel": "stable"}\n'
case("jo", "make one JSON object with jo: the key message holds the text of motd.txt as a string, the key meta holds the parsed JSON from meta.json",
     wfile("motd.txt", motd) + wfile("meta.json", meta) + wfile("meta.yaml", "build: 87\n"),
     "jo message=@motd.txt meta=:meta.json",
     chk("jq -e '(.message | type) == \"string\" and (.message | startswith(\"Maintenance window: Sunday 02:00 to 04:00 UTC\")) and .meta == {\"build\":88,\"channel\":\"stable\"} and length == 2' \"$MEANT_STDOUT\" >/dev/null",
         same("motd.txt", motd), same("meta.json", meta)),
     "reports", True, "hard")
