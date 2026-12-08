#!/usr/bin/env python3
"""LIGHT SHAPE: room 514, the two LOWER STEPS of the west exit stairs (2026-12-08, user rec_20261207_1924, jump mark at the top step: hard vertical light edge).

What the light had: the stairs are cells 28..31 x 28..29 (game heights 208 / 192 / 176 / 160, LANDSTALKER_LT_DUMPFILE). The outdoor object rule (lk_lt_extrude,
LANDSTALKER_LIGHTING_DBG=5) made the 192 step (cells 29,28..29) and the 176 step (30,28..29) 'small pieces on a bigger object' (like pines on a house: more lower
than higher neighbours) = small objects 11 / 12 on ground 144 with a lathe each; the lathes were removed earlier (light_proxies 514 'remove [30,30]' / '[31,30]'),
so the light's view ray saw the 144 ground there: the platform's +x riser (x 464, 208 -> 144) stood free and took the sword glow as one tall lit wall, its end
at y 448 = the hard vertical edge in front of the drawn back rock (LANDSTALKER_SWSH_DBG=12: cells 28,28 +x face, z 163..191 where the drawn step 192 is).

Shape = the drawn steps (measured on the height map and the picture: tread 192 x 464..480, tread 176 x 480..496, both y 448..480, standing on the 144 floor),
a solid profile extruded along y; each step nose is rounded off over 2 units like the drawn worn rock edge (no knife edge for the glow).
Run: python3 remake/recipes/proxy_stairs_514w.py  -> landstalker/data/proxies/stairs_514_w.obj (our own geometry); add the printed op to light_proxies.json."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
Y0, Y1, ZF, R = 448.0, 480.0, 144.0, 2.0

def outline():
    pts = [(464.0, ZF), (464.0, 192.0)]
    for xe, zt, znext in ((480.0, 192.0, 176.0), (496.0, 176.0, 160.0)):
        pts.append((xe - R, zt))
        for k in range(1, 4):
            a = math.pi / 2 * k / 4; pts.append((xe - R + R * math.sin(a), zt - R + R * math.cos(a)))
        pts.append((xe, zt - R)); pts.append((xe, znext) if xe < 496.0 else (xe, ZF))
    return pts   # walking: up the back riser, over the treads, down the noses (clockwise seen from +y)

def mesh():
    P = outline(); n = len(P); V = [(x, Y0, z) for x, z in P] + [(x, Y1, z) for x, z in P]; F = []
    for i in range(n):   # side quads between consecutive outline points
        j = (i + 1) % n; F += [(i, j, n + j), (i, n + j, n + i)]
    # end caps (y = 448 and y = 480): the outline is not convex (steps): fan from the bottom-left corner works because every point is visible from (464, 144)
    for i in range(1, n - 1):
        F.append((0, i + 1, i)); F.append((n, n + i, n + i + 1))
    return V, F

def orient_check(V, F):
    s = 0.0
    for a, b, c in F:
        (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = V[a], V[b], V[c]
        s += x1 * (y2 * z3 - z2 * y3) - y1 * (x2 * z3 - z2 * x3) + z1 * (x2 * y3 - y2 * x3)
    return s / 6.0

if __name__ == "__main__":
    V, F = mesh(); vol = orient_check(V, F)
    if vol < 0: F = [(a, c, b) for a, b, c in F]; vol = -vol
    p = os.path.join(ROOT, "landstalker", "data", "proxies", "stairs_514_w.obj")
    with open(p, "w") as f:
        f.write("# room 514 west exit stairs, the 192 / 176 steps (cells 29..30 x 28..29), light proxy (remake/recipes/proxy_stairs_514w.py), game coordinates x east, y south, z up\n")
        for v in V: f.write("v %g %g %g\n" % v)
        for q in F: f.write("f %d %d %d\n" % tuple(i + 1 for i in q))
    print("proxy_stairs_514w: %d triangles, volume %.0f (boxes would be %.0f) -> %s" % (len(F), vol, 32 * (16 * 48 + 16 * 32), p))
    print(json.dumps({"op": "mesh", "cells": [29, 28, 30, 29], "file": "proxies/stairs_514_w.obj", "surface": True,
                      "why": "room 514 WEST EXIT STAIRS, steps 192 / 176 (2026-12-08, user rec_20261207_1924 jump mark at the top step: hard vertical light edge): the object rule made "
                             "both steps small objects on the 144 ground whose lathes were removed (remove [30,30] / [31,30]), so the view ray saw the platform's +x riser down to 144 "
                             "= one tall lit wall in the sword glow ending in a hard edge; the drawn steps as a solid with rounded noses; remake/recipes/proxy_stairs_514w.py"}))
