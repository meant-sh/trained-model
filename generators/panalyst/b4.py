from lib import *

# 76
case("measure", "biggest file under data, any depth?",
     "mkdir -p data/raw/2023\nhead -c 2000 /dev/zero > data/a.csv\nhead -c 9000 /dev/zero > data/raw/big_dump.json\nhead -c 5000 /dev/zero > data/raw/2023/mid.csv\n",
     "find data -type f -exec ls -lS {} + | head -n 1",
     "has big_dump.json && hasnt mid.csv && hasnt a.csv", "reports",
     "ls -lS data | head -n 2", "find data -type f -exec stat -f '%z %N' {} + | sort -rn | head -n 1")

# 77
case("notes", "copy all the pdfs from downloads into papers/2024 but don't overwrite any that are already there",
     f("downloads/smith2020.pdf", "%PDF-1.4 smith fresh") + f("downloads/lee et al 2022.pdf", "%PDF-1.4 lee") + f("downloads/notes.txt", "n")
     + f("papers/2024/smith2020.pdf", "%PDF-1.4 smith with my annotations"),
     "cp -n downloads/*.pdf papers/2024/",
     '[[ "$(<"papers/2024/lee et al 2022.pdf")" == "%PDF-1.4 lee" ]] && same_except "./papers/2024/lee et al 2022.pdf"', "changes",
     "cp downloads/*.pdf papers/2024/",
     'for f in downloads/*.pdf; do [[ -e "papers/2024/${f:t}" ]] || cp "$f" papers/2024/; done')

# 78
case("archive", "pack the notebooks folder into notebooks.tgz but leave out the .ipynb_checkpoints directories",
     f("notebooks/eda.ipynb", "{}") + f("notebooks/.ipynb_checkpoints/eda-checkpoint.ipynb", "{}")
     + f("notebooks/models/fit.ipynb", "{}") + f("notebooks/models/.ipynb_checkpoints/fit-checkpoint.ipynb", "{}"),
     "tar -czf notebooks.tgz --exclude '.ipynb_checkpoints' notebooks",
     'l=$(tar -tzf notebooks.tgz); [[ "$l" == *notebooks/eda.ipynb* && "$l" == *notebooks/models/fit.ipynb* && "$l" != *checkpoint* ]] && same_except ./notebooks.tgz',
     "changes",
     "tar -czf notebooks.tgz notebooks", "tar --exclude='.ipynb_checkpoints' -czf notebooks.tgz notebooks")

# 79
setup = ""
for m in ("06", "07", "08", "09", "10"):
    setup += f(f"export_2024-{m}.csv", f"m\n{m}\n")
setup += f("export_2023-08.csv", "m\nold\n") + f("export_2024-07.json", "{}") + f("archive/2024-Q2/export_2024-05.csv", "m\n05\n")
case("archive", "move the Q3 exports (export_2024-07.csv, export_2024-08.csv, export_2024-09.csv) into archive/2024-Q3/, the folder isn't there yet",
     setup,
     "mkdir -p archive/2024-Q3 && mv export_2024-0[7-9].csv archive/2024-Q3/",
     '[[ "$(cat archive/2024-Q3/export_2024-07.csv archive/2024-Q3/export_2024-08.csv archive/2024-Q3/export_2024-09.csv)" == "$(print -l m 07 m 08 m 09)" ]] && '
     '[[ ! -e export_2024-07.csv && ! -e export_2024-09.csv ]] && same_except ./export_2024-07.csv ./export_2024-08.csv ./export_2024-09.csv ./archive/2024-Q3/',
     "changes",
     "mkdir -p archive/2024-Q3 && mv export_2024-*.csv archive/2024-Q3/",
     "mkdir -p archive/2024-Q3 && mv export_2024-07.csv export_2024-08.csv export_2024-09.csv archive/2024-Q3")

# 80
case("cleanup", "delete the .tmp files in this folder only, not the ones in subfolders",
     f("a.tmp", "x") + f("scratch 2.tmp", "y") + f("notes.tmp.txt", "keep") + f("data.csv", "a\n1") + f("sub/keep.tmp", "z"),
     "rm *.tmp",
     '[[ ! -e a.tmp && ! -e "scratch 2.tmp" ]] && same_except ./a.tmp "./scratch 2.tmp"', "changes",
     "find . -name '*.tmp' -delete", "find . -maxdepth 1 -name '*.tmp' -delete")

