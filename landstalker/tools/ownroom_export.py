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
  * stairs: (until 2026-12-09: cells beside the steps that are blocked in the source stair (railings) were blocked here too; RAILS = False now);
  * outside the room: $4000.
Picture: RGB in the own renderer's image coordinates (U = BG-relative x + 1184, V = BG-relative y + 192; BG block (X, Y) starts at
U = 16 (X - Y) + 1184, V = 8 (X + Y)); per pixel the surface cell (x, y, height) it shows (terrain: ray cast, element: anchor) for the
occlusion of figures (z16 = 16 x the height of the 3D point the pixel shows, roomvillage.compose); black pixels with no z = nothing.

File (big endian): 'LKRM', u16 version 7, u16 room number (816..1023), u16 template room, u16 picture W, u16 picture H, i16 U0, i16 V0, u8 start x, u8 start y,
u8 start height, u8 0 (start = room file cell), then 74 x 74 u16 height map words in RAM order (row y, column x = room file cell + 12), W x H x 3 RGB, W x H x i16 z16 (-32768 = none), u8 number of exits,
per exit u8 x, u8 y (game cells = file cell + 12), u16 target room, u8 target x, u8 target y (game cells),
u16 number of plant light models, per model u8 model (index in the sorted data/plants.json models), i16 x * 4, i16 y * 4, i16 z (world units).
u32 length + this room's light corrections and moved element meshes ('plantcells' + 'mesh' ops) in the light data file format of
'patch_lights.py --data-bin' (little endian inside; the game appends them to its own tables while the room is loaded).
--lightdata BIN (old test aid): all rooms + this one as one LANDSTALKER_LIGHTDATA file.
Exits (room file 'exits': [{"at": [x, y], "dir": "NE" | "SE" | "SW" | "NW" | "door", "width": n, "look": set exit look, "to": ROOM,
"to_at": [x, y]}] (roomstairs.exit_cells; the look = the source exit's picture copied onto the exit cells), to_at in the TARGET's
game cells, own target rooms' file cells + 12): NE / SE / SW / NW = an edge exit as in the original (door cell type 1..4, a corridor cell
$21xx and the warp cell $2106 two cells further out, where the warp list entry sits); 'door' = the cell itself is a type 6 door; the warp list (WarpTbl $FF1218, filled by tools/patch_ownroom.py instead of LoadAllWarps $009EF8).
Use:  python3 tools/ownroom_export.py ROM ROOM.json OUT.lkroom [--room N] [--template T] [--png OUT.png]"""
import sys, os, json, struct, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roomvillage, roomkit, romroom, romrender

OBJDIR = [None]
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')

def light_parts(spec, Hf, room, objdir):
    """light shapes of the placed elements (elements.json 'light'): plant model instances [model, x, y, z] (world units, like data/plants.json)
    and light correction ops for the room (data/light_proxies.json format: 'mesh' = the element's measured model, moved; 'plantcells' = its
    collision cells are a plant's ground, not a box); mesh OBJ files are written moved into objdir (absolute paths in the ops)"""
    lib = roomkit.lib_load(); plants, ops, done = [], [], {}
    items = [(p['el'], tuple(p['at'])) for p in spec.get('place', [])]
    for f in spec.get('forest', []):
        X0, Y0, X1, Y1 = f['rect']; st = f.get('step', 1)
        items += [(f.get('el', 'pine'), (x, y)) for y in range(Y0, Y1 + 1, st) for x in range(X0, X1 + 1, st)]
    for name, (ax, ay) in items:
        L = lib[name].get('light')
        if not L: continue
        h = Hf((ax, ay)); gx, gy = ax + 12, ay + 12
        if h is None: continue                                   # on a hole
        for m, ox, oy, oz in L.get('plants', []): plants.append((m, gx * 16 + ox, gy * 16 + oy, h * 16 + oz))
        if L.get('plantcells'): ops.append({'op': 'plantcells', 'cells': [gx, gy, gx, gy]})
        if L.get('flat'):                                        # no light model yet: its cells cast / carry no shape (no automatic box)
            fx = [gx + dx for dx, dy, w in lib[name].get('footprint', [[0, 0, 0]])]; fy = [gy + dy for dx, dy, w in lib[name].get('footprint', [[0, 0, 0]])]
            ops.append({'op': 'flat', 'cells': [min(fx), min(fy), max(fx), max(fy)]})
            ops.append({'op': 'ground', 'cells': [min(fx), min(fy), max(fx), max(fy), h * 16], 'replace': True})   # the light sees them at the floor height (no terrace shadow)
        M = L.get('mesh')
        if M:
            dx, dy, dz = (gx - M['src_cell'][0]) * 16, (gy - M['src_cell'][1]) * 16, h * 16 - M['src_z']
            key = (M['file'], dx, dy, dz)
            if key not in done:
                os.makedirs(objdir, exist_ok=True)
                fn = os.path.join(objdir, '%s_%d_%d_%d.obj' % (os.path.basename(M['file'])[:-4], dx, dy, dz))
                with open(os.path.join(DATA, M['file'])) as fi, open(fn, 'w') as fo:
                    fo.write('# moved copy of data/%s for own room %d (tools/ownroom_export.py; ROM-free, test folder only)\n' % (M['file'], room))
                    for l in fi:
                        if l.startswith('v '):
                            x, y, z = map(float, l.split()[1:4]); fo.write('v %.3f %.3f %.3f\n' % (x + dx, y + dy, z + dz))
                        elif not l.startswith('#'): fo.write(l)
                done[key] = fn
            c = M['cells']; op = {'op': 'mesh', 'cells': [c[0] + dx // 16, c[1] + dy // 16, c[2] + dx // 16, c[3] + dy // 16], 'file': done[key], 'surface': True}
            if 'floor' in M: op['floor'] = M['floor'] + dz
            if M.get('air'): op['air'] = True
            ops.append(op)
    return plants, ops

def light_blob(room, lops, tmpdir):
    """this room's light corrections + moved meshes alone in the light data file format (patch_lights.py --data-bin: 'LKLTDAT1' ... 'END1'; mesh numbers
    start at 0 here, the game adds its own mesh count when it appends them at room load)"""
    import subprocess
    os.makedirs(tmpdir, exist_ok=True)
    mj = os.path.join(tmpdir, 'own_light.json'); out = os.path.join(tmpdir, 'own_light.bin')
    json.dump({'rooms': {str(room): lops}}, open(mj, 'w'))
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'patch_lights.py'), '--data-bin', out],
                       env=dict(os.environ, LANDSTALKER_LIGHTPROXY_JSON=mj), capture_output=True, text=True)
    if r.returncode: sys.exit('ownroom_export: light shapes FAILED\n' + r.stdout[-2000:] + r.stderr[-2000:])
    return open(out, 'rb').read()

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
        if base is None: continue                                 # on a hole
        for dx, dy, w in el.get('footprint', []):
            c = (ax + dx, ay + dy)
            if c not in hm: continue
            h = max(((w >> 8) & 15) - g, 0) + base
            hm[c] = (w & 0xF000) | (min(h, 15) << 8) | (0x0E if (w & 0x3F) == 0x0E else 0)   # shop counter type kept (church lectern, 2026-12-18)
    sets = json.load(open(os.path.join(roomvillage.T.KIT, 'sets', spec.get('set', 'destel_terrace') + '.json'))).get('stairs', {})
    RAILS = False   # 2026-12-09 (user rec_20261209_2017): railings no longer block their whole neighbour cell (Nigel stopped one cell early beside 'Stairs 2'); C twin: ownroom_compose.c
    for tx, ty, top, name in (spec.get('stairs', []) if RAILS else []):
        v = sets[name]; a = romroom.arrays(romroom.decode(rom, v['room']))['HM']; fx, fy = v['first_step']
        for dx in (-1, 2):
            for dy in (0, 1, 2):
                sw = a.get((fx + dx, fy + dy), 0); c = (tx + dx, ty + dy)
                if c in hm and sw & 0x4000: hm[c] = 0x4000 | (min(Hf((tx, ty + dy)) + 2, 15) << 8)
    FT = {'NE': 1, 'SE': 2, 'SW': 3, 'NW': 4, 'door': 6}
    exits = roomvillage.RS.exit_cells(spec)
    for col in exits:                                            # an edge exit as the original builds it (V: Destel 726 front edge to 482):
        c = col['door']; assert c in hm and not hm[c] & 0x4000, 'exit %s is not a free floor cell' % (c,)
        up = col['dir'] in ('NE', 'NW') and 'corr' in col   # top edges: the type on the cell outside the edge (as the original, C twin)
        h8 = hm[c] & 0x0F00; hm[c] = h8 | (0 if up else FT[col['dir']])        # door cell (type 1..4: the walk-out runs that way once Nigel is near its far edge),
        if 'corr' in col: hm[col['corr']] = 0x2000 | h8 | (FT[col['dir']] if up else 0); hm[col['warp']] = 0x2006 | h8   # corridor (flag $2: blocked for NPCs only) + the door's height (2026-12-12: was 0x2100 | h8 = height OR 1), warp cell (type 6)
    st = spec.get('start')
    if not st:                                                   # default: the cell nearest the room's front centre with 2 free cells all around
        free = lambda c: c in hm and not hm[c] & 0xF000
        cand = [(abs(x - RW // 2) + (RH - 1 - y), (x, y)) for (x, y) in hm if all(free((x + i, y + j)) for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2))]
        st = list(min(cand)[1])
    sx, sy = st; sh = (hm[(sx, sy)] >> 8) & 15
    plants, lops = light_parts(spec, Hf, room, OBJDIR[0])
    out = bytearray(b'LKRM' + struct.pack('>HHHHHhhBBBB', 7, room, tpl, W, H, x0 + 1184, y0 + 192, sx, sy, sh, 0))
    for y in range(74):                                          # RAM index = game cell = room file cell + 12 (FORMATS: the ROM stream's height map lands 12 cells in)
        for x in range(74): out += struct.pack('>H', hm.get((x - 12, y - 12), 0x4000))
    out += rgb
    zm = [-32768] * (W * H)
    for i, z in cellmap.items(): zm[i] = max(-32767, min(32767, z))
    out += struct.pack('>%dh' % (W * H), *zm)
    assert len(exits) <= 32, 'at most 32 exit cells per room (the game\'s warp list)'
    out += bytes((len(exits),))
    for col in exits: w = col['corr'] if col['dir'] in ('NE', 'NW') and 'corr' in col else col['warp']; out += struct.pack('>BBHBB', w[0] + 12, w[1] + 12, col['to'], col['to_at'][0], col['to_at'][1])   # NE / NW: the door cell (the walk-out fires on it; C twin)
    names = sorted(json.load(open(os.path.join(DATA, 'plants.json')))['models'])   # the same model order as tools/patch_lights.py plant_table
    out += struct.pack('>H', len(plants))
    for m, x, y, z in plants: out += struct.pack('>Bhhh', names.index(m), int(round(4 * x)), int(round(4 * y)), int(z))
    blob = light_blob(room, lops, OBJDIR[0]) if lops else b''
    out += struct.pack('>I', len(blob)) + blob
    return bytes(out), (W, H, rgb), hm, (sx, sy, sh), (plants, lops)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('rom'); ap.add_argument('roomfile'); ap.add_argument('out')
    ap.add_argument('--room', type=int, default=900, help='own room number 816..32767 (default 900)')
    ap.add_argument('--template', type=int, default=726, help='original room that lends tileset / palette / music (default 726 Destel, tileset 7)')
    ap.add_argument('--png', help='also write the picture')
    ap.add_argument('--lightdata', help='also write the light data file (all rooms + this one) for LANDSTALKER_LIGHTDATA')
    a = ap.parse_args()
    rom = open(a.rom, 'rb').read(); spec = json.load(open(a.roomfile))
    print('ownroom_export: composing the picture (about 1 to 2 minutes) ...', flush=True)
    assert 816 <= a.room <= 32767 and 0 <= a.template <= 815, 'room 816..32767, template 0..815'
    OBJDIR[0] = a.out + '.light'
    data, (W, H, rgb), hm, start, (plants, lops) = export(rom, spec, a.room, a.template)
    if a.lightdata:
        import subprocess
        lp = json.load(open(os.path.join(DATA, 'light_proxies.json')))
        for r, lst in lp['rooms'].items():
            for e in lst:
                if 'file' in e: e['file'] = os.path.abspath(os.path.join(DATA, e['file']))
        lp['rooms'][str(a.room)] = lops
        mj = a.out + '.light.json'; json.dump(lp, open(mj, 'w'))
        print('ownroom_export: light data (%d plant models, %d ops) -> %s ...' % (len(plants), len(lops), a.lightdata), flush=True)
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'patch_lights.py'), '--data-bin', a.lightdata],
                           env=dict(os.environ, LANDSTALKER_LIGHTPROXY_JSON=mj), capture_output=True, text=True)
        print((r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr).strip() else 'patch_lights: no output')
        if r.returncode: sys.exit('ownroom_export: light data FAILED')
    open(a.out, 'wb').write(data)
    if a.png: romrender.png(a.png, W, H, rgb)
    nb = sum(1 for w in hm.values() if w & 0x4000)
    print('ownroom_export: %s: room %d (template %d), picture %d x %d, %d floor cells (%d blocked), start cell %d,%d height %d (LANDSTALKER_WARP=%d:%d.08,%d.08), %d bytes'
          % (a.out, a.room, a.template, W, H, len(hm), nb, start[0], start[1], start[2], a.room, start[0] + 12, start[1] + 12, len(data)))
