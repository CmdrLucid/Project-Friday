#!/usr/bin/env python3
"""wsfont.py Galmuri11.bdf OUT.dat            -- the whole Galmuri 11 font as ONE bitmap table for the Mod Workshop page (MOD_WORKSHOP_PLAN.md 4 + step 2).
   wsfont.py --ttf FONT.ttf SIZE OUT.dat     -- the same table from a TrueType pixel font (test aid for DotGothic16, needs PIL; e.g. ~/Project-Friday-Test/hdvenv/bin/python)

Source: Galmuri 11 by Lee Minseo (SIL Open Font License 1.1, lang/OFL-Galmuri.txt; https://github.com/quiple/galmuri, release v2.40.4: Galmuri11.bdf).
DotGothic16 by Fontworks (SIL OFL 1.1, github.com/google/fonts ofl/dotgothic16).  Our own format, nothing from the ROM:
  'WSF1' + u16 cell height H + u16 baseline row B + u32 count N, then N records sorted by code point:
  u32 code point, u8 advance (px), u8 pad, H big-endian u16 rows (bit $8000 = column 0; row B = the baseline row, rows above = ascent).
Galmuri 11: H 16, B 13 (rows = 13 px above the baseline down to 2 below; capitals and Hangul are 11 high); 41 glyphs taller than 13 px and the 3 wider than 16 are clipped.
The game looks a character up by binary search (core: lk_ws_glyph)."""
import re, struct, sys

def write(out, H, B, glyphs):
    data = b'WSF1' + struct.pack('>HHI', H, B, len(glyphs))
    for cp in sorted(glyphs):
        adv, rows = glyphs[cp]
        data += struct.pack('>IBB', cp, min(adv, 255), 0) + b''.join(struct.pack('>H', r) for r in rows)
    open(out, 'wb').write(data)
    print('wsfont: %d glyphs, cell %d rows, baseline %d -> %s (%d bytes)' % (len(glyphs), H, B, out, len(data)))

def from_bdf(bdf, out, H=16, B=13):
    t = open(bdf, encoding='latin-1').read(); g = {}; clipped = 0
    for m in re.finditer(r'ENCODING (\d+)\n(.*?)ENDCHAR', t, re.S):
        cp = int(m.group(1)); b = m.group(2)
        if cp < 32: continue
        w, h, xo, yo = map(int, re.search(r'BBX (-?\d+) (-?\d+) (-?\d+) (-?\d+)', b).groups())
        adv = int(re.search(r'DWIDTH (\d+)', b).group(1))
        rows = re.search(r'BITMAP\n(.*)', b, re.S).group(1).split(); r = [0] * H
        top = B - (yo + h - 1)                      # cell row of the glyph's first bitmap row
        for i, hexrow in enumerate(rows):
            y = top + i; v = int(hexrow, 16); n = len(hexrow) * 4
            for x in range(w):
                if v >> (n - 1 - x) & 1:
                    if 0 <= y < H and 0 <= x + xo < 16: r[y] |= 0x8000 >> (x + xo)
                    else: clipped += 1
        g[cp] = (adv, r)
    if clipped: print('wsfont: %d pixels outside the cell (clipped)' % clipped)
    write(out, H, B, g)

def from_ttf(ttf, size, out, pitch=61.8):
    """a dot font drawn as squares on a grid of `pitch` font units (DotGothic16: 61.8 of 1000, i.e. NOT exactly em / 16): drawn 8x larger without
    smoothing, then every 8 x 8 block = one pixel (majority), the block phase chosen by the sharpest result over sample letters"""
    from PIL import Image, ImageDraw, ImageFont
    from fontTools.ttLib import TTFont
    t = TTFont(ttf); upem = t['head'].unitsPerEm; K = 8; f = ImageFont.truetype(ttf, upem / pitch * K); asc = int(round(t['hhea'].ascent / pitch))
    H = 16; B = min(asc - 3, H - 1)
    def big(ch):
        im = Image.new('L', ((H + 4) * K, (H + 6) * K), 0); d = ImageDraw.Draw(im); d.fontmode = '1'; d.text((0, 0), ch, font=f, fill=255); return im
    def cells(im, px, py):
        import numpy as np
        a = np.asarray(im, dtype=np.float32)[py:, px:] / 255.0; h, w = a.shape[0] // K, a.shape[1] // K
        return a[:h * K, :w * K].reshape(h, K, w, K).mean(axis=(1, 3))
    best = None
    for px in range(K):
        for py in range(K):
            sc = sum(float(abs(cells(big(ch), px, py) - 0.5).sum()) for ch in 'をあ漢A')
            if best is None or sc > best[0]: best = (sc, px, py)
    _, px, py = best; print('wsfont: phase', px, py)
    top = max(0, asc - B - 1); g = {}
    for cp in sorted(t.getBestCmap()):
        if cp < 32: continue
        cl = cells(big(chr(cp)), px, py); r = [0] * H
        for y in range(H):
            for x in range(16):
                yy = y + top
                if yy < cl.shape[0] and x < cl.shape[1] and cl[yy, x] > 0.5: r[y] |= 0x8000 >> x
        g[cp] = (int(round(f.getlength(chr(cp)) / K)), r)
    write(out, H, B, g)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '--ttf': from_ttf(a[1], int(a[2]), a[3])
    elif len(a) == 2: from_bdf(a[0], a[1])
    else: print(__doc__); sys.exit(1)
