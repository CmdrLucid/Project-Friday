"""palacekit.py - KING NOLE'S PALACE (115 .. 138) and the two halls of the teleporter (170 173): one graphic, tileset 10, palette 31.  Measured on the enlarged picture of 170:
walls of golden brown bricks, every 64 units a round pillar with a red stone every 16, silver skulls on a frame of horns, plates of golden relief in pairs, a cornice of slate;
floor: slates of 8 units, golden diamonds of 16 let into it, a golden border, fields of red bosses (one every 8 units); blue crystal plinths with coloured balls round the plate of 170."""
import math
import numpy as np
from mathutils import Matrix, Vector as V3
import gameprop as G
from gameprop import Paint
from groundkit import tilenoise
from joinery import own, plain
tau = math.tau
def lay(c, m, q): m = np.clip(m, 0, 1)[..., None]; return c * (1 - m) + np.array(q, float) * m
def brick(P):
    def make():
        S, px = 64, 10; p = Paint(S, S, (124, 84, 22), px, .0, 801); X, Y = p.x, p.y; t = tilenoise(X, Y, S); row = np.floor(Y / 4); x = X + (row % 2) * 4 + ((row * 7) % 5) * .3; col = np.floor(x / 8); r = np.modf(np.abs(np.sin((col % 8) * 12.9 + row * 78.2) * 43758.5))[0]; e = np.minimum(np.minimum(x % 8, 8 - x % 8), np.minimum(Y % 4, 4 - Y % 4)); body = np.clip(e / .55, 0, 1)
        p.c = lay(p.c, .8 * np.clip((r - .55) * 3, 0, 1), (172, 126, 34)); p.c = lay(p.c, .8 * np.clip((.35 - r) * 3, 0, 1), (84, 52, 14)); p.c = lay(p.c, .55 * np.clip(t(13, 1) * 1.6 - .2, 0, 1), (66, 92, 18)); p.c *= (1 + .10 * t(3, 2) + .07 * t(.8, 3))[..., None]; p.c = lay(p.c, 1 - body, (26, 20, 8)); return G.material("pal_brick", np.clip(p.c, 0, 255), .7, normal=body * 1.1 + .25 * r + .15 * t(1.5, 4))
    return own(P, "pal_brick", make)
def slate(P):
    def make():
        S, px = 64, 10; p = Paint(S, S, (74, 74, 96), px, .0, 811); X, Y = p.x, p.y; t = tilenoise(X, Y, S); r = np.modf(np.abs(np.sin(np.floor(X / 8) * 12.9 + np.floor(Y / 8) * 78.2) * 43758.5))[0]; e = np.minimum(np.minimum(X % 8, 8 - X % 8), np.minimum(Y % 8, 8 - Y % 8)); body = np.clip((e - .12) / .5, 0, 1)
        p.c *= (.78 + .42 * r)[..., None]; p.c = lay(p.c, .5 * np.clip(t(17, 1) * 1.5 - .1, 0, 1), (62, 82, 40)); p.c *= (1 + .09 * t(3, 2) + .06 * t(.8, 3))[..., None]; p.c = lay(p.c, 1 - body, (20, 22, 22)); return G.material("pal_slate", np.clip(p.c, 0, 255), .5, normal=body * .8 + .2 * r + .2 * t(2, 4))
    return own(P, "pal_slate", make)
def golden(P):   # slates with a golden diamond in diamonds on every 16
    def make():
        S, px = 16, 28; p = Paint(S, S, (58, 60, 70), px, .0, 821); X, Y = p.x, p.y; t = tilenoise(X, Y, S); d = np.maximum(np.abs(X - 8), np.abs(Y - 8)); ring = lambda a, b: ((d > a) & (d < b)).astype(float); m = np.clip(ring(6.6, 7.5) + ring(4.4, 5.3) + ring(2.3, 3.1) + (d < 1.0), 0, 1) * (1 - .0 * d); cut = (np.abs(X - 8) < .35) | (np.abs(Y - 8) < .35); m = m * (1 - .7 * cut * (d > 3.2))
        p.c *= (1 + .1 * t(3, 1) + .06 * t(.8, 2))[..., None]; p.c = lay(p.c, m, (206, 160, 44)); return G.material("pal_golden", np.clip(p.c, 0, 255), .4, normal=m * .7 + .1 * t(1, 3))
    return own(P, "pal_golden", make)
gold = lambda P: plain(P, "pal_gold", (196, 146, 38), .32, .55, .06, 831)
bronze = lambda P: plain(P, "pal_bronze", (142, 96, 26), .42, .45, .10, 832)
stone = lambda P: plain(P, "pal_red", (206, 34, 18), .10, 0, 0, 833)
boss_ = lambda P: plain(P, "pal_boss", (150, 20, 12), .16, .1, .06, 842)
silver = lambda P: plain(P, "pal_silver", (150, 154, 176), .28, .7, .05, 834)
night = lambda P: plain(P, "pal_night", (16, 14, 20), .8, 0, 0, 835)
def cornice(P, k): return plain(P, "pal_cornice%d" % (k % 2), ((70, 72, 84), (54, 60, 58))[k % 2], .7, 0, .12, 836 + k % 2)
def crystal(P):
    def make():
        n = 64; v = np.mgrid[0:n, 0:n][0] / n; c = np.array((36, 72, 190), float) * (1 - v)[..., None] + np.array((120, 166, 236), float) * v[..., None]; m = G.material("pal_crystal", c, .12); b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Emission Color"].default_value = (.05, .14, .55, 1); b.inputs["Emission Strength"].default_value = .55; return m
    return own(P, "pal_crystal", make)
