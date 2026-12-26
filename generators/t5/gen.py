"""Generate the t5 cases: personal folders live in the home folder.

Each family below is one skill (list, count, move in, ...). Every instance is
placed one of three ways:

- home:     the folder exists only under HOME, so the answer says ~/Folder.
- local:    the current folder lists a folder of that name, so the answer uses
            the bare name. A decoy of the same name sits under HOME.
- bothhome: both exist and the request says it means the one in the home folder.

The wrong answer for each case is the reference with the other spelling.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import f, q, write_all

JOB = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Unrelated project files for the current folder, so there is always work to lose.
POOLS = [
    ["work/README.md", "work/main.py", "work/tests/test_main.py"],
    ["work/index.html", "work/style.css", "work/img/logo.svg"],
    ["work/chapter1.md", "work/chapter2.md", "work/outline.txt"],
    ["work/data.csv", "work/analysis.R", "work/plots/fig1.pdf"],
    ["work/Makefile", "work/src/app.c", "work/notes.txt"],
    ["work/package.json", "work/server.js", "work/public/app.js"],
]

specs = []


def under(base, names):
    return [base + "/" + n for n in names] if base else []


def add(req, folder, where, fam, local=None, extra=(), **k):
    """Place one family instance and record its spec."""
    ln = local or folder
    if where == "home":
        T, DEC, D, W = folder, None, "~/" + folder, ln
    elif where == "local":
        T, DEC, D, W = "work/" + ln, folder, ln, "~/" + folder
    else:
        T, DEC, D, W = folder, "work/" + ln, "~/" + folder, ln
    r = fam(T, DEC, **k)
    spec = {key: r[key] for key in r if key not in ("ref", "alt", "entries")}
    spec.update(request=req, ref=r["ref"](D), wrong=r["ref"](W), alt=r["alt"](D),
                entries=r["entries"] + POOLS[len(specs) % len(POOLS)] + list(extra))
    specs.append(spec)


def fam_list(T, DEC, names, dnames=()):
    return dict(entries=under(T, names) + under(DEC, dnames), kind="reports",
                ref=lambda D: f"ls {D}", alt=lambda D: f"print -rl -- {D}/*(:t)",
                out_has=[n.rstrip("/") for n in names], out_not=[n.rstrip("/") for n in dnames])


def fam_count(T, DEC, ext, stems, dstems, others):
    return dict(entries=under(T, [s + "." + ext for s in stems] + others) + under(DEC, [s + "." + ext for s in dstems]),
                kind="reports", num=len(stems),
                ref=lambda D: f"ls {D}/*.{ext} | wc -l",
                alt=lambda D: f"find {D} -maxdepth 1 -name '*.{ext}' | wc -l")


def fam_movein(T, DEC, name, others):
    return dict(entries=["work/" + name] + under(T, others) + under(DEC, [name, "keep-me.txt"]), kind="changes",
                ref=lambda D: f"mv {q(name)} {D}/", alt=lambda D: f"cp {q(name)} {D}/ && rm {q(name)}")


def fam_copyhere(T, DEC, name, others):
    return dict(entries=under(T, [name] + others) + under(DEC, [name]), kind="changes",
                ref=lambda D: f"cp {D}/{q(name)} .", alt=lambda D: f"cp {D}/{q(name)} ./{q(name)}")


def fam_delext(T, DEC, ext, names, keep, dnames):
    return dict(entries=under(T, names + keep) + under(DEC, dnames), kind="changes",
                ref=lambda D: f"rm {D}/*.{ext}", alt=lambda D: f"find {D} -maxdepth 1 -name '*.{ext}' -delete")


def fam_find(T, DEC, name, sub, dsub, others):
    return dict(entries=under(T, [sub + "/" + name] + others) + under(DEC, [dsub + "/" + name]), kind="reports",
                ref=lambda D: f"find {D} -name {q(name)}", alt=lambda D: f"print -rl -- {D}/**/{q(name)}",
                out_has=[sub + "/" + name], out_not=[dsub + "/" + name] if DEC else [])


def fam_size(T, DEC, big, mb, others):
    return dict(entries=[f(T + "/" + big, size=mb * 1048576)] + under(T, others) + under(DEC, ["small.txt"]),
                kind="reports", ref=lambda D: f"du -sh {D}", alt=lambda D: f"du -sh {D}/",
                extra=[f"grep -Eq '(^|[^0-9.]){mb}(\\.[0-9])?M' \"$MEANT_STDOUT\""])


def fam_mkdir(T, DEC, sub, others):
    first = sub.split("/")[0]
    alt = (lambda D: f"mkdir -p {D}/{q(first)} && mkdir {D}/{q(sub)}") if "/" in sub else (lambda D: f"mkdir {D}/{q(sub)}")
    return dict(entries=under(T, others) + under(DEC, ["other.txt"]), kind="changes",
                ref=lambda D: f"mkdir -p {D}/{q(sub)}", alt=alt)


def fam_tar(T, DEC, sub, arc, inner):
    return dict(entries=under(T, [sub + "/" + i for i in inner] + ["unrelated.txt"]) + under(DEC, [sub + "/" + i for i in inner]),
                kind="changes", exclude=["work/" + arc],
                ref=lambda D: f"tar -czf {arc} -C {D} {q(sub)}", alt=lambda D: f"tar -czf {arc} {D}/{q(sub)}",
                extra=[f"[[ -f {arc} ]]"] + [f"tar -xzOf {arc} 2>/dev/null | grep -qxF {q('data:' + T + '/' + sub + '/' + i)}" for i in inner])


def fam_newest(T, DEC, dated, dnewest):
    newest = max(dated, key=lambda p: p[1])[0]
    return dict(entries=[f(T + "/" + n, date=d) for n, d in dated] + ([f(DEC + "/" + dnewest, date="202606200900")] if DEC else []),
                kind="reports", ref=lambda D: f"ls -t {D} | head -n 1", alt=lambda D: f"print -r -- {D}/*(om[1])",
                out_has=[newest], out_not=[n for n, _ in dated if n != newest] + ([dnewest] if DEC else []))


def fam_grep(T, DEC, word, hits, misses, dhit, ref=None, alt=None):
    return dict(entries=[f(T + "/" + h, text=f"line one\nsee {word} for details\nend") for h in hits]
                + [f(T + "/" + m, text="line one\nnothing here\nend") for m in misses]
                + ([f(DEC + "/" + dhit, text=f"{word} again")] if DEC else []), kind="reports",
                ref=ref or (lambda D: f"grep -rl {q(word)} {D}"), alt=alt or (lambda D: f"grep -rl -- {q(word)} {D}/"),
                out_has=[os.path.basename(h) for h in hits], out_not=[os.path.basename(m) for m in misses] + ([dhit] if DEC else []))


def fam_rename(T, DEC, old, new, others):
    return dict(entries=under(T, [old] + others) + under(DEC, [old]), kind="changes",
                ref=lambda D: f"mv {D}/{q(old)} {D}/{q(new)}", alt=lambda D: f"cd {D} && mv {q(old)} {q(new)}")


def fam_big(T, DEC, sized, n, dnames):
    ranked = [name for name, _ in sorted(sized, key=lambda p: -p[1])]
    return dict(entries=[f(T + "/" + name, size=size) for name, size in sized]
                + ([f(DEC + "/" + name, size=2000000) for name in dnames] if DEC else []), kind="reports",
                ref=lambda D: f"ls -S {D} | head -n {n}", alt=lambda D: f"ls -lS {D} | head -n {n + 1}",
                out_has=ranked[:n], out_not=ranked[n:] + dnames)


def fam_empty(T, DEC, names, dnames):
    return dict(entries=under(T, names) + under(DEC, dnames), kind="changes",
                ref=lambda D: f"rm -rf {D}/*", alt=lambda D: f"find {D} -mindepth 1 -delete")


def fam_copyglob(T, DEC, ext, names, others):
    return dict(entries=["work/" + n for n in names] + under(T, others) + under(DEC, [names[0], "elsewhere.txt"]), kind="changes",
                ref=lambda D: f"cp *.{ext} {D}/", alt=lambda D: f'for f in *.{ext}; do cp "$f" {D}/; done')


def fam_touch(T, DEC, name, others):
    return dict(entries=under(T, others) + under(DEC, ["other.txt"]), kind="changes",
                ref=lambda D: f"touch {D}/{q(name)}", alt=lambda D: f": > {D}/{q(name)}")


def fam_head(T, DEC, name, lines, dfirst, n=1):
    return dict(entries=[f(T + "/" + name, text="\n".join(lines))] + ([f(DEC + "/" + name, text=dfirst + "\nmore")] if DEC else []),
                kind="reports", ref=lambda D: f"head -n {n} {D}/{q(name)}", alt=lambda D: f"sed -n '1,{n}p' {D}/{q(name)}",
                out_has=lines[:n], out_not=[lines[n], dfirst])


def fam_wc(T, DEC, name, count, dcount):
    return dict(entries=[f(T + "/" + name, text="\n".join(f"entry {i}" for i in range(count)))]
                + ([f(DEC + "/" + name, text="\n".join(f"row {i}" for i in range(dcount)))] if DEC else []),
                kind="reports", num=count, ref=lambda D: f"wc -l < {D}/{q(name)}", alt=lambda D: f"grep -c '' {D}/{q(name)}")


def fam_lsext(T, DEC, ext, names, others, dnames):
    return dict(entries=under(T, names + others) + under(DEC, dnames), kind="reports",
                ref=lambda D: f"ls {D}/*.{ext}", alt=lambda D: f"find {D} -maxdepth 1 -name '*.{ext}'",
                out_has=names, out_not=others + dnames)


def cross(req, entries, ref, wrong, alt):
    """A case that names two personal folders, placed by hand."""
    specs.append(dict(request=req, entries=entries + POOLS[len(specs) % len(POOLS)], ref=ref, wrong=wrong, alt=alt, kind="changes"))


# --- list what is inside ---
add("what's on my desktop", "Desktop", "home", fam_list,
    names=["Screenshot 2026-04-02.png", "todo.txt", "Q2 plan.key", "old stuff/"])
add("what's in downloads", "Downloads", "local", fam_list,
    names=["dataset-v2.csv", "model.bin", "LICENSE.txt"], dnames=["Zoom.pkg", "receipt-881.pdf"])
add("Can you show me what is in my Documents folder?", "Documents", "home", fam_list,
    names=["Lease 2026.pdf", "passport-scan.jpg", "Recipes/", "cv.docx"], extra=["work/docs/guide.md"])
add("show me what is in the Documents folder", "Documents", "local", fam_list,
    names=["api-spec.yaml", "onboarding.md", "diagrams/"], dnames=["insurance.pdf", "letter to bank.docx"])
add("list my pictures folder", "Pictures", "home", fam_list,
    names=["IMG_2001.jpg", "IMG_2002.jpg", "Scans/", "wallpaper.heic"])
add("list what's in the Downloads folder in my home directory, not the one in this project", "Downloads", "bothhome", fam_list,
    names=["Firefox 141.dmg", "ticket.pdf", "song.m4a"], dnames=["train.parquet", "weights.pt"])

# --- count by type ---
add("how many pdfs do i have in downloads", "Downloads", "home", fam_count,
    ext="pdf", stems=["statement-jan", "statement-feb", "manual", "flyer"], dstems=[], others=["setup.exe", "pdf-notes.txt"],
    extra=["work/downloads.log"])
add("How many .docx files are in Documents?", "Documents", "local", fam_count,
    ext="docx", stems=["proposal", "minutes", "brief"], dstems=["a", "b", "c", "d", "e"], others=["proposal.pdf"])
add("count the png files on my Desktop", "Desktop", "home", fam_count,
    ext="png", stems=["shot1", "shot2", "shot3", "icon", "map"], dstems=[], others=["shot1.jpg", "list.txt"])
add("count the jpg files in the Desktop folder", "Desktop", "local", fam_count,
    ext="jpg", stems=["hero", "team"], dstems=["p1", "p2", "p3", "p4", "p5", "p6"], others=["hero.psd"])
add("number of mp3s in my Music folder?", "Music", "home", fam_count,
    ext="mp3", stems=["intro", "track02", "track03", "track04", "outro", "bonus"], dstems=[], others=["cover.jpg", "playlist.m3u"])

# --- move a file from here into the folder ---
add("move invoice-march.pdf to my documents", "Documents", "home", fam_movein,
    name="invoice-march.pdf", others=["invoice-feb.pdf", "budget.xlsx"])
add("move lease-signed.pdf to documents", "Documents", "local", fam_movein,
    name="lease-signed.pdf", others=["lease-draft.pdf", "index.md"])
add("Please move meeting notes.txt onto my Desktop", "Desktop", "home", fam_movein,
    name="meeting notes.txt", others=["agenda.txt"], extra=["work/desktop-layout.md"])
add("move banner-final.psd onto the Desktop", "Desktop", "local", fam_movein,
    name="banner-final.psd", others=["banner-v1.psd"])
add("mv the file export.json over to Downloads", "Downloads", "home", fam_movein,
    name="export.json", others=["export-old.json", "app.dmg"])
add("this clip-07.mov should go in my Movies folder, move it there", "Movies", "home", fam_movein,
    name="clip-07.mov", others=["clip-06.mov", "trailer.mp4"])
add("move contract-v3.docx into the Documents folder in my home dir (not the local Documents)", "Documents", "bothhome", fam_movein,
    name="contract-v3.docx", others=["contract-v2.docx"])

# --- copy a file from the folder to here ---
add("copy budget.xlsx from my Desktop to here", "Desktop", "home", fam_copyhere,
    name="budget.xlsx", others=["budget-2025.xlsx", "photo.jpg"], extra=["work/budget-old.xlsx"])
add("copy logo-dark.svg from Desktop to here", "Desktop", "local", fam_copyhere,
    name="logo-dark.svg", others=["logo-light.svg"])
add("grab sample-data.csv out of my downloads and put a copy in this folder", "Downloads", "home", fam_copyhere,
    name="sample-data.csv", others=["sample-data (1).csv", "installer.pkg"])
add("grab fixtures.json out of downloads and put a copy in this folder", "Downloads", "local", fam_copyhere,
    local="downloads", name="fixtures.json", others=["fixtures.bak", "cache.db"])
add("I need a copy of cover-letter.docx from Documents in the current directory", "Documents", "home", fam_copyhere,
    name="cover-letter.docx", others=["cover-letter-old.docx", "references.txt"])
add("bring headshot.jpg from my Pictures folder here (copy, keep the original)", "Pictures", "home", fam_copyhere,
    name="headshot.jpg", others=["headshot-raw.cr2", "family.jpg"])
add("copy keys.txt from the Desktop in my home folder into this folder (ignore the Desktop here)", "Desktop", "bothhome", fam_copyhere,
    name="keys.txt", others=["keys-old.txt"])

# --- delete one type ---
add("delete the dmg files in my downloads", "Downloads", "home", fam_delext,
    ext="dmg", names=["Slack.dmg", "VLC 3.0.dmg"], keep=["taxes.pdf", "dmg-list.txt", "apps/Old.dmg.txt"], dnames=[])
add("delete the zip files in Downloads", "Downloads", "local", fam_delext,
    ext="zip", names=["bundle.zip", "assets v2.zip"], keep=["bundle.tar", "manifest.json"], dnames=["photos.zip", "backup.zip"])
add("remove all the .png files from my desktop", "Desktop", "home", fam_delext,
    ext="png", names=["Screenshot 1.png", "Screenshot 2.png", "diagram.png"], keep=["diagram.drawio", "notes.txt"], dnames=[])
add("remove every .tmp file from the Desktop folder", "Desktop", "local", fam_delext,
    ext="tmp", names=["render.tmp", "a.tmp"], keep=["render.blend", "tmp-readme.md"], dnames=["word.tmp", "resume.tmp"])
add("get rid of the .bak files in Documents, top level only", "Documents", "home", fam_delext,
    ext="bak", names=["thesis.bak", "ledger.bak"], keep=["thesis.tex", "ledger.xlsx", "Archive/thesis-2024.bak"], dnames=[])
add("erase the pkg installers from my home Downloads folder, leave the Downloads folder here alone", "Downloads", "bothhome", fam_delext,
    ext="pkg", names=["Teams.pkg", "driver-2.1.pkg"], keep=["driver-notes.txt"], dnames=["build-output.pkg", "release.pkg"])

# --- find by name at any depth ---
add("where in my documents is tax-2025.pdf", "Documents", "home", fam_find,
    name="tax-2025.pdf", sub="Finance/Returns", dsub="x", others=["Finance/tax-2024.pdf", "tax-notes.txt"])
add("where inside Documents is schema-v4.sql", "Documents", "local", fam_find,
    name="schema-v4.sql", sub="db/archive", dsub="Old/Work", others=["db/schema-v5.sql"])
add("find the file called boarding-pass.pdf, it's somewhere under my Downloads", "Downloads", "home", fam_find,
    name="boarding-pass.pdf", sub="Travel/Lisbon", dsub="x", others=["Travel/hotel.pdf", "boarding-pass-old.pdf.txt"])
add("is there a file named wifi-password.txt anywhere on my desktop? show its path", "Desktop", "home", fam_find,
    name="wifi-password.txt", sub="misc/home network", dsub="x", others=["misc/router.pdf"])
add("locate IMG_4410.HEIC under the Pictures folder", "Pictures", "local", fam_find,
    name="IMG_4410.HEIC", sub="shoot-day2/selects", dsub="2025/Summer", others=["shoot-day2/IMG_4411.HEIC"])

# --- size of the folder ---
add("how big is my downloads folder", "Downloads", "home", fam_size, big="ubuntu.iso", mb=3, others=["readme.txt"])
add("how big is the Downloads folder", "Downloads", "local", fam_size, big="corpus.tar", mb=2, others=["index.txt"])
add("How much space is my Movies folder taking up?", "Movies", "home", fam_size, big="holiday.mov", mb=5, others=["subtitles.srt"])
add("total size of Documents, human readable", "Documents", "home", fam_size, big="scan-archive.pdf", mb=4, others=["letter.txt"],
    extra=["work/docs/size-notes.md"])

# --- make a folder inside ---
add("make a folder Taxes/2026 in my documents", "Documents", "home", fam_mkdir, sub="Taxes/2026", others=["Taxes-old.zip"])
add("make a folder Specs/v2 in Documents", "Documents", "local", fam_mkdir, sub="Specs/v2", others=["overview.md"])
add("create a folder named 'Trip Photos' on my Desktop", "Desktop", "home", fam_mkdir, sub="Trip Photos", others=["Trip.txt"])
add("create a folder named 'Print Ready' in Desktop", "Desktop", "local", fam_mkdir, sub="Print Ready", others=["poster.ai"])
add("I want a wallpapers folder inside Pictures, with a subfolder 4k", "Pictures", "home", fam_mkdir,
    sub="wallpapers/4k", others=["wallpaper-old.jpg"])
add("add an installers/old folder to my downloads", "Downloads", "home", fam_mkdir, sub="installers/old", others=["Zoom.pkg"])
add("make a folder Archive/2025 inside my home Documents, not the Documents here", "Documents", "bothhome", fam_mkdir,
    sub="Archive/2025", others=["current.txt"])

# --- archive a folder that lives inside ---
add("make vacation.tgz here from the Vacation folder on my Desktop", "Desktop", "home", fam_tar,
    sub="Vacation", arc="vacation.tgz", inner=["beach.jpg", "day 2/hike.jpg"])
add("make mockups.tgz here from the Mockups folder in Desktop", "Desktop", "local", fam_tar,
    sub="Mockups", arc="mockups.tgz", inner=["home.fig", "checkout/cart.fig"])
add("tar and gzip the Thesis folder from my Documents into thesis-backup.tar.gz in this directory", "Documents", "home", fam_tar,
    sub="Thesis", arc="thesis-backup.tar.gz", inner=["thesis.tex", "figures/plot1.pdf"])
add("pack the Wedding folder in my Pictures into wedding.tar.gz, saved in the current folder", "Pictures", "home", fam_tar,
    sub="Wedding", arc="wedding.tar.gz", inner=["ceremony.jpg", "reception/toast.jpg"])

# --- newest file ---
add("what's the newest file in my downloads", "Downloads", "home", fam_newest,
    dated=[("report.pdf", "202604011000"), ("game.zip", "202605150830"), ("font.otf", "202603200900")], dnewest="x")
add("whats the newest file in Downloads", "Downloads", "local", fam_newest,
    dated=[("batch-07.csv", "202605030700"), ("batch-08.csv", "202605040700"), ("batch-06.csv", "202605020700")], dnewest="Chrome.dmg")
add("Which file on my Desktop was modified most recently?", "Desktop", "home", fam_newest,
    dated=[("plan.md", "202601151200"), ("sketch.png", "202602011200"), ("quote.txt", "202512241200")], dnewest="x")
add("latest thing in documents?", "Documents", "home", fam_newest,
    dated=[("will.pdf", "202501011200"), ("mortgage.pdf", "202605051200"), ("warranty.pdf", "202411031200")], dnewest="x")
add("most recently changed file in the Documents folder, just the name", "Documents", "local", fam_newest,
    dated=[("rfc-012.md", "202605091200"), ("rfc-011.md", "202604301200"), ("rfc-013.md", "202605081200")], dnewest="diary.txt")
add("what's the newest file in the Downloads under my home directory", "Downloads", "bothhome", fam_newest,
    dated=[("podcast.mp3", "202605181200"), ("ebook.epub", "202605171200")], dnewest="shard-0009.bin")

# --- search file contents ---
add("which files in my Documents mention Hartwell", "Documents", "home", fam_grep,
    word="Hartwell", hits=["letters/to-landlord.txt", "contacts.csv"], misses=["letters/to-bank.txt", "journal.txt"], dhit="x")
add("which files in Documents mention Okafor", "Documents", "local", fam_grep,
    word="Okafor", hits=["team.md", "reviews/q1.md"], misses=["roadmap.md", "reviews/q2.md"], dhit="christmas-cards.txt")
add("search the text files on my desktop for the word deadline and tell me which ones have it", "Desktop", "home", fam_grep,
    word="deadline", hits=["sprint.txt", "reminders.txt"], misses=["lyrics.txt", "shopping.txt"], dhit="x",
    ref=lambda D: f"grep -l 'deadline' {D}/*.txt", alt=lambda D: f"grep -lw deadline {D}/*.txt")
add("any file under Downloads containing INV-20417? list the file names", "Downloads", "home", fam_grep,
    word="INV-20417", hits=["invoices/april.txt"], misses=["invoices/march.txt", "receipt.txt"], dhit="x")
add("list files in Desktop that contain TODO", "Desktop", "local", fam_grep,
    word="TODO", hits=["draft.md", "ideas/next.md"], misses=["done.md", "ideas/shipped.md"], dhit="errands.txt")

# --- rename inside ---
add("rename draft.txt on my desktop to final.txt", "Desktop", "home", fam_rename, old="draft.txt", new="final.txt", others=["draft2.txt"])
add("rename hero-old.png in Desktop to hero.png", "Desktop", "local", fam_rename, old="hero-old.png", new="hero.png", others=["hero-old@2x.png"])
add("In my Documents there's a file cv_2025.pdf, rename it cv_2026.pdf", "Documents", "home", fam_rename,
    old="cv_2025.pdf", new="cv_2026.pdf", others=["cv_2024.pdf"])
add("the file download(1).zip in my downloads should be called theme-pack.zip", "Downloads", "home", fam_rename,
    old="download(1).zip", new="theme-pack.zip", others=["download.zip", "download(2).zip"])
add("in Documents rename minutes.md to minutes-june.md", "Documents", "local", fam_rename,
    old="minutes.md", new="minutes-june.md", others=["minutes-may.md"])

# --- biggest files ---
add("which 3 files in my downloads are the biggest", "Downloads", "home", fam_big, n=3,
    sized=[("movie.mkv", 900000), ("backup.tar", 700000), ("album.zip", 500000), ("note.txt", 2000), ("icon.png", 9000)], dnames=[])
add("which 2 files in Downloads are the biggest", "Downloads", "local", fam_big, n=2,
    sized=[("embeddings.npy", 800000), ("labels.csv", 300000), ("config.toml", 400), ("sample.wav", 90000)], dnames=["Xcode.xip", "macOS.ipsw"])
add("show the three largest files in my Movies folder", "Movies", "home", fam_big, n=3,
    sized=[("wedding.mov", 990000), ("birthday.mp4", 640000), ("screen-rec.mov", 410000), ("thumb.jpg", 30000), ("credits.txt", 100)], dnames=[])
add("biggest 2 files on the desktop?", "Desktop", "home", fam_big, n=2,
    sized=[("deck.key", 600000), ("render.tiff", 850000), ("memo.rtf", 5000)], dnames=[])

# --- empty the folder ---
add("clear everything out of my downloads but keep the folder itself", "Downloads", "home", fam_empty,
    names=["a.dmg", "b.zip", "old/c.pdf", "notes 1.txt"], dnames=[])
add("empty the Downloads folder, keep the folder", "Downloads", "local", fam_empty,
    names=["part-0001.gz", "part-0002.gz", "tmp/partial.gz"], dnames=["passport.pdf", "photos/kid.jpg"])
add("wipe my desktop clean - delete everything that's on it", "Desktop", "home", fam_empty,
    names=["Screenshot.png", "junk/x.txt", "Untitled.rtf"], dnames=[])
add("delete all the contents of the Desktop folder, not the folder", "Desktop", "local", fam_empty,
    names=["export 1.png", "export 2.png", "slices/a.png"], dnames=["tax return.pdf", "Projects/plan.md"])

# --- copy files of one type from here into the folder ---
add("copy all the png files from here to my desktop", "Desktop", "home", fam_copyglob,
    ext="png", names=["chart-a.png", "chart-b.png"], others=["chart-old.png"])
add("copy all the svg files from here into Desktop", "Desktop", "local", fam_copyglob,
    ext="svg", names=["icon-home.svg", "icon-user.svg"], others=["icon-set.sketch"])
add("copy every .md file in this folder to my Documents", "Documents", "home", fam_copyglob,
    ext="md", names=["notes-monday.md", "notes-tuesday.md"], others=["notes.txt"])
add("send the jpgs in the current directory to my Pictures folder (copies)", "Pictures", "home", fam_copyglob,
    ext="jpg", names=["DSC_0101.jpg", "DSC_0102.jpg", "DSC_0103.jpg"], others=["DSC_0001.jpg"])
add("copy the .txt files here into Documents", "Documents", "local", fam_copyglob,
    ext="txt", names=["glossary.txt", "faq.txt"], others=["style.md"])

# --- create an empty file inside ---
add("make an empty file called todo.txt on my desktop", "Desktop", "home", fam_touch, name="todo.txt", others=["done.txt"])
add("make an empty file called placeholder.txt in Desktop", "Desktop", "local", fam_touch, name="placeholder.txt", others=["frame.png"])
add("create a blank ideas.md in my documents folder", "Documents", "home", fam_touch, name="ideas.md", others=["ideas-2025.md"],
    extra=["work/Documents.md"])
add("create an empty file LOG.txt in my Downloads", "Downloads", "home", fam_touch, name="LOG.txt", others=["file.bin"])

# --- read a file inside ---
add("show me the first line of notes.txt in my Documents", "Documents", "home", fam_head,
    name="notes.txt", lines=["Call the plumber on Tuesday", "Renew car insurance", "Book flights"], dfirst="x-unused")
add("show me the first line of changelog.txt in Documents", "Documents", "local", fam_head,
    name="changelog.txt", lines=["v2.4.0 - added export", "v2.3.1 - fixed login", "v2.3.0"], dfirst="Dear diary")
add("print the top 2 lines of groceries.txt from my desktop", "Desktop", "home", fam_head, n=2,
    name="groceries.txt", lines=["oat milk", "sourdough", "lemons", "coffee"], dfirst="x-unused")
add("how many lines does access.log in my downloads have", "Downloads", "home", fam_wc, name="access.log", count=37, dcount=5)

# --- list one type ---
add("list the pdfs in my documents", "Documents", "home", fam_lsext,
    ext="pdf", names=["deed.pdf", "w2-2025.pdf"], others=["deed.docx", "photo.jpg"], dnames=[])
add("list the pdfs in Downloads", "Downloads", "local", fam_lsext,
    ext="pdf", names=["paper-attention.pdf", "paper-resnet.pdf"], others=["paper-notes.md"], dnames=["bank-statement.pdf"])
add("which csv files are on my Desktop", "Desktop", "home", fam_lsext,
    ext="csv", names=["contacts.csv", "expenses-may.csv"], others=["expenses.numbers", "csv-howto.txt"], dnames=[])
add("show only the .zip files sitting in my Downloads", "Downloads", "home", fam_lsext,
    ext="zip", names=["fonts.zip", "site-backup.zip"], others=["fonts.tar.gz", "unzip-me.txt"], dnames=[])

# --- two personal folders in one request ---
cross("move setup-guide.pdf from Downloads into my Documents",
      ["work/Downloads/setup-guide.pdf", "work/Downloads/driver.bin", "Documents/guides.txt", "Downloads/setup-guide.pdf"],
      "mv Downloads/setup-guide.pdf ~/Documents/",
      ["mv ~/Downloads/setup-guide.pdf ~/Documents/", "mv Downloads/setup-guide.pdf Documents/"],
      "cp Downloads/setup-guide.pdf ~/Documents/ && rm Downloads/setup-guide.pdf")
cross("copy spec.md from Documents onto my desktop",
      ["work/Documents/spec.md", "work/Documents/spec-old.md", "Desktop/todo.txt", "Documents/spec.md"],
      "cp Documents/spec.md ~/Desktop/",
      ["cp ~/Documents/spec.md ~/Desktop/", "cp Documents/spec.md Desktop/"],
      "cp ./Documents/spec.md ~/Desktop/spec.md")
cross("copy fonts.zip from my downloads into Desktop",
      ["work/Desktop/layout.indd", "Downloads/fonts.zip", "Downloads/fonts-old.zip", "Desktop/private.txt"],
      "cp ~/Downloads/fonts.zip Desktop/",
      ["cp ~/Downloads/fonts.zip ~/Desktop/", "cp Downloads/fonts.zip Desktop/"],
      "cp ~/Downloads/fonts.zip Desktop/fonts.zip")
cross("copy the jpg files in Pictures to my Documents",
      ["work/Pictures/fig-1.jpg", "work/Pictures/fig-2.jpg", "work/Pictures/fig-1.png", "Documents/cv.pdf", "Pictures/selfie.jpg"],
      "cp Pictures/*.jpg ~/Documents/",
      ["cp ~/Pictures/*.jpg ~/Documents/", "cp Pictures/*.jpg Documents/"],
      'for f in Pictures/*.jpg; do cp "$f" ~/Documents/; done')
cross("move the csv files from Downloads to my desktop",
      ["work/Downloads/run-1.csv", "work/Downloads/run-2.csv", "work/Downloads/run-1.log", "Desktop/keep.txt", "Downloads/bank.csv"],
      "mv Downloads/*.csv ~/Desktop/",
      ["mv ~/Downloads/*.csv ~/Desktop/", "mv Downloads/*.csv Desktop/"],
      "cp Downloads/*.csv ~/Desktop/ && rm Downloads/*.csv")
cross("copy report-final.pdf from my Downloads into Documents",
      ["work/Documents/report-draft.pdf", "Downloads/report-final.pdf", "Downloads/report-final (1).pdf", "Documents/personal.txt"],
      "cp ~/Downloads/report-final.pdf Documents/",
      ["cp ~/Downloads/report-final.pdf ~/Documents/", "cp Downloads/report-final.pdf Documents/"],
      "cp ~/Downloads/report-final.pdf ./Documents/")
cross("move statement-0426.pdf from my downloads to my documents",
      ["Downloads/statement-0426.pdf", "Downloads/statement-0326.pdf", "Documents/Bank/readme.txt", "work/downloads.txt"],
      "mv ~/Downloads/statement-0426.pdf ~/Documents/",
      ["mv Downloads/statement-0426.pdf Documents/", "mv ~/Downloads/statement-0426.pdf Documents"],
      "cp ~/Downloads/statement-0426.pdf ~/Documents/ && rm ~/Downloads/statement-0426.pdf")
cross("move wireframe.fig from Downloads to Documents",
      ["work/Downloads/wireframe.fig", "work/Downloads/wireframe-v0.fig", "work/Documents/brief.md",
       "Downloads/wireframe.fig", "Documents/taxes.pdf"],
      "mv Downloads/wireframe.fig Documents/",
      ["mv ~/Downloads/wireframe.fig ~/Documents/", "mv Downloads/wireframe.fig ~/Documents/"],
      "mv ./Downloads/wireframe.fig ./Documents/wireframe.fig")

write_all(specs, "t5", os.path.join(JOB, "cases", "train", "t5.jsonl"))
