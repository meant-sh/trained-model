"""Cases for ripgrep, ack and sd."""
import gzip
import re

from lib import OUT, build, case, check, has, hasnt, keep, norx, q, rx, same, seteq


def gz(text):
    return gzip.compress(text.encode(), mtime=0)


# ---------------------------------------------------------------- ripgrep

files = {
    "src/main.c": "#include <stdio.h>\n// TODO: handle errors\nint main(void) { return 0; }\n",
    "src/util/strings.c": "/* TODO trim whitespace */\nchar *trim(char *s);\n",
    "src/util/math.c": "// todo later: overflow checks\nint add(int a, int b);\n",
    "src/README": "Sources for the tool.\n",
    "src/old notes.txt": "TODO ask Priya about the parser\n",
    "docs/plan.md": "- TODO write the plan\n",
    "TODO.txt": "TODO list lives here\n",
}
case(
    "ripgrep", True, "easy",
    "use ripgrep to list the files under src that contain TODO",
    build(files),
    "rg -l TODO src",
    check(OUT, seteq(["src/main.c", "src/util/strings.c", "src/old notes.txt"])),
    "reports",
    wrong="rg -li todo .",
    alt="grep -rl TODO src",
)

files = {
    ".env": "api_key=abc123\nregion=eu\n",
    "config/app.yml": "service:\n  api_key: from-env\n",
    ".config/tool.toml": "[auth]\napi_key = \"zzz\"\n",
    "notes.txt": "API_KEY rotation is due in June\n",
    "README.md": "# Service\n\nSee config/ for settings.\n",
}
case(
    "ripgrep", False, "easy",
    "grep this whole folder for api_key - hidden files too pls",
    build(files),
    "rg --hidden api_key",
    check(OUT, has(".env"), has("config/app.yml"), has(".config/tool.toml"), hasnt("notes.txt"), hasnt("README.md")),
    "reports",
    wrong="rg api_key",
    alt="grep -r api_key .",
    group="rg-hidden",
)

files = {
    ".gitignore": "build/\n*.log\n",
    "build/out.js": "const t = process.env.SECRET_TOKEN;\n",
    "debug.log": "loaded SECRET_TOKEN from env\n",
    ".ci/deploy.yml": "env:\n  SECRET_TOKEN: ${{ secrets.TOKEN }}\n",
    "src/auth.js": "export const token = process.env.SECRET_TOKEN;\n",
    "docs/guide.md": "Set the token before you deploy.\n",
}
case(
    "ripgrep", True, "medium",
    "Search every single file here for SECRET_TOKEN with ripgrep, including dotfiles and whatever .gitignore excludes.",
    "git init -q -b main\n" + build(files),
    "rg -uu SECRET_TOKEN",
    check(OUT, has("build/out.js"), has("debug.log"), has(".ci/deploy.yml"), has("src/auth.js"), hasnt("docs/guide.md")),
    "reports",
    wrong="rg --hidden SECRET_TOKEN",
    alt="rg --hidden --no-ignore SECRET_TOKEN",
    group="rg-hidden",
)

files = {
    ".gitignore": "dist/\nvendor/\n",
    "dist/bundle.js": "function a(){debugger;}\n",
    "vendor/lib.js": "// debugger statement left in\n",
    "src/app.js": "debugger;\nstart();\n",
    "src/clean.js": "start();\n",
    ".cache/tmp.js": "debugger;\n",
}
case(
    "ripgrep", True, "hard",
    "ripgrep keeps skipping my gitignored folders. find 'debugger' in the ignored files as well, but hidden files should still be left out",
    "git init -q -b main\n" + build(files),
    "rg --no-ignore debugger",
    check(OUT, has("dist/bundle.js"), has("vendor/lib.js"), has("src/app.js"), hasnt(".cache"), hasnt("clean.js")),
    "reports",
    wrong="rg -uu debugger",
    alt="rg -u debugger",
    group="rg-hidden",
)

