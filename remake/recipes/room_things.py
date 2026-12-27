"""SMALL THINGS OF THE HOUSES OF RYUMA AND MERCATOR and the wares of their shops (2026-12-23).   python3 remake/tools/build_asset.py room_things   (ONLY=Name)
Read on the ROM pictures of rooms 616 .. 704 (enlarged) and on the item icons 18 / 19 / 20 (sprite graphic $23).  Wall pieces hang before the plane y = 0 (front to -y), z 0 = lowest point; the others stand on z 0.
Vent_Strip 15 x 9 under the beam, Vent_Grid 14 x 19, Window_Low two small panes, Window_Three three by two panes, Note_Framed / _Red price list with a coloured line, Sun_Cloth the golden disc of the fortune teller,
Nail_Board, Plates, Bottle_Tall, Cello (Ludwig), Target (Greenpea), Disc (Kado's seat), Armour_Heap (behind the closed shop); wares Detox_Grass, Gaia_Statue, Golden_Statue (the iron harness: recipes/steel_breast.py)."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G, homeprops as HP
from gameprop import Paint, material, smooth_path
from homeprops import Piece, tau
from joinery import *
from townkit import alpha_material
from sculptkit import Clay, box_uv
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; V3 = Vector; ONLY = os.environ.get("ONLY", ""); objs = []
def black(P): return plain(P, "hole_dark", (16, 15, 17), .98, 0, .1, 6)
def pane(P): return own(P, "pane_green", lambda: pane_map())
def pane_map():
    p = Paint(8, 8, (22, 140, 60), 16, .04, 9); q = np.abs(((p.x + p.y) % 8) - 3.0); p.fill(q - .75, (226, 240, 232), .2, .9); p.fill(np.abs(((p.x + p.y) % 8) - 5.1) - .3, (190, 226, 206), .2, .7); return material("pane_green", p.c, .15)
def olive_frame(P): return own(P, "olive_frame", lambda: wood_map("olive_frame", (104, 92, 34), 4, 9, 256, .75, .9))
def plate(P, x0, x1, z0, z1, y, s, uv=None): P.face([V3((x0, y, z0)), V3((x1, y, z0)), V3((x1, y, z1)), V3((x0, y, z1))], uv or [(0, 0), (1, 0), (1, 1), (0, 1)], s)

def vent_strip():
    P = Piece("Vent_Strip", 3); i = iron(P); plate(P, -7.2, 7.2, .6, 8.4, -.3, black(P))
    for z in (.5, 8.5): P.box(-7.6, 7.6, -1.3, 0, z - .5, z + .5, .25, i)
    for x in (-7.1, 7.1): P.box(x - .5, x + .5, -1.3, 0, 0, 9, .25, i, "z")
    for k in range(6): x = -5 + 2 * k; P.tube([V3((x, -.8, .8)), V3((x, -.8, 8.2))], .42, i, 6)
    return P
def vent_grid():
    P = Piece("Vent_Grid", 5); i = iron(P); plate(P, -6.6, 6.6, .6, 18.4, -.3, black(P))
    for z in (.6, 18.4): P.box(-7, 7, -1.5, 0, z - .6, z + .6, .3, i)
    for x in (-6.4, 6.4): P.box(x - .6, x + .6, -1.5, 0, 0, 19, .3, i, "z")
    for k in range(-5, 8):                               # crossed wires
        for sg in (-1, 1):
            a = V3((-6, 0, 1 + 2.6 * k)); b = V3((6, 0, 1 + 2.6 * k + 12)); t0, t1 = max(0, (1 - a.z) / 12), min(1, (18 - a.z) / 12)
            if t1 - t0 > .08: q = [a.lerp(b, t) for t in (t0, t1)]; P.tube([V3((sg * v.x, -.6 - .25 * (sg > 0), v.z)) for v in q], .24, i, 5)
    return P
def window(name, nx, nz, w, h, seed):
    P = Piece(name, seed); s = olive_frame(P); g = pane(P); W, H = nx * w + 2, nz * h + 2; x0, z0 = -W / 2, 2.6
    P.box(x0 - 2.4, x0, -2.6, 0, 1.4, z0 + H + 2, .6, s, "z"); P.box(-x0, -x0 + 2.4, -2.6, 0, 1.4, z0 + H + 2, .6, s, "z"); P.box(x0 - 2.4, -x0 + 2.4, -2.6, 0, z0 + H, z0 + H + 2.4, .6, s); P.box(x0 - 3.2, -x0 + 3.2, -4.4, 0, 0, 2.4, .7, s)
    for i in range(nx):
        for j in range(nz): a, b = x0 + 1 + w * i, z0 + 1 + h * j; plate(P, a, a + w, b, b + h, -.5, g)
    for i in range(nx + 1): x = x0 + 1 + w * i; P.board(x - .85, x + .85, -1.7, -.2, z0, z0 + H, "orange", "z", .3)
    for j in range(nz + 1): z = z0 + 1 + h * j; P.board(x0, -x0, -1.6, -.2, z - .8, z + .8, "orange", "x", .3)
    return P
def note(name, line):
    P = Piece(name, 9)
    def make():
        p = Paint(15, 17, (226, 224, 214), 16, .04, 5); p.fill(np.abs(p.rect(1.5, 1.5, 13.5, 15.5)) - .45, line, .1); r = np.random.default_rng(3)
        for j in range(4):
            for i in range(4):
                if r.random() < .86: x = 3.6 + 2.3 * i; z = 4 + 2.8 * j; p.fill(p.rect(x, z, x + r.uniform(.9, 1.7), z + r.uniform(.5, 1.2), .2), (70, 58, 48), .12, .9)
        return material(name + "_paper", p.c, .95)
    s = own(P, name + "_paper", make); n = 6; f = lambda u, v: -.5 - .35 * math.sin(u * 3.1) * (v > .5) * (v - .5) * 2 - .5 * (1 - v) ** 3
    P.grid([[V3((-7.5 + 15 * i / n, f(i / n, j / n), 17 * j / n)) for i in range(n + 1)] for j in range(n + 1)], [[(i / n, j / n) for i in range(n + 1)] for j in range(n + 1)], s); P.box(-7.3, 7.3, -.35, 0, .2, 16.8, .1, linen(P)); P.blob((0, -.9, 16), .55, iron(P), n=8, m=6); return P
def sun_cloth():
    P = Piece("Sun_Cloth", 11)
    def make():
        p = Paint(30, 32, (150, 84, 20), 14, .05, 5); m = ((np.floor(p.x / .8) + np.floor(p.y / .8)) % 2 == 0)[..., None]; p.c = np.where(m, p.c, p.c * .72); g = (236, 190, 70); X, Y = p.x - 15, p.y - 16; q = np.hypot(X, Y); a = np.arctan2(Y, X)
        p.fill(np.abs(p.rect(.9, .9, 29.1, 31.1)) - .55, g, .1); p.fill(np.abs(q - 11.6) - .55, g, .12); p.fill(np.abs(q - 9.6) - .3, g, .12, .8); p.fill(np.abs(q - 5.2 - 1.6 * np.cos(6 * a)) - .5, g, .15); p.fill(np.abs(q - 2.4) - .4, g, .12); p.fill(np.where(q < 9.4, np.abs(np.sin(6 * a)) * q - .4, 9), g, .15, .75); p.fill(np.where((q > 9.8) & (q < 11.4), np.abs(np.sin(12 * a)) * 3 - .7, 9), g, .15, .8); return material("sun_cloth", p.c, .8, 0.0)
    s = own(P, "sun_cloth", make); n = 12; f = lambda u: -1.1 - .35 * math.sin(u * 9)
    P.grid([[V3((-15 + 30 * i / n, f(i / n), 32 * j / 4)) for i in range(n + 1)] for j in range(5)], [[(i / n, j / 4) for i in range(n + 1)] for j in range(5)], s); P.box(-14.8, 14.8, -.4, 0, .2, 31.8, .1, P.m("dark")); P.tube([V3((-16.4, -1, 32.2)), V3((16.4, -1, 32.2))], .7, brass(P), 9)
    for x in (-16.6, 16.6): P.blob((x, -1, 32.2), 1.2, brass(P), n=12, m=8)
    return P
def tapestry():
    """the hanging with the red border: night blue sky, yellow hills and a green field; its lower edge is cut on one side as drawn"""
    P = Piece("Tapestry", 12)
    def make():
        p = Paint(30, 30, (30, 34, 140), 14, .05, 6); n = p.noise(5.0); X, Y = p.x, p.y; p.fill(np.hypot(X - 22, Y - 23) - 2.4, (240, 224, 150), .3); p.fill(Y - (17 + 3.2 * np.sin(X * .32) + n), (128, 132, 150), .4); p.fill(Y - (14.5 + 2.6 * np.sin(X * .27 + 2) + n), (226, 186, 62), .3); p.fill(Y - (11 + 1.6 * np.sin(X * .45 + 1)), (60, 132, 44), .3); p.fill(np.abs(X - 15 - 3.5 * np.sin(Y * .4)) - (9 - Y) * .22, (232, 214, 150), .3); p.fill(-(np.abs(X - 15) - 13.6) * 1.0 * (np.abs(X - 15) > 0), (0, 0, 0), .1, 0)
        p.fill(-p.rect(2.2, 2.2, 27.8, 27.8), (198, 34, 26), .12); p.fill(np.abs(p.rect(1.1, 1.1, 28.9, 28.9)) - .25, (240, 190, 80), .1); w = ((np.floor(X / .5) + np.floor(Y / .5)) % 2 == 0)[..., None]; p.c = np.where(w, p.c, p.c * .88); return material("tapestry", p.c, .95)
    s = own(P, "tapestry", make); n = 14; f = lambda u, v: -.9 - .5 * math.sin(u * 11) * (1 - .6 * v); lo = lambda u: 5.0 * u
    P.grid([[V3((-15 + 30 * i / n, f(i / n, j / 6), lo(i / n) + (30 - lo(i / n)) * j / 6)) for i in range(n + 1)] for j in range(7)], [[(i / n, (lo(i / n) + (30 - lo(i / n)) * j / 6) / 30) for i in range(n + 1)] for j in range(7)], s); P.tube([V3((-16.4, -1, 30.2)), V3((16.4, -1, 30.2))], .7, P.m("orange"), 9)
    for x in (-16.6, 16.6): P.blob((x, -1, 30.2), 1.1, brass(P), n=12, m=8)
    return P
def nail_board():
    P = Piece("Nail_Board", 13)
    for k in range(3): P.board(-7.5 + 5 * k + .1, -2.5 + 5 * k - .1, -1.4, 0, 0, 20, "tan", "z", .35)
    for x in (-6, -2, 2, 6):
        for z in (2, 7.4, 12.6, 18): P.blob((x, -1.5, z), .5 if (x in (-6, 6) and z in (2, 18)) else .34, steel(P) if x in (-6, 6) and z in (2, 18) else iron(P), n=8, m=6)
    return P
def plates_(): P = Piece("Plates", 15); plates(P, 0, 0, 0, 6.6, 5); return P
def bottle(): P = Piece("Bottle_Tall", 17); s = plain(P, "blue_glass", (30, 52, 190), .12, 0, .08, 3); P.lathe((0, 0, 0), [(.02, 0), (2.3, 0), (2.6, .7), (2.4, 3.2), (2.7, 4.0), (2.4, 6.4), (2.7, 7.2), (2.3, 9.2), (1.3, 10.4), (1.2, 12.0), (1.8, 12.5), (1.7, 13.0), (.9, 12.9), (.02, 11.8)], s, 22); return P

def shelf_plank():
    """the board on the wall alone, 32 long, 14 deep; top at z 20.5, two carved brackets (wall_things Wall_Shelf brings its own plates along)"""
    P = Piece("Shelf_Plank", 18)
    for k in range(2): P.board(-16, 16, -7 * k - 6.9, -7 * k - .1, 18.7, 20.5, "orange", "x", .4)
    P.board(-16.2, 16.2, -14.6, -13.7, 18.3, 20.7, "orange", "x", .35)
    for x in (-11, 11):
        q = [(-.2, 18.6), (-11, 18.6), (-9.6, 16.4), (-6.2, 15.4), (-4.2, 12.6), (-2.2, 9.4), (-.2, 8.6)]; a, b = [V3((x - .9, y, z)) for y, z in q], [V3((x + .9, y, z)) for y, z in q]; d = P.m("dark"); P.face(a, [(y / 24, z / 24) for y, z in q], d); P.face(b[::-1], [(y / 24, z / 24) for y, z in q[::-1]], d)
        for i in range(len(q)): j = (i + 1) % len(q); P.face([a[i], b[i], b[j], a[j]], [(0, i / 7), (.08, i / 7), (.08, i / 7 + .14), (0, i / 7 + .14)], d)
    return P
def jar(name, body, foot, band):
    """the painted jar of the houses: grey foot, chalk zigzag, dark collar"""
    P = Piece(name, 49)
    def clay():
        p = Paint(12, 24, body, 20, .08, 67); p.fill(p.y - 8.0 - 1.4 * np.abs(((p.x / 1.5) % 1) * 2 - 1), foot, .12); z = 11.6 + 2.0 * (np.abs(((p.x / 1.5) % 1) * 2 - 1) - .5); p.fill(np.abs(p.y - z) - .85, (232, 232, 214), .10); p.fill(np.abs(p.y - 16.6) - .5, band, .1); p.fill(19.0 - p.y, foot, .1); return material(name + "_clay", p.c, .38)
    s = own(P, name + "_clay", clay); P.lathe((0, 0, 0), [(.02, 0), (4.4, 0), (5.0, .5), (7.0, 3.4), (7.7, 7.0), (7.4, 10.6), (6.0, 14.0), (4.4, 16.4), (4.2, 17.6), (5.6, 19.2), (5.9, 20.4), (5.5, 21.2), (4.6, 20.8)], s, 34); P.lathe((0, 0, 0), [(4.65, 20.9), (3.7, 18.6), (3.8, 16.0), (.02, 12)], P.m("shade"), 24); return P
def cello():
    """leaning in the corner: body with waist, f holes, fingerboard, scroll with pegs, four strings, spike"""
    P = Piece("Cello", 19); wd = own(P, "cello_wood", lambda: wood_map("cello_wood", (166, 84, 26), 3, 5, 512, .28, .8)); dk = own(P, "cello_dark", lambda: wood_map("cello_dark", (70, 36, 16), 3, 6, 256, .4, .6)); M = Matrix.Translation((0, 0, 1.6)) @ Matrix.Rotation(math.radians(-11), 4, "X")
    def half(z):                                         # half width of the body at height z 0..28
        K = [(0, 0), (1.2, 5.2), (4, 8.2), (7.5, 8.9), (11, 7.6), (13.5, 5.6), (15.5, 5.1), (17.5, 5.6), (19.5, 6.7), (22.5, 6.9), (25.5, 5.4), (27.4, 2.6), (28, 0)]
        for (a, u), (b, v) in zip(K, K[1:]):
            if a <= z <= b: t = (z - a) / (b - a); t = t * t * (3 - 2 * t) if 0 < a and b < 28 else math.sqrt(t) if a == 0 else 1 - (1 - math.sqrt(max(0, 1 - t))) ; return u + (v - u) * (t if b < 28 else 1 - math.sqrt(max(0, 1 - t)))
        return 0
    Z = [28 * (1 - math.cos(math.pi * i / 30)) / 2 for i in range(31)]; E = [(half(z), z) for z in Z]; loop = [(w, z) for w, z in E] + [(-w, z) for w, z in E[::-1][1:-1]]; c = (0, 13)
    sh = lambda k: [(c[0] + (x - c[0]) * k, c[1] + (z - c[1]) * k) for x, z in loop]
    rows = [[M @ V3((x, y, z)) for x, z in sh(k)] for k, y in ((.02, -5.6), (.5, -5.4), (.8, -4.9), (.95, -4.3), (1.0, -3.9), (.97, -3.6), (.97, .4), (1.0, .7), (.95, 1.1), (.7, 1.7), (.02, 2.1))]; rows = [r + [r[0]] for r in rows]
    P.grid(rows, [[(.5 + p.x / 30, p.z / 40 + .02 * j) for p in r] for j, r in enumerate(rows)], wd, True)
    for sg in (-1, 1): P.tube([M @ V3((sg * x, y, z)) for x, y, z in ((3.0, -5.25, 9.4), (3.7, -5.1, 10.2), (3.3, -5.2, 12), (3.9, -5.05, 13.8), (3.1, -5.3, 14.6))], .34, dk, 7)
    P.box(-1.3, 1.3, -7.6, -6.4, 14.5, 41, .4, dk, "z", M=M); P.box(-1.5, 1.5, -6.6, -2.6, 26, 42, .6, wd, "z", M=M); P.box(-2.6, 2.6, -7.2, -5.2, 10.6, 11.6, .3, P.m("tan"), M=M); P.box(-1.4, 1.4, -6.9, -5.5, 1.5, 8.6, .5, dk, "z", M=M)
    P.tube([M @ V3((0, y, z)) for y, z in ((-4.6, 41), (-4.4, 45), (-5.4, 48), (-7.2, 48.4), (-7.8, 47), (-6.9, 46), (-6.2, 46.7))], [1.4, 1.3, 1.3, 1.2, 1.0, .8, .6], wd, 12)
    for k, z in enumerate((42.6, 43.8, 45, 46)): sg = -1 if k % 2 else 1; P.tube([M @ V3((-sg * 1.4, -4.7, z)), M @ V3((sg * 3.6, -4.7, z))], .34, dk, 7); P.blob(M @ V3((sg * 4.0, -4.7, z)), .8, dk, (1, .5, 1), 9, 6)
    for x in (-.9, -.3, .3, .9): P.tube([M @ V3((x, -7.0, 8)), M @ V3((x, -7.75, 11.3)), M @ V3((x * .8, -7.9, 41.5))], .11, steel(P), 5)
    P.tube([M @ V3((0, -1.6, .4)), M @ V3((0, -1.6, -1.9))], .3, steel(P), 7); return P
def target():
    """Greenpea's game: a low wooden stand with a plate on it (in the original it moves up and down behind the counter)"""
    P = Piece("Target", 21); P.boards("x", -7.6, 7.6, 3, (-7.6, 7.6), 6.2, 7.8, "tan", jit=0.0)
    for x in (-6, 6):
        for y in (-6, 6): P.board(x - 1.1, x + 1.1, y - 1.1, y + 1.1, 0, 6.2, "dark", "z", .3)
    P.lathe((0, 0, 7.8), [(.02, 0), (3.4, 0), (6.6, 1.1), (6.8, 1.5), (6.3, 1.45), (3.3, .5), (.02, .45)], steel(P), 32); return P
