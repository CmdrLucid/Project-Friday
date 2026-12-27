"""KING NOLE'S LABYRINTH, the things one finds there (2026-12-27), folder labyrinth_items/.   python3 remake/tools/build_asset.py labyrinth_items [ONLY=Lantern WIDE=40]
Gaia_Sword (item 4, floor of 363), Iron_Boots (6, 374), Spike_Boots (8, 418), Lantern (26, 387), Logs (47, 415), Venus_Stone (16, 399), Gola_Nail / Gola_Horn / Gola_Fang (55 56 57: the chests of Ifrit, Miro, Spinner).
Boots = the cut of the Healing Boots (brunnen_things.py boot()), ring = the Mars Stone (destel_things.py).  Origin = middle of the foot on the ground, swords stand on their point."""
import math, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import gameprop as G
from homeprops import Piece, tau
from joinery import own, plain
from mathutils import Vector as V3, Matrix
G.start(); G.SMALL = True; objs = []; ONLY = os.environ.get("ONLY", "")
src = open(os.path.join(HERE, "brunnen_things.py")).read(); a, b = src.index("def lerp(T, u)"), src.index("def boots():"); exec(src[a:b].replace('"fire_" if tone', 'tone["q"] if tone'))      # lerp, BLUE, boot; every pair with stuff of its own
# colours read on the item pictures (tools/item_picture.py; user 2026-12-27: the first set was built without looking: blade must be green all over, snow boots black, no claws)
IRON = dict(q="iron_", steel=(104, 122, 128), light=(198, 206, 210), shade=(74, 88, 94), violet=(40, 22, 70), green=(156, 170, 176), deep=(24, 20, 36), lace=(52, 28, 92))
SNOW = dict(q="snow_", steel=(20, 18, 26), light=(50, 24, 92), shade=(34, 26, 52), violet=(14, 10, 22), green=(30, 28, 42), deep=(66, 100, 104), lace=(196, 200, 204))
def pair(name, seed, tone, more=None):
    P = Piece(name, seed)
    for x, y, t in ((-4.9, 3.6, math.radians(-12)), (4.7, 2.2, math.radians(8))):
        boot(P, x, y, t, 1, tone); M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(t, 4, "Z"); more and more(P, M)
    return P
def iron():
    def plates(P, M):      # bands of sheet iron round the shaft, held by rivets, a ridge over the toe cap
        a_ = plain(P, "iron_plate", (142, 156, 162), .30, .95, .10, 334); b_ = plain(P, "iron_rivet", (212, 218, 220), .22, .95, 0, 331); D_ = lambda a, r, z: M @ V3((r * math.sin(a), .3 - (r + .2) * math.cos(a), z))
        for z, h in ((6.9, 2.1), (9.6, 2.1)):
            T = np.linspace(.62, tau - .62, 31); r = 3.42; P.grid([[D_(t, r + o, z + q) for t in T] for o, q in ((-.25, 0), (.12, .12), (.2, h * .5), (.12, h - .12), (-.25, h))], [[(i / 8, k / 4) for i in range(31)] for k in range(5)], a_)
            for t in np.linspace(.78, tau - .78, 8): P.blob(D_(t, r + .24, z + h * .5), .40, b_, n=12, m=8)
        for t in np.linspace(.35, tau - .35, 12): P.blob(D_(t, 4.02, 14.2), .42, b_, n=12, m=8)
        P.tube([M @ V3((0, y, z)) for y, z in ((-10.6, 2.6), (-9.8, 4.4), (-8.4, 5.5), (-6.8, 5.9))], [.3, .5, .55, .3], a_, 10)
        for sx in (-1, 1):
            for y in (-8.6, -6.6): P.blob(M @ V3((sx * 2.75, y, 4.1)), .40, b_, n=12, m=8)
    P = pair("Iron_Boots", 6, IRON, plates)
    import bpy
    for m in bpy.data.materials:
        if m.name.split(".")[0] in ("iron_steel", "iron_light", "iron_shade", "iron_green"): q = m.node_tree.nodes.get("Principled BSDF"); q.inputs["Metallic"].default_value = .92; q.inputs["Roughness"].default_value = .33
    return P
