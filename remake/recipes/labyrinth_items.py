"""KING NOLE'S LABYRINTH, the things one finds there (2026-12-27), folder labyrinth_items/.   python3 remake/tools/build_asset.py labyrinth_items [ONLY=Lantern WIDE=40]
Gaia_Sword (item 4, floor of 363), Iron_Boots (6, 374), Spike_Boots (8, 418), Lantern (26, 387), Logs (47, 415), Venus_Stone (16, 399), Gola_Nail / Gola_Horn / Gola_Fang (55 56 57: the chests of Ifrit, Miro, Spinner).
Boots = the cut of the Healing Boots (brunnen_things.py boot()), ring = the Mars Stone (destel_things.py).  Origin = middle of the foot on the ground, swords stand on their point."""
import math, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import gameprop as G
from homeprops import Piece, tau
from joinery import plain
from mathutils import Vector as V3, Matrix
G.start(); G.SMALL = True; objs = []; ONLY = os.environ.get("ONLY", "")
src = open(os.path.join(HERE, "brunnen_things.py")).read(); a, b = src.index("def lerp(T, u)"), src.index("def boots():"); exec(src[a:b].replace('"fire_" if tone', 'tone["q"] if tone'))      # lerp, BLUE, boot; every pair with stuff of its own
IRON = dict(q="iron_", steel=(92, 96, 104), light=(176, 182, 190), shade=(60, 62, 70), violet=(58, 36, 26), green=(128, 134, 144), deep=(38, 40, 46), lace=(150, 122, 74))
SNOW = dict(q="snow_", steel=(226, 236, 244), light=(250, 252, 255), shade=(150, 184, 214), violet=(40, 84, 150), green=(120, 186, 238), deep=(54, 70, 96), lace=(90, 150, 214))
def pair(name, seed, tone, more=None):
    P = Piece(name, seed)
    for x, y, t in ((-4.9, 3.6, math.radians(-12)), (4.7, 2.2, math.radians(8))):
        boot(P, x, y, t, 1, tone); M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(t, 4, "Z"); more and more(P, M)
    return P
def iron():
    def rivets(P, M):
        s = plain(P, "iron_rivet", (206, 210, 214), .3, .6, 0, 331)
        for z in (9.0, 13.4):
            for a in (-1.25, -.8, .8, 1.25, 2.3, -2.3): P.blob(M @ V3((3.12 * math.sin(a), .3 - 3.3 * math.cos(a), z)), .42, s, n=10, m=7)
    return pair("Iron_Boots", 6, IRON, rivets)
def snow():
    def claws(P, M):
        s = plain(P, "snow_claw", (198, 206, 214), .25, .7, 0, 332)
        for x, y in ((-2.6, -8.6), (0, -10.4), (2.6, -8.6), (-3.0, -4.0), (3.0, -4.0), (-2.2, 1.6), (2.2, 1.6)): P.tube([M @ V3((x, y, 1.0)), M @ V3((x * 1.16, y - (1.6 if y < -6 else 0), .5)), M @ V3((x * 1.24, y - (2.6 if y < -6 else 0), -.7))], [.55, .42, .06], s, 8)
    P = pair("Spike_Boots", 8, SNOW, claws); P.v = [(v[0], v[1], v[2] + .75) for v in P.v]; return P
