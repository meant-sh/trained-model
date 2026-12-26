"""Theme 7 cases: take a piece of a field (mail domain, word after a keyword), group and count by it,
and edit key = value files loosely (one section only, spaces around = or not).

Run: python3 gen.py [--try]
"""
import re
from casekit import add, finish, put, snap, q, qn, ere


def addresses(book):
    """Interleave a {domain: [local parts]} book into one fixed list of addresses."""
    cols = [[f"{u}@{d}" for u in us] for d, us in book.items()]
    out, i = [], 0
    while any(cols):
        col = cols[i % len(cols)]
        if col:
            out.append(col.pop(0))
        i += 1
    return out


def counts(items):
    c = {}
    for x in items:
        c[x] = c.get(x, 0) + 1
    return c


def pairs_check(c):
    """Check lines: every value has its count on its own line, and there are no other lines."""
    return "".join(f"pair {n} {q(ere(k))} || exit 1\n" for k, n in c.items()) + f"nlines {len(c)} || exit 1\n"


def first_check(c):
    """Check line for 'biggest first': the first line names the top value, when there is a single top value."""
    best = sorted(c.values(), reverse=True)
    if len(best) > 1 and best[0] == best[1]:
        return ""
    return f"first {q(top_of(c))} || exit 1\n"


def top_of(c):
    best = sorted(c.items(), key=lambda kv: -kv[1])
    assert len(best) == 1 or best[0][1] > best[1][1], c
    return best[0][0]


# ---------------------------------------------------------------- mail domains

B1 = {"gmail.com": ["ana.ruiz", "li.wei", "tomk", "priya_s"], "acme.io": ["ops", "j.doe", "sam"],
      "proton.me": ["quietfox", "m.osei"], "uni-koeln.de": ["hanna.b"]}
B2 = {"outlook.com": ["bjorn", "cc.tan", "dee"], "fastmail.fm": ["rob", "ines"], "brightside.org": ["info", "press", "jobs", "hr", "ceo"],
      "yahoo.co.uk": ["nigel44"]}
B3 = {"northwind.example": ["sales", "billing", "sue.k", "omar", "tech", "pat"], "icloud.com": ["mayaa", "jon_p", "kiri"],
      "hey.com": ["zed"], "gmail.com": ["oldtimer", "c.vega"]}
B4 = {"school.edu": ["t.adams", "r.baker", "s.chen", "d.diaz", "e.evans"], "parents.net": ["kim", "lee"],
      "district.k12.us": ["office", "nurse", "bus"], "aol.com": ["grandpa.joe"]}
B5 = {"mailinator.com": ["test1", "test2", "qa.bot"], "gmail.com": ["mailinator.fan", "real.person", "anne"],
      "corp.example": ["cto", "intern"], "mail.com": ["zoe"]}
B6 = {"studio-nord.se": ["alva", "nils", "ebba", "love"], "gmail.com": ["klient1", "foto.sara"], "telia.com": ["bengt"],
      "me.com": ["designfriend", "ux.ola", "ida"]}
B7 = {"example.org": ["a.b", "c.d", "e.f", "g.h", "i.j", "k.l", "m.n"], "example.com": ["one", "two", "three"],
      "example.net": ["solo"], "sub.example.org": ["deep", "deeper"]}
B8 = {"riverbank.coop": ["teller", "loans", "audit"], "gmx.de": ["uwe", "jutta", "kai", "lena", "olaf"], "posteo.de": ["anon"],
      "web.de": ["hans", "greta"]}