def snow():      # black, violet edges, silver buckles; the sole is thick and set all round with short blunt studs
    def studs(P, M):
        so = plain(P, "snow_sole", (30, 36, 42), .8, 0, 0, 333); st = plain(P, "snow_stud", (150, 176, 178), .35, .5, 0, 332)
        E = lambda t, g: (math.copysign(abs(math.sin(t)) ** .85, math.sin(t)) * (3.5 + .28 * math.cos(t) + g - .30 * math.exp(-((math.cos(t) + .05) / .3) ** 2)), -3.35 - math.cos(t) * (7.25 + g)); T = np.linspace(0, tau, 49)
        P.grid([[M @ V3((*E(t, g), z)) for t in T] for g, z in ((-.3, -1.5), (.25, -1.3), (.35, -.3), (.2, .3))], [[(i / 12, k / 3) for i in range(49)] for k in range(4)], so); c = M @ V3((0, -3.35, -1.5)); q = [M @ V3((*E(t, -.3), -1.5)) for t in T]; [P.face([c, q[k + 1], q[k]], [(0, 0)] * 3, so) for k in range(48)]
        for t in np.linspace(0, tau, 19)[:-1]: x, y = E(t, -.55); P.rings([((M @ V3((x, y, z))), r, None) for r, z in ((.05, -2.35), (.34, -2.3), (.55, -1.45))], st, 10)
        for x, y in ((0, -7.6), (-1.6, -5.4), (1.6, -5.4), (0, -2.6), (0, .8), (-1.5, 1.8), (1.5, 1.8)): P.rings([((M @ V3((x, y, z))), r, None) for r, z in ((.05, -2.35), (.34, -2.3), (.55, -1.45))], st, 10)
    P = pair("Spike_Boots", 8, SNOW, studs); P.v = [(v[0], v[1], v[2] + 2.35) for v in P.v]; return P
def glow(name, col, strength, rough=.2):
    m = G.material(name, np.full((8, 8, 3), col, float), rough); q = m.node_tree.nodes.get("Principled BSDF"); q.inputs["Emission Color"].default_value = (*[(c / 255) ** 2.2 for c in col], 1); q.inputs["Emission Strength"].default_value = strength; return m
def gaia():      # a straight blade, green from edge to edge, its middle nearly white; short dark guard, dark grip with violet
    P = Piece("Gaia_Sword", 4); st = plain(P, "gaia_steel", (62, 92, 94), .35, .5, 0, 411); br = plain(P, "gaia_grip", (18, 16, 24), .6, 0, 0, 412); vi = plain(P, "gaia_violet", (60, 26, 116), .3, 0, 0, 415); gr = own(P, "gaia_green", lambda: glow("gaia_green", (30, 168, 4), .42)); co = own(P, "gaia_core", lambda: glow("gaia_core", (196, 250, 178), .9)); H = 21.5
    R = ((.05, .04), (2.0, 1.25), (4.0, 1.45), (H - .5, 1.55))
    for sy in (-1, 1):
        for a, b, t0, t1, s in ((-1, -.15, .05, .50, gr), (-.15, .15, .51, .51, co), (.15, 1, .50, .05, gr)):
            P.grid([[V3((w * u, sy * t * min(1, w / 1.4), z)) for u, t in (((a, t0), (b, t1)) if sy < 0 else ((b, t1), (a, t0)))] for z, w in R], [[(k * .3, j * .25) for k in (0, 1)] for j in range(4)], s)
    P.tube([V3((x, 0, H + .5 * (abs(x) / 3.6) ** 2)) for x in (-3.7, -2.4, 0, 2.4, 3.7)], [.55, .95, 1.25, .95, .55], st, 14); [P.blob((x, 0, H + .55), .8, vi, n=14, m=9) for x in (-3.9, 3.9)]
    P.tube([V3((0, 0, H + .8)), V3((0, 0, H + 6.2))], .8, br, 14)
    for k in range(3): P.tube([V3((.84 * math.cos(a), .84 * math.sin(a), H + 2.0 + k * 1.5)) for a in np.linspace(0, tau, 17)[:-1]], .2, vi, 6, closed=True)
    P.blob((0, 0, H + 6.9), 1.15, st, n=18, m=12); return P
