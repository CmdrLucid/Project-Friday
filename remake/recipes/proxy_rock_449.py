#!/usr/bin/env python3
"""LIGHT SHAPE: the rock wall of room 449 (ROUTE_GUMI_RYUMA_BOULDER), 2026-12-05 (user: 'harte Schwertlichter' in 445 / 449).

The game has no shape for the wall: the light saw the void painter's cells behind row 20 and a STAIRCASE of blocked cells in front (rows 20..23,
128 / 112 / 96 / 80 / 64): the sword glow lit their vertical faces as bright rectangles with hard vertical edges where the drawing is one rock mass.
Projection (cell units): U = 16 (x - y) + 1184, V = 8 (x + y) - z; outline = rock_outlines.json '449' (topmost drawn pixel per column), measured on the
room picture with a cell grid (~/Project-Friday-Test/lktest/r445, local):
  * the drawn top edge right of the peak (U 1177..1759) is the line V = U / 2 - 399.5 = the map's back edge y 192 at z 0: seen edge-on the wall top is
    z = s / 2 - Vsil(U), i.e. ~127 at the wall front y 320 = the game's own 128 of row 20 (the designers' height agrees with the drawing).
  * LEFT end: the rock's left silhouette runs from the peak (U 1177, V 189) down to the walkway end (U ~1105) = x 19 (cells x <= 18 are drawn black).
  * piece a = cells 19..56 x 12..19 (all void / barrier), edge-on top, front face y 320 behind the two pine ledges (48);
    pieces b / c / d = SMOOTH ROCK MASSES (heap_solid): the light's cell heights (the game's + this room's phantomfix ground ops) sampled every 4 units and
    blurred (gauss 9), beyond the rectangle the wall (128) behind / the real neighbours beside, so the tops are rounded rock instead of 16-unit steps / prisms:
    b = cells 19..21 x 20..23 (the rock left of the left pines; front face to the walkway);
    c = the BULGE in the middle (rows 20..23, x 30..40: the game's 128 / 112 / 96 / 80 staircase, its walkable cells along the diagonal right side are 16 =
    the blur gives the drawn diagonal foot; falls to 16 at the right edge; front face down to 0 at y 384 = the dark gorge in front of it, void rows 24..25);
  * piece d = the BOULDER HEAP on the walkway (cells 30..38 x 26..30, the game's 64 / 48 / 32 / 16 blocks = lit boxes): smooth rounded top from the light's
    cell heights (blurred), falling to the walkway at its left / right / back edges.
  * not changed: the two pine ledges (48), the walkways.
Run: python3 remake/recipes/proxy_rock_449.py [--ops]   -> landstalker/data/proxies/rock_449_<piece>.obj (our own geometry); --ops prints the light ops."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "..", "landstalker", "data", "proxies")
sys.path.insert(0, os.path.join(HERE, "..", "lib")); sys.path.insert(0, HERE)
import rockwall as RW
sys.path.insert(0, os.path.join(HERE, "..", "..", "landstalker", "tools"))
ROM = os.environ.get("LANDSTALKER_ROM", "/home/deck/Documents/NonSteamGames/landstalker/landstalker.md")   # the user's own ROM (read for the height map only)
import proxy_rock_rooms as PR
PR.SPECS[449] = dict(pieces=[], u=(1100, 1759))   # the outline's screen column range of the wall (left of U 1100: walkway / cliff below it)

HEAP = (30, 26, 38, 30)   # cells (inclusive)

def heap_heights():
    """the light's heights around the heap (cell units -> game units): the game's height map with this room's phantomfix ground ops (light_proxies.json)"""
    import proxysurvey as PS
    rom = open(ROM, "rb").read(); hm = PS.heights(rom, 449)
    h = {c: 16.0 * v[0] for c, v in hm.items()}
    lp = json.load(open(os.path.join(HERE, "..", "..", "landstalker", "data", "light_proxies.json")))["rooms"]["449"]
    for o in lp:
        if o["op"] == "ground":
            x0, y0, x1, y1, z = o["cells"]
            for cy in range(y0, y1 + 1):
                for cx in range(x0, x1 + 1): h[cx, cy] = float(z)
    return h

