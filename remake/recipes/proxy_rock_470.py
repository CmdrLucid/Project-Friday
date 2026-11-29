#!/usr/bin/env python3
"""LIGHT SHAPE: the rock bowl of room 470 (cave door, forest floor, two stairs), 2026-11-29 (user rec_20261128_2013: hard sword-glow edges on the left wall
above the left stairs, on the back wall behind the forest and right of the right stairs; HANDOFF 0a547 / 0a548).

Replaces the 2026-11-27 cell-rectangle pieces of remake/recipes/proxy_rock_rooms.py (SPECS 470) where the drawing is NOT made of cell edges.
Projection (cell units): U = 16 (x - y) + 1184, V = 8 (x + y) - z; outline (top) = rock_outlines.json seen edge-on, as in rockwall.py.
Measured on the room picture (rom_picture.py + a cell grid, ~/Project-Friday-Test/lktest/r470):
  * LEFT STAIRS (steps (21..22, 42..47) 64 / 48 / 32 / 16): the drawn rock face comes down to the steps' left edges and to the left edge of the 16 landing
    = the plane x = 21 (the face fills U 752..848 exactly between the steps and the room's left silhouette); the light had it at x = 19 (piece i) behind a
    2-cell VOID trench (19..20, 43..47) = the glow lit a far wall with a hard corner at (19, 46). Its upper back is cut by the drawn CREASE (the silhouette of
    this rock bulge against the wall behind): on x = 21 the crease rises from y 42.5 / z 90 to y 44.8 / z 204 (5 points, 49 units per row) = an inclined back
    y = 42.29 + (z - 80) / 49.3 (hidden from the camera, it faces away); the game's own blocks (19, 42) 160 / (20, 42) 112 are this bulge. Piece k = the
    convex solid x 19..21, y 42..48 below that plane and the edge-on outline (here exactly the plane z = x - 30.67, outline V = 622.67 - U / 2 +- 1.8).
  * LEFT WALL behind the left pine row: the light's front stepped x 23 (rows 30..34) -> 22 (35) -> 20 (36) -> 19 (37..) = vertical +y stripes over the whole
    wall (light view) where the drawing is one smooth concave wall (no vertical edges at x - y = -13 / -16 / -18); now one S curve
    x = 23 - 4 smoothstep((y - 32.5) / 4.5) behind the game's corner cells (22, 35), (20, 36), (19, 37) (rock only taken away, the pines stay in front).
  * RIGHT END of the wall behind the ledge (piece h): the drawn shoulder right of the landing ends at x - y = 9.94 (right silhouette V 328..360), a ROUNDED
    corner: arc radius 0.7 about (35.3, 26.3) instead of the 90 degree corner (36, 27) (max x - y of the arc 9.99).
  * kept as drawn: the notch (24, 29) at the ledge's left end (drawn: a dark +x strip at x - y -6 .. -4.9 between the bright +y faces = the light's slot).
Run: python3 remake/recipes/proxy_rock_470.py [--ops]   -> landstalker/data/proxies/rock_470_<piece>.obj (our own geometry); --ops prints the light ops."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "..", "landstalker", "data", "proxies")
sys.path.insert(0, os.path.join(HERE, "..", "lib")); sys.path.insert(0, HERE)
import rockwall as RW
import proxy_rock_rooms as PR
PR.SPECS[470] = dict(pieces=[], u=(704, 1343))   # the outline's screen column range (the 2026-11-27 spec; the pieces are built here)

def wall_x(y):
    """the left wall's front (cell units): x = 23 down to row 32.5, an S curve to x = 19 at row 37, then 19"""
    t = min(max((y - 32.5) / 4.5, 0.0), 1.0)
    return 23.0 - 4.0 * t * t * (3.0 - 2.0 * t)