def lantern():   # a ball of glass, a red flame in it, golden shoulders like a roof, a ring to hold it, golden foot
    P = Piece("Lantern", 26); au = plain(P, "lantern_gold", (222, 176, 18), .3, .5, 0, 421); br = plain(P, "lantern_brass", (150, 92, 14), .4, .5, 0, 422)
    def gl_():
        m = G.material("lantern_glass", np.full((8, 8, 3), (214., 226, 230)), .06); q = m.node_tree.nodes.get("Principled BSDF"); q.inputs["Alpha"].default_value = .26; m.surface_render_method = "BLENDED" if hasattr(m, "surface_render_method") else None; return m
    gl = own(P, "lantern_glass", gl_); fl = own(P, "lantern_flame", lambda: glow("lantern_flame", (255, 52, 10), 2.6)); he = own(P, "lantern_heart", lambda: glow("lantern_heart", (255, 206, 40), 3.4))
    P.rings([((0, 0, z), r, None) for r, z in ((.05, 0), (4.6, 0), (4.9, .6), (4.4, 1.5), (3.6, 2.2), (.05, 2.3))], br, 28); P.tube([V3((4.75 * math.cos(a), 4.75 * math.sin(a), .75)) for a in np.linspace(0, tau, 33)[:-1]], .38, au, 8, closed=True)
    P.rings([((0, 0, z), r, None) for r, z in ((3.3, 2.2), (4.9, 4.0), (5.5, 6.4), (5.0, 8.8), (3.6, 10.4))], gl, 28)
    P.rings([((0, 0, z), r, None) for r, z in ((.05, 2.4), (1.6, 3.4), (2.2, 5.0), (1.7, 6.8), (.7, 8.6), (.05, 9.6))], fl, 16); P.rings([((0, -.9, z), r, None) for r, z in ((.05, 3.2), (.95, 4.0), (1.35, 5.0), (.9, 6.2), (.05, 7.4))], he, 14)
    P.rings([((0, 0, z), r, None) for r, z in ((3.4, 10.2), (6.6, 10.0), (6.8, 10.5), (4.6, 11.6), (2.6, 13.0), (1.6, 14.2), (.05, 14.5))], au, 32); P.tube([V3((2.0 * math.cos(a), 0, 16.3 + 2.0 * math.sin(a))) for a in np.linspace(0, tau, 25)[:-1]], .5, au, 9, closed=True); return P
def logs():      # after the item picture (second form, user 2026-12-27: the first 'sieht komisch aus': its bark was seen from inside): one stout piece of the tree standing askew, red brown furrowed bark, both cuts ochre with rings, the stub of a bough at its right
    P = Piece("Logs", 47); ba = own(P, "logs_bark", lambda: G.wood("logs_bark", (138, 64, 30), 2, 47, 512, .95, 1.8)); en = [plain(P, "logs_ring%d" % k, c, .8, 0, .06, 480 + k) for k, c in enumerate(((214, 142, 46), (176, 104, 30)))]; g = np.random.default_rng(47); n = 40; m = 22
    ph = g.uniform(0, tau, 5); M = Matrix.Translation((0, 0, 0)) @ Matrix.Rotation(math.radians(13), 4, "Y"); lum = lambda t, v: 5.3 + .75 * (1 - v) ** 4 + .34 * math.sin(3 * t + ph[0] + 1.2 * v) + .30 * abs(math.sin(5.5 * t + ph[1] + .8 * math.sin(4 * v + ph[2]))) + .16 * math.sin(17 * t + 5 * v + ph[3])
    H = lambda t, v: 21.0 * v + (1.3 * math.cos(t - .6) * v if v > .5 else 0); pt = lambda t, v, k=1.0: M @ V3((lum(t, v) * k * math.cos(t), lum(t, v) * k * math.sin(t), max(H(t, v), 0) + 1.5))
    T = [tau * q / n for q in range(n)] + [0.0]; rows = [[pt(t, v / m) for t in T] for v in range(m + 1)]; uv = [[(q / 20, v / m * .9) for q in range(n + 1)] for v in range(m + 1)]
    def out(rows, uv, s, o):      # looks away from the point o
        a, b, c = V3(rows[0][0]), V3(rows[0][1]), V3(rows[1][0]); P.grid(rows, uv, s, (b - a).cross(c - a).dot(a - V3(o)) < 0)
    k0 = len(P.f); out(rows, uv, ba, M @ V3((0, 0, 8)))
    for v, z in ((0, 40), (1, -40)):
        K = [1.0, .93, .84, .74, .63, .51, .38, .25, .12, .002]
        for q in range(len(K) - 1): out([[pt(t, v, K[q]) for t in T], [pt(t, v, K[q + 1]) for t in T]], [[(.5, .5)] * (n + 1)] * 2, en[0 if q and q % 2 else 1], M @ V3((0, 0, z)))
    a, b = M @ V3((4.0, -1.4, 11.5)), M @ V3((10.6, -2.4, 15.6)); P.tube([a, a.lerp(b, .5) + V3((0, 0, -.4)), b], [2.5, 1.9, 1.75], ba, 16); d = (b - a).normalized(); e = d.orthogonal().normalized(); f = d.cross(e)
    for q, r in enumerate((1.78, 1.25, .7)): P.face([b + d * (.05 + .04 * q) + (e * math.cos(x) + f * math.sin(x)) * r for x in np.linspace(0, tau, 17)[:-1]], [(.5, .5)] * 16, en[(q + 1) % 2])
    return P
