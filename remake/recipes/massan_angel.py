"""ANGEL STATUE of the Massan church (597 / 607 / 736; the drawing: long hair, folded arms holding something round, wrapped robe, spread wings, 46 px high).  python3 remake/tools/build_asset.py massan_angel
New model 2026-12-22 (user on the v18 sculpt: good enough as a light shape, not as a model).  From parts, in the proportions of our figures (4 heads): wrapped robe with real folds, wide sleeves, scroll in both hands
(user 2026-11-11), calm face with closed eyes, long wavy locks, wings of single feathers in three layers.  Gold; shadows baked into the colour (ambient occlusion).  Faces -y."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import bpy
import gameprop as G
from homeprops import Piece, tau
from gameprop import Paint, material, smooth_path
from mathutils import Vector, Matrix
G.start(); P = Piece("Angel_Statue", 41); g = P.rng; S = P.custom(material("Angel_gold", np.full((8, 8, 3), 200.0), 0.36, 0.1))
def cr(knots, z):   # smooth interpolation of rows (z, a, b, ...)
    k = np.array(knots, float); i = int(np.clip(np.searchsorted(k[:, 0], z, "right") - 1, 0, len(k) - 2)); t = (z - k[i, 0]) / (k[i + 1, 0] - k[i, 0]); a, b = k[i], k[i + 1]; ma = (b - k[max(i - 1, 0)]) / max(b[0] - k[max(i - 1, 0), 0], 1e-6); q = k[min(i + 2, len(k) - 1)]; mb = (q - a) / max(q[0] - a[0], 1e-6); h = b[0] - a[0]
    return ((2 * t ** 3 - 3 * t * t + 1) * a + (t ** 3 - 2 * t * t + t) * h * ma + (-2 * t ** 3 + 3 * t * t) * b + (t ** 3 - t * t) * h * mb)[1:]

# ---------- robe + torso ----------
K = [(0, 6.1, 5.8, 1.15), (0.6, 6.05, 5.75, 1.15), (3, 5.2, 4.9, 1.05), (8, 4.45, 4.15, .9), (13, 4.35, 3.95, .8), (17, 4.35, 3.85, .7), (20.5, 3.85, 3.35, .5), (22.8, 3.5, 3.0, .32), (25, 3.5, 2.9, .14), (28, 4.2, 3.2, .2), (30.2, 4.6, 2.9, .14), (31.6, 4.2, 2.5, .05), (32.6, 2.7, 1.95, 0), (33.6, 1.55, 1.5, 0), (35, 1.4, 1.45, 0), (37, 1.45, 1.5, 0)]
def ridge(x): return 1 - 2 * abs(math.sin(x / 2)) ** 0.75      # broad folds with narrow valleys
def twist(z): z = min(z, 24.0); return 0.045 * z + 0.0046 * z * z      # steep folds at the hem, flatter round the hips
def body(a, z, grow=0.0):
    # the DRESS ITSELF twists (user 2026-12-22: no belt, no cloth wrapped round): broad rolls of cloth climb to the right as the drawn light stripes, from the hem to under the arms
    rx, ry, am = cr(K, z); b = a - twist(z); up = max(0.0, min(1.0, (28.0 - z) / 7.0)); up = up * up * (3 - 2 * up); q = b + 0.16 * math.sin(2 * b + 0.7) + 0.10 * math.sin(3 * b + 2.0)
    c = math.cos(5 * q / 2); roll = 1.9 * (math.sqrt(c * c + 0.02) ** 0.9) - 1.15; roll *= 0.86 + 0.24 * math.sin(2 * b + 1.9)      # five soft rolls, not two alike
    f = am * (up * (roll + 0.16 * math.cos(10 * q + 0.8)) + (1 - up) * 0.6 * ridge(9 * a + 1.0)); sway = 0.35 * math.sin(z / 30 * math.pi)
    return Vector(((rx + f + grow) * math.cos(a) + sway * 0.5, (ry + f + grow) * math.sin(a), z))
zs = [0, .25, .6] + list(np.arange(1.2, 33.6, 0.62)) + [34, 35, 36, 37]; n = 140
P.grid([[body(tau * (j % n) / n + twist(z), z) for j in range(n + 1)] for z in zs], [[(j / n, z / 40) for j in range(n + 1)] for z in zs], S); P.face([body(tau * j / n, 0) for j in range(n)][::-1], [(0, 0)] * n, S)
def ribbon(path, w, th, seg=10, nrm=None):    # flat band / lock: path points, half width and thickness (lists), nrm(i, p) = the direction it faces
    m = len(path); rows = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, m - 1)] - path[max(i - 1, 0)]).normalized(); o = nrm(i, p); o = (o - t * o.dot(t)).normalized(); s = t.cross(o); rows.append([p + s * w[i] * math.cos(tau * k / seg) + o * th[i] * math.sin(tau * k / seg) for k in range(seg + 1)])
    P.grid(rows, [[(k / seg, i / m) for k in range(seg + 1)] for i in range(m)], S, (path[1] - path[0]).dot((rows[0][0] - path[0]).cross(rows[0][seg // 4] - path[0])) < 0)
    for r, fl in ((rows[0], True), (rows[-1], False)): P.face(r[:seg][::-1] if fl else r[:seg], [(0, 0)] * seg, S)
out = lambda i, p: Vector((p.x, p.y, 0.001))
for s in (-1, 1):                                                                                                                 # neckline: two crossing folds
    for d in (0.0, 0.85, 1.7): pa = [body(math.radians(-90 - s * (62 - 66 * t)), 31.4 - d * 0.35 - (7.0 - d) * t, 0.12) for t in np.linspace(0, 1, 14)]; P.tube(pa, [0.18 + 0.16 * math.sin(math.pi * i / 13) for i in range(14)], S, 7)

# ---------- arms: wide sleeves, hands round the scroll ----------
SC = Vector((0, -6.6, 26.6)); RS = 1.12
for s in (-1, 1):
    A, E, W = Vector((s * 4.1, 0.1, 30.9)), Vector((s * 5.9, -0.9, 25.4)), Vector((s * 3.7, -4.6, 25.8)); X = Vector((1, 0, 0))
    pa = smooth_path([A + Vector((-s * 1.2, 0, 0.3)), A + Vector((s * 0.35, 0, -0.5)), (A + E) / 2 + Vector((s * 0.35, 0.2, 0)), E, (E + W) / 2 + Vector((s * 0.25, -0.2, -0.1)), W], 7); m = len(pa); rows = []; k = 32
    for i, p in enumerate(pa):
        t = (pa[min(i + 1, m - 1)] - pa[max(i - 1, 0)]).normalized(); u = i / (m - 1); up = Vector((0, 0, 1)); up = up - t * up.dot(t); up = up.normalized() if up.length > 0.2 else Vector((0, 1, 0)); side = t.cross(up).normalized()
        hang = max(0, (u - 0.55) / 0.45) ** 1.3; r = 1.55 + 0.35 * math.sin(math.pi * min(1, u * 1.2)); row = []
        for j in range(k + 1):
            a = tau * (j % k) / k; c, d = math.cos(a), math.sin(a); f = 1 + 0.07 * math.cos(6 * a + 9 * u) * (0.4 + hang); drop = hang * 4.4 * max(0, -d) ** 1.2; row.append(p + side * c * r * f * (1 - 0.25 * hang * max(0, -d)) + up * d * r * f - Vector((0, 0, drop)))
        rows.append(row)
    last = rows[-1]; c0 = sum(last[:k], Vector()) / k; t = (pa[-1] - pa[-2]).normalized(); rows += [[c0 + (q - c0) * 0.98 + t * 0.22 for q in last], [c0 + (q - c0) * 0.88 + t * 0.12 for q in last], [c0 + (q - c0) * 0.6 - t * 1.8 for q in last]]
    fl = (rows[1][0] - rows[0][0]).dot((rows[0][1] - rows[0][0]).cross(rows[0][0] - pa[0])) > 0; P.grid(rows, [[(j / k, i / 40) for j in range(k + 1)] for i in range(len(rows))], S, fl); P.face(rows[-1][:k][::-1] if fl else rows[-1][:k], [(0, 0)] * k, S)
    hx = s * 2.75; P.tube([W + Vector((s * 0.6, 0.9, -0.1)), W + Vector((-s * 0.3, -0.2, 0.1)), Vector((hx + s * 0.1, -5.3, 26.3))], [0.8, 0.8, 0.85], S, 12); P.blob((hx, SC.y + RS + 0.12, SC.z + 0.35), 1.22, S, (0.98, 0.72, 0.95), 16, 10)
    for i in range(4):
        x = hx + s * (0.84 - 0.55 * i); r = 0.33 - 0.02 * abs(i - 1.3); pa = [Vector((x - s * 0.25 * max(0, (a - 1.2)) * 0.5, SC.y + (RS + 0.22) * math.cos(a), SC.z + (RS + 0.22) * math.sin(a))) for a in np.radians(np.linspace(35, 172 - 11 * abs(i - 1.4), 11))]; P.tube(pa, [r] * 9 + [r * 0.92, r * 0.55], S, 8)
    P.tube([Vector((hx - s * 0.5, SC.y + RS + 0.35, SC.z - 0.3)), Vector((hx - s * 1.0, SC.y + 0.7, SC.z - RS - 0.2)), Vector((hx - s * 1.15, SC.y - 0.35, SC.z - RS - 0.25))], [0.42, 0.38, 0.25], S, 8)
Rx = Matrix.Rotation(math.pi / 2, 3, "Y")
P.tube([SC + Vector((x, 0, 0)) for x in (-6.2, -6.1, -2, 2, 6.1, 6.2)], [RS * 0.93, RS, RS, RS, RS, RS * 0.93], S, 24)
for s in (-1, 1): P.tube([SC + Vector((s * 6.22, 0.85 * (1 - t) * math.cos(tau * 2.2 * t), 0.85 * (1 - t) * math.sin(tau * 2.2 * t))) for t in np.linspace(0, 0.93, 40)], 0.09, S, 5); P.tube([SC + Vector((s * 5.2, (RS + 0.05) * math.cos(a), (RS + 0.05) * math.sin(a))) for a in np.linspace(0, tau, 25)[:-1]], 0.15, S, 6, closed=True)

# ---------- head ----------
C = Vector((0, -0.45, 38.7)); R3 = (3.05, 3.25, 3.75); gs = lambda x, w: math.exp(-(x / w) ** 2)
def face(d):
    x, z, fr = d.x, d.z, max(0.0, -d.y); t = max(0, -z); ax = abs(x); p = Vector((d.x * R3[0] * (1 - 0.30 * t ** 1.6), d.y * R3[1] * (1 - 0.10 * t), d.z * R3[2])); h = 0.0
    if fr > 0:
        q = min(1, fr * 2.2); nz = gs(x, 0.075) * (0.62 * gs(z + 0.17, 0.09) + 0.30 * gs(z + 0.04, 0.13)) + 0.13 * gs(ax - 0.085, 0.045) * gs(z + 0.20, 0.045)
        h = q * (nz - 0.30 * gs(ax - 0.33, 0.17) * gs(z - 0.03, 0.12) + 0.13 * gs(ax - 0.33, 0.2) * gs(z - 0.24, 0.07) + 0.16 * gs(ax - 0.42, 0.2) * gs(z + 0.26, 0.16) + 0.14 * gs(x, 0.24) * gs(z + 0.46, 0.13) + 0.24 * gs(x, 0.17) * gs(z + 0.78, 0.12) - 0.07 * gs(x, 0.05) * gs(z + 0.33, 0.05))
        h += q * 0.27 * math.sqrt(max(0, 1 - ((ax - 0.33) / 0.185) ** 2 - ((z - 0.01) / 0.10) ** 2))                      # closed lid = the ball behind it
        lip = 0.17 * (1 - (x / 0.20) ** 2) if ax < 0.20 else 0; h += q * lip * (gs(z + 0.435 - 0.02 * math.cos(x * 30), 0.028) + 1.15 * gs(z + 0.525, 0.036)) - q * 0.07 * gs(z + 0.476 + 0.25 * x * x, 0.016) * (1 if ax < 0.23 else 0)
    return p + d * h
def sph(fn, n, m):
    rows = []
    for i in range(m + 1):
        th = math.pi * i / m; rows.append([C + fn(Vector((math.sin(th) * math.sin(tau * (j % n) / n), math.sin(th) * math.cos(tau * (j % n) / n), -math.cos(th)))) for j in range(n + 1)])
    P.grid(rows, [[(j / n, i / m) for j in range(n + 1)] for i in range(m + 1)], S, True)
def warp(a): return a
# finer columns in the face: angles packed towards the front (-y)
def sph_face(n=96, m=76):
    an = []; w = [1.0 / (0.35 + 1.0 * math.exp(-((j / n - 0.5) / 0.16) ** 2)) for j in range(n)]; tot = sum(w); c = 0
    for j in range(n): an.append(tau * c / tot); c += w[j]
    rows = [[C + face(Vector((-math.sin(math.pi * i / m) * math.sin(an[j % n]), math.sin(math.pi * i / m) * math.cos(an[j % n]), -math.cos(math.pi * i / m)))) for j in range(n + 1)] for i in range(m + 1)]
    P.grid(rows, [[(j / n, i / m) for j in range(n + 1)] for i in range(m + 1)], S)
sph_face()
def on(x, z, lift=0.0):    # point on the face at the direction (x, z)
    d = Vector((x, -math.sqrt(max(0, 1 - x * x - z * z)), z)); return C + face(d) + d * lift
for s in (-1, 1):
    P.tube([on(s * (0.33 + 0.19 * t), 0.01 - 0.075 * math.sqrt(max(0, 1 - t * t)) - 0.012 * t, 0.02) for t in np.linspace(-0.97, 1.08, 15)], [0.05 + 0.055 * i / 14 for i in range(15)], S, 6)      # lashes
    P.tube([on(s * (0.33 + 0.24 * t), 0.235 + 0.045 * (1 - t * t) - 0.02 * t, 0.0) for t in np.linspace(-0.9, 1, 12)], [0.05 + 0.07 * math.sin(math.pi * (0.1 + 0.8 * i / 11)) for i in range(12)], S, 6)   # brows
def hair(d):
    x, z = d.x, d.z; ax = abs(x); line = 0.74 - 0.95 * ax ** 1.35 - (1.5 * max(0, ax - 0.72)); inface = -d.y > 0.02 and z < line
    bk = min(1, max(0, (d.y - 0.30) / 0.45)); bk = bk * bk * (3 - 2 * bk); pole = min(1, math.hypot(x, d.y) * 3.0)
    th = 0.62 + 0.12 * ((1 - bk) * ridge(17 * d.y + 3.0 * z) * min(1, ax * 6) + bk * ridge(20 * math.atan2(x, d.y)) * pole) - 0.14 * gs(x, 0.04) * (1 - bk) + 0.25 * max(0, d.y)
    edge = (line - z) if -d.y > 0.02 else -1; k = 1 - min(1, max(0, (edge + 0.05) / 0.09)); th = th * k - 0.35 * (1 - k)
    if z < -0.45: th -= 0.8 * (-0.45 - z)
    return Vector((d.x * R3[0], d.y * R3[1], d.z * R3[2])) * 1.0 + d * th
sph(hair, 120, 60)
def lock(pts, w, th=None, ph=0.0):
    pa = smooth_path(pts, 6); m = len(pa); f = [(0.06 + 0.94 * math.sin(math.pi / 2 * min(1, i / 9))) * (1 - 0.88 * max(0, (i / (m - 1) - 0.55) / 0.45) ** 1.6) for i in range(m)]; c = Vector((0, -0.2, 0))
    pa = [p + Vector((math.cos(ph) * 0.20, 0, 0)) * math.sin(5.5 * i / m * tau / 2 + ph) * min(1, i / 6) for i, p in enumerate(pa)]; ribbon(pa, [w * q for q in f], [(th or w * 0.55) * q for q in f], 10, lambda i, p: Vector((p.x, p.y + 0.2, 0.001)))
for s in (-1, 1):
    lock([C + Vector((s * 0.25, -2.35, 2.95)), C + Vector((s * 2.35, -2.75, 1.35)), C + Vector((s * 3.35, -1.75, -1.6)), C + Vector((s * 2.6, -1.9, -4.6)), C + Vector((s * 2.95, -2.6, -7.6)), C + Vector((s * 2.3, -3.0, -10.6))], 0.95, 0.6, 0.4)
    lock([C + Vector((s * 0.5, -1.3, 3.55)), C + Vector((s * 3.55, -1.2, 0.9)), C + Vector((s * 3.85, -0.5, -2.6)), C + Vector((s * 3.6, -0.6, -5.8)), C + Vector((s * 4.2, -1.5, -9.0))], 1.0, 0.65, 2.0)
    lock([C + Vector((s * 0.5, 0.2, 3.75)), C + Vector((s * 3.75, 0.7, 0.6)), C + Vector((s * 3.8, 1.2, -3.0)), C + Vector((s * 3.7, 1.9, -6.6)), C + Vector((s * 4.0, 2.4, -10.6))], 1.15, 0.7, 3.3)
for k, x in enumerate(np.linspace(-2.7, 2.7, 7)): lock([C + Vector((x * 0.7, 1.2, 3.1)), C + Vector((x * 1.0, 3.6 - 0.10 * x * x, 0.0)), C + Vector((x * 0.95, 3.5 - 0.06 * x * x, -3.6)), C + Vector((x * 1.08, 3.7, -7.4)), C + Vector((x * 1.02, 3.6 + 0.3 * (k % 2), -12.2 - 1.2 * (k % 2)))], 1.0, 0.7, k * 1.3)
# ---------- wings ----------
def feather(o, d, L, w, th, bend, y):
    """o = root, d = direction in the wing plane, bend = sideways curve"""
    side = Vector((d.z, 0, -d.x)); rows = []; m = 6
    for i in range(m + 1):
        t = 1 - (1 - i / m) ** 1.7; c = o + d * L * t + side * bend * t * t * L + Vector((0, y + 0.25 * t * t, 0)); h = w * (0.42 + 0.58 * min(1, t * 2.4)) * math.sqrt(max(0.0, 1 - max(0, (t - 0.62) / 0.385) ** 2.2)); q = th * (1 - 0.55 * t)
        rows.append([c + side * h * a + Vector((0, q * b, 0)) for a, b in ((1, 0), (0.45, 0.62), (0, 1.0), (-0.45, 0.62), (-1, 0), (-0.45, -0.62), (0, -1.0), (0.45, -0.62), (1, 0))])
    nr = (rows[1][0] - rows[0][0]).cross(rows[0][2] - rows[0][0]); P.grid(rows, [[(j / 8, i / m) for j in range(9)] for i in range(m + 1)], S, nr.dot(rows[0][1] - o - Vector((0, y, 0))) < 0); P.face(rows[0][:8], [(0, 0)] * 8, S)
wing0 = len(P.v)
for s in (-1, 1):
    arm = smooth_path([Vector((s * 1.3, 2.7, 29.6)), Vector((s * 3.8, 3.9, 34.6)), Vector((s * 7.8, 4.7, 39.2)), Vector((s * 12.2, 5.2, 41.6)), Vector((s * 16.4, 5.5, 40.6))], 10); m = len(arm); at = lambda u: arm[min(m - 1, int(u * (m - 1)))]
    for num, k, w, ys, th, u0 in ((14, 1.0, 1.25, (0.0,), 0.30, 0.10), (13, 0.62, 1.15, (-0.62, 0.62), 0.28, 0.08), (12, 0.34, 1.0, (-1.05, 1.05), 0.26, 0.05)):
        for i in range(num):
            u = u0 + (1 - u0) * i / (num - 1); f = math.radians(4 + 74 * u ** 1.5); d = Vector((s * math.sin(f), 0, -math.cos(f))); L = k * (9.5 + 6.5 * math.sin(math.pi * (0.12 + 0.62 * u)))
            for y in ys: feather(at(u) - d * 0.4, d, L, w, th, s * -0.10 * u, y)
    P.tube(arm, [1.45 - 0.75 * (i / (m - 1)) for i in range(m)], S, 12)
    for i in range(16): u = 0.04 + 0.93 * i / 15; f = math.radians(2 + 66 * u); d = Vector((s * math.sin(f), 0, -math.cos(f))); [feather(at(u) + Vector((0, 0, 0.35)), d, 2.7, 0.85, 0.24, 0, y * (1.25 - 0.6 * u)) for y in (-1, 1)]
P.v = P.v[:wing0] + [(x * 0.70, y, z + 0.6) for x, y, z in P.v[wing0:]]; o = P.build(50, weld=2e-3)
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50))

# ---------- shadows baked into the gold ----------
sc = bpy.context.scene; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0015); bpy.ops.object.mode_set(mode="OBJECT")
N = 1536; img = bpy.data.images.new("ao", N, N, alpha=False, float_buffer=True); m = o.data.materials[0]; t = m.node_tree; nd = t.nodes.new("ShaderNodeTexImage"); nd.image = img; t.nodes.active = nd
sc.render.engine = "CYCLES"; sc.cycles.samples = 72; w = sc.world or bpy.data.worlds.new("B"); sc.world = w; w.light_settings.distance = 5.0; bpy.ops.object.bake(type="AO", margin=6)
a = np.empty(N * N * 4, np.float32); img.pixels.foreach_get(a); a = np.clip(a.reshape(N, N, 4)[:, :, 0], 0, 1); print("PROP AO mean %.2f" % a.mean()); k = np.clip((a - 0.12) / 0.80, 0, 1) ** 1.15
col = np.array([112., 52., 8.]) * (1 - k[..., None]) + np.array([240., 168., 38.]) * k[..., None]; col += (np.clip((k - 0.82) / 0.18, 0, 1) * 1.0)[..., None] * np.array([5., 16., 26.]); m2 = material("Angel_gold_baked", col, 0.40, 0.12); o.data.materials[0] = m2
G.export(o, "Angel_Statue"); G.group_sheet([o], "gruppe", 62, (900, 900), ((0, 30), (45, 8), (95, 20), (200, 25)), samples=20)
sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = 3.2; sd.color = (1, 0.90, 0.74); so = bpy.data.objects.new("Sun", sd); sc.collection.objects.link(so); so.rotation_euler = Vector((0.75, 1.0, -1.25)).to_track_quat("-Z", "Y").to_euler()
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); cam.data.type = "ORTHO"; cam.data.clip_end = 5000; sc.collection.objects.link(cam); sc.camera = cam; cam.data.ortho_scale = 17; sc.render.resolution_x = sc.render.resolution_y = 700; o.location = (0, 0, 0)
for nm, az, el in (("face0", 0, 8), ("face1", 40, 20)):
    o.rotation_euler = (0, 0, math.radians(-az)); e = math.radians(el); t = Vector((0, 0, 36.5)); cam.location = t + Vector((0, -math.cos(e), math.sin(e))) * 500; cam.rotation_euler = (math.pi / 2 - e, 0, 0); sc.render.filepath = os.path.join(G.OUT, nm + ".png"); bpy.ops.render.render(write_still=True)
