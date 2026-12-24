"""shrinekit.py - building kit of the SWAMP SHRINE (rooms 0..30, tileset of the shrine), read on the straightened walls of rooms 0 1 5 13 22 28 (2026-12-23).
The walls are a lattice of 16 units: POST (head block with a boss, shaft with a lattice, foot with slats), BEAM with studs (16 high), FIELD of plaster, SLATS, WINDOW 16 x 24, ARCH 32 x 64, RED cloth hanging in rags under a beam.
Wall space: x along the wall, face at y = 0 (looks to -y), z up; every function takes M (a Matrix) to put it on its wall.  Floor space: x east, y = minus south, z up, as everywhere.
Floors, block walls and decks are real relief with few faces (a slab = 5 faces), so low cameras see joints and not a picture of joints."""
import math
import numpy as np
from mathutils import Vector, Matrix
import gameprop as G
from gameprop import Paint, material, smooth_path
from joinery import plain, own, iron, steel, gold
from groundkit import tilenoise
V3 = Vector; tau = math.tau; I = Matrix.Identity(4)

# ---- materials --------------------------------------------------------------------------------------------------------------------------------------------------
def timber(P):          # carved wood, bleached olive
    return own(P, "shrine_timber", lambda: G.wood("shrine_timber", (120, 116, 80), 4, 201, 512, .78, .9))
def timber_dark(P): return own(P, "shrine_timber_dark", lambda: G.wood("shrine_timber_dark", (70, 67, 42), 4, 202, 256, .85, .8))
def deep(P): return plain(P, "shrine_deep", (30, 29, 18), .98, 0, .08, 203)
def boss(P): return plain(P, "shrine_boss", (142, 140, 104), .6, 0, .07, 204)
def plaster(P):
    def make():
        S = 64; p = Paint(S, S, (88, 84, 50), 8, .0, 205); t = tilenoise(p.x, p.y, S); weave = np.sin(p.x * tau / 2.0) * np.sin(p.y * tau / 2.0 + np.floor(p.x) * math.pi)
        p.c *= (1 + .13 * t(16, 1) + .10 * t(4, 2) + .06 * t(1.0, 3) + .05 * weave)[..., None]; return material("shrine_plaster", p.c, .95, normal=(t(4, 2) + t(1.0, 3) * .7 + weave * .25) * .9)
    return own(P, "shrine_plaster", make)
def red(P):
    def make():          # v = way down: dark and dusty above, glowing red at the rags
        p = Paint(16, 16, (178, 30, 14), 16, .05, 206); t = tilenoise(p.x, p.y, 16); f = p.y / 16; p.c *= (.62 + .50 * (1 - f) + .16 * np.sin(p.x * tau / 2.0 + 1.5 * t(4, 1)) + .10 * t(1.0, 2))[..., None]; return material("shrine_red", p.c, .9, double=True)
    return own(P, "shrine_red", make)
def slabstone(P, k=0):
    c = ((92, 92, 98), (82, 82, 88), (102, 101, 104))[k % 3]
    def make():
        S = 32; p = Paint(S, S, c, 12, .0, 210 + k); t = tilenoise(p.x, p.y, S); p.c *= (1 + .10 * t(8, 1) + .12 * t(2, 2) + .10 * t(.67, 3))[..., None]; w = np.clip(t(1.6, 4) - .45, 0, 1)[..., None]; p.c = p.c * (1 - w) + np.array((74, 74, 52), float) * w; return material("shrine_slab_%d" % (k % 3), p.c, .92, normal=(t(2, 2) + t(.67, 3) * .8) * 1.1)
    return own(P, "shrine_slab_%d" % (k % 3), make)
def joint(P): return plain(P, "shrine_joint", (26, 26, 26), .98, 0, .08, 214)
def capstone(P): return plain(P, "shrine_cap", (118, 118, 124), .85, 0, .12, 215, size=16)
def blockstone(P, k=0): return plain(P, "shrine_block_%d" % (k % 2), ((66, 66, 74), (56, 56, 63))[k % 2], .92, 0, .14, 216 + k % 2, size=16)
def logwood(P): return own(P, "shrine_log", lambda: G.wood("shrine_log", (206, 124, 38), 4, 220, 512, .62, 1.0))
def logdark(P): return own(P, "shrine_log_dark", lambda: G.wood("shrine_log_dark", (118, 66, 24), 4, 221, 256, .75, .9))
def logend(P):
    def make(): p = Paint(8, 8, (226, 164, 84), 20, .06, 222); q = np.hypot(p.x - 4.1, p.y - 3.9); p.c *= (1 + .13 * np.sin(q * 7.5 + .7 * p.noise(2.0)))[..., None]; p.fill(-(q - 3.5), (128, 76, 30), .25, .9); return material("shrine_log_end", p.c, .85)
    return own(P, "shrine_log_end", make)
def purple(P):
    def make():
        S = 32; p = Paint(S, S, (92, 40, 148), 16, .0, 223); t = tilenoise(p.x, p.y, S); rib = np.sin(p.y * tau / 1.0); p.c *= (1 + .10 * t(8, 1) + .08 * t(1.0, 2) + .13 * rib)[..., None]; return material("shrine_carpet", p.c, .97, normal=(rib * .5 + t(1.0, 2) * .4) * .8)
    return own(P, "shrine_carpet", make)
def cord(P):
    def make(): p = Paint(4, 4, (206, 62, 20), 24, .05, 224); s = np.sin((p.x * .75 + p.y) * tau / 2.0); p.c = p.c * (.82 + .2 * s)[..., None]; w = np.clip(s - .55, 0, 1)[..., None] * 1.6; p.c = p.c * (1 - w) + np.array((232, 164, 52), float) * w; return material("shrine_cord", p.c, .85)
    return own(P, "shrine_cord", make)

