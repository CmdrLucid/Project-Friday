#!/usr/bin/env python3
"""LIGHT SHAPE: room 514, the ROCK SPUR in front of the west exit platform (2026-12-08, user rec_20261207_1924, jump mark at the west exit stairs:
'die Treppe ... falsches Schwertlicht', 'das Felsteil links hinten gar nicht beleuchtet ... da fehlt eine 3D-Form fuer die Klippe').

What the light had: the drawn rock below / in front of the 208 exit platform (platform = cells 26..28 x 28..29) stands on BLOCKED height-0 cells (x <= 27);
the light's water rule filled them as water floors at 88 / 136 (LANDSTALKER_LT_DUMPFILE): a pit, the platform got a 120 unit high south face (208 -> 88)
and the drawn rock face did not exist = no sword glow on it, a bright box column beside it.

Measured on the room picture (tools/heightview.py 514 --crop 1000,150,1300,420 --scale 3): the platform's front edge is y 480 (top 208, west corner x 416);
the rock below it falls to the 144 floor with its FOOT at (446, 508) at the left end; its left outline runs from the platform's west corner down to that foot.
The drawn foot lies IN FRONT of the platform / stairs on the walkable floor row 30 (cells 28..31): drawn rock there, as the picture shows it (overlay check
~/Project-Friday-Test/lktest/lichtfehler7/spur_overlay2.png); the user decides if it should end behind the walkable edge instead (lesson 2026-11-30, water).

Shape (v2 after the overlay check: the rock sits UNDER the platform and the stairs, x 443..503): top edge = the drawn tread edges at y 480 (208 / 192 / 176 / 160), surface z = 144 + (top - 144) * (1 - t^2) down to the foot line, which bulges 26 in front at x 443 and meets y 480 at x 503 (the drawn foot), the
bottom at 144 (the mesh op floor), back face y 480 hidden in the platform / steps. The foot reaches up to 26 units (x 443) .. 0 (x 503) into the walkable floor row 30 (as drawn).
Run: python3 remake/recipes/proxy_rock_514w.py  -> landstalker/data/proxies/rock_514_w.obj (our own geometry); add the printed op to light_proxies.json."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
Y0, ZF, XA, XB, EMAX, NI, NJ = 480.0, 144.0, 443.0, 503.0, 26.0, 30, 12   # front plane of platform / stairs, floor, drawn left / right end, bulge at the left

def ztop(x):   # the drawn top edges: platform 208 (x < 464), steps 192 / 176 / 160, smoothed over 3 units at each step (no knife edge)
    z = 208.0
    for e, h in ((464.0, 192.0), (480.0, 176.0), (496.0, 160.0)):
        z -= (16.0 * min(max((x - e + 1.5) / 3.0, 0.0), 1.0))
    return z

def surf(i, j):
    """i: along x from XA to XB, j: from the top edge (t 0) to the foot (t 1); the foot line runs from (XA, 480 + EMAX) to (XB, 480): the drawn bulge"""
    x = XA + (XB - XA) * i / NI; t = j / NJ; e = EMAX * (XB - x) / (XB - XA)
    zt = ztop(x); return (x, Y0 + e * t, ZF + (zt - ZF) * (1.0 - t * t))

def mesh():
    V, F = [], []
    top = [[len(V) + j * (NI + 1) + i for i in range(NI + 1)] for j in range(NJ + 1)]
    for j in range(NJ + 1):
        for i in range(NI + 1): V.append(surf(i, j))
    bot = [[len(V) + j * (NI + 1) + i for i in range(NI + 1)] for j in range(NJ + 1)]
    for j in range(NJ + 1):
        for i in range(NI + 1): x, y, z = surf(i, j); V.append((x, y, ZF))
    for j in range(NJ):   # top (normal up / +y): counter-clockwise seen from above
        for i in range(NI):
            a, b, c, d = top[j][i], top[j][i + 1], top[j + 1][i + 1], top[j + 1][i]
            F += [(a, d, c), (a, c, b)]
    for j in range(NJ):   # bottom (normal down)
        for i in range(NI):
            a, b, c, d = bot[j][i], bot[j][i + 1], bot[j + 1][i + 1], bot[j + 1][i]
            F += [(a, b, c), (a, c, d)]
    for j in range(NJ):   # right side x = 448 (normal +x) and left side (normal -x)
        a, b = top[j][NI], top[j + 1][NI]; c, d = bot[j + 1][NI], bot[j][NI]; F += [(a, b, c), (a, c, d)]
        a, b = top[j][0], top[j + 1][0]; c, d = bot[j + 1][0], bot[j][0]; F += [(a, c, b), (a, d, c)]
    for i in range(NI):   # back face y = 480 (normal -y, hidden in the platform)
        a, b = top[0][i], top[0][i + 1]; c, d = bot[0][i + 1], bot[0][i]; F += [(a, b, c), (a, c, d)]
    return V, F

def orient_check(V, F):
    """signed volume > 0 = outward winding (counter-clockwise around the outward normal)"""
    s = 0.0
    for a, b, c in F:
        (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = V[a], V[b], V[c]
        s += x1 * (y2 * z3 - z2 * y3) - y1 * (x2 * z3 - z2 * x3) + z1 * (x2 * y3 - y2 * x3)
    return s / 6.0

if __name__ == "__main__":
    V, F = mesh(); vol = orient_check(V, F)
    if vol < 0: F = [(a, c, b) for a, b, c in F]; vol = -vol
    p = os.path.join(ROOT, "landstalker", "data", "proxies", "rock_514_w.obj")
    with open(p, "w") as f:
        f.write("# room 514 rock spur in front of the west exit platform (cells 27..31 x 30..31), light proxy (remake/recipes/proxy_rock_514w.py), game coordinates x east, y south, z up\n")
        for v in V: f.write("v %g %g %g\n" % v)
        for q in F: f.write("f %d %d %d\n" % tuple(i + 1 for i in q))
    print("proxy_rock_514w: %d triangles, volume %.0f -> %s" % (len(F), vol, p))
    print(json.dumps({"op": "mesh", "cells": [27, 30, 31, 31], "file": "proxies/rock_514_w.obj", "surface": True, "floor": 144,
                      "why": "room 514 ROCK SPUR in front of the west exit platform (2026-12-08, user rec_20261207_1924 at the west stairs: 'das Felsteil links hinten gar nicht "
                             "beleuchtet ... da fehlt eine 3D-Form'): the drawn rock below the 208 platform stood on blocked height-0 cells that the water rule filled "
                             "at 88 / 136 (a pit, no face for the sword glow); rounded rock under the platform and the steps from their front edges (y 480) to the drawn foot bulging to y 506 at x 443, on the 144 floor; "
                             "remake/recipes/proxy_rock_514w.py"}))
