"""Cases for colordiff, html2text and tidy."""
from lib import OUT, OUT_BOTH, build, case, check, has, hasnt, keep, norx, q, rx, same

# -------------------------------------------------------------- colordiff

old = "listen = 8080\ntimeout = 30\nworkers = 4\nlog = /var/log/app.log\n"
files = {"old.conf": old, "new.conf": old.replace("timeout = 30", "timeout = 45"), "new.conf.bak": "listen = 80\n"}
case(
    "colordiff", True, "easy",
    "compare old.conf and new.conf with colordiff",
    build(files),
    "colordiff old.conf new.conf",
    check(OUT, has("timeout = 30"), has("timeout = 45"), norx("listen = 80$")),
    "reports",
    wrong="colordiff old.conf new.conf.bak",
    alt="diff old.conf new.conf",
    group="colordiff-format",
)

v1 = "CREATE TABLE users (\n  id INTEGER PRIMARY KEY,\n  email VARCHAR(40),\n  created DATE\n);\n"
files = {"v1/schema.sql": v1, "v2/schema.sql": v1.replace("VARCHAR(40)", "VARCHAR(80)"), "schema.sql": "-- scratch\n"}
case(
    "colordiff", True, "easy",
    "show a unified diff between v1/schema.sql and v2/schema.sql, colordiff please",
    build(files),
    "colordiff -u v1/schema.sql v2/schema.sql",
    check(OUT, rx(r"^@@ "), rx(r"^-.*VARCHAR\(40\)"), rx(r"^\+.*VARCHAR\(80\)")),
    "reports",
    wrong="colordiff v1/schema.sql v2/schema.sql",
    alt="diff -u v1/schema.sql v2/schema.sql | colordiff",
    group="colordiff-format",
)

files = {
    "release-1.0/README": "Widget server\n",
    "release-1.0/config/app.yml": "pool: 10\n",
    "release-1.0/bin/start": "#!/bin/sh\nexec server\n",
    "release-1.1/README": "Widget server\n",
    "release-1.1/config/app.yml": "pool: 25\n",
    "release-1.1/bin/start": "#!/bin/sh\nexec server\n",
    "release-1.1/CHANGELOG": "1.1: bigger pool\n",
}
case(
    "colordiff", False, "medium",
    "tell me in colour which files differ between release-1.0 and release-1.1, subfolders included. only say which files, don't print their contents",
    build(files),
    "colordiff -rq release-1.0 release-1.1",
    check(OUT, has("config/app.yml"), has("CHANGELOG"), hasnt("README"), hasnt("bin/start"), hasnt("pool: 25"), hasnt("bigger pool")),
    "reports",
    wrong="colordiff -r release-1.0 release-1.1",
    alt="diff -rq release-1.0 release-1.1",
)

left = "import os\nretries = 3\nname = 'svc'\n"
files = {"left.py": left, "right.py": left.replace("retries = 3", "retries = 5")}
case(
    "colordiff", True, "medium",
    "colordiff left.py right.py, side by side view",
    build(files),
    "colordiff -y left.py right.py",
    check(OUT, rx(r"retries = 3.*retries = 5"), rx(r"import os.*import os")),
    "reports",
    wrong="colordiff left.py right.py",
    alt="colordiff --side-by-side left.py right.py",
    group="colordiff-format",
)

draft = [
    "Project plan", "Report is due Friday", "Owner: Mina", "", "Scope", "Three services", "One database", "",
    "Milestones", "budget review in May", "Design freeze", "Code freeze", "", "launch party planning", "Retro", "End",
]
draft_b = list(draft)
draft_b[1] = "Report is due Monday"
draft_b[9] = "budget   review in  May"
draft_b[13] = "\tlaunch party planning"
files = {"draft-a.txt": "\n".join(draft) + "\n", "draft-b.txt": "\n".join(draft_b) + "\n"}
case(
    "colordiff", True, "medium",
    "compare draft-a.txt and draft-b.txt with colordiff, ignoring all differences in whitespace",
    build(files),
    "colordiff -w draft-a.txt draft-b.txt",
    check(OUT, has("due Friday"), has("due Monday"), norx("budget +review"), hasnt("launch party")),
    "reports",
    wrong="colordiff draft-a.txt draft-b.txt",
    alt="diff -w draft-a.txt draft-b.txt",
    group="colordiff-ignore",
)

