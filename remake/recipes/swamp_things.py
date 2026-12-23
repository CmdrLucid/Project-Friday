"""THINGS OF THE SWAMP AND THE TWO SHRINE ENTRANCES (rooms 431 432 433 436 and 426).   python3 remake/tools/build_asset.py swamp_things   (ONLY=Name[,Name])
Read on the ROM pictures 2026-12-23.  Boardwalk: 32 wide, planks across, top 16 above the water, round posts every 48; Boardwalk_Broken = the gap Nigel jumps over (432).  Dead_Tree_1..3 / Dead_Stumps, Swamp_Reeds_32 / _64 (thick grass, 14 high, stands in the water),
Stone_Gate (433, closed) + Stone_Gate_Open: wall between two carved pillars, 80 wide, golden orb; Rock_Face (433, side entrance): the whole piece of cliff with the face, 112 wide, 128 high; Cave_Arch (426): ring of blue green boulders; Paving (426) 32 x 48; Fence_Rustic (426) 48 long;
Rock_Shelf (426): ledge on the cliff for two pines.  Things for a wall: face y = 0, front to -y; all others: origin = middle on the ground."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import numpy as np
import gameprop as G
from gameprop import Paint, material, smooth_path
from homeprops import Piece, tau
from joinery import plain, own, gold, iron
from mathutils import Matrix, Vector
G.start(); G.SMALL = True
import shrinekit as S, cavekit as C, crags
from groundkit import tilenoise
V3 = Vector; ONLY = [n for n in os.environ.get("ONLY", "").split(",") if n]; I = Matrix.Identity(4)
def plank(P): return own(P, "swamp_plank", lambda: G.wood("swamp_plank", (186, 148, 74), 4, 501, 512, .85, 1.1))
def pole(P): return own(P, "swamp_pole", lambda: G.wood("swamp_pole", (196, 140, 66), 3, 502, 256, .8, 1.1))
def moss(P): return plain(P, "swamp_moss", (92, 128, 42), .95, 0, .16, 503)
def dead(P): return own(P, "dead_wood", lambda: G.wood("dead_wood", (196, 156, 98), 3, 504, 256, .85, 1.2))
def walk(P, x0, x1, gap=(), ends=(0, 0)):
    g = P.rng; n = round((x1 - x0) / 6.4); s, q = plank(P), pole(P); w = (x1 - x0) / n
    for i in range(n):
        a, b = x0 + w * i, x0 + w * (i + 1); m = (a + b) / 2
        if any(u < m < v for u, v in gap): continue
        cut = g.random() < .16; j = g.uniform(-.9, 1.1, 2); t = g.uniform(-.03, .03); M = Matrix.Translation((m, 0, 0)) @ Matrix.Rotation(t, 4, "Z") @ Matrix.Rotation(g.uniform(-.02, .02), 4, "Y"); o = (int(g.integers(4)) / 4, g.random()); y0, y1 = -15.6 + j[0], 15.6 + j[1]
        if cut: y0, y1 = (y0 + g.uniform(4, 9), y1) if g.random() < .5 else (y0, y1 - g.uniform(4, 9))
        P.box(-w / 2 + .3, w / 2 - .3, y0, y1, -2.2 + g.uniform(-.2, .1), g.uniform(-.25, .15), .7, s, "y", 32, off=o, end=S.logend(P), M=M)
        if g.random() < .45: P.blob(M @ V3((g.uniform(-1.6, 1.6), g.uniform(-11, 11), .0)), g.uniform(1.3, 2.4), moss(P), (1.0, 1.7, .16), 9, 4, .15)
    for y in (-11, 11):
        for u, v in _spans(x0, x1, gap): P.tube([V3((u + 1, y, -3.6)), V3(((u + v) / 2, y, -3.8)), V3((v - 1, y, -3.6))], 1.5, q, 8, vlen=32)
def _spans(x0, x1, gap):
    L = [x0] + [q for u in sorted(gap) for q in u] + [x1]; return [(a, b) for a, b in zip(L[::2], L[1::2]) if b - a > 4]
def pile(P, x, y, top=2.6, foot=-26, r=2.5):
    s = pole(P); P.lathe((x, y, 0), [(r * 1.05, foot), (r, foot * .5), (r * 1.04, -2), (r * .98, top - 1.3), (r * .7, top - .2), (.02, top)], s, 12, vs=[0, .4, .8, .9, .95, 1], wob=lambda a, z: .05 * math.sin(3 * a + x)); P.lathe((x, y, 0), [(r * .97, top - 1.25), (r * .7, top - .1), (.02, top + .1)], S.logend(P), 12)
def boardwalk(): P = Piece("Boardwalk_96", 1); walk(P, -48, 48); [pile(P, x, y) for x in (-24, 24) for y in (-15.6, 15.6)]; [P.tube([V3((x, -15, -7)), V3((x, 15, -7))], 1.6, pole(P), 8, vlen=32) for x in (-24, 24)]; return P
def broken():
    P = Piece("Boardwalk_Broken", 5); walk(P, -48, 48, [(-10, 14)]); [pile(P, x, y) for x, y in ((-24, -15.6), (-24, 15.6), (-10, -14.5), (-10, 14.5), (30, -15.6), (30, 15.6))]; pile(P, 8, 13, -4, r=2.3)
    for a, b in (((-9, -6, -5), (2, -4, -13)), ((-9, 5, -5), (0, 7, -11)), ((13, 2, -4), (6, 4, -10))): P.tube([V3(a), (V3(a) + V3(b)) / 2 + V3((0, 0, .8)), V3(b)], [1.6, 1.5, .5], dead(P), 7, vlen=32)
    P.box(-3.2, 3.2, -13, 6, -1.1, 1.1, .7, plank(P), "y", 32, M=Matrix.Translation((2, 0, -15.5)) @ Matrix.Rotation(.5, 4, "Z") @ Matrix.Rotation(.16, 4, "X")); return P
def tree(k):
    """dead swamp tree: crooked trunk, bare bent branches with claws of twigs, roots in the water"""
    P = Piece("Dead_Tree_%d" % k, 20 + k); g = np.random.default_rng(60 + k); s = dead(P)
    def branch(p, d, L, r, depth):
        Q = [V3(p)]; d = V3(d).normalized(); n = max(3, int(L / 3.5)); w = V3(g.normal(size=3)) * .22
        for i in range(n): d = (d + w * math.sin(i * 1.7 + depth) + V3(g.normal(size=3)) * .13 + V3((0, 0, .07))).normalized(); Q.append(Q[-1] + d * L / n)
        P.tube(smooth_path(Q, 3), [r * (1 - .72 * i / (3 * n)) for i in range(3 * n + 1)], s, 8 if r > 1 else 6, vlen=24)
        if depth < 3:
            for t in ((.42, .68, .9) if depth == 0 else (.45, .8) if depth == 1 else (.7,)):
                i = min(n - 1, int(t * n)); a = g.uniform(0, tau); side = V3((math.cos(a), math.sin(a), g.uniform(.2, .8))); branch(Q[i], side + (Q[i + 1] - Q[i]).normalized() * .5, L * g.uniform(.42, .62), r * (1 - .72 * t) * .72, depth + 1)
    H = (34, 26, 20)[k - 1]; branch((0, 0, -4), (g.uniform(-.2, .2), g.uniform(-.2, .2), 1), H, (2.5, 2.1, 1.7)[k - 1], 0)
    for i in range(5): a = tau * (i + g.uniform(-.2, .2)) / 5; c = V3((math.cos(a), math.sin(a), 0)); P.tube(smooth_path([V3((0, 0, 4)), c * 2.2 + V3((0, 0, 1.6)), c * 5.0 + V3((0, 0, -.4)), c * 7.5 + V3((0, 0, -3))], 3), [1.5] * 3 + [1.2] * 3 + [.8] * 3 + [.4], s, 6, vlen=24)
    return P
def stumps():
    P = Piece("Dead_Stumps", 30); g = P.rng; s = dead(P)
    for i in range(7): x, y = -13 + 4.4 * i + g.uniform(-1, 1), g.uniform(-3.5, 3.5); h = g.uniform(5, 14); a = g.uniform(0, tau); l = g.uniform(1, 3.5); P.tube(smooth_path([V3((x, y, -5)), V3((x, y, h * .4)), V3((x + l * math.cos(a) * .5, y + l * math.sin(a) * .5, h * .75)), V3((x + l * math.cos(a), y + l * math.sin(a), h))], 3), [1.15] * 4 + [1.0] * 3 + [.8, .7, .35], s, 7, vlen=24)
    return P
def reed_mat(P):
    def make():          # v along the blade
        n = 64; v, u = np.mgrid[0:n, 0:n] / n; r = np.random.default_rng(8); c = np.array((30, 74, 34), float) * (1 - v)[..., None] + np.array((112, 178, 66), float) * v[..., None]; k = np.floor(u * 8); c *= (.82 + .05 * k)[..., None]; w = ((k % 4) == 3)[..., None] * np.clip(v - .25, 0, 1)[..., None]; c = c * (1 - w) + np.array((196, 168, 84), float) * w; return material("reed_blade", c * (1 + r.normal(0, .04, (n, n)))[..., None], .9, double=True)
    return own(P, "reed_blade", make)
def reeds(name, W, D, dense=.36, H=14.0):
    """bed of thick swamp grass over W x D, the edge lower and leaning out; every blade two faces"""
    P = Piece(name, W); g = np.random.default_rng(W + D); s = reed_mat(P); gr = plain(P, "reed_ground", (34, 62, 34), .98, 0, .15, 510); n = int(W * D * dense)
    R = lambda a: (abs(math.cos(a)) ** 4 + abs(math.sin(a)) ** 4) ** -.25; wob = lambda a: 1 + .06 * math.sin(3 * a + W) + .05 * math.sin(5 * a + 1); m = 24
    ring = lambda k, z: [V3((W / 2 * k * R(tau * i / m) * wob(tau * i / m) * math.cos(tau * i / m), D / 2 * k * R(tau * i / m) * wob(tau * i / m) * math.sin(tau * i / m), z)) for i in range(m + 1)]; P.grid([ring(1.02, -3), ring(.95, .6), ring(.6, 2.0), ring(.02, 2.2)], [[(i / m * 4, k * .3) for i in range(m + 1)] for k in range(4)], gr)
    for _ in range(n):
        a = g.uniform(0, tau); q = g.random() ** .5; f = R(a) * wob(a); x, y = W / 2 * .97 * q * f * math.cos(a), D / 2 * .97 * q * f * math.sin(a); e = max(0, (q - .72) / .28); h = H * g.uniform(.72, 1.12) * (1 - .38 * e); b = g.uniform(0, tau); lean = V3((math.cos(a), math.sin(a), 0)) * (.35 * e * h) + V3((g.normal(), g.normal(), 0)) * h * .10; w = V3((-math.sin(b), math.cos(b), 0)) * g.uniform(.42, .72); p = V3((x, y, .6)); u = (int(g.integers(8)) + .5) / 8; md = p + lean * .32 + V3((0, 0, h * .58)); t = p + lean + V3((0, 0, h))
        P.face([p - w, p + w, md + w * .8, md - w * .8], [(u - .04, .02), (u + .04, .02), (u + .04, .6), (u - .04, .6)], s); P.face([md - w * .8, md + w * .8, t], [(u - .04, .6), (u + .04, .6), (u, .98)], s)
    return P
def gate_stone(P):
    def make(): p = Paint(32, 32, (136, 160, 170), 12, .0, 520); t = tilenoise(p.x, p.y, 32); p.c *= (1 + .12 * t(8, 1) + .12 * t(2, 2) + .09 * t(.67, 3))[..., None]; w = np.clip(t(4, 4) - .35, 0, 1)[..., None]; p.c = p.c * (1 - w) + np.array((92, 124, 92), float) * w; return material("gate_stone", p.c, .85, normal=(t(2, 2) + t(.67, 3) * .8) * 1.2)
    return own(P, "gate_stone", make)
def gate_dark(P): return plain(P, "gate_stone_dark", (76, 92, 102), .9, 0, .14, 521, size=16)
def pillar(P, x, h=46.0):
    s, d = gate_stone(P), gate_dark(P); P.box(x - 7.6, x + 7.6, -4.6, 5, 0, h - .5, .8, d, "z", 32)
    for z0, z1, o in ((0, 3.4, 1.0), (15.4, 18.4, .7), (30.4, 32.6, .5), (h - 3, h, .9)): P.box(x - 7.6 - o * .4, x + 7.6 + o * .4, -4.8 - o, 5, z0, z1, .7, s, "x", 32, off=(z0 * .03, .2))
    for k in range(4): P.box(x - 6.2 + 3.3 * k, x - 3.9 + 3.3 * k, -5.5, 4, 3.6, 15.2, .6, s, "z", 32, off=(k * .3, 0))
    P.box(x - 6.6, x + 6.6, -5.4, 4, 18.8, 30, .9, s, "z", 32, off=(.3, .3)); S.stud(P, x, -5.4, 24.4, 3.6, s, I, .7, 12, 4); P.tube([V3((x + 5.0 * math.cos(tau * i / 16), -5.4, 24.4 + 4.7 * math.sin(tau * i / 16))) for i in range(16)], .45, d, 6, closed=True)
    P.box(x - 6.6, x + 6.6, -5.4, 4, 33, h - 3.4, .8, s, "z", 32, off=(.6, .1)); P.box(x - 3.4, x + 3.4, -6.0, 4, 34.6, h - 5, .7, d, "z", 32); [S.stud(P, x + q, -5.4, 38.4, .9, d, I, .7, 7, 2) for q in (-5, 5)]
def gate(open_=False):
    """closed: wall of big blocks with a broken, stepped top and the golden orb; open: the blocks have sunk, a dark way with an iron-grey frame"""
    P = Piece("Stone_Gate_Open" if open_ else "Stone_Gate", 40); s, d = gate_stone(P), gate_dark(P); g = np.random.default_rng(9); [pillar(P, x) for x in (-32.4, 32.4)]
    prof = lambda x: 56 - .030 * abs(x + 2) ** 2.05 + 1.5 * math.sin(x * .9); P.box(-25, 25, 1.4, 5, 0, 38, .1, d)
    if open_:
        P.box(-24.6, 24.6, -2.4, 4, 40.5, 47, 1.0, s, "x", 32); 
        for i in range(6): a, b = -24.6 + 8.2 * i, -24.6 + 8.2 * (i + 1); prof((a + b) / 2) > 49 and P.box(a + .2, b - .2, -2 + g.uniform(-.3, .3), 4, 47, prof((a + b) / 2) + 1, .9, s, "x", 32, off=(g.random(), g.random()))
        for sg in (-1, 1): a, b = sorted((sg * 24.8, sg * 21.4)); P.box(a, b, -2.8, 4, 0, 40.6, .7, d, "z", 32); [S.stud(P, sg * 23.1, -2.8, z, .9, s, I, .7, 7, 2) for z in (6, 16, 26, 36)]
        P.v = [v for v in P.v]; q = C.void(P); P.face([V3((-21.4, 1.2, 0)), V3((21.4, 1.2, 0)), V3((21.4, 1.2, 40.6)), V3((-21.4, 1.2, 40.6))], [(0, 0), (1, 0), (1, 1), (0, 1)], q)
    else:
        z = 0.0; r = 0; H = (6.6, 6.2, 6.8, 6.4, 6.2, 6.6, 6.0, 6.2, 5.4)
        for h in H:
            n = 5; off = 5.0 if r % 2 else 0; X = [-24.6] + [q for q in np.arange(-24.6 + off + (0 if off else 9.84), 24.5, 9.84)] + [24.6]
            for a, b in zip(X, X[1:]):
                top = min(z + h, prof((a + b) / 2) + g.uniform(-1, 1))
                if top - z > 2.4: P.box(a + .18, b - .18, -2.4 + g.uniform(-.5, .4), 4, z + .15, top - .15, 1.0, s, "x", 32, off=(g.random(), g.random()))
            z += h; r += 1
    k = gold(P); zz = 27.5 if not open_ else 51.5; rr = 5.4 if not open_ else 4.2; o = plain(P, "orb_yellow", (250, 206, 70), .18, 0, .04, 523, ((255, 190, 60), .5)); P.tube([V3((rr * 1.12 * math.cos(tau * i / 24), -3.0, zz + rr * 1.12 * math.sin(tau * i / 24))) for i in range(24)], 1.0, plain(P, "orb_blue", (74, 130, 216), .3, .2, .06, 524), 8, closed=True); S.stud(P, 0, -2.8, zz, rr, o, I, .72, 20, 7)
    for x0, z0, x1, z1 in ((-20, 38, -23, 45), (-18, 40, -17, 47), (17, 42, 21, 49), (20, 40, 25, 44)): P.tube([V3((x0, 0, z0)), V3((x0, -1, z0 + 2)), V3((x1, -1.4, z1))], [.6, .5, .15], dead(P), 6, vlen=24) if not open_ else None      # dry twigs over the wall
    return P
def rockface():
    """face that grew out of the cliff (433, second version: user on the first 'sieht wirklich nicht gut aus', a cartoon on a plate): 112 wide, 128 high like the cliff; one skin of rock, measured on the straightened drawing (middle of the mouth = x 0):
    way in 38 wide and 50 high under a lip that hangs lower on the left, a roll of rock above it, two pale round stones as eyes in dark hollows 32 apart at z 72 (no pupils), brows in a V up from the nose, two great cheeks that run down beside the mouth"""
    P = Piece("Rock_Face", 50); W, H = 56.0, 128.0; ex = lambda a, b: np.exp(-(a ** 2 + b ** 2))
    LIP = ((-60, 44), (-20, 46.5), (-15, 47), (-8, 43.5), (-2, 44), (5, 47.5), (13, 51), (17.5, 49.5), (20, 46), (60, 44)); lx, lz = zip(*LIP)
    def seg(x, z, a, b, w):                             # distance to a line, soft
        ux, uz = b[0] - a[0], b[1] - a[1]; t = np.clip(((x - a[0]) * ux + (z - a[1]) * uz) / (ux * ux + uz * uz), 0, 1); return np.exp(-(((x - a[0] - t * ux) ** 2 + (z - a[1] - t * uz) ** 2) / w ** 2))
    def mouth(x, z): side = np.minimum(x + 19.5 + .8 * np.sin(z * .21), 19.0 + .8 * np.sin(z * .25 + 1) - x); return np.minimum(side, np.interp(x, lx, lz) - z)      # > 0 inside
    def shape(x, z):
        """how far the rock stands out"""
        y = 12.0 * ex((x + 32 + .06 * (z - 50)) / 9.5, (z - 50) / 13) + 13.5 * ex((x - 35) / 11, (z - 59) / 15) + 7.0 * seg(x, z, (-30, 44), (-25, 4), 7.5) + 8.0 * seg(x, z, (33, 50), (26, 4), 8.5)
        y += 3.0 * seg(x, z, (0, 62), (1, 80), 9.5) + np.maximum(5.0 * seg(x, z, (-6, 82), (-18, 89), 7.0), 5.4 * seg(x, z, (8, 83), (24, 93), 7.4)) + 4.0 * ex((x - 5) / 34, (z - 88) / 20)
        y -= 6.0 * (ex((x + 15.5) / 8.6, (z - 71) / 9.4) + ex((x - 16.5) / 8.6, (z - 71) / 9.4))                                                   # hollows of the eyes
        up = np.interp(x, lx, lz); d = z - up; w = np.clip((26 - np.abs(x)) / 6, 0, 1); y += w * (10.0 * np.exp(-((d - 2.9) / 3.4) ** 2) - 3.4 * np.exp(-((d - 8.4) / 1.9) ** 2) + 8.0 * np.exp(-((d - 13.4) / 4.2) ** 2) * (.78 + .22 * np.cos(x * .56 + .4)))      # lip, fold, roll above
        s_ = np.minimum(x + 19.5, 19.0 - x); y += 4.5 * np.exp(-((s_ + 2.4) / 2.6) ** 2) * np.clip((46 - z) / 8, 0, 1); return y
    N3 = lambda x, z: (np.stack([x.ravel(), 0 * x.ravel(), z.ravel()], 1))
    def full(x, z):
        a, _ = crags.stones(N3(x, z), (8.5, 9, 6.5)); b, _ = crags.stones(N3(x, z), (4.4, 4.6, 3.6), 7.0); c, w = crags.stones(N3(x, z), (30, 33, 36), 3.0, .16, .30); a, b, c, w = [q.reshape(x.shape) for q in (a, b, c, w)]
        y = shape(x, z); calm = np.clip(1 - y / 16, .35, 1); y = y + 1.5 * a * calm + .5 * b + 5.0 * c * w * np.clip((np.hypot((x - 2) / 44, (z - 62) / 44) - .85) * 3, 0, 1); f = np.clip((H - z) / 9, 0, 1) ** .5; m = mouth(x, z); k = np.clip((m + .4) / 4.2, 0, 1); k = k * k * (3 - 2 * k); return -(1.0 + y) * f + (1 - f) * 3.0, m, k, a
    def picture():
        p = Paint(2 * W, H, (178, 138, 78), 7, .0, 71); x, z = p.x - W, p.y; y, m, k, a = full(x, z); y = -y; t = tilenoise(p.x, p.y, 128)
        def blur(q, r):
            for ax in (0, 1): n = int(r * 7); c = np.cumsum(np.pad(q, [(n + 1, n) if i == ax else (0, 0) for i in (0, 1)], "edge"), ax); q = (np.take(c, range(2 * n + 1, c.shape[ax]), ax) - np.take(c, range(0, c.shape[ax] - 2 * n - 1), ax)) / (2 * n + 1)
            return q
        hi, lo = np.clip((y - blur(y, 6.0)) / 4.0, -1, 1), np.clip((y - blur(y, 1.6)) / 1.1, -1, 1); p.c *= (.86 + .10 * t(16, 1) + .06 * t(1.0, 2) + .16 * lo + .16 * hi)[..., None]
        def lay(q, col): q = np.clip(q, 0, 1)[..., None]; p.c = p.c * (1 - q) + np.array(col, float) * q
        lay(np.clip(hi, 0, 1) * .75 + np.clip(lo - .25, 0, 1) * np.clip(hi + .45, 0, 1) * .5, (238, 212, 164)); lay(np.clip(.55 * t(12, 5) + .35 * t(3.2, 6) - .04 - hi * .6, 0, .66), (100, 116, 44)); lay(np.clip(-hi - .22, 0, 1) * .95, (60, 58, 30)); lay(np.clip(-lo - .35, 0, 1) * .55, (70, 56, 28)); lay(np.clip(k * 1.5 - .1, 0, 1) * np.clip(.55 + (z - 6) / 40, .55, 1), (26, 21, 14)); return material("rock_face", p.c, .95, normal=lo * 1.2 + t(1.0, 2) * .3)
    s = own(P, "rock_face", picture); X = sorted({round(q, 3) for q in list(np.arange(-W, -27, 3.1)) + list(np.arange(-27, 27.1, 1.35)) + list(np.arange(29, W, 3.0)) + [W]}); Z = list(np.arange(0, 36, 2.6)) + list(np.arange(36, 98, 1.45)) + list(np.linspace(98, H, 11)); x, z = np.meshgrid(np.array(X), np.array(Z)); z = z + (np.interp(x, lx, lz) - 46.6) * np.exp(-((z - 49) / 9.0) ** 2) * np.clip((27 - np.abs(x)) / 4, 0, 1); y, m, k, _ = full(x, z); y = y * (1 - k) + 30.0 * k      # the rows of the net follow the lip
    P.grid([[V3((X[i], y[j, i], z[j, i])) for i in range(len(X))] for j in range(len(Z))], [[((X[i] + W) / (2 * W), z[j, i] / H) for i in range(len(X))] for j in range(len(Z))], s)
    def eye(): p = Paint(16, 16, (196, 184, 156), 12, .0, 536); t = tilenoise(p.x, p.y, 16); p.c *= (1 + .08 * t(4, 1) + .07 * t(1, 2))[..., None]; w = np.clip(t(2.6, 4) * 1.5 + .05, 0, .85)[..., None]; p.c = p.c * (1 - w) + np.array((206, 150, 92), float) * w; v = np.clip(t(1.6, 6) - .55, 0, 1)[..., None]; p.c = p.c * (1 - v) + np.array((118, 142, 146), float) * v; return material("face_eye", p.c, .7, normal=(t(2.6, 4) * .8 + t(1, 2) * .5))
    e = own(P, "face_eye", eye)
    for a, b, tilt in ((-15.5, 71.5, .22), (16.5, 71.5, .18)): y0 = float(full(np.array([[a]]), np.array([[b]]))[0][0, 0]); M = Matrix.Translation((a, y0 + .9, b)) @ Matrix.Rotation(tilt, 4, "Y"); n0 = len(P.v); P.blob((0, 0, 0), 1.0, e, (6.5, 5.6, 7.6), 20, 14, .03); P.v[n0:] = [tuple(M @ V3(q)) for q in P.v[n0:]]
    return P
def cave_arch():
    """entrance of the waterfall shrine: blue green boulders round a dark mouth, in a wall of earth (426)"""
    P = Piece("Cave_Arch", 60); g = np.random.default_rng(12)
    def m(k):
        c = ((58, 112, 118), (42, 88, 74), (74, 134, 144))[k % 3]
        def make(): p = Paint(16, 16, c, 14, .0, 540 + k); t = tilenoise(p.x, p.y, 16); p.c *= (1 + .17 * t(5.3, 1) + .12 * t(1.6, 2) + .07 * t(.5, 3))[..., None]; w = np.clip(t(4, 4) - .3, 0, 1)[..., None]; p.c = p.c * (1 - w) + np.array((112, 156, 64), float) * w; return material("arch_boulder_%d" % k, p.c, .72, normal=(t(1.6, 2) + t(.5, 3) * .6) * .7)
        return own(P, "arch_boulder_%d" % k, make)
    for i, (a, b, r) in enumerate(C.mouth(P, 0, 0, 30, 42, seed=2, depth=24, paint=C.void)): P.blob((a, 1.0, max(b, r * .7)), r * 1.12, m(i % 3), (1.0, .95, 1.0), 14, 10, .10)
    for x, y, r in ((22, -7, 3.2), (-21, -6, 2.6), (26, -3, 2.2)): P.blob((x, y, r * .5), r, m(1), (1.1, 1, .8), 11, 7, .12)
    return P
def paving():
    P = Piece("Paving", 61); g = P.rng; s = plain(P, "paving_stone", (164, 164, 160), .9, 0, .16, 545, size=16); P.box(-16, 16, -24, 24, -3, .1, .4, plain(P, "paving_ground", (62, 78, 44), .98, 0, .15, 546))
    for j in range(8):
        for i in range(6 if j % 2 else 5): x = -13.4 + 5.36 * i + (0 if j % 2 else 2.68) if j % 2 else -13.0 + 6.5 * i; y = -20.8 + 5.95 * j; P.blob((x + g.uniform(-.3, .3), y + g.uniform(-.3, .3), .0), 2.75, s, (1.0 if j % 2 else 1.14, 1.0, .36), 10, 6, .10)
    return P
def fence():
    P = Piece("Fence_Rustic", 62); g = P.rng; s = own(P, "fence_wood", lambda: G.wood("fence_wood", (178, 142, 72), 3, 550, 256, .85, 1.2)); X = [-24, -8, 8, 24]; T = []
    for x in X: h = g.uniform(23, 28); q = [V3((x + g.uniform(-.6, .6) * k, g.uniform(-.6, .6) * k, h * k)) for k in (0, .4, .75, 1)]; q[0].z = -3; P.tube(q, [1.7, 1.55, 1.45, 1.2], s, 9, vlen=32); T.append(h)
    for a, b in zip(X, X[1:]):
        for z in (7.5, 17.5): u, v = z + g.uniform(-2, 2), z + g.uniform(-2, 2); y = g.choice((-1.6, 1.6)); P.tube([V3((a - 3, y, u)), V3(((a + b) / 2, y * 1.2, (u + v) / 2 - .5)), V3((b + 3, y, v))], [1.0, 1.15, .9], s, 8, vlen=32)
        for x, z in ((a, 7.5), (b, 17.5)): P.tube([V3((x + 1.9 * math.cos(tau * i / 12), 1.9 * math.sin(tau * i / 12), z + .35 * math.sin(tau * i / 6))) for i in range(12)], .45, P.m("rope"), 6, closed=True)
    return P
def shelf():
    """ledge that stands out of the cliff, turf on top for two pines (426); top at z 0, back at y = 0"""
    P = Piece("Rock_Shelf", 63); s = crags.rock_mat(P); n, m = 22, 12; g = np.random.default_rng(4); from groundkit import grass; rows = []
    for j in range(m + 1):
        t = j / m; k = (t ** .55) * (1 - .10 * max(0, t - .8) * 5) if t else 0; rows.append([V3(((19 + 1.6 * math.sin(2.7 * a + 5 * t) + 1.2 * math.sin(5 * a)) * k * -math.cos(a), 1.5 - (17 + 1.6 * math.sin(3.1 * a + 4 * t)) * k * math.sin(a), -46 * (1 - t) - .2)) for a in np.linspace(0, math.pi, n + 1)])
    P.grid(rows, [[((p.x + p.y) / 128, p.z / 128) for p in r] for r in rows], s); top = [p + V3((0, 0, .8)) for p in rows[-1]]; P.grid([rows[-1], [V3((p.x * .96, (p.y - 1.5) * .95 + 1.5, .9)) for p in top], [V3((p.x * .5, (p.y - 1.5) * .5 + 1.5, 1.5)) for p in top], [V3((p.x * .02, 1.5, 1.7)) for p in top]], [[(p.x * k / 128, p.y * k / 128) for p in rows[-1]] for k in (1, .96, .5, .02)], grass(P)); return P
L = {"Boardwalk_96": boardwalk, "Boardwalk_Broken": broken, "Dead_Tree_1": lambda: tree(1), "Dead_Tree_2": lambda: tree(2), "Dead_Tree_3": lambda: tree(3), "Dead_Stumps": stumps, "Swamp_Reeds_32": lambda: reeds("Swamp_Reeds_32", 32, 32), "Swamp_Reeds_64": lambda: reeds("Swamp_Reeds_64", 64, 32),
     "Stone_Gate": gate, "Stone_Gate_Open": lambda: gate(True), "Rock_Face": rockface, "Cave_Arch": cave_arch, "Paving": paving, "Fence_Rustic": fence, "Rock_Shelf": shelf}
objs = {}
for n, f in L.items():
    if ONLY and n not in ONLY: continue
    P = f(); o = P.build(50); G.export(o, n); objs[n] = o
for o in objs.values(): z = min(v.co.z for v in o.data.vertices); o.data.transform(Matrix.Translation((0, 0, max(0, -z))))
def sheet(names, name, width, px=(1700, 900), views=((-20, 22),)):
    A = [objs[n] for n in names if n in objs]
    for o in objs.values(): o.hide_render = o not in A
    if A: G.group_sheet(A, name, width, px, views, 24, 10, (.10, .12, .08))
sheet(["Boardwalk_96", "Boardwalk_Broken", "Dead_Tree_1", "Dead_Tree_2", "Dead_Tree_3", "Dead_Stumps", "Swamp_Reeds_32", "Swamp_Reeds_64"], "sumpf", 480); sheet(["Stone_Gate", "Stone_Gate_Open", "Rock_Face", "Cave_Arch", "Paving", "Fence_Rustic", "Rock_Shelf"], "eingang", 540)
