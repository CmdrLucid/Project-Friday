#!/usr/bin/env python3
"""LIGHT SHAPE: room 505, the CLIFF EDGE ROW 27 with the two ENTRANCE STEPS (2026-12-08, user rec_20261207_1924 jump mark at 50.08,27.08: hard sword-glow edge).
Replaces the box model cliffedge_505_4 (remake/recipes/proxy_cliff_rooms.py, class B cliff edge, same cells 43..51 x 27, same op).

What the light had (LANDSTALKER_LT_DUMPFILE, LANDSTALKER_SWSH_DBG=12 / 13 at Nigel 50.08,27.08 z 16): row 27 is the walkway edge above the deep cliff (row 28 = -160):
the 64 terrace (x 43..47), the steps 48 (x 48) and 32 (x 49), the floor 16 (x 50..51). cliffedge_505_4 built them as blocks with knife corners at (784, 448) and
(800, 448): the +x riser of each step (facing Nigel) took the glow at ratio 2.5, the +y front face beside it (facing away) 1.4 = a hard vertical light edge on drawn rock
that shows no crease there (the steps sit in a dark drawn recess; tools/heightview.py 505 --crop 1450,480,1630,660 --scale 5: the drawn treads match the cells; the only
drawn vertical edge is the 64 terrace corner at x 768, which stays sharp).

Shape: ONE closed solid (no inner faces: a joint face between blocks lit as a bright line before, proxy_cliff_rooms.py v2) lofted along y from 432 to 448 over the x / z
step profile; near the front (y > 448 - R) each STEP riser bends back on a quarter circle of radius R = 6, so the front-right corners of the 48 and 32 steps are round
where they are real corners (step 48 above 32, step 32 above 16); below that the front stays one plane. Bottom -160 (the deep cliff zone floor), as before.
Run: python3 remake/recipes/proxy_stairs_505.py  -> landstalker/data/proxies/cliffedge_505_4r.obj (our own geometry); prints the op (replaces cliffedge_505_4)."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
Y0, Y1, ZB, R, NA = 432.0, 448.0, -160.0, 6.0, 8
XL, XR = 688.0, 832.0

def profile(y):
    """x / z outline of the slice at y: from the bottom left over the steps to the bottom right"""
    k = 0.0 if y <= Y1 - R else R - math.sqrt(max(R * R - (y - (Y1 - R)) ** 2, 0.0))   # how far a riser bends back
    e1, e2 = 784.0 - k, 800.0 - k
    return [(XL, ZB), (XL, 64.0), (768.0, 64.0), (768.0, 48.0), (e1, 48.0), (e1, 32.0), (e2, 32.0), (e2, 16.0), (XR, 16.0), (XR, ZB)]

def mesh():
    ys = [Y0] + [Y1 - R + R * math.sin(math.pi / 2 * i / NA) for i in range(0, NA + 1)]
    V, F = [], []; n = len(profile(Y0)); rows = []
    for y in ys:
        rows.append(len(V)); V += [(x, y, z) for x, z in profile(y)]
    for a, b in zip(rows, rows[1:]):   # sides between slices
        for i in range(n):
            j = (i + 1) % n; F += [(a + i, a + j, b + j), (a + i, b + j, b + i)]
    for base, flip in ((rows[0], False), (rows[-1], True)):   # end caps: fan from the bottom left corner (every outline point is seen from it)
        for i in range(1, n - 1):
            F.append((base, base + i + 1, base + i) if not flip else (base, base + i, base + i + 1))
    F = [f for f in F if len({V[f[0]], V[f[1]], V[f[2]]}) == 3]   # no zero-area triangles (the straight slices repeat points)
    return V, F

def volume(V, F):
    s = 0.0
    for a, b, c in F:
        (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = V[a], V[b], V[c]
        s += x1 * (y2 * z3 - z2 * y3) - y1 * (x2 * z3 - z2 * x3) + z1 * (x2 * y3 - y2 * x3)
    return s / 6.0

if __name__ == "__main__":
    V, F = mesh(); vol = volume(V, F)
    if vol < 0: F = [(a, c, b) for a, b, c in F]; vol = -vol
    box = 16 * (80 * 224 + 16 * 208 + 16 * 192 + 32 * 176)
    p = os.path.join(ROOT, "landstalker", "data", "proxies", "cliffedge_505_4r.obj")
    with open(p, "w") as f:
        f.write("# room 505 class B cliff edge row 27 (cells 43..51) with the entrance steps rounded at their front-right corners, light proxy (remake/recipes/proxy_stairs_505.py), game coordinates x east, y south, z up\n")
        for v in V: f.write("v %g %g %g\n" % v)
        for q in F: f.write("f %d %d %d\n" % tuple(i + 1 for i in q))
    print("proxy_stairs_505: %d triangles, volume %.0f (blocks %.0f) -> %s" % (len(F), vol, box, p))
    print(json.dumps({"op": "mesh", "cells": [43, 27, 51, 27], "file": "proxies/cliffedge_505_4r.obj", "surface": True,
                      "why": "room 505 CLASS B cliff EDGE row 27 with the ENTRANCE STEPS (2026-12-08, replaces cliffedge_505_4; user rec_20261207_1924 jump mark at 50.08,27.08: hard sword-glow edge): "
                             "the block corners (784, 448) / (800, 448) split the lit +x riser from the +y front face facing away (ratio 2.5 vs 1.4) where the drawing shows one dark recess "
                             "without a crease; one closed solid from -160 with the step corners rounded (radius 6), the 64 terrace corner stays sharp as drawn; remake/recipes/proxy_stairs_505.py"}, ensure_ascii=False))
