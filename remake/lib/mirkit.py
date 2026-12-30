"""mirkit.py - building kit of MIR TOWER (rooms 750..784, tileset 6), read on the drawings of 752, 754, 758 and 766 (2026-12-24).
Blue bricks 16 x 8 in running bond, pilasters of round drums with a capital of rings, blind arches between them, barred windows in a frame of stones, small square niches, gratings at the foot of the wall, square
reliefs with a coiled dragon, torches of wood in an iron holder; floor of dark round cobbles with a grey brown kerb where it ends; small dense bricks on low steps and on the tops of blocks; steps like tables of red
brown boards; ladders.
Wall space: x along the wall, face at y = 0 (looks to -y), z up, M puts it on its wall; floor space: game units, y south, z up.  Bricks are real relief (a bevelled face each), their pictures come from ONE atlas."""
import math
import numpy as np
from mathutils import Vector, Matrix
import gameprop as G
from gameprop import Paint, material, smooth_path
from joinery import plain, own, iron, steel
from groundkit import tilenoise
import cavekit as C
V3 = Vector; tau = math.tau; I = Matrix.Identity(4)
BLUE = ((44, 82, 138), (37, 70, 120), (53, 96, 154), (33, 62, 106), (46, 92, 142), (40, 70, 126), (33, 72, 108), (55, 92, 148))