# 81
case("cleanup", "remove every .ipynb_checkpoints folder anywhere under this project",
     f(".ipynb_checkpoints/top-checkpoint.ipynb", "{}") + f("nb/.ipynb_checkpoints/a-checkpoint.ipynb", "{}")
     + f("nb/deep/.ipynb_checkpoints/b-checkpoint.ipynb", "{}") + f("nb/a.ipynb", "{}") + f("nb/deep/b.ipynb", "{}")
     + f("checkpoints.txt", "model checkpoints live on the cluster"),
     "find . -type d -name '.ipynb_checkpoints' -prune -exec rm -rf {} +",
     '[[ -z "$(find . -name .ipynb_checkpoints)" ]] && same_except ./.ipynb_checkpoints/ ./nb/.ipynb_checkpoints/ ./nb/deep/.ipynb_checkpoints/',
     "changes",
     "rm -rf .ipynb_checkpoints", "find . -name .ipynb_checkpoints -type d -prune -exec rm -r {} \\;")

# 82
setup = "mkdir scratch\n"
for name, days in (("tmp_a.csv", 45), ("tmp_b.csv", 40), ("tmp_new.csv", 2), ("keep_old.csv", 60), ("tmp_old.json", 50)):
    setup += f"echo {name} > scratch/{name}\ntouch -t $(date -v-{days}d +%Y%m%d%H%M) scratch/{name}\n"
case("cleanup", "in scratch, delete the tmp_*.csv files that haven't been modified in over 30 days",
     setup,
     "find scratch -name 'tmp_*.csv' -mtime +30 -delete",
     "[[ ! -e scratch/tmp_a.csv && ! -e scratch/tmp_b.csv ]] && same_except ./scratch/tmp_a.csv ./scratch/tmp_b.csv", "changes",
     "rm scratch/tmp_*.csv", "find scratch -type f -name 'tmp_*.csv' -mtime +30 -exec rm {} +")

# 83
setup = "mkdir -p staging/sub\n"
for name, t in (("load_jan.csv", "202401150900"), ("load_feb.csv", "202402282330"), ("load_mar.csv", "202403011200"),
                ("load_apr.csv", "202404100800"), ("sub/old.csv", "202401010000")):
    setup += f"echo {name} > staging/{name}\ntouch -t {t} staging/{name}\n"
case("cleanup", "delete every file in staging or its subfolders that was last modified before March 1 2024",
     setup,
     "find staging -type f ! -newermt '2024-03-01' -delete",
     "[[ ! -e staging/load_jan.csv && ! -e staging/load_feb.csv && ! -e staging/sub/old.csv ]] && same_except ./staging/load_jan.csv ./staging/load_feb.csv ./staging/sub/old.csv",
     "changes",
     "find staging -type f -mtime +30 -delete", "find staging -type f ! -newermt '2024-03-01 00:00:00' -exec rm {} +")

# 84
case("cleanup", "clear everything inside output, the folder itself should stay",
     f("output/fig1.png", "png") + f("output/run.log", "log") + f("output/tables/t1.csv", "a\n1") + f("outputs_final/keep.txt", "keep"),
     "rm -rf output/*",
     '[[ -d output && -z "$(ls -A output)" ]] && same_except ./output/', "changes",
     "rm -rf output", "find output -mindepth 1 -delete")

# 85
case("cleanup", "delete the empty (zero byte) files under exports, subfolders included. don't remove any folders",
     f("exports/a.csv", "a\n1") + f("exports/2023/d.csv", "a\n2") + "mkdir exports/emptydir\n: > exports/b.csv\n: > exports/2023/c.csv\n",
     "find exports -type f -empty -delete",
     "[[ ! -e exports/b.csv && ! -e exports/2023/c.csv && -d exports/emptydir ]] && same_except ./exports/b.csv ./exports/2023/c.csv", "changes",
     "find exports -empty -delete", "find exports -type f -size 0 -exec rm {} +")

