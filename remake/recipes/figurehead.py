"""FIGUREHEAD of the ship (rooms 493 to 497): winged woman of white stone, both hands round a golden spear.   python3 remake/tools/build_asset.py figurehead   (recipes/ship.py builds her into the ship)
New 2026-12-23 (user on the thinned light shape: everything of the ship fits 'bis auf die Galionsfigur').  WHAT she is: user 2026-12-04 (HANDOFF 0a626): upper body upright and a little forward, puffed sleeves, classical face,
short curls with a knot, two equal feathered wings, no legs, the dress flows back along the stem.  Both sides are equal here: the drawing shows one wing at her back and one edge-on above the head; ours both lie along the bow.
Coordinates of ship.py (bow to -y, stem at y -139 on the deck, z 0 = waist deck).  Face and feathers on the pattern of the approved church angel (massan_angel.py).  Shadows: ambient occlusion per corner -> row of the marble picture."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import bpy, bmesh
import gameprop as G
from gameprop import smooth_path
from homeprops import Piece, tau
from joinery import own, plain
from sculptkit import Clay, ramp_map
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
V3 = Vector
def cr(knots, z):
    k = np.array(knots, float); i = int(np.clip(np.searchsorted(k[:, 0], z, "right") - 1, 0, len(k) - 2)); t = (z - k[i, 0]) / (k[i + 1, 0] - k[i, 0]); a, b = k[i], k[i + 1]; ma = (b - k[max(i - 1, 0)]) / max(b[0] - k[max(i - 1, 0), 0], 1e-6); q = k[min(i + 2, len(k) - 1)]; mb = (q - a) / max(q[0] - a[0], 1e-6); h = b[0] - a[0]
    return ((2 * t ** 3 - 3 * t * t + 1) * a + (t ** 3 - 2 * t * t + t) * h * ma + (-2 * t ** 3 + 3 * t * t) * b + (t ** 3 - t * t) * h * mb)[1:]
gs = lambda x, w: math.exp(-(x / w) ** 2)
ridge = lambda x: 1 - 2 * abs(math.sin(x / 2)) ** 0.75
class Stone(Piece):
    def __init__(self): Piece.__init__(self, "stone", 5); self.names = ["x"]; self.mats = [None]
    def mirror(self, i, f):          # copies everything since vertex i / face f to the other side
        n = len(self.v) - i; new = [tuple(q + n for q in F)[::-1] for F in self.f[f:]]; self.v += [(-x, y, z) for x, y, z in self.v[i:]]; self.uv += [(0, 0)] * sum(map(len, new)); self.s += [0] * len(new); self.f += new
    def move(self, i, M): self.v[i:] = [tuple(M @ V3(v)) for v in self.v[i:]]

# ---- dress and body: a loft along a bent middle line, from the hem at the stem up to the neck ---------------------------------------------------------------------
#      s     y       z     rx    ry    fold
LINE = [(0, -128.0, 9.5, 8.2, 4.6, 1.7), (.07, -130.6, 12.0, 7.7, 4.6, 1.55), (.20, -135.6, 17.2, 6.5, 4.5, 1.2), (.36, -141.4, 23.8, 5.5, 4.4, .85), (.50, -145.8, 29.6, 4.95, 4.2, .55), (.62, -147.9, 34.2, 4.3, 3.7, .34),
        (.71, -148.4, 38.6, 3.2, 2.7, .18), (.79, -149.0, 42.6, 3.45, 2.75, .08), (.87, -149.6, 46.4, 3.9, 2.9, .03), (.94, -149.9, 49.4, 3.8, 2.4, 0), (.98, -150.1, 50.9, 2.3, 1.85, 0), (1.0, -150.3, 51.8, 1.55, 1.5, 0)]
def ring(s, n=96):
    y, z, rx, ry, am = cr(LINE, s); a_, b_ = cr(LINE, max(0, s - .01)), cr(LINE, min(1, s + .01)); t = V3((0, b_[0] - a_[0], b_[1] - a_[1])).normalized(); f = V3((0, -t.z, t.y)); c = V3((0, y, z)); row = []       # f = forwards, square to the line
    for j in range(n):
        a = tau * j / n; m = abs(((a / tau + .25) % 1) - .5) * 2       # 0 = front .. 1 = back, equal on both sides
        w = m * math.pi; fold = am * (0.95 * ridge(11 * w + 0.5 * math.sin(3 * w) + 2.6 * s) + 0.25 * math.cos(23 * w + 9 * s)); hem = 1.3 * max(0, 1 - s / .09) * (math.cos(11 * w) - .8 * math.cos(3 * w + .6))
        row.append(c + V3((1, 0, 0)) * (rx + fold) * math.cos(a) + f * (ry + fold) * -math.sin(a) + t * hem)
    return row
def body(T):
    c = Clay(); S = list(np.linspace(0, 1, 74)); R = [ring(s) for s in S]; R = [r + [r[0]] for r in R]; mid = lambda r: [sum(r[:-1], V3((0, 0, 0))) / (len(r) - 1)] * len(r); rows = [mid(R[0])] + R + [mid(R[-1])]; c.P.grid(rows, [[(0, 0)] * len(R[0])] * len(rows))
    for sg in (-1, 1): c.blob((sg * 1.55, -151.5, 46.0), 1.62, (1.05, .86, 1.0)); c.blob((sg * 3.6, -149.9, 48.6), 1.75, (1.0, 1.0, .95)); c.blob((sg * 2.3, -150.7, 48.5), 1.75, (1.1, .95, .9)); c.blob((sg * 1.5, -150.0, 49.9), 1.5, (1.2, .9, .8))
    c.blob((0, -151.6, 46.2), 1.5, (1.3, .8, 1.0)); c.tube([(0, -150.0, 50.0), (0, -150.6, 52.4), (0, -151.0, 54.6)], [1.75, 1.45, 1.5], 16, 4)                              # neck
    for sg, E, W in ((1, V3((7.4, -151.0, 42.6)), WR[0]), (-1, V3((-7.4, -152.8, 44.4)), WR[1])):
        A = V3((sg * 4.1, -149.9, 49.2)); c.tube([A, A.lerp(E, .5) + V3((sg * .15, 0, 0)), E, E.lerp(W, .5) + V3((0, 0, -.12)), W], [1.35, 1.25, 1.05, 1.0, .66], 14, 5)
        d = (E - A).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); L = (E - A).length; rows = []                 # puffed sleeve: round, gathered at the shoulder and in a band above the elbow
        for t, r, k in ((-.06, .3, 0), (-.04, 1.4, .04), (.06, 2.15, .10), (.2, 2.6, .16), (.36, 2.65, .18), (.5, 2.2, .14), (.58, 1.62, .08), (.61, 1.75, 0), (.68, 1.78, 0), (.71, 1.5, 0), (.71, .3, 0)): rows.append([A + d * L * t + (u * math.cos(a) + w * math.sin(a)) * r * (1 + .55 * k * math.cos(9 * a)) for a in [tau * (j % 54) / 54 for j in range(55)]])
        c.P.grid(rows, [[(0, 0)] * 55] * len(rows))
    for s, r in ((.765, .42), (.785, .36)): q = ring(s, 40); m = sum(q, V3((0, 0, 0))) / 40; c.tube([m + (p - m) * 1.03 for p in q + q[:2]], r, 8)            # high girdle
    c.into(T, 0, 0.15, 4, 10500); b = BVHTree.FromPolygons([V3(v) for v in T.v], T.f)
    def front(x, z, lift): q = b.ray_cast(V3((abs(x), -190, z)), V3((0, 1, 0)))[0]; return V3((x, q.y - lift, z))          # her left side for both: on the right the forearm is in the way
    for k, (w, r) in enumerate(((3.5, .27), (3.2, .15))):                                                    # rolled edge of the neckline and a seam below it, seated on the finished body
        X = np.linspace(-w, w, 23); z = lambda x: 47.75 - .75 * k + 2.0 * (abs(x) / 3.5) ** 2.2; pa = [front(x, z(x), .02) for x in X]; pa = [pa[0]] + [(pa[i - 1] + pa[i] * 2 + pa[i + 1]) / 4 for i in range(1, 22)] + [pa[-1]]; T.tube(pa, [r * (.5 + .5 * min(1, i / 3, (22 - i) / 3)) for i in range(23)], 0, 7)

# ---- spear and hands ---------------------------------------------------------------------------------------------------------------------------------------------
SD = V3((-.38, -.30, 1)).normalized(); S0 = V3((1.7, -156.4, 42.2)); RS = .62; WR = (V3((3.4, -155.3, 42.0)), V3((-3.0, -157.2, 48.0)))
def spear(P):
    g = plain(P, "ship_gilt", (236, 176, 62), 0.38, 0.15, 0.06, 66); q = SD.to_track_quat("Z", "X").to_matrix().to_4x4(); M = Matrix.Translation(S0) @ q
    P.lathe((0, 0, 0), [(0.02, -13), (.6, -12.8), (.95, -12.1), (.6, -11.3), (RS, -10.8), (RS, 17.6), (.95, 17.9), (1.15, 18.4), (.95, 18.9), (.7, 19.2), (1.05, 19.7), (.8, 20.3)], g, 14, M=M); i = len(P.v)
    P.lathe((0, 0, 0), [(.7, 20.1), (1.5, 21.6), (1.95, 23.3), (1.5, 25.6), (.75, 27.7), (.02, 29.4)], g, 12); P.v[i:] = [tuple(M @ V3((x, y * .42, z))) for x, y, z in P.v[i:]]                   # flat leaf
def hands(T):
    for sg, at, W in ((1, 0.0, WR[0]), (-1, 7.6, WR[1])):
        c = S0 + SD * at; w = W - c; w = (w - SD * w.dot(SD)).normalized(); o = SD.cross(w) * sg; o = o if o.y < 0 else -o          # w = towards the wrist, o = to the front
        T.tube([W + (W - c) * .25, W, c + w * (RS + .55)], [.70, .74, .82], 0, 12); T.blob(c + w * (RS + .45) + o * .15, 1.22, 0, (.95, .95, 1.10), 14, 10)
        for k in range(4):
            h = 1.02 - .66 * k; r = .345 - .02 * abs(k - 1.2); pa = [c + SD * (h + .06 * math.sin(a)) + (w * math.cos(a) + o * math.sin(a)) * (RS + .24) for a in np.radians(np.linspace(28, 215 - 12 * abs(k - 1.3), 9))]; T.tube(pa, [r * 1.1, r * 1.12, r, r * 1.12, r, r, r * 1.05, r * .95, r * .6], 0, 8); T.blob(pa[-1], r * .6, 0, n=8, m=5)
        T.tube([c + w * (RS + .55) + SD * .7 - o * .2, c - o * (RS + .32) + SD * 1.35 + w * .25, c - o * (RS + .15) + SD * 1.75 - w * .45], [.42, .38, .28], 0, 8)

# ---- head (pattern: church angel; eyes open, blank as on old statues) ----------------------------------------------------------------------------------------------
R3 = (3.0, 3.2, 3.7)
def face(d):
    x, z, fr = d.x, d.z, max(0.0, -d.y); t = max(0, -z); ax = abs(x); p = V3((d.x * R3[0] * (1 - 0.30 * t ** 1.6), d.y * R3[1] * (1 - 0.10 * t), d.z * R3[2])); h = 0.0
    if fr > 0:
        q = min(1, fr * 2.2); nz = gs(x, 0.075) * (0.50 * gs(z + 0.17, 0.09) + 0.33 * gs(z + 0.04, 0.13)) + 0.13 * gs(ax - 0.085, 0.045) * gs(z + 0.20, 0.045)
        h = q * (nz - 0.32 * gs(ax - 0.33, 0.17) * gs(z - 0.03, 0.12) + 0.15 * gs(ax - 0.33, 0.2) * gs(z - 0.24, 0.07) + 0.16 * gs(ax - 0.42, 0.2) * gs(z + 0.26, 0.16) + 0.14 * gs(x, 0.24) * gs(z + 0.46, 0.13) + 0.24 * gs(x, 0.17) * gs(z + 0.78, 0.12) - 0.07 * gs(x, 0.05) * gs(z + 0.33, 0.05))
        h += q * 0.27 * math.sqrt(max(0, 1 - ((ax - 0.33) / 0.175) ** 2 - ((z - 0.015) / 0.10) ** 2)); lip = 0.27 * (1 - (x / 0.23) ** 2) if ax < 0.23 else 0
        h += q * lip * (gs(z + 0.435 - 0.02 * math.cos(x * 30), 0.028) + 1.15 * gs(z + 0.525, 0.036)) - q * 0.13 * gs(z + 0.476 - 0.35 * x * x, 0.016) * (1 if ax < 0.24 else 0)
    return p + d * h
def head(T, M):
    i0 = len(T.v); n, m = 68, 56; an = []; w = [1.0 / (0.35 + 1.0 * math.exp(-((j / n - 0.5) / 0.16) ** 2)) for j in range(n)]; tot = sum(w); c = 0
    for j in range(n): an.append(tau * c / tot); c += w[j]
    T.grid([[face(V3((-math.sin(math.pi * i / m) * math.sin(an[j % n]), math.sin(math.pi * i / m) * math.cos(an[j % n]), -math.cos(math.pi * i / m)))) for j in range(n + 1)] for i in range(m + 1)], [[(0, 0)] * (n + 1)] * (m + 1))
    def on(x, z, lift=0.0): d = V3((x, -math.sqrt(max(0, 1 - x * x - z * z)), z)); return face(d) + d * lift
    for s in (-1, 1):
        T.tube([on(s * (0.33 + 0.185 * t), 0.030 + 0.074 * math.sqrt(max(0, 1 - t * t)) - 0.012 * t, 0.03) for t in np.linspace(-1.0, 1.12, 15)], [0.06 + 0.07 * math.sin(math.pi * (.15 + .75 * i / 14)) for i in range(15)], 0, 6)      # upper lid
        T.tube([on(s * (0.33 + 0.175 * t), 0.005 - 0.078 * math.sqrt(max(0, 1 - t * t)), 0.0) for t in np.linspace(-0.95, 1.0, 13)], [0.035 + 0.03 * math.sin(math.pi * i / 12) for i in range(13)], 0, 5)
        T.tube([on(s * (0.32 + 0.25 * t), 0.255 + 0.05 * (1 - t * t) - 0.015 * t, 0.0) for t in np.linspace(-0.92, 1, 12)], [0.05 + 0.08 * math.sin(math.pi * (0.1 + 0.8 * i / 11)) for i in range(12)], 0, 6)
    # hair: a cap with a parting; short curls (little snails) along the hairline and over the head, a knot behind, a band
    def cap(d):
        x, z = d.x, d.z; ax = abs(x); line = 0.70 - 0.85 * ax ** 1.35 - (1.4 * max(0, ax - 0.74)); front = -d.y > 0.02; edge = (line - z) if front else (-0.42 - z); k = 1 - min(1, max(0, (edge + 0.05) / 0.09)); th = 0.50 + 0.10 * ridge(16 * math.atan2(d.y - .2, z + .2)) * min(1, ax * 5)
        return V3((d.x * R3[0], d.y * R3[1], d.z * R3[2])) + d * (th * k - 0.4 * (1 - k))
    n, m = 56, 28; T.grid([[cap(V3((math.sin(math.pi * i / m) * math.sin(tau * (j % n) / n), math.sin(math.pi * i / m) * math.cos(tau * (j % n) / n), -math.cos(math.pi * i / m)))) for j in range(n + 1)] for i in range(m + 1)], [[(0, 0)] * (n + 1)] * (m + 1), 0, True)
    def curl(p, nrm, r, turn, sg, th=.30):
        nrm = V3(nrm).normalized(); u = nrm.cross(V3((0, 0, 1))).normalized(); w = nrm.cross(u); pa = [V3(p) + (u * math.cos(turn + sg * a) + w * math.sin(turn + sg * a)) * r * (1 - .80 * a / 9.2) + nrm * (.12 + .34 * a / 9.2) for a in np.linspace(0, 9.2, 13)]
        T.tube(pa, [th * (.55 + .45 * min(1, k / 3)) * (1 - .35 * k / 12) for k in range(13)], 0, 5); T.blob(pa[-1], th * .75, 0, n=6, m=4)
    el = lambda x, y, z: V3((x, y, z)).normalized()
    def seat(d): d = el(*d); return cap(d), V3((d.x / R3[0], d.y / R3[1], d.z / R3[2]))
    rows = [((.17, -.80, .74), .70), ((.45, -.72, .62), .74), ((.70, -.60, .38), .74), ((.86, -.42, .10), .70), ((.93, -.20, -.20), .62), ((.90, .10, -.42), .60), ((.24, -.50, .92), .76), ((.60, -.36, .74), .80), ((.86, -.12, .44), .78), ((.97, .14, .08), .76), ((.92, .36, -.22), .70),
            ((.30, -.06, 1.0), .80), ((.68, .14, .70), .82), ((.90, .42, .28), .80), ((.70, .74, -.14), .74), ((.62, .66, -.48), .66), ((.28, .84, -.52), .66), ((.36, .42, .88), .80), ((.66, .66, .44), .80)]
    for k, (d, r) in enumerate(rows):
        for s in (-1, 1): p, q = seat((d[0] * s, d[1], d[2])); curl(p, q, r, (1.1 * k) * s, s, .33)
    K = V3((0, 4.0, 1.5)); T.blob(K, 1.55, 0, (1.05, .95, 1.0), 16, 12)                                                                                          # the knot
    for d, r in (((0, 1, .1), .8), ((.75, .6, .35), .62), ((-.75, .6, .35), .62), ((.6, .6, -.6), .6), ((-.6, .6, -.6), .6), ((0, .5, .95), .62)): d = el(*d); curl(K + d * 1.45, d, r, d.x * 2, 1 if d.x >= 0 else -1, .32)
    T.tube([V3((1.35 * math.cos(a), 2.95 + .1 * math.sin(a), 1.25 + 1.35 * math.sin(a))) for a in np.linspace(0, tau, 21)[:-1]], .26, 0, 6, closed=True)
    T.move(i0, M)

# ---- wings: they start at the shoulder blades and lie along the outside of the bow ----------------------------------------------------------------------------------
def feather(T, o, d, L, w, th, bend, y):
    side = V3((d.z, 0, -d.x)); rows = []; m = 4
    for i in range(m + 1):
        t = 1 - (1 - i / m) ** 1.7; c = o + d * L * t + side * bend * t * t * L + V3((0, y + 0.25 * t * t, 0)); h = w * (0.42 + 0.58 * min(1, t * 2.4)) * math.sqrt(max(0.0, 1 - max(0, (t - 0.62) / 0.385) ** 2.2)); q = th * (1 - 0.55 * t)
        rows.append([c + side * h * a + V3((0, q * b, 0)) for a, b in ((1, 0), (0.4, 0.8), (-0.4, 0.8), (-1, 0), (-0.4, -0.8), (0.4, -0.8), (1, 0))])
    T.grid(rows, [[(0, 0)] * 7] * (m + 1), 0); T.face(rows[0][:6], [(0, 0)] * 6, 0)
def wings(T):
    i0, f0 = len(T.v), len(T.f); arm = smooth_path([V3((-2.4, 1.6, 47.6)), V3((.4, .3, 53.4)), V3((4.6, 0, 60.0)), V3((10.0, -.2, 64.2)), V3((16.0, 0, 65.6)), V3((21.4, .5, 63.8))], 9); m = len(arm); at = lambda u: arm[min(m - 1, int(u * (m - 1)))]     # x = along the bow, -y = outwards
    for num, k, w, ys, th, u0 in ((14, 1.0, 1.42, (0.0,), 0.30, 0.10), (13, 0.62, 1.30, (-0.62, .62), 0.28, 0.08), (12, 0.34, 1.12, (-1.05, 1.05), 0.26, 0.05)):
        for i in range(num):
            u = u0 + (1 - u0) * i / (num - 1); f = math.radians(8 + 72 * u ** 1.4); d = V3((math.sin(f), 0, -math.cos(f))); L = k * (9.0 + 8.0 * math.sin(math.pi * (0.10 + 0.60 * u)))
            for y in ys: feather(T, at(u) - d * 0.4, d, L, w, th, -0.10 * u, y)
    T.tube(arm, [1.5 - 0.75 * (i / (m - 1)) for i in range(m)], 0, 12); T.blob(arm[-1], .74, 0, n=10, m=6)
    for i in range(16): u = 0.10 + 0.88 * i / 15; f = math.radians(6 + 64 * u); d = V3((math.sin(f), 0, -math.cos(f))); [feather(T, at(u) + V3((0, 0, 0.35)), d, 2.9, 0.95, 0.24, 0, y * (1.25 - 0.6 * u)) for y in (-1, 1)]
    e = V3((60.5, 46, 0)).normalized(); n = V3((-e.y, e.x, 0)); o = V3((0, -139, 0)) - n * 6.9; T.move(i0, Matrix(((e.x, n.x, 0, o.x), (e.y, n.y, 0, o.y), (0, 0, 1, 0), (0, 0, 0, 1)))); T.mirror(i0, f0)

# ---- together -----------------------------------------------------------------------------------------------------------------------------------------------------
def figurehead(P):
    """adds her to the piece P (slots marble + ship_gilt)"""
    T = Stone(); body(T); hands(T); head(T, Matrix.Translation((0, -151.7, 56.9)) @ Matrix.Rotation(math.radians(-5), 4, "X")); wings(T)
    me = bpy.data.meshes.new("t"); me.from_pydata(T.v, [], T.f); b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=2e-3); bmesh.ops.triangulate(b, faces=b.faces); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.normal_update(); b.verts.ensure_lookup_table()
    tree = BVHTree.FromBMesh(b); r = np.random.default_rng(8); D = [V3(q).normalized() for q in r.normal(size=(40, 3))]; L = []
    for v in b.verts:                      # how much sky a point sees within 7 units, a little more light from above
        o = v.co + v.normal * .06; hit = tot = 0
        for d in D:
            c = d.dot(v.normal); d, c = (d, c) if c > 0 else (-d, -c); q = tree.ray_cast(o, d, 7.0); tot += c; hit += c * (0 if q[0] is None else 1 - (q[3] / 7.0) ** .7)
        L.append(1 - hit / tot)
    s = own(P, "marble", lambda: ramp_map("marble", ((70, 72, 76), (142, 144, 146), (206, 206, 202), (246, 246, 242)), 0.6, 141, 0.05)); col = lambda v: min(.98, max(.02, 0.12 + 0.82 * L[v.index] ** 1.15 + 0.08 * v.normal.z))
    for f in b.faces: pts = [v.co.copy() for v in f.verts]; P.face(pts, [((p.y + .7 * p.x + .4 * p.z) / 24, col(v)) for p, v in zip(pts, f.verts)], s)
    print("PROP figurehead %d triangles, light %.2f .. %.2f" % (len(b.faces), min(L), max(L))); b.free(); spear(P)

if __name__ == "__main__":
    G.start(); G.SMALL = True; P = Piece("Figurehead", 3); figurehead(P); o = P.build(50); G.export(o, "Figurehead")
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.view_settings.view_transform = "AgX"; w = sc.world = bpy.data.worlds.new("W"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.32, 0.38, 0.46, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
    sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = 3.0; sd.color = (1, .92, .8); so = bpy.data.objects.new("Sun", sd); sc.collection.objects.link(so); so.rotation_euler = V3((0.6, .8, -1.2)).to_track_quat("-Z", "Y").to_euler()
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); cam.data.type = "ORTHO"; cam.data.clip_end = 5000; sc.collection.objects.link(cam); sc.camera = cam; sc.render.resolution_x = sc.render.resolution_y = 760
    for nm, az, el, sz, t in (("a", 0, 8, 84, (0, -140, 34)), ("b", 45, 30, 84, (0, -140, 34)), ("c", 90, 5, 84, (0, -135, 34)), ("d", 0, 4, 20, (0, -152, 55)), ("e", 50, 12, 22, (0, -152, 54)), ("f", 160, 20, 60, (0, -140, 50))):
        a = math.radians(az - 90); e = math.radians(el); t = V3(t); cam.data.ortho_scale = sz; cam.location = t + V3((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * 400; cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = os.path.join(G.OUT, "f_%s.png" % nm); bpy.ops.render.render(write_still=True)