names = [
    "alice", "bob", "carol", "dave", "erin", "frank", "grace", "heidi",
    "ivan", "judy", "mallory", "niaj", "olivia", "peggy", "rupert", "sybil",
]
names_b = list(names)
names_b[2] = "caroline"
names_b[9] = "Judy"
names_b[13] = "PEGGY"
files = {"names-a.txt": "\n".join(names) + "\n", "names-b.txt": "\n".join(names_b) + "\n"}
case(
    "colordiff", False, "medium",
    "show me in colour how names-a.txt and names-b.txt differ, but treat upper and lower case letters as the same",
    build(files),
    "colordiff -i names-a.txt names-b.txt",
    check(OUT, has("carol"), has("caroline"), hasnt("udy"), hasnt("eggy"), hasnt("EGGY")),
    "reports",
    wrong="colordiff names-a.txt names-b.txt",
    alt="diff -i names-a.txt names-b.txt",
    group="colordiff-ignore",
)

# -------------------------------------------------------------- html2text

welcome = "<html><head><title>Welcome</title></head><body>\n<h1>Welcome to the club</h1>\n<p>Doors open at <b>seven</b> on weekdays.</p>\n<ul><li>Bring your card</li><li>No outdoor shoes</li></ul>\n</body></html>\n"
files = {"welcome.html": welcome, "welcome-draft.html": "<p>Draft text</p>\n"}
case(
    "html2text", False, "easy",
    "welcome.html as readable plain text please, just print it",
    build(files),
    "html2text welcome.html",
    check(OUT, has("Welcome to the club"), has("Bring your card"), rx("Doors open at .*seven.* on weekdays"), hasnt("<p>"), hasnt("<li>"), hasnt("Draft")),
    "reports",
    wrong="cat welcome.html",
    alt="html2text -nobs welcome.html",
)

news = "<html><head><title>News</title></head><body>\n<h2>June newsletter</h2>\n<p>The summer fair is on the 21st.</p>\n<p>Volunteers meet at nine.</p>\n</body></html>\n"
files = {"newsletter.html": news, "newsletter-may.txt": "May issue\n"}
case(
    "html2text", True, "easy",
    "html2text newsletter.html into a file called newsletter.txt",
    build(files),
    "html2text -o newsletter.txt newsletter.html",
    check(
        "grep -q 'June newsletter' newsletter.txt || exit 1",
        "grep -q 'Volunteers meet at nine' newsletter.txt || exit 1",
        "grep -q '<p>' newsletter.txt && exit 1",
        keep(files, "newsletter.html", "newsletter-may.txt"),
    ),
    "changes",
    wrong="html2text newsletter.html",
    alt="html2text newsletter.html > newsletter.txt",
)

terms = "<html><head><title>Terms</title></head><body>\n<p>" + " ".join(
    ["These terms apply to every order placed through the shop and replace all earlier agreements between the parties.",
     "Goods remain our property until they are paid in full and disputes fall under the governing law of the seller."]
) + "</p>\n</body></html>\n"
files = {"terms.html": terms}
case(
    "html2text", True, "medium",
    "convert terms.html to text wrapped at 40 columns and print it (html2text)",
    build(files),
    "html2text -width 40 terms.html",
    check(
        OUT,
        "print -r -- \"$out\" | awk 'length($0) > 40 { bad = 1 } END { exit bad }' || exit 1",
        "flat=$(print -r -- \"$out\" | tr '\\n' ' ' | tr -s ' ')",
        has("These terms apply to every order placed through the shop", "flat"),
        has("governing law of the seller.", "flat"),
    ),
    "reports",
    wrong="html2text terms.html",
    alt="html2text terms.html | fold -s -w 40",
)

