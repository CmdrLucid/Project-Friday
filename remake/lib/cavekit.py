"""cavekit.py - building kit of the WATERFALL SHRINE (rooms 174..182, also right for the other green caves), read on the ROM pictures 2026-12-23.
Walls: big mossy boulders packed close (real lumps, 96 high); floor and blocks: small round stones, grey blue in the light; some edges carry a row of golden bars, water deep blue, yellow candles in a niche of the wall.
Wall space and floor space as in shrinekit.py: wall face y = 0 looks to -y, x along, z up; M puts it on its wall; floors in game units (y south)."""
import math
import numpy as np
from mathutils import Vector, Matrix
import gameprop as G
from gameprop import Paint, material
from joinery import plain, own, gold
from groundkit import tilenoise
from crags import cells2
V3 = Vector; tau = math.tau; I = Matrix.Identity(4)

def boulder_mat(P, k):
    c = ((52, 104, 70), (44, 88, 58), (66, 122, 86), (58, 90, 60))[k % 4]
    def make(): p = Paint(16, 16, c, 14, .0, 400 + k); t = tilenoise(p.x, p.y, 16); p.c *= (1 + .16 * t(5.3, 1) + .12 * t(1.6, 2) + .07 * t(.5, 3))[..., None]; w = np.clip(t(2.6, 4) - .35, 0, 1)[..., None] * .8; p.c = p.c * (1 - w) + np.array((112, 164, 112), float) * w; return material("cave_boulder_%d" % (k % 4), p.c, .72, normal=(t(1.6, 2) + t(.5, 3) * .6) * .7)
    return own(P, "cave_boulder_%d" % (k % 4), make)
def pebble_mat(P, name, col, joint, s=4.0, rough=.8, seed=1):
    def make():
        S = 64; p = Paint(S, S, col, 10, .0, seed); t = tilenoise(p.x, p.y, S); a, w = cells2(p.x, p.y, S, s, seed); h = np.sqrt(np.clip(1 - (1 - np.clip(a / .80, 0, 1)) ** 2, 0, 1)); p.c *= (.50 + .58 * h ** 1.6 + .20 * (w - .5) + .10 * t(16, 1) + .06 * t(1.0, 2))[..., None]; j = np.exp(-(a / .17) ** 2)[..., None] * .92; p.c = p.c * (1 - j) + np.array(joint, float) * j; return material(name, p.c, rough, normal=h * 4.6 + t(1, 2) * .2)
    return own(P, name, make)
def floor_mat(P): return pebble_mat(P, "cave_floor", (92, 124, 118), (22, 46, 38), 4.0, .8, 411)
def block_mat(P): return pebble_mat(P, "cave_block", (150, 172, 184), (34, 60, 52), 4.6, .62, 412)
def void(P): return plain(P, "cave_void", (12, 18, 15), .98, 0, .05, 413)

def lump(P, x, z, rx, rz, d, slot, g, M=I, turn=0.0, y=.6, n=14, m=5):
    """front half of a boulder"""
    K = [(V3(g.normal(size=3)), g.uniform(0, 6.28)) for _ in range(4)]; rows = []; u, v = g.random(2)
    for i in range(m + 1):
        t = math.pi / 2 * i / m; row = []
        for j in range(n + 1):
            a = tau * (j % n) / n; q = V3((math.cos(a) * math.cos(t) ** .72 if i < m else 0, -math.sin(t) ** .85, math.sin(a) * math.cos(t) ** .72 if i < m else 0)); k = 1 + .045 * sum(math.sin(1.7 * q.dot(w) + f) for w, f in K); X, Z = q.x * rx * k, q.z * rz * k; row.append(M @ V3((x + X * math.cos(turn) - Z * math.sin(turn), y + q.y * d * k, z + X * math.sin(turn) + Z * math.cos(turn))))
        rows.append(row)
    P.grid(rows, [[(u + math.cos(tau * j / n) * math.cos(math.pi / 2 * i / m) * rx / 16, v + math.sin(tau * j / n) * math.cos(math.pi / 2 * i / m) * rz / 16) for j in range(n + 1)] for i in range(m + 1)], slot)