def stuff(P): return plain(P, "gola_bone", (204, 134, 14), .28, .25, .03, 440), plain(P, "gola_steel", (92, 130, 132), .3, .55, 0, 441), plain(P, "gola_violet", (48, 18, 96), .35, 0, 0, 442), plain(P, "gola_cord", (150, 96, 16), .8, 0, 0, 443)
def cord(P, a, b, out, s): a, b = V3(a), V3(b); P.tube([a.lerp(b, u) + V3(out) * math.sin(math.pi * u) for u in np.linspace(0, 1, 19)], .34, s, 8)
def cap(P, z, r, st, vi): P.rings([((0, 0, a), b, None) for b, a in ((.05, z), (r, z), (r + .55, z + .6), (r + .5, z + 1.6), (r - .1, z + 2.1))], st, 24); P.rings([((0, 0, a), b, None) for b, a in ((r - .1, z + 2.0), (r + .2, z + 2.6), (r - .4, z + 4.2), (.05, z + 4.9))], vi, 24); P.tube([V3((0, 1.0 * math.cos(q), z + 5.6 + 1.0 * math.sin(q))) for q in np.linspace(0, tau, 17)[:-1]], .34, st, 8, closed=True)
def nail():      # a stout talon, bent, on a cord
    P = Piece("Gola_Nail", 55); bo, st, vi, co = stuff(P); U = np.linspace(0, 1, 16); P.tube([V3((-4.4 * u ** 2.2, 0, 15.5 - 14.9 * u)) for u in U], [3.9 * (1 - u ** 1.5) ** .75 + .08 for u in U], bo, 20); cap(P, 15.0, 3.2, st, vi); cord(P, (0, 0, 21.4), (2.6, 0, 14.0), (7.5, 0, -3), co); return P
def horn():      # slender and nearly straight
    P = Piece("Gola_Horn", 56); bo, st, vi, co = stuff(P); U = np.linspace(0, 1, 16); P.tube([V3((-1.8 * u * u, 0, 17.0 - 16.5 * u)) for u in U], [2.6 * (1 - u) ** .62 + .08 for u in U], bo, 20); cap(P, 16.4, 2.2, st, vi); cord(P, (0, 0, 22.6), (-2.0, 0, 13.6), (-7.5, 0, -1), co); cord(P, (1.9, 0, 15.0), (.6, 0, 6.0), (5.0, 0, -2), co); return P
def fang():      # a tooth with two points
    P = Piece("Gola_Fang", 57); bo, st, vi, co = stuff(P); U = np.linspace(0, 1, 14)
    P.blob((0, 0, 11.4), 1.0, bo, (4.6, 3.3, 3.4), 24, 14); [P.tube([V3((s * (2.3 + 1.5 * math.sin(u * 2.2)), 0, 11.6 - (11.2 if s > 0 else 9.0) * u)) for u in U], [2.4 * (1 - u ** 1.6) ** .8 + .06 for u in U], bo, 18) for s in (-1, 1)]
    P.rings([((0, 0, z), r, None) for r, z in ((3.7, 13.0), (4.9, 13.2), (5.0, 14.2), (4.5, 15.0))], vi, 26); P.rings([((0, 0, z), r, None) for r, z in ((4.6, 14.9), (4.2, 15.8), (2.6, 17.0), (.05, 17.3))], st, 26); cord(P, (-1.5, 0, 16.6), (4.4, 0, 14.4), (4.6, 0, 7.5), co); return P
def venus():     # a heavy ring of steel, a great ball of amber sunk into it
    P = Piece("Venus_Stone", 16); st = plain(P, "venus_steel", (126, 156, 160), .25, .7, .05, 451); dk = plain(P, "venus_dark", (44, 62, 66), .4, .5, 0, 452); am = plain(P, "venus_amber", (196, 104, 8), .08, 0, 0, 453)
    P.tube([V3((5.2 * math.cos(a), 0, 5.9 + 5.2 * math.sin(a))) for a in np.linspace(0, tau, 41)[:-1]], 1.35, st, 14, closed=True); P.lathe((0, 0, 10.0), [(.02, 0), (3.0, .1), (3.9, 1.0), (3.9, 1.9), (3.3, 2.2), (.02, 2.2)], dk, 26); P.blob((0, 0, 13.0), 3.7, am, (1, 1, .86), 26, 16)
    for q in (-1, 1): P.blob((q * 4.3, 0, 10.0), 1.15, st, n=14, m=9)
    return P
L = dict(Gaia_Sword=gaia, Lantern=lantern, Logs=logs, Gola_Nail=nail, Gola_Horn=horn, Gola_Fang=fang, Venus_Stone=venus)
# the boots: worn_boots.py since 2026-12-27 (iron(), snow() = the first form)
for n, f in L.items():
    if ONLY and n not in ONLY.split(","): continue
    try: P = f(); o = P.build(38); G.export(o, P.name); objs.append(o)
    except Exception as e: import traceback; traceback.print_exc(); print("Error in", n)
G.group_sheet(objs, "labyrinth" if not ONLY else "probe", float(os.environ.get("WIDE", "150")), (1800, 1000), ((0, 26),), samples=16, gap=8, rows=1 if ONLY else 2)
