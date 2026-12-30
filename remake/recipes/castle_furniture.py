"""FURNITURE OF THE CASTLE OF MERCATOR (tileset 1 / 15 rooms) and Mir's library.   python3 remake/tools/build_asset.py castle_furniture [ONLY=Name,Name WIDE=120]
From the room editor's cut-outs (roomkit/castle.json, interior.json); sizes = cells x 16.  Parts: lib/joinery.py.  Olive wood, red woven tops, brass; kitchen and guard rooms in brown wood.
Left / right drawings are one model, turned when placed.  The grand piano is the measured, approved form of recipes/piano/model3d.py with materials."""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "lib"), os.path.join(HERE, "piano")]
import gameprop as G, homeprops as HP
from gameprop import Paint, material, wood as wood_map
from homeprops import Piece, tau
from joinery import *
from wallkit import slab, disc
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; objs = []; V3 = Vector; ONLY = os.environ.get("ONLY", "")
def done(P, marks=(), sharp=42): o = P.build(sharp); G.export(o, P.name, marks); objs.append(o)
def lacquer(P): return own(P, "red_lacquer", lambda: wood_map("red_lacquer", (112, 24, 16), 4, 23, 256, 0.55, 0.5))
def woven(P, name="red_woven", c=(116, 22, 14), d=(88, 14, 10), px=10, size=(32, 16)): return own(P, name, lambda: material(name, HP.weave_paint(size[0], size[1], c, d, c, px, 6, 1.0, 0.2, 0.0).c, 0.92))
def check(P): return own(P, "olive_check", lambda: material("olive_check", HP.weave_paint(12, 12, (98, 96, 54), (70, 68, 36), (98, 96, 54), 14, 6, 1.0, 0.2, 0.0).c, 0.85))
def grey_top(P): return plain(P, "slate", (76, 78, 84), 0.5, 0.1, 0.08, 71)
def marble(P): return plain(P, "marble", (150, 152, 160), 0.4, 0, 0.07, 72, size=8)
def olive_case(name, W, D, H, seed):  # olive front, red sides and top
    P = Piece(name, seed); olive(P); olive_dark(P); lacquer(P); B = case(P, W, D, H, "red_lacquer", "olive_wood", "olive_wood", "olive_dark", over=0.35); P.box(-W / 2 + 0.8, W / 2 - 0.8, -D / 2 + 0.9, D / 2 - 0.9, H - 0.2, H + 0.15, 0.1, P.m("shade"), special={"+z": woven(P)}); return P, B
def bookcase():
    P, B = olive_case("Bookcase_Castle", 64, 16, 80, 3); y = B[2]; z0 = 9.0; P.board(B[0], B[1], y - 0.2, y + 1, B[4] - 0.4, z0 - 1.3, "olive_dark", "x", 0.2); shelf(P, B, z0, "olive_wood"); P.board(B[0], B[1], y - 0.2, y + 1, 71.0, B[5], "olive_dark", "x", 0.3)
    for k in range(4):
        z = z0 + 15.4 * k
        if k: shelf(P, B, z, "olive_wood")
        for q in range(2): a = B[0] + (B[1] - B[0]) * q / 2; books(P, a + 0.4, a + (B[1] - B[0]) / 2 - 0.6, y + 1.2, z, 13.4, 8.0, ("red", "olive", "white", "sky", "red", "olive", "tan"), 0.92, 31 + k * 5 + q)
    for x in (B[0] - 0.8, B[1] + 0.8): P.board(x - 1.5, x + 1.5, y - 0.9, y + 0.2, 1, 78, "red_lacquer", "z", 0.35)
    return P
def wardrobe():
    P, B = olive_case("Wardrobe_Castle", 32, 16, 64, 5); y = B[2]; rail(P, B[0], B[1], 5.4, y, "olive_wood", 6.4); rail(P, B[0], B[1], 56.6, y, "olive_wood", 9.0); P.board(-15.9, 15.9, y - 1.0, y, 50.6, 52.2, "olive_wood", "x", 0.5); m = B[0] + (B[1] - B[0]) * 0.27
    P.board(B[0] + 0.2, m - 0.3, y - 0.1, y + 0.9, 9, 51.6, "olive_dark", "z", 0.3); door(P, m, B[1], 8.8, 51.8, y, "olive_wood", "olive_dark", -1, brass(P)); return P
def wardrobe_big():
    P, B = olive_case("Wardrobe_Grand", 80, 16, 80, 7); y = B[2]; rail(P, B[0], B[1], 5.4, y, "olive_wood", 6.4); rail(P, B[0], B[1], 71.6, y, "olive_wood", 11.0); P.board(-39.9, 39.9, y - 1.0, y, 64.4, 66.2, "olive_wood", "x", 0.5); w = B[1] - B[0]; a, b = B[0] + w * 0.41, B[0] + w * 0.59
    for x0, x1, h in ((B[0] + 0.2, a, 1), (b, B[1] - 0.2, -1)): s = x0 if h > 0 else x1 - 7; P.board(s + 0.2, s + 6.8, y - 0.1, y + 0.9, 9, 65.6, "olive_dark", "z", 0.4); door(P, x0 + (7 if h > 0 else 0), x1 - (7 if h < 0 else 0), 8.8, 65.8, y, "olive_wood", "olive_dark", h, brass(P))
    for k, (z0, z1) in enumerate(((8.8, 30), (30, 38), (38, 58), (58, 65.8))): drawer(P, a + 0.2, b - 0.2, z0, z1, y, "olive_wood", brass(P), 1)
    return P