def _pack(W, H, seed, holes, wrap):
    """boulders packed by dropping big ones first, small ones into what is left"""
    g = np.random.default_rng(seed); L = []
    for r0, r1, n in ((8.8, 11.0, 700), (6.4, 8.2, 1200), (4.4, 5.8, 1800), (2.6, 3.8, 2600)):
        for _ in range(int(n * max(1, W * H / 6000))):
            r = g.uniform(r0, r1); x = g.uniform(0, W); z = g.uniform(min(r * .55, 3), H - 1); e = g.uniform(.82, 1.0)
            if z + r * e > H + 3 or any(a - r * .55 < x < b + r * .55 and c - r * .55 < z < d + r * .55 for a, b, c, d in holes): continue
            if all(min(abs(x - q[0]), W - abs(x - q[0]) if wrap else 1e9) ** 2 + ((z - q[1]) * 1.05) ** 2 > ((r + q[2]) * .84) ** 2 for q in L): L.append((x, z, r, e))
    return L
def boulders(P, x0, x1, z0, z1, M=I, seed=1, holes=(), wrap=False):
    """boulder wall; holes = [(a, b, c, d)] openings in wall units (x from, to, z from, to); wrap = joins itself on both ends"""
    g = np.random.default_rng(seed + 50); W, H = x1 - x0, z1 - z0; hs = [(a - x0, b - x0, c - z0, d - z0) for a, b, c, d in holes]; v = void(P); X = sorted({x0, x1} | {q for h in holes for q in h[:2]})
    for a, b in zip(X, X[1:]):
        Z = [z0] + [q for h in sorted(holes, key=lambda h: h[2]) if h[0] <= a and b <= h[1] for q in h[2:]] + [z1]
        for c, d in zip(Z[::2], Z[1::2]):
            if d - c > .1: P.face([M @ V3(q) for q in ((a, 1.6, c), (b, 1.6, c), (b, 1.6, d), (a, 1.6, d))], [(0, 0), (1, 0), (1, 1), (0, 1)], v)
    for x, z, r, e in _pack(W, H, seed, hs, wrap):
        t = g.uniform(-.5, .5); k = int(g.integers(4)); d = r * g.uniform(.50, .72); st = g.bit_generator.state
        for o in (0, W, -W) if wrap else (0,):
            if -r < x + o < W + r: g.bit_generator.state = st; lump(P, x0 + x + o, z0 + z, r * 1.12, r * e * 1.12, d, boulder_mat(P, k), g, M, t, 1.4) if not wrap or 0 <= x + o < W else None
def mouth(P, x, z, w=30.0, h=42.0, M=I, seed=1, depth=26.0, paint=None):
    """round cave mouth framed by boulders; a dark way behind it"""
    g = np.random.default_rng(seed); v = void(P); n = 14; O = [(-w / 2, 0)] + [(-w / 2 * math.cos(a), h - w / 2 + w / 2 * math.sin(a)) for a in np.linspace(0, math.pi, n)] + [(w / 2, 0)]; rows = [[M @ V3((x + a * k, y, z + b * k)) for a, b in O] for y, k in ((-.5, 1.06), (depth * .35, .98), (depth, .90))]
    P.grid(rows, [[(i / n, k / 2) for i in range(len(O))] for k in range(3)], paint(P) if paint else v, False); P.face([M @ V3((x + a * .9, depth, z + b * .9)) for a, b in O[::-1]], [(a / 32, b / 32) for a, b in O[::-1]], v)
    L = [(-w / 2 - 2.5, 5, 5.8), (-w / 2 - 2.0, 15.5, 5.2)] + [(-(w / 2 + 2.0) * math.cos(a), h - w / 2 + (w / 2 + 2.0) * math.sin(a), 4.6 + .9 * math.sin(3 * a + seed)) for a in np.linspace(.12, math.pi - .12, 7)] + [(w / 2 + 2.5, 14.5, 6.0), (w / 2 + 1.6, 4.6, 7.4)]
    return [lump(P, x + a, z + b, r * 1.05, r * g.uniform(.92, 1.08), r * .95, None if paint else boulder_mat(P, int(g.integers(4))), g, M, g.uniform(-.3, .3), 1.2, 12, 5) if not paint else (a, b, r) for a, b, r in L]

