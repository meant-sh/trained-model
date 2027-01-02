"""Helpers for the brewdata case generator: shell snippets, a tiny PDF writer and a tiny xlsx writer."""
import base64, hashlib, io, zipfile, zlib

CASES = []   # dicts with id-less cases plus meta keys starting with "_"


def q(s):
    """Single-quote a string for zsh."""
    return "'" + s.replace("'", "'\\''") + "'"


def wfile(path, content):
    """Setup snippet that writes a text file (content must end with a newline)."""
    assert content.endswith("\n"), path
    tag = "EOF_" + hashlib.md5(path.encode()).hexdigest()[:6]
    assert tag not in content
    pre = ""
    if "/" in path:
        pre = "mkdir -p " + q(path.rsplit("/", 1)[0]) + "\n"
    return pre + "cat > " + q(path) + " <<'" + tag + "'\n" + content + tag + "\n"


def wraw(path, content):
    """Setup snippet that writes exact bytes (no trailing newline added) through base64."""
    if isinstance(content, str):
        content = content.encode()
    pre = ""
    if "/" in path:
        pre = "mkdir -p " + q(path.rsplit("/", 1)[0]) + "\n"
    return pre + "printf '%s' " + q(base64.b64encode(content).decode()) + " | /usr/bin/base64 -D > " + q(path) + "\n"


def md5(content):
    if isinstance(content, str):
        content = content.encode()
    return hashlib.md5(content).hexdigest()


def same(path, content):
    """Check line: the file still has exactly this content."""
    return '[[ "$(/sbin/md5 -q ' + q(path) + ' 2>/dev/null)" == ' + md5(content) + " ]]"


def chk(*lines):
    """Join check lines; every line must succeed."""
    out = []
    for l in lines:
        for part in l.rstrip("\n").split("\n"):
            out.append(part)
    body = []
    for l in out:
        if l.startswith("@"):      # raw line, no guard
            body.append(l[1:])
        else:
            body.append(l + " || exit 1")
    return "\n".join(body) + "\nexit 0\n"


OUT = 'out=$(<"$MEANT_STDOUT")'
# stdout with all whitespace and quote characters removed
OUTQ = 'out=$(tr -d " \\t\\r\\n\\"\'" < "$MEANT_STDOUT")'


def case(tool, request, setup, reference, check, kind, named, level, cset=None):
    CASES.append({"category": tool, "request": request, "setup": setup, "reference": reference,
                  "check": check, "kind": kind, "needs": ["homebrew"],
                  "_named": named, "_level": level, "_set": cset})


# ---------------------------------------------------------------- PDF

def _esc(t):
    return t.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


_PAD = bytes.fromhex("28BF4E5E4E758A4164004E56FFFA01082E2E00B6D0683E802F0CA9FE6453697A")


def _rc4(key, data):
    s = list(range(256))
    j = 0
    for i in range(256):
        j = (j + s[i] + key[i % len(key)]) & 255
        s[i], s[j] = s[j], s[i]
    out = bytearray()
    i = j = 0
    for b in data:
        i = (i + 1) & 255
        j = (j + s[i]) & 255
        s[i], s[j] = s[j], s[i]
        out.append(b ^ s[(s[i] + s[j]) & 255])
    return bytes(out)


def _pdf_keys(password, file_id):
    """Standard security handler, revision 3, 128-bit RC4. Returns (O, U, P, key)."""
    md = lambda b: hashlib.md5(b).digest()
    pw = (password.encode("latin-1") + _PAD)[:32]
    k = md(pw)
    for _ in range(50):
        k = md(k)
    o = pw
    for i in range(20):
        o = _rc4(bytes(b ^ i for b in k), o)
    p = -4
    pbytes = (p & 0xFFFFFFFF).to_bytes(4, "little")
    key = md(pw + o + pbytes + file_id)
    for _ in range(50):
        key = md(key)
    u = md(_PAD + file_id)
    for i in range(20):
        u = _rc4(bytes(b ^ i for b in key), u)
    u = u + b"\x00" * 16
    return o, u, p, key


