#!/usr/bin/env python3
"""LIGHT SHAPE: the two slim ROUND TOWERS of the Mercator castle wall beside the drawbridge gate, room 632 (HANDOFF NEXT -424, user 2026-12-13:
'die sind gleich, 1 Modell reicht').  The height map holds each tower as a BOX of three blocked cells of height 13 in front of the wall
(row 13 = top 208): x 24..26 y 14 (left) and x 51..53 y 14 (right), bank 1 (16) - the same cells as the round tower of 635 (x 23..25 y 17,
wall row 16) moved by (+1, -3) and (+28, -3) cells.  MEASURED 2026-12-13 on the drawn pictures (romrender, U = x - y + 1184, V = (x + y) / 2 - z):
635's tower window U 1272..1336 V 96..336 against 632 shifted by (dU, dV) = (+64, -16) / (+496, +200): the tower columns are pixel-identical
(right tower 0 of 11520 pixels differ, left tower only the 8 px tile row V 96..103 where 635's picture is cut and 632's is not; 632 cuts its
tower in the same 8 px steps one row higher, front column at z 236 = the same cut top).  So this recipe copies the measured 635 model
(landstalker/data/proxies/tower_635.obj, remake/recipes/proxy_tower_635.py: r 16 round tower centred on the wall face, two arched windows,
the wall piece behind it) moved by (+16, -48, 0) and (+448, -48, 0).  Pure Python, no ROM.
Run: python3 remake/recipes/proxy_towers_632.py -> landstalker/data/proxies/tower_632_l.obj, tower_632_r.obj"""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); PROX = os.path.join(HERE, "..", "..", "landstalker", "data", "proxies")
src = os.path.join(PROX, "tower_635.obj")
for tag, DX, DY in (("l", 16.0, -48.0), ("r", 448.0, -48.0)):
    dst = os.path.join(PROX, "tower_632_%s.obj" % tag); xs, ys = [], []
    with open(dst, "w") as fo:
        fo.write("# light proxy: Mercator 632 castle wall round tower (%s) = the 635 tower model moved by (%+g, %+g, 0) (remake/recipes/proxy_towers_632.py). GAME coordinates x east, y south, z up.\n" % ("left" if tag == "l" else "right", DX, DY))
        for l in open(src):
            if l.startswith("v "):
                x, y, z = map(float, l.split()[1:4]); x += DX; y += DY; xs.append(x); ys.append(y)
                fo.write("v %g %g %g\n" % (round(x, 3), round(y, 3), round(z, 3)))
            elif l.startswith("f "): fo.write(l)
    print("proxy_towers_632 %s: %d vertices -> %s; cells x %d..%d y %d..%d" % (tag, len(xs), dst, int(min(xs)) // 16, int((max(xs) - 0.01)) // 16, int(min(ys)) // 16, int((max(ys) - 0.01)) // 16))