# ---- materials ---------------------------------------------------------------------------------------------------------------------------------------------------
def brick_mat(P):
    """atlas: 2 bricks (16 x 8) side by side, 8 rows = 16 different ones over 32 x 64 units"""
    def make():
        p = Paint(32, 64, (128, 128, 128), 12, .0, 700); g = np.random.default_rng(701); t = tilenoise(p.x, p.y, 32); i = np.clip((p.x // 16).astype(int), 0, 1); j = np.clip((p.y // 8).astype(int), 0, 7); k = i + 2 * j; col = np.array([BLUE[q % 8] for q in range(16)], float) * g.uniform(.90, 1.10, 16)[:, None]; p.c = col[k]
        n = .5 * p.noise(5.0) + .32 * p.noise(1.7) + .2 * p.noise(.6); u, v = p.x % 16, p.y % 8; e = np.minimum(np.minimum(u, 16 - u), np.minimum(v, 8 - v)); worn = np.clip(1 - e / 1.5, 0, 1) * np.clip(.65 + p.noise(1.1), 0, 1)
        light = np.clip(1 - (8 - v) / 1.3, 0, 1) + .6 * np.clip(1 - u / 1.2, 0, 1); p.c *= (1 + .20 * n)[..., None]; p.c = p.c * (1 - .42 * np.clip(light, 0, 1) * (.6 + .4 * worn))[..., None] + np.array((104, 156, 208.)) * (.42 * np.clip(light, 0, 1) * (.6 + .4 * worn))[..., None]
        green = np.clip(p.noise(3.1) - .42, 0, 1)[..., None] * 1.1; p.c = p.c * (1 - green) + np.array((22, 58, 72), float) * green; return material("mir_brick", p.c, .72, normal=(n * 1.5 + worn * -.5) * .9)
    return own(P, "mir_brick", make)
def joint(P): return plain(P, "mir_joint", (9, 15, 26), .98, 0, .10, 702)
def small_mat(P, k=0):
    """small dense bricks 8 x 4: low steps and the tops of blocks"""
    def make():
        S = 32; p = Paint(S, S, ((40, 76, 130), (28, 50, 82))[k], 14, .0, 703 + k); r = np.floor(p.y / 4).astype(int); x = (p.x + 4 * (r % 2)) % S; q = np.floor(x / 8).astype(int); g = np.random.default_rng(705 + k); tone = g.uniform(.80, 1.18, (8, 4))[r % 8, q % 4]; u, v = x % 8, p.y % 4; e = np.minimum(np.minimum(u, 8 - u), np.minimum(v, 4 - v)); h = np.clip(e / .62, 0, 1); h = h * h * (3 - 2 * h); t = tilenoise(p.x, p.y, S)
        p.c *= (tone * (1 + .14 * t(2, 1) + .08 * t(.67, 2)))[..., None]; j = (1 - np.clip(e / .42, 0, 1))[..., None]; p.c = p.c * (1 - j) + np.array((8, 14, 26), float) * j; return material("mir_small_%d" % k, p.c, .78, normal=(h * .9 + .12 * t(1, 3)) * 8)
    return own(P, "mir_small_%d" % k, make)
def cobble(P):
    """round cobbles about 10 wide, dark grey green, leaning on each other; repeats every 64"""
    def make():
        S, px = 64, 13; X, Y, t, E, W, g = C._plates(S, px, 10, 711, .5); n = W.max() + 1; tone = g.uniform(.80, 1.20, n)[W]; warm = g.uniform(0, 1, n)[W]; d = np.clip(E / 2.6, 0, 1); dome = np.sqrt(np.clip(1 - (1 - d) ** 2, 0, 1)); H = dome * 1.7 + .10 * t(3, 1) * d + .05 * t(1, 2)
        a, b = np.array((50, 68, 62), float), np.array((68, 74, 66), float); c = (a * (1 - warm[..., None]) + b * warm[..., None]) * (tone * (.30 + .86 * dome ** 1.3) * (1 + .10 * t(5, 3) + .08 * t(1, 4)))[..., None]; gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * px / 2; c *= (1 + .16 * np.clip(gx, -1, 1))[..., None]; j = np.clip(1 - E / .62, 0, 1)[..., None]
        c = c * (1 - j) + np.array((8, 13, 14), float) * j; return material("mir_cobble", c, .74, normal=H * px * .95)
    return own(P, "mir_cobble", make)
def kerbstone(P):
    def make(): p = Paint(32, 8, (100, 94, 90), 14, .0, 713); t = tilenoise(p.x, p.y, 32); p.c *= (1 + .10 * t(4, 1) + .12 * p.noise(1.2) + .07 * p.noise(.4))[..., None]; return material("mir_kerb", p.c, .82, normal=(p.noise(1.2) + .6 * p.noise(.4)) * .9)
    return own(P, "mir_kerb", make)
def drum(P):
    """the round stones of the pilasters, brighter than the bricks: u round, v up over 32"""
    def make():
        p = Paint(16, 32, (62, 114, 184), 16, .0, 715); g = np.random.default_rng(716); tone = g.uniform(.88, 1.12, 2)[np.clip((p.y // 16).astype(int), 0, 1)]; n = .5 * p.noise(4.0) + .35 * p.noise(1.3) + .2 * p.noise(.5); v = p.y % 16; p.c *= (tone * (1 + .20 * n) * (1 - .55 * np.exp(-(np.minimum(v, 16 - v) / .7) ** 2)))[..., None]
        s = np.clip(p.noise(2.2) - .5, 0, 1)[..., None] * 1.2; p.c = p.c * (1 - s) + np.array((26, 52, 112), float) * s; return material("mir_drum", p.c, .58, normal=n * 1.3)
    return own(P, "mir_drum", make)
def ring_mat(P): return plain(P, "mir_ring", (72, 128, 196), .5, 0, .10, 717, size=8)
def vault(P): return plain(P, "mir_vault", (17, 32, 60), .9, 0, .16, 718, size=16)
def framestone(P): return plain(P, "mir_frame", (70, 118, 178), .62, 0, .18, 719, size=16)
def dark(P): return plain(P, "mir_dark", (4, 6, 11), 1.0, 0, .05, 720)
def night(P): return plain(P, "mir_night", (4, 6, 11), 1.0, 0, .05, 720)      # behind a door: dungeon.gd turns mir_dark of a floor piece into masonry, its doors looked bricked up (user 2026-12-30)
def lattice(P): return own(P, "mir_lattice", lambda: G.wood("mir_lattice", (84, 74, 70), 4, 721, 256, .85, .8))
def board(P): return own(P, "mir_board", lambda: G.wood("mir_board", (150, 62, 24), 4, 722, 512, .66, 1.1))
def board_dark(P): return own(P, "mir_board_dark", lambda: G.wood("mir_board_dark", (92, 36, 16), 4, 723, 256, .8, .9))
def blade(P): return plain(P, "mir_nail", (120, 160, 226), .35, .3, .06, 724)

DARK = [-1e9]                # below this height nobody sees the edge of a brick any more

# ---- helpers -----------------------------------------------------------------------------------------------------------------------------------------------------
def quad(P, x0, x1, z0, z1, y, slot, M=I, s=32.0): P.face([M @ V3(q) for q in ((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))], [(x0 / s, z0 / s), (x1 / s, z0 / s), (x1 / s, z1 / s), (x0 / s, z1 / s)], slot)
def flat(P, x0, y0, x1, y1, z, slot, s=64.0): P.face([V3((x0, -y1, z)), V3((x1, -y1, z)), V3((x1, -y0, z)), V3((x0, -y0, z))], [(x0 / s, -y1 / s), (x1 / s, -y1 / s), (x1 / s, -y0 / s), (x0 / s, -y0 / s)], slot)
def minus(r, holes):         # rectangle without rectangles -> rectangles  (x0, x1, z0, z1)
    out = [r]
    for a, b, c, d in holes:
        n = []
        for x0, x1, z0, z1 in out:
            if a >= x1 or b <= x0 or c >= z1 or d <= z0: n.append((x0, x1, z0, z1)); continue
            for q in ((x0, max(x0, a), z0, z1), (min(x1, b), x1, z0, z1), (max(x0, a), min(x1, b), z0, max(z0, c)), (max(x0, a), min(x1, b), min(z1, d), z1)):
                if q[1] - q[0] > .05 and q[3] - q[2] > .05: n.append(q)
        out = n
    return out
def brick(P, x0, x1, z0, z1, y, k, M, slot, r=.75, cut=0.0):
    F = [V3((x0 + r, y, z0 + r)), V3((x1 - r, y, z0 + r)), V3((x1 - r, y, z1 - r)), V3((x0 + r, y, z1 - r))]; B = [V3((x0 + .15, y + r * 1.1, z0 + .15)), V3((x1 - .15, y + r * 1.1, z0 + .15)), V3((x1 - .15, y + r * 1.1, z1 - .15)), V3((x0 + .15, y + r * 1.1, z1 - .15))]
    ox, oz = 16 * (k % 2) + cut, 8 * (k // 2 % 8); uv = lambda p: ((ox + min(p.x - x0, 15.9)) / 32, (oz + min(p.z - z0, 7.9)) / 64)
    if z1 < DARK[0]: P.face([M @ p for p in B], [uv(p) for p in B], slot); return
    P.face([M @ p for p in F], [uv(p) for p in F], slot)
    for i in range(4): j = (i + 1) % 4; q = [B[i], B[j], F[j], F[i]]; P.face([M @ p for p in q], [uv(p) for p in q], slot)
def bricks(P, x0, x1, z0, z1, M=I, holes=(), phase=0.0, seed=1, plain_=False):
    """wall of bricks; phase = how far along the running bond x = 0 lies; holes = (x0, x1, z0, z1)"""
    s, j = brick_mat(P), joint(P)
    for a, b, c, d in minus((x0, x1, z0, z1), holes): quad(P, a, b, c, d, 1.0, j, M)
    n0, n1 = math.floor(z0 / 8 + 1e-6), math.ceil(z1 / 8 - 1e-6)
    for n in range(n0, n1):
        c, d = max(z0, 8 * n), min(z1, 8 * n + 8); o = (8 if n % 2 else 0) - phase % 16; x = x0 + (o % 16) - 16
        if d - c < 1.5: continue
        while x < x1 - .1:
            a, b = max(x, x0), min(x + 16, x1); cut = a - x; w = round((x + phase) / 16); x += 16
            if b - a < 1.2: continue
            g = np.random.default_rng((n * 7919 + w * 104729 + seed * 31) % 2 ** 31); k = int(g.integers(16)); y = g.uniform(-.35, .25)
            if g.random() < .035: y = .75               # a stone that has crumbled
            for p in minus((a, b, c, d), holes):
                if p[1] - p[0] > 1.4 and p[3] - p[2] > 1.4: brick(P, *p, y, k, M, s, .7, min(cut + p[0] - a, 6))
def small(P, x0, x1, z0, z1, M=I, k=0): quad(P, x0, x1, z0, z1, 0.0, small_mat(P, k), M)
def half(P, x, prof, slot, M=I, seg=10, y=.6, v=lambda z: z / 32):
    """front half of a turned part: prof = [(radius, z)] from below"""
    rows = [[M @ V3((x - r * math.cos(math.pi * i / seg), y - r * math.sin(math.pi * i / seg), z)) for i in range(seg + 1)] for r, z in prof]; P.grid(rows, [[(i / seg, v(z)) for i in range(seg + 1)] for r, z in prof], slot)
def pilaster(P, x, z0, z1, M=I, foot=True):
    """round pilaster 13 wide: foot, drums 16 high, capital of four rings; z1 = upper edge of the capital"""
    s, k = drum(P), ring_mat(P); c = z1 - 11.0; r = 6.0; prof = []; a = z0 + (6.5 if foot else 0)
    if foot: half(P, x, [(7.6, z0), (7.9, z0 + .7), (7.9, z0 + 4.4), (7.2, z0 + 5.6), (6.4, z0 + 6.6)], s, M)
    z = a
    while z < c - .1:
        e = min(z + 16, c); e = c if c - e < 6 else e; prof += [(r - .7, z), (r + .05, z + .9), (r + .05, e - .9)] if e > DARK[0] else [(r, z)]; z = e
    half(P, x, prof, s, M, 10)
    for i, w in enumerate((6.3, 6.8, 7.3, 7.8)): b = c + 2.6 * i; half(P, x, [(w - 1.0, b), (w, b + .55), (w, b + 1.7), (w - 1.0, b + 2.4)], k, M, 10, v=lambda z: z / 8)
    half(P, x, [(7.4, z1 - .6), (8.0, z1), (0.01, z1 + .02)], k, M, 12)
def arches(P, xs, x0, x1, zc, top, M=I):
    """blind arches from capital to capital (xs = their middles), dark vault above them up to the edge of the wall"""
    k, d = ring_mat(P), vault(P); X = [x0 - 10] + sorted(xs) + [x1 + 10]; y0, y1 = -5.2, 1.5
    for a, b in zip(X, X[1:]):
        a2, b2 = a + (5.0 if a >= x0 else 0), b - (5.0 if b <= x1 else 0); w = b2 - a2
        if w < 1: continue
        n = 16; H = min(top - 1.5 - zc, 6 + w * .30); pts = [(a2 + w * i / n, zc + H * math.sqrt(max(0, 1 - (2 * i / n - 1) ** 2))) for i in range(n + 1)]; pts = [(min(max(x, x0), x1), z) for x, z in pts]; pts = [p for i, p in enumerate(pts) if i == 0 or p[0] - pts[i - 1][0] > .01 or 0 < i and abs(p[1] - pts[i - 1][1]) > .01]
        if len(pts) < 2: continue
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):      # the face over the arch and its lower side
            if xb - xa > .02: P.face([M @ V3(q) for q in ((xa, y0, za), (xb, y0, zb), (xb, y0, top), (xa, y0, top))], [(xa / 16, za / 16), (xb / 16, zb / 16), (xb / 16, top / 16), (xa / 16, top / 16)], d)
            P.face([M @ V3(q) for q in ((xa, y1, za), (xb, y1, zb), (xb, y0, zb), (xa, y0, za))], [(xa / 16, 0), (xb / 16, 0), (xb / 16, .4), (xa / 16, .4)], d)
        P.tube([M @ V3((x, y0 - .2, z)) for x, z in pts], 1.0, k, 6, vlen=8)
    for x in xs:                                         # over the capitals
        a, b = max(x0, x - 5.0), min(x1, x + 5.0); P.face([M @ V3(q) for q in ((a, y0, zc), (b, y0, zc), (b, y0, top), (a, y0, top))], [(a / 16, zc / 16), (b / 16, zc / 16), (b / 16, top / 16), (a / 16, top / 16)], d)
    for a, b in ((x0, x1),): P.face([M @ V3(q) for q in ((a, y0, top), (b, y0, top), (b, 8, top), (a, 8, top))], [(a / 16, 0), (b / 16, 0), (b / 16, .8), (a / 16, .8)], d)
def coping(P, x0, x1, top, M=I): P.face([M @ V3(q) for q in ((x0, -.2, top), (x1, -.2, top), (x1, 12, top), (x0, 12, top))], [(x0 / 32, 0), (x1 / 32, 0), (x1 / 32, .375), (x0 / 32, .375)], small_mat(P, 1))
def stones(P, pts, slot, M, w=4.6, y0=-1.6, y1=2.5, gap=.25, seed=1):
    """frame of cut stones along a line of points"""
    g = np.random.default_rng(seed)
    for a, b in zip(pts, pts[1:]):
        a, b = V3((a[0], 0, a[1])), V3((b[0], 0, b[1])); m = (a + b) / 2; L = (b - a).length; T = M @ Matrix.Translation(m) @ Matrix.Rotation(-math.atan2(b.z - a.z, b.x - a.x), 4, "Y"); P.box(-L / 2 + gap / 2, L / 2 - gap / 2, y0 + g.uniform(-.15, .15), y1, -w / 2, w / 2, .7, slot, "x", 16, off=(g.random(), g.random()), M=T)
def window(P, x, z, M=I, seed=1):
    """barred window, z = its middle, 27 wide x 46 high outside; the hole in the bricks: window_hole"""
    f = framestone(P); b, t = z - 23, z + 23; w = 11.0; ring = [(x - w * math.cos(a), t - 13.2 + w * math.sin(a)) for a in np.linspace(0, math.pi, 6)]; stones(P, [(x - w, b + 4 + (t - 17.2 - b) * i / 4) for i in range(5)], f, M, 5, seed=seed); stones(P, [(x + w, t - 13.2 - (t - 17.2 - b) * i / 4) for i in range(5)], f, M, 5, seed=seed + 1); stones(P, ring, f, M, 5, seed=seed + 2); P.box(x - 14, x + 14, -2.6, 2.5, b, b + 4.6, .8, f, "x", 16, M=M)
    quad(P, x - 9.5, x + 9.5, b + 3, t - 3, 5.0, dark(P), M); l = lattice(P)
    for i in (-1, 0, 1): P.box(x + 5.2 * i - .9, x + 5.2 * i + .9, 2.2, 3.8, b + 4, t - 4 - abs(i) * 2.5, .3, l, "z", 32, off=(.25 * i, 0), M=M)
    n = 13
    for i in range(n): h = b + 6 + (t - 8 - b - 6) * i / (n - 1); q = 8.6 if h < t - 13 else math.sqrt(max(4, 8.6 ** 2 - (h - t + 13) ** 2)); P.box(x - q, x + q, 3.0, 4.6, h - .75, h + .75, .3, l, "x", 32, off=(.1 * i, .3), M=M)
window_hole = lambda x, z: (x - 9, x + 9, z - 19, z + 18)
def niche(P, x, z, M=I):
    f = framestone(P); q = 5.6; quad(P, x - 4, x + 4, z - 4, z + 4, 4.6, dark(P), M)
    for a, b, c, d in ((x - q - 1, x + q + 1, z + q - 1.2, z + q + 1), (x - q - 1, x + q + 1, z - q - 1, z - q + 1.2), (x - q - 1, x - q + 1.2, z - q + 1.3, z + q - 1.3), (x + q - 1.2, x + q + 1, z - q + 1.3, z + q - 1.3)): P.box(a, b, -1.2, 4.5, c, d, .5, f, "x", 16, M=M)
niche_hole = lambda x, z: (x - 5, x + 5, z - 5, z + 5)
def vent(P, x, z0, M=I):
    """grating at the foot of the wall, 16 wide, 14 high from z0"""
    k = ring_mat(P); quad(P, x - 8, x + 8, z0, z0 + 14, 4.0, dark(P), M)
    for i in range(4): c = x - 6 + 4 * i; P.tube([M @ V3((c, .8, z0)), M @ V3((c, .8, z0 + 14))], .8, k, 6, vlen=8, caps=False)
    P.box(x - 8, x + 8, -.2, 3, z0 + 13.2, z0 + 15.0, .4, framestone(P), "x", 16, M=M)
vent_hole = lambda x, z0: (x - 8, x + 8, z0, z0 + 14)
def sign(P, x, z, M=I, seed=1):
    b, d = board(P), board_dark(P); P.box(x - 7.2, x + 7.2, -1.6, 1, z - 8, z + 8, .6, b, "x", 32, M=M); g = np.random.default_rng(seed)
    for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1)): P.lathe((0, 0, 0), [(.9, 0), (.8, .4), (.02, .7)], steel(P), 8, M=M @ Matrix.Translation((x + a * 5.9, -1.5, z + c * 6.7)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    for r in range(4):
        q = x - 5
        while q < x + 4.4: w = g.uniform(1.0, 2.4); P.box(q, min(q + w, x + 5), -1.85, -1.3, z + 4.2 - 2.7 * r - .7, z + 4.2 - 2.7 * r + .7, .15, d, "x", 32, M=M); q += w + .6
def _dragon():
    """height picture 32 x 32: a dragon coiled round a pearl, small ones in the corners"""
    p = Paint(32, 32, (0, 0, 0), 8, 0, 730); H = np.zeros(p.x.shape); X, Y = p.x - 16, p.y - 16
    def snake(pts, w, h):                                # tapering round body along a line
        nonlocal H; q = smooth_path([(a, b, 0) for a, b in pts], 10); n = len(q)
        for i, c in enumerate(q): r = w * (1 - .55 * abs(2 * i / n - .7) ** 1.4); d = np.hypot(p.x - c.x, p.y - c.y); H = np.maximum(H, np.where(d < r, h * np.sqrt(np.clip(1 - (d / max(r, .01)) ** 2, 0, 1)), 0))
    def ball(x, y, r, h, sq=1.0):
        nonlocal H; d = np.hypot(p.x - x, (p.y - y) / sq) / r; H = np.maximum(H, np.where(d < 1, h * np.sqrt(np.clip(1 - d ** 2, 0, 1)), 0))
    # tail in the middle, one and a half coils, then the neck bends back over them and the head looks at the pearl
    C_ = [(16.5 + r * math.cos(a) * 1.04, 14.6 + r * math.sin(a)) for a, r in ((-1.2 + .42 * k, 2.6 + .52 * k) for k in range(19))]; neck = [(C_[-1][0] - 1.0, C_[-1][1] + 2.0), (13.0, 26.4), (8.6, 25.4), (6.8, 22.0), (9.0, 19.4)]; B = C_ + neck; q = smooth_path([(x, y, 0) for x, y in B], 14); n = len(q)
    for i, c in enumerate(q): t = i / n; r = 1.0 + 1.55 * min(1, t * 1.7) * (1 - .25 * max(0, t - .8) * 5); ball(c.x, c.y, r, 1.1 + .55 * t + .16 * (1 if i % 7 < 4 else -1))      # rings of scales
    for i in range(30, n - 20, 9):                        # comb on the outer side
        c, d_ = q[i], (q[i + 1] - q[i - 1]).normalized(); o = V3((d_.y, -d_.x, 0)); t = i / n; w = 1.0 + 1.55 * min(1, t * 1.7); ball(c.x + o.x * (w + .2), c.y + o.y * (w + .2), .95, .9)
    hx, hy = 10.4, 18.2; ball(hx, hy, 2.9, 2.3, .82); ball(hx + 2.7, hy - 1.0, 1.9, 2.0, .7); ball(hx + 2.4, hy - 2.4, 1.3, 1.4, .6); ball(hx + .4, hy + 1.0, .62, 2.7)      # skull, snout, jaw, eye
    snake([(hx - 1.6, hy + 1.4), (hx - 4.0, hy + 3.4), (hx - 3.4, hy + 6.6)], .95, 1.9); snake([(hx - 2.2, hy + .2), (hx - 5.2, hy + .6), (hx - 6.8, hy + 3.0)], .8, 1.7); snake([(hx + 4.2, hy - .4), (hx + 6.4, hy + 1.6), (hx + 5.4, hy + 3.4)], .45, 1.5)      # horns, whisker
    for cx, cy, an in ((24.6, 22.4, .7), (25.4, 8.2, -.6), (7.4, 6.4, -2.4), (5.6, 14.0, 3.0)):      # four legs with three claws each
        u = (math.cos(an), math.sin(an)); snake([(cx - u[0] * 3.6, cy - u[1] * 3.6), (cx - u[0] * 1.2 + u[1], cy - u[1] * 1.2 - u[0]), (cx, cy)], 1.35, 1.6)
        for w in (-.75, 0, .75): snake([(cx, cy), (cx + 2.3 * math.cos(an + w), cy + 2.3 * math.sin(an + w)), (cx + 3.4 * math.cos(an + w * 1.5), cy + 3.4 * math.sin(an + w * 1.5))], .6, 1.3)
    ball(16.4, 21.4, 1.9, 2.0)                            # the pearl
    for sx, sy in ((1, 1), (1, -1), (-1, -1), (-1, 1)): snake([(16 + sx * 13.6, 16 + sy * 9.4), (16 + sx * 12.9, 16 + sy * 12.9), (16 + sx * 9.4, 16 + sy * 13.6)], .85, 1.0)
    e = 16 - np.maximum(np.abs(X), np.abs(Y)); H = np.maximum(H, 1.3 * np.clip(1 - np.abs(e - 1.0) / 1.0, 0, 1)); return p, H
_dr = []
def emblem(P, x, z, M=I):
    """square relief of a dragon, 32 x 32, z = its middle"""
    if not _dr: _dr.append(_dragon())
    p, H = _dr[0]
    def make(): t = p.noise(2.0) * .5 + p.noise(.7) * .4; k = np.clip(H / 1.6, 0, 1)[..., None]; c = np.array((22, 44, 104.)) * (1 - k) + np.array((74, 136, 224.)) * k; return material("mir_dragon", c * (1 + .14 * t)[..., None], .6, normal=H * 8 + t * .4)
    s = own(P, "mir_dragon", make); n = 40; N = H.shape[0]; at = lambda u: min(N - 1, int(u / 32 * N)); P.box(x - 16.4, x + 16.4, -.9, 2, z - 16.4, z + 16.4, .5, framestone(P), "x", 16, M=M)
    rows = [[M @ V3((x - 16 + 32 * i / n, -1.0 - 1.5 * float(H[at(32 * j / n)][at(32 * i / n)]), z - 16 + 32 * j / n)) for i in range(n + 1)] for j in range(n + 1)]; P.grid(rows, [[(i / n, j / n) for i in range(n + 1)] for j in range(n + 1)], s)
def doorway(P, x, z, M=I, seed=1, depth=30.0, back=True, posts=0.0):
    """round arched way 32 wide, 46 high in the middle, frame of stones; hole: door_hole; posts: so far its posts run on below the threshold"""
    if posts > 0:
        for k, t in enumerate((x - 18.0, x + 18.0)): stones(P, [(t, z - posts + posts * i / 6) for i in range(7)][:: 1 - 2 * k], framestone(P), M, 5, -2.0, 3, seed=seed + 7 + k)
    f, d = framestone(P), night(P); w = 18.0; zs = 27.0; arc = [(x - w * math.cos(a), z + zs + (w + 1.5) * math.sin(a)) for a in np.linspace(0, math.pi, 9)]; stones(P, [(x - w, z + zs * i / 4) for i in range(5)], f, M, 5, -2.0, 3, seed=seed); stones(P, [(x + w, z + zs * (4 - i) / 4) for i in range(5)], f, M, 5, -2.0, 3, seed=seed + 3); stones(P, arc, f, M, 5, -2.0, 3, seed=seed + 5)
    if posts > 0: depth = 22.0           # one cell of floor, then the dark, as drawn; deeper the stones of the wall behind it stood in the way
    q = 15.8; O = [(x - q, z)] + [(x - q * math.cos(a), z + zs + (q + .8) * math.sin(a)) for a in np.linspace(0, math.pi, 11)] + [(x + q, z)]; s = small_mat(P, 1); rows = [[M @ V3((a, y, b)) for a, b in O] for y in (0, depth)]; L = [0.0]
    for a, b in zip(O, O[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    P.grid(rows, [[(y / 32, l / 32) for l in L] for y in (0, depth)], s)
    if posts > 0: P.face([M @ V3(v) for v in ((x - q, 0, z), (x + q, 0, z), (x + q, depth, z), (x - q, depth, z))], [(0, 0), (.5, 0), (.5, .4), (0, .4)], kerbstone(P))      # its floor, seen from below the threshold on
    if posts > 0: P.face([M @ V3((a, depth - .1, b)) for a, b in O], [(a / 32, b / 32) for a, b in O], d)
    if back: P.face([M @ V3((a, depth, b)) for a, b in O[::-1]], [(a / 32, b / 32) for a, b in O[::-1]], d)
    T = [(x - 20, z + zs), (x - 20, z + 50), (x + 20, z + 50), (x + 20, z + zs)]        # bricks between the arch and the straight edge of the hole
    top = [(a, b) for a, b in O[1:-1]]; g = brick_mat(P)
    for (xa, za), (xb, zb) in zip(top, top[1:]): P.face([M @ V3((xa, .4, za)), M @ V3((xb, .4, zb)), M @ V3((xb, .4, z + 50)), M @ V3((xa, .4, z + 50))], [(xa % 16 / 32, za % 8 / 64), (xa % 16 / 32 + (xb - xa) / 32, za % 8 / 64), (xa % 16 / 32 + (xb - xa) / 32, za % 8 / 64 + .1), (xa % 16 / 32, za % 8 / 64 + .1)], g)
door_hole = lambda x, z: (x - 15.6, x + 15.6, z - 1, z + 50)

# ---- floor ---------------------------------------------------------------------------------------------------------------------------------------------------------
def floor(P, rects, z): [flat(P, 16 * a, 16 * b, 16 * c, 16 * d, z, cobble(P)) for a, b, c, d in rects]
def kerb(P, L, z, M, seed=0, a=0.0, b=0.0):
    """grey brown kerb along an edge L long, on the floor side of it; a, b = pulled in / out at the ends"""
    s = kerbstone(P); x0, x1 = a, L - b; n = max(1, round((x1 - x0) / 32)); w = (x1 - x0) / n
    for i in range(n): P.box(x0 + w * i + .12, x0 + w * (i + 1) - .12, -.9, 5.2, z - 2.4, z + 1.5, .8, s, "x", 32, off=((seed + i) * .37 % 1, 0), M=M)
def drop(P, L, z0, z1, M, seed=0, dense=False, phase=0.0, kerbed=True, holes=()):
    """side of a step or block L long, from z0 up to z1"""
    if dense: small(P, 0, L, z0, z1, M, 1 if not kerbed else 0)
    else: bricks(P, 0, L, z0, z1, M, holes, phase, seed)
def steps(P, x0, y0, x1, y1, z, base, along="x"):
    """one step like a table: two boards along the wider side, four legs, laths between them"""
    b, d = board(P), board_dark(P); W, D = x1 - x0, y1 - y0; g = P.rng
    for i in range(2):
        if along == "x": q = (x0 + .3, x1 - .3, -y0 - (i + 1) * D / 2 + .2, -y0 - i * D / 2 - .2)
        else: q = (x0 + i * W / 2 + .2, x0 + (i + 1) * W / 2 - .2, -y1 + .3, -y0 - .3)
        P.box(*q, z - 2.6, z, .5, b, "x" if along == "x" else "y", 32, off=(g.integers(4) / 4, g.random()))
        e = [(q[0] + 2, (q[2] + q[3]) / 2), (q[1] - 2, (q[2] + q[3]) / 2)] if along == "x" else [((q[0] + q[1]) / 2, q[2] + 2), ((q[0] + q[1]) / 2, q[3] - 2)]
        for p in e: P.blob((p[0], p[1], z), .55, blade(P), (1, 1, .5), 6, 3)
    if z - base < 5: return
    for x in (x0 + 2.2, x1 - 2.2):
        for y in (-y0 - 2.2, -y1 + 2.2): P.box(x - 1.5, x + 1.5, y - 1.5, y + 1.5, base, z - 2.6, .4, d, "z", 32, off=(g.random(), g.random()))
    n = int((z - base) // 20)
    for k in range(n):
        h = base + (z - base) * (k + .55) / (n + .2)
        if along == "x":
            for x in (x0 + 2.2, x1 - 2.2): P.box(x - .7, x + .7, -y1 + 2, -y0 - 2, h - .9, h + .9, .3, b, "y", 32, off=(.3 * k, .1))
        else:
            for y in (-y0 - 2.2, -y1 + 2.2): P.box(x0 + 2, x1 - 2, y - .7, y + .7, h - .9, h + .9, .3, b, "x", 32, off=(.3 * k, .1))
def ladder(P, M, z0, z1):
    """in wall space of its wall, middle at x = 0: two posts, a rung every 5 units (climb.gd)"""
    b, d = board(P), board_dark(P)
    for s in (-1, 1): P.box(s * 7.2 - 1.0, s * 7.2 + 1.0, -2.4, -.4, z0, z1 + 5, .4, d, "z", 32, off=(.2, .3 * s), M=M)
    for k in range(int((z1 - z0) / 5)): P.tube([M @ V3((-7.0, -1.4, z0 + 5 * k + 4)), M @ V3((7.0, -1.4, z0 + 5 * k + 4))], .8, b, 7, vlen=16)

# ---- what lies about ----------------------------------------------------------------------------------------------------------------------------------------------
def bone_mat(P): return plain(P, "mir_bone", (206, 200, 184), .6, 0, .10, 740, size=8)
def bone(P, x, y, z, a, L=6.0, r=.62):
    s = bone_mat(P); d = V3((math.cos(a), math.sin(a), 0)); n = V3((-d.y, d.x, 0)); c = V3((x, y, z + r)); P.tube([c - d * L / 2, c - d * L * .2, c + d * L * .2, c + d * L / 2], [r * 1.15, r * .72, r * .72, r * 1.15], s, 6, vlen=8)
    for e in (-1, 1): [P.blob(tuple(c + d * e * (L / 2 + .2) + n * q * r * .9), r * 1.1, s, (1, 1, .9), 6, 4) for q in (-1, 1)]
def bones(P, x, y, z, seed):
    g = np.random.default_rng(seed)
    for _ in range(int(g.integers(3, 6))): bone(P, x + g.uniform(-6, 6), y + g.uniform(-6, 6), z, g.uniform(0, tau), g.uniform(3.4, 7), g.uniform(.45, .7))
    a = g.uniform(0, tau); c = (x + g.uniform(-3, 3), y + g.uniform(-3, 3))
    if g.random() < .5:                                   # part of a chest: three ribs
        for k in range(3): q = [V3((c[0] + 1.7 * k * math.cos(a) - math.sin(a) * 3.0 * math.cos(t), c[1] + 1.7 * k * math.sin(a) + math.cos(a) * 3.0 * math.cos(t), z + 2.8 * math.sin(t))) for t in np.linspace(.05, math.pi * .85, 7)]; P.tube(q, [.45, .42, .4, .36, .32, .28, .16], bone_mat(P), 5, vlen=8)
def skull(P, x, y, z, seed):
    g = np.random.default_rng(seed); a = g.uniform(-2.2, -.6); s, d = bone_mat(P), dark(P); M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(a + math.pi / 2, 4, "Z"); o = len(P.v); P.blob((0, .8, 4.0), 3.6, s, (.92, 1.12, .95), 14, 9); P.blob((0, -1.9, 2.0), 2.1, s, (.95, .8, .95), 10, 6)
    for e in (-1, 1): P.blob((e * 1.45, -2.55, 3.7), 1.05, d, (1, .7, 1.05), 8, 5)
    P.blob((0, -3.45, 2.5), .5, d, (.8, .6, 1.2), 6, 4); P.v[o:] = [tuple(M @ V3(v)) for v in P.v[o:]]
def pebbles(P, x, y, z, seed):
    """splinters of the blue bricks"""
    g = np.random.default_rng(seed); s, t = framestone(P), kerbstone(P)
    for i in range(int(g.integers(5, 8))): r = g.uniform(.6, 2.2) if i else 2.4; P.blob((x + g.uniform(-6, 6), y + g.uniform(-6, 6), z + r * .3), r, s if g.random() < .75 else t, (1, g.uniform(.6, .95), .55), 7, 4, .10, True)
def pad(P, x, y, z):
    """warp plate: a square slab as wide as one cell, as drawn (it was two and stood over the edges, user 2026-12-30), with a stud at every corner and a dim ring of light"""
    s = kerbstone(P); P.box(x - 7.8, x + 7.8, y - 7.8, y + 7.8, z - 1.5, z + 1.0, .7, s, "x", 32); P.box(x - 6.5, x + 6.5, y - 6.5, y + 6.5, z - 1, z + 1.5, .5, s, "y", 32, off=(.4, .2)); w = plain(P, "mir_warp", (120, 190, 255), .4, 0, .04, 741, ((90, 170, 255), 1.6))
    for a in (-1, 1):
        for b in (-1, 1): P.blob((x + a * 6.9, y + b * 6.9, z + 1.0), .7, steel(P), (1, 1, .7), 8, 4)
    n = 40; R = [[V3((x + r * math.cos(tau * i / n), y + r * math.sin(tau * i / n), z + 1.58)) for i in range(n + 1)] for r in (5.0, 4.3)]; P.grid(R, [[(i / n, k) for i in range(n + 1)] for k in range(2)], w); R = [[V3((x + r * math.cos(tau * i / 24), y + r * math.sin(tau * i / 24), z + 1.58)) for i in range(25)] for r in (1.9, 1.4)]; P.grid(R, [[(i / 24, k) for i in range(25)] for k in range(2)], w)