article = '<html><head><title>Spec</title></head><body>\n<p>Read the <a href="https://example.org/spec">specification</a> first, then the <a href="https://example.org/faq">questions page</a>.</p>\n</body></html>\n'
files = {"article.html": article}
case(
    "html2text", False, "hard",
    "give me article.html as text where every link gets a number in brackets and the link addresses are listed at the end",
    build(files),
    "html2text -links article.html",
    check(
        OUT,
        rx(r"specification ?\[1\]"),
        rx(r"questions[ _]page ?\[2\]"),
        has("https://example.org/spec"),
        has("https://example.org/faq"),
        hasnt("<a "),
    ),
    "reports",
    wrong="html2text article.html",
    alt="html2text -nobs -links article.html",
)

menu = "<html><head><title>Menu</title></head><body>\n<h1>Menü</h1>\n<p>Café crème 3.50</p>\n<p>Crêpe flambée 6.00</p>\n</body></html>\n"
files = {"menu.html": menu.encode("latin-1")}
case(
    "html2text", False, "hard",
    "menu.html is in ISO-8859-1. print it as text in pure 7-bit ASCII, with the accented letters transliterated instead of dropped",
    build(files),
    "html2text -ascii menu.html",
    check(
        # Deletes tab, newline, CR and printable ASCII. Anything left is not ASCII.
        "[[ -z \"$(LC_ALL=C tr -d '\\11\\12\\15\\40-\\176' < \"$MEANT_STDOUT\")\" ]] || exit 1",
        OUT,
        has("3.50"),
        rx("Caf.{0,2}e cr.{0,2}eme"),
        rx("Cr.{0,2}epe flamb.{0,2}ee"),
        hasnt("<p>"),
    ),
    "reports",
    wrong="html2text menu.html",
    alt="html2text -to_encoding ASCII//TRANSLIT menu.html",
)

recipe = "<html><head><title>Dessert</title></head><body>\n<h1>Crème brûlée</h1>\n<p>Pour 4 personnes : 6 jaunes d'œufs, 50 cl de crème entière.</p>\n</body></html>\n"
files = {"recipe.html": recipe}
case(
    "html2text", True, "hard",
    "recipe.html is UTF-8 but has no charset tag, so html2text garbles the accents. print it as text with the accents intact",
    build(files),
    "html2text -utf8 recipe.html",
    check(OUT, has("Crème brûlée"), has("jaunes d'œufs"), hasnt("Ã"), hasnt("<h1>")),
    "reports",
    wrong="html2text recipe.html",
    alt="html2text -from_encoding UTF-8 recipe.html",
)

# ------------------------------------------------------------------- tidy

form = "<!DOCTYPE html>\n<html>\n<head><title>Sign up</title></head>\n<body>\n<h1>Sign up<p>Fill in the form\n<ul><li>name<li>email</ul>\n</body>\n</html>\n"
files = {"form.html": form, "form-v2.html": "<p>later</p>\n"}
case(
    "tidy-html5", True, "easy",
    "check form.html for markup problems with tidy. I only want the warnings and errors, not the corrected html",
    build(files),
    "tidy -e -q form.html",
    check(
        OUT_BOTH,
        has("Warning"),
        rx("line [0-9]+"),
        "grep -q '</html>' \"$MEANT_STDOUT\" && exit 1",
        keep(files, "form.html", "form-v2.html"),
    ),
    "reports",
    wrong="tidy -q form.html",
    alt="tidy -errors -quiet form.html",
)

index = "<!DOCTYPE html>\n<html><head><title>Shopping</title></head><body><h1>List</h1><ul><li>milk<li>eggs<li>bread</ul><p>Back soon</body></html>\n"
files = {"index.html": index, "index.html.orig": "<p>untouched</p>\n"}
case(
    "tidy-html5", False, "medium",
    "tidy up index.html in place and indent it nicely",
    build(files),
    "tidy -m -i -q index.html",
    check(
        "[[ $(grep -c '</li>' index.html) -eq 3 ]] || exit 1",
        "grep -qE '^ +<li>eggs</li>' index.html || exit 1",
        "grep -q '<p>Back soon</p>' index.html || exit 1",
        keep(files, "index.html.orig"),
    ),
    "changes",
    wrong="tidy -i -q index.html",
    alt="tidy -q -indent -modify index.html",
    group="tidy-output",
)

