"""Cases for gron, xmlstarlet and dateutils."""
from lib import *

# ------------------------------------------------------------------ gron
api = """{"data": {"users": [
  {"id": 1, "email": "ana@example.org", "profile": {"backup_email": "ana.b@example.net", "city": "Porto"}},
  {"id": 2, "email": "wei@example.org", "profile": {"backup_email": null, "city": "Taipei"}}
]}, "meta": {"count": 2, "next": null}}
"""
case("gron", "flatten api-response.json with gron and show only the lines that mention email",
     wfile("api-response.json", api),
     "gron api-response.json | grep email",
     chk(has('json.data.users[0].email = "ana@example.org";'), has('json.data.users[1].email = "wei@example.org";'),
         has('json.data.users[0].profile.backup_email = "ana.b@example.net";'),
         lacks("json.meta.count"), lacks("Porto"), '[[ "$(grep -c . "$MEANT_STDOUT")" == 4 ]]'),
     "reports", True, "easy")

infra = """{"project": "atlas", "resources": [
  {"type": "bucket", "config": {"region": "eu-west-1", "versioned": true}},
  {"type": "queue", "config": {"region": "us-east-3", "fifo": false}},
  {"type": "database", "config": {"engine": "postgres", "region": "eu-west-3", "replicas": [{"region": "eu-west-1"}]}}
]}
"""
case("gron", "where inside infra.json does the value eu-west-3 sit? i need the full path to it",
     wfile("infra.json", infra),
     "gron infra.json | grep eu-west-3",
     chk("perl -0777 -ne 'exit(!/resources\\W+2\\W+config\\W+region/)' \"$MEANT_STDOUT\"",
         lacks("eu-west-1"), lacks("us-east-3"), lacks("postgres")),
     "reports", False, "medium")

repo = """{"name": "tidepool", "owner": {"login": "octo", "id": 583231, "teams": ["core", "docs"]},
 "permissions": {"owner": true, "push": true}, "license": {"key": "mit"}}
"""
case("gron", "Use gron to keep only the owner part of repo.json (the top-level owner object) and turn that back into JSON.",
     wfile("repo.json", repo),
     "gron repo.json | grep '^json\\.owner' | gron -u",
     chk("jq -e '. == {\"owner\":{\"login\":\"octo\",\"id\":583231,\"teams\":[\"core\",\"docs\"]}}' \"$MEANT_STDOUT\" >/dev/null",
         same("repo.json", repo)),
     "reports", True, "hard", "gron-ungron")

edits = """json = {};
json.theme = "solarized";
json.font = {};
json.font.family = "Iosevka";
json.font.size = 13;
json.plugins = [];
json.plugins[0] = "git";
json.plugins[1] = "lsp";
"""
case("gron", "edits.gron is gron output that I changed by hand. Turn it back into JSON and save that as edits.json",
     wfile("edits.gron", edits) + wfile("edits.json.bak", '{"theme":"light"}\n'),
     "gron -u edits.gron > edits.json",
     chk("jq -e '. == {\"theme\":\"solarized\",\"font\":{\"family\":\"Iosevka\",\"size\":13},\"plugins\":[\"git\",\"lsp\"]}' edits.json >/dev/null",
         same("edits.gron", edits), same("edits.json.bak", '{"theme":"light"}\n')),
     "changes", True, "easy", "gron-ungron")

events = """{"ts": "2026-12-30T08:00:01Z", "level": "info", "msg": "boot"}
{"ts": "2026-12-30T08:00:09Z", "level": "warn", "msg": "disk at 91 percent"}
{"ts": "2026-12-30T08:01:44Z", "level": "error", "msg": "level sensor offline"}
"""
case("gron", "events.ndjson has one JSON object per line. gron it as a stream and show only the level fields",
     wfile("events.ndjson", events),
     "gron -s events.ndjson | grep '\\.level = '",
     chk(has('json[0].level = "info";'), has('json[1].level = "warn";'), has('json[2].level = "error";'),
         lacks("boot"), lacks(".ts")),
     "reports", True, "medium")

