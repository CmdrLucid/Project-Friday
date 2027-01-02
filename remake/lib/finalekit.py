"""finalekit.py - materials and pieces for the last rooms (111 .. 114, 421), after their drawings: sandstone over courses of dark teal blocks, tiles of glass that glow, blue pillars, the stairway of green slate with curls of iron, heaps of gold."""
import math
import numpy as np
from mathutils import Matrix, Vector as V3
import gameprop as G
from gameprop import Paint
from groundkit import tilenoise
from joinery import own, plain
tau = math.tau
def lay(c, m, q): m = np.clip(m, 0, 1)[..., None]; return c * (1 - m) + np.array(q, float) * m
def light(P, name, col, k, rough=.2):
    def make():
        m = G.material(name, np.ones((8, 8, 3)) * np.array(col, float), rough); b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Emission Color"].default_value = (*[(c / 255) ** 2.2 for c in col], 1); b.inputs["Emission Strength"].default_value = k; return m
    return own(P, name, make)
# colours measured on the originals of 111 .. 114 (2027-01-02, user: 'farblich passt der Palast ueberhaupt noch nicht'): top (144, 108, 36) with violet grains (144, 108, 180), stones olive brown (72, 72, 36) under the rim, then slate blue (36, 36, 72), then nearly black green (0, 36, 36)
def sand(P):       # the top of the platform: ONE even sheet of brown sandstone with fine violet grains, no slabs
    def make():
        S, px = 128, 6; p = Paint(S, S, (142, 108, 54), px, .0, 901); X, Y = p.x, p.y; t = tilenoise(X, Y, S); p.c *= (1 + .10 * t(37, 1) + .07 * t(9, 2) + .05 * t(1.4, 3))[..., None]
        g = np.clip(t(1.1, 7) * 2.2 - .9, 0, 1); p.c = lay(p.c, .7 * g, (140, 106, 158)); q = np.clip(t(1.3, 9) * 2.2 - 1.0, 0, 1); p.c = lay(p.c, .5 * q, (84, 62, 26)); return G.material("fin_sand", np.clip(p.c, 0, 255), .8, normal=.35 * t(2.2, 5) - .6 * q)
    return own(P, "fin_sand", make)
STONE = ((96, 84, 62), (24, 48, 70), (14, 42, 58))
def blocks(P, k=0):       # courses of stones: brown under the rim, slate blue below it, lost in the dark at the foot
    def make():
        S, px = 64, 9; p = Paint(S, S, STONE[k], px, .0, 911 + k); X, Y = p.x, p.y; t = tilenoise(X, Y, S); row = np.floor(Y / 16); x = X + (row % 2) * 8; r = np.modf(np.abs(np.sin((np.floor(x / 16) % 4) * 12.9 + row * 78.2) * 43758.5))[0]
        e = np.minimum(np.minimum(x % 16, 16 - x % 16), np.minimum(Y % 16, 16 - Y % 16)); body = np.clip(e / 2.6, 0, 1) ** .6; p.c *= (.78 + .36 * r + .12 * t(9, 1) + .07 * t(1.1, 2))[..., None]
        p.c = lay(p.c, 1 - body, (4, 10, 14)); return G.material("fin_block%d" % k, np.clip(p.c, 0, 255), .7, normal=body * 1.6 + .15 * t(2, 3))
    return own(P, "fin_block%d" % k, make)