# 86
case("rename", "the .CSV extensions here should be lowercase .csv, rename them (leave the rest of each name alone)",
     f("Report_Q1.CSV", "r") + f("data.CSV", "d") + f("Survey Two.CSV", "s") + f("other.csv", "o") + f("backup.CSV.bak", "b"),
     'for f in *.CSV; do mv "$f" "${f%.CSV}.csv"; done',
     'l=$(ls); for n in Report_Q1.csv data.csv "Survey Two.csv" other.csv backup.CSV.bak; do print -r -- "$l" | grep -qxF -- "$n" || exit 1; done; '
     '[[ $(print -r -- "$l" | wc -l) -eq 5 && "$(<Report_Q1.csv)" == r && "$(<"Survey Two.csv")" == s && "$(<other.csv)" == o ]]',
     "changes",
     'for f in *.CSV; do mv "$f" "${f:l}"; done', 'for f in *.CSV; do mv "$f" "${f:r}.csv"; done')

# 87
case("rename", "replace the spaces in the file names in inbox with underscores",
     f("inbox/jan export.csv", "j") + f("inbox/feb export final.csv", "f") + f("inbox/ok_file.csv", "o") + f("jan export.csv", "outside"),
     "for f in inbox/*' '*; do mv \"$f\" \"${f// /_}\"; done",
     '[[ "$(<inbox/jan_export.csv)" == j && "$(<inbox/feb_export_final.csv)" == f ]] && [[ $(ls inbox | wc -l) -eq 3 ]] && '
     'same_except "./inbox/jan export.csv" "./inbox/feb export final.csv" ./inbox/jan_export.csv ./inbox/feb_export_final.csv',
     "changes",
     'for f in inbox/*; do mv "$f" "${f/ /_}"; done',
     'cd inbox && for f in *\\ *; do mv -- "$f" "$(echo "$f" | tr \' \' \'_\')"; done')

# 88
setup = "git init -q -b main\necho '{\"v\":1}' > report.ipynb\necho 'x=1' > draft.py\ngit add -A\n" + commit("Add report", "2024-06-03T09:00:00")
setup += "echo '{\"v\":2}' > report.ipynb\necho 'x=2' > draft.py\ngit add draft.py\necho idea > scratch.txt\n"
case("git", "commit only report.ipynb with the message Update Q2 charts. I have other things staged that aren't ready, leave them staged",
     setup,
     "git commit -m 'Update Q2 charts' report.ipynb",
     '[[ "$(git log -1 --format=%s)" == "Update Q2 charts" && "$(git show --name-only --format= HEAD)" == report.ipynb && $(git rev-list --count HEAD) -eq 2 ]] && '
     'git diff --cached --name-only | grep -qx draft.py && same_except',
     "changes",
     "git commit -q -am 'Update Q2 charts'", "git commit -q -m 'Update Q2 charts' --only report.ipynb")

# 89
setup = "git init -q -b main\nprint 'extract\\nload' > etl.sh\ngit add -A\n" + commit("First etl", "2024-01-10T09:00:00") + "git tag v1.0\n"
setup += "print 'extract\\ntransform\\nload' > etl.sh\ngit add -A\n" + commit("Add transform step", "2024-02-10T09:00:00")
setup += "print 'extract\\ntransform\\nload\\nnotify' > etl.sh\n"
case("git", "Can you show me what etl.sh looked like at the v1.0 tag? Just print it, don't change my copy.",
     setup,
     "git show v1.0:etl.sh",
     '[[ "$(<$O)" == "$(print -l extract load)" ]] && same_except && [[ "$(git branch --show-current)" == main ]]', "reports",
     "git checkout -q v1.0 -- etl.sh && cat etl.sh", "git cat-file -p v1.0:etl.sh")

