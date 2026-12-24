"""groundkit.py - ground of outdoor rooms made of map cells (16 units): lawns with grass edges, paths, banks, water, rock.  Used by recipes/town_ground.py and outdoor_ground.py.
Cells (x, y) = x east, y SOUTH; Blender y = -16 y.  Pictures town_grass, town_dirt, route_rock, flow_moat / flow_brook: see godot/flow.gd."""
import math
import numpy as np
import gameprop as G
from gameprop import Paint, material
from joinery import own, plain
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
V3 = Vector; tau = math.tau; rng = np.random.default_rng(1)
def seed(n):
    global rng
    rng = np.random.default_rng(n)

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
def lawn(P, S, z=0.0, r=3.4, tufts=.16, dense=3):
    g, e = grass(P), edge(P); uv = lambda p: (p.x / 128, p.y / 128)
    for comp in groups(S):
        R = [soften([p + V3((0, 0, z)) for p in L], r) for L in loops(comp)]; top = [[p + V3((0, 0, 1.0)) for p in L] for L, _ in R]; flat = [p for L in top for p in L]
        for t in tessellate_polygon(top): F = [flat[i] for i in t]; F = F if (F[1] - F[0]).cross(F[2] - F[0]).z > 0 else F[::-1]; P.face(F, [uv(p) for p in F], g)
        for (L, N), T in zip(R, top):
            n = len(L); rows = [[L[i % n] + N[i % n] * o + V3((0, 0, z)) for i in range(n + 1)] for o, z in ((.95, -.3), (1.05, .25), (.65, .8), (0, 1.0))]; P.grid(rows, [[(i * .1, v) for i in range(n + 1)] for v in (.10, .30, .62, .86)], e)
            for i in range(n): tuft(P, L[i] + N[i] * .45 + V3((0, 0, .45)), N[i], dense, 1.9, e)
        for x, y in comp:                                           # loose tufts, now and then
            if rng.random() < tufts: tuft(P, V3((16 * x + rng.uniform(3, 13), -16 * y - rng.uniform(3, 13), z + .9)), V3((1, 0, 0)), 4, 2.6, e)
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
def bank(P, W, open_x=()):
    """piles in front of the earth, tops uneven; the outline runs round the water with the water on its left"""
    pile = own(P, "bank_pile", lambda: G.wood("bank_pile", (164, 104, 46), 4, 97, 256, .85, 1.1)); cut = own(P, "bank_cut", lambda: plainwood()); dk = P.m("shade")
    for L in loops(W):
        n = len(L); K = [i for i in range(n) if abs((L[i] - L[i - 1]).cross(L[(i + 1) % n] - L[i]).z) > 1]; C = [L[i] for i in K]
        for a, b in zip(C, C[1:] + C[:1]):
            if a.x == b.x and a.x / 16 in open_x: continue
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


# ---- outdoors: rock and natural banks ---------------------------------------------------------------------------------------------------------------------------
def hump(x, y, z=0.0):         # uneven surface from the place alone: neighbours fit together
    return .5 * math.sin(x * .19 + 1.3 * math.sin(y * .11 + z * .07)) + .32 * math.sin(y * .23 + 1.1 * math.sin(x * .17 + z * .13) + 1.7) + .18 * math.sin((x + y) * .41 + z * .35)