def arch_panel(P, cx, z0, w, h, y):   # arched field with a raised moulding
    n = 10; o = [(cx - w / 2, z0), (cx + w / 2, z0)] + [(cx + w / 2 * math.cos(a), z0 + h - w * 0.36 + w * 0.36 * math.sin(a)) for a in np.linspace(0, math.pi, n)]; P.box(cx - w / 2 - 1.3, cx + w / 2 + 1.3, y + 0.35, y + 1.2, z0 - 1.2, z0 + h + 1.2, 0.2, olive(P), "x"); slab(P, o, 0.6, 0.6, check(P), y + 0.25); q = [V3((a, y - 0.05, b)) for a, b in o]; P.tube(q, 0.5, olive(P), 7, closed=True)
def sideboard(name, H, rows, seed):
    P, B = olive_case(name, 32, 16, H, seed); y = B[2]; h = (B[5] - 1.8) / rows; w = (B[1] - B[0]) / 2
    for j in range(rows):
        for i in range(2): arch_panel(P, B[0] + w * (i + 0.5), 2.0 + h * j + 1.5, w - 4.0, h - 3.2, y)
        if j: rail(P, B[0], B[1], 1.8 + h * j, y, "olive_wood", 1.4)
    P.board(-0.8, 0.8, y - 0.5, y + 1, 0.4, B[5], "olive_wood", "z", 0.3); return P
def plate_cupboard():
    P = Piece("Plate_Cupboard", 13); B = case(P, 32, 16, 64); y = B[2]; low_doors(P, B, 2, B[4], 10.4, y)
    for z in (11.7, 28.6, 45.4): shelf(P, B, z)
    for z in (11.7, 28.6):
        for x, k, s in ((-10.5, 1.8, leg_wood(P)), (-5.6, 2.1, None), (0.5, 1.8, leg_wood(P)), (5.4, 2.1, None), (10.2, 1.8, leg_wood(P))): jug(P, x, y + 5.5, z, k, s)
    for x in (-7.2, 7.2): plates(P, x, y + 6.6, 45.4, 5.2, 9)
    for z0, z1 in ((11.7, 27.3), (28.6, 44.1), (45.4, B[5])): P.board(-0.5, 0.5, y - 0.1 + (z0 < 40) * 8, B[3], z0, z1, "orange", "z", 0.2)
    return P
def dresser(): P = Piece("Dresser", 15); B = case(P, 48, 16, 32); y = B[2]; low_doors(P, B, 3, B[4], 12.6, y); shelf(P, B, 14.0); w = (B[1] - B[0]) / 2; [books(P, B[0] + w * q + 0.4, B[0] + w * (q + 1) - 0.4, y + 1.2, 14.0, 14.4, 8, ("red", "white", "olive", "blue", "tan", "white"), 0.9, 90 + q) for q in (0, 1)]; return P
def pool():
    P = Piece("Pool", 17); W = 64
    def st(): p = Paint(16, 16, (128, 126, 88), 16, 0.16, 73); b = np.clip(p.noise(2.0) + p.noise(0.7) * 0.7 - 0.1, 0, 1)[..., None]; p.c = p.c * (1 - b * 0.45) + np.array([72., 74., 44.]) * b * 0.45; return material("pool_stone", p.c, 0.95)
    s = own(P, "pool_stone", st); r = plain(P, "pool_rim", (172, 170, 140), 0.8, 0, 0.08, 74)
    for k in range(4): M = Matrix.Rotation(math.pi / 2 * k, 4, "Z"); bricks(P, -32, 28.6, 0, 13.6, -32, s, 3, 7, 3.4, None, M, seed=20 + k); P.box(-32.2, 22.2, -32.2, -22.2, 13.4, 16, 0.7, s, "x", 16, off=(k * 0.23, 0), M=M); P.box(-22.0, 18.2, -22.0, -18.2, 9.0, 14.6, 0.5, r, "x", M=M); P.box(-18.0, 14.8, -18.0, -14.8, 6.0, 12.4, 0.5, r, "x", M=M)
    P.box(-16, 16, -16, 16, 0.3, 4, 0.1, r)
    def water(): n = 256; v, u = np.mgrid[0:n, 0:n] / n; w = np.sin(u * tau * 3 + 1.7 * np.sin(v * tau * 2)) * np.sin(v * tau * 3 + 1.3 * np.sin(u * tau * 2)); c = np.ones((n, n, 3)) * np.array([92., 146., 226.]); c += (np.clip(w - 0.55, 0, 1) * 160)[..., None]; return material("pool_water", c, 0.08)
    w = own(P, "pool_water", water); P.grid([[V3((-15.4 + 30.8 * i / 4, -15.4 + 30.8 * j / 4, 9.4)) for i in range(5)] for j in range(5)], [[(i / 4, j / 4) for i in range(5)] for j in range(5)], w); return P
def arch_line(W, z0, zs, zt, n=17):   # outline of an arched back: up the sides, a flat bow over the top
    return [(-W / 2, z0)] + [(-W / 2 * math.cos(math.pi * i / (n - 1)), zs + (zt - zs) * math.sin(math.pi * i / (n - 1)) ** 0.75) for i in range(n)] + [(W / 2, z0)]
def arched_back(P, W, y, z0, zs, zt, beads=True, r=1.15):
    o = arch_line(W - 2 * r, z0, zs, zt - r); slab(P, o[::-1], 1.6, 1.2, check(P), y, centre=(0, (z0 + zt) / 2)); g = brass(P); P.tube([V3((a, y, b)) for a, b in o], r, g, 10)
    if beads:
        for a, b in o[2:-2:1]: P.blob((a, y - 0.35, b + 0.35), r * 0.98, g, n=9, m=6)
def quilt(P, name, W, D):              # light blanket with a red line along its hem
    def make(): p = Paint(16, 16, (206, 206, 208), 24, 0.04, 75); d = np.minimum(np.minimum(p.x * W / 16, (16 - p.x) * W / 16), p.y * D / 16); p.fill(np.abs(d - 1.7) - 0.45, (200, 26, 26), 0.12); return material(name, p.c, 0.95)
    return own(P, name, make)