def ball(): P = Piece("Ball", 22); P.blob((0, 0, 5.2), 5.2, plain(P, "ball_grey", (150, 152, 158), .45, 0, .1, 3), n=26, m=18); return P
def disc(): P = Piece("Disc", 23); P.lathe((0, 0, 0), [(.02, 0), (10.2, 0), (10.8, .7), (10.2, 1.7), (6, 2.3), (2, 2.1), (.9, 1.5), (.02, 1.5)], linen(P), 40); return P
def heap():
    """old armour in a pile: helmets, plates, a lance, a shovel's handle, red straps"""
    P = Piece("Armour_Heap", 25); g = np.random.default_rng(8); s = steel(P); i = iron(P); r = P.m("red")
    for k in range(34):
        z = 34 * (k / 34) ** 1.1; R = 9.5 * (1 - z / 46); a = 2.4 * k; x, y = R * .8 * math.cos(a), R * .8 * math.sin(a); q = g.uniform(3.2, 5.0) * (1 - z / 90); M = Matrix.Translation((x, y, z + 2.4)) @ Matrix.Rotation(g.uniform(0, 6), 4, "Z") @ Matrix.Rotation(g.uniform(-1, 1), 4, "X"); sl = s if g.random() < .62 else i
        if k % 3 == 0: P.lathe((0, 0, 0), [(q, 0), (q * 1.05, .5), (q * .98, 1.8), (q * .8, q * .75), (q * .4, q * 1.02), (.02, q * 1.1)], sl, 18, M=M); P.lathe((0, 0, 0), [(.02, q * .98), (q * .36, q * .92), (q * .72, q * .66), (q * .9, 1.7), (q, 0)], black(P), 18, M=M)      # helmets, bowls
        elif k % 3 == 1:                                 # bent plates
            rows = [[M @ V3((q * 1.1 * math.cos(b) * (1 - .12 * j), q * 1.1 * math.sin(b) * (1 - .12 * j) + o, -q * .7 + q * .5 * j)) for b in np.linspace(.3, 2.8, 9)] for o in (0,) for j in range(4)]; P.grid(rows, [[(u / 8, j / 3) for u in range(9)] for j in range(4)], sl); P.grid([[p + (M @ V3((0, 0, 0)) - p).normalized() * .4 for p in w] for w in rows], [[(u / 8, j / 3) for u in range(9)] for j in range(4)], i, True)
        else: P.blob(M @ V3((0, 0, 0)), q * .8, sl, (1.1, .8, .7), 12, 8)
        if k % 7 == 3: P.tube([M @ V3((q * math.cos(b), q * math.sin(b), .8)) for b in np.linspace(0, 3, 8)], .5, r, 6)
    P.tube([V3((-6, -6, 1)), V3((-9.5, 4, 58))], .8, P.m("tan"), 10); a, b = V3((-9.5, 4, 57)), V3((-10.2, 6, 69)); d = (b - a); P.grid([[a + d * t + V3((w * math.cos(q), .5 * w * math.sin(q), 0)) for q in np.linspace(0, tau, 9)] for t, w in ((0, .8), (.08, 1.4), (.25, 2.6), (.6, 1.8), (1, .05))], [[(u / 8, t) for u in range(9)] for t in range(5)], s)
    P.tube([V3((7, 2, 0)), V3((9.5, 7.5, 44))], .8, P.m("orange"), 9); P.box(7.4, 11.4, 6.6, 8.2, 42, 47, .6, P.m("orange"), "z"); return P

