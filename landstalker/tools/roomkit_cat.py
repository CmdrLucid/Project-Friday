#!/usr/bin/env python3
"""roomkit_cat.py ROM OUT.cat [SET] -- the ROOM KIT CATALOGUE the game composes own rooms from (room editor plan, 'Room editor in the Mod Workshop',
user decision 2026-12-09 'A': the game draws the room itself in a fraction of a second; Python only prepares the pieces once).

Written at start by firstrun.py from the PLAYER'S ROM into the build folder (ROM-derived: never into git).  Everything the composer
(tools/ownroom_compose.c) needs, already cut out by the approved recipes (roomkit/sets/*.json, roomkit/elements.json, roomkit.py masks):
  * BLOCKS: unique 16 x 16 pixel blocks (u16 GPGX 9 bit colour B << 6 | G << 3 | R; colour index 0 of the source = black 0)
  * TERRAIN set: grass block, straight pieces {cfg (8 neighbour height differences, -128 = outside), parity, (dX, dY) -> block}
  * EXIT LOOKS: source exit (dir, width, door cell, source height) + the source room's BG blocks around it
  * STAIRS: freed stair pixels relative to the source placement (+ 'copied' flag for the railing cut), step heights, blocked side cells
  * GROUNDS (section GRN7, roomkit/grounds.json): group names (short, full), area names, then per fill ground key, label, card, origin, group, area,
    kind (0 fill, 1 border), flags (1 = blocked: water), wall set name[24] ('' = the room's set), fill: py x px pattern of blocks (FG already over BG), u8 frames + u16 delay (game loop steps per frame; water = the room's animated tiles),
    the blocks of frames 1.. (frame 0 = the pattern); border (tools/roomkit_border.py): u16 pictures, u8 frames, u16 delay, [4][512] picture numbers, pictures of frames x 64 pixels
  * WALS: extra wall sets for grounds with their own wall ("wall" in grounds.json): name, step height, the TERR data of that set
  * ELEMENTS: picture at a canonical placement (anchor (0, 0) at height 0), footprint, light (plant models, plant cells, mesh: cells on the
    4 unit grid + triangles exactly as tools/patch_lights.py builds them, at the source position)
  * FIGP (2026-12-13): u16 n, per figure (FIGS order) u8 walks (0 = roomkit/figures.json 'walks': false or walk frames = standing frame), u8 speed (units per frame, default 1)
  * LADR (roomkit/ladders.json): u8 count, per ladder style name[16], label[32], the mid and the bottom piece (256 u16 each: 9 bit colour, 0xFFFF = see-through)
Format (little endian): 'LKCAT001', then sections 'TAG ' + u32 byte length + data, 'END ' last.  docs/ROOM_EDITOR_PLAN.md has the field list.
Checked against tools/ownroom_export.py (the Python composer) by tools/ownroom_compose.c's test mode: pixel for pixel."""
import sys, os, json, struct, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roomkit, roomterrain as T, roomstairs as RS, romroom, romrender, romgfx

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
NONE = -128

def c9(md):   # Mega Drive colour word -> GPGX 9 bit colour index
    return ((md >> 9) & 7) << 6 | ((md >> 5) & 7) << 3 | ((md >> 1) & 7)
