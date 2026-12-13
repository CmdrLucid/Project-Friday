#!/usr/bin/env python3
"""texmod.py ROM OUTDIR [--only KEY,...] [--used]  -- TEXTURE MOD TEMPLATES (user 2026-12-13: a 'Textures' area in the Mod Workshop; HANDOFF NEXT -429).
Landstalker draws every room from 16 x 16 BLOCKS (2 x 2 tiles of 8 x 8, docs/FORMATS.md 'block'); a room's blocks = the PRIMARY list of its block group
(room table entry byte 4 -> BlocksetsGroupsTablePointer $1AF800) followed by one SECONDARY list (entry byte 7 >> 5); the group byte also picks the tileset
(byte 4 & $1F), so a list's pictures are fixed by the group.  One SHEET per list:
  OUTDIR/<key>/<key>.png        the blocks of the list, 16 per row, 16 x 16 pixels each, index = row * 16 + column (empty / unused blocks stay transparent)
  OUTDIR/<key>/<key>_grid.png   the same size, transparent with the block grid and every 4th block index as dots (a helper layer, not read by the game)
  OUTDIR/<key>/info.txt         where the sheet is used (room numbers + names from docs/ROOMS.md) and the rules
key = g<group byte, 2 hex digits>p (primary list) or g<group>s<secondary index> (secondary list).  A modder paints over <key>.png at 1x, 2x or 4x the size
(32 / 64 pixels per block); alpha 0 = the original pixel stays; a block left fully transparent is not replaced.  The game
reads <key>.png from Mods/textures/<any folder>/ (tools/texmodpack.py at every start -> lang/texmods.dat, tools/patch_texmod.py in the game) and replaces whole blocks (not 8 x 8 tiles: tiles shared or mirrored between blocks give no conflicts).
Colours: the palette of the FIRST room that uses the sheet (line 0, the room palette; room blocks use only line 0).  --used: only blocks that some room's
map uses are drawn (others transparent).
--rooms R1,R2,..: also ROOM SHEETS (see room_sheet) (readable: the blocks as they lie in real rooms): OUTDIR/<key>/areas/<room>_bg.png / <room>_fg.png = the room's background /
  foreground layer with only this list's blocks, each block at its FIRST place only (later places stay transparent, so a block is painted once);
  on a layer the 16 x 16 blocks never overlap (block (x, y): BG tile column 2 (x - y) + 148, FG + 146, row x + y = a brick pattern), so the layer picture
  is a clean template; <room>_view.png = the whole room composed (orientation only); <room>.map = 'layer px py index' per block (the tool that collects a
  painted area sheet back into <key>.png reads it).  Rooms are chosen greedily (most new blocks first, at most 8) until every used block is placed.
ROM-derived output: never commit it (the player makes it from his own ROM)."""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import romgfx, romrender, romroom

def room_names():
    out = {}
    try:
        for l in open(os.path.join(HERE, '..', 'docs', 'ROOMS.md'), encoding='utf-8'):
            p = [q.strip() for q in l.split('|')]
            if len(p) > 4 and p[1].isdigit(): out[int(p[1])] = p[3]
    except OSError: pass
    return out

def lists(rom):
    """{key: dict(addr, rooms[], first room)} for every block list a room uses"""
    tab = struct.unpack('>I', rom[0xA0A00:0xA0A04])[0]; bl = struct.unpack('>I', rom[0x1AF800:0x1AF804])[0]; L = {}
    for room in range(816):
        e = rom[tab + 8 * room: tab + 8 * room + 8]
        if len(e) < 8: break
        try:
            lst = struct.unpack('>I', rom[bl + 4 * e[4]: bl + 4 * e[4] + 4])[0]; sec = e[7] >> 5
            prim = struct.unpack('>I', rom[lst: lst + 4])[0]; secp = struct.unpack('>I', rom[lst + 4 + 4 * sec: lst + 8 + 4 * sec])[0]
        except struct.error: continue
        for key, addr in (('g%02Xp' % e[4], prim), ('g%02Xs%d' % (e[4], sec), secp)):
            d = L.setdefault(key, dict(addr=addr, rooms=[], kind=key[-1] if key.endswith('p') else 's'))
            d['rooms'].append(room)
    return L

def png_rgba(path, w, h, px):
    import zlib
    raw = b''.join(b'\x00' + bytes(px[y * w * 4:(y + 1) * w * 4]) for y in range(h))
    def c(t, d): x = struct.pack('>I', len(d)) + t + d; return x + struct.pack('>I', zlib.crc32(t + d) & 0xFFFFFFFF)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + c(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + c(b'IDAT', zlib.compress(raw, 9)) + c(b'IEND', b''))

