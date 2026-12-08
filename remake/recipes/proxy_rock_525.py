#!/usr/bin/env python3
"""LIGHT SHAPE: room 525, the PINE TERRACE rock left of the 224 / 240 summit steps (2026-12-08, user rec_20261206_1856 frame 12314 + rec_20261207_1924:
a hard vertical edge in the sword glow on the drawn rock face behind Nigel at (49.0F, 45.07), z 176).

What the light had (LANDSTALKER_LT_DUMPFILE, LANDSTALKER_SWSH_DBG=12): the cells 45..48 x 43..44 are invisible BARRIER cells ($4F) in the game; the light's
void painter filled row 43 as water at 32 / 32 / 152 / 216 and the phantom fix ('ground' 45..47 x 44 at 176) made row 44 a flat floor, so the drawn rock
face left of the 224 riser (49, 44) did not exist: the glow lit the 224 riser (x >= 784) and saw past its left end onto the lake (receiver 34,31 z 0) =
a hard vertical edge on drawn continuous rock.

Measured on the room picture (tools/heightview.py 525 --crop 1150,420,1300,560 --scale 6): the drawn face is the CONTINUATION of the 224 riser plane y 720
to the left; its top edge runs parallel to the grid (constant height): at U 1200 the top is V 506.7 -> on y 720: x 736, z 221 (+-3 px) = the 224 plateau
the pines stand on; its left end is the drawn vertical edge at U ~1185 = x 720 (cell 45). Behind it (rows 43..44) the pine plateau, behind that the lake.

Shape: a rock block x 720..784, y 688..720 from the lake floor (z 0) to the 224 plateau; the front top edge and the left edges rounded with radius 6
(worn rock, no knife edge for the glow), the right end reaches 2 units INTO the game's 224 / 240 columns (49, 43..44):
ending exactly at x 784 left a sub-pixel slot where its +x side wall caught the glow (a 1 px bright vertical line, lightedges --sword).
Run: python3 remake/recipes/proxy_rock_525.py  -> landstalker/data/proxies/rock_525_t.obj (our own geometry); add the printed op to light_proxies.json."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
X0, X1, Y0, Y1, ZB, ZT, R, ST = 720.0, 786.0, 688.0, 720.0, 0.0, 224.0, 6.0, 2.0

def ztop(x, y):
    """the plateau height with the rounded front (y 720) and left (x 720) edges: a quarter circle of radius R from the edge inwards"""
    dy, dx = max(R - (Y1 - y), 0.0), max(R - (x - X0), 0.0)
    d = math.hypot(dx, dy)
    if d > R: d = R
    return ZT - R + math.sqrt(R * R - d * d)

def mesh():
    xs = [X0 + ST * i for i in range(int((X1 - X0) / ST) + 1)]
    ys = [Y0 + ST * j for j in range(int((Y1 - Y0) / ST) + 1)]
    nx, ny = len(xs), len(ys); V, F = [], []
    top = [[0] * nx for _ in ys]
    for j, y in enumerate(ys):
        for i, x in enumerate(xs): top[j][i] = len(V); V.append((x, y, ztop(x, y)))
    for j in range(ny - 1):   # top, normal up
        for i in range(nx - 1):
            a, b, c, d = top[j][i], top[j][i + 1], top[j + 1][i + 1], top[j + 1][i]
            F += [(a, b, c), (a, c, d)]
    def wall(idx):   # a side wall from the top border vertices idx (in order) down to ZB
        base = []
        for k in idx: x, y, _ = V[k]; base.append(len(V)); V.append((x, y, ZB))
        for k in range(len(idx) - 1): F.extend([(idx[k], idx[k + 1], base[k + 1]), (idx[k], base[k + 1], base[k])])
        return base
    bf = wall([top[ny - 1][i] for i in range(nx)])            # front y 720
    bb = wall([top[0][i] for i in range(nx)][::-1])           # back y 688
    bl = wall([top[j][0] for j in range(ny)][::-1])           # left x 720
    br = wall([top[j][nx - 1] for j in range(ny)])            # right x 784
    # bottom (z 0): one quad over the corners
    c00, c10, c11, c01 = len(V), len(V) + 1, len(V) + 2, len(V) + 3
    V += [(X0, Y0, ZB), (X1, Y0, ZB), (X1, Y1, ZB), (X0, Y1, ZB)]; F += [(c00, c11, c10), (c00, c01, c11)]
    return V, F

def fix_orientation(V, F):
    """every face counter-clockwise around the OUTWARD normal: flip faces whose normal points to the block's inside (convex enough: test against the centre)"""
    cx, cy, cz = (X0 + X1) / 2, (Y0 + Y1) / 2, (ZB + ZT) / 2; out = []
    for a, b, c in F:
        (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = V[a], V[b], V[c]
        n = ((y2 - y1) * (z3 - z1) - (z2 - z1) * (y3 - y1), (z2 - z1) * (x3 - x1) - (x2 - x1) * (z3 - z1), (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1))
        m = ((x1 + x2 + x3) / 3 - cx, (y1 + y2 + y3) / 3 - cy, (z1 + z2 + z3) / 3 - cz)
        if n[0] * n[0] + n[1] * n[1] + n[2] * n[2] < 1e-9: continue   # degenerate (zero area)
        out.append((a, b, c) if n[0] * m[0] + n[1] * m[1] + n[2] * m[2] >= 0 else (a, c, b))
    return out

def volume(V, F):
    s = 0.0
    for a, b, c in F:
        (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = V[a], V[b], V[c]
        s += x1 * (y2 * z3 - z2 * y3) - y1 * (x2 * z3 - z2 * x3) + z1 * (x2 * y3 - y2 * x3)
    return s / 6.0

if __name__ == "__main__":
    V, F = mesh(); F = fix_orientation(V, F); vol = volume(V, F)
    p = os.path.join(ROOT, "landstalker", "data", "proxies", "rock_525_t.obj")
    with open(p, "w") as f:
        f.write("# room 525 pine terrace rock (cells 45..48 x 43..44), light proxy (remake/recipes/proxy_rock_525.py), game coordinates x east, y south, z up\n")
        for v in V: f.write("v %g %g %g\n" % v)
        for q in F: f.write("f %d %d %d\n" % tuple(i + 1 for i in q))
    print("proxy_rock_525: %d triangles, volume %.0f (box %.0f) -> %s" % (len(F), vol, (X1 - X0) * (Y1 - Y0) * (ZT - ZB), p))
    print(json.dumps({"op": "mesh", "cells": [45, 43, 48, 44], "file": "proxies/rock_525_t.obj", "surface": True,
                      "why": "room 525 PINE TERRACE ROCK (2026-12-08, user rec_20261206_1856 / rec_20261207_1924: hard vertical sword-glow edge on the rock behind Nigel at 49.0F,45.07): "
                             "barrier cells 45..48 x 43..44 were a water hole (32 / 152 / 216) + a 176 floor, so the drawn rock face left of the 224 riser (49, 44) was missing and the glow "
                             "saw the lake past the riser's end; the drawn face continues the riser plane y 720 up to the 224 pine plateau (measured U 1200 V 506.7), left end x 720; "
                             "rounded front / left edges; remake/recipes/proxy_rock_525.py"}, ensure_ascii=False))
