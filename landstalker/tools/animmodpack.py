#!/usr/bin/env python3
"""animmodpack.py OUT_LANG [MODS_DIR [ROM]]  -- ANIMATION MODS, the collect step (2026-12-17, user: a Mod Workshop tab 'Animations', first entry
'Nigel - Sprint' from his own sheet, more animations later as entries of the same list).
Reads the sheet of every replaceable animation of ANIMS from <mods>/animations/<id>.png and writes OUT_LANG/animmods.dat for the game
(tools/patch_animmod.py reads it at the first use; tools/modlayer.py sync runs this at every start).  No sheet = the file is removed (the game is
bit exact then).  Keep ANIMS in step with the table lk_an_cat of tools/patch_animmod.py (the game lists the entries even without a sheet).

SHEET: one PNG per animation, ROWS x COLS frames of FW x FH pixels, frame (row r, column c) at (c * FW, r * FH); row 0 = the front view (Nigel
running towards the camera), row 1 = the back view; the game mirrors a row for the other two directions exactly like its own frames.  Background
magenta (255, 0, 255) or alpha 0 = transparent.  Colours = Nigel's palette line 2 (DefaultPlayerPal):
  * a PALETTE PNG (8 bit, colour type 3): the palette index IS the colour number (1..15; 0 = transparent), so equipment colours (armour 11 / 12,
    sword 13 / 14) and fades follow the game; indices above 15 are refused;
  * an RGB / RGBA PNG: every colour goes to the nearest of the player palette's colours 1..10 and 15 (read from the ROM; armour / sword entries
    11..14 change with the equipment and are left out); without the ROM argument such a sheet is skipped.
Foot point: frame pixel (AX, AY) of ANIMS = the figure's ground point (measured 2026-12-17 on the game's walk frames, tools/romsprite.py: walk
pixels reach x -16 .. +14, y -39 .. +7 around the anchor; the user's sheet: x 1..30, y 0..43 -> AX 16, AY 36 puts both foot ranges on y +2 .. +7).
BOOT MASK (Boot Colors option, tools/patch_bootcol.py): 4-connected areas of the four browns (colours 8 / 3 / 4 / 5) whose centre lies in the
lowest 30 % of the frame's figure and that have at least 20 pixels = boots (the rule patch_bootcol uses for the game's own poses, without its
hand-picked seeds); stored as bit 4 of the pixel byte.

animmods.dat (little endian): 'LKAN' u8 version 1, u8 count, 2 bytes 0; then per animation: 24 bytes id (ASCII, zero padded), u8 flags (bit 0 =
switched off: <mods>/switches.json "animations": {"<id>": false}), u8 rows, u8 cols, u8 frame width, u8 frame height, u8 AX, u8 AY, u8 0,
16 x 3 bytes RGB (the sheet's colours per colour number, for the workshop preview), then rows * FH * cols * FW bytes, row by row over the whole
sheet: bits 0..3 = colour number (0 = transparent), bit 4 = boot pixel.
SAFETY (files come from mods): only <mods>/animations/<id>.png of the known ids (real paths, no links that lead out), at most 4 MB, the exact
sheet size; nothing else is read."""
import json, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import texmodpack

# id, rows, cols, frame w, frame h, foot point x, y  (the workshop's name / help text live in tools/patch_animmod.py lk_an_cat)
ANIMS = [("nigel_sprint", 2, 8, 32, 48, 16, 36)]
MAXSIZE = 4 << 20
DEFAULT_PLAYER_PAL = 0x901C   # DefaultPlayerPal: 16 words = palette line 2 (tools/romsprite.py)
MAGENTA = (255, 0, 255)
BOOT = (8, 3, 4, 5)


def md_rgb(w):
    """a Mega Drive colour word -> RGB (levels 0, 36, 72 .. 255 like the sheets painted for it)"""
    L = [0, 36, 73, 109, 146, 182, 219, 255]
    return (L[(w >> 1) & 7], L[(w >> 5) & 7], L[(w >> 9) & 7])


def rom_palette(rom):
    if not rom: return None
    try: d = open(rom, 'rb').read(DEFAULT_PLAYER_PAL + 32)
    except OSError: return None
    if len(d) < DEFAULT_PLAYER_PAL + 32: return None
    return [md_rgb(v) for v in struct.unpack('>16H', d[DEFAULT_PLAYER_PAL:DEFAULT_PLAYER_PAL + 32])]


def switches(mods):
    try:
        d = json.load(open(os.path.join(mods, 'switches.json'), encoding='utf-8-sig'))
        a = d.get('animations') if isinstance(d, dict) else None
        return a if isinstance(a, dict) else {}
    except (OSError, ValueError): return {}


def boot_mask(px, w, h, fw, fh):
    """bit 4 on the boot pixels of every frame (see the module text)"""
    out = bytearray(px)
    for fy0 in range(0, h, fh):
        for fx0 in range(0, w, fw):
            ys = [y for y in range(fh) for x in range(fw) if px[(fy0 + y) * w + fx0 + x]]
            if not ys: continue
            top, bot = min(ys), max(ys); lim = bot - (bot - top + 1) * 0.30
            seen = set()
            for y in range(fh):
                for x in range(fw):
                    if (x, y) in seen or px[(fy0 + y) * w + fx0 + x] not in BOOT: continue
                    area = []; st = [(x, y)]; seen.add((x, y))
                    while st:
                        cx, cy = st.pop(); area.append((cx, cy))
                        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                            if 0 <= nx < fw and 0 <= ny < fh and (nx, ny) not in seen and px[(fy0 + ny) * w + fx0 + nx] in BOOT:
                                seen.add((nx, ny)); st.append((nx, ny))
                    if len(area) >= 20 and sum(a[1] for a in area) / len(area) > lim:
                        for ax, ay in area: out[(fy0 + ay) * w + fx0 + ax] |= 0x10
    return bytes(out)