def room_sheet(rom, room, out, names, L):
    """ROOM SHEETS (--rooms / --areas): the whole room as the modder sees it, background and foreground layer complete (every place of every block,
    repeats too: a surface is painted as a surface); OUT/rooms/<room>_<NAME>/bg.png, fg.png (16 x 16 blocks in a brick pattern, never overlapping:
    block (x, y) at BG tile column 2 (x - y) + 148, FG + 146, row x + y), view.png (the composed room, orientation only), blocks.map
    ('layer px py key index' per placed block; the collect step takes the first PAINTED place of a block and warns when two places of one block differ)."""
    try: arr = romroom.arrays(romroom.decode(rom, room)); g = romgfx.room_gfx(rom, room)
    except Exception as ex: print("texmod: room %d: %s" % (room, ex)); return set()
    e = g['entry']; kp = 'g%02Xp' % e[4]; ks = 'g%02Xs%d' % (e[4], e[7] >> 5)
    tc = romrender.tile_cache(g['tiles']); pal0 = [0, 0x0CCC] + g['pal0'] + [0]; blocks = g['blocks']; cells = []
    for lay in ('BG', 'FG'):
        for (x, y), v in arr[lay].items():
            if v & 0x3FF and (v & 0x3FF) < len(blocks): cells.append((lay, x, y, v & 0x3FF))
    if not cells: return set()
    def place(c): return (8 * (2 * (c[1] - c[2]) + (148 if c[0] == 'BG' else 146)), 8 * (c[1] + c[2]))
    xs = [place(c)[0] for c in cells]; ys = [place(c)[1] for c in cells]
    X0, Y0 = min(xs) - 16, min(ys) - 16; W, H = max(xs) - X0 + 32, max(ys) - Y0 + 32
    nm = names.get(room, '') or 'ROOM'; dd = os.path.join(out, 'rooms', '%d_%s' % (room, nm)); os.makedirs(dd, exist_ok=True)
    mp = []; got = set()
    for lay in ('BG', 'FG'):
        px = bytearray(W * H * 4)
        for c in cells:
            if c[0] != lay: continue
            bx, by = place(c); bx -= X0; by -= Y0; b = blocks[c[3]]
            key, idx = (kp, c[3]) if c[3] < g['primary'] else (ks, c[3] - g['primary'])
            mp.append('%s %d %d %s %d' % (lay, bx, by, key, idx)); got.add((key, idx))
            for k in range(4):
                w = b[k]; line = (w >> 13) & 3; pix = tc(w & 0x7FF, (w >> 11) & 1, (w >> 12) & 1)
                for yy in range(8):
                    for xx in range(8):
                        ci = pix[yy][xx]
                        if not ci: continue
                        rgb = romrender.md_to_rgb(pal0[ci]) if line == 0 else (255, 0, 255)
                        o = ((by + 8 * (k >> 1) + yy) * W + bx + 8 * (k & 1) + xx) * 4; px[o:o + 4] = bytes((rgb[0], rgb[1], rgb[2], 255))
        png_rgba(os.path.join(dd, lay.lower() + '.png'), W, H, px)
    g2, r2, pa, pb, getpal = romrender.rom_planes(rom, room)
    romrender.png(os.path.join(dd, 'view.png'), W, H, romrender.compose(pa, pb, getpal, X0, Y0, W, H, (0, 0, 0), g2['tiles']))
    with open(os.path.join(dd, 'blocks.map'), 'w') as f: f.write('# layer px py key index: the 16 x 16 block at px, py of bg.png / fg.png is block <index> of sheet <key>\n' + '\n'.join(mp) + '\n')
    with open(os.path.join(dd, 'info.txt'), 'w', encoding='utf-8') as f:
        f.write("Texture template: room %d %s (sheets %s, %s)\n\n" % (room, nm, kp, ks) +
                "bg.png = the background layer, fg.png = the foreground layer (walls, objects drawn over the background), view.png = the room as seen in the game.\n"
                "Paint over bg.png / fg.png (same size, or exactly 2x / 4x).  Transparent = the original stays.  The picture is made of 16 x 16 blocks; the same block\n"
                "appears in many places (a floor, water): the game uses the FIRST place you painted, so paint every place of a block the same way (a warning names\n"
                "the places that differ).  A change applies in every room that uses the block.\n")
    print("texmod: room %d (%s): %d placed blocks, %d different" % (room, nm, len(cells), len(got)), flush=True)
    return got

