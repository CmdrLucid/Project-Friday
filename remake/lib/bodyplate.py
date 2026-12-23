"""bodyplate.py: harnesses built ON NIGEL'S BODY (user 2026-12-23: the first iron one 'passt noch nicht gut': a shop piece pulled to his size).
Every radius is measured on the shirt of nigel_study/charm01/Nigel.blend; laid out in his rest space (he looks along -y, his left = +x). finish() turns the thing into the ware
(SHOP times as large, BASE = its foot); godot/place.gd ARMOURS turns it back with the same two numbers and hangs it on the bone Body.  Used by recipes/steel_breast.py and nigel_armours.py."""
import math, os
import bpy, numpy as np
import gameprop as G
from gameprop import Paint, material, smooth_path
from homeprops import Piece, tau
from joinery import plain, own
from mathutils import Vector as V3
from mathutils.bvhtree import BVHTree
SHOP, BASE = 2.7, V3((0, -.35, 14.55))
def leather():
    p = Paint(4, 16, (112, 60, 32), 16, .10, 12); p.c *= (1 + .10 * p.noise(1.2))[..., None]
    for x in (.55, 3.45):
        for k in range(16): p.fill(p.rect(x - .09, k + .2, x + .09, k + .72, .05), (208, 160, 98), .03)
    return material("plate_strap", p.c, .62, 0)

def leather_slot(P): return own(P, "plate_strap", leather)

# ---- his body: radius of the shirt round the axis, the same left and right -------------------------------------------------
STUDY = os.path.join(os.environ.get("LANDSTALKER_REMAKE_ASSETS", os.path.expanduser("~/.landstalker_remake/assets")), "nigel_study/charm01/Nigel.blend"); AX = V3((0, -.4, 0))
with bpy.data.libraries.load(STUDY) as (s, d): d.objects = ["Traveller", "Raised collar"]
trees = []
for o in d.objects:
    g = {x.index: x.name for x in o.vertex_groups}; me = o.data; dom = [g[max(v.groups, key=lambda q: q.weight).group] if v.groups else "" for v in me.vertices]
    trees.append(BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(f.vertices) for f in me.polygons if me.materials[f.material_index].name.startswith("Forest") and dom[f.vertices[0]] in ("Body", "Hips")]))
def shirt(a, z):
    r = 0
    for s in (a, -a):
        w = V3((math.sin(s), -math.cos(s), 0))
        for t in trees: h = t.ray_cast(AX + V3((0, 0, z)) + w * 9, -w, 9); r = max(r, 9 - h[3] if h[0] else 0)
    return r
NA, NZ, Z0, DZ = 72, 32, 14.2, .2; R = np.array([[shirt(tau * i / NA, min(Z0 + DZ * j, 20.2)) for j in range(NZ)] for i in range(NA)])
for _ in range(6): R = (np.roll(R, 1, 0) + np.roll(R, -1, 0) + R * 2 + np.concatenate([R[:, :1], R[:, :-1]], 1) + np.concatenate([R[:, 1:], R[:, -1:]], 1)) / 6
def body(a, z): x = (a / tau * NA) % NA; y = min(NZ - 1.001, max(0, (z - Z0) / DZ)); i, j = int(x) % NA, int(y); u, v = x - int(x), y - j; k = (i + 1) % NA; return float((R[i, j] * (1 - u) + R[k, j] * u) * (1 - v) + (R[i, j + 1] * (1 - u) + R[k, j + 1] * u) * v)
for o in list(d.objects): bpy.data.objects.remove(o)
S = lambda t: max(0.0, min(1.0, t)) ** 2 * (3 - 2 * max(0.0, min(1.0, t))); mix = lambda a, b, t: a + (b - a) * t
def keyed(x, *k):
    if x <= k[0][0]: return k[0][1]
    for (a, u), (b, w) in zip(k, k[1:]):
        if x <= b: return mix(u, w, (x - a) / (b - a) * .5 + S((x - a) / (b - a)) * .5)
    return k[-1][1]
def swell(a, z):                                        # the plate is round, not a skin: a belly over the chest, close to him at neck, arms and waist
    c = max(0.0, math.cos(a)); return .22 + .50 * c ** 1.1 * math.exp(-((z - 17.45) / 1.35) ** 2) + .13 * math.exp(-(math.atan2(math.sin(a), math.cos(a)) / .11) ** 2) * S((z - 15.8) / 1.2) * S((18.9 - z) / 1.3) if c > 0 else .22
def at(a, z, off=0.0): r = body(a, z) + swell(a, z) + off; return AX + V3((r * math.sin(a), -r * math.cos(a), z))
def out(a, z): t = at(a + .03, z) - at(a - .03, z); w = at(a, z + .05) - at(a, z - .05); return t.cross(w).normalized()