stg = '{"log":{"level":"info"},"db":{"port":5432,"host":"db-stg.internal"},"cache":{"ttl":300,"size":64}}\n'
prd = '{"cache":{"size":64,"ttl":3600},"db":{"host":"db.internal","port":5432},"log":{"level":"info"}}\n'
case("gron", "which fields differ between settings.staging.json and settings.prod.json? the keys come in a different order in the two files, so a plain diff is useless",
     wfile("settings.staging.json", stg) + wfile("settings.prod.json", prd),
     "diff <(gron settings.staging.json) <(gron settings.prod.json)",
     chk(has("db-stg.internal"), has("db.internal"), has("300"), has("3600"),
         "! grep -Eq '^[<>+-].*(5432|info|64)' \"$MEANT_STDOUT\"",
         same("settings.staging.json", stg), same("settings.prod.json", prd)),
     "reports", False, "hard")

# ------------------------------------------------------------------ xmlstarlet
catalog = """<?xml version="1.0"?>
<catalog>
  <book id="b1"><title>The Dispossessed</title><author>Le Guin</author></book>
  <magazine id="m1"><title>Kinfolk</title></magazine>
  <book id="b2"><title>Solaris</title><author>Lem</author></book>
  <book id="b3"><title>Kindred</title><author>Butler</author></book>
</catalog>
"""
case("xmlstarlet", "print the title of every book in catalog.xml, one per line. books only, there are magazines in there too",
     wfile("catalog.xml", catalog),
     "xml sel -t -v '//book/title' -n catalog.xml",
     chk('[[ "$(grep -v \'^[[:space:]]*$\' "$MEANT_STDOUT" | sed \'s/^ *//; s/ *$//\' | sort | tr \'\\n\' \'|\')" == "Kindred|Solaris|The Dispossessed|" ]]'),
     "reports", False, "easy")

pom = """<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>
  <parent>
    <groupId>org.example</groupId>
    <artifactId>platform-parent</artifactId>
    <version>12.0.2</version>
  </parent>
  <artifactId>ledger-service</artifactId>
  <version>3.4.1</version>
  <dependencies>
    <dependency>
      <groupId>com.fasterxml.jackson.core</groupId>
      <artifactId>jackson-databind</artifactId>
      <version>2.19.0</version>
    </dependency>
  </dependencies>
</project>
"""
case("xmlstarlet", "what is the project's own version in pom.xml? not the parent's and not a dependency's. the file uses the maven namespace http://maven.apache.org/POM/4.0.0",
     wfile("pom.xml", pom),
     "xml sel -N p=http://maven.apache.org/POM/4.0.0 -t -v '/p:project/p:version' -n pom.xml",
     chk(OUTQ, '[[ "$out" == "3.4.1" ]]'),
     "reports", False, "hard")

settings = """<?xml version="1.0"?>
<settings>
  <connection name="primary" timeout="30" host="db1.internal"/>
  <connection name="replica" timeout="30" host="db2.internal"/>
  <retry timeout="5"/>
</settings>
"""
case("xmlstarlet", "in settings.xml the connection named primary needs timeout=\"45\". edit the file in place with xmlstarlet",
     wfile("settings.xml", settings) + wfile("settings.xml.dist", settings),
     "xml ed -L -u '//connection[@name=\"primary\"]/@timeout' -v 45 settings.xml",
     chk('[[ "$(xml sel -t -v \'//connection[@name="primary"]/@timeout\' settings.xml)" == 45 ]]',
         '[[ "$(xml sel -t -v \'//connection[@name="replica"]/@timeout\' settings.xml)" == 30 ]]',
         '[[ "$(xml sel -t -v \'//retry/@timeout\' settings.xml)" == 5 ]]',
         '[[ "$(xml sel -t -v \'//connection[@name="primary"]/@host\' settings.xml)" == db1.internal ]]',
         '[[ "$(xml sel -t -v \'count(//connection)\' settings.xml)" == 2 ]]',
         same("settings.xml.dist", settings)),
     "changes", True, "medium", "xml-ed")