# ---- wares ---------------------------------------------------------------------------------------------------------------------------------------------------------
def grass():
    """detox grass after the item picture (second form, user 2026-12-27: the first 'sieht komisch aus', roots like a hand): a full tuft of broad dark leaves that arch outwards, light tips, a pale collar, below it a close bunch of
    brown roots that taper downwards, rosy at their ends"""
    P = Piece("Detox_Grass", 31); g = np.random.default_rng(4); w = plain(P, "bulb", (216, 214, 206), .6, 0, .05, 6)
    def ramp(nm, cols, r, k): return own(P, nm, lambda: material(nm, np.clip(np.stack([np.interp(np.linspace(0, 1, 64), np.linspace(0, 1, len(cols)), [c[q] for c in cols]) for q in range(3)], 1)[:, None, :] * (1 + .05 * np.random.default_rng(k).normal(size=(64, 16, 1))), 0, 255), r))
    lf = [ramp("leaf%d" % k, c, .5, k) for k, c in enumerate((((8, 58, 34), (14, 92, 44), (30, 140, 44), (214, 238, 200)), ((14, 74, 36), (34, 150, 34), (70, 190, 50), (226, 244, 214))))]; rt = ramp("root", ((92, 52, 20), (150, 92, 34), (186, 116, 58), (232, 164, 134)), .75, 7)
    P.lathe((0, 0, 0), [(.02, 7.0), (2.6, 7.1), (3.2, 8.2), (2.9, 9.6), (2.2, 10.6), (.02, 10.9)], w, 22); P.blob((0, 0, 6.6), 3.3, rt, (1, 1, .8), 18, 12)
    for ring, n, R, top in ((0, 7, 4.6, 5.8), (1, 4, 1.9, 6.0)):
        for k in range(n):
            a = tau * k / n + ring * .5 + g.uniform(-.12, .12); L = R * g.uniform(.9, 1.1); q = [V3((r * math.cos(a + b), r * math.sin(a + b), z)) for r, z, b in ((1.6, 7.4, 0), (L * .72, top, .05), (L, 3.0, .12), (L * .93, .35 + .5 * ring, .2))]
            c = smooth_path(q, 5); m = len(c); rr = [1.75 * (1 - .62 * (u / (m - 1)) ** 1.6) for u in range(m)]; up = V3((-math.sin(a), math.cos(a), 0)); rows, uv = [], []
            for u, (o, r) in enumerate(zip(c, rr)):
                d = (c[min(u + 1, m - 1)] - c[max(u - 1, 0)]).normalized(); e = d.cross(up).normalized(); rows.append([o + (up * math.cos(f) + e * math.sin(f)) * r for f in np.linspace(0, tau, 13)]); uv.append([(f / 12, .02 + .96 * u / (m - 1)) for f in range(13)])
            P.grid(rows, uv, rt); P.grid(rows, uv, rt, True); P.blob(c[-1], rr[-1] * 1.02, plain(P, "root_tip", (232, 164, 134), .7, 0, .05, 8), (1, 1, .8), 12, 8)
    for ring, n, L0, lean in ((0, 9, 13.5, 1.05), (1, 8, 14.0, .66), (2, 5, 14.5, .26)):      # leaves: arch out, gutter along the middle, both sides
        for k in range(n):
            a = tau * (k + .5 * (ring % 2)) / n + g.uniform(-.12, .12); L = L0 * g.uniform(.88, 1.08); d, t = V3((math.cos(a), math.sin(a), 0)), V3((-math.sin(a), math.cos(a), 0)); rows, uv = [], []; m = 12
            c, th = V3((0, 0, 9.6)) + d * 1.0, lean * .45
            for u in range(m + 1):
                v = u / m; wd = 1.75 * min(1, .55 + 1.6 * v) * (1 - v ** 3.2) + .03; nrm = d * -math.cos(th) + V3((0, 0, math.sin(th))); rows.append([c + t * (wd * q) + nrm * (.42 * wd * abs(q)) for q in (-1, -.5, 0, .5, 1)]); uv.append([(q / 4, .02 + .96 * v) for q in range(5)])
                c = c + (d * math.sin(th) + V3((0, 0, math.cos(th)))) * (L / m); th += lean * 1.5 / m
            back = [[p - (d * -.6 + V3((0, 0, .8))) * .16 for p in r] for r in rows]; s_ = lf[(k + ring) % 2]; P.grid(rows, uv, s_); P.grid(back, uv, s_, True); P.grid(rows, uv, s_, True); P.grid(back, uv, s_)
    return P