def dom(mode, request, fname, book, extra_files=None, domain=None, outfile=None):
    addrs = addresses(book)
    doms = [a.split("@")[1] for a in addrs]
    c = counts(doms)
    setup = put(fname, "\n".join(addrs))
    for n, t in (extra_files or {}).items():
        setup += put(n, t)
    f = qn(fname)
    kind = "reports"
    if mode == "uniq":
        ref = f"cut -d@ -f2 {f} | sort -u"
        check = "setis " + " ".join(q(d) for d in c) + " || exit 1\nsame || exit 1"
        wrong = f"sort -u {f}"
        alt = f"awk -F@ '{{print $2}}' {f} | sort | uniq"
    elif mode in ("count", "count_any"):
        tail = " | sort -rn" if mode == "count" else ""
        ref = f"cut -d@ -f2 {f} | sort | uniq -c{tail}"
        check = pairs_check(c) + (first_check(c) if mode == "count" else "") + "same || exit 1"
        wrong = f"cut -d@ -f1 {f} | sort | uniq -c | sort -rn"
        alt = f"awk -F@ '{{c[$2]++}} END{{for(d in c) print c[d], d}}' {f} | sort -rn"
    elif mode == "top":
        ref = f"cut -d@ -f2 {f} | sort | uniq -c | sort -rn | head -1"
        check = f"topis {c[top_of(c)]} {q(ere(top_of(c)))} || exit 1\nsame || exit 1"
        wrong = f"sort {f} | uniq -c | sort -rn | head -1"
        alt = f"awk -F@ '{{c[$2]++}} END{{for(d in c) print c[d], d}}' {f} | sort -rn | head -n 1"
    elif mode == "n":
        ref = f"cut -d@ -f2 {f} | sort -u | wc -l"
        check = f"num {len(c)} || exit 1\nsame || exit 1"
        wrong = f"wc -l < {f}"
        alt = f"awk -F@ '!seen[$2]++' {f} | wc -l"
    elif mode == "naddr":
        ref = f"wc -l < {f}"
        check = f"num {len(addrs)} || exit 1\nsame || exit 1"
        wrong = f"cut -d@ -f2 {f} | sort -u | wc -l"
        alt = f"grep -c @ {f}"
    elif mode == "local":
        ref = f"cut -d@ -f1 {f}"
        check = "seqis " + " ".join(q(a.split('@')[0]) for a in addrs) + " || exit 1\nsame || exit 1"
        wrong = f"cut -d@ -f2 {f}"
        alt = f"sed 's/@.*//' {f}"
    elif mode in ("at", "at_count", "remove_at", "save_at"):
        pat = "@" + domain.replace(".", "\\.") + "$"
        hit = [a for a in addrs if a.endswith("@" + domain)]
        rest = [a for a in addrs if not a.endswith("@" + domain)]
        loose = domain.split(".")[0]
        assert any(loose in a for a in rest), "need a near miss for " + domain
        if mode == "at":
            ref = f"grep '{pat}' {f}"
            check = "setis " + " ".join(q(a) for a in hit) + " || exit 1\nsame || exit 1"
            wrong = f"grep {loose} {f}"
            alt = f"awk -F@ '$2==\"{domain}\"' {f}"
        elif mode == "at_count":
            ref = f"grep -c '{pat}' {f}"
            check = f"num {len(hit)} || exit 1\nsame || exit 1"
            wrong = f"grep -c {loose} {f}"
            alt = f"awk -F@ '$2==\"{domain}\"' {f} | wc -l"
        elif mode == "remove_at":
            kind = "changes"
            setup = setup.replace("T_EOF\n", "T_EOF\n", 1)
            ref = f"sed -i '' '/{pat}/d' {f}"
            check = (f"[[ \"$(<{f})\" == {q(chr(10).join(rest))} ]] || exit 1\nsame || exit 1")
            wrong = f"sed -i '' '/{loose}/d' {f}"
            alt = f"grep -v '{pat}' {f} > {f}.tmp && mv {f}.tmp {f}"
        else:
            kind = "changes"
            o = qn(outfile)
            ref = f"grep '{pat}' {f} > {o}"
            check = (f"[[ \"$(<{o})\" == {q(chr(10).join(hit))} ]] || exit 1\nsame || exit 1")
            wrong = f"grep {loose} {f} > {o}"
            alt = f"awk -F@ '$2==\"{domain}\"' {f} > {o}"
    elif mode == "ci":
        ref = f"cut -d@ -f2 {f} | tr A-Z a-z | sort | uniq -c | sort -rn"
        lc = counts([d.lower() for d in doms])
        assert len(lc) < len(c)
        check = pairs_check(lc) + first_check(lc) + "same || exit 1"
        wrong = f"cut -d@ -f2 {f} | sort | uniq -c | sort -rn"
        alt = f"awk -F@ '{{c[tolower($2)]++}} END{{for(d in c) print c[d], d}}' {f} | sort -rn"
    setup += snap(fname) if mode == "remove_at" else snap()
    add("mail domain: " + {"uniq": "list domains once", "count": "count per domain", "count_any": "count per domain",
                           "top": "busiest domain", "n": "number of domains", "naddr": "twin: count addresses",
                           "local": "twin: part before @", "at": "twin: addresses at one domain",
                           "at_count": "twin: addresses at one domain", "remove_at": "twin: addresses at one domain",
                           "save_at": "twin: addresses at one domain", "ci": "count per domain"}[mode],
        request, setup, ref, check, kind, wrong, alt)


dom("uniq", "which mail domains show up in subscribers.txt? each one once please", "subscribers.txt", B1,
    {"subscribers-old.txt": "ana.ruiz@gmail.com\nold@hotmail.com"})
dom("uniq", "contacts.lst has one email address per line. Print just the part after the @ sign, without repeats.", "contacts.lst", B2)
dom("uniq", "list of distinct domains in invitees.txt (the bit after the @)", "invitees.txt", B6, {"invitees-declined.txt": "bengt@telia.com"})
dom("uniq", "I need to know which email providers our members use. members.txt is one address per line, so give me every domain in it one time.",
    "members.txt", B8)
dom("uniq", "unique domains from 'mailing list.txt'", "mailing list.txt", B4, {"mailing list (2024).txt": "kim@parents.net"})

dom("count", "how many addresses per domain in subscribers.txt, biggest first", "subscribers.txt", B3, {"unsubscribed.txt": "zed@hey.com"})
dom("count", "Count the email addresses in signups.txt by domain and sort so the most common domain is on top.", "signups.txt", B2,
    {"signups.bak": "bjorn@outlook.com"})
dom("count", "for rsvp.txt (one email each line) tally up the part after the @, most frequent at the top", "rsvp.txt", B4)
dom("count", "group the addresses in leads.txt by their domain and tell me the count for each one, highest count first", "leads.txt", B8,
    {"leads-2025.txt": "uwe@gmx.de\njutta@gmx.de"})
dom("count_any", "how many people from each domain are in attendees.txt", "attendees.txt", B7, {"attendees.csv": "name,email\nA B,a.b@example.org"})
dom("count_any", "Give me a count of addresses for every domain found in 'beta testers.txt'.", "beta testers.txt", B1)
dom("count_any", "bounces.txt: number of addresses per domain pls", "bounces.txt", B5, {"bounces-last-week.txt": "zoe@mail.com"})

dom("top", "which domain has the most addresses in members.txt? only show that one", "members.txt", B3)
dom("top", "What is the single most common email domain in donors.txt?", "donors.txt", B4, {"donors-2023.txt": "kim@parents.net"})
dom("top", "top domain in optin.txt, just the one line", "optin.txt", B7)

dom("n", "how many different domains are there in subscribers.txt", "subscribers.txt", B8)
dom("n", "Number of distinct mail domains in recipients.txt? I only want the number.", "recipients.txt", B2, {"recipients.old": "x@y.z"})
dom("n", "count the unique domains (after the @) in guests.txt", "guests.txt", B7)

dom("naddr", "how many addresses are there in subscribers.txt", "subscribers.txt", B6, {"subscribers.csv": "email\nalva@studio-nord.se"})
dom("naddr", "Number of email addresses in recipients.txt? I only want the number.", "recipients.txt", B3)

dom("local", "print only the part before the @ for every address in logins.txt, same order as the file", "logins.txt", B1)
dom("local", "accounts.txt is one email per line. I want the usernames, meaning everything in front of the @ sign, in file order.", "accounts.txt", B8)
dom("local", "strip the domain off each address in handles.txt and show whats left (keep the order)", "handles.txt", B4, {"handles.md": "# handles"})

dom("at", "show the addresses in bounces.txt that are at mailinator.com", "bounces.txt", B5, domain="mailinator.com")
dom("at", "Which lines of attendees.txt are example.org addresses? Not sub.example.org or the other example domains, exactly example.org.",
    "attendees.txt", {**B7, "example.org.uk": ["brit"]}, domain="example.org")
