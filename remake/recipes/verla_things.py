"""THINGS OF VERLA (2026-12-26).   python3 remake/tools/build_asset.py verla_things [ONLY=Name WIDE=120]
Well_Verla = the well behind the shop of Verla (rooms 711 / 712): a wall of stone 64 x 64, 16 high, one cell wide, round a shaft of 2 x 2 cells that goes down to the zero of the map (48 below the lawn) and has a floor: the sword of the
townspeople lies down there (chest 195), a ladder leads up again on the west side (floor type $0B of cell 11, 35).  Read on the ROM picture: crane in the north west corner, bucket on the wall beside it.
Thunder_Sword = what lies in the chest down there (content 3, chest 194).
Cave_Arch_High = mouth of a cave in a high cliff.
Origin = middle of the wall on the lawn; Blender x = game x, y = minus game y.  Rungs 5 apart from 5 above the floor (recipes/nigel/climb01.py)."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G
from gameprop import Paint, material
from homeprops import Piece, tau
from joinery import plain, own, bricks, iron
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; objs = []; V3 = Vector; ONLY = os.environ.get("ONLY", "")
def granite(P):
    def make():
        p = Paint(16, 16, (168, 170, 168), 16, 0.13, 3); q = np.clip(p.noise(3.2) + p.noise(0.9) * 0.6 - 0.05, 0, 1); p.c *= (1 + 0.16 * p.noise(1.4))[..., None]; m = np.clip((p.noise(2.6) + p.noise(0.7) * 0.7 - 0.50) * 2.2, 0, 1)[..., None]; p.c = p.c * (1 - m * 0.7) + np.array((112, 112, 70), float) * m * 0.7 * (0.8 + 0.4 * q[..., None]); return material("granite", p.c, 0.95)
    return own(P, "granite", make)
DEEP = -48.0
def well():
    P = Piece("Well_Verla", 41); s = granite(P); ir = iron(P)
    for k in range(4):
        M = Matrix.Rotation(math.pi / 2 * k, 4, "Z")
        bricks(P, -32, 28.4, 0, 12, -32, s, 2, 6, 3.6, None, M, seed=30 + k)                       # outside
        bricks(P, -16.8, 16.8, DEEP, 12, 16.6, s, 10, 4, 3.0, None, M, seed=40 + k)                 # the shaft
        for i in range(5): P.box(-32.2 + 11.3 * i + 0.1, -32.2 + 11.3 * (i + 1) - 0.1, -32.2, -24.2, 11.8, 16 + 0.15 * math.sin(i * 3 + k), 0.9, s, "x", 16, off=(i * 0.31, k * 0.17), M=M)
        for i in range(4): P.box(-24.0 + 10.1 * i + 0.1, -24.0 + 10.1 * (i + 1) - 0.1, -24.0, -16.4, 11.8, 16 + 0.15 * math.sin(i * 2 + k), 0.9, s, "x", 16, off=(i * 0.23, k * 0.4), M=M)
    for i in range(3):
        for j in range(3): P.box(-17 + 11.4 * i + .1, -17 + 11.4 * (i + 1) - .1, -17 + 11.4 * j + .1, -17 + 11.4 * (j + 1) - .1, DEEP - 3, DEEP, .5, s, "x", 16, off=(i * .37, j * .29))
    # ladder on the west side, its rungs in the plane x = -16, y = 8 (game 568)
    y0 = 8.0; w = 7.65
    for sg in (-1, 1): P.tube([V3((-16.0, y0 + sg * w, z)) for z in np.linspace(DEEP, 17.0, 12)], 0.95, P.m("orange"), 10, vlen=32)
    z = DEEP + 5
    while z < 14: P.tube([V3((-15.9, y0 - w, z)), V3((-15.9, y0 + w, z))], 0.72, P.m("tan"), 9, vlen=32); z += 5
    # crane: a post in the corner, an arm over the shaft, wheel, rope
    c = V3((-25, 25, 15.8)); P.tube([c, c + V3((0, 0, 12)), c + V3((0, 0, 27))], [1.9, 1.7, 1.6], P.m("orange"), 12, vlen=32); P.lathe(c, [(3.3, 0), (3.3, 1.4), (2.2, 2.2)], P.m("tan"), 14); P.blob(c + V3((0, 0, 27.4)), 2.1, P.m("tan"), (1, 1, .7), 12, 8)
    e = V3((-4, 4, 41.5)); P.tube([c + V3((0, 0, 25)), e], [1.3, 1.0], P.m("orange"), 10, vlen=32); P.tube([c + V3((0, 0, 14)), c + V3((9, -9, 25.0))], 0.8, P.m("orange"), 8, vlen=32)
    d = Matrix.Translation(e + V3((0, 0, -3.0))) @ Matrix.Rotation(math.pi / 4, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X"); P.lathe((0, 0, 0), [(0.02, -0.8), (2.3, -0.8), (1.7, 0), (2.3, 0.8), (0.02, 0.8)], ir, 18, M=d)
    P.tube([e + V3((1.6, -1.6, -3.0)), e + V3((1.6, -1.6, -24.0)), e + V3((1.6, -1.6, -44.0))], 0.34, P.m("rope"), 6, vlen=5)
    # the bucket stands on the wall
    b = V3((-6.5, 24.2, 16.1)); n = 14
    for k in range(n): a = tau * k / n; q0 = tau / n * 0.48; P.grid([[b + V3((R * math.cos(a + q0 * q), R * math.sin(a + q0 * q), h)) for q in (-1, 0, 1)] for h, R in ((0, 5.3), (6, 5.9), (12.4, 6.5))], [[(k * 0.21 % 0.8 + 0.05 * j, h / 16) for j in range(3)] for h in (0, 6, 12.4)], P.m("tan" if k % 2 else "orange"))
    P.lathe(b, [(6.55, 12.4), (6.0, 12.5), (5.6, 6), (5.2, 1.0), (0.02, 0.9)], P.m("dark"), 26)
    for h, R in ((2.4, 5.65), (9.8, 6.35)): P.lathe(b, [(R - 0.1, h - 0.7), (R + 0.2, h - 0.6), (R + 0.2, h + 0.6), (R - 0.1, h + 0.7)], ir, 26)
    P.tube([b + V3((6.6 * math.cos(a), 0, 12.2 + 5.2 * math.sin(a))) for a in np.linspace(0, math.pi, 13)], 0.4, ir, 6); return P
def thunder():
    """the Thunder Sword out of the well: standing on its point as the Magic Sword (kado.py), its colours after SwordPalSwaps $007900: violet blade, white edge; golden guard, violet stone"""
    P = Piece("Thunder_Sword", 43); g = plain(P, "w_gold", (224, 176, 58), 0.32, 0.35, 0.06, 6); violet = plain(P, "blade_violet", (136, 74, 236), 0.25, 0.3, 0.06, 21); edge = plain(P, "blade_white", (244, 244, 250), 0.22, 0.25, 0.05, 22); H = 21.0
    R = ((0.05, 0.03, 0.02), (2.6, 1.15, 0.30), (6.0, 1.45, 0.40), (H - 0.6, 1.75, 0.50))
    for sg in (-1, 1):
        for sx in (-1, 1):
            for name, u0, u1 in ((violet, 0.0, 0.62), (edge, 0.62, 1.0)): rows = [[V3((sx * w * u, sg * t * (1 - u), z)) for u in ((u0, u1) if sx * sg < 0 else (u1, u0))] for z, w, t in R]; P.grid(rows, [[(k * .3, j * .25) for k in (0, 1)] for j in range(4)], name)
    P.tube([V3((x, 0, H + 1.44 * (abs(x) / 5.2) ** 2)) for x in (-5.2, -3.4, 0, 3.4, 5.2)], [0.62, 0.72, 1.05, 0.72, 0.62], g, 11)
    for x in (-5.4, 5.4): P.blob((x, 0, H + 1.7), 0.95, g, n=12, m=8)
    P.tube([V3((0, 0, H + 0.6)), V3((0, 0, H + 6.6))], 0.72, P.m("dark"), 11)
    for k in range(5): P.tube([V3((0.80 * math.cos(a), 0.80 * math.sin(a), H + 1.6 + k * 1.05 + 0.10 * a / tau)) for a in np.linspace(0, tau, 13)[:-1]], 0.17, g, 6, closed=True)
    P.blob((0, 0, H + 7.5), 1.25, g, n=14, m=9)
    for sg in (-1, 1): P.blob((0, sg * 0.95, H + 0.2), 0.75, plain(P, "w_amethyst", (150, 70, 220), 0.12, 0, 0.08, 12), n=12, m=8)
    return P
import cavekit as C, crags
from groundkit import tilenoise
def cave_high(name="Cave_Arch_High", cols=((166, 142, 104), (138, 112, 76), (186, 164, 124)), key="arch_grey"):
    """the mouths of the caves of Verla (459 463 466, 470 238): cave_arch of swamp_things.py in a piece of cliff only 76 wide and 150 high, so that the opening can lie in a high wall of rock and no notch is seen above it; boulders in the colour of the rock"""
    P = Piece(name, 60); g = np.random.default_rng(12); W, H, R, zc = 38.0, 150.0, 15.0, 27.0; s, v = crags.rock_mat(P, "route_rock_grey", np.array((.95, .97, 1.16))), C.void(P)
    def m(k):
        c = cols[k % 3]
        def make(): p = Paint(16, 16, c, 14, .0, 540 + k); t = tilenoise(p.x, p.y, 16); p.c *= (1 + .17 * t(5.3, 1) + .12 * t(1.6, 2) + .07 * t(.5, 3))[..., None]; w = np.clip(t(4, 4) - .3, 0, 1)[..., None]; p.c = p.c * (1 - w) + np.array((112, 156, 64), float) * w; return material("%s_%d" % (key, k), p.c, .72, normal=(t(1.6, 2) + t(.5, 3) * .6) * .7)
        return own(P, "%s_%d" % (key, k), make)
    inside = lambda x, z: np.where(z < zc, R - np.abs(x), R - np.hypot(x, z - zc)); X = np.unique(np.round(np.concatenate([np.linspace(-W, -24, 9), np.linspace(-24, 24, 33), np.linspace(24, W, 9)]), 3)); Z = np.concatenate([np.linspace(0, 46, 28), np.linspace(49, H, 30)]); x, z = np.meshgrid(X, Z); N3 = np.stack([x.ravel() + 40, 0 * x.ravel(), z.ravel()], 1)
    a, _ = crags.stones(N3, (9, 9, 7)); b, _ = crags.stones(N3, (4.6, 4.6, 3.8), 7.0); c, w = crags.stones(N3, (24, 30, 26), 3.0, .16, .30); a, b, c, w = [q.reshape(x.shape) for q in (a, b, c, w)]; q = inside(x, z); y = 3.0 + 2.0 * a + .6 * b + 6.0 * c * w * np.clip((-q - 6) / 10, 0, 1) + 3.0 * np.exp(-((q + 5) / 6) ** 2); e = np.clip((np.abs(x) - 38) / 12, 0, 1); f = np.clip((H - z) / 6, 0, 1) ** .5; k = np.clip((q + .6) / 4.0, 0, 1); k = k * k * (3 - 2 * k); y = (-y * f * (1 - e) + 13.0 * e ** 1.4 + (1 - f) * 2.0) * (1 - k) + 26.0 * k
    for r in range(len(Z) - 1):
        for i in range(len(X) - 1): F = [(r, i), (r, i + 1), (r + 1, i + 1), (r + 1, i)]; P.face([V3((X[n], y[l, n], Z[l])) for l, n in F], [(X[n] / 128, Z[l] / 128) for l, n in F], v if k[r:r + 2, i:i + 2].mean() > .42 else s)
    ring = [(-17.5, 5.5, 7.0), (-17.8, 17.0, 6.2)] + [(-17.6 * math.cos(q), zc + 17.6 * math.sin(q), 5.9 + .8 * math.sin(3 * q + 1)) for q in np.linspace(.10, math.pi - .10, 7)] + [(18.0, 16.5, 6.8), (17.6, 5.4, 8.6)]
    for n, (x_, z_, r) in enumerate(ring): P.blob((x_, -4.2, z_), r, m(n % 3), (1.04, .95, 1.0), 14, 10, .09)
    for x_, y_, r in ((29, -10, 3.4), (-26, -9, 2.8), (33, -6, 2.4)): P.blob((x_, y_, r * .5), r, m(1), (1.1, 1, .8), 11, 7, .12)
    return P
L = {"Cave_Arch_High": cave_high, "Well_Verla": well, "Thunder_Sword": thunder}
for n, f in L.items():
    if ONLY and n not in ONLY.split(","): continue
    P = f(); o = P.build(42); G.export(o, P.name, ()); objs.append(o)
if objs: G.group_sheet(objs, "verla" if not ONLY else "probe", float(os.environ.get("WIDE", "130")), (1100, 900), ((0, 40),), samples=14, gap=12, rows=1)
