"""STAGES OF THE OPENING (rooms 139 140 141, 2026-12-24): the ruins of Jypta.   ONLY=Jypta_Out[,Jypta_Deep,Jypta_Vault,Jypta_Idol] python3 remake/tools/build_asset.py intro_stages
Jypta_Out    139: broken sandstone bridge over the sea, grey stepped causeway before the temple, columns on rocks.   Jypta_Deep  140: pillars of stone in an abyss, vines to climb.   Jypta_Vault  141: treasure tower of blue black brick.
Heights and places that somebody steps on are the map's (tools/intro_tracks.py moves the figures); everything else is our own scenery.  Origin = height map (0, 0), x east, y = minus south, z = the game's height.   LOCAL like all rooms.
Jypta_Idol   item 'Statue of Jypta': crouching golden idol, 15 high, origin = middle of its foot."""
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
    P.box(16 * 50.1, 16 * 51.2, -16 * 14.9, -16 * 10.1, 214, 234, 1.6, R[0], "x", 32); au = gold(P)          # the ram's head over the door
    for s in (-1, 1): P.tube([V3((16 * 50 - 1 - .3 * k, -200 + s * y, z)) for k, (y, z) in enumerate(((3, 262), (10, 270), (17, 268), (20, 259), (15, 251), (9, 254), (10, 260)))], [3.4, 3.8, 3.5, 3.0, 2.4, 1.8, 1.2], au, 10); P.blob((16 * 50 - 4, -200 + s * 3.4, 255), 1.5, plain(P, "jypta_eye", (190, 30, 20), .3, 0, .05, 6), (1, 1, 1), 10, 7)
    for z, r, w in ((258, 6.5, 1.0), (250, 5.2, .9), (243, 3.8, .85)): P.blob((16 * 50 - 1, -200, z), r, au, (.8, w, 1.0), 16, 10)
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
    P = Piece("Jypta_Deep", 140); g = np.random.default_rng(140); R = GREY(P); st = pebble_stone(P, "jypta_column", (150, 158, 150), (92, 118, 70)); D = -150
    K.wall(P, 16 * 26, D, 300, T((16 * 11, -16 * 7.6, 0)), 0, 3.4, holes=[(16 * 21.5 - 16 * 11, 128)]); K.mouth(P, 16 * 21.5 - 16 * 11, 128, T((16 * 11, -16 * 7.6, 0)), g); K.wall(P, 16 * 36, D, 300, T((16 * 11, -16 * 43.6, 0)) @ Rz(math.pi / 2), 40, 3.4)
    block(P, R, 20, 7.4, 23, 11, D, 128)
    for x, y, z in ((20.5, 13.5, 64), (20.5, 15.4, 96), (21.5, 28.5, 128)): column(P, st, x, y, D, z, 9.6, True, 0, int(x * 3 + y)); P.box(16 * x - 11, 16 * x + 11, -16 * y - 11, -16 * y + 11, z - 5, z, .9, R[0], "x", 32)
    block(P, R, 22.6, 14.6, 23.8, 16, D, 16); block(P, R, 19.2, 16, 21, 17.4, D, 128); block(P, R, 17.4, 14.4, 19.2, 17.4, D, 188); block(P, R, 22, 31, 23.4, 33.2, D, 96); block(P, R, 17.2, 31, 19, 35.4, D, 128); block(P, R, 14.4, 31, 17.2, 36.6, D, 210)
    vine(P, 21, 16.5, 16, 134, 1, 0, 3); vine(P, 19, 32.6, 64, 134, 1, 0, 5); vine(P, 18.4, 17.4, -60, 180, 0, -1, 7); vine(P, 16, 36.6, 10, 204, 0, -1, 9)
    for x, y, z, r in ((27, 12, 40, 11), (30, 20, 96, 12), (28, 29, -10, 10), (32, 34, 70, 12), (14.5, 22, 60, 10), (15, 27, 20, 11), (25.5, 38, 30, 11)): column(P, st, x, y, D, z, r, z % 20 == 0, 0, int(x * 11))
    return P