# ---- small helpers -----------------------------------------------------------------------------------------------------------------------------------------------
def tile(P, x0, x1, z0, z1, y, slot, r=.6, M=I, scale=32.0, off=(0, 0), sink=None):
    """a stone / board in a face: front plane at y (looks to -y) with four slanting edges down to y + sink"""
    s = r if sink is None else sink; F = [V3((x0 + r, y, z0 + r)), V3((x1 - r, y, z0 + r)), V3((x1 - r, y, z1 - r)), V3((x0 + r, y, z1 - r))]; B = [V3((x0, y + s, z0)), V3((x1, y + s, z0)), V3((x1, y + s, z1)), V3((x0, y + s, z1))]; uv = lambda p: (p.x / scale + off[0], p.z / scale + off[1])
    P.face([M @ p for p in F], [uv(p) for p in F], slot)
    for i in range(4): j = (i + 1) % 4; q = [B[i], B[j], F[j], F[i]]; P.face([M @ p for p in q], [uv(p) for p in q], slot)
def quad(P, pts, slot, scale=32.0, M=I, ax=(0, 2)): P.face([M @ V3(p) for p in pts], [(p[ax[0]] / scale, p[ax[1]] / scale) for p in pts], slot)
def stud(P, x, y, z, r, slot, M=I, flat=.62, n=10, m=4, tall=1.0):
    """half ball on a wall"""
    rows = [[M @ V3((x + r * math.cos(a) * math.cos(t), y - r * flat * math.sin(t), z + r * tall * math.sin(a) * math.cos(t))) for a in [tau * j / n for j in range(n)] + [0]] for t in [math.pi / 2 * i / m for i in range(m + 1)]]
    P.grid(rows, [[(.1 + .3 * j / n, .1 + .3 * i / m) for j in range(n + 1)] for i in range(m + 1)], slot)

# ---- walls ----------------------------------------------------------------------------------------------------------------------------------------------------------
def beam(P, x0, x1, z, M=I, seed=0):
    """studded beam, 16 high from z: two rounded strips, sunk band, a boss every 8"""
    t, b = timber(P), boss(P); o = (seed * .37 % 1, seed * .61 % 1)
    P.box(x0, x1, .4, 4, z + .4, z + 15.6, .1, timber_dark(P), "x", 32, off=o, M=M)
    for a, h, y in ((z + .5, 1.5, -1.0), (z + 2.0, 1.7, -.4), (z + 12.1, 1.7, -.4), (z + 13.8, 1.8, -1.2)): P.box(x0, x1, y, 2, a, a + h, .5, t, "x", 32, off=o, M=M)
    n = max(1, round((x1 - x0) / 8)); w = (x1 - x0) / n
    for i in range(n): stud(P, x0 + w * (i + .5), .4, z + 7.9, 2.9, b, M, .75)
def field(P, x0, x1, z0, z1, M=I, windows=()):
    """plaster between the posts; windows = x of the middle of each (z = lower edge, 20 high)"""
    s = plaster(P); y = 1.4; X = [x0]; hs = sorted(windows)
    for wx, wz in hs: X += [wx - 4.3, wx + 4.3]
    X += [x1]
    for i in range(0, len(X), 2):
        if X[i + 1] - X[i] > .05: quad(P, [(X[i], y, z0), (X[i + 1], y, z0), (X[i + 1], y, z1), (X[i], y, z1)], s, 64, M)
    for wx, wz in hs:
        for a, b in ((z0, wz + 2.2), (wz + 17.0, z1)): quad(P, [(wx - 4.3, y, a), (wx + 4.3, y, a), (wx + 4.3, y, b), (wx - 4.3, y, b)], s, 64, M)
        window(P, wx, wz, M)
def window(P, x, z, M=I):
    """small arched opening, 13 x 19 with a frame of blocks, dark inside"""
    t, d = timber(P), deep(P)
    for a, b in (((x - 4.5, z + 2, 1.2), (x - 4.5, z + 17.4, 1.2)), ((x + 4.5, z + 17.4, 1.2), (x + 4.5, z + 2, 1.2))): quad(P, [(a[0], 1.0, a[1]), (a[0], 6.5, a[1]), (b[0], 6.5, b[1]), (b[0], 1.0, b[1])] if a[0] < x else [(a[0], 6.5, b[1]), (a[0], 1.0, b[1]), (a[0], 1.0, a[1]), (a[0], 6.5, a[1])], d, 32, M, (1, 2))
    quad(P, [(x - 4.6, 6.5, z + 1.5), (x + 4.6, 6.5, z + 1.5), (x + 4.6, 6.5, z + 18), (x - 4.6, 6.5, z + 18)], d, 32, M)
    P.box(x - 6.6, x + 6.6, -.7, 3, z, z + 2.3, .5, t, "x", 32, M=M)
    for sg in (-1, 1):
        for k in range(3): a, b = sorted((x + sg * 4.0, x + sg * 6.2)); P.box(a, b, -.3, 3, z + 2.4 + 4.1 * k, z + 6.4 + 4.1 * k, .5, t, "z", 32, off=(k * .3, sg * .2), M=M)
    for k, (cx, cz, w, a) in enumerate(((-4.5, 15.9, 4.4, 40), (0, 17.6, 5.0, 0), (4.5, 15.9, 4.4, -40))): R = M @ Matrix.Translation((x + cx, 0, z + cz)) @ Matrix.Rotation(math.radians(-a), 4, "Y"); P.box(-w / 2, w / 2, -.4, 3, -1.2, 1.2, .5, t, "x", 32, off=(k * .3, 0), M=R)
