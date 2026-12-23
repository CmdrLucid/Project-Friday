"""THINGS OF THE TOWNS (user 2026-12-23: flowers, church, drawbridge ... of Mercator).   python3 remake/tools/build_asset.py town_things [ONLY=Name WIDE=200 TURN=180]
Church: ONE drawing in Mercator 632, Ryuma 610 and Verla 711 (measured in proxy_church_632 / _610.py: hall 142.5 x 127.5, eave 44, flat top 91.5, 47.25 in; porch gable 74, two cross gables 56.5; open entrance 35 wide).
  origin = game (315, 858) of room 632 on the ground, x east, y north; entrance to +x.  North and west side ours.
Drawbridge (632): deck 64 x 64 between the road (-y) and the gate (+y), top at z 0, chains to eyes in the wall at y +64, z 53 (recipes/drawbridge_632).
Flower_Patch / Flower_Row: the low orange and red ones of the lawns (one patch 20 pixels, a row = three); Tulip_Bed: the tall mixed ones behind the houses, 48 x 32 (one row alone = Tulip_Row of outdoor_things).
Fountain_Lady (638): white stone woman on a rock who pours water from a jug, 52 high; the water is flow_stream (godot/flow.gd: clear, moving, with splash and rings).  Church_Path: the paving before the porch, 32 x 32."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G, homeprops as HP
from gameprop import Paint, material, smooth_path
from homeprops import Piece, tau
from joinery import plain, own, iron, gold
from sculptkit import Clay, shade_uv, ramp_map
from stonemaps import field_stones
from wallkit import sweep, arch_path, fill
from townkit import part, courses, tile_map, frame_of, wall
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; objs = []; V3 = Vector; ONLY = os.environ.get("ONLY", "")
tiles = lambda P: own(P, "town_tiles", lambda: tile_map("town_tiles", (206, 66, 24), (62, 10, 6), 103, cols=4, rows=4, light=(255, 150, 62)))
ridge = lambda P: plain(P, "town_ridge", (196, 62, 26), 0.8, 0, 0.14, 104)
white = lambda P: plain(P, "town_white", (222, 220, 210), 0.85, 0, 0.07, 105)
slab = lambda P: own(P, "town_slab", lambda: field_stones("town_slab", (150, 150, 148), (98, 98, 94), 6.5, 106, spread=0.10, flat=0.9, n=256))
shade = lambda P: plain(P, "town_dark", (30, 22, 16), 0.98, 0, 0.1, 107)

# ---- church ------------------------------------------------------------------------------------------------------------------------------------------------
def plaster(P):
    def make():
        p = Paint(32, 32, (176, 176, 170), 16, 0.07, 121); r = np.random.default_rng(4)
        for k in range(34): p.fill(p.disc(*r.uniform(1, 31, 2), r.uniform(0.15, 0.42)), (120, 120, 104) if k % 3 else (226, 226, 220), 0.12, 0.8)
        return material("church_plaster", p.c, 0.95)
    return own(P, "church_plaster", make)
def lead(P):
    def make():          # leaded glass: rows of rounds, light from inside
        p = Paint(8, 24, (60, 74, 92), 24, 0.05, 122)
        for y in np.arange(1.6, 24, 3.2):
            for x in (2.2, 5.8): p.fill(p.disc(x, y, 1.45), (196, 214, 226), 0.12); p.fill(p.ring(x, y, 1.5, 0.35), (28, 30, 34), 0.06)
        p.fill(np.abs(p.x - 4) - 0.22, (28, 30, 34), 0.06); return material("church_lead", p.c, 0.2)
    return own(P, "church_lead", make)
def arched(P, x, z0=13.0, w=9.4, zs=11.0, rise=4.7):
    q = arch_path(w, z0, z0 + zs, rise, 12); q = [(x + a, b) for a, b in q]; fill(P, q, 0.25, lead(P)); s = white(P); sweep(P, q[::-1], [(-0.4, 0), (2.6, 0), (2.5, 1.2), (1.5, 2.0), (0.4, 1.7), (-0.4, 0.5)][::-1], s)
    P.box(x - w / 2 - 3.2, x + w / 2 + 3.2, -2.9, 0.2, z0 - 2.6, z0 + 0.1, 0.6, s, "x", 32); P.box(x - w / 2 - 2.2, x + w / 2 + 2.2, -1.7, 0.2, z0 - 4.2, z0 - 2.4, 0.5, s, "x", 32)
def ribs(P, x, z0=8.0, z1=36.0, n=3, gap=3.0):      # the bundles of upright half round staves between the windows
    s = white(P)
    for k in range(n):
        u = x + (k - (n - 1) / 2) * gap; P.tube([V3((u, 0.1, z0)), V3((u, 0.1, z1))], 1.05, s, 8)
        P.blob((u, 0.1, z1), 1.05, s, n=8, m=6); P.blob((u, 0.1, z0), 1.05, s, n=8, m=6)
def base(P, x0, x1): P.board(x0, x1, -1.5, 0.3, 0, 4.4, "tan", "x", 0.5); P.board(x0, x1, -0.9, 0.3, 4.2, 5.6, "orange", "x", 0.35)
def gable(P, x0, x1, half, ze, za, over=1.8):
    """tiled saddle roof, local: runs along x from x0 to x1 (free end), ridge at y 0"""
    t = tiles(P); sl = (za - ze) / half; h = half + over; n = max(3, round(math.hypot(half + over, za - ze + sl * over) / 4.1)); R = lambda f, k: h * (1 - k / n) if f else 0
    for sg in (-1, 1):
        for k in range(n):
            a, b = h * (1 - k / n), h * (1 - (k + 1) / n); z0, z1 = za - sl * a, za - sl * b; u0, u1 = x0 / 16, x1 / 16; v = k * 0.25
            F = [V3((x0, sg * (a + 0.3), z0)), V3((x1, sg * (a + 0.3), z0)), V3((x1, sg * (a + 0.3), z0 + 0.75)), V3((x0, sg * (a + 0.3), z0 + 0.75))]; U = [(u0, v), (u1, v), (u1, v + .03), (u0, v + .03)]; P.face(F if sg < 0 else F[::-1], U if sg < 0 else U[::-1], t)
            F = [F[3], F[2], V3((x1, sg * b, z1 + 0.05)), V3((x0, sg * b, z1 + 0.05))]; U = [(u0, v + .03), (u1, v + .03), (u1, v + .25), (u0, v + .25)]; P.face(F if sg < 0 else F[::-1], U if sg < 0 else U[::-1], t)
        A, B = V3((x1 - 0.5, sg * h, za - sl * h)), V3((x1 - 0.5, 0, za)); P.tube([A + V3((0, 0, 0.0)), B + V3((0, 0, 0.3))], 1.05, ridge(P), 7)       # red edge of the gable
        F = [V3((x0, sg * h, za - sl * h - 0.1)), V3((x1, sg * h, za - sl * h - 0.1)), V3((x1, 0, za - 0.4)), V3((x0, 0, za - 0.4))]; P.face(F[::-1] if sg < 0 else F, [(0, 0), (1, 0), (1, 1), (0, 1)], P.m("dark"))
    P.tube([V3((x0, 0, za + 0.4)), V3((x1 + 0.3, 0, za + 0.4))], 1.15, ridge(P), 8)
def church():
    P = Piece("Church", 9); pl = plaster(P); X0, X1, Y0, Y1 = -79.5, 63.0, -64.0, 63.5; H = 44.0
    def on(a, b, f):
        with part(P, frame_of(a, b, 0)): f((V3(a) - V3(b)).length)
    def south(L):
        wall(P, L, H, pl); base(P, -0.8, L + 0.8); P.board(-1, L + 1, -1.3, 0.3, H - 2.2, H - 0.2, "dark", "x", 0.4)
        for x in (22.5, 54.2, 85.9, 117.6): arched(P, x)
        for x in (38.4, 70.1, 101.8): ribs(P, x)
    on((X0, Y0), (X1, Y0), south); on((X1, Y1), (X0, Y1), lambda L: (wall(P, L, H, pl, off=9), base(P, -0.8, L + 0.8), P.board(-1, L + 1, -1.3, 0.3, H - 2.2, H - 0.2, "dark", "x", 0.4), [arched(P, x) for x in (22.5, 54.2, 85.9, 117.6)], [ribs(P, x) for x in (38.4, 70.1, 101.8)]))
    on((X0, Y1), (X0, Y0), lambda L: (wall(P, L, H, pl, off=5), base(P, -0.8, L + 0.8), P.board(-1, L + 1, -1.3, 0.3, H - 2.2, H - 0.2, "dark", "x", 0.4), [arched(P, x) for x in (L / 2 - 34, L / 2, L / 2 + 34)], [ribs(P, x) for x in (L / 2 - 17, L / 2 + 17)]))
    def east(L):                                            # both cross gables stand in the wall itself
        wall(P, L, H, pl, [(-Y0 - 17.5, -Y0 + 17.5, 0, 31, 0), (-Y0 - 11.5, -Y0 + 11.5, 31, 37, 0), (-Y0 - 5.5, -Y0 + 5.5, 37, 43, 0)], off=3); base(P, -0.8, 33); base(P, L - 33, L + 0.8)
    on((X1, Y0), (X1, Y1), east); J = 2.6                    # the cross gables stand 2.6 before the wall, so that the eave of the hall does not run across them
    for c, w in ((Y0 + 14.6, 14.6), (Y1 - 15.8, 15.8)):
        def wing(L):
            wall(P, L, H - 2, pl, off=c); F = [V3((0, 0, H - 2)), V3((L, 0, H - 2)), V3((L / 2, 0, H - 2 + w))]; P.face(F, [((v.x + c) / 32, v.z / 32) for v in F], pl); base(P, -0.6, L + 0.6); arched(P, L / 2, 13.0)
        on((X1 + J, c - w), (X1 + J, c + w), wing)
        for ya, yb in ((c - w, c - w), (c + w, c + w)): A, B = ((X1 - 1, ya), (X1 + J, ya)) if ya < c else ((X1 + J, ya), (X1 - 1, ya)); on(A, B, lambda L: (wall(P, L, H - 2, pl), base(P, 0, L)))
        with part(P, Matrix.Translation((0, c, 0))): gable(P, 20, X1 + J + 1.4, w, H - 2, H - 2 + w, 1.4)
    o = 1.8; k = o * 47.5 / 47.25; T = courses(P, [(X0 - o, Y0 - o, X1 + o, Y1 + o)], H - k + 0.1, 91.5, 47.25 + o, tiles(P), 17, ridge(P), step=0.75, ridge=1.0)
    for a, b, c, d in T:
        P.face([V3((a, b, 91.8)), V3((c, b, 91.8)), V3((c, d, 91.8)), V3((a, d, 91.8))], [(x / 32, y / 32) for x, y in ((a, b), (c, b), (c, d), (a, d))], slab(P)); C = [(a, b), (c, b), (c, d), (a, d)]
        for i in range(4):
            L = (V3(C[i]) - V3(C[i - 3])).length
            with part(P, frame_of(C[i], C[i - 3], 91.5)): P.box(1.55, L + 0.8, -0.8, 1.5, -0.6, 1.5, 0.4, white(P), "x", 32)
    # porch: y -32 .. 32, front x 79.5, open entrance with a stone corner on each side of the lintel
    F0 = 79.5; Lp = 64.0
    for a, b in (((X1 - 1, -32), (F0, -32)), ((F0, 32), (X1 - 1, 32))): on(a, b, lambda L: (wall(P, L, H, pl, off=11), base(P, 0, L + 0.8)))
    def front(L):
        """as drawn (user 2026-12-23): a deep open passage under a stepped arch, light edges, the brown base runs on inside, two steps lead up into the dark"""
        m = L / 2; A = [(-17.5, 0), (-17.5, 31), (-11.5, 31), (-11.5, 37), (-5.5, 37), (-5.5, 43), (5.5, 43), (5.5, 37), (11.5, 37), (11.5, 31), (17.5, 31), (17.5, 0)]; A = [(m + x, z) for x, z in A]
        wall(P, L, H, pl, [(m - 17.5, m + 17.5, 0, 31, 0), (m - 11.5, m + 11.5, 31, 37, 0), (m - 5.5, m + 5.5, 37, 43, 0)], off=17); F = [V3((0, 0, H)), V3((L, 0, H)), V3((L / 2, 0, 74))]; P.face(F, [(v.x / 32, v.z / 32) for v in F], pl)
        dim = [plain(P, "porch_dim_%d" % i, c, 0.96, 0, 0.10, 126 + i, size=16) for i, c in enumerate(((120, 120, 114), (70, 70, 66), (34, 33, 32)))]; D = (0, 13, 17.5, 22, 28)
        for (x0, z0), (x1, z1) in zip(A, A[1:]):
            for k in range(4): y0, y1 = D[k], D[k + 1]; f = (lambda q, y: ((q + y) / 32, (y if z0 == z1 else q) / 32)); P.face([V3((x0, y0, z0)), V3((x0, y1, z0)), V3((x1, y1, z1)), V3((x1, y0, z1))], [(y0 / 32, (z0 + x0) / 32), (y1 / 32, (z0 + x0) / 32), (y1 / 32, (z1 + x1) / 32), (y0 / 32, (z1 + x1) / 32)], (pl, *dim)[k])
        P.face([V3((m - 18, 28, 0)), V3((m + 18, 28, 0)), V3((m + 18, 28, 44)), V3((m - 18, 28, 44))], [(0, 0), (1, 0), (1, 1), (0, 1)], shade(P)); s = white(P)
        sweep(P, A[::-1], [(-0.25, 0.0), (1.9, 0.0), (1.9, 0.9), (1.4, 1.5), (0.1, 1.5), (-0.25, 1.1)][::-1], s)                                         # light edge that follows the steps of the arch
        P.box(m - 17.5, m + 17.5, -0.6, 13.2, -1.0, 0.5, 0.15, own(P, "path_stones", paving), "x", 32)
        for k, (y, z) in enumerate(((13.0, 3.0), (17.5, 6.0), (22.0, 9.0))): P.box(m - 17.5, m + 17.5, y, 28, -0.5, z, 0.45, s if k < 2 else dim[1], "x", 32)
        for sg in (-1, 1): x = m + sg * 17.5; P.board(min(x, x - sg * 1.2), max(x, x - sg * 1.2), 0.2, 13, 0.3, 4.4, "tan", "y", 0.4); P.board(min(x, x - sg * 0.8), max(x, x - sg * 0.8), 0.2, 13, 4.2, 5.6, "orange", "y", 0.3)
        for x in (7.0, L - 7.0): ribs(P, x, 6.5, 38, 3, 3.6)
        base(P, -0.8, m - 19.4); base(P, m + 19.4, L + 0.8)
        g = gold(P); c = V3((32, -1.2, 58)); P.box(c.x - 0.85, c.x + 0.85, -2.0, -0.2, 51.5, 65, 0.35, g, "z"); P.box(c.x - 4.2, c.x + 4.2, -2.15, -0.2, 59.4, 61.1, 0.35, g, "x")
        for x, z in ((0, 65.2), (-4.4, 60.2), (4.4, 60.2), (0, 51.2)): P.blob((c.x + x, -1.1, z), 1.15, g, n=10, m=7)
        P.lathe((0, 0, 0), [(2.9, 0.0), (3.0, 0.7), (2.2, 0.8), (2.1, 0.0)], g, 22, M=Matrix.Translation((32, -0.6, 60.2)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    on((F0, -32), (F0, 32), front); gable(P, 24, F0 + 1.8, 32, H, 74); return P, []
paving = lambda: field_stones("path_stones", (150, 150, 138), (62, 66, 48), 6.8, 123, flat=0.95, moss=(70, 110, 60))
def path():
    P = Piece("Church_Path", 3); s = own(P, "path_stones", paving); P.box(-16, 16, -16, 16, -1.5, 0.7, 0.6, s, "x", 32); return P, []

# ---- drawbridge ----------------------------------------------------------------------------------------------------------------------------------------------
def chain(P, a, b, slot, link=6.4, pitch=4.7, r=0.52, sag=1.6):
    a, b = V3(a), V3(b); n = max(2, round((b - a).length / pitch)); f = lambda t: a.lerp(b, t) - V3((0, 0, sag * 4 * t * (1 - t)))
    for k in range(n):
        c = f((k + 0.5) / n); d = (f((k + 1) / n) - f(k / n)).normalized(); s = d.cross(V3((0, 0, 1))).normalized(); u = s.cross(d); w = s if k % 2 else u; h, q = link / 2 - 1.35, 1.35
        ring = [c + d * (h + q * math.cos(t)) + w * q * math.sin(t) for t in np.linspace(-math.pi / 2, math.pi / 2, 5)] + [c - d * (h + q * math.cos(t)) - w * q * math.sin(t) for t in np.linspace(-math.pi / 2, math.pi / 2, 5)]; P.tube(ring, r, slot, 6, closed=True)
def bridge():
    P = Piece("Drawbridge", 21); r = np.random.default_rng(8); ir = iron(P); n = 8; own(P, "bridge_wood", lambda: G.wood("bridge_wood", (142, 92, 44), 4, 125, 512, 0.85, 1.2)); HP._mats["bridge_wood"] = P.mats[P.names.index("bridge_wood")]
    for i in range(n):
        x0, x1 = -32 + 64 * i / n, -32 + 64 * (i + 1) / n; cut = [-32] + sorted(float(q) for q in ((-32 + 64 * ((0.30, 0.62, 0.45, 0.72)[i % 4])),) + (((-32 + 64 * 0.14),) if i % 4 == 3 else ())) + [32]
        for a, b in zip(cut, cut[1:]): P.board(x0 + 0.12, x1 - 0.12, a + 0.1, b - 0.1, -3.4, r.uniform(-0.15, 0.12), "bridge_wood", "y", 0.45)
    for y in (-27, -9, 9, 27): P.board(-31, 31, y - 2.2, y + 2.2, -7.4, -3.3, "dark", "x", 0.5)                        # beams under the planks
    for x in (-32.6, 30.6): P.board(x, x + 2.0, -32, 32, -7.0, -0.6, "dark", "y", 0.4)
    for y in (-30.2, 30.2):
        P.box(-32.8, 32.8, y - 1.5, y + 1.5, -0.4, 0.55, 0.25, ir, "x")
        for i in range(n * 2): P.blob((-30 + 60 * i / (n * 2 - 1), y, 0.5), 0.62, ir, (1, 1, 0.7), 8, 5)
    for sg in (-1, 1):
        P.lathe((sg * 31.2, -28.2, 0.4), [(2.0, 0), (2.0, 0.6), (1.2, 1.1), (0.9, 2.6), (0.02, 2.8)], ir, 14); P.tube([V3((sg * 31.2, -28.2 + 1.9 * math.cos(t), 4.2 + 1.9 * math.sin(t))) for t in np.linspace(0, tau, 17)[:-1]], 0.6, ir, 7, closed=True)
        P.lathe((0, 0, 0), [(3.0, 0), (3.0, 0.7), (1.6, 1.4), (0.02, 1.6)], ir, 16, M=Matrix.Translation((sg * 31.2, 64, 53)) @ Matrix.Rotation(math.pi / 2, 4, "X")); P.tube([V3((sg * 31.2, 61.8 + 1.7 * math.cos(t), 52.4 + 1.7 * math.sin(t))) for t in np.linspace(0, tau, 15)[:-1]], 0.55, ir, 7, closed=True)
        chain(P, (sg * 31.2, -27.4, 5.6), (sg * 31.2, 60.9, 51.6), ir)
    return P, []

# ---- flowers -----------------------------------------------------------------------------------------------------------------------------------------------------
def leaf(P, p, d, L, w, slot, bend=0.5):
    d = V3(d).normalized(); s = d.cross(V3((0, 0, 1))).normalized() if abs(d.z) < .99 else V3((1, 0, 0)); p = V3(p); n = 4; A = []; B = []
    for i in range(n + 1): t = i / n; c = p + d * L * t + V3((0, 0, -bend * L * t * t)); q = w * math.sin(math.pi * min(1, 0.12 + 0.88 * t)) ** 0.8 if i < n else 0.02; A.append(c - s * q + V3((0, 0, 0.18 * w))); B.append(c + s * q + V3((0, 0, 0.18 * w)))
    M = [p + d * L * i / n + V3((0, 0, -bend * L * (i / n) ** 2)) for i in range(n + 1)]
    P.grid([A, M, B], [[(j / n, k / 2) for j in range(n + 1)] for k in range(3)], slot); P.grid([B, M, A], [[(j / n, k / 2) for j in range(n + 1)] for k in range(3)], slot)
FL = {"yellow": ((250, 206, 60), (226, 120, 28)), "orange": ((240, 124, 34), (252, 196, 70)), "red": ((196, 34, 22), (244, 132, 40)), "dark": ((142, 20, 18), (232, 96, 34))}
def bloom(P, c, r, kind, tilt):
    """full round blossom: a ruffled cushion of petals with a lighter heart"""
    a_, b_ = FL[kind]; s = plain(P, "bloom_" + kind, a_, 0.75, 0, 0.12, 131); h = plain(P, "heart_" + kind, b_, 0.75, 0, 0.12, 132); M = Matrix.Translation(c) @ Matrix.Rotation(tilt[0], 4, "X") @ Matrix.Rotation(tilt[1], 4, "Y")
    P.lathe((0, 0, 0), [(0.2 * r, -0.45 * r), (0.8 * r, -0.2 * r), (1.0 * r, 0.12 * r), (0.72 * r, 0.30 * r), (0.60 * r, 0.24 * r)], s, 16, wob=lambda a, z: 0.12 * math.cos(8 * a) * (z > -0.3 * r), M=M)
    P.lathe((0, 0, 0), [(0.66 * r, 0.20 * r), (0.62 * r, 0.46 * r), (0.34 * r, 0.62 * r), (0.02, 0.60 * r)], h, 12, wob=lambda a, z: 0.10 * math.cos(6 * a + 1), M=M)
def patch_(P, cx, cy, seed, R=8.0):
    g = np.random.default_rng(seed); lf = [plain(P, "bed_leaf_%d" % i, c, 0.75, 0, 0.14, 133 + i) for i, c in enumerate(((28, 104, 44), (56, 146, 56), (18, 72, 40)))]
    for k in range(26): a = g.uniform(0, tau); q = R * 0.75 * g.random() ** 0.6; leaf(P, (cx + q * math.cos(a), cy + q * math.sin(a), 0.3), (math.cos(a + g.uniform(-.7, .7)), math.sin(a + g.uniform(-.7, .7)), g.uniform(0.6, 1.3)), g.uniform(3.6, 5.6), g.uniform(0.7, 1.1), lf[k % 3], 0.45)
    big = (("yellow", -3.6, 3.4, 2.7), ("dark", 4.8, 1.6, 3.0), ("red", -4.4, -2.6, 2.7), ("orange", 1.4, -4.4, 2.3), ("orange", 0.4, 0.8, 2.2))
    for kind, x, y, r in big: x += g.uniform(-.8, .8); y += g.uniform(-.8, .8); z = g.uniform(3.8, 5.0); P.tube([V3((cx + x * 0.7, cy + y * 0.7, 0)), V3((cx + x, cy + y, z))], 0.28, lf[1], 5); bloom(P, (cx + x, cy + y, z + 0.4), r, kind, (-0.05 * y - 0.2, 0.05 * x))
    for k in range(7): a = tau * k / 7 + g.uniform(-.3, .3); q = R * g.uniform(0.62, 1.0); x, y, z = cx + q * math.cos(a), cy + q * math.sin(a), g.uniform(1.8, 3.2); P.tube([V3((x * .97 + cx * .03, y * .97 + cy * .03, 0)), V3((x, y, z))], 0.2, lf[1], 5); bloom(P, (x, y, z + 0.2), g.uniform(1.0, 1.4), ("red", "yellow", "orange")[k % 3], (g.uniform(-.4, .4), g.uniform(-.4, .4)))
def flower(): P = Piece("Flower_Patch", 9); patch_(P, 0, 0, 5); return P, []
def flower_row(): P = Piece("Flower_Row", 9); [patch_(P, -16 + 16 * k, (0.8, -1.0, 0.6)[k], 6 + k) for k in range(3)]; return P, []
def tulips():
    P = Piece("Tulip_Bed", 9); g = np.random.default_rng(15); e = plain(P, "bed_earth", (112, 70, 34), 0.95, 0, 0.18, 137, size=16); n, m = 24, 16; W, D = 48, 32
    P.grid([[V3((-W / 2 + W * i / n, -D / 2 + D * j / m, (1.2 + 0.35 * math.sin(i * 1.7 + j * 2.1)) * min(1, 0.9 * min(i, n - i, j, m - j)))) for i in range(n + 1)] for j in range(m + 1)], [[(3 * i / n, 2 * j / m) for i in range(n + 1)] for j in range(m + 1)], e)
    lf = [plain(P, "tulip_leaf_%d" % i, c, 0.6, 0, 0.12, 138 + i) for i, c in enumerate(((40, 140, 58), (22, 98, 48)))]; C = (("tulip_red", (206, 40, 24)), ("tulip_sky", (206, 226, 250)), ("tulip_yellow", (244, 190, 44)), ("tulip_orange", (230, 92, 26)))
    for j in range(4):
        for i in range(9):
            x = -21 + 5.2 * i + (j % 2) * 1.6 + g.uniform(-.7, .7); y = -11.4 + 7.6 * j + g.uniform(-.9, .9); h = g.uniform(11.0, 14.5); c = C[(i + 2 * j + (i * j) % 3) % 4]; s = plain(P, c[0], c[1], 0.5, 0, 0.08, 23); t = V3((x + g.uniform(-.8, .8), y + g.uniform(-.8, .8), h)); P.tube([V3((x, y, 0.8)), V3((x, y, h * 0.5)), t], 0.32, lf[0], 5)
            P.lathe(t, [(0.02, -0.2), (1.15, 0.1), (1.75, 1.3), (1.7, 2.7), (1.15, 4.0), (0.95, 3.4), (0.02, 1.4)], s, 10, wob=lambda a, z: 0.16 * math.cos(3 * a) * (z > 2.0))
            for q in range(3): a = tau * q / 3 + g.uniform(0, 2); leaf(P, (x, y, 0.9), (0.38 * math.cos(a), 0.38 * math.sin(a), 1), g.uniform(7.0, 9.5), 1.05, lf[(q + i) % 2], 0.10)
    return P, []

# ---- the lady of the fountain ------------------------------------------------------------------------------------------------------------------------------------
def lady():
    P = Piece("Fountain_Lady", 31); m = own(P, "marble", lambda: ramp_map("marble", ((92, 92, 84), (158, 158, 148), (214, 214, 206), (244, 244, 240)), 0.55, 141, 0.05)); rk = own(P, "fountain_rock", lambda: ramp_map("fountain_rock", ((44, 46, 30), (96, 96, 70), (150, 150, 122), (196, 196, 170)), 0.95, 142, 0.14))
    c = Clay(); r = np.random.default_rng(3); c.lathe((0, 0, 0), [(0.02, -1), (8.4, -1), (8.8, 1.5), (7.2, 5.5), (5.0, 8.6), (0.02, 9.2)], 24, lambda a, z: 0.09 * math.sin(3 * a + z * .6) + 0.06 * math.sin(7 * a - z)); [c.blob((6.8 * math.cos(a), 6.8 * math.sin(a), 1.0), 2.6 + 0.8 * math.sin(3 * a), (1, 1, .8)) for a in np.arange(0, 6.2, 0.9)]
    c.into(P, rk, 0.45, 2, 1100, shade_uv(lambda p, n: 0.40 + 0.40 * n.z + 0.10 * math.sin(p.x * 2 + p.z)))
    # she stands on her right leg (-x); a long dress falls from the shoulders, girded high, its upper cloth hangs over the hips; the jug lies on her left shoulder and pours to +x
    c = Clay(); st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(max(0, min(1, (x - a) / (b - a))))
    def cloth(path, rad, folds, deep, low, high, turn=0.0, n=72):
        """tube of cloth round a bent middle line; folds deepen downwards from `high` to `low`"""
        Q = smooth_path([V3(q) for q in path], 7); k = len(Q); R = [[np.interp(i / (k - 1) * (len(rad) - 1), range(len(rad)), [x[j] for x in rad]) for j in (0, 1)] for i in range(k)]; rows = []
        for q, (a, b) in zip(Q, R):
            f = deep * (1 - st(low, high, q.z)) + 0.012; row = []
            for t in np.linspace(0, tau, n + 1)[:-1]: w = f * (math.sin(folds * t + turn * q.z) + 0.45 * math.sin((2 * folds - 3) * t + 1.3 - turn * q.z)); row.append(q + V3((a * math.cos(t) * (1 + w), b * math.sin(t) * (1 + w), 0)))
            rows.append(row + [row[0]])
        c.P.grid([[Q[0]] * (n + 1)] + rows + [[Q[-1]] * (n + 1)], [[(0, 0)] * (n + 1)] * (len(rows) + 2))
    cloth([(0.7, 0.2, 8.3), (0.2, 0.0, 13), (-0.5, -0.3, 19), (-1.0, -0.2, 25), (-0.8, 0.0, 29)], [(5.7, 5.1), (4.7, 4.3), (4.4, 4.0), (4.5, 3.7), (3.6, 3.0)], 11, 0.115, 11, 27, 0.05)
    cloth([(-1.0, -0.1, 22.6), (-1.0, -0.1, 25.5), (-0.7, 0.0, 29.0), (-0.3, 0.1, 31.4)], [(5.6, 4.7), (5.1, 4.2), (4.0, 3.3), (3.15, 2.6)], 13, 0.10, 23, 31, 0.10)                 # upper cloth over the hips
    cloth([(-0.3, 0.1, 30.8), (0.0, -0.1, 33.2), (0.2, -0.1, 35.6), (0.3, 0.1, 37.6), (0.2, 0.1, 38.8)], [(3.2, 2.7), (3.75, 3.05), (4.0, 2.95), (3.7, 2.3), (1.7, 1.5)], 12, 0.045, 31, 38, 0.16)
    for x in (-1.5, 1.8): c.blob((x + 0.2, -1.75, 34.4), 1.45, (1.05, .75, .95))
    c.tube([V3((3.35 * math.cos(t) - 0.35, 2.85 * math.sin(t), 31.1 + 0.25 * math.cos(t))) for t in np.linspace(0, tau, 24)], 0.42, 8)                                               # girdle
    c.tube([(-3.0, -3.0, 11), (-2.6, -3.9, 16.5), (-2.0, -3.2, 22)], [1.1, 1.8, 1.7], 12, 4); [c.blob((x, -4.9, 8.9), 1.15, (.8, 1.7, .55)) for x in (-1.5, 2.2)]                        # free knee, toes
    c.tube([(0.1, 0.1, 38.0), (-0.5, -0.1, 41.2)], [1.35, 1.2], 14); hd = V3((-1.3, -0.4, 44.2)); T = Matrix.Rotation(-0.16, 3, "Y"); W = lambda x, y, z: hd + T @ V3((x, y, z))
    c.blob(hd, 2.55, (0.90, 1.0, 1.16), T); c.blob(W(0, -1.0, -1.7), 1.45, (1, .95, .85)); c.tube([W(0, -2.5, 0.9), W(0, -2.95, -0.35), W(0, -2.6, -0.55)], [.30, .40, .28], 8)
    for sg in (-1, 1): c.tube([W(sg * 0.45, -2.42, 1.42), W(sg * 1.05, -2.42, 1.62), W(sg * 1.65, -1.95, 1.35)], [.20, .24, .16], 6, 3); c.blob(W(sg * 0.98, -1.98, 0.88), 0.36, (1.3, .7, .55)); c.blob(W(sg * 1.05, -1.55, -0.65), 0.55)
    c.blob(W(0, -2.35, -1.25), 0.42, (1.5, .7, .42)); c.blob(W(0, -2.1, -1.95), 0.5)
    for sg in (-1, 1):                                                                                                               # parted hair in waves, a knot in the neck, one long strand
        for k in range(4): c.tube([W(0, -1.55 + 0.95 * k, 2.85 + 0.12 * k * (1.5 - k * .5)), W(sg * 1.35, -1.35 + 0.95 * k, 2.45), W(sg * 2.3, -0.55 + 0.8 * k, 1.0), W(sg * 2.3, 0.45 + 0.6 * k, -1.0)], [.42, .60, .60, .4], 9, 4)
    c.blob(W(0, 2.7, -0.3), 1.65, (1, .9, .95)); c.tube([W(-1.8, 1.8, -1.0), W(-2.6, 1.6, -4.0), W(-2.0, 1.2, -7.0), W(-2.7, .6, -10.0), W(-2.4, .2, -12.0)], [.9, .95, .8, .6, .25], 9, 5)
    jug = Matrix.Translation((4.9, -0.5, 41.2)) @ Matrix.Rotation(math.radians(108), 4, "Y") @ Matrix.Translation((0, 0, -4.2)); i = len(c.P.v)
    c.lathe((0, 0, 0), [(0.02, -0.5), (1.7, -0.4), (1.5, 0.2), (2.5, 1.6), (3.0, 3.8), (2.5, 6.0), (1.35, 7.6), (1.15, 8.8), (1.95, 10.2), (1.75, 10.6), (0.9, 9.6), (0.02, 9.2)], 28); c.tube([(-1.1, 0, 8.6), (-3.0, 0, 8.4), (-3.4, 0, 6.0), (-2.6, 0, 4.2)], .42, 8, 4); c.P.v[i:] = [tuple(jug @ V3(v)) for v in c.P.v[i:]]
    def hand(w, d, up, sg):              # palm and four fingers lying round the jug
        d, up = V3(d).normalized(), V3(up).normalized(); s_ = d.cross(up).normalized(); w = V3(w); c.blob(w + d * 0.9, 0.95, (1, 1, .75))
        for q in range(4): o = w + d * 1.4 + s_ * (0.36 * (q - 1.5)); c.tube([o, o + d * 1.0 + up * 0.15, o + d * 1.7 + up * 0.75], [.27, .25, .18], 6)
        o = w + d * 0.7 - s_ * 0.8 * sg; c.tube([o, o + d * 0.7 + up * 0.9], [.3, .2], 6)
    c.tube([(-3.2, 0.1, 37.2), (-4.8, -1.4, 34.4), (-4.8, -3.4, 33.4), (-1.8, -4.4, 35.4), (1.5, -3.5, 37.8)], [1.3, 1.2, 1.1, .95, .68], 12, 6); hand((1.7, -3.4, 38.0), (.85, .35, .45), (-.1, .45, 1), 1)                  # right arm: elbow at the ribs, the hand carries the jug from below
    c.tube([(3.7, 0.2, 37.2), (6.4, 1.8, 35.2), (8.0, 1.6, 36.4), (8.2, 0.2, 39.6)], [1.3, 1.15, 1.0, .68], 12, 6); hand((8.2, 0.0, 39.8), (-.1, -.35, 1), (-.3, -1, 0), -1)
    c.into(P, m, 0.17, 2, 12500, shade_uv(lambda p, n: 0.60 + 0.26 * n.z - 0.12 * n.y + 0.04 * math.sin(p.z * 0.9)))
    # the water comes out of the neck, runs over the lower lip and falls: narrower as it gets faster (godot/flow.gd: flow_stream moves, Splash_0 = where it hits)
    w = own(P, "flow_stream", water); S = [jug @ V3(q) for q in ((0.1, 0, 8.6), (0.35, 0, 9.8), (0.75, 0, 10.7))]; e = S[-1]; v = (S[-1] - S[-2]).normalized() * 9.5; R = [0.95, 1.05, 1.0]; g_ = 60.0; T = (v.z + math.sqrt(v.z ** 2 + 2 * g_ * (e.z + 0.6))) / g_
    for t in np.linspace(0, T, 19)[1:]: S.append(V3((e.x + v.x * t, e.y + v.y * t, e.z + v.z * t - g_ * t * t / 2))); R.append(1.0 * (9.5 / math.hypot(v.x, v.z - g_ * t)) ** 0.30 + 0.12 * (t / T) ** 4)
    P.tube(S, R, w, 12, vlen=16, caps=False); return P, [("Splash", tuple(S[-1]), 1.0)]
def water():
    n = 128; v, u = np.mgrid[0:n, 0:n] / n; k = 0.5 + 0.5 * np.sin(tau * (u * 3 + 0.3 * np.sin(tau * v))) * np.cos(tau * v); c = np.array([70., 150., 226.]) * (1 - k)[..., None] + np.array([226., 244., 255.]) * k[..., None]; return material("flow_stream", c, 0.12)
L = {"Church": church, "Church_Path": path, "Drawbridge": bridge, "Flower_Patch": flower, "Flower_Row": flower_row, "Tulip_Bed": tulips, "Fountain_Lady": lady}
for n, f in L.items():
    if ONLY and n not in ONLY.split(","): continue
    P, m = f(); o = P.build(40); G.export(o, P.name, m); objs.append(o); o.data.transform(Matrix.Translation((0, 0, float(os.environ.get("DOWN", "0")) - min(0, min(v.co.z for v in o.data.vertices)))))
t = os.environ.get("TURN"); G.group_sheet(objs, "stadt" if not ONLY else "probe", float(os.environ.get("WIDE", "560")), (2200, 1300) if not ONLY else (1700, 1000), ((0, 30),) if not t else ((0, 30), (int(t), 26)), samples=20, gap=18)
