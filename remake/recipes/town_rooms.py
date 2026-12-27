"""WALLS, FLOORS, STAIRS AND COUNTERS OF THE HOUSES OF RYUMA AND MERCATOR (2026-12-23).   python3 remake/tools/build_asset.py town_rooms   (only one: ROOM=616)
One GLB per wall (godot/room.gd fades the ones before the camera) and one for the floor with everything that is part of the building: town_rooms/Room<N>_Floor / _WallN / W / S / E.
What is where: lib/town_rooms_data.py.  Read on the ROM pictures: bricks 16 x 8 in half bond, plank at the foot (8), beam with blocks on top (80 high in all); shops round stones, moulding at the foot, dark beam with nails;
Madame Yard's pink plaster with arches; church plaster with a plinth; lighthouse rough bricks with a red beam per storey.  South and east walls are ours (the original shows only two)."""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import gameprop as G, homeprops as HP
from gameprop import Paint, material
from homeprops import Piece, tau
from joinery import own, plain, olive, brass, iron, steel, leg_wood, table_gold
from stonemaps import field_stones
from townkit import _outline
from groundkit import tilenoise
from town_rooms_data import R as ROOMS
from mathutils import Vector as V3, Matrix
G.start(); G.SMALL = True; ONE = int(os.environ.get("ROOM", "0")); H = 80.0; DOOR = 40.0
BRICK = {"brick": (126, 124, 66), "green": (100, 126, 94), "moss": (92, 124, 58), "violet": (124, 92, 136), "tower": (110, 112, 78), "keep": (104, 106, 74)}

def tones(P, style):
    """five shades of one brick, chalky upper edge as drawn"""
    def one(k):
        c = np.array(BRICK[style], float) * (.80 + .085 * k); p = Paint(16, 16, c, 12, .05, 300 + k); t = tilenoise(p.x, p.y, 16); p.c *= (1 + .10 * t(4, 1 + k) + .07 * t(1.6, 9 + k) + .05 * t(.6, 19 + k))[..., None]; return material("brick_%s_%d" % (style, k), p.c, .93, normal=(t(1.6, 9 + k) + .5 * t(.6, 19 + k)) * .8)
    return [own(P, "brick_%s_%d" % (style, k), lambda k=k: one(k)) for k in range(5)]
def mortar(P, style): return plain(P, "mortar_" + style, tuple(v * .36 for v in BRICK[style]), .97, 0, .08, 77)
def beam(P): return own(P, "wall_beam", lambda: G.wood("wall_beam", (146, 78, 30), 3, 61, 512, .75, .9))
def beam_dark(P): return own(P, "wall_beam_dark", lambda: G.wood("wall_beam_dark", (92, 54, 26), 3, 63, 512, .7, .8))
def pebbles(P, style): return own(P, "wall_" + style, lambda: field_stones("wall_" + style, {"teal": (92, 124, 124), "grey": (132, 132, 136)}[style], {"teal": (28, 46, 46), "grey": (44, 44, 48)}[style], 5.2, 5, 512, .24, .92))
def plaster(P, name, c, seed):
    def make():
        p = Paint(32, 32, c, 14, .03, seed); t = tilenoise(p.x, p.y, 32); p.c *= (1 + .05 * t(8, 1) + .04 * t(2.5, 2) + .04 * t(.7, 3))[..., None]; q = np.clip(t(1.1, 5) - .62, 0, 1)[..., None] * 1.1; p.c *= 1 - q * .5; return material(name, p.c, .95, normal=(t(2.5, 2) + t(.7, 3) * .6) * .7)
    return own(P, name, make)

class Side:
    """one wall: local x along it (seen from the room to the right), y into the wall, z up; T(t) = game place along the wall -> local x"""
    def __init__(s, side, box):
        x0, y0, x1, y1 = box; s.side = side; s.L = x1 - x0 if side in "NS" else y1 - y0; a = {"N": 0, "W": math.pi / 2, "S": math.pi, "E": -math.pi / 2}[side]
        o = {"N": (x0, -y0), "W": (x0, -y1), "S": (x1, -y1), "E": (x1, -y0)}[side]; s.M = Matrix.Translation((o[0], o[1], 0)) @ Matrix.Rotation(a, 4, "Z"); s.T = {"N": lambda t: t - x0, "W": lambda t: y1 - t, "S": lambda t: x1 - t, "E": lambda t: t - y0}[side]

def cut(a, b, gaps):
    out = [(a, b)]
    for p, q in gaps: out = [n for u, v in out for n in (((u, p), (q, v)) if u < p and q < v else ((u, min(v, p)),) if u < p < v else ((max(u, q), v),) if u < q < v else () if p <= u and v <= q else ((u, v),))]
    return [(u, v) for u, v in out if v - u > .4]

def wall(n, d, side, box, tall, holes, seed):
    """holes = [(t0, t1, z0, z1)] in game places along the wall"""
    P = Piece("Room%d_Wall%s" % (n, side), seed); wall_on(P, d["style"], Side(side, box), tall, holes, marks=hung(n, (side,))(side)); return P.build(46)

def hung(n, runs):
    """places along a wall where a window or a picture hangs (rooms/room<n>.json, tools/furnish.py); runs = names of the wall there"""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "godot", "rooms", "room%d.json" % n)
    if not os.path.exists(f): return lambda side: []
    L = [q for q in json.load(open(f)).get("pieces", []) if q.get("wall") in runs and q["file"].split("/")[0] in ("wall_openings", "wall_things")]
    return lambda side: [q["x"] if side in "NS" else q["y"] for q in L]