dom("at_count", "how many of the addresses in signups.txt are gmail.com ones", "signups.txt", {**B6, "googlemail.com": ["gmail.hater"]}, domain="gmail.com")
dom("at_count", "Count the me.com addresses in clients.txt.", "clients.txt", {**B6, "some.com": ["me.com.fan"], "acme.com": ["tim"]}, domain="me.com")
dom("remove_at", "delete every mailinator.com address from signups.txt, they are throwaway accounts", "signups.txt", B5,
    {"signups.txt.orig": "test1@mailinator.com\nanne@gmail.com"}, domain="mailinator.com")
dom("remove_at", "Take the example.org people out of invite-list.txt. Leave sub.example.org and everyone else where they are.", "invite-list.txt", B7,
    {"invite-list-sent.txt": "a.b@example.org"}, domain="example.org")
dom("save_at", "put the gmail.com addresses from members.txt into a new file gmail.txt", "members.txt", {**B5, "notgmail.com": ["gmail.com.spoof"]},
    {"hotmail.txt": "keep@hotmail.com"}, domain="gmail.com", outfile="gmail.txt")

dom("ci", "count addresses per domain in export.txt, most common first. some domains are typed with capitals (Gmail.com, GMAIL.COM) and those should count together as lowercase",
    "export.txt", {"gmail.com": ["a1", "b2"], "Gmail.com": ["c3", "d4"], "GMAIL.COM": ["e5"], "Acme.io": ["ops"], "acme.io": ["dev", "qa"], "proton.me": ["solo"]})
dom("ci", "Tally the domains in raw-emails.txt, biggest count first, ignoring upper/lower case differences in the domain (show them lowercased).",
    "raw-emails.txt", {"Outlook.com": ["p", "q", "r"], "outlook.com": ["s"], "hey.com": ["t", "u"], "HEY.com": ["v"], "OUTLOOK.COM": ["w"], "web.de": ["x"]})


def csv_dom(mode, request, fname, header, rows, col, extra_files=None, domain=None):
    """Mail domain taken from one column of a CSV whose header line the model can see."""
    idx = header.index(col) + 1
    setup = put(fname, "\n".join([",".join(header)] + [",".join(r) for r in rows]))
    for n, t in (extra_files or {}).items():
        setup += put(n, t)
    setup += snap()
    f = qn(fname)
    doms = [r[idx - 1].split("@")[1] for r in rows]
    c = counts(doms)
    other = 1 if idx != 1 else 2
    if mode == "count":
        ref = f"tail -n +2 {f} | cut -d, -f{idx} | cut -d@ -f2 | sort | uniq -c | sort -rn"
        check = pairs_check(c) + first_check(c) + "same || exit 1"
        wrong = f"cut -d, -f{idx} {f} | sort | uniq -c | sort -rn"
        alt = f"awk -F, 'NR>1{{split(${idx},a,\"@\"); c[a[2]]++}} END{{for(d in c) print c[d], d}}' {f} | sort -rn"
    elif mode == "uniq":
        ref = f"tail -n +2 {f} | cut -d, -f{idx} | cut -d@ -f2 | sort -u"
        check = "setis " + " ".join(q(d) for d in c) + " || exit 1\nsame || exit 1"
        wrong = f"cut -d, -f{other} {f} | sort -u"
        alt = f"awk -F, 'NR>1{{split(${idx},a,\"@\"); print a[2]}}' {f} | sort | uniq"
    else:
        pat = "@" + domain.replace(".", "\\.") + "$"
        hit = [",".join(r) for r in rows if r[idx - 1].endswith("@" + domain)]
        ref = f"awk -F, '${idx} ~ /{pat}/' {f}"
        check = "setis " + " ".join(q(a) for a in hit) + " || exit 1\nsame || exit 1"
        wrong = f"grep {domain.split('.')[0]} {f}"
        alt = f"awk -F, '{{n=split(${idx},a,\"@\")}} n==2 && a[2]==\"{domain}\"' {f}"
    add("mail domain: from a CSV column", request, setup, ref, check, "reports", wrong, alt)


U1 = [["101", "Ana Ruiz", "ana@gmail.com", "pro"], ["102", "Bo Lind", "bo@acme.io", "free"], ["103", "Cy Park", "cy@gmail.com", "free"],
      ["104", "Di Wu", "di@acme.io", "pro"], ["105", "Ed Gmail", "ed@proton.me", "pro"], ["106", "Flo Acme", "flo@gmail.com", "team"],
      ["107", "Gus Hart", "gus@acme.io", "team"], ["108", "Hal Ito", "hal@acme.io", "free"]]
U2 = [["lena@web.de", "2026-01-03", "DE"], ["omar@gmx.de", "2026-01-04", "DE"], ["pia@web.de", "2026-01-09", "AT"],
      ["quin@icloud.com", "2026-02-11", "US"], ["rosa@web.de", "2026-02-12", "CH"], ["sven@gmx.de", "2026-03-01", "DE"],
      ["web.de.fan@icloud.com", "2026-03-02", "US"]]
U3 = [["Ticket 9", "open", "kim@parents.net", "bus late"], ["Ticket 12", "closed", "office@district.k12.us", "form"],
      ["Ticket 15", "open", "lee@parents.net", "lunch"], ["Ticket 21", "open", "nurse@district.k12.us", "allergy"],
      ["Ticket 22", "closed", "bus@district.k12.us", "route 4"], ["Ticket 30", "open", "t.adams@school.edu", "grades"]]
csv_dom("count", "users.csv has an email column. how many users per email domain, largest group first?", "users.csv",
        ["id", "name", "email", "plan"], U1, "email", {"users-export.csv": "id,name,email,plan\n1,X,x@old.example,free"})
csv_dom("count", "In signups.csv, count the rows for each domain of the email field and sort from most to fewest.", "signups.csv",
        ["email", "signed_up", "country"], U2, "email")
csv_dom("count", "tickets.csv -> group by the domain of requester_email, with counts, top one first", "tickets.csv",
        ["ticket", "state", "requester_email", "subject"], U3, "requester_email")