stone = lambda P, k: plain(P, "fin_stone%d" % k, STONE[k], .7, 0, .16, 927 + k)       # one single stone of a course
deep_ = lambda P: light(P, "fin_deep", (1, 1, 2), 0, 1.0)                     # the ground far below: black in the original
rim = lambda P: plain(P, "fin_rim", (164, 130, 74), .7, 0, .12, 921)
gold = lambda P: plain(P, "fin_gold", (236, 178, 40), .28, .6, .10, 922)
gold2 = lambda P: plain(P, "fin_gold2", (196, 132, 24), .35, .55, .10, 923)
teal = lambda P: plain(P, "fin_teal", (22, 52, 56), .5, 0, .10, 924)
iron = lambda P: plain(P, "fin_iron", (44, 74, 124), .35, .4, .06, 925)
def slate(P):
    def make():
        S, px = 64, 8; p = Paint(S, S, (58, 98, 84), px, .0, 931); X, Y = p.x, p.y; t = tilenoise(X, Y, S); m = np.clip(t(7, 1) * 1.4 + t(2.4, 2) * .8, -1, 1); p.c *= (1 + .22 * m + .10 * t(.9, 3))[..., None]; p.c = lay(p.c, .5 * np.clip(t(13, 4) * 1.6 - .2, 0, 1), (38, 70, 70))
        return G.material("fin_slate", np.clip(p.c, 0, 255), .65, normal=.5 * m + .2 * t(1, 5))
    return own(P, "fin_slate", make)