def sheet(path, rows, cols, fw, fh, rpal):
    """-> (colour numbers bytes, 16 RGB) or raises ValueError"""
    w, h, ct, raw, plte, trns = texmodpack.png_decode(path)
    if (w, h) != (cols * fw, rows * fh): raise ValueError('size %d x %d, the sheet must be %d x %d (%d rows x %d frames of %d x %d)' % (w, h, cols * fw, rows * fh, rows, cols, fw, fh))
    px = bytearray(w * h); pal = [(0, 0, 0)] * 16
    if ct == 3:
        for i in range(min(16, len(plte) // 3)): pal[i] = tuple(plte[3 * i:3 * i + 3])
        for i in range(w * h):
            k = raw[i]
            if k == 0 or (k < len(trns) and trns[k] < 128) or tuple(plte[3 * k:3 * k + 3]) == MAGENTA: continue
            if k > 15: raise ValueError('palette index %d at %d,%d: only Nigel\'s colours 1..15 (palette line 2) can be shown' % (k, i % w, i // w))
            px[i] = k
        if rpal:
            used = sorted(set(px) - {0}); diff = [k for k in used if max(abs(a - b) for a, b in zip(pal[k], rpal[k])) > 20]
            if diff: print('animmodpack: %s: colours %s differ from Nigel\'s palette (the game shows its own colours there)' % (path, diff))
    else:
        if not rpal: raise ValueError('an RGB sheet needs the ROM (Nigel\'s colours); save it as a palette PNG instead')
        rgba = texmodpack.png_rgba(w, h, ct, raw, plte, trns); cache = {}
        cand = [k for k in range(1, 16) if k <= 10 or k == 15]
        for i in range(w * h):
            r, g, b, a = rgba[4 * i:4 * i + 4]
            if a < 128 or (r, g, b) == MAGENTA: continue
            k = cache.get((r, g, b))
            if k is None: k = cache[(r, g, b)] = min(cand, key=lambda c: sum((x - y) ** 2 for x, y in zip((r, g, b), rpal[c])))
            px[i] = k
        pal = list(rpal)
    return bytes(px), pal


def collect(mods, rom=None):
    root = os.path.join(mods, 'animations'); real = os.path.realpath(root); rpal = rom_palette(rom); sw = switches(mods); got = []
    for aid, rows, cols, fw, fh, ax, ay in ANIMS:
        p = os.path.join(root, aid + '.png')
        if not os.path.isfile(p): continue
        rp = os.path.realpath(p)
        if not rp.startswith(real + os.sep): print('animmodpack: %s leads out of the animations folder (skipped)' % p); continue
        if os.path.getsize(rp) > MAXSIZE: print('animmodpack: %s is larger than 4 MB (skipped)' % p); continue
        try: px, pal = sheet(rp, rows, cols, fw, fh, rpal)
        except (ValueError, OSError, struct.error) as e: print('animmodpack: %s: %s (skipped)' % (p, e)); continue
        if not any(px): print('animmodpack: %s is empty (skipped)' % p); continue
        px = boot_mask(px, cols * fw, rows * fh, fw, fh)
        off = sw.get(aid, True) is False
        got.append((aid, rows, cols, fw, fh, ax, ay, off, pal, px))
        print('animmodpack: %s: %d x %d frames, %d pixels, %d boot pixels%s' % (aid, rows, cols, sum(1 for v in px if v), sum(1 for v in px if v & 0x10), ' (switched off)' if off else ''))
    return got


def main():
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help'): sys.exit(__doc__)
    out = os.path.join(a[0], 'animmods.dat')
    mods = a[1] if len(a) > 1 else (os.environ.get('LANDSTALKER_MODS') or os.path.join(HERE, '..', 'Mods'))
    got = collect(mods, a[2] if len(a) > 2 else None)
    if not got:
        if os.path.isfile(out): os.remove(out); print('animmodpack: no animation mods (%s removed)' % out)
        return 0
    b = bytearray(b'LKAN' + bytes((1, len(got), 0, 0)))
    for aid, rows, cols, fw, fh, ax, ay, off, pal, px in got:
        b += aid.encode('ascii')[:23].ljust(24, b'\0') + bytes((1 if off else 0, rows, cols, fw, fh, ax, ay, 0))
        for c in pal[:16]: b += bytes(c)
        b += px
    try:
        old = open(out, 'rb').read()
    except OSError: old = None
    if old != bytes(b):
        os.makedirs(a[0], exist_ok=True); tmp = out + '.tmp'
        with open(tmp, 'wb') as f: f.write(b)
        os.replace(tmp, out); print('animmodpack: %s written (%d animation(s), %d bytes)' % (out, len(got), len(b)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