def fields(L, marks, usual=52.0):
    """where the flat pillars of a panelled wall stand: a window hangs in the middle of a field, never on a pillar (user 2026-12-24: 'die Fenster sitzen komisch, weil direkt auf der Wandtrennung')"""
    if not marks: k = max(1, round(L / usual)); return [i * L / k for i in range(k + 1)]
    G = []
    for t in sorted(marks):
        if G and t - G[-1][1] < 26: G[-1][1] = t                             # two close together share a field
        else: G.append([t, t])
    X = []
    for i, (a, b) in enumerate(G):
        l = (a - G[i - 1][1]) / 2 if i else a; r = (G[i + 1][0] - b) / 2 if i + 1 < len(G) else L - b; h = min(l, r, 27.0) if min(l, r) > 14 else min(max(l, r), 27.0); X += [a - h, b + h]
    X = [0.0] + sorted(x for x in X if 9 < x < L - 9) + [L]; Y = [X[0]]
    for x in X[1:]:
        if x - Y[-1] < 9 and x != L: Y[-1] = (x + Y[-1]) / 2 if len(Y) > 1 else Y[-1]
        else: Y.append(x)
    out = []
    for a, b in zip(Y, Y[1:]): k = 1 if any(a < t < b for t in marks) else max(1, round((b - a) / usual)); out += [a + (b - a) * i / k for i in range(k)]
    return out + [L]
