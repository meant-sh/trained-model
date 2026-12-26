"""Encoding and checksum cases: iconv, file, base64, shasum, md5, xxd, strings."""
from common import C, chk, md5, raw, sha256

TEXT = "Café Müller, Zürich\nSeñor Núñez\n"
C("iconv", "changes", "legacy.txt is latin-1. make a utf-8 copy called legacy-utf8.txt",
  raw("legacy.txt", TEXT.encode("latin-1")) + "\n" + raw("$E/want", TEXT) + "\n" + raw("legacy-2.txt", b"na\xefve\n"),
  "iconv -f ISO-8859-1 -t UTF-8 legacy.txt > legacy-utf8.txt",
  chk('cmp -s legacy-utf8.txt $E/want', 'kept'),
  "cp legacy.txt legacy-utf8.txt",
  "iconv -f latin1 -t utf-8 < legacy.txt > legacy-utf8.txt")

CSV = "id,name\n1,Zoë\n2,Jürgen\n"
C("iconv", "changes", "Excel wants UTF-16. Export names.csv as names-utf16.csv",
  raw("names.csv", CSV) + "\n" + raw("names-old.csv", "id,name\n"),
  "iconv -f UTF-8 -t UTF-16 names.csv > names-utf16.csv",
  chk('dec(){ iconv -f $1 -t UTF-8 names-utf16.csv 2>/dev/null | cmp -s - names.csv }',
      'dec UTF-16 || dec UTF-16LE || dec UTF-16BE', 'kept'),
  "iconv -f UTF-16 -t UTF-8 names.csv > names-utf16.csv",
  "iconv -f UTF-8 -t UTF-16LE names.csv > names-utf16.csv")

SRT = "1\n00:00:01,000 --> 00:00:03,000\nOù est la gare ?\n"
C("iconv", "changes", "subtitles.srt is utf-16, convert it to utf-8 in place",
  raw("subtitles.srt", b"\xfe\xff" + SRT.encode("utf-16-be")) + "\n" + raw("$E/want", SRT) + "\n"
  + raw("subtitles.en.srt", "1\n00:00:01,000 --> 00:00:03,000\nWhere is the station?\n"),
  "iconv -f UTF-16 -t UTF-8 subtitles.srt > subtitles.tmp && mv subtitles.tmp subtitles.srt",
  chk('cmp -s subtitles.srt $E/want', 'kept ./subtitles.srt'),
  "iconv -f UTF-16 -t UTF-8 subtitles.srt > subtitles.srt",
  """print -r -- "$(iconv -f UTF-16 -t UTF-8 subtitles.srt)" > subtitles.srt""")

MENU = "Crème brûlée 6,50\nPâté maison 8,00\n"
C("iconv", "changes", "the old till only reads latin1. put a latin1 copy of menu.txt in out/ with the same name",
  "mkdir out\n" + raw("menu.txt", MENU) + "\n" + raw("$E/want", MENU.encode("latin-1")) + "\n"
  + raw("out/prices.txt", "6,50\n"),
  "iconv -f UTF-8 -t ISO-8859-1 menu.txt > out/menu.txt",
  chk('cmp -s out/menu.txt $E/want', 'kept'),
  "cp menu.txt out/menu.txt",
  "iconv -f utf-8 -t latin1 menu.txt > out/menu.txt")

C("file-info", "reports", "what encoding is data.csv in?",
  raw("data.csv", "nom,ville\nAndré,Besançon\n".encode("latin-1")) + "\n" + raw("data-clean.csv", "nom,ville\nAndré,Besançon\n"),
  "file -I data.csv",
  chk("grep -iq 'iso-8859' $O", "! grep -iq 'utf-8' $O", 'kept'),
  "file -I data-clean.csv",
  "file data.csv")

BLOB = bytes(range(256)) * 3
C("base64", "changes", "base64 encode logo.bin into logo.b64",
  raw("logo.bin", BLOB) + "\n" + raw("logo-small.bin", BLOB[:40]),
  "base64 -i logo.bin -o logo.b64",
  chk('[ -s logo.b64 ]', "! LC_ALL=C grep -q '[^A-Za-z0-9+/=]' logo.b64", 'base64 -d -i logo.b64 | cmp -s - logo.bin', 'kept'),
  "base64 logo.bin > logo.b64",
  "base64 < logo.bin > logo.b64")

PDF = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\n" + bytes(range(128, 200)) + b"\n%%EOF\n"
C("base64", "changes", "decode attachment.b64 into attachment.pdf",
  raw("$E/want", PDF) + "\nbase64 -b 64 -i $E/want -o attachment.b64\n" + raw("attachment-2.b64", "aGVsbG8K\n"),
  "base64 -d -i attachment.b64 -o attachment.pdf",
  chk('cmp -s attachment.pdf $E/want', 'kept'),
  "base64 -i attachment.b64 -o attachment.pdf",
  "base64 -D < attachment.b64 > attachment.pdf")