csv_dom("uniq", "what are the different email domains in the email column of users.csv", "users.csv", ["id", "name", "email", "plan"],
        U1[:6] + [["109", "Ian", "ian@hey.com", "pro"]], "email")
csv_dom("rows", "show the rows of signups.csv where the email is a web.de address", "signups.csv", ["email", "signed_up", "country"], U2,
        "email", domain="web.de")


# ---------------------------------------------------------------- word after a keyword

def kw(sub, request, fname, text, kind_, key, mode, only=None, extra_files=None, wrong_field=4):
    """A token that follows a keyword in a log line.

    kind_ '=' means key=value tokens, ' ' means the next word after the keyword.
    only limits the lines to those containing that text first.
    """
    lines = text.strip("\n").split("\n")
    used = [l for l in lines if only is None or only in l]
    vals = []
    for l in used:
        vals += re.findall(r"\b" + re.escape(key) + re.escape(kind_) + r"([^ ]+)", l)
    c = counts(vals)
    setup = put(fname, text.strip("\n"))
    for n, t in (extra_files or {}).items():
        setup += put(n, t)
    setup += snap()
    f = qn(fname)
    pre = f"grep {qn(only)} {f} | " if only else ""
    src = "" if only else f" {f}"
    base = f"{pre}grep -oE '\\b{key}{kind_}[^ ]+'{src} | cut -d{q(kind_) if kind_ == ' ' else kind_} -f2"
    if kind_ == "=":
        altbase = f"{pre}awk '{{for(i=1;i<=NF;i++) if($i ~ /^{key}=/) print substr($i,{len(key) + 2})}}'{src}"
    else:
        altbase = f"{pre}awk '{{for(i=1;i<NF;i++) if($i==\"{key}\") print $(i+1)}}'{src}"
    wrongbase = f"{pre}awk '{{print ${wrong_field}}}'{src}"
    if only:
        # The likely mistake here is to forget the condition and count every line.
        wrongbase = f"grep -oE '\\b{key}{kind_}[^ ]+' {f} | cut -d{q(kind_) if kind_ == ' ' else kind_} -f2"
    if mode == "list":
        tail, check = "", f"[[ \"$(norm | LC_ALL=C sort)\" == \"$(print -rl -- {' '.join(q(v) for v in vals)} | LC_ALL=C sort)\" ]] || exit 1\n"
    elif mode == "uniq":
        tail, check = " | sort -u", "setis " + " ".join(q(v) for v in c) + " || exit 1\n"
    elif mode == "count":
        tail, check = " | sort | uniq -c | sort -rn", pairs_check(c) + first_check(c)
    elif mode == "top":
        tail, check = " | sort | uniq -c | sort -rn | head -1", f"topis {c[top_of(c)]} {q(ere(top_of(c)))} || exit 1\n"
    elif mode == "n":
        tail, check = " | sort -u | wc -l", f"num {len(c)} || exit 1\n"
    assert len(c) >= 2 and len(vals) > len(c), (request, c)
    add(sub, request, setup, base + tail, check + "same || exit 1", "reports", wrongbase + tail, altbase + tail)


def grepc(request, fname, text, word, extra_files=None):
    """Twin of the per-token counts: how many lines mention a word at all."""
    lines = text.strip("\n").split("\n")
    n = sum(1 for l in lines if word in l)
    setup = put(fname, text.strip("\n"))
    for name, t in (extra_files or {}).items():
        setup += put(name, t)
    setup += snap()
    f = qn(fname)
    add("keyword: twin, count matching lines", request, setup, f"grep -c {qn(word)} {f}", f"num {n} || exit 1\nsame || exit 1", "reports",
        f"wc -l < {f}", f"grep {qn(word)} {f} | wc -l")