def gaia():
    P = Piece("Gaia_Sword", 4); g = plain(P, "gaia_gold", (212, 160, 40), .3, .45, 0, 411); br = plain(P, "gaia_grip", (74, 50, 26), .7, 0, 0, 412); wh = plain(P, "gaia_blade", (206, 226, 196), .18, .3, 0, 413); fu = plain(P, "gaia_fuller", (62, 142, 66), .24, .2, 0, 414); vi = plain(P, "gaia_stone", (30, 168, 74), .10, 0, 0, 415); H = 21.0
    R = ((.05, .05), (3.0, 1.35), (8.0, 1.75), (14.0, 1.45), (H - .5, 1.75))                  # a leaf: swells, draws in, swells to the guard
    for sy in (-1, 1):
        for a, b, t0, t1, s in ((-1, -.66, .04, .42, wh), (-.66, -.26, .42, .52, wh), (-.26, .26, .32, .32, fu), (.26, .66, .52, .42, wh), (.66, 1, .42, .04, wh)):
            rows = [[V3((w * u, sy * t * min(1, w / 1.4), z)) for u, t in (((a, t0), (b, t1)) if sy < 0 else ((b, t1), (a, t0)))] for z, w in R]; P.grid(rows, [[(k * .3, j * .25) for k in (0, 1)] for j in range(5)], s)
    P.tube([V3((x, 0, H - 1.5 * (abs(x) / 4.4) ** 1.6)) for x in (-4.4, -3.4, -2.0, 0, 2.0, 3.4, 4.4)], [.35, .75, 1.0, 1.3, 1.0, .75, .35], g, 14); P.tube([V3((0, 0, H + .8)), V3((0, 0, H + 6.2))], .8, br, 14)
    for k in range(4): P.tube([V3((.84 * math.cos(a), .84 * math.sin(a), H + 1.9 + k * 1.15)) for a in np.linspace(0, tau, 17)[:-1]], .17, g, 6, closed=True)
    P.blob((0, 0, H + 7.0), 1.25, vi, n=18, m=12); [P.blob((0, sy * 1.05, H + .1), .9, vi, (1, .7, 1.1), 16, 10) for sy in (-1, 1)]; return P
def lantern():
    P = Piece("Lantern", 26); ir = plain(P, "lantern_iron", (104, 78, 40), .4, .6, 0, 421); dk = plain(P, "lantern_dark", (48, 40, 34), .5, .5, 0, 422)
    m = G.material("lantern_glass", np.full((8, 8, 3), (255., 206, 104)), .2); q = m.node_tree.nodes.get("Principled BSDF"); q.inputs["Emission Color"].default_value = (1, .58, .16, 1); q.inputs["Emission Strength"].default_value = 2.2; gl = P.slot("lantern_glass", m) if hasattr(P, "slot") else None
    if gl is None:
        from joinery import own; gl = own(P, "lantern_glass", lambda: m)
    P.rings([((0, 0, z), r, None) for r, z in ((.05, 0), (5.2, 0), (5.4, .6), (5.0, 1.4), (4.3, 1.8), (.05, 1.8))], ir, 28); P.rings([((0, 0, z), r, None) for r, z in ((3.1, 1.8), (3.7, 3.0), (4.0, 6.0), (3.7, 9.0), (3.1, 10.2))], gl, 24); P.rings([((0, 0, z), r, None) for r, z in ((4.2, 10.2), (4.7, 10.8), (3.9, 12.0), (2.0, 13.6), (1.3, 14.6), (.05, 14.8))], ir, 28)
    for k in range(6): a = tau * k / 6; P.tube([V3((r * math.cos(a), r * math.sin(a), z)) for r, z in ((4.1, 1.6), (4.5, 6.0), (4.1, 10.5))], .34, dk, 8)
    P.tube([V3((4.4 * math.cos(a), 0, 12.0 + 6.4 * math.sin(a))) for a in np.linspace(.0, math.pi, 15)], .36, dk, 8); return P
def logs():
    P = Piece("Logs", 47); ba = plain(P, "logs_bark", (112, 74, 38), .9, 0, .10, 431); en = plain(P, "logs_end", (204, 164, 104), .8, 0, .06, 432); ro = plain(P, "logs_rope", (176, 150, 92), .9, 0, 0, 433)
    for x, z, r in ((-3.7, 3.4, 3.4), (3.5, 3.3, 3.3), (0, 9.2, 3.2)):
        T = np.linspace(0, tau, 19)[:-1]; R = [[V3((x + r * (1 + .05 * math.sin(5 * t + x)) * math.cos(t), y, z + r * (1 + .05 * math.sin(4 * t + z)) * math.sin(t))) for t in list(T) + [T[0]]] for y in (-10, -4, 3, 10)]; P.grid(R, [[(i / 6, j / 2) for i in range(19)] for j in range(4)], ba)
        for y, s in ((-10, 1), (10, -1)): c = V3((x, y, z)); q = R[0 if y < 0 else 3]; [P.face([c, q[i], q[i + 1]] if s > 0 else [c, q[i + 1], q[i]], [(.5, .5), (0, 0), (1, 0)], en) for i in range(18)]
    for y in (-5.5, 5.5): P.tube([V3(q) for q in ((-7.2, y, 2.6), (-6.8, y, 5.6), (-3.2, y, 10.8), (0, y, 12.6), (3.2, y, 10.8), (6.8, y, 5.6), (7.0, y, 2.6), (3.6, y, -.1), (-3.6, y, -.1))], .5, ro, 8, closed=True)
    return P