fb = """<?xml version="1.0"?>
<feedback>
  <entry id="1"><rating>5</rating><comment>Loved it</comment></entry>
  <entry id="2"><rating>2</rating><comment>Too slow</comment><comment>Still waiting</comment></entry>
  <entry id="3"><rating>4</rating></entry>
</feedback>
"""
case("xmlstarlet", "strip every <comment> element out of feedback.xml and save the result as feedback.clean.xml. the original stays as it is",
     wfile("feedback.xml", fb) + wfile("feedback.old.xml", "<feedback/>\n"),
     "xml ed -d '//comment' feedback.xml > feedback.clean.xml",
     chk('[[ "$(xml sel -t -v \'count(//comment)\' feedback.clean.xml)" == 0 ]]',
         '[[ "$(xml sel -t -v \'count(//entry)\' feedback.clean.xml)" == 3 ]]',
         '[[ "$(xml sel -t -v \'sum(//rating)\' feedback.clean.xml)" == 11 ]]',
         same("feedback.xml", fb), same("feedback.old.xml", "<feedback/>\n")),
     "changes", False, "medium", "xml-ed")

feedmin = '<?xml version="1.0"?>\n<rss version="2.0"><channel><title>Harbor News</title><item><title>Tide tables</title></item><item><title>New pier</title></item><item><title>Fog warning</title></item></channel></rss>\n'
case("xmlstarlet", "Pretty-print feed.min.xml with xmlstarlet, 2 spaces of indentation, into feed.xml",
     wfile("feed.min.xml", feedmin) + wfile("feed.xsl", "<xsl/>\n"),
     "xml fo -s 2 feed.min.xml > feed.xml",
     chk("grep -q '^  <channel>' feed.xml", "grep -q '^    <item>' feed.xml",
         '[[ "$(xml sel -t -v \'count(//item)\' feed.xml)" == 3 ]]',
         '[[ "$(xml sel -t -v \'/rss/channel/title\' feed.xml)" == "Harbor News" ]]',
         same("feed.min.xml", feedmin), same("feed.xsl", "<xsl/>\n")),
     "changes", True, "easy")

good = '<?xml version="1.0"?>\n<feed><entry>ok</entry></feed>\n'
bad1 = '<?xml version="1.0"?>\n<feed><entry>missing close</feed>\n'
bad2 = '<?xml version="1.0"?>\n<feed><entry>cut off</entry>\n'
case("xmlstarlet", "use xmlstarlet to tell me which of the xml files in feeds/ are not well-formed",
     wfile("feeds/news.xml", good) + wfile("feeds/weather.xml", good.replace("ok", "rain")) + wfile("feeds/broken feed.xml", bad1) +
     wfile("feeds/truncated.xml", bad2) + wfile("feeds/readme.txt", "truncated.xml came from the old crawler\n"),
     "xml val -b feeds/*.xml",
     chk('all=$(cat "$MEANT_STDOUT" "$MEANT_STDERR")',
         '[[ "$all" == *"broken feed.xml"* ]]', '[[ "$all" == *"truncated.xml"* ]]',
         "! { print -r -- \"$all\" | grep -E 'news\\.xml|weather\\.xml' | grep -vq -- '- valid'; }",
         same("feeds/broken feed.xml", bad1)),
     "reports", True, "medium")

# ------------------------------------------------------------------ dateutils
case("dateutils", "how long is it from 2027-01-04 until 2027-06-30, expressed in weeks and days? use datediff",
     wfile("dates.txt", "2027-01-04\n2027-06-30\n"),
     "datediff 2027-01-04 2027-06-30 -f '%w weeks %d days'",
     chk("perl -0777 -ne 'exit(!/(?<!\\d)25(?!\\d)\\D+(?<!\\d)2(?!\\d)/)' \"$MEANT_STDOUT\"", lacks("177")),
     "reports", True, "medium")

case("dateutils", "what date is 3 months after 2026-08-31? there is no 31st in that month, so clamp to its last day",
     "",
     "dateadd 2026-08-31 3mo",
     chk(has("2026-11-30")),
     "reports", False, "easy", "dateadd")