SUDO = """
Jan 05 09:14:02 web1 sudo: pam_unix(sudo:session): session opened user=root by=dana
Jan 05 09:14:40 web1 audit: cmd=/usr/bin/systemctl user=dana tty=pts/0 result=ok
Jan 05 09:20:11 web1 audit: user=miguel cmd=/bin/ls tty=pts/3 result=ok
Jan 05 10:02:55 web1 kernel: eth0 link up
Jan 05 10:05:31 web1 audit: tty=pts/3 target_user=postgres user=miguel cmd=/usr/bin/psql result=denied
Jan 05 11:47:09 web1 audit: cmd=/bin/cat user=dana tty=pts/0 result=ok
Jan 05 12:00:00 web1 cron: job=rotate user=root result=ok
Jan 05 12:31:18 web1 audit: user=dana cmd=/usr/bin/vim tty=pts/0 result=denied
Jan 05 13:02:44 web1 audit: cmd=/bin/rm target_user=root user=yuki tty=pts/5 result=denied
"""
APP = """
2026-02-11T08:00:01Z level=info msg=started service=billing
2026-02-11T08:00:07Z level=warn service=billing msg=slow_query ms=912
2026-02-11T08:01:13Z service=search level=error msg=timeout ms=5000
2026-02-11T08:01:14Z level=error service=search msg=timeout ms=5000 retry=1
2026-02-11T08:02:40Z level=info service=auth msg=login uid=4411
2026-02-11T08:02:59Z uid=4411 service=auth level=warn msg=bad_token
2026-02-11T08:03:20Z level=info msg=heartbeat
2026-02-11T08:04:02Z level=error loglevel=3 service=billing msg=card_declined
2026-02-11T08:05:45Z service=search level=info msg=reindex ms=20114
"""
XFER = """
09:00:01 put file=q1-report.pdf bytes=48211 peer=10.4.0.12 ok
09:00:09 get peer=10.4.0.31 file=logo.png bytes=9120 ok
09:02:44 peer=10.4.0.12 put file=q2-report.pdf bytes=51877 ok
09:03:00 idle
09:05:13 get file=logo.png peer=10.4.0.77 bytes=9120 ok
09:05:15 get file=logo.png bytes=0 peer=10.4.0.77 err=reset
09:09:30 put bytes=1204 file=notes.txt peer=10.4.0.12 ok
09:11:02 peer=10.4.0.31 get file=q1-report.pdf bytes=48211 ok
"""
SHOP = """
[12/Mar 14:01] order=7001 sku=TEE-BLK-M qty=2 coupon=SPRING10 country=DE
[12/Mar 14:03] order=7002 country=FR sku=MUG-WHT qty=1
[12/Mar 14:09] sku=TEE-BLK-M order=7003 qty=1 country=DE coupon=SPRING10
[12/Mar 14:15] refund order=7001 reason=size
[12/Mar 14:22] order=7004 sku=CAP-RED qty=3 coupon=VIP country=US
[12/Mar 14:40] order=7005 qty=1 sku=MUG-WHT country=DE
[12/Mar 15:02] order=7006 sku=TEE-BLK-M country=NL qty=4 coupon=SPRING10
[12/Mar 15:30] country=DE order=7007 sku=CAP-RED qty=1
"""
SSH = """
Mar  3 06:12:01 gate sshd[811]: Accepted publickey for deploy from 10.0.0.5 port 50122 ssh2
Mar  3 06:14:44 gate sshd[820]: Failed password for root from 203.0.113.7 port 2201 ssh2
Mar  3 06:14:49 gate sshd[820]: Failed password for root from 203.0.113.7 port 2203 ssh2
Mar  3 06:15:02 gate sshd[822]: Invalid user admin from 198.51.100.24 port 61000
Mar  3 06:15:30 gate sshd[811]: Disconnected from 10.0.0.5 port 50122
Mar  3 06:40:07 gate sshd[850]: Failed password for root from 198.51.100.24 port 61002 ssh2
Mar  3 07:01:10 gate sshd[901]: Accepted password for maria from 10.0.0.9 port 40022 ssh2
Mar  3 07:20:00 gate systemd[1]: Started daily cleanup.
Mar  3 07:44:19 gate sshd[930]: Failed password for maria from 203.0.113.7 port 2290 ssh2
Mar  3 08:02:51 gate sshd[944]: Connection closed by 198.51.100.24 port 61044
Mar  3 08:30:12 gate sshd[950]: Accepted publickey for deploy from 10.0.0.5 port 50200 ssh2
"""
DEPLOY = """
2026-04-01 09:00 release 4.2.0 of service billing to staging by maria
2026-04-01 09:40 release 4.2.0 of service billing to prod by maria
2026-04-01 11:15 rollback of service search on prod by otto
2026-04-02 08:05 config change for service auth pushed to prod by maria
2026-04-02 10:30 release 1.9.3 of service search to staging by lin
2026-04-02 10:31 note: staging is slow today
2026-04-03 14:00 release 1.9.3 of service search to prod by lin
2026-04-03 16:45 hotfix applied by otto to service billing on prod
2026-04-04 09:12 release 2.0.0 of service auth to staging by maria
"""
BUILD = """
[10:00:01] compiling module parser (12 files)
[10:00:04] warning in module parser at line 88: unused variable
[10:00:09] compiling module lexer (4 files)
[10:00:10] linking
[10:00:15] error in module codegen at line 301: type mismatch
[10:00:15] error in module codegen at line 340: type mismatch
[10:00:16] warning: deprecated flag in module lexer at line 12
[10:00:20] error while testing module parser at line 9: assertion failed
[10:00:21] 3 errors, 2 warnings
"""
MAIL = """
Feb 02 07:00:11 mx1 queue: delivered to carol@riverbank.coop via relay3 in 0.4s
Feb 02 07:00:15 mx1 queue: delivered to uwe@gmx.de via relay1 in 1.1s
Feb 02 07:01:40 mx1 queue: deferred, will retry via relay1 for kai@gmx.de
Feb 02 07:03:02 mx1 smtpd: connect from unknown
Feb 02 07:03:30 mx1 queue: delivered to audit@riverbank.coop via relay3 in 0.3s
Feb 02 07:05:09 mx1 queue: bounced (mailbox full), tried via relay2 for hans@web.de
Feb 02 07:06:50 mx1 queue: delivered to lena@gmx.de via relay1 in 0.9s
Feb 02 07:07:07 mx1 queue: delivered to greta@web.de via relay3 in 0.5s
"""
CRON = """
00:00:01 start job backup-db on host alpha
00:04:12 job backup-db finished with status ok
00:05:00 start job rotate-logs on host beta
00:05:02 job rotate-logs finished with status ok
01:00:01 start job backup-db on host alpha
01:09:44 job backup-db finished with status failed
01:10:00 scheduler heartbeat
02:00:00 start job sync-photos on host gamma
02:31:17 job sync-photos finished with status timeout
03:00:01 start job backup-db on host beta
03:03:58 job backup-db finished with status ok
"""
DNS = """
14:00:00.120 query A for cdn.shop.example from client 192.168.1.20
14:00:00.410 query AAAA for cdn.shop.example from client 192.168.1.20
14:00:01.002 client 192.168.1.31 query A for api.shop.example
14:00:01.700 cache flushed
14:00:02.115 query A for tracker.ads.example from client 192.168.1.44 blocked
14:00:02.300 client 192.168.1.20 query MX for shop.example
14:00:03.050 query A for tracker.ads.example from client 192.168.1.31 blocked
14:00:03.900 query A for api.shop.example from client 192.168.1.44
"""

K, W = "keyword: value after key=", "keyword: next word after a keyword"
KC, WC = "keyword: count per key= value", "keyword: count per next word"

kw(K, "print the value of user= from every line of audit.log that has one", "audit.log", SUDO, "=", "user", "list", wrong_field=6)
kw(K, "which users appear in audit.log? the name is whatever follows user= and I only want each name once (target_user= is a different thing)",
   "audit.log", SUDO, "=", "user", "uniq", wrong_field=6, extra_files={"audit.log.1": "Jan 04 audit: user=ghost cmd=/bin/sh"})
kw(KC, "sudo-audit.log lines carry a user=NAME part somewhere. How many lines does each user have? Most active first.", "sudo-audit.log", SUDO,
   "=", "user", "count", wrong_field=6)