def wall_on(P, st, s, tall, holes, z=0.0, ends=(5.0, 5.0), wood=True, marks=()):
    """the same wall set into a piece that is there already (recipes/castle_rooms.py): z = its foot, holes in game places along it and heights above the foot, ends = how far it runs on into the corners"""
    g = P.rng; M = Matrix.Translation((0, 0, z)) @ s.M; L = s.L; hs = [tuple(sorted((s.T(a), s.T(b)))) + (z0, z1) for a, b, z0, z1 in holes]; e0, e1 = ends      # the ends run on into the corner
    free = lambda z0, z1: [(a, b) for a, b, u, v in hs if u < z1 - .5 and v > z0 + .5]
    if st in BRICK:
        tower = st in ("tower", "keep"); T = tones(P, st); core = mortar(P, st); z = 8.0 if not tower else 0.0; bh = 8.0; bw = 16.0 if st != "tower" else 14.0; row = 0
        while z < tall - (7.5 if st != "keep" else .5):
            sh = bw / 2 if row % 2 else 0; xs = [-e0] + [x for x in np.arange(sh - bw, L + bw, bw) if -e0 + 2 < x < L + e1 - 2] + [L + e1]
            for a, b in zip(xs, xs[1:]):
                for p, q in cut(a, b, free(z, z + bh)):
                    o = g.uniform(-.35, .35); P.box(p + .28, q - .28, o, 3.2, z + .28, z + bh - .28, .7, T[int(g.choice(5, p=(.12, .22, .32, .22, .12)))], "x", 16, off=(g.random(), g.random()), M=M)
            z += bh; row += 1
        w = beam(P)
        if st == "tower":
            for zb in range(64, int(tall) - 8, 80): [P.box(p, q, -2.2, 1, zb, zb + 5.5, .6, w, "x", 32, M=M) for p, q in cut(-e0, L + e1, free(zb, zb + 5))]
        elif st == "keep": P.box(-e0, L + e1, -1.6, 4, tall, tall + 3.4, .8, plain(P, "keep_coping", (96, 98, 66), .9, 0, .1, 78), "x", 32, M=M)
        else: [P.box(p, q, -.9, 3, .0, 7.8, .5, beam_dark(P), "x", 32, off=(g.random(), 0), M=M) for p, q in cut(-e0, L + e1, free(0, 7))]
        if st != "keep": P.box(-e0, L + e1, -1.2, 4, tall - 7.6, tall - 2.6, .6, w, "x", 32, off=(g.random(), 0), M=M)
        for i in range(0 if st == "keep" else int((L + e0 + e1) / 6.4)): x = -e0 + 1 + 6.4 * i; h = 2.6 * (1 if i % 2 else .55); P.box(x + g.uniform(-.2, .2), x + 4.6 + g.uniform(-.2, .2), -1.5, 3.6, tall - 3.2, tall - 2.6 + h, .5, w, "x", 16, off=(g.random(), g.random()), M=M)
    elif st in ("teal", "grey"):
        w = pebbles(P, st); core = w; dk = beam_dark(P); m = plain(P, "mould_" + st, {"teal": (110, 146, 144), "grey": (120, 120, 126)}[st], .7, 0, .08, 71)
        for p, q in cut(-e0, L + e1, free(0, tall)): P.box(p, q, 0, 3, 0, tall - 5, .1, w, "z", 32, M=M)
        for a, b, u, v in hs: P.box(a, b, 0, 3, v, tall - 5, .1, w, "z", 32, M=M)
        for p, q in cut(-e0, L + e1, free(0, 5)): P.box(p, q, -1.6, 1, 0, 2.6, .5, m, "x", 32, M=M); P.box(p, q, -.8, 1, 2.6, 5.4, .8, m, "x", 32, M=M)
        P.box(-e0, L + e1, -1.8, 4, tall - 6, tall, .6, dk, "x", 32, M=M)
        for i in range(int(L / 16) + 1): P.blob(M @ V3((min(L, 16 * i) + .01, -1.9, tall - 3)), .7, steel(P), (1, 1, 1), 8, 6)
    elif st in ("castle", "palace"):                                               # Madame Yard's in pink, the castle of Mercator in olive: the same walls in the original
        w, w2, m, br = (plaster(P, "plaster_pink", (188, 146, 140), 81), plaster(P, "plaster_pink_low", (164, 122, 118), 82), plain(P, "mould_pink", (206, 170, 160), .7, 0, .05, 83), plain(P, "mould_brown", (112, 72, 48), .7, 0, .08, 84)) if st == "castle" else (plaster(P, "plaster_khaki", (142, 140, 98), 81), plaster(P, "plaster_khaki_low", (122, 120, 80), 82), plain(P, "mould_khaki", (166, 164, 122), .7, 0, .05, 83), plain(P, "mould_dark", (78, 74, 40), .7, 0, .08, 84)); core = w2
        for p, q in cut(-e0, L + e1, free(0, tall)): P.box(p, q, 1.6, 4, 0, tall - 4, .1, w2, "z", 32, M=M)
        for a, b, u, v in hs: P.box(a, b, 1.6, 4, v, tall - 4, .1, w2, "z", 32, M=M)
        XS = fields(L, [s.T(t) for t in marks])                                    # fields with a cut off arch between flat pillars
        for a, b in zip(XS, XS[1:]):
            a, b = a + 5, b - 5; c1 = min(4.0, (b - a) * .18); c2 = min(11.0, (b - a) * .42)
            if b - a < 8 or any(p < b and q > a for p, q, u, v in hs): continue
            pts = [(a, 17), (b, 17), (b, 52), (b - c1, 60), (b - c2, 64), (a + c2, 64), (a + c1, 60), (a, 52)]; F = [M @ V3((x, .5, z)) for x, z in pts]; P.face(F, [(x / 32, z / 32) for x, z in pts], w)
            for (xa, za), (xb, zb) in zip(pts, pts[1:] + pts[:1]): P.face([M @ V3((xa, 1.7, za)), M @ V3((xb, 1.7, zb)), M @ V3((xb, .5, zb)), M @ V3((xa, .5, za))], [(0, 0), (.3, 0), (.3, .04), (0, .04)], w); P.tube([M @ V3((xa, .9, za)), M @ V3((xb, .9, zb))], .5, br, 6)
        for x in XS:
            for p, q in cut(x - 3.4, x + 3.4, free(6, tall)): P.box(p, q, -.2, 3, 12, tall - 9, .5, m, "z", 32, M=M)
        for z0, z1, o, sl in ((0, 6, -.9, w2), (6, 8, -1.7, br), (8, 11.4, -1.2, m), (11.4, 13, -1.8, br)): [P.box(p, q, o, 3, z0, z1, .4, sl, "x", 32, M=M) for p, q in cut(-e0, L + e1, free(z0, z1))]
        for z0, z1, o, sl in ((tall - 10, tall - 8, -1.2, br), (tall - 8, tall - 3.4, -2.0, m), (tall - 3.4, tall, -3.0, br)): P.box(-e0, L + e1, o, 4, z0, z1, .5, sl, "x", 32, M=M)
        for i in range(int(L / 5)): P.box(5 * i + .6, 5 * i + 3.4, -2.8, 0, tall - 6.6, tall - 4.2, .3, br, "x", 16, M=M)
    else:                                                                          # church
        w = plaster(P, "plaster_olive", (146, 144, 108) if s.side in "NS" else (190, 188, 150), 85 + (s.side in "NS")) if False else plaster(P, "plaster_olive_%d" % (s.side in "NS"), (146, 144, 108) if s.side in "NS" else (186, 184, 148), 85); m = plain(P, "mould_olive", (126, 126, 92), .8, 0, .08, 87); core = w
        for p, q in cut(-e0, L + e1, free(0, tall)): P.box(p, q, 0, 4, 0, tall, .3, w, "z", 32, M=M)
        for a, b, u, v in hs: P.box(a, b, 0, 4, v, tall, .3, w, "z", 32, M=M)
        for z0, z1, o in ((0, 7, -1.6), (7, 10, -.8)): [P.box(p, q, o, 1, z0, z1, .6, m, "x", 32, M=M) for p, q in cut(-e0, L + e1, free(z0, z1))]
        P.box(-e0, L + e1, -1.0, 4.6, tall - 4, tall, .8, m, "x", 32, M=M)
    if st in BRICK: [P.box(p, q, 2.4, 5.4, .2, tall - 3, .1, core, "z", 32, M=M) for p, q in cut(-e0, L + e1, free(0, tall))]; [P.box(a, b, 2.4, 5.4, v, tall - 3, .1, core, "z", 32, M=M) for a, b, u, v in hs]
    for a, b, u, v in hs:                                                          # frame of the door
        w = beam(P) if st not in ("castle", "church", "palace") else plain(P, "mould_brown", (112, 72, 48), .7, 0, .08, 84) if st != "palace" else plain(P, "mould_khaki", (166, 164, 122), .7, 0, .05, 83)
        for x in (a - 2.6, b - .6): P.board(x, x + 3.2, -1.8, 7, u + .05, v, "orange", "z", .5, M=M) if st in BRICK else P.box(x, x + 3.2, -1.8, 7, u + .05, v, .5, w, "z", 32, M=M)
        P.board(a - 4.4, b + 4.4, -2.2, 7, v - .4, v + 3.8, "orange", "x", .6, M=M) if st in BRICK else P.box(a - 3.6, b + 3.6, -2.2, 7, v - .4, v + 3.4, .6, w, "x", 32, M=M)

def ground(P, kind):
    def dots(name, c, c2, seed):
        p = Paint(64, 64, c, 8, .0, seed); t = tilenoise(p.x, p.y, 64); p.c *= (1 + .10 * t(12, 1) + .09 * t(3, 2) + .08 * t(.9, 3))[..., None]; q = (np.clip(t(1.0, 7) - .45, 0, 1) * 1.7)[..., None]; p.c = p.c * (1 - q) + np.array(c2, float) * q; return material(name, p.c, .95, normal=(t(3, 2) + t(.9, 3) * .7) * .8)
    if kind == "khaki": return own(P, "floor_khaki", lambda: dots("floor_khaki", (74, 72, 38), (134, 130, 84), 93))
    if kind == "teal": return own(P, "floor_teal", lambda: dots("floor_teal", (30, 58, 58), (58, 92, 90), 91))
    if kind == "marble": return own(P, "floor_marble", lambda: dots("floor_marble", (150, 116, 112), (206, 176, 168), 92))
    if kind == "cobble": return own(P, "floor_cobble", lambda: field_stones("floor_cobble", (112, 112, 116), (40, 40, 44), 7.5, 8, 512, .2, .9))
    if kind == "slate": return own(P, "floor_slate", lambda: field_stones("floor_slate", (78, 78, 82), (30, 30, 34), 6.0, 9, 512, .2, .8))
    return own(P, "floor_dark", lambda: dots("floor_dark", (58, 57, 60), (96, 95, 98), 90))