def tower(P, x0, y0, x1, y1, z, deep, seed=1, bites=()):
    """a block of masonry: sandstone on top, a moulded rim, courses of single rounded stones (drawing of 111 .. 113), masonry lost in the dark below; x east, y south, in units.  bites: [(x, y, half width along x, along y)] = pieces broken out of the edge (113)"""
    g = np.random.default_rng(seed); W = [(float(a), float(b), float(c)) for a, b, c in g.uniform(0, tau, (5, 3))]
    def hole(x, y):       # > 0 inside a broken piece: how far in
        v = -99.
        for X, Y, a, b in bites: q = math.atan2((y - Y) / b, (x - X) / a); v = max(v, (1 + .13 * math.sin(3 * q + W[0][0]) + .10 * math.sin(7 * q + W[1][0]) + .06 * math.sin(13 * q + W[2][0]) - math.hypot((x - X) / a, (y - Y) / b)) * min(a, b))
        return v
    def top(x, y): v = hole(x, y); return z if v <= 0 else z - min(3.5 + .75 * v + 2.2 * math.sin(x * .9 + 1.7 * math.sin(y * .7)) * math.cos(y * .8), 15.)
    flat, rock = sand(P), stone(P, 1)
    def quad(a, b, c, d):
        q = [V3((x, -y, top(x, y))) for x, y in ((a, d), (c, d), (c, b), (a, b))]; low = any(hole(v.x, -v.y) > 0 for v in q)
        for t in ((0, 1, 2), (0, 2, 3)) if low else ((0, 1, 2, 3),): P.face([q[i] for i in t], [(q[i].x / 128, q[i].y / 128) for i in t], rock if low else flat)
    if not bites: quad(x0, y0, x1, y1)
    else:
        for a in range(x0, x1, 16):
            for b in range(y0, y1, 16):
                n = 8 if any(hole(a + i * 4, b + j * 4) > -4 for i in range(5) for j in range(5)) else 1; w = 16 / n
                for i in range(n):
                    for j in range(n): quad(a + i * w, b + j * w, a + i * w + w, b + j * w + w)
    S = ((lambda u, o: (x0 + u, y1 + o), x1 - x0), (lambda u, o: (x1 + o, y1 - u), y1 - y0), (lambda u, o: (x1 - u, y0 - o), x1 - x0), (lambda u, o: (x0 - o, y0 + u), y1 - y0))      # south east north west: along the side, outwards
    def block(f, a, b, o, zb, zt, r, m):
        p, q = f(a, o), f(b, -9.0); P.box(min(p[0], q[0]), max(p[0], q[0]), -max(p[1], q[1]), -min(p[1], q[1]), zb, zt, r, m, "x", 16)
    for f, L in S:
        u = -1.2
        while u < L + 1.1:       # the rim, in pieces where something is broken out
            e = min(u + (8.0 if bites else 9999.), L + 1.2)
            if hole(*f((u + e) / 2, 0)) < -1: p, q = f(u, 1.2), f(e, -2.2); P.box(min(p[0], q[0]), max(p[0], q[0]), -max(p[1], q[1]), -min(p[1], q[1]), z - 5.5, z + .9, .9 if not bites else .3, rim(P), "x", 32)
            u = e
        for c in range(6):       # the upper courses stone by stone, each a little different
            zt = z - 5.5 - c * 16; k = 0 if c < 1 else 1 if c < 4 else 2; u = -8.0 * (c % 2)
            while u < L:
                a, e = max(u, 0) + .5, min(u + 16, L) - .5; u += 16
                if e - a < 3 or c == 0 and hole(*f((a + e) / 2, 0)) > -5 or zt - 16 < deep: continue
                block(f, a, e, float(g.uniform(.2, 1.7)) + (1.2 if c == 0 else 0), zt - 15.4, zt - .5, 2.0, stone(P, k))
        if bites:
            for i in range(int(L // 4)):       # behind a broken piece the wall is closed up to the break
                p, q = f(i * 4, -.5), f(i * 4 + 4, -.5); h = [top(*p), top(*q)]
                if min(h) < z: P.face([V3((p[0], -p[1], z - 24)), V3((q[0], -q[1], z - 24)), V3((q[0], -q[1], h[1])), V3((p[0], -p[1], h[0]))], [(0, 0), (.1, 0), (.1, .3), (0, .3)], rock)
    P.box(x0 + .1, x1 - .1, -y1 + .1, -y0 - .1, deep, z - 20, .1, blocks(P, 2), "x", 64); w = z - 101.5; i = 0
    while w > deep:
        s = blocks(P, 2)
        for M, l in ((Matrix.Translation((x0, -y1, 0)), x1 - x0), (Matrix.Translation((x1, -y1, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z"), y1 - y0), (Matrix.Translation((x1, -y0, 0)) @ Matrix.Rotation(math.pi, 4, "Z"), x1 - x0), (Matrix.Translation((x0, -y0, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "Z"), y1 - y0)):
            v = (i % 4) * 16; P.face([M @ V3((0, 0, w - 16)), M @ V3((l, 0, w - 16)), M @ V3((l, 0, w)), M @ V3((0, 0, w))], [(0, (48 - v) / 64), (l / 64, (48 - v) / 64), (l / 64, (64 - v) / 64), (0, (64 - v) / 64)], s)
        w -= 16; i += 1
def post(P, x, y, z, deep, seed=1, dark=False):
    """one of the slim pillars round the platform: a cap of sandstone one field wide, a neck, then one rounded stone on the other; dark = far away, without light"""
    g = np.random.default_rng(seed); b = lambda h, lo, hi, r, m: P.box(x - h, x + h, -y - h, -y + h, lo, hi, r, m, "x", 16); k = 2 if dark else 0
    b(8.2, z - 7, z, 1.2, stone(P, 2) if dark else rim(P)); b(5.6, z, z + .5, .2, stone(P, 2) if dark else sand(P)); b(7.0, z - 12, z - 6.5, 1.4, stone(P, k)); b(5.8, z - 19, z - 11, 1.2, stone(P, k)); w = z - 18.5; i = 0
    while w > deep: h = float(g.uniform(9, 15)); b(float(g.uniform(6.4, 8.0)), w - h, w - .3, 1.8, stone(P, 2 if dark or w < z - 75 else 1)); w -= h; i += 1
def cracks(P, x, y, way, seed, n=7, wide=30, far=7):
    """cracks in the top, from a broken edge at (x, y) inwards; way = (dx, dy) in units of the map, z = 0 of the piece's top given by P.top"""
    g = np.random.default_rng(seed); k = light(P, "fin_crack", (22, 12, 8), 0, .9); d = V3((way[0], -way[1], 0)); s_ = V3((-d.y, d.x, 0))
    for i in range(n):
        o = (i / (n - 1) - .5) * 2; p = V3((x, -y, P.top + .2)) + s_ * o * wide + d * float(g.uniform(0, 6)); v = (d + s_ * o * .7).normalized(); wd = float(g.uniform(.5, 1.0))
        for _ in range(int(g.integers(3, far))):
            r = float(g.uniform(-.8, .8)); q = p + (v + s_ * r).normalized() * float(g.uniform(3, 7)); s = V3((0, 0, 1)).cross((q - p).normalized()); e = wd * .7; P.face([p - s * wd, q - s * e, q + s * e, p + s * wd], [(0, 0), (1, 0), (1, 1), (0, 1)], k); p, wd = q, e
def coins(P):
    def make():
        S, px = 32, 12; p = Paint(S, S, (150, 98, 16), px, .0, 941); g = np.random.default_rng(5); X, Y = p.x, p.y; h = np.zeros_like(X); c = p.c.copy()
        for i in range(240):
            x, y, r = g.uniform(0, S), g.uniform(0, S), g.uniform(1.5, 2.4); dx, dy = (X - x + S / 2) % S - S / 2, (Y - y + S / 2) % S - S / 2; d = np.hypot(dx, dy * g.uniform(1.0, 1.7)); m = np.clip((r - d) * 6, 0, 1); e = np.clip(1 - np.abs(d - r * .78) * 5, 0, 1); k = g.uniform(.72, 1.18); q = np.array((240., 182, 46)) * k
            c = c * (1 - m[..., None]) + (q * (1 - .35 * e[..., None]) + np.clip((-dx + dy) / r, -1, 1)[..., None] * 26) * m[..., None]; h = h * (1 - m) + (g.uniform(.3, 1) + .3 * e) * m
        return G.material("fin_coins", np.clip(c, 0, 255), .30, normal=h * 1.2)
    return own(P, "fin_coins", make)
def heap(P, seed, wide, high):
    """a heap of coins with jewels, cups and a chest's worth of rings"""
    g = np.random.default_rng(seed); at = lambda a, r: V3((wide * r * math.cos(a), wide * r * math.sin(a) * .8, high * max(0.0, 1 - r) ** .8 + .4))
    R = [[V3((wide * r * math.cos(tau * k / 40) * (1 + .10 * math.sin(3 * tau * k / 40 + seed)), wide * r * .8 * math.sin(tau * k / 40) * (1 + .08 * math.sin(5 * tau * k / 40)), high * max(0., 1 - r) ** .8 + .7 * math.sin(k * 1.7 + r * 9))) for k in range(41)] for r in (1.06, .9, .74, .58, .42, .26, .12, .01)]
    P.grid(R, [[(q.x / 32, q.y / 32) for q in row] for row in R], coins(P))
    for i in range(230):
        a, r = g.uniform(0, tau), math.sqrt(g.uniform(0, 1.05)); c = at(a, r); n = (V3((math.cos(a) * .7, math.sin(a) * .7, 1)) + V3(g.uniform(-.7, .7, 3))).normalized(); u = n.orthogonal().normalized(); w = n.cross(u); q = g.uniform(1.5, 2.6)
        ring = lambda h, k: [c + n * h + (u * math.cos(tau * j / 9) + w * math.sin(tau * j / 9)) * q * k for j in range(9)]; m = gold(P) if i % 3 else gold2(P); A, B = ring(0, 1), ring(.5, 1); P.face(B, [(.5 + .4 * math.cos(tau * j / 9), .5 + .4 * math.sin(tau * j / 9)) for j in range(9)], m)
        for j in range(9): P.face([A[j], A[(j + 1) % 9], B[(j + 1) % 9], B[j]], [(0, 0), (1, 0), (1, 1), (0, 1)], m)
    import palacekit as PK
    for i, col in enumerate(("ruby", "emerald", "sapphire", "amethyst", "topaz")):
        for _ in range(5):
            c = at(g.uniform(0, tau), math.sqrt(g.uniform(0, .9))); q = g.uniform(2.0, 3.6); n = (V3((c.x / wide, c.y / wide, .9)) + V3(g.uniform(-.4, .4, 3))).normalized(); u = n.orthogonal().normalized(); w = n.cross(u); PK.stone_at(P, lambda a, o, v, c=c, n=n, u=u, w=w: c + u * a + w * v + n * (o + .4), q, col)
    for _ in range(3):
        c = at(g.uniform(0, tau), g.uniform(.2, .8)); P.rings([((c.x, c.y, c.z + h), r, None) for r, h in ((2.4, 0), (2.2, .6), (.7, 1.2), (.7, 4.2), (2.2, 5.2), (3.2, 7.6), (3.3, 9.4), (2.9, 9.4), (2.2, 6.2))], gold(P), 16)
# 114 in the colours of its drawing: blue (0, 72, 144), light blue (72, 144, 216), violet (144, 72, 252), green (108, 180, 144), pale yellow (252, 252, 144), ground (0, 36, 36)
blue = lambda P: light(P, "fin_blue", (16, 74, 150), .22, .18)
sky = lambda P: light(P, "fin_sky", (84, 152, 220), .40, .15)
violet = lambda P: light(P, "fin_violet", (136, 78, 244), .45, .2)
pale = lambda P: light(P, "fin_pale", (250, 238, 110), .55, .1)
def pillar(P, z0, z1, r=5.0):
    """the slim pillar of the glass hall: a round blue shaft, lines of violet, light blue and pale yellow run up it"""
    P.rings([((0, 0, z), q, None) for q, z in ((r, z0), (r, z1))], blue(P), 28)
    for k in range(12): a = tau * k / 12; P.tube([V3((r * math.cos(a), r * math.sin(a), z)) for z in (z0, z1)], (.55, .62, .5)[(0, 1, 2, 1)[k % 4]], (violet, sky, pale)[(0, 1, 2, 1)[k % 4]](P), 6)
def foot(P, z=0.0):
    """the cup that carries a plate of the path: it hangs below the plate (top of the path = z), on the plate lies only a ring of light"""
    b, v, s = blue(P), violet(P), sky(P); P.rings([((0, 0, z + w), q, None) for q, w in ((5.0, -40), (7.0, -38.5), (7.0, -36), (5.6, -34), (6.0, -28), (7.6, -21), (10.6, -14), (11.4, -11.5), (11.4, -8.5), (9.0, -6.5), (9.0, -5))], b, 32)
    for w, q, m, t in ((-37.2, 7.1, v, .8), (-10, 11.5, v, 1.0), (-13.2, 10.9, s, .6), (-8.2, 11.2, pale(P), .5)): P.tube([V3((q * math.cos(tau * i / 32), q * math.sin(tau * i / 32), z + w)) for i in range(33)], t, m, 6)
    for k in range(8): a = tau * k / 8; P.tube([V3((q * math.cos(a), q * math.sin(a), z + w)) for q, w in ((5.9, -33), (6.4, -28), (8.0, -21), (10.9, -14.5))], [.5, 1.0, 1.3, .6], v if k % 2 else s, 7)
    P.tube([V3((5.6 * math.cos(tau * i / 28), 5.6 * math.sin(tau * i / 28), z + 1.3)) for i in range(29)], .7, pale(P), 6)
def curl(P, x, y, z, r, turn):
    m = iron(P); T = [(2.6 * tau * i / 34, i / 34) for i in range(35)]; P.tube([V3((x, y + turn * (r * (1 - u) ** .85) * math.cos(a + 2.2), z + (r * (1 - u) ** .85) * math.sin(a + 2.2))) for a, u in T], [1.05 - .45 * u for a, u in T], m, 6); P.blob(V3((x, y, z)), 1.5, m, n=10, m=6)