kw(KC, "in audit.log count the result= values, biggest first", "audit.log", SUDO.replace("web1", "db2"), "=", "result", "count", wrong_field=8)
kw(K, "which services write to app.log? take it from the service=... field, no duplicates", "app.log", APP, "=", "service", "uniq", wrong_field=3)
kw(KC, "Count the log lines in svc.log per level (the level=... part; it is not always in the same position), highest count first.", "svc.log",
   APP, "=", "level", "count", wrong_field=2, extra_files={"svc.log.old": "2026-02-10T00:00:00Z level=fatal msg=x"})
kw(K, "how many distinct services are logging in events.log (service= field)", "events.log", APP, "=", "service", "n", wrong_field=3)
kw(KC, "for the error lines of app.log only, which service has how many? sort by count, most first", "app.log", APP, "=", "service", "count",
   only="level=error", wrong_field=3)
kw(KC, "transfer.log: number of lines per peer= address, busiest peer on top", "transfer.log", XFER, "=", "peer", "count", wrong_field=4)
kw(K, "what files were transferred according to transfer.log? list each file= name once", "transfer.log", XFER.replace("10.4.0", "172.16.9"),
   "=", "file", "uniq", wrong_field=3, extra_files={"transfer.log.bak": "08:00:00 put file=secret.key bytes=1 peer=1.1.1.1 ok"})
kw(K, "Which peer shows up most often in xfer.log? Peers are written as peer=ADDRESS. Just the top one.", "xfer.log", XFER, "=", "peer", "top",
   wrong_field=4)
kw(KC, "orders.log has sku=... on each order line. count orders per sku, best seller first", "orders.log", SHOP, "=", "sku", "count", wrong_field=4)
kw(K, "what coupon codes were used in orders.log (coupon=CODE), each code once", "orders.log", SHOP.replace("SPRING10", "MARCH15"), "=",
   "coupon", "uniq", wrong_field=6)
kw(KC, "Break the lines in shop.log down by country= and give the count for each country, sorted from the most orders down.", "shop.log", SHOP,
   "=", "country", "count", wrong_field=6, extra_files={"shop.log.1": "[11/Mar 10:00] order=6999 sku=X qty=1 country=JP"})
kw(K, "top selling sku in sales.log? sku= is on every order line, show only the winner", "sales.log", SHOP.replace("TEE-BLK-M", "HOODIE-GRY-L"),
   "=", "sku", "top", wrong_field=4)
kw(K, "number of different countries in orders.log, going by the country= field", "orders.log", SHOP.replace("=NL", "=SE"), "=", "country", "n",
   wrong_field=6)

kw(W, "In auth.log the address someone connects from comes right after the word 'from'. Print those addresses, one per line, each once.",
   "auth.log", SSH, " ", "from", "uniq", wrong_field=11)
kw(WC, "count connections per source in auth.log, the source is the word after 'from', most frequent first", "auth.log",
   SSH.replace("203.0.113.7", "192.0.2.66"), " ", "from", "count", wrong_field=11, extra_files={"auth.log.0": "Mar  2 sshd[1]: Accepted from 8.8.8.8"})
kw(WC, "which IPs had failed logins in secure.log and how many each? the IP follows 'from'. sort by count descending", "secure.log", SSH, " ",
   "from", "count", only="Failed", wrong_field=11)
kw(W, "who logged in or tried to, per ssh.log? the account name is the word after 'for'. list them without repeats", "ssh.log", SSH, " ", "for",
   "uniq", wrong_field=9)
kw(W, "the IP that appears most after 'from' in auth.log, just that one", "auth.log", SSH.replace("10.0.0.5", "10.20.30.40") + "Mar  3 09:00:00 gate sshd[960]: Disconnected from 10.20.30.40 port 50200\n", " ", "from", "top",
   wrong_field=11)
kw(WC, "deploys.log: how many entries per person? the person is named after the word 'by'. busiest first", "deploys.log", DEPLOY, " ", "by",
   "count", wrong_field=10)
kw(W, "Which services are mentioned in deploys.log? The name always follows the word 'service'. One line per service.", "deploys.log", DEPLOY,
   " ", "service", "uniq", wrong_field=7, extra_files={"deploys-2025.log": "2025-12-30 10:00 release 0.1 of service legacy to prod by sam"})
kw(WC, "for release.log give me a count per service (word after 'service'), sorted so the most touched service comes first", "release.log",
   DEPLOY.replace("otto", "pavel"), " ", "service", "count", wrong_field=7)
kw(WC, "in the prod lines of deploys.log, count how many each person did (name comes after 'by'), highest first", "deploys.log",
   DEPLOY.replace("maria", "chidi"), " ", "by", "count", only="prod", wrong_field=10)
kw(WC, "build.log mentions modules as 'module NAME'. count the mentions for each module, most mentioned on top", "build.log", BUILD, " ",
   "module", "count", wrong_field=4)
kw(W, "what modules does build.log talk about? take the word after 'module', dedupe", "build.log", BUILD.replace("codegen", "optimizer"), " ",
   "module", "uniq", wrong_field=4, extra_files={"build.log.prev": "[09:00:00] compiling module stale (1 files)"})
kw(W, "Print the word that follows 'via' on each line of mail.log that has it (repeats are fine).", "mail.log", MAIL, " ", "via", "list",
   wrong_field=10)
kw(WC, "mail.log: tally by relay, the relay name is right after 'via'. biggest first", "mail.log", MAIL.replace("mx1", "mx7"), " ", "via",
   "count", wrong_field=10)
kw(WC, "how did the jobs in cron.log end? count the lines by the word that comes after 'status', most common first", "cron.log", CRON, " ",
   "status", "count", wrong_field=6)
kw(W, "how many different job names are in jobs.log? the name follows the word 'job'", "jobs.log", CRON, " ", "job", "n", wrong_field=3,
   extra_files={"jobs.log.1": "00:00:01 start job ancient on host alpha"})
kw(WC, "Per client address, how many queries are in dns.log? The address comes straight after the word 'client', and I want the busiest client first.",
   "dns.log", DNS, " ", "client", "count", wrong_field=8)
kw(W, "most queried name in resolver.log (its the word following 'for'), only the top line", "resolver.log",
   DNS + "14:00:04.200 client 192.168.1.20 query A for tracker.ads.example blocked\n", " ", "for", "top", wrong_field=6)