def slats(P, x0, x1, z0, z1, M=I):
    """upright slats before the dark (the wall under a floor)"""
    quad(P, [(x0, 1.9, z0), (x1, 1.9, z0), (x1, 1.9, z1), (x0, 1.9, z1)], deep(P), 32, M); n = max(1, round((x1 - x0) / 4)); w = (x1 - x0) / n
    for i in range(n): P.box(x0 + w * i + .7, x0 + w * (i + 1) - .7, .1, 2.2, z0, z1, .5, timber(P) if i % 2 else timber_dark(P), "z", 32, off=(i * .17 % 1, i * .31 % 1), M=M)
def post(P, x, z0, z1, M=I, head=True, foot=True, mid=()):
    """post 16 wide around x: head block, lattice shaft, foot; mid = heights of further head blocks (upper storeys)"""
    t, d, b = timber(P), timber_dark(P), boss(P); L, R = x - 7.6, x + 7.6; P.box(L + .4, R - .4, .2, 4, z0, z1, .1, d, "z", 32, M=M)
    for a, c in ((L, L + 2.6), (R - 2.6, R)): P.box(a, c, -1.7, 1.2, z0, z1, .6, t, "z", 32, off=(a * .13 % 1, 0), M=M)
    H = [z1 - 16] * bool(head) + list(mid)
    def block(z):
        for a, h in ((z, 1.7), (z + 14.2, 1.7)): P.box(L - .2, R + .2, -2.1, 1, a, a + h, .5, t, "x", 32, M=M)
        P.box(L + 2.4, R - 2.4, -.6, 1, z + 1.6, z + 14.3, .8, t, "z", 32, off=(.4, .2), M=M); stud(P, x, -.6, z + 7.9, 2.7, b, M, .7, 10, 4, 1.45)
        for sx in (-1, 1): stud(P, x + sx * 2.9, -.6, z + 4.2, 1.0, b, M, .6, 7, 2); stud(P, x + sx * 2.9, -.6, z + 11.6, 1.0, b, M, .6, 7, 2)
    for z in H: block(z)
    lo = z0 + (14.5 if foot else 0); cuts = sorted([(z, z + 16) for z in H] + [(lo, lo)]); prev = None; spans = []
    for a, c in cuts:
        if prev is not None and a - prev > 4: spans.append((prev, a))
        prev = c
    if not head and z1 - prev > 4: spans.append((prev, z1))
    for a, c in spans:                                   # the lattice: crossing laths in the sunk middle
        n = max(1, round((c - a) / 11)); h = (c - a) / n
        for i in range(n):
            for s in (-1, 1): p, q = V3((x - s * 4.6, -.2 - .25 * s, a + h * i + .5)), V3((x + s * 4.6, -.2 - .25 * s, a + h * (i + 1) - .5)); m = (p + q) / 2; ln = (q - p).length; W = M @ Matrix.Translation(m) @ Matrix.Rotation(-math.atan2(q.z - p.z, q.x - p.x), 4, "Y"); P.box(-ln / 2, ln / 2, -.45, .7, -.75, .75, .3, t, "x", 32, off=(i * .2, .3), M=W)
    if foot:
        P.box(L - .6, R + .6, -2.6, 1.4, z0, z0 + 3.8, .8, t, "x", 32, M=M); P.box(L - .2, R + .2, -2.1, 1, z0 + 12.6, z0 + 14.6, .5, t, "x", 32, M=M); P.box(L - .1, R + .1, -1.9, 1, z0 + 3.8, z0 + 5.0, .4, t, "x", 32, M=M)
        for k in range(3): P.box(x - 4.6 + 3.2 * k, x - 2.0 + 3.2 * k, -.9, 1, z0 + 5, z0 + 12.6, .5, t, "z", 32, off=(k * .3, .1), M=M)
def rags(P, x0, x1, z, prof, M=I, seed=1, y=.2):
    """red cloth nailed under a beam: prof = [(share of the width, length)], frayed into tongues"""
    g = np.random.default_rng(seed); s = red(P); W = x1 - x0; n = max(4, int(W / 1.15)); px, pl = zip(*prof); L = [float(np.interp((i + .5) / n, px, pl)) * (g.uniform(.62, 1.0) if i % 2 else g.uniform(.86, 1.12)) for i in range(n)]; off = g.random()
    wave = lambda x, k: y - .55 - .55 * math.sin(x * .9 + off * 9) - .25 * math.sin(x * 2.3) * k
    base = [float(np.interp(i / n, px, pl)) * .52 for i in range(n + 1)]; rows = []; uv = []
    for k in (0, .4, 1): rows.append([M @ V3((x0 + W * i / n, wave(x0 + W * i / n, k) if k else y - .3, z - base[i] * k)) for i in range(n + 1)]); uv.append([(off + W * i / n / 16, 1 - base[i] * k / 32) for i in range(n + 1)])
    P.grid(rows[::-1], uv[::-1], s)
    for i in range(n):                                   # the tongues
        a, b = x0 + W * i / n, x0 + W * (i + 1) / n; q = (a + b) / 2 + g.uniform(-.25, .25); lo = z - max(L[i], max(base[i], base[i + 1]) + 1); m0, m1 = z - base[i], z - base[i + 1]; mz = (min(m0, m1) + lo) / 2
        A = [V3((a, wave(a, 1), m0)), V3((a * .78 + q * .22, wave(q, 1) - .1, mz)), V3((b * .78 + q * .22, wave(q, 1) - .1, mz)), V3((b, wave(b, 1), m1))]; u = off + q / 16; P.face([M @ p for p in A], [(u, 1 - (z - p.z) / 32) for p in A], s); B = [A[1], V3((q, wave(q, 1) + .1, lo)), A[2]]; P.face([M @ p for p in B], [(u, 1 - (z - p.z) / 32) for p in B], s)
