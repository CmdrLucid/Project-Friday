#!/usr/bin/env python3
"""ownroom_export.py -- an own room file (roomkit/rooms/*.json) -> the binary room the game loads (LK_OWNROOM, tools/patch_ownroom.py).

Room editor plan step 1 (docs/ROOM_EDITOR_PLAN.md 'Room editor in the Mod Workshop', 2026-12-09): the own room gets its OWN room number
(816..1023); a TEMPLATE room (original) lends its tileset / palette / music for now; the game loads the height map (collision) and the own
renderer draws this file's picture (tools/patch_ownroom.py, LK_OWNROOM v2).
The file is built from the player's ROM (roomvillage.compose: terrain set + stairs + library elements); it is ROM-derived: never into git,
it lives in ~/Project-Friday-Test/lktest/... (tests) or later in the player's own Mods folder.

Height map words (the game's g_HeightMap $FFD192 format, FORMATS): bits 8..11 = floor height, $4000 = blocked, low byte = floor type.
  * terrain + stair steps: their height (roomstairs.paint), floor type 0;
  * element footprints (elements.json 'footprint', words of the source room): height relative to the element's source ground, put on
    the terrain height of its anchor cell, blocked flag kept, floor type dropped (the big tree's door cell is a warp in the source);
  * stairs: cells beside the steps that are blocked in the source stair (railings) are blocked here too;
  * outside the room: $4000.
Picture: RGB in the own renderer's image coordinates (U = BG-relative x + 1184, V = BG-relative y + 192; BG block (X, Y) starts at
U = 16 (X - Y) + 1184, V = 8 (X + Y)); per pixel the surface cell (x, y, height) it shows (terrain: ray cast, element: anchor) for the
occlusion of figures (z16 = 16 x the height of the 3D point the pixel shows, roomvillage.compose); black pixels with no z = nothing.

File (big endian): 'LKRM', u16 version 4, u16 room number (816..1023), u16 template room, u16 picture W, u16 picture H, i16 U0, i16 V0, u8 start x, u8 start y,
u8 start height, u8 0 (start = room file cell), then 74 x 74 u16 height map words in RAM order (row y, column x = room file cell + 12), W x H x 3 RGB, W x H x i16 z16 (-32768 = none), u8 number of exits,
per exit u8 x, u8 y (game cells = file cell + 12), u16 target room, u8 target x, u8 target y (game cells).
Exits (room file 'exits': [{"at": [x, y], "dir": "NE" | "SE" | "SW" | "NW" | "door", "to": ROOM, "to_at": [x, y]}], to_at in the TARGET's
game cells, own target rooms' file cells + 12): NE / SE / SW / NW = an edge exit as in the original (door cell type 1..4, a corridor cell
$21xx and the warp cell $2106 two cells further out, where the warp list entry sits); 'door' = the cell itself is a type 6 door; the warp list (WarpTbl $FF1218, filled by tools/patch_ownroom.py instead of LoadAllWarps $009EF8).
Use:  python3 tools/ownroom_export.py ROM ROOM.json OUT.lkroom [--room N] [--template T] [--png OUT.png]"""
import sys, os, json, struct, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roomvillage, roomkit, romroom, romrender