def sheet(P, rects, z, slot=None, scale=64.0):
    s = floor_mat(P) if slot is None else slot
    for x0, y0, x1, y1 in rects: P.face([V3((x0, -y1, z)), V3((x1, -y1, z)), V3((x1, -y0, z)), V3((x0, -y0, z))], [(q / scale, w / scale) for q, w in ((x0, -y1), (x1, -y1), (x1, -y0), (x0, -y0))], s)
def rim(P, a, b, z, seed=0, golden=False):
    """edge of a step: a row of single rounded stones (golden = bars of gold let into it); a -> b with the drop on the right"""
    a, b = V3(a), V3(b); d = (b - a).normalized(); n = V3((d.y, -d.x, 0)); L = (b - a).length; g = np.random.default_rng(int(abs(a.x * 7 + a.y * 13 + z * 3 + seed)) % 99991); s = block_mat(P); x = 0.0; M = Matrix(((d.x, -n.x, 0, a.x), (d.y, -n.y, 0, a.y), (0, 0, 1, z), (0, 0, 0, 1)))
    while x < L - .5:
        w = min(L - x, g.uniform(3.4, 5.4)); w = L - x if L - x - w < 2.2 else w; P.box(x + .12, x + w - .12, -.75 + g.uniform(-.25, .2), 4.0, -3.4 + g.uniform(-.4, .4), .42 + g.uniform(-.1, .2), 1.15, s, "x", 64, off=(g.random(), g.random()), M=M); x += w
    if golden:
        m = max(1, round(L / 8)); q = L / m; au = gold(P)
        for i in range(m): P.box(q * i + .9, q * (i + 1) - .9, .3, 2.3, -.2, 1.5, .55, au, "x", 16, M=M); 
def rock_block(P, x0, y0, x1, y1, z0, z1, golden=False, sides="NESW", top=True):
    """block of the small stones: walls with the picture of round stones, single stones along the upper edge"""
    s = block_mat(P); C = {"S": ((x0, -y1), (x1, -y1)), "E": ((x1, -y1), (x1, -y0)), "N": ((x1, -y0), (x0, -y0)), "W": ((x0, -y0), (x0, -y1))}
    for k in sides:
        a, b = V3((*C[k][0], 0)), V3((*C[k][1], 0)); L = (b - a).length; o = {"S": x0, "E": -y1, "N": -x1, "W": y0}[k]; n = max(1, round(L / 16)); m = max(1, round((z1 - z0) / 16)); d = (b - a) / L; nn = V3((d.y, -d.x, 0)); bump = lambda u, z: .55 * math.sin(u * .47 + z * .31 + o) * math.sin(z * .39 + 1.3) if 0 < u < L and z0 < z < z1 else 0
        P.grid([[a + d * (L * i / n) + V3((0, 0, z0 + (z1 - z0) * j / m)) + nn * bump(L * i / n, z0 + (z1 - z0) * j / m) for i in range(n + 1)] for j in range(m + 1)], [[((o + L * i / n) / 64, (z0 + (z1 - z0) * j / m) / 64) for i in range(n + 1)] for j in range(m + 1)], s); rim(P, a, b, z1, golden=golden)
    if top: sheet(P, [(x0 + .5, y0 + .5, x1 - .5, y1 - .5)], z1 + .05)
def steps(P, x0, y0, n, width=32.0, rise=16.0, run=16.0, z0=0.0, up="W"):
    """stairs of blocks: each step a block from the floor up; up = side they climb to (x)"""
    for k in range(n): a = x0 + run * k if up == "E" else x0 + run * (n - 1 - k); rock_block(P, a, y0, a + run, y0 + width, z0, z0 + rise * (k + 1), sides="NSEW"[0:2] + ("W" if up == "E" else "E") + (("E" if up == "E" else "W") if k == n - 1 else ""))
