"""Write the curl cases about where the output goes.

Usage: python3 gen.py
Writes cases/train/curlout.jsonl, and beside this script wrong.jsonl (each
case with a plausible wrong answer as its reference) and alt.jsonl (each case
with another right answer as its reference). try_answers.py runs those two.
"""

import json
import os
import re
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(REPO, "cases", "train", "curlout.jsonl")

# Dates for touch -t, used in turn so every file gets a fixed one.
DATES = ["202509141120", "202510030845", "202511211730", "202512020910", "202601151030",
         "202602080615", "202603191445", "202604271200", "202605051955", "202606120705"]

# Lines that fill out the files. Only the checks read them.
WORDS = ["amber", "birch", "cobalt", "dune", "ember", "fjord", "garnet", "harbor", "indigo", "juniper",
         "kelp", "lumen", "moss", "nectar", "onyx", "pine", "quartz", "reed", "slate", "tundra"]


def q(text):
    """Quote a word for zsh when it has a character the shell would act on."""
    if re.fullmatch(r"[A-Za-z0-9_./:@%+,-][A-Za-z0-9_./:@%+,=-]*", text):
        return text
    return "'" + text.replace("'", "'\\''") + "'"


def remote_name(url):
    """The file name curl -O would use: the last part of the path, without the query."""
    return urllib.parse.urlsplit(url).path.rsplit("/", 1)[-1]


def lines(label, seed, count):
    """Some fixed lines of text that differ for each label and seed."""
    start = sum(ord(c) for c in label) + seed
    return "".join("%s %d %s\n" % (WORDS[(start + i * 7) % len(WORDS)], (start * 3 + i * 11) % 97, label)
                   for i in range(count))


def served_text(url):
    """What the server answers for a URL."""
    return "# served by %s\n" % url + lines(remote_name(url), 1, 4 + len(url) % 4)


def local_text(name, seed=5):
    """What a file in the folder holds before the command runs."""
    return "# local %s, my own edits\n" % name + lines(name, seed, 3 + len(name) % 3)


class Case:
    """Collects the parts of one case and writes its setup, check and http key."""

    def __init__(self, category, kind, request):
        self.category = category
        self.kind = kind
        self.request = request
        self.files = {}        # path in the work folder -> contents before the command
        self.dirs = []         # folders in the work folder before the command
        self.served = []       # (url, name of the body file under .expected/get)
        self.redirects = []    # (url it is asked at, url it redirects to)
        self.want = {}         # path in the work folder -> contents after the command
        self.replaced = set()  # files the right command overwrites
        self.new_top = set()   # entries the right command adds to the work folder
        self.extra_setup = []
        self.extra_check = []
        self.stdout = None     # expected output for a case that prints
        self.strip_quotes = False

    def serve(self, url, text=None):
        """Have the server answer the URL with the text. Returns the text."""
        text = served_text(url) if text is None else text
        name = "r%d" % (len(self.served) + 1)
        self.served.append((url, name, text))
        return text

    def keep_remote_names(self, urls):
        """Put a file worth keeping where a wrong -O would write."""
        for url in urls:
            self.files.setdefault(remote_name(url), local_text(remote_name(url)))

    def extras(self, names):
        for name in names:
            if name.endswith("/"):
                self.dirs.append(name.rstrip("/"))
            else:
                self.files.setdefault(name, local_text(name, 9))

    def setup(self):
        out = ['mkdir -p "$HOME/.expected/get" "$HOME/.expected/want" "$HOME/.keep"']
        for folder in self.dirs:
            out.append("mkdir -p " + q(folder))
        for number, (path, text) in enumerate(sorted(self.files.items())):
            if "/" in path:
                out.append("mkdir -p " + q(os.path.dirname(path)))
            out.append("cat > %s <<'MEANT_EOF'\n%sMEANT_EOF" % (q(path), text))
            out.append("touch -t %s %s" % (DATES[(number + len(self.request)) % len(DATES)], q(path)))
        for _url, name, text in self.served:
            if text is not None:
                out.append("cat > \"$HOME/.expected/get/%s\" <<'MEANT_EOF'\n%sMEANT_EOF" % (name, text))
        for number, (path, text) in enumerate(sorted(self.want.items())):
            out.append("cat > \"$HOME/.expected/want/w%d\" <<'MEANT_EOF'\n%sMEANT_EOF" % (number, text))
        out.extend(self.extra_setup)
        # A copy of the folder as it starts, so the check can tell what changed.
        out.append('cp -Rp . "$HOME/.keep"')
        listing = sorted(self.top_level() | self.new_top, key=lambda name: name.encode())
        out.append("cat > \"$HOME/.expected/ls\" <<'MEANT_EOF'\n%s\nMEANT_EOF" % "\n".join(listing))
        if self.stdout is not None:
            out.append("cat > \"$HOME/.expected/out\" <<'MEANT_EOF'\n%sMEANT_EOF" % self.stdout)
        return "\n".join(out) + "\n"

    def top_level(self):
        names = set(path.split("/")[0] for path in self.files)
        names.update(folder.split("/")[0] for folder in self.dirs)
        return names

    def check(self):
        out = []
        for number, (path, _text) in enumerate(sorted(self.want.items())):
            out.append('cmp -s %s "$HOME/.expected/want/w%d" || exit 1' % (q(path), number))
        out.extend(self.extra_check)
        # Every file the request did not name is as it was.
        for path in sorted(self.files):
            if path not in self.replaced:
                out.append('cmp -s %s "$HOME/.keep/"%s || exit 1' % (q(path), q(path)))
        # Nothing was saved under another name in this folder.
        out.append('diff -q <(ls -A | LC_ALL=C sort) "$HOME/.expected/ls" >/dev/null || exit 1')
        if self.stdout is not None:
            # Compare what was printed, without spacing at the line ends, empty lines or JSON quotes.
            strip = " | tr -d '\"'" if self.strip_quotes else ""
            out.append("diff -q <(sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//' \"$MEANT_STDOUT\""
                       + strip + " | grep -v '^$') \"$HOME/.expected/out\" >/dev/null || exit 1")
        out.append("exit 0")
        return "\n".join(out) + "\n"

    def http(self):
        routes = []
        for asked, target in self.redirects:
            parts = urllib.parse.urlsplit(asked)
            routes.append({"method": "GET", "host": parts.hostname, "path": parts.path, "redirect": target})
        for url, name, _text in self.served:
            parts = urllib.parse.urlsplit(url)
            routes.append({"method": "GET", "host": parts.hostname, "path": parts.path,
                           "body_file": ".expected/get/" + name})
            # A neighbour a careless path would hit: the checksum that sits beside the file.
            routes.append({"method": "GET", "host": parts.hostname, "path": parts.path + ".sha256",
                           "body": "0f3a9c  %s\n" % remote_name(url)})
        return {"routes": routes}


