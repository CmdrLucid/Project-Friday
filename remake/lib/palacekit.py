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
# Colours measured on the ROM pictures (119 123 170, 2027-01-02, user: "Farblich passt der Palast halt auch ueberhaupt noch nicht"): bricks 108,72,0 / 72,36,0 / 180,144,36 under 0,72,0 with black joints, slates 36,36,36 / 72,72,108 / 72,108,0.
def brick(P):
    def make():
        S, px = 64, 10; p = Paint(S, S, (84, 72, 24), px, .0, 801); X, Y = p.x, p.y; t = tilenoise(X, Y, S); row = np.floor(Y / 4); x = X + (row % 2) * 4 + ((row * 7) % 5) * .3; col = np.floor(x / 8); r = np.modf(np.abs(np.sin((col % 8) * 12.9 + row * 78.2) * 43758.5))[0]; e = np.minimum(np.minimum(x % 8, 8 - x % 8), np.minimum(Y % 4, 4 - Y % 4)); body = np.clip(e / .55, 0, 1)
        p.c = lay(p.c, .8 * np.clip((r - .55) * 3, 0, 1), (150, 122, 38)); p.c = lay(p.c, .8 * np.clip((.35 - r) * 3, 0, 1), (50, 26, 8)); p.c = lay(p.c, .72 * np.clip(t(13, 1) * 1.5 + .5 * t(3.5, 6) - .06, 0, 1), (22, 58, 10)); p.c *= (1 + .10 * t(3, 2) + .07 * t(.8, 3))[..., None]; p.c = lay(p.c, 1 - body, (5, 6, 3)); return G.material("pal_brick", np.clip(p.c, 0, 255), .7, normal=body * 1.1 + .25 * r + .15 * t(1.5, 4))
    return own(P, "pal_brick", make)
def slate(P):
    def make():
        S, px = 64, 10; p = Paint(S, S, (44, 50, 58), px, .0, 811); X, Y = p.x, p.y; t = tilenoise(X, Y, S); r = np.modf(np.abs(np.sin(np.floor(X / 8) * 12.9 + np.floor(Y / 8) * 78.2) * 43758.5))[0]; e = np.minimum(np.minimum(X % 8, 8 - X % 8), np.minimum(Y % 8, 8 - Y % 8)); body = np.clip((e - .12) / .5, 0, 1)
        p.c *= (.78 + .42 * r)[..., None]; p.c = lay(p.c, .80 * np.clip((r - .48) * 3, 0, 1), (74, 78, 114)); p.c = lay(p.c, .46 * np.clip(t(11, 1) * 1.4 + .6 * t(3, 7) - .10, 0, 1), (40, 76, 14)); p.c *= (1 + .09 * t(3, 2) + .06 * t(.8, 3))[..., None]; p.c = lay(p.c, 1 - body, (9, 12, 9)); return G.material("pal_slate", np.clip(p.c, 0, 255), .5, normal=body * .8 + .2 * r + .2 * t(2, 4))
    return own(P, "pal_slate", make)
def golden(P):   # slates with a golden diamond in diamonds on every 16
    def make():
        S, px = 16, 28; p = Paint(S, S, (26, 42, 22), px, .0, 821); X, Y = p.x, p.y; t = tilenoise(X, Y, S); d = np.maximum(np.abs(X - 8), np.abs(Y - 8)); ring = lambda a, b: ((d > a) & (d < b)).astype(float); m = np.clip(ring(6.6, 7.5) + ring(4.4, 5.3) + ring(2.3, 3.1) + (d < 1.0), 0, 1) * (1 - .0 * d); cut = (np.abs(X - 8) < .35) | (np.abs(Y - 8) < .35); m = m * (1 - .7 * cut * (d > 3.2))
        p.c *= (1 + .1 * t(3, 1) + .06 * t(.8, 2))[..., None]; p.c = lay(p.c, m, (190, 142, 42)); return G.material("pal_golden", np.clip(p.c, 0, 255), .4, normal=m * .7 + .1 * t(1, 3))
    return own(P, "pal_golden", make)