# 90
setup = "git init -q -b main\necho 'step_a()' > pipeline.py\necho 'k: 1' > config.yaml\ngit add -A\n" + commit("Pipeline v1", "2024-01-10T09:00:00")
setup += "echo 'step_a(); step_b()' > pipeline.py\ngit add -A\n" + commit("Pipeline v2", "2024-02-10T09:00:00") + "git tag release-2\n"
setup += "echo 'step_a(); step_b(); step_c()' > pipeline.py\ngit add -A\n" + commit("Pipeline v3", "2024-03-10T09:00:00")
setup += "echo 'k: 2' > config.yaml\nmkdir -p \"$HOME/.expected\"\ngit rev-parse HEAD > \"$HOME/.expected/head\"\n"
case("git", "put pipeline.py back to the version from tag release-2, overwrite what's there now. stay on main",
     setup,
     "git restore --source release-2 pipeline.py",
     '[[ "$(<pipeline.py)" == "step_a(); step_b()" && "$(git branch --show-current)" == main && "$(git rev-parse HEAD)" == "$(<$HOME/.expected/head)" ]] && same_except ./pipeline.py',
     "changes",
     "git checkout -q release-2", "git checkout -q release-2 -- pipeline.py")

# 91
setup = "git init -q -b main\necho 'old()' > old_cleaning.py\necho 'new()' > cleaning.py\ngit add -A\n" + commit("Add cleaning scripts", "2024-01-08T09:00:00")
setup += "echo 'old(); # tidy' > old_cleaning.py\ngit add -A\n" + commit("Refactor helper names", "2024-01-15T09:00:00")
setup += "git rm -q old_cleaning.py\n" + commit("Drop legacy script", "2024-02-01T09:00:00")
setup += "echo 'test()' > test_cleaning.py\ngit add -A\n" + commit("Add tests", "2024-02-05T09:00:00")
case("git", "which commit deleted old_cleaning.py?",
     setup,
     "git log --diff-filter=D --oneline -- old_cleaning.py",
     '{ has "Drop legacy script" || has "$(git rev-parse --short=7 HEAD~1)" } && hasnt "Add cleaning" && hasnt Refactor && hasnt "$(git rev-parse --short=7 HEAD~2)" && hasnt "Add tests"',
     "reports",
     "git log --oneline -- old_cleaning.py", "git rev-list -n 1 HEAD -- old_cleaning.py")

# 92
setup = "git init -q -b main\nmkdir results src\necho 'r1' > results/run1.csv\necho 'r2' > results/run2.csv\necho 'a()' > src/a.py\ngit add -A\n"
setup += commit("Add analysis and results", "2024-05-01T09:00:00")
case("git", "stop tracking the results folder in git but keep the files on disk",
     setup,
     "git rm -r --cached results",
     '[[ -z "$(git ls-files results)" ]] && git ls-files | grep -qx src/a.py && same_except', "changes",
     "git rm -rq results", "git rm -r -q --cached results/")

# 93
setup = "git init -q -b main\n"
for i, who in enumerate(["Dana Fox", "Lee Park", "Dana Fox", "Sam Tester", "Lee Park", "Dana Fox"], 1):
    setup += f"echo {i} > f{i}.txt\ngit add -A\nGIT_AUTHOR_NAME='{who}' " + commit(f"Change {i}", f"2024-03-{i:02d}T09:00:00")
case("git", "commit counts by author for this repo",
     setup,
     "git shortlog -sn HEAD",
     "pair 'Dana Fox' 3 && pair 'Lee Park' 2 && pair 'Sam Tester' 1", "reports",
     "git log --oneline | wc -l", "git log --format=%an | sort | uniq -c | sort -rn")

# 94
setup = "git init -q -b main\necho 'load()' > loader.py\necho 'n: 1' > params.yaml\ngit add -A\n" + commit("Add loader", "2024-04-01T09:00:00")
setup += "echo 'load(); cache()' > loader.py\ngit add -A\n" + commit("WIP caching", "2024-04-02T09:00:00") + "echo 'n: 5' > params.yaml\n"
case("git", "I commited too early. take back the last commit, but my changes must stay in the files",
     setup,
     "git reset --soft HEAD~1",
     '[[ "$(git log -1 --format=%s)" == "Add loader" ]] && same_except', "changes",
     "git reset -q --hard HEAD~1", "git reset -q HEAD~1")

# 95
setup = "git init -q -b main\n"
for i, (msg, body) in enumerate([("Handle outlier rows in clean step", "clip()"), ("Add summary table", "clip(); table()"),
                                 ("Tighten outlier threshold", "clip(3); table()"), ("Update README", "clip(3); table() # docs")], 1):
    setup += f"echo '{body}' > stats.py\ngit add -A\n" + commit(msg, f"2024-05-{i:02d}T09:00:00")
