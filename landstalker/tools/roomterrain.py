#!/usr/bin/env python3
"""roomterrain.py -- paint own ground / terraces from a SET of original pieces (room kit, docs/ROOM_EDITOR_PLAN.md).

The player (or Claude) paints floor cells with heights; the picture is built from a set (roomkit/sets/*.json) of pieces
taken from the original rooms (user idea 2026-12-03: a fixed, approved set per ground kind, nothing guessed):
  * every picture block belongs to the floor cell its centre shows ("owner"); a straight piece = all blocks a cell owns,
    copied from the same offsets of an approved source cell (key: the cell's 3 x 3 height differences + parity along the wall);
  * corners, wall ends and inner corners are cut pixel by pixel: each pixel is taken from the STRAIGHT wall its surface
    belongs to (light face / dark face / lip / foot of the nearest edge), so pattern and height always meet at the seam.
Geometry (V, 2026-12-03): picture point (sx, sy) relative to BG block (0, 0) of the room's 74 x 74 arrays: sx = 16 (x - y),
sy = 8 (x + y) - 16 z - 192 for floor point (x, y) at height z in height map cells (HM cell (hx, hy) at height h = BG block
(hx + 12 - h, hy + 12 - h)); the nearest surface along a pixel's ray is the one with the largest z (cast()).
Only recipes are in git; the pictures come from the player's ROM.

Use:  python3 tools/roomterrain.py ROM SPEC.json out.png
      SPEC = {"set": "destel_terrace", "size": [W, H], "ground": 1, "boxes": [[x0, y0, x1, y1, height], ...]}"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import romroom, roomkit, romrender

KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'roomkit')
NB8 = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]

def cast(H, sx, sy):
    """picture point -> (kind, z, depth below the column top, cell) of the nearest surface; kind 'T' top, 'X' face to +x, 'Y' face to +y"""
    a = sx / 16.0; b = sy / 8.0
    x0 = (b + a) / 2.0; y0 = (b - a) / 2.0            # the ray: floor point (x0 + z, y0 + z) at height z
    pts = []
    for z0 in (x0, y0):
        k = math.floor(z0) + 1
        while k - z0 < 16:
            if k - z0 > 0: pts.append(k - z0)
            k += 1
    seg = [0.0] + sorted(set(p for p in pts if p < 16)) + [16.0]
    for i in range(len(seg) - 1, 0, -1):
        za, zb = seg[i - 1], seg[i]
        c = (math.floor(x0 + (za + zb) / 2), math.floor(y0 + (za + zb) / 2))
        h = H(c)
        if h is None or h < za: continue
        if h < zb: return ('T', h, 0, c)
        return ('X' if abs((x0 + zb) - round(x0 + zb)) < 1e-9 else 'Y', zb, h - zb, c)
    return None

def bg_xy(X, Y):
    return 16 * (X - Y), 8 * (X + Y) - 192

def config(H, c):
    h = H(c)
    return tuple(None if H((c[0] + i, c[1] + j)) is None else max(-4, min(4, H((c[0] + i, c[1] + j)) - h)) for i, j in NB8)

def along(H, c, cfg):
    """parity along the wall (the original wall patterns repeat every 2 cells)"""
    return ((c[1] if (cfg[3] or cfg[4]) else c[0]) - H(c)) & 1

def room_H(rom, room):
    d = romroom.decode(rom, room); hm = romroom.arrays(d)['HM']; W, Hh = d['hm_w'], d['hm_h']
    def H(c):
        if not (0 <= c[0] < W and 0 <= c[1] < Hh): return None
        v = hm[c]; return None if v == 0x4000 else (v >> 8) & 15
    return H

def owned_by(H, cell):
    """BG blocks whose centre shows `cell`, as offsets from the cell's top block"""
    h = H(cell); X0, Y0 = cell[0] + 12 - h, cell[1] + 12 - h; out = {}
    for dX in range(-2, 8):
        for dY in range(-2, 8):
            sx, sy = bg_xy(X0 + dX, Y0 + dY); r = cast(H, sx + 8, sy + 8)
            if r and r[3] == cell: out[(dX, dY)] = (X0 + dX, Y0 + dY)
    return out

