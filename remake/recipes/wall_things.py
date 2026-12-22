"""ON THE WALL: pictures, banners, weapons and house things beyond Massan.   python3 remake/tools/build_asset.py wall_things
Read on the wall pictures cut out for the room editor (roomkit/*.json "pictures"; a wall piece is drawn as wide as it is, its height without the slope of half the width).
Rooms of the originals: see the "rooms" entries there.  Wall = plane y = 0, piece in front (-y), z 0 = lowest point.  Small files: G.SMALL, few materials per piece."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G, homeprops as HP
from gameprop import Paint, material, smooth_path
from homeprops import Piece, tau
from wallkit import boss, sheet, disc, frame, slab, FRONT
from skull import skull
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; V3 = Vector; objs = []; _m = {}
def plain(P, name, c, rough=0.5, metal=0.0, grain=0.08, seed=1):
    if name not in _m: _m[name] = material(name, Paint(4, 4, c, 32, grain, seed).c, rough, metal)
    return P.names.index(name) if name in P.names else P.custom(_m[name])
gold = lambda P: plain(P, "w_gold", (224, 176, 58), 0.32, 0.35, 0.06, 6)
brass = lambda P: plain(P, "w_brass", (182, 160, 70), 0.38, 0.3, 0.10, 16)
steel = lambda P: plain(P, "w_steel", (196, 200, 206), 0.28, 0.4, 0.05, 7)
iron = lambda P: plain(P, "w_iron", (70, 72, 78), 0.45, 0.35, 0.10, 4)
def pic(P, name, p, rough=0.85): return P.custom(material(name, p.c, rough))
def done(P, sharp=45): objs.append(P.done(sharp=sharp))

def painting():      # castle: heavy brass frame, a grey sky over a meadow of red flowers
    P = Piece("Painting", 3); w, h = 40, 32; p = Paint(w, h, (112, 114, 120), 16, 0.10, 3); r = np.random.default_rng(4); hill = 11 + 3.0 * np.sin(p.x / 9) + 1.5 * np.sin(p.x / 4 + 1)
    p.c += (np.clip((p.y - 12) / 20, 0, 1) * 34)[..., None]; cl = np.clip(p.noise(7) * 1.6 + p.noise(3) * 0.6 - 0.2, 0, 1) * (p.y > hill); p.c = p.c * (1 - cl[..., None] * .55) + 196 * cl[..., None] * .55
    m = p.y < hill; p.c[m] = (np.array([92., 92., 46.]) * (1 + 0.25 * p.noise(2.0) + 0.012 * (p.y - 6))[..., None])[m]
    for x, y in zip(r.uniform(1, 39, 95), r.uniform(1.5, 14, 95)):
        if y < 11 + 3.0 * math.sin(x / 9) + 1.5 * math.sin(x / 4 + 1) + 0.6: p.fill(p.disc(x, y, r.uniform(0.45, 0.95) * (1.15 - y / 26)), ((226, 52, 46), (246, 110, 92), (164, 24, 24))[r.integers(3)], 0.12)
    for x, y in ((9, 24), (12, 26), (15.5, 25), (28, 22)): p.fill(p.curve([(x - 1.4, y + .6), (x - .5, y + .9), (x, y), (x + .5, y + .9), (x + 1.4, y + .6)], 0.32), (236, 236, 236), 0.1)
    frame(P, 48, 40, 5.2, brass(P), pic(P, "Painting_front", p), 3.0)
    for x in (-21.4, 21.4):
        for z in (2.6, 37.4): disc(P, x, z, [(2.6, 2.6), (2.5, 3.6), (1.5, 4.1), (0.02, 4.4)], brass(P), 14)
    done(P)
def land(name, w, h, rail, wood, sea=False):
    P = Piece(name, 5); iw, ih = w - 1.2 * rail, h - 1.2 * rail; p = Paint(iw, ih, (66, 104, 226), 24, 0.04, 5); p.c = p.c * (1 - 0.25 * (1 - p.y / ih))[..., None] + 58 * (1 - p.y / ih)[..., None]; r = np.random.default_rng(6)
    for x, y in zip(r.uniform(0, iw, 5), r.uniform(ih * 0.58, ih * 0.9, 5)):
        for k in range(4): p.fill(p.disc(x + (k - 1.5) * ih * 0.07, y + ih * 0.02 * (k % 2), ih * (0.045 + 0.02 * (k in (1, 2)))), (240, 244, 250), 0.25)
    for k, (c, a) in enumerate((((84, 116, 74), 0.44), ((44, 142, 58), 0.33), ((92, 96, 36), 0.17))): hill = ih * (a + 0.10 * np.sin(p.x / iw * 5 + k * 2.1) + 0.03 * np.sin(p.x / iw * 13 + k)); p.fill(p.y - hill, c, 0.12)
    frame(P, w, h, rail, P.m(wood), pic(P, name + "_front", p), 1.6 + rail * 0.2); done(P)
def flag():          # red banner with a gold border, cut like a swallow's tail, on a silver rod
    P = Piece("Banner_Tail", 7); low = lambda x: 6.0 * (1 - abs(x) / 7.0); p = Paint(14, 26, (206, 28, 16), 24, 0.06, 7); e = np.minimum(np.minimum(p.x, 14 - p.x), (p.y - 6.0 * (1 - np.abs(p.x - 7) / 7.0)) * 0.76); p.fill(e - 1.9, (240, 186, 52), 0.06); p.fill(np.abs(e - 1.9) - 0.12, (150, 88, 20), 0.06)
    sheet(P, pic(P, "Banner_tail_cloth", p, 0.9), 14, 26, 0, -0.8, 0.55, 0.0, 24, 18, low=low); P.tube([V3((x, -1.1, 26.2)) for x in (-8.2, 0, 8.2)], 0.75, steel(P), 10)
    for x in (-8.4, 8.4): P.blob((x, -1.1, 26.2), 1.15, steel(P), n=12, m=8)
    done(P)
def pan():
    P = Piece("Pan", 9); i = iron(P); disc(P, 0, 5.2, [(0.02, 0.5), (3.7, 0.5), (4.5, 1.0), (5.2, 2.7), (5.35, 2.9), (5.0, 3.0), (4.4, 1.7), (3.6, 1.1), (0.02, 1.0)], i, 28)
    P.box(-0.75, 0.75, -1.9, -1.0, 9.8, 22.0, 0.35, i, "z"); P.tube([V3((1.15 * math.cos(a), -1.45, 23.0 + 1.35 * math.sin(a))) for a in np.linspace(0, tau, 15)[:-1]], 0.42, i, 7, closed=True); P.blob((0, -0.6, 24.0), 0.7, P.m("dark"), (0.8, 1.4, 0.8), 10, 7); done(P)
def axes():
    P = Piece("Axes_Crossed", 11); s = steel(P); i = iron(P); O = V3((0, 0, 9.0))
    def one(turn, y, both):
        M = Matrix.Translation(O) @ Matrix.Rotation(math.radians(turn), 4, "Y"); T = lambda x, z: M @ V3((x, y, z)); L = 26.0
        P.tube([T(0.25 * math.sin(z / 5), z) for z in np.linspace(-11, L, 11)], [0.95] + [0.82] * 9 + [0.7], P.m("orange"), 10, vlen=32); P.tube([T(0, -11.6), T(0, -10)], 1.15, i, 10)
        for z in (L - 9.6, L - 1.6): P.tube([T(0, z), T(0, z + 1.4)], 1.35, i, 12)
        for sg in ((-1, 1) if both else (1 if turn > 0 else -1,)):       # crescent: a dark body, a bright edge
            R = 9.6 if both else 11.0; H = 6.2 if both else 8.4; n = 12; c = [(sg * (R - 2.2 * (2 * t - 1) ** 2), L - 5 + H * (2 * t - 1)) for t in np.linspace(0, 1, n + 1)]; m = [(sg * (abs(x) - 1.9), L - 5 + (z - L + 5) * 0.88) for x, z in c]; a = [(sg * 0.9, L - 5 + 3.0 * (2 * t - 1)) for t in np.linspace(0, 1, n + 1)]
            for f in (-1, 1):
                rows = [[M @ V3((x, y + f * d, z)) for x, z in q] for q, d in ((a, 0.95), (m, 0.5), (c, 0.02))]; uv = [[(j / n, k * 0.4) for j in range(n + 1)] for k in range(3)]; P.grid(rows[:2], uv[:2], i, f * sg < 0); P.grid(rows[1:], uv[1:], s, f * sg < 0)
            for j in (0, n): P.face([M @ V3((q[j][0], y + d, q[j][1])) for q, d in ((a, -0.95), (m, -0.5), (c, 0), (m, 0.5), (a, 0.95))][::1 if (j == 0) == (sg > 0) else -1], [(0, 0)] * 5, i)
        if not both: P.tube([T(-sg_(turn) * 0.9, L - 5), T(-sg_(turn) * 3.6, L - 5)], [1.4, 0.5], i, 9)
    sg_ = lambda t: 1 if t > 0 else -1
    one(-46, -1.4, False); one(40, -3.4, True); P.blob((0, -3.0, 9.4), 1.5, "rope", (1.2, 1.1, 0.9), 12, 8); done(P, 35)
def spear_rack():
    P = Piece("Spear_Rack_Wall", 13); s = steel(P)
    P.board(-20.5, 20.5, -1.9, 0, 21.0, 25.6, "orange", "x", 0.7)
    for k in range(4):
        x = -12.75 + 8.5 * k; P.tube([V3((x, -3.0, z)) for z in np.linspace(0.2, 47, 6)], 0.85, P.m("orange"), 10, vlen=32); P.tube([V3((x + 1.55 * math.cos(a), -2.6 + 1.5 * math.sin(a), 23.3)) for a in np.linspace(0, tau, 13)[:-1]], 0.42, P.m("rope"), 7, closed=True)
        P.lathe((x, -3.0, 45.8), [(0.9, 0), (1.25, 0.3), (1.2, 1.8), (0.8, 2.4)], iron(P), 12); rows = [[V3((x + w * a, -3.0 + t * b, 47.6 + z)) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1), (1, 0))] for z, w, t in ((0, 0.7, 0.6), (1.2, 1.9, 0.6), (3.0, 2.15, 0.6), (5.6, 1.6, 0.5), (8.0, 0.8, 0.3), (9.8, 0.05, 0.04))]; P.grid(rows, [[(j / 4, i / 6) for j in range(5)] for i in range(6)], s)
    done(P, 35)
def crest():         # golden cross on dark panels, horns turned up, a ruby in the middle
    P = Piece("Gold_Crest", 15); g = gold(P); d = plain(P, "w_panel", (58, 58, 64), 0.6, 0.1, 0.12, 9)
    slab(P, [(-10.5, 0.6), (10.5, 0.6), (10.5, 19.0), (12.0, 28.5), (2.0, 25.0), (0, 30), (-2.0, 25.0), (-12.0, 28.5), (-10.5, 19.0)], 1.6, 1.2, d, -0.8, centre=(0, 15))
    bar = lambda q, r: P.tube([V3((x, -1.7, z)) for x, z in q], r, g, 9)
    for sg in (-1, 1): bar([(sg * 10.5, 0.6), (sg * 10.5, 10), (sg * 10.5, 18.4)], 0.95); bar([(0, 0.9), (sg * 5, 0.6), (sg * 10.6, 0.6)], 0.95); bar([(p.x, p.y) for p in smooth_path([(sg * 1.0, 19.5, 0), (sg * 6.0, 18.9, 0), (sg * 10.8, 19.6, 0), (sg * 12.6, 23.5, 0), (sg * 12.4, 28.6, 0)], 4)], [1.3] * 13 + [0.9, 0.7, 0.45, 0.15]); bar([(sg * 1.2, 23.6), (sg * 5.6, 25.0), (sg * 10.6, 27.0), (sg * 12.3, 28.0)], [0.9, 0.85, 0.75, 0.4])
    P.tube([V3((0, -2.0, z)) for z in (0.0, 8, 16, 24, 29, 32.4)], [0.9, 1.3, 1.5, 1.4, 0.9, 0.08], g, 10); disc(P, 0, 19.4, [(4.2, 1.8), (4.1, 3.0), (3.2, 3.6), (2.7, 3.3)], g, 26); disc(P, 0, 19.4, [(2.8, 2.9), (2.5, 3.9), (1.5, 4.6), (0.02, 4.9)], plain(P, "w_ruby", (206, 22, 18), 0.12, 0, 0.08, 12), 14); done(P, 40)
def weave():
    P = Piece("Wall_Rug", 17); w, h = 30, 23; p = HP.weave_paint(w, h, (164, 162, 158), (120, 118, 116), (190, 22, 18), 20, 6, 1.0, 1.0, 1.1); Y = (190, 184, 72); cx, cy = w / 2, h / 2; f = np.hypot((p.x - cx), (p.y - cy) * 1.0)
    for r_, c, t in ((6.6, (190, 22, 18), 0.7), (5.3, Y, 1.0), (3.7, (34, 32, 26), 1.2), (2.4, Y, 0.7), (1.2, (190, 22, 18), 1.2)): p.fill(np.abs(f - r_) - t / 2, c, 0.08)
    for sx in (-1, 1): p.fill(p.curve([(cx + sx * 8.4, cy - 7.0), (cx + sx * 11.4, cy - 6.6), (cx + sx * 9.2, cy - 2.6), (cx + sx * 11.6, cy + 0.8), (cx + sx * 9.0, cy + 3.6), (cx + sx * 11.2, cy + 7.0), (cx + sx * 8.2, cy + 7.2)], 1.3), Y, 0.08)
    sheet(P, pic(P, "Rug_wall", p, 0.95), w, h, 0, -0.5, 0.35, 0.3, 26, 14, 0.4); P.tube([V3((x, -0.7, h + 0.3)) for x in (-16.5, 0, 16.5)], 0.7, P.m("orange"), 9, vlen=32); done(P)
def small_banner(name, base, draw, rod, knob, fringe=None):
    P = Piece(name, 19); w, h = 14, 15; p = Paint(w, h, base, 28, 0.06, 8); draw(p); z0 = 1.6 if fringe else 0.0; sheet(P, pic(P, name + "_cloth", p, 0.9), w, h, z0, -0.5, 0.45, 0.25, 18, 12); z = z0 + h + 0.2; P.tube([V3((x, -0.8, z)) for x in (-8, 0, 8)], 0.6, rod(P), 9)
    for x in (-8.1, 8.1): P.blob((x, -0.8, z), 0.95, knob(P), n=12, m=8)
    if fringe:
        for k in range(17): x = -6.8 + 0.85 * k; P.tube([V3((x, -0.9, z0 + 0.3)), V3((x + 0.12 * math.sin(k * 2), -1.0, z0 - 0.6)), V3((x + 0.2 * math.sin(k * 3), -0.95, z0 - 1.5))], [0.34, 0.4, 0.14], fringe(P), 6)
    done(P)
def beast(p):        # golden winged crest on red: two spread wings, a pale body between them (sixteen pixels do not tell more)
    Y = (240, 196, 62); W_ = (246, 236, 214); K = (150, 20, 18); p.fill(np.abs(p.rect(0.7, 0.7, 13.3, 14.3)) - 0.25, (250, 146, 132), 0.06)
    for s in (-1, 1):
        w = lambda q: [(7 + s * x, y) for x, y in q]
        p.fill(p.poly(w([(0.7, 9.6), (2.0, 11.6), (4.6, 12.6), (5.3, 11.4), (5.1, 7.6), (4.4, 5.0), (3.9, 6.4), (3.2, 4.0), (2.7, 5.8), (1.9, 3.6), (1.5, 5.8), (0.7, 6.2)])), Y)
        for x0, y0, x1, y1 in ((1.6, 9.8, 1.5, 6.2), (2.8, 10.6, 2.8, 6.4), (4.0, 11.2, 4.0, 7.0)): p.fill(p.line(w([(x0, y0), (x1, y1)]), 0.28), K)
        p.fill(p.line(w([(0.3, 3.8), (1.3, 1.9)]), 0.6), Y)
    p.fill(p.poly([(7, 12.6), (7.9, 11.4), (7.7, 9.6), (8.2, 7.4), (7, 3.0), (5.8, 7.4), (6.3, 9.6), (6.1, 11.4)]), W_)
def violet(p):
    q = np.hypot((p.x - 7) / 3.9, (p.y - 7.2) / 5.4); d = (q - 1) * 4; p.fill(d - 0.5, (30, 16, 50), 0.1); p.fill(d, (86, 44, 140), 0.1); p.fill(d + 1.3, (52, 24, 96), 0.25); p.fill(p.curve([(8.6, 11.2), (9.8, 8.6), (9.4, 5.2), (8.2, 3.6)], 0.9), (206, 198, 236), 0.15); p.fill(p.disc(8.2, 9.8, 0.7), (240, 238, 250), 0.15); p.fill(np.abs(p.rect(0.6, 0.6, 13.4, 14.4)) - 0.3, (150, 146, 196), 0.06)
def striped(p):
    for y, t, c in ((13.4, 1.0, (150, 48, 8)), (11.4, 1.1, (212, 176, 60)), (9.2, 1.2, (160, 158, 156)), (7.4, 0.8, (190, 24, 18)), (5.8, 1.2, (160, 158, 156)), (4.2, 0.9, (190, 24, 18)), (2.0, 2.4, (196, 184, 52))): p.fill(np.abs(p.y - y - 0.12 * np.sign(np.sin(p.x * 4))) - t / 2, c, 0.06)
    p.c *= (1 + 0.07 * np.sin(p.x * tau / 0.7))[..., None]
def emblem():
    P = Piece("Emblem", 21); p = Paint(12, 14, (196, 32, 34), 28, 0.05, 9); q = np.hypot((p.x - 6) / 6, (p.y - 7) / 7); p.fill((q - 0.70) * 6, (238, 188, 54), 0.08); p.fill((q - 0.60) * 6, (196, 32, 34), 0.08); p.fill(p.curve([(5.0, 10.6), (7.4, 10.4), (7.0, 7.4), (4.8, 6.8), (4.8, 3.9), (7.2, 3.6)], 1.7), (240, 190, 58), 0.08); p.fill(p.curve([(8.2, 9.0), (8.4, 6.0), (7.2, 5.2)], 1.0), (22, 80, 128), 0.08); p.fill(p.curve([(3.9, 9.2), (3.6, 7.6)], 0.9), (22, 80, 128), 0.08)
    e = boss(P, 5.6, 6.6, 1.7, pic(P, "Emblem_enamel", p, 0.25), 7.2); P.tube([V3((q.x, -0.8, q.z)) for q in e[:-1]], 0.65, plain(P, "w_rose", (236, 104, 96), 0.35, 0, 0.05, 10), 9, closed=True); done(P)
def chain():
    P = Piece("Skull_Chain", 23); b = plain(P, "w_bone", (206, 202, 188), 0.7, 0, 0.08, 11); k = P.m("shade"); H = 58.0
    for sg in (-1, 1):
        n = 40; pa = [V3((sg * (2.6 + 0.5 * math.sin(z / 3)), -1.4, z)) for z in np.linspace(3.0, H, n)]
        for j in range(n - 1): P.tube([pa[j], pa[j + 1]], 0.55, P.m("red" if j % 2 else "yellow"), 7)
        P.blob((sg * 2.7, -1.5, 2.2), 1.2, b, (1.1, 0.9, 1.0), 10, 7); P.blob((sg * 3.5, -1.5, 1.0), 0.8, b, n=9, m=6)
    P.tube([V3((-2.6, -1.4, H)), V3((0, -1.0, H + 1.6)), V3((2.6, -1.4, H))], 0.6, P.m("rope"), 8); P.blob((0, -0.5, H + 1.6), 0.9, iron(P), n=10, m=7)
    for z in (11.0, 28.0, 45.0): skull(P, V3((0, -3.2, z)), 0.92, b, k)
    done(P, 60)
def metal_shield():
    P = Piece("Shield_Metal", 25); p = Paint(13, 16, (92, 84, 40), 28, 0.16, 12); p.fill(p.curve([(4, 12), (6.5, 9), (4.5, 6), (7, 3.5)], 1.2), (150, 112, 40), 0.3, 0.7); p.fill(p.curve([(9, 12.5), (8, 9), (10, 5.5)], 0.9), (54, 54, 24), 0.3, 0.8)
    e = boss(P, 5.6, 7.0, 2.2, pic(P, "Shield_metal_front", p, 0.4), 8.0); P.tube([V3((q.x, -0.8, q.z)) for q in e[:-1]], 0.95, steel(P), 10, closed=True); disc(P, 0, 8.0, [(1.9, 2.3), (1.6, 3.4), (0.7, 4.0), (0.02, 4.1)], steel(P), 16)
    for k in range(6): a = tau * k / 6; P.blob((5.6 * math.cos(a), -1.6, 8.0 + 7.0 * math.sin(a)), 0.5, iron(P), (1, 0.7, 1), 8, 6)
    done(P, 50)
def shelf():         # board on two brackets, a blue bottle and a pile of dark pots with a lid
    P = Piece("Wall_Shelf", 27); P.boards("y", -14.0, 0, 3, (-16, 16), 7.4, 9.0, "orange", r=0.35, jit=0.1)
    for x in (-13, 13): P.box(x - 0.8, x + 0.8, -1.4, 0, 0, 7.4, 0.25, P.m("dark"), "z"); P.tube([V3((x, -0.9, 0.9)), V3((x, -5.6, 3.4)), V3((x, -11.4, 7.3))], [0.9, 0.8, 0.8], P.m("dark"), 8)
    P.lathe((-8.5, -7.5, 9.0), [(0.02, 0), (2.0, 0), (2.2, 0.5), (2.2, 6.4), (1.7, 7.6), (0.95, 8.6), (0.9, 11.0), (1.35, 11.2), (1.3, 11.9), (0.02, 12.0)], P.m("blue"), 20); d = plain(P, "w_pot", (62, 62, 68), 0.4, 0.3, 0.1, 13)
    for z, r in ((9.0, 5.9), (12.3, 5.9), (15.6, 5.9)): P.lathe((5.5, -7.2, z), [(0.02, 0.1), (r - 1.3, 0.1), (r - 0.3, 0.9), (r, 2.6), (r + 0.35, 3.0), (r + 0.1, 3.4)], d, 28)
    P.lathe((5.5, -7.2, 18.8), [(6.1, 0), (6.0, 0.5), (4.4, 1.3), (1.2, 1.8), (0.7, 2.0), (0.7, 2.5), (1.2, 2.8), (1.1, 3.4), (0.02, 3.6)], steel(P), 28); done(P)
def curtain():       # castle: heavy red cloth with a swag on top and a gold hem
    P = Piece("Curtain", 29); W, H = 32.0, 79.0; p = Paint(16, 40, (176, 18, 20), 12, 0.07, 14); hem = np.abs(p.y - 1.1) - 0.35; p.fill(hem, (232, 188, 54), 0.08); p.fill(np.abs(p.y - 1.9) - 0.10, (232, 188, 54), 0.08); X = (p.x / 16 - 0.5) * 32; p.c *= (0.74 + 0.30 * np.sin(tau * X / 5.6 + 0.5 * np.sin(X / 9)))[..., None]; s = pic(P, "Curtain_cloth", p, 0.85)   # the valleys of the folds are nearly black in the drawing
    nx, ny = 64, 12; f = lambda x, t: 2.4 + 2.2 * math.sin(tau * x / 5.6 + 0.5 * math.sin(3 * t + x / 9)) * (0.55 + 0.45 * (1 - t)) + 0.4 * math.sin(tau * x / 2.7 + 2 * t)
    A = [[V3((-W / 2 + W * i / nx, -1.0 - f(-W / 2 + W * i / nx, j / ny), 0.4 * math.sin(i * 0.55) + 0.4 + (H - 4) * j / ny)) for i in range(nx + 1)] for j in range(ny + 1)]; U = [[(i / nx * 2 % 1.0001, j / ny * 0.999) for i in range(nx + 1)] for j in range(ny + 1)]; U = [[(i / nx, j / ny) for i in range(nx + 1)] for j in range(ny + 1)]; P.grid(A, U, s)
    P.grid([[v + V3((0, 0.5, 0)) for v in r] for r in A], U, s, True)
    for sg in (0, 1):                 # two swags with gold trim
        x0 = -W / 2 + sg * W / 2; rows = []; uv = []; m = 14
        for j in range(8):
            t = j / 7; rows.append([V3((x0 + W / 2 * i / m, -4.6 - 1.6 * math.sin(math.pi * t) - 0.8 * math.sin(math.pi * i / m) - 0.45 * math.sin(tau * t * 3), H - 1.0 - t * (3.0 + 11.5 * math.sin(math.pi * i / m)))) for i in range(m + 1)]); uv.append([(i / m, 0.95 - 0.5 * t) for i in range(m + 1)])
        P.grid(rows[::-1], uv[::-1], s); P.grid([[v + V3((0, 0.6, 0)) for v in r] for r in rows[::-1]], uv[::-1], s, True); P.tube([v + V3((0, -0.1, 0)) for v in rows[-1]], 0.5, gold(P), 7)
        for i in range(1, m, 1): v = rows[-1][i]; P.tube([v, v + V3((0, 0, -1.5))], [0.36, 0.14], gold(P), 5)
    P.tube([V3((x, -3.4, H - 0.6)) for x in (-W / 2 - 1.5, 0, W / 2 + 1.5)], 0.9, gold(P), 10)
    for x in (-W / 2 - 2.0, W / 2 + 2.0): P.blob((x, -3.4, H - 0.6), 1.6, gold(P), n=14, m=9); P.box(x * 0.94 - 0.6, x * 0.94 + 0.6, -3.4, 0, H - 1.2, H, 0.2, gold(P))
    done(P, 60)

painting(); land("Landscape", 30, 22, 3.4, "tan"); land("Picture_Small", 15, 15, 2.2, "orange"); flag(); pan(); axes(); spear_rack(); crest(); weave(); small_banner("Banner_Crest", (198, 26, 26), beast, steel, steel); small_banner("Banner_Violet", (26, 24, 32), violet, lambda P: plain(P, "w_lilac", (150, 146, 196), 0.35, 0.2), lambda P: P.m("red")); small_banner("Banner_Striped", (206, 88, 24), striped, lambda P: P.m("orange"), lambda P: P.m("orange"), lambda P: P.m("yellow")); emblem(); chain(); metal_shield(); shelf(); curtain()
G.group_sheet(objs, "wand", 260, (2000, 1300), ((0, 14),), samples=16, gap=9, rows=2)