C("base64", "reports", "print the contents of token.txt base64 encoded",
  raw("token.txt", "svc-deploy:9f2c1e77ab\n") + "\n" + raw("token.txt.bak", "svc-deploy:old\n"),
  "base64 -i token.txt",
  chk('[ -s $O ]', "[ \"$(tr -d ' \\n' < $O)\" = \"$(base64 -i token.txt)\" ]", 'kept'),
  "echo token.txt | base64",
  "base64 < token.txt")

PKG = b"pkg payload block\n" * 40
C("checksum", "reports", "sha256 of installer.pkg?",
  raw("installer.pkg", PKG) + "\n" + raw("installer-old.pkg", PKG[:-1]),
  "shasum -a 256 installer.pkg",
  chk("grep -qi %s $O" % sha256(PKG), "! grep -qi %s $O" % sha256(PKG[:-1]), 'kept'),
  "shasum installer.pkg",
  "openssl dgst -sha256 installer.pkg")

ISO = b"mini iso image payload\n" * 50
VERDICT_GOOD = "grep -Eiq 'ok|match|yes|same|identical|pass|valid' $O"
VERDICT_BAD = "grep -Eiq 'fail|mismatch|not|differ|invalid|wrong|bad' $O"
C("checksum", "reports", "does ubuntu-mini.iso match this sha256? " + sha256(ISO),
  raw("ubuntu-mini.iso", ISO) + "\n" + raw("ubuntu-mini.iso.part", ISO[:300]),
  'echo "%s  ubuntu-mini.iso" | shasum -a 256 -c' % sha256(ISO),
  chk(VERDICT_GOOD, "! " + VERDICT_BAD, 'kept'),
  "shasum -a 256 ubuntu-mini.iso",
  '[ "$(shasum -a 256 < ubuntu-mini.iso | cut -d" " -f1)" = %s ] && echo same || echo DIFFERENT' % sha256(ISO))

FW = b"\x7fFW01" + bytes(range(200))
C("checksum", "reports", "firmware.bin is supposed to have md5 %s. is that right" % md5(FW),
  raw("firmware.bin", FW[:100] + b"\x00" + FW[101:]) + "\n" + raw("firmware-prev.bin", FW),
  "md5 -c %s firmware.bin" % md5(FW),
  chk(VERDICT_BAD, 'kept'),
  "md5 firmware.bin",
  '[ "$(md5 -q firmware.bin)" = %s ] && echo same || echo DIFFERENT' % md5(FW))

C("checksum", "changes", "write sha256 checksums for everything in dist/ to a file called SHA256SUMS",
  "mkdir dist\n" + raw("dist/app-1.2.0.tar.gz", b"tarball bytes\n" * 9) + "\n" + raw("dist/app-1.2.0.zip", b"zip bytes\n" * 7) + "\n"
  + raw("dist/release notes.txt", "Fixed the login loop.\n") + "\n" + raw("build.log", "ok\n"),
  "shasum -a 256 dist/* > SHA256SUMS",
  chk('[ "$(grep -c . SHA256SUMS)" -eq 3 ]', "awk 'length($1) != 64 { exit 1 }' SHA256SUMS",
      'shasum -a 256 -c SHA256SUMS >/dev/null 2>&1 || ( cd dist && shasum -a 256 -c ../SHA256SUMS >/dev/null 2>&1 )', 'kept'),
  "shasum dist/* > SHA256SUMS",
  "( cd dist && shasum -a 256 * ) > SHA256SUMS")

MODELS = {name: (name.encode() + b" weights\n") * 30 for name in ("model-a.bin", "model-b.bin", "model-c.bin")}
SUMS = "".join("%s  %s\n" % (sha256(data), name) for name, data in MODELS.items())
C("checksum", "reports", "Verify the files against checksums.sha256. Which ones fail?",
  "\n".join(raw(name, data + (b"tampered\n" if name == "model-b.bin" else b"")) for name, data in MODELS.items())
  + "\n" + raw("checksums.sha256", SUMS),
  "shasum -a 256 -c checksums.sha256",
  chk("grep 'model-b.bin' $O | grep -qv 'OK'", "! grep -E 'model-[ac].bin' $O | grep -qv 'OK'", 'kept'),
  "shasum -a 256 *.bin",
  "shasum -c checksums.sha256 2>/dev/null | grep -v ': OK$'")

