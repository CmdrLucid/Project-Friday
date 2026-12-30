"""FURNITURE OF THE HOUSES (Mercator, Ryuma, ship, log houses, churches).   python3 remake/tools/build_asset.py town_furniture [only one: ONLY=Name]
From the pictures cut out for the room editor (roomkit/elements.json group inside, interior.json); sizes = their cells x 16, heights read as in lib/joinery.py.  Left and right versions of the drawings are one model.
What the drawing shows standing ON a piece (green vase, big pot, framed jewel, little box) is a model of its own, so that it can be put anywhere."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G, homeprops as HP
from gameprop import Paint, material
from homeprops import Piece, tau
from joinery import *
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; objs = []; V3 = Vector; ONLY = os.environ.get("ONLY", "")
def done(P, marks=(), sharp=42): o = P.build(sharp); G.export(o, P.name, marks); objs.append(o)
def table(name, W, D): P = Piece(name, 3); table_wood(P, W, D); return P
def laid():
    P = table("Table_Laid", 64, 64); z = 13.6; pot(P, 14, -16, z, 5.6, 8.0); dish(P, -6, 19, z, 5.2, 0.5); dish(P, 18, 6, z, 5.2, 2.0); soup(P, -21, 13, z, 1.1); soup(P, 23, -8, z, 1.1)
    for x, y in ((-6, -3), (12, 21), (-15, -5), (-11, -9)): cup(P, x, y, z, 1.15)
    for x, y in ((3, 23), (-2, 6), (27, 2)): P.box(x, x + 0.5, y - 2, y + 2, z, z + 0.25, 0.08, steel(P))
    return P
def ship_table():
    P = Piece("Table_Ship", 5); table_wood(P, 48, 32, 16.0, "tan", "dark", P.m("tan"), True); z = 15.6; pa = plain(P, "paper", (206, 204, 196), 0.95, 0, 0.05, 51)
    for k, (x, y, t) in enumerate(((-6, 6, 0.3), (1, 7, 0.1))): M = Matrix.Translation((x, y, z + 0.1 + 0.12 * k)) @ Matrix.Rotation(t, 4, "Z"); P.grid([[M @ V3((u, v, 0.25 * math.sin(u * 0.9) + 0.25)) for u in np.linspace(-3.4, 3.4, 9)] for v in (-4.4, 0, 4.4)], [[(i / 8, j / 2) for i in range(9)] for j in range(3)], pa)
    bottle_flask(P, -15, 8, z, 0.95); HP.bottle(P, 17, 4, z, "green", 6.0, 1.2); soup(P, 6, -6, z, 0.9); P.blob((16.5, -3, z + 0.7), 1.3, "red", (1.4, 0.9, 0.6), 10, 7, 0.1)
    b = brass(P); P.lathe((8, -1, z), [(0.02, 0), (2.2, 0), (2.3, 0.5), (1.4, 1.0), (1.3, 1.5), (2.2, 2.0)], b, 18); gl = plain(P, "lamp_glow", (255, 206, 110), 0.3, 0, 0.05, 52, ((255, 170, 70), 1.8)); P.lathe((8, -1, z), [(2.0, 1.9), (2.5, 3.2), (2.2, 5.0), (1.4, 6.0)], gl, 18); P.lathe((8, -1, z), [(1.6, 5.8), (1.7, 6.3), (0.9, 6.9), (0.5, 7.6), (0.02, 7.7)], b, 16); return P
def cloth_table():
    P = Piece("Table_Cloth", 7); 
    for x in (-12, 12):
        for y in (-12, 12): P.board(x - 1.2, x + 1.2, y - 1.2, y + 1.2, 0, 13, "orange", "z", 0.4)
    P.board(-14.4, 14.4, -14.4, 14.4, 12.2, 14.0, "orange", "x", 0.4); drape(P, linen(P), -14.6, 14.6, -14.6, 14.6, 14.9, (9.6,) * 4, 1.4, 0.55, 5.6, 0.9, (34, 34), 4); return P
def bed():
    P = Piece("Bed", 9); W, D = 32, 48; y1 = D / 2
    for x in (-W / 2 + 1.6, W / 2 - 1.6):
        for y in (-D / 2 + 1.8, y1 - 1.6): P.board(x - 1.3, x + 1.3, y - 1.3, y + 1.3, 0, 8.5, "orange", "z", 0.4)
    for x in (-W / 2 + 0.6, W / 2 - 2.2): P.board(x, x + 1.6, -D / 2 + 2, y1 - 1, 5.4, 9.6, "orange", "y", 0.35)
    P.boards("x", -W / 2 + 0.4, W / 2 - 0.4, 3, (y1 - 14.5, y1 - 0.4), 8.4, 10.6, "orange", jit=0.0, lift=0.0); P.board(-W / 2 + 0.4, W / 2 - 0.4, y1 - 1.8, y1, 8, 13.6, "orange", "x", 0.5)
    l = linen(P); drape(P, l, -W / 2 + 1.5, W / 2 - 1.5, -D / 2 + 1.4, y1 - 14.5, 12.6, (10.0, 10.0, 10.0, 1.2), 1.7, 0.6, 5.0, 0.9, (34, 34), 5, 0.8)
    pillow(P, l, (0, y1 - 8.0, 12.2), (17, 9.0, 5.4)); r = P.m("red")
    for x in (-6.2, -5.0, 5.0, 6.2): P.tube([V3((x, y1 - 8.0 + 4.52 * math.cos(a), 12.2 + 2.76 * math.sin(a))) for a in np.linspace(-0.4, math.pi + 0.4, 15)], 0.22, r, 5)
    return P
def bunk():
    P = Piece("Bunk", 11); W, D = 32, 48; y1 = D / 2
    for x in (-W / 2 + 0.3, W / 2 - 1.9): P.board(x, x + 1.6, -D / 2 + 0.5, y1 - 0.4, 0, 5.4, "dark", "y", 0.3); P.board(x - 0.1, x + 1.7, -D / 2 + 0.3, y1 - 0.2, 5.5, 11.0, "orange", "y", 0.35)
    for y in (-D / 2 + 0.3, y1 - 1.9): P.board(-W / 2 + 1.8, W / 2 - 1.8, y, y + 1.6, 0, 5.4, "dark", "x", 0.3); P.board(-W / 2 + 1.6, W / 2 - 1.6, y - 0.1, y + 1.7, 5.5, 11.0, "orange", "x", 0.35)
    P.boards("x", -W / 2 + 1.8, W / 2 - 1.8, 4, (-D / 2 + 1.8, y1 - 1.8), 8.0, 9.8, "orange", jit=0.0, lift=0.05); s = grey_cloth(P); pad(P, linen(P), -W / 2 + 2.2, W / 2 - 2.2, -D / 2 + 2.2, y1 - 3, 9.6, 11.6, 0.5); drape(P, s, -W / 2 + 2.4, W / 2 - 2.4, -D / 2 + 2.4, y1 - 16, 13.0, (2.2, 2.2, 2.2, 1.0), 1.2, 0.15, 7, 0.1, (22, 22), 6, 0.9); pillow(P, s, (-1, y1 - 9.0, 13.4), (15, 8.0, 5.0), 0.12); return P
def wardrobe():
    P = Piece("Wardrobe", 13); B = case(P, 32, 16, 48); y = B[2]; rail(P, B[0], B[1], 4.0, y, h=3.0); rail(P, B[0], B[1], 43.6, y, h=5.0); door(P, B[0], 0, 5.6, 41.0, y, "orange", "orange", 1); door(P, 0, B[1], 5.6, 41.0, y, "orange", "orange", -1); return P
def bookcase(name, W, H, levels, flaps, cols, seed=1, runner=False):
    P = Piece(name, 14 + seed); B = case(P, W, 16, H); y = B[2]; zd = 8.4; low_doors(P, B, flaps, B[4], zd, y); shelf(P, B, zd + 1.3); z0 = zd + 1.3; step = (B[5] - z0) / levels
    for k in range(levels):
        z = z0 + step * k
        if k: shelf(P, B, z)
        h = step - 1.6; parts = max(1, round(W / 24))
        for q in range(parts):
            a = B[0] + (B[1] - B[0]) * q / parts; b = B[0] + (B[1] - B[0]) * (q + 1) / parts; books(P, a + (0.6 if q else 0), b - 0.4, y + 1.2, z, h, 8.0, cols, 0.93, seed * 10 + k * 3 + q)
            if q: P.board(a - 0.5, a + 0.5, y - 0.1, B[3], z, z + step - 1.2, "dark", "z", 0.15)
    if runner: HP.cloth_patch(P, own(P, "runner_long", lambda: runner_map("runner_long", 60, 13)), -W / 2 + 1.2, W / 2 - 1.2, -7.0, 6.6, H, 0.3, 0.05, 30, 8)
    return P
def drawers(P, x0, x1, H, cols, rows, y, z0=1.8):
    w = (x1 - x0) / cols; h = (H - z0) / rows
    for i in range(cols):
        for j in range(rows): drawer(P, x0 + w * i + 0.3, x0 + w * (i + 1) - 0.3, z0 + h * j, z0 + h * (j + 1), y)
        if i: P.board(x0 + w * i - 0.45, x0 + w * i + 0.45, y - 0.42, y + 1.0, z0 - 0.2, H, "orange", "z", 0.2)
def drawers_tall(): P = Piece("Drawers_Tall", 22); B = case(P, 16, 16, 36); drawers(P, B[0], B[1], B[5], 1, 5, B[2]); return P      # one cell wide, five drawers (90, 104)
def chest_of_drawers(): P = Piece("Drawers", 21); B = case(P, 48, 16, 32); drawers(P, B[0], B[1], B[5], 3, 4, B[2]); return P
def drawers_books():
    P = Piece("Drawers_Books", 23); B = case(P, 48, 16, 34, cx=-8); drawers(P, B[0], B[1], B[5], 3, 5, B[2]); HP.cloth_patch(P, own(P, "runner_48", lambda: runner_map("runner_48", 46, 13)), -31, 14.6, -7.0, 6.6, 34, 0.3, 0.05, 24, 8)
    C = case(P, 16, 16, 48, cx=24); y = C[2]; drawer(P, C[0], C[1], C[4], 9.0, y); shelf(P, C, 10.3); shelf(P, C, 28.6); books(P, C[0], C[1], y + 1.2, 10.3, 15.5, 8, ("green", "white", "red", "tan"), 0.95, 71); books(P, C[0], C[1], y + 1.2, 28.6, 15.5, 8, ("white", "red", "green", "tan"), 0.95, 72); return P
def glass():
    P = Piece("Glass_Cabinet", 25); B = case(P, 32, 16, 48); y = B[2]; rail(P, B[0], B[1], 3.4, y, h=2.6); rail(P, B[0], B[1], 21.6, y, h=5.0); shelf(P, B, 23.2); P.box(B[0], B[1], y + 3.0, y + 3.3, B[4], B[5], 0.02, P.m("dark"))
    for a, b in ((B[0], 0), (0, B[1])): glass_door(P, a, b, 24.1, B[5] - 0.2, y); glass_door(P, a, b, 4.8, 19.0, y)
    for z in (40, 21.6, 3.4):
        for x in (B[0] - 0.7, B[1] + 0.7): P.blob((x, y - 0.6, z), 0.45, steel(P), (1, 0.7, 1), 9, 6)
    return P
def plate_rack():
    P = Piece("Plate_Rack", 27); B = case(P, 80, 16, 48); y = B[2]; low_doors(P, B, 6, B[4], 10.0, y); shelf(P, B, 11.3); shelf(P, B, 28.6); n = 5; w = (B[1] - B[0]) / n
    for k in range(n):
        x = B[0] + w * (k + 0.5); plates(P, x, y + 6.5, 28.6, 4.6, 6)
        for q, s in ((-4.6, None), (-1.6, leg_wood(P)), (1.6, None), (4.7, leg_wood(P))): jug(P, x + q, y + 5.0 + (q > 0), 11.3, 1.5 if s is None else 1.2, s)
        if k: P.board(B[0] + w * k - 0.5, B[0] + w * k + 0.5, y - 0.2, B[3], 11.3, B[5], "orange", "z", 0.2)
    return P
def tray_box(name, W, D, H, seed):      # shop counter / low box: upright boards all round, a raised rim, the dark top lies in it
    P = Piece(name, seed); hx, hy = W / 2 - 0.3, D / 2 - 0.3; P.box(-hx + 1, hx - 1, -hy + 1, hy - 1, 0.1, H - 1.4, 0.1, P.m("dark"))
    for sg in (-1, 1):
        n = round(W / 5.4)
        for i in range(n): a = -hx + 1.2 + (2 * hx - 2.4) * i / n; b = -hx + 1.2 + (2 * hx - 2.4) * (i + 1) / n; q = (-hy, -hy + 1.2) if sg < 0 else (hy - 1.2, hy); P.board(a + 0.05, b - 0.05, q[0], q[1], 0, H - 1.6, "dark", "z", 0.28)
        n = round(D / 5.4)
        for i in range(n): a = -hy + 1.2 + (2 * hy - 2.4) * i / n; b = -hy + 1.2 + (2 * hy - 2.4) * (i + 1) / n; q = (-hx, -hx + 1.2) if sg < 0 else (hx - 1.2, hx); P.board(q[0], q[1], a + 0.05, b - 0.05, 0, H - 1.6, "dark", "z", 0.28)
        for t in (-1, 1): P.board(min(sg * hx, sg * (hx - 1.7)), max(sg * hx, sg * (hx - 1.7)), min(t * hy, t * (hy - 1.7)), max(t * hy, t * (hy - 1.7)), 0, H - 1.5, "orange", "z", 0.45)
    P.boards("y", -hy + 1.6, hy - 1.6, max(2, round(D / 8)), (-hx + 1.6, hx - 1.6), H - 1.6, H - 0.7, "dark", gap=0.05, jit=0, lift=0)
    for y in (-hy - 0.3, hy - 1.7): P.board(-hx - 0.3, hx + 0.3, y, y + 2.0, H - 1.8, H, "orange", "x", 0.5)
    for x in (-hx - 0.3, hx - 1.7): P.board(x, x + 2.0, -hy + 1.7, hy - 1.7, H - 1.8, H - 0.02, "orange", "y", 0.5)
    return P
MOSS = (112, 112, 62)
def stones(P): return own(P, "hearth_stone", lambda: hearth_map())
def hearth_map(): p = Paint(16, 16, MOSS, 16, 0.18, 61); b = np.clip(p.noise(2.4) + p.noise(0.8) * 0.6 - 0.15, 0, 1)[..., None]; p.c = p.c * (1 - b * 0.55) + np.array([92., 60., 34.]) * b * 0.55; return material("hearth_stone", p.c, 0.95)
def hearth_body(P):
    s = stones(P); W, H = 48, 30.4; R = 12.5; zc = 9.0; hole = lambda x, z: abs(x) < R + 1.4 and (z < zc or math.hypot(x, z - zc) < R + 1.8)
    bricks(P, -24, 24, 0, H, -8, s, 6, 6, 3.0, hole); L = Matrix.Rotation(math.pi / 2, 4, "Z"); bricks(P, -4.8, 8, 0, H, -24, s, 6, 2, 2.4, None, Matrix.Rotation(-math.pi / 2, 4, "Z"), seed=5); bricks(P, -8, 4.8, 0, H, -24, s, 6, 2, 2.4, None, L, seed=6)
    P.box(-21.5, 21.5, 6.6, 7.8, 0, H, 0.1, P.m("shade")); so = plain(P, "soot", (34, 27, 24), 0.98, 0, 0.2, 62); P.box(-21.5, 21.5, -5.0, 6.6, 23.6, H, 0.1, so)
    for sg in (-1, 1): a, b = sorted((sg * 13.2, sg * 21.5)); P.box(a, b, -5.0, 6.6, 0, H, 0.1, so)
    P.box(-13.4, 13.4, -7.6, 6.6, 0, 1.0, 0.2, so)
    for k in range(9): a = math.pi * (k + 0.5) / 9; M = Matrix.Translation((R * 1.10 * math.cos(a), 0, zc + R * 1.10 * math.sin(a))) @ Matrix.Rotation(math.pi / 2 - a, 4, "Y"); P.box(-2.15, 2.15, -8.6, -4.6, -1.9, 2.2, 0.5, s, "x", 12, off=(k * 0.13, k * 0.31), M=M)       # arch
    for sg in (-1, 1):
        for j in range(2): P.box(sg * 13.7 - 1.9, sg * 13.7 + 1.9, -8.5, -4.6, 4.6 * j + 0.1, 4.6 * (j + 1) - 0.1, 0.5, s, "x", 12, off=(j * 0.3, 0.2))
    i = iron(P)
    for z in (4.4, 7.4): P.tube([V3((-11.6, -6.6, z)), V3((0, -7.0, z)), V3((11.6, -6.6, z))], 0.42, i, 8)
    for x in (-11, -4, 4, 11): P.tube([V3((x, -6.8, 0.6)), V3((x, -6.9, 5)), V3((x, -6.8, 9.2))], 0.42, i, 8); P.blob((x, -6.8, 9.6), 0.75, i, n=9, m=6)
    for x, y, t in ((-1, -1.5, 0.10), (1.5, 1.8, -0.14), (0, 0.2, 0.42)): c, q = math.cos(t), math.sin(t); P.tube([V3((x - 8.5 * c, y - 8.5 * q, 2.4 + 2.2 * (t > 0.3))), V3((x + 8.5 * c, y + 8.5 * q, 2.4 + 2.2 * (t > 0.3)))], 1.5, P.m("dark"), 10)
    co = plain(P, "coal2", (120, 34, 12), 0.95, 0, 0.45, 11, ((255, 52, 6), 0.55)); r = np.random.default_rng(3)
    for k in range(14): P.blob((r.uniform(-9, 9), r.uniform(-3.5, 4), 1.6), r.uniform(1.0, 1.7), co, (1, 1, 0.7), 8, 5, 0.15)
    return [("Fire", (-5.5, -1.0, 2.6), 10.0), ("Fire", (0.8, 0.6, 3.0), 12.5), ("Fire", (6.0, -0.8, 2.6), 9.5), ("Light", (0, -11.5, 9.0), 1.0)]
def hearth():
    P = Piece("Hearth", 31); m = hearth_body(P); P.box(-24.4, 24.4, -8.6, 8.0, 30.2, 32.0, 0.5, stones(P), "x", 12); HP.cloth_patch(P, own(P, "runner_48", lambda: runner_map("runner_48", 46, 13)), -23, 23, -7.6, 6.8, 32, 0.3, 0.05, 24, 8); return P, m
def oven():
    P = Piece("Oven", 33); m = hearth_body(P); P.box(-24.4, 24.4, -8.6, 8.0, 30.2, 32.0, 0.5, stones(P), "x", 12); i = iron(P); P.lathe((0, -0.5, 31.6), [(0.02, 0.4), (3.4, 0.4), (5.6, 1.6), (6.6, 4.0), (6.2, 6.6), (5.6, 7.6), (6.2, 8.4), (5.9, 8.9), (5.2, 8.6)], i, 30); P.lathe((0, -0.5, 31.6), [(5.3, 8.2), (5.0, 7.4), (0.02, 7.6)], P.m("soup"), 24); P.tube([V3((6.0 * math.cos(a), -0.5, 39.4 + 6.4 * math.sin(a))) for a in np.linspace(0.1, math.pi - 0.1, 15)], 0.38, i, 7); P.tube([V3((-1.8, 1.5, 39)), V3((-3.2, 3.0, 43.5)), V3((-3.8, 3.6, 46))], [0.4, 0.35, 0.5], P.m("tan"), 7); return P, m
def altar():
    P = Piece("Altar", 35); s = plain(P, "altar_green", (124, 128, 88), 0.75, 0, 0.09, 63); P.box(-13.0, 13.0, -5.4, 5.8, 1.6, 13.6, 0.5, s, "x"); P.box(-14.2, 14.2, -6.6, 7.0, 0, 1.8, 0.6, s, "x"); P.box(-13.8, 13.8, -6.2, 6.6, 11.8, 13.8, 0.8, s, "x")
    for x in (-8.7, 0, 8.7): P.box(x - 3.6, x + 3.6, -5.9, -5.0, 3.0, 10.6, 0.4, s, "z")
    P.boards("y", -7.8, 7.8, 2, (-15.8, 15.8), 13.8, 16.0, "dark", gap=0.04, jit=0, r=0.7, lift=0); return P
def pew():      # church: long low bench, red seat between two gilded ends
    P = Piece("Pew", 37); W = 112; g = gold(P); P.box(-W / 2 + 4, W / 2 - 4, -6.2, 6.6, 3.0, 11.6, 0.4, P.m("dark"), "x"); P.box(-W / 2 + 4, W / 2 - 4, -6.9, 7.0, 0.8, 3.4, 0.5, g, "x"); P.box(-W / 2 + 4, W / 2 - 4, -6.6, -5.9, 10.2, 11.4, 0.3, g, "x"); pad(P, plain(P, "pew_red", (206, 30, 14), 0.92, 0, 0.05, 64), -W / 2 + 4, W / 2 - 4, -6.6, 6.8, 11.4, 13.6, 0.5, 16, 6)
    for sg in (-1, 1):
        c = sg * (W / 2 - 2.6); P.box(c - 2.2, c + 2.2, -7.2, 7.4, 0, 14.6, 0.5, P.m("dark"), "z"); P.box(c - 2.6, c + 2.6, -7.8, 7.8, 14.2, 16.0, 0.6, g, "y"); P.box(c - 2.6, c + 2.6, -7.8, 7.8, 0, 1.6, 0.5, g, "y")
        for y in (-7.4, -2.6, 2.6, 7.4): P.box(c + sg * 2.0 - 0.4, c + sg * 2.0 + 0.4, y - 0.5, y + 0.5, 1.4, 14.4, 0.2, g, "z")
    return P
def straw(P, x0, x1, y0, y1, z, n=90, seed=3):
    r = np.random.default_rng(seed); P.box(x0 + 0.6, x1 - 0.6, y0 + 0.6, y1 - 0.6, z - 1.0, z + 1.4, 0.8, P.m("straw"), "y", 12)
    for k in range(n): x, y, a = r.uniform(x0, x1), r.uniform(y0, y1), r.normal(0.2, 0.6); L = r.uniform(2.0, 3.6); h = z + r.uniform(1.1, 2.4); P.tube([V3((x - L * math.cos(a) / 1, y - L * math.sin(a), h - 0.3)), V3((x, y, h + 0.25)), V3((x + L * math.cos(a), y + L * math.sin(a), h - 0.5))], 0.17, P.m("straw1" if k % 3 else "straw2"), 4, caps=False)
def bed_stone():
    P = Piece("Bed_Stone", 39); s = plain(P, "slab_stone", (78, 78, 82), 0.95, 0, 0.18, 65, size=8); P.box(-16, 16, -24, 24, 0, 11.6, 1.0, s, "y", 16); straw(P, -10.5, 10.5, 9.5, 20.5, 12.0, 90); drape(P, P.m("blanket"), -14.6, 14.6, -22.4, 8.6, 13.0, (3.2, 3.2, 3.2, 1.0), 1.2, 0.3, 6.5, 0.8, (26, 26), 8, 0.6); return P
def bunk_log():
    P = Piece("Bunk_Log", 41); W, D = 48, 32
    for x in (-W / 2 + 1.8, W / 2 - 1.8):
        for y in (-D / 2 + 1.8, D / 2 - 1.8): P.tube([V3((x, y, z)) for z in (0, 16, 32, 44.5)], 1.8, P.m("tan"), 12, vlen=32)
    for z in (6.0, 34.0):
        for y in (-D / 2 + 1.2, D / 2 - 2.8):
            for q in (0, 4.1): P.board(-W / 2 + 2, W / 2 - 2, y, y + 1.6, z + q, z + q + 3.9, "dark", "x", 0.45)
        for x in (-W / 2 + 1.2, W / 2 - 2.8):
            for q in (0, 4.1): P.board(x, x + 1.6, -D / 2 + 2, D / 2 - 2, z + q, z + q + 3.9, "dark", "y", 0.45)
        P.boards("x", -W / 2 + 2.5, W / 2 - 2.5, 5, (-D / 2 + 2.5, D / 2 - 2.5), z + 3.8, z + 5.4, "orange", jit=0, lift=0.05); straw(P, -W / 2 + 4, -W / 2 + 14, -D / 2 + 4, D / 2 - 4, z + 7.0, 60, int(z)); drape(P, P.m("blanket"), -W / 2 + 14.6, W / 2 - 3.2, -D / 2 + 3.2, D / 2 - 3.2, z + 10.0, (1.0, 5.4, 5.4, 5.4), 1.2, 0.35, 6.0, 0.9, (24, 24), int(z), 0.6)
    for x in (-13.6, -5.2): P.tube([V3((x, -D / 2 - 4.6 + 3.6 * z / 44, z)) for z in np.linspace(0, 45, 6)], 0.85, P.m("orange"), 9, vlen=32)
    for z in np.linspace(5, 39, 6): y = -D / 2 - 4.6 + 3.6 * z / 44; P.tube([V3((-14.6, y - 0.4, z)), V3((-4.2, y - 0.4, z))], 0.75, P.m("orange"), 8, vlen=32)
    return P
def bench_log():
    P = Piece("Bench_Log", 43)
    for x in (-20.5, 20.5):
        P.board(x - 1.9, x + 1.9, -7.2, 7.2, 0, 7.6, "dark", "y", 0.5)
        for y in (-6.6, 6.6): P.board(x - 1.7, x + 1.7, y - 1.1, y + 1.1, 0, 13.0, "tan", "z", 0.5)
    for y in (-3.6, 3.6):
        P.tube([V3((x, y, 11.4)) for x in (-23.4, -10, 10, 23.4)], [3.5, 3.6, 3.55, 3.5], P.m("log"), 16, vlen=32, caps=False)
        for sg in (-1, 1): P.lathe((0, 0, 0), [(3.5, 23.4), (2.8, 23.75), (0.02, 23.85)], P.m("endgrain"), 16, M=Matrix.Translation((0, y, 11.4)) @ Matrix.Rotation(sg * math.pi / 2, 4, "Y"))
        for x in (-20.5, 20.5): P.tube([V3((x, y + 3.75 * math.cos(a), 11.4 + 3.75 * math.sin(a))) for a in np.linspace(0, tau, 17)[:-1]], 0.36, P.m("rope"), 6, closed=True)
    P.board(-18.6, 18.6, -5.6, -4.2, 2.0, 6.4, "dark", "x", 0.5); P.board(-18.6, 18.6, 4.2, 5.6, 2.0, 6.4, "dark", "x", 0.5); return P
def shop_counter():
    P = Piece("Shop_Counter", 45); W, D, H = 96, 32, 16; P.box(-W / 2 + 1.4, W / 2 - 1.4, -D / 2 + 1.4, D / 2 - 1.4, 0, H - 2, 0.1, P.m("dark"))
    for sg in (-1, 1):
        for i in range(16): a = -W / 2 + 0.6 + (W - 1.2) * i / 16; y = -D / 2 + 0.5 if sg < 0 else D / 2 - 1.7; P.board(a + 0.06, a + (W - 1.2) / 16 - 0.06, y, y + 1.2, 0, H - 2, "tan" if i % 2 else "log", "z", 0.3)
        for i in range(5): a = -D / 2 + 1.7 + (D - 3.4) * i / 5; x = -W / 2 + 0.5 if sg < 0 else W / 2 - 1.7; P.board(x, x + 1.2, a + 0.06, a + (D - 3.4) / 5 - 0.06, 0, H - 2, "log", "z", 0.3)
    P.boards("y", -D / 2 - 0.3, D / 2 + 0.3, 4, (-W / 2 - 0.3, W / 2 + 0.3), H - 2, H, "dark", gap=0.06, jit=0.1, r=0.5); HP.cloth_patch(P, own(P, "counter_mat", lambda: material("counter_mat", HP.weave_paint(22, 22, (74, 124, 122), (62, 108, 108), (150, 196, 188), 10, 6, 1.0, 0.8, 1.2).c, 0.95)), 14, 36, -11, 11, H, 0.35, 0.05, 12, 12); return P
def bench():      # upholstered bench on curved legs (castle rooms, inns)
    P = Piece("Bench", 47); p = own(P, "bench_cloth", lambda: material("bench_cloth", HP.weave_paint(24, 14, (92, 94, 100), (74, 76, 82), (92, 94, 100), 14, 6, 1.0, 0.2, 0.0).c, 0.95)); P.box(-22.6, 22.6, -6.6, 6.6, 9.8, 12.0, 0.4, P.m("orange"), "x"); pad(P, p, -22.8, 22.8, -7.0, 7.0, 11.8, 14.6, 0.8, 14, 6); gr = plain(P, "bench_end", (138, 142, 116), 0.9, 0, 0.08, 66)
    for sg in (-1, 1):
        P.tube([V3((sg * 22.6, y, 13.8)) for y in (-7.3, 0, 7.3)], 1.9, gr, 12)
        for y in (-5.4, 5.4): P.tube([V3((sg * 21.6, y, 10.4)), V3((sg * 22.6, y * 1.03, 7.0)), V3((sg * 21.0, y, 3.4)), V3((sg * 22.0, y * 1.05, 0.6))], [1.6, 1.35, 1.05, 1.1], P.m("orange"), 9, vlen=32)
    return P
def vase_green():
    P = Piece("Vase_Green", 49)
    def clay(): p = Paint(12, 24, (92, 150, 74), 20, 0.07, 67); p.fill(p.y - 8.6 - 1.6 * np.abs(((p.x / 1.5) % 1) * 2 - 1), (52, 92, 92), 0.12); z = 13.4 + 1.5 * (np.abs(((p.x / 2.0) % 1) * 2 - 1) - 0.5); p.fill(np.abs(p.y - z) - 0.75, (226, 236, 210), 0.10); p.fill(np.abs(p.y - 20.2) - 0.35, (48, 92, 52), 0.1); return material("vase_green", p.c, 0.3)
    s = own(P, "vase_green", clay); P.lathe((0, 0, 0), [(0.02, 0), (4.0, 0), (4.4, 0.6), (6.0, 2.8), (7.1, 6.2), (7.0, 9.6), (5.8, 13.0), (4.2, 15.6), (3.4, 17.6), (3.3, 19.4), (4.2, 21.2), (4.7, 22.0), (4.2, 22.4), (3.6, 21.6)], s, 32); P.lathe((0, 0, 0), [(3.65, 21.7), (2.8, 19.0), (3.4, 16.0), (0.02, 12)], P.m("shade"), 24)
    for sg in (-1, 1): P.tube([V3((sg * a, 0, b)) for a, b in ((3.6, 20.2), (5.6, 20.6), (6.6, 18.8), (6.0, 16.2), (4.6, 14.8))], [0.55, 0.62, 0.62, 0.6, 0.5], s, 9)
    return P
def pot_olive():
    P = Piece("Pot_Big", 51); p_ = lambda: material("pot_big", (lambda p: (p.fill(p.y - 5.0 - 0.8 * np.sin(p.x * 2.1), (84, 84, 76), 0.8), p.fill(np.abs(p.y - 13.6) - 0.3, (92, 92, 60), 0.1), p.c)[-1])(Paint(12, 20, (150, 150, 112), 16, 0.09, 68)), 0.45); s = own(P, "pot_big", p_); P.lathe((0, 0, 0), [(0.02, 0), (4.2, 0), (4.8, 0.5), (6.9, 3.0), (8.0, 6.4), (7.8, 9.8), (6.4, 12.6), (5.0, 14.0), (4.8, 15.0), (5.8, 16.4), (6.1, 17.2), (5.6, 17.6), (5.0, 17.0)], s, 34); P.lathe((0, 0, 0), [(5.05, 17.1), (4.2, 15.0), (5.4, 12.0), (0.02, 8)], P.m("shade"), 26); return P
def jewel_frame():
    P = Piece("Jewel_Frame", 53); M = Matrix.Translation((0, 0.4, 0.2)) @ Matrix.Rotation(-0.24, 4, "X"); g = gold(P); P.box(-3.2, 3.2, -0.5, 0.4, 0.6, 8.6, 0.2, linen(P), M=M)
    for a, b in (((-3.4, 0.5), (3.4, 0.5)), ((3.4, 0.5), (3.4, 8.8)), ((3.4, 8.8), (-3.4, 8.8)), ((-3.4, 8.8), (-3.4, 0.5))): P.tube([M @ V3((a[0], -0.3, a[1])), M @ V3((b[0], -0.3, b[1]))], 0.6, g, 8); P.blob(M @ V3((a[0], -0.4, a[1])), 0.85, g, n=9, m=6)
    e = plain(P, "emerald", (24, 156, 74), 0.12, 0, 0.12, 69); r = lambda k, y: [M @ V3((1.9 * k * math.cos(tau * (j + 0.5) / 8), y, 4.7 + 2.9 * k * math.sin(tau * (j + 0.5) / 8))) for j in range(9)]; P.grid([r(1, -0.5), r(0.95, -1.1), r(0.6, -1.7), r(0.01, -1.75)], [[(j / 8, i / 3) for j in range(9)] for i in range(4)], e); P.tube([V3((0, 0.6, 6)), V3((0, 3.2, 0.3))], 0.4, g, 7); return P
def tin():
    P = Piece("Wood_Box", 55); P.box(-3.8, 3.8, -3.8, 3.8, 0, 6.2, 0.35, P.m("tan"), "x")
    for y in (-4.0, 2.4): P.board(-4.0, 4.0, y, y + 1.6, 6.0, 7.2, "tan", "x", 0.25)
    for x in (-4.0, 2.4): P.board(x, x + 1.6, -2.4, 2.4, 6.0, 7.18, "tan", "y", 0.25)
    P.box(-2.5, 2.5, -2.5, 2.5, 5.9, 6.4, 0.05, P.m("shade")); return P
A = ("green", "white", "blue", "tan", "red"); L = {"Table": lambda: table("Table", 48, 32), "Table_Long": lambda: table("Table_Long", 64, 32), "Table_Small": lambda: table("Table_Small", 32, 32), "Table_Laid": laid, "Table_Ship": ship_table, "Table_Cloth": cloth_table, "Bed": bed, "Bunk": bunk,
     "Wardrobe": wardrobe, "Bookcase": lambda: bookcase("Bookcase", 16, 48, 2, 1, A, 1), "Bookcase_Tall": lambda: bookcase("Bookcase_Tall", 32, 64, 3, 2, ("white", "green", "tan", "blue", "sky"), 2), "Bookcase_Long": lambda: bookcase("Bookcase_Long", 64, 48, 2, 4, A, 3, True), "Drawers": chest_of_drawers, "Drawers_Tall": drawers_tall, "Bookcase_Low": lambda: bookcase("Bookcase_Low", 32, 32, 2, 2, A, 4), "Drawers_Books": drawers_books, "Glass_Cabinet": glass,
     "Plate_Rack": plate_rack, "Spear_Rack": lambda: spear_rack("Spear_Rack", 32, 4), "Counter_High": lambda: tray_box("Counter_High", 64, 16, 32, 57), "Low_Box": lambda: tray_box("Low_Box", 32, 32, 16, 59), "Hearth": hearth, "Oven": oven, "Altar": altar, "Pew": pew, "Bed_Stone": bed_stone, "Bunk_Log": bunk_log, "Bench_Log": bench_log, "Shop_Counter": shop_counter, "Bench": bench,
     "Vase_Green": vase_green, "Pot_Big": pot_olive, "Jewel_Frame": jewel_frame, "Wood_Box": tin}
for n, f in L.items():
    if ONLY and n not in ONLY.split(","): continue
    P = f(); P, m = P if isinstance(P, tuple) else (P, ()); done(P, m)
if objs: G.group_sheet(objs, "moebel" if not ONLY else "probe", 560 if not ONLY else float(os.environ.get("WIDE", "120")), (2200, 1500) if not ONLY else (1200, 700), ((0, 26),), samples=14, gap=12, rows=5 if not ONLY else 1)