RAGS = {"left": [(0, 27), (.35, 14), (.7, 9), (1, 3)], "right": [(0, 3), (.3, 9), (.65, 14), (1, 30)], "short": [(0, 13), (.5, 9), (1, 14)], "both": [(0, 27), (.25, 13), (.5, 5), (.75, 13), (1, 27)], "corner": [(0, 27), (.6, 10), (1, 3)], "corner_r": [(0, 3), (.4, 10), (1, 29)]}
def arch(P, x, z, M=I, deep_=26.0, back=True):
    """gateway 32 wide between two posts, opening 48 high with bevelled shoulders, lintel with a mask to 64; the passage behind it"""
    t, d, b, k = timber(P), timber_dark(P), boss(P), deep(P); O = [(-14.6, 0), (-14.6, 33), (-11, 41), (-5.2, 46), (5.2, 46), (11, 41), (14.6, 33), (14.6, 0)]; pt = lambda q, y: M @ V3((x + q[0], y, z + q[1]))
    T = [(-16, 0), (-16, 33), (-16, 48), (-5.2, 64), (5.2, 64), (16, 48), (16, 33), (16, 0)]                    # face round the opening
    for i in range(7): a, c, e, f = O[i], O[i + 1], T[i + 1], T[i]; P.face([pt(q, .8) for q in (f, a, c, e)][::1], [(q[0] / 32, q[1] / 32) for q in (f, a, c, e)], d)
    for sg in (-1, 1): q = [(sg * 16, 48), (sg * 16, 64), (sg * 5.2, 64)]; q = q if sg > 0 else q[::-1]; P.face([pt(c, .8) for c in q], [(c[0] / 32, c[1] / 32) for c in q], d)
    for i in range(1, 6): a, c = V3((O[i][0], 0, O[i][1])), V3((O[i + 1][0], 0, O[i + 1][1])); m = (a + c) / 2; L = (c - a).length; W = M @ Matrix.Translation((x + m.x, 0, z + m.z)) @ Matrix.Rotation(-math.atan2(c.z - a.z, c.x - a.x), 4, "Y"); P.box(-L / 2 - .3, L / 2 + .3, -1.3, 2, -.2, 2.3, .6, t, "x", 32, off=(i * .23, .1), M=W)
    for sg in (-1, 1): a, c = sorted((x + sg * 14.4, x + sg * 16.2)); P.box(a, c, -1.3, 2, z, z + 33.6, .5, t, "z", 32, M=M)
    P.box(x - 5.4, x + 5.4, -1.7, 1, z + 50.6, z + 62.4, .9, t, "x", 32, M=M); P.box(x - 4.0, x + 4.0, -2.3, 1, z + 52, z + 61, .8, d, "x", 32, M=M); stud(P, x, -2.3, z + 56.5, 2.9, b, M, .6, 10, 3, 1.05)      # the mask over the gate
    for sx in (-1, 1): stud(P, x + sx * 1.2, -3.7, z + 57.3, .7, k, M, .5, 6, 2)
    for sg in (-1, 1):
        for j in range(3): c = x + sg * (7.4 + 2.9 * j); lo = (49.0, 47.2, 44.2)[j]; P.box(c - .9, c + .9, -.6, 1, z + lo, z + 63.6, .5, t, "z", 32, off=(j * .3, 0), M=M)
    v = blockstone(P)                                    # passage
    for i in range(7): a, c = O[i], O[i + 1]; q = [(a, deep_), (a, .8), (c, .8), (c, deep_)][::-1]; P.face([pt(p, y) for p, y in q], [(y / 32, p[1] / 32 + i * .2) for p, y in q], v if i in (0, 6) else k)
    if back: P.face([pt(q, deep_) for q in O[::-1]], [(q[0] / 32, q[1] / 32) for q in O[::-1]], k)
def torch(P, x, z, M=I):
    """golden holder on a post, foot at z, bowl 9 above; returns the place of the flame"""
    g = gold(P); d = plain(P, "gold_old", (150, 88, 26), .45, .3, .08, 230); P.box(x - 2.0, x + 2.0, -2.6, -1.4, z - 1, z + 9.5, .5, d, "z", 16, M=M); T = lambda q: M @ Matrix.Translation((x, q, z))
    P.lathe((0, 0, 0), [(.02, -2.6), (.9, -1.9), (.7, -.8), (1.5, .4), (1.3, 1.6), (2.1, 4.4), (3.3, 6.4), (3.9, 7.6), (3.6, 8.4), (3.0, 7.7), (.02, 6.6)], g, 16, M=T(-6.2)); P.lathe((0, 0, 0), [(3.95, 7.0), (4.25, 7.6), (3.9, 8.1)], d, 16, M=T(-6.2))
    for k in range(3): a = -math.pi / 2 + (k - 1) * 1.15; c = V3((math.cos(a), math.sin(a), 0)); P.tube([T(-6.2) @ (c * r + V3((0, 0, h))) for r, h in ((1.0, .8), (2.3, 1.4), (3.4, 3.4), (4.4, 5.6), (4.3, 8.8), (3.7, 9.9))], [.35, .5, .55, .5, .42, .15], g, 6)      # three claws hold the bowl
    P.tube([M @ V3((x, -2.2, z + 1.5)), M @ V3((x, -4.4, z + .6)), M @ V3((x, -6.2, z + 1.0))], [.8, .7, .8], d, 8); P.lathe((0, 0, 0), [(3.1, 7.3), (.02, 7.9)], P.m("ember"), 12, M=T(-6.2)); return M @ V3((x, -6.2, z + 8.2))