files = {
    "app/client.py": "import requests\n\ndef get(url):\n    return requests.get(url)\n",
    "tools/fetch.py": "import sys\nimport requests\n",
    "app/server.py": "import flask\n",
    "README.md": "Run `import requests` in a shell to test the install.\n",
    "notes/setup.txt": "import requests fails on the old laptop\n",
}
case(
    "ripgrep", False, "medium",
    "show me the lines with 'import requests', python files only",
    build(files),
    "rg -t py 'import requests'",
    check(OUT, has("app/client.py"), has("tools/fetch.py"), hasnt("README.md"), hasnt("setup.txt"), hasnt("server.py")),
    "reports",
    wrong="rg 'import requests'",
    alt="grep -r --include='*.py' 'import requests' .",
    group="rg-type",
)

files = {
    "web/app.js": "const r = await fetch('/api');\n",
    "web/util.js": "export const get = (u) => fetch(u);\n",
    "web/api.ts": "return fetch(url, opts);\n",
    "docs/http.md": "Call fetch(url) and await the result.\n",
    "lib/net.py": "data = fetch(url)\n",
    "lib/prefetch.txt": "prefetched assets are listed here\n",
}
case(
    "ripgrep", False, "medium",
    "where is fetch( called outside of the javascript files?",
    build(files),
    "rg -T js -F 'fetch('",
    check(OUT, has("web/api.ts"), has("docs/http.md"), has("lib/net.py"), hasnt("app.js"), hasnt("util.js"), hasnt("prefetch.txt")),
    "reports",
    wrong="rg -F 'fetch('",
    alt="rg -F 'fetch(' -g '!*.js'",
    group="rg-type",
)

files = {
    "logs/app.log": "INFO start\nERROR db down\nERROR retry failed\nINFO ok\nERROR timeout\n",
    "logs/worker.log": "INFO job 1\nERROR job 2 crashed\n",
    "logs/db/query.log": "ERROR slow query\nWARN lock\nERROR deadlock\n",
    "logs/cron.log": "INFO ran\nerror count: 0\n",
    "other/x.log": "ERROR a\nERROR b\nERROR c\nERROR d\nERROR e\n",
}
case(
    "ripgrep", False, "easy",
    "how many ERROR lines does each file under logs/ have?",
    build(files),
    "rg -c ERROR logs",
    check(
        OUT,
        rx(r"logs/app\.log[:[:space:]]+3[[:space:]]*$"),
        rx(r"logs/worker\.log[:[:space:]]+1[[:space:]]*$"),
        rx(r"logs/db/query\.log[:[:space:]]+2[[:space:]]*$"),
        norx(r"cron\.log[:[:space:]]+[1-9]"),
        hasnt("x.log"),
    ),
    "reports",
    wrong="rg -ci error logs",
    alt="grep -rc ERROR logs",
)

case(
    "ripgrep", True, "hard",
    "the old logs in archive/ are gzipped. which of them mention OOM? use ripgrep",
    "mkdir -p archive\n"
    + build(
        {
            "archive/2024-01.log.gz": gz("boot\nkernel: OOM killer invoked\n"),
            "archive/2024-02.log.gz": gz("boot\nall quiet\n"),
            "archive/2024-03.log.gz": gz("OOM again at 03:12\n"),
            "archive/notes.txt": "rotated monthly, disk was full once in February\n",
        }
    ),
    "rg -z -l OOM archive",
    check(OUT, has("2024-01.log.gz"), has("2024-03.log.gz"), hasnt("2024-02.log.gz")),
    "reports",
    wrong="rg -l OOM archive",
    alt="zgrep -l OOM archive/*.gz",
)

# -------------------------------------------------------------------- ack

files = {
    "lib/auth.rb": "def login(user)\n  log 'attempt'\nend\n",
    "lib/store.rb": "catalog = load_catalog\nputs catalog.size\n",
    "lib/util/trace.rb": "def trace(msg)\n  log(msg)\nend\n",
    "lib/blog.rb": "blog = Blog.new\n",
    "bin/run": "log start\n",
}
case(
    "ack", True, "easy",
    "ack for the whole word log in lib, not login or catalog",
    build(files),
    "ack -w log lib",
    check(OUT, has("log 'attempt'"), has("log(msg)"), hasnt("login(user)"), hasnt("catalog"), hasnt("Blog.new"), hasnt("log start")),
    "reports",
    wrong="ack log lib",
    alt="grep -rw log lib",
)