def castle_bed(name, W, D, foot, seed):
    P = Piece(name, seed); olive(P); olive_dark(P); y1 = D / 2; zb = 11.0
    P.box(-W / 2 + 1.6, W / 2 - 1.6, -D / 2 + 1.6, y1 - 2.2, 3.0, 9.6, 0.5, P.m("olive_dark"), "y")
    for x in (-W / 2 + 0.8, W / 2 - 2.4):
        for z in (3.2, 6.8): P.board(x, x + 1.6, -D / 2 + 2, y1 - 2, z, z + 3.2, "olive_wood", "y", 0.5)
    for x in (-W / 2 + 2.4, W / 2 - 2.4):
        for y in (-D / 2 + 2.4, y1 - 2.6): P.lathe((x, y, 0), [(0.02, 0), (1.2, 0), (1.5, 0.8), (1.2, 2.0), (1.4, 3.4)], brass(P), 12)
    def sheet_(): return material("bed_check", HP.weave_paint(20, 12, (122, 124, 132), (98, 100, 108), (122, 124, 132), 14, 6, 1.0, 0.2, 0.0).c, 0.95)
    pad(P, own(P, "bed_check", sheet_), -W / 2 + 1.4, W / 2 - 1.4, -D / 2 + 1.6, y1 - 2.4, 9.4, 14.0, 0.7, 12, 12); arched_back(P, W, y1 - 1.4, 4.0, 18.0, 27.5 if W < 40 else 29.0); w = W + 21; q = quilt(P, name + "_quilt", w, D + 0.0)
    drape(P, q, -W / 2 + 0.6, W / 2 - 0.6, -D / 2 + (1.0 if not foot else 3.0), y1 - 13 - (W > 40) * 3, 15.4, (11.0, 11.0, 11.0 if not foot else 1.6, 1.0), 1.8, 0.55, 5.4, 0.8, (38, 34), seed, 0.7)
    if foot:
        for a, b in (((-W / 2 + 1, 0.4), (-W / 2 + 1, 15.2)), ((W / 2 - 1, 0.4), (W / 2 - 1, 15.2)), ((-W / 2 + 1, 15.2), (W / 2 - 1, 15.2))): P.tube([V3((a[0], -D / 2 + 1.0, a[1])), V3((b[0], -D / 2 + 1.0, b[1]))], 1.35, brass(P), 10)
        for x in (-W / 2 + 1, W / 2 - 1): P.blob((x, -D / 2 + 1.0, 15.4), 1.75, brass(P), n=12, m=8)
        for z in (3.4, 7.0, 10.6): P.board(-W / 2 + 1.6, W / 2 - 1.6, -D / 2 + 0.5, -D / 2 + 1.7, z, z + 3.1, "olive_wood", "x", 0.4)
    return P
def bed_guard():
    P = Piece("Bed_Guard", 27); W, D = 32, 48; y1 = D / 2; g = grey_cloth(P)
    for x in (-W / 2 + 0.4, W / 2 - 2.0):
        for z in (1.6, 5.4): P.board(x, x + 1.6, -D / 2 + 1.4, y1 - 1.4, z, z + 3.6, "dark" if z < 3 else "orange", "y", 0.4)
    for z in (1.6, 5.4): P.board(-W / 2 + 1.8, W / 2 - 1.8, -D / 2 + 0.4, -D / 2 + 2.0, z, z + 3.6, "dark" if z < 3 else "orange", "x", 0.4)
    for x in (-W / 2 + 1.4, W / 2 - 1.4): P.board(x - 1.3, x + 1.3, -D / 2 + 0.2, -D / 2 + 2.8, 0, 10.0, "orange", "z", 0.5); P.board(x - 1.3, x + 1.3, y1 - 2.8, y1 - 0.2, 0, 24, "orange", "z", 0.5)
    for z, h, c in ((9, 4.6, "dark"), (13.8, 4.6, "dark"), (18.8, 5.4, "orange")): P.board(-W / 2 + 2.6, W / 2 - 2.6, y1 - 2.3, y1 - 0.8, z, z + h, c, "x", 0.5)
    pad(P, own(P, "mattress", lambda: material("mattress", HP.weave_paint(16, 16, (148, 146, 96), (124, 122, 78), (148, 146, 96), 12, 6, 1.0, 0.2, 0.0).c, 0.95)), -W / 2 + 2, W / 2 - 2, -D / 2 + 2, y1 - 3, 7, 12.4, 0.6, 12, 12); drape(P, g, -W / 2 + 1.0, W / 2 - 1.0, -D / 2 + 1.0, y1 - 15, 13.8, (6.4, 6.4, 6.4, 1.0), 1.5, 0.5, 5.2, 1.2, (32, 32), 12, 0.7); pillow(P, g, (0, y1 - 8.6, 14.6), (16, 8.6, 5.2), 0.1); return P
def seat(name, W, seed):              # sofa / armchair: brass frame with bent legs, red woven seat, arched back
    P = Piece(name, seed); g = brass(P); D = 16; s = woven(P)
    for x in (-W / 2 + 2, W / 2 - 2):
        for y in (-D / 2 + 1.8, D / 2 - 1.8): claw_leg(P, x, y, 9.0, 0.85)
    P.box(-W / 2 + 1.4, W / 2 - 1.4, -D / 2 + 1.2, D / 2 - 1.2, 8.4, 11.4, 0.5, olive(P), "x"); P.tube([V3((x, -D / 2 + 1.0, 10.9)) for x in (-W / 2 + 1.4, 0, W / 2 - 1.4)], 1.0, g, 9); pad(P, s, -W / 2 + 2.4, W / 2 - 2.4, -D / 2 + 1.6, D / 2 - 2.0, 11.0, 14.4, 0.7, 14, 6)
    for sg in (-1, 1): P.tube([V3((sg * (W / 2 - 1.3), y, z)) for y, z in ((D / 2 - 1.6, 16.6), (2, 16.4), (-D / 2 + 2.0, 16.2), (-D / 2 + 0.4, 15.2), (-D / 2 + 0.7, 13.8))], 1.45, g, 10); P.tube([V3((sg * (W / 2 - 1.3), -D / 2 + 1.6, 9.5)), V3((sg * (W / 2 - 1.3), -D / 2 + 1.4, 15.8))], 1.0, g, 9); P.box(sg * (W / 2 - 1.3) - 0.5, sg * (W / 2 - 1.3) + 0.5, -D / 2 + 1.8, D / 2 - 1.6, 11, 16, 0.2, olive(P), "y")
    arched_back(P, W, D / 2 - 1.3, 9.0, 19.5, 31.0 if W < 40 else 30.0); return P