# ---- plates --------------------------------------------------------------------------------------------------------------
LOW = 15.75
def wide(z): return math.radians(keyed(z, (LOW, 97), (16.5, 94), (17.2, 80), (18.1, 66), (19.1, 57), (20.35, 53)))      # how far round he the plate reaches: cut out for the arms
def top_front(u): t = abs(u); return mix(18.62, 20.38, S(t / .74) ** 1.25) - .22 * S((t - .80) / .2)
def top_back(u): t = abs(u); return mix(19.55, 20.25, S(t / .74)) - .22 * S((t - .80) / .2)
def shell(P, turn, top, nu, nv, plate, edge, inside, line=True, low=lambda u: LOW):      # top / low = height of its edges at u = -1 .. 1
    def p(u, v, off=0.0):
        z = low(u) + (top(u) - low(u)) * v; s = wide(z) * (1 if turn == 0 else .96); return at(turn + u * s, z, off - (.10 if turn else 0))
    us = [math.sin(math.pi / 2 * (-1 + 2 * i / nu)) * .35 + (-1 + 2 * i / nu) * .65 for i in range(nu + 1)]; vs = [j / nv for j in range(nv + 1)]
    A = [[p(u, v) for u in us] for v in vs]; B = [[p(u, v, -.13) for u in us] for v in vs]; uv = [[(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)]
    P.grid(A, uv, plate); P.grid(B, uv, inside, True)
    way = [A[j][0] for j in range(nv + 1)] + A[nv][1:-1] + [A[j][nu] for j in range(nv, -1, -1)]; in_ = [B[j][0] for j in range(nv + 1)] + B[nv][1:-1] + [B[j][nu] for j in range(nv, -1, -1)]; way = [(a + b) / 2 for a, b in zip(way, in_)]
    for _ in range(5): way = [way[0]] + [(a + b * 2 + c) / 4 for a, b, c in zip(way, way[1:], way[2:])] + [way[-1]]      # one rim without a break, its corners round
    P.tube(way, .125, edge, 8); P.tube([(A[0][i] + B[0][i]) / 2 for i in range(nu + 1)], .115, edge, 8)      # pale lower rim as on the icon
    if turn == 0 and line:                              # a fine raised line inside the rim
        q = [(-1 + .13 * (1 + .25 * S((v - .5) / .4)), v) for v in (.10, .2, .3, .4, .5, .6, .7, .78)]; q = q + [(u, min(.93, (top(u) - .42 - LOW) / (top(u) - LOW))) for u in (-.76, -.66, -.55, -.43, -.3, -.15, 0, .15, .3, .43, .55, .66, .76)] + [(-u, v) for u, v in q[::-1]]
        P.tube(smooth_path([p(u, v, .01) for u, v in q], 3), .036, edge, 6)
    return p
def plates(P, plate, edge, inside, line=True, top=top_front, low=lambda u: LOW): return shell(P, 0, top, 36, 16, plate, edge, inside, line, low), shell(P, math.pi, top_back, 18, 9, plate, edge, inside)
# ---- two rings round the waist, the upper one under the plate, the lower one under the upper: close to him, nothing stands off --------------------------------
def ring(P, z0, z1, off, slot, edge, n=52):
    prof = [(z1, off - .10), (z1 - .12, off), (mix(z0, z1, .5), off + .07), (z0 + .10, off + .05), (z0, off + .02), (z0 + .02, off - .10)]
    def q(i, z, o): a = tau * (i % n) / n; r = body(a, z) + .16 + o; return AX + V3((r * math.sin(a), -r * math.cos(a), z))
    P.grid([[q(i, z, o) for i in range(n + 1)] for z, o in prof[::-1]], [[(i / 13, j / 5) for i in range(n + 1)] for j in range(6)], slot); P.tube([q(i, z0 + .03, off + .05) for i in range(n)], .06, edge, 6, True)
def waist(P, slot, edge, low=None): ring(P, 15.12, 16.0, .02, slot, edge); ring(P, 14.62, 15.34, .08, slot if low is None else low, edge)

# ---- leather: over the shoulders and under the arms ------------------------------------------------------------------------
def band(P, path, normal, w, t, n=5, uvk=.9):
    """flat strap with rounded ends along path; normal(i) = away from him"""
    q = smooth_path(path, n); m = len(q); L = [0.0]
    for a, b in zip(q, q[1:]): L.append(L[-1] + (b - a).length)
    rows, uv = [], []
    for i, p in enumerate(q):
        go = (q[min(m - 1, i + 1)] - q[max(0, i - 1)]).normalized(); no = normal(p); no = (no - go * no.dot(go)).normalized(); si = go.cross(no); e = min(L[i], L[-1] - L[i]); k = math.sqrt(max(.03, 1 - (1 - min(1, e / (w * .55))) ** 2)); h = w / 2 * k
        rows.append([p + si * x * h + no * y * t for x, y in ((-1, -.4), (-1, .3), (-.86, .6), (0, .72), (.86, .6), (1, .3), (1, -.4), (-1, -.4))]); uv.append([(x, L[i] * uvk / 4) for x in (0, .04, .1, .5, .9, .96, 1, 0)])
    P.grid(rows, uv, leather_slot(P), True)
    for r in (rows[0], rows[-1][::-1]): P.face(r[:7][::-1], [(.5, .5)] * 7, leather_slot(P))
    return q
def buckle(P, p, go, no, w, h, gold, r=.06):
    go = (go - no * go.dot(no)).normalized(); si = go.cross(no); c = [p + no * .13 + si * x * w / 2 + go * y * h / 2 for x, y in ((-.8, -1), (.8, -1), (1, -.75), (1, .75), (.8, 1), (-.8, 1), (-1, .75), (-1, -.75))]; P.tube(c, r, gold, 7, True); P.tube([p + no * .16 - go * h * .5, p + no * .19, p + no * .15 + go * h * .52], r * .75, gold, 6)
def straps(P, front, back, gold, w=1.0, clasp=None):
    """over both shoulders and under both arms; clasp(P, p, go, no, s) = something else than the brass buckle in front"""
    for s in (1, -1):
        a0, a1 = front(s * .80, .80, .10), front(s * .82, .985, .13); b1, b0 = back(-s * .80, .985, .12), back(-s * .78, .74, .09)
        path = [a0, a1, V3((s * 2.27, -1.75, 20.98)), V3((s * 2.30, -1.0, 21.27)), V3((s * 2.32, -.2, 21.36)), V3((s * 2.28, .6, 21.18)), V3((s * 2.18, 1.2, 20.75)), b1, b0]
        hub = V3((s * 2.0, -.25, 18.9)); up = lambda p: V3(((p.x - hub.x) * .25, p.y - hub.y, p.z - hub.z)).normalized(); q = band(P, path, up, w, .15)
        i = min(range(len(q)), key=lambda k: (q[k] - (a1 * .55 + V3((s * 2.27, -1.75, 20.98)) * .45)).length); (clasp or (lambda P, p, go, no, s: buckle(P, p, go, no, w + .16, .62, gold)))(P, q[i], q[i + 1] - q[i - 1], up(q[i]), s)
        side = [at(s * math.radians(d_), 16.62, .10 if d_ < 97 else .06) for d_ in (80, 86, 92, 99, 108, 122, 134)]; ax = lambda p: V3((p.x, p.y + .4, 0)).normalized(); q = band(P, side, ax, .52, .11, 3); buckle(P, at(s * math.radians(90), 16.62, .10), side[3] - side[1], ax(side[2]), .60, .44, gold, .045)

# ---- ornaments that lie on the plate: places as (s, z), s = way to his left in units ----------------------------------------------
ROUND = 2.75
def on(s, z, off=0.0): return at(s / ROUND, z, off)
def panel(P, line, slot, lift=.10, dome=.16, n=6, mid=None, uv=None, ridge=0.0):
    """filled field of any roundish outline: rises lift at its edge and dome more in the middle; ridge = pulled up along its length to an edge like a blade"""
    line = list(line); m = len(line); c = mid or (sum(p[0] for p in line) / m, sum(p[1] for p in line) / m); rows, uvs = [], []
    for k in range(n + 2):
        t = 0 if k == 0 else (k - 1) / n; o = -.05 if k == 0 else lift + dome * (1 - (1 - t) ** 2); q = [(c[0] + (x - c[0]) * (1 - t), c[1] + (z - c[1]) * (1 - t)) for x, z in line + line[:1]]
        rows.append([on(x, z, o + ridge * t) for x, z in q]); uvs.append([uv(x, z) if uv else (.5 + (x - c[0]) * .1, .5 + (z - c[1]) * .1) for x, z in q])
    P.grid(rows, uvs, slot, area(line) < 0)      # looks away from him: Godot shows no back faces
def area(l): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(l, l[1:] + l[:1]))
def wire(P, line, r, slot, off=.06, closed=False, n=3, seg=6): pts = [on(x, z, off) for x, z in (list(line) + ([line[0]] if closed else []))]; q = smooth_path(pts, n); P.tube(q[:-1] if closed else q, r, slot, seg, closed)
def ribbon(P, line, w, slot, lift=.14, n=14):
    """broad raised band along a line of (s, z) places"""
    q = [(p.x, p.y) for p in smooth_path([(x, z, 0) for x, z in line], n)]; m = len(q); rows, uvs = [], []; prof = ((-.5, -.03), (-.5, lift * .55), (-.42, lift * .9), (-.22, lift * 1.12), (0, lift * 1.2), (.22, lift * 1.12), (.42, lift * .9), (.5, lift * .55), (.5, -.03))
    for i, (x, z) in enumerate(q):
        a, b = q[max(0, i - 1)], q[min(m - 1, i + 1)]; d = math.hypot(b[0] - a[0], b[1] - a[1]); nx, nz = -(b[1] - a[1]) / d, (b[0] - a[0]) / d; rows.append([on(x + nx * w * k, z + nz * w * k, o) for k, o in prof]); uvs.append([(k + .5, i / m * 3) for k, o in prof])
    P.grid(rows, uvs, slot, True)
