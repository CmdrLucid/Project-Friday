#!/usr/bin/env python3
"""PNG helper for isomap_render (which writes stored, uncompressed PNGs): compress one in place, or write a smaller copy.

usage: isomap_png.py IN.PNG [OUT.PNG MAXSIDE]
  IN only: recompress IN with zlib (same pixels).
  OUT MAXSIDE: OUT = IN box-averaged down by a whole factor so neither side is over MAXSIDE (for looking at a whole map; the
  pictures themselves stay pixel-exact)."""
import struct, sys, zlib


def read(path):
    d = open(path, "rb").read()
    assert d[:8] == b"\x89PNG\r\n\x1a\n"
    i, idat, w, h = 8, b"", 0, 0
    while i < len(d):
        n = struct.unpack(">I", d[i:i + 4])[0]
        t = d[i + 4:i + 8]
        if t == b"IHDR":
            w, h = struct.unpack(">II", d[i + 8:i + 16])
        elif t == b"IDAT":
            idat += d[i + 8:i + 8 + n]
        i += 12 + n
    raw = zlib.decompress(idat)
    return w, h, raw


def write(path, w, h, raw):
    def chunk(t, b):
        return struct.pack(">I", len(b)) + t + b + struct.pack(">I", zlib.crc32(t + b) & 0xFFFFFFFF)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) +
                           chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def main():
    w, h, raw = read(sys.argv[1])
    if len(sys.argv) < 4:
        write(sys.argv[1], w, h, raw)
        return
    side = int(sys.argv[3])
    f = max(1, -(-max(w, h) // side))
    W, H = w // f, h // f
    stride = 3 * w + 1
    rows = []
    for Y in range(H):
        acc = [0] * (3 * W)
        for dy in range(f):
            r = raw[(Y * f + dy) * stride + 1:(Y * f + dy + 1) * stride]
            for X in range(W):
                o = 3 * X * f
                for dx in range(f):
                    p = o + 3 * dx
                    acc[3 * X] += r[p]; acc[3 * X + 1] += r[p + 1]; acc[3 * X + 2] += r[p + 2]
        rows.append(b"\0" + bytes(v // (f * f) for v in acc))
    write(sys.argv[2], W, H, b"".join(rows))
    print("%s: %d x %d (1/%d of %d x %d)" % (sys.argv[2], W, H, f, w, h))


if __name__ == "__main__":
    main()
