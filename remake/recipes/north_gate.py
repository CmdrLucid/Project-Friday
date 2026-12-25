"""THE NORTH GATE OF MERCATOR (room 637, way to Mir's tower).   python3 remake/tools/build_asset.py north_gate
The gate itself and the low walls beside it are the pieces of the outer wall of 454 (recipes/gate_wall.py: Guard_Gate, Guard_Wall_A / _B, same tiles in the drawing).
New here: the two thick round towers WITHOUT canopy that flank the gate, measured on the picture of 637 (tools of the session: raster over the drawing):
  North_Tower_S  south of the gate, stands with its foot in the moat:  r 27, 228 high from its foot (foot z 16, top drawn at about 243, cut off by the picture)
  North_Tower_N  north of the gate, the corner where the tall city wall begins:  r 32, 200 high from its foot (foot = plaza z 32)
Plain courses of the round bricks of 454, no windows in the drawing; the crown of blocks and the stone top are ours (cut off in the drawing).
Axis: foot z 0, middle x 0 y 0, round, so it can stand at any yaw."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import numpy as np
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import gameprop as G
from gameprop import Paint, material
from homeprops import Piece, tau
from joinery import own
from citystone import brickmap
from stonemaps import field_stones
from mathutils import Vector as V3, Matrix
G.start(); G.SMALL = True; ONLY = os.environ.get("ONLY", ""); objs = []
def dressed(P):                     # the dressed blocks of 454 (recipes/gate_wall.py), same material name
    def make():
        p = Paint(32, 32, (176, 174, 158), 16, .11, 102); p.c *= (1 + .10 * p.noise(1.3))[..., None]; m = np.clip(p.noise(5) * .9 - .1, 0, 1)[..., None] * .5; p.c = p.c * (1 - m) + np.array((124, 122, 96), float) * m; return material("guard_block", p.c, .9)
    return own(P, "guard_block", make)

def round_tower(name, R, T, seed):
    P = Piece(name, seed); g = np.random.default_rng(seed)
    s = own(P, "guard_round", lambda: brickmap("guard_round", (168, 166, 150), ((138, 136, 114), (190, 188, 176), (152, 146, 124)), 104, 512, 32, 8.0, 4.0, (56, 54, 38))); d = dressed(P)
    n = max(24, int(tau * R / 6)); O = [V3((R * math.sin(tau * i / n), -R * math.cos(tau * i / n), 0)) for i in range(n + 1)]
    l = [0.0]
    for a, b in zip(O, O[1:]): l.append(l[-1] + (b - a).length)
    k = round(l[-1] / 8) * 8 / l[-1]; Z = [0.0] + [z for z in range(40, int(T - 9), 40)] + [T - 9]
    P.grid([[p + V3((0, 0, z)) for p in O] for z in Z], [[(q * k / 32, z / 32) for q in l] for z in Z], s)
    m = max(14, int(tau * R / 12))          # crown: blocks round the edge, one gap of 2 between them (ours)
    for i in range(m):
        a = tau * (i + .5) / m; w = R * math.sin(math.pi / m) - .8; M = Matrix.Rotation(a, 4, "Z")
        P.box(-w, w, -R - 1.7, -R + 3.6, T - 10, T + g.uniform(-.3, .5), .8, d, "x", 32, off=(g.uniform(0, 1), g.uniform(0, 1)), M=M)
    top = [V3(((R - 3) * math.sin(tau * i / n), -(R - 3) * math.cos(tau * i / n), T - 6)) for i in range(n)]
    P.face(top, [(p.x / 32, p.y / 32) for p in top], own(P, "city_top", lambda: field_stones("city_top", (168, 168, 164), (74, 72, 54), 6.4, 94, n=512, flat=0.95, spread=.26)))
    return P

L = {"North_Tower_S": lambda: round_tower("North_Tower_S", 27.0, 228.0, 31), "North_Tower_N": lambda: round_tower("North_Tower_N", 32.0, 200.0, 32)}

# ---- 636 (and 638): the round towers in the city wall carry the red banner with the M (drawing of 636); no door (user 2026-12-25) ----
from crags import rock_mat
from groundkit import grass
def banner(P, c, w, h, M=None):
    """red cloth with the golden M of Mercator (user 2026-12-23: 'das ist ein M fuer Mercator'; first misread as a snake), a blue and white jewel in its middle, orange teeth at the sides, golden fringe below"""
    def make():
        p = Paint(16, 24, (186, 24, 18), 16, .06, 103)
        gold_ = (238, 190, 66); lo = (150, 96, 22)
        for k in range(12): y = 2.6 + k * 1.75; [p.fill(p.poly([(e, y - .75), (e, y + .75), (e + sg * 1.15, y)]), (240, 120, 30), .05) for e, sg in ((0, 1), (16, -1))]
        for y, c_ in ((22.6, (240, 120, 30)), (21.6, gold_)): p.fill(p.rect(.6, y - .35, 15.4, y + .35, .2), c_, .06)
        M_ = [(2.3, 4.6), (6.2, 4.6), (6.2, 6.2), (5.3, 6.6), (5.3, 14.2), (7.6, 8.4), (8.4, 8.4), (10.7, 14.2), (10.7, 6.6), (9.8, 6.2), (9.8, 4.6), (13.7, 4.6), (13.7, 6.2), (12.9, 6.6), (12.9, 17.4), (13.7, 17.8), (13.7, 19.4), (10.3, 19.4), (8.0, 14.0), (5.7, 19.4), (2.3, 19.4), (2.3, 17.8), (3.1, 17.4), (3.1, 6.6), (2.3, 6.2)]
        p.fill(p.poly(M_) - .30, lo, .08); p.fill(p.poly(M_), gold_, .06)
        p.fill(p.poly([(8, 11.2), (9.1, 15.4), (8, 18.0), (6.9, 15.4)]) - .35, (60, 10, 8), .06); p.fill(p.poly([(8, 11.2), (9.1, 15.4), (8, 18.0), (6.9, 15.4)]), (236, 240, 244), .05); p.fill(p.disc(8, 16.3, .85), (30, 96, 170), .06); return material("guard_banner", p.c, .9, double=True)
    s = own(P, "guard_banner", make); n = 8; rows = []
    for j in range(n + 1): t = j / n; rows.append([V3((c[0] + w * (i / n - .5), c[1] - .9 - .7 * math.sin(i / n * 7 + t * 2) * (1 - t), c[2] + h * (t - 1) )) for i in range(n + 1)])
    if M is not None: rows = [[M @ p for p in r] for r in rows]
    P.grid(rows, [[(i / n, j / n) for i in range(n + 1)] for j in range(n + 1)], s); fr = own(P, "guard_fringe", lambda: material("guard_fringe", Paint(8, 8, (222, 168, 62), 16, .12, 106).c, .9, double=True)); q = 9
    for i in range(q): t = (i + .5) / q * n; k = int(t); o = rows[0][k].lerp(rows[0][k + 1], t - k); u = (rows[0][-1] - rows[0][0]) / q * .34; dn = (rows[0][k] - rows[1][k]).normalized() * h * .11; P.face([o - u, o + u, o + u * .7 + dn, o - u * .7 + dn], [(0, .9), (.2, .9), (.2, .1), (0, .1)], fr)
    a, b = rows[-1][0], rows[-1][-1]; e = (b - a).normalized(); P.tube([a - e * 1.4, b + e * 1.4], .75, P.m("orange"), 8)
def wall_tower():
    P = round_tower("Wall_Tower", 16.0, 224.0, 33)
    banner(P, (0, -16.6, 112), 11, 18); return P

def rock_bridge():
    """636: the rock bridge of the 'arch' over the river: two stepped slabs of ochre rock with turf on top (cells 9..10 of rows 27 / 28, tops 80 / 64), the river runs under them.
    Origin = game point (144, 432) = corner of cell (9, 27); Blender y = north = -game y."""
    P = Piece("Rock_Bridge", 34); g = np.random.default_rng(34); r = rock_mat(P); t = grass(P)
    for y0, y1, top in ((0, 16, 80.0), (16, 32, 64.0)):
        for k, (x0, x1) in enumerate(((-6, 12), (10, 26), (24, 38))):       # three rough stones side by side, each a little different
            dz = g.uniform(-1.2, .8); P.box(x0, x1, -y1 - g.uniform(0, 1.2), -y0 + g.uniform(0, 1.2), top - 17 + g.uniform(-2, 1), top - 1.6 + dz, 2.2, r, "x", 32, off=(g.uniform(0, 1), g.uniform(0, 1)))
            P.box(x0 + .6, x1 - .6, -y1 + .5, -y0 - .5, top - 2.2 + dz, top + .3, .9, t, "z", 32, off=(g.uniform(0, 1), g.uniform(0, 1)))
    return P

L["Wall_Tower"] = wall_tower; L["Rock_Bridge"] = rock_bridge
for n, f in L.items():
    if ONLY and n not in ONLY.split(","): continue
    P = f(); o = P.build(40); G.export(o, P.name); objs.append(o)
G.group_sheet(objs, "nordtor", 360, (1400, 1000), ((0, 30),), samples=16, gap=14)