def stone_mat(P): return own(P, "gaia_stone", lambda: (lambda p: material("gaia_stone", p.c * (1 + .10 * p.noise(2.4) + .07 * p.noise(.8))[..., None], .75, normal=p.noise(.8) * .5))(Paint(16, 16, (158, 162, 168), 16, .05, 8)))
def gaia():
    """statue of Gaia: a kneeling woman on a round stone, long hair, both hands raised, folds of the dress round the knees"""
    P = Piece("Gaia_Statue", 33); c = Clay(); b, t = c.blob, c.tube
    c.lathe((0, 0, 0), [(.02, 0), (7.2, 0), (8.2, 1.2), (8.4, 2.6), (7.4, 4.0), (5, 4.8), (.02, 5)], 40)
    b((0, 0, 6.2), 5.6, (1.12, .95, .55)); b((-3.4, -2.6, 5.4), 3.2, (1, 1.3, .7)); b((3.4, -2.6, 5.4), 3.2, (1, 1.3, .7)); b((0, .4, 10), 3.4, (1, .75, 1)); b((0, 0, 13.4), 3.5, (1.05, .72, .9)); b((-1.45, -1.9, 13.6), 1.55); b((1.45, -1.9, 13.6), 1.55); t([V3((0, .2, 15.4)), V3((0, 0, 17.6))], 1.2)
    b((0, -.3, 19.6), 2.7, (.92, 1, 1.12)); b((0, -2.7, 19.2), .5, (.8, 1, 1.2)); b((0, .7, 20.3), 3.0, (1.02, .95, 1.0))
    for x in (-2.4, -1.2, 0, 1.2, 2.4): t([V3((x * .8, 1.6, 21.6)), V3((x * 1.15, 2.6, 18)), V3((x * 1.2, 2.5, 13)), V3((x * 1.35, 2.4, 8.4))], [1.1, 1.2, 1.1, .7])
    for sg in (-1, 1): t([V3((sg * 3.2, 0, 14.8)), V3((sg * 5.0, -.8, 12.6)), V3((sg * 6.6, -1.6, 14.6)), V3((sg * 7.4, -2.0, 18.2))], [1.35, 1.2, 1.05, .8]); b((sg * 7.6, -2.1, 19.4), 1.05, (.7, .9, 1.4)); t([V3((sg * 7.1, -2.4, 19.2)), V3((sg * 6.5, -2.7, 20.0))], [.42, .3])
    for k in range(9): a = math.pi * (1.06 + .11 * k); t([V3((3.2 * math.cos(a), 2.6 * math.sin(a), 9.4)), V3((5.8 * math.cos(a), 5.2 * math.sin(a), 6.6)), V3((6.9 * math.cos(a), 6.3 * math.sin(a), 4.6))], [.55, .8, .6])
    c.into(P, stone_mat(P), .32, 5, 6000); return P