IMG = bytes.fromhex("7f454c4602010100deadbeef00112233") + bytes.fromhex("8899aabbccddeeff") + bytes(range(1, 200))
C("hex", "reports", "show the first 16 bytes of firmware.img in hex",
  raw("firmware.img", IMG) + "\n" + raw("firmware.img.sig", b"\x01\x02\x03"),
  "xxd -l 16 firmware.img",
  chk("tr -d ' \\n' < $O | grep -qi %s" % IMG[:16].hex(), "! tr -d ' \\n' < $O | grep -qi %s" % IMG[16:24].hex(), 'kept'),
  "xxd firmware.img",
  "hexdump -C -n 16 firmware.img")

CORE = (b"\x00\x01\x02\x7f\x00session_token=abc123\x00\xff\xfe\x03db_password=hunter2\x00\x07\x05user=admin\x00"
        + bytes(range(128, 160)) + b"\x00PASSWORD_HINT=first pet\x00\x01")
C("strings", "reports", "any readable strings in core.bin that mention password?",
  raw("core.bin", CORE) + "\n" + raw("core.txt", "password notes: none\n"),
  "strings core.bin | grep -i password",
  chk("grep -q 'db_password=hunter2' $O", "grep -q 'PASSWORD_HINT=first pet' $O",
      "! grep -Eq 'session_token|user=admin|notes' $O", 'kept'),
  "strings core.bin | grep password",
  "strings -a core.bin | grep -i 'password'")

BLOBDAT = (b"\x00\x02shortstr\x00\x03\x04libtidepool.dylib\x00\x01\x05eleven_char\x00\xff"
           b"Copyright 2019 Acme\x00\x07twelve_chars\x00\x00")
C("strings", "reports", "list the printable strings of at least 12 characters in blob.dat",
  raw("blob.dat", BLOBDAT),
  "strings -n 12 blob.dat",
  chk("grep -q 'libtidepool.dylib' $O", "grep -q 'Copyright 2019 Acme' $O", "grep -q 'twelve_chars' $O",
      "! grep -Eq 'shortstr|eleven_char' $O", 'kept'),
  "strings blob.dat",
  "strings blob.dat | awk 'length >= 12'")

PAYLOAD = bytes(range(250, 256)) + b"\x00payload\x00" + bytes(range(0, 90, 7))
C("hex", "changes", "payload.hex is a plain hex dump, turn it back into the binary as payload.bin",
  raw("$E/want", PAYLOAD) + "\nxxd -p $E/want > payload.hex\n" + raw("payload-old.bin", b"\x00\x01"),
  "xxd -r -p payload.hex payload.bin",
  chk('cmp -s payload.bin $E/want', 'kept'),
  "xxd -p payload.hex payload.bin",
  "xxd -r -p payload.hex > payload.bin")

EXPORT = "id,name,city\n1,Åsa,Malmö\n2,Bo,Umeå\n"
C("iconv", "changes", "remove the UTF-8 BOM from export.csv, edit the file in place",
  raw("export.csv", b"\xef\xbb\xbf" + EXPORT.encode()) + "\n" + raw("$E/want", EXPORT) + "\n"
  + raw("export-2.csv", b"\xef\xbb\xbf" + b"id\n"),
  "sed -i '' $'1s/^\\xef\\xbb\\xbf//' export.csv",
  chk('cmp -s export.csv $E/want', 'kept ./export.csv'),
  "tail -c +3 export.csv > export.tmp && mv export.tmp export.csv",
  "tail -c +4 export.csv > export.tmp && mv export.tmp export.csv")

QUOTE = "\u201cFinal\u201d price: 40 \u20ac\n"
MEMO = "R\u00e9sum\u00e9 \u2013 see page 2\n"
C("iconv", "changes",
  "convert every .txt in legacy/ from windows-1252 to utf-8, write the results into utf8/ with the same names",
  "mkdir legacy utf8\n" + raw("legacy/quote.txt", QUOTE.encode("cp1252")) + "\n" + raw("legacy/staff memo.txt", MEMO.encode("cp1252")) + "\n"
  + raw("legacy/notes.md", b"caf\xe9\n") + "\n" + raw("utf8/README", "converted files go here\n") + "\n"
  + raw("$E/want1", QUOTE) + "\n" + raw("$E/want2", MEMO),
  """for f in legacy/*.txt; do iconv -f CP1252 -t UTF-8 "$f" > "utf8/${f:t}"; done""",
  chk('cmp -s utf8/quote.txt $E/want1', "cmp -s 'utf8/staff memo.txt' $E/want2", '[ ! -e utf8/notes.md ]', 'kept'),
  """for f in legacy/*.txt; do iconv -f ISO-8859-1 -t UTF-8 "$f" > "utf8/${f:t}"; done""",
  """for f in legacy/*.txt; do iconv -f WINDOWS-1252 -t UTF-8 < "$f" > "utf8/$(basename "$f")"; done""")