grepc("how many lines of audit.log mention user=dana", "audit.log", SUDO, "user=dana", {"audit.log.1": "user=dana\nuser=dana"})
grepc("how many Failed lines are there in auth.log", "auth.log", SSH, "Failed")
grepc("Count the lines in deploys.log that say prod.", "deploys.log", DEPLOY, "prod", {"deploys-old.log": "prod\nprod\nprod"})


# ---------------------------------------------------------------- key = value files

def edit_lines(text, section, key, fn):
    """Apply fn to 'key = value' lines of one section (or every section when section is None)."""
    out, cur = [], None
    for l in text.split("\n"):
        m = re.match(r"\[(.*)\]", l)
        if m:
            cur = m.group(1)
        k = re.match(r"(" + re.escape(key) + r" *= *)(.*)$", l)
        if k and (section is None or cur == section):
            l = fn(k.group(1), k.group(2))
            if l is None:
                continue
        out.append(l)
    return "\n".join(out)


def same_ignoring_spacing(fname, expected):
    """Check lines: the file equals the expected text once spaces around = are ignored."""
    f = qn(fname)
    return (f"exp=$(cat <<'T_EXP'\n{expected}\nT_EXP\n)\n"
            f"squash() {{ sed -E 's/[[:space:]]*=[[:space:]]*/=/; s/[[:space:]]+$//' }}\n"
            f"[[ -f {f} ]] || exit 1\n"
            f"[[ \"$(squash < {f})\" == \"$(print -r -- \"$exp\" | squash)\" ]] || exit 1\n")


def sedval(v):
    """Pick a sed delimiter that the value does not contain."""
    return "|" if "/" in v else "/"


def ini(mode, request, fname, text, section, key, value=None, wrong="unscoped", extra_files=None):
    text = text.strip("\n")
    setup = put(fname, text)
    for n, t in (extra_files or {}).items():
        setup += put(n, t.strip("\n"))
    f = qn(fname)
    sec = f"/^\\[{section}\\]/,/^\\[/" if section else ""
    if mode == "set":
        d = sedval(value)
        ref = f"sed -i '' -E '{sec}s{d}^({key} *= *).*{d}\\1{value}{d}' {f}"
        expected = edit_lines(text, section, key, lambda a, b: a + value)
        assert expected != text
        alt = f"sed -i '' '{sec}s#^{key} *=.*#{key}={value}#' {f}"
        if wrong == "strict":
            bad = f"sed -i '' '{sec}s{d}^{key}=.*{d}{key}={value}{d}' {f}"
        elif wrong == "unscoped":
            bad = f"sed -i '' -E 's{d}^({key} *= *).*{d}\\1{value}{d}' {f}"
            assert edit_lines(text, None, key, lambda a, b: a + value) != expected
        elif wrong == "unanchored":
            bad = f"sed -i '' -E '{sec}s{d}({key} *= *).*{d}\\1{value}{d}' {f}"
        elif wrong == "first":
            first = re.search(r"\[(.*?)\]", text).group(1)
            bad = f"sed -i '' -E '/^\\[{first}\\]/,/^\\[/s{d}^({key} *= *).*{d}\\1{value}{d}' {f}"
        sub = ("key = value: set in one section" if section else
               ("key = value: twin, set in every section" if "[" in text else "key = value: set in a flat file"))
        add(sub, request, setup + snap(fname), ref, same_ignoring_spacing(fname, expected) + "same || exit 1", "changes", bad, alt)
    elif mode == "del":
        ref = f"sed -i '' '{sec}{{/^{key} *=/d;}}' {f}"
        expected = edit_lines(text, section, key, lambda a, b: None)
        assert expected != text
        alt = f"awk '/^\\[/{{s=$0}} !(s==\"[{section}]\" && /^{key} *=/)' {f} > {f}.new && mv {f}.new {f}"
        bad = f"sed -i '' '/^{key} *=/d' {f}"
        add("key = value: remove from one section", request, setup + snap(fname), ref,
            same_ignoring_spacing(fname, expected) + "same || exit 1", "changes", bad, alt)
    elif mode == "get":
        found = []
        edit_lines(text, section, key, lambda a, b: found.append(b) or a + b)
        assert len(found) == 1, found
        if section:
            ref = f"awk -F' *= *' '/^\\[/{{s=$0}} s==\"[{section}]\" && $1==\"{key}\"{{print $2}}' {f}"
            alt = f"sed -n '/^\\[{section}\\]/,/^\\[/s/^{key} *= *//p' {f}"
            sub = "key = value: read from one section"
        else:
            ref = f"sed -n 's/^{key} *= *//p' {f}"
            alt = f"awk -F' *= *' '$1==\"{key}\"{{print $2}}' {f}"
            sub = "key = value: read from a flat file"
        bad = f"grep {key} {f}"
        add(sub, request, setup + snap(), ref, f"seqis {q(found[0])} || exit 1\nsame || exit 1", "reports", bad, alt)


SVC = """
[server]
host = 0.0.0.0
port = 8080
timeout = 30

[database]
host = db.internal
port = 5432
timeout = 5
pool_size = 10

[cache]
host = cache.internal
port = 6379
timeout = 2
"""
SVC_TIGHT = """
[server]
host=0.0.0.0
port=8080
timeout=30
[database]
host=db.internal
port=5432
timeout=5
pool_size=10
[cache]
host=cache.internal
port=6379
timeout=2
"""
MIXED = """
; mail settings
[smtp]
host= mail.example.net
port =587
user = notifier
tls=on

[imap]
host =imap.example.net
port= 993
user=archive
tls = on

[pop3]
host = pop.example.net
port = 995
enabled=no
"""
GAME = """
[video]
width = 1920
height = 1080
fullscreen = yes
quality = high

[audio]
volume = 80
music_volume = 40
quality = high
device = default

[network]
port = 27015
quality = low
"""
BACKUP = """
[local]
enabled=true
dir=/Volumes/Backup/daily
keep=7
compress=gzip
[offsite]
enabled=false
dir=/mnt/offsite/weekly
keep=4
compress=none
[scratch]
dir=/private/tmp/bk
keep=1
"""
PRINTER = """
[office]
name = Laser 3rd floor
paper = A4
duplex = on
copies = 1

[lab]
name = Label printer
paper = 62mm
duplex = off
copies = 2

[reception]
name = Inkjet
paper = Letter
duplex = off
copies = 1
"""
ENVFLAT = """
# service settings
name = orders-api
timeout = 30
connect_timeout = 5
# timeout = 10 was too short
retries=3
log_level = info
"""
PROPS = """
app.name=ledger
workers=4
max_workers=16
#workers=2
cache_dir=/var/tmp/ledger
debug=false
"""
SITE = """
title = My Garden Blog
base_url = http://localhost:1313
theme = paper
author = R. Okafor
subtitle = notes from the allotment
footer_title = Garden Blog
"""