messy = "<!DOCTYPE html>\n<html><head><title>Notes</title></head><body><h2>Today<p>Call the <b>bank<ul><li>before noon<li>ask for Ms Okafor</ul></body></html>\n"
files = {"messy.html": messy, "clean-old.html": "<p>previous</p>\n"}
case(
    "tidy-html5", True, "medium",
    "run tidy on messy.html and write the repaired page to clean.html. messy.html itself must not change",
    build(files),
    "tidy -q -o clean.html messy.html",
    check(
        "[[ $(grep -c '</li>' clean.html) -eq 2 ]] || exit 1",
        "grep -q '</h2>' clean.html || exit 1",
        "grep -q '<title>Notes</title>' clean.html || exit 1",
        keep(files, "messy.html", "clean-old.html"),
    ),
    "changes",
    wrong="tidy -q -m messy.html",
    alt="tidy -q messy.html > clean.html",
    group="tidy-output",
)

page = "<!DOCTYPE html>\n<html><head><title>Hours</title></head><body><p>Open daily<br>9 to 5<p><img src=map.png alt=map><p>Closed on holidays</body></html>\n"
files = {"page.html": page, "page.xml": "<x/>\n"}
case(
    "tidy-html5", False, "hard",
    "Is it possible to convert page.html to well-formed XHTML? Save the result as page.xhtml.",
    build(files),
    "tidy -q -asxhtml -o page.xhtml page.html",
    check(
        "grep -q 'xmlns=\"http://www.w3.org/1999/xhtml\"' page.xhtml || exit 1",
        "grep -qE '<br ?/>' page.xhtml || exit 1",
        "grep -q 'Closed on holidays</p>' page.xhtml || exit 1",
        "xmllint --noout page.xhtml 2>/dev/null || exit 1",
        keep(files, "page.html", "page.xml"),
    ),
    "changes",
    wrong="tidy -q -o page.xhtml page.html",
    alt="tidy -q -asxml page.html > page.xhtml",
)

xml = '<?xml version="1.0"?><settings><database host="db1"><port>5432</port><name>orders</name></database><cache enabled="true"/></settings>\n'
files = {"config.xml": xml, "config.xml.dist": xml}
case(
    "tidy-html5", True, "hard",
    "config.xml is all on one line. pretty-print it in place with tidy, and mind that it is XML, not HTML",
    build(files),
    "tidy -q -xml -i -m config.xml",
    check(
        "[[ $(grep -c '' config.xml) -ge 6 ]] || exit 1",
        "grep -qE '^ +<port>5432</port>' config.xml || exit 1",
        "grep -qiE '<html|<body' config.xml && exit 1",
        "xmllint --noout config.xml 2>/dev/null || exit 1",
        "[[ \"$(xmllint --xpath 'string(/settings/database/@host)' config.xml 2>/dev/null)\" == db1 ]] || exit 1",
        keep(files, "config.xml.dist"),
    ),
    "changes",
    wrong="tidy -q -i -m config.xml",
    alt="xmllint --format config.xml > config.tmp && mv config.tmp config.xml",
)

snippet = "<h3>Groceries<ul><li>milk<li>rye bread</ul><p>Pay with the shared card\n"
files = {"snippet.html": snippet}
case(
    "tidy-html5", False, "hard",
    "print the cleaned-up version of snippet.html, but only what belongs inside the body, without the doctype, html and head wrapper",
    build(files),
    "tidy -q --show-body-only yes snippet.html",
    check(
        OUT,
        has("<li>milk</li>"),
        has("<li>rye bread</li>"),
        has("</h3>"),
        "grep -qiE '<html|<head|<body|<!DOCTYPE' \"$MEANT_STDOUT\" && exit 1",
        keep(files, "snippet.html"),
    ),
    "reports",
    wrong="tidy -q snippet.html",
    alt="tidy -q --show-body-only yes --show-warnings no snippet.html",
)
