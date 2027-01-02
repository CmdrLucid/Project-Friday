"""thieveskit.py - building kit of the THIEVES' HIDEOUT (rooms 184..225), read on the ROM pictures 2026-12-24.  The hideout has two graphics and both have been drawn before (user: same graphic, other palette = build once and swap):
  green rooms   tileset 5, palette 17 = the waterfall shrine itself: everything out of cavekit.py as it is (boulders, slabs of rock with moss, fitted stones)
  rock rooms    tileset 4, palette 13 = King Nole's cave (nolekit.py) in other colours: walls dark green rock with clumps of gold moss, stone violet grey, its sides away from the light dark green, ground green
New here: hewn walls with square doors (hall of the key door, cells, altar), green bricks, the altar, plates with a gem, chains, skulls, ladder, vine, dam.   Wall space as in cavekit.py: face y = 0 looks to -y, x along, z up."""
import math
import numpy as np
from mathutils import Vector as V3, Matrix
import gameprop as G, cavekit as C, nolekit as K
from joinery import own, plain, gold, iron
from groundkit import tilenoise
from crags import cells2
tau = math.tau; I = Matrix.Identity(4)

# ---- nolekit in the colours of the hideout: its pictures get names of their own (th_*), so nothing of King Nole's cave is written over -----------------------------------------------
class _Paint:                # stands in nolekit.py for the module gameprop: every material it makes goes through here
    MUL = {"nole_floor": (.68, .71, .99), "nole_earth": (.50, 1.12, .74), "nole_block": (.76, .76, 1.18)}
    def __getattr__(self, n): return getattr(G, n)
    def material(self, name, rgb, *a, **k):
        if name.startswith("nole_") and name not in ("nole_dark", "nole_tablet"): rgb = np.asarray(rgb, float) * np.array(self.MUL.get(name, (1, 1, 1)) if not name.startswith("nole_edge") else (.73, .75, 1.0)); name = "th_" + name[5:]
        return G.material(name, rgb, *a, **k)
def dress():
    K.G = _Paint(); K.EARTH = np.array((54., 74, 58)); K.OCHRE = np.array((78., 88, 58)); K.RED = np.array((40., 62, 58)); K.HOLLOW = np.array((10., 20, 20)); K.STONE = np.array((92., 100, 84)); K.MOSS = np.array((82., 88, 46)); K.LEAF = np.array((122., 116, 66)); K.LIGHT = np.array((186., 172, 116))
def dark(P):
    """faces away from the light: hewn rock, dark green with a breath of violet"""
    def make():
        X, Y, t = K.grid(); a, w = cells2((X + 1.5 * t(8, 191)) % K.S, (Y * .75 + 1.5 * t(8, 192)) % K.S, K.S, 7, 193); h = np.sqrt(np.clip(1 - (1 - np.clip(a / .7, 0, 1)) ** 2, 0, 1)); k = (.60 + .48 * h + .18 * (w - .5)) * (1 + .08 * t(5, 194) + .05 * t(1, 195)); v = np.clip(t(10, 196) + .4 * t(3, 197) - .15, 0, 1)[..., None] * .55
        c = np.array((54., 82, 70)) * (1 - v) + np.array((80., 84, 104)) * v; return G.material("th_dark", c * k[..., None], .92, normal=(h * 2.6 + .3 * t(1, 195)) * 1.2)
    return own(P, "th_dark", make)
def brick(P):
    from stonemaps import brickwork; return own(P, "th_brick", lambda: brickwork("th_brick", (56, 80, 46), (16, 28, 16), 16.0, 8.0, 7, moss=(84, 98, 56)))
def void(P): return own(P, "nole_dark", lambda: G.material("nole_dark", np.full((8, 8, 3), (7., 6, 6)), 1.0))
def quad(P, M, a, b, c, d, y, s, u0=0.0, scale=128.0): P.face([M @ V3(q) for q in ((a, y, c), (b, y, c), (b, y, d), (a, y, d))], [((u0 + a) / scale, c / scale), ((u0 + b) / scale, c / scale), ((u0 + b) / scale, d / scale), ((u0 + a) / scale, d / scale)], s)