# ---- floor and stone -------------------------------------------------------------------------------------------------------------------------------------------------
def _layout():
    """slabs of a 64 x 64 square as drawn: rows 8 deep, lengths 16 / 24 / 32, two rows joined now and then; repeats on every side"""
    g = np.random.default_rng(12); free = np.ones((8, 8), bool); L = []
    for j in range(8):
        i = 0
        while i < 8:
            if not free[j, i]: i += 1; continue
            w = 1
            while i + w < 8 and free[j, i + w] and w < (4 if g.random() < .25 else 3 if g.random() < .5 else 2): w += 1
            h = 2 if j < 7 and w <= 3 and g.random() < .30 and free[j + 1, i:i + w].all() else 1; free[j:j + h, i:i + w] = False; L.append((i * 8, j * 8, w * 8, h * 8, int(g.integers(3)), g.uniform(-.16, .16))); i += w
    return L
SLABS = _layout()
def slabs(P, rects, z=0.0, keep=None, gap=.28):
    """floor of slabs over rects [(x0, y0, x1, y1)] in game units (y south); keep(x, y) = False leaves a hole"""
    j = joint(P)
    for x0, y0, x1, y1 in rects:
        quad(P, [(x0, -y1, z - .75), (x1, -y1, z - .75), (x1, -y0, z - .75), (x0, -y0, z - .75)], j, 32, I, (0, 1))
        for ty in range(math.floor(y0 / 64), math.ceil(y1 / 64)):
            for tx in range(math.floor(x0 / 64), math.ceil(x1 / 64)):
                for a, b, w, h, k, dz in SLABS:
                    p, q, r, s = max(x0, a + 64 * tx), max(y0, b + 64 * ty), min(x1, a + w + 64 * tx), min(y1, b + h + 64 * ty)
                    if r - p < 1 or s - q < 1 or keep and not keep((p + r) / 2, (q + s) / 2): continue
                    slab(P, p + gap, q + gap, r - gap, s - gap, z + dz * .6, slabstone(P, k + tx + ty))
def slab(P, x0, y0, x1, y1, z, s, r=.55, d=.75):
    F = [V3((x0 + r, -y1 + r, z)), V3((x1 - r, -y1 + r, z)), V3((x1 - r, -y0 - r, z)), V3((x0 + r, -y0 - r, z))]; B = [V3((x0, -y1, z - d)), V3((x1, -y1, z - d)), V3((x1, -y0, z - d)), V3((x0, -y0, z - d))]; uv = lambda p: (p.x / 32, p.y / 32); P.face(F, [uv(p) for p in F], s)
    for i in range(4): k = (i + 1) % 4; q = [B[i], B[k], F[k], F[i]]; P.face(q, [uv(p) for p in q], s)
def drop(P, L, z0, z1, M=I, seed=0, cap=True, trim=0, ext=0):
    """wall of blocks L long (x), front y = 0, from z0 up to z1; cap = the pale edge stones of the floor above"""
    g = np.random.default_rng((seed + 7) % 99991); quad(P, [(0, .8, z0), (L, .8, z0), (L, .8, z1), (0, .8, z1)], joint(P), 32, M); top = z1 - (6.4 if cap else 0); n = max(1, round((top - z0) / 8)); h = (top - z0) / n
    for r in range(n):
        x = -8.0 if (n - r) % 2 else 0.0
        while x < L - .1:
            a, b = max(0, x), min(L, x + 16); x += 16
            if b - a > .8: tile(P, a + .22, b - .22, z0 + h * r + .2, z0 + h * (r + 1) - .2, g.uniform(-.2, .15), blockstone(P, int(g.integers(2))), .7, M, 32, (g.random(), g.random()))
    if cap:
        for i in range(math.ceil(L / 16 - .01)): a, b = max(trim, 16 * i), min(L - trim, 16 * i + 16); a -= ext * (i == 0); b += ext * (b > L - .1); b - a > 1 and P.box(a + .2, b - .2, -.7, 5, z1 - 6.2, z1 + .1, .8, capstone(P), "x", 32, off=(g.random(), g.random()), M=M)
def block(P, x0, y0, x1, y1, z0, z1, cap=True):
    """free standing block of stone: four walls and a top of slabs"""
    W, D = x1 - x0, y1 - y0
    for k, (o, L, a) in enumerate((((x0, -y1), W, 0), ((x1, -y1), D, math.pi / 2), ((x1, -y0), W, math.pi), ((x0, -y0), D, -math.pi / 2))): drop(P, L, z0, z1, Matrix.Translation((o[0], o[1], 0)) @ Matrix.Rotation(a, 4, "Z"), int(x0 + y0) + k, cap, 5 if k % 2 else 0, 0 if k % 2 else .7)
    slabs(P, [(x0 + 4, y0 + 4, x1 - 4, y1 - 4)] if cap and min(W, D) > 12 else [(x0 + .5, y0 + .5, x1 - .5, y1 - .5)], z1)
def grooves(P, x0, y0, x1, y1, z=0.0):
    """the great floor of rooms 5 and 15: three sunk frames one inside the other, two dark ribs each"""
    r1, r2 = capstone(P), blockstone(P)
    for k in range(3):
        o = 28 * k; a, b, c, d = x0 + o, y0 + o, x1 - o, y1 - o
        if c - a < 12 or d - b < 12: break
        for w, h, s, i in ((3.2, .8, r1, 0), (2.6, .45, r2, 3.6), (3.2, .8, r1, 6.6)):
            for p in ((a + i, b + i, c - i, b + i + w), (a + i, d - i - w, c - i, d - i), (a + i, b + i + w, a + i + w, d - i - w), (c - i - w, b + i + w, c - i, d - i - w)): P.box(p[0], p[2], -p[3], -p[1], z - .5, z + h, .35, s, "x" if p[2] - p[0] > p[3] - p[1] else "y", 32)
