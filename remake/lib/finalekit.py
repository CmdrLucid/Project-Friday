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
def sand(P):       # the top of the platform: warm slabs of 32 with worn joints
    def make():
        S, px = 128, 5; p = Paint(S, S, (178, 132, 70), px, .0, 901); X, Y = p.x, p.y; t = tilenoise(X, Y, S); row = np.floor(Y / 32); x = X + (row % 2) * 16; r = np.modf(np.abs(np.sin(np.floor(x / 32) % 4 * 12.9 + row * 78.2) * 43758.5))[0]
        e = np.minimum(np.minimum(x % 32, 32 - x % 32), np.minimum(Y % 32, 32 - Y % 32)); body = np.clip((e - .35) / .9, 0, 1); p.c *= (.86 + .26 * r + .10 * t(23, 1) + .06 * t(5, 2) + .05 * t(1.2, 3))[..., None]
        p.c = lay(p.c, .35 * np.clip(t(31, 4) * 1.6 - .2, 0, 1), (206, 164, 92)); p.c = lay(p.c, (1 - body) * .8, (92, 58, 28)); return G.material("fin_sand", np.clip(p.c, 0, 255), .75, normal=body * .8 + .12 * t(2, 5))
    return own(P, "fin_sand", make)
def blocks(P, k=0):       # courses of teal blocks, darker the deeper
    def make():
        S, px = 64, 9; p = Paint(S, S, (34, 78, 92), px, .0, 911 + k); X, Y = p.x, p.y; t = tilenoise(X, Y, S); row = np.floor(Y / 16); x = X + (row % 2) * 8; r = np.modf(np.abs(np.sin((np.floor(x / 16) % 4) * 12.9 + row * 78.2) * 43758.5))[0]
        e = np.minimum(np.minimum(x % 16, 16 - x % 16), np.minimum(Y % 16, 16 - Y % 16)); body = np.clip(e / 2.2, 0, 1) ** .6; p.c *= (.70 + .45 * r + .12 * t(9, 1) + .07 * t(1.1, 2))[..., None]
        p.c = lay(p.c, .30 * np.clip(t(17, 4) * 1.5, 0, 1), (54, 116, 120)); p.c = lay(p.c, 1 - body, (6, 14, 20)); p.c *= (1.0, .52, .22)[k]; return G.material("fin_block%d" % k, np.clip(p.c, 0, 255), .6, normal=body * 1.6 + .15 * t(2, 3))
    return own(P, "fin_block%d" % k, make)
rim = lambda P: plain(P, "fin_rim", (120, 78, 38), .7, 0, .14, 921)
gold = lambda P: plain(P, "fin_gold", (236, 178, 40), .28, .6, .10, 922)
gold2 = lambda P: plain(P, "fin_gold2", (196, 132, 24), .35, .55, .10, 923)
teal = lambda P: plain(P, "fin_teal", (22, 52, 56), .5, 0, .10, 924)
iron = lambda P: plain(P, "fin_iron", (44, 74, 124), .35, .4, .06, 925)
def slate(P):
    def make():
        S, px = 64, 8; p = Paint(S, S, (58, 98, 84), px, .0, 931); X, Y = p.x, p.y; t = tilenoise(X, Y, S); m = np.clip(t(7, 1) * 1.4 + t(2.4, 2) * .8, -1, 1); p.c *= (1 + .22 * m + .10 * t(.9, 3))[..., None]; p.c = lay(p.c, .5 * np.clip(t(13, 4) * 1.6 - .2, 0, 1), (38, 70, 70))
        return G.material("fin_slate", np.clip(p.c, 0, 255), .65, normal=.5 * m + .2 * t(1, 5))
    return own(P, "fin_slate", make)