ini("set", "change level to debug in the [logging] section of service.ini", "service.ini",
    "[server]\nlevel = 3\nport = 80\n\n[logging]\nfile = /var/log/svc.log\nlevel = info\n\n[audit]\nlevel = warn\n", "logging", "level",
    "debug", wrong="strict", extra_files={"service.ini.sample": "[logging]\nlevel = info"})
ini("set", "set the timeout under [database] in app.ini to 15. the other sections have their own timeout, leave those", "app.ini", SVC,
    "database", "timeout", "15", wrong="unscoped", extra_files={"app.ini.dist": SVC})
ini("set", "in settings.ini the [cache] port should be 6380 (only cache, not server or database)", "settings.ini", SVC_TIGHT, "cache", "port",
    "6380", wrong="unscoped")
ini("set", "Please point the database host in config.ini at db-replica.internal. That is the host line in the [database] section.", "config.ini",
    SVC.replace("db.internal", "db-old.internal"), "database", "host", "db-replica.internal", wrong="strict",
    extra_files={"config.ini.bak": SVC_TIGHT})
ini("set", "mail.ini: imap port -> 143", "mail.ini", MIXED, "imap", "port", "143", wrong="unscoped", extra_files={"mail.ini~": "[imap]\nport = 1"})
ini("set", "turn tls off for smtp in mailer.conf. its an ini style file with [smtp] and [imap] parts, and the value is on or off", "mailer.conf",
    MIXED.replace("tls=on", "tls =on"), "smtp", "tls", "off", wrong="strict")
ini("set", "in game.cfg make quality medium for audio. video and network keep their own quality setting", "game.cfg", GAME, "audio", "quality",
    "medium", wrong="unscoped", extra_files={"game.cfg.default": GAME})
ini("set", "Set volume to 55 in the [audio] section of prefs.ini. Do not touch music_volume.", "prefs.ini", GAME.replace("volume = 80", "volume=80"),
    "audio", "volume", "55", wrong="unanchored")
ini("set", "the offsite backup dir in backup.ini needs to be /Volumes/Vault/weekly now", "backup.ini", BACKUP, "offsite", "dir",
    "/Volumes/Vault/weekly", wrong="unscoped", extra_files={"backup.ini.orig": BACKUP})
ini("set", "switch enabled to true under [offsite] in jobs.ini", "jobs.ini", BACKUP.replace("=", " = "), "offsite", "enabled", "true",
    wrong="strict")
ini("set", "printers.ini, section lab: paper should say 102mm", "printers.ini", PRINTER, "lab", "paper", "102mm", wrong="first",
    extra_files={"printers.ini.old": PRINTER})
ini("set", "Could you make the reception printer do 2 copies? It is the copies setting in the [reception] block of cups-local.ini.",
    "cups-local.ini", PRINTER.replace(" = ", "="), "reception", "copies", "2", wrong="unscoped")

ini("set", "set timeout to 60 in every section of app.ini", "app.ini", SVC, None, "timeout", "60", wrong="first", extra_files={"app.ini.dist": SVC})
ini("set", "duplex should be on for all the printers in printers.ini, whatever section", "printers.ini", PRINTER.replace("duplex = off", "duplex=off"),
    None, "duplex", "on", wrong="first")

ini("del", "remove the pool_size setting from the [database] section of app.ini", "app.ini",
    SVC.replace("timeout = 2", "timeout = 2\npool_size = 3"), "database", "pool_size",
    extra_files={"app.ini.dist": SVC})
ini("del", "take the compress line out of backup.ini but only under [offsite], keep the one for local", "backup.ini", BACKUP, "offsite", "compress")
ini("del", "drop quality from the [network] part of game.cfg. audio and video should still have theirs", "game.cfg",
    GAME.replace("quality = low", "quality=low"), "network", "quality", extra_files={"game.cfg.default": GAME})

ini("get", "what port is the cache on in app.ini? its in the [cache] section", "app.ini", SVC, "cache", "port", extra_files={"app.ini.dist": SVC_TIGHT})
ini("get", "Which user does imap log in as, according to mail.ini? Print only the value.", "mail.ini", MIXED, "imap", "user")
ini("get", "value of keep in the [offsite] section of backup.ini", "backup.ini", BACKUP, "offsite", "keep")
ini("get", "what paper is the lab printer set to in printers.ini (section [lab]), value only", "printers.ini", PRINTER, "lab", "paper")

ini("set", "set timeout to 45 in service.conf. it is plain key = value lines, and connect_timeout is a different setting that must stay",
    "service.conf", ENVFLAT, None, "timeout", "45", wrong="unanchored", extra_files={"service.conf.example": ENVFLAT})
ini("set", "bump workers to 8 in ledger.properties", "ledger.properties", PROPS, None, "workers", "8", wrong="unanchored")
ini("set", "Change the title in site.conf to Allotment Diary.", "site.conf", SITE, None, "title", "Allotment Diary", wrong="unanchored",
    extra_files={"site.conf.bak": SITE})
ini("set", "retries in worker.conf should be 5", "worker.conf", ENVFLAT.replace("retries=3", "retries = 3\nmax_retries = 9"), None, "retries",
    "5", wrong="unanchored")
ini("get", "what is timeout set to in service.conf? only the value, not connect_timeout and not the commented one", "service.conf", ENVFLAT, None,
    "timeout")
ini("get", "print the value of workers from ledger.properties", "ledger.properties", PROPS, None, "workers",
    extra_files={"ledger.properties.default": "workers=1"})

finish("t7")