gold = lambda P: plain(P, "pal_gold", (150, 112, 32), .32, .55, .06, 831)
bronze = lambda P: plain(P, "pal_bronze", (88, 60, 18), .42, .45, .10, 832)
stone = lambda P: plain(P, "pal_red", (206, 34, 18), .10, 0, 0, 833)
boss_ = lambda P: plain(P, "pal_boss", (150, 20, 12), .16, .1, .06, 842)
silver = lambda P: plain(P, "pal_silver", (150, 154, 176), .28, .7, .05, 834)
night = lambda P: plain(P, "pal_night", (16, 14, 20), .8, 0, 0, 835)
def cornice(P, k): return plain(P, "pal_cornice%d" % (k % 2), ((62, 68, 70), (44, 54, 46))[k % 2], .7, 0, .12, 836 + k % 2)
def crystal(P):
    def make():
        n = 64; v = np.mgrid[0:n, 0:n][0] / n; c = np.array((36, 72, 190), float) * (1 - v)[..., None] + np.array((120, 166, 236), float) * v[..., None]; m = G.material("pal_crystal", c, .12); b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Emission Color"].default_value = (.05, .14, .55, 1); b.inputs["Emission Strength"].default_value = .55; return m
    return own(P, "pal_crystal", make)
edgewhite = lambda P: plain(P, "pal_white", (222, 230, 242), .25, .1, 0, 841)
BALLS = {"red": (214, 30, 16), "green": (40, 120, 20), "blue": (70, 130, 232), "gold": (198, 146, 34), "grey": (74, 78, 104)}

TONE = (.22, .50, .95, 1.55, 2.3)
def gem(P, col, t=2):      # one stone = five tones, its facets are told apart by them, as light breaks in a cut stone
    c = np.clip(np.array({"ruby": (176, 24, 14), "emerald": (8, 130, 62), "sapphire": (26, 58, 214), "topaz": (236, 150, 24), "amethyst": (140, 44, 206)}[col], float) * TONE[t] + (0, 0, 0, 34, 96)[t], 0, 255); nm = "pal_gem_%s%d" % (col, t)
    def make():
        m = G.material(nm, np.ones((8, 8, 3)) * c, .05); b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Emission Color"].default_value = (*[(q / 255) ** 2.2 for q in c], 1); b.inputs["Emission Strength"].default_value = (.1, .12, .16, .22, .35)[t]; return m
    return own(P, nm, make)
STONES = ("ruby", "emerald", "ruby", "sapphire")
CUT = {"oct": [(math.cos(tau * (k + .5) / 8), math.sin(tau * (k + .5) / 8)) for k in range(8)], "step": [(-.62, -1), (.62, -1), (.9, -.72), (.9, .72), (.62, 1), (-.62, 1), (-.9, .72), (-.9, -.72)], "lozenge": [(0, -1.25), (.5, -.62), (.95, 0), (.5, .62), (0, 1.25), (-.5, .62), (-.95, 0), (-.5, -.62)],
       "drop": [(0, 1.45), (.42, .70), (.82, .02), (.72, -.62), (0, -.95), (-.72, -.62), (-.82, .02), (-.42, .70)]}
SHAPE = {"ruby": "oct", "emerald": "step", "sapphire": "lozenge", "topaz": "drop", "amethyst": "drop"}
def stone_at(P, at, r, col, shape=None, high=.62):
    """a cut stone: girdle, two rows of crown facets, table with the star of its underside; at(u, out, v) = a point u to the right, v up, out before the setting"""
    C = CUT[shape or SHAPE[col]]; n = len(C); ring = lambda k, h, turn=0.0: [at(*(lambda x, y: (x * r * k, h * r, y * r * k))(*((C[i][0] + C[(i + 1) % n][0]) / 2 if turn else C[i][0], (C[i][1] + C[(i + 1) % n][1]) / 2 if turn else C[i][1]))) for i in range(n)]
    A, B, T = ring(1.0, .06), ring(.90, .38, 1), ring(.60, high); uv = [(.2, .2), (.8, .2), (.5, .8)]; m = at(0, high * r, 0)
    for i in range(n):
        j = (i + 1) % n; up = (C[i][1] - C[i][0] * .55); lit = 3 if up > .55 else 2 if up > -.25 else 1
        P.face([A[i], A[j], B[i]], uv, gem(P, col, max(0, lit - 1))); P.face([A[j], B[j], B[i]], uv, gem(P, col, min(4, lit + (i % 2)))); P.face([B[i], T[j], T[i]], uv, gem(P, col, lit)); P.face([B[i], B[j], T[j]], uv, gem(P, col, 4 if i in (1, 2) and up > 0 else max(0, lit - 1 + i % 2)))
        P.face([T[i], T[j], m], uv, gem(P, col, (3, 1, 2, 0, 3, 2, 4, 1)[i % 8]))
