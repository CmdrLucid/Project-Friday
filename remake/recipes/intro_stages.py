"""STAGES OF THE OPENING (rooms 139 140 141, 2026-12-24): the ruins of Jypta.   ONLY=Jypta_Out[,Jypta_Deep,Jypta_Vault] python3 remake/tools/build_asset.py intro_stages
Jypta_Out    139: broken sandstone bridge over the sea, grey stepped causeway before the temple, columns on rocks.   Jypta_Deep  140: pillars of stone in an abyss, vines to climb.   Jypta_Vault  141: treasure tower of blue black brick.
Heights and places that somebody steps on are the map's (tools/intro_tracks.py moves the figures); everything else is our own scenery.  Origin = height map (0, 0), x east, y = minus south, z = the game's height.   LOCAL like all rooms.
Jypta_Goat   golden skull of a goat over the temple door, origin = middle of the brow on the wall, looks to -x; our own model, in git
Jypta_Idol   The serpent is installed by tools/game_models.py. ONLY=Jypta_Idol_Study builds the old figure separately."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G, nolekit as K, crags
from homeprops import Piece, tau
from joinery import plain, own, gold
from stonemaps import brickwork
from groundkit import tilenoise, grass
from sculptkit import Clay
from mathutils import Vector as V3, Matrix
G.start(); G.SMALL = True; ONLY = [n for n in os.environ.get("ONLY", "").split(",") if n]; Rz = lambda a: Matrix.Rotation(a, 4, "Z"); T = Matrix.Translation; C_ = 16.0

def mats(P, key, side, joint, top, moss, w=8.0, h=4.0):
    s = own(P, key + "_side", lambda: brickwork(key + "_side", side, joint, w, h, 5, moss=moss))
    def make():
        X, Y, t = K.grid(); a, q = K.cells2((X + 1.4 * t(9, 301)) % 128, (Y + 1.4 * t(9, 302)) % 128, 128, 9.8, 303); j = 1 - K.smooth(a, .03, .15); c = np.array(top, float) * ((.84 + .30 * q) * (1 + .09 * t(8, 304) + .06 * t(1.6, 305)))[..., None]; c = c * (1 - .5 * j)[..., None]; m = K.smooth(t(16, 306) + .7 * t(4, 307) + .5 * j, .35, 1.1)[..., None] * .75
        return G.material(key + "_top", c * (1 - m) + np.array(moss, float) * m, .92, normal=(K.smooth(a, 0, .2) * 1.8 + .4 * t(1.6, 305)) * 1.4)
    return s, own(P, key + "_top", make)
def block(P, M_, x0, y0, x1, y1, z0, z1, r=.9, rim=True):
    """box in CELLS (height in units); a course of larger stones runs round its top"""
    s, t = M_; a, b, c, d = 16 * x0, 16 * x1, -16 * y1, -16 * y0; P.box(a, b, c, d, z0, z1, r, s, "z", 32); P.face([V3(q) for q in ((a + .5, c + .5, z1 + .04), (b - .5, c + .5, z1 + .04), (b - .5, d - .5, z1 + .04), (a + .5, d - .5, z1 + .04))], [(u / 128, v / 128) for u, v in ((a, c), (b, c), (b, d), (a, d))], t)
    if rim and z1 - z0 > 20: P.box(a - .9, b + .9, c - .9, d + .9, z1 - 6.5, z1 - .3, 1.1, s, "x", 32)
def broken(P, M_, x, y0, y1, z, out, g):
    """the torn end of a bridge: blocks of different length"""
    y = 16 * y0
    while y < 16 * y1 - 2: w = min(16 * y1 - y, g.uniform(8, 15)); L = g.uniform(1, 11); a, b = sorted((16 * x - 3 * out, 16 * x + L * out)); h = g.uniform(8, 18); P.box(a, b, -y - w + .3, -y - .3, z - h, z - g.uniform(.2, 1.6), 1.3, M_[0], "x", 32, off=(g.random(), g.random())); y += w
def column(P, slot, x, y, z0, z1, r=9.0, cap=True, tilt=0.0, seed=1):
    """fluted column of drums; cap = square head, else broken off"""
    g = np.random.default_rng(seed); cx, cy = 16 * x, -16 * y; n = 48; H = [z0]; 
    while H[-1] < z1 - 12: H.append(min(z1, H[-1] + g.uniform(18, 27)))
    H[-1] = z1; k = math.tan(tilt)
    for a, b in zip(H, H[1:]):
        ox, oy, rot = g.uniform(-.5, .5), g.uniform(-.5, .5), g.uniform(0, .1); rows = []
        for z, q in ((a + .15, .955), (a + .9, 1), (b - .9, 1), (b - .15, .955)):
            e = 0 if cap or b < z1 else g.uniform(-1, 1); rr = r * q * (1 - .10 * (z - z0) / max(z1 - z0, 1)); rows.append([V3((cx + ox + k * (z - z0) + rr * (1 - .055 * abs(math.cos(8 * t))) * math.cos(t + rot), cy + oy + rr * (1 - .055 * abs(math.cos(8 * t))) * math.sin(t + rot), z + (e * 3 * math.sin(t + ox) if z > b - 1 else 0))) for t in [tau * (i % n) / n for i in range(n + 1)]])
        P.grid(rows, [[(i / n * 1.5, z / 64 + a * .13) for i in range(n + 1)] for z in (a, a + 1, b - 1, b)], slot); P.face([v for v in rows[-1][:-1]], [(.5 + .1 * math.cos(tau * i / n), .5 + .1 * math.sin(tau * i / n)) for i in range(n)], slot)
    if cap:
        w = r * 1.22; [P.box(cx + k * (z1 - z0) - w * q, cx + k * (z1 - z0) + w * q, cy - w * q, cy + w * q, z1 + u, z1 + v, .8, slot, "x", 32) for q, u, v in ((.92, -.5, 4), (1.12, 4, 11))]
def pebble_stone(P, key, col, moss):
    def make(): X, Y, t = K.grid(); c = np.array(col, float) * (1 + .13 * t(16, 311) + .10 * t(4, 312) + .07 * t(1, 313))[..., None]; m = K.smooth(t(18, 314) + .6 * t(5, 315), .3, 1.0)[..., None] * .7; return G.material(key, c * (1 - m) + np.array(moss, float) * m, .9, normal=(t(4, 312) + .7 * t(1, 313)) * 1.0)
    return own(P, key, make)
def mound(P, x, y, r, h, z, seed, slot):
    """rock that rises out of the water"""
    g = np.random.default_rng(seed); K_ = [(V3(g.normal(size=3)), g.uniform(0, 6.28)) for _ in range(6)]; rows = []; uv = []; n, m = 26, 9
    for i in range(m + 1):
        t = i / m; row = []; q = []
        for j in range(n + 1): a = tau * (j % n) / n; d = V3((math.cos(a), math.sin(a), t)); k = 1 + .10 * sum(math.sin(2.2 * d.dot(w) + f) for w, f in K_) + .06 * math.sin(5 * a + seed); rr = r * (1 - t ** 1.6 * .62) * k; p = V3((16 * x + rr * math.cos(a), -16 * y + rr * math.sin(a), z + h * t * (.9 + .1 * k))); row.append(p); q.append(((p.x + p.y) / 128, p.z / 128))
        rows.append(row); uv.append(q)
    P.grid(rows, uv, slot); P.face(rows[-1][:-1], [(p.x / 128, p.y / 128) for p in rows[-1][:-1]], slot)
def vine(P, x, y, z0, z1, nx, ny, seed=1):
    """a climbing plant down a face (n = where the face looks, blender axes)"""
    g = np.random.default_rng(seed); s = plain(P, "vine_stem", (58, 104, 34), .9, 0, .14, 21); lf = [plain(P, "vine_leaf_%d" % i, c, .8, 0, .12, 22 + i) for i, c in enumerate(((66, 150, 44), (44, 116, 36), (104, 176, 62)))]; side = V3((-ny, nx, 0)); n = V3((nx, ny, 0)); o = V3((16 * x, -16 * y, 0))
    for k in range(3): f = g.uniform(0, 6.28); pts = [o + side * ((k - 1) * 2.6 + 1.7 * math.sin(z * .05 + f)) + n * (.9 + .5 * math.sin(z * .11 + f)) + V3((0, 0, z)) for z in np.arange(z0 + g.uniform(0, 20), z1 + 1, 7)]; P.tube(pts, .8, s, 6, vlen=8)
    for i in range(int((z1 - z0) * .9)):
        c = o + side * g.uniform(-6.5, 6.5) + n * g.uniform(.6, 2.6) + V3((0, 0, g.uniform(z0, z1 + 2))); L = g.uniform(2.0, 3.6); a = g.uniform(-1.0, 1.0); d = (side * math.sin(a) - V3((0, 0, math.cos(a)))).normalized(); w = d.cross(n).normalized() * L * .42; tip = c + d * L + n * .5; m = c + d * L * .45 + n * .9; sl = lf[int(g.integers(3))]; P.face([c, m + w, tip, m - w], [(0, 0), (1, .5), (0, 1), (0, .5)], sl); P.face([c, m - w, tip, m + w], [(0, 0), (1, .5), (0, 1), (0, .5)], sl)

GREY = lambda P: mats(P, "jypta", (128, 138, 132), (66, 74, 70), (140, 148, 138), (84, 112, 62))
def goat(P, au, at, k=1.0):
    """golden skull of a goat over the temple door (user 2026-12-24: 'das soll eher ein Ziegenkopf sein'), read on the picture of room 139 (U 765..787, V 514..543): long narrow skull with a domed brow, two hollow eyes,
    straight bridge of the nose, blunt muzzle, two horns that rise from the crown, bend outwards and roll in to a full spiral.  Looks to -x; at = middle of the brow on the wall"""
    c = Clay(); b, t = c.blob, c.tube; q = lambda x, y, z: V3((-x, y, z))      # x = out of the wall, z = up from the brow
    b(q(3.0, 0, 1.6), 6.6, (.95, .92, .86)); b(q(4.8, 0, 3.2), 4.6, (.9, 1.0, .8))                                            # skull, brow
    t([q(5.6, 0, 1.0), q(8.4, 0, -5.0), q(10.0, 0, -11.0), q(10.4, 0, -16.0)], [5.0, 4.1, 3.3, 3.0], 16, smooth=5)              # face down to the muzzle
    t([q(9.4, 0, 1.6), q(11.8, 0, -5.0), q(13.0, 0, -11.5)], [1.5, 1.5, 1.2], 10, smooth=4)                                     # bridge of the nose
    b(q(10.8, 0, -17.0), 3.3, (1.0, 1.12, .82)); t([q(5.6, 0, -8.0), q(7.2, 0, -14.0), q(8.4, 0, -18.6)], [2.9, 2.4, 1.9], 12, smooth=4)     # muzzle, lower jaw
    t([q(8.6, 0, -19.0), q(8.0, 0, -22.6), q(8.6, 0, -25.4)], [1.8, 1.2, .35], 10, smooth=4)                                   # beard
    for s in (-1, 1):
        t([q(7.2, s * 1.4, 3.8), q(7.6, s * 4.4, 3.2), q(5.4, s * 6.6, 1.2)], [1.3, 1.5, 1.1], 10, smooth=4)                     # ridge over the eye
        t([q(4.4, s * 6.0, -3.6), q(7.0, s * 4.3, -6.0), q(9.0, s * 2.6, -9.6)], [1.6, 1.5, 1.0], 10, smooth=4)                  # cheek bone
        t([q(2.6, s * 5.6, .6), q(3.2, s * 9.6, -.6), q(3.6, s * 13.0, -3.4)], [1.5, 1.9, .4], 10, smooth=4)                     # ear, hangs aside under the horn
        H, R = [], []; n = 44                                                                                                       # horn: out of the crown and up, then a spiral of one and a half turns rolled in towards its middle
        cy, cz = 13.4, 14.6
        H += [q(3.6, s * 2.6, 4.4), q(4.0, s * 3.4, 8.0)]; R += [2.9, 2.9]
        for i in range(n + 1):
            u = i / n; a = math.pi * (1.0 - 2.9 * u); r = 9.6 * (1 - .80 * u); H.append(q(4.2 + 2.6 * u, s * (cy + r * math.cos(a)), cz + r * math.sin(a))); R.append(2.8 - 1.9 * u)
        t(H, R, 12)
        for i in range(3, len(H) - 6, 3):                                                                                           # rings round the horn
            d = (H[i + 1] - H[i - 1]).normalized(); u = d.orthogonal().normalized(); v = d.cross(u); t([H[i] + (u * math.cos(w) + v * math.sin(w)) * R[i] * .93 for w in [math.tau * m / 12 for m in range(13)]], .42, 6)
    def carve(p, n):                       # eye sockets, nostrils, mouth
        o = p.copy()
        for s in (-1, 1):
            for (x, y, z), r, dp in (((8.2, 4.0, .2), 2.5, 2.2), ((13.0, 1.5, -15.8), .95, .9)): e = (p - q(x, s * y, z)).length / r; o -= n * dp * max(0.0, 1 - e * e)
        return o - n * .55 * max(0.0, 1 - abs(p.z + 18.2) / .7) * (1 if p.x < -8.6 else 0)
    n0 = len(P.f); v0 = len(P.v); c.into(P, au, .42, 2, 9000, push=carve)
    for i in range(v0, len(P.v)): P.v[i] = tuple(V3(P.v[i]) * k + V3(at))
    eye = plain(P, "jypta_socket", (26, 16, 6), .95, 0, .05, 7); [P.blob(tuple(V3((-5.7, s * 3.6, .2)) * k + V3(at)), 1.55 * k, eye, (1, 1, .85), 12, 8) for s in (-1, 1)]
def goat_head():
    P = Piece("Jypta_Goat", 140); goat(P, gold(P), (0, 0, 0)); return P
def outside():
    P = Piece("Jypta_Out", 139); g = np.random.default_rng(139); S = mats(P, "jypta_sand", (206, 164, 92), (128, 94, 46), (222, 184, 112), (128, 130, 66), 12.0, 7.0); R = GREY(P); st = pebble_stone(P, "jypta_column", (150, 158, 150), (92, 118, 70)); rock = crags.rock_mat(P)
    for a, b, piers in ((-14, 11, (-9, 0, 8.4)), (14, 18, (16,)), (20, 31, (23, 29.3))):              # the bridge: three pieces, arches gone, only the piers stand
        block(P, S, a, 11, b, 14, 78, 96); P.box(16 * a, 16 * b, -224.8, -175.2, 72, 80, 1.2, S[0], "x", 32)
        for e, o in ((a, -1), (b, 1)):
            if e not in (-14, 31): broken(P, S, e, 11, 14, 96, o, g)
        for x in piers:
            block(P, S, x - 1.35, 11.2, x + 1.35, 13.8, -70, 74, rim=False); [P.box(16 * (x - w), 16 * (x + w), -16 * (13.8 + e), -16 * (11.2 - e), z, z + 9, 1.0, S[0], "x", 32) for w, e, z in ((1.6, .1, 48), (1.95, .18, 57), (2.4, .24, 65))]; P.box(16 * (x - 1.7), 16 * (x + 1.7), -16 * 14.1, -16 * 10.9, -70, -34, 2, S[0], "x", 32)
    for a, b, z in ((31, 32, 112), (32, 37, 128), (37, 51.2, 144)): block(P, R, a, 10.6, b, 14, -50, z)      # the causeway: his stairs up to the temple
    for a, b, z in ((32, 37, 137), (37, 51, 153)): block(P, R, a, 14, b, 14.6, -50, z); block(P, R, a, 10, b, 10.6, -50, z)      # a low wall on both sides; the high wing stands behind the way (in the map before it, there it hides him)
    block(P, R, 41, 4, 51.2, 9.4, -50, 236); block(P, R, 42.2, 5, 50, 8.4, 236, 254)
    for y0, y1, z in ((2, 11.4, 330), (13.6, 24, 330)): block(P, R, 51, y0, 62, y1, -50, z)              # the front of the temple with the door in the middle
    block(P, R, 51, 11.4, 62, 13.6, 206, 330); block(P, R, 50.2, 1, 63, 25, 330, 352); block(P, R, 52, 4, 62, 22, 352, 384); P.box(16 * 60, 16 * 61, -16 * 13.6, -16 * 11.4, 140, 206, .1, plain(P, "jypta_dark", (8, 8, 10), 1, 0, .02, 5), "x", 32); block(P, R, 51, 11.4, 61, 13.6, 100, 144, rim=False)
    for y in (3.2, 6.2, 9.4, 21.6): column(P, st, 49.6, y, -40, 316, 13, True, 0, int(y * 10))
    for y in (10.9, 14.1): P.box(16 * 50.3, 16 * 51.2, -16 * y - 9, -16 * y + 9, 140, 222, 1.4, R[0], "z", 32)
    P.box(16 * 50.1, 16 * 51.2, -16 * 14.9, -16 * 10.1, 214, 234, 1.6, R[0], "x", 32)          # over the door: Jypta_Goat, set by intro.gd at (816.5, 200, 262)
    for x, y, h, rr, cap in ((-6, 3, 92, 26, 1), (4, 4.6, 120, 30, 1), (12.5, 3, 104, 28, 1), (20, 4.6, 74, 27, 0), (27, 2.6, 112, 28, 1), (9, 21, 60, 30, 0), (21, 23, 88, 27, 1), (1, 26, 40, 34, 0)): mound(P, x, y, rr, 26, -52, int(x * 7 + 99), rock); column(P, st, x, y, -32, -32 + h, 9, bool(cap), g.uniform(-.06, .06), int(x * 3 + 77))
    for x, y, h, cap in ((35, 20, 92, 1), (40, 24, 60, 0), (34, 5, 104, 1), (41, 5, 120, 1), (38, 27, 100, 1)): column(P, st, x, y, -4, h, 10, bool(cap), g.uniform(-.05, .05), int(x * 5 + y))
    # the shore: lawn under the wood, a low cliff towards the sea
    gr = grass(P); L = []; N = 34
    for j in range(N + 1): y = -34 + 92 * j / N; L.append((31.2 + 1.6 * math.sin(y * .33) + .9 * math.sin(y * .9 + 1) + (2.5 if not 8 < y < 17 else 0), y))
    for (xa, ya), (xb, yb) in zip(L, L[1:]):
        P.face([V3((16 * xa, -16 * ya, 0)), V3((16 * xb, -16 * yb, 0)), V3((16 * 96, -16 * yb, 0)), V3((16 * 96, -16 * ya, 0))], [(16 * u / 128, -16 * v / 128) for u, v in ((xa, ya), (xb, yb), (96, yb), (96, ya))], gr)
        P.face([V3((16 * xa - 9, -16 * ya, -56)), V3((16 * xb - 9, -16 * yb, -56)), V3((16 * xb, -16 * yb, 0)), V3((16 * xa, -16 * ya, 0))], [(ya / 8, -.5), (yb / 8, -.5), (yb / 8, 0), (ya / 8, 0)], rock); mound(P, xa - .5, ya, g.uniform(12, 24), g.uniform(24, 46), -54, int(ya * 9 + 500), rock)
    return P
def deep():
    """140: he comes out of the hole in the wall in the north and goes from pillar to pillar to the south"""
    P = Piece("Jypta_Deep", 140); g = np.random.default_rng(140); R = GREY(P); st = pebble_stone(P, "jypta_column", (150, 158, 150), (92, 118, 70)); D = -420      # far below the way: the dark (height fog, intro.gd) swallows it, no end to be seen (user 2026-12-24)
    K.wall(P, 16 * 26, D, 430, T((16 * 11, -16 * 7.6, 0)), 0, 3.4, holes=[(328 - 16 * 11, 128)]); K.mouth(P, 328 - 16 * 11, 128, T((16 * 11, -16 * 7.6, 0)), g); K.wall(P, 16 * 36, D, 430, T((16 * 11, -16 * 43.6, 0)) @ Rz(math.pi / 2), 40, 3.4)
    block(P, R, 20, 7.4, 23, 11, D, 128)
    for x, y, z in ((20.5, 13.5, 64), (20.5, 15.4, 96), (21.5, 28.5, 128)): column(P, st, x, y, D, z - 11, 9.6, True, 0, int(x * 3 + y))      # the head of a column ends 11 above its shaft: its top is where he stands (user 2026-12-24: he sank into some)
    block(P, R, 22.6, 14.6, 23.8, 16, D, 16); block(P, R, 19.2, 16, 21, 17.4, D, 128); block(P, R, 17.4, 14.4, 19.2, 17.4, D, 188); block(P, R, 22, 31, 23.4, 33.2, D, 96); block(P, R, 17.2, 31, 19, 35.4, D, 128)
    K.wall(P, 16 * 17.6, D, 430, T((16 * 17.2, -16 * 43.6, 0)) @ Rz(math.pi / 2), 90, 3.4, holes=[(16 * 43.6 - 523, 128)]); K.mouth(P, 16 * 43.6 - 523, 128, T((16 * 17.2, -16 * 43.6, 0)) @ Rz(math.pi / 2), g); dk_ = plain(P, "cave_dark", (4, 5, 4), 1, 0, .02, 61); x_, y_ = 16 * 17.2, -523; [P.box(*q, .05, dk_, "x", 32) for q in ((x_ - 46, x_ - 45, y_ - 30, y_ + 30, 118, 190), (x_ - 46, x_ - 9, y_ - 30, y_ - 29, 118, 190), (x_ - 46, x_ - 9, y_ + 29, y_ + 30, 118, 190), (x_ - 46, x_ - 9, y_ - 30, y_ + 30, 189, 190), (x_ - 46, x_ + 1, y_ - 30, y_ + 30, 118, 127.9))]      # a dark passage behind it; the rock comes forward here; the way to the treasure lies behind the last block, as in the original
    vine(P, 21, 16.5, 16, 134, 1, 0, 3); vine(P, 19, 32.6, 64, 134, 1, 0, 5); vine(P, 18.4, 17.4, -60, 180, 0, -1, 7)
    for x, y, z, r in ((27, 12, 40, 11), (30, 20, 96, 12), (28, 29, -10, 10), (32, 34, 70, 12), (14.5, 22, 60, 10), (15, 27, 20, 11), (25.5, 38, 30, 11)): column(P, st, x, y, D, z, r, z % 20 == 0, 0, int(x * 11))
    return P
def vault():
    P = Piece("Jypta_Vault", 141); B = mats(P, "vault", (58, 78, 128), (18, 24, 48), (52, 84, 78), (40, 84, 60)); D = -420; g = np.random.default_rng(141)
    block(P, B, 27, 32, 44, 33, D, 48); dk_ = plain(P, "vault_dark", (5, 7, 14), 1, 0, .02, 51); P.box(16 * 44 - 1.2, 16 * 44 - .6, -16 * 33.2, -16 * 31.8, 48, 92, .05, dk_, "x", 32); [P.box(16 * 44 - 7, 16 * 44 + 1, -16 * y - 4, -16 * y + 4, 44, 94, 1.0, B[0], "z", 32) for y in (31.6, 33.4)]; P.box(16 * 44 - 8, 16 * 44 + 1, -16 * 33.8, -16 * 31.2, 92, 102, 1.2, B[0], "y", 32); block(P, B, 23, 32, 24, 33, D, 48); block(P, B, 16, 31, 18, 34, D, 144); block(P, B, 16, 31, 17, 34, 144, 160); block(P, B, 17, 31, 18, 32, 144, 160); block(P, B, 17, 33, 18, 34, 144, 160); block(P, B, 13, 30, 16, 35, D, 192); block(P, B, 13, 32, 15, 33, 192, 208)
    for a in (30, 34.2): block(P, B, 12.2, a, 13.4, a + 1, D, 250)
    dk = lambda: brickwork("vault_far", (34, 44, 74), (12, 16, 32), 8, 4, 9, moss=(26, 48, 44)); s = own(P, "vault_far", dk)
    for (x0, y0), (x1, y1) in (((8, 24), (44, 24)), ((8, 44), (8, 24)), ((44, 24), (44, 46)), ((44, 46), (8, 46))): L = 16 * math.hypot(x1 - x0, y1 - y0); P.face([V3((16 * x0, -16 * y0, D)), V3((16 * x1, -16 * y1, D)), V3((16 * x1, -16 * y1, 620)), V3((16 * x0, -16 * y0, 620))], [(0, D / 32), (L / 32, D / 32), (L / 32, 620 / 32), (0, 620 / 32)], s)
    glow = plain(P, "vault_crystal", (90, 150, 255), .15, 0, .05, 31, ((70, 130, 255), 1.1))
    for x, y, z, r in [(11 + 3.7 * i, 24.5 + .4 * math.sin(i), 90 + 60 * math.sin(i * 2.3), 7 + 3 * math.sin(i * 1.7)) for i in range(9)] + [(8.6, 27 + 4 * i, 110 + 50 * math.sin(i * 1.9 + 1), 8) for i in range(4)] + [(43.4, 26 + 3.3 * i, 200 + 60 * math.sin(i * 2.1 + 2), 9) for i in range(6)]:
        for k in range(5): a = g.uniform(0, 6.28); d = V3((g.uniform(-.5, .5), g.uniform(-.5, .5), g.choice((-1, 1)) * g.uniform(.7, 1.3))).normalized(); L = r * g.uniform(1.0, 2.2); b = V3((16 * x + g.uniform(-6, 6), -16 * y + g.uniform(-6, 6), z)); u = d.orthogonal().normalized(); v = d.cross(u); R_ = [b + d * L * .55 + (u * math.cos(tau * i / 5) + v * math.sin(tau * i / 5)) * r * .24 for i in range(6)]; [P.face([b, R_[i + 1], R_[i]], [(0, 0)] * 3, glow) or P.face([R_[i], R_[i + 1], b + d * L], [(0, 0)] * 3, glow) for i in range(5)]
    return P
def idol():
    """read on the item sprite 221 a12 f20: a stout ape like figure that crouches, the head large and round, one hand on its knee, the other holds a ball before the chest"""
    P = Piece("Jypta_Idol_Study", 221); c = Clay(); b, t = c.blob, c.tube
    b((0, .4, 4.6), 4.3, (1.05, .95, 1.0)); b((0, -.6, 7.4), 3.4, (1.12, .92, .95)); b((0, -.9, 11.4), 3.0, (1.0, 1.0, 1.0)); b((0, -3.0, 10.4), 1.7, (1.2, .9, .8)); b((0, 2.6, 3.0), 2.4, (1.3, .9, .9)); c.lathe((0, 0, 0), [(.02, 0), (5.2, 0), (5.5, .7), (5.2, 1.5), (.02, 1.6)], 28)
    for s in (-1, 1): t([V3((s * 2.4, .6, 3.4)), V3((s * 4.3, -2.6, 5.4)), V3((s * 3.4, -3.6, 1.9))], [1.9, 1.6, 1.3], 12); b((s * 3.3, -4.4, 1.7), 1.3, (1.0, 1.35, .7)); b((s * 2.9, -.4, 12.0), .95, (.6, 1, 1.1)); b((s * 1.1, -3.3, 12.0), .55)
    t([V3((-3.3, -.6, 8.6)), V3((-4.6, -2.4, 6.6)), V3((-3.9, -3.6, 5.2))], [1.25, 1.1, .95], 10); t([V3((3.3, -.6, 8.6)), V3((4.3, -2.8, 7.4)), V3((1.6, -4.2, 6.9))], [1.25, 1.1, .95], 10); b((.4, -4.4, 6.9), 1.7); t([V3((-1.6, -2.2, 13.0)), V3((0, -3.0, 13.2)), V3((1.6, -2.2, 13.0))], [.5, .6, .5], 8)
    c.into(P, gold(P), .30, 3, 3600); return P
COAST = [(-486, 75), (-450, 45), (-500, -65), (-460, -115), (-361, -185), (-208, -262), (-118, -310), (-78, -300), (-29, -380), (-2, -350), (9, -240), (-29, -172), (16, -145), (97, -148), (196, -138), (267, -185), (287, -255), (254, -325), (258, -365), (375, -318), (402, -275), (430, -255), (438, -172), (492, -170), (483, -88), (447, -35), (402, 45), (357, 130), (294, 225), (222, 290), (106, 370), (-29, 395), (-181, 345), (-316, 240), (-432, 140)]
def island():
    """Mercator Island after the island map of the original (user 2026-12-24), drawn over on it: broad, the volcano left of the middle and far back with a broken top and deep furrows, dark woods all round it, brown cliffs, the bay in the
    south with the town of Mercator at its head, a tongue of land on both sides of the bay with a tower each, Ryuma on the eastern one, the villages, the dome by the lake; round it the light rings of the shallow water.  1000 across, sea at z 0"""
    from mathutils import noise
    P = Piece("Island", 149); n = 170; R = 560.0; f = lambda x, y, s, k: noise.fractal(V3((x / s + k, y / s, k * 1.7)), 1.0, 2.1, 4); C2 = np.array(COAST, float); N = 1024
    def field(xs, ys):                                      # signed distance to the coast, + = land
        X, Y = np.meshgrid(xs, ys); wx = 9 * np.sin(Y / 31.) + 6 * np.sin(X / 17. + 1) + 4 * np.sin((X + Y) / 9.); wy = 9 * np.sin(X / 27. + 2) + 6 * np.sin(Y / 15.) + 4 * np.sin((X - Y) / 8.); X = X + wx * .8; Y = Y + wy * .8; d = np.full(X.shape, 1e9); ins = np.zeros(X.shape, bool)
        for a, b in zip(C2, np.roll(C2, -1, 0)):
            e = b - a; t = np.clip(((X - a[0]) * e[0] + (Y - a[1]) * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(X - a[0] - t * e[0], Y - a[1] - t * e[1])); c = (a[1] > Y) != (b[1] > Y); ins ^= c & (X < (b[0] - a[0]) * (Y - a[1]) / (b[1] - a[1] + 1e-9) + a[0])
        return np.where(ins, d, -d)
    PX, PY = -18., 165.; ss = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1))
    TOWNS = [(-307, 165, 3), (-293, -140, 3), (330, -292, 6), (452, -100, 3), (338, 120, 3)]
    def land(xs, ys):
        D = field(xs, ys); X, Y = np.meshgrid(xs, ys); r = np.hypot(X - PX, (Y - PY) * 1.06); a = np.arctan2(Y - PY, X - PX); fur = .55 * np.abs(np.sin(9 * a + 1.3 * np.sin(3 * a))) + .3 * np.abs(np.sin(17 * a + r / 60.)) + .25 * np.abs(np.sin(31 * a + r / 40.))
        base = 30 * ss(0, 20, D) + 26 * ss(20, 190, D); cone = 345 * np.clip(1 - r / 265., 0, 1) ** 1.42; cone = np.where(r < 27, np.minimum(cone, 345 * (1 - 27 / 265.) ** 1.42 - 14 * (1 - r / 27.) - 7 * np.sin(3 * a) * (r / 27.)), cone); furrow = fur * 26 * ss(24, 110, r) * (1 - ss(170, 275, r)); t = np.vectorize(lambda x, y: f(x, y, 95., 2))(X[::8, ::8], Y[::8, ::8]); T_ = np.kron(t, np.ones((8, 8)))[:X.shape[0], :X.shape[1]]
        for _ in range(3): T_ = (np.roll(T_, 4, 0) + np.roll(T_, -4, 0) + np.roll(T_, 4, 1) + np.roll(T_, -4, 1) + 2 * T_) / 6
        wood = ss(-.72, -.42, T_) * ss(24, 44, D + 10 * np.sin(X / 23.) + 8 * np.sin(Y / 19.)) * (1 - ss(66, 84, cone + 14 * T_))
        for x, y, k in TOWNS + [(60, -92, 9), (-177, 196, 5)]: wood = wood * ss(20 + 3 * k, 32 + 4 * k, np.hypot(X - x, (Y - y) * 1.2))
        return np.where(D > 0, base + cone - furrow, np.maximum(D * .8, -14)), wood, D, r, a, fur
    q = np.linspace(-R, R, N); H, W, D, RR, A, F = land(q, q); rng = np.random.default_rng(3); pick = lambda M, x, y: float(M[int(np.clip((y + R) / (2 * R) * (N - 1), 0, N - 1)), int(np.clip((x + R) / (2 * R) * (N - 1), 0, N - 1))])
    X_, Y_, t_ = K.grid(); a_, id_ = K.cells2(X_, Y_, 128, 3.4, 77); a_ = np.array(a_); id_ = np.array(id_); m_ = a_.shape[0]; ix = (np.arange(N) * 2.2 % m_).astype(int); crown = 1 - np.clip(a_[np.ix_(ix, ix)] * 0 + (id_[np.ix_(ix, ix)]), 0, 1); edge = np.clip(a_[np.ix_(ix, ix)] * 2.2, 0, 1)
    def make():
        lay = lambda c, m, col: c * (1 - np.clip(m, 0, 1)[..., None]) + np.array(col, float) * np.clip(m, 0, 1)[..., None]; no = rng.normal(0, 1, (N, N)); HH = H + W * (6 + 9 * edge); gy, gx = np.gradient(HH, q[1] - q[0]); steep = np.hypot(gx, gy)
        c = np.zeros((N, N, 3)) + np.array((150., 104, 60)); c = lay(c, F * ss(20, 80, RR) * (1 - ss(150, 290, RR)) * .9, (92, 58, 34)); c = lay(c, (1 - ss(0, 60, RR)) * .5, (120, 78, 48)); strat = .5 + .5 * np.sin((np.meshgrid(q, q)[0] * .9 + np.meshgrid(q, q)[1] * .35) / 3.1 + 2 * F); c = lay(c, (D > 0) * (1 - ss(18, 44, D)) * strat * .75, (98, 62, 36))
        g = np.stack([np.interp(crown, (0, 1), v) for v in ((26, 58), (66, 110), (36, 54))], -1); g = g * (.58 + .5 * edge)[..., None]; w = np.clip(W * 1.6 - .25, 0, 1)[..., None]; c = c * (1 - w) + g * w; lit = np.clip(1 + .42 * (gx * .8 + gy * .5) / np.sqrt(1 + steep ** 2), .5, 1.45); c = c * (lit * (1 + .04 * no))[..., None]
        s_ = -D; sea = np.zeros((N, N, 3)) + np.array((86., 156, 204)); wob = s_ + 5 * np.sin(A * 23) + 4 * np.sin(A * 41 + 1); sea = lay(sea, ss(26, 34, wob) * (1 - ss(46, 58, wob)), (44, 104, 176)); sea = lay(sea, ss(66, 74, wob) * (1 - ss(82, 96, wob)), (62, 128, 190)); sea = lay(sea, 1 - ss(12, 22, wob), (128, 196, 224)); sea = lay(sea, 1 - ss(3, 6.5, wob), (240, 246, 248)); sea = lay(sea, ss(9, 10.5, wob) * (1 - ss(11.5, 13, wob)) * .8, (226, 240, 246)); sea = lay(sea, ss(84, 112, wob), (45, 119, 158))
        return G.material("island_ground", np.where((D > 0)[..., None], c, sea), .95)
    s = own(P, "island_ground", make); xs = np.linspace(-R, R, n + 1); uv = lambda x, y: ((x + R) / (2 * R), (y + R) / (2 * R)); top = lambda x, y: pick(H, x, y) + pick(W, x, y) * (9 + 5 * math.sin(x / 5.) * math.sin(y / 6.)) if pick(D, x, y) > 0 else .4
    Z = [[top(x, y) for x in xs] for y in xs]
    for j in range(n):
        for i in range(n):
            q4 = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if max(pick(D, xs[a], xs[b]) for a, b in q4) > -(118 + 12 * math.sin(math.atan2(xs[j], xs[i]) * 9)): P.face([V3((xs[a], xs[b], Z[b][a])) for a, b in q4], [uv(xs[a], xs[b]) for a, b in q4], s)
    wall = plain(P, "isl_wall", (176, 176, 178), .9, 0, .05, 41); roof = plain(P, "isl_roof", (206, 84, 46), .8, 0, .05, 42); dark = plain(P, "isl_gate", (96, 96, 104), .9, 0, .05, 43); lake = plain(P, "isl_lake", (110, 96, 220), .2, 0, .02, 44)
    def house(x, y, w, h, z=None):
        z = pick(H, x, y) - 2 if z is None else z; P.box(x - w, x + w, y - w * .8, y + w * .8, z, z + h, .3, wall, "x", 32); t = z + h + w * .9; c = [V3((x - w * 1.15, y - w, z + h)), V3((x + w * 1.15, y - w, z + h)), V3((x + w * 1.15, y + w, z + h)), V3((x - w * 1.15, y + w, z + h))]; a, b = V3((x - w * .5, y, t)), V3((x + w * .5, y, t)); P.face([c[0], c[1], b, a], [(0, 0), (1, 0), (1, 1), (0, 1)], roof); P.face([c[2], c[3], a, b], [(0, 0), (1, 0), (1, 1), (0, 1)], roof); P.face([c[1], c[2], b], [(0, 0), (1, 0), (.5, 1)], roof); P.face([c[3], c[0], a], [(0, 0), (1, 0), (.5, 1)], roof)
    def tower(x, y, r, h, z=None, cap=True):
        z = pick(H, x, y) - 3 if z is None else z; P.tube([V3((x, y, z)), V3((x, y, z + h))], r, wall, 10, vlen=32); P.tube([V3((x, y, z + h)), V3((x, y, z + h + r * .9))], r * 1.25, wall, 10, vlen=32)
        if cap: P.blob((x, y, z + h + r * 1.5), r * 1.0, roof, (1, 1, 1.0), 10, 6)
    for x, y, k in TOWNS:
        for i in range(k): house(x + (i % 3 - 1) * 21, y - (i // 3) * 20 + 5 * (i % 2), 8.5, 10)
    z = 34; P.box(12, 108, -78, -70, z - 6, z + 34, .5, wall, "x", 32); P.box(12, 20, -134, -70, z - 14, z + 24, .5, wall, "y", 32); P.box(100, 108, -134, -70, z - 14, z + 24, .5, wall, "y", 32); P.box(34, 84, -72, -52, z, z + 48, .6, wall, "x", 32); P.box(46, 72, -74, -70, z, z + 26, .2, dark, "x", 32); P.box(12, 108, -140, -132, z - 26, z + 6, .5, wall, "x", 32)
    for x, y, h in ((16, -74, 62), (104, -74, 62), (16, -136, 50), (104, -136, 50), (124, -104, 54)): tower(x, y, 8, h, z - 20)
    for i in range(6): house(34 + 26 * (i % 3), -120 + 22 * (i // 3), 8, 11, z - 4)
    tower(-30, -250, 7, 46); tower(262, -318, 7, 46); P.blob((-177, 200, pick(H, -177, 200) + 3), 22, wall, (1.15, .9, .8), 16, 9); P.blob((-190, 176, pick(H, -190, 176) - 1), 24, lake, (1.2, .6, .12), 16, 6)
    return P
L = {"Island": island, "Jypta_Out": outside, "Jypta_Deep": deep, "Jypta_Vault": vault, "Jypta_Goat": goat_head}; objs = []
if "Jypta_Idol_Study" in ONLY: L["Jypta_Idol_Study"] = idol
for n, f in L.items():
    if ONLY and n not in ONLY: continue
    P = f(); o = P.build(48); G.export(o, P.name); objs.append(o)
    if n == "Island": G.group_sheet([o], "insel", 1300, (1600, 1000), ((0, 27), (0, 60)), samples=16, floor=(.10, .22, .34))
    if n == "Jypta_Idol_Study": G.group_sheet([o], "goetze", 30, (900, 900), ((20, 20),), samples=24, floor=(.05, .05, .06))