def params_check(url):
    """A check line that the query string of the URL reached the server."""
    parts = urllib.parse.urlsplit(url)
    wanted = urllib.parse.parse_qs(parts.query)
    test = " and ".join(".params[%s] == %s" % (json.dumps(k), json.dumps(v)) for k, v in sorted(wanted.items()))
    return "jq -e -s 'any(.[]; .path == %s and %s)' \"$MEANT_HTTP_LOG\" >/dev/null || exit 1" % (
        json.dumps(parts.path), test)


CASES = {key: [] for key in "ABCDEFG"}


def add(key, case, reference, wrong, alt):
    case.reference, case.wrong, case.alt = reference, wrong, alt
    CASES[key].append(case)


def save_as(request, url, name, extras=(), redirect_to=None):
    """Kind A: one URL under a name the request gives."""
    case = Case("save-as", "changes", request)
    if redirect_to:
        case.redirects.append((url, redirect_to))
        case.want[name] = case.serve(redirect_to)
    else:
        case.want[name] = case.serve(url)
    case.keep_remote_names([url])
    case.extras(extras)
    case.new_top.add(name)
    if "?" in url:
        case.extra_check.append(params_check(url))
    add("A", case,
        "curl -fL -o %s %s" % (q(name), q(url)),
        "curl -fLO %s -o %s" % (q(url), q(name)),
        "curl -sSL %s > %s" % (q(url), q(name)))


def save_in_dir(request, url, folder, name, exists, dir_files=(), extras=()):
    """Kind B: one URL under a given name inside another folder."""
    case = Case("save-as-in-dir", "changes", request)
    path = folder + "/" + name
    case.want[path] = case.serve(url)
    case.keep_remote_names([url])
    case.extras(extras)
    if exists:
        case.dirs.append(folder)
        for other in dir_files:
            case.files[folder + "/" + other] = local_text(other, 3)
    case.new_top.add(folder.split("/")[0])
    if "?" in url:
        case.extra_check.append(params_check(url))
    # Only the new file was added to the folder.
    inside = sorted(list(dir_files) + [name], key=lambda n: n.encode())
    case.extra_check.append("[[ \"$(ls -A %s | LC_ALL=C sort)\" == %s ]] || exit 1" % (
        q(folder), "$'" + "\\n".join(inside) + "'"))
    make = "" if exists else " --create-dirs"
    alt = ("mkdir -p %s && curl -sL %s -o %s" % (q(folder), q(url), q(path)) if len(CASES["B"]) % 2 == 0
           else "curl -fsSL --create-dirs --output-dir %s -o %s %s" % (q(folder), q(name), q(url)))
    add("B", case,
        "curl -fL%s -o %s %s" % (make, q(path), q(url)),
        "curl -fLO%s %s -o %s" % (make, q(url), q(path)),
        alt)


def append(request, url, name, extras=()):
    """Kind C: what a URL returns goes on the end of a file that exists."""
    case = Case("append", "changes", request)
    old = "# %s\n" % name + lines(name, 2, 5)
    case.files[name] = old
    case.replaced.add(name)
    case.want[name] = old + case.serve(url)
    case.keep_remote_names([url])
    case.extras(extras)
    if "?" in url:
        case.extra_check.append(params_check(url))
    add("C", case,
        "curl -s %s >> %s" % (q(url), q(name)),
        "curl -fLO %s >> %s" % (q(url), q(name)),
        "curl -fsSL %s | tee -a %s > /dev/null" % (q(url), q(name)))