RUG = {"green": ((30, 122, 46), (56, 78, 26), (176, 160, 76), 2.0), "red": ((196, 44, 18), (120, 40, 12), (150, 146, 60), 5.0), "bar": ((132, 40, 26), (96, 26, 16), (112, 140, 104), 4.0), "brown": ((170, 104, 26), (104, 58, 16), (100, 142, 60), 4.5), "royal": ((214, 40, 40), (176, 26, 28), (226, 196, 84), 4.0)}
def rug(P, kind, x0, y0, x1, y1, z=.0):
    a, b, l, w = RUG[kind]; W, D = x1 - x0, y1 - y0; name = "rug_%s_%d_%d" % (kind, W, D); s = own(P, name, lambda: material(name, HP.weave_paint(W, D, a, b, l, 6, 6, 2.0, w, .5, None).c, .96)); e = plain(P, "rug_edge_" + kind, tuple(v * .6 for v in l), .95, 0, .08, 95)
    nx, ny = max(2, round(W / 10)), max(2, round(D / 10)); f = lambda x, y: z + .55 + .10 * math.sin(x * .21 + 1) * math.sin(y * .17)
    P.grid([[V3((x0 + W * i / nx, -y1 + D * j / ny, f(x0 + W * i / nx, y1 - D * j / ny))) for i in range(nx + 1)] for j in range(ny + 1)], [[(i / nx, j / ny) for i in range(nx + 1)] for j in range(ny + 1)], s)
    P.box(x0 + .1, x1 - .1, -y1 + .1, -y0 - .1, z - .4, z + .42, .2, e)

def planks(P, x0, y0, x1, y1, top, along="x", wood="orange", th=1.8, w=8.0):
    """boards over the box (units), upper side at top"""
    n = max(1, round(((y1 - y0) if along == "x" else (x1 - x0)) / w))
    for k in range(n):
        if along == "x": a, b = y0 + (y1 - y0) * k / n, y0 + (y1 - y0) * (k + 1) / n; P.board(x0 + .1, x1 - .1, -b + .12, -a - .12, top - th, top + P.rng.uniform(-.10, .04), wood, "x", .35)
        else: a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n; P.board(a + .12, b - .12, -y1 + .1, -y0 - .1, top - th, top + P.rng.uniform(-.10, .04), wood, "y", .35)

def step(P, x0, y0, x1, y1, z, low=0.0, wood="orange", side="dark"):
    """one wooden step: boards on top, upright planks round it"""
    planks(P, x0 - .5, y0 - .5, x1 + .5, y1 + .5, z, "y" if x1 - x0 < y1 - y0 else "x", wood, 2.0, 8)
    if z - low < 3: return
    for a, b, ax, at in ((x0, x1, "x", y0), (x0, x1, "x", y1), (y0, y1, "y", x0), (y0, y1, "y", x1)):
        n = max(1, round((b - a) / 5.4))
        for k in range(n):
            p, q = a + (b - a) * k / n + .08, a + (b - a) * (k + 1) / n - .08; s = .9 if at in (y0, x0) else -.9; u, v = sorted((at + s * .2, at + s * 1.5))
            P.board(p, q, -v, -u, low, z - 1.9, side, "z", .25) if ax == "x" else P.board(u, v, -q, -p, low, z - 1.9, side, "z", .25)

def top(P, rects, h, look):
    """a counter over cells: L shapes in one piece.  solid / shop = planks round it, legs = table, gold = Madame Yard's"""
    U = [(16 * a, -16 * d - 16, 16 * c + 16, -16 * b) for a, b, c, d in rects]; O = _outline(U); rim, body, plate = {"solid": ("orange", "dark", "dark"), "legs": ("orange", "dark", "dark"), "shop": ("dark", "tan", "orange"), "gold": (None, None, None)}[look]
    for x0, y0, x1, y1 in U: P.box(x0 + 1.2, x1 - 1.2, y0 + 1.2, y1 - 1.2, h - 2.2, h - .5, .1, P.m(plate) if plate else own(P, "gold_top", lambda: material("gold_top", HP.weave_paint(32, 32, (112, 22, 14), (84, 14, 10), (112, 22, 14), 8, 6, 1.0, .1, .1).c, .9)), "x", 32)
    for loop in O:
        n = len(loop)
        for i in range(n):
            a, b, z = V3((*loop[i], 0)), V3((*loop[(i + 1) % n], 0)), 0; d = (b - a).normalized(); nn = V3((-d.y, d.x, 0)); L = (b - a).length; M = Matrix((( d.x, nn.x, 0, a.x), (d.y, nn.y, 0, a.y), (0, 0, 1, 0), (0, 0, 0, 1)))      # y runs inwards
            if look == "gold": P.box(0, L, .1, 3.0, h - 2.6, h, .7, brass(P), "x", 32, M=M); P.box(.6, L - .6, .8, 2.4, h - 6, h - 2.4, .4, olive(P), "x", 32, M=M)
            else: P.board(-.1 if look != "legs" else 0, L + .1, .05, 1.9, h - 2.2, h, rim, "x", .5, M=M)
            if look in ("solid", "shop"):
                k = max(1, round(L / 5.2)); [P.board(L * j / k + .1, L * (j + 1) / k - .1, 1.0, 2.2, .05, h - 2.0, body, "z", .3, M=M) for j in range(k)]; P.board(.5, L - .5, .5, 1.4, .05, 1.8, "dark", "x", .3, M=M)
            else:
                q = M @ V3((2.4, 2.4, 0)); prev = V3((*loop[i - 1], 0)); conv = (a - prev).cross(b - a).z > 0
                if conv: P.lathe((q.x, q.y, 0), [(.02, 0), (1.4, 0), (1.7, .5), (1.3, 1.3), (1.6, 4.5), (1.9, h - 4.2), (1.5, h - 3.4), (1.9, h - 2.2)], leg_wood(P) if look == "legs" else brass(P), 12)
                P.board(3, L - 3, 1.6, 2.6, h - 4.6, h - 2.0, "dark", "x", .2, M=M)
    if look == "shop" and False: pass