def tower(P, x0, y0, x1, y1, z, deep, seed=1):
    """a block of masonry: sandstone on top, a moulded rim, courses of blocks that stand out a little one from the other; x east, y south, in units"""
    g = np.random.default_rng(seed); P.face([V3((x0, -y1, z)), V3((x1, -y1, z)), V3((x1, -y0, z)), V3((x0, -y0, z))], [(u / 128, v / 128) for u, v in ((x0, -y1), (x1, -y1), (x1, -y0), (x0, -y0))], sand(P))
    for a, b, c, d in ((x0 - 1.2, x1 + 1.2, -y0 - 2.2, -y0 + 1.2), (x0 - 1.2, x1 + 1.2, -y1 - 1.2, -y1 + 2.2), (x0 - 1.2, x0 + 2.2, -y1, -y0), (x1 - 2.2, x1 + 1.2, -y1, -y0)): P.box(a, b, c, d, z - 5.5, z + .9, .9, rim(P), "x", 32)
    P.box(x0 + 1.4, x1 - 1.4, -y1 + 1.4, -y0 - 1.4, deep, z - 3, .1, blocks(P, 2), "x", 64); w = z - 5.5; i = 0
    while w > deep:
        q = float(g.uniform(-.7, .9)); s = blocks(P, 0 if w > z - 64 else 1 if w > z - 128 else 2)
        for M, L in ((Matrix.Translation((x0 - q, -y1 - q, 0)), x1 - x0 + 2 * q), (Matrix.Translation((x1 + q, -y1 - q, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z"), y1 - y0 + 2 * q), (Matrix.Translation((x1 + q, -y0 + q, 0)) @ Matrix.Rotation(math.pi, 4, "Z"), x1 - x0 + 2 * q), (Matrix.Translation((x0 - q, -y0 + q, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "Z"), y1 - y0 + 2 * q)):
            v = (i % 4) * 16; P.face([M @ V3((0, 0, w - 16)), M @ V3((L, 0, w - 16)), M @ V3((L, 0, w)), M @ V3((0, 0, w))], [(0, (48 - v) / 64), (L / 64, (48 - v) / 64), (L / 64, (64 - v) / 64), (0, (64 - v) / 64)], s)
        w -= 16; i += 1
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
def pillar(P, z0, z1, r=4.2):
    """the slim pillar of the glass hall: shaft with flutes, a cup of leaves at the foot of every storey"""
    s = light(P, "fin_pillar", (70, 130, 214), .28, .2); h = light(P, "fin_pillar_hi", (150, 200, 250), .5, .15); d = teal(P); P.rings([((0, 0, z), q, None) for q, z in ((r, z0), (r, z1))], s, 24)
    for k in range(6): a = tau * k / 6; P.tube([V3((r * math.cos(a), r * math.sin(a), z)) for z in (z0, z1)], .7, h, 6)
def foot(P, z=0.0):
    b = light(P, "fin_pillar", (70, 130, 214), .28, .2); h = light(P, "fin_pillar_hi", (150, 200, 250), .5, .15); P.rings([((0, 0, z + w), q, None) for q, w in ((4.2, -34), (7.4, -30), (5.0, -24), (5.6, -16), (10.4, -5), (11.6, -2.4), (11.6, 0), (4.0, 0))], b, 28)
    for k in range(8): a = tau * k / 8; P.tube([V3((q * math.cos(a), q * math.sin(a), z + w)) for q, w in ((5.2, -22), (6.4, -14), (10.6, -6), (13.2, -5.4), (12.6, -9))], [.9, 1.2, 1.2, .9, .4], h, 7)
    P.box(-12.5, 12.5, -12.5, 12.5, z - .4, z + 1.6, .5, h, "x", 16); P.box(-10.5, 10.5, -10.5, 10.5, z + 1.4, z + 2.6, .5, b, "x", 16)
def curl(P, x, y, z, r, turn):
    m = iron(P); T = [(2.6 * tau * i / 34, i / 34) for i in range(35)]; P.tube([V3((x, y + turn * (r * (1 - u) ** .85) * math.cos(a + 2.2), z + (r * (1 - u) ** .85) * math.sin(a + 2.2))) for a, u in T], [1.05 - .45 * u for a, u in T], m, 6); P.blob(V3((x, y, z)), 1.5, m, n=10, m=6)