def channels(P, paths, z=0.0):
    """the rails of the rolling balls (rooms 5, 15): two pale ribs with a dark bed between them along the very way of the programs; measured: the drawn frames lie on these lines"""
    r1, r2 = capstone(P), joint(P)
    def ring(a, b, c, d, o, w, h, s):      # rectangle a b c d grown by o, the rib lies inside its outer line
        a, b, c, d = a - o, b - o, c + o, d + o
        for p in ((a, b, c, b + w), (a, d - w, c, d), (a, b + w, a + w, d - w), (c - w, b + w, c, d - w)): P.box(p[0], p[2], -p[3], -p[1], z - .5, z + h, .35 if h > .5 else .02, s, "x" if p[2] - p[0] > p[3] - p[1] else "y", 32)
    for a, b, c, d in paths:
        ring(a, b, c, d, 7.2, 2.6, 1.3, r1); ring(a, b, c, d, -4.6, 2.6, 1.3, r1) if c - a > 20 else P.box(a + 4.6, c - 4.6, -d + 4.6, -b - 4.6, z - .5, z + 1.3, .35, r1, "y", 32)
        ring(a, b, c, d, 4.6, 9.2, .12, r2)
def spikes(P, x0, y0, x1, y1, z=0.0, step=8.0, h=8.0):
    """field of iron spikes, rows shifted by half a step"""
    quad(P, [(x0, -y1, z), (x1, -y1, z), (x1, -y0, z), (x0, -y0, z)], blockstone(P), 32, I, (0, 1)); s = own(P, "shrine_spike", _spike); g = np.random.default_rng(int(x0 + 3 * y0 + 5) % 99991)
    for j in range(int((y1 - y0) / step * 2)):
        for i in range(int((x1 - x0) / step)):
            x, y = x0 + step * (i + .25 + .5 * (j % 2)), -y0 - step / 2 * (j + .5); q = h * g.uniform(.86, 1.08); t = V3((x + g.uniform(-.3, .3), y + g.uniform(-.3, .3), z + q)); ph = g.uniform(0, 1); R = [V3((x + 1.75 * math.cos(tau * (k + ph) / 6), y + 1.75 * math.sin(tau * (k + ph) / 6), z)) for k in range(6)]
            for k in range(6): P.face([R[k], R[(k + 1) % 6], t], [(k / 6, .02), ((k + 1) / 6, .02), ((k + .5) / 6, .98)], s)
def _spike():
    n = 64; v = np.mgrid[0:n, 0:n][0] / n; r = np.random.default_rng(3); c = np.array((58, 58, 66), float) * (1 - v)[..., None] + np.array((226, 226, 232), float) * v[..., None]; return material("shrine_spike", c * (1 + r.normal(0, .04, (n, n)))[..., None], .35, .4)

# ---- wood ------------------------------------------------------------------------------------------------------------------------------------------------------------
def log(P, a, b, r=3.9, slot=None, seg=12, half=False):
    """round log with sawn ends"""
    a, b = V3(a), V3(b); d = (b - a).normalized(); up = V3((0, 0, 1)) if abs(d.z) < .9 else V3((0, 1, 0)); u = d.cross(up).normalized(); w = u.cross(d); L = (b - a).length; s = logwood(P) if slot is None else slot; e = logend(P); ph = P.rng.uniform(0, 1); q = int(P.rng.integers(4)) / 4
    ring = lambda c, k: [c + (u * math.cos(tau * i / seg) + w * math.sin(tau * i / seg)) * k for i in range(seg + 1)]; R = [ring(a, r - .5), ring(a + d * .6, r), ring(a.lerp(b, .5), r * 1.02), ring(b - d * .6, r), ring(b, r - .5)]
    P.grid(R, [[(q + .25 * i / seg, ph + v / 48) for i in range(seg + 1)] for v in (0, .6, L / 2, L - .6, L)], s, (R[0][1] - R[0][0]).cross(R[1][0] - R[0][0]).dot(R[0][0] - a) < 0)
    uv = [(.5 + .46 * math.cos(tau * i / seg), .5 + .46 * math.sin(tau * i / seg)) for i in range(seg)]
    for c, F, n in ((a, R[0][:seg], -d), (b, R[4][:seg], d)): g = (F[1] - F[0]).cross(F[2] - F[0]).dot(n) < 0; P.face(F[::-1] if g else F, uv[::-1] if g else uv, e)
def strap(P, c, d, r, w=1.6):
    """iron band round a log"""
    d = V3(d).normalized(); u = d.orthogonal().normalized(); v = d.cross(u); R = [[V3(c) + d * o + (u * math.cos(tau * i / 12) + v * math.sin(tau * i / 12)) * k for i in range(13)] for o, k in ((-w / 2, r), (-w / 2, r + .35), (w / 2, r + .35), (w / 2, r))]; P.grid(R, [[(i / 12, j / 3) for i in range(13)] for j in range(4)], iron(P), (R[0][1] - R[0][0]).cross(R[1][0] - R[0][0]).dot(d) < 0 and False)