def make_pdf(pages, size=(612, 792), info=None, rotate=None, images=None, password=None):
    """pages: list of pages; a page is a list of lines. A line is a string (placed top down in
    Helvetica 12) or a tuple (x, y, text) or (x, y, text, font) with font in F1 Helvetica,
    F2 Courier, F3 Times-Roman. images: {page_index: [(w, h, rgb_bytes, x, y, scale)]}.
    size may be a list with one entry per page."""
    fonts = {"F1": "Helvetica", "F2": "Courier", "F3": "Times-Roman"}
    objs = []  # bytes of each object body, index = number-1

    def add(body):
        objs.append(body if isinstance(body, bytes) else body.encode("latin-1"))
        return len(objs)

    file_id = hashlib.md5(repr(pages).encode()).digest()
    enc = _pdf_keys(password, file_id) if password else None
    add("")  # 1 catalog placeholder
    add("")  # 2 pages placeholder
    used = set()
    for p in pages:
        for l in p:
            used.add(l[3] if isinstance(l, tuple) and len(l) > 3 else "F1")
    if not used:
        used.add("F1")
    fontnum = {}
    for f in sorted(used):
        fontnum[f] = add("<< /Type /Font /Subtype /Type1 /BaseFont /%s /Encoding /WinAnsiEncoding >>" % fonts[f])
    fontres = " ".join("/%s %d 0 R" % (f, n) for f, n in sorted(fontnum.items()))
    kids = []
    for i, p in enumerate(pages):
        sz = size[i] if isinstance(size, list) else size
        ops = []
        y = sz[1] - 72
        for l in p:
            if isinstance(l, tuple):
                x, yy, text = l[0], l[1], l[2]
                f = l[3] if len(l) > 3 else "F1"
            else:
                x, yy, text, f = 72, y, l, "F1"
                y -= 18
            ops.append("BT /%s 12 Tf %d %d Td (%s) Tj ET" % (f, x, yy, _esc(text)))
        xres = ""
        if images and i in images:
            names = []
            for k, (w, h, data, x, yy, scale) in enumerate(images[i]):
                n = add(("<< /Type /XObject /Subtype /Image /Width %d /Height %d /ColorSpace /DeviceRGB "
                         "/BitsPerComponent 8 /Length %d >>\nstream\n" % (w, h, len(data))).encode() + data + b"\nendstream")
                names.append("/Im%d_%d %d 0 R" % (i, k, n))
                ops.append("q %d 0 0 %d %d %d cm /Im%d_%d Do Q" % (w * scale, h * scale, x, yy, i, k))
            xres = " /XObject << " + " ".join(names) + " >>"
        stream = "\n".join(ops).encode("latin-1")
        if password:
            assert not images and not info
            num = len(objs) + 1
            okey = hashlib.md5(enc[3] + num.to_bytes(3, "little") + b"\x00\x00").digest()
            stream = _rc4(okey, stream)
        c = add(b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream")
        rot = ""
        if rotate and rotate.get(i):
            rot = " /Rotate %d" % rotate[i]
        pg = add("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %d %d]%s /Resources << /Font << %s >>%s >> /Contents %d 0 R >>"
                 % (sz[0], sz[1], rot, fontres, xres, c))
        kids.append(pg)
    objs[0] = b"<< /Type /Catalog /Pages 2 0 R >>"
    objs[1] = ("<< /Type /Pages /Kids [%s] /Count %d >>" % (" ".join("%d 0 R" % k for k in kids), len(kids))).encode()
    trailer_info = ""
    if info:
        n = add("<< " + " ".join("/%s (%s)" % (k, _esc(v)) for k, v in info.items()) + " >>")
        trailer_info = " /Info %d 0 R" % n
    if password:
        hx = lambda b: "<" + b.hex() + ">"
        n = add("<< /Filter /Standard /V 2 /R 3 /Length 128 /O %s /U %s /P %d >>" % (hx(enc[0]), hx(enc[1]), enc[2]))
        trailer_info += " /Encrypt %d 0 R /ID [<%s> <%s>]" % (n, file_id.hex(), file_id.hex())
    out = io.BytesIO()
    out.write(b"%PDF-1.4\n")
    offs = []
    for i, b in enumerate(objs):
        offs.append(out.tell())
        out.write(b"%d 0 obj\n" % (i + 1) + b + b"\nendobj\n")
    xref = out.tell()
    out.write(b"xref\n0 %d\n" % (len(objs) + 1))
    out.write(b"0000000000 65535 f \n")
    for o in offs:
        out.write(b"%010d 00000 n \n" % o)
    out.write(("trailer\n<< /Size %d /Root 1 0 R%s >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, trailer_info, xref)).encode())
    return out.getvalue()


def rgb_block(w, h, rgb):
    return bytes(rgb) * (w * h)


# ---------------------------------------------------------------- xlsx

def make_xlsx(sheets):
    """sheets: list of (name, rows); a cell is a str or a number."""
    def col(i):
        return chr(ord("A") + i)
    z = io.BytesIO()
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
        def put(name, data):
            zi = zipfile.ZipInfo(name, (2026, 11, 2, 9, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            f.writestr(zi, data)
        ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
              '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
              '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
              '<Default Extension="xml" ContentType="application/xml"/>'
              '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>')
        for i in range(len(sheets)):
            ct += '<Override PartName="/xl/worksheets/sheet%d.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' % (i + 1)
        ct += '</Types>'
        put("[Content_Types].xml", ct)
        put("_rels/.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
            '</Relationships>')
        wb = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
              '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
              'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>')
        rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">')
        for i, (name, rows) in enumerate(sheets):
            wb += '<sheet name="%s" sheetId="%d" r:id="rId%d"/>' % (name, i + 1, i + 1)
            rels += ('<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
                     'Target="worksheets/sheet%d.xml"/>' % (i + 1, i + 1))
            sx = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                  '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                  '<dimension ref="A1:%s%d"/><sheetData>' % (col(len(rows[0]) - 1), len(rows)))
            for r, row in enumerate(rows):
                sx += '<row r="%d">' % (r + 1)
                for c, v in enumerate(row):
                    ref = "%s%d" % (col(c), r + 1)
                    if isinstance(v, str):
                        sx += '<c r="%s" t="inlineStr"><is><t>%s</t></is></c>' % (ref, v)
                    else:
                        sx += '<c r="%s"><v>%s</v></c>' % (ref, v)
                sx += '</row>'
            sx += '</sheetData></worksheet>'
            put("xl/worksheets/sheet%d.xml" % (i + 1), sx)
        wb += '</sheets></workbook>'
        rels += '</Relationships>'
        put("xl/workbook.xml", wb)
        put("xl/_rels/workbook.xml.rels", rels)
    return z.getvalue()


def near(key, val, span=60):
    """Check line: key is followed, within span characters, by the number or word val."""
    v = val.replace(".", r"\.")
    return ("perl -0777 -ne 'exit(!/(?<![\\w.-])%s(?![\\w-]).{0,%d}?(?<![\\d.])%s(?![\\d])/s)' \"$MEANT_STDOUT\"" % (key, span, v))


def lacks(word):
    """Check line: stdout does not contain this fixed string."""
    return '! grep -qF -- ' + q(word) + ' "$MEANT_STDOUT"'


def has(word):
    return 'grep -qF -- ' + q(word) + ' "$MEANT_STDOUT"'