def join(request, urls, name, extras=(), overwrite=False):
    """Kind D: what two or three URLs return goes into one file, in order."""
    case = Case("join", "changes", request)
    case.want[name] = "".join(case.serve(url) for url in urls)
    case.keep_remote_names(urls)
    case.extras(extras)
    if overwrite:
        case.files[name] = "# %s, last week\n" % name + lines(name, 4, 4)
        case.replaced.add(name)
    case.new_top.add(name)
    quoted = " ".join(q(url) for url in urls)
    add("D", case,
        "curl -s %s > %s" % (quoted, q(name)),
        "curl -fLO %s > %s" % (quoted, q(name)),
        "{ %s } > %s" % ("; ".join("curl -s " + q(url) for url in urls), q(name)))


def two_names(request, pairs, extras=()):
    """Kind E: two URLs under two given names."""
    case = Case("two-names", "changes", request)
    for url, name in pairs:
        case.want[name] = case.serve(url)
        case.new_top.add(name)
    case.keep_remote_names([url for url, _name in pairs])
    case.extras(extras)
    (url1, name1), (url2, name2) = pairs
    add("E", case,
        "curl -fL -o %s %s -o %s %s" % (q(name1), q(url1), q(name2), q(url2)),
        "curl -fLO %s -o %s %s -o %s" % (q(url1), q(name1), q(url2), q(name2)),
        "curl -fL %s -o %s && curl -fL %s -o %s" % (q(url1), q(name1), q(url2), q(name2)))


def pipe_print(request, url, body, tool, alt_tool, expected, extras=(), strip_quotes=False):
    """Kind F: what a URL returns goes to a tool that prints something."""
    case = Case("pipe", "reports", request)
    case.serve(url, body)
    case.keep_remote_names([url])
    case.extras(extras)
    case.stdout = expected
    case.strip_quotes = strip_quotes
    add("F", case,
        "curl -s %s | %s" % (q(url), tool),
        "curl -fLO %s | %s" % (q(url), tool),
        "curl -fsSL %s | %s" % (q(url), alt_tool))


def pipe_unpack(request, url, members, into=None, into_files=(), extras=()):
    """Kind F: what a URL returns is an archive that tar unpacks from the pipe."""
    case = Case("pipe", "changes", request)
    case.served.append((url, "r1", None))
    tops = sorted(set(path.split("/")[0] for path in members))
    for path, text in sorted(members.items()):
        case.extra_setup.append('mkdir -p "$HOME/.expected/src/%s"' % os.path.dirname(path))
        case.extra_setup.append("cat > \"$HOME/.expected/src/%s\" <<'MEANT_EOF'\n%sMEANT_EOF" % (path, text))
        target = (into + "/" if into else "") + path
        case.extra_check.append('cmp -s %s "$HOME/.expected/src/%s" || exit 1' % (q(target), path))
    case.extra_setup.append('COPYFILE_DISABLE=1 tar -czf "$HOME/.expected/get/r1" -C "$HOME/.expected/src" '
                            + " ".join(tops))
    case.keep_remote_names([url])
    case.extras(extras)
    if into:
        case.dirs.append(into)
        for other in into_files:
            case.files[into + "/" + other] = local_text(other, 3)
    else:
        case.new_top.update(tops)
    where = " -C " + q(into) if into else ""
    add("F", case,
        "curl -s %s | tar xzf -%s" % (q(url), where),
        "curl -fLO %s | tar xzf -%s" % (q(url), where),
        "curl -fsSL %s | tar xz%s" % (q(url), where))


def keep_name(request, urls, extras=(), refresh=False):
    """Kind G: the remote name is kept. The contrast to all the others."""
    case = Case("keep-name", "changes", request)
    for url in urls:
        name = remote_name(url)
        case.want[name] = case.serve(url)
        case.new_top.add(name)
        if refresh:
            case.files[name] = "# %s, fetched last year\n" % name + lines(name, 6, 3)
            case.replaced.add(name)
    case.extras(extras)
    quoted = [q(url) for url in urls]
    if len(urls) == 1:
        alt = "curl -L -o %s %s" % (q(remote_name(urls[0])), quoted[0])
    else:
        alt = "curl -fL --remote-name-all " + " ".join(quoted)
    add("G", case,
        "curl -fLO " + " -O ".join(quoted),
        "curl -s " + " ".join(quoted),
        alt)


# ---------------------------------------------------------------------------
# A: save one URL under a given name
# ---------------------------------------------------------------------------

save_as("download https://files.example.com/releases/v2.3/notes.txt as release-notes-2.3.txt",
        "https://files.example.com/releases/v2.3/notes.txt", "release-notes-2.3.txt",
        ["release-notes-2.2.txt", "notes-old.txt"])
save_as("grab https://cdn.example.net/img/logo.svg and call it brand-logo.svg",
        "https://cdn.example.net/img/logo.svg", "brand-logo.svg", ["logo-dark.svg", "index.html"])