edgewhite = lambda P: plain(P, "pal_white", (222, 230, 242), .25, .1, 0, 841)
BALLS = {"red": (214, 30, 16), "green": (40, 120, 20), "blue": (70, 130, 232), "gold": (198, 146, 34), "grey": (74, 78, 104)}

def pillar(P, M, x, z0, z1, corner=False):
    """a round pillar half sunk into the wall: drum on drum, a red stone in a golden ring on each"""
    b, au, s = bronze(P), gold(P), stone(P); r = 4.3; z = z0; n = 14; k = 0
    while z < z1 - .5:
        h = min(16.0, z1 - z); a_ = [math.pi * i / n for i in range(n + 1)]
        P.grid([[M @ V3((x - q * math.cos(a), .6 - q * math.sin(a), w)) for a in a_] for q, w in ((r - .7, z), (r, z + .9), (r, z + h - .9), (r - .7, z + h))], [[(i / 7, j / 2) for i in range(n + 1)] for j in range(4)], b)
        if h > 9:
            m = z + h / 2; P.blob(M @ V3((x, -r + .5, m)), 1.0, au, (abs(M[0][0]) * 2.1 + abs(M[1][0]) * .8, abs(M[1][0]) * 2.1 + abs(M[0][0]) * .8, 2.5), 14, 9); P.blob(M @ V3((x, -r - .1, m)), 1.0, s, (abs(M[0][0]) * 1.4 + abs(M[1][0]) * .9, abs(M[1][0]) * 1.4 + abs(M[0][0]) * .9, 1.8), 14, 9)
        z += h; k += 1
def plate(P, M, x, z):
    """golden relief, 14 x 11: a frame, a star of leaves"""
    au, n = gold(P), night(P); P.box(x - 7, x + 7, -.5, .4, z - 5.5, z + 5.5, .2, n, "x", 16, M=M)
    for a, b, c, d in ((-7, 7, -5.5, -4.5), (-7, 7, 4.5, 5.5), (-7, -6, -4.5, 4.5), (6, 7, -4.5, 4.5)): P.box(x + a, x + b, -1.3, .2, z + c, z + d, .25, au, "x", 16, M=M)
    for k in range(8): a = tau * k / 8; q = 1.0 if k % 2 == 0 else .82; P.tube([M @ V3((x + 1.0 * math.cos(a), -.8, z + .8 * math.sin(a))), M @ V3((x + 3.4 * q * math.cos(a), -1.2, z + 2.6 * q * math.sin(a))), M @ V3((x + 5.3 * q * math.cos(a), -.7, z + 3.9 * q * math.sin(a)))], [.35, .85, .15], au, 6)
    P.blob(M @ V3((x, -.9, z)), 1.05, au, n=12, m=8)
def skull(P, M, x, z):
    """silver skull before a ring, four horns that run out into balls"""
    s, n = silver(P), night(P); at = lambda a, y, c: M @ V3((x + a, y, z + c)); X = lambda a, b: (abs(M[0][0]) * a + abs(M[1][0]) * b, abs(M[1][0]) * a + abs(M[0][0]) * b)
    P.tube([at(7.6 * math.cos(a), -.7, 7.6 * math.sin(a)) for a in np.linspace(0, tau, 33)[:-1]], .95, s, 8, closed=True)
    for sx in (-1, 1):
        for sz in (-1, 1): P.tube([at(sx * u, -1.0 - .8 * math.sin(math.pi * v), sz * w) for u, w, v in ((5.2, 5.2, 0), (7.4, 8.2, .3), (9.4, 9.8, .6), (11.6, 9.2, 1))], [1.3, 1.1, .8, .5], s, 8); P.blob(at(sx * 11.9, -1.0, sz * 9.0), 1.25, s, n=12, m=8)
    P.blob(at(0, -1.9, 1.3), 1.0, s, (*X(4.3, 3.3), 4.4), 20, 14); P.box(x - 2.4, x + 2.4, -4.2, -.6, z - 5.0, z - 1.6, .8, s, "x", 16, M=M)
    for sx in (-1, 1): P.blob(at(sx * 1.75, -4.55, .7), 1.0, n, (*X(1.15, .8), 1.25), 12, 8)
    P.blob(at(0, -5.05, -1.1), .5, n, n=8, m=6); [P.box(x + q - .15, x + q + .15, -4.35, -4.0, z - 4.7, z - 2.6, .02, n, "x", 16, M=M) for q in (-1.4, -.5, .5, 1.4)]