def ivory(P, k): return plain(P, "gola_ivory", (232, 214, 170), .35, .05, .04, 440), plain(P, "gola_gold", (214, 160, 38), .3, .5, 0, 441), plain(P, "gola_gem%d" % k, ((220, 60, 26), (120, 60, 220), (30, 130, 220))[k], .10, 0, 0, 442 + k)
def cap(P, z, r, g, j): P.rings([((0, 0, a), b, None) for b, a in ((.05, z), (r, z), (r + .5, z + .7), (r + .2, z + 2.0), (r - .7, z + 2.6), (.05, z + 2.7))], g, 24); P.blob((0, 0, z + 3.2), 1.3, j, n=16, m=10)
def nail():      # a talon: strongly bent, flat inside
    P = Piece("Gola_Nail", 55); iv, g, j = ivory(P, 0); P.tube([V3((0, -5.4 * math.sin(u * 1.5) ** 1.4 if u else 0, 15.5 - 14.8 * u + 1.5 * u * u)) for u in np.linspace(0, 1, 13)], [2.9 * (1 - u) ** .7 + .06 for u in np.linspace(0, 1, 13)], iv, 18); cap(P, 15.0, 2.9, g, j); return P
def horn():      # turned in itself, with rings
    P = Piece("Gola_Horn", 56); iv, g, j = ivory(P, 1); U = np.linspace(0, 1, 40); P.tube([V3((3.0 * math.sin(u * 5.2) * u, 3.0 * (1 - math.cos(u * 5.2)) * u * .6, 2.6 + 17.5 * u)) for u in U], [3.3 * (1 - u) ** .8 * (1 + .09 * math.sin(u * 60)) + .06 for u in U], iv, 18); P.rings([((0, 0, z), r, None) for r, z in ((.05, 0), (4.0, 0), (4.4, .8), (4.0, 2.4), (3.2, 3.1), (.05, 3.1))], g, 26); [P.blob((4.1 * math.cos(a), 4.1 * math.sin(a), 1.4), .75, j, n=12, m=8) for a in np.linspace(0, tau, 7)[:-1]]; return P
def fang():      # straight, long, pointed
    P = Piece("Gola_Fang", 57); iv, g, j = ivory(P, 2); U = np.linspace(0, 1, 14); P.tube([V3((0, -1.7 * u * u, 17.0 - 16.6 * u)) for u in U], [2.7 * (1 - u ** 1.8) ** .8 + .05 for u in U], iv, 18); cap(P, 16.4, 2.7, g, j); return P
def venus():
    s = open(os.path.join(HERE, "destel_things.py")).read(); i = s.index("def mars_stone("); k = re.search(r"\n(?=\S)", s[i + 10:]).start() + i + 10; e = dict(globals()); exec("import math\n" + s[i:k], e); return e["mars_stone"]("Venus_Stone", (236, 170, 40), (255, 208, 90), "ring_venus")
L = dict(Gaia_Sword=gaia, Iron_Boots=iron, Spike_Boots=snow, Lantern=lantern, Logs=logs, Gola_Nail=nail, Gola_Horn=horn, Gola_Fang=fang, Venus_Stone=venus)
for n, f in L.items():
    if ONLY and n not in ONLY.split(","): continue
    try: P = f(); o = P.build(38); G.export(o, P.name); objs.append(o)
    except Exception as e: import traceback; traceback.print_exc(); print("Error in", n)
G.group_sheet(objs, "labyrinth" if not ONLY else "probe", float(os.environ.get("WIDE", "150")), (1800, 1000), ((0, 26),), samples=16, gap=8, rows=2)