class TerrainSet:
    def __init__(self, rom, name):
        self.rom = rom; self.d = json.load(open(os.path.join(KIT, 'sets', name + '.json')))
        self.step = self.d.get('step', 4)   # wall height of one step (Destel terrace 4; magma steps 1, 2026-12-12)
        self.palr = self.d.get('palette_room'); self.remap = self.d.get('palette_remap')   # optional palette swap: pieces drawn in this room's palette (same tileset; red cave 2026-12-12)
        self.grass = (roomkit.pal_swap(self.d['grass']['room'], self.palr, self.remap), self.d['grass']['bg_block'])
        self.pieces = {}; self.arr = {}; self.cache = {}; self.fgw = {}   # fgw: (cfg, parity) -> {offset: (top, bottom) FG words} for pieces with "fg": true (the C composer's catalogue combines FG over BG)
        for p in self.d['pieces']:
            r = p['room']
            if r not in self.arr: self.arr[r] = (romroom.arrays(romroom.decode(rom, r)), room_H(rom, r))
            for par, xy in p['by_parity'].items():
                a, Hs = self.arr[r]; sc = tuple(xy)
                own = owned_by(Hs, sc)
                self.pieces[(tuple(p['cfg']), int(par))] = {off: (roomkit.pal_swap(r, self.palr, self.remap), a['BG'].get(XY, 0)) for off, XY in own.items()}
                if p.get('fg'): self.fgw[(tuple(p['cfg']), int(par))] = {off: (a['FG'].get((XY[0], XY[1] - 1), 0), a['FG'].get((XY[0] + 1, XY[1]), 0)) for off, XY in own.items()}   # (top, bottom) FG words over BG (X, Y): roomkit_cat Blocks.combo
        gc = self.d['grass'].get('cell'); self.grass_fg = (0, 0)
        if gc:   # the plain ground block from a cell (BG + FG)
            r = self.d['grass']['room']
            if r not in self.arr: self.arr[r] = (romroom.arrays(romroom.decode(rom, r)), room_H(rom, r))
            a, Hs = self.arr[r]; h = Hs(tuple(gc)); X, Y = gc[0] + 12 - h, gc[1] + 12 - h
            self.grass = (roomkit.pal_swap(r, self.palr, self.remap), a['BG'].get((X, Y), 0)); self.grass_fg = (a['FG'].get((X, Y - 1), 0), a['FG'].get((X + 1, Y), 0))
    def straight_block(self, wkey, X, Y):
        """BG (room, word) of block (X, Y) in a straight world: ('x' | 'y', k, hi, lo) = height hi up to row / column k, lo beyond"""
        if wkey is None: return self.grass
        if (wkey, X, Y) in self.cache: return self.cache[(wkey, X, Y)]
        key0 = wkey; wkey = wkey[:4]
        axis, k, hi, lo = wkey
        if lo == 'void':                                             # front edge to the void: the set's edge piece (cfg with null = outside)
            Hw = (lambda c: hi if c[0] <= k else None) if axis == 'x' else (lambda c: hi if c[1] <= k else None)
            sx, sy = bg_xy(X, Y); r = cast(Hw, sx + 8, sy + 8); out = self.grass
            if r and r[0] == 'T':
                c = r[3]; cfg = config(Hw, c); piece = self.pieces.get((cfg, along(Hw, c, cfg)))
                if piece: out = piece.get((X - (c[0] + 12 - hi), Y - (c[1] + 12 - hi)), self.grass)
            self.cache[(key0, X, Y)] = out
            return out
        if hi - lo != 4:                                             # a shorter step (stair side, 1..3 high): the top of a 4 high wall / the foot of one
            hi, lo = (lo + 4, lo) if key0[4:] == ('foot',) else (hi, hi - 4)
        Hw = (lambda c: hi if c[0] <= k else lo) if axis == 'x' else (lambda c: hi if c[1] <= k else lo)
        sx, sy = bg_xy(X, Y); r = cast(Hw, sx + 8, sy + 8); out = self.grass
        if r:
            c = r[3]; h = Hw(c); cfg = config(Hw, c)
            if any(cfg):
                piece = self.pieces.get((cfg, along(Hw, c, cfg)))
                out = piece.get((X - (c[0] + 12 - h), Y - (c[1] + 12 - h))) if piece else None
        self.cache[(key0, X, Y)] = out
        return out