def floor(n, d, box, cells):
    P = Piece("Room%d_Floor" % n, n); g = P.rng; x0, y0, x1, y1 = box; st = d["style"]; kind = d.get("floor") or {"teal": "teal", "castle": "marble", "church": "cobble", "tower": "slate"}.get(st, "dark"); hole = d.get("hole"); hb = (16 * hole[0], 16 * hole[1], 16 * hole[2] + 16, 16 * hole[3] + 16) if hole else None
    rects = [(x0 - 3, y0 - 3, x1 + 3, y1 + 3)]
    for o in [d["out"]] if "out" in d else []: a, b = 16 * o[1] - .5, 16 * o[2] + 16.5; rects.append({"E": (x1 + 3, a, x1 + 36, b), "W": (x0 - 36, a, x0 - 3, b), "S": (a, y1 + 3, b, y1 + 36), "N": (a, y0 - 36, b, y0 - 3)}[o[0]])
    for w in d.get("ways", []):
        if "door" in w: o = w["door"]; a, b = 16 * o[1] - .5, 16 * o[2] + 16.5; z = o[3] if len(o) > 3 else 0; r = {"E": (x1 + 3, a, x1 + 26, b), "W": (x0 - 26, a, x0 - 3, b), "S": (a, y1 + 3, b, y1 + 26), "N": (a, y0 - 26, b, y0 - 3)}[o[0]]; rects += [r] if not z else []; (step(P, *r, z) if z else None)
    def pieces(r):                                       # without the hole
        if not hb or r[2] <= hb[0] or r[0] >= hb[2] or r[3] <= hb[1] or r[1] >= hb[3]: return [r]
        return [q for q in ((r[0], r[1], r[2], hb[1]), (r[0], hb[3], r[2], r[3]), (r[0], max(r[1], hb[1]), hb[0], min(r[3], hb[3])), (hb[2], max(r[1], hb[1]), r[2], min(r[3], hb[3]))) if q[2] - q[0] > .5 and q[3] - q[1] > .5]
    base = P.m("dark")
    for r in [q for r in rects for q in pieces(r)]:
        if kind == "planks": planks(P, *r, 0, "y" if n in (704,) else "x", "orange", 1.8, 8)
        else:
            s = ground(P, kind); sc = 32.0 if kind in ("cobble", "slate") else 64.0; nx, ny = max(1, round((r[2] - r[0]) / 16)), max(1, round((r[3] - r[1]) / 16)); X = [r[0] + (r[2] - r[0]) * i / nx for i in range(nx + 1)]; Y = [-r[3] + (r[3] - r[1]) * j / ny for j in range(ny + 1)]; P.grid([[V3((x, y, -.05)) for x in X] for y in Y], [[(x / sc, y / sc) for x in X] for y in Y], s)
        P.box(r[0], r[2], -r[3], -r[1], -8, -1.9 if kind == "planks" else -.3, .1, base)
    for q in d.get("rugs", []): rug(P, *q)
    for a, b, c, e, h in d.get("steps", []): step(P, 16 * a, 16 * b, 16 * c + 16, 16 * e + 16, 16.0 * h)
    for a, b, c, e, h in d.get("hole_steps", []): step(P, 16 * a, 16 * b, 16 * c + 16, 16 * e + 16, 16.0 * h, -46)
    if hb and d.get("wells"):                            # lighthouse: open down to the next floor (room.gd _build_below), the edge a frame of boards with two iron bands as drawn (rooms 625, 626; user 2026-12-25: 'sieht nicht nach Loch aus')
        X0, Y0, X1, Y1 = hb; ib = iron(P)
        for a, b, ax, at, sg in ((X0, X1, "x", Y0, 1), (X0, X1, "x", Y1, -1), (Y0, Y1, "y", X0, 1), (Y0, Y1, "y", X1, -1)):      # sg = towards the hole
            k = round((b - a) / 5.4); u, v = sorted((at - sg * 1.6, at + sg * .5)); lo, hi = sorted((at, at + sg * 1.5))
            for j in range(k): p, q = a + (b - a) * j / k + .1, a + (b - a) * (j + 1) / k - .1; P.board(p, q, -v, -u, -25, -2.0, "dark", "z", .3) if ax == "x" else P.board(u, v, -q, -p, -25, -2.0, "dark", "z", .3)
            for z in (-13.5, -25.5): P.box(a, b, -hi, -lo, z, z + 3.2, .5, ib, "x", 32) if ax == "x" else P.box(lo, hi, -b, -a, z, z + 3.2, .5, ib, "y", 32)
    elif hb:                                             # walls of the shaft
        dk = P.m("shade"); X0, Y0, X1, Y1 = hb; [P.face([V3(q) for q in F], [(0, 0), (1, 0), (1, 1), (0, 1)], dk) for F in (((X0, -Y1, -46), (X1, -Y1, -46), (X1, -Y0, -46), (X0, -Y0, -46)),)]
        for a, b in (((X0, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0))): P.box(min(a[0], b[0]) - .6, max(a[0], b[0]) + .6, -max(a[1], b[1]) - .6, -min(a[1], b[1]) + .6, -46, -1.9, .1, dk)
    for a, b, c, e, h, look in d.get("stage", []):
        X0, Y0, X1, Y1 = 16 * a, 16 * b, 16 * c + 16, 16 * e + 16; z = 16.0 * h; planks(P, X0 - 2, Y0 - 2, X1 + .8, Y1 + 2, z, "y", "orange", 2.2, 10)
        k = round((Y1 - Y0) / 6); [P.board(X1 - 1.2, X1 + .1, -(Y0 + (Y1 - Y0) * (j + 1) / k) + .1, -(Y0 + (Y1 - Y0) * j / k) - .1, 0, z - 2, "tan", "z", .3) for j in range(k)]
    for rr, h, look in d.get("tops", []): top(P, rr, float(h), look)
    for a, b, c, e, h in d.get("steps_red", []):         # Madame Yard's stairs: stone steps with a red carpet, balusters on the room side
        s = plain(P, "mould_pink", (206, 170, 160), .7, 0, .05, 83); z = 16.0 * h; X0, Y0, X1, Y1 = 16 * a, 16 * b, 16 * c + 16, 16 * e + 16; P.box(X0 - 2, X1 + 14, -Y1, -Y0, 0, z - .6, .4, plaster(P, "plaster_pink_low", (164, 122, 118), 82), "z", 32); P.box(X0 - 2, X1 + 15.4, -Y1 - 1.2, -Y0, z - 4, z - .5, .8, s, "x", 32); rug(P, "royal", X0 + 2, Y0 - .5, X1 - 1, Y1 + 1, z - .6)
        P.box(X0 + 2, X1 - 1, -Y1 - 1.5, -Y1 - .6, z - 16, z, .3, plain(P, "carpet_red", (190, 30, 32), .95, 0, .08, 96)); x = X1 + 9; y = -(Y0 + Y1) / 2; m = iron(P)
        P.lathe((x, y - 6, z), [(.02, 0), (2.4, 0), (2.4, 1), (1.4, 1.8), (1.7, 5), (1.1, 9), (1.8, 16), (2.2, 17), (1.4, 17.6), (2.2, 20), (1.6, 22), (.02, 22.6)], m, 14); P.lathe((x, y + 3, z), [(.02, 0), (1.5, 0), (.9, 1.4), (1.3, 6), (.8, 11), (1.2, 18), (.02, 18.4)], m, 10)
        P.tube([V3((x, y - 6, z + 18)), V3((x, y + 10, z + 34))], 1.0, m, 10)
    if d.get("church"): church(P, box)
    if d.get("menagerie"): menagerie(P, box)
    if st == "tower": tower(P, n, cells)
    return P.build(46)