def platform(P, x0, y0, x1, y1, z0, z1, along="x"):
    """platform of logs (8 apart) with iron bands on a framed box, as in rooms 1, 2, 6; game units, y south"""
    t, d = logwood(P), logdark(P); n = max(1, round(((y1 - y0) if along == "x" else (x1 - x0)) / 8)); r = 3.95; z = z1 - r
    for k in range(n):
        c = (y0 if along == "x" else x0) + 8 * k + 4; j = P.rng.uniform(0, .8, 2)
        if along == "x": a, b = V3((x0 - .4 - j[0], -c, z)), V3((x1 + .4 + j[1], -c, z))
        else: a, b = V3((c, -y1 - .4 - j[0], z)), V3((c, -y0 + .4 + j[1], z))
        log(P, a, b, r); q = (b - a).normalized(); [strap(P, a + q * o if o > 0 else b + q * o, q, r) for o in (4.4, -4.4)]
    h = z1 - 2 * r
    if h - z0 < 4: return
    for a, b, o, L in ((V3((x0 + 1, -y1 + 1.2, 0)), 0, 0, x1 - x0 - 2), (V3((x1 - 1.2, -y1 + 1, 0)), math.pi / 2, 0, y1 - y0 - 2), (V3((x1 - 1, -y0 - 1.2, 0)), math.pi, 0, x1 - x0 - 2), (V3((x0 + 1.2, -y0 - 1, 0)), -math.pi / 2, 0, y1 - y0 - 2)):
        M = Matrix.Translation(a) @ Matrix.Rotation(b, 4, "Z"); m = max(1, round(L / 16)); w = L / m; quad(P, [(0, 1.6, z0), (L, 1.6, z0), (L, 1.6, h + 2), (0, 1.6, h + 2)], deep(P), 32, M)
        for i in range(m + 1): P.box(max(0, w * i - 1.2), min(L, w * i + 1.2), -.3, 2, z0, h + 1, .4, t, "z", 32, off=(i * .27, 0), M=M)
        rows = max(1, round((h - z0) / 12)); hh = (h - z0) / rows
        for i in range(m):
            for k in range(rows + 1): zz = min(h - .8, max(z0 + .9, z0 + hh * k)); P.box(w * i + 1.2, w * (i + 1) - 1.2, .2, 2, zz - .8, zz + .8, .3, t, "x", 32, off=(k * .3, i * .2), M=M)
            for k in range(rows): P.box(w * (i + .5) - .8, w * (i + .5) + .8, .5, 2, z0 + hh * k, z0 + hh * (k + 1), .3, d, "z", 32, M=M); [P.box(w * i + 1.6 + u * w / 2, w * i + w / 2 - 1.4 + u * w / 2, 1.0, 2, z0 + hh * k + 1.4, z0 + hh * (k + 1) - 1.4, .3, d, "z", 32, off=(u * .4 + i * .1, k * .3), M=M) for u in (0, 1)]
def stairs(P, x0, y0, n, rise, width=32.0, z0=0.0, toward="E"):
    """stairs of log pairs climbing along x; toward = the side of the foot; steps 16 deep on legs"""
    for k in range(n):
        z = z0 + rise * (k + 1); a = x0 + 16 * k if toward == "W" else x0 + 16 * (n - 1 - k)
        for o in (4, 12): log(P, (a + o, -y0 - width, z - 3.9), (a + o, -y0, z - 3.9), 3.9); [strap(P, (a + o, -y0 - w, z - 3.9), (0, 1, 0), 3.9) for w in (4, width - 4)]
        for y in (-y0 - 3, -y0 - width + 3):
            for o in (2.6, 13.4): P.box(a + o - 1.2, a + o + 1.2, y - 1.2, y + 1.2, z0, z - 7.4, .4, logdark(P), "z", 32, off=(k * .2, o * .1))
            if z - z0 > 12: P.box(a + 2, a + 14, y - .6, y + .6, z0 + (z - z0) * .42, z0 + (z - z0) * .42 + 1.8, .3, logwood(P), "x", 32)
def walkway(P, x0, y0, x1, y1, z, legs=True, brace=18.0):
    """footbridge along x (32 wide): round planks across, nailed edge beams; brace = slanting struts below"""
    t, d = logwood(P), logdark(P); n = max(1, round((x1 - x0) / 8)); w = (x1 - x0) / n
    for k in range(n): a = x0 + w * (k + .5); j = P.rng.uniform(-.5, .5, 2); log(P, (a, -y1 + 1.8 + j[0], z - 2.6), (a, -y0 - 1.8 + j[1], z - 2.6), min(3.5, w * .47), None, 10)
    for y in (-y1 + 1.6, -y0 - 1.6):
        m = max(1, round((x1 - x0) / 16))
        for i in range(m): a, b = x0 + (x1 - x0) * i / m, x0 + (x1 - x0) * (i + 1) / m; P.box(a + .2, b - .2, y - 1.5, y + 1.5, z - .9, z + 1.2, .6, t, "x", 32, off=(i * .31 % 1, i * .17 % 1)); [stud(P, q, y - 1.5 if y < -(y0 + y1) / 2 else y + 1.5, z + .2, .5, steel(P), I, .6 if y < -(y0 + y1) / 2 else -.6, 6, 2) for q in (a + 1.6, b - 1.6)]
        P.box(x0, x1, y - 1.2, y + 1.2, z - 7.6, z - 5.4, .4, d, "x", 32)
    if brace:
        for i in range(max(2, round((x1 - x0) / 64) + 1)): a = x0 + 4 + (x1 - x0 - 8) * i / max(1, round((x1 - x0) / 64)); P.tube([V3((a, -y1 + 2, z - 7)), V3((a, -y0 - 1, z - 7 - brace))], 1.1, d, 6, vlen=32); P.box(a - 1.3, a + 1.3, -y1 + .5, -y0 - .5, z - 9.2, z - 6.6, .4, t, "y", 32)