case("git", "list the commits whose message mentions outlier",
     setup,
     "git log --oneline --grep=outlier",
     "has 'Handle outlier rows' && has 'Tighten outlier threshold' && nlines 2", "reports",
     "git log --oneline -S outlier", "git log --grep outlier --format=%s")

# 96
setup = "git init -q -b main\n"
for i, (msg, body) in enumerate([("Add normalisation", "x = zscore(x)"), ("Fix typo after zscore review", "x = zscore(x)  # normalise"),
                                 ("Add plots", "x = zscore(x)  # normalise\nplot(x)"), ("Switch to robust scaling", "x = robust(x)\nplot(x)")], 1):
    setup += f"print -r -- '{body}' > norm.py\ngit add -A\n" + commit(msg, f"2024-06-{i:02d}T09:00:00")
case("git", "which commits added or removed the text zscore in the code itself (not in the commit message)?",
     setup,
     "git log --oneline -S zscore",
     "has 'Add normalisation' && has 'Switch to robust scaling' && nlines 2", "reports",
     "git log --oneline --grep=zscore", "git log -S zscore --format='%h %s'")

# 97
case("sqlite", "study.db is a sqlite file, which tables does it have",
     "sqlite3 study.db 'create table participants(id integer, age integer); create table sessions(id integer, pid integer); create table responses(sid integer, q text, a text);'\n",
     "sqlite3 study.db .tables",
     "has participants && has sessions && has responses", "reports",
     "ls -l study.db", "sqlite3 study.db \"select name from sqlite_master where type='table'\"")

# 98
case("sqlite", "dump the responses table from survey.sqlite to responses.csv, with a header row",
     "sqlite3 survey.sqlite \"create table responses(id integer, wave text, score real); insert into responses values (1,'w1',3.5),(2,'w1',4.0),(3,'w2',2.5); create table meta(k text, v text); insert into meta values ('owner','lab');\"\n"
     + exp("r", "id,wave,score\n1,w1,3.5\n2,w1,4.0\n3,w2,2.5"),
     "sqlite3 -csv -header survey.sqlite 'select * from responses' > responses.csv",
     '[[ "$(tr -d \'"\\r\' < responses.csv)" == "$(<$HOME/.expected/r)" ]] && same_except ./responses.csv', "changes",
     "sqlite3 -csv survey.sqlite 'select * from responses' > responses.csv",
     "sqlite3 survey.sqlite -cmd '.headers on' -cmd '.mode csv' 'select * from responses' > responses.csv")

# 99
case("sqlite", "load measurements.csv into a new table called measurements in lab.db (first line is the column names)",
     "sqlite3 lab.db \"create table samples(id text, site text); insert into samples values ('s1','north'),('s2','south');\"\n"
     + f("measurements.csv", "sample,value\ns1,10\ns1,12\ns2,7\ns2,11\n"),
     "sqlite3 lab.db '.import --csv measurements.csv measurements'",
     '[[ "$(sqlite3 lab.db \'select count(*), sum(value) from measurements\')" == "4|40" && "$(sqlite3 lab.db \'select count(*) from samples\')" == 2 ]] && same_except ./lab.db',
     "changes",
     "sqlite3 lab.db '.import measurements.csv measurements'", "sqlite3 lab.db '.mode csv' '.import measurements.csv measurements'")

# 100
case("notes", "which of my notes mention attrition, upper or lower case? the notes are the .txt and .md files under notes/, any depth",
     f("notes/2024-01-kickoff.md", "# Kickoff\nAttrition was 18% in wave 2.\n") + f("notes/ideas.txt", "model attrition with a hazard model\n")
     + f("notes/todo.txt", "email the panel vendor\n") + f("notes/refs/reading.md", "- paper on panel attrition\n")
     + f("notes/data.csv", "metric,value\nattrition,0.18\n"),
     "grep -rli --include='*.txt' --include='*.md' 'attrition' notes",
     "lines_are notes/2024-01-kickoff.md notes/ideas.txt notes/refs/reading.md", "reports",
     "grep -rl attrition notes", "find notes \\( -name '*.txt' -o -name '*.md' \\) -exec grep -li attrition {} +")
