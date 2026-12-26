"""Theme 1, part 1: newest and oldest files, biggest and smallest files, permissions."""
from caselib import DIR, f

#: Timestamps from newest to oldest.
STAMPS = ["202601201015", "202601120900", "202512301730", "202512110800", "202511250645",
          "202511021200", "202510150930", "202509281400", "202509010700", "202508120800"]


def aged(names, folder="", **more):
    """Files listed newest first, each older than the one before."""
    files = {folder + name: f(t=STAMPS[i]) for i, name in enumerate(names)}
    files.update(more)
    return files


def sized(pairs, folder="", **more):
    """Files with exact sizes, from (name, bytes) pairs."""
    files = {folder + name: f(z=size) for name, size in pairs}
    files.update(more)
    return files


def without(files, names):
    """The files dict minus some names."""
    return {k: v for k, v in files.items() if k not in names}


def moved(files, names, dest):
    """The files dict with some names moved into a folder, keeping their contents."""
    out = {}
    for k, v in files.items():
        if k in names:
            spec = dict(v) if isinstance(v, dict) else f()
            if spec["c"] is None and spec["z"] is None:
                spec["c"] = "data:" + k + "\n"
            out[dest + k.split("/")[-1]] = spec
        else:
            out[k] = v
    return out


def copied(files, names, dest):
    """The files dict with some names also copied into a folder."""
    out = dict(files)
    for k in names:
        spec = dict(files[k]) if isinstance(files[k], dict) else f()
        if spec["c"] is None and spec["z"] is None:
            spec["c"] = "data:" + k + "\n"
        out[dest + k.split("/")[-1]] = spec
    return out