def golden():
    """golden statue: a bent winged figure on a round base, head bowed, high folded wings with pointed tips"""
    P = Piece("Golden_Statue", 35); c = Clay(); b, t = c.blob, c.tube
    c.lathe((0, 0, 0), [(.02, 0), (5.8, 0), (6.3, .8), (6.0, 2.2), (6.4, 3.0), (5.0, 4.2), (.02, 4.4)], 40)
    b((0, 0, 6.2), 4.2, (1, .95, .75)); b((-2.3, -2.4, 6), 2.3, (1, 1.3, .8)); b((2.3, -2.4, 6), 2.3, (1, 1.3, .8)); b((0, .2, 10), 3.0, (1, .85, 1.3)); b((0, -.4, 14.2), 3.3, (1.1, .8, .85)); t([V3((0, -.6, 16)), V3((0, -1.4, 18))], 1.25); b((0, -1.8, 19.8), 2.6, (.95, 1.05, 1.1)); b((0, -.9, 20.5), 2.8, (1, .95, .95)); b((0, -4.1, 19.2), .55)
    for sg in (-1, 1):
        t([V3((sg * 3.0, -.6, 14.8)), V3((sg * 4.2, -2.6, 11.6)), V3((sg * 1.6, -4.2, 10.4))], [1.2, 1.1, .9])
        rows = [[V3((sg * (2.2 + w * u), 1.8 + 1.2 * u + .5 * math.sin(u * 5), z0 + (z1 - z0) * v - 5.0 * u * v * v)) for u in np.linspace(0, 1, 8)] for v, w, z0, z1 in ((0, 1.6, 6, 24), (.2, 4.2, 6, 24), (.4, 6.0, 6, 24), (.6, 6.6, 6, 24), (.8, 6.4, 6, 25), (1, 5.2, 6, 26))]; c.sheet(rows, 1.1)
        for k in range(4): u = .3 + .2 * k; t([V3((sg * (2.4 + 6.2 * u), 1.2 + 1.2 * u, 24 - 4 * u)), V3((sg * (2.4 + 5.8 * u), .9 + 1.2 * u, 14 - 4 * u)), V3((sg * (2.2 + 4.2 * u), 1.1 + 1.2 * u, 7 - 2.4 * u))], [.75, .8, .4])
    c.into(P, gold(P), .32, 4, 6500); return P