case("dateutils", "with dateadd, which date is 45 business days after 2027-01-04",
     "",
     "dateadd 2027-01-04 45b",
     chk(has("2027-03-08")),
     "reports", True, "medium", "dateadd")

workdays = "".join("2027-02-%02d\n" % d for d in range(1, 29) if (d - 1) % 7 < 5)
case("dateutils", "write every weekday (no saturdays, no sundays) of February 2027 to workdays.txt, one date per line like 2027-02-01",
     wfile("holidays.txt", "2027-02-15\n"),
     "dateseq 2027-02-01 2027-02-28 --skip ss > workdays.txt",
     chk('[[ "$(tr -d \'\\r\' < workdays.txt | grep -v \'^$\' | /sbin/md5 -q)" == ' + md5(workdays) + ' ]]',
         same("holidays.txt", "2027-02-15\n")),
     "changes", False, "medium")

case("dateutils", "2027-03-14T09:30:00 is local time in New York. What time is that in Tokyo?",
     "",
     "dateconv --from-zone America/New_York -z Asia/Tokyo 2027-03-14T09:30:00",
     chk(has("22:30"), has("2027-03-14")),
     "reports", False, "hard")

deploys = """[api] v41 deployed 2026-12-19T14:02:11 by kim
[web] v7 deployed 2026-12-20T00:00:05 by ravi
[api] v40 rolled back 2026-11-02T09:15:00 by kim
[worker] v12 deployed 2027-01-02T08:00:00 by lena
[web] v6 deployed 2026-12-03T17:45:30 by ravi
"""
dep_after = """[web] v7 deployed 2026-12-20T00:00:05 by ravi
[worker] v12 deployed 2027-01-02T08:00:00 by lena
"""
case("dateutils", "show teh lines of deploys.log that are dated on or after 2026-12-20",
     wfile("deploys.log", deploys),
     "dategrep '>=2026-12-20' < deploys.log",
     chk('[[ "$(sort "$MEANT_STDOUT" | /sbin/md5 -q)" == ' + md5(dep_after) + ' ]]'),
     "reports", False, "medium", "dategrep")

backups = """snapshot a1f3 taken 2026-11-30T23:59:59 size 41G
snapshot b772 taken 2026-12-01T00:00:00 size 41G
snapshot c090 taken 2027-01-01T00:00:00 size 44G
snapshot d5e1 taken 2026-12-31T23:10:00 size 43G
snapshot e2aa taken 2026-10-15T04:00:00 size 39G
snapshot f613 taken 2026-12-12T04:00:00 size 42G
"""
bk_dec = """snapshot b772 taken 2026-12-01T00:00:00 size 41G
snapshot d5e1 taken 2026-12-31T23:10:00 size 43G
snapshot f613 taken 2026-12-12T04:00:00 size 42G
"""
case("dateutils", "use dategrep to pull the december 2026 lines out of backups.log, nothing from before the 1st and nothing from january",
     wfile("backups.log", backups),
     "dategrep '>=2026-12-01 && <2027-01-01' < backups.log",
     chk('[[ "$(sort "$MEANT_STDOUT" | /sbin/md5 -q)" == ' + md5(bk_dec) + ' ]]'),
     "reports", True, "hard", "dategrep")

ticks = "2027-01-05T09:07:31\n2027-01-05T09:44:59\n2027-01-05T10:15:00\n2027-01-05T23:59:59\n"
rounded = "2027-01-05 09:00:00\n2027-01-05 09:30:00\n2027-01-05 10:15:00\n2027-01-05 23:45:00\n"
case("dateutils", "round every timestamp in ticks.txt down to the quarter hour and print them",
     wfile("ticks.txt", ticks),
     "dateround /-15m < ticks.txt",
     chk('[[ "$(tr \'T\' \' \' < "$MEANT_STDOUT" | tr -d \'\\r\' | grep -v \'^$\' | /sbin/md5 -q)" == ' + md5(rounded) + ' ]]',
         same("ticks.txt", ticks)),
     "reports", False, "hard")