def add_all(b):
    """Add this part's cases to the book."""
    # ---- newest and oldest ----
    fs = aged(["deploy.log", "cron.log", "mail.log", "auth.log", "kernel.log"],
              **{"notes.txt": f(t="202601251200"), "old/boot.log": f(t="202601221200")})
    b.add("newest-oldest", "list the three newest log files", "print -rl -- *.log(om[1,3])", fs,
          out=dict(yes=["deploy.log", "cron.log", "mail.log"], no=["auth.log", "kernel.log", "notes.txt", "boot.log"]),
          wrong=["rm -- *.log(om[1,3])", "print -rl -- *.log(Om[1,3])", "ls -t | head -n 3"],
          alt=["ls -t -- *.log | head -n 3", "ls -lt -- *.log(om[1,3])"])

    fs = aged(["render-04.tmp", "render-03.tmp", "render-02.tmp", "render-01.tmp", "render-00.tmp"],
              **{"render.blend": f(t="202601251200"), "scratch/keep.tmp": f(t="202601221200")})
    b.add("newest-oldest", "delete the three newest .tmp files", "rm -- *.tmp(om[1,3])", fs,
          expect=without(fs, ["render-04.tmp", "render-03.tmp", "render-02.tmp"]),
          wrong=["print -rl -- *.tmp(om[1,3])", "rm -- *.tmp(Om[1,3])", "rm -- *.tmp"],
          alt=["ls -t -- *.tmp | head -n 3 | xargs rm --", "rm -f -- *.tmp(.om[1,3])"])

    fs = aged(["scan 0412.pdf", "lease.pdf", "tax return.pdf", "manual.pdf", "warranty.pdf", "receipt.pdf"],
              **{"receipt.png": f(t="202507010900")})
    b.add("newest-oldest", "which are the two oldest pdfs in here?", "print -rl -- *.pdf(Om[1,2])", fs,
          out=dict(yes=["receipt.pdf", "warranty.pdf"], no=["manual.pdf", "lease.pdf", "tax return.pdf", "scan 0412.pdf", "receipt.png"]),
          wrong=["rm -- *.pdf(Om[1,2])", "print -rl -- *.pdf(om[1,2])", "ls -tr | head -n 2"],
          alt=["ls -tr -- *.pdf | head -n 2", "ls -ltr -- *.pdf | head -n 2"])

    fs = aged(["sales q4.csv", "sales q3.csv", "returns.csv", "sales q2.csv", "sales q1.csv"],
              **{"archive/sales 2024.csv": f(t="202501010900"), "sales q1.xlsx": f(t="202507010900")})
    b.add("newest-oldest", "move the two oldest csv files into archive", "mv -n -- *.csv(Om[1,2]) archive/", fs,
          expect=moved(fs, ["sales q1.csv", "sales q2.csv"], "archive/"),
          wrong=["print -rl -- *.csv(Om[1,2])", "mv -n -- *.csv(om[1,2]) archive/", "mv -n -- *.csv archive/"],
          alt=["mv -- *.csv(.Om[1,2]) archive", "for x in *.csv(Om[1,2]); do mv -- \"$x\" archive/; done"])

    fs = aged(["installer.dmg", "flight ticket.pdf", "fonts.zip", "meme.gif", "invoice-881.pdf", "wallpaper.heic", "setup.pkg"],
              folder="incoming/", **{"incoming/unsorted/later.txt": f(t="202601241200"), "report.pdf": f(t="202601241200")})
    b.add("newest-oldest", "Show me the 5 most recently modified files in the incoming folder.",
          "ls -lt -- incoming/*(.om[1,5])", fs,
          out=dict(yes=["installer.dmg", "flight ticket.pdf", "fonts.zip", "meme.gif", "invoice-881.pdf"],
                   no=["wallpaper.heic", "setup.pkg", "report.pdf"]),
          wrong=["rm -- incoming/*(.om[1,5])", "ls -ltr incoming | head -n 6", "ls -lt | head -n 6"],
          alt=["print -rl -- incoming/*(.om[1,5])", "ls -tp incoming | grep -v / | head -n 5"])

    fs = aged(["IMG_2291.jpg", "IMG_2290.jpg", "IMG_2288.jpg", "IMG_2287.jpg", "IMG_2285.jpg", "IMG_2280.jpg", "IMG_2279.jpg"],
              folder="shots/", **{"shots/IMG_2292.mov": f(t="202601241200"), "picks/IMG_1001.jpg": f(t="202501010900")})
    b.add("newest-oldest", "copy the 5 most recently modified jpgs from shots into picks",
          "cp -- shots/*.jpg(om[1,5]) picks/", fs,
          expect=copied(fs, ["shots/IMG_2291.jpg", "shots/IMG_2290.jpg", "shots/IMG_2288.jpg", "shots/IMG_2287.jpg", "shots/IMG_2285.jpg"], "picks/"),
          wrong=["print -rl -- shots/*.jpg(om[1,5])", "mv -- shots/*.jpg(om[1,5]) picks/", "cp -- shots/*(om[1,5]) picks/"],
          alt=["cp -p -- shots/*.jpg(.om[1,5]) picks", "for x in shots/*.jpg(om[1,5]); do cp -- \"$x\" picks/; done"])

    fs = aged(["minutes.docx", "budget.xlsx", "todo.txt", "logo.svg"], **{"archive/zz.txt": None})
    b.add("newest-oldest", "whats the newest file here", "print -r -- *(.om[1])", fs,
          out=dict(yes=["minutes.docx"], no=["budget.xlsx", "todo.txt", "logo.svg", "archive", "zz.txt"]),
          wrong=["rm -- *(.om[1])", "print -r -- *(.Om[1])", "ls -t | head -n 1"],
          alt=["ls -lt -- *(.om[1])", "ls -tp | grep -v / | head -n 1"])

    fs = aged(["Screenshot 2026-01-20 at 10.15.02.png", "Screenshot 2026-01-12 at 09.00.41.png",
               "Screenshot 2025-12-30 at 17.30.11.png", "diagram.png"], **{"Screenshot notes.txt": f(t="202601251200")})
    b.add("newest-oldest", "get rid of the most recent screenshot, the png ones", "rm -- Screenshot*.png(om[1])", fs,
          expect=without(fs, ["Screenshot 2026-01-20 at 10.15.02.png"]),
          wrong=["print -r -- Screenshot*.png(om[1])", "rm -- Screenshot*.png", "rm -- Screenshot*(om[1])", "rm -- Screenshot*.png(Om[1])"],
          alt=["rm -- *.png(om[1])", "rm -- 'Screenshot 2026-01-20 at 10.15.02.png'"])

    names = ["db-0120.sql", "db-0112.sql", "db-1230.sql", "db-1211.sql", "db-1125.sql", "db-1102.sql", "db-1015.sql"]
    fs = aged(names, folder="dumps/", **{"dumps/restore.sh": f(t="202501010900"), "db-0901.sql": f(t="202509010700")})
    b.add("newest-oldest", "in dumps, which .sql files are NOT among the 4 newest? just list them",
          "print -rl -- dumps/*.sql(om[5,-1])", fs,
          out=dict(yes=["db-1125.sql", "db-1102.sql", "db-1015.sql"], no=["db-0120.sql", "db-0112.sql", "db-1230.sql", "db-1211.sql", "db-0901.sql"]),
          wrong=["rm -- dumps/*.sql(om[5,-1])", "print -rl -- dumps/*.sql(om[1,4])", "print -rl -- dumps/*.sql"],
          alt=["ls -t -- dumps/*.sql | tail -n +5", "ls -l -- dumps/*.sql(om[5,-1])"])

    names = ["site-0120.tar.gz", "site-0112.tar.gz", "site-1230.tar.gz", "site-1211.tar.gz", "site-1125.tar.gz", "site-1102.tar.gz"]
    fs = aged(names, folder="snapshots/", **{"snapshots/README": f(t="202401010900"), "site-0901.tar.gz": f(t="202509010700")})
    b.add("newest-oldest", "in snapshots keep only the 4 newest .tar.gz files and delete the rest of them",
          "rm -- snapshots/*.tar.gz(om[5,-1])", fs,
          expect=without(fs, ["snapshots/site-1125.tar.gz", "snapshots/site-1102.tar.gz"]),
          wrong=["print -rl -- snapshots/*.tar.gz(om[5,-1])", "rm -- snapshots/*.tar.gz(om[1,4])", "rm -- snapshots/*(om[5,-1])", "rm -- *.tar.gz(om[5,-1])"],
          alt=["ls -t -- snapshots/*.tar.gz | tail -n +5 | xargs rm --", "rm -f -- snapshots/*.tar.gz(.om[5,-1])"])

    fs = aged(["q4 forecast.xlsx", "headcount.xlsx", "q3 actuals.xlsx", "board deck.key"], folder="reports/",
              **{"reports/2019/ancient.xlsx": f(t="201901010900"), "ancient.txt": f(t="201801010900")})
    b.add("newest-oldest", "Which file in reports was modified the longest ago? Only files directly in it, not the subfolder.",
          "print -r -- reports/*(.Om[1])", fs,
          out=dict(yes=["board deck.key"], no=["q4 forecast.xlsx", "headcount.xlsx", "q3 actuals.xlsx", "ancient.xlsx", "ancient.txt"]),
          wrong=["rm -- reports/*(.Om[1])", "print -r -- reports/*(.om[1])", "find reports -type f | head -n 1"],
          alt=["ls -ltr -- reports/*(.Om[1])", "ls -trp reports | grep -v / | head -n 1"])

    fs = aged(["ticket 7781.eml", "ticket 7764.eml", "ticket 7702.eml", "ticket 7650.eml"], folder="inbox/",
              **{"done/ticket 7001.eml": f(t="202401010900"), "inbox/rules.json": f(t="202601251200")})
    b.add("newest-oldest", "move the oldest .eml in inbox over to done", "mv -n -- inbox/*.eml(Om[1]) done/", fs,
          expect=moved(fs, ["inbox/ticket 7650.eml"], "done/"),
          wrong=["print -r -- inbox/*.eml(Om[1])", "mv -n -- inbox/*.eml(om[1]) done/", "mv -n -- inbox/*.eml done/"],
          alt=["mv -- inbox/*.eml(.Om[1]) done", "mv -- 'inbox/ticket 7650.eml' done/"])

    fs = aged(["standup.md", "retro.md", "roadmap.md", "onboarding.md", "oncall.md", "glossary.md", "style.md", "faq.md"],
              **{"wiki.html": f(t="202601251200"), "drafts/idea.md": f(t="202601241200")})
    b.add("newest-oldest", "the 6 markdown files i touched most recently, names only pls", "print -rl -- *.md(om[1,6])", fs,
          out=dict(yes=["standup.md", "retro.md", "roadmap.md", "onboarding.md", "oncall.md", "glossary.md"],
                   no=["style.md", "faq.md", "wiki.html", "idea.md"]),
          wrong=["rm -- *.md(om[1,6])", "print -rl -- *.md(Om[1,6])", "print -rl -- *.md"],
          alt=["ls -t -- *.md | head -n 6", "ls -1t -- *.md(om[1,6])"])

    fs = aged(["laptop-0120.bak", "laptop-0112.bak", "laptop-1230.bak", "laptop-1211.bak"],
              **{"restore/README.txt": f(t="202401010900"), "laptop.cfg": f(t="202601251200")})
    b.add("newest-oldest", "Copy the latest .bak file into the restore folder.", "cp -- *.bak(om[1]) restore/", fs,
          expect=copied(fs, ["laptop-0120.bak"], "restore/"),
          wrong=["print -r -- *.bak(om[1])", "mv -- *.bak(om[1]) restore/", "cp -- *.bak restore/", "cp -- *.bak(Om[1]) restore/"],
          alt=["cp -p -- *.bak(.om[1]) restore", "cp -- laptop-0120.bak restore/"])

    fs = aged(["take 09.wav", "take 08.wav", "take 07.wav", "take 06.wav", "take 05.wav"], folder="session/",
              **{"session/mix.aup3": f(t="202601251200")})
    b.add("newest-oldest", "what are the 2 oldest wav files in session", "print -rl -- session/*.wav(Om[1,2])", fs,
          out=dict(yes=["take 05.wav", "take 06.wav"], no=["take 07.wav", "take 08.wav", "take 09.wav", "mix.aup3"]),
          wrong=["rm -- session/*.wav(Om[1,2])", "print -rl -- session/*.wav(om[1,2])", "print -rl -- session/*(Om[1,2])x"],
          alt=["ls -tr -- session/*.wav | head -n 2", "ls -ltr -- session/*.wav(Om[1,2])"])

    fs = aged(["clip 14.mp4", "clip 13.mp4", "clip 12.mp4", "clip 11.mp4", "clip 10.mp4"], folder="footage/",
              **{"footage/project.fcpx": f(t="202401010900"), "clip 01.mp4": f(t="202301010900")})
    b.add("newest-oldest", "remove the 2 oldest mp4 files in footage", "rm -- footage/*.mp4(Om[1,2])", fs,
          expect=without(fs, ["footage/clip 10.mp4", "footage/clip 11.mp4"]),
          wrong=["print -rl -- footage/*.mp4(Om[1,2])", "rm -- footage/*.mp4(om[1,2])", "rm -- footage/*(Om[1,2])", "rm -- *.mp4(Om[1,2])"],
          alt=["ls -tr -- footage/*.mp4 | head -n 2 | tr '\\n' '\\0' | xargs -0 rm --", "rm -f -- footage/*.mp4(.Om[1,2])"])

    # ---- biggest and smallest ----
    fs = sized([("raw-footage.mov", 90000), ("export.mp4", 61000), ("voiceover.wav", 30500), ("thumb.png", 2100), ("credits.txt", 310)],
               **{"assets/huge.psd": f(z=120000)})
    b.add("biggest-smallest", "show the 3 biggest files in this folder", "ls -lhS -- *(.OL[1,3])", fs,
          out=dict(yes=["raw-footage.mov", "export.mp4", "voiceover.wav"], no=["thumb.png", "credits.txt", "huge.psd"]),
          wrong=["rm -- *(.OL[1,3])", "ls -lhS -- *(.oL[1,3])", "ls -lhS"],
          alt=["print -rl -- *(.OL[1,3])", "ls -lS | grep -v '^d' | head -n 4"])

    fs = sized([("interview-a.mov", 88000), ("interview-b.mov", 71000), ("broll-1.mov", 45000), ("broll-2.mov", 12000), ("teaser.mov", 4000)],
               folder="clips/", **{"clips/edit.prproj": f(z=99000), "master.mov": f(z=150000)})
    b.add("biggest-smallest", "delete the 3 biggest .mov files in clips", "rm -- clips/*.mov(OL[1,3])", fs,
          expect=without(fs, ["clips/interview-a.mov", "clips/interview-b.mov", "clips/broll-1.mov"]),
          wrong=["ls -lhS -- clips/*.mov(OL[1,3])", "rm -- clips/*.mov(oL[1,3])", "rm -- clips/*(OL[1,3])", "rm -- clips/*.mov"],
          alt=["rm -f -- clips/*.mov(.OL[1,3])", "ls -S -- clips/*.mov | head -n 3 | xargs rm --"])

    fs = sized([("hero@2x.png", 52000), ("hero.png", 26000), ("icon-512.png", 9100), ("icon-64.png", 640), ("pixel.png", 70)],
               **{"empty.txt": f(z=0), "notes.md": f(z=15)})
    b.add("biggest-smallest", "which two png images are the smallest", "print -rl -- *.png(oL[1,2])", fs,
          out=dict(yes=["pixel.png", "icon-64.png"], no=["icon-512.png", "hero.png", "hero@2x.png", "empty.txt", "notes.md"]),
          wrong=["rm -- *.png(oL[1,2])", "print -rl -- *.png(OL[1,2])", "ls -Sr | head -n 2"],
          alt=["ls -Sr -- *.png | head -n 2", "ls -lSr -- *.png(oL[1,2])"])

    fs = sized([("vm-image.qcow2", 140000), ("dataset.parquet", 80000), ("slides.key", 30000), ("readme.txt", 200)],
               **{"big/older.iso": f(z=5000), "small/tiny.txt": f(z=5)})
    b.add("biggest-smallest", "move the largest file here into the folder called big", "mv -n -- *(.OL[1]) big/", fs,
          expect=moved(fs, ["vm-image.qcow2"], "big/"),
          wrong=["print -r -- *(.OL[1])", "mv -n -- *(.oL[1]) big/", "mv -n -- *(.) big/"],
          alt=["mv -- vm-image.qcow2 big/", "mv -- *(.OL[1]) big"])

    fs = sized([("fonts.woff2", 48000), ("bundle.js", 39000), ("styles.css", 7200), ("favicon.ico", 900)], folder="assets/",
               **{"assets/vendor/react.js": f(z=99000), "index.html": f(z=70000)})
    b.add("biggest-smallest", "What is the biggest file directly inside assets?", "ls -lhS -- assets/*(.OL[1])", fs,
          out=dict(yes=["fonts.woff2"], no=["bundle.js", "styles.css", "favicon.ico", "react.js", "index.html"]),
          wrong=["rm -- assets/*(.OL[1])", "ls -lhS -- assets/*(.oL[1])", "find assets -type f -size +90k"],
          alt=["print -r -- assets/*(.OL[1])", "ls -S -- assets/*(.) | head -n 1"])

    fs = sized([("cover-large.jpg", 30000), ("cover-medium.jpg", 12000), ("cover-small.jpg", 3000), ("cover-tiny.jpg", 400)],
               folder="thumbs/", **{"thumbs/.keep": f(z=0), "cover-micro.jpg": f(z=10)})
    b.add("biggest-smallest", "delete the smallest jpg in thumbs", "rm -- thumbs/*.jpg(oL[1])", fs,
          expect=without(fs, ["thumbs/cover-tiny.jpg"]),
          wrong=["print -r -- thumbs/*.jpg(oL[1])", "rm -- thumbs/*.jpg(OL[1])", "rm -- thumbs/*(DoL[1])", "rm -- *.jpg(oL[1])"],
          alt=["rm -- thumbs/cover-tiny.jpg", "rm -f -- thumbs/*.jpg(.oL[1])"])

    fs = sized([("core.4411", 77000), ("heap.hprof", 64000), ("trace.json", 33000), ("stdout.log", 21000),
                ("stderr.log", 9000), ("env.txt", 500), ("pid", 6)], folder="crash/")
    b.add("biggest-smallest", "top 4 largest files under crash with their sizes please", "ls -lhS -- crash/*(.OL[1,4])", fs,
          out=dict(yes=["core.4411", "heap.hprof", "trace.json", "stdout.log"], no=["stderr.log", "env.txt", "pid"]),
          wrong=["rm -- crash/*(.OL[1,4])", "ls -lhSr crash | head -n 5", "print -rl -- crash/*(.OL[1,4])x"],
          alt=["ls -lS crash | head -n 5", "du -k -- crash/*(.OL[1,4])"])

    fs = sized([("2023-archive.mbox", 95000), ("2024-archive.mbox", 83000), ("2025-archive.mbox", 41000), ("drafts.mbox", 1200)],
               **{"cold/2022-archive.mbox": f(z=5000), "filters.plist": f(z=99999)})
    b.add("biggest-smallest", "move the two largest mbox files to cold", "mv -n -- *.mbox(OL[1,2]) cold/", fs,
          expect=moved(fs, ["2023-archive.mbox", "2024-archive.mbox"], "cold/"),
          wrong=["ls -lhS -- *.mbox(OL[1,2])", "mv -n -- *(.OL[1,2]) cold/", "mv -n -- *.mbox(oL[1,2]) cold/"],
          alt=["mv -- *.mbox(.OL[1,2]) cold", "ls -S -- *.mbox | head -n 2 | xargs -I{} mv -- {} cold/"])

    fs = sized([("chapter 1.txt", 8100), ("chapter 2.txt", 15400), ("chapter 3.txt", 2600), ("epilogue.txt", 900), ("outline.txt", 4700)],
               **{"cover.psd": f(z=50000)})
    b.add("biggest-smallest", "list the text files from biggest to smallest", "ls -lS -- *.txt", fs,
          out=dict(yes=["chapter 2.txt", "chapter 1.txt", "outline.txt", "chapter 3.txt", "epilogue.txt"], no=["cover.psd"]),
          wrong=["rm -- *.txt(OL[1])", "ls -lSr -- *.txt", "ls -l -- *.txt", "ls -lS"],
          alt=["print -rl -- *.txt(OL)", "ls -S1 -- *.txt"],
          extra_check="[[ \"$(grep -oE 'chapter [123]\\.txt|epilogue\\.txt|outline\\.txt' \"$MEANT_STDOUT\" | tr '\\n' ',')\" == 'chapter 2.txt,chapter 1.txt,outline.txt,chapter 3.txt,epilogue.txt,' ]] || exit 20")

    fs = sized([("node.log", 64000), ("nginx.log", 31000), ("redis.log", 8000), ("cron.log", 0), ("mail.log", 0)],
               **{"empty/placeholder": f(z=0), "sizes.txt": f(z=40)})
    b.add("biggest-smallest", "which log is the largest one?", "ls -lhS -- *.log(OL[1])", fs,
          out=dict(yes=["node.log"], no=["nginx.log", "redis.log", "cron.log", "mail.log", "sizes.txt"]),
          wrong=["rm -- *.log(OL[1])", ": > node.log", "ls -lhS -- *.log(oL[1])"],
          alt=["print -r -- *.log(OL[1])", "ls -S -- *.log | head -n 1"])

    fs = sized([("pagefile.swp", 99000), ("build.cache", 70000), ("index.db", 30000), ("lock", 3)], folder="var/",
               **{"var/keep/state.json": f(z=120000), "pagefile.swp": f(z=5)})
    b.add("biggest-smallest", "var is eating my disk. remove the single largest file directly in it",
          "rm -- var/*(.OL[1])", fs, expect=without(fs, ["var/pagefile.swp"]),
          wrong=["ls -lhS -- var/*(.OL[1])", "rm -rf var", "rm -- var/*(.oL[1])", "rm -- *(.OL[1])"],
          alt=["rm -- var/pagefile.swp", "rm -f -- var/*(.OL[1])"])

    # ---- permissions ----
    perm = lambda mode: dict(regex=["(^|[^0-9])(10)?0?" + mode + "([^0-9]|$)"])
    fs = {"deploy.sh": f(m="750"), "deploy.yml": f(m="644"), "rollback.sh": f(m="700")}
    b.add("permissions", "what are the permissions on deploy.sh as a number", "stat -f '%Lp' deploy.sh", fs,
          out=perm("750"), wrong=["chmod 750 deploy.sh", "chmod 644 deploy.sh", "stat -f '%Lp' rollback.sh"],
          alt=["stat -f '%OLp %N' deploy.sh", "stat -f '%p' deploy.sh"])

    fs = {"publish.sh": f(m="644"), "publish.cfg": f(m="644"), "preview.sh": f(m="700")}
    ex = dict(fs, **{"publish.sh": f(m="750")})
    b.add("permissions", "set the permissions on publish.sh to 750", "chmod 750 publish.sh", fs, expect=ex,
          wrong=["stat -f '%Lp' publish.sh", "chmod 750 *", "chmod 705 publish.sh"],
          alt=["chmod u=rwx,g=rx,o= publish.sh", "chmod 0750 ./publish.sh"])

    fs = {"id_ed25519": f(m="600"), "id_ed25519.pub": f(m="644"), "known_hosts": f(m="640"), "config": f(m="664")}
    b.add("permissions", "Show the octal mode of every file here next to its name.", "stat -f '%Lp %N' -- *", fs,
          out=dict(regex=["600[[:space:]]+(\\./)?id_ed25519$|id_ed25519:?[[:space:]]+600", "644[[:space:]]+(\\./)?id_ed25519\\.pub|id_ed25519\\.pub:?[[:space:]]+644",
                          "640[[:space:]]+(\\./)?known_hosts|known_hosts:?[[:space:]]+640", "664[[:space:]]+(\\./)?config|config:?[[:space:]]+664"]),
          wrong=["chmod 600 -- *", "ls -l", "stat -f '%Lp' id_ed25519"],
          alt=["stat -f '%N %Lp' *", "for x in *; do print -r -- \"$(stat -f '%Lp' \"$x\") $x\"; done"])

    fs = {"id_rsa": f(m="644"), "id_rsa.pub": f(m="644"), "authorized_keys": f(m="664"), "notes/howto.txt": f(m="644")}
    ex = {"id_rsa": f(m="600"), "id_rsa.pub": f(m="600"), "authorized_keys": f(m="600"), "notes/howto.txt": f(m="644")}
    b.add("permissions", "Set the mode of every file here to 600. Leave the notes folder alone.", "chmod 600 -- *(.)", fs, expect=ex,
          wrong=["stat -f '%Lp %N' -- *", "chmod 600 -- *", "chmod 600 id_rsa"],
          alt=["chmod 600 id_rsa id_rsa.pub authorized_keys", "find . -maxdepth 1 -type f -exec chmod 600 {} +"],
          extra_check='[[ "$(stat -f %Lp notes)" == 755 ]] || exit 21')

    fs = {"secrets.env": f(m="600"), "secrets.env.example": f(m="644"), "app.env": f(m="664")}
    b.add("permissions", "who is allowed to read or write secrets.env?", "ls -l secrets.env", fs,
          out=dict(regex=["rw-------|(^|[^0-9])0?600([^0-9]|$)"]),
          wrong=["chmod 600 secrets.env", "chmod go-rw secrets.env; ls -l app.env", "ls -l app.env"],
          alt=["stat -f '%Sp %Su %Sg %N' secrets.env", "stat -f '%Lp' secrets.env"])

    fs = {"vault.env": f(m="664"), "vault.env.example": f(m="644"), "web.env": f(m="664")}
    ex = dict(fs, **{"vault.env": f(m="600")})
    b.add("permissions", "make it so only I am allowed to read or write vault.env", "chmod 600 vault.env", fs, expect=ex,
          wrong=["ls -l vault.env", "chmod 600 *.env", "chmod 644 vault.env", "chmod 400 vault.env"],
          alt=["chmod u=rw,go= vault.env", "chmod go-rwx vault.env"])

    fs = {"bin/sync": f(m="755"), "bin/prune": f(m="644"), "bin/report": f(m="744"), "bin/lib.inc": f(m="644"), "run.sh": f(m="755")}
    b.add("permissions", "which files inside bin have the executable bit set? names only", "print -rl -- bin/*(.x)", fs,
          out=dict(yes=["sync", "report"], no=["prune", "lib.inc", "run.sh"]),
          wrong=["chmod +x bin/*", "print -rl -- bin/*", "print -rl -- bin/*(.^x)"],
          alt=["find bin -type f -perm +111", "ls -l -- bin/*(.x)"])

    fs = {"tools/lint": f(m="644"), "tools/fmt": f(m="644"), "tools/bench": f(m="755"), "lint.cfg": f(m="644")}
    ex = {"tools/lint": f(m="755"), "tools/fmt": f(m="755"), "tools/bench": f(m="755"), "lint.cfg": f(m="644")}
    b.add("permissions", "make the files in tools executable", "chmod +x tools/*", fs, expect=ex,
          wrong=["print -rl -- tools/*(.x)", "chmod -R +x .", "chmod +x tools/lint"],
          alt=["chmod a+x -- tools/*(.)", "chmod 755 tools/lint tools/fmt tools/bench"])

    fs = {"backup.sh": f(m="644"), "backup.conf": f(m="644"), "restore.sh": f(m="755")}
    b.add("permissions", "is backup.sh executable?", "ls -l backup.sh", fs,
          out=dict(regex=["rw-r--r--|(^|[^0-9])0?644([^0-9]|$)|^[Nn]o|not executable"]),
          wrong=["chmod +x backup.sh", "chmod +x backup.sh && ls -l backup.sh", "ls -l restore.sh"],
          alt=["stat -f '%Sp' backup.sh", "[[ -x backup.sh ]] && echo yes || echo no", "test -x backup.sh && echo executable || echo 'not executable'"])

    fs = {"nightly.sh": f(m="644"), "nightly.conf": f(m="644"), "weekly.sh": f(m="644")}
    ex = dict(fs, **{"nightly.sh": f(m="755")})
    b.add("permissions", "nightly.sh needs to be executable", "chmod +x nightly.sh", fs, expect=ex,
          wrong=["ls -l nightly.sh", "chmod +x *.sh", "chmod +x *"],
          alt=["chmod 755 nightly.sh", "chmod a+x ./nightly.sh"])
