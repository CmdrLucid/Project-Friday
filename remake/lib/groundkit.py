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
def rock_mat(P):
    def make():
        S = 128; p = Paint(S, S, (176, 128, 66), 8, .0, 71); t = tilenoise(p.x, p.y, S); f = 1 + .16 * t(22, 21) + .13 * t(8, 22) + .10 * t(2.6, 23) + .06 * t(1, 24); p.c *= f[..., None]
        m = np.clip(t(16, 25) * .9 + t(5, 26) * .5 - .12, 0, 1)[..., None] * .55; p.c = p.c * (1 - m) + np.array((112, 100, 48), float) * m; m = np.clip(t(11, 27) + t(3.4, 28) * .5 - .35, 0, 1)[..., None] * .6; p.c = p.c * (1 - m) + np.array((226, 178, 104), float) * m
        cr = np.exp(-(np.abs(t(9, 29) + .35 * t(3, 30)) / .035) ** 2); p.c = p.c * (1 - .55 * cr[..., None]) + np.array((84, 58, 28), float) * .55 * cr[..., None]; return material("route_rock", p.c, .96, normal=(t(8, 22) * 1.2 + t(2.6, 23) * .8 + t(1, 24) * .3 - cr * 1.2) * 3.0)
    return own(P, "route_rock", make)
def hump(x, y, z=0.0):         # uneven surface from the place alone: neighbours fit together
    return .5 * math.sin(x * .19 + 1.3 * math.sin(y * .11 + z * .07)) + .32 * math.sin(y * .23 + 1.1 * math.sin(x * .17 + z * .13) + 1.7) + .18 * math.sin((x + y) * .41 + z * .35)
def wall_faces(P, edges, slot, bulge=1.6, step=4.0, lip=0.0):
    """steep faces where the ground falls: edges = [(a, b, z top, z foot)] with the LOWER side on the right hand of a -> b.  Corners are shared, so the wall is closed"""
    key = lambda p: (round(p.x), round(p.y)); N = {}
    for a, b, zt, zf in edges:
        d = (b - a).normalized(); n = V3((d.y, -d.x, 0))
        for q in (a, b): N[key(q)] = N.get(key(q), V3((0, 0, 0))) + n
    for a, b, zt, zf in edges:
        d = (b - a).normalized(); n = V3((d.y, -d.x, 0)); m = max(2, round((b - a).length / step)); k = max(2, round((zt - zf) / 5.0)); rows = []; uv = []
        for j in range(k + 1):
            t = j / k; z = zf + (zt - zf) * t; row = []
            for i in range(m + 1):
                p = a.lerp(b, i / m); o = N[key(p)].normalized() if i in (0, m) and N[key(p)].length > .1 else n; w = 1 if 0 < j < k else (.25 if j == k else .8); g = (1 - t) * 1.8 + bulge * (.55 + .9 * hump(p.x, p.y, z * 1.7)) * w + lip; row.append(V3((p.x, p.y, z)) + o * g)
            rows.append(row); uv.append([((p.x + p.y) / 128, p.z / 128) for p in row])
        P.grid(rows, uv, slot)
def rocks(P, S, top, base, g_slot, r_slot, step=4, ramp=7.0, rough=1.0):
    """rock over the cells S: a relief on a grid of `step`; at its rim it starts at the height of the ground beside it (base(cell) -> units), inside it reaches top[cell]; flat places on top get grass"""
    n = 16 // step; R = int(math.ceil(ramp / step)); pts = {}; free = lambda c: c not in S
    def cell_of(i, j): return [(math.floor((i + a) / n), math.floor((j + b) / n)) for a in (-.5, .5) for b in (-.5, .5)]
    grid = {(i, j) for x, y in S for i in range(x * n, x * n + n + 1) for j in range(y * n, y * n + n + 1)}; rim = {q for q in grid if any(free(c) for c in cell_of(*q))}
    dist = {q: 0.0 for q in rim}; front = list(rim)
    for k in range(1, R + 6):
        new = []
        for i, j in front:
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (i + a, j + b)
                if q in grid and q not in dist: dist[q] = k * step; new.append(q)
        front = new
    low = {}
    for q in rim: low[q] = min(base(c) for c in cell_of(*q) if free(c))
    for (i, j) in grid:
        x, y = i * step, j * step; C = [c for c in cell_of(i, j) if c in S]; h = sum(top[c] for c in C) / len(C)
        if (i, j) in rim: z = low[(i, j)] - .6; d = 0
        else:
            d = dist.get((i, j), 99); near = min((abs(a) + abs(b), low[(i + a, j + b)]) for a in range(-R - 5, R + 6) for b in range(-R - 5, R + 6) if (i + a, j + b) in low)[1] if d < ramp + 2 * step else h
            t = min(1, d / ramp); t = t ** .62; z = near + (h - near) * t + rough * min(1, max(.3, (h - near) / 30)) * (2.2 * hump(x * .8, y * .8) + .9 * hump(x * 2.1 + 40, y * 2.1)) * min(1, d / 6)
            x += rough * 1.3 * hump(y * 1.9, x * 1.3 + 9); y += rough * 1.3 * hump(x * 1.7 + 21, y * 2.1)
        pts[(i, j)] = V3((x, -y, z))
    for x, y in S:
        for i in range(x * n, x * n + n):
            for j in range(y * n, y * n + n):
                a, b, c, d = pts[(i, j)], pts[(i, j + 1)], pts[(i + 1, j + 1)], pts[(i + 1, j)]; tri = ((a, b, c), (a, c, d)) if (i + j) % 2 else ((a, b, d), (b, c, d))
                for F in tri: nn = (F[1] - F[0]).cross(F[2] - F[0]).normalized(); flat = nn.z > .80; P.face(list(F), [(q.x / 128, q.y / 128) for q in F], g_slot if flat and max(dist.get(k, 0) for k in ((i, j), (i + 1, j + 1))) > ramp else r_slot)
def brook(P, S, z):
    s = own(P, "flow_brook", lambda: material("flow_brook", Paint(4, 4, (40, 110, 160), 16, .06, 99).c, .1))
    for x, y in S:
        for i in range(2):
            for j in range(2): a, b, h = 16 * x + 8 * i, -16 * y - 16 + 8 * j, 8; P.face([V3((a, b, z)), V3((a + h, b, z)), V3((a + h, b + h, z)), V3((a, b + h, z))], [(0, 0), (1, 0), (1, 1), (0, 1)], s)