def field_(reach, z0, z1, n=16):
    """outline of a field on the plate as (angle, z): reach = part of the plate's width, z0(u) / z1(u) = lower and upper edge"""
    U = [math.sin((-1 + 2 * i / n) * math.pi / 2) for i in range(n + 1)]; side = lambda u: [(u * reach * wide(z), z) for z in [z0(1) + (z1(1) - z0(1)) * k / 6 for k in range(1, 6)]]
    lo, hi = [(u * reach * wide(z0(u)), z0(u)) for u in U], [(u * reach * wide(z1(u)), z1(u)) for u in U]; return lo + side(1) + hi[::-1] + side(-1)[::-1]
def bevel(P, slot, A, B, la, lb):
    """hard slanted edge between two outlines of the same count"""
    rows = [[at(a, z, o) for a, z in L + L[:1]] for L, o in ((A, -.05), (A, la), (B, lb))]; m = len(A); P.grid(rows[:2], [[(i / m, 0) for i in range(m + 1)]] * 2, slot); P.grid([[p + V3((0, 0, .0004)) for p in rows[1]], rows[2]], [[(i / m, .1 * k) for i in range(m + 1)] for k in (0, 1)], slot)
def table(P, slot, reach, z0, z1, lift, dome=.05, ridge=.0, nu=32, nv=10, uv=None, tilt=0.0):
    """the face inside a bevel: hard against it, nearly flat, with a sharp ridge down the middle; tilt = lower edge that much higher than the upper one"""
    for half in (-1, 1) if ridge else (0,):
        us = [math.sin((-1 + 2 * i / nu) * math.pi / 2) for i in range(nu + 1)]; us = [u for u in us if half * u >= -1e-9] if half else us; rows, uvs = [], []
        for j in range(nv + 1):
            v = j / nv; rows.append([at(u * reach * wide(z0(u) + (z1(u) - z0(u)) * v), z0(u) + (z1(u) - z0(u)) * v, lift + .0006 * (1 + half) + tilt * (1 - v) + dome * (1 - u * u) * math.sin(math.pi * v) + ridge * max(0, 1 - abs(u) / .55) ** 1.3 * math.sin(math.pi * min(1, max(0, .12 + .76 * v)))) for u in us]); uvs.append([((u + 1) / 2, 1 - v) for u in us])
        P.grid(rows, uvs, slot)