def church(P, box):
    """platform of boards (one step up), carpet with golden borders over the step and down the aisle"""
    x0, y0, x1, y1 = box; X = x0 + 64; planks(P, x0 - 2, y0 - 2, X + .8, y1 + 2, 16, "y", "tan", 2.2, 9); s = plain(P, "mould_olive", (126, 126, 92), .8, 0, .08, 87); P.box(X - 2, X + .2, -y1 - 2, -y0 + 2, 0, 14, .6, s, "y", 32); P.box(X - 2, X + 1.4, -y1 - 2, -y0 + 2, 0, 5, .8, s, "y", 32)
    y = y0 + 64; rug(P, "royal", X - 20, y - 17, X + 1.4, y + 17, 16); rug(P, "royal", X + 10, y - 17, x1 - 6, y + 17); red = plain(P, "carpet_red", (190, 30, 32), .95, 0, .08, 96); g = plain(P, "rug_edge_royal", (170, 148, 70), .95, 0, .08, 95)
    P.box(X - 1, X + 11, -y - 17, -y + 17, 0, 7.6, .8, s, "y", 32); rug(P, "royal", X - 1, y - 17, X + 11.4, y + 17, 7.6)

def menagerie(P, box):
    """two cages with bars and a roof of boards, the lower corner with bricks round it, two steps down.  Cells as in the height map of 681: floor 2 steps up, x 10..13 / y 11..15 below"""
    x0, y0, x1, y1 = box; T = tones(P, "violet"); dk = mortar(P, "violet"); g = P.rng; fl = ground(P, "dark"); z = 32.0
    for a, b, c, e in ((x0 - 3, y0 - 3, x1 + 3, 176), (x0 - 3, 176, 144, y1 + 3)):
        P.grid([[V3((x, y, z)) for x in np.linspace(a, c, 8)] for y in np.linspace(-e, -b, 8)], [[(x / 64, y / 64) for x in np.linspace(a, c, 8)] for y in np.linspace(-e, -b, 8)], fl)
    P.box(x0 - 2.6, x1 + 2.6, -175.6, -y0 + 2.6, -1, 31.6, .1, beam_dark(P)); P.box(x0 - 2.6, 143.6, -y1 - 2.6, -175, -1, 31.6, .1, beam_dark(P))
    M1 = Matrix.Translation((144, -176, 0)); M2 = Matrix.Translation((144, -y1, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z")
    for M, L in ((M1, x1 - 144 + 3), (M2, y1 - 176)):    # retaining walls
        for r in range(4):
            sh = 8 if r % 2 else 0
            for i in range(-1, int(L / 16) + 1):
                a, b = max(0, 16 * i + sh), min(L, 16 * i + sh + 16)
                if b - a > 1: P.box(a + .25, b - .25, g.uniform(-.3, .3), 3, 8 * r + .25, 8 * r + 7.75, .6, beam_dark(P) if r in (0, 3) else T[int(g.integers(5))], "x", 16, M=M)
        P.box(0, L, 2, 4, 0, 32, .1, dk, "z", 32, M=M)
    for k in range(2): step(P, 128 + 16 * k, 240, 144 + 16 * k, 256, 32.0 - 11 * k)
    bar = iron(P); post = steel(P)
    def cage(a, b, c, e, front, h):                      # box in units; front E or S with bars, the other sides boards
        planks(P, a - 2, b - 2, c + 2, e + 2, z + h, "x" if front == "E" else "y", "orange", 2.4, 9)
        L = (e - b) if front == "E" else (c - a); n = round(L / 6)
        for k in range(n + 1):
            t = L * k / n; big = k % 8 == 0 or k == n; x, y = (c - 1.4, -(b + t)) if front == "E" else (a + t, -(e - 1.4))
            P.box(x - 1.7, x + 1.7, y - 1.7, y + 1.7, z, z + h - 2.4, .5, post, "z") if big else P.tube([V3((x, y, z)), V3((x, y, z + h - 2.4))], .55, bar, 8)
            if k % 8 == 4: P.box(x - 1.3 + (1.2 if front == "E" else 0), x + 1.3 + (1.2 if front == "E" else 0), y - 1.3 - (1.2 if front == "S" else 0), y + 1.3 - (1.2 if front == "S" else 0), z + 16, z + 20, .5, bar)
        for zz in (z + .8, z + h - 4): P.box(c - 2.2, c - .6, -e, -b, zz - .8, zz + .8, .3, bar) if front == "E" else P.box(a, c, -e + .6, -e + 2.2, zz - .8, zz + .8, .3, bar)
    cage(x0, y0 + 48, x0 + 32, y1, "E", 48); cage(x0 + 34, y0, x0 + 96, y0 + 48, "S", 60)
    for a, b, c, e in ((x0 + 94, y0, x0 + 96, y0 + 48), (x0 + 34, y0, x0 + 36, y0 + 48)): n = 8; [P.board(a, c, -(b + (e - b) * (k + 1) / n) + .1, -(b + (e - b) * k / n) - .1, z, z + 58, "dark", "z", .3) for k in range(n)]
    n = 6; [P.board(x0 + 32 * k / n + .1, x0 + 32 * (k + 1) / n - .1, -y1 + .2, -y1 + 1.6, z, z + 46, "dark", "z", .3) for k in range(n)]; [P.board(x0 + 32 * k / n + .1, x0 + 32 * (k + 1) / n - .1, -y0 - 49.6, -y0 - 48.2, z, z + 46, "dark", "z", .3) for k in range(n)]
    for y in (y0 + 96, y0 + 144): [P.board(x0, x0 + 30, -y - .8, -y + .8, z + 9 * k, z + 9 * k + 8.8, "dark", "x", .3) for k in range(5)]

def tower(P, n, cells):
    """the wooden stairs of the lighthouse (user 2026-12-23: loose sticks under the boards were 'noch nicht gut').  As drawn: treads of thick nailed boards; under every tread a closed box, one step high, of upright slats between corner
    posts with a dark iron band; two dark beams run up slantwise along the sides with slats between them; landings have a deep apron with two such beams.  Heights from the user's height map."""
    low = 0 if n == 612 else 1; by = {}; g = P.rng
    for c, h in cells.items():
        if low < h < 12.5: by.setdefault(h, set()).add(c)
    w = own(P, "stair_wood", lambda: G.wood("stair_wood", (150, 78, 38), 4, 71, 512, .72, 1.0)); lt = own(P, "stair_light", lambda: G.wood("stair_light", (176, 98, 48), 3, 73, 256, .7, .8)); dk = own(P, "stair_dark", lambda: G.wood("stair_dark", (82, 42, 22), 3, 72, 256, .8, .9)); ir = own(P, "stair_iron", lambda: G.wood("stair_iron", (62, 62, 68), 3, 74, 256, .6, .5)); st = steel(P); blocks = []
    for h, S in sorted(by.items()):
        left = set(S)
        while left:
            x, y = min(left, key=lambda c: (c[1], c[0])); a = 1
            while (x + a, y) in left: a += 1
            e = 1
            while all((x + i, y + e) in left for i in range(a)): e += 1
            left -= {(x + i, y + j) for i in range(a) for j in range(e)}; blocks.append((16.0 * x, 16.0 * y, 16.0 * (x + a), 16.0 * (y + e), 16.0 * (h - low)))
    def front(a, b, inn, z, deep, land):
        """one side: from a to b (game x, y), inn = direction to the inside"""
        d = V3((b[0] - a[0], a[1] - b[1], 0)); L = d.length; d.normalize(); q = V3((inn[0], -inn[1], 0)); M = Matrix(((d.x, q.x, 0, a[0]), (d.y, q.y, 0, -a[1]), (0, 0, 1, 0), (0, 0, 0, 1)))
        P.box(.4, L - .4, 1.5, 2.3, z - deep, z - 2, .1, dk, "z", 16, M=M); k = max(2, round((L - 5) / 2.9))      # back board, slats before it
        for i in range(k): u = 2.6 + (L - 5.2) * i / k; P.box(u + .15, u + (L - 5.2) / k - .15, .7 + g.uniform(-.12, .12), 1.6, z - deep + .5, z - 2.2, .3, lt if i % 2 else w, "z", 16, off=(g.random(), g.random()), M=M)
        for u in (0, L - 2.7): P.box(u, u + 2.7, -.1, 2.6, z - deep, z - 2, .5, w, "z", 16, off=(g.random(), g.random()), M=M)
        P.box(.2, L - .2, .1, 1.7, z - 4.6, z - 2.1, .35, dk, "x", 32, M=M)
        for v in ((z - 8.6,) if not land else (z - 14, z - deep + 2.6)): P.box(-.1, L + .1, -.35, 1.3, v - (1.0 if not land else 1.7), v + (1.0 if not land else 1.7), .4, ir, "x", 32, M=M); [P.blob(M @ V3((u, -.45, v)), .45, st, (1, 1, 1), 8, 6) for u in np.arange(4, L - 1, 9)]
    for x0, y0, x1, y1, z in blocks:
        W, D = x1 - x0, y1 - y0; land = max(W, D) > 40; deep = min(z, 16.0 if not land else 30.0); along = "x" if W < D else "y"; m = max(2, round((D if along == "x" else W) / 8))
        for k in range(m):                                # treads: boards 3 thick, a little over the edge, two nails at each end
            if along == "x": a, b = y0 + D * k / m, y0 + D * (k + 1) / m; bx = (x0 - .9, x1 + .9, -b + .14, -a - .14)
            else: a, b = x0 + W * k / m, x0 + W * (k + 1) / m; bx = (a + .14, b - .14, -y1 - .9, -y0 + .9)
            t = g.uniform(-.12, .05); P.box(*bx, z - 2.6, z + t, .55, w if k % 3 else lt, "x" if along == "x" else "y", 32, off=(g.random(), g.random())); cx, cy = (bx[0] + bx[1]) / 2, (bx[2] + bx[3]) / 2
            for sg in (-1, 1):
                for o in (-1, 1): P.blob(((cx + sg * ((bx[1] - bx[0]) / 2 - 1.8), cy + o * 2.0, z + t) if along == "x" else (cx + o * 2.0, cy + sg * ((bx[3] - bx[2]) / 2 - 1.8), z + t)), .42, st, (1, 1, .45), 8, 5)
        near = {}
        for q in blocks:
            if q[4] == z - 16:
                if q[0] == x1 and q[1] < y1 and q[3] > y0: near["E"] = q
                if q[2] == x0 and q[1] < y1 and q[3] > y0: near["W"] = q
                if q[1] == y1 and q[0] < x1 and q[2] > x0: near["S"] = q
                if q[3] == y0 and q[0] < x1 and q[2] > x0: near["N"] = q
        front((x0, y1), (x1, y1), (0, -1), z, deep, land and "S" not in near); front((x1, y1), (x1, y0), (-1, 0), z, deep, land and "E" not in near); front((x1, y0), (x0, y0), (0, 1), z, deep, False); front((x0, y0), (x0, y1), (1, 0), z, deep, False)
        if land or z <= 16: continue
        for side in near:                                  # the slanting beams under the flight, both sides
            ends = {"E": ((x1, y0), (x0, y0), (x1, y1), (x0, y1)), "W": ((x0, y0), (x1, y0), (x0, y1), (x1, y1)), "S": ((x0, y1), (x0, y0), (x1, y1), (x1, y0)), "N": ((x0, y0), (x0, y1), (x1, y0), (x1, y1))}[side]; c = V3(((x0 + x1) / 2, -(y0 + y1) / 2, 0))
            for lo, hi in (ends[:2], ends[2:]):
                A, B = V3((lo[0], -lo[1], z - 16)), V3((hi[0], -hi[1], z)); dr = (B - A).normalized(); up = V3((0, 0, 1)); sd = dr.cross(up).normalized(); sd = sd if sd.dot(c - V3((A.x, A.y, 0))) > 0 else -sd; nn = sd.cross(dr).normalized(); nn = nn if nn.z > 0 else -nn; M = Matrix(((dr.x, sd.x, nn.x, A.x), (dr.y, sd.y, nn.y, A.y), (dr.z, sd.z, nn.z, A.z), (0, 0, 0, 1))); L = (B - A).length
                if sd.cross(nn).dot(dr) < 0: M = M @ Matrix.Scale(-1, 4, V3((0, 1, 0)))
                sy = 1 if (M @ V3((0, 1, 0)) - M @ V3((0, 0, 0))).dot(sd) > 0 else -1; yy = lambda a, b: (min(sy * a, sy * b), max(sy * a, sy * b))
                for v in (-1.6, -9.4): P.box(-1.4, L + .2, *yy(-.5, 1.6), v - 1.5, v + 1.5, .4, ir, "x", 32, M=M); P.blob(M @ V3((L * .5, sy * -.6, v)), .45, st, (1, 1, 1), 8, 6)
                [P.box(L * k / 5 + .5, L * (k + 1) / 5 - .5, *yy(.3, 1.2), -8.2, -2.8, .25, lt if k % 2 else dk, "z", 16, M=M) for k in range(5)]
    return

def cells_of(n):
    import json
    p = os.path.join(os.environ["R_OUT"], "..", "rooms", "room%d_cells.json" % n)
    return {(c[0], c[1]): c[2] for c in json.load(open(p))["cells"] if not c[3]} if os.path.exists(p) else {}

def out_(o, name):                                      # 190 files: no .blend beside each (they took 4.7 GB)
    G.export(o, name)
    for e in (".blend", ".blend1"):
        if os.path.exists(os.path.join(G.OUT, name + e)): os.remove(os.path.join(G.OUT, name + e))
for n, d in sorted(ROOMS.items()) if __name__ == "__main__" else ():
    if ONE and n != ONE or d["style"] == "open": continue
    a, b, c, e = d["inner"]; box = (16.0 * a, 16.0 * b, 16.0 * c + 16, 16.0 * e + 16); tall = float(d.get("tall", 80)) + (32 if d.get("menagerie") else 0); holes = {s: [] for s in "NWSE"}
    if "out" in d: o = d["out"]; holes[o[0]].append((16 * o[1] - .4, 16 * o[2] + 16.4, 0, DOOR))
    for w in d.get("ways", []):
        if "door" in w: o = w["door"]; z = o[3] if len(o) > 3 else 0; holes[o[0]].append((16 * o[1] - .4, 16 * o[2] + 16.4, z, z + DOOR))
    if n == 612: pass
    o = floor(n, d, box, cells_of(n) if d["style"] == "tower" else {}); out_(o, "Room%d_Floor" % n)
    for i, s in enumerate("NWSE"): o = wall(n, d, s, box, tall, holes[s], n * 10 + i); out_(o, "Room%d_Wall%s" % (n, s))
