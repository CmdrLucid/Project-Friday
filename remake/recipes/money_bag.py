"""MONEY BAG (entity type 10, sprite graphic $5A, frame 0): what beaten enemies drop.  python3 remake/tools/build_asset.py money_bag
Read on the sprite (24 x 25 px with outline): belly 24 wide -> r 8.5, widest 6 above the floor; tie at z 13.6; open ruffled mouth 18 px wide -> r 6.3 at z 17, FULL OF GOLD COINS;
teal cord round the neck, its ends hanging on the right side of the picture with a gold tip.  Grey canvas."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G
from mathutils import Vector, Matrix
G.start(); rng = np.random.default_rng(10); tau = math.tau
FOLDS = 11
def fold(u, z):   # gathers: deep at the tie, running out into the belly, opening again as ruffles at the mouth
    k = math.exp(-((z - 13.4) / 3.0) ** 2) if z < 13.4 else 0.85
    a = tau * u; return k * (0.62 * math.cos(FOLDS * a + 0.9 * math.sin(2 * a)) + 0.25 * math.cos(7 * a + 1.3))

def canvas(n=512):
    v, u = np.mgrid[0:n, 0:n] / n; a = tau * u
    weave = np.sin(u * tau * 128) * np.sin(v * tau * 96); blot = sum(np.sin(k * a + p) * np.sin(q * v * tau + r) for k, p, q, r in ((2, .4, 1.2, 0), (3, 2.1, 2.1, 1), (5, 4.0, 3.3, 2))) / 3
    z = v * 17.6; k = np.where(z < 13.4, np.exp(-((z - 13.4) / 3.0) ** 2), 0.8); f = np.cos(FOLDS * a + 0.9 * np.sin(2 * a))
    tone = 0.93 + 0.012 * weave + 0.10 * blot + 0.24 * k * f + rng.normal(0, 0.018, u.shape)
    tone *= 1 - 0.38 * np.exp(-((z - 13.4) / 0.9) ** 2)                      # dark under the cord
    tone *= 1 - 0.30 * np.clip(1 - z / 4.5, 0, 1) ** 1.5                     # dusty, darker foot
    col = tone[..., None] * np.array([166., 160., 150.]); col = col * (1 - (0.22 * np.clip(1 - z / 5, 0, 1))[..., None]) + np.array([120., 84., 50.]) * (0.22 * np.clip(1 - z / 5, 0, 1))[..., None]
    hem = np.exp(-((z - 16.7) / 0.16) ** 2) * (np.sin(a * 44) > -0.1); col *= (1 - 0.35 * hem)[..., None]   # stitched hem
    return col
def gold(n=256):
    y, x = np.mgrid[0:n, 0:n] / n * 2 - 1; r = np.hypot(x, y); t = 0.92 + 0.05 * np.sin(9 * x + 4 * y) + rng.normal(0, 0.02, r.shape)
    t += 0.18 * np.exp(-((r - 0.88) / 0.06) ** 2) - 0.30 * np.exp(-((r - 0.74) / 0.05) ** 2)
    q = np.abs(np.abs(x) + np.abs(y) - 0.36); t += 0.16 * np.exp(-(q / 0.05) ** 2) - 0.16 * np.exp(-((q - 0.1) / 0.05) ** 2)   # a plain stamped lozenge
    return t[..., None] * np.array([255., 168., 36.])
def cord(n=128):
    v, u = np.mgrid[0:n, 0:n] / n; s = np.sin(tau * (u * 2 + v * 4)); return (0.86 + 0.2 * s + rng.normal(0, 0.02, u.shape))[..., None] * np.array([14., 150., 122.])
mats = [G.material("BagCanvas", canvas(), 0.88), G.material("BagGold", gold(), 0.36, 0.15), G.material("BagCord", cord(), 0.7), G.material("BagInside", np.full((8, 8, 3), 1.0) * [58., 50., 44.], 0.95)]
P = G.Prop("MoneyBag", mats)

PROF = [(0.0, 0.0), (0.0, 3.0), (0.12, 5.0), (0.75, 6.75), (2.0, 7.85), (3.8, 8.42), (6.0, 8.5), (8.0, 8.05), (9.8, 7.15), (11.2, 6.1), (12.4, 5.15), (13.4, 4.55), (14.3, 4.75), (15.2, 5.45), (16.2, 6.1), (17.0, 6.35)]
SEG = 66
def pt(u, z, r, k=1.0):
    a = tau * u; r = max(0.0, r + k * fold(u, z) * min(1.0, r / 4)); zz = z
    if z > 13.4: zz += (z - 13.4) / 3.6 * (0.42 * math.sin(3 * a + 0.6) + 0.22 * math.sin(5 * a))     # wavy rim
    r *= 1 + 0.022 * math.sin(2 * a + 1.0) * min(1, z / 3) + 0.016 * math.sin(3 * a)                     # not turned on a lathe: filled cloth
    return (r * math.cos(a), r * math.sin(a), zz)
P.grid([[pt((j % SEG) / SEG, z, r) for j in range(SEG + 1)] for z, r in PROF], [[(j / SEG, min(0.999, z / 17.6)) for j in range(SEG + 1)] for z, r in PROF])
lip = [(17.0, 6.35), (17.22, 6.15), (17.2, 5.8), (16.9, 5.6)]; V = [0.966, 0.98, 0.99, 0.999]        # rolled hem, then the dark inside
P.grid([[pt((j % SEG) / SEG, z, r) for j in range(SEG + 1)] for z, r in lip], [[(j / SEG, v) for j in range(SEG + 1)] for v in V])
ins = [(16.9, 5.6), (15.6, 5.0), (14.6, 4.3)]
P.grid([[pt((j % SEG) / SEG, z, r) for j in range(SEG + 1)] for z, r in ins], [[(j / SEG, z / 18) for j in range(SEG + 1)] for z, r in ins], 3)
P.face([pt(j / SEG, 14.6, 4.3) for j in range(SEG)], [(.5, .5)] * SEG, 3)

INSET = [0.0]
def inside(p, n, r, th):   # moves a coin towards the axis until no edge point comes nearer than 0.3 to the cloth (else gold shows through below the rim)
    p = Vector(p); n = Vector(n).normalized(); e = n.orthogonal().normalized(); f = n.cross(e)
    for step in range(60):
        bad = False
        for j in range(24):
            q = p + (e * math.cos(tau * j / 24) + f * math.sin(tau * j / 24)) * r
            for s in (-th / 2, th / 2):
                w = q + n * s
                if w.z < 17.0:
                    u = (math.atan2(w.y, w.x) / tau) % 1; c = pt(u, max(w.z, 13.4), float(np.interp(w.z, [a[0] for a in PROF[2:]], [a[1] for a in PROF[2:]])))
                    bad |= math.hypot(w.x, w.y) > math.hypot(c[0], c[1]) - 0.55
        if not bad: return p
        p.x *= 0.95; p.y *= 0.95; p.z += 0.03; INSET[0] = max(INSET[0], step + 1)
    raise SystemExit("coin does not fit")
def coin(p, n, spin, r=1.85, th=0.46, seg=16):
    p = inside(p, n, r, th)
    n = Vector(n).normalized(); M = Matrix.Translation(Vector(p)) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(spin, 4, "Z")
    def ring(k, z): return [M @ Vector((r * k * math.cos(tau * j / seg), r * k * math.sin(tau * j / seg), z)) for j in range(seg + 1)]
    def uv(k): return [(0.5 + 0.49 * k * math.cos(tau * j / seg), 0.5 + 0.49 * k * math.sin(tau * j / seg)) for j in range(seg + 1)]
    H = th / 2; prof = [(0.92, -H), (1.0, -H * 0.55), (1.0, H * 0.55), (0.92, H), (0.80, H), (0.74, H * 0.6)]
    P.grid([ring(k, z) for k, z in prof], [uv(min(k, 0.98)) for k, z in prof], 1)
    P.face(ring(*prof[-1])[:seg], uv(0.74)[:seg], 1); P.face(ring(*prof[0])[:seg][::-1], uv(0.92)[:seg][::-1], 1)
# the heap: rings of coins lying over each other like roof tiles, falling to the rim, a few standing up
k = 0
for R, cnt, z, lean in ((3.95, 9, 16.55, 0.42), (2.35, 6, 17.35, 0.32), (0.75, 3, 17.95, 0.22)):
    for i in range(cnt):
        a = tau * (i + rng.uniform(-0.16, 0.16)) / cnt + k; e = a + rng.uniform(-0.9, 0.9); l = lean + rng.uniform(-0.1, 0.22)
        coin((R * math.cos(a), R * math.sin(a), z + rng.uniform(-0.12, 0.18)), (math.cos(e) * l, math.sin(e) * l, 1), rng.uniform(0, 6))
    k += 0.45
for a, R, z, l in ((-0.9, 3.0, 17.7, 1.5), (1.9, 2.7, 17.8, 1.3), (3.6, 3.2, 17.5, 1.7)):
    coin((R * math.cos(a), R * math.sin(a), z), (math.cos(a) * l, math.sin(a) * l, 0.8), a)

# cord: two turns, laid ON the gathered cloth; knot + two ends on the right of the game picture (direction +45 degrees), one bow loop
for z0, off in ((13.15, 0.30), (13.85, 0.34)):
    path = []
    for j in range(SEG):
        u = j / SEG; r = 4.62 + 0.40 * fold(u, z0) + off; a = tau * u; path.append((r * math.cos(a), r * math.sin(a), z0 + 0.10 * math.sin(2 * a + z0)))
    P.tube(path, 0.46, 2, 8, closed=True, vlen=2.6)
A = math.radians(28); D = Vector((math.cos(A), math.sin(A), 0)); S = Vector((-D.y, D.x, 0)); K = D * 5.55 + Vector((0, 0, 13.5))
def smooth(pts, n=5):
    p = [Vector(q) for q in pts]; p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; o = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): o.append(0.5 * ((2 * p[i]) + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    return o + [p[-2]]
def ball(c, r, slot, sq=(1, 1, 1), n=12, m=8):
    rows = [[Vector(c) + Vector((r * sq[0] * math.sin(math.pi * i / m) * math.cos(tau * j / n), r * sq[1] * math.sin(math.pi * i / m) * math.sin(tau * j / n), -r * sq[2] * math.cos(math.pi * i / m))) for j in range(n + 1)] for i in range(m + 1)]
    P.grid(rows, [[(j / n, i / m) for j in range(n + 1)] for i in range(m + 1)], slot)
ball(K, 0.95, 2, (1, 1, 0.9))
def end(side, length, out):   # hangs down over the belly, just outside the cloth
    pts = [K]; 
    for t in (0.18, 0.4, 0.65, 1.0):
        z = 13.4 - length * t; r = np.interp(z, [q[0] for q in PROF[2:]], [q[1] for q in PROF[2:]]) + 0.62; ang = A + side * out * t ** 0.7
        pts.append(Vector((r * math.cos(ang), r * math.sin(ang), z)))
    p = smooth(pts); P.tube(p, 0.42, 2, 8, vlen=2.6); e = p[-1]; d = (p[-1] - p[-3]).normalized()
    P.tube([e - d * 0.35, e - d * 0.1, e + d * 0.5, e + d * 1.25, e + d * 1.5], [0.5, 0.72, 0.82, 0.66, 0.3], 1, 10)      # gold tip
end(1, 5.6, 0.42); end(-1, 3.9, 0.36)
P.v = [(x, y, z * 0.935) for x, y, z in P.v]   # height of the sprite (25 px with its outline)
print("PROP coins moved inwards, most steps", INSET[0])
o = P.build(55); G.export(o, "MoneyBag"); G.previews(o, 34, 9)