def dress(P, M, L, z0, z1, u0, holes):
    """what stands and hangs on a wall L long: pillars every 64 of the map (and at its ends), between them plates and skulls by turns"""
    free = lambda x, z, w, h: all(abs(x - m) > (hw + w) / 2 + 3 or z - h / 2 > f + hh + 6 or z + h / 2 < f - 2 for m, f, hw, hh in holes); C = [x for x in np.arange(-(u0 % 64), L + 1, 64) if 20 < x < L - 20 and free(x, (z0 + z1) / 2, 10, z1 - z0)]; E = [4.4] + C + [L - 4.4]
    for x in E: pillar(P, M, x, z0, z1 - 4)
    for k, (a, b) in enumerate(zip(E, E[1:])):
        w = b - a - 10; m = (a + b) / 2; z = z0 + 22; j = k + int(u0 // 64)
        if w < 16: continue
        while z + 12 < z1 - 6:
            if w >= 44: S_ = [("s", m - 13), ("p", m + 7.5), ("p", m + 22)]
            elif w >= 30: S_ = [("p", m - 7.4), ("p", m + 7.4)] if j % 2 else [("s", m)]
            else: S_ = [("p", m)] if w < 26 or j % 2 else [("s", m)]
            for q, x in S_:
                if q == "s" and free(x, z, 25, 24): skull(P, M, x, z)
                elif q == "p" and free(x, z - 9, 14, 11): plate(P, M, x, z - 9)
            z += 40
    x = 0.0; g = np.random.default_rng(int(u0 * 3 + L) % 9973)
    while x < L - .5: w = min(L - x, g.uniform(9, 17)); w = L - x if L - x - w < 5 else w; P.box(x + .15, x + w - .15, -3.2 + g.uniform(-.3, .3), 6, z1 - 5.0, z1 + .4 + g.uniform(-.3, .3), 1.0, cornice(P, int(g.integers(2))), "x", 32, off=(g.random(), g.random()), M=M); x += w
def bosses(P, x0, y0, x1, y1, z):
    """a field of red bosses, each in a dark ring"""
    P.face([V3((x0, -y1, z - .2)), V3((x1, -y1, z - .2)), V3((x1, -y0, z - .2)), V3((x0, -y0, z - .2))], [(x0 / 16, -y1 / 16), (x1 / 16, -y1 / 16), (x1 / 16, -y0 / 16), (x0 / 16, -y0 / 16)], own(P, "pal_bed", lambda: G.material("pal_bed", np.full((8, 8, 3), (34., 30, 34)), .7)))
    s = boss_(P); n = 12
    for i in range(int((x1 - x0) / 8)):
        for j in range(int((y1 - y0) / 8)):
            c = V3((x0 + 8 * i + 4, -y0 - 8 * j - 4, z)); R = [[c + V3((r * math.cos(tau * k / n), r * math.sin(tau * k / n), h)) for k in range(n + 1)] for r, h in ((3.0, -.2), (2.9, .6), (2.1, 1.35), (1.0, 1.7))]; P.grid(R, [[(k / n, q / 3) for k in range(n + 1)] for q in range(4)], s); P.face([R[3][k] for k in range(n)], [(.5, .5)] * n, s)
def border(P, a, b, z):
    """golden strip along the edge of a field; a, b on the ground plane"""
    a, b = V3(a), V3(b); d = (b - a).normalized(); L = (b - a).length; M = Matrix(((d.x, -d.y, 0, a.x), (d.y, d.x, 0, a.y), (0, 0, 1, z), (0, 0, 0, 1))); P.box(0, L, -.9, .9, -.3, .5, .3, gold(P), "x", 16, M=M)
def plinth(P, x0, y0, z0, z1, ball=None):
    c, w = crystal(P), edgewhite(P); a, b, e, d = 16 * x0 + .6, 16 * x0 + 15.4, -16 * y0 - 15.4, -16 * y0 - .6; P.box(a, b, e, d, z0, z1, .5, c, "x", 64)
    for p, q in (((a, e), (b, e)), ((b, e), (b, d)), ((b, d), (a, d)), ((a, d), (a, e))): P.tube([V3((*p, z1 - .1)), V3((*q, z1 - .1))], .42, w, 6)
    if ball: m = V3(((a + b) / 2, (e + d) / 2, z1)); P.rings([(m + V3((0, 0, h)), r, None) for r, h in ((5.0, 0), (5.2, .5), (4.3, .9))], night(P), 22); P.blob(m + V3((0, 0, 2.6)), 4.1, plain(P, "pal_ball_" + ball, BALLS[ball], .08, .1, 0, 850 + list(BALLS).index(ball)), n=24, m=16)
def padplate(P, x, y, z): P.box(16 * x + 1, 16 * x + 15, -16 * y - 15, -16 * y - 1, z - .2, z + .7, .3, edgewhite(P), "x", 16); P.box(16 * x + 2.6, 16 * x + 13.4, -16 * y - 13.4, -16 * y - 2.6, z, z + .95, .2, night(P), "x", 16); P.blob((16 * x + 8, -16 * y - 8, z + .8), 1.0, stone(P), (3.2, 3.2, 1.1), 18, 8)
