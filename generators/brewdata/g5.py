"""Cases for parallel, hyperfine and tokei."""
from lib import *
from projects import A, A2, B, C, tree

# ------------------------------------------------------------------ parallel
la = "GET /a 200\n" * 40
lb = "GET /b 404\n" * 25
lc = "cron tick\n" * 10
ld = "ancient\n" * 5
case("parallel", "gzip every .log in logs/ with GNU parallel, 4 jobs at a time, and keep the original files",
     wfile("logs/app.log", la) + wfile("logs/web access.log", lb) + wfile("logs/cron.log", lc) + wfile("logs/old/2025.log", ld) +
     wfile("logs/readme.txt", "rotate weekly\n"),
     "parallel -j4 gzip -k ::: logs/*.log",
     chk('[[ "$(gzip -dc logs/app.log.gz 2>/dev/null | /sbin/md5 -q)" == ' + md5(la) + ' ]]',
         '[[ "$(gzip -dc "logs/web access.log.gz" 2>/dev/null | /sbin/md5 -q)" == ' + md5(lb) + ' ]]',
         '[[ "$(gzip -dc logs/cron.log.gz 2>/dev/null | /sbin/md5 -q)" == ' + md5(lc) + ' ]]',
         same("logs/app.log", la), same("logs/web access.log", lb), same("logs/cron.log", lc), same("logs/old/2025.log", ld),
         "[[ ! -e logs/old/2025.log.gz && ! -e logs/readme.txt.gz ]]", same("logs/readme.txt", "rotate weekly\n")),
     "changes", True, "medium")

case("parallel", "With parallel, run shasum -a 256 on every file in downloads/ and save the output to SHA256SUMS, with the lines in the same order as the files are listed",
     wfile("downloads/alpha.bin", "alpha payload\n") + wfile("downloads/beta image.iso", "beta payload\n") + wfile("downloads/gamma.tar", "gamma payload\n") +
     wfile("downloads/delta.zip", "delta payload\n") + wfile("SHA256SUMS.old", "stale\n"),
     "parallel -k shasum -a 256 ::: downloads/* > SHA256SUMS",
     chk("[[ -s SHA256SUMS ]]", '[[ "$(cat SHA256SUMS)" == "$(shasum -a 256 downloads/*)" ]]', same("SHA256SUMS.old", "stale\n")),
     "changes", True, "hard")

case("parallel", "show me the commands parallel would run to rename every .txt in notes/ to .md. don't actually run them",
     wfile("notes/ideas.txt", "ideas\n") + wfile("notes/to do.txt", "list\n") + wfile("notes/plan.txt", "plan\n") + wfile("notes/keep.md", "already md\n"),
     "parallel --dry-run mv {} {.}.md ::: notes/*.txt",
     chk("grep -Eq 'mv .*ideas\\.txt.*ideas\\.md' \"$MEANT_STDOUT\"", "grep -Eq 'mv .*plan\\.txt.*plan\\.md' \"$MEANT_STDOUT\"",
         "grep -Eq 'mv .*to.{1,3}do.?\\.txt.*to.{1,3}do.?\\.md' \"$MEANT_STDOUT\"", lacks("keep"),
         same("notes/ideas.txt", "ideas\n"), same("notes/to do.txt", "list\n"), same("notes/plan.txt", "plan\n"),
         '[[ "$(ls notes | tr \'\\n\' \'|\')" == "ideas.txt|keep.md|plan.txt|to do.txt|" ]]'),
     "reports", True, "medium", "parallel-dry")

case("parallel", "use parallel to rename each .text file in drafts/ so that it ends in .md instead",
     wfile("drafts/chapter one.text", "one\n") + wfile("drafts/outline.text", "outline\n") + wfile("drafts/README.md", "drafts live here\n") +
     wfile("drafts/old/cut scene.text", "cut\n") + wfile("drafts/context.txt", "not a .text file\n"),
     "parallel mv {} {.}.md ::: drafts/*.text",
     chk(same("drafts/chapter one.md", "one\n"), same("drafts/outline.md", "outline\n"),
         "[[ ! -e 'drafts/chapter one.text' && ! -e drafts/outline.text ]]",
         same("drafts/README.md", "drafts live here\n"), same("drafts/old/cut scene.text", "cut\n"), same("drafts/context.txt", "not a .text file\n")),
     "changes", True, "easy", "parallel-dry")

probe = """#!/bin/sh
mkdir -p out
echo "probed $1" > "out/$1.txt"
"""
hosts = "db1.internal\ncache-a\nweb-03\nqueue.eu\nmail\n"
case("parallel", "hosts.txt has one host name per line. Run ./probe.sh once for each host, three at a time, using parallel.",
     wfile("hosts.txt", hosts) + wfile("probe.sh", probe) + "chmod +x probe.sh\n" + wfile("hosts.old.txt", "legacy-1\n"),
     "parallel -j3 ./probe.sh :::: hosts.txt",
     chk(*[same("out/%s.txt" % h, "probed %s\n" % h) for h in hosts.split()],
         '[[ "$(ls out | wc -l | tr -d \' \')" == 5 ]]', same("hosts.txt", hosts)),
     "changes", True, "medium")

