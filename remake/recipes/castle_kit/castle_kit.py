#!/usr/bin/env python3
"""castle_kit.py [NAME ...] - near-final 3D LIGHT SHAPES of the Mercator castle furniture the room editor places (landstalker/roomkit/castle.json, 2026-12-22).
Every piece stands with its back corner at (320, 320), floor 0 (cell 20, 20); written to landstalker/data/proxies/castle_kit_<name>.obj, used by
landstalker/tools/castlestudy/kit_castle.py (field 'light'). Sizes read on the drawings: 16 px = 16 units; a point U, V of the picture on a known plane gives
x - y = (U - U0) / 16, x + y - 2 z = (V - V0) / 8 from the front corner (U0, V0). GAME coordinates x east, y south, z up."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', '..', 'lib'), os.path.join(HERE, '..', 'castle_bench'), os.path.join(HERE, '..', 'castle_bed'), os.path.join(HERE, '..', 'case')]
import furniture as F, cabinet as C, castle_bench as CB, castle_bed as BED
from furniture import rbox, lathe
O = 320.0; OUT = os.path.join(HERE, '..', '..', '..', 'landstalker', 'data', 'proxies')
SPEAR = [(0.0, 0.7), (0.84, 0.6), (0.86, 1.0), (0.9, 1.3), (0.97, 0.8), (1.0, 0.15)]
def B(x0, x1, y0, y1, z0, z1, r=0.5, n=1): return rbox(O + x0, O + x1, O + y0, O + y1, z0, z1, min(r, (x1 - x0) / 2.5, (y1 - y0) / 2.5, (z1 - z0) / 2.5), n=n)
def cab(x0, x1, y0, y1, z0, z1, face, rows, **k): return C.cabinet(O + x0, O + x1, O + y0, O + y1, z0, z1, face, rows, **k)
def L(x, y, z, h, prof, seg=20): return lathe(O + x, O + y, z, h, prof, seg)
def arch(x0, x1, y0, y1, z0, ze, zt, along='x', n=12, p=2.2):
    """a board with an arched top: from z0 up to ze at both ends and zt in the middle (superellipse p); along = the axis it runs"""
    a0, a1 = (x0, x1) if along == 'x' else (y0, y1); b0, b1 = (y0, y1) if along == 'x' else (x0, x1)
    top = [(a0 + (a1 - a0) * i / n, ze + (zt - ze) * max(0.0, 1 - abs(2 * i / n - 1) ** p) ** (1 / p)) for i in range(n + 1)]; ring = [(a0, z0)] + top + [(a1, z0)]   # counter-clockwise seen from -b when along x: left, up, right
    P = (lambda a, b, z: (O + a, O + b, z)) if along == 'x' else (lambda a, b, z: (O + b, O + a, z)); m = len(ring)
    V = [P(a, b0, z) for a, z in ring] + [P(a, b1, z) for a, z in ring]; f = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(i, m + i, m + (i + 1) % m, (i + 1) % m) for i in range(m)]
    def vol(fs): return sum(sum(V[q[0]][i] * (V[q[k]][(i + 1) % 3] * V[q[k + 1]][(i + 2) % 3] - V[q[k]][(i + 2) % 3] * V[q[k + 1]][(i + 1) % 3]) for i in range(3)) for q in fs for k in range(1, len(q) - 1))
    if vol(f) < 0: f = [q[::-1] for q in f]
    return V, f
def bench(x0, x1, y0, y1, seat=(8.0, 16.0), inset=2.2): return CB.parts(O + x0, O + x1, O + y0, O + y1, 0.0, seat, inset)
def flip(ps):   # mirrored at the diagonal: a piece of the right wall (faces +y) becomes one of the left wall (faces +x)
    return [([(O + v[1] - O, O + v[0] - O, v[2]) for v in V], [f[::-1] for f in F_]) for V, F_ in ps]
POT = [(0.0, 0.78), (0.08, 0.95), (0.3, 1.0), (0.62, 1.0), (0.66, 0.96), (0.82, 0.78), (0.93, 0.4), (1.0, 0.25)]
def pot(x, y, z, r, h): return L(x, y, z, h, [(t, r * k) for t, k in POT])
BREAD = [(0.0, 3.6), (0.3, 4.6), (0.6, 4.3), (0.85, 2.8), (1.0, 0.8)]
BOOKS = [('plinth', 8), ('shelf', 17.5), ('shelf', 17.5), ('shelf', 17.5), ('shelf', 17.5), ('glassflat', 9)]
def books(face, w, d):   # the books as blocks of different height (single books made this model five times as big without a visible difference in the light)
    n = w if face == '+y' else d; o = cab(0, w, 0, d, 0, 80, face, BOOKS, side=6.0, books=False); k = (80 - 1.5) / sum(r[1] for r in BOOKS)
    for s in range(4):
        z = k * (8 + 17.5 * s) + 1.2; u = 6.8
        for i in range(5):
            bw = (9.5, 11.0, 8.5, 12.0, 8.0)[(i + s) % 5]; h = (13.2, 11.6, 13.8, 12.2, 13.0)[(i + 2 * s) % 5]
            o.append(B(u, u + bw, 1.2, 14.4, z, z + h, 0.3) if face == '+y' else B(1.2, 14.4, u, u + bw, z, z + h, 0.3)); u += bw + 0.3
    return o
def wardrobe(face, w, d): return cab(0, w, 0, d, 0, 64, face, [('plinth', 3), ('doors', 47, 1), ('glassflat', 11)], side=3.0)
def spears(face, w, d, n):
    o = cab(0, w, 0, d, 0, 48, face, [('open', 48)])
    for i in range(n):
        t = (i + .5) * (w if face == '+y' else d) / n; o.append(L(*((t, d - 2.5) if face == '+y' else (w - 2.5, t)), 0.0, 42.0, SPEAR, 10))
    return o
def bed(w, l, foot, zt):   # head at the north wall: arched headboard, pillow part, blanket hanging over the sides, (big bed) a foot board
    o = [arch(0, w, 0, 2.4, 0, zt - 11, zt), B(1, w - 1, 2, 17, 3, 15.4, 1.2, 2), B(-0.5, w + 0.5, 16, l - (2.0 if foot else -0.5), 1.5, 16.5, 2.0, 3)]
    if foot: o += [B(0, w, l - 2.2, l, 0, 16.5, 0.8, 2)]
    return o
def seat(w, back):   # armchair / sofa: padded seat on cabriole legs, arched back, two low arms
    return bench(0, w, 0, 16) + [arch(1.0, w - 1.0, 0.0, 2.2, 14, back - 9, back), B(0, 2.0, 0, 16, 14, 17.5, 0.8, 2), B(w - 2.0, w, 0, 16, 14, 17.5, 0.8, 2)]
def fire():   # right wall: jambs, lintel, grate opening, mantle slab, the arched clock
    return C.hearth(O, O + 32, O, O + 15, 0, 29, '+y', open_u=(0.27, 0.83), open_h=0.78, depth=1.5) + [B(0, 32, 0, 16, 28.5, 32, 0.8, 2), arch(12, 26, 4.5, 11.5, 32, 42, 53), B(11.3, 26.7, 4, 12, 31.8, 33.8, 0.4)]
def rail():   # one cell along x on the front edge: base, two turned balusters, hand rail
    y = 16.0; bal = [(0.0, 1.5), (0.12, 1.5), (0.18, 0.9), (0.45, 1.7), (0.7, 0.9), (0.85, 1.4), (1.0, 1.4)]
    return [B(0, 16, y - 1.5, y + 1.5, 0, 2.2, 0.4), B(0, 16, y - 1.6, y + 1.6, 17.4, 20, 0.7, 2)] + [L(x, y, 2.0, 15.6, bal, 10) for x in (4.0, 12.0)]
def table(w, d): return F.castle_table_mesh(O, O, O + w, O + d, 0.0, 16.0, F.CASTLE_TABLE['thick'])
def crate():   # 2 x 3 cells: plank sides, four lid boards along the depth
    return [B(0.6, 31.4, 0.6, 47.4, 0, 14.0, 0.5)] + [B(i * 8.0, i * 8.0 + 7.2, 0, 48, 13.0, 16, 0.6) for i in range(4)] + [B(31, 32, 0.4, 47.6, 0.5, 6.6, 0.3), B(31, 32, 0.4, 47.6, 7.4, 13.2, 0.3)]
def pool():
    return [B(0, 64, 0, 11, 0, 16, 0.6), B(0, 64, 53, 64, 0, 16, 0.6), B(0, 11, 10.6, 53.4, 0, 16, 0.6), B(53, 64, 10.6, 53.4, 0, 16, 0.6), B(10.6, 53.4, 10.6, 53.4, 0, 11.5, 0.3)]
def vanity():
    return [B(0, 32, 0, 16, 12.5, 16, 0.6, 2), B(0, 8, 0.5, 15.5, 0, 12.8), B(24, 32, 0.5, 15.5, 0, 12.8), B(7.8, 24.2, 0.5, 11, 0, 12.8), arch(2, 28, 0, 2.4, 16, 28, 46, p=2.0)]
def worktop(w, d, face='+y'):   # kitchen pieces: planked front, top slab
    return cab(0, w, 0, d, 0, 16, face, [('plinth', 1), ('drawers', 12, w // 8)], top=2.0, over=0.0)
K = {
 'books_r': lambda: books('+y', 64, 16), 'books_l': lambda: books('+x', 16, 64), 'ward_r': lambda: wardrobe('+y', 32, 16), 'ward_l': lambda: wardrobe('+x', 16, 32),
 'ward_big': lambda: cab(0, 80, 0, 16, 0, 80, '+y', [('plinth', 4), ('doors', 62, 3), ('glassflat', 11)], side=6.0),
 'low_l': lambda: cab(0, 16, 0, 32, 0, 16, '+x', [('plinth', 1), ('doors', 13, 2)]), 'low_r': lambda: cab(0, 32, 0, 16, 0, 32, '+y', [('plinth', 1), ('doors', 14.5, 2), ('doors', 14.5, 2)]),
 'plates_r': lambda: cab(0, 32, 0, 16, 0, 64, '+y', [('plinth', 1), ('drawers', 13, 2), ('shelf', 15, 2, 'bottles'), ('shelf', 15, 2, 'bottles'), ('shelf', 14, 2, 'plates'), ('glassflat', 5)]),
 'drawers': lambda: cab(0, 16, 0, 48, 0, 32, '+x', [('plinth', 1)] + [('drawers', 7.4, 3)] * 4), 'dresser': lambda: cab(0, 16, 0, 48, 0, 32, '+x', [('plinth', 1), ('drawers', 10, 3), ('shelf', 13, 3), ('glassflat', 6)]),
 'pool': pool, 'spears_r': lambda: spears('+y', 48, 16, 6), 'spears_l': lambda: spears('+x', 16, 80, 10), 'bed': lambda: bed(32, 48, False, 31), 'bed_big': lambda: bed(48, 64, True, 31),
 'chair_r': lambda: seat(32, 31), 'chair_l': lambda: flip(seat(32, 31)), 'sofa': lambda: seat(64, 31), 'stool': lambda: bench(0, 16, 0, 16), 'vanity': vanity, 'fire_r': fire, 'fire_l': lambda: flip(fire()),
 'night': lambda: cab(0, 16, 0, 32, 0, 16, '+x', [('plinth', 1), ('drawers', 6.5, 2), ('drawers', 6.5, 2)]),
 'plate': lambda: worktop(32, 32) + [L(16, 16, 15.8, 1.6, [(0.0, 11.5), (0.5, 11.5), (1.0, 7.0)], 28)],
 'counter': lambda: worktop(64, 16) + [pot(20, 8.6, 15.8, 8.4, 22), pot(52, 8.6, 15.8, 8.4, 22)],
 'grill': lambda: [B(0, 48, 0, 16, 0, 14.0, 0.6), B(0, 48, 0, 1.6, 13, 16, 0.5), B(0, 48, 14.4, 16, 13, 16, 0.5), B(0, 1.6, 1, 15, 13, 16, 0.5), B(46.4, 48, 1, 15, 13, 16, 0.5), L(14, 7.5, 13.8, 7.0, BREAD), L(29, 7.5, 13.8, 7.0, BREAD)],
 'stove': lambda: worktop(48, 32) + [pot(x, y, 15.8, 5.0, 8.5) for x, y in ((20, 28 - 1.5), (36, 12), (36, 27))],
 'feast': lambda: table(128, 48) + [L(64, 24, 15.8, 8.5, [(0.0, 9.5), (0.2, 9.8), (0.5, 8.0), (0.8, 5.0), (1.0, 1.5)]), L(26, 15, 15.8, 12, [(0.0, 2.6), (0.3, 3.6), (0.55, 2.0), (0.7, 3.4), (1.0, 1.0)], 14)],
 'banquet': lambda: table(128, 48), 'crate': crate, 'rail_r': rail, 'rail_l': lambda: flip(rail()),
}
if __name__ == '__main__':
    for n in sys.argv[1:] or K:
        p = os.path.join(OUT, 'castle_kit_%s.obj' % n); CB.write_obj(p, K[n](), 'castle ' + n)
        t = open(p).read().replace('remake/recipes/castle_bench/castle_bench.py', 'remake/recipes/castle_kit/castle_kit.py').replace('read by landstalker/tools/patch_lights.py via data/light_proxies.json', 'used by landstalker/roomkit/castle.json'); open(p, 'w').write(t)
