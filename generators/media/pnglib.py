"""Deterministic test media for the media case generator."""
import base64
import struct
import zlib


def _chunk(kind, data):
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def make_png(width, height, color_type, pixel):
    """Build a PNG. color_type 2 is RGB, 6 is RGBA, 0 is gray. pixel(x, y) returns the channel bytes."""
    rows = b""
    for y in range(height):
        rows += b"\x00" + b"".join(bytes(pixel(x, y)) for x in range(width))
    header = struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", header) + _chunk(b"IDAT", zlib.compress(rows, 9)) + _chunk(b"IEND", b"")


def _noise():
    state = 12345
    while True:
        state = (state * 1103515245 + 12345) & 0x7FFFFFFF
        yield (state >> 16) & 0xFF


def base_rgb():
    """A 16x12 picture: noisy, and each quadrant has its own tint so turns and flips show."""
    gen = _noise()

    def pixel(x, y):
        n = next(gen) // 3
        tint = [(170, 20, 20), (20, 170, 20), (20, 20, 170), (160, 160, 20)][(x >= 8) + 2 * (y >= 6)]
        return [min(255, c + n) for c in tint]

    return make_png(16, 12, 2, pixel)


def base_rgba():
    """A 16x12 picture with a see-through half."""
    return make_png(16, 12, 6, lambda x, y: [200, 60, 60, 0 if x < 8 else 255])


def base_gray():
    """A 16x12 gray ramp."""
    return make_png(16, 12, 0, lambda x, y: [x * 16])


def wav_header(rate, channels, bits, data_bytes):
    """A 44 byte PCM WAV header for data_bytes of samples."""
    block = channels * bits // 8
    return (b"RIFF" + struct.pack("<I", 36 + data_bytes) + b"WAVEfmt " +
            struct.pack("<IHHIIHH", 16, 1, channels, rate, rate * block, block, bits) +
            b"data" + struct.pack("<I", data_bytes))


def b64(data):
    return base64.b64encode(data).decode()