case("parallel", "count the lines of every .csv under data/, subfolders included, and run the counts in parallel. some of the names have spaces",
     wfile("data/sales 2026.csv", "a,b\n" * 12) + wfile("data/eu/returns.csv", "a,b\n" * 7) + wfile("data/eu/new stores.csv", "a,b\n" * 31) +
     wfile("data/notes.txt", "x\n" * 50) + wfile("summary.csv", "a\n" * 99),
     "find data -name '*.csv' -print0 | parallel -0 wc -l",
     chk("grep -F 'sales 2026.csv' \"$MEANT_STDOUT\" | grep -Eq '(^|[^0-9])12([^0-9]|$)'",
         "grep -F 'returns.csv' \"$MEANT_STDOUT\" | grep -Eq '(^|[^0-9])7([^0-9]|$)'",
         "grep -F 'new stores.csv' \"$MEANT_STDOUT\" | grep -Eq '(^|[^0-9])31([^0-9]|$)'",
         lacks("notes.txt"), lacks("summary.csv")),
     "reports", False, "hard")

# ------------------------------------------------------------------ hyperfine
words = "".join("%s\n" % w for w in ["pear", "apple", "fig", "cherry", "banana", "date", "elder", "grape"] * 50)
case("hyperfine", "benchmark `sort data/words.txt` with hyperfine, exactly 5 runs",
     wfile("data/words.txt", words),
     "hyperfine -r 5 'sort data/words.txt'",
     chk(has("sort data/words.txt"), "grep -Eq '(^|[^0-9])5 runs' \"$MEANT_STDOUT\"", same("data/words.txt", words)),
     "reports", True, "easy")

slow = "#!/bin/sh\necho slow >> runs.log\nsleep 0.2\n"
fast = "#!/bin/sh\necho fast >> runs.log\nsleep 0.05\n"
case("hyperfine", "compare how fast ./slow.sh and ./fast.sh run: 2 warmup runs, then 5 timed runs of each, and put the comparison table into bench.md as markdown",
     wfile("slow.sh", slow) + wfile("fast.sh", fast) + "chmod +x slow.sh fast.sh\n" + wfile("bench-november.md", "| Command | Mean |\n"),
     "hyperfine -w 2 -r 5 --export-markdown bench.md ./slow.sh ./fast.sh",
     chk("grep -q 'slow\\.sh' bench.md", "grep -q 'fast\\.sh' bench.md", "grep -q '^|.*|' bench.md",
         '[[ "$(grep -c slow runs.log)" == 7 && "$(grep -c fast runs.log)" == 7 ]]',
         same("bench-november.md", "| Command | Mean |\n")),
     "changes", False, "medium", "hf-export")

applog = "".join("2026-12-30 %s line %d\n" % ("ERROR" if i % 7 == 0 else "INFO", i) for i in range(300))
case("hyperfine", "hyperfine `grep -c ERROR app.log`, 8 runs, and export the results as JSON to grep-bench.json",
     wfile("app.log", applog) + wfile("grep-bench.txt", "last week: 2.1 ms\n"),
     "hyperfine -r 8 --export-json grep-bench.json 'grep -c ERROR app.log'",
     chk("jq -e '(.results | length) == 1 and ((.results[0].measurements // .results[0].times) | length) == 8 and (.results[0].command | contains(\"grep -c ERROR app.log\"))' grep-bench.json >/dev/null",
         same("app.log", applog), same("grep-bench.txt", "last week: 2.1 ms\n")),
     "changes", True, "easy", "hf-export")

sample = "the quick brown fox jumps over the lazy dog\n" * 400
case("hyperfine", "time `gzip -c -LEVEL sample.txt` with hyperfine for the levels 1, 6 and 9, using a parameter list called level, 3 runs each, and write the results to gzip-levels.json",
     wfile("sample.txt", sample),
     "hyperfine -r 3 -L level 1,6,9 --export-json gzip-levels.json 'gzip -c -{level} sample.txt'",
     chk("jq -e '(.results | length) == 3 and ([.results[] | (.measurements // .times) | length] == [3,3,3]) and ([.results[].parameters.level | if type == \"object\" then .value else . end | tostring] == [\"1\",\"6\",\"9\"])' gzip-levels.json >/dev/null",
         "jq -e '.results[2].command | contains(\"-9\")' gzip-levels.json >/dev/null",
         same("sample.txt", sample), "[[ ! -e sample.txt.gz ]]"),
     "changes", True, "hard")

