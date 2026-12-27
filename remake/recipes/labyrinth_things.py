"""THINGS OF KING NOLE'S LABYRINTH (355 .. 423), folder labyrinth_things/.   python3 remake/tools/build_asset.py labyrinth_things
Pad_Labyrinth / Pad_Palace / Pad_Hall / Pad_Nole  the warp plates of the labyrinth, of the palace, of the halls 170 173, of 114 and 421.  Arch_Labyrinth  the way out as a free standing arch of lumps of the blue rock (godot/marks.gd): opening 32 wide, 47 high, origin = middle of the threshold, both faces alike (as recipes/door_arches.py)."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import numpy as np
import gameprop as G
from homeprops import Piece
from mathutils import Matrix, Vector as V3
G.start(); G.SMALL = True
import labyrinthkit as L
import cavekit as C
def arch(name="Arch_Labyrinth"):      # lumps of the blue rock, as recipes/door_arches.py cave()
    P = Piece(name, 11); g = np.random.default_rng(11); W, FOOT = 19.0, 29.0; k = 6; A = [(math.pi * (i + .5) / k) for i in range(k)]; Q = [(-W - .6, 4.6, 6.4), (-W, 13.8, 5.8), (-W + .2, 22.6, 5.6)] + [(-W * math.cos(a), FOOT + W * math.sin(a), 5.6) for a in A] + [(W - .2, 22.6, 5.7), (W, 13.8, 5.9), (W + .6, 4.6, 6.3)]
    for i, (x, z, r) in enumerate(Q):
        q = r * g.uniform(.94, 1.12); s = L.edge(P, i) if i in (1, 5, 9) else L.rock(P); P.blob(V3((x, g.uniform(-.7, .7), z)), 1.0, s, (q, q * .92, q * g.uniform(.95, 1.15)), 13, 8, .20)
    for sx in (-1, 1): [P.blob(V3((sx * (W + g.uniform(1, 8)), g.uniform(-7, 7), 1.0)), 1.0, L.rock(P), (r, r, r * .8), 10, 6, .24) for r in (3.6, 2.8, 2.1)]
    return P
o = arch().build(44); G.export(o, "Arch_Labyrinth"); L.hot = 2; k_ = arch("Arch_Kazalt").build(44); G.export(k_, "Arch_Kazalt"); L.hot = 1; h_ = arch("Arch_Labyrinth_Hot").build(44); G.export(h_, "Arch_Labyrinth_Hot"); L.hot = 0
# the warp plates after their drawings (user 2026-12-27: 'was soll das sein? sieht komisch aus', the wide grey ones of Mir Tower lay half over each other): ONE CELL of 16 each; 404 410 422 have four of them as a square
from joinery import plain
def glow(P, n, col, k): return plain(P, n, col, .35, 0, .03, 760, (col, k))
def bar(P, s, x0, x1, y0, y1, z0, z1, e=.12): P.box(x0, x1, y0, y1, z0, z1, e, s, "x", 16)
def rim(P, s, r, w, z0, z1):      # a square frame, r = half its outer side
    for q in (-1, 1): bar(P, s, -r, r, min(q * r, q * (r - w)), max(q * r, q * (r - w)), z0, z1); bar(P, s, min(q * r, q * (r - w)), max(q * r, q * (r - w)), -r + w, r - w, z0, z1)
def warp(name, base, edge, inner):
    P = Piece(name, 3); bar(P, plain(P, name + "_slab", base, .45, .1, .08, 761), -7.9, 7.9, -7.9, 7.9, -1.5, .75, .35); rim(P, edge(P), 7.7, .9, .5, 1.05); inner(P); G.export(P.build(44), name)
def woven(yellow, dot):      # 358 359 411 422: a woven frame of light, dots within
    def f(P):
        a, b = glow(P, "warp_%s" % yellow[0], yellow[1], yellow[2]), glow(P, "warp_%s" % dot[0], dot[1], dot[2])
        for k in range(-2, 3):
            for q in (-1, 1): bar(P, a, 2.35 * k - .5, 2.35 * k + .5, q * 5.6 - .5, q * 5.6 + .5, .6, 1.0); (bar(P, a, q * 5.6 - .5, q * 5.6 + .5, 2.35 * k - .5, 2.35 * k + .5, .6, 1.0) if abs(k) < 2 else None)
        for x in (-1, 0, 1):
            for y in (-1, 0, 1): r = 1.15 if x == y == 0 else .62; P.blob((x * 2.6, y * 2.6, .8), r, b, (1, 1, .45), 12, 6)
    return f
def cross(P):      # 117 131: a cross of five red stones
    r = glow(P, "warp_red", (214, 26, 14), .9); [bar(P, r, x * 3.5 - 1.45, x * 3.5 + 1.45, y * 3.5 - 1.45, y * 3.5 + 1.45, .5, 1.15, .4) for x, y in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]; P.blob((0, 0, 1.1), .8, glow(P, "warp_heart", (255, 190, 170), 1.2), (1, 1, .5), 10, 6)
def heart(P):      # 170 173: a dark hollow with a red stone
    bar(P, plain(P, "warp_hollow", (34, 30, 44), .7, 0, .05, 762), -5.6, 5.6, -5.6, 5.6, .5, .85, .1); rim(P, plain(P, "warp_lilac", (128, 126, 168), .4, .2, .05, 763), 6.4, 1.1, .6, 1.0); P.blob((0, 0, .9), 2.5, glow(P, "warp_red", (214, 26, 14), .9), (1, 1, .5), 16, 9)
yellow = ("yellow", (252, 206, 10), .75); white = lambda P: plain(P, "warp_white", (222, 224, 236), .35, .2, .04, 764)
warp("Pad_Labyrinth", (14, 58, 74), lambda P: glow(P, "warp_yellow", yellow[1], yellow[2]), woven(yellow, ("ice", (170, 226, 255), 1.3)))
warp("Pad_Palace", (112, 110, 150), white, cross); warp("Pad_Hall", (74, 72, 98), white, heart); warp("Pad_Nole", (16, 54, 110), white, woven(("blue", (70, 140, 240), 1.0), ("sun", (250, 232, 60), 1.5)))
L.hot = 1; L.rock(Piece("x", 1)); L.hot = 2; L.rock(Piece("y", 1)); L.hot = 0      # the hot rock too: its picture is laid on the cave round 399 .. 404 (tools/cavern.py crag); G.group_sheet([o], "tore", 230, (900, 760), ((-24, 20),), 24, 8, (.12, .12, .13))