def dahl():
    """Dahl (item 45, icon read enlarged 2026-12-25): potion that fills all hearts.  Round golden stopper on a wide scalloped collar, slim neck with a golden tag on the left, straight glass body, dark violet drink up to two thirds, wide foot of blue glass; 26 high"""
    P = Piece("Dahl", 45); au = gold(P)
    def pane():       # clear blue glass, two upright reflections as drawn on the right side
        n = 128; v, u = np.mgrid[0:n, 0:n] / n; c = np.ones((n, n, 3)) * np.array([128., 140., 250.]); al = np.full((n, n), .10)
        for x, w, k_ in ((.90, .035, .75), (.80, .014, .5), (.42, .022, .4)): k = np.clip(1 - np.abs(u - x) / w, 0, 1) ** .6 * k_; al = np.maximum(al, k); c = c * (1 - k[..., None]) + np.array([252., 252., 255.]) * k[..., None]
        return alpha_material("dahl_glass", c, al, .06)
    g_ = own(P, "dahl_glass", pane); drink = plain(P, "dahl_drink", (30, 4, 62), .10, 0, .12, 451, ((44, 6, 110), .22)); top = plain(P, "dahl_top", (74, 28, 146), .10, 0, .08, 452, ((74, 28, 160), .3)); foot = plain(P, "dahl_foot", (92, 100, 236), .10, .05, .06, 453); rim = plain(P, "dahl_rim", (176, 184, 255), .08, 0, .04, 454); dark = plain(P, "dahl_cork", (92, 48, 14), .8, 0, .15, 455)
    P.lathe((0, 0, 0), [(.02, 0), (5.8, 0), (7.0, .5), (7.35, 1.05), (7.1, 1.6), (6.2, 1.75), (5.2, 2.1), (4.4, 2.9), (.02, 3.0)], foot, 30)
    P.lathe((0, 0, 0), [(6.95, 1.68), (7.38, 1.45), (7.42, 1.0)], rim, 30)
    P.lathe((0, 0, 0), [(.02, 2.9), (3.6, 2.95), (4.35, 3.6), (4.6, 5.0), (4.55, 9.0), (4.3, 11.0)], drink, 24); P.lathe((0, 0, 0), [(4.3, 11.0), (4.1, 11.12), (.02, 11.05)], top, 24)
    neck = [(3.9, 2.6), (4.7, 3.2), (5.1, 4.8), (5.05, 9.6), (4.6, 11.8), (3.6, 13.6), (2.6, 14.9), (2.05, 16.2), (1.95, 18.6)]; P.lathe((0, 0, 0), neck, g_, 28)
    P.lathe((0, 0, 0), [(1.45, 16.4), (1.6, 18.8)], dark, 20)
    P.lathe((0, 0, 0), [(1.7, 18.2), (3.4, 18.3), (4.3, 18.7), (4.6, 19.25), (4.3, 19.8), (3.3, 20.15), (2.3, 20.5), (1.75, 21.2), (1.7, 21.8)], au, 28)      # the collar: thick and round
    for k in range(10): w = tau * (k + .5) / 10; P.blob((4.35 * math.cos(w), 4.35 * math.sin(w), 19.25), .62, au, n=8, m=6)      # beads on its rim, the single lights of the drawing
    P.blob((0, 0, 24.0), 3.0, au, n=24, m=14); P.lathe((0, 0, 0), [(1.7, 21.4), (2.15, 21.75), (1.7, 22.1)], au, 28)
    P.tube([V3((2.62 * math.cos(tau * i / 28), 2.62 * math.sin(tau * i / 28), 15.2 - .35 * math.cos(tau * i / 28 + 2.2))) for i in range(28)], .3, au, 6, closed=True)      # cord round the neck
    w = math.radians(-88); at = lambda r, z: V3((r * math.cos(w), r * math.sin(w), z)); lean = math.atan2(3.6 - 4.9, 13.6 - 10.4)      # the tag lies on the shoulder of the glass
    M = Matrix.Translation(at(4.72, 12.1)) @ Matrix.Rotation(w + math.pi / 2, 4, "Z") @ Matrix.Rotation(lean, 4, "X"); P.box(-1.8, 1.8, -.3, .3, -1.9, 1.5, .28, au, "x", 24, M=M); P.blob(M @ V3((0, -.25, -.2)), .62, plain(P, "dahl_seal", (176, 96, 16), .3, .6, .08, 456), n=12, m=8); P.tube([M @ V3((0, 0, 1.2)), at(2.85, 15.0)], .24, au, 6)
    return P