def candle(P, x, z, M=I):
    """yellow candle on a shell of drip stone in the wall; returns the place of the flame"""
    w = plain(P, "candle_wax", (250, 214, 92), .5, 0, .05, 421, ((255, 190, 60), .8)); s = plain(P, "candle_shell", (196, 214, 170), .45, 0, .08, 422); T = M @ Matrix.Translation((x, -7.0, z)); P.lathe((0, 0, 0), [(.02, -3.6), (1.6, -3.0), (3.4, -1.4), (5.0, .2), (5.4, 1.0), (4.6, .9), (2.8, .2), (.02, .1)], s, 18, M=T, wob=lambda a, q: .06 * math.cos(7 * a) * (q > -2))
    P.lathe((0, 0, 0), [(1.75, 0), (1.6, 1.4), (1.45, 5.6), (1.6, 6.4), (1.2, 6.9), (.7, 6.5), (.02, 6.4)], w, 14, M=T, wob=lambda a, q: .10 * math.sin(3 * a + q)); P.tube([T @ V3((0, 0, 6.4)), T @ V3((.1, 0, 7.6))], .2, void(P), 5)
    for a, h in ((.7, 3.0), (2.6, 4.0), (4.4, 2.2)): P.blob(T @ V3((1.55 * math.cos(a), 1.55 * math.sin(a), h)), .55, w, (1, 1, 2.0), 7, 5)
    P.box(-2.2, 2.2, 0, 7.4, -3.0, -.6, .8, s, "y", 16, M=T); return T @ V3((0, 0, 7.6))
def plank_bridge(P, x0, y0, x1, y1, z, along="x"):
    """small bridge of narrow boards laid across the way"""
    s = own(P, "cave_plank", lambda: G.wood("cave_plank", (160, 112, 52), 4, 431, 512, .8, 1.0)); L = x1 - x0 if along == "x" else y1 - y0; n = round(L / 3.2); g = P.rng
    for i in range(n):
        a, b = L * i / n + .1, L * (i + 1) / n - .1; h = z + g.uniform(-.2, .15); j = g.uniform(-.8, .5, 2); o = (int(g.integers(4)) / 4, g.random())
        if along == "x": P.box(x0 + a, x0 + b, -y1 + j[0], -y0 - j[1], h - 1.5, h, .3, s, "y", 32, off=o)
        else: P.box(x0 - j[0], x1 + j[1], -y0 - b, -y0 - a, h - 1.5, h, .3, s, "x", 32, off=o)
    for t in (.16, .84):
        if along == "x": y = -y0 - (y1 - y0) * t; P.tube([V3((x0 - 1, y, z - 2.8)), V3((x1 + 1, y, z - 2.8))], 1.5, s, 8, vlen=32)
        else: x = x0 + (x1 - x0) * t; P.tube([V3((x, -y1 - 1, z - 2.8)), V3((x, -y0 + 1, z - 2.8))], 1.5, s, 8, vlen=32)
def scree(P, n=11, R=9.0, seed=1):
    """little heap of mossy stones on the floor"""
    g = np.random.default_rng(seed); L = []
    for k in range(200):
        if len(L) >= n: break
        a, q = g.uniform(0, tau), R * g.random() ** .6; r = g.uniform(1.1, 2.7) * (1.15 - .5 * q / R); x, y = q * math.cos(a) * 1.35, q * math.sin(a) * .8
        if all(math.hypot(x - u, y - v) > (r + w) * .85 for u, v, w in L): L.append((x, y, r)); P.blob((x, y, r * .55), r, boulder_mat(P, int(g.integers(4))), (1.12, .95, .8), 9, 6, .16)