def main():
    if len(sys.argv) < 3: print(__doc__); sys.exit(1)
    rom = open(sys.argv[1], 'rb').read(); out = sys.argv[2]
    only = None; used_only = '--used' in sys.argv
    if '--only' in sys.argv: only = set(sys.argv[sys.argv.index('--only') + 1].split(','))
    names = room_names(); L = lists(rom); n_done = 0
    for key in sorted(L):
        if only and key not in only: continue
        d = L[key]; room = d['rooms'][0]
        g = romgfx.room_gfx(rom, room); tiles = g['tiles']
        if key.endswith('p'): blocks = g['blocks'][:g['primary']]; base = 0
        else: blocks = g['blocks'][g['primary']:]; base = g['primary']
        used = None
        if used_only:
            used = set()
            for r in d['rooms']:
                try: arr = romroom.arrays(romroom.decode(rom, r)); gg = romgfx.room_gfx(rom, r)
                except Exception: continue
                for lay in ('BG', 'FG'):
                    for v in arr[lay].values():
                        i = (v & 0x3FF) - base
                        if 0 <= i < len(blocks) and (base == 0 or (v & 0x3FF) >= gg['primary']): used.add(i)
        pal0 = [0, 0x0CCC] + g['pal0'] + [0]
        n = len(blocks); rows = (n + 15) // 16; W, H = 256, 16 * rows
        px = bytearray(W * H * 4); grid = bytearray(W * H * 4); tc = romrender.tile_cache(tiles)
        for i, b in enumerate(blocks):
            bx, by = 16 * (i % 16), 16 * (i // 16)
            for gy in range(16):   # the grid helper: block borders + an index dot every 4th block
                for gx in range(16):
                    if gx == 15 or gy == 15: o = ((by + gy) * W + bx + gx) * 4; grid[o:o + 4] = bytes((255, 0, 255, 140))
            if i % 4 == 0:
                o = ((by + 1) * W + bx + 1) * 4; grid[o:o + 4] = bytes((255, 255, 0, 255))
            if used is not None and i not in used: continue
            for k in range(4):
                w = b[k]; t = w & 0x7FF; line = (w >> 13) & 3
                pix = tc(t, (w >> 11) & 1, (w >> 12) & 1)
                for y in range(8):
                    for x in range(8):
                        ci = pix[y][x]
                        if not ci: continue
                        rgb = romrender.md_to_rgb(pal0[ci]) if line == 0 else (255, 0, 255)
                        o = ((by + 8 * (k >> 1) + y) * W + bx + 8 * (k & 1) + x) * 4; px[o:o + 4] = bytes((rgb[0], rgb[1], rgb[2], 255))
        dd = os.path.join(out, key); os.makedirs(dd, exist_ok=True)
        png_rgba(os.path.join(dd, key + '.png'), W, H, px); png_rgba(os.path.join(dd, key + '_grid.png'), W, H, grid)
        rl = d['rooms']
        with open(os.path.join(dd, 'info.txt'), 'w', encoding='utf-8') as f:
            f.write("Texture template %s (%s block list, %d blocks of 16 x 16, 16 per row)\n" % (key, 'primary' if key.endswith('p') else 'secondary', n))
            f.write("Used in %d rooms: %s\n\n" % (len(rl), ', '.join('%d %s' % (r, names.get(r, '')) for r in rl[:40]) + (' ...' if len(rl) > 40 else '')))
            f.write("How to make a texture mod:\n"
                    "1. Paint over %s.png (keep the size, or make it exactly 2x or 4x as big for more detail).\n"
                    "2. Transparent pixels keep the original picture; a block you leave fully transparent is not changed.\n"
                    "3. %s_grid.png is only a helper layer (block borders, a dot every 4th block); the game does not read it.\n"
                    "4. Put %s.png into a folder of your own under Mods/textures/ (e.g. Mods/textures/my_lava/%s.png).\n"
                    "Colours come from room %d; other rooms using this sheet may have other colours.\n" % (key, key, key, key, room))
        n_done += 1; print("texmod: %s: %d blocks, first room %d (%s), %d rooms" % (key, n, room, names.get(room, '?'), len(rl)), flush=True)
    print("texmod: %d sheets -> %s" % (n_done, out))
    if '--rooms' in sys.argv:
        for r in sys.argv[sys.argv.index('--rooms') + 1].split(','): room_sheet(rom, int(r), out, names, L)

if __name__ == '__main__': main()
