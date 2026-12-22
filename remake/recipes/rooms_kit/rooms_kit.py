#!/usr/bin/env python3
"""rooms_kit.py [NAME ...] - near-final 3D LIGHT SHAPES of the room editor's kit furniture outside the castle (landstalker/roomkit/interior.json, garden.json ...; 2026-12-23).
Same rules as ../castle_kit/castle_kit.py: back corner at (320, 320), floor 0, 16 px = 16 units, written to landstalker/data/proxies/kit_<name>.obj."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'castle_kit'))
from castle_kit import *
def mug(x, y, z, r, h): return L(x, y, z, h, [(0.0, r * .8), (0.3, r), (0.7, r * .8), (0.8, r * .4), (1.0, r * .5)], 12)
def mirror_x(ps, w): return [([(2 * O + w - v[0], v[1], v[2]) for v in V], [f[::-1] for f in F_]) for V, F_ in ps]
def hearth(pot_=False):   # brick block 1 x 3, fire opening to +x (seen from its side: only 1 deep, the game draws the fire in front), cloth or pot on top
    o = C.hearth(O, O + 16, O, O + 48, 0, 30, '+x', open_u=(0.26, 0.76), open_h=0.72, depth=1.0) + [B(0, 16.4, 0, 48, 29.5, 32, 0.6)]
    return o + ([pot(8, 24, 31.8, 7.0, 12), B(4, 11, 4, 11, 31.8, 38, 0.6), mug(9, 38, 31.8, 2.6, 8)] if pot_ else [B(4, 11, 38, 45, 31.8, 38, 0.6), B(6, 8, 14, 22, 31.8, 40, 0.6)])
def log_y(x, y0, y1, z, r): V, f = lathe(0, 0, 0, y1 - y0, [(0.0, r), (1.0, r)], 14); return [(O + x + v[0], O + y0 + v[2], z + v[1]) for v in V], [q[::-1] for q in f]
def planks(w, d, h, n, along='x'):   # a bench: box body + n lid boards across
    o = [B(0.4, w - 0.4, 0.4, d - 0.4, 0, h - 2.2, 0.5)]; L_ = w if along == 'x' else d
    return o + [B(i * L_ / n, (i + 1) * L_ / n - 0.7, 0, d, h - 2.6, h, 0.6) if along == 'x' else B(0, w, i * L_ / n, (i + 1) * L_ / n - 0.7, h - 2.6, h, 0.6) for i in range(n)]
def bed_(w, l, h, head):   # sacking over a block, a roll of straw at the head (north)
    return [B(0, w, 0, l, 0, h - 5, 1.2, 2), B(-0.4, w + 0.4, 13, l + 0.4, h - 6, h, 1.6, 2), B(1, w - 1, 0.5, 13.5, h - 5.4, h + head, 1.8, 2)]
def rack(face, w, d, h, n, things): return cab(0, w, 0, d, 0, h, face, [('shelf', (h - 2) / n, 1, None)] * n, side=2.0) + things
def shop(w, d): return cab(0, w, 0, d, 0, 16, '+y' if w > d else '+x', [('plinth', 1), ('drawers', 12, max(w, d) // 8)], top=2.0, over=0.0)
def bunk():
    o = [B(x, x + 3.4, y, y + 3.4, 0, 46, 0.6) for x in (0, 44.6) for y in (0, 28.6)]
    return o + [B(0.5, 47.5, 0.5, 31.5, 2, 12, 0.8), B(1, 47, 1, 31, 11.6, 15.5, 1.4, 2), B(0, 48, 0, 32, 33, 42, 0.8), B(0.6, 47.4, 0.6, 31.4, 41.6, 47.5, 1.6, 2)] + [B(x, x + 1.8, 31.6, 33.4, 0, 46, 0.4) for x in (14, 22)] + [B(15.6, 22.4, 32, 33.2, z, z + 1.6, 0.3) for z in range(6, 42, 7)]
JARP = [(0.0, 5.0), (0.09, 6.6), (0.26, 8.2), (0.44, 8.6), (0.61, 7.6), (0.76, 5.4), (0.83, 5.0), (0.92, 6.0), (1.0, 6.0)]
def lib(face, w, d): return cab(0, w, 0, d, 0, 80, face, [('plinth', 11), ('shelf', 16), ('shelf', 16), ('shelf', 16), ('glassflat', 12)], side=6.0, top=6.0, books=False) + ([B(u, u + 9, 1.4, 14.5, z, z + 12, 0.3) for z in (12, 27.6, 43) for u in range(7, w - 14, 10)] if face == '+y' else [B(1.4, 14.5, u, u + 9, z, z + 12, 0.3) for z in (12, 27.6, 43) for u in range(7, d - 14, 10)])
R = {
 'hearth': lambda: hearth(), 'oven': lambda: hearth(True),
 'books_tall_l': lambda: cab(0, 16, 0, 32, 0, 64, '+x', [('plinth', 1), ('drawers', 11, 2), ('shelf', 16), ('shelf', 16), ('shelf', 16)]) + [L(8, 10, 64, 24, JARP)],
 'books_long_r': lambda: cab(0, 64, 0, 16, 0, 48, '+y', [('plinth', 1), ('drawers', 10, 4), ('shelf', 17), ('shelf', 17)]),
 'drawers_long': lambda: cab(0, 48, 0, 16, 0, 40, '+y', [('plinth', 1)] + [('drawers', 9, 3)] * 4) + cab(48, 64, 0, 16, 0, 48, '+y', [('plinth', 1), ('drawers', 9, 1), ('shelf', 17), ('shelf', 17)]) + [mug(56, 8, 48, 3, 18)],
 'glass_l': lambda: cab(0, 16, 0, 32, 0, 48, '+x', [('plinth', 2), ('glassflat', 22, 2), ('glassflat', 22, 2)]),
 'counter_wood': lambda: cab(0, 16, 0, 64, 0, 32, '+x', [('plinth', 1), ('drawers', 29, 8)], top=2.5, over=0.4),
 'shelf_log': lambda: rack('+y', 32, 16, 32, 2, [mug(8, 7, 32, 3, 9), mug(16, 6, 32, 2.6, 10)]), 'shelf_log_l': lambda: rack('+x', 16, 32, 32, 2, [mug(8, 22, 32, 4, 17), mug(8, 11, 32, 2.6, 15)]),
 'shelf_log_big': lambda: rack('+y', 48, 16, 48, 3, [mug(12, 8, 48, 4, 5), mug(24, 7, 48, 2.5, 10), mug(33, 8, 48, 3, 10), mug(43, 9, 48, 3, 10)]),
 'bed_straw': lambda: bed_(32, 48, 16, 2.0), 'bed_stone': lambda: bed_(32, 48, 15, 2.0), 'bunk_log': bunk,
 'bench_log': lambda: [log_y(4, 0, 48, 12, 3.9), log_y(12, 0, 48, 12, 3.9)] + [B(1, 15, y, y + 4, 0, 9.5, 0.8) for y in (3, 41)] + [B(2, 14, 7, 41, 3.5, 6, 0.6)],
 'bench_planks': lambda: planks(48, 16, 16, 6), 'chest_books': lambda: planks(16, 64, 16, 8, 'y'), 'table_runner': lambda: [B(0, 16, 0, 32, 0, 15.6, 0.8), B(3, 13, 3, 29, 15, 16.2, 0.4)],
 'counter_shop_r': lambda: shop(96, 16), 'counter_shop_l': lambda: shop(16, 96), 'counter_shop': lambda: shop(32, 96),
 'pew': lambda: [B(0, 112, 0, 16, 0, 13, 0.6), B(4, 108, 0.6, 15.4, 12, 16, 1.4, 2), B(0, 4.6, 0, 16, 0, 16, 0.8), B(107.4, 112, 0, 16, 0, 16, 0.8)],
 'jar_painted': lambda: [L(11, 11, 0, 23, JARP, 24)], 'books_mir_r': lambda: lib('+y', 80, 16), 'books_mir_l': lambda: lib('+x', 16, 96),
}
def tower():   # castle garden 32: round front corner, crenels one cell deep around the open platform
    o = [B(0.6, 47.4, 0.6, 63.4, 0, 214, 5.0, 3)]
    for i in range(3): o += [B(i * 16 + .3, i * 16 + 15.7, 0, 16, 213, 240 - (6 if i == 1 else 0), 0.8), B(i * 16 + .3, i * 16 + 15.7, 48, 64, 213, 240 - (6 if i == 1 else 0), 0.8)]
    for j in (1, 2): o += [B(0, 16, j * 16 + .3, j * 16 + 15.7, 213, 240, 0.8), B(32, 48, j * 16 + .3, j * 16 + 15.7, 213, 240, 0.8)]
    return o
R.update({
 'tower': tower, 'block': lambda: [B(0, 16, 0, 16, 0, 15.6, 0.8), B(0, 16, 0, 16, 15.8, 32, 0.8)], 'block_low': lambda: [B(0, 15.9, 0, 16, 0, 16, 0.8), B(16.1, 32, 0, 16, 0, 16, 0.8)],
 'fir': lambda: [L(8, 8, 0, 42, [(0.0, 2.2), (0.13, 2.4), (0.14, 10.2), (0.27, 10.6), (0.42, 8.8), (0.65, 5.2), (0.87, 2.4), (1.0, 0.8)], 24)], 'bush': lambda: [L(8, 8, 0, 26, [(0.0, 2.6), (0.23, 2.8), (0.25, 8.2), (0.42, 10.6), (0.65, 10.6), (0.85, 8.6), (1.0, 3.0)], 24)],
})
ORB = [(0.0, 2.0), (0.15, 5.2), (0.5, 7.0), (0.85, 5.0), (1.0, 1.5)]
R.update({
 'crystal_1': lambda: [B(0, 16, 0, 16, 0, 16, 0.6)], 'crystal_2': lambda: [B(0, 16, 0, 16, 0, 32, 0.6), L(8, 8, 31.8, 11, ORB)], 'crystal_3': lambda: [B(0, 16, 0, 16, 0, 48, 0.6), L(8, 8, 47.8, 11, ORB)],
 'podium': lambda: [B(0, 48, 0, 48, 0, 9, 0.8), B(1, 47, 1, 47, 8.8, 16, 0.8)],
 'pillar_palace': lambda: [L(8, 8, 0, 64, [(0.0, 7.5), (0.05, 7.5), (0.07, 5.8), (0.9, 5.4), (0.93, 7.4), (1.0, 7.6)], 20)],
 'pillar_light': lambda: [B(0.5, 15.5, 0.5, 15.5, 0, 3, 0.8), L(8, 8, 2.8, 136, [(0.0, 5.6), (0.9, 5.6), (0.92, 6.4), (0.97, 9.4), (1.0, 9.8)], 20)],
})
COL = [(0.0, 7.4), (0.05, 7.6), (0.09, 6.2), (0.12, 5.5), (0.86, 5.1), (0.89, 6.0), (0.95, 6.6), (1.0, 7.8)]   # base rings, slightly tapered shaft, capital (126: base 21 px, shaft 15 px, capital 16 px wide)
def gallery():   # palace gallery (126), 4 x 2 cells, floor 96 high: slab with a stepped, hanging edge on the two open sides, one column under the front corner cell
    o = [B(0, 64, 0, 32, 85, 96, 0.8), B(0, 62.6, 0, 30.6, 79, 85.6, 0.8), B(54.5, 63.4, 22.5, 31.4, 76.5, 79.6, 0.5), L(56, 24, 0, 77, COL, 24)]
    return o + [B(i * 4 + .5, i * 4 + 3.5, 30, 31.6, 80 - (i % 2), 86, 0.4) for i in range(16)] + [B(62, 63.6, i * 4 + .5, i * 4 + 3.5, 80 - (i % 2), 86, 0.4) for i in range(8)]   # the row of pegs under the edge
R.update({
 'corner': lambda: [q for x, y in ((16, 0), (0, 16), (16, 16)) for q in (B(x + .05, x + 15.95, y + .05, y + 15.95, 0, 15.6, 0.8), B(x + .05, x + 15.95, y + .05, y + 15.95, 15.8, 32, 0.8))],
 'hedge': lambda: [L(8, 8, 0, 5, [(0.0, 2.6), (1.0, 2.0)], 12), L(8, 8, 2.2, 25, [(0.0, 3.5), (0.1, 7.2), (0.3, 10.4), (0.5, 11.3), (0.7, 10.2), (0.88, 6.6), (1.0, 1.6)], 28)],
 'gallery_r': gallery, 'gallery_l': lambda: flip(gallery()),
})
if __name__ == '__main__':
    for n in sys.argv[1:] or R:
        p = os.path.join(OUT, 'kit_%s.obj' % n); CB.write_obj(p, R[n](), 'kit ' + n)
        t = open(p).read().replace('remake/recipes/castle_bench/castle_bench.py', 'remake/recipes/rooms_kit/rooms_kit.py').replace('read by landstalker/tools/patch_lights.py via data/light_proxies.json', 'used by landstalker/roomkit/*.json'); open(p, 'w').write(t)
