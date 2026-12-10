#!/usr/bin/env python3
"""roomstairs.py -- freed stairs (steps + wooden railings) from the original rooms, placed into an own terrain picture (room kit).

Recipes in roomkit/sets/<set>.json "stairs" (user-approved 2026-12-03: Destel variant 1 = left posts with brace triangles, variant 2 =
plain left posts); only numbers are in git, the pixels come from the player's ROM.  How a stair is freed (docs/ROOM_EDITOR_PLAN.md):
  * steps = source picture pixels whose surface (ray cast, roomterrain.cast) is one of the stair cells (landing, 3 steps, foot row);
  * railings stand above the step cells: cells raised by `rail` height units find them; a railing pixel is inside its black outline
    (1 px gaps closed), the rest of that zone is the wall behind (flood from outside); components < `min_rail` px are crumbs;
  * `left_unit`: a railing unit traced by hand (cap columns, cap top row, brace start row, brace left edge points) repeated per step
    ((16, -24) px apart) where the outline flood cannot separate wood from an equally coloured cliff (Destel variant 1);
  * `fg`: take the source's FG plane too (variant 2: step fronts in FG hide the post feet); `drop_colours`: e.g. the canal water;
  * `copy`: [x0, x1, y0, y1, dx, dy] source boxes filled from (x - dx, y - dy) (variant 2: railing piece repeated where Destel's stair
    stands in the canal); the right railing ends at the ground of the new room (pixels below the ground right of the stair are cut).
Use:  python3 tools/roomstairs.py ROM SPEC.json out.png
      SPEC = roomterrain spec + "stairs": [[x, y, terrace height, "variant name"], ...] (x, y = first step cell in front of a light wall)"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roomterrain as T, romroom, roomkit, romrender

N8 = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy]

def components(px):
    left = set(px); out = []
    while left:
        p = left.pop(); c = {p}; todo = [p]
        while todo:
            q = todo.pop()
            for dx, dy in N8:
                r = (q[0] + dx, q[1] + dy)
                if r in left: left.discard(r); c.add(r); todo.append(r)
        out.append(c)
    return out

class Source:
    def __init__(self, rom, room):
        self.room = room; a = romroom.arrays(romroom.decode(rom, room)); self.H = T.room_H(rom, room)
        cells = {'BG': {k: [(room, v, 0)] for k, v in a['BG'].items()}, 'FG': {}, 'ops': [{}]}
        self.W, self.Hh, self.bg, (self.ox, self.oy) = roomkit.render(rom, cells)
        cells['FG'] = {k: [(room, v, 0)] for k, v in a['FG'].items()}
        self.full = roomkit.render(rom, cells)[2]
    def P(self, x, y, fg=False):
        i = 3 * (y * self.W + x); return bytes((self.full if fg else self.bg)[i:i + 3])
    def rel(self, x, y): return x - 8 * 148 + self.ox + .5, y - 192 + self.oy + .5

def free_stair(src, v):
    """-> {source pixel: source pixel to copy from} of one stair variant"""
    (x0, y0) = v['first_step']; xs = (x0, x0 + 1)
    S = {(x, y) for x in xs for y in range(y0 - 1, y0 + 4)}; R = {(x, y) for x in xs for y in range(y0, y0 + 3)}
    Hs = src.H; rail = v.get('rail', 2.5); Hinf = lambda c: Hs(c) + rail if c in R else Hs(c)
    zone, stair = set(), set()
    for y in range(src.Hh):
        for x in range(src.W):
            px, py = src.rel(x, y); r1 = T.cast(Hinf, px, py)
            if not (r1 and (r1[3] in R or r1[3] in S)): continue
            r0 = T.cast(Hs, px, py)
            if r0 and r0[3] in S: stair.add((x, y))
            elif r1[3] in R: zone.add((x, y))
    black = bytes(romrender.md_to_rgb(0))
    out0 = {p for p in zone if src.P(*p) == black}
    outl = out0 | {(p[0] + dx, p[1] + dy) for p in out0 for dx, dy in N8 if (p[0] + dx, p[1] + dy) in zone}
    seen = set(); todo = [p for p in zone - outl if any((p[0] + dx, p[1] + dy) not in zone and (p[0] + dx, p[1] + dy) not in stair for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    while todo:
        p = todo.pop()
        if p in seen or p not in zone or p in outl: continue
        seen.add(p); todo += [(p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)]
    railp = zone - seen
    railp -= {p for p in railp - out0 if p in outl and any((p[0] + dx, p[1] + dy) in seen for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    railp = set().union(set(), *[c for c in components(railp) if len(c) >= v.get('min_rail', 12)])
    if 'left_unit' in v:                                      # hand-traced railing unit, repeated per step
        u = v['left_unit']; edge = u['edge']; unit = set()
        def edge_x(y):
            for (xa, ya), (xb, yb) in zip(edge, edge[1:]):
                if ya <= y <= yb: return xa + (xb - xa) * (y - ya) / max(1, yb - ya)
            return edge[-1][0] if y > edge[-1][1] else edge[0][0]
        for y in range(u['cap_top'], edge[-1][1] + 1):
            xa = u['cap'][0] if y < u['brace_top'] else math.floor(edge_x(y))
            for xx in range(xa - 1, xa + 4):                  # start at the black outline (no cliff halo)
                if src.P(xx, y) == black: xa = xx; break
            for x in range(xa, u['cap'][1] + 1): unit.add((x, y))
        el = {(x + 16 * k, y - 24 * k) for k in u['steps'] for x, y in unit} - stair
        for _ in range(2): el -= {p for p in el if sum((p[0] + dx, p[1] + dy) in el or (p[0] + dx, p[1] + dy) in stair for dx, dy in N8) < 4}
        railp = el
    fg = v.get('fg', False); drop = {bytes(romrender.md_to_rgb(c)) for c in v.get('drop_colours', [])}
    els = {p: p for p in stair | railp if src.P(*p, fg) not in drop}
    for bx0, bx1, by0, by1, dx, dy in v.get('copy', []):
        for x in range(bx0, bx1):
            for y in range(by0, by1):
                if (x - dx, y - dy) in els: els[(x, y)] = els[(x - dx, y - dy)]
    copied = {(x, y) for bx0, bx1, by0, by1, dx, dy in v.get('copy', []) for x in range(bx0, bx1) for y in range(by0, by1) if (x, y) in els}
    for _ in range(2): els = {p: q for p, q in els.items() if sum((p[0] + dx, p[1] + dy) in els for dx, dy in N8) >= 3}   # specks
    return els, copied

EXDIR = {'NE': (0, -1), 'SE': (1, 0), 'SW': (0, 1), 'NW': (-1, 0)}
def exit_cells(spec):
    """edge exits of a room file, one entry per column: door cell, corridor cell, warp cell (built like the original edge exits, V: Destel 726
    front edge to 482), target room + cell, look (set 'exit_looks' name) and the column index"""
    out = []
    for e in spec.get('exits', []):
        d = EXDIR.get(e.get('dir'))
        for i in range(e.get('width', 1)):
            side = (i, 0) if e.get('dir') in ('NE', 'SW') else (0, i)
            c = (e['at'][0] + side[0], e['at'][1] + side[1])
            col = dict(door=c, to=e['to'], to_at=(e['to_at'][0] + side[0], e['to_at'][1] + side[1]), look=e.get('look'), i=i, dir=e.get('dir', 'door'))
            if d: col['corr'] = (c[0] + d[0], c[1] + d[1]); col['warp'] = (c[0] + 2 * d[0], c[1] + 2 * d[1])
            else: col['warp'] = c
            out.append(col)
    return out

def paint(rom, spec, info=None):
    """-> (w, h, rgb); info (dict, optional) gets 'origin' (BG-relative point of pixel (0, 0)) and 'H' (the height map function)"""
    st = json.load(open(os.path.join(T.KIT, 'sets', spec.get('set', 'destel_terrace') + '.json'))).get('stairs', {})
    W, Hh = spec['size']; g = spec.get('ground', 1)
    hm = {(x, y): g for y in range(Hh) for x in range(W)}
    for x0, y0, x1, y1, h in spec.get('boxes', []):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): hm[(x, y)] = h
    for x0, y0, x1, y1 in spec.get('holes', []):                  # no floor (room editor 'Hole', 2026-12-09)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): hm.pop((x, y), None)
    srcs, freed, places = {}, {}, []
    for tx, ty, top, name in spec.get('stairs', []):
        v = st[name]
        if v['room'] not in srcs: srcs[v['room']] = Source(rom, v['room'])
        src = srcs[v['room']]
        if name not in freed: freed[name] = free_stair(src, v)
        fx, fy = v['first_step']; dh = top - src.H((fx, fy - 1))
        for dx in (0, 1):
            for dy in (0, 1, 2): hm[(tx + dx, ty + dy)] = src.H((fx + dx, fy + dy)) + dh
        dX, dY = (tx - fx) - dh, (ty - fy) - dh
        places.append((16 * (dX - dY), 8 * (dX + dY), tx, ty, name))
    looks = json.load(open(os.path.join(T.KIT, 'sets', spec.get('set', 'destel_terrace') + '.json'))).get('exit_looks', {})
    exmap = {}                                                     # exit cells: target cell -> (source room, source cell, height shift)
    for col in exit_cells(spec):
        if 'corr' not in col: continue
        h = hm[col['door']]; hm[col['corr']] = h; hm[col['warp']] = h
        lk = looks.get(col['look'])
        if not lk: continue
        if lk['room'] not in srcs: srcs[lk['room']] = Source(rom, lk['room'])
        sd = (lk['door'][0] + (col['i'] if lk['dir'] in ('NE', 'SW') else 0), lk['door'][1] + (0 if lk['dir'] in ('NE', 'SW') else col['i']))
        dd = EXDIR[lk['dir']]
        for k, cell in enumerate((col['door'], col['corr'], col['warp'])): exmap[cell] = (lk['room'], (sd[0] + k * dd[0], sd[1] + k * dd[1]))
    H = lambda c: hm.get(c); inside = lambda c: c in hm   # outside the room = None (void): pixel exact edges (2026-12-09)
    Hx = lambda c: hm.get(c, hm.get((c[0], c[1] - 1)))          # front (+y) edge cells extended by one row (fringe of the edge piece)
    ts = T.TerrainSet(rom, spec.get('set', 'destel_terrace'))
    blocks = [(X, Y) for X in range(74) for Y in range(74) if any((lambda r: r is not None and (inside(r[3]) or inside((r[3][0], r[3][1] - 1))))(T.cast(Hx, T.bg_xy(X, Y)[0] + u, T.bg_xy(X, Y)[1] + v)) for u, v in ((8, 8), (2, 2), (14, 2), (2, 14), (14, 14)))]
    x0 = min(16 * (X - Y) for X, Y in blocks); y0 = min(8 * (X + Y) - 192 for X, Y in blocks) - 48
    PW = max(16 * (X - Y) for X, Y in blocks) - x0 + 16; PH = max(8 * (X + Y) - 192 for X, Y in blocks) - y0 + 16
    if info is not None: info['origin'] = (x0, y0); info['H'] = H; info['hm'] = hm; info['size'] = (W, Hh)
    out = bytearray(PW * PH * 3)
    for X, Y in blocks:
        sx, sy = T.bg_xy(X, Y)
        for v in range(16):
            for u in range(16):
                px, py = sx + u + .5, sy + v + .5; r = T.cast(H, px, py); fringe = False
                wo = T.world_of(H, r, px, py) if r else None
                if r is None or wo == 'skip':                          # the void: black, except the original edge piece's dithered fringe, which
                    r = T.cast(Hx, px, py)                             # lies beyond the straight edge (V: Destel 726 front edge): look through a
                    if not (r and r[0] == 'T' and H(r[3]) is None): continue   # one row extension of the front edge cells
                    wo = ('y', r[3][1] - 1, Hx(r[3]), 'void'); fringe = True
                rw = ts.straight_block(wo, X, Y)
                if not fringe and r[0] == 'T' and r[3] in exmap:     # an exit's path: the source exit's block at the same place relative to its cell
                    sr, sc = exmap[r[3]]; hs = srcs[sr].H(sc); ht = H(r[3])
                    rw = (sr, roomkit.Src.get(rom, sr).arr['BG'].get((X + (sc[0] - hs) - (r[3][0] - ht), Y + (sc[1] - hs) - (r[3][1] - ht)), 0))
                if fringe and (rw is None or rw == ts.grass): continue
                if rw is None: col = (255, 0, 255)
                else:
                    s = roomkit.Src.get(rom, rw[0]); wd = s.g['blocks'][rw[1] & 0x3FF][(v // 8) * 2 + u // 8]
                    i = s.tp(wd & 0x7FF, (wd >> 11) & 1, (wd >> 12) & 1)[v % 8][u % 8]
                    col = romrender.md_to_rgb(s.pal0[i]) if i else (0, 0, 0)
                if fringe and col == (0, 0, 0): continue
                o = 3 * ((math.floor(px) - x0) + (math.floor(py) - y0) * PW); out[o:o + 3] = bytes(col)
    for shx, shy, tx0, ty0, name in places:
        v = st[name]; src = srcs[v['room']]; els, copied = freed[name]; fg = v.get('fg', False)
        for (x, y), (qx, qy) in els.items():
            px = x - 8 * 148 + src.ox + shx; py = y - 192 + src.oy + shy
            rr = T.cast(H, px + .5, py + .5)
            if rr and rr[0] == 'T' and H(rr[3]) == g and rr[3][0] >= tx0 + 2 and ty0 - 1 <= rr[3][1] <= ty0 + 4:
                zr = tx0 + 2 - ((py + .5) / 8.0 + (px + .5) / 16.0) / 2     # height where the ray crosses the stair's right edge
                if zr < g and (x, y) not in copied: continue                # below the ground: the right railing ends there
            tx, ty = px - x0, py - y0
            if 0 <= tx < PW and 0 <= ty < PH: o = 3 * (ty * PW + tx); out[o:o + 3] = src.P(qx, qy, fg)
            a_, b_ = (px + .5) / 16.0, (py + .5) / 8.0; xr, yr = (b_ + a_) / 2, (b_ - a_) / 2; zl = tx0 - xr; yl = yr + zl   # 2026-12-09: depth of the left railing edge (C twin: ownroom_compose.c)
            if zl >= 0 and ty0 <= yl <= ty0 + 3 and 0 <= tx < PW and 0 <= ty < PH and (not rr or zl > rr[1]) and info is not None: info.setdefault('stairz', {})[(tx, ty)] = zl
    return PW, PH, bytes(out)

if __name__ == '__main__':
    rom = open(sys.argv[1], 'rb').read()
    W, H, rgb = paint(rom, json.load(open(sys.argv[2])))
    romrender.png(sys.argv[3], W, H, rgb); print('stairs: %d x %d px -> %s' % (W, H, sys.argv[3]))