files = {
    "app.rb": "require_relative 'lib/helper'\n",
    "lib/helper.rb": "require_relative 'util'\nmodule Helper; end\n",
    "lib/util.rb": "module Util; end\n",
    "README.md": "Files load each other with require_relative.\n",
    "notes.txt": "todo: replace require_relative with zeitwerk\n",
    "script.py": "# python has no require_relative\n",
}
case(
    "ack", True, "easy",
    "Could you search only the Ruby files for require_relative, using ack?",
    build(files),
    "ack --ruby require_relative",
    check(OUT, has("app.rb"), has("lib/helper.rb"), hasnt("README.md"), hasnt("notes.txt"), hasnt("script.py"), hasnt("util.rb")),
    "reports",
    wrong="ack require_relative",
    alt="ack -t ruby require_relative",
)

files = {
    "tool.py": "import os\nprint(os.getcwd())\n",
    "pkg/core.py": "VALUE = 1\n",
    "bin/deploy": "#!/usr/bin/env python3\nprint('deploying')\n",
    "bin/backup": "#!/bin/sh\necho backing up\n",
    "notes.py.txt": "notes about the python port\n",
    "pkg/data.json": "{\"python\": true}\n",
}
case(
    "ack", True, "hard",
    "which files in here does ack treat as python? list them",
    build(files),
    "ack -f --python",
    check(OUT, seteq(["tool.py", "pkg/core.py", "bin/deploy"])),
    "reports",
    wrong="ack -f",
    alt="ack -f -t python",
)

files = {
    "CHANGELOG.md": "# Changelog\n\n## v2.10.3\n- fix crash on empty input (rev12)\n\n## v2.10.2\n- docs for v3 planning\n- bump libfoo to 2.1.1\n\n## v2.9.0\n- first release since v1.0.0\n",
    "CHANGELOG.old.md": "## v0.9.9\n",
}
case(
    "ack", False, "medium",
    "print just the version numbers of the form v2.10.3 from CHANGELOG.md, one per line, nothing else",
    build(files),
    "ack -o 'v\\d+\\.\\d+\\.\\d+' CHANGELOG.md",
    check(OUT, seteq(["v2.10.3", "v2.10.2", "v2.9.0", "v1.0.0"])),
    "reports",
    wrong="ack 'v\\d+\\.\\d+\\.\\d+' CHANGELOG.md",
    alt="grep -oE 'v[0-9]+\\.[0-9]+\\.[0-9]+' CHANGELOG.md",
)

files = {
    "notes/a.md": "FIXME: wrong total\n",
    "notes/b.txt": "Fixme before friday\n",
    "notes/sub/c.md": "small fixme here\n",
    "notes/d.md": "please fix me later\n",
    "todo.md": "FIXME top level\n",
}
case(
    "ack", False, "medium",
    "names of the files under notes/ that contain fixme in any mix of upper and lower case",
    build(files),
    "ack -il fixme notes",
    check(OUT, seteq(["notes/a.md", "notes/b.txt", "notes/sub/c.md"])),
    "reports",
    wrong="ack -l fixme notes",
    alt="grep -rli fixme notes",
)

files = {
    "pkg/store_test.go": "package pkg\n",
    "pkg/store.go": "package pkg\n",
    "cmd/main_test.go": "package main\n",
    "cmd/test.go": "package main\n",
    "testdata/my_test.gox": "fixture\n",
    "docs/go_testing.md": "how we write _test.go files\n",
}
case(
    "ack", False, "medium",
    "I am looking for all files with name ending _test.go, in any subfolder. Please list them",
    build(files),
    "ack -g '_test\\.go$'",
    check(OUT, seteq(["pkg/store_test.go", "cmd/main_test.go"])),
    "reports",
    wrong="ack -g test",
    alt="find . -name '*_test.go'",
)

# --------------------------------------------------------------------- sd

files = {
    "cart.js": "const first = price[0];\nconst total = price0 + price[0] * qty;\nconst all = prices[0];\n",
    "cart.test.js": "expect(price[0]).toBe(5);\n",
}
case(
    "sd", True, "medium",
    "replace the literal text price[0] with price.first in cart.js using sd",
    build(files),
    "sd -F 'price[0]' 'price.first' cart.js",
    check(same("cart.js", files["cart.js"].replace("price[0]", "price.first")), keep(files, "cart.test.js")),
    "changes",
    wrong="sd 'price[0]' 'price.first' cart.js",
    alt="sd 'price\\[0\\]' 'price.first' cart.js",
)