def left_cut(r, n=36):
    """polygon of rectangle r (cells inclusive) cut to x <= wall_x(y)"""
    x0, y0, x1, y1 = r[0], r[1], r[2] + 1, r[3] + 1
    ys = sorted(set([y0 + (y1 - y0) * i / n for i in range(n + 1)] + [y for y in (32.5, 37.0) if y0 < y < y1]))
    return [(x0, y0)] + [(max(x0, min(x1, wall_x(y))), y) for y in ys] + [(x0, y1)]

def round_corner(r, c, rad, n=8):
    """polygon of rectangle r with its +x / +y corner rounded: arc of radius rad about c"""
    import math
    x0, y0, x1, y1 = r[0], r[1], r[2] + 1, r[3] + 1
    arc = [(c[0] + rad * math.cos(math.pi / 2 * i / n), c[1] + rad * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]
    return [(x0, y0), (x1, y0), (x1, c[1])] + arc + [(c[0], y1), (x0, y1)]

# piece: (cells x0 y0 x1 y1, footprint polygon or None, floor under the uncovered part or None)
PIECES = {
    "a": ((12, 12, 17, 47), None, None),
    "b": ((18, 12, 35, 24), None, None),
    "c": ((18, 25, 21, 35), "left", 80),
    "d": ((22, 25, 23, 29), None, None),
    "e": ((22, 30, 22, 34), "left", 80),
    "f": ((24, 25, 24, 26), None, None),
    "g": ((25, 25, 25, 25), None, None),
    "h": ((26, 25, 35, 26), "round", None),
    "i": ((18, 36, 18, 47), None, None),   # rows 36..47 (was 36..45): the wall x = 19 behind the bulge goes on to the front edge y = 48
    "j": ((19, 36, 19, 36), "left", 80),
}
BULGE = (19, 42, 20, 47)   # piece k (x 19..21; the column x 18 is piece i: the wall x = 19 behind the bulge stays one plane)
CREASE = (42.29, 80.0, 49.3)   # inclined back: y = 42.29 + (z - 80) / 49.3 (cells, units)

def convex(planes, eps=1e-6):
    """closed convex solid from half spaces n . p <= d (game units) -> V, F (triangles, counter-clockwise around the outward normal)"""
    import itertools
    def solve(a, b, c):
        (n1, d1), (n2, d2), (n3, d3) = a, b, c
        M = [n1, n2, n3]
        det = (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1]) - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0]) + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
        if abs(det) < 1e-9: return None
        def rep(i, col):
            m = [list(r) for r in M]
            for k in range(3): m[k][i] = col[k]
            return m
        D = (d1, d2, d3); out = []
        for i in range(3):
            m = rep(i, D)
            out.append((m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0]) + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])) / det)
        return tuple(out)
    V = []
    for a, b, c in itertools.combinations(planes, 3):
        p = solve(a, b, c)
        if p is None or any(sum(n[i] * p[i] for i in range(3)) > d + 1e-4 for n, d in planes): continue
        if not any(sum((p[i] - q[i]) ** 2 for i in range(3)) < 1e-6 for q in V): V.append(p)
    F = []
    for n, d in planes:
        on = [i for i, p in enumerate(V) if abs(sum(n[k] * p[k] for k in range(3)) - d) < 1e-4]
        if len(on) < 3: continue
        L = sum(t * t for t in n) ** .5; nn = [t / L for t in n]
        a = [1, 0, 0] if abs(nn[0]) < 0.9 else [0, 1, 0]
        e1 = [a[1] * nn[2] - a[2] * nn[1], a[2] * nn[0] - a[0] * nn[2], a[0] * nn[1] - a[1] * nn[0]]; L1 = sum(t * t for t in e1) ** .5; e1 = [t / L1 for t in e1]
        e2 = [nn[1] * e1[2] - nn[2] * e1[1], nn[2] * e1[0] - nn[0] * e1[2], nn[0] * e1[1] - nn[1] * e1[0]]
        cx = [sum(V[i][k] for i in on) / len(on) for k in range(3)]
        import math
        on.sort(key=lambda i: math.atan2(sum((V[i][k] - cx[k]) * e2[k] for k in range(3)), sum((V[i][k] - cx[k]) * e1[k] for k in range(3))))
        for t in range(1, len(on) - 1): F.append((on[0], on[t], on[t + 1]))   # e1 x e2 = n: counter-clockwise seen from outside
    return V, F