def deck(P, cells, z, along="x", seed=1, ragged=5.0, w=5.33):
    """broken platform of planks over cells (16 units, y south): planks run along `along`, their ends stick out unevenly"""
    g = np.random.default_rng(seed); S = set(cells); t = logwood(P); k3 = round(16 / w); w = 16 / k3
    for line in sorted({c[1] if along == "x" else c[0] for c in S}):
        run = sorted(c[0] if along == "x" else c[1] for c in S if (c[1] if along == "x" else c[0]) == line); i = 0
        while i < len(run):
            j = i
            while j + 1 < len(run) and run[j + 1] == run[j] + 1: j += 1
            for q in range(k3):
                a, b = 16 * run[i] - g.uniform(-2, ragged), 16 * run[j] + 16 + g.uniform(-2, ragged); c0 = 16 * line + w * q; h = z + g.uniform(-.35, .1); o = (int(g.integers(4)) / 4, g.random())
                if along == "x": P.box(a, b, -c0 - w + .15, -c0 - .15, h - 2.4, h, .6, t, "x", 32, off=o, end=logend(P))
                else: P.box(c0 + .15, c0 + w - .15, -b, -a, h - 2.4, h, .6, t, "y", 32, off=o, end=logend(P))
                for e in (a + 1.5, b - 1.5): p = (e, -c0 - w / 2) if along == "x" else (c0 + w / 2, -e); P.blob((p[0], p[1], h), .42, iron(P), (1, 1, .5), 6, 3)
            i = j + 1

# ---- carpet ------------------------------------------------------------------------------------------------------------------------------------------------------------
def carpet(P, x0, x1, way, holes=()):
    """carpet along a stair: way = [(y south, z)] from the top end down, x0..x1 its width; red cord on both edges; holes = [(x, y, r)] burnt through to the boards"""
    s, c = purple(P), cord(P); pts = [V3((0, -y, z + .5)) for y, z in way]; rows = []; uv = []; d = 0.0; Q = []
    for a, b in zip(pts, pts[1:]):
        L = (b - a).length; n = max(1, round(L / 12))
        for k in range(n): Q.append(a.lerp(b, k / n))
    Q.append(pts[-1]); nx = max(2, round((x1 - x0) / 16))
    for i, q in enumerate(Q):
        if i: d += (q - Q[i - 1]).length
        rows.append([V3((x0 + (x1 - x0) * j / nx, q.y, q.z + .12 * math.sin(j * 2.1 + i * 1.3))) for j in range(nx + 1)]); uv.append([((x1 - x0) * j / nx / 32, -d / 32) for j in range(nx + 1)])
    P.grid(rows[::-1], uv[::-1], s, False)
    for x in (x0, x1): P.tube([V3((x, q.y, q.z + .3)) for q in Q], 1.05, c, 8, vlen=4)
    g = np.random.default_rng(len(way) + 3); ch = plain(P, "shrine_char", (24, 16, 22), .98, 0, .2, 240); w = logdark(P)
    zat = lambda y: next((a[1] for a, b in zip(way, way[1:]) if a[1] == b[1] and a[0] - .1 <= y <= b[0] + .1), way[0][1]) + .5
    for hx, hy, r in holes:
        n = 16; q = [r * g.uniform(.62, 1.15) for _ in range(n)]; z = zat(hy) + .2; ring = lambda k, h: [V3((hx + q[i % n] * k * math.cos(tau * i / n), -hy + q[i % n] * k * math.sin(tau * i / n) * .85, h)) for i in range(n + 1)]
        P.grid([ring(1.25, z - .15), ring(1.0, z + .25), ring(.8, z)], [[(i / n, k / 2) for i in range(n + 1)] for k in range(3)], ch); F = ring(.82, z + .03)[:n]; P.face(F, [(p.x / 32, p.y / 32) for p in F], w)
def emblem(P, x, z, M=I):
    """silver shield with a violet stone and two red knobs (beside the demon), 14 x 17, middle at x, foot at z"""
    s = steel(P); O = [(-6.8, 17), (-6.8, 4.5), (-2.6, 0), (2.6, 0), (6.8, 4.5), (6.8, 17)]; o = lambda k, y: [M @ V3((x + a * k, y, z + 8.5 + (b - 8.5) * k)) for a, b in O]
    for (k0, y0), (k1, y1), sl in (((1, 1), (1, -1.6), s), ((1, -1.6), (.84, -2.4), s), ((.84, -2.4), (.76, -1.6), s)): A, B = o(k0, y0), o(k1, y1); [P.face([A[i], A[(i + 1) % 6], B[(i + 1) % 6], B[i]][::1], [(0, 0), (.3, 0), (.3, .1), (0, .1)], sl) for i in range(6)]
    P.face(o(.77, -1.5), [(a / 32, b / 32) for a, b in O], plain(P, "emblem_ground", (70, 62, 104), .5, .2, .06, 241)); j = plain(P, "violet_stone", (126, 62, 214), .12, 0, .05, 242, ((90, 30, 190), .5)); stud(P, x, -1.5, z + 8.8, 3.7, j, M, .7, 16, 6, 1.45)
    P.tube([M @ V3((x + 4.0 * math.cos(tau * i / 20), -1.8, z + 8.8 + 5.7 * math.sin(tau * i / 20))) for i in range(20)], .5, s, 6, closed=True); k = plain(P, "red_knob", (220, 40, 28), .3, 0, .05, 243)
    for sg in (-1, 1): stud(P, x + sg * 6.4, -1.8, z + 17, 1.3, k, M, 1.0, 8, 4)