def sofa_corner():                    # the L of room 664: brass rim, red strip, no back
    P = Piece("Sofa_Corner", 33); g = brass(P); o = olive(P); s = woven(P, "red_strip", size=(16, 16))
    # cells (0,0) (0,1) (1,1) (2,1): the long arm along x in front of the short one -> outline round the middle of the 48 x 32 box
    A = (-24, 24, -16, 0); C = (-24, -8, -16, 16)
    for x, y in ((-21.6, -13.6), (21.6, -13.6), (21.6, -2.4), (-21.6, 13.6), (-10.4, 13.6)): claw_leg(P, x, y, 10.0, 0.9)
    for (x0, x1, y0, y1) in ((A[0], A[1], A[2], A[3]), (C[0], C[1], -1.0, C[3])): P.box(x0 + 1.2, x1 - 1.2, y0 + 1.2, y1 - 1.2 if y1 > 1 else y1 - 1.2, 9.0, 13.0, 0.5, o, "x")
    out = [(-24, -16), (24, -16), (24, 0), (-8, 0), (-8, 16), (-24, 16)]; q = [(-22.4, -14.4), (22.4, -14.4), (22.4, -1.6), (-9.6, -1.6), (-9.6, 14.4), (-22.4, 14.4)]; inn = [(-20.4, -12.4), (20.4, -12.4), (20.4, -3.6), (-11.6, -3.6), (-11.6, 12.4), (-20.4, 12.4)]; n = len(q)
    for i in range(n): a, b = q[i], q[(i + 1) % n]; P.tube([V3((a[0], a[1], 13.8)), V3((b[0], b[1], 13.8))], 2.1, g, 10); P.blob((a[0], a[1], 13.8), 2.15, g, n=12, m=8); P.tube([V3((a[0], a[1], 10.6)), V3((b[0], b[1], 10.6))], 1.0, g, 8)
    for (x0, x1, y0, y1) in ((-20.8, 20.8, -12.8, -3.2), (-20.8, -11.2, -4.6, 12.8)): pad(P, s, x0, x1, y0, y1, 12.8, 15.0, 0.6, 14, 6)
    return P
def stool():
    P = Piece("Stool_Castle", 35); g = brass(P)
    for x in (-5.6, 5.6):
        for y in (-5.6, 5.6): claw_leg(P, x, y, 10.0, 0.75)
    P.box(-7.0, 7.0, -7.0, 7.0, 9.4, 12.4, 0.5, olive(P), "x")
    for y in (-7.8, 4.6): P.box(-7.8, 7.8, y, y + 3.2, 12.0, 14.6, 0.8, g, "x")
    for x in (-7.8, 4.6): P.box(x, x + 3.2, -4.8, 4.8, 12.0, 14.56, 0.8, g, "y")
    pad(P, woven(P), -4.9, 4.9, -4.9, 4.9, 12.2, 14.6, 0.6, 8, 8); return P
def vanity():
    P = Piece("Dressing_Table", 37); m = marble(P); i = plain(P, "marble_dark", (92, 94, 102), 0.45, 0, 0.07, 76)
    for sg in (-1, 1): P.box(sg * 11.4 - 4.0, sg * 11.4 + 4.0, -7.0, 7.4, 0, 13.4, 0.5, m, "z"); [P.box(sg * 11.4 - 3.0, sg * 11.4 + 3.0, -7.5, -6.6, z, z + 3.6, 0.4, i, "x") for z in (1.2, 5.3, 9.3)]; [knob(P, sg * 11.4, -7.4, z + 1.8, 0.5, brass(P)) for z in (1.2, 5.3, 9.3)]
    P.box(-7.6, 7.6, 3.0, 7.0, 0, 13.0, 0.3, i, "x"); P.box(-7.8, 7.8, -6.6, -5.0, 9.8, 13.2, 0.4, m, "x"); P.box(-15.9, 15.9, -7.9, 7.9, 13.4, 16.0, 0.6, m, "x"); HP.cloth_patch(P, own(P, "red_mat", lambda: material("red_mat", HP.weave_paint(16, 9, (226, 52, 52), (196, 34, 36), (244, 110, 100), 14, 6, 1.0, 0.6, 0.0).c, 0.9)), -8.0, 8.0, -6.6, 2.6, 16.0, 0.3, 0.05, 12, 8)
    o = arch_line(20, 16.4, 34.0, 46.0); mir = lambda: material("mirror", (lambda p: (p.fill(np.abs(p.x * 0.8 + p.y * 0.5 - 9.5) - 0.8, (246, 248, 252), 0.6, 0.6), p.fill(np.abs(p.x * 0.8 + p.y * 0.5 - 12.0) - 0.3, (246, 248, 252), 0.4, 0.6), p.c)[-1])(Paint(16, 16, (176, 186, 200), 12, 0.03, 77)), 0.06, 0.2); slab(P, o[::-1], 1.2, 1.2, own(P, "mirror", mir), 5.8, centre=(0, 31)); P.tube([V3((a, 5.6, b)) for a, b in o], 1.15, brass(P), 10)
    for a, b in o[2:-2]: P.blob((a, 5.0, b + 0.2), 0.95, brass(P), n=9, m=6)
    P.blob((0, 4.6, 46.6), 1.7, plain(P, "ruby2", (206, 22, 18), 0.12, 0, 0.08, 12), (1, 0.7, 1.1), 12, 8); return P