def waterfall(P, W, H, seed=1, lip=12.0, pool=True):
    """falling water W wide, H high (origin: middle of its foot, wall behind it at y = 0): runs over a round edge, falls in a full sheet that is never flat, before it loose veils of different length, at the foot a heap of foam, spray and a ring of foam on the water.
    The pictures come from godot/flow.gd (material names flow_fall, flow_veil, flow_spray, flow_foam): u = units / 32 across, v = way of the water / 64 from the edge down."""
    g = np.random.default_rng(seed); flat = lambda name, c, a=1.0: own(P, name, lambda: _water(name, c, a)); s, vl, sp, fo = flat("flow_fall", (58, 128, 190)), flat("flow_veil", (214, 236, 248), .55), flat("flow_spray", (236, 246, 252), .35), flat("flow_foam", (226, 242, 250), .7)
    ph = g.uniform(0, 6.28, 6); r = 5.0
    def at(x, t, o=0.0):                                 # x -1..1 across, t = way in units (negative = still above, on the flat)
        if t < 0: y, z, n = 3.0 - t, H + .4, V3((0, 0, 1))
        elif t < r * math.pi / 2: a = t / r; y, z, n = 3.0 - r * math.sin(a) * .9, H + .4 - r * (1 - math.cos(a)), V3((0, -math.sin(a), math.cos(a)))
        else: d = t - r * math.pi / 2; q = d / max(1, H - r); y, z, n = 3.0 - r * .9 - 4.2 * q ** 1.4, H + .4 - r - d, V3((0, -1, .08)).normalized()
        k = min(1, max(0, t / 14)); w = W / 2 * (1 - .06 * k + .10 * max(0, (t / H - .55)) ** 1.5); u = x * w; b = (.9 * math.sin(u * .52 + ph[0] + .5 * math.sin(t * .05)) + .55 * math.sin(u * 1.25 + ph[1] + .02 * t) + .35 * math.sin(u * 2.3 + ph[2])) * k; e = 1 - abs(x) ** 6
        return V3((u + .35 * math.sin(t * .11 + ph[3]) * k, y, max(z, .0))) + n * (o + b * e - (1 - e) * 1.6 * k)
    L = r * math.pi / 2 + H - r + .4; T = [-lip, -lip * .4] + [r * math.pi / 2 * i / 5 for i in range(6)] + list(np.linspace(r * math.pi / 2, L, max(6, int(H / 9)))[1:]); nx = max(8, round(W / 1.7)); X = [-1 + 2 * i / nx for i in range(nx + 1)]
    P.grid([[at(x, t) for x in X] for t in T[::-1]], [[((x + 1) * W / 64, (t + lip) / 64) for x in X] for t in T[::-1]], s)
    for i in range(max(3, round(W / 6))):                # veils: narrow ribbons before the sheet, loose at the bottom
        c = -.9 + 1.8 * (i + g.uniform(.15, .85)) / max(3, round(W / 6)); w = g.uniform(3.0, 6.5) / W; a, b = g.uniform(0, .30) * H, min(L, H * g.uniform(.72, 1.1)); m = max(4, int((b - a) / 12)); rows = []; uv = []
        for j in range(m + 1): t = a + (b - a) * j / m; q = j / m; o = .5 + 2.4 * math.sin(math.pi * min(1, q * 1.15)) ** .8 * g.uniform(.9, 1.1); rows.append([at(max(-1.05, min(1.05, c + k * w * (.7 + .7 * q) * min(1, .04 + q * 3.2, .1 + (1 - q) * 4))), t, o * (1 - .35 * k * k)) for k in (-1, -.4, .4, 1)]); uv.append([(i + (k + 1) / 2 * .96 + .02, t / 64) for k in (-1, -.4, .4, 1)])
        P.grid(rows[::-1], uv[::-1], vl)
    for k, (wx, wy, hz) in enumerate(((1.02, 5.0, min(9, H * .14)), (1.16, 8.0, min(15, H * .22)))):      # foam and spray: two flat domes, one in the other
        n, m = 22, 5; P.grid([[V3((W / 2 * wx * math.cos(tau * i / n) * math.cos(math.pi / 2 * j / m) ** .8, -6.0 + wy * math.sin(tau * i / n) * math.cos(math.pi / 2 * j / m) ** .8, hz * math.sin(math.pi / 2 * j / m))) for i in range(n + 1)] for j in range(m + 1)], [[(i / n * 4 + k * .37, j / m) for i in range(n + 1)] for j in range(m + 1)], sp)
    if pool: n = 28; a, b = W / 2 + 13, 17.0; P.grid([[V3((a * q * math.cos(tau * i / n), -7.5 + b * q * math.sin(tau * i / n) * (1 if math.sin(tau * i / n) < 0 else .42), .35 + .02 * j)) for i in range(n + 1)] for j, q in enumerate((1, .66, .33, .02))], [[(i / n * 4, 1 - q) for i in range(n + 1)] for q in (1, .66, .33, .02)], fo)
def _water(name, c, a):
    m = material(name, Paint(4, 4, c, 16, .06, 451).c, .12, double=True); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Alpha"].default_value = a; return m
