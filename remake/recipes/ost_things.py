"""THINGS OF THE EAST (area ost, 2026-12-26).   python3 remake/tools/build_asset.py ost_things [ONLY=Vine]
Vine 64 high (stretched by the room file to the height of its wall, 560 .. 569), Vine_Roll = the same rolled up at an edge (580 581 589 590), Fire_Ring = ring of field stones round ashes, Field_Helga = her field of turned
furrows in a low hedge, Cloth_Blue = the blue cloths on the walls of Helga's hut (441), Fountain_Dry = the basin behind the castle without its water: floor, walls, two steps, the way into the tunnel (638 after flag 14.1),
Ring_Saturn = the Saturn Stone (479), Axe_Magic, Whistle.   Origin = middle on the ground, x east, y = minus south; a wall piece: wall = plane y 0, piece in front (-y)."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G
from gameprop import Paint, material
from homeprops import Piece, tau
from joinery import plain, own, steel, gold
from stonemaps import field_stones
from mathutils import Vector as V3, Matrix
import thieveskit as T, cavekit as C
G.start(); G.SMALL = True; objs = []; ONLY = os.environ.get("ONLY", ""); I = Matrix.Identity(4)
def make(name):
    def deco(f):
        if not ONLY or ONLY == name: P = Piece(name, 7); f(P); objs.append(P.build(40))
        return f
    return deco
earth = lambda P: plain(P, "ost_earth", (132, 88, 48), .95, 0, .22, 31, size=16); leaf = lambda P: plain(P, "ost_leaf", (70, 132, 44), .85, 0, .2, 32, size=16)
stone = lambda P: plain(P, "ost_stone", (152, 150, 144), .9, 0, .2, 33, size=16); ash = lambda P: plain(P, "ost_ash", (62, 56, 52), .98, 0, .2, 34, size=16); wall_ = lambda P: own(P, "ost_wall", lambda: field_stones("ost_wall", (158, 156, 140), (74, 72, 60), 8.0, 35, spread=.16, flat=.7, n=256))
@make("Vine")
def vine(P): T.vine(P, I, 0, 0, 64, 4)
@make("Vine_Roll")
def roll(P):
    s = plain(P, "th_vine", (104, 126, 62), .85, 0, .16, 67, size=16); g = np.random.default_rng(3)
    for k in range(4): P.tube([V3(((5.2 - k * .5) * math.cos(a) + g.uniform(-.3, .3), (4.2 - k * .4) * math.sin(a), .9 + 1.5 * k + .3 * math.sin(3 * a))) for a in np.linspace(0, tau, 17)[:-1]], .85, s, 7, closed=True)
    for i in range(16): a = g.uniform(0, tau); P.blob((5.0 * math.cos(a), 4.0 * math.sin(a), g.uniform(1, 6)), 1.0, leaf(P), (1.5, 1.0, .35), 7, 4)
@make("Fire_Ring")
def fire(P):
    g = np.random.default_rng(9); P.lathe((0, 0, 0), [(.02, .5), (9, .55), (13, .35), (15, .05)], ash(P), 20)
    for i in range(11):
        a = tau * i / 11 + g.uniform(-.08, .08); r = g.uniform(3.3, 4.4); P.blob((16.5 * math.cos(a), 16.5 * math.sin(a), r * .45), r, stone(P), (g.uniform(1, 1.25), g.uniform(.8, 1), g.uniform(.65, .85)), 11, 7)
    for i in range(5): a = tau * i / 5 + .4; P.tube([V3((9 * math.cos(a), 9 * math.sin(a), 1.2)), V3((1.2 * math.cos(a), 1.2 * math.sin(a), 4.2))], [1.3, .9], ash(P), 8)
@make("Field_Helga")
def field(P):
    g = np.random.default_rng(12); W, L = 38.0, 22.0; P.box(-W, W, -L, L, -2, .6, .8, earth(P), "x", 32)
    for k in range(4):
        y = -16.5 + 11 * k; rows = [[V3((x, y + dy, .5 + h * (1 + .15 * math.sin(x * .7 + k)))) for x in np.linspace(-W + 2, W - 2, 26)] for dy, h in ((-4.4, 0), (-2.2, 2.2), (0, 3.0), (2.2, 2.2), (4.4, 0))]; P.grid(rows, [[(i * .3, j * .4) for i in range(26)] for j in range(5)], earth(P))
        for x in np.arange(-W + 7, W - 5, 9.0):
            for a in (0, 2.1, 4.2): P.blob((x + 1.3 * math.cos(a) + g.uniform(-.4, .4), y + 1.3 * math.sin(a), 4.6), 1.5, leaf(P), (1, .55, 1.25), 7, 5)
@make("Cloth_Blue")
def cloth(P):
    b = plain(P, "ost_blue", (34, 74, 196), .9, 0, .12, 36, size=16); n = 13
    rows = [[V3((-8 + 16 * i / (n - 1), -.6 - 1.7 * math.sin(math.pi * j / 6) * math.sin(math.pi * i / (n - 1)) - .5 * abs(math.sin(i * 1.4)), 30 - (3.2 * math.sin(math.pi * i / (n - 1)) + j * (1.9 + 1.0 * math.sin(math.pi * i / (n - 1)))))) for i in range(n)] for j in range(7)]
    P.grid(rows, [[(i * .2, j * .2) for i in range(n)] for j in range(7)], b); P.grid([[p + V3((0, .5, 0)) for p in r][::-1] for r in rows], [[(i * .2, j * .2) for i in range(n)] for j in range(7)], b)
    for x in (-8, 8): P.blob((x, -.8, 30), .8, stone(P), n=8, m=5)
@make("Fountain_Dry")
def dry(P):
    s = wall_(P); H = 47.0; A = 40.0
    for i in range(5):
        for j in range(5): x, y = -40 + 16 * i, -40 + 16 * j; P.box(x + .2, x + 15.8, y + .2, y + 15.8, -4, 0, .5, s, "x", 32, off=(i * .3, j * .2))
    for M, gap in ((Matrix.Translation((0, 40, 0)), True), (Matrix.Translation((-40, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z"), False), (Matrix.Translation((40, 0, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "Z"), False), (Matrix.Translation((0, -40, 0)) @ Matrix.Rotation(math.pi, 4, "Z"), False)):
        for z in range(4):
            x = -A - (4 if z % 2 else 0)
            while x < A - .5:
                w = 16.0; a, b = max(x, -A), min(x + w, A)
                if b - a > .6 and not (gap and z < 3 and b > -7.9 and a < 7.9): P.box(a + .15, b - .15, 0, 6, z * H / 4 + .15, (z + 1) * H / 4 - .15, .6, s, "x", 32, M=M, off=(z * .23, x * .01))
                elif gap and z < 3: [P.box(u + .1, v - .1, 0, 6, z * H / 4 + .15, (z + 1) * H / 4 - .15, .6, s, "x", 32, M=M) for u, v in ((a, min(b, -7.9)), (max(a, 7.9), b)) if v - u > .8]
                x += w
    C.void(P); P.face([V3(p) for p in ((-8, 46, 0), (8, 46, 0), (8, 46, 36), (-8, 46, 36))], [(0, 0), (1, 0), (1, 1), (0, 1)], C.void(P))      # the way into the hill
    P.box(-40, -24.2, 24.2, 40, 0, 32, .8, s, "x", 32); P.box(-40, -24.2, 8.2, 24, 0, 16, .8, s, "x", 32)      # two steps down
@make("Ring_Saturn")
def ring(P):
    P.tube([V3((4.6 * math.cos(a), 0, 5.0 + 4.6 * math.sin(a))) for a in np.linspace(0, tau, 25)[:-1]], .95, steel(P), 9, closed=True); P.blob((0, 0, 11.0), 2.7, plain(P, "ost_amber", (232, 148, 24), .14, 0, .06, 37), (1, 1, .9), 16, 10)
    P.tube([V3((2.3 * math.cos(a), 2.3 * math.sin(a), 9.6)) for a in np.linspace(0, tau, 17)[:-1]], .55, steel(P), 7, closed=True)
@make("Whistle")
def whistle(P):
    # Curved whistle with a rolled bell, a pierced mouthpiece and hanging loop.
    g = gold(P)
    lip = plain(P, "whistle_lip", (255, 215, 105), .28, .42, .025, 32)
    shade = plain(P, "whistle_inner", (118, 59, 15), .42, .32, .03, 33)
    deep = plain(P, "whistle_hole", (62, 31, 16), .64, .1, .02, 34)
    profile = [(-6.6, 3.9, .82), (-5.8, 3.9, .82), (-3.7, 3.95, 1.08),
               (-2.4, 4, 1.19), (0, 4.2, 1.38), (1.9, 4.65, 1.85),
               (3.4, 5.32, 2.45), (4.65, 6.18, 3.12)]
    P.tube([(x, 0, z) for x, z, r in profile], [r for x, z, r in profile], g, 24, caps=False)
    def collar(c, axis, radius, width, material):
        up = V3((0, 1, 0))
        side = axis.cross(up)
        P.tube([c + radius*(math.cos(a)*up + math.sin(a)*side)
                for a in np.linspace(0, tau, 24, endpoint=False)], width, material, 8, closed=True)
    mouth = V3((-6.6, 0, 3.9))
    P.tube([mouth, mouth + V3((.6, 0, 0))], .76, deep, 20)
    collar(mouth, V3((1, 0, 0)), .76, .18, lip)
    for x, z, r in (profile[2], profile[3], profile[5]):
        collar(V3((x, 0, z)), V3((1, 0, .28 if x > 0 else .04)).normalized(), r, .18, lip)
    bell = V3((4.65, 0, 6.18))
    axis = (bell - V3((3.4, 0, 5.32))).normalized()
    collar(bell, axis, 3.0, .34, lip)
    inner = len(P.f)
    P.tube([bell - axis*.05, bell - axis*.94, bell - axis*1.85], [2.91, 2.16, 1.28], shade, 24, caps=False)
    P.f[inner:] = [f[::-1] for f in P.f[inner:]]
    P.tube([bell - axis*1.82, bell - axis*1.90], 1.34, deep, 24)
    P.blob((-1.15, 0, 5.25), .72, deep, (.85, .83, .23), 12, 8)
    P.tube([(-5.1, 0, 3.45), (-5, 0, 2.1), (-4.2, 0, 1.08), (-2.8, 0, .55),
            (-1.25, 0, .53), (.65, 0, 1.06), (2.14, 0, 2.05), (2.9, 0, 3.23)], .38, g, 10)
@make("Axe_Magic")
def axe(P):
    """Inventory 23. Short swept haft, arched bronze back and trailing axe beard."""
    bronze = plain(P, "axe_bronze", (131, 77, 21), .31, .48, .022, 177)
    edge = plain(P, "axe_edge", (221, 149, 43), .26, .47, .035, 178)
    dark = plain(P, "axe_recess", (74, 37, 17), .56, .22, .08, 179)
    grip = plain(P, "axe_grip", (112, 52, 20), .64, .04, .1, 180)
    pale = plain(P, "axe_inlay", (246, 202, 120), .32, .35, .02, 181)
    def shaft(t):
        return V3((-6.3 + 6.1*t + .62*math.sin(math.pi*t), 0, 1.6 + 13.35*t))
    def band(t, length, r, mat):
        P.tube([shaft(t + length * j) for j in (-.5, -.27, .27, .5)],
               [r*.86, r, r, r*.86], mat, 20)
    P.tube([shaft(t) for t in np.linspace(0, 1, 29)], .89, grip, 18)
    band(.036, .081, 1.24, bronze)
    band(.025, .025, 1.25, edge)
    for i in range(6): band(.108 + i*.061, .055, 1.015, grip)
    band(.48, .078, 1.22, edge)
    band(.79, .37, 1.57, bronze)
    for t in (.615, .944): band(t, .062, 1.65, edge)
    # Continuous sections from the poll through the eye to the curved cutting edge.
    # x, lower and upper ends, half thickness, outward bow.
    sections = [(-5.4, 6.5, 12.9, .18, -.4), (-4.65, 7.6, 14.0, .66, -.28),
                (-3.22, 9.7, 14.58, .91, -.12), (-1.6, 10.1, 14.78, 1.1, 0),
                (.5, 9.35, 14.18, 1.0, .15), (1.85, 6.85, 13.72, .9, .41),
                (2.12, 3.64, 13.27, .80, 1.48), (1.6, 1.0, 13.2, .65, 2.85),
                (2.42, .67, 13.32, .49, 3.22), (3.4, .52, 13.46, .10, 3.58)]
    def side(s, t, sign):
        x, bottom, top, half, bow = s
        return V3((x + bow*math.sin(t*math.pi*.83) + max(0, x)*t*.25,
                   sign*half*(.73 + .27*math.sin(math.pi*t)), bottom + (top-bottom)*t))
    steps = 20
    sides = []
    for sign in (-1, 1):
        rows = [[side(s, j/steps, sign) for s in sections] for j in range(steps+1)]
        sides.append(rows)
        for k in range(len(sections)-1):
            mat = edge if k in (0, 8) else dark if k == 7 else bronze
            P.grid([r[k:k+2] for r in rows], [[(u, j/steps) for u in (0, 1)] for j in range(steps+1)], mat, sign > 0)
        # Three short hammered marks at the wide end.
        for z in (7.2, 8.15, 9.1):
            path = []
            for section in sections[5:8]:
                t = (z - section[1]) / (section[2] - section[1])
                path.append(side(section, t, sign) + V3((0, .04*sign, 0)))
            P.tube(path, .19, pale, 9)
        P.blob((-1.63, sign*1.41, 12.1), .69, dark, (1, .53, 1))
        P.blob((-1.63, sign*1.61, 12.1), .47, edge, (1, .63, 1))
    for k in (0, -1):
        for strip, flip in [([r[k] for r in sides], k == 0),
                            ([[r[k] for r in side_rows] for side_rows in sides], k != 0)]:
            P.grid(strip, [[(i/len(r), j) for i in range(len(r))] for j, r in enumerate(strip)], edge, flip)
    P.v = [(x, y, z - .52) for x, y, z in P.v]

for o in objs: G.export(o, o.name)
print("PROP ost_things", [(o.name, len(o.data.polygons)) for o in objs])