def clock_fire():
    P = Piece("Fireplace_Clock", 39); m = marble(P); i = iron(P); dk = P.m("shade"); W = 32; olive(P)
    for sg in (-1, 1): P.box(sg * 12.4 - 3.4, sg * 12.4 + 3.4, -7.0, 7.6, 0, 27.6, 0.6, m, "z"); P.box(sg * 12.4 - 3.7, sg * 12.4 + 3.7, -7.5, -5.6, 0, 3.2, 0.5, m, "x"); P.box(sg * 12.4 - 3.7, sg * 12.4 + 3.7, -7.6, -5.6, 22.6, 25.0, 0.5, m, "x"); P.box(sg * 8.6 - 0.8, sg * 8.6 + 0.8, -6.6, -4.6, 0, 22.8, 0.4, olive(P), "z")
    P.box(-9.0, 9.0, -7.0, 7.0, 22.4, 27.6, 0.5, m, "x"); P.box(-9.2, 9.2, -6.8, -4.8, 20.6, 22.8, 0.4, olive(P), "x"); P.box(-8.8, 8.8, 5.6, 7.2, 0, 23, 0.1, dk); P.box(-9.0, 9.0, -5.4, 6, 0, 0.8, 0.2, P.m("darkstone")); P.box(-16.0, 16.0, -7.9, 7.9, 27.4, 30.4, 0.7, m, "x"); P.box(-15.2, 15.2, -7.2, 7.3, 30.2, 31.6, 0.3, dk, special={"+z": woven(P)})
    for k in range(8): x = -7 + 2 * k; P.tube([V3((x, -5.4, 0.8)), V3((x, -5.4, 10)), V3((x, -5.4, 18.6 + 1.6 * math.cos(x / 5.2)))], 0.42, i, 7)
    for z in (2.4, 17.0): P.tube([V3((x, -5.4, z)) for x in (-7.8, 0, 7.8)], 0.5, i, 7)
    co = plain(P, "coal2", (120, 34, 12), 0.95, 0, 0.45, 11, ((255, 52, 6), 0.55)); r = np.random.default_rng(8); [P.blob((r.uniform(-6, 6), r.uniform(-2.5, 3.5), 1.6), r.uniform(1.1, 1.8), co, (1, 1, 0.7), 8, 5, 0.15) for _ in range(9)]
    o = [(-6.6, 31.4)] + [(-6.6 * math.cos(a), 38.4 + 7.0 * math.sin(a)) for a in np.linspace(0, math.pi, 13)] + [(6.6, 31.4)]      # the clock
    for y0, y1, s in ((-3.6, 4.6, olive(P)),): F = [V3((a, y0, b)) for a, b in o]; K = [V3((a, y1, b)) for a, b in o]; n = len(o); P.grid([K, F], [[(j / n * 2, 0) for j in range(n)], [(j / n * 2, 0.4) for j in range(n)]], s, True); P.face(F, [(p.x / 16 + .5, p.z / 16) for p in F], s); P.face(K[::-1], [(p.x / 16 + .5, p.z / 16) for p in K[::-1]], s)
    P.tube([V3((a, -3.7, b)) for a, b in o], 0.8, brass(P), 9)
    def dial():
        p = Paint(10, 10, (238, 236, 226), 28, 0.02, 78); p.fill(np.abs(p.disc(5, 5, 4.4)) - 0.2, (190, 30, 26), 0.05)
        for k in range(12): a = tau * k / 12; p.fill(p.line([(5 + 3.3 * math.sin(a), 5 + 3.3 * math.cos(a)), (5 + 3.95 * math.sin(a), 5 + 3.95 * math.cos(a))], 0.32), (40, 36, 40), 0.05)
        p.fill(p.line([(5, 5), (5, 8.0)], 0.34), (30, 28, 32), 0.05); p.fill(p.line([(5, 5), (6.9, 4.2)], 0.42), (30, 28, 32), 0.05); p.fill(p.disc(5, 5, 0.42), (190, 150, 50), 0.05); return material("clock_dial", p.c, 0.5)
    d = own(P, "clock_dial", dial); c = [V3((4.3 * math.cos(a), -3.95, 38.2 + 4.3 * math.sin(a))) for a in np.linspace(0, tau, 33)[:-1]]; P.face(c, [(.5 + p.x / 8.9, .5 + (p.z - 38.2) / 8.9) for p in c], d); P.tube([p + V3((0, -0.1, 0)) for p in c], 0.5, brass(P), 8, closed=True)
    return P, [("Fire", (-3.2, 0.0, 2.2), 8.0), ("Fire", (2.6, 0.6, 2.4), 9.5), ("Light", (0, -10.5, 9.0), 1.0)]
def night():
    P = Piece("Nightstand", 41); B = case(P, 32, 16, 16, foot=0); drawers_(P, B, 2, 2); 
    for y in (-8.2, 6.4): P.board(-16.0, 16.0, y, y + 1.7, 15.2, 16.9, "orange", "x", 0.4)
    for x in (-16.0, 14.3): P.board(x, x + 1.7, -6.5, 6.4, 15.2, 16.88, "orange", "y", 0.4)
    P.box(-14.4, 14.4, -6.6, 6.5, 15.6, 16.3, 0.05, P.m("shade"), special={"+z": own(P, "green_felt", lambda: material("green_felt", HP.weave_paint(28, 13, (34, 104, 44), (24, 80, 34), (34, 104, 44), 10, 6, 1.0, 0.2, 0.0).c, 0.95))}); return P