def heap_solid(rect=None, outside=None, falloff=(1, 1, 1, 0), step=4.0, sigma=9.0):
    """the BOULDER HEAP on the walkway (blocked cells 30..38 x 26..30, the game's 64 / 48 / 32 / 16 blocks, drawn as a pile of big rounded boulders):
    a closed solid whose top is the light's cell heights sampled at 4 units and blurred (gauss sigma 9 units) = rounded boulders without block faces; it
    falls to the walkway 16 over 10 units at the left / right / back edges (no vertical lit side), the front (y 496, the map's front cliff) stays a face"""
    """rect = cells (default HEAP); outside(c, h) = the height used beyond the rect for the blur (default the walkway 16); falloff = (left, right, back,
    front) edges that fall to 16 over 10 units (others keep a side face)"""
    rect = rect or HEAP; h = heap_heights(); x0, y0, x1, y1 = 16 * rect[0], 16 * rect[1], 16 * rect[2] + 16, 16 * rect[3] + 16
    nx, ny = int((x1 - x0) / step), int((y1 - y0) / step)
    def raw(x, y):
        c = (int(x // 16), int(y // 16))
        if rect[0] <= c[0] <= rect[2] and rect[1] <= c[1] <= rect[3]: return h.get(c, 16.0)
        return outside(c, h) if outside else 16.0
    pad = int(3 * sigma / step) + 1
    G = lambda i, j: raw(x0 + i * step, y0 + j * step)   # grid points (the vertices)
    import math
    k = [math.exp(-0.5 * (t * step / sigma) ** 2) for t in range(-pad, pad + 1)]; ks = sum(k); k = [v / ks for v in k]
    T = {(i, j): sum(k[t + pad] * G(i + t, j) for t in range(-pad, pad + 1)) for i in range(nx + 1) for j in range(-pad, ny + pad + 1)}
    Z = {}
    for i in range(nx + 1):
        for j in range(ny + 1):
            z = sum(k[t + pad] * T[i, j + t] for t in range(-pad, pad + 1))
            x, y = x0 + i * step, y0 + j * step
            d = min([e for e, f in zip((x - x0, x1 - x, y - y0, y1 - y), falloff) if f] or [99.0])
            w = min(max(d / 10.0, 0.0), 1.0); w = w * w * (3 - 2 * w)
            Z[i, j] = 16.0 + max(z - 16.0, 0.0) * w
    V, F, top, bot = [], [], {}, {}
    for j in range(ny + 1):
        for i in range(nx + 1):
            top[i, j] = len(V); V.append((x0 + i * step, y0 + j * step, Z[i, j]))
            bot[i, j] = len(V); V.append((x0 + i * step, y0 + j * step, 0.0))
    for j in range(ny):
        for i in range(nx):
            a, b, c, d = (i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)
            F += [(top[a], top[c], top[b]), (top[a], top[d], top[c]), (bot[a], bot[b], bot[c]), (bot[a], bot[c], bot[d])]
    ring = [(i, 0) for i in range(nx)] + [(nx, j) for j in range(ny)] + [(i, ny) for i in range(nx, 0, -1)] + [(0, j) for j in range(ny, 0, -1)]
    for q in range(len(ring)):
        p, r = ring[q], ring[(q + 1) % len(ring)]
        F += [(bot[p], top[r], bot[r]), (bot[p], top[p], top[r])]
    vol = sum(V[a][0] * (V[b][1] * V[c][2] - V[b][2] * V[c][1]) - V[a][1] * (V[b][0] * V[c][2] - V[b][2] * V[c][0]) + V[a][2] * (V[b][0] * V[c][1] - V[b][1] * V[c][0]) for a, b, c in F)
    if vol < 0: F = [(a, c, b) for a, b, c in F]
    return V, F

PIECES = [("a", (19, 12, 56, 19), None)]

def build():
    R = PR.rock(449); out = []
    for k, r, cap in PIECES:
        V, F = R.piece(r, step=4, zcap=cap)
        RW.write_obj(os.path.join(OUT, "rock_449_%s.obj" % k), V, F, "room 449 rock piece %s (cells %d..%d x %d..%d), edge-on top, light proxy (remake/recipes/proxy_rock_449.py), game coordinates" % (k, r[0], r[2], r[1], r[3]))
        zs = [v[2] for v in V]; print("rock_449_%s: %d triangles, z %.0f..%.0f, inward %d" % (k, len(F), min(zs), max(zs), R.orient_bad(V, F, r)))
        out.append((k, r, None))
    V, F = heap_solid((19, 20, 21, 23), lambda c, h: 128.0 if c[1] < 20 or c[0] < 19 else h.get(c, 16.0), falloff=(0, 0, 0, 0))
    RW.write_obj(os.path.join(OUT, "rock_449_b.obj"), V, F, "room 449 rock b (cells 19..21 x 20..23), smooth top from the light's cell heights, light proxy (remake/recipes/proxy_rock_449.py), game coordinates")
    zs = [v[2] for v in V]; print("rock_449_b: %d triangles, z %.0f..%.0f" % (len(F), min(zs), max(zs)))
    out.append(("b", (19, 20, 21, 23), 16))
    V, F = heap_solid()
    RW.write_obj(os.path.join(OUT, "rock_449_d.obj"), V, F, "room 449 boulder heap d (cells 30..38 x 26..30), smooth heightfield top, light proxy (remake/recipes/proxy_rock_449.py), game coordinates")
    zs = [v[2] for v in V]; print("rock_449_d: %d triangles, z %.0f..%.0f" % (len(F), min(zs), max(zs)))
    out.append(("d", (30, 26, 38, 30), 16))
    V, F = heap_solid((30, 20, 40, 23), lambda c, h: 128.0 if c[1] < 20 else (16.0 if c[1] > 23 else h.get(c, 16.0)), falloff=(0, 1, 0, 0))
    RW.write_obj(os.path.join(OUT, "rock_449_c.obj"), V, F, "room 449 rock bulge c (cells 30..40 x 20..23), smooth top from the light's cell heights, light proxy (remake/recipes/proxy_rock_449.py), game coordinates")
    zs = [v[2] for v in V]; print("rock_449_c: %d triangles, z %.0f..%.0f" % (len(F), min(zs), max(zs)))
    out.append(("c", (30, 20, 40, 23), 16))
    return out

def ops(built):
    why = ("room 449 ROCK WALL piece %s (2026-12-05, user: 'harte Schwertlichter'): the game's staircase of blocked cells / void cells behind it lit as bright "
           "rectangles with hard vertical edges; one rock mass as drawn, remake/recipes/proxy_rock_449.py")
    res = []
    for k, r, floor in built:
        o = {"op": "mesh", "cells": list(r), "file": "proxies/rock_449_%s.obj" % k, "surface": True}
        if floor is not None: o["floor"] = floor
        o["why"] = why % k; res.append(o)
    return res

if __name__ == "__main__":
    b = build()
    if "--ops" in sys.argv: print(json.dumps(ops(b)))