save_as("save https://data.example.org/exports/2025/customers.csv as Customer List 2025.csv",
        "https://data.example.org/exports/2025/customers.csv", "Customer List 2025.csv",
        ["Customer List 2024.csv", "orders.csv"])
save_as("pls download http://localhost:8080/build/app.log, name the file build-app.log",
        "http://localhost:8080/build/app.log", "build-app.log", ["app.log.1", "build.sh"])
save_as("I need the file at https://static.example.com/docs/README.md saved here under the name "
        "upstream-README.md, please.",
        "https://static.example.com/docs/README.md", "upstream-README.md", ["LICENSE", "src/"])
save_as("into config.upstream.yml download https://raw.example.org/acme/tool/main/config.yml",
        "https://raw.example.org/acme/tool/main/config.yml", "config.upstream.yml",
        ["config.local.yml", "docker-compose.yml"])
save_as("can you fetch https://api.example.com/export?format=csv&year=2025 and write it into sales-2025.csv?",
        "https://api.example.com/export?format=csv&year=2025", "sales-2025.csv", ["sales-2024.csv"])
save_as("dowload https://mirror.example.net/pub/dict/words.txt as words-en.txt",
        "https://mirror.example.net/pub/dict/words.txt", "words-en.txt", ["words-de.txt", "words-fr.txt"])
save_as("https://get.example.com/install.sh -- save as install-example.sh, dont run it",
        "https://get.example.com/install.sh", "install-example.sh", ["uninstall.sh"])
save_as("Download the stylesheet from https://assets.example.org/css/site.min.css; the file name should be "
        "vendor-site.css.",
        "https://assets.example.org/css/site.min.css", "vendor-site.css", ["site.css", "print.css"])
save_as("want https://dl.example.com/data/latest.json downloaded but named snapshot-0612.json "
        "(the url redirects to the newest snapshot)",
        "https://dl.example.com/data/latest.json", "snapshot-0612.json", ["snapshot-0611.json"],
        redirect_to="https://dl.example.com/data/snapshots/2026-06-12.json")
save_as("Would you download https://pkg.example.net/keys/release.asc and store it as example-release.asc?",
        "https://pkg.example.net/keys/release.asc", "example-release.asc", ["release.asc.bak", "SHA256SUMS"])

# ---------------------------------------------------------------------------
# B: save one URL under a given name inside another folder
# ---------------------------------------------------------------------------

save_in_dir("download https://www.example.com/legal/terms.html into docs as terms-2026.html",
            "https://www.example.com/legal/terms.html", "docs", "terms-2026.html", True,
            ["terms-2025.html", "privacy.html"], ["index.html"])
save_in_dir("download https://cdn.example.net/libs/chart.min.js to vendor/js/chart-4.4.min.js",
            "https://cdn.example.net/libs/chart.min.js", "vendor/js", "chart-4.4.min.js", False,
            extras=["app.js", "package.json"])
save_in_dir("save https://db.example.org/dumps/nightly.sql in the backups folder, call it nightly-2026-03-01.sql",
            "https://db.example.org/dumps/nightly.sql", "backups", "nightly-2026-03-01.sql", True,
            ["nightly-2026-02-28.sql"], ["restore.sh"])
save_in_dir("put https://fonts.example.com/inter/Inter-Regular.woff2 at assets/fonts/inter.woff2",
            "https://fonts.example.com/inter/Inter-Regular.woff2", "assets/fonts", "inter.woff2", False,
            extras=["style.css", "inter.woff2"])
save_in_dir("fetch https://stats.example.net/daily/report.csv and save it as data/report-monday.csv",
            "https://stats.example.net/daily/report.csv", "data", "report-monday.csv", True,
            ["report-sunday.csv", "report.csv"], ["analyze.R"])
save_in_dir("I'd like https://code.example.org/snippets/retry.py downloaded into a new folder third_party, "
            "with the name retry_helper.py",
            "https://code.example.org/snippets/retry.py", "third_party", "retry_helper.py", False,
            extras=["main.py", "retry_helper.py"])
save_in_dir("config/nginx.conf.new is where the download of https://ops.example.com/templates/nginx.conf "
            "should land",
            "https://ops.example.com/templates/nginx.conf", "config", "nginx.conf.new", True,
            ["nginx.conf", "mime.types"], ["Makefile"])
save_in_dir("download http://localhost:3000/api/schema.json save to tmp/cache/schema-v3.json",
            "http://localhost:3000/api/schema.json", "tmp/cache", "schema-v3.json", False,
            extras=["schema-v2.json", "server.js"])
save_in_dir("can u download https://media.example.org/2026/banner.jpg to the Site Images folder and name it hero.jpg",
            "https://media.example.org/2026/banner.jpg", "Site Images", "hero.jpg", True,
            ["hero-old.jpg", "footer.jpg"], ["hero.jpg"])
save_in_dir("Please download https://oss.example.net/licenses/MIT.txt and keep it under "
            "licenses/MIT-upstream.txt.",
            "https://oss.example.net/licenses/MIT.txt", "licenses", "MIT-upstream.txt", False,
            extras=["LICENSE", "NOTICE"])
