"""THE TWO STONE STOREHOUSES of the docks of Mercator (room 641).   python3 remake/tools/build_asset.py dock_buildings   (ONLY=Name)
Sizes = height map (light recipe stone_buildings_641): tower 48 x 96 (A) / 48 x 48 (B), 80 above the ground; the lower wing 32 high runs round it to the south and as a gallery 16 wide along its east side, both tops are walked on;
a block 16 high at the gallery's end is the step up.  A has the door (15 x 40) on the gallery: it leads down into the store (703 / 660).
Drawn: pale blocks along the tops, field stones on the roofs, blue green wet bricks in sunk fields at the foot.  Origin = north west corner of the tower on the ground, x east, y = minus south."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G, homeprops as HP
from homeprops import Piece, tau
from joinery import iron, own
from gameprop import Paint, material
from citystone import brick, block, topstone, shade, wet
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; V3 = Vector; ONLY = os.environ.get("ONLY", ""); objs = []; N = {"N": (0, 1), "S": (0, -1), "E": (1, 0), "W": (-1, 0)}
def place(side, at, t, d, z):                  # t along the wall (game x or y), d = how far it stands out
    return V3((t, -at - d, z)) if side == "S" else V3((t, -at + d, z)) if side == "N" else V3((at + d, -t, z)) if side == "E" else V3((at - d, -t, z))
def face(P, side, at, a, b, z0, z1, s, d=0.0):
    if b - a < .01 or z1 - z0 < .01: return
    F = [place(side, at, a, d, z0), place(side, at, b, d, z0), place(side, at, b, d, z1), place(side, at, a, d, z1)]; n = (F[1] - F[0]).cross(F[2] - F[0]); uv = [(a / 64, z0 / 64), (b / 64, z0 / 64), (b / 64, z1 / 64), (a / 64, z1 / 64)]
    if n.x * N[side][0] + n.y * N[side][1] < 0: F, uv = F[::-1], uv[::-1]
    P.face(F, uv, s)
def wall(P, side, at, a, b, z0, z1, holes=()):
    """a wall with sunk fields: (from, to, z0, z1, depth, material)"""
    br = brick(P); X = [a] + sorted(q for h in holes for q in h[:2]) + [b]
    for u, v in zip(X, X[1:]):
        h = next((h for h in holes if abs(h[0] - u) < .01 and abs(h[1] - v) < .01), None)
        if not h: face(P, side, at, u, v, z0, z1, br); continue
        face(P, side, at, u, v, z0, h[2], br); face(P, side, at, u, v, h[3], z1, br); face(P, side, at, u, v, h[2], h[3], h[5], -h[4]); b_ = h[5]
        for q, r in (((u, h[2]), (u, h[3])), ((u, h[3]), (v, h[3])), ((v, h[3]), (v, h[2])), ((v, h[2]), (u, h[2]))):      # its edges
            F = [place(side, at, q[0], 0, q[1]), place(side, at, r[0], 0, r[1]), place(side, at, r[0], -h[4], r[1]), place(side, at, q[0], -h[4], q[1])]; mid = place(side, at, (u + v) / 2, -h[4] / 2, (h[2] + h[3]) / 2); n = (F[1] - F[0]).cross(F[2] - F[0])
            if n.dot(mid - (F[0] + F[2]) / 2) < 0: F = F[::-1]
            P.face(F, [(.1, .1), (.1, .5), (.13, .5), (.13, .1)], b_)
def rim(P, side, at, a, b, top, w, h, deep, out, seed):
    """dressed blocks along an edge of a roof"""
    g = np.random.default_rng(seed); n = max(1, round((b - a) / w)); q = (b - a) / n; s = block(P)
    for k in range(n):
        t0, t1 = a + q * k + .22, a + q * (k + 1) - .22; o = out + g.uniform(-.2, .2); c = [place(side, at, t0, o, 0), place(side, at, t1, -deep, 0)]
        P.box(min(c[0].x, c[1].x), max(c[0].x, c[1].x), min(c[0].y, c[1].y), max(c[0].y, c[1].y), top - h, top + g.uniform(.05, .45), .8, s, "x" if side in "NS" else "y", 32, off=(g.uniform(0, 1), g.uniform(0, 1)))
def roof(P, x0, y0, x1, y1, z): P.face([V3((x0, -y1, z)), V3((x1, -y1, z)), V3((x1, -y0, z)), V3((x0, -y0, z))], [(x0 / 32, -y1 / 32), (x1 / 32, -y1 / 32), (x1 / 32, -y0 / 32), (x0 / 32, -y0 / 32)], topstone(P))
def door(P, at, m, z):
    """two leaves of yellow brown planks in a frame of blocks, on an east wall"""
    w, h = 7.5, 40.0; d = 3.2; og = P.m("tan"); s = block(P)
    for k in range(6):
        a = m - w + 2 * w * k / 6; c = [place("E", at, a + .08, -d, 0), place("E", at, a + 2 * w / 6 - .08, -d + 1.2, 0)]; P.board(min(c[0].x, c[1].x), max(c[0].x, c[1].x), min(c[0].y, c[1].y), max(c[0].y, c[1].y), z + .1, z + h - .1, "tan", "z", .3)
    for q in (6, 20, 34): P.box(at - d + 1.1, at - d + 1.9, -m - w + .3, -m + w - .3, z + q - 1.1, z + q + 1.1, .25, P.m("dark"), "y")
    for t in (-1.4, 1.4): P.tube([V3((at - d + 2.1 + .9 * math.sin(a), -m - t + 1.0 * math.cos(a), z + 18 + 1.6 * math.cos(a * 1.0))) for a in np.linspace(0, math.pi, 7)], .3, iron(P), 6)
    P.box(at - 3, at + 1.2, -m - w - 3.2, -m + w + 3.2, z + h, z + h + 4.6, .8, s, "y", 32, off=(.2, .4)); P.box(at - 3, at + 2.4, -m - w - 1, -m + w + 1, z - .1, z + 1.0, .4, s, "y", 32, off=(.7, .4))
    for sg in (-1, 1):
        for k in range(4): c = -m + sg * (w + 1.5); P.box(at - 3, at + .9 + .25 * (k % 2), c - 1.5, c + 1.5, z + 10 * k + .15, z + 10 * k + 9.85, .5, s, "z", 32, off=(k * .23, .1 + .3 * sg))
def store(name, T, W, S, seed, has_door):
    P = Piece(name, seed); H, L, w = 80.0, 32.0, wet(P); f = lambda a, b: (a, b, 1.5, 25.0, 1.3, w); hl = [(17.0, 32.0, 32.0, 72.0, 3.2, shade(P))] if has_door else []
    wall(P, "N", 0, 0, 48, 0, H); wall(P, "W", 0, 0, T, 0, H); wall(P, "S", T, 0, 48, L, H); wall(P, "E", 48, 0, T, L, H, hl)
    wall(P, "W", 0, T, W, 0, L, [f(T + 7, W - 7)]); wall(P, "S", W, 0, 48, 0, L, [f(7, 41)]); wall(P, "E", 48, S, W, 0, L, [f(S + 21, W - 6)] if W - S > 34 else [])
    wall(P, "N", 0, 48, 64, 0, L); wall(P, "E", 64, 0, S, 0, L, [f(8, S / 2 - 4), f(S / 2 + 4, S - 7)] if S > 60 else [f(8, S - 7)]); wall(P, "S", S, 48, 64, 16, L)
    wall(P, "E", 64, S, S + 16, 0, 16); wall(P, "S", S + 16, 48, 64, 0, 16)
    roof(P, 0, 0, 48, T, H); roof(P, 0, T, 48, W, L); roof(P, 48, 0, 64, S, L); roof(P, 48, S, 64, S + 16, 16)
    for k, (side, at, a, b) in enumerate((("N", 0, 0, 48), ("W", 0, 0, T), ("S", T, 0, 48), ("E", 48, 0, T))): rim(P, side, at, a, b, H, 16, 11, 5, 1.6, seed * 10 + k)
    for k, (side, at, a, b) in enumerate((("W", 0, T, W), ("S", W, 0, 48), ("E", 48, S + .5, W), ("E", 64, 0, S), ("S", S, 48, 64), ("N", 0, 48, 64))): rim(P, side, at, a, b, L, 8, 5.5, 3.2, .9, seed * 10 + 5 + k)
    for k, (side, at, a, b) in enumerate((("E", 64, S, S + 16), ("S", S + 16, 48, 64))): rim(P, side, at, a, b, 16, 8, 5, 3, .7, seed * 10 + 12 + k)
    if has_door: door(P, 48, 24.5, L)
    return P
def stone():
    p = Paint(32, 32, (138, 136, 120), 16, .12, 97); n1, n2 = p.noise(4.0), p.noise(.9); p.c *= (1 + .13 * n1 + .16 * n2)[..., None]; m = np.clip(n1 * 1.1 - .25, 0, 1)[..., None] * .5; p.c = p.c * (1 - m) + np.array((92, 98, 74), float) * m
    return material("bollard_stone", p.c, .95, normal=(n1 * .5 + n2) * .8)
def bollard():
    """stone bollard for the ropes (drawn three times on 641): a thick round cap on a waist, four short feet; 19 wide, 16 high"""
    P = Piece("Dock_Bollard", 31); s = own(P, "bollard_stone", stone)
    pr = [(.02, 0), (6.6, 0), (7.0, .5), (6.8, 1.6), (5.6, 2.6), (4.7, 4.2), (4.5, 5.8), (5.0, 7.4), (6.6, 8.6), (8.7, 9.4), (9.4, 10.2), (9.5, 11.6), (9.0, 12.7), (7.4, 13.9), (4.8, 14.9), (2.2, 15.4), (.02, 15.5)]
    P.lathe((0, 0, 0), pr, s, 40, vs=[z / 32 + r / 60 for r, z in pr])
    for k in range(4):
        M = Matrix.Rotation(tau * (k + .5) / 4, 4, "Z"); P.box(4.2, 8.6, -1.9, 1.9, 0, 3.4, 1.1, s, "x", 32, off=(k * .27, .2), M=M)
    t = np.linspace(0, tau, 29)[:-1]
    for k, z in enumerate((5.0, 6.1)): P.tube([V3((5.35 * math.cos(a), 5.35 * math.sin(a), z + .25 * math.sin(a + k))) for a in t], .62, P.m("rope"), 7, closed=True, vlen=4)      # two turns of rope
    return P
for n, a in {"Storehouse_A": (96, 160, 112, 3, True), "Storehouse_B": (48, 112, 80, 5, False)}.items():
    if ONLY and n not in ONLY: continue
    P = store(n, *a); o = P.build(40); G.export(o, n); objs.append(o)
if not ONLY or "Dock_Bollard" in ONLY: P = bollard(); o = P.build(42); G.export(o, P.name); objs.append(o)
G.group_sheet(objs, "lager", float(os.environ.get("WIDE", "250")), (2000, 1100), ((45, 28), (135, 28)), samples=16, gap=22)