def night_small():
    P = Piece("Nightstand_Small", 42); B = case(P, 16, 16, 16, foot=0); drawers_(P, B, 1, 2); 
    for y in (-8.2, 6.4): P.board(-8.0, 8.0, y, y + 1.7, 15.2, 16.9, "orange", "x", 0.4)
    for x in (-8.0, 6.3): P.board(x, x + 1.7, -6.5, 6.4, 15.2, 16.88, "orange", "y", 0.4)
    P.box(-6.4, 6.4, -6.6, 6.5, 15.6, 16.3, 0.05, P.m("shade"), special={"+z": own(P, "green_felt", lambda: material("green_felt", HP.weave_paint(13, 13, (34, 104, 44), (24, 80, 34), (34, 104, 44), 10, 6, 1.0, 0.2, 0.0).c, 0.95))}); return P

def drawers_(P, B, cols, rows):
    w = (B[1] - B[0]) / cols; h = (B[5] - 1.6) / rows
    for i in range(cols):
        for j in range(rows): drawer(P, B[0] + w * i + 0.3, B[0] + w * (i + 1) - 0.3, 1.6 + h * j, 1.6 + h * (j + 1), B[2])
        if i: P.board(B[0] + w * i - 0.6, B[0] + w * i + 0.6, B[2] - 0.42, B[2] + 1, 1.4, B[5], "orange", "z", 0.25)
def block(P, W, D, H, top):           # kitchen block: upright boards with light joints, a slab on top
    hx, hy = W / 2 - 0.3, D / 2 - 0.3; P.box(-hx + 1, hx - 1, -hy + 1, hy - 1, 0.1, H - 2, 0.1, P.m("shade"))
    for sg in (-1, 1):
        for L, long in ((2 * hx, True), (2 * hy, False)):
            n = round(L / 7.6); a0 = -L / 2
            for i in range(n):
                a, b = a0 + L * i / n, a0 + L * (i + 1) / n; q = sorted((sg * (hy if long else hx), sg * ((hy if long else hx) - 1.2)))
                if long: P.board(a + 0.5, b - 0.5, q[0], q[1], 0, H - 2.2, "dark", "z", 0.25)
                else: P.board(q[0], q[1], a + 0.5, b - 0.5, 0, H - 2.2, "dark", "z", 0.25)
            for i in range(n + 1):
                a = a0 + L * i / n; q = sorted((sg * ((hy if long else hx) + 0.05), sg * ((hy if long else hx) - 0.9)))
                if long: P.board(a - 0.55, a + 0.55, q[0], q[1], 0, H - 2.2, "orange", "z", 0.25)
                else: P.board(q[0], q[1], a - 0.55, a + 0.55, 0, H - 2.2, "orange", "z", 0.25)
    if top == "slate": P.box(-W / 2, W / 2, -D / 2, D / 2, H - 2.4, H, 0.7, grey_top(P), "x"); return
    P.boards("x", -W / 2, W / 2, round(W / 8), (-D / 2, D / 2), H - 2.4, H, "orange", jit=0.15)
    for i in range(round(W / 8)): [P.blob((-W / 2 + 4 + 8 * i, y, H + 0.02), 0.45, steel(P), (1, 1, 0.5), 8, 5) for y in (-D / 2 + 2, D / 2 - 2)]
def hotplate(): P = Piece("Hotplate", 43); block(P, 32, 32, 16, "slate"); i = iron(P); P.lathe((0, 0, 16), [(9.0, -0.1), (9.0, 0.5), (8.2, 0.9), (7.2, 0.6), (5.4, 0.5), (5.0, 0.8), (0.02, 1.0)], i, 32); return P
def kitchen_counter(): P = Piece("Kitchen_Counter", 45); block(P, 64, 16, 16, "wood"); pot(P, -14.5, 0.4, 16, 6.4, 10.0); pot(P, 17.5, 0.4, 16, 6.4, 10.0); return P
def grill():
    P = Piece("Grill", 47); t = own(P, "tile_olive", lambda: material("tile_olive", HP.weave_paint(16, 16, (166, 166, 118), (140, 140, 96), (166, 166, 118), 14, 6, 2.0, 0.2, 0.0).c, 0.6)); W, D, H = 48, 16, 16; r = steel(P); i = iron(P)
    for y0, y1 in ((-7.8, -5.6), (5.6, 7.8)): P.box(-23.8, 23.8, y0, y1, 0, H - 1.4, 0.4, t, "x", 16)
    for x0, x1 in ((-23.8, -21.6), (21.6, 23.8)): P.box(x0, x1, -5.7, 5.7, 0, H - 1.4, 0.4, t, "y", 16)
    for y in (-8.0, 5.4): P.box(-24, 24, y, y + 2.6, H - 1.8, H, 0.6, r, "x")
    for x in (-24, 21.4): P.box(x, x + 2.6, -5.5, 5.5, H - 1.8, H - 0.02, 0.6, r, "y")
    P.box(-21.7, 21.7, -5.7, 5.7, 0.5, 9.6, 0.1, P.m("shade")); co = plain(P, "coal3", (120, 34, 12), 0.95, 0, 0.45, 11, ((255, 60, 8), 1.1)); a = P.m("ash"); g = np.random.default_rng(4)
    for k in range(40): P.blob((g.uniform(-20.5, 20.5), g.uniform(-4.8, 4.8), 10.2), g.uniform(0.9, 1.5), co if k % 2 else a, (1, 1, 0.7), 7, 5, 0.15)
    for k in range(14): x = -19.5 + 3 * k; P.tube([V3((x, -5.8, H - 0.8)), V3((x, 5.8, H - 0.8))], 0.3, i, 6, caps=False)
    m = plain(P, "roast2", (186, 104, 34), 0.5, 0, 0.22, 79)
    for x in (-7.5, 9.0):
        P.blob((x, 0, H + 2.4), 4.2, m, (1.12, 0.92, 0.82), 18, 12, 0.05)
        for sg in (-1, 1): P.blob((x + 2.8, sg * 2.6, H + 1.6), 1.8, m, (1.5, 0.8, 0.8), 10, 7); P.tube([V3((x + 4.6, sg * 2.7, H + 1.4)), V3((x + 6.6, sg * 3.0, H + 1.3))], [0.55, 0.45], plain(P, "s_bone", (206, 202, 188), 0.7, 0, 0.08, 11), 7)
    return P, [("Lantern", (0, 0, 14.0), 4.0)]
