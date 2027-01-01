"""SMALL THINGS OF MIR TOWER (rooms 750..784).   ONLY=Torch python3 remake/tools/build_asset.py mir_things   -> mir_things/<name>.glb (LOCAL)
Garlic, Purple_Jewel, Red_Jewel, Barrier (Mir's false wall), Key_Door, Holy_Sign (775), Curtain, Rug, Shelf_32 / _48 / _80 (759, 784).  Torch: origin = foot of the holder on the wall, the wall behind it (the thing looks to -y).  Kit: lib/mirkit.py."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import gameprop as G
from homeprops import Piece, tau
from mathutils import Matrix, Vector
G.start(); G.SMALL = True
import mirkit as K
import numpy as np
from gameprop import Paint
from joinery import iron, plain, own, gold, steel, redwood, case, books
V3 = Vector
def torch():
    """a stick of wood in an iron holder, leaning out of the wall, 26 high"""
    P = Piece("Torch", 3); i, b, d = iron(P), K.board(P), K.board_dark(P); P.box(-1.9, 1.9, -.9, .4, -2, 12.5, .4, i, "z", 16)
    for z in (0, 10.6): P.blob((0, -1.0, z), .7, i, (1, .6, 1), 8, 4)
    a, e = V3((0, -1.9, -1.4)), V3((0, -7.4, 15.5)); P.tube([a, a.lerp(e, .5), e], [.95, 1.15, 1.5], b, 9, vlen=16)
    for z, y in ((2.6, -3.2), (8.6, -5.2)): P.tube([V3((1.9, -.6, z)), V3((2.0, y, z)), V3((1.0, y - 1.9, z)), V3((-1.0, y - 1.9, z)), V3((-2.0, y, z)), V3((-1.9, -.6, z))], .42, i, 6)
    P.lathe((0, 0, 0), [(1.5, -1.6), (2.0, -.6), (2.2, .8), (1.9, 2.0), (.02, 2.5)], P.m("ember"), 10, M=Matrix.Translation(e) @ Matrix.Rotation(-.3, 4, "X")); P.lathe((0, 0, 0), [(1.65, -2.6), (2.15, -2.3), (2.15, -1.5), (1.7, -1.2)], d, 10, M=Matrix.Translation(e) @ Matrix.Rotation(-.3, 4, "X"))
    o = P.build(44); G.export(o, "Torch", [("Fire", (0, -7.6, 16.8), 6.5)])
def shelf(W, name, seed):
    """bookcase like Library_Shelf of recipes/castle_furniture.py (Mir's library), W wide, 80 high, 16 deep; front to -y"""
    P = Piece(name, seed); own(P, "red_wood", lambda: G.wood("red_wood", (146, 66, 24), 4, 24, 512, .62, .9)); own(P, "red_dark", lambda: G.wood("red_dark", (74, 30, 14), 4, 25, 256, .6, .6)); H = 80; B = case(P, W, 16, H, "red_dark", "red_wood", "red_wood", "red_dark"); y = B[2]; g = plain(P, "ruby2", (206, 22, 18), .12, 0, .08, 12); P.board(-W / 2 - .2, W / 2 + .2, y - 1.9, y + 1, 72, 78.6, "red_wood", "x", .9); P.board(-W / 2 - .6, W / 2 + .6, y - 2.4, y + 1, 70.6, 72.2, "red_wood", "x", .6)
    for sg in (-1, 1): c = sg * (W / 2 - 3.6); P.board(c - 3.2, c + 3.2, y - 1.2, y + .4, 0, 70.6, "red_wood", "z", .5); [P.blob((c, y - 1.5, 9 + 13.4 * k), 1.25, g, (1, .6, 1), 10, 6) for k in range(5)]
    a, b = -W / 2 + 7.2, W / 2 - 7.2; z0 = 13.0; P.board(a, b, y - .4, y + 1, 1.0, z0 - 1.4, "red_wood", "x", .4); P.board(a, b, y - .4, y + 1, 63.6, 70.6, "red_dark", "x", .4); st = (63.6 - z0) / 4; n = max(1, round((b - a) / 20))
    for k in range(4):
        z = z0 + st * k; P.board(a - .3, b + .3, y - .8, B[3], z - 1.4, z, "red_wood", "x", .3)
        for q in range(n): u = a + (b - a) * q / n; books(P, u + .4, u + (b - a) / n - .4, y + 1.0, z, st - 1.8, 8.0, ("blue", "sky", "tan", "blue", "violet", "red"), .95, seed * 50 + 5 * k + q)
    G.export(P.build(42), name)
def curtain():
    """red curtain 128 wide, 78 high, with a scalloped top and golden hems (Mir's room)"""
    P = Piece("Curtain", 9); n = 192
    def cloth():
        p = Paint(32, 80, (186, 22, 26), 10, .03, 760); t = p.noise(3.0) * .5 + p.noise(1.0) * .3; p.c *= (1 + .10 * t + .10 * np.sin(p.x * tau / 4))[..., None]; return G.material("mir_curtain", p.c, .82, double=True)
    c = own(P, "mir_curtain", cloth); g = gold(P); rows = []; uv = []; W = 128
    fold = lambda x, k: -3.4 - (1.5 + 1.6 * k) * math.sin(x * tau / 8.0 + .5 * math.sin(x * .21)) - .7 * k * math.sin(x * tau / 5.1 + 1)
    for j in range(15): k = j / 14; z = 72 * (1 - k) + 2.0; rows.append([V3((-W / 2 + W * i / n, fold(W * i / n, k), z + (.8 * math.sin(i * .9) if j == 14 else 0))) for i in range(n + 1)]); uv.append([(W * i / n / 32, z / 80) for i in range(n + 1)])
    P.grid(rows[::-1], uv[::-1], c)
    for i in range(n // 4): x = -W / 2 + W * (i + .5) / (n / 4); P.blob((x, fold(x + W / 2, 1) - .4, 3.0), 1.25, g, (1, .8, 1.2), 7, 5)
    P.tube([V3((-W / 2 + W * i / n, fold(W * i / n, 1) - .3, 5.2)) for i in range(n + 1)], .55, g, 5, vlen=8)
    P.box(-W / 2, W / 2, -4.6, -1.8, 73, 76, .8, P.m("dark"), "x")
    for q in range(4):                                    # the valance: four swags with a golden hem
        x0 = -W / 2 + 32 * q; m = 28; R = []; U = []
        for j in range(9):
            k = j / 8; R.append([V3((x0 + 32 * i / m, -7.6 - 2.2 * math.sin(math.pi * i / m) * math.sin(math.pi * k * .9) - .5 * math.sin(k * tau * 2.5), 77 - (3.5 + 15.5 * math.sin(math.pi * i / m) ** .8) * k)) for i in range(m + 1)]); U.append([(i / m, 1 - .25 * k) for i in range(m + 1)])
        P.grid(R[::-1], U[::-1], c); P.tube(R[-1], .75, g, 6, vlen=8); P.blob((x0, -7.2, 74.4), 2.0, g, (1, .9, 1.4), 10, 7)
    P.blob((W / 2, -7.2, 74.4), 2.0, g, (1, .9, 1.4), 10, 7); G.export(P.build(50), "Curtain")
def rug():
    """Mir's carpet, 156 x 156: dark red with double golden borders, crossed corners, a round sign in the middle (own drawing after the original's)"""
    S = 156.0; p = Paint(S, S, (116, 12, 14), 8, .03, 761); G1, DK = (186, 146, 44), (44, 10, 8); X, Y = p.x - S / 2, p.y - S / 2; e = S / 2 - np.maximum(np.abs(X), np.abs(Y)); q = np.minimum(np.abs(X), np.abs(Y)); r = np.hypot(X, Y); an = np.arctan2(Y, X)
    def band(d, w, step, u):                              # golden braid: two cords and a row of lozenges
        p.fill(np.abs(d) - w / 2 - .7, DK, .3, .9); p.fill(np.abs(np.abs(d) - w / 2) - .5, G1, .2); v = (u / step) % 1 - .5; p.fill(np.abs(v) * step * .8 + np.abs(d) - w * .36, G1, .25); p.fill(np.abs(v) * step * .8 + np.abs(d) - w * .14, DK, .2)
    band(S / 2 - np.abs(X) - 3.4, 5.0, 6.0, Y); band(S / 2 - np.abs(Y) - 3.4, 5.0, 6.0, X); band(np.abs(X) - S / 2 + 20, 5.0, 6.0, Y); band(np.abs(Y) - S / 2 + 20, 5.0, 6.0, X)
    band(r - 25.5, 5.6, 6.2, an * 25.5); p.fill(np.abs(r - 20) - .45, G1, .2); d = np.abs(X) + np.abs(Y); p.fill(np.abs(d - 27.5) - .6, G1, .2); p.fill(np.abs(np.maximum(np.abs(X), np.abs(Y)) - 14.0) - .5, G1, .2); band(r - 7.6, 3.0, 4.0, an * 7.6); p.fill(r - 3.2, G1, .25); p.fill(r - 1.7, DK, .25)
    for k in range(4): a = k * math.pi / 2; cx, cy = 32.5 * math.cos(a), 32.5 * math.sin(a); u = (X - cx) * math.cos(a) + (Y - cy) * math.sin(a); v = -(X - cx) * math.sin(a) + (Y - cy) * math.cos(a); p.fill(np.maximum(-u - 2, u + np.abs(v) * 1.2 - 4), G1, .3)
    for k in range(8): a = (k + .5) * math.pi / 4; cx, cy = 16.4 * math.cos(a), 16.4 * math.sin(a); p.fill(np.abs(np.hypot(X - cx, Y - cy) - 1.9) - .45, G1, .2)
    weave = np.sin(p.y * tau / 1.2) * np.sin(p.x * tau / 2.4 + np.floor(p.y / .6) * math.pi); p.c *= (1 + .10 * weave + .06 * p.noise(6.0))[..., None]; P = Piece("Rug", 5); s = P.custom(G.material("mir_rug", p.c, .95, normal=weave * .5 + p.H)); h = S / 2; g = gold(P)
    P.box(-h, h, -h, h, 0, .9, .3, P.m("red"), "x", 32); P.face([V3((-h + .3, -h + .3, .93)), V3((h - .3, -h + .3, .93)), V3((h - .3, h - .3, .93)), V3((-h + .3, h - .3, .93))], [(0, 0), (1, 0), (1, 1), (0, 1)], s); G.export(P.build(40), "Rug")
def barrier():
    """Mir's wall that is not there: a block of bricks 16 x 16 x 48 that stands in the way until he lets one pass"""
    P = Piece("Barrier", 7)
    for k in range(4): M = Matrix.Rotation(k * math.pi / 2, 4, "Z") @ Matrix.Translation((-8, -8, 0)); K.bricks(P, 0, 16, 0, 48, M, (), 8 * (k % 2), 40 + k)
    P.face([V3((-8, -8, 48)), V3((8, -8, 48)), V3((8, 8, 48)), V3((-8, 8, 48))], [(0, 0), (.5, 0), (.5, .5), (0, .5)], K.small_mat(P, 0)); G.export(P.build(40), "Barrier")
def garlic():
    """bulb of garlic with its dried stalk, 12 high"""
    P = Piece("Garlic", 11); w = plain(P, "garlic_skin", (236, 226, 208), .55, 0, .06, 770, size=8); v = plain(P, "garlic_vein", (186, 140, 168), .6, 0, .1, 771); st = plain(P, "garlic_stalk", (198, 178, 122), .8, 0, .12, 772); rows = []; n = 48
    prof = [(.6, 0), (2.6, .35), (4.4, 1.5), (5.2, 3.2), (4.9, 5.0), (3.5, 6.7), (1.9, 7.9), (1.1, 9.0), (.8, 10.2)]
    for r, z in prof: rows.append([V3(((r * (1 - .17 * abs(math.sin(4 * tau * i / n / 2)) ** 6 * (1 if .3 < z < 8 else .3))) * math.cos(tau * i / n), (r * (1 - .17 * abs(math.sin(4 * tau * i / n / 2)) ** 6 * (1 if .3 < z < 8 else .3))) * math.sin(tau * i / n), z)) for i in range(n + 1)])
    P.grid(rows, [[(i / n * 2, z / 11) for i in range(n + 1)] for r, z in prof], w)
    for k in range(12): a = tau * (k + .5) / 12; P.tube([V3((r * 1.005 * math.cos(a), r * 1.005 * math.sin(a), z)) for r, z in prof[1:7]], [.05, .10, .12, .12, .10, .05], v, 4)
    P.tube([V3((0, 0, 9.4)), V3((.2, 0, 11.0)), V3((.9, .3, 12.6)), V3((2.2, .5, 13.4))], [.85, .7, .6, .45], st, 8)
    for k in range(9): a = tau * k / 9; P.tube([V3((.5 * math.cos(a), .5 * math.sin(a), .4)), V3((1.4 * math.cos(a), 1.4 * math.sin(a), -.1)), V3((2.2 * math.cos(a + .4), 2.2 * math.sin(a + .4), .1))], [.16, .12, .05], st, 4)
    G.export(P.build(60), "Garlic")
def jewel(red=False):
    """Tall coloured crystal between two clear shoulders, inventory 40 and 42."""
    name = "Red_Jewel" if red else "Purple_Jewel"
    P = Piece(name, 13)
    colours = ([(157, 8, 24), (233, 27, 21), (251, 67, 45)] if red else
               [(31, 14, 70), (59, 20, 112), (88, 52, 141)])
    colours += [(157, 184, 190), (222, 230, 235), (98, 134, 140)]
    mats = [plain(P, name + str(k), c, .14, .14, .015, 773 + k) for k, c in enumerate(colours)]
    # The clear cut runs around the narrow ends of the core. The two deep
    # centre facets carry a pale transverse glint on both reading faces.
    def section(height, w, core, depth):
        return [V3((x, y, height)) for x, y in (
            (w, 0), (core, depth * .78), (0, depth), (-core, depth * .78),
            (-w, 0), (-core, -depth * .78), (0, -depth), (core, -depth * .78))]
    rows = [section(*s) for s in [(0, .22, .13, .2), (1.3, 1.65, 1.13, 1.4),
            (5.7, 5.55, 1.94, 2.85), (7.5, 5.6, 1.94, 3.0),
            (8.35, 4.65, 1.93, 2.88), (11.8, 1.72, 1.15, 1.5), (13, .22, .13, .2)]]
    for k, (bottom, top) in enumerate(zip(rows, rows[1:])):
        for j in range(8):
            i = (j + 1) % 8
            face = j % 4
            if face in (0, 3):
                tone = ([5, 3, 3, 4, 4, 5] if face == 0 else [5, 4, 4, 3, 3, 5])[k]
            else:
                tone = ([0, 1, 1, 1, 2, 1] if face == 1 else [0, 0, 0, 1, 1, 0])[k]
            if k == 3 and face in (1, 2):
                tone = 4 if face == 1 else 3
            uv = [(0, 0), (1, 0), (1, 1)]
            P.face([bottom[j], bottom[i], top[i]], uv, mats[tone])
            P.face([bottom[j], top[i], top[j]], [(0, 0), (1, 1), (0, 1)], mats[tone])
    for row in (rows[0][::-1], rows[-1]):
        P.face(row, [(v.x, v.y) for v in row], mats[3])
    G.export(P.build(1), name)


def holy_sign():
    """golden sign of the goddess on the wall over the priest: a staff with two crescents and a red stone, 26 high"""
    P = Piece("Holy_Sign", 15); g = gold(P); b = K.board_dark(P); P.box(-6.5, 6.5, -.6, .4, -10, 9, .6, b, "z", 32); P.tube([V3((0, -1.6, -13)), V3((0, -1.6, 13))], [.7, .7], g, 8)
    for z, r in ((13, 1.3), (-13, .9)): P.blob((0, -1.6, z), r, g, (1, 1, 1.5), 10, 7)
    for sg in (-1, 1): P.tube([V3((sg * (6.4 + .2 - 5.6 * math.cos(a)), -1.8, 2.5 + 5.4 * math.sin(a))) for a in np.linspace(-1.1, 1.45, 14)], [.3 + .75 * math.sin(math.pi * k / 13) for k in range(14)], g, 8)
    P.tube([V3((-7.5, -1.7, 0)), V3((7.5, -1.7, 0))], .45, g, 7); P.blob((0, -2.4, 1.6), 1.7, plain(P, "ruby2", (206, 22, 18), .12, 0, .08, 12), (1, .7, 1.2), 12, 8); G.export(P.build(50), "Holy_Sign")
def key_door():
    """the locked door of the tower: iron bars on dark planks under a round arch, a lock plate in the middle, 31 wide, 46 high; origin on the floor in its middle"""
    P = Piece("Key_Door", 17); i = iron(P); d = K.lattice(P); s = steel(P); top = lambda x: 28 + 17.5 * math.sqrt(max(0, 1 - (x / 15.8) ** 2))
    for k in range(5): x = -12.4 + 6.2 * k; P.box(x - 3.0, x + 3.0, .2, 2.4, 0, min(top(x - 3), top(x + 3)), .4, d, "z", 32, off=(k * .2, k * .13))
    for k in range(6): x = -14.5 + 5.8 * k; P.tube([V3((x, -.6, 0)), V3((x, -.6, top(x) - .6))], .95, i, 8); P.blob((x, -.6, top(x) - 1), 1.2, i, (1, 1, 1.2), 8, 5)
    for z in (6, 18, 32): P.box(-15.4, 15.4, -1.4, .4, z - 1.2, z + 1.2, .4, i, "x", 16); [P.blob((x, -1.4, z), .7, s, (1, .6, 1), 7, 4) for x in (-11.6, -5.8, 0, 5.8, 11.6)]
    P.box(-5.2, 5.2, -2.6, 0, 19.5, 30.5, .9, i, "x", 16); P.box(-4.2, 4.2, -3.0, 0, 20.5, 29.5, .6, plain(P, "lock_plate", (150, 136, 96), .35, .3, .1, 780), "x", 16); k = plain(P, "key_hole", (10, 8, 8), .9, 0, .05, 781); P.blob((0, -3.1, 26.2), 1.25, k, (1, .3, 1), 10, 6); P.box(-.6, .6, -3.25, -2.8, 22.6, 26, .1, k)
    G.export(P.build(44), "Key_Door")
L = {"Torch": torch, "Shelf_32": lambda: shelf(32, "Shelf_32", 61), "Shelf_48": lambda: shelf(48, "Shelf_48", 63), "Shelf_80": lambda: shelf(80, "Shelf_80", 65), "Curtain": curtain, "Rug": rug, "Barrier": barrier, "Garlic": garlic, "Purple_Jewel": jewel, "Red_Jewel": lambda: jewel(True), "Holy_Sign": holy_sign, "Key_Door": key_door}
for n in os.environ.get("ONLY", "").split(",") if os.environ.get("ONLY") else L: L[n]()
