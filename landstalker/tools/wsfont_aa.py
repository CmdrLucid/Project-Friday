#!/usr/bin/env python3
"""wsfont_aa.py OUT_DIR  -- the SMOOTH (anti-aliased) font of the room editor page (look A2, user 2026-12-11: 'weg von der Pixelschrift, damit es
uebersichtlicher wird'): lang/ws_aa<S>.dat for the workshop scales S = 1..4 (device pixels per logical pixel; tools/modws/modws.c lk_ws_sc).
Needs PIL (~/Project-Friday-Test/hdvenv/bin/python3) and the fonts below; run once by hand, the tables are committed like lang/ws_galmuri11.dat.

Sources (SIL Open Font License 1.1): Noto Sans Medium (Latin, Cyrillic, punctuation; lang/OFL-NotoSans.txt) and Noto Sans CJK Medium
(kana, Hangul, CJK punctuation; lang/OFL-NotoSansCJK.txt).  Glyphs: ASCII, Latin-1, Latin Extended-A, Cyrillic, general punctuation, arrows /
triangles, kana, the 2350 Hangul of KS X 1001 + every Hangul in tools/modws/ui.json; anything else falls back to Galmuri 11 (pixel).
Our own format, nothing from the ROM:
  'WSA1' + u16 scale S + u16 em (device px) + u16 asc (device px from the cell top = logical text top to the baseline) + u32 count N + u16 0,
  then N index entries (u32 code point, u32 offset of its record from the file start), sorted by code point,
  record: u16 advance (1/16 device px), s16 x offset, s16 y offset (device px from the cell top), u8 w, u8 h, then w * h alpha values,
  4 bit, two per byte (high nibble first), rows padded to whole bytes."""
import json, os, struct, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
LATIN = '/usr/share/fonts/noto/NotoSans-Medium.ttf'
CJK = '/usr/share/fonts/noto-cjk/NotoSansCJK-Medium.ttc'   # face 0 = JP (kana shapes); its Hangul are the same glyphs
EM = 10.5      # logical px per em: capitals ~7.6 logical px, about the Galmuri layout's 6 px per character
TOP = 1.0      # logical px from the cell top (the text y of ws_text = top of the capitals) ... the capitals start here

def charset():
    cps = set(range(0x20, 0x7F)) | set(range(0xA0, 0x180)) | set(range(0x400, 0x460)) | {0x490, 0x491}
    cps |= set(range(0x2010, 0x2028)) | set(range(0x2030, 0x203B)) | {0x20AC, 0x2122} | set(range(0x2190, 0x2194)) | {0x25B2, 0x25B6, 0x25BC, 0x25C0, 0x25CF, 0x25CB, 0x2715, 0x2713}
    cps |= set(range(0x3000, 0x3040)) | set(range(0x3041, 0x3097)) | set(range(0x309B, 0x3100)) | set(range(0xFF01, 0xFF5F))
    for b1 in range(0xB0, 0xC9):   # KS X 1001 Hangul syllables (EUC-KR rows B0..C8)
        for b2 in range(0xA1, 0xFF):
            try: cps.add(ord(bytes([b1, b2]).decode('euc-kr')))
            except UnicodeDecodeError: pass
    for e in json.load(open(os.path.join(HERE, 'modws', 'ui.json'), encoding='utf-8')).values():
        if isinstance(e, dict):
            for v in e.values(): cps |= {ord(c) for c in v if 0xAC00 <= ord(c) <= 0xD7A3}
    return sorted(cps)

def build(S, out):
    em = round(EM * S); fl = ImageFont.truetype(LATIN, em); fc = ImageFont.truetype(CJK, em, index=0)
    asc = round((TOP + 0.735 * EM) * S)   # Noto capitals are 0.714 em high
    recs = []
    for cp in charset():
        ch = chr(cp); f = fc if cp >= 0x3000 or 0xAC00 <= cp <= 0xD7A3 else fl
        try: adv = f.getlength(ch)
        except Exception: continue
        if f is fl and cp >= 0x3000: continue
        if f is fc and not fc.getmask(ch).getbbox() and ch.strip(): continue
        W = int(adv) + em * 2; H = em * 3; im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
        ox, oy = em // 2, em; d.text((ox, oy + asc), ch, font=f, fill=255, anchor='ls')
        bb = im.getbbox()
        if bb: x0, y0, x1, y1 = bb; g = im.crop(bb); w, h = g.size
        else: x0 = y0 = ox; w = h = 0; g = None
        if w > 255 or h > 255: continue
        px = list(g.getdata()) if g else []
        data = bytearray()
        for r in range(h):
            row = [min(15, (v + 8) // 17) for v in px[r * w:(r + 1) * w]]
            if len(row) % 2: row.append(0)
            data += bytes((row[i] << 4) | row[i + 1] for i in range(0, len(row), 2))
        recs.append((cp, struct.pack('<HhhBB', int(round(adv * 16)), x0 - ox, y0 - oy, w, h) + bytes(data)))
    head = b'WSA1' + struct.pack('<HHHIH', S, em, asc, len(recs), 0); off = len(head) + 8 * len(recs); idx = b''; body = b''
    for cp, r in recs: idx += struct.pack('<II', cp, off + len(body)); body += r
    open(out, 'wb').write(head + idx + body)
    print('wsfont_aa: scale %d, em %d px: %d glyphs -> %s (%d KB)' % (S, em, len(recs), out, (len(head) + len(idx) + len(body)) // 1024))

if __name__ == '__main__':
    od = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'lang')
    for S in (1, 2, 3, 4): build(S, os.path.join(od, 'ws_aa%d.dat' % S))