def stove():
    P = Piece("Stove", 49); block(P, 48, 32, 16, "slate"); i = iron(P); marks = []
    for x, y, p in ((-11, -5, True), (-10, 8, False), (6, -8, True), (11, 6, True)):
        P.lathe((x, y, 16), [(4.4, -0.05), (4.4, 0.7), (3.9, 0.9), (3.4, 0.5), (0.02, 0.3)], i, 22)
        for k in range(4): a = tau * (k + 0.5) / 4; P.tube([V3((x + 4.0 * math.cos(a), y + 4.0 * math.sin(a), 16.6)), V3((x + 3.9 * math.cos(a), y + 3.9 * math.sin(a), 19.4)), V3((x + 2.4 * math.cos(a), y + 2.4 * math.sin(a), 19.7))], 0.36, i, 6)
        marks.append(("Fire", (x, y, 16.4), 3.4 if p else 7.0))
        if p: pot(P, x, y, 19.8, 3.7, 4.2, lid=False)
    return P, marks
def feast():
    P = Piece("Banquet_Laid", 51); table_gold(P, 128, 48, 16, "gold_top_long"); z = 15.7; w = linen(P)
    for x, y, t in ((-42, 8, 0.4), (40, -8, 2.2)): dish(P, x, y, z, 7.0, t)
    P.box(-12.5, 12.5, -7.6, 7.6, z, z + 1.0, 0.4, gold(P), "x"); m = plain(P, "roast_dark", (104, 74, 40), 0.55, 0, 0.25, 80); P.blob((0, 0, z + 4.6), 6.4, m, (1.35, 0.85, 0.72), 20, 13, 0.06); g = np.random.default_rng(7)
    for sg in (-1, 1): P.blob((6.5, sg * 4.0, z + 3.0), 2.4, m, (1.5, 0.75, 0.75), 12, 8)
    for k in range(16): a = tau * k / 16; P.blob((10.6 * math.cos(a), 6.2 * math.sin(a), z + 1.5), 1.1, P.m(("green", "red", "yellow")[k % 3]), (1, 1, 0.8), 8, 5, 0.1)
    P.lathe((-20, 14, z), [(0.02, 0), (1.9, 0), (2.7, 1.6), (2.9, 4.0), (2.0, 6.0), (2.3, 7.0), (1.7, 6.8)], w, 18)
    for k in range(5): a = tau * k / 5; e = V3((-20 + 1.8 * math.cos(a), 14 + 1.8 * math.sin(a), z + 10.5 + k % 2)); P.tube([V3((-20, 14, z + 5)), e], 0.2, P.m("green"), 5); P.blob(e, 1.05, "red", n=9, m=6, lump=0.1)
    for x, y in ((-54, 2), (-34, 18), (-2, 17), (28, 15), (54, 8), (50, -18), (24, -16), (-26, -14)): P.lathe((x, y, z), [(0.02, 0), (1.2, 0), (1.5, 3.2), (1.3, 3.25), (1.2, 2.6), (0.02, 2.5)], plain(P, "water_glass", (176, 206, 236), 0.1, 0, 0.03, 81), 14)
    for x, y in ((-28, 4), (-14, 13), (16, 4), (22, -6), (-10, -15), (44, 12)): P.lathe((x, y, z), [(0.02, 0), (1.6, 0), (2.4, 0.5), (2.3, 0.65), (0.02, 0.3)], w, 16)
    for x, y in ((-46, -10), (12, -16)): soup(P, x, y, z, 1.0)
    P.lathe((56, -8, z), [(0.02, 0), (2.4, 0), (4.0, 1.6), (4.4, 3.4), (4.0, 3.5), (3.8, 2.6)], w, 24); P.blob((56, -8, z + 2.6), 3.6, P.m("yellow"), (1, 1, 0.5), 16, 9, 0.04); jug(P, 10, 13, z, 1.5)
    for x, y in ((-50, 12), (-33, 3), (31, -2), (48, -3)): P.box(x - 0.25, x + 0.25, y - 2.6, y + 2.6, z, z + 0.3, 0.1, steel(P)); P.box(x + 0.9, x + 1.4, y - 2.6, y + 2.6, z, z + 0.3, 0.1, steel(P))
    return P
def crate(): P = HP.plank_block("Plank_Crate", 32, 48, 16, "x", 4, 2, 53, 0.0); [P.blob((-12 + 8 * i, y, 16.1), 0.5, steel(P), (1, 1, 0.5), 8, 5) for i in range(4) for y in (-21.5, 21.5)]; return P
def railing():
    P = Piece("Railing", 55); m = marble(P); P.box(-8, 8, -2.6, 2.6, 0, 2.2, 0.4, m, "x"); P.box(-8, 8, -2.8, 2.8, 17.0, 20.0, 0.8, m, "x")
    for x in (-4, 4): P.lathe((x, 0, 2.0), [(1.9, 0), (2.0, 0.8), (1.3, 1.6), (1.6, 3.0), (2.3, 5.0), (2.1, 7.0), (1.2, 9.6), (1.0, 11.4), (1.5, 12.4), (1.3, 13.2), (1.9, 14.2), (1.9, 15.2)], m, 16)
    return P