def export(rom, spec, room, tpl):
    cellmap = {}
    W, H, rgb, (x0, y0), info = roomvillage.compose(rom, spec, cellmap)
    hm = {c: (h & 15) << 8 for c, h in info['hm'].items()}
    Hf = info['H']; RW, RH = info['size']
    lib = roomkit.lib_load()
    items = [(p['el'], tuple(p['at'])) for p in spec.get('place', [])]
    for f in spec.get('forest', []):
        X0, Y0, X1, Y1 = f['rect']; st = f.get('step', 1)
        items += [(f.get('el', 'pine'), (x, y)) for y in range(Y0, Y1 + 1, st) for x in range(X0, X1 + 1, st)]
    for name, (ax, ay) in items:
        el = lib[name]; g = roomkit.src_ground(rom, el); base = Hf((ax, ay))
        for dx, dy, w in el.get('footprint', []):
            c = (ax + dx, ay + dy)
            if c not in hm: continue
            h = max(((w >> 8) & 15) - g, 0) + base
            hm[c] = (w & 0xF000) | (min(h, 15) << 8)
    sets = json.load(open(os.path.join(roomvillage.T.KIT, 'sets', spec.get('set', 'destel_terrace') + '.json'))).get('stairs', {})
    for tx, ty, top, name in spec.get('stairs', []):
        v = sets[name]; a = romroom.arrays(romroom.decode(rom, v['room']))['HM']; fx, fy = v['first_step']
        for dx in (-1, 2):
            for dy in (0, 1, 2):
                sw = a.get((fx + dx, fy + dy), 0); c = (tx + dx, ty + dy)
                if c in hm and sw & 0x4000: hm[c] = 0x4000 | (min(Hf((tx, ty + dy)) + 2, 15) << 8)
    FT = {'NE': 1, 'SE': 2, 'SW': 3, 'NW': 4, 'door': 6}
    for e in spec.get('exits', []):                              # door floor type on the exit cell
        c = tuple(e['at']); assert c in hm and not hm[c] & 0x4000, 'exit %s is not a free floor cell' % (c,)
        hm[c] = (hm[c] & 0xFF00) | FT[e.get('dir', 'door')]
        d = {'NE': (0, -1), 'SE': (1, 0), 'SW': (0, 1), 'NW': (-1, 0)}.get(e.get('dir'))
        if d:                                                     # an edge exit as the original builds it (Destel 726 front edge to 482, V 2026-12-09):
            h8 = hm[c] & 0x0F00                                   # door cell (type 1..4: the walk-out runs that way once Nigel is near its far edge),
            n1 = (c[0] + d[0], c[1] + d[1]); n2 = (c[0] + 2 * d[0], c[1] + 2 * d[1])   # then a corridor cell ($21xx: blocked for NPCs only) and the
            hm[n1] = 0x2100 | h8; hm[n2] = 0x2106 | h8               # warp cell ($2106: type 6 door) where the warp list entry sits
            e['_warp'] = n2
    st = spec.get('start')
    if not st:                                                   # default: the cell nearest the room's front centre with 2 free cells all around
        free = lambda c: c in hm and not hm[c] & 0xF000
        cand = [(abs(x - RW // 2) + (RH - 1 - y), (x, y)) for (x, y) in hm if all(free((x + i, y + j)) for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2))]
        st = list(min(cand)[1])
    sx, sy = st; sh = (hm[(sx, sy)] >> 8) & 15
    out = bytearray(b'LKRM' + struct.pack('>HHHHHhhBBBB', 4, room, tpl, W, H, x0 + 1184, y0 + 192, sx, sy, sh, 0))
    for y in range(74):                                          # RAM index = game cell = room file cell + 12 (FORMATS: the ROM stream's height map lands 12 cells in)
        for x in range(74): out += struct.pack('>H', hm.get((x - 12, y - 12), 0x4000))
    out += rgb
    zm = [-32768] * (W * H)
    for i, z in cellmap.items(): zm[i] = max(-32767, min(32767, z))
    out += struct.pack('>%dh' % (W * H), *zm)
    ex = spec.get('exits', [])
    assert len(ex) <= 32, 'at most 32 exits per room (the game\'s warp list)'
    out += bytes((len(ex),))
    for e in ex: w = e.get('_warp', e['at']); out += struct.pack('>BBHBB', w[0] + 12, w[1] + 12, e['to'], e['to_at'][0], e['to_at'][1])
    return bytes(out), (W, H, rgb), hm, (sx, sy, sh)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('rom'); ap.add_argument('roomfile'); ap.add_argument('out')
    ap.add_argument('--room', type=int, default=900, help='own room number 816..1023 (default 900)')
    ap.add_argument('--template', type=int, default=726, help='original room that lends tileset / palette / music (default 726 Destel, tileset 7)')
    ap.add_argument('--png', help='also write the picture')
    a = ap.parse_args()
    rom = open(a.rom, 'rb').read(); spec = json.load(open(a.roomfile))
    print('ownroom_export: composing the picture (about 1 to 2 minutes) ...', flush=True)
    assert 816 <= a.room <= 1023 and 0 <= a.template <= 815, 'room 816..1023, template 0..815'
    data, (W, H, rgb), hm, start = export(rom, spec, a.room, a.template)
    open(a.out, 'wb').write(data)
    if a.png: romrender.png(a.png, W, H, rgb)
    nb = sum(1 for w in hm.values() if w & 0x4000)
    print('ownroom_export: %s: room %d (template %d), picture %d x %d, %d floor cells (%d blocked), start cell %d,%d height %d (LANDSTALKER_WARP=%d:%d.08,%d.08), %d bytes'
          % (a.out, a.room, a.template, W, H, len(hm), nb, start[0], start[1], start[2], a.room, start[0] + 12, start[1] + 12, len(data)))
