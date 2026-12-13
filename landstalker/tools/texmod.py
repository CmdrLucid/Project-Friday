#!/usr/bin/env python3
"""texmod.py ROM OUTDIR [--only KEY,...] [--used]  -- TEXTURE MOD TEMPLATES (user 2026-12-13: a 'Textures' area in the Mod Workshop; HANDOFF NEXT -429).
Landstalker draws every room from 16 x 16 BLOCKS (2 x 2 tiles of 8 x 8, docs/FORMATS.md 'block'); a room's blocks = the PRIMARY list of its block group
(room table entry byte 4 -> BlocksetsGroupsTablePointer $1AF800) followed by one SECONDARY list (entry byte 7 >> 5); the group byte also picks the tileset
(byte 4 & $1F), so a list's pictures are fixed by the group.  One SHEET per list:
  OUTDIR/<key>/<key>.png        the blocks of the list, 16 per row, 16 x 16 pixels each, index = row * 16 + column (empty / unused blocks stay transparent)
  OUTDIR/<key>/<key>_grid.png   the same size, transparent with the block grid and every 4th block index as dots (a helper layer, not read by the game)
  OUTDIR/<key>/info.txt         where the sheet is used (room numbers + names from docs/ROOMS.md) and the rules
key = g<group byte, 2 hex digits>p (primary list) or g<group>s<secondary index> (secondary list).  A modder paints over <key>.png at 1x, 2x or 4x the size
(32 / 64 pixels per block); alpha 0 = the original pixel stays; a block left fully transparent is not replaced.  The game (later: tools/patch_blockrep.py)
reads <key>.png from Mods/textures/<any folder>/ and replaces whole blocks (not 8 x 8 tiles: tiles shared or mirrored between blocks give no conflicts).
Colours: the palette of the FIRST room that uses the sheet (line 0, the room palette; room blocks use only line 0).  --used: only blocks that some room's
map uses are drawn (others transparent).  ROM-derived output: never commit it (the player makes it from his own ROM)."""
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

if __name__ == '__main__': main()
