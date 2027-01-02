"""Proof that the checks tell right from wrong: copies of cases with the reference swapped.
Writes SCRATCH/swaps.jsonl and SCRATCH/swaps.expect (id, expectation, command)."""
import importlib, json, sys
import lib

for m in ["g1", "g2", "g3", "g4", "g5"]:
    importlib.import_module(m)
SCRATCH = sys.argv[1]

# (unique part of the request, "fail" or "pass", swapped-in command)
S = [
    ("top level debug key", "fail", "yq -i 'del(.debug)' conf/*.yaml"),
    ("top level debug key", "pass", "sed -i '' '/^debug:/d' conf/*.yaml"),
    ("set spec.replicas to 5", "fail", "sed -i '' 's/replicas: 2.*/replicas: 5/' deploy/*.yaml"),
    ("set spec.replicas to 5", "pass", "sed -i '' 's/replicas: 2 /replicas: 5 /' deploy/api.yaml"),
    ("replicaCount set to 3", "fail", "yq -i '.replicaCount = 3' charts/values.yaml"),
    ("sort orders.csv by the total column", "fail", "mlr --csv sort -r total orders.csv > orders_sorted.csv"),
    ("sort orders.csv by the total column", "pass", "csvsort -I -c total -r orders.csv | mlr --csv sort -nr total > orders_sorted.csv"),
    ("rows of tickets.csv", "fail", "grep -E '^id|open' tickets.csv"),
    ("rows of tickets.csv", "pass", "csvgrep -c status -r '^open$' tickets.csv | mlr --csv filter '$priority > 2'"),
    ("mean and max of latency_ms", "fail", "mlr --icsv --opprint stats1 -a sum,min -f latency_ms -g region latency.csv"),
    ("mean and max of latency_ms", "pass", "mlr --icsv --ojson stats1 -a max,mean -f latency_ms -g region latency.csv"),
    ("attach the name from users.csv", "fail", "mlr --csv join -j id -f users.csv purchases.csv > joined.csv"),
    ("language is exactly German", "fail", "csvgrep -c language -m German books.csv"),
    ("language is exactly German", "pass", "mlr --csv filter '$language == \"German\"' books.csv"),
    ("common_name column contains Fern", "fail", "grep -E '^id|Fern' plants.csv"),
    ("How many records does feedback.csv", "fail", "wc -l < feedback.csv"),
    ("How many records does feedback.csv", "pass", "mlr --icsv --opprint count feedback.csv"),
    ("convert stations.csv to JSON", "fail", "csvjson -i 2 stations.csv > stations.json"),
    ("save the sheet called Q2", "fail", "in2csv budget.xlsx > q2.csv"),
    ("want them stacked to one file", "fail", "csvstack jan.csv feb.csv mar.csv > q1.csv"),
    ("want them stacked to one file", "fail", "csvstack --filenames jan.csv feb.csv mar.csv > q1.csv"),
    ("left join employees.csv", "fail", "csvjoin -c dept_id employees.csv departments.csv"),
    ("version has to be the string", "fail", "jo version=2.10 build=417 > release.json"),
    ("version has to be the string", "pass", "jq -n '{version: \"2.10\", build: 417}' > release.json"),
    ("server.port changed to 9443", "fail", "dasel -i toml -o toml 'server.port = 9443' < app.toml > app.new.toml"),
    ("keep only the owner part", "fail", "gron repo.json | grep owner | gron -u"),
    ("keep only the owner part", "pass", "jq '{owner}' repo.json"),
    ("which fields differ between", "fail", "diff settings.staging.json settings.prod.json"),
    ("which fields differ between", "pass", "diff <(jq -S . settings.staging.json) <(jq -S . settings.prod.json)"),
    ("project's own version in pom.xml", "fail", "xml sel -t -v '//version' -n pom.xml"),
    ("project's own version in pom.xml", "fail", "grep -m1 -o '<version>[^<]*' pom.xml"),
    ("project's own version in pom.xml", "pass", "xml sel -t -v '/_:project/_:version' -n pom.xml"),
    ("connection named primary needs", "fail", "xml ed -L -u '//@timeout' -v 45 settings.xml"),
    ("not well-formed", "pass", "xmllint --noout feeds/*.xml"),
    ("not well-formed", "fail", "xml val feeds/news.xml"),
    ("3 months after 2026-08-31", "fail", "dateadd 2026-08-31 90d"),
    ("every weekday (no saturdays", "fail", "dateseq 2027-02-01 2027-02-28 > workdays.txt"),
    ("december 2026 lines", "fail", "dategrep '>2026-12-01 && <=2027-01-01' < backups.log"),
    ("down to the quarter hour", "fail", "dateround /15m < ticks.txt"),
    ("in weeks and days", "fail", "datediff 2027-01-04 2027-06-30"),
    ("pages 2 through 4 of report.pdf", "fail", "qpdf report.pdf --pages . 1-3 -- excerpt.pdf"),
    ("pages 2 through 4 of report.pdf", "pass", "pdfseparate -f 2 -l 4 report.pdf part-%d.pdf && pdfunite part-2.pdf part-3.pdf part-4.pdf excerpt.pdf"),
    ("merge cover.pdf, body.pdf", "fail", "qpdf --empty --pages *.pdf -- book.pdf"),
    ("merge cover.pdf, body.pdf", "pass", "pdfunite cover.pdf body.pdf 'appendix A.pdf' book.pdf"),
    ("rotate only page 3", "fail", "qpdf scan.pdf --rotate=+90 scan_fixed.pdf"),
    ("statement.pdf is password protected", "fail", "cp statement.pdf statement_open.pdf"),
    ("columns stay lined up", "fail", "pdftotext invoice.pdf invoice.txt"),
    ("render just the first page", "fail", "pdftoppm -png -r 150 -f 1 -l 1 slides.pdf cover"),
    ("pdfseparate pages 2 and 3", "fail", "pdfseparate forms.pdf form-%d.pdf"),
    ("only the text of page 3", "fail", "pdftotext manual.pdf -"),
    ("how many lines match refund", "fail", "pdfgrep -c refund *.pdf"),
    ("only on pages 2 to 3", "fail", "pdfgrep -n timeout spec.pdf"),
    ("exactly five digits", "fail", "pdfgrep -o 'INV-[0-9]+' batch.pdf"),
    ("gzip every .log in logs/", "fail", "parallel gzip ::: logs/*.log"),
    ("gzip every .log in logs/", "pass", "gzip -k logs/*.log"),
    ("rename each .text file", "fail", "parallel --dry-run mv {} {.}.md ::: drafts/*.text"),
    ("always exits with a non-zero status", "fail", "hyperfine -r 6 --export-csv flaky.csv ./flaky.sh"),
    ("benchmark ./build.sh with 4 timed runs", "fail", "hyperfine -r 4 -s 'rm -rf .cache' ./build.sh"),
    ("2 warmup runs, then 5 timed", "fail", "hyperfine -r 5 --export-markdown bench.md ./slow.sh ./fast.sh"),
    ("under src/? do not count the vendor", "fail", "tokei src"),
    ("only show Go and SQL", "fail", "tokei"),
    ("have a syntax error", "fail", "for f in src/*.js; do node \"$f\"; done"),
    ("bump the minor version", "fail", "npm version minor"),
    ("bump the minor version", "fail", "npm version patch --no-git-tag-version"),
]
out = []
exp = []
for i, (key, want, cmd) in enumerate(S):
    hits = [c for c in lib.CASES if key in c["request"]]
    assert len(hits) == 1, (key, len(hits))
    d = {"id": "sw-%04d" % (i + 1)}
    d.update({k: v for k, v in hits[0].items() if not k.startswith("_")})
    d["reference"] = cmd
    out.append(d)
    exp.append((d["id"], want, cmd))
open(SCRATCH + "/swaps.jsonl", "w").write("".join(json.dumps(d) + "\n" for d in out))
json.dump(exp, open(SCRATCH + "/swaps.expect", "w"))
print(len(out), "swapped cases")