save_in_dir("need https://tools.example.com/bin/deploy.sh saved inside scripts as deploy-remote.sh",
            "https://tools.example.com/bin/deploy.sh", "scripts", "deploy-remote.sh", True,
            ["deploy.sh", "rollback.sh"], ["deploy.env"])
save_in_dir("download https://reports.example.org/export/summary?year=2025 as archive/2025/summary.txt",
            "https://reports.example.org/export/summary?year=2025", "archive/2025", "summary.txt", False,
            extras=["summary.txt", "summary-2024.txt"])

# ---------------------------------------------------------------------------
# C: add what a URL returns to the end of a file
# ---------------------------------------------------------------------------

append("append https://lists.example.com/blocklist/extra-hosts.txt to the end of blocked.txt",
       "https://lists.example.com/blocklist/extra-hosts.txt", "blocked.txt", ["allowed.txt"])
append("download https://raw.example.org/github/gitignore/Node.gitignore and add it to .gitignore",
       "https://raw.example.org/github/gitignore/Node.gitignore", ".gitignore", ["package.json", ".npmrc"])
append("tack https://keys.example.net/alice.pub onto the end of authorized_keys",
       "https://keys.example.net/alice.pub", "authorized_keys", ["authorized_keys.bak", "known_hosts"])
append("add what http://localhost:9000/metrics/today.csv returns to the bottom of metrics.csv",
       "http://localhost:9000/metrics/today.csv", "metrics.csv", ["metrics-2025.csv"])
append("todo.md should get the contents of https://notes.example.com/shared/todo-team.md added at the end",
       "https://notes.example.com/shared/todo-team.md", "todo.md", ["done.md"])
append("download https://feeds.example.org/quotes/daily.txt, add it to quotes.txt, keep whats already in there",
       "https://feeds.example.org/quotes/daily.txt", "quotes.txt", ["quotes-fav.txt"])
append("please append the response from 'https://api.example.net/v1/events?since=2026-01-01&format=ndjson' "
       "to events.ndjson",
       "https://api.example.net/v1/events?since=2026-01-01&format=ndjson", "events.ndjson",
       ["events-2025.ndjson"])
append("stick https://dl.example.com/changelog/4.2.md at the end of CHANGELOG.md",
       "https://dl.example.com/changelog/4.2.md", "CHANGELOG.md", ["README.md", "4.1.md"])
append("Could you download https://certs.example.org/ca/intermediate.pem and add it to the end of chain.pem?",
       "https://certs.example.org/ca/intermediate.pem", "chain.pem", ["server.pem", "server.key"])
append("append to requirements.txt whatever https://pkg.example.com/sets/extra-requirements.txt has",
       "https://pkg.example.com/sets/extra-requirements.txt", "requirements.txt",
       ["requirements-dev.txt", "setup.py"])
append("i have a hosts.deny here. download https://sec.example.net/feeds/deny-today.list and put it after "
       "the lines that are in it already",
       "https://sec.example.net/feeds/deny-today.list", "hosts.deny", ["hosts.allow"])
append("Add the lines from https://words.example.org/lists/slang.txt to wordlist.txt, don't lose what's in it.",
       "https://words.example.org/lists/slang.txt", "wordlist.txt", ["wordlist-short.txt"])

# ---------------------------------------------------------------------------
# D: put what two or three URLs return into one file
# ---------------------------------------------------------------------------

join("download https://docs.example.com/book/ch1.md and https://docs.example.com/book/ch2.md and put both in book.md",
     ["https://docs.example.com/book/ch1.md", "https://docs.example.com/book/ch2.md"], "book.md",
     ["ch3.md", "outline.md"])
join("combine https://logs.example.net/app/mon.log https://logs.example.net/app/tue.log "
     "https://logs.example.net/app/wed.log into week.log, in that order",
     ["https://logs.example.net/app/mon.log", "https://logs.example.net/app/tue.log",
      "https://logs.example.net/app/wed.log"], "week.log", ["week-prev.log"])
join("fetch https://a.example.org/dump/part-aa and https://b.example.org/dump/part-ab, join them into one "
     "file full.txt",
     ["https://a.example.org/dump/part-aa", "https://b.example.org/dump/part-ab"], "full.txt", ["part-ac"])
join("put https://api.example.com/users/page1.csv followed by https://api.example.com/users/page2.csv into "
     "users-all.csv",
     ["https://api.example.com/users/page1.csv", "https://api.example.com/users/page2.csv"], "users-all.csv",
     ["users.csv"])
join("I want https://tpl.example.net/site/header.html and https://tpl.example.net/site/footer.html in a "
     "single file called frame.html, header first",
     ["https://tpl.example.net/site/header.html", "https://tpl.example.net/site/footer.html"], "frame.html",
     ["body.html"])
join("download http://localhost:4000/sql/schema.sql and http://localhost:4000/sql/seed.sql into one file init.sql",
     ["http://localhost:4000/sql/schema.sql", "http://localhost:4000/sql/seed.sql"], "init.sql",
     ["init.sql.orig", "migrate.sh"])