def rgb9(c):  # RGB of romrender.md_to_rgb (or a darkened shade) -> nearest 9 bit colour, as the game's loader rounds it
    r, g, b = [min(7, (v + 18) // 36) for v in c]; return b << 6 | g << 3 | r

class Blocks:
    def __init__(self, rom): self.rom = rom; self.ids = {}; self.data = []; self.org = []   # org: per block 256 x (source room, block id, pixel in that block, layer 0 BG / 1 FG) or None (texture mods in own rooms, section BORG)
    def get(self, room, word):
        k = (room, word & 0x3FF) if word & 0x3FF else (0, 0)   # the painter uses the block id only (roomterrain / roomstairs: & 0x3FF)
        if k in self.ids: return self.ids[k]
        px = []
        if k == (0, 0): px = [0] * 256                              # block 0 = empty (black)
        else:
            s = roomkit.Src.get(self.rom, room); words = s.g['blocks'][word & 0x3FF]
            for v in range(16):
                for u in range(16):
                    wd = words[(v // 8) * 2 + u // 8]; i = s.tp(wd & 0x7FF, (wd >> 11) & 1, (wd >> 12) & 1)[v % 8][u % 8]
                    px.append(c9(s.pal0[i]) if i else 0)
        og = [None] * 256 if k == (0, 0) else [(room, word & 0x3FF, n, 0) if px[n] else None for n in range(256)]
        self.ids[k] = len(self.data); self.data.append(px); self.org.append(og); return self.ids[k]
    def combo(self, room, bg, fg, frame=0, hf=False, ob=False, fm=0, fgeo=None):   # a fill-ground block: the FG pixels over the BG block (colour index 0 = see-through), one 16 x 16 block;
        # fg = (top, bottom): the FG plane lies HALF a block (8 px) below the BG grid (roomkit.render: FG (x, y) at column 2 (x - y) + 146, BG at + 148,
        # both at row x + y), so BG (X, Y) is covered by the BOTTOM tiles of FG (X, Y - 1) (rows 0..7) and the TOP tiles of FG (X + 1, Y) (rows 8..15);
        # checked 2026-12-12: 0 wrong pixels against the real picture of rooms 492 / 524 / 726 (the old 'whole FG (X + 1, Y) block' gave ~170 000).
        # frame > 0: with the room's animated tiles at that frame (water, LoadAnimTiles $009D36)
        ft, fb = (fg if isinstance(fg, tuple) else (0, fg))
        k = ('combo', room, bg & 0x3FF, ft & 0x3FF, fb & 0x3FF, frame) + (('hf',) if hf else ()) + (('ob',) if ob else ()) + (('fm', fm & 0x3FF, fgeo) if fm else ())   # fgeo = (X, Y, floor cells x0, x1, y0, y1, height): only pixels that lie on the source's floor top count; fm: a floor block word: BG pixels equal to it (same pixel of the floor pattern) become see-through (back walls: the source's floor inside wall blocks, user 2026-12-12 'brauner Streifen'); ob: opaque black pixels (colour index != 0 that shows black) = 0x200 (back walls: the cap / door darkness must cover); hf: the BG block mirrored (back walls: the left wall's mixed-in mirrored right wall)
        if k in self.ids: return self.ids[k]
        s = roomkit.Src.get(self.rom, room); px = []; og = []
        tp = s.tp if not frame else self.anim_tp(room, frame)
        def pix(w0, v, u):
            if not w0 & 0x3FF: return 0
            wd = s.g['blocks'][w0 & 0x3FF][(v // 8) * 2 + u // 8]; return tp(wd & 0x7FF, (wd >> 11) & 1, (wd >> 12) & 1)[v % 8][u % 8]
        for v in range(16):
            for u in range(16):
                ib = pix(bg, v, 15 - u if hf else u)
                if fm and ib and ib == pix(fm, v, u):   # the same pixel as the floor pattern AND on the source's floor top (a wall pixel can share the colour index)
                    X_, Y_, x0_, x1_, y0_, y1_, h_ = fgeo; a_ = (16 * (X_ - Y_) + u + .5) / 16; b_ = (8 * (X_ + Y_) - 192 + v + .5) / 8
                    fx_, fy_ = (b_ + a_) / 2 + h_, (b_ - a_) / 2 + h_
                    if x0_ <= fx_ < x1_ and y0_ <= fy_ < y1_: ib = 0
                fi = pix(ft, v + 8, u) if v < 8 else pix(fb, v - 8, u); i = fi or ib
                px.append((c9(s.pal0[i]) or (0x200 if ob else 0)) if i else 0)
                og.append(None if not i or frame else (room, (ft if v < 8 else fb) & 0x3FF, ((v + 8) if v < 8 else (v - 8)) * 16 + u, 1) if fi else (room, bg & 0x3FF, v * 16 + (15 - u if hf else u), 0))   # (animated frames: no origin, they change)
        self.ids[k] = len(self.data); self.data.append(px); self.org.append(og); return self.ids[k]
    def anim_tp(self, room, frame):   # the tile cache of a room with its animated tiles at `frame`
        if not hasattr(self, 'atp'): self.atp = {}
        if (room, frame) not in self.atp:
            s = roomkit.Src.get(self.rom, room); self.atp[(room, frame)] = romrender.tile_cache(romgfx.apply_anim(s.g['tiles'], self.rom, s.g['anim'], frame))
        return self.atp[(room, frame)]
    def blob(self): return struct.pack('<I', len(self.data)) + b''.join(struct.pack('<256H', *p) for p in self.data)
    def borg(self):   # section BORG (texture mods in own rooms, tools/patch_texmod.py): u32 nkeys, per key u32 (group << 24 | list << 16 | index; list 0xFF = primary)
        # + u16 palette room (the room whose colours the source block shows: a palette swap's palette room) + u16 0; then per block 256 x u32: 0 = no origin,
        # else (key + 1) << 9 | layer << 8 | pixel in the source block (v * 16 + u)
        keys = {}; kl = []; ent = {}
        def key(room, bid):
            if (room, bid) not in keys:
                real = room & 0xFFFF
                if real not in ent: g = romgfx.room_gfx(self.rom, real); ent[real] = (g['entry'][4], g['entry'][7] >> 5, g['primary'])
                grp, sec_, npr = ent[real]; pr = roomkit._SWAPS[(room >> 16) - 1][0] if room >> 16 else real
                kl.append(struct.pack('<IHH', grp << 24 | (0xFF if bid < npr else sec_) << 16 | (bid if bid < npr else bid - npr), pr, 0)); keys[(room, bid)] = len(kl) - 1
            return keys[(room, bid)]
        body = b''.join(struct.pack('<256I', *[0 if o is None else (key(o[0], o[1]) + 1) << 9 | o[3] << 8 | o[2] for o in og]) for og in self.org)
        return struct.pack('<I', len(kl)) + b''.join(kl) + body

def sec(tag, data): return tag.encode() + struct.pack('<I', len(data)) + data

def terrain(rom, B, setname):
    ts = T.TerrainSet(rom, setname)
    g = B.combo(ts.grass[0], ts.grass[1], ts.grass_fg) if any(w & 0x3FF for w in ts.grass_fg) else B.get(*ts.grass)
    out = struct.pack('<H', g); pcs = sorted(ts.pieces.items(), key=lambda kv: str(kv[0]))
    out += struct.pack('<I', len(pcs))
    for (cfg, par), piece in pcs:
        out += struct.pack('<8bB', *[NONE if v is None else v for v in cfg], par) + struct.pack('<H', len(piece))
        fw = ts.fgw.get((cfg, par))
        for (dX, dY), (r, w) in sorted(piece.items()): out += struct.pack('<bbH', dX, dY, B.combo(r, w, fw[(dX, dY)]) if fw else B.get(r, w))
    return out

def wall_sets(rom, B):   # extra wall sets (roomkit/sets/*.json named by a ground's "wall"): u8 n x (name[24], u8 step, terrain() data)
    names = sorted({g['wall'] for g in json.load(open(os.path.join(T.KIT, 'grounds.json')))['grounds'] if g.get('wall')})
    rot = lambda n: 'palrot' in json.load(open(os.path.join(T.KIT, 'sets', n + '.json')))
    names = [n for n in names if rot(n)] + [n for n in names if not rot(n)]   # rotating sets first: the composer has animation slots for the first 8 only (ownroom_compose.c afr 64..71)
    assert len(names) <= 32 and sum(map(rot, names)) <= 8, 'too many wall sets for the composer (32, rotating 8)'
    out = struct.pack('<B', len(names))
    for n in names:
        ts = T.TerrainSet(rom, n); pr = ts.d.get('palrot'); out += n.encode()[:23].ljust(24, b'\0') + struct.pack('<B', ts.step) + terrain(rom, B, n)
        if pr:   # rotating palette colours (magma glow): their colour at step 0 = the source room's, then every step's colours (9 bit)
            pal = roomkit.Src.get(rom, ts.d['grass']['room']).pal0; k = len(pr['idx'])
            out += struct.pack('<BBH', pr['steps'], k, pr['delay']) + struct.pack('<%dH' % k, *[c9(pal[i]) for i in pr['idx']])
            for f in range(pr['steps']): out += struct.pack('<%dH' % k, *[c9(struct.unpack('>H', rom[pr['addr'] + 2 * (k * f + j):][:2])[0]) for j in range(k)])
        else: out += struct.pack('<BBH', 0, 0, 0)
    return out

def back_walls(rom, B):   # roomkit/backwalls.json -> section BWAL: u8 n sets; header u8 F, O, NS, idx, idy, rd0, rd1, ld0, ld1, mx0, mx1, shift, N;
    # per set key[24], label[32], origin[32], floor[24] (the ground of the same floor: the foot lip only there), then three N x N maps of block ids by SOURCE block (X, Y) (index Y * N + X, 0xFFFF = none):
    # BG blocks, mirrored BG (left wall middle columns: the right wall block of the same phase, flipped), FG blocks.  The composer maps BG and FG
    # positions separately and lays the FG half a block lower over the BG (as the game draws the planes), exactly like the preview lktest/wand/bw2.py
    d = json.load(open(os.path.join(T.KIT, 'backwalls.json'))); r0 = d['source']; F, O, NS, N = d['F'], d['O'], d['NS'], d['N']; IDX, IDY = d['id']; MX0, MX1 = d['mix']['x']; SH = d['mix']['shift']
    a = romroom.arrays(romroom.decode(rom, r0)); BG, FG = a['BG'], a['FG']; NO = 0xFFFF; FW = BG.get((F + 3, F + 3), 0)   # a plain floor block of the source
    out = struct.pack('<B', len(d['sets'])) + struct.pack('<13B', F, O, NS, IDX, IDY, d['rdoor'][0], d['rdoor'][1], d['ldoor'][0], d['ldoor'][1], MX0, MX1, SH, N)
    for st in d['sets']:
        room = roomkit.pal_swap(r0, st.get('palette_room')); bg, mi, fg = [], [], []
        for Y in range(N):
            for X in range(N):
                w = BG.get((X, Y), 0); bg.append(B.combo(room, w, (0, 0), ob=True, fm=FW, fgeo=(X, Y, 7, 7 + NS, 7, 7 + NS, F - O - 5)) if w & 0x3FF and w & 0x3FF != FW & 0x3FF else NO)
                w = FG.get((X, Y), 0); fg.append(B.combo(room, w, (0, 0), ob=True) if w & 0x3FF else NO)
                m = NO
                if MX0 <= X <= MX1 and Y > X:   # left wall middle column: mirrored right wall block (transpose + flip: right row X + 1, along cell xs of the same phase)
                    y = Y - X + 7; xs = IDX + ((y - IDY + SH) % 4); Yr = X + 1; rb = BG.get((xs - 7 + Yr, Yr), 0)
                    if rb & 0x3FF: m = B.combo(room, rb, (0, 0), hf=True, ob=True, fm=FW, fgeo=(X, Y, 7, 7 + NS, 7, 7 + NS, F - O - 5))
                mi.append(m)
        out += st['key'].encode()[:23].ljust(24, b'\0') + st['label'].encode()[:31].ljust(32, b'\0') + st.get('origin', '').encode()[:31].ljust(32, b'\0') + st.get('floor', '').encode()[:23].ljust(24, b'\0')
        out += struct.pack('<%dH' % (N * N), *bg) + struct.pack('<%dH' % (N * N), *mi) + struct.pack('<%dH' % (N * N), *fg)
    return out

def figures(rom):   # roomkit/figures.json -> section FIGS: u16 n; per figure u8 type, key[24], label[32], 4 poses (facing r = rotation r << 6): int16 x0, y0 (top left relative to the
    # origin = the entity's centre on the floor), u16 w, h, then w * h u16 pixels (9 bit colour, 0xFFFF = see-through); colours from the figure's own palette (no per-room palette limit)
    import romsprite
    d = json.load(open(os.path.join(T.KIT, 'figures.json'))); W = lambda a: struct.unpack('>H', rom[a:a + 2])[0]
    def gfx_of(t):
        a = 0x1ABF2
        for _ in range(512):
            if rom[a + 1] == t: return rom[a]
            if rom[a] == 0xFF and rom[a + 1] == 0xFF: return None
            a += 2
        return None
    def pal_of(t):
        p = [0] * 16; p[1] = 0x0CCC; a = 0x1A453A
        while rom[a] != 0xFF:
            if rom[a] == t:
                v = rom[a + 1]
                if v & 0x80:
                    for j in range(7): p[8 + j] = W(0x1A4BA0 + 14 * (v & 0x7F) + 2 * j)
                else:
                    for j in range(6): p[2 + j] = W(0x1A47E0 + 12 * (v & 0x7F) + 2 * j)
            a += 2
        return p
    G = {}
    def room_pal(t, room, pf):   # the colours a figure shows in a given room of the original (2026-12-14, palette variants: e.g. the gold soldier of room 638 = palette 2): line pf
        # of that room as the game builds it (romsprite.sprite_palettes from the room's entities; line 0 = the room palette RoomPals $11C926), colour 1 = $0CCC
        import roomgraph
        if not G: G.update(roomgraph.read(rom)['entities'])
        lst = G.get(room, [])
        if not any(x['type'] == t and x['palette'] == pf for x in lst): raise SystemExit('roomkit_cat: figures.json: type %d with palette %d is not in room %d' % (t, pf, room))
        if pf == 0:
            tab = struct.unpack('>I', rom[0xA0A00:0xA0A04])[0]; pb = 0x11C926 + 26 * rom[tab + 8 * room + 5]
            return [0, 0x0CCC] + [W(pb + 2 * i) for i in range(13)] + [0]
        p = romsprite.sprite_palettes(rom, [(x['type'], x['palette'] << 13) for x in lst], 0, 0)[16 * pf:16 * pf + 16]; p[0] = 0; p[1] = 0x0CCC
        return p
    out = b''; n = 0; walk = b''; prm = b''; grp = b''
    def pose(g, r, k, pal, an=(0, 4), f0=0):   # one picture: facing r, animation frame k (0 = standing; 1..3 = the walk cycle of the same animation, 4 frames per animation); an = (back, front) animation
            fr = romsprite.frame(rom, g, an[1] if r in (1, 2) else an[0], 4 * k + f0); flip = r & 1; px = {}; ti = 0
            for (x, y, w, h) in fr['pieces']:
                for cx in range(w):
                    for cy in range(h):
                        for yy in range(8):
                            for xx in range(8):
                                b = fr['tiles'][ti * 32 + yy * 4 + xx // 2] if ti * 32 + yy * 4 + xx // 2 < len(fr['tiles']) else 0; c = (b >> 4) & 15 if xx % 2 == 0 else b & 15
                                if c:
                                    X = x + cx * 8 + xx; Y = y + cy * 8 + yy
                                    px[(-X - 1 if flip else X, Y)] = c9(pal[c]) if pal[c] else 0x200   # (0x200: opaque black, the outline)
                        ti += 1
            if not px: px = {(0, 0): 0xFFFF}
            x0 = min(k[0] for k in px); x1 = max(k[0] for k in px); y0 = min(k[1] for k in px); y1 = max(k[1] for k in px); w = x1 - x0 + 1; h = y1 - y0 + 1
            return struct.pack('<hhHH', x0, y0, w, h) + struct.pack('<%dH' % (w * h), *[px.get((x0 + i, y0 + j), 0xFFFF) for j in range(h) for i in range(w)])
    for f in d['figures']:
        t = f['type']; g = 0x23 if 'item' in f else gfx_of(t)   # 'item' (2026-12-18, church books): an item entity ($C0 + item) shows the item sprite $23, animation (item >> 3) * 4, frame (item & 7) * 4 (GetSpriteGfxParams $0046EE)
        if g is None: continue
        pal = room_pal(t, f['room'], f.get('pal', 1)) if 'room' in f else pal_of(t); rec = struct.pack('<B', t) + f['key'].encode()[:23].ljust(24, b'\0') + f['label'].encode()[:31].ljust(32, b'\0')
        an = tuple(f.get('anims', (0, 4))) if 'item' not in f else ((f['item'] >> 3) * 4,) * 2; f0 = (f['item'] & 7) * 4 if 'item' in f else 0   # 'anims': [back, front] (2026-12-14: the worms' animations 0 / 4 are the buried mound, 8 / 12 the worm out of the ground)
        fstand = b''.join(pose(g, r, 0, pal, an, f0) for r in range(4)); rec += fstand
        fwalk = b''.join(pose(g, r, k if 'item' not in f else 0, pal, an, f0) for r in range(4) for k in (1, 2, 3)); walk += fwalk
        fstand = b''.join(pose(g, r, 0, pal, an, f0) for r in range(4) for k in (1, 2, 3))   # (the standing frame in the walk order, to compare)
        out += rec; n += 1; grp += struct.pack('<B', {'enemy': 1, 'chest': 2, 'switch': 3, 'lift': 4, 'thing': 5, 'platform': 6}.get(f.get('group'), 0))   # FIGG: 0 = people (tab Figures), 1 = enemies (tab Enemies, 2026-12-14), 2 = chests (tab Chests, 2026-12-16), 3 = floor switches (tab Triggers), 4 = things Nigel lifts (tab Chests, 2026-12-18: crate / vase)
        prm += struct.pack('<BB', 1 if f.get('walks', True) and fwalk != fstand else 0, int(f.get('speed', 1)))   # FIGP: walks (own walk frames differ from standing + not 'walks': false), speed (units per frame)
    return struct.pack('<H', n) + out, struct.pack('<H', n) + walk, struct.pack('<H', n) + prm, struct.pack('<H', n) + grp   # FIGS, FIGW (2026-12-12, own figures stage 2: per figure 4 facings x walk frames 1..3, same picture format)

def exit_looks(rom, B, setname):
    looks = json.load(open(os.path.join(T.KIT, 'sets', setname + '.json'))).get('exit_looks', {})
    out = struct.pack('<I', len(looks))
    for name, lk in sorted(looks.items()):
        H = T.room_H(rom, lk['room']); a = romroom.arrays(romroom.decode(rom, lk['room']))['BG']
        sd = lk['door']; hs = H(tuple(sd)); dirs = ['NE', 'SE', 'SW', 'NW', 'door']
        X0, Y0 = sd[0] + 12 - hs - 8, sd[1] + 12 - hs - 8; N = 24     # a 24 x 24 window of the source's BG blocks around the door cell
        out += name.encode()[:15].ljust(16, b'\0') + struct.pack('<BBhhhhhH', dirs.index(lk['dir']), lk['width'], sd[0], sd[1], hs, X0, Y0, N)
        for Y in range(Y0, Y0 + N):
            for X in range(X0, X0 + N): out += struct.pack('<H', B.get(lk['room'], a.get((X, Y), 0)))
    return out

def stairs(rom, setname):
    st = json.load(open(os.path.join(T.KIT, 'sets', setname + '.json'))).get('stairs', {})
    out = struct.pack('<I', len(st))
    for name, v in sorted(st.items()):
        src = RS.Source(rom, v['room']); els, copied = RS.free_stair(src, v); fx, fy = v['first_step']; htop = src.H((fx, fy - 1))
        a = romroom.arrays(romroom.decode(rom, v['room']))['HM']
        rel = [src.H((fx + dx, fy + dy)) - htop for dy in (0, 1, 2) for dx in (0, 1)]
        side = [1 if a.get((fx + dx, fy + dy), 0) & 0x4000 else 0 for dy in (0, 1, 2) for dx in (-1, 2)]
        fg = v.get('fg', False); px = []
        for (x, y), (qx, qy) in sorted(els.items()):
            c = src.P(qx, qy, fg); px.append((x - 8 * 148 + src.ox, y - 192 + src.oy, rgb9(c), 1 if (x, y) in copied else 0))
        out += name.encode()[:15].ljust(16, b'\0') + struct.pack('<hhh', fx, fy, htop) + struct.pack('<6b', *rel) + struct.pack('<6B', *side) + struct.pack('<I', len(px))
        for p in px: out += struct.pack('<hhHB', *p)
    return out

def ladders(rom):   # roomkit/ladders.json: per style name, label, two 16 x 16 pieces (mid, bottom) as 9 bit colours, 0xFFFF = see-through (black = 0, opaque)
    L = json.load(open(os.path.join(T.KIT, 'ladders.json')))['ladders']; out = struct.pack('<B', len(L))
    for name, v in sorted(L.items()):
        s = roomkit.Src.get(rom, v['src'])
        def idx(b, vv, u):
            wd = s.g['blocks'][b][(vv // 8) * 2 + u // 8]; return s.tp(wd & 0x7FF, (wd >> 11) & 1, (wd >> 12) & 1)[vv % 8][u % 8]
        mid = [idx(v['mid'], vv, u) for vv in range(16) for u in range(16)]
        bot = [idx(v['bottom'], vv, u) for vv in range(16) for u in range(16)]
        bot = [b if (n < 128 or b == mid[n]) else 0 for n, b in enumerate(bot)]   # lower half: only the rails (= the mid piece's pixel at the same place), the source's floor goes
        out += name.encode()[:15].ljust(16, b'\0') + v.get('label', name).encode()[:31].ljust(32, b'\0')
        for piece in (mid, bot): out += struct.pack('<256H', *[c9(s.pal0[i]) if i else 0xFFFF for i in piece])
    return out

def grounds(B):   # roomkit/grounds.json: the editor's grounds: groups, areas, then per ground key, label, card, origin, group, area, kind and its pixels
    import roomkit_border as RB
    g = json.load(open(os.path.join(T.KIT, 'grounds.json'))); groups = g['groups']; areas = g['areas']; L = g['grounds']
    z = lambda t, n: t.encode()[:n - 1].ljust(n, b'\0')
    out = struct.pack('<B', len(groups)) + b''.join(z(q['short'], 24) + z(q['name'], 32) for q in groups)
    out += struct.pack('<B', len(areas)) + b''.join(z(a, 24) for a in areas) + struct.pack('<I', len(L))
    gk = [q['key'] for q in groups]
    for e in L:
        cl = e.get('cells'); bd = e.get('border'); pat = e.get('pattern', [[[0, 0]]]); py, px = len(pat), len(pat[0])
        out += z(e['key'], 24) + z(e['label'], 32) + z(e.get('card', ''), 24) + z(e.get('origin', ''), 32) + struct.pack('<BBBBBB', gk.index(e['group']), areas.index(e['area']), 2 if cl else 1 if bd else 0, py, px, 1 if e.get('blocked') else 0) + z(e.get('wall', ''), 24)
        if cl:   # kind 2 (palace floors 2026-12-22): whole cell pictures (4 quadrants x 64 pixels, roomkit_border.QPIX order): u8 mode (0 = one of them per cell, 1 = 5 x 5 nested rings), u8 n, n x 256 colours
            out += struct.pack('<BB', 1 if cl['mode'] == 'rings' else 0, len(cl['src'])); qmap = [(ox, oy) for q in range(4) for ox, oy, fx, fy in RB.QPIX[q]]
            for r, x, y in cl['src']:
                fz = (roomkit.Src.get(B.rom, r).arr['HM'][(x, y)] >> 8) & 15; out += struct.pack('<256H', *[room_px(B.rom, r, 16 * (x - y) + 1184 + ox, 8 * (x + y) + 192 - 16 * fz + oy) for ox, oy in qmap])
            continue
        if bd:   # a ground with a border: per quadrant and 3 x 3 neighbourhood the picture number, then the pictures (64 pixels each, roomkit_border.QPIX order)
            idx, pics, nf, delay = PART['borders'][e['key']] if e['key'] in PART.get('borders', {}) else border(B.rom, bd)
            out += struct.pack('<HBH', len(pics), nf, delay) + b''.join(struct.pack('<512H', *idx[q]) for q in range(4))
            out += struct.pack('<%dH' % (64 * nf), *([0xFFFF] * 64 * nf)) + b''.join(struct.pack('<%dH' % (64 * nf), *p) for p in pics[1:])
            continue
        src = roomkit.pal_swap(e['room'], e.get('palette_room'), e.get('palette_remap'))   # 'palette_room': the ground drawn in another room's palette (same tileset; red cave 2026-12-12)
        fgp = lambda r, c: (pat[(r - 1) % py][(c - 1) % px][1], pat[r][c][1])   # pattern [y][x] = (BG (x, y), FG (x + 1, y)): BG (x, y) is covered by FG (x, y - 1) = the FG stored with (x - 1, y - 1), and FG (x + 1, y)
        for r, row in enumerate(pat):
            for c, (b, f) in enumerate(row): out += struct.pack('<H', B.combo(src, b, fgp(r, c)))
        # moving grounds (water): the animated tile group whose VRAM tiles the pattern uses -> its frames (2..4) and delay (game loop steps per frame)
        s = roomkit.Src.get(B.rom, src); tiles = {wd & 0x7FF for row in pat for b, f in row for w0 in (b, f) if w0 & 0x3FF for wd in s.g['blocks'][w0 & 0x3FF]}
        hit = [g for g in s.g['anim'] if any(g['dest'] // 32 <= t < (g['dest'] + g['words'] * 2) // 32 for t in tiles)]
        nf = min(4, hit[0]['frames']) if hit else 1; out += struct.pack('<BH', nf, hit[0]['delay'] if hit else 0)
        for fr in range(1, nf):
            for r, row in enumerate(pat):
                for c, (b, f) in enumerate(row): out += struct.pack('<H', B.combo(src, b, fgp(r, c), fr))
    return out, len(L)

_rp = {}
def room_px(rom, r, U, V, frame=0):   # 9 bit colour of a point of the original room's picture (both planes, priorities), black outside
    if (r, frame) not in _rp:
        s = roomkit.Src.get(rom, r); tp0 = s.tp
        if frame: s.tp = romrender.tile_cache(romgfx.apply_anim(s.g['tiles'], rom, s.g['anim'], frame))
        _rp[(r, frame)] = roomkit.render(rom, {L: {k: [(r, v, False)] for k, v in s.arr[L].items()} for L in ('FG', 'BG')}); s.tp = tp0
    w, h, b, (ox, oy) = _rp[(r, frame)]; x, y = U - ox, V - oy
    return rgb9(tuple(b[3 * (y * w + x):3 * (y * w + x) + 3])) if 0 <= x < w and 0 <= y < h else 0

KITS = ('castle', 'interior', 'garden', 'dungeon', 'labyrinth', 'shrine')   # roomkit/<name>.json: finished pieces, wall pictures, step stairs as places in the original rooms (tools/castlestudy/kit_*.py; format: castle.json 'about'); order = catalogue order of the wall pictures, only append
GROUPS = {'castle': 6, 'rooms': 7, 'rug': 7, 'garden': 8, 'dungeon': 9, 'labyrinth': 10}   # the editor's Scenery filter (roomed.c re_ogn)
def castle():
    global _cj
    if _cj is None:
        _cj = {'pieces': {}, 'pictures': {}, 'stairs': {}, 'stair': {}}
        for f in KITS:
            q = os.path.join(T.KIT, f + '.json')
            if os.path.exists(q):
                for k, v in json.load(open(q)).items():
                    if k in _cj: _cj[k].update(v)
        for k, S in _cj['stairs'].items():   # step stairs: one piece per step height 1 .. 9 (2 cells wide), '_<key>_<k>', set by the composer
            for i, P in enumerate((_cj['stairs'][S['like']] if 'like' in S else S)['steps'], 1): _cj['pieces']['_%s_%d' % (k, i)] = {**P, 'part': True, 'cells': [2, 1], 'body': 16 * i, 'footprint': [], 'palette_room': S.get('palette_room')}
    return _cj
_cj = None
def castle_px(rom, P, frame=0):   # a packed picture -> w x h 9 bit colours (0xFFFF = see-through), read from the player's ROM
    import base64, zlib
    n = P['w'] * P['h']; raw = zlib.decompress(base64.b64decode(P['data'])); R = struct.unpack_from('<%db' % n, raw, 0); A = struct.unpack_from('<%dh' % n, raw, n); C = struct.unpack_from('<%dh' % n, raw, 3 * n); rooms = [roomkit.pal_swap(q, P.get('palette_room')) for q in P['rooms']]
    return [0xFFFF if R[i] == -2 else A[i] & 0x1FF if R[i] == -1 else room_px(rom, rooms[R[i]], A[i] + i % P['w'], C[i] + i // P['w'], frame) for i in range(n)]
FLAMES = (0x095BAA, 0x096E8A, 0x097CCA, 0x098AAA, 0x098CAA, 0x09906A, 0x09608A, 0x099C0A, 0x09700A, 0x0968CA)   # animated tile groups that are light sources (patch_lights.py lk_lt_isflame)
def flame_group(rom, P):   # the flame group of the room a piece was cut from
    for q in P['rooms']:
        for a in roomkit.Src.get(rom, q).g['anim']:
            if a['base'] in FLAMES: return a
    raise SystemExit('roomkit_cat: no flame group in rooms %s' % P['rooms'])
def el_names():   # the placeable elements in catalogue order: roomkit/elements.json (those with a seed) + the kit pieces (a name in both: the kit's picture, the library's light) + the railing's posts and the stair steps ('_': set by the composer)
    lib = roomkit.lib_load(); return sorted({n for n, e in lib.items() if 'seed' in e} | {n for n in castle()['pieces'] if n != 'castle_rail_post'} | set(POSTS))
def kit_names(names):   # section ELNM: u16 n; per kit piece u16 element index, label[32], card[16], u8 group
    J = castle()['pieces']; z = lambda t, n: t.encode()[:n - 1].ljust(n, b'\0'); L = [(i, J[n]) for i, n in enumerate(names) if n in J and not J[n].get('part')]
    return struct.pack('<H', len(L)) + b''.join(struct.pack('<H', i) + z(P['name'].split(' (')[0], 32) + z(P.get('card', ''), 16) + struct.pack('<B', GROUPS.get(P.get('group', 'castle'), 5)) for i, P in L)
def kit_stairs():   # section KSTA: u8 n; per step stair key[16], label[32], card[16]
    z = lambda t, n: t.encode()[:n - 1].ljust(n, b'\0'); S = castle()['stairs']; return struct.pack('<B', len(S)) + b''.join(z(k, 16) + z(v['name'], 32) + z(v['card'], 16) for k, v in S.items())
POSTS = {'_rail_post_a': (0, 0), '_rail_post_b': (-16, -8), '_rail_post_c': (16, -8)}   # at the front corner / the left / the right corner of the railing's cell
def castle_pic(n):   # -> (piece, x0, y0 from the back corner of its first cell)
    J = castle()['pieces']; P = J['castle_rail_post'] if n in POSTS else J[n]; b, a = P['cells']; d = POSTS.get(n, (0, 0)); return P, 16 * (b - a) + P['x0'] + d[0], 8 * (a + b) + P['y0'] + d[1]
def castle_boxes(names):   # section ELBX: u16 n; per piece u16 element index, u8 cells along x, y, int16 body height px: the composer gives these pictures their own depth per pixel
    J = castle()['pieces']; L = [(i, castle_pic(n)[0]) for i, n in enumerate(names) if n in J or n in POSTS]
    return struct.pack('<H', len(L)) + b''.join(struct.pack('<HBBh', i, P['cells'][0], P['cells'][1], 40 if P.get('edge') or P is J['castle_rail_post'] else P['body']) for i, P in L)
def castle_stair(rom):   # section CSTR: the carpet stair: u8 n parts (start, step, under, top, post): int16 x0, y0, u16 w, h, pixels
    st = castle()['stair']; out = struct.pack('<B', 5)
    for k in ('start', 'step', 'under', 'top', 'post'): P = st[k]; px = castle_px(rom, P); out += struct.pack('<hhHH', P['x0'], P['y0'], P['w'], P['h']) + struct.pack('<%dH' % len(px), *px)
    return out

TORCH_FL = []   # the wall torches' flames, appended to section FLAM (element index 0xFF00 | torch * 2 + side)
def kit_walls(rom):   # section KWA4 (2026-12-22, roomkit/kitwalls.json + castle.json): u8 n sets: key[24], label[32], origin[32], u8 style (0 palace, 1 castle hall with arches, 2 plain bricks), u16 n tiles x 256 u16 (rows from the top, columns left to right, unfolded),
    # per side (R, L) 7 lists (pillar cap / body / foot, brick cap / body / foot, ornament) u8 n + n u16, skull 4 u16, demon 25 u16, door u8 w, rows, top, exit_w + u16 tiles;
    # then u8 n wall pictures (torches first): key[16], label[32], card[16], u8 w, h (cells), usual row, 0, per side int16 x0, y0 (from the foot point), u16 w, h, pixels (0xFFFF = see-through)
    J = json.load(open(os.path.join(T.KIT, 'kitwalls.json'))); z = lambda t, n: t.encode()[:n - 1].ljust(n, b'\0'); out = struct.pack('<B', len(J['sets']))
    byk = {S['key']: S for S in J['sets']}
    for S in J['sets']:
        if 'like' in S: S = {**byk[S['like']], **S}   # the same tiles in another palette
        ids, data = {}, []
        def tid(side, t):
            k = (side, *t)
            if k not in ids:
                r, x, y, zz, q, kk = t[:6]; fg = t[6] if len(t) > 6 else 0; r = roomkit.pal_swap(r, S.get('palette_room')); side = {'R': 'L', 'L': 'R'}[side] if fg & 2 else side; X, Y = (x + q, y) if side == 'R' else (x, y + q); U0 = 16 * (X - Y) + 1184; V0 = 8 * (X + Y) - 16 * zz + 192; px = []
                for row in range(16):
                    for col in range(16):
                        c = col if side == 'R' else 15 - col; px.append(room_px(rom, r, U0 + c if side == 'R' else U0 - 1 - c, V0 + c // 2 - 1 - (16 * kk + 15 - row)))
                if fg & 2: px = [px[i // 16 * 16 + 15 - i % 16] for i in range(256)]   # 7th number, bits: 2 = the tile of the OTHER wall mirrored, 1 = its right half twice (castle hall: the arch top without the neighbour's corner), 4 = its left half twice, 8 = its 3 top rows (the original wall's upper edge) taken 4 rows lower
                if fg & 1: px = [px[i // 16 * 16 + 8 + i % 8] for i in range(256)]
                if fg & 4: px = [px[i // 16 * 16 + i % 8] for i in range(256)]
                if fg & 8: px = [px[i + 64 if i < 48 else i] for i in range(256)]
                ids[k] = len(data); data.append(px)
            return ids[k]
        body = b''
        for sd in 'RL':
            K = S['sides'][sd]; l16 = lambda L: struct.pack('<%dH' % len(L), *[tid(sd, t) for t in L])
            for n in ('pcap', 'pil', 'pfoot', 'bcap', 'br', 'bfoot', 'orn'): body += struct.pack('<B', len(K[n])) + l16(K[n])
            body += l16(K.get('skull') or K['br'][:1] * 4) + l16(K.get('demon') or K['br'][:1] * 25)   # (only style 0 has these pictures)
            for D in (K['door'], K.get('door1', {'w': 0, 'rows': 0, 'top': 0, 'exit_w': 0, 'tiles': []})): body += struct.pack('<4B', D['w'], D['rows'], D['top'], D['exit_w']) + l16(D['tiles'])   # the door, then the narrow one (w 0 = none)
        out += z(S['key'], 24) + z(S['label'], 32) + z(S['origin'], 32) + struct.pack('<BH', S.get('style', 0), len(data)) + b''.join(struct.pack('<256H', *p) for p in data) + body
    C = castle()['pictures']; out += struct.pack('<B', len(J['torches']) + len(C)); FLC = {rgb9(c) for c in ((252, 0, 0), (252, 252, 0), (216, 216, 216), (216, 36, 0), (216, 180, 36))}   # the flames' own colours (the wall behind has none of them)
    for ti, (k, D) in enumerate(J['torches'].items()):
        out += z(k, 16) + z(D['label'], 32) + z('', 16) + struct.pack('<4B', 1, 2, 2, 0); s = roomkit.Src.get(rom, D['room'])   # size in cells (w, h), usual row, 0
        for si, sd in enumerate('RL'):
            P = D[sd]; m = 'mirror' in P; Q = D[P['mirror']] if m else P; U, V = Q['at']; base = {(dx, dy) for dy, xs in Q['rows'] for dx in xs}
            px0 = {p: room_px(rom, D['room'], U + p[0], V + p[1]) for p in base}
            x0 = min(p[0] for p in base) - 3; x1 = max(p[0] for p in base) + 3; y0 = min(p[1] for p in base) - 4; mv = {}; grp = [a for a in s.g['anim'] if a['base'] in (0x097CCA, 0x096E8A)][0]
            for dy in range(y0, 1):
                for dx in range(x0, x1 + 1):
                    c = [room_px(rom, D['room'], U + dx, V + dy, f) for f in range(grp['frames'])]
                    if len(set(c)) > 1: mv[(dx, dy)] = [v if v in FLC or ((dx, dy) in base and f == 0) else 0xFFFF for f, v in enumerate(c)]
            fl = lambda p: (-p[0] - 1, p[1]) if m else p
            px0 = {fl(p): (c or 0x200) & 0x1FF for p, c in px0.items()}; mv = {fl(p): c for p, c in mv.items()}
            X0 = min(p[0] for p in [*px0, *mv]); X1 = max(p[0] for p in [*px0, *mv]); Y0 = min(p[1] for p in [*px0, *mv]); w, h = X1 - X0 + 1, 1 - Y0
            out += struct.pack('<hhHH', X0, Y0, w, h) + struct.pack('<%dH' % (w * h), *[px0.get((X0 + i, Y0 + j), 0xFFFF) for j in range(h) for i in range(w)])
            zf = -sum(p[1] for p in mv) // len(mv)   # the flame's middle above the foot
            TORCH_FL.append(struct.pack('<HHHhhhhII', 0xFF00 | ti * 2 + si, grp['frames'], grp['delay'], 8 if sd == 'R' else 6, 6 if sd == 'R' else 8, zf, 0, grp['base'], len(mv)) + b''.join(struct.pack('<HH%dH' % len(c), p[0] - X0, p[1] - Y0, *c) for p, c in sorted(mv.items(), key=lambda e: (e[0][1], e[0][0]))))
            print('roomkit_cat: %s %s: %d pixels, flame %d pixels, light %d above the foot' % (k, sd, len(px0), len(mv), zf))
    for ti, (k, D) in enumerate(C.items(), len(J['torches'])):   # the castle's wall pictures (roomkit/castle.json), candles with their flame, the jewel lamp as a light without one
        out += z(k, 16) + z(D['label'], 32) + z(D.get('card', ''), 16) + struct.pack('<4B', D['w'], D['h'], D['k0'], [q['key'] for q in J['sets']].index(D.get('on', 'castle_hall')))
        for si, sd in enumerate('RL'):
            P = D[sd]; w, h, X0, Y0 = P['w'], P['h'], P['x0'], P['y0']; px = castle_px(rom, P); mv = {}; nf, dl, base = 1, 1, 0
            if D.get('light') == 'fire':
                grp = flame_group(rom, P); nf, dl, base = grp['frames'], grp['delay'], grp['base']; M = 4   # the tongue of another frame may reach over the picture's edge
                i0 = next(i for i, v in enumerate(px) if v != 0xFFFF); import base64, zlib; raw = zlib.decompress(base64.b64decode(P['data'])); n = w * h; A0 = struct.unpack_from('<h', raw, n + 2 * i0)[0]; B0 = struct.unpack_from('<h', raw, 3 * n + 2 * i0)[0]; sg = 1
                fr = [[room_px(rom, P['rooms'][0], A0 + i, B0 + j, f) for j in range(-M, h) for i in range(-M, w + M)] for f in range(nf)]; W2 = w + 2 * M; big = [0xFFFF] * (W2 * (h + M))
                for i, v in enumerate(px): big[(i // w + M) * W2 + i % w + M] = v
                WARM = lambda v: (v & 7) >= 5 and (v >> 6) < (v & 7)   # the flame's own colours: red to yellow (the stone wall behind has none)
                for i in range(len(big)):
                    c = [q[i] for q in fr]
                    if len(set(c)) > 1 and (big[i] != 0xFFFF or (not D.get('tight') and any(WARM(v) for v in c))): mv[i] = [v if WARM(v) or v == 0x1B6 or (f == 0 and big[i] != 0xFFFF) else 0xFFFF for f, v in enumerate(c)]
                px, w, h, X0, Y0 = big, W2, h + M, X0 - M, Y0 - M
            elif D.get('light') == 'lamp': base = 0x09608A
            out += struct.pack('<hhHH', X0, Y0, w, h) + struct.pack('<%dH' % len(px), *px)
            if D.get('water'):   # a falling sheet: every pixel of the moving tiles, no light
                grp = [a for q in P['rooms'] for a in roomkit.Src.get(rom, q).g['anim'] if a['base'] == 0x099E8A][0]; nf, dl = grp['frames'], grp['delay']; fr = [castle_px(rom, P, f) for f in range(nf)]; mv = {i: list(v) for i, v in enumerate(zip(*fr)) if len(set(v)) > 1}
            if base or mv:
                L = [(i % w, i // w) for i in (mv or [i for i, v in enumerate(px) if v != 0xFFFF])]; zf = -int(sum(Y0 + p[1] for p in L) / len(L))
                TORCH_FL.append(struct.pack('<HHHhhhhII', 0xFF00 | ti * 2 + si, nf, dl, 8 if sd == 'R' else 6, 6 if sd == 'R' else 8, zf, 0, base, len(mv)) + b''.join(struct.pack('<HH%dH' % len(c), i % w, i // w, *c) for i, c in sorted(mv.items())))
            print('roomkit_cat: %s %s: %d x %d, flame %d pixels' % (k, sd, w, h, len(mv)))
    return out

def mesh_blob(ops):   # the element meshes at their source positions through tools/patch_lights.py --data-bin (the same cells / triangles as the built-in light)
    tmp = os.path.join(os.path.dirname(os.path.abspath(OUT)), 'roomkit_cat_tmp' if '--part' not in sys.argv else ''); os.makedirs(tmp, exist_ok=True)
    mj = os.path.join(tmp, 'm.json'); mb = os.path.join(tmp, 'm.bin')
    json.dump({'rooms': {'1000': ops}}, open(mj, 'w'))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'patch_lights.py'), '--data-bin', mb], env=dict(os.environ, LANDSTALKER_LIGHTPROXY_JSON=mj), capture_output=True, text=True)
    if r.returncode: sys.exit('roomkit_cat: light meshes FAILED\n' + r.stdout[-1500:] + r.stderr[-1500:])
    b = open(mb, 'rb').read(); p = 8
    def u32():
        nonlocal p; v = struct.unpack_from('<I', b, p)[0]; p += 4; return v
    def skip(n):
        nonlocal p; p += (n + 3) & ~3
    nr = u32(); rows = [struct.unpack_from('<9h', b, p + 18 * i) for i in range(nr)]; skip(18 * nr)
    nm = u32(); meshes = []
    for i in range(nm):
        su, tn, nc = u32(), u32(), u32(); cells = b[p:p + 8 * nc]; skip(8 * nc); nf = u32(); tris = b[p:p + 4 * nf]; skip(4 * nf)
        meshes.append((su, tn, nc, cells, nf, tris))
    return [r for r in rows if r[0] >= 0], meshes

def elements(rom):
    lib = roomkit.lib_load(); names = sorted(json.load(open(os.path.join(DATA, 'plants.json')))['models']); SENT = (1, 2, 3)
    use = el_names(); J = castle()['pieces']                          # placeable elements (groups without a seed are parts)
    ops = []
    lt = lambda n: (lib.get(n) or J.get(n) or {}).get('light', {})
    for n in use:
        M = lt(n).get('mesh')
        if M: ops.append({'op': 'mesh', 'cells': M['cells'], 'file': os.path.abspath(os.path.join(DATA, M['file'])), 'surface': True, **({'floor': M['floor']} if 'floor' in M else {}), **({'air': True} if M.get('air') else {})})   # "air" (furniture on legs): parts floating above the ground are slabs
    rows, meshes = mesh_blob(ops) if ops else ([], [])
    out = struct.pack('<I', len(use)); mi = 0
    for n in use:
        if n in J or n in POSTS:   # a castle piece: a finished picture from its places in the original rooms
            P, X0, Y0 = castle_pic(n); L = lt(n); fp = P['footprint']; px = castle_px(rom, P); Mx = L.get('mesh')
            out += n.encode()[:23].ljust(24, b'\0') + struct.pack('<hhhhhH', 0, X0, Y0, P['w'], P['h'], len(fp)) + struct.pack('<%dH' % len(px), *px) + b''.join(struct.pack('<bbH', *q) for q in fp)
            out += struct.pack('<BB', 0, 2 if fp and not Mx else 0)
            if Mx:
                r = rows[mi]; su, tn, nc, cb, nf, tb = meshes[mi]; mi += 1
                out += struct.pack('<B', 1) + struct.pack('<hhh', Mx['src_cell'][0], Mx['src_cell'][1], Mx['src_z']) + struct.pack('<7h', *r[2:9]) + struct.pack('<III', su, tn, nc) + cb + struct.pack('<I', nf) + tb
            else: out += struct.pack('<B', 0)
            continue
        el = lib[n]; g = roomkit.src_ground(rom, el); sx, sy = el['seed']; to = (-sx + g, -sy + g)
        parts = [(lib[q], (0, 0), 0) if isinstance(q, str) else (lib[q['el']], tuple(q.get('to', (0, 0))), 2 if q.get('on_top') else 0) for q in el['parts']] if 'parts' in el else [(el, (0, 0), 0)]
        cells = {'FG': {}, 'BG': {}, 'ops': []}
        for part, off, opt in parts: roomkit.element_cells(rom, part, (to[0] + off[0], to[1] + off[1]), opt=opt, cells=cells)
        ew, eh, ergb, (rx, ry) = roomkit.render(rom, cells, backdrop=SENT)
        pix = []
        for j in range(eh):
            for i in range(ew):
                c = tuple(ergb[3 * (j * ew + i):3 * (j * ew + i) + 3]); pix.append(0xFFFF if c == SENT else rgb9(c))
        L = el.get('light', {}); fp = el.get('footprint', [])
        out += n.encode()[:23].ljust(24, b'\0') + struct.pack('<hhhhhH', g, rx - 1184, ry - 192, ew, eh, len(fp))
        out += struct.pack('<%dH' % len(pix), *pix)
        for dx, dy, w in fp: out += struct.pack('<bbH', dx, dy, w)
        pl = L.get('plants', []); out += struct.pack('<BB', len(pl), 1 if L.get('plantcells') else 2 if L.get('flat') else 0)   # 2 = "flat": no light model yet, its cells cast / carry no shape (ownroom_compose.c light op 1)
        for m, ox, oy, oz in pl: out += struct.pack('<Bhhh', names.index(m), ox, oy, oz)
        Mx = L.get('mesh')
        if Mx:
            r = rows[mi]; su, tn, nc, cb, nf, tb = meshes[mi]; mi += 1
            out += struct.pack('<B', 1) + struct.pack('<hhh', Mx['src_cell'][0], Mx['src_cell'][1], Mx['src_z']) + struct.pack('<7h', *r[2:9])
            out += struct.pack('<III', su, tn, nc) + cb + struct.pack('<I', nf) + tb
        else: out += struct.pack('<B', 0)
    return out

def flames(rom):   # section FLAM (2026-12-22, user: the flame as its own part, it moves and gives light): u16 n; per flame u16 element index (order of elements()), u16 frames,
    # u16 delay (game loop steps per frame), int16 light point x, y, z (world units from the corner of the element's cell, on its floor), int16 own (radius of its stand: no shadow from it), u32 kind
    # (AnimatedTilesetData base = the light's colour / reach, patch_lights.py lk_lt_isflame), u32 pixels; per pixel u16 u, v in the element's picture + one colour per frame (0xFFFF = see-through)
    lib = roomkit.lib_load(); use = el_names(); SENT = (1, 2, 3); out = b''; nfl = 0; J = castle()['pieces']
    for ei, n in enumerate(use):
        if n in J or n in POSTS:
            P, X0, Y0 = castle_pic(n)
            if not P.get('flame'): continue
            a = flame_group(rom, P); fr = [castle_px(rom, P, f) for f in range(a['frames'])]; px = [(i, c) for i, c in enumerate(zip(*fr)) if len(set(c)) > 1]
            assert px, 'flame %s: nothing moves' % n
            out += struct.pack('<HHHhhhhII', ei, a['frames'], a['delay'], *P['flame'], 24, a['base'], len(px)) + b''.join(struct.pack('<HH%dH' % len(c), i % P['w'], i // P['w'], *c) for i, c in px); nfl += 1
            print('roomkit_cat: flame %s: %d pixels' % (n, len(px))); continue
        el = lib[n]
        if not el.get('flame'): continue
        s = roomkit.Src.get(rom, el['src']); used = {wd & 0x7FF for c in el['fg'] for wd in s.g['blocks'][s.arr['FG'].get(tuple(c), 0) & 0x3FF]}
        grp = [a for a in s.g['anim'] if any(a['dest'] // 32 <= t < (a['dest'] + 2 * a['words']) // 32 for t in used)]
        assert len(grp) == 1, 'flame %s: %d animated tile groups' % (n, len(grp))
        a = grp[0]; tp0 = s.tp; g = roomkit.src_ground(rom, el); to = (-el['seed'][0] + g, -el['seed'][1] + g); pics = []; keep = set()
        tps = [romrender.tile_cache(romgfx.apply_anim(s.g['tiles'], rom, s.g['anim'], f)) for f in range(a['frames'])]
        if el.get('blob'):   # the mask of every frame (a flame tongue of frame 1 is no part of frame 0's mask)
            for t in tps: s.tp = t; roomkit._blob_cache.pop(id(el), None); keep |= roomkit.blob_keep(rom, el)
            roomkit._blob_cache[id(el)] = keep
        for t in tps: s.tp = t; pics.append(roomkit.render(rom, roomkit.element_cells(rom, el, to), backdrop=SENT))
        s.tp = tp0; roomkit._blob_cache.pop(id(el), None)
        ew, eh, _, (rx, ry) = pics[0]; px = []
        for i in range(ew * eh):
            c = [tuple(q[2][3 * i:3 * i + 3]) for q in pics]
            if len(set(c)) > 1: px.append((i % ew, i // ew, [0xFFFF if k == SENT else rgb9(k) for k in c]))
        assert px, 'flame %s: nothing moves' % n
        cu = (min(q[0] for q in px) + max(q[0] for q in px) + 1) / 2 + rx - 1184; cv = (min(q[1] for q in px) + max(q[1] for q in px) + 1) / 2 + ry - 192   # the flame's middle: picture column = x - y, row = (x + y) / 2 - z
        lp = el['flame'].get('at') if isinstance(el['flame'], dict) else None   # {'at': [x, y, z]}: a measured light point (brazier: its stand's axis, 5 above the bowl, as LK_GLCARRIER)
        lp = lp or [int(8.5 + cu / 2), int(8.5 - cu / 2), int(8.5 - cv)]
        kind = {0x09700A: 0x096E8A}.get(a['base'], a['base'])   # (the crypt group also holds water and is re-checked in the ROM room's tile map: as a wall torch flame)
        out += struct.pack('<HHHhhhhII', ei, a['frames'], a['delay'], *lp, 12, kind, len(px)); nfl += 1
        for u, v, c in px: out += struct.pack('<HH%dH' % len(c), u, v, *c)
        print('roomkit_cat: flame %s: %d pixels, %d frames, light at %d, %d, %d' % (n, len(px), a['frames'], *lp))
    return struct.pack('<H', nfl + len(TORCH_FL)) + out + b''.join(TORCH_FL)

def houses(rom):   # house kits (roomkit/houses.json, tools/housestudy/kit.py; editor tab Houses, 2026-12-21): pieces as source positions of plane A -> colours of the player's ROM
    import base64, zlib
    J = json.load(open(os.path.join(HERE, '..', 'roomkit', 'houses.json'))); st = [k for k in J if k != 'about']; out = struct.pack('<B', len(st))
    for k in st:
        S = J[k]; g, r, pa, pb, pal = romrender.rom_planes(rom, S['room']); tp = romrender.tile_cache(g['tiles']); memo = {}
        rooms = {S['room']: ((pa, pb), pal, tp)}
        def col(U, V, rm=S['room']):
            if U == -2: return 0xFFFF                                             # see-through
            if U == -1: return rgb9([(0, 0, 0), (0, 72, 36), (72, 72, 36)][V])    # the kit's own dark edge colours
            if (rm, U, V) not in memo:
                if rm not in rooms: g2, r2, a2, b2, l2 = romrender.rom_planes(rom, rm); rooms[rm] = ((a2, b2), l2, romrender.tile_cache(g2['tiles']))   # an extra from the other village
                qa, ql, qt = rooms[rm]; memo[(rm, U, V)] = 0xFFFF if S.get('both') else 0
                for q in qa if S.get('both') else qa[:1]:                         # "both" (town house, church 2026-12-22): plane B where A is empty
                    t = q.t.get((U // 8, V // 8)); i = qt(t[0], t[3], t[4])[V % 8][U % 8] if t else 0
                    if i or not S.get('both'): memo[(rm, U, V)] = rgb9(ql(t[1], i)); break
            return memo[(rm, U, V)]
        out += k.encode()[:23].ljust(24, b'\0') + S['name'].encode()[:31].ljust(32, b'\0') + struct.pack('<hhhhhH', S['r0'], S['dz'], S['foot'], S.get('low', 0), S.get('style', 0), len(S['pieces']))
        for n, w, h, off, b, *rm in S['pieces']:
            q = struct.unpack('<%dh' % (2 * w * h), zlib.decompress(base64.b64decode(b))); out += struct.pack('<hhh', w, h, off) + struct.pack('<%dH' % (w * h), *([q[2 * i] & 0xFFFF for i in range(w * h)] if rm == ['raw'] else [col(q[2 * i], q[2 * i + 1], *rm) for i in range(w * h)]))
        if S.get('style') == 3:                                                   # a building of fixed size (the church): its measured light model, packed as in elements()
            M = S['mesh']; rows, ms = mesh_blob([{'op': 'mesh', 'cells': M['cells'], 'file': os.path.abspath(os.path.join(DATA, M['file'])), 'surface': True, 'floor': M['floor']}]); su, tn, nc, cb, nf, tb = ms[0]
            out += struct.pack('<hhh', *M['src_cell'], M['src_z']) + struct.pack('<7h', *rows[0][2:9]) + struct.pack('<III', su, tn, nc) + cb + struct.pack('<I', nf) + tb
    return out

def border(rom, bd):
    import roomkit_border as RB
    m = RB.make(rom, bd); return RB.table(m, rgb9, RB.frames(m, bd))
# The slow parts run in processes of their own (2026-12-23: 4 min -> about 1): 'roomkit_cat.py ROM OUT SET --part NAME FILE' writes one pickled result; a part that fails is simply computed here.
PART = {}
BORDER_SPLIT = (('magma',), ('magma_crack_1',), ('magma_crack_2', 'magma_crack_3'), ())   # () = every other border ground
def part(rom, name, setname):
    if name == 'stairs': return stairs(rom, setname)
    if name == 'elements': return elements(rom)
    if name == 'kit': kw = kit_walls(rom); return kw, flames(rom)
    k = int(name[1:]); L = [e for e in json.load(open(os.path.join(T.KIT, 'grounds.json')))['grounds'] if e.get('border')]; own = {q for t in BORDER_SPLIT for q in t}
    return {e['key']: border(rom, e['border']) for e in L if (e['key'] in BORDER_SPLIT[k] if BORDER_SPLIT[k] else e['key'] not in own)}
def start_parts(setname):
    P = {}; tmp = os.path.join(os.path.dirname(os.path.abspath(OUT)), 'roomkit_cat_tmp'); os.makedirs(tmp, exist_ok=True)
    if (os.cpu_count() or 1) < 3: return P
    for n in ['b%d' % i for i in range(len(BORDER_SPLIT))] + ['stairs', 'elements', 'kit']:
        f = os.path.join(tmp, 'part_%s.bin' % n)
        if os.path.exists(f): os.remove(f)
        try: P[n] = (subprocess.Popen([sys.executable, os.path.abspath(__file__), sys.argv[1], os.path.join(tmp, n, 'x.cat'), setname, '--part', n, f], stdout=subprocess.PIPE, stderr=subprocess.STDOUT), f)
        except OSError: pass
    return P
def take_part(P, name, fn):
    import pickle
    if name in P:
        o = P[name][0].communicate()[0]
        try: v = pickle.load(open(P[name][1], 'rb')); sys.stdout.write(o.decode('utf-8', 'replace')); os.remove(P[name][1]); return v
        except Exception: print('roomkit_cat: part %s again in one piece' % name, flush=True)
    return fn()

if __name__ == '__main__':
    rom = open(sys.argv[1], 'rb').read(); OUT = sys.argv[2]; setname = sys.argv[3] if len(sys.argv) > 3 else 'destel_terrace'
    if '--part' in sys.argv:
        import pickle
        n, f = sys.argv[sys.argv.index('--part') + 1:][:2]; v = part(rom, n, setname); pickle.dump(v, open(f + '.tmp', 'wb')); os.replace(f + '.tmp', f); sys.exit(0)
    print('roomkit_cat: cutting the room kit pieces from the ROM (once; about a minute) ...', flush=True)
    B = Blocks(rom); PS = start_parts(setname)
    t = terrain(rom, B, setname); x = exit_looks(rom, B, setname); s = take_part(PS, 'stairs', lambda: stairs(rom, setname)); PART['borders'] = {}
    for i in range(len(BORDER_SPLIT)): PART['borders'].update(take_part(PS, 'b%d' % i, lambda: part(rom, 'b%d' % i, setname)))
    e = take_part(PS, 'elements', lambda: elements(rom)); gr, ng = grounds(B); ws = wall_sets(rom, B); bw = back_walls(rom, B); fg = figures(rom); ld = ladders(rom); hs = houses(rom); kw, fl = take_part(PS, 'kit', lambda: part(rom, 'kit', setname))
    data = b'LKCAT001' + sec('BLKS', B.blob()) + sec('TERR', setname.encode()[:23].ljust(24, b'\0') + t) + sec('EXIT', x) + sec('STAI', s) + sec('ELEM', e) + sec('FLAM', fl) + sec('GRN8', gr) + sec('KWA4', kw) + sec('ELBX', castle_boxes(el_names())) + sec('ELNM', kit_names(el_names())) + sec('KSTA', kit_stairs()) + sec('CSTR', castle_stair(rom)) + sec('WALS', ws) + sec('BWAL', bw) + sec('LADR', ld) + sec('HOUS', hs) + sec('FIGS', fg[0]) + sec('FIGW', fg[1]) + sec('FIGP', fg[2]) + sec('FIGG', fg[3]) + sec('BORG', B.borg()) + sec('END ', b'')
    tmp = OUT + '.tmp'; open(tmp, 'wb').write(data); os.replace(tmp, OUT)
    print('roomkit_cat: %s (%.1f MB): %d blocks, %d grounds, set %s' % (OUT, len(data) / 1e6, len(B.data), ng, setname))
