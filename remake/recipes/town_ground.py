"""GROUND OF A TOWN ROOM from the map of the user's ROM: paths, raised lawns with grass edges, moat and ponds with banks of piles.   ROOM=632 python3 remake/tools/build_asset.py town_ground
Output Room<n>_Ground.glb, LOCAL ONLY (built from the room map, never into git; only this recipe).  Origin = game (0, 0) at the height of the ground: Blender x = game x, y = minus game y, z 0 = path (game 16).
Kind of every cell = colour of plane B at the ground's height (lib/roomdata.py); cells hidden behind or under houses take the kind of their neighbours.  AREAS: what the map cannot tell (water has no floor cells).
Lawn 1 higher than the path (drawn: a dark edge at its right and lower side), water 9 lower (measured on the bank of the moat), piles r 1.9.  Materials town_grass, town_dirt are laid on by the place in the world, flow_moat moves (godot/flow.gd)."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "lib")]
import bpy
import gameprop as G, homeprops as HP
from gameprop import Paint, material
from homeprops import Piece, tau
from joinery import own, plain
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
import roomdata as rd
ROOM = int(os.environ.get("ROOM", "632")); ROM = os.path.expanduser(os.environ.get("R_ROM", "~/Documents/NonSteamGames/landstalker/landstalker.md"))
box = lambda x0, x1, y0, y1: {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
AREAS = {632: dict(land=(14, 57, 14, 61), more=box(12, 13, 44, 45) | box(37, 38, 62, 63), water=box(14, 57, 16, 19) | box(31, 33, 36, 38) | box(15, 19, 27, 28), open_x=(14, 58), grass=box(14, 18, 20, 24))}      # open_x: the moat runs on out of the room there
G.start(); G.SMALL = True; V3 = Vector; A = AREAS[ROOM]; rng = np.random.default_rng(ROOM)

def cells():
    C = {(k[0] + 12, k[1] + 12): c for k, c in rd.load(ROM, ROOM)["cells"].items()}; x0, x1, y0, y1 = A["land"]; K = {}
    for k in box(x0, x1, y0, y1) | A["more"]:
        if k in A["water"]: K[k] = "w"
        elif k in A["grass"]: K[k] = "g"
        else: c = C.get(k); K[k] = {"grass": "g", "dirt": "d"}.get(c["kind"], "?") if c and c["h"] == 1 and not c["blk"] else "?"
    for _ in range(40):
        new = {}
        for k, v in K.items():
            if v == "?":
                n = [K.get((k[0] + a, k[1] + b)) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]; n = [q for q in n if q in ("g", "d")]
                if n: new[k] = max("gd", key=n.count)
        if not new: break
        K.update(new)
    return {k: ("d" if v == "?" else v) for k, v in K.items()}
def loops(S):
    """outlines of a set of cells in Blender units, the inside on the left hand; cells that only touch at a corner stay apart"""
    E = {}
    for (x, y) in S:
        a, b, c, d = (x, -y - 1), (x + 1, -y - 1), (x + 1, -y), (x, -y)      # Blender: y up
        for p, q, n in ((a, b, (x, y + 1)), (b, c, (x + 1, y)), (c, d, (x, y - 1)), (d, a, (x - 1, y))):
            if n not in S: E.setdefault(p, []).append(q)
    out = []
    while E:
        s = next(iter(E)); p = s; prev = None; L = []
        while True:
            Q = E[p]
            if len(Q) > 1 and prev is not None: d = (p[0] - prev[0], p[1] - prev[1]); q = max(Q, key=lambda q: d[0] * (q[1] - p[1]) - d[1] * (q[0] - p[0]))      # turn left = stay in the same cell
            else: q = Q[0]
            Q.remove(q)
            if not Q: del E[p]
            L.append(p); prev = p; p = q
            if p == s: break
        out.append([V3((16 * a, 16 * b, 0)) for a, b in L])
    return out
def groups(S):
    S = set(S)
    while S:
        st = [S.pop()]; g = set(st)
        while st:
            x, y = st.pop()
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q in S: S.remove(q); g.add(q); st.append(q)
        yield g
def soften(L, r=3.4, step=4.0):
    """round corners, points every `step`, a slightly uneven line"""
    n = len(L); K = [i for i in range(n) if abs((L[i] - L[i - 1]).cross(L[(i + 1) % n] - L[i]).z) > 1]; C = [L[i] for i in K]; m = len(C); P = []
    for i in range(m):
        a, b, c = C[i - 1], C[i], C[(i + 1) % m]; u, v = (a - b).normalized(), (c - b).normalized(); arc = [b + u * r * (1 - t) ** 2 + v * r * t ** 2 for t in (0, .33, .67, 1)]
        P += arc; end = c - v * r; k = max(1, int((end - arc[-1]).length / step)); P += [arc[-1].lerp(end, j / k) for j in range(1, k)]
    q = len(P); N = [((P[(i + 1) % q] - P[i - 1]).normalized()) for i in range(q)]; N = [V3((t.y, -t.x, 0)) for t in N]      # outwards
    w = [math.sin(p.x * .21 + 1.7 * math.sin(p.y * .13)) * .45 + math.sin(p.y * .27 + p.x * .11) * .35 for p in P]; return [p + n_ * (a - .5) for p, n_, a in zip(P, N, w)], N

def dirt(P):
    def make():
        S = 128; p = Paint(S, S, (188, 126, 66), 8, .0, 95); t = tilenoise(p.x, p.y, S); p.c *= (1 + .10 * t(16, 1) + .08 * t(5, 2) + .07 * t(1.3, 3) + .05 * t(.5, 4))[..., None]; r = np.random.default_rng(9)
        def many(n, r0, r1, col, op):
            for _ in range(n):
                x, y = r.uniform(0, S, 2); q = r.uniform(r0, r1)
                for a in (-S, 0, S):
                    for b in (-S, 0, S):
                        if -4 < x + a < S + 4 and -4 < y + b < S + 4: dab(p, x + a, y + b, q, col, op)
        many(620, .22, .55, (128, 80, 38), .75); many(420, .18, .45, (224, 172, 102), .8); many(90, .6, 1.2, (150, 98, 52), .6); return material("town_dirt", p.c, .97, normal=(t(1.3, 3) * .5 + t(.5, 4) * .3 + t(5, 2)) * 1.4)
    return own(P, "town_dirt", make)
def dab(p, x, y, r, col, op):              # a small disc, only its own window is touched
    k = p.px; i0, i1, j0, j1 = [int(max(0, min(p.w * k, q))) for q in ((y - r - .3) * k, (y + r + .3) * k + 1, (x - r - .3) * k, (x + r + .3) * k + 1)]
    if i0 >= i1 or j0 >= j1: return
    s = (slice(i0, i1), slice(j0, j1)); m = np.clip(.5 - (np.hypot(p.x[s] - x, p.y[s] - y) - r) / .25, 0, 1)[..., None] * op; p.c[s] = p.c[s] * (1 - m) + np.array(col, float) * m
def tilenoise(x, y, S):
    def t(s, k):
        g = np.random.default_rng(k).uniform(-1, 1, (int(S / s),) * 2); m = g.shape[0]; X, Y = x * m / S, y * m / S; a_, b_ = X.astype(int), Y.astype(int); f = lambda q: q * q * (3 - 2 * q); a, b = f(X - a_), f(Y - b_); return (g[b_ % m, a_ % m] * (1 - a) + g[b_ % m, (a_ + 1) % m] * a) * (1 - b) + (g[(b_ + 1) % m, a_ % m] * (1 - a) + g[(b_ + 1) % m, (a_ + 1) % m] * a) * b
    return t
def grass(P):
    def make():
        S = 128; p = Paint(S, S, (76, 122, 42), 8, .0, 96); t = tilenoise(p.x, p.y, S); p.c *= (1 + .15 * t(20, 11) + .13 * t(6, 12) + .08 * t(1.0, 13))[..., None]; n = p.c.shape[0]; r = np.random.default_rng(10); H = np.zeros((n, n))
        cols = np.array([(44, 84, 28), (92, 144, 50), (112, 160, 58), (56, 100, 32), (146, 180, 86)], float)
        for k in range(15000):                                       # short strokes = blades, all round the edges of the picture
            x, y = r.uniform(0, n, 2); a = r.normal(1.2, .55); L = r.uniform(5, 12); q = np.arange(0, L, .6); ix = (x + q * math.cos(a)).astype(int) % n; iy = (y + q * math.sin(a)).astype(int) % n; f = (q / L)[:, None]; c = cols[r.integers(0, 5)]; p.c[iy, ix] = p.c[iy, ix] * (.45 - .25 * f) + c * (.55 + .25 * f); H[iy, ix] = np.maximum(H[iy, ix], q / L)
        return material("town_grass", p.c, .95, normal=(H * .9 + t(6, 12) * .8) * 2.4)
    return own(P, "town_grass", make)
def edge(P):
    def make(): n = 64; v = np.mgrid[0:n, 0:n][0] / n; r = np.random.default_rng(5); c = np.array((40, 78, 28), float) * (1 - v)[..., None] + np.array((122, 172, 66), float) * v[..., None]; return material("town_blade", c * (1 + r.normal(0, .05, (n, n)))[..., None], .95, double=True)
    return own(P, "town_blade", make)
def tuft(P, at, out, n, h, s):
    for _ in range(n):
        a = rng.uniform(-1.0, 1.0); d = Matrix.Rotation(a, 3, "Z") @ out; b = at + V3((rng.uniform(-.8, .8), rng.uniform(-.8, .8), 0)); w = V3((-d.y, d.x, 0)) * rng.uniform(.28, .46); q = h * rng.uniform(.65, 1.25); lean = rng.uniform(.25, .75); u = rng.uniform(.1, .9); m = b + d * q * lean * .35 + V3((0, 0, q * .62))
        P.face([b - w, b + w, m + w * .7, m - w * .7], [(u, .45), (u, .45), (u, .75), (u, .75)], s); P.face([m - w * .7, m + w * .7, b + d * q * lean + V3((0, 0, q))], [(u, .75), (u, .75), (u, .97)], s)
def lawn(P, S):
    g, e = grass(P), edge(P); uv = lambda p: (p.x / 128, p.y / 128)
    for comp in groups(S):
        R = [soften(L) for L in loops(comp)]; top = [[p + V3((0, 0, 1.0)) for p in L] for L, _ in R]; flat = [p for L in top for p in L]
        for t in tessellate_polygon(top): F = [flat[i] for i in t]; F = F if (F[1] - F[0]).cross(F[2] - F[0]).z > 0 else F[::-1]; P.face(F, [uv(p) for p in F], g)
        for (L, N), T in zip(R, top):
            n = len(L); rows = [[L[i % n] + N[i % n] * o + V3((0, 0, z)) for i in range(n + 1)] for o, z in ((.95, -.3), (1.05, .25), (.65, .8), (0, 1.0))]; P.grid(rows, [[(i * .1, v) for i in range(n + 1)] for v in (.10, .30, .62, .86)], e)
            for i in range(n): tuft(P, L[i] + N[i] * .45 + V3((0, 0, .45)), N[i], 3, 1.9, e)
        for x, y in comp:                                           # loose tufts, now and then
            if rng.random() < .16: tuft(P, V3((16 * x + rng.uniform(3, 13), -16 * y - rng.uniform(3, 13), .9)), V3((1, 0, 0)), 4, 2.6, e)
def sheet(P, S, z, s, scale, step=1):
    for y in sorted({k[1] for k in S}):
        X = sorted(k[0] for k in S if k[1] == y); i = 0
        while i < len(X):
            j = i
            while j + 1 < len(X) and X[j + 1] == X[j] + 1: j += 1
            a, b = 16 * X[i], 16 * X[j] + 16; F = [V3((a, -16 * y - 16, z)), V3((b, -16 * y - 16, z)), V3((b, -16 * y, z)), V3((a, -16 * y, z))]; P.face(F, [(p.x / scale, p.y / scale) for p in F], s); i = j + 1
def sides(P, S, W, s):                      # the rim of the whole piece falls off like a cut slab of earth
    for L in loops(S | W):
        for a, b in zip(L, L[1:] + L[:1]): P.face([a + V3((0, 0, -34)), b + V3((0, 0, -34)), b, a], [(0, 0), (.12, 0), (.12, .26), (0, .26)], s)
def bank(P, W):
    """piles in front of the earth, tops uneven; the outline runs round the water with the water on its left"""
    pile = own(P, "bank_pile", lambda: G.wood("bank_pile", (164, 104, 46), 4, 97, 256, .85, 1.1)); cut = own(P, "bank_cut", lambda: plainwood()); dk = P.m("shade")
    for L in loops(W):
        n = len(L); K = [i for i in range(n) if abs((L[i] - L[i - 1]).cross(L[(i + 1) % n] - L[i]).z) > 1]; C = [L[i] for i in K]
        for a, b in zip(C, C[1:] + C[:1]):
            if a.x == b.x and a.x / 16 in A["open_x"]: continue
            d = (b - a).normalized(); inn = V3((-d.y, d.x, 0)); m = round((b - a).length / 3.6)
            P.face([a + V3((0, 0, -30)), a + V3((0, 0, .02)), b + V3((0, 0, .02)), b + V3((0, 0, -30))][::-1], [(.1, .1), (.2, .1), (.2, .2), (.1, .2)], dk)
            for k in range(m):
                c = a.lerp(b, (k + .5) / m) + inn * rng.uniform(.5, 1.0); r = rng.uniform(1.65, 2.0); z = rng.uniform(-1.5, .3); q = rng.integers(0, 4) / 4; o = rng.uniform(0, 1); t = [math.atan2(inn.y, inn.x) + math.radians(x) for x in (-100, -60, -20, 20, 60, 100)]
                R = [[c + V3((f * r * math.cos(x), f * r * math.sin(x), h)) for x in t] for f, h in ((1, -28), (1, z - .5), (.8, z))]; P.grid(R, [[(q + .04 * i, o + h) for i in range(6)] for h in (0, .85, .87)], pile)
                P.face([c + V3((.8 * r * math.cos(tau * i / 8), .8 * r * math.sin(tau * i / 8), z)) for i in range(8)], [(.5 + .4 * math.cos(tau * i / 8), .5 + .4 * math.sin(tau * i / 8)) for i in range(8)], cut)
def plainwood():
    p = Paint(4, 4, (206, 156, 86), 16, .08, 98); d = np.hypot(p.x - 2, p.y - 2); p.c *= (1 + .10 * np.sin(d * 11))[..., None]; return material("bank_cut", p.c, .9)
def water(P, W):
    s = own(P, "flow_moat", lambda: plainwater()); n = 2
    for x, y in W:
        for i in range(n):
            for j in range(n): a, b, h = 16 * x + 8 * i, -16 * y - 16 + 8 * j, 8; P.face([V3((a, b, -9)), V3((a + h, b, -9)), V3((a + h, b + h, -9)), V3((a, b + h, -9))], [(0, 0), (1, 0), (1, 1), (0, 1)], s)
def plainwater(): return material("flow_moat", Paint(4, 4, (22, 64, 176), 16, .06, 99).c, .1)

K = cells(); W = {k for k, v in K.items() if v == "w"}; LAND = {k for k in K if k not in W}; GR = {k for k, v in K.items() if v == "g"}
P = Piece("Room%d_Ground" % ROOM, 1); sheet(P, LAND, 0.0, dirt(P), 128.0); sides(P, LAND, W, dirt(P)); lawn(P, GR); bank(P, W); water(P, W)
o = P.build(38); G.export(o, P.name); print("PROP cells: grass %d path %d water %d" % (len(GR), len(LAND) - len(GR), len(W)))
if os.environ.get("LOOK"): c = V3((16 * sum(k[0] for k in K) / len(K), -16 * sum(k[1] for k in K) / len(K), 0)); o.data.transform(Matrix.Translation(-c)); G.group_sheet([o], "boden", 1150, (1900, 1100), ((0, 30),), samples=12)