def current(S):
    """which way the water of a brook runs in every cell: from the end in the north (the hills) to the farthest other end, along the bed; {cell: (x, south)}"""
    N = lambda c: [(c[0] + a, c[1] + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (c[0] + a, c[1] + b) in S]
    def far(starts):
        D = {c: 0 for c in starts}; todo = list(starts)
        for c in todo:
            for q in N(c):
                if q not in D: D[q] = D[c] + 1; todo.append(q)
        return D
    x0, x1, y0, y1 = min(c[0] for c in S), max(c[0] for c in S), min(c[1] for c in S), max(c[1] for c in S); rim = [c for c in S if c[0] in (x0, x1) or c[1] in (y0, y1)] or list(S)
    a = far([min(rim, key=lambda c: (c[1], c[0]))]); e = max((c for c in rim if c in a), key=a.get); b = far([e]); s = max((c for c in rim if c in b), key=b.get); head, tail = sorted((e, s), key=lambda c: (c[1], c[0])); D = far([c for c in rim if abs(c[0] - head[0]) + abs(c[1] - head[1]) <= 3]); out = {}
    if len(S) / max(max(D.values()), 1) > 7.0: return {c: (0.0, 0.0) for c in S}      # wide water (the sea at the beach) has waves, no current
    for c in S:
        v = [0.0, 0.0]
        for i in range(-3, 4):
            for j in range(-3, 4):
                q = (c[0] + i, c[1] + j)
                if q in D and c in D: k = D[q] - D[c]; v[0] += k * i; v[1] += k * j
        L = math.hypot(*v); out[c] = (v[0] / L, v[1] / L) if L > .01 else (0.0, 0.0)
    for _ in range(3):                                   # soft bends
        out = {c: tuple(sum(out[q][i] for q in N(c) + [c, c]) / (len(N(c)) + 2) for i in (0, 1)) for c in S}
    return out
def brook(P, S, z):
    F = current(S)
    def uv(px, py):                                      # corner of a quad: mean of the cells round it; godot/flow.gd reads UV * 2 - 1 = direction on the map
        L = [F[q] for q in {(math.floor((px + a) / 16), math.floor((-py + b) / 16)) for a in (-.1, .1) for b in (-.1, .1)} if q in F] or [(0, 0)]; return (.5 + .5 * sum(q[0] for q in L) / len(L), .5 - .5 * sum(q[1] for q in L) / len(L))
    s = own(P, "flow_brook", lambda: material("flow_brook", Paint(4, 4, (40, 110, 160), 16, .06, 99).c, .1))
    for x, y in S:
        for i in range(2):
            for j in range(2): a, b, h = 16 * x + 8 * i, -16 * y - 16 + 8 * j, 8; P.face([V3((a, b, z)), V3((a + h, b, z)), V3((a + h, b + h, z)), V3((a, b + h, z))], [uv(a, b), uv(a + h, b), uv(a + h, b + h), uv(a, b + h)], s)

def sand_mat(P):
    def make():
        S = 128; p = Paint(S, S, (214, 188, 122), 8, .0, 81); t = tilenoise(p.x, p.y, S); rip = np.sin((p.x * 2 + p.y) * tau / 128 * 9 + 2.2 * t(24, 41) + 1.2 * t(9, 42)); p.c *= (1 + .07 * t(20, 43) + .05 * t(4, 44) + .05 * t(.8, 45) + .035 * rip)[..., None]; r = np.random.default_rng(6)
        def many(n, r0, r1, col, op):
            for _ in range(n):
                x, y = r.uniform(0, S, 2); q = r.uniform(r0, r1)
                for a in (-S, 0, S):
                    for b in (-S, 0, S):
                        if -4 < x + a < S + 4 and -4 < y + b < S + 4: dab(p, x + a, y + b, q, col, op)
        many(420, .15, .38, (156, 124, 72), .7); many(300, .15, .4, (244, 226, 176), .8); many(26, .5, 1.0, (232, 214, 190), .85); return material("beach_sand", p.c, .97, normal=(rip * .5 + t(4, 44) * .6 + t(.8, 45) * .3) * 1.3)
    return own(P, "beach_sand", make)
def shore(P, sand, water, z_of, level):
    """the beach runs down into the sea: a strip that sinks 14 units wide from the sand to below the water"""
    s = sand_mat(P); key = {}
    E = [(c, d) for c in sand for d in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (c[0] + d[0], c[1] + d[1]) in water]
    for (x, y), (dx, dy) in E:
        for q in (((x + (dx > 0), y), (x + (dx > 0), y + 1)) if dx else ((x, y + (dy > 0)), (x + 1, y + (dy > 0)))): key[q] = key.get(q, V3((0, 0, 0))) + V3((dx, -dy, 0))
    for (x, y), (dx, dy) in E:
        a, b = ((x + (dx > 0), y), (x + (dx > 0), y + 1)) if dx else ((x, y + (dy > 0)), (x + 1, y + (dy > 0))); z = z_of((x, y)); rows = []
        for w, sink in ((0, 0), (5, .5), (11, 2.2), (20, 7), (30, 14)):
            row = []
            for i in range(5):
                f = i / 4; n = (key[a] if f == 0 else key[b] if f == 1 else V3((dx, -dy, 0))); n = V3((max(-1, min(1, n.x)), max(-1, min(1, n.y)), 0)); p = V3((16 * (a[0] + (b[0] - a[0]) * f), -16 * (a[1] + (b[1] - a[1]) * f), z - sink)) + n * w; p.z += .25 * hump(p.x, p.y) * (w > 0); row.append(p)
            rows.append(row)
        nn = (rows[0][1] - rows[0][0]).cross(rows[1][0] - rows[0][0]); P.grid(rows, [[(p.x / 128, p.y / 128) for p in q] for q in rows], s, nn.z < 0)
def step_logs(P, edges):
    """logs on the edge of a step in the path: [(a, b, z)]"""
    s = own(P, "bridge_log", lambda: G.wood("bridge_log", (176, 122, 52), 3, 61, 512, .8, 1.1))
    for a, b, z in edges:
        d = (b - a).normalized(); n = V3((d.y, -d.x, 0)); q = rng.uniform(0, 1); P.tube([a + d * .6 + n * .4 + V3((0, 0, z - 1.6)), a.lerp(b, .5) + n * .5 + V3((0, 0, z - 1.5)), b - d * .6 + n * .4 + V3((0, 0, z - 1.6))], [2.3, 2.45, 2.3], s, 10, vlen=32)
def lake(P, S, z):            # the royal blue of moat, pond and the sea of Ryuma
    s = own(P, "flow_moat", plainwater)
    for x, y in S: a, b, h = 16 * x, -16 * y - 16, 16; P.face([V3((a, b, z)), V3((a + h, b, z)), V3((a + h, b + h, z)), V3((a, b + h, z))], [(0, 0), (1, 0), (1, 1), (0, 1)], s)
def swamp(P, S, z):           # dull green water with blue glints (433, 431, 432)
    s = own(P, "flow_swamp", lambda: material("flow_swamp", Paint(4, 4, (38, 66, 52), 16, .06, 99).c, .2))
    for x, y in S: a, b, h = 16 * x, -16 * y - 16, 16; P.face([V3((a, b, z)), V3((a + h, b, z)), V3((a + h, b + h, z)), V3((a, b + h, z))], [(0, 0), (1, 0), (1, 1), (0, 1)], s)