L = {"Vent_Strip": vent_strip, "Vent_Grid": vent_grid, "Window_Low": lambda: window("Window_Low", 2, 1, 9.0, 7.0, 21), "Window_Three": lambda: window("Window_Three", 3, 2, 10.4, 11.0, 23), "Note_Framed": lambda: note("Note_Framed", (36, 40, 150)), "Note_Framed_Red": lambda: note("Note_Framed_Red", (206, 40, 60)), "Sun_Cloth": sun_cloth, "Tapestry": tapestry, "Nail_Board": nail_board, "Plates": plates_, "Bottle_Tall": bottle,
     "Shelf_Plank": shelf_plank, "Jar_Olive": lambda: jar("Jar_Olive", (150, 148, 76), (78, 80, 80), (96, 94, 44)), "Jar_Green": lambda: jar("Jar_Green", (96, 148, 76), (46, 78, 80), (48, 92, 52)), "Cello": cello, "Target": target, "Ball": ball, "Disc": disc, "Armour_Heap": heap, "Detox_Grass": grass, "Gaia_Statue": gaia, "Golden_Statue": golden, "Dahl": dahl}
for n, f in L.items():
    if ONLY and n not in ONLY.split(","): continue
    P = f(); o = P.build(44); G.export(o, P.name); objs.append(o)
if objs: G.group_sheet(objs, "kleinteile" if not ONLY else "probe", float(os.environ.get("WIDE", "150" if not ONLY else "60")), (2000, 1250), ((25, 20),), samples=16, gap=6, rows=3 if not ONLY else 1)
