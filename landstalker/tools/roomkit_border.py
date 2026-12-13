#!/usr/bin/env python3
"""roomkit_border.py -- GROUNDS WITH A BORDER for own rooms (rugs, the Tibor dirt path, later the Destel channels): which original pixels a
cell shows depends on which of its neighbours carry the same material (autotile like RPG Maker, but cut from the ORIGINAL rooms).
Room editor plan 'Ground palette + editor redesign' (2026-12-11; recipes approved by the user picture by picture in the scratch folder
lktest/boden/teppich: autotile.py = Mat, dual.py = Dual; moved here unchanged in their decisions, without PIL).

  Mat  (rugs):  the material = connected cells around a seed cell whose quadrant centres show the seed's interior colours; every quadrant of a
                material cell takes the original pixel at the same spot of a source cell with the same neighbour pattern (side x, side y, diagonal);
                inner corners the original lacks = the edge piece whose border is nearer (Chebyshev join); outer corners optionally composed.
  Dual (path):  corner ('dual grid') method: every quadrant of every cell NEAR the material looks at the 4 cells around its corner, so a fringe that
                reaches into the neighbour cell comes along; patterns the original never shows (path ends) = the nearer straight edge.

table(m) evaluates a material for every 3 x 3 neighbourhood (512 patterns) and quadrant once (tools/roomkit_cat.py, at the player's first start):
the composer (tools/ownroom_compose.c) then only looks the pixel up.  Pixel order inside a cell = QPIX (same in C: lkr_qpix)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roomterrain as T, roomkit, romroom

Q4 = ((0.25, 0.25), (0.75, 0.25), (0.25, 0.75), (0.75, 0.75))

class Px(tuple):
    """an RGB colour that remembers where in the source picture it was read (loc = (x, y)): the moving frames read the same spot"""
    loc = None
def _px(rgb, w, x, y):
    i = 3 * (y * w + x); p = Px((rgb[i], rgb[i + 1], rgb[i + 2])); p.loc = (x, y); return p
NONE = None   # 'leave the ground'

def qpix():
    """the pixels of one cell top in screen offsets from the cell's top corner (16 (x - y), 8 (x + y) - 16 h): per quadrant 0..3
    (qx < 0 / > 0, qy < 0 / > 0 -> q = (qx > 0) + 2 (qy > 0)) the list of (ox, oy, fx, fy), oy 0..15 then ox -16..15"""
    out = [[], [], [], []]
    for oy in range(16):
        for ox in range(-16, 16):
            a = (ox + 0.5) / 16.0; b = (oy + 0.5) / 8.0; fx = (b + a) / 2; fy = (b - a) / 2
            if 0 <= fx < 1 and 0 <= fy < 1: out[(fx >= 0.5) + 2 * (fy >= 0.5)].append((ox, oy, fx, fy))
    return out
QPIX = qpix()

class Mat:
    def __init__(self, rom, room, seed, fg_ids=(), extra_pal=(), floor=None, compose_outer=False, center=False, Hover=None, extra_holes=(), fill_holes=True, mat_cols=None, min_hits=5, box=None):
        self.compose_outer = compose_outer
        self.room = room; a = romroom.arrays(romroom.decode(rom, room))
        cells = {'BG': {p: [(room, v, 0)] for p, v in a['BG'].items() if v & 0x3FF},
                 'FG': {p: [(room, v, 0)] for p, v in a['FG'].items() if (v & 0x3FF) and (fg_ids == 'all' or (v & 0x3FF) in fg_ids)}}
        self.w, self.h, self.rgb, self.o = roomkit.render(rom, cells); self.cells = cells; self.rom = rom
        self.H = Hover if Hover is not None else T.room_H(rom, room)
        self.inner = set()
        for i in range(9):
            for j in range(9): self.inner.add(self.px(seed, 0.3 + 0.05 * i, 0.3 + 0.05 * j))
        hs = self.H(seed); C = {seed}; todo = [] if box else [seed]
        if box: C = {(x, y) for x in range(box[0], box[2] + 1) for y in range(box[1], box[3] + 1) if self.H((x, y)) == hs}   # the material = this rectangle (V: 726 flower bed = 3 x 3 blossoms + the tuft ring = 5 x 5 cells)
        while todo:
            c = todo.pop()
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (c[0] + d[0], c[1] + d[1])
                if n in C or self.H(n) != hs: continue
                if mat_cols is not None: ok = sum(self.px(n, (i + 0.5) / 8, (j + 0.5) / 8) in mat_cols for i in range(8) for j in range(8)) >= min_hits   # (of 64 samples)   # the material by its own colours (V: 726 flower beds: blossoms dither over grass)
                else: ok = (self.px(n, 0.5, 0.5) in self.inner) if center else any(self.px(n, fx, fy) in self.inner for fx, fy in Q4)
                if ok: C.add(n); todo.append(n)
        if floor is not None and not center:   # border in its OWN cells (V: room 685): neighbours of the same height without floor colour at 2+ quadrant centres
            fl = set(self.px(floor, 0.1 + 0.1 * i, 0.1 + 0.1 * j) for i in range(9) for j in range(9))
            for c in list(C):
                for d in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                    n = (c[0] + d[0], c[1] + d[1])
                    if n not in C and self.H(n) == hs and sum(self.px(n, fx, fy) not in fl for fx, fy in Q4) >= 2: C.add(n)
        xs = [c[0] for c in C]; ys = [c[1] for c in C]; self.holes = set()   # holes = objects on the material (V: crystal ball on the 685 rug): material for the keys, never a source
        for x in (range(min(xs), max(xs) + 1) if fill_holes else ()):
            for y in range(min(ys), max(ys) + 1):
                if (x, y) not in C and all(any((x + d[0] * k, y + d[1] * k) in C for k in range(1, 30)) for d in ((1, 0), (-1, 0), (0, 1), (0, -1))): self.holes.add((x, y))
        self.holes |= set(extra_holes)
        C = C | self.holes; self.C = C
        self.pal = set(self.inner) | set(extra_pal)   # border colours = what the edge cells show that the interior does not
        for c in C:
            for t in range(21):
                for q in ((t / 20, 0.02), (t / 20, 0.98), (0.02, t / 20), (0.98, t / 20), (t / 20, 0.2), (t / 20, 0.8), (0.2, t / 20), (0.8, t / 20)):
                    if not self.key(C, c, 1 if q[0] > 0.5 else -1, 1 if q[1] > 0.5 else -1) == (True, True, True): self.pal.add(self.px(c, *q))
        self.src = {}
        for c in C - self.holes:
            if any((c[0] + i, c[1] + j) in self.holes for i in (-1, 0, 1) for j in (-1, 0, 1)): continue
            for qx in (-1, 1):
                for qy in (-1, 1):
                    k = (qx, qy) + self.key(C, c, qx, qy)
                    score = sum((c[0] + i, c[1] + j) in C for i in range(-2, 3) for j in range(-2, 3))
                    self.src.setdefault(k, []).append((score, c))
        for k in self.src: self.src[k].sort(reverse=True)
    def px(self, c, fx, fy):
        h = self.H(c)
        if h is None: return (0, 0, 0)
        x0, y0 = c[0] + fx - h, c[1] + fy - h
        x = int(math.floor(16 * (x0 - y0) - self.o[0] + 1184)); y = int(math.floor(8 * (x0 + y0) + 192 - self.o[1]))
        if not (0 <= x < self.w and 0 <= y < self.h): return (0, 0, 0)
        return _px(self.rgb, self.w, x, y)
    @staticmethod
    def key(Cs, c, qx, qy):
        nx, ny = (c[0] + qx, c[1]) in Cs, (c[0], c[1] + qy) in Cs
        return (nx, ny, nx and ny and (c[0] + qx, c[1] + qy) in Cs)
    def sample(self, k, fx, fy):
        first = None
        for sc, s in self.src[k]:
            p = self.px(s, fx, fy)
            if first is None: first = p
            if p in self.pal: return p
        return first
    def pixel(self, Cs, c, fx, fy):
        qx = -1 if fx < 0.5 else 1; qy = -1 if fy < 0.5 else 1
        k = (qx, qy) + self.key(Cs, c, qx, qy)
        if self.compose_outer and k[2:] == (False, False, False):
            dx = fx if qx < 0 else 1 - fx; dy = fy if qy < 0 else 1 - fy
            ke = (qx, qy, False, True, False) if dx < dy else (qx, qy, True, False, False)
            if ke in self.src: return self.sample(ke, fx, fy)
        if k in self.src: return self.sample(k, fx, fy)
        if k[2:] == (True, True, False):
            dx = fx if qx < 0 else 1 - fx; dy = fy if qy < 0 else 1 - fy
            ke = (qx, qy, True, False, False) if dx < dy else (qx, qy, False, True, False)
            if ke in self.src: return self.sample(ke, fx, fy)
        if k[2:] == (True, True, True) and (qx, qy, True, True, True) not in self.src:
            for kk in self.src:
                if kk[2:] == (True, True, True): return self.sample(kk, fx, fy)
        return NONE
    def cellpixel(self, Cs, c, fx, fy):   # what table() evaluates: None = leave the ground
        return self.pixel(Cs, c, fx, fy) if c in Cs else NONE

class Dual(Mat):
    def __init__(self, rom, room, seed, floor=None, **kw):
        Mat.__init__(self, rom, room, seed, floor=floor, **kw)
        self.build_sources(seed)
    def build_sources(self, seed):
        C = self.C; hs = self.H(seed); self.dsrc = {}; self.dsrc9 = {}
        ring = {(c[0] + i, c[1] + j) for c in C for i in (-1, 0, 1) for j in (-1, 0, 1)}
        near_hole = {(h[0] + i, h[1] + j) for h in self.holes for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2)}
        for c in ring:
            if c in self.holes or c in near_hole or self.H(c) != hs: continue
            if any(self.H((c[0] + i, c[1] + j)) != hs for i in (-1, 0, 1) for j in (-1, 0, 1)): continue
            for qx in (-1, 1):
                for qy in (-1, 1):
                    k = (qx, qy) + self.bits(C, c, qx, qy)
                    score = sum(((c[0] + i, c[1] + j) in C) == (c in C) for i in range(-2, 3) for j in range(-2, 3))
                    self.dsrc.setdefault(k, []).append((score, c))
                    k9 = (qx, qy) + self.nine(C, c)
                    self.dsrc9.setdefault(k9, []).append((score, c))
        for k in self.dsrc: self.dsrc[k].sort(reverse=True)
        for k in self.dsrc9: self.dsrc9[k].sort(reverse=True)
    @staticmethod
    def nine(Cs, c): return tuple((c[0] + i, c[1] + j) in Cs for j in (-1, 0, 1) for i in (-1, 0, 1))
    @staticmethod
    def bits(Cs, c, qx, qy): return (c in Cs, (c[0] + qx, c[1]) in Cs, (c[0], c[1] + qy) in Cs, (c[0] + qx, c[1] + qy) in Cs)
    def dsample(self, k, fx, fy):
        first = None
        for sc, s in self.dsrc[k]:
            p = self.px(s, fx, fy)
            if first is None: first = p
            if k[2] is False or p in self.pal: return p
        return first
    def cellpixel(self, Cs, c, fx, fy):
        qx = -1 if fx < 0.5 else 1; qy = -1 if fy < 0.5 else 1
        b = self.bits(Cs, c, qx, qy); k = (qx, qy) + b
        if not any(b): return NONE
        k9 = (qx, qy) + self.nine(Cs, c); bad = getattr(self, 'badsrc', set())
        if getattr(self, 'use9', False) and k9 in self.dsrc9 and (all(b) or self.dsrc9[k9][0][1] not in bad or not (k in self.dsrc and self.dsrc[k][0][1] not in bad)):
            first = None
            for sc, s in self.dsrc9[k9]:
                p = self.px(s, fx, fy)
                if first is None: first = p
                if not k[2] or p in self.pal: return p
            return first
        if k in self.dsrc: return self.dsample(k, fx, fy)
        Kx, Ky = c[0] + (1 if qx > 0 else 0), c[1] + (1 if qy > 0 else 0)
        four = [(Kx - 1, Ky - 1), (Kx, Ky - 1), (Kx - 1, Ky), (Kx, Ky)]
        mat = [q for q in four if q in Cs]
        if len(mat) in (1, 3):
            odd = mat[0] if len(mat) == 1 else [q for q in four if q not in Cs][0]
            sx = 1 if odd[0] == Kx else -1; sy = 1 if odd[1] == Ky else -1
            u = (c[0] + fx - Kx) * sx; v = (c[1] + fy - Ky) * sy
            partner = (odd[0], odd[1] - sy) if u < v else (odd[0] - sx, odd[1])
            C2 = (Cs | {partner}) if len(mat) == 1 else (Cs - {partner})
            k2 = (qx, qy) + self.bits(C2, c, qx, qy)
            if k2 in self.dsrc: return self.dsample(k2, fx, fy)
        if b[0]: return self.pixel(Cs, c, fx, fy)
        return NONE

class Carpet(Mat):
    """the throne room carpet (scratch tep.py, approved 2026-12-11): the carpet = cells whose ANY quadrant centre is red (the gold border fills
    the outer half of the edge cells), the connected piece on the given floor heights; cells at a height step are no sources; colours limited to
    the carpet palette (V: FG $04A of room 51 = the back border, it carries a few wall pixels: the neighbour pixel along the row instead)."""
    def __init__(self, rom, room, seed, box, heights, pal, fg_ids=()):
        self.compose_outer = False; self.room = room; a = romroom.arrays(romroom.decode(rom, room))
        cells = {'BG': {p: [(room, v, 0)] for p, v in a['BG'].items() if v & 0x3FF}, 'FG': {p: [(room, v, 0)] for p, v in a['FG'].items() if (v & 0x3FF) in fg_ids}}
        self.w, self.h, self.rgb, self.o = roomkit.render(rom, cells); self.cells = cells; self.rom = rom; self.H = T.room_H(rom, room)
        C = set()
        for y in range(box[1], box[3]):
            for x in range(box[0], box[2]):
                if self.H((x, y)) is None: continue
                if any(self.px((x, y), fx, fy)[0] > 150 and self.px((x, y), fx, fy)[1] < 90 for fx, fy in Q4): C.add((x, y))
        comp = {seed}; todo = [seed]
        while todo:
            c = todo.pop()
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (c[0] + d[0], c[1] + d[1])
                if n in C and n not in comp and self.H(n) in heights: comp.add(n); todo.append(n)
        C = comp; self.C = C; self.holes = set(); self.pal = {tuple(q) for q in pal}
        step = {c for c in C if any(self.H((c[0] + i, c[1] + j)) not in (None, self.H(c)) and (c[0] + i, c[1] + j) in C for i in (-1, 0, 1) for j in (-1, 0, 1))}
        self.src = {}
        for c in C - step:
            for qx in (-1, 1):
                for qy in (-1, 1):
                    k = (qx, qy) + self.key(C, c, qx, qy)
                    score = sum((c[0] + i, c[1] + j) in C for i in range(-2, 3) for j in range(-2, 3)) - (2 if self.H(c) != heights[0] else 0)
                    self.src.setdefault(k, []).append((score, c))
        for k in self.src: self.src[k].sort(reverse=True)
    def sample(self, k, fx, fy):
        first = None
        for sc, s in self.src[k]:
            p = self.px(s, fx, fy)
            if first is None: first = p
            if p in self.pal: return p
        s = self.src[k][0][1]; h = self.H(s); x0, y0 = s[0] + fx - h, s[1] + fy - h
        X = int(math.floor(16 * (x0 - y0) - self.o[0] + 1184)); Y = int(math.floor(8 * (x0 + y0) + 192 - self.o[1]))
        for d in (-1, 1, -2, 2):
            if 0 <= X + d < self.w and 0 <= Y < self.h:
                p = _px(self.rgb, self.w, X + d, Y)
                if p in self.pal: return p
        return first
    def pixel(self, Cs, c, fx, fy):
        qx = -1 if fx < 0.5 else 1; qy = -1 if fy < 0.5 else 1
        k = (qx, qy) + self.key(Cs, c, qx, qy)
        if k in self.src: return self.sample(k, fx, fy)
        if k[2] and k[3] and not k[4]:
            dx = fx if qx < 0 else 1 - fx; dy = fy if qy < 0 else 1 - fy
            ke = (qx, qy, True, False, False) if dx < dy else (qx, qy, False, True, False)
            if ke in self.src: return self.sample(ke, fx, fy)
        return NONE

class Channel(Dual):
    """the Destel channels (scratch bach3.py, approved 2026-12-11): the water is drawn on the LAND plane (height 5; HM height 4 = collision only),
    so a flat painted groove with the corner method.  Material = connected groups of blocked height-4 cells that show blue water in >= 30 % of
    their cells (walls at height 4 show none); bridges = walkable height-5 cells with channel on both sides = holes; the whole 3 x 3
    neighbourhood picks the piece (in a 2 wide channel the 4-cell corner is 'all water' both ways); sources whose 3 x 3 neighbourhood shows
    thatch, dark wood or bed blossoms go last; land quadrants copy only the bank: a grass / white tuft pixel = our ground."""
    GRASS = {(0, 72, 72), (0, 180, 0), (108, 72, 72), (0, 216, 180), (216, 216, 216), (252, 252, 252), (252, 216, 0)}
    def __init__(self, rom, room, seed, fill=None):
        self.fill = [tuple(q) for q in fill] if fill else None   # per quadrant 0..3 a source cell of pure water: the inside of a wide area
        a = romroom.arrays(romroom.decode(rom, room)); hm = a['HM']
        def Hland(c):
            v = hm.get(c, 0x4000)
            if v == 0x4000: return None
            h = (v >> 8) & 15
            return 5 if h in (4, 5) else h
        Mat.__init__(self, rom, room, seed, fg_ids='all', Hover=Hland, center=True, fill_holes=False)
        w4 = {c for c, v in hm.items() if v != 0x4000 and (v >> 8) & 15 == 4 and (v >> 8) & 0x40}
        def blue(c):
            n = 0
            for fx in (0.2, 0.5, 0.8):
                for fy in (0.2, 0.5, 0.8):
                    r_, g_, b_ = self.px(c, fx, fy); n += b_ >= 108 and b_ > r_ + 60
            return n
        comps = []; seen = set()
        for c in sorted(w4):
            if c in seen: continue
            comp = {c}; todo = [c]; seen.add(c)
            while todo:
                q = todo.pop()
                for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    n = (q[0] + d[0], q[1] + d[1])
                    if n in w4 and n not in seen: seen.add(n); comp.add(n); todo.append(n)
            comps.append(comp)
        C = set()
        for comp in comps:
            if sum(blue(c) > 0 for c in comp) >= 0.3 * len(comp): C |= comp
        br = set()
        for c, v in hm.items():
            if v == 0x4000 or (v >> 8) & 0x40 or (v >> 8) & 15 != 5: continue
            for d in ((1, 0), (0, 1)):
                if any((c[0] + d[0] * k, c[1] + d[1] * k) in C for k in (1, 2)) and any((c[0] - d[0] * k, c[1] - d[1] * k) in C for k in (1, 2)): br.add(c)
        self.holes = br; self.C = C | br; self.pal = set()
        for c in C:
            for fx in (0.1, 0.3, 0.5, 0.7, 0.9):
                for fy in (0.1, 0.3, 0.5, 0.7, 0.9): self.pal.add(self.px(c, fx, fy))
        self.src = {}; self.build_sources(seed); self.use9 = True
        cols = ((216, 108, 36), (144, 72, 0), (252, 180, 0)); hitc = set(); srcs = {s for d in (self.dsrc, self.dsrc9) for lst in d.values() for _, s in lst}
        cand = {(s[0] + i, s[1] + j) for s in srcs for i in (-1, 0, 1) for j in (-1, 0, 1)}
        for c in cand:
            if self.H(c) is None: continue
            if any(self.px(c, (i + 0.5) / 10, (j + 0.5) / 10) in cols for i in range(10) for j in range(10)): hitc.add(c)
        self.badsrc = {s for s in srcs if any((s[0] + i, s[1] + j) in hitc for i in (-1, 0, 1) for j in (-1, 0, 1))}
        for d in (self.dsrc, self.dsrc9):
            for k, lst in d.items(): lst.sort(key=lambda e: (e[1] in self.badsrc, -e[0]))
    WATERC = frozenset({(0, 36, 144), (0, 108, 216), (108, 216, 252), (216, 216, 216)})   # the channel's water colours (Destel 726)
    BAND = 0.85   # the bank cliffs are painted in 0.85 of a cell of the channel's far row / column (measured on Destel 726)
    def cellpixel(self, Cs, c, fx, fy):
        if self.fill and c in Cs:
            # channel ENDS / BENDS (user 2026-12-13: the cliff must run round the corner, no water in the corner): where a far cliff
            # meets a near bank (land at +x and -y, or at +y and -x) the original's only corner is cut by the map edge (the cliff stopped
            # short of the corner).  There the cell is drawn as if the channel went on, so the cliff runs into the corner (user: 'die helle
            # Klippe muss einfach noch in das Eck weitergehen'); the land beyond keeps no copied cliff / water pixels.  (Tried and rejected:
            # the cliff running out over the cell, a mirrored dark side wall in the corner.)
            nx = (c[0] + 1, c[1]) not in Cs; ny = (c[0], c[1] + 1) not in Cs
            mx = (c[0] - 1, c[1]) not in Cs; my = (c[0], c[1] - 1) not in Cs
            ex = nx and my; ey = ny and mx
            if ex or ey:
                # the cell as if the channel went on (the far cliff runs into the corner) ...
                C2 = set(Cs)
                if ex: C2.add((c[0] + 1, c[1]))
                if ey: C2.add((c[0], c[1] + 1))
                p = self._cellpixel(C2, c, fx, fy)
                # ... cut by the grass edge of the long near bank, carried straight up to the top of the cliff (user 2026-12-13: like the
                # corner of two cliffs, only against a grass edge): where the near bank piece shows no water, its pixel wins
                Ce = set(Cs)
                if ex: Ce |= {(c[0], c[1] - 1), (c[0] - 1, c[1] - 1)}
                if ey: Ce |= {(c[0] - 1, c[1]), (c[0] - 1, c[1] - 1)}
                if ex and ey: Ce.add((c[0] - 1, c[1] - 1))
                if (ex and fx > 0.5) or (ey and fy > 0.5):
                    e = self._cellpixel(Ce, c, fx, fy)
                    if e is None or tuple(e) not in self.WATERC: return e
                return p
        if self.fill and c not in Cs:
            q = (c[0] - 1, c[1]); r = (c[0], c[1] - 1)   # land beyond / beside a far-cliff corner: no copied cliff / water pixels
            q2 = (c[0] - 1, c[1] + 1); r2 = (c[0] + 1, c[1] - 1)
            def ex_(e): return e in Cs and (e[0] + 1, e[1]) not in Cs and (e[0], e[1] - 1) not in Cs
            def ey_(e): return e in Cs and (e[0], e[1] + 1) not in Cs and (e[0] - 1, e[1]) not in Cs
            if ex_(q) or ey_(r) or ex_(q2) or ey_(r2):
                p = self._cellpixel(Cs, c, fx, fy)
                return None if p is not None and tuple(p) not in self.GRASS else p
        return self._cellpixel(Cs, c, fx, fy)
    def _cellpixel(self, Cs, c, fx, fy):
        if self.fill and c in Cs:
            # the original channels are all 2 cells wide: a neighbourhood they never show (inside a wide area) took a 2-wide piece = the
            # far bank in every row (stripes, user 2026-12-12).  Such a quadrant with water on its own side and behind it (-x / -y) = pure
            # water from the recipe's 'fill' cells; the edge rows keep the original pieces.
            qx = -1 if fx < 0.5 else 1; qy = -1 if fy < 0.5 else 1
            if (qx, qy) + self.nine(Cs, c) not in self.dsrc9 and all(self.bits(Cs, c, qx, qy)) and \
               all((c[0] + i, c[1] + j) in Cs for i, j in ((-1, 0), (0, -1), (-1, -1))):
                return self.px(self.fill[(fx >= 0.5) + 2 * (fy >= 0.5)], fx, fy)
        p = Dual.cellpixel(self, Cs, c, fx, fy)
        if p is None or c in Cs: return p
        return None if p in self.GRASS else p

class Runner(Mat):
    """a runner whose original only has a border along its length (V: swamp shrine 28 purple runner, ends at walls / steps): the missing
    end border = the side border mirrored (in this view the cell's x and y swap = a left-right mirror of the picture), corners composed from
    both edges like the rug corners (user 2026-12-12: may differ from the original, built only from its pieces).  Source cells next to the
    ends (steps) are no sources."""
    def __init__(self, rom, room, seed, fg_ids='all', mat_cols=None, min_hits=20):
        Mat.__init__(self, rom, room, seed, fg_ids=fg_ids, mat_cols=mat_cols, min_hits=min_hits)
        C = self.C
        for k in list(self.src):
            self.src[k] = [e for e in self.src[k] if (e[1][0], e[1][1] - 1) in C and (e[1][0], e[1][1] + 1) in C and (e[1][0] - 1, e[1][1]) in C or
                           ((e[1][0], e[1][1] - 1) in C and (e[1][0], e[1][1] + 1) in C)]
            if not self.src[k]: del self.src[k]
    def get(self, k, fx, fy):
        if k in self.src: return self.sample(k, fx, fy)
        km = (k[1], k[0], k[3], k[2], k[4])   # mirrored: x and y swap
        if km in self.src: return self.sample(km, fy, fx)
        return NONE
    def pixel(self, Cs, c, fx, fy):
        qx = -1 if fx < 0.5 else 1; qy = -1 if fy < 0.5 else 1
        k = (qx, qy) + self.key(Cs, c, qx, qy); p = self.get(k, fx, fy)
        if p is not NONE: return p
        dx = fx if qx < 0 else 1 - fx; dy = fy if qy < 0 else 1 - fy
        if k[2:] == (False, False, False):   # outer corner: the edge piece of the nearer side
            return self.get((qx, qy, False, True, False) if dx < dy else (qx, qy, True, False, False), fx, fy)
        if k[2:] == (True, True, False):     # inner corner: Chebyshev join
            return self.get((qx, qy, True, False, False) if dx < dy else (qx, qy, False, True, False), fx, fy)
        return NONE

class Stamp(Mat):
    """one whole original cell, copied into every painted cell as it is (user 2026-12-12 for the KN cave 163 plates: 'einfach setzbar machen'):
    the cell's own pixels at the same spot, neighbours do not matter (the dotted middle tiles seamlessly like in the original)."""
    def __init__(self, rom, room, cell, fg_ids='all'):
        Mat.__init__(self, rom, room, cell, fg_ids=fg_ids, box=(cell[0], cell[1], cell[0], cell[1])); self.cell = tuple(cell)
    def cellpixel(self, Cs, c, fx, fy): return self.px(self.cell, fx, fy) if c in Cs else NONE

def make(rom, bd):
    """a material from its grounds.json 'border' recipe"""
    kw = {k: (tuple(v) if k in ('floor',) else v) for k, v in bd.items() if k in ('floor', 'center', 'fg_ids', 'compose_outer', 'min_hits', 'box')}
    if 'mat_cols' in bd: kw['mat_cols'] = {tuple(q) for q in bd['mat_cols']}
    if 'fg_ids' in kw and kw['fg_ids'] != 'all': kw['fg_ids'] = tuple(kw['fg_ids'])
    if bd['kind'] == 'stamp': return Stamp(rom, bd['room'], tuple(bd['cell']), bd.get('fg_ids', 'all'))
    if bd['kind'] == 'runner': return Runner(rom, bd['room'], tuple(bd['seed']), mat_cols={tuple(q) for q in bd['mat_cols']} if 'mat_cols' in bd else None, min_hits=bd.get('min_hits', 20))
    if bd['kind'] == 'channel': return Channel(rom, bd['room'], tuple(bd['seed']), bd.get('fill'))
    if bd['kind'] == 'carpet': return Carpet(rom, bd['room'], tuple(bd['seed']), bd['box'], tuple(bd['heights']), bd['pal'], tuple(bd.get('fg_ids', ())))
    return (Dual if bd['kind'] == 'dual' else Mat)(rom, bd['room'], tuple(bd['seed']), **kw)

def frames(m, bd=None):
    """the source room's moving tiles (water, LoadAnimTiles $009D36): -> (frame count, delay, [rgb of frames 1..]) with the same geometry
    as m's picture; (1, 0, []) when nothing the material could show moves.  bd 'palrot' (V: lake shrine 524 magma, CheckAndDoLavaPaletteFx
    $0025C6): colours idx of the palette take the colour words of the ROM table at addr, step by step (every delay VBlanks)"""
    import romgfx, romrender, struct
    from math import gcd
    s = roomkit.Src.get(m.rom, m.room); an = s.g['anim']
    pr = (bd or {}).get('palrot')
    if pr:
        keep = list(s.pal0); out = []
        try:
            for f in range(1, pr['steps']):
                for k, i in enumerate(pr['idx']): s.pal0[i] = struct.unpack('>H', m.rom[pr['addr'] + 2 * (len(pr['idx']) * f + k):][:2])[0]
                w, h, rgb, o = roomkit.render(m.rom, m.cells)
                out.append(rgb)
        finally: s.pal0[:] = keep
        return pr['steps'], pr['delay'], out
    if not an: return 1, 0, []
    nf = 1
    for g in an: nf = nf * g['frames'] // gcd(nf, g['frames'])
    nf = min(nf, 12); delay = min(g['delay'] for g in an); keep = s.tp; out = []
    try:
        for f in range(1, nf):
            s.tp = romrender.tile_cache(romgfx.apply_anim(s.g['tiles'], m.rom, an, f))
            w, h, rgb, o = roomkit.render(m.rom, m.cells)
            if (w, h, o) != (m.w, m.h, m.o): return 1, 0, []
            out.append(rgb)
    finally: s.tp = keep
    return nf, delay, out

def table(m, rgb9, fr=None):
    """-> (index [4 quadrants][512 patterns] of picture numbers (0 = leave the ground), pictures: per picture nf x 64 9-bit colours, frame by
    frame (0xFFFF = ground), nf).  Pattern bit n = neighbour (i, j) = (n % 3 - 1, n // 3 - 1) carries the material (bit 4 = the cell itself).
    fr = frames(m): a moving source (Destel channel water) -> every pixel also read at the same source spot in frames 1.."""
    nf, delay, rgbs = fr if fr else (1, 0, [])
    c = (0, 0); pics = [None]; seen = {}; idx = [[0] * 512 for _ in range(4)]
    for pat in range(512):
        Cs = {(n % 3 - 1, n // 3 - 1) for n in range(9) if pat >> n & 1}
        for q in range(4):
            px = [[] for _ in range(nf)]
            for ox, oy, fx, fy in QPIX[q]:
                p = m.cellpixel(Cs, c, fx, fy)
                if p is None or p == (255, 0, 255): v = [0xFFFF] * nf
                else:
                    v = [rgb9(p)]; loc = getattr(p, 'loc', None)
                    for rgb in rgbs: v.append(rgb9((rgb[3 * (loc[1] * m.w + loc[0])], rgb[3 * (loc[1] * m.w + loc[0]) + 1], rgb[3 * (loc[1] * m.w + loc[0]) + 2])) if loc else v[0])
                for f in range(nf): px[f].append(v[f])
            if all(v == 0xFFFF for v in px[0]): continue
            t = tuple(x for f in range(nf) for x in px[f])
            if t not in seen: seen[t] = len(pics); pics.append(t)
            idx[q][pat] = seen[t]
    if nf > 1 and all(t[:64] == t[64 * f:64 * f + 64] for t in pics[1:] for f in range(1, nf)): pics = [None] + [t[:64] for t in pics[1:]]; nf = 1   # nothing moves
    return idx, pics, nf, delay