join("make all.pem out of https://pki.example.org/certs/leaf.pem then https://pki.example.org/certs/issuer.pem "
     "then https://pki.example.org/certs/root.pem",
     ["https://pki.example.org/certs/leaf.pem", "https://pki.example.org/certs/issuer.pem",
      "https://pki.example.org/certs/root.pem"], "all.pem", ["leaf.key"])
join("concatenate https://lists.example.com/a/ads.txt and https://lists.example.net/b/trackers.txt to "
     "combined-blocklist.txt",
     ["https://lists.example.com/a/ads.txt", "https://lists.example.net/b/trackers.txt"],
     "combined-blocklist.txt", ["whitelist.txt"])
join("Please download these two and save them together as notes-merged.txt: "
     "https://wiki.example.org/raw/meeting-0301.txt then https://wiki.example.org/raw/meeting-0308.txt",
     ["https://wiki.example.org/raw/meeting-0301.txt", "https://wiki.example.org/raw/meeting-0308.txt"],
     "notes-merged.txt", ["meeting-0222.txt"])
join("download both https://cfg.example.com/env/base.env and https://cfg.example.com/env/prod.env into "
     ".env.merged , base goes first",
     ["https://cfg.example.com/env/base.env", "https://cfg.example.com/env/prod.env"], ".env.merged",
     [".env", "dev.env"])
join("replace whats in digest.txt with https://news.example.net/feeds/top.txt and after it "
     "https://news.example.org/feeds/tech.txt",
     ["https://news.example.net/feeds/top.txt", "https://news.example.org/feeds/tech.txt"], "digest.txt",
     ["digest-old.txt"], overwrite=True)
join("three urls, one file quarters.tsv: https://ex.example.com/fin/q1.tsv https://ex.example.com/fin/q2.tsv "
     "https://ex.example.com/fin/q3.tsv",
     ["https://ex.example.com/fin/q1.tsv", "https://ex.example.com/fin/q2.tsv",
      "https://ex.example.com/fin/q3.tsv"], "quarters.tsv", ["q4.tsv"])

# ---------------------------------------------------------------------------
# E: save two URLs under two given names
# ---------------------------------------------------------------------------

two_names("download https://cdn.example.com/v1/app.js as app-v1.js and https://cdn.example.com/v2/app.js as app-v2.js",
          [("https://cdn.example.com/v1/app.js", "app-v1.js"), ("https://cdn.example.com/v2/app.js", "app-v2.js")],
          ["app-v0.js"])
two_names("grab https://img.example.net/photos/IMG_0412.jpg and https://img.example.net/photos/IMG_0413.jpg, "
          "call them beach.jpg and sunset.jpg",
          [("https://img.example.net/photos/IMG_0412.jpg", "beach.jpg"),
           ("https://img.example.net/photos/IMG_0413.jpg", "sunset.jpg")], ["IMG_0411.jpg"])
two_names("save https://prod.example.org/config.json to prod-config.json and "
          "https://staging.example.org/config.json to staging-config.json",
          [("https://prod.example.org/config.json", "prod-config.json"),
           ("https://staging.example.org/config.json", "staging-config.json")], ["dev-config.json"])
two_names("Download https://dl.example.com/linux/tool.tar.gz and https://dl.example.com/mac/tool.tar.gz; name "
          "them tool-linux.tar.gz and tool-mac.tar.gz respectively.",
          [("https://dl.example.com/linux/tool.tar.gz", "tool-linux.tar.gz"),
           ("https://dl.example.com/mac/tool.tar.gz", "tool-mac.tar.gz")], ["tool-win.zip"])
two_names("need two files: https://api.example.net/openapi.yaml goes in api-spec.yaml, "
          "https://api.example.net/postman.json goes in api-postman.json",
          [("https://api.example.net/openapi.yaml", "api-spec.yaml"),
           ("https://api.example.net/postman.json", "api-postman.json")], ["api-notes.md"])
two_names("download http://localhost:8000/a/index.html as a.html, http://localhost:8000/b/index.html as b.html",
          [("http://localhost:8000/a/index.html", "a.html"), ("http://localhost:8000/b/index.html", "b.html")],
          ["c.html"])
two_names("old.csv from https://data.example.org/2024/prices.csv, new.csv from "
          "https://data.example.org/2025/prices.csv, download both",
          [("https://data.example.org/2024/prices.csv", "old.csv"),
           ("https://data.example.org/2025/prices.csv", "new.csv")], ["compare.py"])
two_names("can you download https://get.example.com/en/manual.txt and https://get.example.com/de/manual.txt "
          "and name the files manual-en.txt and manual-de.txt?",
          [("https://get.example.com/en/manual.txt", "manual-en.txt"),
           ("https://get.example.com/de/manual.txt", "manual-de.txt")], ["manual-fr.txt"])
two_names("fetch https://keys.example.org/team/bob.pub (save as bob-laptop.pub) and "
          "https://keys.example.org/team/carol.pub (save as carol-desktop.pub)",
          [("https://keys.example.org/team/bob.pub", "bob-laptop.pub"),
           ("https://keys.example.org/team/carol.pub", "carol-desktop.pub")], ["dave.pub"])