def world_of(H, r, sx, sy):
    """which straight world a picture point belongs to (None = plain ground, 'skip' = black: the side of a cell towards the void outside the
    room, which the original leaves black; ('y', k, h, 'void') = the front edge to the void, drawn with the set's edge piece)"""
    kind, z, dd, c = r; h = H(c)
    if kind == 'Y' and H((c[0], c[1] + 1)) is None: return 'skip'
    if kind == 'X' and H((c[0] + 1, c[1])) is None: return 'skip'
    lo = lambda q: H(q) is not None and H(q) < h; hi = lambda q: H(q) is not None and H(q) > h
    if kind == 'Y': return ('y', c[1], h, H((c[0], c[1] + 1)))
    if kind == 'X': return ('x', c[0], h, H((c[0] + 1, c[1])))
    a = sx / 16.0; b = sy / 8.0; fx = (b + a) / 2 + z - c[0]; fy = (b - a) / 2 + z - c[1]     # position inside the cell 0..1
    cand = []
    if H((c[0], c[1] + 1)) is None: cand.append((1 - fy, ('y', c[1], h, 'void')))                 # front edge to the void (V: Destel 726 cells 12..15 / 47)
    if lo((c[0], c[1] + 1)): cand.append((1 - fy, ('y', c[1], h, H((c[0], c[1] + 1)))))       # lip of a light wall in front
    if lo((c[0] + 1, c[1])): cand.append((1 - fx, ('x', c[0], h, H((c[0] + 1, c[1])))))       # lip of a dark wall
    if hi((c[0], c[1] - 1)): cand.append((fy, ('y', c[1] - 1, H((c[0], c[1] - 1)), h, 'foot')))   # foot of a light wall behind
    if hi((c[0] - 1, c[1])): cand.append((fx, ('x', c[0] - 1, H((c[0] - 1, c[1])), h, 'foot')))   # foot of a dark wall
    if not cand and hi((c[0] - 1, c[1] - 1)):                                                  # inner corner foot
        hh = H((c[0] - 1, c[1] - 1)); cand = [(fy, ('y', c[1] - 1, hh, h, 'foot')), (fx, ('x', c[0] - 1, hh, h, 'foot'))]
    if not cand and lo((c[0] + 1, c[1] + 1)):                                                  # outer corner lip
        lo = H((c[0] + 1, c[1] + 1)); cand = [(1 - fy, ('y', c[1], h, lo)), (1 - fx, ('x', c[0], h, lo))]
    return min(cand)[1] if cand else None

def paint(rom, spec):
    """-> (w, h, rgb, missing pixels)"""
    ts = TerrainSet(rom, spec.get('set', 'destel_terrace'))
    W, Hh = spec['size']; g = spec.get('ground', 1)
    hm = {(x, y): g for y in range(Hh) for x in range(W)}
    for x0, y0, x1, y1, h in spec.get('boxes', []):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): hm[(x, y)] = h
    H = lambda c: hm.get(c, g)
    inside = lambda c: 0 <= c[0] < W and 0 <= c[1] < Hh
    blocks = [(X, Y) for X in range(74) for Y in range(74)
              if (lambda r: r is not None and inside(r[3]))(cast(H, bg_xy(X, Y)[0] + 8, bg_xy(X, Y)[1] + 8))]
    x0 = min(16 * (X - Y) for X, Y in blocks); y0 = min(8 * (X + Y) for X, Y in blocks)
    PW = max(16 * (X - Y) for X, Y in blocks) - x0 + 16; PH = max(8 * (X + Y) for X, Y in blocks) - y0 + 16
    out = bytearray(PW * PH * 3); bad = 0
    for X, Y in blocks:
        sx, sy = bg_xy(X, Y)
        for v in range(16):
            for u in range(16):
                px, py = sx + u + 0.5, sy + v + 0.5                       # pixel centre (pixel edges lie on cell edges)
                r = cast(H, px, py)
                if r is None: continue
                rw = ts.straight_block(world_of(H, r, px, py), X, Y)
                if rw is None: col = (255, 0, 255); bad += 1
                else:
                    s = roomkit.Src.get(rom, rw[0]); wd = s.g['blocks'][rw[1] & 0x3FF][(v // 8) * 2 + u // 8]
                    i = s.tp(wd & 0x7FF, (wd >> 11) & 1, (wd >> 12) & 1)[v % 8][u % 8]
                    col = romrender.md_to_rgb(s.pal0[i]) if i else (0, 0, 0)
                o = 3 * ((16 * (X - Y) - x0 + u) + (8 * (X + Y) - y0 + v) * PW); out[o:o + 3] = bytes(col)
    return PW, PH, bytes(out), bad

if __name__ == '__main__':
    rom = open(sys.argv[1], 'rb').read()
    W, H, rgb, bad = paint(rom, json.load(open(sys.argv[2])))
    romrender.png(sys.argv[3], W, H, rgb)
    print('terrain: %d x %d px -> %s%s' % (W, H, sys.argv[3], ', %d pixels without a piece (magenta)' % bad if bad else ''))