def rocks(P, x0, x1, z0, z1, M=I, seed=1, holes=(), gap=.55):
    """wall of boulders as drawn (green rooms of the hideout, cave of Massan, lake shrine): big and small stones fitted into each other, each one a dome of its own, between them an even black joint; holes = [(x from, to, z from, to)].
    The older C.boulders are flat stones that lie over each other like leaves, no joint to be seen; the first version of these here stood out like balloons (user 2027-01-02: "fast ein bisschen zu plastisch"): flat and angular in the rock."""
    g = np.random.default_rng(seed + 50); W, H = x1 - x0, z1 - z0; pts = []; XY = np.zeros((9000, 3))
    for near, far, tries in ((18.0, 23.0, 1400), (11.5, 15.0, 3000), (7.0, 9.5, 6000)):      # big ones first, smaller ones into what is left
        for _ in range(int(tries * max(1.0, W * H / 20000))):
            r = g.uniform(near, far) / 2; x, z = g.uniform(-3, W + 3), g.uniform(-4, H + 1)
            if not len(pts) or (np.hypot(x - XY[:len(pts), 0], (z - XY[:len(pts), 1]) / 1.12) > (r + XY[:len(pts), 2]) * .90).all(): XY[len(pts)] = (x, z, r); pts.append((x, z, r))
    C_ = np.array([p[:2] for p in pts]); R_ = np.array([p[2] for p in pts]); n, m = 17, 5; back = own(P, "th_joint", lambda: G.material("th_joint", np.ones((8, 8, 3)) * np.array((6., 15, 11)), 1.0))
    X = sorted({x0, x1} | {min(max(q, x0), x1) for h in holes for q in h[:2]})
    for a, b in zip(X, X[1:]):
        Z = [z0] + [q for h in sorted(holes, key=lambda h: h[2]) if h[0] <= a and b <= h[1] for q in h[2:]] + [z1 - 3]
        for c, d in zip(Z[::2], Z[1::2]):
            if d - c > .1: P.face([M @ V3(q) for q in ((a - 3 * (a <= x0), 1.4, c), (b + 3 * (b >= x1), 1.4, c), (b + 3 * (b >= x1), 1.4, d), (a - 3 * (a <= x0), 1.4, d))], [(0, 0), (1, 0), (1, 1), (0, 1)], back)
    ang = np.arange(n) * tau / n; U = np.stack([np.cos(ang), np.sin(ang)], 1); hs = [(a - x0, b - x0, c - z0, d - z0) for a, b, c, d in holes]
    for i in range(len(pts)):
        p = C_[i]
        if any(a - 1 < p[0] < b + 1 and c - 1 < p[1] < d + 1 for a, b, c, d in hs): continue
        D_ = np.delete(C_, i, 0) - p; w = np.delete(R_, i); k = ((D_ ** 2).sum(1) + R_[i] ** 2 - w ** 2) / 2; f = U @ D_.T; R = np.where(f > 1e-6, k / np.maximum(f, 1e-6), 1e9).min(1)
        R = np.minimum(R, R_[i] * 2.4)
        with np.errstate(divide="ignore"):               # not over the foot and the ends of the wall, not into an opening
            lim = np.minimum(np.where(U[:, 0] > 1e-6, (W + 2.5 - p[0]) / U[:, 0], np.where(U[:, 0] < -1e-6, (-2.5 - p[0]) / U[:, 0], 1e9)), np.where(U[:, 1] > 1e-6, (H + 3 - p[1]) / U[:, 1], np.where(U[:, 1] < -1e-6, (0 - p[1]) / U[:, 1], 1e9)))
        R = np.minimum(R, np.maximum(lim, 0.0))
        for a, b, c, d in hs:
            if not (a - 30 < p[0] < b + 30 and c - 30 < p[1] < d + 30): continue
            t = np.arange(0.5, 30, .5)[:, None]; x, z = p[0] + U[:, 0] * t, p[1] + U[:, 1] * t; inn = (a < x) & (x < b) & (c < z) & (z < d); R = np.minimum(R, np.where(inn.any(0), .5 + .5 * inn.argmax(0), 1e9))
        R = R - gap; R = (.12 * np.roll(R, 1) + .76 * R + .12 * np.roll(R, -1)); R = np.minimum(R, 1.6 * R.mean())
        if R.min() < 1.0 or R.mean() < 1.8: continue
        tilt = g.uniform(-.13, .13, 2); deep = min(3.6, .26 * R.mean() + .9) * g.uniform(.75, 1.25); s = C.boulder_mat(P, int(g.choice(4, p=(.34, .24, .24, .18)))); uo, vo = g.random(2); ph = g.uniform(0, tau, 3); rows, uv = [], []
        for a in range(m + 1):
            q = (1 - (a / m)) ** .8; y = -deep * (1 - q ** 5) ** .55; row, tu = [], []
            for j in range(n + 1):
                j_ = j % n; e = R[j_] * q; x, z = p[0] + U[j_, 0] * e, p[1] + U[j_, 1] * e; b = .45 * math.sin(x * .55 + ph[0]) * math.sin(z * .5 + ph[1]) + .3 * math.sin(z * 1.1 + x * .4 + ph[2]) + tilt[0] * (x - p[0]) + tilt[1] * (z - p[1])
                row.append(M @ V3((x0 + x, 1.2 + y - b * (1 - q ** 4), z0 + z))); tu.append((uo + (x - p[0]) / 16, vo + (z - p[1]) / 16))
            rows.append(row); uv.append(tu)
        P.grid(rows, uv, s)