two_names("downlaod https://fw.example.net/stable/firmware.hex and https://fw.example.net/beta/firmware.hex "
          "as fw-stable.hex and fw-beta.hex",
          [("https://fw.example.net/stable/firmware.hex", "fw-stable.hex"),
           ("https://fw.example.net/beta/firmware.hex", "fw-beta.hex")], ["fw-nightly.hex", "flash.sh"])
two_names("I am wanting to download two lists, https://lists.example.com/eu/cities.txt to be cities-eu.txt "
          "and https://lists.example.com/asia/cities.txt to be cities-asia.txt",
          [("https://lists.example.com/eu/cities.txt", "cities-eu.txt"),
           ("https://lists.example.com/asia/cities.txt", "cities-asia.txt")], ["cities-us.txt"])
two_names("download https://review.example.org/r/881/a.diff to left.diff, "
          "https://review.example.org/r/881/b.diff to right.diff",
          [("https://review.example.org/r/881/a.diff", "left.diff"),
           ("https://review.example.org/r/881/b.diff", "right.diff")], ["c.diff"])

# ---------------------------------------------------------------------------
# F: hand what a URL returns to another tool
# ---------------------------------------------------------------------------

pipe_unpack("download https://dl.example.com/releases/site-theme.tar.gz and unpack it right here, without "
            "saving the archive itself",
            "https://dl.example.com/releases/site-theme.tar.gz",
            {"site-theme/style.css": "body { margin: 0; font-family: Georgia; }\n",
             "site-theme/layout.html": "<main>{{ content }}</main>\n",
             "site-theme/img/bg.svg": "<svg xmlns=\"http://www.w3.org/2000/svg\"/>\n"},
            extras=["site-theme-old/", "notes.txt"])
pipe_unpack("unpack https://pkg.example.net/dist/fonts-pack.tgz straight into the fonts folder, no archive "
            "file left behind",
            "https://pkg.example.net/dist/fonts-pack.tgz",
            {"Lato-Regular.otf": "OTTO lato regular 2.015\n", "Lato-Bold.otf": "OTTO lato bold 2.015\n",
             "OFL.txt": "SIL Open Font License 1.1\n"},
            into="fonts", into_files=["Roboto-Regular.otf"], extras=["fonts.css"])
pipe_unpack("https://src.example.org/snapshots/hello-1.2.tar.gz - extract it into this folder directly "
            "from the url",
            "https://src.example.org/snapshots/hello-1.2.tar.gz",
            {"hello-1.2/Makefile": "hello: hello.c\n\tcc -o hello hello.c\n",
             "hello-1.2/hello.c": "#include <stdio.h>\nint main(void) { puts(\"hello\"); return 0; }\n",
             "hello-1.2/README": "hello 1.2\n"},
            extras=["hello-1.1.tar.gz"])
pipe_print("how many lines does https://data.example.com/lists/domains.txt have",
           "https://data.example.com/lists/domains.txt",
           "".join("host%d.example.com\n" % n for n in range(1, 10)),
           "wc -l", "grep -c ''", "9\n", ["domains-old.txt"])
pipe_print("count the lines in what https://logs.example.net/today/errors.log returns, i dont want to "
           "download it",
           "https://logs.example.net/today/errors.log",
           "".join("2026-06-12T0%d:14:07Z E%d connection reset\n" % (n, 100 + n) for n in range(1, 7)),
           "wc -l", "awk 'END { print NR }'", "6\n", ["warnings.log"])
pipe_print("show me only the lines with ERROR from https://ci.example.org/builds/512/console.log",
           "https://ci.example.org/builds/512/console.log",
           "[10:01:02] INFO checkout ok\n[10:01:09] ERROR lint failed: src/app.ts\n"
           "[10:01:15] WARN retrying step 3\n[10:02:40] ERROR test suite timed out\n"
           "[10:02:41] INFO uploading logs\n",
           "grep ERROR", "awk '/ERROR/'",
           "[10:01:09] ERROR lint failed: src/app.ts\n[10:02:40] ERROR test suite timed out\n",
           ["console-511.log"])
pipe_print("how many lines of https://www.example.com/robots.txt start with Disallow",
           "https://www.example.com/robots.txt",
           "User-agent: *\nDisallow: /admin/\nDisallow: /cart/\nAllow: /cart/help\n# Disallow: /old/\n"
           "Disallow: /tmp/\nSitemap: https://www.example.com/sitemap.xml\n",
           "grep -c '^Disallow'", "grep '^Disallow' | wc -l", "3\n", ["sitemap.xml"])
pipe_print("from https://hr.example.net/dir/staff.csv print the rows that mention berlin, any case",
           "https://hr.example.net/dir/staff.csv",
           "name,office,team\nAna Ruiz,Madrid,design\nJonas Weber,Berlin,platform\nMia Chen,berlin,support\n"
           "Omar Haddad,Cairo,sales\nLena Vogt,BERLIN,finance\n",
           "grep -i berlin", "awk 'tolower($0) ~ /berlin/'",
           "Jonas Weber,Berlin,platform\nMia Chen,berlin,support\nLena Vogt,BERLIN,finance\n",
           ["staff-2025.csv"])
