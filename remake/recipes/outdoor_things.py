"""GARDEN, STONE AND DUNGEON PIECES.   python3 remake/tools/build_asset.py outdoor_things [ONLY=Name WIDE=120]
From the room editor's cut-outs (roomkit/elements.json groups outside / cave, garden.json, labyrinth.json).  Sizes = cells x 16, round things = drawn width / 2.83.
The round garden bush is massan_square/Shrub (the same plant), the pine massan_square/Pine."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G, homeprops as HP
from gameprop import Paint, material
from homeprops import Piece, tau
from joinery import plain, own, use, bricks, steel, iron, gold
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; objs = []; V3 = Vector; ONLY = os.environ.get("ONLY", "")
def done(P, marks=(), sharp=42): o = P.build(sharp); G.export(o, P.name, marks); objs.append(o)
def rock(P, name, c, moss=(74, 110, 56), much=0.35, seed=1, size=16, px=16, rough=0.95):
    def make():
        p = Paint(size, size, c, px, 0.13, seed); q = np.clip(p.noise(3.2) + p.noise(0.9) * 0.6 - 0.05, 0, 1); p.c *= (1 + 0.16 * p.noise(1.4))[..., None]; m = np.clip((p.noise(2.6) + p.noise(0.7) * 0.7 - 0.62 + much) * 2.2, 0, 1)[..., None]; p.c = p.c * (1 - m * 0.7) + np.array(moss, float) * m * 0.7 * (0.8 + 0.4 * q[..., None]); return material(name, p.c, rough)
    return own(P, name, make)
field = lambda P: rock(P, "field_stone", (136, 135, 128), (104, 104, 84), 0.10, 4)      # the grey of the stone stairs of Ryuma and Verla
granite = lambda P: rock(P, "granite", (168, 170, 168), (112, 112, 70), 0.12, 3)
mossy = lambda P: rock(P, "mossy", (112, 132, 134), (62, 112, 56), 0.42, 5)
old = lambda P: rock(P, "old_stone", (172, 170, 160), (96, 128, 50), 0.22, 7)
def earth(P): return own(P, "earth", lambda: material("earth", Paint(8, 8, (118, 74, 38), 20, 0.18, 9).c, 1.0))
def blade(P, base, d, L, w, slot, bend=0.5, n=5):     # one leaf, both sides
    d = V3(d).normalized(); s = d.cross(V3((0, 0, 1))); s = (s if s.length > 0.05 else V3((1, 0, 0))).normalized(); f = V3((d.x, d.y, 0)); rows = []
    for i in range(n + 1): t = i / n; ww = w * (0.55 + 0.9 * t) * (1 - t) ** 0.6 * 1.25 + 0.02; c = V3(base) + d * L * t + f * bend * L * t * t - V3((0, 0, 1)) * bend * 0.45 * L * t * t; up = d.cross(s).normalized(); rows.append([c - s * ww, c + up * ww * 0.35, c + s * ww])
    uv = [[(0.1 + 0.4 * j, i / n) for j in range(3)] for i in range(n + 1)]; P.grid(rows, uv, slot); P.grid(rows, uv, slot, True)
def well():
    """the well of Mercator: a dry, dark shaft one jumps into (user 2026-12-25: no bushes, no water), as wide as the hole in the map: 2 x 2 cells, the wall round it one cell"""
    P = Piece("Well_Square", 3); s = granite(P)
    for k in range(4):
        M = Matrix.Rotation(math.pi / 2 * k, 4, "Z"); bricks(P, -32, 28.4, 0, 12, -32, s, 2, 6, 3.6, None, M, seed=30 + k); bricks(P, -16.4, 16.4, -4, 12, 15.8, s, 3, 4, 3.0, None, M, seed=40 + k)
        for i in range(5): P.box(-32.2 + 11.3 * i + 0.1, -32.2 + 11.3 * (i + 1) - 0.1, -32.2, -24.2, 11.8, 16 + 0.15 * math.sin(i * 3 + k), 0.9, s, "x", 16, off=(i * 0.31, k * 0.17), M=M)
        for i in range(4): P.box(-24.0 + 10.0 * i + 0.1, -24.0 + 10.0 * (i + 1) - 0.1, -24.0, -16.0, 11.8, 16 + 0.15 * math.sin(i * 2 + k), 0.9, s, "x", 16, off=(i * 0.23, k * 0.4), M=M)
    dark = own(P, "well_dark", lambda: material("well_dark", Paint(8, 8, (6, 7, 9), 4, 0.0, 9).c, 1.0)); P.box(-16.6, 16.6, -16.6, 16.6, -5.0, -4.4, 0.05, dark); o = P.m("tan")      # so deep that one sees no ground
    P.tube([V3((0, 19.0, z)) for z in (3, 14, 26, 40)], [1.3, 1.25, 1.2, 1.1], P.m("orange"), 12, vlen=32); P.tube([V3((0, 20.4, 36.8)), V3((0, 9, 38.4)), V3((0, -4.5, 39.8))], [0.9, 1.0, 0.8], P.m("orange"), 10, vlen=32); P.tube([V3((0, 18.8, 28)), V3((0, 11.0, 37.8))], 0.6, P.m("orange"), 8, vlen=32); P.blob((0, 19, 40.6), 1.7, o, n=12, m=8)
    disc = Matrix.Translation((0, -3.6, 37.0)) @ Matrix.Rotation(math.pi / 2, 4, "Y"); P.lathe((0, 0, 0), [(0.02, -0.7), (2.0, -0.7), (1.5, 0), (2.0, 0.7), (0.02, 0.7)], iron(P), 18, M=disc); r = P.m("rope"); P.tube([V3((0, -5.2, 37)), V3((0, -5.3, 22)), V3((0, -5.3, -4))], 0.32, r, 6, vlen=5); P.tube([V3((0, -2.2, 37.6)), V3((0, 4, 30)), V3((0, 18, 20)), V3((0, 18.2, 18.5))], 0.3, r, 6, vlen=5)
    c = V3((24.4, 4, 16.1))      # the bucket stands on the wall
    for k in range(12): a = tau * k / 12; d = tau / 12 * 0.48; P.grid([[c + V3((R * math.cos(a + d * q), R * math.sin(a + d * q), z)) for q in (-1, 0, 1)] for z, R in ((0, 4.4), (4.5, 4.9), (9.4, 5.4))], [[(k * 0.21 % 0.8 + 0.05 * j, z / 16) for j in range(3)] for z in (0, 4.5, 9.4)], P.m("tan" if k % 2 else "orange"))
    P.lathe(c, [(5.45, 9.4), (5.0, 9.5), (4.6, 5), (4.2, 1.0), (0.02, 0.9)], P.m("dark"), 24)
    for z, R in ((2.0, 4.72), (7.4, 5.3)): P.lathe(c, [(R - 0.1, z - 0.6), (R + 0.2, z - 0.5), (R + 0.2, z + 0.5), (R - 0.1, z + 0.6)], iron(P), 24)
    P.tube([c + V3((5.5 * math.cos(a), 0, 9.2 + 4.6 * math.sin(a))) for a in np.linspace(0, math.pi, 13)], 0.35, iron(P), 6); return P
def well_round():
    P = Piece("Well_Round", 5); s = granite(P); n = 14
    for j in range(2):
        for k in range(n): a0 = tau * (k + 0.5 * j) / n; M = Matrix.Rotation(a0, 4, "Z"); w = 15.4 * tau / n / 2 - 0.12; P.box(11.4, 15.9 + 0.2 * math.sin(k * 2.7 + j), -w, w, 4.6 * j + 0.05, 4.6 * (j + 1) - 0.05, 0.9, s, "y", 12, off=(k * 0.17, j * 0.4), M=M)
    P.lathe((0, 0, 0), [(11.8, 9.0), (11.8, 0.4), (0.02, 0.4)], P.m("shade"), 28); P.lathe((0, 0, 0), [(11.7, 3.6), (0.02, 3.6)][::1], plain(P, "well_water", (40, 74, 96), 0.08, 0, 0.05, 11), 28); return P
def flower(P, x, y, z, h, c, r=1.0, seed=0):          # small blossom: five petals and a heart
    k = plain(P, "petal_" + c[0], c[1], 0.7, 0, 0.08, 21); g = P.m("green")
    if h > 0.6: P.tube([V3((x, y, z)), V3((x + 0.2 * math.sin(seed), y, z + h))], 0.16, g, 5, caps=False)
    P.lathe((x, y, z + h), [(0.1, -0.2), (0.7 * r, 0.05), (1.25 * r, 0.45), (0.45 * r, 0.32)], k, 10, wob=lambda a, q: 0.26 * math.cos(5 * a + seed) * (q > 0)); P.lathe((x, y, z + h), [(0.5 * r, 0.25), (0.4 * r, 0.62), (0.02, 0.72)], P.m("yellow"), 6)
def planter():
    P = Piece("Planter", 7); s = granite(P); W = 80; bricks(P, -W / 2, W / 2, 0, 13.4, -8, s, 1, 5, 2.6, seed=8); bricks(P, -W / 2, W / 2, 0, 13.4, -8, s, 1, 5, 2.6, None, Matrix.Rotation(math.pi, 4, "Z"), seed=9)
    for sg in (-1, 1): a, b = sorted((sg * W / 2, sg * (W / 2 - 2.6))); P.box(a, b, -5.3, 5.3, 0, 13.4, 0.6, s, "y", 16); a, b = sorted((sg * (W / 2 + 0.3), sg * (W / 2 - 3.0))); P.box(a, b, -8.3, 8.3, 13.2, 16, 0.7, s, "y", 16)
    for y in (-8.3, 5.4): P.box(-W / 2 + 3.1, W / 2 - 3.1, y, y + 2.9, 13.2, 16, 0.7, s, "x", 16)
    P.box(-W / 2 + 2.6, W / 2 - 2.6, -5.4, 5.4, 9, 14.6, 0.3, earth(P)); g = np.random.default_rng(3); lf = P.m("green")
    for k in range(85): x, y = g.uniform(-35.5, 35.5), g.uniform(-4.4, 4.4); a = g.uniform(0, tau); blade(P, (x, y, 14.5), (math.cos(a), math.sin(a), 1.1), g.uniform(1.8, 2.9), 0.55, lf, 0.4, 3)
    for k in range(82): x, y = -35 + 70 * (k + g.uniform(0.1, 0.9)) / 82, (-3.6, 0.2, 3.7)[k % 3] + g.uniform(-0.9, 0.9); flower(P, x, y, 14.5, g.uniform(1.4, 2.8), (("orange", (238, 128, 28)), ("yellow", (244, 204, 60)), ("red", (212, 44, 30)))[int(g.integers(3))], g.uniform(0.95, 1.25), k)
    return P
def tulips():
    P = Piece("Tulip_Row", 9); g = np.random.default_rng(5); e = earth(P); n, m = 24, 6; P.grid([[V3((-24 + 48 * i / n, -6.5 + 13 * j / m, (1.5 + 0.3 * math.sin(i * 1.7 + j)) * math.sin(math.pi * j / m) ** 0.5 * min(1, 3.0 * min(i, n - i) / n + 0.0))) for i in range(n + 1)] for j in range(m + 1)], [[(i / 4, j / 4) for i in range(n + 1)] for j in range(m + 1)], e); lf = plain(P, "tulip_leaf", (40, 150, 62), 0.6, 0, 0.10, 22)
    for k in range(9):
        x = -20.5 + 5.1 * k; y = (-1.6, 1.8, 0.0)[k % 3]; h = g.uniform(9.5, 12.5); c = (("orange", (240, 104, 32)), ("yellow", (246, 206, 56)), ("skyblue", (150, 196, 250)), ("red", (214, 36, 28)))[(k * 3 + k // 3) % 4]; s = plain(P, "tulip_" + c[0], c[1], 0.55, 0, 0.08, 23); t = V3((x + g.uniform(-0.8, 0.8), y + g.uniform(-0.5, 0.5), h)); P.tube([V3((x, y, 1.0)), V3((x, y, h * 0.5)), t], [0.42, 0.36, 0.34], lf, 6)
        P.lathe(t, [(0.02, -0.2), (1.1, 0.1), (1.75, 1.3), (1.75, 2.5), (1.25, 3.5), (1.05, 3.0), (0.02, 1.2)], s, 12, wob=lambda a, z: 0.16 * abs(math.cos(1.5 * a)) * (z > 2.0) - 0.02)
        for j in range(3): a = tau * j / 3 + k; P.blob(t + V3((0.85 * math.cos(a), 0.85 * math.sin(a), 2.5)), 1.05, s, (0.85, 0.85, 1.55), 8, 6)
        for j in range(3): a = tau * j / 3 + k * 0.8; blade(P, (x, y, 1.0), (0.42 * math.cos(a), 0.42 * math.sin(a), 1), g.uniform(6.5, 8.5), 1.0, lf, 0.28, 5)
    return P
def dog_house():
    P = Piece("Dog_House", 11); W, D = 16, 16; R = 7.4; zc = 7.0; o = P.m("tan")
    for sg in (-1, 1): [P.board(sg * 7.4 - 0.55, sg * 7.4 + 0.55, -7.6 + 3.04 * i + 0.04, -7.6 + 3.04 * (i + 1) - 0.04, 0, zc + 0.6, "tan", "z", 0.25) for i in range(5)]
    P.grid([[V3((x, 7.2, z)) for x in (-7, 7)] for z in (0, zc)], [[(0, 0), (.4, 0)], [(0, .3), (.4, .3)]], P.m("dark"), True); P.box(-6.9, 6.9, 6.4, 7.4, 0, zc, 0.1, P.m("dark")); F = [V3((R * math.cos(a), 6.6, zc + R * math.sin(a))) for a in np.linspace(0, math.pi, 13)]; P.face(F[::-1], [(p.x / 32 + .5, p.z / 32) for p in F[::-1]], P.m("dark")); P.face([p + V3((0, 0.9, 0)) for p in F], [(p.x / 32 + .5, p.z / 32) for p in F], P.m("tan"))
    red = own(P, "red_boards", lambda: G.wood("red_boards", (190, 34, 22), 4, 27, 256, 0.7, 0.8)); n = 7
    for k in range(n): a = math.pi * (k + 0.5) / n; M = Matrix.Translation(((R + 0.7) * math.cos(a), 0, zc + (R + 0.7) * math.sin(a))) @ Matrix.Rotation(math.pi / 2 - a, 4, "Y"); w = (R + 1.4) * math.pi / n / 2; P.board(-w + 0.04, w - 0.04, -8.3, 8.1, -0.65, 0.75, "red_boards", "y", 0.35, M=M)
    P.tube([V3(((R - 0.1) * math.cos(a), -7.9, zc + (R - 0.1) * math.sin(a))) for a in np.linspace(0, math.pi, 15)], 0.6, o, 8, vlen=32); P.board(-7.0, 7.0, -7.4, 6.6, 0, 0.8, "dark", "y", 0.2); return P
def reeds():
    P = Piece("Reed_Tuft", 13); g = np.random.default_rng(7); L = [plain(P, "reed_%d" % i, c, 0.75, 0, 0.12, 24 + i) for i, c in enumerate(((36, 122, 52), (70, 162, 66), (24, 84, 48)))]
    for k in range(95): a = g.uniform(0, tau); r = 6.2 * g.random() ** 0.6; out = r / 6.2; blade(P, (r * math.cos(a), r * math.sin(a), 0), (0.42 * out * math.cos(a), 0.42 * out * math.sin(a), 1), g.uniform(10, 18) * (1 - 0.25 * out), g.uniform(0.35, 0.6), L[int(g.integers(3))], 0.12 + 0.35 * out, 4)
    return P
def log(P, a, b, r, slot="log", caps=True):
    a, b = V3(a), V3(b); P.tube([a.lerp(b, t) for t in (0, 0.35, 0.7, 1)], [r, r * 1.03, r * 0.98, r], P.m(slot), 14, vlen=32, caps=False); d = (b - a).normalized(); q = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    if caps:
        for c, s in ((a, -1), (b, 1)): P.lathe((0, 0, 0), [(r, 0), (r * 0.82, 0.3), (0.02, 0.4)], P.m("endgrain"), 14, M=Matrix.Translation(c) @ q @ (Matrix.Rotation(math.pi, 4, "X") if s < 0 else Matrix.Identity(4)))
def log_shed():
    P = Piece("Log_Store", 15); W, D, H = 64, 48, 18
    for x in (-29.5, -10, 10, 29.5):
        for y in (-21.5, 21.5): log(P, (x, y, 0), (x, y, H), 1.9, "tan")
    for x in (-29.5, 29.5): log(P, (x, 0, 0), (x, 0, H), 1.9, "tan")
    for z in (2.4, 6.6, 10.8, 15.0):
        for y in (-20.4, 20.4): log(P, (-28, y, z), (28, y, z), 1.9, "dark", False)
        for x in (-28.4, 28.4): log(P, (x, -20, z), (x, 20, z), 1.9, "dark", False)
    P.box(-27, 27, -19, 19, 0, 16, 0.1, P.m("shade")); n = 8
    for k in range(n): x = -30 + 60 * k / (n - 1); log(P, (x, -25.5, H + 3.4), (x, 25.5, H + 3.4), 4.2)
    for y in (-21.5, 21.5):
        for k in range(n): x = -30 + 60 * k / (n - 1); P.tube([V3((x + 4.35 * math.cos(a), y, H + 3.4 + 4.35 * math.sin(a))) for a in np.linspace(-0.3, math.pi + 0.3, 12)], 0.45, P.m("darkstone"), 6)
    return P
def jetty():
    P = Piece("Jetty_Logs", 17)
    for x in (-9, 9): log(P, (x, 5.5, 0), (x, 5.5, 5.6), 1.3, "tan"); log(P, (x, -5.5, 0), (x, -5.5, 5.6), 1.3, "tan"); log(P, (x, -7.6, 5.6), (x, 7.6, 5.6), 1.0, "dark")
    for k in range(5): x = -12.8 + 6.4 * k; log(P, (x, -8.6 + 0.4 * (k % 2), 8.8), (x, 8.4 + 0.4 * (k % 2), 8.8), 3.15, "log" if k % 2 else "tan")
    return P
def cobbles(P, O, U, V, w, h, size=6.2, seed=1, high=.75):
    """a face of w x h laid with single field stones (corner O, along U and V, looking along U x V): cells of scattered points, each a rounded stone of its own, dark joints between them as in the drawing"""
    g = np.random.default_rng(seed); O, U, V = V3(O), V3(U), V3(V); N = U.cross(V); nu, nv = max(1, round(w / size)), max(1, round(h / (size * .86))); pts = []
    for j in range(-1, nv + 1):
        for i in range(-1, nu + 1): pts.append(((i + .5 + (.25 if j % 2 else -.25) + g.uniform(-.24, .24)) * w / nu, (j + .5 + g.uniform(-.22, .22)) * h / nv))
    tint = [rock(P, n, c, (104, 104, 78), .05, 60 + k) for k, (n, c) in enumerate((("cobble_light", (148, 148, 142)), ("cobble_mid", (126, 126, 120)), ("cobble_dark", (104, 104, 97))))]
    for k, (px, py) in enumerate(pts):
        poly = [(0, 0), (w, 0), (w, h), (0, h)]
        for m, (qx, qy) in enumerate(pts):
            if m == k: continue
            nx, ny = qx - px, qy - py; lim = (qx * qx + qy * qy - px * px - py * py) / 2; out = []
            for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
                d0, d1 = nx * x0 + ny * y0 - lim, nx * x1 + ny * y1 - lim
                if d0 <= 0: out.append((x0, y0))
                if d0 * d1 < 0: t = d0 / (d0 - d1); out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
            poly = out
            if len(poly) < 3: break
        if len(poly) < 3: continue
        cx, cy = sum(x for x, _ in poly) / len(poly), sum(y for _, y in poly) / len(poly); area = abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))) / 2
        if area < 3: continue
        # the corners cut off: a worn stone, no tile
        poly = [q for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]) for q in ((x0 * .84 + x1 * .16, y0 * .84 + y1 * .16), (x0 * .16 + x1 * .84, y0 * .16 + y1 * .84))]
        r = math.sqrt(area / math.pi); top = high * g.uniform(.8, 1.15); rows, uv = [], []; ou, ov = g.uniform(0, 1, 2)
        for f, z in ((1 - .20 / r, -.8), (1 - .24 / r, .30 * top), (1 - .60 / r, .80 * top), (1 - 1.15 / r, top), (.02, 1.06 * top)):
            f = max(f, .02); q = [(cx + (x - cx) * f, cy + (y - cy) * f) for x, y in poly]; q.append(q[0]); rows.append([O + U * x + V * y + N * z for x, y in q]); uv.append([(ou + x / 16, ov + y / 16) for x, y in q])
        P.grid(rows, uv, tint[int(g.choice(3, p=(.4, .4, .2)))])
def stone_step(name="Stone_Step", right=16.6, foot=-3.5):      # one step of the stone stairs of Ryuma and Verla, all of stone down to the ground: 32 wide, riser to the south standing 5 before its cell so that the slanted earth behind it stays hidden; top 16, origin = middle of the cell, foot 0 (2027-01-01, second try: the first looked like slabs on earth)
    """Stone_Step_Edge: the east side stands free over a drop (the long stairs of Ryuma): it ends where the lawn is seen to end, 1.3 before the cell, and on its height, nothing hangs over the edge of the cliff (user 2027-01-01)"""
    P = Piece(name, 31); W, F, B, T = 16.6, -12.6, 8.0, 15.5
    joint = own(P, "joint_dark", lambda: material("joint_dark", Paint(8, 8, (74, 72, 54), 12, .12, 8).c, 1.0)); P.box(-W, right, F, B, foot - .1, T, .3, joint)
    cobbles(P, (-W, F, T), (1, 0, 0), (0, 1, 0), W + right, B - F, 7.2, 71)
    cobbles(P, (-W, F, foot), (1, 0, 0), (0, 0, 1), W + right, T - foot, 7.0, 72)
    cobbles(P, (right, F, foot), (0, 1, 0), (0, 0, 1), B - F, T - foot, 7.0, 73)
    cobbles(P, (-W, B, foot), (0, -1, 0), (0, 0, 1), B - F, T - foot, 7.0, 74)
    return P
def pit_rim():      # the square hole of room 529: a rim of field stones level with the lawn round 2 x 2 cells, walls of stone going down into the dark (2027-01-01); origin = middle, lawn = 0
    P = Piece("Pit_Rim", 37); s = field(P); g = np.random.default_rng(37)
    for k in range(4):
        M = Matrix.Rotation(math.pi / 2 * k, 4, "Z"); bricks(P, -16.2, 16.2, -32, -2.4, 15.4, s, 5, 4, 3.0, None, M, seed=50 + k)
        for i in range(5): P.box(-28.6 + 8.9 * i + .1, -28.6 + 8.9 * (i + 1) - .1, -28.6 + g.uniform(-.8, .8), -22.2, -3, .7 + .2 * math.sin(i * 3 + k), .9, s, "x", 16, off=(i * .31, k * .17), M=M)
        for i in range(4): P.box(-22.0 + 9.4 * i + .1, -22.0 + 9.4 * (i + 1) - .1, -22.0, -15.4, -3.6, .9 + .2 * math.sin(i * 2 + k), .9, s, "x", 16, off=(i * .23, k * .4), M=M)
    dark = own(P, "well_dark", lambda: material("well_dark", Paint(8, 8, (6, 7, 9), 4, 0.0, 9).c, 1.0)); P.box(-16.6, 16.6, -16.6, 16.6, -31.6, -31.0, .05, dark)
    return P
def bridge_short():      # the small bridge of Ryuma at the end of the dam: the Log_Bridge of outdoor_ground.py over a cut one cell wide (same logs, beams and colours; user 2027-01-01: 'ueberall anders haben wir Bruecken anders dargestellt'); origin = middle, top z 0, way along y
    B = Piece("Log_Bridge_Short", 5); s = own(B, "bridge_log", lambda: G.wood("bridge_log", (176, 122, 52), 3, 61, 512, .8, 1.1))
    def end():
        p = Paint(8, 8, (214, 166, 92), 20, .09, 62); q = np.hypot(p.x - 4.1, p.y - 3.9); p.c *= (1 + .11 * np.sin(q * 7.5 + .7 * p.noise(2.0)))[..., None]; p.fill(-(q - 3.4), (118, 78, 36), .3, .9); return material("bridge_end", p.c, .9)
    e = own(B, "bridge_end", end)
    def trunk(a, b, q, seg=14):
        a, b = V3(a), V3(b); t = (b - a).normalized(); u = t.orthogonal().normalized(); w = t.cross(u); L = (b - a).length; ph = B.rng.uniform(0, 1); ring = lambda c, k: [c + (u * math.cos(tau * i / seg) + w * math.sin(tau * i / seg)) * k for i in range(seg + 1)]
        R = [ring(a, q - .5), ring(a + t * .6, q), ring(a + t * L / 2, q * 1.03), ring(b - t * .6, q), ring(b, q - .5)]; B.grid(R, [[(i / seg, ph + v / 32) for i in range(seg + 1)] for v in (0, .6, L / 2, L - .6, L)], s); uv = [(.5 + .46 * math.cos(tau * i / seg), .5 + .46 * math.sin(tau * i / seg)) for i in range(seg)]; B.face(R[0][:seg][::-1], uv[::-1], e); B.face(R[4][:seg], uv, e)
    for y in (-5.5, 5.5): trunk((-18.5, y, -9.0), (18.5, y, -9.0), 2.3, 12)
    for i in range(5): x = -12.8 + 6.4 * i; j = B.rng.uniform(-1.2, 1.2, 2); q = 3.35 + B.rng.uniform(-.15, .12); trunk((x, -17.5 + j[0], -q + .2), (x, 17.5 + j[1], -q + .2), q)
    return B
def lump(P, slot, W, D, H, r=1.6, n=9, bump=0.35, seed=1, cuts=()):      # a block with worn faces: a cube grid pushed in and out a little
    g = np.random.default_rng(seed); K = [(g.normal(size=3) * 0.5, g.uniform(0, 6.28)) for _ in range(7)]; f = lambda p: bump * sum(math.sin(p.x * q[0] + p.y * q[1] + p.z * q[2] + a) for q, a in K) / 2.6
    def surf(p):
        q = V3((max(-W / 2 + r, min(W / 2 - r, p.x)), max(-D / 2 + r, min(D / 2 - r, p.y)), max(r, min(H - r, p.z)))); d = (p - q); e = q + d.normalized() * r if d.length > 1e-6 else p; dirn = d.normalized() if d.length > 1e-6 else V3((0, 0, 1)); k = f(e)
        for ax, lo, hi, deep in cuts:
            v = e.z if ax == "z" else e.x if abs(dirn.x) < 0.7 else e.y
            if lo < v < hi: k -= deep
        e = e + dirn * k; e.z = max(0, e.z); return e
    for ax in range(3):
        for s in (0, 1):
            if ax == 2 and s == 0: continue
            b, c = [k for k in range(3) if k != ax]; S = (W, D, H); rows = []; uv = []; m = max(5, round(n * S[c] / 16)); l = max(5, round(n * S[b] / 16)); O = V3((-W / 2, -D / 2, 0))
            for i in range(m + 1):
                row = []; u = []
                for j in range(l + 1): p = [0, 0, 0]; p[ax] = S[ax] * s; p[b] = S[b] * j / l; p[c] = S[c] * i / m; v = V3(p) + O; row.append(surf(v)); u.append((p[b] / 16 + 0.37 * ax, p[c] / 16 + 0.21 * s))
                rows.append(row); uv.append(u)
            P.grid(rows, uv, slot, (s == 1) == (ax == 1))
def stone_block(): P = Piece("Granite_Block", 19); lump(P, granite(P), 16, 16, 16, 1.5, 11, 0.4, 3); return P
def stone_cube():
    P = Piece("Mossy_Cube", 21); lump(P, mossy(P), 16, 16, 15.4, 1.7, 11, 0.55, 5); g = np.random.default_rng(9); s = P.m("green"); d = plain(P, "reed_0", (36, 122, 52), 0.75, 0, 0.12, 24)
    for k in range(64): a = g.uniform(0, tau); q = 8.0 / max(abs(math.cos(a)), abs(math.sin(a))); blade(P, ((q + 0.4) * math.cos(a), (q + 0.4) * math.sin(a), 0), (0.7 * math.cos(a), 0.7 * math.sin(a), 1), g.uniform(1.8, 3.8), 0.35, s if k % 2 else d, 0.4, 3)
    return P
def stone_face():       # hollow head of the swamp: a dome with a dark mouth-like opening, a thick foot
    P = Piece("Stone_Face", 23); s = mossy(P); n, m = 44, 26; H = 33.0; prof = lambda t: (10.6 - 2.4 * min(1, t / 0.2) if t < 0.2 else 8.2 if t < 0.62 else 8.2 * math.sqrt(max(0, 1 - ((t - 0.62) / 0.38) ** 2))); g = np.random.default_rng(4); K = [(g.integers(1, 6), g.uniform(3, 14), g.uniform(0, 6.28)) for _ in range(8)]; rows = []; uv = []
    for i in range(m + 1):
        t = i / m; row = []
        for j in range(n + 1):
            a = tau * (j % n) / n; r = prof(t) * (1 + 0.022 * sum(math.sin(k * a + q * t + f) for k, q, f in K) / 1.6); fr = math.cos(a + math.pi / 2); z = H * t * (1 if t < 0.62 else 1)
            hole = max(0, min(1, (1 - math.hypot((a + math.pi / 2 + math.pi) % tau - math.pi, 0) / 0.62) * 4)) * max(0, min(1, (1 - abs(t - 0.44) / 0.17) * 4)) if fr > 0 else 0; brow = 0.9 * math.exp(-((t - 0.64) / 0.035) ** 2) * max(0, fr) ** 2; r = r * (1 - 0.52 * hole) + brow; row.append(V3((r * math.cos(a), r * math.sin(a), z)))
        rows.append(row); uv.append([(j / n * 4, t * 2.2) for j in range(n + 1)])
    P.grid(rows, uv, s); d = P.m("shade"); P.blob((0, -2.5, H * 0.44), 1.0, d, (3.5, 2.9, 5.3), 18, 12); e = plain(P, "reed_0", (36, 122, 52), 0.75, 0, 0.12, 24)
    for k in range(34): a = g.uniform(0, tau); blade(P, (10.8 * math.cos(a), 10.8 * math.sin(a), 0), (0.7 * math.cos(a), 0.7 * math.sin(a), 1), g.uniform(1.6, 3.4), 0.35, e, 0.4, 3)
    return P
def pillar():
    P = Piece("Shrine_Pillar", 25); s = old(P); P.lathe((0, 0, 0), [(9.4, 0), (9.9, 0.8), (9.6, 3.0), (8.0, 5.4), (7.4, 6.4), (7.6, 7.2), (6.4, 8.4), (6.0, 9.6)], s, 32, wob=lambda a, z: 0.02 * math.cos(8 * a) * (z < 6)); P.lathe((0, 0, 0), [(6.0, 9.4), (5.6, 11), (5.4, 24), (5.2, 37), (5.6, 38.2)], s, 48, wob=lambda a, z: -0.05 * abs(math.cos(6 * a)) ** 3); P.lathe((0, 0, 0), [(5.6, 38.0), (6.4, 38.8), (6.2, 39.8), (5.6, 40.4), (5.8, 41.4)], s, 32)
    q = lambda k, z: [V3((k * x, k * y, z)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]; P.grid([q(4.6, 41.0), q(6.2, 43.4), q(8.0, 46.0), q(8.2, 48.2), q(7.6, 49.0), q(5.2, 49.0), q(4.6, 47.4)], [[(i / 2, z / 8) for i in range(5)] for z in range(7)], s); P.face(q(4.6, 47.4)[:4], [(0, 0), (.6, 0), (.6, .6), (0, .6)], s); return P
def carved(P, name, base, dark, light, seed, kind="dash"):    # face of the carved slabs: rows of short grooves between light lines
    def make():
        p = Paint(16, 8, base, 20, 0.10, seed)
        for y in (0.5, 7.5): p.fill(np.abs(p.y - y) - 0.45, light, 0.10, 0.85)
        if kind == "dash":
            for y0 in (2.3, 5.2):
                for i in range(12): p.fill(p.rect(0.35 + i * 1.333, y0 - 0.85, 0.35 + i * 1.333 + 0.62, y0 + 0.85, 0.2), dark, 0.10)
            p.fill(np.abs(p.y - 3.75) - 0.14, light, 0.08, 0.7)
        else:
            for i in range(4): c = 2 + 4 * i; p.fill(np.abs(p.disc(c, 4, 1.9)) - 0.3, light, 0.08); p.fill(np.abs(p.disc(c, 4, 1.0)) - 0.3, dark, 0.08); p.fill(p.disc(c, 4, 0.35), light, 0.08)
        return material(name, p.c, 0.9)
    return own(P, name, make)
def slab_top(P, name, base, light, moss, seed):
    def make(): p = Paint(16, 16, base, 16, 0.12, seed); m = np.clip((p.noise(2.0) + p.noise(0.7) * 0.6 - 0.2) * 2, 0, 1)[..., None] * (p.rect(3.4, 3.4, 12.6, 12.6) < 0)[..., None]; p.c = p.c * (1 - m * 0.6) + np.array(moss, float) * m * 0.6; p.fill(np.abs(p.rect(1.6, 1.6, 14.4, 14.4)) - 0.4, light, 0.10); return material(name, p.c, 0.92)
    return own(P, name, make)
def layers(P, W, D, H, n, side, top, body, inset=0.35):
    h = H / n
    for k in range(n):
        i = inset * (k % 2); x, y = W / 2 - 0.15 - i, D / 2 - 0.15 - i; P.box(-x, x, -y, y, h * k + 0.05, h * (k + 1) - 0.05, 0.55, body, "x", 16)
        for t in range(4):
            M = Matrix.Rotation(math.pi / 2 * t, 4, "Z"); a, d = (x, y) if t % 2 == 0 else (y, x); q = [V3((-a + 0.6, -d - 0.02, h * k + 0.6)), V3((a - 0.6, -d - 0.02, h * k + 0.6)), V3((a - 0.6, -d - 0.02, h * (k + 1) - 0.6)), V3((-a + 0.6, -d - 0.02, h * (k + 1) - 0.6))]; P.face([M @ v for v in q], [(0, 0), (a / 8, 0), (a / 8, 1), (0, 1)], side)
    x, y = W / 2 - 0.8, D / 2 - 0.8; nx, ny = round(W / 16), round(D / 16)
    for i in range(nx):
        for j in range(ny): a, b, c, d = -x + 2 * x * i / nx, -x + 2 * x * (i + 1) / nx, -y + 2 * y * j / ny, -y + 2 * y * (j + 1) / ny; P.face([V3((a, c, H + 0.0)), V3((b, c, H + 0.0)), V3((b, d, H + 0.0)), V3((a, d, H + 0.0))], [(0, 0), (1, 0), (1, 1), (0, 1)], top)
GREY = ((122, 124, 128), (40, 40, 44), (214, 216, 216))
def stack(name, W, D, H, n): P = Piece(name, 27); layers(P, W, D, H, n, carved(P, "slab_side", GREY[0], GREY[1], GREY[2], 41), slab_top(P, "slab_top", GREY[0], GREY[2], (66, 110, 52), 42), rock(P, "slab_body", GREY[0], (66, 110, 52), 0.08, 43)); return P
def pier():
    P = Piece("Carved_Pier", 29); b = rock(P, "pier_body", (146, 146, 104), (84, 84, 48), 0.25, 44); s1 = carved(P, "pier_scroll", (146, 146, 104), (62, 62, 32), (214, 214, 176), 45, "scroll"); s2 = carved(P, "pier_dash", (146, 146, 104), (62, 62, 32), (214, 214, 176), 46); t = slab_top(P, "pier_top", (164, 164, 122), (222, 222, 186), (128, 128, 84), 47)
    for z0, z1, w, s in ((0, 3, 8.0, None), (3, 11, 7.2, s2), (11, 14, 7.8, None), (14, 22, 7.2, s2), (22, 24.4, 7.8, None), (24.4, 30.4, 7.3, s1), (30.4, 33, 8.0, None)):
        P.box(-w, w, -w, w, z0, z1, 0.6, b, "x", 16)
        for k in range(4):
            if s is not None: M = Matrix.Rotation(math.pi / 2 * k, 4, "Z"); P.face([M @ V3(q) for q in ((-w + 0.5, -w - 0.02, z0 + 0.2), (w - 0.5, -w - 0.02, z0 + 0.2), (w - 0.5, -w - 0.02, z1 - 0.2), (-w + 0.5, -w - 0.02, z1 - 0.2))], [(0, 0), (1, 0), (1, 1), (0, 1)], s)
    P.face([V3((-7.2, -7.2, 33.02)), V3((7.2, -7.2, 33.02)), V3((7.2, 7.2, 33.02)), V3((-7.2, 7.2, 33.02))], [(0, 0), (1, 0), (1, 1), (0, 1)], t); return P
def podium():
    P = Piece("Palace_Podium", 31); b = rock(P, "podium_body", (62, 64, 58), (60, 86, 30), 0.35, 48); P.box(-24, 24, -24, 24, 0, 2.6, 0.7, b, "x"); P.box(-23.2, 23.2, -23.2, 23.2, 2.4, 13.4, 0.5, b, "x"); P.box(-24, 24, -24, 24, 13.2, 16, 0.8, b, "x")
    def side():
        p = Paint(48, 12, (64, 68, 58), 10, 0.14, 49); p.fill(p.y - 3.2 - 0.5 * np.sin(p.x * 0.8), (132, 78, 22), 0.5, 0.75)
        for i in range(12): p.fill(np.abs(p.rect(0.6 + 4 * i, 4.6, 3.4 + 4 * i, 10.8, 0.3)) - 0.22, (120, 122, 112), 0.12); p.fill(p.rect(1.4 + 4 * i, 5.4, 2.6 + 4 * i, 10.0, 0.2), (30, 32, 28), 0.12)
        return material("podium_side", p.c, 0.9)
    s = own(P, "podium_side", side)
    for k in range(4): M = Matrix.Rotation(math.pi / 2 * k, 4, "Z"); P.face([M @ V3(q) for q in ((-22.8, -23.24, 2.7), (22.8, -23.24, 2.7), (22.8, -23.24, 13.2), (-22.8, -23.24, 13.2))], [(0, 0), (1, 0), (1, 1), (0, 1)], s)
    def top():
        p = Paint(46, 46, (58, 72, 42), 11, 0.12, 50); c = 23; m = np.maximum(np.abs(p.x - c), np.abs(p.y - c)); gold_ = (206, 164, 56)
        for r in (21.4, 18.6, 15.8): p.fill(np.abs(m - r) - 0.42, gold_, 0.15); p.c = np.where(((np.abs(m - r + 1.4) < 0.6) & (np.sin(p.x * 3.1) * np.sin(p.y * 3.1) > 0))[..., None], np.array(gold_) * 0.8, p.c)
        d = np.abs(p.x - c) + np.abs(p.y - c); p.fill(d - 17.5, (84, 84, 98), 0.3); p.fill(np.abs(d - 14.5) - 0.6, (140, 140, 156), 0.2); p.fill(d - 10.6, (150, 148, 172), 0.2); p.fill(np.abs(d - 10.6) - 0.4, (226, 226, 236), 0.15)
        for a, b in (((-6, 0), (6, 0)), ((0, -6), (0, 6))): p.fill(p.line([(c + a[0], c + a[1]), (c + b[0], c + b[1])], 1.8), (186, 22, 20), 0.12)
        for a in ((-6, 0), (6, 0), (0, -6), (0, 6)): p.fill(p.rect(c + a[0] - (0.9 if a[0] else 2.2), c + a[1] - (0.9 if a[1] else 2.2), c + a[0] + (0.9 if a[0] else 2.2), c + a[1] + (0.9 if a[1] else 2.2)), (186, 22, 20), 0.12)
        return material("podium_top", p.c, 0.7)
    P.face([V3((-23, -23, 16.02)), V3((23, -23, 16.02)), V3((23, 23, 16.02)), V3((-23, 23, 16.02))], [(0, 0), (1, 0), (1, 1), (0, 1)], own(P, "podium_top", top)); P.lathe((0, 0, 16), [(1.7, 0), (1.5, 0.7), (0.8, 1.2), (0.02, 1.4)], plain(P, "podium_gem", (250, 120, 90), 0.15, 0, 0.05, 51, ((255, 90, 60), 0.6)), 14); return P
def ice(P):
    def make(): n = 256; v, u = np.mgrid[0:n, 0:n] / n; w = np.sin((u + v) * tau * 2 + 1.5 * np.sin(v * 7)) * 0.5 + 0.5; c = np.array([52., 98., 214.]) * (0.85 + 0.3 * w[..., None]) + np.array([60., 70., 40.]) * (w[..., None] ** 6); return material("ice_blue", c, 0.10)
    if "ice_blue" not in P.names:
        s = own(P, "ice_blue", make); import joinery; b = joinery._m["ice_blue"].node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (0.04, 0.12, 0.6, 1); b.inputs["Emission Strength"].default_value = 0.25; return s
    return P.names.index("ice_blue")
def crystal_block(name, H, ball=None):
    P = Piece(name, 33); s = ice(P); e = plain(P, "ice_edge", (206, 226, 250), 0.15, 0, 0.03, 52); w = 7.9
    if ball is None:      # open on top
        for k in range(4): M = Matrix.Rotation(math.pi / 2 * k, 4, "Z"); P.box(-w, w - 2.2, -w, -w + 2.2, 0, H, 0.5, s, "z", 16, M=M)
        P.box(-w + 2, w - 2, -w + 2, w - 2, 0, 3.0, 0.1, s)
    else: P.box(-w, w, -w, w, 0, H, 0.7, s, "z", 16)
    for k in range(4):
        M = Matrix.Rotation(math.pi / 2 * k, 4, "Z"); P.tube([M @ V3((-w + 0.3, -w + 0.3, 0.4)), M @ V3((-w + 0.3, -w + 0.3, H - 0.4))], 0.42, e, 7); P.tube([M @ V3((-w + 0.3, -w + 0.3, H - 0.3)), M @ V3((w - 0.3, -w + 0.3, H - 0.3))], 0.42, e, 7)
    if ball: P.lathe((0, 0, H), [(5.6, -0.1), (5.4, 0.5), (4.6, 0.7), (4.4, 0.2)], plain(P, "ball_ring", (48, 50, 74), 0.3, 0.3, 0.05, 53), 26); P.blob((0, 0, H + 2.2), 4.5, plain(P, "ball_" + ball[0], ball[1], 0.06, 0.1, 0.05, 54), n=26, m=18)
    if H > 30:
        for z in (H * 0.42, H * 0.58): P.tube([V3((w + 0.05, y, z)) for y in (-w, w)], 0.3, plain(P, "ice_dark", (18, 34, 110), 0.3, 0, 0.05, 55), 6)
    return P
def light_pillar():
    P = Piece("Light_Pillar", 35); d = plain(P, "lp_dark", (22, 62, 96), 0.35, 0.2, 0.08, 56); v = plain(P, "lp_violet", (124, 78, 210), 0.3, 0.1, 0.06, 57); t = plain(P, "lp_teal", (112, 190, 160), 0.35, 0, 0.08, 58); g = plain(P, "lp_glow", (200, 236, 255), 0.4, 0, 0.02, 59, ((120, 190, 255), 1.7)); P.box(-7.9, 7.9, -7.9, 7.9, 0, 4.4, 0.8, d, "x"); P.box(-7.0, 7.0, -7.0, 7.0, 4.2, 6.0, 0.6, v, "x"); P.lathe((0, 0, 0), [(7.0, 5.8), (6.4, 7.0), (4.6, 7.6), (4.2, 9.0)], t, 32); H = 118
    P.lathe((0, 0, 0), [(2.5, 7.5), (2.5, H)], g, 20)
    for k in range(8): a = tau * k / 8; P.tube([V3((3.4 * math.cos(a), 3.4 * math.sin(a), z)) for z in (7.4, 40, 80, H)], 0.55 if k % 2 else 0.72, v if k % 2 else d, 8)
    for z in (10, 45, 80, 114): P.lathe((0, 0, z), [(3.0, -0.9), (4.3, -0.5), (4.3, 0.5), (3.0, 0.9)], d, 28)
    P.lathe((0, 0, H), [(4.0, -1.5), (4.6, 0), (3.6, 1.6), (4.4, 4.6), (6.4, 8.4), (8.4, 11.6), (8.6, 12.8), (7.6, 13.4), (5.2, 11.4), (0.02, 11.0)], v, 32, wob=lambda a, z: 0.05 * math.cos(8 * a) * (z > 4)); P.lathe((0, 0, H), [(4.5, 4.0), (5.0, 4.6), (4.6, 5.4)], g, 28); return P, [("Blue", (0, 0, 60.0), 8.0)]
def palace_shaft(P, z0, z1, r=5.3):
    s = rock(P, "palace_stone", (86, 86, 98), (58, 92, 34), 0.36, 60); g = plain(P, "palace_gold", (176, 130, 46), 0.4, 0.35, 0.1, 61); P.lathe((0, 0, z0), [(7.6, 0), (7.9, 0.8), (7.6, 2.4), (6.6, 3.4), (6.9, 4.2), (6.2, 5.0)], s, 32)
    for z in (z0 + 3.0, z1 - 4.4): P.lathe((0, 0, z), [(6.3, -0.5), (6.95, 0), (6.3, 0.5)], g, 32)
    P.lathe((0, 0, 0), [(r + 0.3, z0 + 4.6), (r, z0 + 7), (r * 0.97, (z0 + z1) / 2), (r * 0.95, z1 - 7), (r + 0.3, z1 - 4.8)], s, 64, wob=lambda a, z: -0.10 * (0.5 + 0.5 * math.cos(16 * a)) ** 2); P.lathe((0, 0, z1), [(5.6, -5.0), (6.4, -3.6), (6.2, -2.6), (7.4, -0.8), (7.6, 0)], s, 32); return s
def palace_column(): P = Piece("Palace_Column", 37); palace_shaft(P, 0, 96); P.lathe((0, 0, 96), [(7.6, 0), (7.0, 0.4), (0.02, 0.4)], use(P, "palace_stone"), 32); return P
def gallery():
    P = Piece("Palace_Gallery", 39); s = palace_shaft(P, 0, 82); P.v = [(x + 24.0, y - 8.0, z) for x, y, z in P.v]; P.box(-32, 32, -16, 16, 81.8, 85.0, 0.7, s, "x"); P.box(-31.2, 31.2, -15.2, 15.2, 84.8, 92.4, 0.4, s, "x"); P.box(-32, 32, -16, 16, 92.2, 95.0, 0.7, s, "x")
    for t in range(4):
        M = Matrix.Rotation(math.pi / 2 * t, 4, "Z"); a, d = (31.2, 15.2) if t % 2 == 0 else (15.2, 31.2); n = round(a / 2.2)
        for k in range(n): x = -a + 2 * a * (k + 0.5) / n; P.box(x - 0.8, x + 0.8, -d - 0.7, -d + 0.4, 85.2, 92.0, 0.35, s, "z", 16, M=M)
    for i in range(4):
        for j in range(2): x, y = -32 + 16 * i, -16 + 16 * j; P.box(x + 0.35, x + 15.65, y + 0.35, y + 15.65, 94.6, 96.0, 0.6, s, "x", 16, off=(i * 0.27, j * 0.41))
    return P
def fir():        # clipped garden fir: a slim cone of overlapping boughs, pale tips
    P = Piece("Garden_Fir", 41); g = np.random.default_rng(6); P.tube([V3((0, 0, z)) for z in (0, 3, 7)], [1.9, 1.5, 1.2], P.m("dark"), 10, vlen=32)
    def leafy(): p = Paint(8, 8, (22, 104, 54), 24, 0.16, 62); t = np.clip(p.y / 8, 0, 1)[..., None]; p.c = p.c * (1 - t ** 2 * 0.75) + np.array([112., 214., 104.]) * t ** 2 * 0.75; return material("fir_green", p.c, 0.8)
    s = own(P, "fir_green", leafy); T = 11
    for k in range(T):
        z = 3.2 + 31.5 * (k / T) ** 0.96; r = 10.4 * (1 - k / T) ** 0.86 + 0.5; n = max(5, round(12 * (1 - k / T) ** 0.7)); h = 6.6 - 2.0 * k / T; m = n * 4; rows = []
        for f, q, dz in ((0.25, 0, 0.6), (0.75, 1, 0.15), (1.0, 1, 0), (0.86, 0.7, 0.35), (0.45, 0.2, 0.75), (0.06, 0, 1.0)): rows.append([V3((r * f * (1 - 0.22 * q * (0.5 - 0.5 * math.cos(n * a + 0))) * math.cos(a + k * 0.7), r * f * (1 - 0.22 * q * (0.5 - 0.5 * math.cos(n * a))) * math.sin(a + k * 0.7), z + h * dz - 1.0 * q * (0.5 + 0.5 * math.cos(n * a)))) for a in [tau * j / m for j in range(m)] + [0.0]])
        P.grid(rows, [[(j / m * 3, v) for j in range(m + 1)] for v in (0.1, 0.55, 0.98, 0.75, 0.35, 0.05)], s)
    P.blob((0, 0, 35.2), 0.9, s, (1, 1, 2.2), 8, 7); return P
L = {"Well_Square": well, "Well_Round": well_round, "Planter": planter, "Tulip_Row": tulips, "Dog_House": dog_house, "Reed_Tuft": reeds, "Garden_Fir": fir, "Log_Store": log_shed, "Jetty_Logs": jetty, "Log_Bridge_Short": bridge_short, "Stone_Step": stone_step, "Stone_Step_Edge": lambda: stone_step("Stone_Step_Edge", 14.3, -.9), "Pit_Rim": pit_rim, "Granite_Block": stone_block, "Mossy_Cube": stone_cube, "Stone_Face": stone_face, "Shrine_Pillar": pillar, "Slab_Stack": lambda: stack("Slab_Stack", 16, 16, 32, 4), "Slab_Step": lambda: stack("Slab_Step", 32, 16, 16, 2),
     "Carved_Pier": pier, "Palace_Podium": podium, "Crystal_Block_1": lambda: crystal_block("Crystal_Block_1", 16), "Crystal_Block_2": lambda: crystal_block("Crystal_Block_2", 32, ("dark", (58, 58, 92))), "Crystal_Block_3": lambda: crystal_block("Crystal_Block_3", 48, ("blue", (54, 96, 224))), "Light_Pillar": light_pillar, "Palace_Column": palace_column, "Palace_Gallery": gallery}
for n, f in L.items():
    if ONLY and n not in ONLY.split(","): continue
    P = f(); P, m = P if isinstance(P, tuple) else (P, ()); done(P, m)
if objs: G.group_sheet(objs, "aussen" if not ONLY else "probe", 470 if not ONLY else float(os.environ.get("WIDE", "120")), (2200, 1700) if not ONLY else (1200, 700), ((0, 26),), samples=14, gap=12, rows=3 if not ONLY else 1)
