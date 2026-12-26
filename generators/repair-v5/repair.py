"""Apply the REPAIR-v5 fixes to training cases and their rewordings, in place."""
import json, os
JOB = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

REF = {
    "files-0004": ("mkdir reports/", "mkdir -p reports/"),
    "compound-0006": ("mkdir inbox/archive", "mkdir -p inbox/archive"),
    "compound-0008": ("mkdir downloads/big", "mkdir -p downloads/big"),
    "compound-0056": ("mkdir inbox/urgent", "mkdir -p inbox/urgent"),
    "compound-0063": ('mkdir "journal/', 'mkdir -p "journal/'),
    "fields-0083": ("sed -i '' '/^\\[logging\\]/,/^\\[/s/^level=.*/level=debug/' svc.ini",
                    "sed -i '' -E '/^\\[logging\\]/,/^\\[/s/^(level *= *).*/\\1debug/' svc.ini"),
}
REQ = {
    "files-0044": "rename the pngs to shot-1.png, shot-2.png, shot-3.png ... oldest first, plain numbers with no zero padding",
    "files-0044-p1": "pngs renamed shot-1.png, shot-2.png, shot-3.png ... with the oldest first, numbers not zero padded",
    "files-0044-p2": "I need to rename the pngs to shot-1.png, shot-2.png, shot-3.png ... starting with the oldest. Use plain numbers, no leading zeros.",
    "rename-0049": "rename the screenshots to shot-1.png, shot-2.png, ... where the newest one is 1, no leading zeros on the numbers",
    "rename-0049-p1": "screenshots become shot-1.png, shot-2.png, ... newest one is 1, numbers without leading zeros",
    "rename-0049-p2": "Please rename the screenshots to shot-1.png, shot-2.png, ... with the newest one getting 1. The numbers should not be zero padded.",
    "pdesign-0009": "Rename the .jpg files in finals to wedding-001.jpg, wedding-002.jpg and so on, oldest file first, with the number zero-padded to three digits.",
    "pdesign-0009-p1": "finals .jpg files -> wedding-001.jpg, wedding-002.jpg etc, oldest first, numbers zero padded to 3 digits",
    "pdesign-0009-p2": "Can you rename the .jpg files in finals so the oldest file becomes wedding-001.jpg, the next oldest wedding-002.jpg, and so on, always three digits with leading zeros?",
    "rename-0046": "number the pdf scans by date, oldest first, two digits with a leading zero: scan_01.pdf, scan_02.pdf ...",
    "rename-0046-p1": "pdf scans numbered by date, oldest first, zero padded to two digits, as scan_01.pdf, scan_02.pdf ...",
    "rename-0046-p2": "I want the pdf scans numbered by date with the oldest first and the number padded to two digits, so scan_01.pdf, scan_02.pdf ... can you rename them like that?",
}
DROP = "compound-0021"

for sub in ("train", "para"):
    for name in ("compound", "fields", "files", "rename", "pdesign"):
        path = os.path.join(JOB, "cases", sub, name + ".jsonl")
        raw = open(path).read()
        compact = '{"id":"' in raw.split("\n")[0]
        out, changed = [], 0
        for line in raw.split("\n"):
            if not line.strip():
                continue
            c = json.loads(line)
            if c["id"] == DROP or c.get("of") == DROP:
                changed += 1
                continue
            before = json.dumps(c)
            if sub == "train" and c["id"] in REF:
                old, new = REF[c["id"]]
                assert old in c["reference"], c["id"]
                c["reference"] = c["reference"].replace(old, new)
            if c["id"] in REQ:
                c["request"] = REQ[c["id"]]
            if json.dumps(c) != before:
                changed += 1
                line = json.dumps(c, ensure_ascii=False, separators=(",", ":") if compact else None)
            out.append(line)
        open(path, "w").write("\n".join(out) + "\n")
        print(sub, name, "changed", changed)