def around(P, line, r, slot, off=.05): P.tube([at(a, z, off) for a, z in line], r, slot, 7, True)
def top_high(u): t = abs(u); return mix(19.12, 20.38, S(t / .84) ** 1.35) - .22 * S((t - .84) / .16)      # high closed neck of the two best ones: a scoop with colour up to the straps looked like a bra (user)
def neck_line(P, front, top, slot, m=.30, r=.055): P.tube(smooth_path([front(u, (top(u) - m - LOW) / (top(u) - LOW), .02) for u in [-.80 + 1.6 * k / 16 for k in range(17)]], 2), r, slot, 7)
def circle(c, r, n=20, k=1.0): return [(c[0] + r * math.sin(tau * i / n), c[1] + r * k * math.cos(tau * i / n)) for i in range(n)]
def rounded(pts, turns=2):
    for _ in range(turns): pts = [((a[0] * (3 - 2 * q) + b[0] * (1 + 2 * q)) / 4, (a[1] * (3 - 2 * q) + b[1] * (1 + 2 * q)) / 4) for a, b in zip(pts, pts[1:] + pts[:1]) for q in (0, 1)]
    return pts
def finish(P, name, sheet=True):
    P.v = [tuple((V3(p) - BASE) * SHOP) for p in P.v]; r = P.build(50); G.export(r, name)
    return r