shaft = lambda P: plain(P, "pal_shaft", (112, 82, 24), .30, .5, .10, 861)
def wide(M, a, b): return (abs(M[0][0]) * a + abs(M[1][0]) * b, abs(M[1][0]) * a + abs(M[0][0]) * b)
def cab(P, M, x, y, z, r, col, k=1.0, shape=None):
    """a cut stone in a golden setting with claws on a wall"""
    C = CUT[shape or SHAPE[col]]; q = r * 1.22; P.tube([M @ V3((x + c[0] * q, y - .1, z + c[1] * q * k)) for c in C], r * .20 + .24, gold(P), 4, closed=True); P.face([M @ V3((x + c[0] * q, y + .12, z + c[1] * q * k)) for c in C], [(.5, .5)] * len(C), night(P))
    stone_at(P, lambda u, o, v: M @ V3((x + u, y - o, z + v * k)), r * 1.08, col, shape)
    if r > 1.9: [P.tube([M @ V3((x + c[0] * w, y - h, z + c[1] * w * k)) for w, h in ((q * 1.05, 0), (q * .98, r * .34), (q * .74, r * .46))], [r * .16, r * .14, r * .10], gold(P), 3) for c in C[::2]]
def pillar(P, M, x, z0, z1, corner=False):
    """a round golden pillar half sunk into the wall: foot, drums with a stone in a ring on each, a capital of leaves"""
    b, au = shaft(P), gold(P); r = 4.3; z = z0; n = 10; k = 0; a_ = [math.pi * i / n for i in range(n + 1)]
    ring = lambda R, s: P.grid([[M @ V3((x - q * math.cos(a), .6 - q * math.sin(a), w)) for a in a_] for q, w in R], [[(i / 5, j / 2) for i in range(n + 1)] for j in range(len(R))], s)
    while z < z1 - .5:
        h = min(16.0, z1 - z); ring(((r - .7, z), (r, z + .9), (r, z + h - .9), (r - .7, z + h)), b); ring(((r + .1, z + h - 1.6), (r + .7, z + h - 1.0), (r + .7, z + h - .2), (r + .1, z + h + .2)), au)
        if h > 9: cab(P, M, x, -r + .2, z + h / 2, 1.75, STONES[(k + int(x // 64)) % 4])
        z += h; k += 1
    ring(((r + 2.6, z0 - 1), (r + 2.6, z0 + 2.0), (r + 1.2, z0 + 3.4), (r + 1.6, z0 + 5.0), (r, z0 + 6.4)), au)
    if z1 - z0 > 40:
        ring(((r, z1 - 15), (r + 1.0, z1 - 13.6), (r + .6, z1 - 12), (r + 2.6, z1 - 5), (r + 3.8, z1 - 3.4), (r + 3.8, z1)), au)
        for a in np.linspace(.35, math.pi - .35, 5): P.tube([M @ V3((x - q * math.cos(a), .6 - q * math.sin(a), w)) for q, w in ((r + .6, z1 - 12.5), (r + 1.8, z1 - 8), (r + 4.0, z1 - 5.4), (r + 4.6, z1 - 7.2))], [.8, 1.2, .9, .35], au, 5)
def wings(P, M, x, z):
    """a great stone between two silver wings, as they hang between the plates in the drawing of 119"""
    s, at = silver(P), lambda a, y, c: M @ V3((x + a, y, z + c)); cab(P, M, x, -1.6, z, 4.9, "emerald")
    for sx in (-1, 1):
        for i, (L, u) in enumerate(((13.4, 8.2), (13.0, 5.0), (12.0, 1.8), (10.4, -1.4), (8.4, -4.4))): P.tube([at(sx * q, -1.2 - 1.3 * math.sin(math.pi * v) - .12 * i, w) for q, w, v in ((5.0, u * .4, 0), (L * .5, u * .72 + 2.0, .35), (L * .8, u * .95 + 1.2, .7), (L, u, 1))], [1.5, 1.6, 1.25, .3], s, 5)
def sconce(P, M, x, z):
    """a golden bowl on an arm; gives back where its flame stands"""
    au = gold(P); P.tube([M @ V3((x, y, z + w)) for y, w in ((-3.5, -9), (-8.5, -8.4), (-10.6, -4.6))], [1.3, 1.2, 1.0], au, 9); c = M @ V3((x, -10.6, z)); P.rings([((c.x, c.y, c.z + h), r, None) for r, h in ((.6, -5.4), (1.8, -4.4), (3.6, -2.4), (4.5, .2), (4.7, 1.2), (4.1, 1.2), (3.2, -.6), (.3, -1.2))], au, 20)
    for k in range(6):
        a = tau * k / 6; o, u = V3((math.cos(a), math.sin(a), 0)), V3((-math.sin(a), math.cos(a), 0)); stone_at(P, lambda p, h, v, o=o, u=u: c + o * (4.3 + h) + u * p + V3((0, 0, v - .6)), 1.0, "ruby", "oct")
    return ("Fire", c + V3((0, 0, .6)), 8.0)
def plate(P, M, x, z):
    """golden relief, 14 x 11: a frame, a star of leaves"""
    au, n = gold(P), night(P); P.box(x - 7, x + 7, -.5, .4, z - 5.5, z + 5.5, .2, n, "x", 16, M=M)
    for a, b, c, d in ((-7, 7, -5.5, -4.5), (-7, 7, 4.5, 5.5), (-7, -6, -4.5, 4.5), (6, 7, -4.5, 4.5)): P.box(x + a, x + b, -1.3, .2, z + c, z + d, .25, au, "x", 16, M=M)
    for k in range(8): a = tau * k / 8; q = 1.0 if k % 2 == 0 else .82; P.tube([M @ V3((x + 1.0 * math.cos(a), -.8, z + .8 * math.sin(a))), M @ V3((x + 3.4 * q * math.cos(a), -1.2, z + 2.6 * q * math.sin(a))), M @ V3((x + 5.3 * q * math.cos(a), -.7, z + 3.9 * q * math.sin(a)))], [.35, .9, .15], au, 4)
    P.blob(M @ V3((x, -.9, z)), 1.05, au, n=12, m=8)
def skull(P, M, x, z):
    """silver skull before a ring, four horns that run out into balls"""
    s, n = silver(P), night(P); at = lambda a, y, c: M @ V3((x + a, y, z + c)); X = lambda a, b: (abs(M[0][0]) * a + abs(M[1][0]) * b, abs(M[1][0]) * a + abs(M[0][0]) * b)
    P.tube([at(7.6 * math.cos(a), -.7, 7.6 * math.sin(a)) for a in np.linspace(0, tau, 23)[:-1]], .95, s, 6, closed=True)
    for sx in (-1, 1):
        for sz in (-1, 1): P.tube([at(sx * u, -1.0 - .8 * math.sin(math.pi * v), sz * w) for u, w, v in ((5.2, 5.2, 0), (7.4, 8.2, .3), (9.4, 9.8, .6), (11.6, 9.2, 1))], [1.3, 1.1, .8, .5], s, 6); P.blob(at(sx * 11.9, -1.0, sz * 9.0), 1.25, s, n=8, m=6)
    P.blob(at(0, -1.9, 1.3), 1.0, s, (*X(4.3, 3.3), 4.4), 20, 14); P.box(x - 2.4, x + 2.4, -4.2, -.6, z - 5.0, z - 1.6, .8, s, "x", 16, M=M)
    for sx in (-1, 1): P.blob(at(sx * 1.75, -4.55, .7), 1.0, n, (*X(1.15, .8), 1.25), 12, 8)
    P.blob(at(0, -5.05, -1.1), .5, n, n=8, m=6); [P.box(x + q - .15, x + q + .15, -4.35, -4.0, z - 4.7, z - 2.6, .02, n, "x", 16, M=M) for q in (-1.4, -.5, .5, 1.4)]
def dress(P, M, L, z0, z1, u0, holes):
    """what stands and hangs on a wall L long: pillars every 64 of the map (and at its ends), between them plates, skulls and winged stones by turns, a golden base with stones below, a jewelled frieze under the cornice; bowls of fire on
    every second pillar (user 2026-12-27: 'mehr Gold, Juwelen und Prunk').  Gives back the flames."""
    free = lambda x, z, w, h: all(abs(x - m) > (hw + w) / 2 + 3 or z - h / 2 > f + hh + 6 or z + h / 2 < f - 2 for m, f, hw, hh in holes); C = [x for x in np.arange(-(u0 % 64), L + 1, 64) if 20 < x < L - 20 and free(x, (z0 + z1) / 2, 10, z1 - z0)]; E = [4.4] + C + [L - 4.4]; fires = []; au = gold(P)
    for x in E: pillar(P, M, x, z0, z1 - 4)
    for i, x in enumerate(C):
        if (i + int(u0 // 64)) % 2 == 0 and z1 - z0 > 60 and free(x, z0 + 40, 24, 30): fires.append(sconce(P, M, x, z0 + 42))
    for k, (a, b) in enumerate(zip(E, E[1:])):
        w = b - a - 10; m = (a + b) / 2; z = z0 + 22; j = k + int(u0 // 64); n_ = 0
        if w < 16: continue
        while z + 12 < z1 - 16:
            c = "s" if (j + n_) % 2 else "w"
            if w >= 44: S_ = [(c, m - 13), ("p", m + 7.5), ("p", m + 22)]
            elif w >= 30: S_ = [("p", m - 7.4), ("p", m + 7.4)] if j % 2 else [(c, m)]
            else: S_ = [("p", m)] if w < 26 or j % 2 else [(c, m)]
            for q, x in S_:
                if q == "s" and free(x, z, 25, 24): skull(P, M, x, z)
                elif q == "w" and free(x, z, 25, 24): wings(P, M, x, z)
                elif q == "p" and free(x, z - 9, 14, 11): plate(P, M, x, z - 9)
            z += 40; n_ += 1
        for lo, hi, every, r in ((z0 + .6, z0 + 8.2, 14.0, 1.6), (z1 - 15.0, z1 - 6.0, 11.0, 2.1)):      # base and frieze
            if hi - lo < 4 or z1 - z0 < 34 and lo > z0 + 9: continue
            t = a + 5.0; spans = []
            while t < b - 5.5:
                e = min(b - 5.0, t + every)
                if free((t + e) / 2, (lo + hi) / 2, e - t, hi - lo):
                    spans.append((t, e))
                    if e - t > 6: cab(P, M, (t + e) / 2, -1.7, (lo + hi) / 2, r, STONES[int((t + u0) // every) % 4])
                t = e
            while spans:                                      # rails and band in one piece as far as nothing is in the way
                t, e = spans.pop(0)
                while spans and spans[0][0] - e < .1: e = spans.pop(0)[1]
                P.box(t, e, -1.5, .5, lo + .8, hi - .8, .3, shaft(P), "x", 32, M=M); [P.box(t, e, -2.3, .4, q, q + 1.2, .4, au, "x", 32, M=M) for q in (lo, hi - 1.2)]
    x = 0.0; g = np.random.default_rng(int(u0 * 3 + L) % 9973)
    while x < L - .5: w = min(L - x, g.uniform(9, 17)); w = L - x if L - x - w < 5 else w; P.box(x + .15, x + w - .15, -3.2 + g.uniform(-.3, .3), 6, z1 - 5.0, z1 + .4 + g.uniform(-.3, .3), 1.0, cornice(P, int(g.integers(2))), "x", 32, off=(g.random(), g.random()), M=M); x += w
    P.box(0, L, -4.6, -2.6, z1 - 5.6, z1 - 3.8, .7, au, "x", 32, M=M); return fires
def bosses(P, x0, y0, x1, y1, z):
    """a field of red bosses: cut garnets in golden rings, one to a cell as drawn (four small ones until 2027-01-02)"""
    P.face([V3((x0, -y1, z - .2)), V3((x1, -y1, z - .2)), V3((x1, -y0, z - .2)), V3((x0, -y0, z - .2))], [(x0 / 16, -y1 / 16), (x1 / 16, -y1 / 16), (x1 / 16, -y0 / 16), (x0 / 16, -y0 / 16)], own(P, "pal_bed", lambda: G.material("pal_bed", np.full((8, 8, 3), (34., 30, 34)), .7)))
    n = 12; uv = [(.2, .2), (.8, .2), (.8, .8), (.2, .8)]
    for i in range(int((x1 - x0) / 16)):
        for j in range(int((y1 - y0) / 16)):
            c = V3((x0 + 16 * i + 8, -y0 - 16 * j - 8, z)); R = [[c + V3((r * math.cos(tau * (k + .5) / n), r * math.sin(tau * (k + .5) / n), h)) for k in range(n)] for r, h in ((7.2, -.15), (6.5, .9), (6.1, .9), (3.7, 2.9))]; m = c + V3((0, 0, 3.1))
            for k in range(n):
                q = (k + 1) % n; P.face([R[0][k], R[0][q], R[1][q], R[1][k]], uv, gold(P)); P.face([R[2][k], R[2][q], R[3][q], R[3][k]], uv, gem(P, "ruby", (2, 1, 1, 2, 3, 4, 3, 2)[k % 8])); P.face([R[3][k], R[3][q], m], uv[:3], gem(P, "ruby", (2, 3, 1, 2, 0, 2, 3, 1)[(k + i + j) % 8]))
def border(P, a, b, z):
    """golden strip along the edge of a field; a, b on the ground plane"""
    a, b = V3(a), V3(b); d = (b - a).normalized(); L = (b - a).length; M = Matrix(((d.x, -d.y, 0, a.x), (d.y, d.x, 0, a.y), (0, 0, 1, z), (0, 0, 0, 1))); P.box(0, L, -.9, .9, -.3, .5, .3, gold(P), "x", 16, M=M)
def plinth(P, x0, y0, z0, z1, ball=None):
    c, w = crystal(P), edgewhite(P); a, b, e, d = 16 * x0 + .6, 16 * x0 + 15.4, -16 * y0 - 15.4, -16 * y0 - .6; P.box(a, b, e, d, z0, z1, .5, c, "x", 64)
    for p, q in (((a, e), (b, e)), ((b, e), (b, d)), ((b, d), (a, d)), ((a, d), (a, e))): P.tube([V3((*p, z1 - .1)), V3((*q, z1 - .1))], .42, w, 6)
    if ball: m = V3(((a + b) / 2, (e + d) / 2, z1)); P.rings([(m + V3((0, 0, h)), r, None) for r, h in ((5.0, 0), (5.2, .5), (4.3, .9))], night(P), 22); P.blob(m + V3((0, 0, 2.6)), 4.1, plain(P, "pal_ball_" + ball, BALLS[ball], .08, .1, 0, 850 + list(BALLS).index(ball)), n=24, m=16)
def padplate(P, x, y, z): P.box(16 * x + 1, 16 * x + 15, -16 * y - 15, -16 * y - 1, z - .2, z + .7, .3, edgewhite(P), "x", 16); P.box(16 * x + 2.6, 16 * x + 13.4, -16 * y - 13.4, -16 * y - 2.6, z, z + .95, .2, night(P), "x", 16); P.blob((16 * x + 8, -16 * y - 8, z + .8), 1.0, stone(P), (3.2, 3.2, 1.1), 18, 8)
def column(P, x, y, z0, z1):
    """free column under a gallery, as drawn: round foot with a golden ring, fluted grey green shaft, a plain head"""
    s = plain(P, "pal_column", (70, 82, 72), .7, 0, .16, 839); au = gold(P); n = 20; ring = lambda R, k, f=0.0: P.grid([[V3((x + r * (1 - f * (i % 2)) * math.cos(tau * i / n), y + r * (1 - f * (i % 2)) * math.sin(tau * i / n), z)) for i in range(n + 1)] for r, z in R], [[(i / 5, z / 32) for i in range(n + 1)] for r, z in R], k)
    ring(((6.6, z0), (6.6, z0 + 2.2), (5.6, z0 + 3.4)), s); ring(((5.6, z0 + 3.3), (5.9, z0 + 4.1), (5.0, z0 + 5.0)), au); ring(((4.3, z0 + 4.8), (4.1, z1 - 5)), s, .13); ring(((4.4, z1 - 5.4), (4.9, z1 - 4.8), (4.4, z1 - 4.2)), au); ring(((4.4, z1 - 4.3), (6.4, z1 - 1.6), (6.4, z1)), s)