def bulge():
    x0, y0, x1, y1 = BULGE; yb, zb0, k = CREASE
    A = 622.667   # outline V = A - U / 2 over U 704..848 (rock_outlines.json envelope, max deviation 1.8 px): edge-on top z <= x - (A - 592)
    planes = [((1, 0, 0), 16.0 * (x1 + 1)), ((-1, 0, 0), -16.0 * x0), ((0, 1, 0), 16.0 * (y1 + 1)), ((0, -1, 0), -16.0 * y0), ((0, 0, -1), 0.0),
              ((0, -1, 16.0 / k), -16.0 * yb + 16.0 * zb0 / k),     # inclined back (the crease)
              ((-1, 0, 1), -(A - 592.0))]                            # edge-on outline
    return convex(planes)

def build(write=True):
    R = PR.rock(470); ops = []
    for name, (r, kind, fl) in PIECES.items():
        poly = left_cut(r) if kind == "left" else round_corner(r, (35.3, 26.3), 0.7) if kind == "round" else None
        V, F = R.piece(r, step=4, poly=poly)
        if not F: print("rock_470 %s: EMPTY" % name); continue
        zs = [v[2] for v in V]
        print("rock_470 %s: %d triangles, z %.0f..%.0f, inward %d" % (name, len(F), min(zs), max(zs), R.orient_bad(V, F, r, poly)))
        if write: RW.write_obj(os.path.join(OUT, "rock_470_%s.obj" % name), V, F, "room 470 rock piece %s (cells %d..%d x %d..%d)%s, light proxy (remake/recipes/proxy_rock_470.py), game coordinates"
                               % (name, r[0], r[2], r[1], r[3], {"left": ", front cut to the left wall S curve", "round": ", right end rounded (r 0.7 about 35.3, 26.3)"}.get(kind, "")))
        op = {"op": "mesh", "cells": list(r), "file": "proxies/rock_470_%s.obj" % name, "surface": True}
        if fl is not None: op["floor"] = fl
        op["why"] = ("room 470 ROCK WALL piece %s (2026-11-27 barrier wall pass; 2026-11-29 rebuilt in remake/recipes/proxy_rock_470.py: left wall S curve, rounded "
                     "right end, bulge at the left stairs, user rec_20261128_2013 hard glow edges): rock drawn over VOID / BARRIER cells, top = drawn outline seen edge-on" % name)
        ops.append(op)
    V, F = bulge()
    zs = [v[2] for v in V]; print("rock_470 k (bulge): %d vertices, %d triangles, z %.0f..%.0f" % (len(V), len(F), min(zs), max(zs)))
    if write: RW.write_obj(os.path.join(OUT, "rock_470_k.obj"), V, F, "room 470 rock piece k: the BULGE left of the left stairs (cells 19..20 x 42..47): front x = 21, inclined back y = 42.29 + (z - 80) / 49.3, edge-on outline z = x - 30.67 (remake/recipes/proxy_rock_470.py), game coordinates")
    ops.append({"op": "mesh", "cells": list(BULGE), "file": "proxies/rock_470_k.obj", "surface": True,
                "why": "room 470 ROCK BULGE left of the left stairs (2026-11-29, user rec_20261128_2013: a glow rectangle with a hard left edge above the stairs): the drawn face "
                       "is the plane x = 21 down to the steps' left edges (the light had x = 19 behind a void trench); its back = the drawn crease (inclined, 49 units per row); "
                       "the game's blocks (19, 42) 160 / (20, 42) 112 are this rock; remake/recipes/proxy_rock_470.py"})
    return ops

if __name__ == "__main__":
    ops = build("--dry" not in sys.argv)
    if "--ops" in sys.argv: print(json.dumps(ops, indent=1))
