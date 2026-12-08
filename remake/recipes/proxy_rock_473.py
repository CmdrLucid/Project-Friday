#!/usr/bin/env python3
"""LIGHT SHAPE: the big rock wall of room 473 (2026-11-29, user recording rec_20261128_2013: 'the sword glow makes a rectangle with hard edges on the rock wall').

Drawing (measured on the room picture, cell units, u = 16 (x - y) + 1184, v = 8 (x + y) - z):
  * the plateau (walkable 208, the back cells (28..30, 28..30) at 224) has a front edge that is a STAIRCASE of cells along x + y = 67..69 (rows 32..36, 2-cell steps)
    and a straight +x edge at x = 36 (rows 27..32); the drawn rock below it is ONE face on the plane x + y = 68 (top edge v 330..344 -> 67.3..68,
    foot v 510..540 -> 65.8..69.5 behind the bushes; 2026-11-29 first try 69 put the pine ledge behind the face) from the map's left edge (u 1056 = x - y = -8) to the corner (36, 32), then the +x face x = 36 back to row 27;
  * a small ledge with a pine on the face at u ~1160 (x - y ~ -1.5), the game's ledge cells (32..33, 34..35) at 128.
The light built the wall from cell columns (+x / +y saw-tooth): the sword glow lit every other column = a rectangle with hard vertical edges; the left rock mass
(21..27, 17..39) was void the light painted as water 120..216.
Model: the rock mass = the polygon (30, 38) -> (36, 32) -> (36, 27) -> (31, 27) -> (31, 31) -> (23, 31) -> back along x - y = -8, extruded 16 .. 208, cut into the
op rectangles (an outdoor surface mesh owns its whole rectangle: rectangles that hold no bushes / no 224 cells): a = x 31..35 y 27..35, b = x 23..30 y 31..39,
c = x 31..31 y 36..38; + the pine ledge (a shelf 112..128 in front of the face, part of piece a).
Run: python3 remake/recipes/proxy_rock_473.py [--ops]   -> landstalker/data/proxies/rock_473_{a,b,c}.obj (our own geometry), --ops prints the light ops."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "..", "landstalker", "data", "proxies")
RF = 1.5   # 2026-12-08 (user rec_20261206_1717 / rec_20261207_1924, Nigel at the rock foot 35.08,34.08: a tall lit column with a HARD vertical right edge = the knife corner
# (36, 32) between the x + y = 68 face and the +x face x = 36: glow ratio 1.8 -> 1.26 within 4 px, the drawing shows no crease there): the corner is a round of radius RF cells
# (24 units, tangent points 10 units from the corner; 1.0 was too small for the 4 unit light field), the glow now fades over ~24 px; the blocky 8 px patches
# above are in the DRAWING (Lighting off shows them too)

def fillet(P, d1, d2, r, n=6):
    """round the polygon corner P (incoming edge direction d1, outgoing d2, both unit) with radius r on the rock side (left of the walk = -x / -y here)"""
    import math
    n1, n2 = (d1[1], -d1[0]), (d2[1], -d2[0])   # inward normals (the rock lies to the right of the walk (30, 38) -> (36, 32) -> (36, 27): towards -x -y)
    # C - P = (a, b) with (a, b) . n1 = r and (a, b) . n2 = r
    det = n1[0] * n2[1] - n1[1] * n2[0]; a = (r * n2[1] - r * n1[1]) / det; b = (n1[0] * r - n2[0] * r) / det
    C = (P[0] + a, P[1] + b); T1 = (C[0] - n1[0] * r, C[1] - n1[1] * r); T2 = (C[0] - n2[0] * r, C[1] - n2[1] * r)
    a1, a2 = math.atan2(T1[1] - C[1], T1[0] - C[0]), math.atan2(T2[1] - C[1], T2[0] - C[0])
    if a2 - a1 > math.pi: a2 -= 2 * math.pi
    if a1 - a2 > math.pi: a2 += 2 * math.pi
    return [(C[0] + r * math.cos(a1 + (a2 - a1) * k / n), C[1] + r * math.sin(a1 + (a2 - a1) * k / n)) for k in range(n + 1)]

_s = 2 ** -0.5
POLY = [(30, 38)] + fillet((36, 32), (_s, -_s), (0.0, -1.0), RF) + [(36, 27), (31, 27), (31, 31), (23, 31)]   # any winding: prism() orders it
Z0, Z1 = 16, 208
PIECES = {"a": (31, 27, 35, 35, 16), "b": (23, 31, 30, 39, 24), "c": (31, 36, 31, 38, 24)}   # cells x0 y0 x1 y1, floor under the uncovered part (16 / the forest floor 24)
LEDGE = [(34, 34), (34, 36), (32, 36)]   # the pine ledge = the part of the game's ledge cells (32..33, 34..35) in front of the face (x + y >= 68)
LEDGE_Z = (112, 128)   # its top = the game's ledge height (drawn ledge top v ~416 = 8 * 68 - 128)

def clip(poly, x0, y0, x1, y1):
    """Sutherland-Hodgman: the polygon inside the rectangle [x0, x1] x [y0, y1]"""
    def cut(P, inside, inter):
        out = []
        for i in range(len(P)):
            a, b = P[i - 1], P[i]
            if inside(b):
                if not inside(a): out.append(inter(a, b))
                out.append(b)
            elif inside(a): out.append(inter(a, b))
        return out
    def ix(a, b, X): t = (X - a[0]) / (b[0] - a[0]); return (X, a[1] + t * (b[1] - a[1]))
    def iy(a, b, Y): t = (Y - a[1]) / (b[1] - a[1]); return (a[0] + t * (b[0] - a[0]), Y)
    P = poly
    for inside, inter in ((lambda p: p[0] >= x0, lambda a, b: ix(a, b, x0)), (lambda p: p[0] <= x1, lambda a, b: ix(a, b, x1)),
                          (lambda p: p[1] >= y0, lambda a, b: iy(a, b, y0)), (lambda p: p[1] <= y1, lambda a, b: iy(a, b, y1))):
        if P: P = cut(P, inside, inter)
    Q = []
    for p in P:   # no repeated points (a polygon corner on the rectangle edge comes out twice)
        if not Q or abs(p[0] - Q[-1][0]) + abs(p[1] - Q[-1][1]) > 1e-9: Q.append(p)
    if len(Q) > 1 and abs(Q[0][0] - Q[-1][0]) + abs(Q[0][1] - Q[-1][1]) <= 1e-9: Q.pop()
    return Q

def area(P): return sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P))) / 2

def prism(P, z0, z1, V, F):
    """closed prism over the polygon P (cell units -> game units x 16); outward winding (counter-clockwise from outside, game axes x east y south z up)"""
    if area(P) < 0: P = P[::-1]   # the same winding as the other light OBJs (cliffedge: top (x0, y0) -> (x1, y0) -> (x1, y1) -> (x0, y1) = positive signed area in x, y)
    n = len(V); k = len(P)
    V += [(16 * x, 16 * y, z0) for x, y in P] + [(16 * x, 16 * y, z1) for x, y in P]
    F.append(tuple(n + k + i for i in range(k)))            # top
    F.append(tuple(n + i for i in reversed(range(k))))      # bottom
    for i in range(k):
        j = (i + 1) % k; F.append((n + i, n + j, n + k + j, n + k + i))   # sides

def build(write=True):
    ops = []
    for name, (x0, y0, x1, y1, fl) in PIECES.items():
        V, F = [], []
        P = clip(POLY, x0, y0, x1 + 1, y1 + 1)
        if len(P) >= 3: prism(P, Z0, Z1, V, F)
        if name == "a": prism(LEDGE, *LEDGE_Z, V, F)
        if write:
            with open(os.path.join(OUT, "rock_473_%s.obj" % name), "w") as f:
                f.write("# room 473 ROCK WALL piece %s: the rock mass in cells %d..%d x %d..%d, front face on x + y = 68 (screen-facing) and x = 36, 16 .. 208%s "
                        "(remake/recipes/proxy_rock_473.py). GAME coordinates x east, y south, z up.\n" % (name, x0, x1, y0, y1, ", + the pine ledge 112..128" if name == "a" else ""))
                for v in V: f.write("v %g %g %g\n" % v)
                for q in F: f.write("f " + " ".join(str(i + 1) for i in q) + "\n")
        ops.append({"op": "mesh", "cells": [x0, y0, x1, y1], "file": "proxies/rock_473_%s.obj" % name, "surface": True, "floor": fl,
                    "why": "room 473 ROCK WALL (2026-11-29, user rec_20261128_2013: the sword glow made a rectangle with hard edges): the drawn wall is ONE face on x + y = 68 "
                           "(measured: top v 330..344, foot 510..540) and x = 36; the light had a +x / +y saw-tooth of cell columns; piece %s; remake/recipes/proxy_rock_473.py" % name})
    return ops

if __name__ == "__main__":
    ops = build()
    if "--ops" in sys.argv: print(json.dumps(ops, indent=1))
    else: print("rock_473: %d pieces written" % len(ops))