def vault():
    P = Piece("Jypta_Vault", 141); B = mats(P, "vault", (58, 78, 128), (18, 24, 48), (52, 84, 78), (40, 84, 60)); D = -170; g = np.random.default_rng(141)
    block(P, B, 27, 32, 40, 33, D, 48); block(P, B, 23, 32, 24, 33, D, 48); block(P, B, 16, 31, 18, 34, D, 144); block(P, B, 16, 31, 17, 34, 144, 160); block(P, B, 17, 31, 18, 32, 144, 160); block(P, B, 17, 33, 18, 34, 144, 160); block(P, B, 13, 30, 16, 35, D, 192); block(P, B, 13, 32, 15, 33, 192, 208)
    for a in (30, 34.2): block(P, B, 12.2, a, 13.4, a + 1, D, 250)
    dk = lambda: brickwork("vault_far", (34, 44, 74), (12, 16, 32), 8, 4, 9, moss=(26, 48, 44)); s = own(P, "vault_far", dk)
    for (x0, y0), (x1, y1) in (((8, 24), (44, 24)), ((8, 44), (8, 24)), ((44, 24), (44, 46)), ((44, 46), (8, 46))): L = 16 * math.hypot(x1 - x0, y1 - y0); P.face([V3((16 * x0, -16 * y0, D)), V3((16 * x1, -16 * y1, D)), V3((16 * x1, -16 * y1, 330)), V3((16 * x0, -16 * y0, 330))], [(0, D / 32), (L / 32, D / 32), (L / 32, 330 / 32), (0, 330 / 32)], s)
    glow = plain(P, "vault_crystal", (90, 150, 255), .15, 0, .05, 31, ((70, 130, 255), 1.1))
    for x, y, z, r in [(11 + 3.7 * i, 24.5 + .4 * math.sin(i), 90 + 60 * math.sin(i * 2.3), 7 + 3 * math.sin(i * 1.7)) for i in range(9)] + [(8.6, 27 + 4 * i, 110 + 50 * math.sin(i * 1.9 + 1), 8) for i in range(4)] + [(43.4, 26 + 3.3 * i, 200 + 60 * math.sin(i * 2.1 + 2), 9) for i in range(6)]:
        for k in range(5): a = g.uniform(0, 6.28); d = V3((g.uniform(-.5, .5), g.uniform(-.5, .5), g.choice((-1, 1)) * g.uniform(.7, 1.3))).normalized(); L = r * g.uniform(1.0, 2.2); b = V3((16 * x + g.uniform(-6, 6), -16 * y + g.uniform(-6, 6), z)); u = d.orthogonal().normalized(); v = d.cross(u); R_ = [b + d * L * .55 + (u * math.cos(tau * i / 5) + v * math.sin(tau * i / 5)) * r * .24 for i in range(6)]; [P.face([b, R_[i + 1], R_[i]], [(0, 0)] * 3, glow) or P.face([R_[i], R_[i + 1], b + d * L], [(0, 0)] * 3, glow) for i in range(5)]
    return P
def idol():
    """read on the item sprite 221 a12 f20: a stout ape like figure that crouches, the head large and round, one hand on its knee, the other holds a ball before the chest"""
    P = Piece("Jypta_Idol", 221); c = Clay(); b, t = c.blob, c.tube
    b((0, .4, 4.6), 4.3, (1.05, .95, 1.0)); b((0, -.6, 7.4), 3.4, (1.12, .92, .95)); b((0, -.9, 11.4), 3.0, (1.0, 1.0, 1.0)); b((0, -3.0, 10.4), 1.7, (1.2, .9, .8)); b((0, 2.6, 3.0), 2.4, (1.3, .9, .9)); c.lathe((0, 0, 0), [(.02, 0), (5.2, 0), (5.5, .7), (5.2, 1.5), (.02, 1.6)], 28)
    for s in (-1, 1): t([V3((s * 2.4, .6, 3.4)), V3((s * 4.3, -2.6, 5.4)), V3((s * 3.4, -3.6, 1.9))], [1.9, 1.6, 1.3], 12); b((s * 3.3, -4.4, 1.7), 1.3, (1.0, 1.35, .7)); b((s * 2.9, -.4, 12.0), .95, (.6, 1, 1.1)); b((s * 1.1, -3.3, 12.0), .55)
    t([V3((-3.3, -.6, 8.6)), V3((-4.6, -2.4, 6.6)), V3((-3.9, -3.6, 5.2))], [1.25, 1.1, .95], 10); t([V3((3.3, -.6, 8.6)), V3((4.3, -2.8, 7.4)), V3((1.6, -4.2, 6.9))], [1.25, 1.1, .95], 10); b((.4, -4.4, 6.9), 1.7); t([V3((-1.6, -2.2, 13.0)), V3((0, -3.0, 13.2)), V3((1.6, -2.2, 13.0))], [.5, .6, .5], 8)
    c.into(P, gold(P), .30, 3, 3600); return P