def library():
    P = Piece("Library_Shelf", 57); redwood(P); own(P, "red_dark", lambda: wood_map("red_dark", (66, 18, 14), 4, 25, 256, 0.6, 0.6)); W, H = 80, 80; B = case(P, W, 16, H, "red_dark", "red_wood", "red_wood", "red_dark"); y = B[2]; g = plain(P, "ruby2", (206, 22, 18), 0.12, 0, 0.08, 12)
    P.board(-W / 2 - 0.2, W / 2 + 0.2, y - 1.9, y + 1, 72, 78.6, "red_wood", "x", 0.9); P.board(-W / 2 - 0.6, W / 2 + 0.6, y - 2.4, y + 1, 70.6, 72.2, "red_wood", "x", 0.6)
    for sg in (-1, 1):
        c = sg * (W / 2 - 4.6); P.board(c - 4.2, c + 4.2, y - 1.2, y + 0.4, 0, 70.6, "red_wood", "z", 0.5)
        for k in range(5): z = 9 + 13.4 * k; P.blob((c, y - 1.5, z), 1.35, g, (1, 0.6, 1), 12, 8); P.tube([V3((c + 2.5 * math.cos(a), y - 1.3, z + 5.2 * math.sin(a))) for a in np.linspace(0, tau, 21)[:-1]], 0.36, P.m("red_wood"), 6, closed=True)
    a, b = -W / 2 + 9.2, W / 2 - 9.2; z0 = 13.0; P.board(a, b, y - 0.4, y + 1, 1.0, z0 - 1.4, "red_wood", "x", 0.4)
    for i in range(3): P.board(a + (b - a) * i / 3 + 0.8, a + (b - a) * (i + 1) / 3 - 0.8, y - 0.9, y, 2.4, z0 - 2.8, "red_dark", "x", 0.5)
    P.board(a, b, y - 0.4, y + 1, 63.6, 70.6, "red_dark", "x", 0.4); st = (63.6 - z0) / 4
    for k in range(4):
        z = z0 + st * k; P.board(a - 0.3, b + 0.3, y - 0.8, B[3], z - 1.4, z, "red_wood", "x", 0.3)
        for q in range(3): u = a + (b - a) * q / 3; books(P, u + 0.4, u + (b - a) / 3 - 0.4, y + 1.0, z, st - 1.8, 8.0, ("blue", "sky", "tan", "blue", "violet", "red"), 0.95, 200 + 5 * k + q)
    return P
def grand_piano():
    import model3d, piano
    J = json.load(open(os.path.join(HERE, "piano", "params_light.json"))); parts, lid = model3d.build(J); a = -J["L"] / 2; k = model3d.Mesh(); w0, w1 = J["kv0"] + 1.9, J["kv1"] - 1.9; n = 26; w = (w1 - w0) / n
    for i in range(1, n):
        if i % 7 not in (0, 3): model3d.obox(k, J, a - J["kd"] + 2.6, a - 1.3, w0 + w * i - w * 0.27, w0 + w * i + w * 0.27, J["kz1"] - 0.05, J["kz1"] + 0.35, 0.1, 0.05, "black")
    M = model3d.merge(parts + [lid, k]); M.fix(); P = Piece("Grand_Piano", 59); S = {"wood": plain(P, "piano_black", (22, 21, 26), 0.12, 0, 0.05, 82), "black": plain(P, "key_black", (16, 15, 18), 0.4, 0, 0.05, 83), "brass": brass(P), "iron": plain(P, "piano_plate", (176, 138, 52), 0.35, 0.35, 0.08, 84), "keys": linen(P)}
    xs = [v[0] for v in M.V]; ys = [v[1] for v in M.V]; cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    for f, g in zip(M.F, M.G): q = [V3((M.V[i][0] - cx, -(M.V[i][1] - cy), M.V[i][2])) for i in f[::-1]]; P.face(q, [(p.x / 32 % 1, p.z / 32 % 1) for p in q], S[g])
    return P
def gold_table(name, W, D): P = Piece(name, 61); table_gold(P, W, D, 16, name + "_top"); return P
L = {"Bookcase_Castle": bookcase, "Wardrobe_Castle": wardrobe, "Wardrobe_Grand": wardrobe_big, "Sideboard_Low": lambda: sideboard("Sideboard_Low", 16, 1, 9), "Sideboard": lambda: sideboard("Sideboard", 32, 2, 11), "Plate_Cupboard": plate_cupboard, "Dresser": dresser, "Library_Shelf": library, "Pool": pool, "Spear_Rack_Long": lambda: spear_rack("Spear_Rack_Long", 48, 6),
     "Bed_Castle": lambda: castle_bed("Bed_Castle", 32, 48, False, 21), "Bed_Grand": lambda: castle_bed("Bed_Grand", 48, 64, True, 23), "Bed_Guard": bed_guard, "Armchair": lambda: seat("Armchair", 32, 29), "Sofa_Castle": lambda: seat("Sofa_Castle", 64, 31), "Sofa_Corner": sofa_corner, "Stool_Castle": stool, "Dressing_Table": vanity, "Fireplace_Clock": clock_fire, "Nightstand": night, "Nightstand_Small": night_small,
     "Hotplate": hotplate, "Kitchen_Counter": kitchen_counter, "Grill": grill, "Stove": stove, "Table_Gold": lambda: gold_table("Table_Gold", 48, 48), "Table_Gold_Side": lambda: gold_table("Table_Gold_Side", 48, 32), "Banquet": lambda: gold_table("Banquet", 128, 48), "Banquet_Laid": feast, "Plank_Crate": crate, "Railing": railing, "Grand_Piano": grand_piano}
for n, f in L.items():
    if ONLY and n not in ONLY.split(","): continue
    P = f(); P, m = P if isinstance(P, tuple) else (P, ()); done(P, m)
if objs: G.group_sheet(objs, "moebel" if not ONLY else "probe", 620 if not ONLY else float(os.environ.get("WIDE", "120")), (2200, 1500) if not ONLY else (1200, 700), ((0, 26),), samples=14, gap=12, rows=5 if not ONLY else 1)
