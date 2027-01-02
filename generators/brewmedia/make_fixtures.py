#!/usr/bin/env python3
"""Build the small binary fixtures that the brewmedia cases embed as base64.

Run once on the writer's Mac. It needs Pillow, ffmpeg and the webp tools.
The files land in ./fixtures and gen.py reads them from there.
"""
import io
import math
import os
import struct
import subprocess
import wave
import zlib

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "fixtures")
os.makedirs(OUT, exist_ok=True)


def path(name):
    return os.path.join(OUT, name)


def run(*args):
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


# ---------------------------------------------------------------- PNG images

def blocks(w, h, colors):
    """Four solid quadrants: top-left, top-right, bottom-left, bottom-right."""
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w // 2 - 1, h // 2 - 1], fill=colors[0])
    d.rectangle([w // 2, 0, w - 1, h // 2 - 1], fill=colors[1])
    d.rectangle([0, h // 2, w // 2 - 1, h - 1], fill=colors[2])
    d.rectangle([w // 2, h // 2, w - 1, h - 1], fill=colors[3])
    return im


RED, GREEN, BLUE, YELLOW = (220, 30, 30), (30, 170, 60), (30, 60, 210), (240, 210, 40)
PURPLE, ORANGE, TEAL, GREY = (140, 50, 170), (240, 130, 20), (20, 150, 150), (120, 120, 120)

blocks(120, 80, [RED, GREEN, BLUE, YELLOW]).save(path("blocks_120x80.png"), optimize=True)
blocks(80, 60, [PURPLE, ORANGE, TEAL, GREY]).save(path("blocks_80x60.png"), optimize=True)
blocks(60, 60, [TEAL, RED, YELLOW, PURPLE]).save(path("blocks_60x60.png"), optimize=True)
blocks(200, 100, [ORANGE, BLUE, GREEN, RED]).save(path("blocks_200x100.png"), optimize=True)
for name, color, size in [
    ("solid_red_40x30.png", RED, (40, 30)),
    ("solid_blue_40x30.png", BLUE, (40, 30)),
    ("solid_green_30x20.png", GREEN, (30, 20)),
    ("solid_yellow_30x20.png", YELLOW, (30, 20)),
    ("solid_purple_32x32.png", PURPLE, (32, 32)),
    ("solid_orange_32x32.png", ORANGE, (32, 32)),
    ("solid_teal_32x32.png", TEAL, (32, 32)),
    ("solid_grey_32x32.png", GREY, (32, 32)),
]:
    Image.new("RGB", size, color).save(path(name), optimize=True)


def rgba_gradient(w, h, variant, texture=True):
    """A smooth truecolor image with alpha: thousands of colors, so that
    pngquant has real work to do, yet smooth enough to quantize well."""
    im = Image.new("RGBA", (w, h))
    px = im.load()
    for y in range(h):
        for x in range(w):
            r = int(255 * x / (w - 1))
            g = int(255 * y / (h - 1))
            b = int(127 + 127 * math.sin((x + y) / 9.0 + variant))
            a = 255 if (x - w / 2) ** 2 + (y - h / 2) ** 2 < (w / 2.2) ** 2 else 90
            # Fine texture, so the truecolor file is big enough for pngquant to win.
            t = ((x * 5 + y * 11 + variant * 3) % 13) * 5 if texture else 0
            r, g, b = (r + t) % 256, (g + 2 * t) % 256, (b + t) % 256
            if variant % 3 == 1:
                r, g, b = g, b, r
            elif variant % 3 == 2:
                r, g, b = b, r, g
            px[x, y] = (r, g, b, a)
    return im


for v in range(8):
    rgba_gradient(48, 48, v).save(path(f"grad{v}.png"), optimize=True)

# Smooth ones, without the texture: these still pass a pngquant --quality floor.
for v in range(3):
    rgba_gradient(48, 48, v, texture=False).save(path(f"smooth{v}.png"), optimize=True)


# ---------------------------------------------------------------- text images

def text_png(name, lines, size=30):
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", size)
    widths = [int(font.getlength(line)) for line in lines]
    line_h = int(size * 1.5)
    im = Image.new("L", (max(widths) + 60, line_h * len(lines) + 50), 255)
    d = ImageDraw.Draw(im)
    for i, line in enumerate(lines):
        d.text((30, 25 + i * line_h), line, font=font, fill=0)
    im.convert("1").save(path(name), optimize=True)


text_png("ocr_receipt.png", ["Corner Bakery", "Sourdough loaf 6.50", "Coffee beans 14.00", "TOTAL 20.50"])
text_png("ocr_sign.png", ["Parking reserved", "for visitors only"])
text_png("ocr_letter.png", ["Dear Mr Hollis,", "your permit was approved", "on Monday."])
text_png("ocr_label.png", ["Batch 7 Lavender Honey"])
text_png("ocr_meter.png", ["0048213"], size=40)
text_png("ocr_page.png", ["Minutes of the garden committee", "Present: Ruth, Omar, Lena", "Next meeting in April"])
text_png("ocr_other.png", ["Unrelated draft notes"])


# ---------------------------------------------------------------- JPEG photos

def photo(name, w=64, h=48, variant=0, quality=90, exif=None, comment=None, detail=False):
    """A small JPEG. The top-left corner is red so that a check can tell
    which way up it is. detail=True adds fine texture to make the file bigger."""
    im = Image.new("RGB", (w, h))
    px = im.load()
    for y in range(h):
        for x in range(w):
            r = int(200 * x / w) + 20
            g = int(200 * y / h) + 20
            b = (60 + 40 * variant) % 256
            if detail:
                t = ((x * 7 + y * 13 + variant * 5) % 17) * 6
                r, g, b = (r + t) % 256, (g + 2 * t) % 256, (b + 3 * t) % 256
            px[x, y] = (r, g, b)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w // 4, h // 4], fill=(230, 20, 20))
    kwargs = {"quality": quality}
    if exif:
        ex = Image.Exif()
        ifd0 = {k: v for k, v in exif.items() if k in (271, 272, 274, 306, 315)}
        for k, v in ifd0.items():
            ex[k] = v
        sub = {k: v for k, v in exif.items() if k in (36867, 36868, 34855, 33434, 37386)}
        if sub:
            ex[0x8769] = sub
        if "gps" in exif:
            ex[0x8825] = exif["gps"]
        kwargs["exif"] = ex.tobytes()
    if comment:
        kwargs["comment"] = comment.encode()
    im.save(path(name), "JPEG", **kwargs)


def exif(make, model, when, iso=None, artist=None, gps=None, orientation=None):
    d = {271: make, 272: model, 306: when, 36867: when, 36868: when}
    if iso:
        d[34855] = iso
    if artist:
        d[315] = artist
    if orientation:
        d[274] = orientation
    if gps:
        d["gps"] = gps
    return d


GPS = {1: "N", 2: (48.0, 51.0, 29.5), 3: "E", 4: (2.0, 17.0, 40.2)}

photo("p_canon_a.jpg", variant=0, exif=exif("Canon", "PowerShot S95", "2025:08:14 17:42:09", iso=200))
photo("p_canon_b.jpg", variant=1, exif=exif("Canon", "PowerShot S95", "2025:08:15 09:03:51", iso=400))
photo("p_canon_c.jpg", variant=2, exif=exif("Canon", "PowerShot S95", "2025:08:16 21:30:00", iso=1600))
photo("p_fuji.jpg", variant=3, exif=exif("FUJIFILM", "FinePix X100", "2024:12:31 23:58:07", iso=800))
photo("p_gps.jpg", variant=4, exif=exif("Apple", "iPhone 15", "2025:06:21 12:10:44", iso=64, gps=GPS))
photo("p_gps2.jpg", variant=5, exif=exif("Apple", "iPhone 15", "2025:06:22 08:01:13", iso=80, gps=GPS,
                                          artist="Old Owner"))
photo("p_nikon_a.jpg", variant=6, exif=exif("NIKON", "COOLPIX P7000", "2023:05:02 06:15:20", iso=100))
photo("p_nikon_b.jpg", variant=7, exif=exif("NIKON", "COOLPIX P7000", "2023:05:02 06:47:55", iso=100))
photo("p_comment.jpg", variant=8, exif=exif("Canon", "EOS 80D", "2025:02:03 04:05:06", iso=320),
      comment="internal draft")
photo("p_plain_a.jpg", variant=9, quality=95)
photo("p_plain_b.jpg", variant=10, quality=95)
photo("p_plain_c.jpg", variant=11, quality=95)
photo("p_q95_a.jpg", w=80, h=60, variant=12, quality=95, detail=True,
      exif=exif("SONY", "ILCE-7M3", "2025:10:01 10:00:00", iso=125), comment="client proof")
photo("p_q95_b.jpg", w=80, h=60, variant=13, quality=95, detail=True,
      exif=exif("SONY", "ILCE-7M3", "2025:10:01 10:05:00", iso=125))
photo("p_q95_c.jpg", w=80, h=60, variant=14, quality=96, detail=True)
photo("p_q50.jpg", w=80, h=60, variant=15, quality=50, detail=True)
photo("p_64x48.jpg", variant=16, quality=90)
photo("p_90x60.jpg", w=90, h=60, variant=17, quality=90)


# ---------------------------------------------------------------- GIFs

FRAME_COLORS = [RED, GREEN, BLUE, YELLOW, PURPLE, ORANGE, TEAL, GREY]


def gif(name, frames, w=40, h=30, delay_ms=100, change=None):
    """Every frame is one solid color with a small white square that moves.
    change=(index, color) repaints one frame, for a near-identical twin."""
    ims = []
    for i in range(frames):
        color = FRAME_COLORS[i % len(FRAME_COLORS)]
        if change and change[0] == i:
            color = change[1]
        im = Image.new("RGB", (w, h), color)
        ImageDraw.Draw(im).rectangle([4 + 3 * i, 10, 9 + 3 * i, 15], fill=(255, 255, 255))
        ims.append(im.convert("P", palette=Image.ADAPTIVE, colors=8))
    ims[0].save(path(name), save_all=True, append_images=ims[1:], duration=delay_ms, loop=0,
                optimize=False, disposal=1)


gif("anim6.gif", 6)
gif("anim7.gif", 7)
gif("anim5.gif", 5)
gif("anim4.gif", 4, w=32, h=32)
gif("anim6_changed.gif", 6, change=(3, (10, 10, 10)))
gif("anim3.gif", 3)
Image.new("RGB", (40, 30), TEAL).convert("P").save(path("still.gif"))


# ---------------------------------------------------------------- WAV audio

def wav(name, seconds, rate=8000, channels=1, freq=400, amp=0.5):
    n = int(seconds * rate)
    frames = bytearray()
    for i in range(n):
        s = int(32767 * amp * math.sin(2 * math.pi * freq * i / rate))
        for c in range(channels):
            frames += struct.pack("<h", s if c == 0 else -s // 2)
    with wave.open(path(name), "wb") as f:
        f.setnchannels(channels)
        f.setsampwidth(2)
        f.setframerate(rate)
        f.writeframes(bytes(frames))


wav("sine_1s_8k_mono.wav", 1.0)
wav("sine_2s_8k_mono.wav", 2.0, freq=200)
wav("sine_1p5s_8k_mono.wav", 1.5, freq=500)
wav("sine_2s_44k_stereo.wav", 2.0, rate=44100, channels=2, freq=441)
wav("sine_2s_48k_stereo.wav", 2.0, rate=48000, channels=2, freq=480)
wav("sine_2s_48k_mono.wav", 2.0, rate=48000, channels=1, freq=480)
wav("sine_3s_48k_mono.wav", 3.0, rate=48000, channels=1, freq=240)
wav("sine_2s_16k_mono.wav", 2.0, rate=16000, freq=400)


# ---------------------------------------------------------------- video, m4a, opus

FF = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
X264 = ["-c:v", "libx264", "-crf", "40", "-preset", "veryslow", "-pix_fmt", "yuv420p",
        "-x264-params", "keyint=10", "-bitexact"]


def video(name, seconds, fps=10, audio=True, vcodec=None, size="64x48"):
    args = FF + ["-f", "lavfi", "-i", f"testsrc=size={size}:rate={fps}:duration={seconds}"]
    if audio:
        args += ["-f", "lavfi", "-i", f"sine=frequency=330:sample_rate=22050:duration={seconds}"]
    args += vcodec or X264
    if audio:
        args += ["-c:a", "aac", "-b:a", "10k", "-ac", "1"]
    args += ["-map_metadata", "-1", path(name)]
    run(*args)


video("v3s.mp4", 3)
video("v3s.mov", 3)
video("v2s_noaudio.mp4", 2, audio=False)
video("v3s_12fps_noaudio.mp4", 3, fps=12, audio=False)
video("v4s_noaudio.mp4", 4, audio=False, size="96x54")
video("v3s_mpeg4.mkv", 3, vcodec=["-c:v", "mpeg4", "-q:v", "20", "-bitexact"])
run(*FF, "-f", "lavfi", "-i", "sine=frequency=330:sample_rate=22050:duration=2",
    "-c:a", "aac", "-b:a", "12k", "-ac", "1", "-bitexact", "-map_metadata", "-1", path("a2s.m4a"))
run(*FF, "-f", "lavfi", "-i", "sine=frequency=300:sample_rate=48000:duration=2",
    "-c:a", "libopus", "-b:a", "12k", "-ac", "1", "-bitexact", path("tone2s.opus"))
run(*FF, "-f", "lavfi", "-i", "sine=frequency=500:sample_rate=48000:duration=3",
    "-c:a", "libopus", "-b:a", "12k", "-ac", "1", "-bitexact", path("tone3s.opus"))
run(*FF, "-f", "lavfi", "-i", "sine=frequency=250:sample_rate=48000:duration=2",
    "-c:a", "libopus", "-b:a", "12k", "-ac", "1", "-bitexact",
    "-metadata", "title=Night Ferry", "-metadata", "artist=Salt Marsh Trio", path("tagged.opus"))


# ---------------------------------------------------------------- WebP

run("cwebp", "-quiet", "-q", "70", path("blocks_80x60.png"), "-o", path("still_80x60.webp"))
run("cwebp", "-quiet", "-lossless", path("blocks_60x60.png"), "-o", path("still_60x60.webp"))
run("img2webp", "-loop", "0", "-d", "120", path("solid_purple_32x32.png"), path("solid_orange_32x32.png"),
    path("solid_teal_32x32.png"), path("solid_grey_32x32.png"), "-o", path("anim4.webp"))
# A WebP that carries EXIF: take the EXIF block of one of the JPEGs.
exif_bytes = Image.open(path("p_gps.jpg")).info["exif"]
if exif_bytes.startswith(b"Exif\x00\x00"):
    exif_bytes = exif_bytes[6:]
with open(path("tmp.exif"), "wb") as f:
    f.write(exif_bytes)
run("webpmux", "-set", "exif", path("tmp.exif"), path("still_80x60.webp"), "-o", path("exif_80x60.webp"))
os.remove(path("tmp.exif"))


# ---------------------------------------------------------------- PDF

def pdf(name, page_texts, width=200, height=100):
    """A minimal valid PDF, one line of Helvetica text and one marker square per page."""
    objs = []
    n = len(page_texts)
    kids = " ".join(f"{4 + 2 * i} 0 R" for i in range(n))
    objs.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    objs.append(f"<< /Type /Pages /Kids [{kids}] /Count {n} >>".encode())
    objs.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    for i, text in enumerate(page_texts):
        # A black square whose place depends on the page number: page i (from 0)
        # has it at x = 20 + 60 * i, so a check can tell a rendered page apart.
        content = f"BT /F1 14 Tf 20 50 Td ({text}) Tj ET 0 0 0 rg {20 + 60 * i} 10 20 20 re f".encode()
        objs.append(
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {width} {height}] "
            f"/Resources << /Font << /F1 3 0 R >> >> /Contents {5 + 2 * i} 0 R >>".encode())
        objs.append(b"<< /Length %d >>\nstream\n" % len(content) + content + b"\nendstream")
    out = io.BytesIO()
    out.write(b"%PDF-1.7\n")
    offsets = []
    for i, body in enumerate(objs):
        offsets.append(out.tell())
        out.write(b"%d 0 obj\n" % (i + 1) + body + b"\nendobj\n")
    xref = out.tell()
    out.write(b"xref\n0 %d\n" % (len(objs) + 1))
    out.write(b"0000000000 65535 f \n")
    for off in offsets:
        out.write(b"%010d 00000 n \n" % off)
    out.write(b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, xref))
    with open(path(name), "wb") as f:
        f.write(out.getvalue())


pdf("two_pages_a.pdf", ["ALPHA first part", "BRAVO first part"])
pdf("two_pages_b.pdf", ["CHARLIE second part", "DELTA second part"])
pdf("one_page_c.pdf", ["ECHO third part"])
pdf("four_pages.pdf", ["Chapter one Setup", "Chapter two Wiring", "Chapter three Testing", "Chapter four Repair"])
pdf("three_pages.pdf", ["Welcome aboard", "Leave and holidays", "Expenses policy"], width=300, height=150)
# Wide enough for the whole line: pdftotext drops text that runs off the page.
pdf("minutes.pdf", ["Budget approved unanimously", "Next meeting on the ninth"], width=300, height=120)

for f in sorted(os.listdir(OUT)):
    raw = open(path(f), "rb").read()
    print(f"{len(raw):7d} {len(zlib.compress(raw, 9)):7d} {f}")