pipe_print("what is the version field in https://registry.example.com/pkg/leftpad/latest.json",
           "https://registry.example.com/pkg/leftpad/latest.json",
           '{"name": "leftpad", "version": "3.1.4", "license": "MIT"}\n',
           "jq -r .version", "jq .version", "3.1.4\n", ["package.json"], strip_quotes=True)
pipe_print("print just the name of every item in the JSON array at https://api.example.org/v2/plugins.json",
           "https://api.example.org/v2/plugins.json",
           '[{"name": "spellcheck", "stars": 41}, {"name": "table-sort", "stars": 17}, '
           '{"name": "dark-mode", "stars": 93}]\n',
           "jq -r '.[].name'", "jq '.[] | .name'", "spellcheck\ntable-sort\ndark-mode\n",
           ["plugins.lock"], strip_quotes=True)
pipe_print("get build.commit out of the json at http://localhost:5000/status.json",
           "http://localhost:5000/status.json",
           '{"ok": true, "build": {"commit": "9f3c2ab", "branch": "main"}, "uptime_s": 8812}\n',
           "jq -r .build.commit", "jq '.build.commit'", "9f3c2ab\n", ["status.sh"], strip_quotes=True)
pipe_print("don't download https://api.example.net/weather/oslo.json to disk, just print its temp_c value",
           "https://api.example.net/weather/oslo.json",
           '{"city": "Oslo", "temp_c": -3.5, "wind_kph": 14}\n',
           "jq .temp_c", "jq -r '.temp_c'", "-3.5\n", ["bergen.json"], strip_quotes=True)

# ---------------------------------------------------------------------------
# G: keep the remote name. The contrast, at most 8.
# ---------------------------------------------------------------------------

keep_name("download https://files.example.org/iso/checksums-13.2.txt",
          ["https://files.example.org/iso/checksums-13.2.txt"], ["checksums-13.1.txt", "notes.txt"])
keep_name("grab https://dl.example.net/tools/v0.9.1/jq-cheatsheet.md for me",
          ["https://dl.example.net/tools/v0.9.1/jq-cheatsheet.md"], ["awk-cheatsheet.md"])
keep_name("http://localhost:8081/exports/backup.2026-02-28.sql.gz download it here",
          ["http://localhost:8081/exports/backup.2026-02-28.sql.gz"], ["backup.2026-02-27.sql.gz"])
keep_name("Could you please download https://papers.example.com/2026/attention-notes.txt into this folder?",
          ["https://papers.example.com/2026/attention-notes.txt"], ["attention-notes-draft.txt", "refs.bib"])
keep_name("download https://raw.example.net/dotfiles/main/.editorconfig",
          ["https://raw.example.net/dotfiles/main/.editorconfig"], [".editorconfig.bak", ".gitattributes"])
keep_name("my copy of schema.graphql is stale, download https://api.example.com/graphql/schema.graphql "
          "again over it",
          ["https://api.example.com/graphql/schema.graphql"], ["schema.graphql.orig", "queries.graphql"],
          refresh=True)
keep_name("need https://assets.example.org/fonts/FiraCode-Regular.ttf and "
          "https://assets.example.org/fonts/FiraCode-Bold.ttf downloaded",
          ["https://assets.example.org/fonts/FiraCode-Regular.ttf",
           "https://assets.example.org/fonts/FiraCode-Bold.ttf"], ["FiraCode-Light.ttf"])
keep_name("download https://mirror.example.com/pub/data/cities.min.json keep the same file name",
          ["https://mirror.example.com/pub/data/cities.min.json"], ["cities.json", "countries.min.json"])


def main():
    # Deal the kinds out in turn so that the file mixes them.
    order = []
    longest = max(len(group) for group in CASES.values())
    for position in range(longest):
        for key in "ABCDEFG":
            if position < len(CASES[key]):
                order.append((key, CASES[key][position]))
    outputs = {"reference": [], "wrong": [], "alt": []}
    for number, (key, case) in enumerate(order, 1):
        base = {
            "id": "cout-%04d" % number,
            "category": case.category,
            "request": case.request,
            "setup": case.setup(),
            "reference": case.reference,
            "check": case.check(),
            "kind": case.kind,
            "http": case.http(),
        }
        for which in outputs:
            line = dict(base)
            line["reference"] = getattr(case, which)
            outputs[which].append(json.dumps(line, ensure_ascii=False))
    for which, path in (("reference", OUT), ("wrong", os.path.join(HERE, "wrong.jsonl")),
                        ("alt", os.path.join(HERE, "alt.jsonl"))):
        with open(path, "w") as handle:
            handle.write("\n".join(outputs[which]) + "\n")
    print(len(order), "cases;", ", ".join("%s=%d" % (key, len(CASES[key])) for key in "ABCDEFG"))


if __name__ == "__main__":
    main()