def hewn(P, L, z0, z1, M, s, edge, u0=0.0, holes=()):
    """wall of fitted or hewn stone with square doors: holes = [(middle, floor, width, height)]; a frame of worn stones round each, a dark way behind"""
    X = sorted({0.0, L} | {min(max(q, 0), L) for m, f, w, h in holes for q in (m - w / 2, m + w / 2)}); v = void(P)
    for a, b in zip(X, X[1:]):
        if b - a < .05: continue
        Z = [z0]
        for m, f, w, h in sorted(holes, key=lambda q: q[1]):
            if m - w / 2 <= a + .01 and b <= m + w / 2 + .01: Z += [f, f + h]
        Z.append(z1)
        for c, d in zip(Z[::2], Z[1::2]):
            if d - c > .1: quad(P, M, a, b, c, d, 0, s, u0)
    g = np.random.default_rng(int(u0 * 3 + L) % 9973)
    for m, f, w, h in holes:
        a, b = m - w / 2, m + w / 2; D = 26.0
        for x, sg in ((a, 1), (b, -1)): pts = [(x, 0, f), (x, D, f), (x, D, f + h), (x, 0, f + h)]; P.face([M @ V3(q) for q in (pts if sg > 0 else pts[::-1])], [((q[1] if sg > 0 else -q[1]) / 64, q[2] / 64) for q in (pts if sg > 0 else pts[::-1])], s)
        P.face([M @ V3(q) for q in ((a, 0, f + h), (b, 0, f + h), (b, D, f + h), (a, D, f + h))][::-1], [(0, 0), (.4, 0), (.4, .4), (0, .4)], s); quad(P, M, a, b, f - 2, f + h, D, v)
        for x, sg in ((a, -1), (b, 1)):                  # jambs of three or four worn stones, a lintel
            z = f
            while z < f + h - 2: q = min(f + h - z, g.uniform(9, 15)); q = f + h - z if f + h - z - q < 5 else q; k = g.uniform(3.4, 4.6); P.box(min(x, x + sg * k) + .1, max(x, x + sg * k) - .1, -1.7 + g.uniform(-.3, .2), 5, z + .15, z + q - .15, .9, edge(P, int(g.integers(4))), "z", 32, off=(g.random(), g.random()), M=M); z += q
        x = a - 4
        while x < b + 3.9: q = min(b + 4 - x, g.uniform(11, 18)); q = b + 4 - x if b + 4 - x - q < 7 else q; P.box(x + .1, x + q - .1, -2.0 + g.uniform(-.3, .2), 5, f + h + .1, f + h + 5.4 + g.uniform(-.4, .3), 1.0, edge(P, int(g.integers(4))), "x", 32, off=(g.random(), g.random()), M=M); x += q