build = """#!/bin/sh
if [ -d .cache ]; then
  echo warm >> runs.log
else
  echo cold >> runs.log
fi
mkdir -p .cache
sleep 0.1
"""
case("hyperfine", "benchmark ./build.sh with 4 timed runs. before every one of those runs the cache has to be cleared with `rm -rf .cache`, and that clearing must not be part of the measured time",
     wfile("build.sh", build) + "chmod +x build.sh\nmkdir -p .cache\n" + wfile(".cache/index", "stale\n") + wfile("src/main.c", "int main(void) { return 0; }\n"),
     "hyperfine -r 4 -p 'rm -rf .cache' ./build.sh",
     chk('[[ "$(grep -c cold runs.log)" == 4 ]]', "! grep -q warm runs.log", has("build.sh"),
         same("src/main.c", "int main(void) { return 0; }\n")),
     "reports", False, "hard")

flaky = "#!/bin/sh\necho run >> flaky.log\nsleep 0.05\nexit 3\n"
case("hyperfine", "./flaky.sh always exits with a non-zero status. benchmark it anyway with hyperfine, 6 runs, and save the results as csv in flaky.csv",
     wfile("flaky.sh", flaky) + "chmod +x flaky.sh\n" + wfile("stable.csv", "command,mean\n./stable.sh,0.01\n"),
     "hyperfine -i -r 6 --export-csv flaky.csv ./flaky.sh",
     chk("head -n 1 flaky.csv | grep -q '^command,'", "grep -q '^\\./flaky\\.sh,' flaky.csv",
         '[[ "$(grep -c run flaky.log)" == 6 ]]', same("stable.csv", "command,mean\n./stable.sh,0.01\n")),
     "changes", True, "medium", "hf-export")

# ------------------------------------------------------------------ tokei
def lang(name, n):
    """Check line: the stdout row for this language (or file) holds the number n."""
    return ("grep -E '(^|[^A-Za-z])%s([^A-Za-z]|$)' \"$MEANT_STDOUT\" | grep -Eq '(^|[^0-9])%d([^0-9]|$)'" % (name.replace(".", "\\."), n))


case("tokei", "count the lines of code in this project, broken down by language",
     tree(A),
     "tokei",
     chk(lang("Rust", 11), lang("Python", 4), lang("JavaScript", 5), lang("TOML", 4)),
     "reports", False, "easy", "tokei-filter")

case("tokei", "tokei, but only show Go and SQL",
     tree(B),
     "tokei -t Go,SQL",
     chk(lang("Go", 5), lang("SQL", 9), lacks("Shell"), lacks("Markdown")),
     "reports", True, "medium", "tokei-filter")

case("tokei", "how many lines of JavaScript and CSS code are there under src/? do not count the vendor folder in there and do not count *.min.js files",
     tree(A2),
     "tokei src -e vendor -e '*.min.js'",
     chk(lang("JavaScript", 9), lang("CSS", 6),
         "! grep -E '(^|[^A-Za-z])JavaScript([^A-Za-z]|$)' \"$MEANT_STDOUT\" | grep -Eq '(^|[^0-9])(12|21|24|27)([^0-9]|$)'"),
     "reports", False, "hard", "tokei-filter")

case("tokei", "per-file statistics with tokei please, not only the totals per language",
     tree(C),
     "tokei -f",
     chk(lang("app/views.py", 6), lang("tests/test_views.py", 7), lang("app/models.py", 5), lang("Python", 18)),
     "reports", True, "medium")

A3 = {"crates/core/src/lib.rs": A["src/lib.rs"], "crates/cli/src/main.rs": A["src/main.rs"], "build.py": A["scripts/deploy.py"],
      "Cargo.toml": '[workspace]\nmembers = ["crates/core", "crates/cli"]\nresolver = "2"\n'}
case("tokei", "Write tokei's statistics for this project as JSON to loc.json",
     tree(A3) + wfile("loc.txt", "last count: 19 lines\n"),
     "tokei -o json > loc.json",
     chk("jq -e '.Rust.code == 11 and .Python.code == 4 and .TOML.code == 3 and .Rust.comments == 2' loc.json >/dev/null",
         same("loc.txt", "last count: 19 lines\n")),
     "changes", True, "medium")

B2 = {"main.go": B["cmd/server/main.go"], "db/schema.sql": B["migrations/001_init.sql"], "bin/backup.sh": B["scripts/backup.sh"],
      "bin/restore.sh": B["scripts/restore.sh"], "NOTES.md": B["docs/NOTES.md"]}
case("tokei", "rank the languages in this repo by lines of code, biggest first",
     tree(B2),
     "tokei -s code",
     chk("perl -0777 -ne 'exit(!/\\bShell\\b.*\\bSQL\\b.*\\bGo\\b/s)' \"$MEANT_STDOUT\"", lang("Shell", 13), lang("SQL", 9), lang("Go", 5)),
     "reports", False, "medium")