def island():
    """the island as Nigel sees it from the bird (official picture vogel_intro.jpg): a brown broken mountain that stands out of green hills, bays in the coast.  1000 across, sea at z 0; far away only"""
    from mathutils import noise
    P = Piece("Island", 149); n = 150; R = 500.0; f = lambda x, y, s, k: noise.fractal(V3((x / s + k, y / s, k * 1.7)), 1.0, 2.1, 4); rows = []; hs = np.zeros((n + 1, n + 1))
    def h(x, y):
        d = math.hypot(x, y * 1.15) / R; a = math.atan2(y, x); coast = .80 + .10 * math.sin(3 * a + 1) + .07 * math.sin(5 * a) + .16 * f(x, y, 260, 1); land = coast - d; q = 46 * max(0, land) ** .55 * (1.1 + .5 * f(x, y, 120, 2)) if land > 0 else 420 * land
        m = math.hypot(x + 40, y - 30) / 210; peak = max(0, 1 - m) ** 1.35 * 330 * (1 + .35 * f(x, y, 70, 3)) * (1 - .30 * max(0, 1 - abs(m - .10) / .10)); m2 = math.hypot(x - 190, y + 90) / 120; return q + peak + max(0, 1 - m2) ** 1.3 * 90 * (1 + .4 * f(x, y, 50, 5)) - 2
    X = [-R * 1.1 + 2.2 * R * i / n for i in range(n + 1)]; Z = [[h(x, y) for x in X] for y in X]
    def make():
        N = 768; q = np.linspace(-R * 1.1, R * 1.1, N); Zi = np.array([np.interp(q, X, r) for r in Z]); Zi = np.array([np.interp(q, X, Zi[:, i]) for i in range(N)]).T; gy, gx = np.gradient(Zi, q[1] - q[0]); steep = np.hypot(gx, gy); r = np.random.default_rng(3); no = r.normal(0, 1, (N, N)); c = np.zeros((N, N, 3)) + np.array((92., 132, 62)); lay = lambda c, m, col: c * (1 - np.clip(m, 0, 1)[..., None]) + np.array(col, float) * np.clip(m, 0, 1)[..., None]
        c = lay(c, (steep - .45) * 2.2 + (Zi - 110) / 60, (152, 108, 66)); c = lay(c, (steep - 1.2) * 1.2, (108, 74, 48)); c = lay(c, 1 - np.abs(Zi - 2) / 4.5, (222, 204, 150)); c = lay(c, (Zi < -1) * 1.0, (70, 140, 160)); sh = np.clip(1 + .28 * (gx - gy) / np.sqrt(1 + steep ** 2), .6, 1.4); return G.material("island_ground", c * (sh * (1 + .05 * no))[..., None], .95)
    s = own(P, "island_ground", make); P.grid([[V3((x, y, Z[j][i])) for i, x in enumerate(X)] for j, y in enumerate(X)], [[((x + R * 1.1) / (2.2 * R), (y + R * 1.1) / (2.2 * R)) for x in X] for y in X], s); return P
L = {"Island": island, "Jypta_Out": outside, "Jypta_Deep": deep, "Jypta_Vault": vault, "Jypta_Idol": idol}; objs = []
for n, f in L.items():
    if ONLY and n not in ONLY: continue
    P = f(); o = P.build(48); G.export(o, P.name); objs.append(o)
    if n == "Jypta_Idol": G.group_sheet([o], "goetze", 30, (900, 900), ((20, 20),), samples=24, floor=(.05, .05, .06))