files = {
    "authors.txt": "Hopper, Grace\nLovelace, Ada\n# emeritus\nRitchie, Dennis\nLiskov, Barbara\n",
    "authors-2019.txt": "Knuth, Donald\n",
}
case(
    "sd", False, "medium",
    "authors.txt has lines like 'Hopper, Grace'. flip them so they read 'Grace Hopper', in the file itself",
    build(files),
    "sd '^(\\w+), (\\w+)$' '$2 $1' authors.txt",
    check(
        same("authors.txt", "Grace Hopper\nAda Lovelace\n# emeritus\nDennis Ritchie\nBarbara Liskov\n"),
        keep(files, "authors-2019.txt"),
    ),
    "changes",
    wrong="sd '(\\w+), (\\w+)' '$1 $2' authors.txt",
    alt="sed -E -i '' 's/^([A-Za-z]+), ([A-Za-z]+)$/\\2 \\1/' authors.txt",
)

files = {
    "db.conf": "host = db1\ncharset = utf8\ncollation = utf8_general_ci\n",
    "db.conf.dist": "charset = utf8\n",
}
case(
    "sd", False, "easy",
    "show me what replacing utf8 with utf8mb4 in db.conf would give, but dont change the file yet",
    build(files),
    "sd -p utf8 utf8mb4 db.conf",
    check(OUT, has("charset = utf8mb4"), has("utf8mb4_general_ci"), keep(files, "db.conf", "db.conf.dist")),
    "reports",
    wrong="sd utf8 utf8mb4 db.conf",
    alt="sed 's/utf8/utf8mb4/g' db.conf",
)

files = {
    "schedule.txt": "Mon: standup\nTue: TBD\nWed: TBD and TBD\nThu: retro\nFri: TBD\n",
    "schedule-draft.txt": "Mon: TBD\n",
}
case(
    "sd", True, "hard",
    "with sd, replace only the very first TBD in schedule.txt with Friday and leave all the later ones",
    build(files),
    "sd -A -n 1 TBD Friday schedule.txt",
    check(
        same("schedule.txt", "Mon: standup\nTue: Friday\nWed: TBD and TBD\nThu: retro\nFri: TBD\n"),
        keep(files, "schedule-draft.txt"),
    ),
    "changes",
    wrong="sd -n 1 TBD Friday schedule.txt",
    alt="gsed -i '0,/TBD/s//Friday/' schedule.txt",
)

files = {
    "model.py": "id = row[0]\nidle = False\nvalid = check(id)\nprint(id, idle, valid)\n",
    "model_test.py": "id = 7\n",
}
case(
    "sd", False, "medium",
    "rename the variable id to user_id in model.py. whole word only, so idle and valid stay as they are",
    build(files),
    "sd -f w id user_id model.py",
    check(
        same("model.py", "user_id = row[0]\nidle = False\nvalid = check(user_id)\nprint(user_id, idle, valid)\n"),
        keep(files, "model_test.py"),
    ),
    "changes",
    wrong="sd id user_id model.py",
    alt="sd '\\bid\\b' user_id model.py",
)

essay = "# Draft\n\n\n\nFirst paragraph.\n\nSecond paragraph.\n\n\nThird paragraph.\n\n\n\n\nEnd.\n"
files = {"essay.md": essay, "essay-v1.md": "Old.\n\n\n\nOlder.\n"}
case(
    "sd", False, "hard",
    "essay.md has big gaps in it. wherever there are two or more blank lines in a row, leave exactly one blank line. edit the file",
    build(files),
    "sd -A '\\n{3,}' '\\n\\n' essay.md",
    check(same("essay.md", re.sub(r"\n{3,}", "\n\n", essay)), keep(files, "essay-v1.md")),
    "changes",
    wrong="sd '\\n{3,}' '\\n\\n' essay.md",
    alt="cat -s essay.md > essay.tmp && mv essay.tmp essay.md",
)