def bars(P, M, x, z, w, h, y=-1.2):
    """portcullis as a drawn part (the thing that opens is a model of its own)"""
    for i in range(int(w // 6) + 1): X = x - w / 2 + 3 + 6 * i; X < x + w / 2 and P.tube([M @ V3((X, y, z)), M @ V3((X, y, z + h))], .8, iron(P), 8, vlen=16)

# ---- what hangs on the walls and lies about ---------------------------------------------------------------------------------------------------------------------------------------
def gem_plate(P, M, x, z, col, name):
    """black iron plate with a shining stone (197 blue, 216 yellow): behind it something sits that throws the spiked balls"""
    k = plain(P, "th_plate", (40, 40, 48), .5, .4, .1, 61); e = plain(P, "th_plate_rim", (150, 150, 160), .4, .4, .06, 62); s = plain(P, name, col, .2, 0, .05, 63, (col, 1.1)); w = plain(P, name + "_core", (246, 250, 255), .2, 0, .02, 64, ((236, 244, 255), 1.0))
    P.box(x - 7.6, x + 7.6, -2.4, 1, z - 7.6, z + 7.6, .7, k, "x", 32, M=M)
    for a, b, c, d in ((-7.0, 7.0, 5.6, 7.0), (-7.0, 7.0, -7.0, -5.6), (-7.0, -5.6, -5.6, 5.6), (5.6, 7.0, -5.6, 5.6)): P.box(x + a, x + b, -3.4, -2.2, z + c, z + d, .35, e, "x", 32, M=M)
    c = V3((x, -2.4, z)); o = [M @ (c + V3((3.9 * math.cos(tau * i / 8 + tau / 16), 0, 3.9 * math.sin(tau * i / 8 + tau / 16)))) for i in range(8)]; q = [M @ (c + V3((2.0 * math.cos(tau * i / 8 + tau / 16), -1.9, 2.0 * math.sin(tau * i / 8 + tau / 16)))) for i in range(8)]
    for i in range(8): j = (i + 1) % 8; P.face([o[i], o[j], q[j], q[i]], [(0, 0), (1, 0), (1, 1), (0, 1)], s)
    P.face(q, [(0, 0)] * 8, w)
def chain(P, M, x, z, n=5, cuff=True):
    """iron chain on a ring in the wall, a cuff at its end"""
    s = iron(P); P.tube([M @ V3((x + 1.5 * math.cos(a), -1.0 - .8 * math.sin(a), z + 1.5 * math.sin(a))) for a in np.linspace(0, tau, 13)[:-1]], .4, s, 7, closed=True)
    for i in range(n):
        c = V3((x, -1.6, z - 2.6 - 2.5 * i)); P.tube([M @ (c + (V3((.95 * math.cos(a), 0, 1.75 * math.sin(a))) if i % 2 else V3((0, .95 * math.cos(a), 1.75 * math.sin(a))))) for a in np.linspace(0, tau, 11)[:-1]], .36, s, 6, closed=True)
    if cuff: z -= 2.6 + 2.5 * n + 1.6; P.tube([M @ V3((x + 2.2 * math.cos(a), -2.2 + .5 * math.sin(a), z + 2.2 * math.sin(a))) for a in np.linspace(0, tau, 15)[:-1]], .62, s, 8, closed=True)
def skull(P, x, y, z, turn, k=1.0, M=I):
    """small skull on the floor (x, y game units, y south)"""
    b = plain(P, "th_bone", (214, 208, 186), .7, 0, .10, 65, size=16); d = void(P); T = M @ Matrix.Translation((x, -y, z)) @ Matrix.Rotation(turn, 4, "Z"); s = 2.3 * k
    P.blob(T @ V3((0, 0, s * 1.05)), s, b, (1.0, 1.12, .92), 12, 8, .03); P.blob(T @ V3((0, -s * .72, s * .50)), s * .62, b, (1.0, .75, .75), 9, 6, .03)
    for sg in (-1, 1): P.blob(T @ V3((sg * s * .40, -s * .92, s * 1.02)), s * .30, d, (1, .7, 1.1), 8, 5)
    P.blob(T @ V3((0, -s * 1.16, s * .66)), s * .13, d, (1, .7, 1.4), 6, 4)
def bone(P, x, y, z, turn, k=1.0):
    b = plain(P, "th_bone", (214, 208, 186), .7, 0, .10, 65, size=16); d = V3((math.cos(turn), math.sin(turn), 0)) * 2.6 * k; c = V3((x, -y, z + .7)); n = V3((-d.y, d.x, 0)).normalized() * .5; P.tube([c - d, c, c + d], .5 * k, b, 7)
    for e in (-1, 1):
        for q in (-1, 1): P.blob(c + d * e + n * q, .72 * k, b, (1, 1, 1), 7, 5)
def heap(P, x, y, z, g):     # the little heaps of the drawing: one to three skulls, bones between them
    for k in range(int(g.integers(1, 4))): a = g.uniform(0, tau); r = g.uniform(0, 5.5) if k else 0; skull(P, x + r * math.cos(a), y + r * math.sin(a), z, g.uniform(-.9, .9), g.uniform(.85, 1.15))
    for _ in range(int(g.integers(1, 4))): a = g.uniform(0, tau); bone(P, x + 6 * math.cos(a), y + 6 * math.sin(a), z, g.uniform(0, tau), g.uniform(.7, 1.0))
def tuft(P, x, y, z, g):
    """dry grass and a splinter or two, as drawn on the green ground"""
    s = plain(P, "th_straw", (134, 140, 96), .9, 0, .12, 66); n = int(g.integers(4, 8)); b = g.uniform(0, tau)
    for i in range(n):
        a = b + g.uniform(-1.9, 1.9); r = g.uniform(3.0, 6.0); c = V3((x + g.uniform(-1, 1), -y + g.uniform(-1, 1), z)); d = V3((math.cos(a), math.sin(a), 0)) * r; w = V3((-math.sin(a), math.cos(a), 0)) * .32; h = g.uniform(1.2, 2.6)
        q = [c + w, c - w, c + d * .55 - w * .7 + V3((0, 0, h)), c + d * .55 + w * .7 + V3((0, 0, h))]; t = c + d + V3((0, 0, h * .55)); P.face(q, [(0, 0), (1, 0), (1, 1), (0, 1)], s); P.face(q[::-1], [(0, 0), (1, 0), (1, 1), (0, 1)], s); P.face([q[3], q[2], t], [(0, 0), (1, 0), (.5, 1)], s); P.face([q[2], q[3], t], [(0, 0), (1, 0), (.5, 1)], s)
def ladder(P, M, x, z0, z1, w=13.6, post=4.0, y=-2.2):
    """iron ladder before the wall: rungs 5 apart, y = its distance before the face (-10 before the mossy wall of 185 / 186: its stones stand out up to 9.5, user 2026-12-25)"""
    s = iron(P)
    for e in (-1, 1):
        P.tube([M @ V3((x + e * w / 2, y, z0)), M @ V3((x + e * w / 2, y, z1 + post))], .75, s, 8, vlen=32)
        for z in np.arange(z0 + 12, z1, 40): P.tube([M @ V3((x + e * w / 2, y, z)), M @ V3((x + e * w / 2, 1, z))], .5, s, 6)
    for i in range(int((z1 - z0) / 5)): z = z0 + 4 + 5 * i; P.tube([M @ V3((x - w / 2, y, z)), M @ V3((x + w / 2, y, z))], .55, s, 7, vlen=16)
def vine(P, M, x, z0, z1, seed=3):
    """a vine up the wall: two stems wound round each other, leaves"""
    g = np.random.default_rng(seed); s = plain(P, "th_vine", (104, 126, 62), .85, 0, .16, 67, size=16); l = plain(P, "th_leaf", (110, 150, 62), .8, 0, .16, 68, size=16); n = max(6, int((z1 - z0) / 5)); f = g.uniform(0, 6, 3)
    mid = lambda z: V3((x + 1.6 * math.sin(z * .045 + f[0]) + .7 * math.sin(z * .13 + f[1]), -2.0, z))
    for ph, r in ((0, 1.05), (math.pi, .75)): P.tube([M @ (mid(z0 + (z1 - z0) * i / n) + V3((1.05 * math.cos(i * .85 + ph), -.7 * math.sin(i * .85 + ph), 0))) for i in range(n + 1)], r, s, 8, vlen=24)
    for i in range(int((z1 - z0) / 6)):
        z = z0 + 4 + 6 * i + g.uniform(-1.5, 1.5); e = 1 if i % 2 else -1; c = mid(z); d = V3((e * g.uniform(3.0, 5.0), -g.uniform(.3, 1.6), g.uniform(-.8, 2.0))); w = V3((0, -.5, 1.0)).normalized() * g.uniform(1.0, 1.6); p = [c, c + d * .45 - w, c + d, c + d * .45 + w]; q = [M @ v for v in p]; uv = [(0, .5), (.4, 0), (1, .5), (.4, 1)]; P.face(q, uv, l); P.face(q[::-1], uv, l)
def horns(P, M, x, z):       # the golden sign over the altar (219): horns that curl in over a drop, a blue stone in the middle
    s = plain(P, "th_sign", (240, 206, 60), .3, .2, .06, 69, ((230, 180, 40), .55)); b = plain(P, "th_sign_stone", (40, 90, 230), .2, 0, .05, 70, ((40, 100, 255), .8)); at = lambda a, c: M @ V3((x + a, -1.6, z + c))
    for e in (-1, 1): P.tube([at(e * a, c) for a, c in ((1.2, 1), (4.0, 1.6), (6.4, 3.6), (6.8, 7.0), (5.4, 9.4), (3.8, 8.4))], [1.2, 1.35, 1.25, 1.05, .8, .5], s, 9); P.tube([at(e * a, c) for a, c in ((1.5, -1), (5.0, -1.6), (7.2, .2))], [1.0, .9, .4], s, 8)
    P.tube([at(0, 1), at(0, -5), at(0, -10.5)], [1.6, 1.1, .3], s, 9); P.blob(at(0, 1.2), 2.3, s, (1, 1, 1), 12, 8); P.blob(M @ V3((x, -3.4, z + 1.2)), 1.25, b, (1, 1, 1), 10, 7)
def lamp_bowl(P, x, y, z):   # glowing yellow stone on a silver foot beside the altar cloth
    m = plain(P, "th_silver", (190, 194, 200), .35, .3, .06, 71); y_ = plain(P, "th_glow", (255, 222, 60), .3, 0, .03, 72, ((255, 210, 50), 1.6)); P.lathe((x, -y, z), [(.02, 0), (4.4, 0), (4.6, .8), (2.4, 1.4), (2.2, 2.2), (4.8, 3.2), (5.2, 4.2), (4.4, 4.1), (.02, 3.4)], m, 20); P.blob((x, -y, z + 5.2), 2.9, y_, (1, 1, .85), 16, 10); return V3((x, -y, z + 8))
def star_plate(P, x, y, z):  # the shining plate before the altar: who steps here is near the goddess
    f = plain(P, "th_star_frame", (18, 40, 120), .5, 0, .1, 73); s = plain(P, "th_star", (255, 226, 60), .3, 0, .04, 74, ((255, 214, 60), 1.3)); b = plain(P, "th_star_blue", (70, 130, 255), .3, 0, .05, 75, ((60, 130, 255), .8))
    P.box(x - 8, x + 8, -y - 8, -y + 8, z - .5, z + .3, .3, f, "x", 32)
    for col, r0, r1, h in ((b, 7.0, 3.4, .45), (s, 5.6, 2.0, .6)): P.face([V3((x + r * math.cos(a), -y + r * math.sin(a), z + h)) for a, r in [(math.pi / 4 * i, r0 if i % 2 == 0 else r1) for i in range(8)]], [(0, 0)] * 8, col)
def altar_cloth(P, x0, x1, y0, y1, z, fall):
    """blue cloth with a silver pattern over the altar table, hangs down over its front (towards +x)"""
    W, L = y1 - y0, x1 - x0 + fall
    def make():
        k = 14; X, Y = np.meshgrid((np.arange(int(W * k)) + .5) / k, (np.arange(int(L * k)) + .5) / k); r = np.random.default_rng(5); c = np.ones((*X.shape, 3)) * np.array((26., 46, 150)); lay = lambda c, m, col: c * (1 - np.clip(m, 0, 1)[..., None]) + np.array(col, float) * np.clip(m, 0, 1)[..., None]
        e = np.minimum(np.minimum(X, W - X), np.minimum(Y, L - Y)); c = lay(c, np.clip(1.4 - np.abs(e - 1.3) / .32, 0, 1), (206, 214, 232)); q = L / 3
        for i in range(3):
            u, v = np.abs(X - W / 2), np.abs(Y - q * (i + .5)); d = u + v; c = lay(c, np.clip(1.4 - np.abs(d - 4.6) / .4, 0, 1), (206, 214, 232)); c = lay(c, np.clip(1.4 - np.abs(np.hypot(u, v) - 1.7) / .4, 0, 1), (206, 214, 232)); c = lay(c, (d > 5.6) * (e > 2.2) * (np.abs(u - v) < .5), (150, 168, 220))
        return G.material("th_cloth", c * (1 + r.normal(0, .03, X.shape))[..., None], .9, normal=.4 * np.sin(X * 12) + .3 * np.sin(Y * 12))
    s = own(P, "th_cloth", make); way = [(x0, z + .5), (x1 - 1, z + .5), (x1 + .7, z - .3), (x1 + .9, z - fall / 2), (x1 + 1.3, z - fall)]; t = [0]
    for a, b in zip(way, way[1:]): t.append(t[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    n = 6; rows = [[V3((q[0] + (.25 * math.sin(i * 1.9) if j > 2 else 0), -y1 + W * i / n, q[1])) for i in range(n + 1)] for j, q in enumerate(way)]; P.grid(rows, [[(i / n, 1 - w / t[-1]) for i in range(n + 1)] for w in t], s); P.grid([r[::-1] for r in rows], [[(1 - i / n, 1 - w / t[-1]) for i in range(n + 1)] for w in t], s)
def bed(P, x0, y0, x1, y1, z):
    """stone bench of the cell (191) with a folded sack on it"""
    s = own(P, "th_bench", lambda: G.material("th_bench", _slab((104., 102, 122), 211), .9, normal=None)); P.box(x0 + .3, x1 - .3, -y1 + .3, -y0 - .3, -2, z - 2.2, .8, s, "x", 64); P.box(x0 - .6, x1 + .6, -y1 - .6, -y0 + .6, z - 3.4, z + .02, 1.1, s, "x", 64); c = plain(P, "th_sack", (84, 96, 76), .95, 0, .16, 76, size=16)
    P.box(x0 + 6, x0 + 25, -y1 + 6, -y0 - 5, z, z + 3.2, 1.5, c, "x", 32); P.box(x0 + 9, x0 + 23, -y1 + 9, -y0 - 8, z + 2.8, z + 4.8, 1.0, c, "y", 32)
def _slab(col, seed): X, Y, t = K.grid(); return np.array(col) * (1 + .10 * t(16, seed) + .08 * t(5, seed + 1) + .05 * t(1.2, seed + 2))[..., None]
def dam(P, x0, y0, x1, y1, z0, z1):
    """the goddess' slab that came down across the brook (220): one pale plate, worn, joints on top"""
    s = own(P, "th_pale", lambda: G.material("th_pale", _slab((206., 208, 200), 221), .85, normal=None)); j = plain(P, "th_pale_joint", (120, 122, 112), .95, 0, .1, 77); P.box(x0 + .2, x1 - .2, -y1 - 1, -y0 + 1, z0, z1 + .4, 1.4, s, "y", 64)
    for k in range(1, 6): y = -y1 + (y1 - y0) * k / 6; P.box(x0 + .8, x1 - .8, y - .25, y + .25, z1, z1 + .5, .1, j, "x", 32)
