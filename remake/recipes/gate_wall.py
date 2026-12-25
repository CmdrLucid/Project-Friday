"""THE OUTER WALL OF MERCATOR with its gate and watchtowers (room 454, west side).   python3 remake/tools/build_asset.py gate_wall
Read on the picture 454: courses of big worn blocks, upright bands of dressed stones, a crown that goes up and down in steps (60 to 112 above the ground), small square embrasures; two towers 48 wide with round ends, 104 high, each with a red
canopy on ropes and a mast with a banner; between them the gate: two leaves of golden boards 64 x 56, an oval red shield on each pillar beside it, above it the banner with the M of Mercator.
All pieces: front to -y, face at y 0, foot z 0, middle x 0:  Guard_Wall_64 (two forms A / B, both ends 80 high), Guard_Tower 48 wide, Guard_Gate 96 wide.  In 454 the wall stands at x 96 and looks east.  Back side, inside of the towers: ours."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "lib")]
SRC = open(os.path.join(HERE, "city_wall.py")).read().split("\nbrick = lambda P")[0]; exec(SRC)
stone = lambda P: own(P, "guard_stone", lambda: brickmap("guard_stone", (158, 156, 140), ((132, 130, 108), (180, 178, 164), (146, 140, 118), (120, 124, 112)), 101, w=16.0, h=8.0, dark=(56, 54, 38)))
def dressed(P):
    def make():
        p = Paint(32, 32, (176, 174, 158), 16, .11, 102); p.c *= (1 + .10 * p.noise(1.3))[..., None]; m = np.clip(p.noise(5) * .9 - .1, 0, 1)[..., None] * .5; p.c = p.c * (1 - m) + np.array((124, 122, 96), float) * m; return material("guard_block", p.c, .9)
    return own(P, "guard_block", make)
shade = lambda P: P.m("shade")
def face(P, a, b, z0, z1, y, slot, back=False):
    F = [V3((a, y, z0)), V3((b, y, z0)), V3((b, y, z1)), V3((a, y, z1))]; uv = [(p.x / 64, p.z / 64) for p in F]; P.face(F[::-1] if back else F, uv[::-1] if back else uv, slot)
def column(P, a, b, top, g, band):
    """16 wide piece of wall up to its own height with a cap stone; band = dressed blocks all the way up"""
    s = dressed(P)
    if band:
        z = 0
        while z < top - 10.1:
            h = min(8.0 + 4 * (g.random() < .3), top - 10 - z); P.box(a + .15, b - .15, -1.5 + g.uniform(-.3, .3), 15.5, z + .12, z + h - .12, .8, s, "x", 32, off=(g.uniform(0, 1), g.uniform(0, 1))); z += h
    else: face(P, a, b, 0, top - 9, 0, stone(P))
    face(P, a, b, 0, top - 9, 16, stone(P), True); P.box(a + .1, b - .1, -2.2 + g.uniform(-.3, .3), 17.4, top - 10.5, top + g.uniform(-.4, .4), 1.6, s, "x", 32, off=(g.uniform(0, 1), g.uniform(0, 1)))
def between(P, xs, tops):          # the sides that stand free where the crown steps
    for x, t0, t1 in zip(xs, tops, tops[1:]):
        if abs(t0 - t1) > 1: F = [V3((x, 0, min(t0, t1) - 11)), V3((x, 16, min(t0, t1) - 11)), V3((x, 16, max(t0, t1) - 9)), V3((x, 0, max(t0, t1) - 9))]; F = F if t0 > t1 else F[::-1]; P.face(F, [(p.y / 64, p.z / 64) for p in F], stone(P))
def wall(name, tops, bands, hole, seed):
    P = Piece(name, seed); g = np.random.default_rng(seed); n = len(tops); X = [-8 * n + 16 * i for i in range(n + 1)]
    for i in range(n):
        if i != hole: column(P, X[i], X[i + 1], tops[i], g, i in bands); continue
        a, b = X[i], X[i + 1]; z0, z1 = 34, 46; s = dressed(P); face(P, a, b, 0, z0, 0, stone(P)); face(P, a, b, z1, tops[i] - 9, 0, stone(P)); face(P, a, a + 2, z0, z1, 0, stone(P)); face(P, b - 2, b, z0, z1, 0, stone(P)); face(P, a, b, 0, tops[i] - 9, 16, stone(P), True)
        A = [(a + 2, 0, z0), (b - 2, 0, z0), (b - 2, 0, z1), (a + 2, 0, z1)]; B = [(a + 5, 9, z0 + 4), (b - 5, 9, z0 + 4), (b - 5, 9, z1 - 1), (a + 5, 9, z1 - 1)]
        for k in range(4): F = [A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]]; P.face([V3(q) for q in F], [(q[0] / 32 + q[1] / 32, q[2] / 32 + q[1] / 32) for q in F], s)
        P.face([V3(q) for q in B], [(.1, .1)] * 4, shade(P)); P.box(a + .6, b - .6, -1.5, 1, z0 - 3, z0 + .3, .7, s, "x", 32); P.box(a + .1, b - .1, -2.2, 17.4, tops[i] - 10.5, tops[i], 1.6, s, "x", 32, off=(.4, .2))
    between(P, X[1:-1], tops); return P
def banner(P, c, w, h, M=None):
    """red cloth with the golden M of Mercator (user 2026-12-23: 'das ist ein M fuer Mercator'; first misread as a snake), a blue and white jewel in its middle, orange teeth at the sides, golden fringe below"""
    def make():
        p = Paint(16, 24, (186, 24, 18), 16, .06, 103)
        gold_ = (238, 190, 66); lo = (150, 96, 22)
        for k in range(12): y = 2.6 + k * 1.75; [p.fill(p.poly([(e, y - .75), (e, y + .75), (e + sg * 1.15, y)]), (240, 120, 30), .05) for e, sg in ((0, 1), (16, -1))]
        for y, c_ in ((22.6, (240, 120, 30)), (21.6, gold_)): p.fill(p.rect(.6, y - .35, 15.4, y + .35, .2), c_, .06)
        M_ = [(2.3, 4.6), (6.2, 4.6), (6.2, 6.2), (5.3, 6.6), (5.3, 14.2), (7.6, 8.4), (8.4, 8.4), (10.7, 14.2), (10.7, 6.6), (9.8, 6.2), (9.8, 4.6), (13.7, 4.6), (13.7, 6.2), (12.9, 6.6), (12.9, 17.4), (13.7, 17.8), (13.7, 19.4), (10.3, 19.4), (8.0, 14.0), (5.7, 19.4), (2.3, 19.4), (2.3, 17.8), (3.1, 17.4), (3.1, 6.6), (2.3, 6.2)]
        p.fill(p.poly(M_) - .30, lo, .08); p.fill(p.poly(M_), gold_, .06)
        p.fill(p.poly([(8, 11.2), (9.1, 15.4), (8, 18.0), (6.9, 15.4)]) - .35, (60, 10, 8), .06); p.fill(p.poly([(8, 11.2), (9.1, 15.4), (8, 18.0), (6.9, 15.4)]), (236, 240, 244), .05); p.fill(p.disc(8, 16.3, .85), (30, 96, 170), .06); return material("guard_banner", p.c, .9, double=True)
    s = own(P, "guard_banner", make); n = 8; rows = []
    for j in range(n + 1): t = j / n; rows.append([V3((c[0] + w * (i / n - .5), c[1] - .9 - .7 * math.sin(i / n * 7 + t * 2) * (1 - t), c[2] + h * (t - 1) )) for i in range(n + 1)])
    if M is not None: rows = [[M @ p for p in r] for r in rows]
    P.grid(rows, [[(i / n, j / n) for i in range(n + 1)] for j in range(n + 1)], s); fr = own(P, "guard_fringe", lambda: material("guard_fringe", Paint(8, 8, (222, 168, 62), 16, .12, 106).c, .9, double=True)); q = 9
    for i in range(q): t = (i + .5) / q * n; k = int(t); o = rows[0][k].lerp(rows[0][k + 1], t - k); u = (rows[0][-1] - rows[0][0]) / q * .34; dn = (rows[0][k] - rows[1][k]).normalized() * h * .11; P.face([o - u, o + u, o + u * .7 + dn, o - u * .7 + dn], [(0, .9), (.2, .9), (.2, .1), (0, .1)], fr)
    a, b = rows[-1][0], rows[-1][-1]; e = (b - a).normalized(); P.tube([a - e * 1.4, b + e * 1.4], .75, P.m("orange"), 8)
def shield(P, c, w, h):
    """oval red shield with golden rim and a golden beast with a blue mane (beside the gate; the beast is read from 9 x 14 pixels)"""
    def make():
        p = Paint(16, 24, (176, 20, 16), 16, .06, 108); g_, d_, b_ = (240, 186, 62), (222, 110, 26), (34, 84, 150); p.fill(p.curve([(4.6, 5.4), (8.8, 4.6), (11.2, 7.2), (9.4, 10.2), (6.6, 12.2), (6.0, 15.4), (8.6, 18.0)], 2.7), d_, .1); p.fill(p.curve([(4.8, 5.8), (8.6, 5.2), (10.4, 7.4), (8.8, 9.8), (6.2, 12.0), (5.8, 15.2), (8.4, 17.6)], 1.5), g_, .1)
        p.fill(p.curve([(8.6, 19.2), (11.6, 17.6), (12.4, 14.0), (11.0, 11.4)], 1.7), b_, .1); p.fill(p.disc(8.9, 17.6, 2.2), g_, .1); p.fill(p.poly([(6.9, 17.0), (4.4, 16.0), (6.9, 15.9)]), g_, .08); p.fill(p.disc(8.3, 18.0, .42), (30, 30, 60), .06); p.fill(p.curve([(9.0, 11.6), (12.2, 9.8), (12.6, 7.4)], 1.0), g_, .08); return material("guard_shield", p.c, .5, .1)
    s = own(P, "guard_shield", make); n = 24; O = lambda k, y: [V3((c[0] + w / 2 * k * math.cos(tau * i / n), c[1] - y, c[2] + h / 2 * k * math.sin(tau * i / n))) for i in range(n + 1)]; rows = [O(q, y) for q, y in ((1, .2), (.9, 1.6), (.6, 2.7), (.25, 3.2))]
    uv = [[(.5 + (p.x - c[0]) / w, .5 + (p.z - c[2]) / h) for p in r] for r in rows]; P.grid(rows, uv, s); P.face(rows[-1][:-1], uv[-1][:-1], s); P.tube(O(1, 1.0)[:-1], .75, P.m("gold"), 7, closed=True)
def tower():
    P = Piece("Guard_Tower", 7); g = np.random.default_rng(4); H = 104.0; R = 16.0; L = 8.0; s = own(P, "guard_round", lambda: brickmap("guard_round", (168, 166, 150), ((138, 136, 114), (190, 188, 176), (152, 146, 124)), 104, 512, 32, 8.0, 4.0, (56, 54, 38))); d = dressed(P)
    def outline(r, n=14):          # stadium: two half circles r round (-L, 0) and (L, 0)
        return [V3((L + r * math.sin(a), -r * math.cos(a), 0)) for a in np.linspace(0, math.pi, n + 1)] + [V3((-L + r * math.sin(a), -r * math.cos(a), 0)) for a in np.linspace(math.pi, tau, n + 1)]
    O = outline(R); O = O + [O[0]]; l = [0.0]
    for a, b in zip(O, O[1:]): l.append(l[-1] + (b - a).length)
    k = round(l[-1] / 8) * 8 / l[-1]; Z = [0, 30, 46, 66, 82, H - 9]; P.grid([[p + V3((0, 0, z)) for p in O] for z in Z], [[(q * k / 32, z / 32) for q in l] for z in Z], s)
    for i, (a, b) in enumerate(zip(O, O[1:])):          # crown of blocks
        c = (a + b) / 2; t = (b - a).normalized(); w = (b - a).length
        if w > 6: seg = 2
        else: seg = 1
        for q in range(seg): m = a.lerp(b, (q + .5) / seg); M = Matrix(((t.x, -t.y, 0, m.x), (t.y, t.x, 0, m.y), (0, 0, 1, 0), (0, 0, 0, 1))); P.box(-w / seg / 2 - .25, w / seg / 2 + .25, -1.7, 3.4, H - 10, H + g.uniform(-.3, .4), .7, d, "x", 32, off=(g.uniform(0, 1), g.uniform(0, 1)), M=M)
    top = outline(R - 2.5); P.face([p + V3((0, 0, H - 6)) for p in top], [(p.x / 32, p.y / 32) for p in top], own(P, "city_top", lambda: field_stones("city_top", (168, 168, 164), (74, 72, 54), 6.4, 94, n=512, flat=0.95, spread=.26)))
    for x, z in ((-7, 32), (7, 68)):                    # embrasures
        P.box(x - 5.5, x + 5.5, -R - .5, -R + 6, z, z + 12, .4, d, "x", 32, off=(x / 30, z / 50)); P.box(x - 3.6, x + 3.6, -R - .62, -R + 1, z + 2.6, z + 9.8, .2, shade(P)); P.box(x - 6.6, x + 6.6, -R - 1.8, -R + 1, z - 2.0, z + .6, .7, d, "x", 32)
    zc = H + 27; wood = P.m("orange"); cloth = own(P, "guard_canopy", lambda: material("guard_canopy", Paint(16, 16, (168, 20, 16), 12, .08, 105).c, .92, double=True)); X, Y = 26, 18.5       # canopy: a red cloth on four poles, sagging, golden fringe
    for sx in (-1, 1):
        for sy in (-1, 1): P.tube([V3((sx * 14, sy * 10, H - 6)), V3((sx * 19, sy * 13.5, zc + 1))], 1.15, wood, 8, vlen=32)
    n = 16; hz = lambda u, v: zc + 1.5 - 5.5 * (1 - u * u) * (1 - v * v) + 7.5 * max(0, 1 - math.hypot(u, v) * 2.2); rows = [[V3((X * u, Y * v, hz(u, v))) for u in np.linspace(-1, 1, n + 1)] for v in np.linspace(-1, 1, n + 1)]; P.grid(rows, [[(i / n * 3, j / n * 2) for i in range(n + 1)] for j in range(n + 1)], cloth)
    fr = own(P, "guard_fringe", lambda: material("guard_fringe", Paint(8, 8, (222, 168, 62), 16, .12, 106).c, .9, double=True)); E = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for (ua, va), (ub, vb) in zip(E, E[1:] + E[:1]):
        m = 18; up = []; lo = []
        for i in range(m + 1): f = i / m; u, v = ua + (ub - ua) * f, va + (vb - va) * f; p = V3((X * u, Y * v, hz(u, v) + .3)); up.append(p); lo.append(p - V3((0, 0, 4.2 + 1.2 * (i % 2))))
        P.grid([lo, up], [[(i / m * 4, 0) for i in range(m + 1)], [(i / m * 4, 1) for i in range(m + 1)]], fr)
    P.tube([V3((0, 0, H - 6)), V3((0, 0, zc + 31))], [1.5, 1.1], wood, 10, vlen=32); P.blob((0, 0, zc + 32), 1.8, P.m("gold"), n=10, m=8)
    for sx, sy in E: P.tube([V3((0, 0, zc + 27)), V3((X * sx * .97, Y * sy * .97, zc + 2.2))], .42, P.m("rope"), 6)
    P.tube([V3((-1, -1.2, zc + 26.5)), V3((9.5, -1.2, zc + 26.5))], .6, wood, 7); banner(P, (5.4, -.6, zc + 26), 8.6, 14); return P
def gate():
    P = Piece("Guard_Gate", 9); g = np.random.default_rng(8); s = dressed(P); tops = [84, 100, 112, 112, 100, 84]; X = [-48 + 16 * i for i in range(7)]; zg = 57
    for i in range(6):
        a, b = X[i], X[i + 1]
        if i in (0, 5): column(P, a, b, tops[i], g, True); continue
        z = zg
        while z < tops[i] - 10.1: h = min(8, tops[i] - 10 - z); P.box(a + .15, b - .15, -1.0 + g.uniform(-.3, .3), 15.5, z + .1, z + h - .1, .8, s, "x", 32, off=(g.uniform(0, 1), g.uniform(0, 1))); z += h
        P.box(a + .1, b - .1, -2.2, 17.4, tops[i] - 10.5, tops[i] + g.uniform(-.4, .4), 1.6, s, "x", 32, off=(g.uniform(0, 1), g.uniform(0, 1)))
    between(P, X[1:-1], tops); w = own(P, "guard_door", lambda: G.wood("guard_door", (196, 142, 48), 4, 107, 512, .8, 1.1)); HP._mats["guard_door"] = P.mats[P.names.index("guard_door")]; ir = iron(P)
    for sg in (-1, 1):
        first = len(P.v)
        for k in range(5): a, b = sorted((sg * (.6 + 6.2 * k), sg * (.6 + 6.2 * (k + 1)))); P.board(a + .1, b - .1, 4.0, 7.2, .4, zg - .4, "guard_door", "z", .5)
        for z in (9, 28, 47): a, b = sorted((sg * 1.0, sg * 31.4)); P.box(a, b, 3.1, 4.6, z - 2.0, z + 2.0, .5, ir, "x"); [P.blob((sg * (3.6 + 6.2 * k), 3.0, z), .8, s, (1, .6, 1), 8, 5) for k in range(5)]
        P.tube([V3((sg * 5.0 + 2.2 * math.cos(t), 2.2, 24 + 2.2 * math.sin(t))) for t in np.linspace(0, tau, 15)[:-1]], .5, ir, 6, closed=True)
        M = Matrix.Translation((sg * 31.4, 9, 0)) @ Matrix.Rotation(-sg * math.radians(97), 4, "Z") @ Matrix.Translation((-sg * 31.4, -9, 0)); P.v[first:] = [tuple(M @ V3(v)) for v in P.v[first:]]      # both leaves stand open towards the town (user 2026-12-25: nobody walks through a closed gate with a dark wall behind it)
        P.box(min(sg * 31.6, sg * 34), max(sg * 31.6, sg * 34), -1.4, 15.6, 0, zg, .6, s, "z", 32)
    P.box(-34, 34, -2.0, 15.6, -.8, .5, .4, s, "x", 32)
    shield(P, (-40, -1.6, 40), 11, 16); shield(P, (40, -1.6, 40), 11, 16); banner(P, (0, -1.4, 96), 14, 22); return P
L = {"Guard_Wall_A": lambda: wall("Guard_Wall_A", [80, 96, 88, 80], (0, 2), 3, 11), "Guard_Wall_B": lambda: wall("Guard_Wall_B", [80, 72, 92, 80], (1, 3), 0, 12), "Guard_Tower": tower, "Guard_Gate": gate}
for n, f in L.items():
    if ONLY and n not in ONLY.split(","): continue
    P = f(); o = P.build(40); G.export(o, P.name); objs.append(o)
G.group_sheet(objs, "wehr", 360, (1900, 1000), ((0, 30),), samples=16, gap=14)
