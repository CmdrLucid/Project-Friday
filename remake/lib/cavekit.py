"""cavekit.py - building kit of the WATERFALL SHRINE (rooms 174..182, also right for the other green caves), read on the ROM pictures 2026-12-23.
Walls: big mossy boulders packed close (real lumps, 96 high); floor and blocks: small round stones, grey blue in the light; some edges carry a row of golden bars, water deep blue, yellow candles in a niche of the wall.
Wall space and floor space as in shrinekit.py: wall face y = 0 looks to -y, x along, z up; M puts it on its wall; floors in game units (y south)."""
import math, os
import bpy
import numpy as np
from mathutils import Vector, Matrix
import gameprop as G
from gameprop import Paint, material
from joinery import plain, own, gold
from groundkit import tilenoise
from crags import cells2
V3 = Vector; tau = math.tau; I = Matrix.Identity(4)

def boulder_mat(P, k):
    if STONE in OWN: return bare_mat(P, k % 4)
    c = ((52, 104, 70), (44, 88, 58), (66, 122, 86), (58, 90, 60))[k % 4]
    def make(): p = Paint(16, 16, c, 14, .0, 400 + k); t = tilenoise(p.x, p.y, 16); p.c *= (1 + .16 * t(5.3, 1) + .12 * t(1.6, 2) + .07 * t(.5, 3))[..., None]; w = np.clip(t(2.6, 4) - .35, 0, 1)[..., None] * .8; p.c = p.c * (1 - w) + np.array((112, 164, 112), float) * w; return material("cave_boulder_%d" % (k % 4), p.c, .72, normal=(t(1.6, 2) + t(.5, 3) * .6) * .7)
    return own(P, "cave_boulder_%d" % (k % 4), make)
def pebble_mat(P, name, col, joint, s=4.0, rough=.8, seed=1):
    def make():
        S = 64; p = Paint(S, S, col, 10, .0, seed); t = tilenoise(p.x, p.y, S); a, w = cells2(p.x, p.y, S, s, seed); h = np.sqrt(np.clip(1 - (1 - np.clip(a / .80, 0, 1)) ** 2, 0, 1)); p.c *= (.50 + .58 * h ** 1.6 + .20 * (w - .5) + .10 * t(16, 1) + .06 * t(1.0, 2))[..., None]; j = np.exp(-(a / .17) ** 2)[..., None] * .92; p.c = p.c * (1 - j) + np.array(joint, float) * j; return material(name, p.c, rough, normal=h * 4.6 + t(1, 2) * .2)
    return own(P, name, make)
def void(P): return plain(P, "cave_void", (12, 18, 15), .98, 0, .05, 413)

RES = [14, 5]                # sides and rings of a boulder; whole rooms (recipes/dungeon_rooms.py) take fewer
def lump(P, x, z, rx, rz, d, slot, g, M=I, turn=0.0, y=.6, n=None, m=None):
    """front half of a boulder"""
    n, m = n or RES[0], m or RES[1]
    K = [(V3(g.normal(size=3)), g.uniform(0, 6.28)) for _ in range(4)]; rows = []; u, v = g.random(2)
    for i in range(m + 1):
        t = math.pi / 2 * i / m; row = []
        for j in range(n + 1):
            a = tau * (j % n) / n; q = V3((math.cos(a) * math.cos(t) ** .72 if i < m else 0, -math.sin(t) ** .85, math.sin(a) * math.cos(t) ** .72 if i < m else 0)); k = 1 + (.085 if STONE in OWN else .045) * sum(math.sin(1.7 * q.dot(w) + f) for w, f in K); X, Z = q.x * rx * k, q.z * rz * k; row.append(M @ V3((x + X * math.cos(turn) - Z * math.sin(turn), y + q.y * d * k, z + X * math.sin(turn) + Z * math.cos(turn))))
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

# ---- the small stones of floor and blocks (user 2026-12-23: 'zu eben ... aehnlich wie bei der Wand, nur im Mini-Format, dass hier Abstaende sind und die Bodensteine Rundungen haben') ----------------
# Measured in room 178: floor stones 8 wide x 4.5 high on the picture = 8 to a cell, grey green with a blue grey light; on the faces of blocks 5 x 5, paler.  Single real domes gave half a million triangles
# in room 180; so the domes (big ones first, small ones into what is left, as the boulders of the wall) are baked into picture + relief, only the stones along an edge are real.
def dome_mat(P, name, cols, joint, r0, r1, rough, seed, high=1.0, S=64, px=14, rows=None, tone=.10, soft=.42, dark=.50):
    """rows = (jitter, size): the pattern of the original floor instead of packed stones: 6 stones to a cell, all alike, in rows across the cells, every second row half a stone on"""
    def make():
        g = np.random.default_rng(seed); L = []
        if rows:
            for i in range(-8, 8):
                for j in range(12): u = 8.0 * i; w = 32 / 3 * (j + .5 * (i % 2)); x, y = (u + w) / 2, (w - u) / 2; L.append(((x + g.uniform(-1, 1) * rows[0]) % S, (y + g.uniform(-1, 1) * rows[0]) % S, 3.05 * rows[1] * g.uniform(1 - rows[0] * .10, 1 + rows[0] * .10)))
            L = [q for k, q in enumerate(L) if not any(min(abs(q[0] - p[0]), S - abs(q[0] - p[0])) + min(abs(q[1] - p[1]), S - abs(q[1] - p[1])) < 2.5 for p in L[:k])]
        for lo, hi, n in () if rows else ((r0 + .6 * (r1 - r0), r1, 5000), (r0 + .25 * (r1 - r0), r0 + .6 * (r1 - r0), 9000), (r0, r0 + .25 * (r1 - r0), 14000), (.55 * r0, r0 * .8, 16000)):
            for _ in range(n):
                r = g.uniform(lo, hi); x, y = g.uniform(0, S, 2); A = np.array(L) if L else np.zeros((0, 3)); dx = np.abs(A[:, 0] - x); dy = np.abs(A[:, 1] - y); dx = np.minimum(dx, S - dx); dy = np.minimum(dy, S - dy)
                if not len(A) or np.all(np.hypot(dx, dy) > (A[:, 2] + r) * .97): L.append((x, y, r))
        N = S * px; H = np.zeros((N, N)); T = np.zeros((N, N, 3)); q = (np.arange(N) + .5) / px; t = tilenoise(q[None, :].repeat(N, 0), q[:, None].repeat(N, 1), S)
        for x, y, r in L:
            R = r * 1.25; ix = np.arange(int((x - R) * px), int((x + R) * px) + 1); iy = np.arange(int((y - R) * px), int((y + R) * px) + 1); X, Y = np.meshgrid((ix + .5) / px - x, (iy + .5) / px - y); w = math.pi / 4 + g.uniform(-.25, .25) if rows else g.uniform(0, tau); e = 1.0 / 1.16 if rows else g.uniform(.86, 1.0); U, V = X * math.cos(w) + Y * math.sin(w), (-X * math.sin(w) + Y * math.cos(w)) / e
            f = g.uniform(0, tau, 3); an = np.arctan2(V, U); d = np.hypot(U, V) / (r * (1.04 + .05 * np.sin(2 * an + f[0]) + .045 * np.sin(3 * an + f[1]) + .02 * np.sin(5 * an + f[2]))); h = np.where(d < 1, np.sqrt(np.clip(1 - np.clip(d, 0, 1) ** 2.3, 0, 1)), 0) * min(r, 2.9) * .72; c = np.array(cols[int(g.integers(len(cols)))], float) * g.uniform(1 - tone, 1 + tone)
            J = np.ix_(iy % N, ix % N); m = h > H[J]; H[J] = np.where(m, h, H[J]); T[J] = np.where(m[..., None], c, T[J])
        k = H / (2.9 * .72); c = T * ((dark + (1.12 - dark) * np.clip(k, 0, 1) ** .7) * (1 + .13 * t(2.0, 1) + .08 * t(.7, 2) + .10 * t(16, 3)))[..., None]; m = np.clip(H / soft, 0, 1)[..., None]; c = c * m + np.array(joint, float) * (1 - m); im = bpy.data.images.new(name + "_h", N, N, alpha=False); im.colorspace_settings.name = "Non-Color"; a4 = np.ones((N, N, 4), np.float32); a4[..., :3] = np.clip(k, 0, 1)[..., None]; im.pixels.foreach_set(a4.ravel()); im.filepath_raw = os.path.join(G.OUT, name + "_h.png"); im.file_format = "PNG"; im.save()      # height for godot/flow.gd (parallax)
        return material(name, c, rough, normal=(H + .05 * t(.8, 4) * (H > 0)) * px * high)
    return own(P, name, make)
def cobble_mat(P, name, sizes, ramp, seed, rough=.55, rows=None, tone=.06, S=64, px=16, high=1.0, lift=.66, shine=.5):
    """round stones that TOUCH and lean on each other like the boulders of the wall, no gap between them, only a dark crease (user 2026-12-24: none of A B C, they were pale flat buttons with wide black gaps).
    ramp = colours from the crease over the flank to the crown (original: dark green, olive, grey green, a blue grey sheen on top); sizes = [(r from, r to, tries)], big ones first; rows = jitter of the original's rows"""
    def make():
        g = np.random.default_rng(seed); L = []
        if rows is not None:
            for i in range(-8, 8):
                for j in range(6): u = 8.0 * i; w = 32 / 3 * (j + .5 * (i % 2)); L.append((((u + w) / 2 + g.normal() * rows) % S, ((w - u) / 2 + g.normal() * rows) % S, g.uniform(3.9, 4.3)))
        for lo, hi, n in sizes:
            for _ in range(n):
                r = g.uniform(lo, hi); x, y = g.uniform(0, S, 2); A = np.array(L) if L else np.zeros((0, 3)); dx = np.abs(A[:, 0] - x); dy = np.abs(A[:, 1] - y); dx = np.minimum(dx, S - dx); dy = np.minimum(dy, S - dy)
                if not len(A) or np.all(np.hypot(dx, dy) > (A[:, 2] + r) * .80): L.append((x, y, r))
        N = S * px; H = np.zeros((N, N)); T = np.ones((N, N)); C = np.zeros((N, N)); q = (np.arange(N) + .5) / px; t = tilenoise(q[None, :].repeat(N, 0), q[:, None].repeat(N, 1), S)
        for x, y, r in L:
            R = r * 1.25; ix = np.arange(int((x - R) * px), int((x + R) * px) + 1); iy = np.arange(int((y - R) * px), int((y + R) * px) + 1); X, Y = np.meshgrid((ix + .5) / px - x, (iy + .5) / px - y); w = math.pi / 4 + g.uniform(-.3, .3) if rows is not None else g.uniform(0, tau); e = g.uniform(.80, .88) if rows is not None else g.uniform(.84, 1.0); U, V = X * math.cos(w) + Y * math.sin(w), (-X * math.sin(w) + Y * math.cos(w)) / e
            f = g.uniform(0, tau, 3); an = np.arctan2(V, U); d = np.hypot(U, V) / (r * (1.05 + .05 * np.sin(2 * an + f[0]) + .035 * np.sin(3 * an + f[1]))); k = np.sqrt(np.clip(1 - np.clip(d, 0, 1) ** 2, 0, 1)); h = k * r * lift; J = np.ix_(iy % N, ix % N); m = h > H[J]; H[J] = np.where(m, h, H[J]); T[J] = np.where(m, g.uniform(1 - tone, 1 + tone), T[J]); C[J] = np.where(m, k, C[J])
        F = np.fft.fft2(H); fx = np.fft.fftfreq(N, 1 / px); blur = lambda s_: np.real(np.fft.ifft2(F * np.exp(-2 * (np.pi * s_) ** 2 * (fx[None, :] ** 2 + fx[:, None] ** 2)))); ao = np.clip(1 - .55 * np.clip(blur(.9) - H, 0, 2) - .30 * np.clip(blur(2.2) - H, 0, 2), .12, 1); v = np.clip(C * .8 + (ao - .5) * .35 + .06 * t(1.3, 1), 0, 1); at = np.linspace(0, 1, len(ramp)); c = np.dstack([np.interp(v, at, [q_[i] for q_ in ramp]) for i in range(3)])
        gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * px / 2; side = np.clip(gx, -1.2, 1.2) / 1.2      # the light of the drawing comes from the upper left (= west on the map): a soft light and a soft shadow side, baked
        glint = np.clip(1 - np.abs(gx - .42) / .30, 0, 1) * np.clip((C - .80) / .15, 0, 1); c = c * (1 + .30 * side)[..., None] + np.array((70, 86, 104.)) * (glint * shine)[..., None]
        c = c * (T * (.35 + .65 * ao) * (1 + .07 * t(2.0, 2) + .05 * t(.6, 3)))[..., None]; top = H.max(); im = bpy.data.images.new(name + "_h", N, N, alpha=False); im.colorspace_settings.name = "Non-Color"; a4 = np.ones((N, N, 4), np.float32); a4[..., :3] = (H / top)[..., None]; im.pixels.foreach_set(a4.ravel()); im.filepath_raw = os.path.join(G.OUT, name + "_h.png"); im.file_format = "PNG"; im.save()
        print("cobbles", name, len(L), "stones, highest %.2f" % top, "free %.3f" % (H <= 0).mean()); return material(name, c, rough, normal=(H + .04 * t(.7, 4) * (H > 0)) * px * high)
    return own(P, name, make)
STONE = os.environ.get("STONE", "G")      # G = slabs of rock with moss, the user's choice of 2026-12-24 (floor); H bare rock, I moss with stepping stones, D E F pebbles after the drawing: turned down
FLOOR = ((4, 22, 18), (20, 48, 30), (40, 72, 48), (60, 92, 78), (78, 108, 108)); BLOCK = ((10, 28, 28), (44, 70, 60), (88, 118, 116), (126, 152, 164), (158, 180, 198))
# ---- our own floors (user 2026-12-24: 'vielleicht muessen wir uns was Eigenes einfallen lassen, das kommt in 3D nicht gut rueber'): large calm shapes instead of the pebbles of the drawing ------------------
def _bake(name, c, H, px, rough, high=1.0):
    N = H.shape[0]; top = max(H.max(), .01); im = bpy.data.images.new(name + "_h", N, N, alpha=False); im.colorspace_settings.name = "Non-Color"; a4 = np.ones((N, N, 4), np.float32); a4[..., :3] = np.clip(H / top, 0, 1)[..., None]; im.pixels.foreach_set(a4.ravel()); im.filepath_raw = os.path.join(G.OUT, name + "_h.png"); im.file_format = "PNG"; im.save(); return material(name, c, rough, normal=H * px * high)
def _smooth(e, a, b): t = np.clip((e - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def _blur(H, px, s_): N = H.shape[0]; fx = np.fft.fftfreq(N, 1 / px); return np.real(np.fft.ifft2(np.fft.fft2(H) * np.exp(-2 * (np.pi * s_) ** 2 * (fx[None, :] ** 2 + fx[:, None] ** 2))))
def _plates(S, px, n, seed, warp):
    """relaxed cells on a torus: distance to the joint, number of the plate"""
    g = np.random.default_rng(seed); q = (np.arange(S * px) + .5) / px; X, Y = np.meshgrid(q, q); t = tilenoise(X, Y, S); p = np.stack([((np.arange(n * n) % n) + .5 + g.uniform(-.38, .38, n * n) + .5 * ((np.arange(n * n) // n) % 2)) * S / n, ((np.arange(n * n) // n) + .5 + g.uniform(-.36, .36, n * n)) * S / n], 1) % S
    X2, Y2 = X + warp * t(9, 21) + warp * .35 * t(3, 22), Y + warp * t(9, 23) + warp * .35 * t(3, 24); F1 = np.full(X.shape, 1e9); F2 = F1.copy(); W = np.zeros(X.shape, int); P1 = np.zeros(X.shape + (2,)); D = []
    for k in range(len(p)): dx = (X2 - p[k, 0] + S / 2) % S - S / 2; dy = (Y2 - p[k, 1] + S / 2) % S - S / 2; D.append((dx, dy)); d = dx * dx + dy * dy; m = d < F1; F1 = np.where(m, d, F1); W = np.where(m, k, W)
    E = np.full(X.shape, 1e9); near = np.choose(W % 1, [np.zeros(X.shape)])
    DX = np.stack([d[0] for d in D]); DY = np.stack([d[1] for d in D]); ax = np.take_along_axis(DX, W[None], 0)[0]; ay = np.take_along_axis(DY, W[None], 0)[0]
    for k in range(len(p)): bx, by = DX[k], DY[k]; ux, uy = ax - bx, ay - by; L = np.hypot(ux, uy); e = np.where(L > .01, ((bx * bx + by * by) - (ax * ax + ay * ay)) / (2 * np.maximum(L, .01)), 1e9); E = np.minimum(E, e)
    return X, Y, t, E, W, g
def plates_mat(P, moss=.35):
    """G: large worn slabs of rock, no two alike, moss in the joints"""
    name = "cave_plates"
    def make():
        S, px = 128, 8; X, Y, t, E, W, g = _plates(S, px, 7, 61, 1.5); n = W.max() + 1; tone = g.uniform(.90, 1.09, n)[W]; a = g.uniform(0, tau, n)[W]; tilt = g.uniform(.0, .035, n)[W]; H = _smooth(E, .25, 2.4) * 1.5 + (np.cos(a) * ((X % 18) - 9) + np.sin(a) * ((Y % 18) - 9)) * 0 + _smooth(E, 1, 9) * .35 + .16 * t(6, 1) * _smooth(E, .5, 3) + .05 * t(1.5, 2)
        chip = np.clip((t(4.5, 5) - .55) * 3, 0, 1) * _smooth(4.5 - E, 0, 3); H = H - .5 * chip; H = np.maximum(H, 0)
        rock = np.array((74., 100, 92)) * (tone * (1 + .10 * t(14, 3) + .07 * t(3.2, 4) + .04 * t(.8, 6)))[..., None]; rock = rock * (1 + .10 * _smooth(E, 1, 8) + .16 * np.exp(-((E - 1.9) / .7) ** 2))[..., None]      # worn, paler shoulder
        ao = np.clip(1 - .7 * np.clip(_blur(H, px, 1.1) - H, 0, 2), .25, 1); q = np.clip((t(11, 7) * .6 + t(4, 8) * .5 + moss - .45) * 2.2, 0, 1) * _smooth(5.5 - E, 0, 5); q = np.maximum(q, _smooth(1.5 - E, 0, 1.2) * np.clip(.75 + .5 * t(7, 9), 0, 1)); green = np.array((58., 96, 44)) * (1 + .20 * t(1.0, 10) + .18 * t(.45, 11) + .12 * t(6, 12))[..., None]; H = H + q * (.40 + .16 * t(.5, 11)); c = rock * ao[..., None] * (1 - q[..., None]) + green * (.55 + .45 * ao)[..., None] * q[..., None]; return _bake(name, c, H, px, .78, .9)
    return own(P, name, make)
def rock_mat(P):
    """H: the floor is the rock itself: soft hollows, few cracks, a film of moss, wet and darker in the low places"""
    name = "cave_rock"
    def make():
        S, px = 128, 8; X, Y, t, E, W, g = _plates(S, px, 4, 77, 2.0); crack = np.exp(-(E / .34) ** 2) * np.clip(.35 + 1.4 * t(20, 13), 0, 1); H = 1.2 + .55 * t(20, 1) + .30 * t(8, 2) + .10 * t(3, 3) + .03 * t(.9, 4) - .9 * crack; ter = np.round(H * 2.2) / 2.2; H = H * .45 + _blur(ter, px, .55) * .55; H = H - H.min(); low = np.clip((np.percentile(H, 38) - H) * 1.7, 0, 1)
        rock = np.array((72., 98, 90)) * (1 + .11 * t(16, 5) + .07 * t(4, 6) + .04 * t(1, 7))[..., None] * (.80 + .22 * (H / H.max()))[..., None]; rock = rock * (1 - .55 * crack)[..., None]; q = np.clip((t(18, 8) * .8 + t(5, 9) * .4 - .30) * 2.4, 0, 1) * (1 - .6 * low); green = np.array((60., 98, 46)) * (1 + .18 * t(1.1, 10) + .16 * t(.5, 11))[..., None]; H = H + q * (.22 + .10 * t(.6, 11)); c = rock * (1 - .34 * low)[..., None] * (1 - .85 * q[..., None]) + green * .85 * q[..., None]; return _bake(name, c, H, px, .66, .9)
    return own(P, name, make)
def moss_mat(P):
    """I: a soft carpet of moss with round stepping stones in it"""
    name = "cave_moss"
    def make():
        S, px = 128, 8; g = np.random.default_rng(91); q = (np.arange(S * px) + .5) / px; X, Y = np.meshgrid(q, q); t = tilenoise(X, Y, S); H = .7 + .30 * t(9, 1) + .18 * t(2.2, 2) + .16 * t(.7, 3); K = np.zeros(X.shape); T = np.ones(X.shape); L = []
        for lo, hi, n in ((6.5, 9.0, 500), (4.2, 6.0, 500), (2.0, 3.2, 260)):
            for _ in range(n):
                r = g.uniform(lo, hi); x, y = g.uniform(0, S, 2)
                if all(math.hypot((x - u + S / 2) % S - S / 2, (y - v + S / 2) % S - S / 2) > (r + w) * 1.10 + 1.2 for u, v, w in L): L.append((x, y, r))
        for x, y, r in L: dx = (X - x + S / 2) % S - S / 2; dy = (Y - y + S / 2) % S - S / 2; an = np.arctan2(dy, dx); f = g.uniform(0, tau, 3); d = np.hypot(dx, dy) - r * (1 + .07 * np.sin(2 * an + f[0]) + .05 * np.sin(3 * an + f[1]) + .02 * np.sin(5 * an + f[2])); k = _smooth(-d, -.2, 1.5); K = np.maximum(K, k); T = np.where(d < .5, g.uniform(.92, 1.10), T)
        SH = K * 1.75 + K * (.10 * t(4, 5) + .04 * t(1, 6)); m = np.clip((SH - H + .25) * 2.5, 0, 1); HH = np.maximum(SH, H); rock = np.array((88., 114, 108)) * (T * (1 + .10 * t(7, 7) + .06 * t(1.8, 8)) * (.72 + .33 * K))[..., None]; green = np.array((56., 94, 46)) * (.80 + .22 * t(8, 9) + .22 * t(1.0, 3) + .22 * t(.5, 10))[..., None]; ao = np.clip(1 - .55 * np.clip(_blur(HH, px, 1.0) - HH, 0, 2), .3, 1); return _bake(name, (rock * m[..., None] + green * (1 - m[..., None])) * ao[..., None], HH, px, .82, .9)
    return own(P, name, make)
def course_mat(P):
    """faces of blocks and steps: large rounded blocks, ONE course to a step of the height map (16), so the height of a jump can be read"""
    name = "cave_course"
    def make():
        S, px = 64, 14; g = np.random.default_rng(33); q = (np.arange(S * px) + .5) / px; X, Y = np.meshgrid(q, q); t = tilenoise(X, Y, S); E = np.zeros(X.shape); T = np.ones(X.shape); Xw = X + .55 * t(5, 1); Yw = Y + .40 * t(5, 2)
        for row in range(4):
            cut = [0.0]; off = g.uniform(0, 14)
            while S - cut[-1] > 24: cut.append(cut[-1] + g.uniform(12.5, 20))
            cut += [cut[-1] + (S - cut[-1]) / 2] if S - cut[-1] > 21 else []; cut.append(float(S))
            for a, b in zip(cut, cut[1:]):
                m, w = (a + b) / 2 + off, (b - a) / 2; dx = np.abs((Xw - m + S / 2) % S - S / 2); dy = np.abs((Yw - (16 * row + 8) + S / 2) % S - S / 2); r = 3.6; qx, qy = np.maximum(dx - (w - .35 - r), 0), np.maximum(dy - (7.65 - r), 0); d = r - np.hypot(qx, qy); d = np.where((dx < w + 1) & (dy < 9), d, -9); k = d > E; E = np.where(k, d, E); T = np.where(k, g.uniform(.90, 1.08), T)
        H = (_smooth(E, 0, 3.6) ** .75) * 2.1 + _smooth(E, .5, 2) * (.22 * t(7, 3) + .08 * t(2, 4) + .03 * t(.7, 5)); ao = np.clip(1 - .6 * np.clip(_blur(H, px, 1.0) - H, 0, 2), .2, 1); c = np.array((112., 138, 138)) * (T * (1 + .10 * t(10, 6) + .06 * t(2.4, 7)) * (.62 + .42 * np.clip(H / 2.1, 0, 1)) * ao)[..., None]
        u = np.clip((t(9, 8) * .7 + t(3, 9) * .4 - .28) * 2.2, 0, 1) * _smooth(2.6 - E, 0, 2.4); u = np.maximum(u, _smooth(.7 - E, 0, .7) * .55); c = c * (1 - u[..., None]) + np.array((50., 84, 42)) * (1 + .2 * t(.6, 10))[..., None] * u[..., None]; return _bake(name, c, H, px, .62, .85)
    return own(P, name, make)
ROCKTONE = (74., 100, 92); MOSSTONE = (58., 96, 44)
def crag_mat(P):
    """faces of blocks and stairs of the SAME rock as the floor (user 2026-12-24: 'die Waende und Treppe ... das passt nicht zusammen': the straight courses are gone): fitted natural stones, wider than high, bulging, moss in the joints"""
    name = "cave_crag"
    def make():
        S, px = 128, 10; g = np.random.default_rng(45); q = (np.arange(S * px) + .5) / px; X, Y = np.meshgrid(q, q); t = tilenoise(X, Y, S); nx, ny = 8, 11; p = np.array([((i + .5 * (j % 2) + .5 + g.uniform(-.30, .30)) * S / nx % S, (j + .5 + g.uniform(-.26, .26)) * S / ny % S) for j in range(ny) for i in range(nx)]); Xw = X + 1.5 * t(9, 21) + .5 * t(3, 22); Yw = Y + 1.2 * t(9, 23) + .5 * t(3, 24); A = 1.32
        DX = np.stack([(Xw - u + S / 2) % S - S / 2 for u, v in p]); DY = np.stack([((Yw - v + S / 2) % S - S / 2) * A for u, v in p]); W = (DX ** 2 + DY ** 2).argmin(0); ax = np.take_along_axis(DX, W[None], 0)[0]; ay = np.take_along_axis(DY, W[None], 0)[0]; E = np.full(X.shape, 1e9)
        for k in range(len(p)): bx, by = DX[k], DY[k]; L = np.hypot(ax - bx, ay - by); E = np.minimum(E, np.where(L > .01, ((bx * bx + by * by) - (ax * ax + ay * ay)) / (2 * np.maximum(L, .01)), 1e9))
        out = g.uniform(.0, .7, len(p))[W]; tone = g.uniform(.90, 1.09, len(p))[W]; H = (_smooth(E, .15, 3.4) ** .8) * (1.7 + out) + _smooth(E, 1, 7) * .7 + _smooth(E, .5, 3) * (.30 * t(6, 1) + .12 * t(2.4, 2) + .04 * t(.8, 3)); H = np.maximum(H, 0); ao = np.clip(1 - .55 * np.clip(_blur(H, px, 1.3) - H, 0, 2.4), .18, 1)
        c = np.array(ROCKTONE) * .92 * (tone * (1 + .10 * t(14, 5) + .07 * t(3.2, 6) + .04 * t(.8, 7)) * (.80 + .28 * np.clip(H / 2.9, 0, 1)))[..., None]; u = np.clip((t(11, 8) * .7 + t(4, 9) * .5 - .22) * 2.0, 0, 1) * _smooth(4.5 - E, 0, 4.2); u = np.maximum(u, _smooth(1.2 - E, 0, 1.0) * np.clip(.55 + .6 * t(7, 10), 0, 1)); gr = np.array(MOSSTONE) * (1 + .20 * t(1.0, 11) + .18 * t(.45, 12))[..., None]; H = H + u * (.35 + .15 * t(.5, 12)); c = c * (1 - u[..., None]) + gr * u[..., None]; return _bake(name, c * ao[..., None], H, px, .78, .9)
    return own(P, name, make)
def bare_mat(P, k=0):
    """single stones (edges, boulders of the wall): the rock of the floor without joints, k = a little lighter / darker, moss in patches"""
    k %= 6; name = "cave_bare_%d" % k      # 0 .. 3 boulders of the outer walls (mossy), 4 5 worn pale edges of steps: they must be seen at once when he jumps
    def make():
        S, px = 32, 12; q = (np.arange(S * px) + .5) / px; X, Y = np.meshgrid(q, q); t = tilenoise(X, Y, S); c = np.array(ROCKTONE) * (.98, .88, 1.06, .93, 1.36, 1.24)[k] * (1 + .11 * t(8, 1 + 9 * k) + .08 * t(3.2, 2 + 9 * k) + .05 * t(.8, 3))[..., None]; u = np.clip((t(8, 4 + 9 * k) * .7 + t(2.7, 5 + 9 * k) * .5 - (-.02, .10, .20, -.30, .75, .55)[k]) * 2.2, 0, 1); gr = np.array(MOSSTONE) * (1 + .20 * t(1.0, 11) + .16 * t(.5, 12))[..., None]; c = c * (1 - .9 * u[..., None]) + gr * .9 * u[..., None]; return material(name, c, .8, normal=(.30 * t(3.2, 2 + 9 * k) + .10 * t(.8, 3) + u * (.25 + .15 * t(.5, 12))) * px * .5)
    return own(P, name, make)
OWN = {"G": plates_mat, "H": rock_mat, "I": moss_mat}
def floor_mat(P):
    if STONE in OWN: return OWN[STONE](P)
    if STONE == "E": return cobble_mat(P, "cave_floor", ((5.2, 6.4, 3000), (3.6, 4.8, 5000), (2.0, 3.0, 9000), (1.0, 1.6, 9000)), FLOOR, 511, lift=.50)
    if STONE == "F": return cobble_mat(P, "cave_floor", ((1.4, 2.0, 4000),), FLOOR, 512, rows=.38)
    return cobble_mat(P, "cave_floor", ((3.6, 4.6, 4000), (2.6, 3.4, 7000), (1.6, 2.3, 12000), (.9, 1.3, 9000)), FLOOR, 513)
def block_mat(P): return crag_mat(P) if STONE in OWN else cobble_mat(P, "cave_block", ((3.4, 4.2, 4000), (2.4, 3.2, 7000), (1.5, 2.1, 12000), (.9, 1.3, 9000)), BLOCK, 514)
def edge_mat(P, k=0):
    if STONE in OWN: return bare_mat(P, 4 + (k % 4 == 0))
    return plain(P, "cave_edge_%d" % (k % 2), ((132, 156, 164), (122, 148, 152))[k % 2], .55, 0, .14, 440 + k % 2, size=16)
def sheet(P, rects, z, slot=None, scale=64.0):
    if slot is None and STONE in OWN: scale = 128.0
    s = floor_mat(P) if slot is None else slot
    for x0, y0, x1, y1 in rects: P.face([V3((x0, -y1, z)), V3((x1, -y1, z)), V3((x1, -y0, z)), V3((x0, -y0, z))], [(q / scale, w / scale) for q, w in ((x0, -y1), (x1, -y1), (x1, -y0), (x0, -y0))], s)
def along(o, a):
    """offset of the picture for a face that begins at o and runs in direction a: faces in one plane go on into each other.  Before, every step of a stair had a strip of its own on its side (178, user 2027-01-01)"""
    return round(o[0] * math.cos(a) + o[1] * math.sin(a) + 37.0 * (o[0] * math.sin(a) - o[1] * math.cos(a))) % 1024
def stone_face(P, M, L, z0, z1, u_off=0.0):
    """upright face of a block L long, front y = 0 of M"""
    P.face([M @ V3(q) for q in ((0, 0, z0), (L, 0, z0), (L, 0, z1), (0, 0, z1))], [((u_off + u) / (128 if STONE in OWN else 64), v / (128 if STONE in OWN else 64)) for u, v in ((0, z0), (L, z0), (L, z1), (0, z1))], block_mat(P))
def rim(P, a, b, z, seed=0, golden=False):
    """edge of a step: a row of single rounded stones (golden = bars of gold let into it); a -> b with the drop on the right"""
    a, b = V3(a), V3(b); d = (b - a).normalized(); n = V3((d.y, -d.x, 0)); L = (b - a).length; g = np.random.default_rng(int(abs(a.x * 7 + a.y * 13 + z * 3 + seed)) % 99991); s = block_mat(P); x = 0.0; M = Matrix(((d.x, -n.x, 0, a.x), (d.y, -n.y, 0, a.y), (0, 0, 1, z), (0, 0, 0, 1)))
    while x < L - .5:
        w = min(L - x, g.uniform(8.0, 14.0) if STONE in OWN else g.uniform(3.8, 5.8)); w = L - x if L - x - w < (5.0 if STONE in OWN else 2.4) else w
        if STONE in OWN: h = g.uniform(3.6, 5.6); y1 = g.uniform(4.6, 7.4); P.box(x + .25, x + w - .25, -1.3 + g.uniform(-.35, .3), y1, -h, .32 + g.uniform(-.16, .14), 1.7, edge_mat(P, int(g.integers(4))), "x", 32, off=(g.random(), g.random()), M=M @ Matrix.Rotation(g.uniform(-.035, .035), 4, "Z")); x += w; continue
        P.blob(M @ V3((x + w / 2, 1.5 + g.uniform(-.2, .2), -1.35)), 1.0, edge_mat(P, int(g.integers(3) == 0)), (abs(d.x) * w * .54 + abs(d.y) * 2.3, abs(d.y) * w * .54 + abs(d.x) * 2.3, 1.85 + g.uniform(-.15, .2)), 10, 6, .10); x += w
    if golden:
        m = max(1, round(L / 8)); q = L / m; au = gold(P)
        for i in range(m): P.box(q * i + .9, q * (i + 1) - .9, .3, 2.3, -.2, 1.5, .55, au, "x", 16, M=M); 
CURB = 5.0
def rim_drawn(P, M, L, z, light_at, e0=0.0, e1=0.0, seed=0):
    """edge of a step in the waterfall shrine: kerb stones let into the ground, flush with it, their outer edge rounded, a little over the wall below (user 2027-01-02: loose stones and bars laid on top 'wirken so aufgesetzt, integriert sich in 3D nicht gut').
    Where the drawing has its bright line (light_at(i) = field i of the edge) the kerb is only a paler, trodden stone; no metal: 'ich wuesste nicht, warum im simplen Schrein Gold im Boden sein sollte'.  M = the edge (drop on its front side); e0, e1 = so much further at the ends, round an inner corner"""
    def stone(name, col, moss, k):
        def make():
            S = 64; p = Paint(S, S, col, 8, .0, k); t = tilenoise(p.x, p.y, S); p.c *= (1 + .13 * t(11, 1) + .10 * t(3.2, 2) + .06 * t(.9, 3))[..., None]; m = np.clip(t(8, 4) * 1.3 + .5 * t(2.4, 5) - .25, 0, 1)[..., None] * moss; p.c = p.c * (1 - m) + np.array((46, 82, 50.)) * m
            return G.material(name, np.clip(p.c, 0, 255), .85, normal=.5 * t(3.2, 2) + .35 * t(.9, 3))
        return own(P, name, make)
    g = np.random.default_rng(int(abs(M.translation.x * 7 + M.translation.y * 13 + z * 3 + seed)) % 99991); k = stone("cave_kerb", (84, 108, 101), .5, 447); pale = stone("cave_kerb_pale", (124, 134, 112), .35, 448); T = M @ Matrix.Translation((0, 0, z + (.07 if abs((M.to_3x3() @ V3((1, 0, 0))).y) > .5 else 0))); n = int(round(L / 16))      # at the corners one of the two lies on top, else they flicker
    for i in range(n):
        if light_at(i) is None: continue
        x0, x1 = 16.0 * i - (e0 if i == 0 else 0), 16.0 * i + 16 + (e1 if i == n - 1 else 0); cut = 16 * i + 8 + g.uniform(-1.5, 1.5)
        for a_, b_ in ((x0, cut), (cut, x1)): P.box(a_ + .06, b_ - .06, -.7, CURB, -3.6, .32, .55, pale if light_at(i) else k, "x", 64, off=(g.random(), g.random()), M=T)
def kerb(P, M, n, z, L, light, exits=()):
    """the kerb of a whole edge n long: L = the cells of this height, light = the edges with the bright line of the drawing {(x, y, side)}; no kerb across a door (exits of the room)"""
    door = {(*c, e["side"]) for e in exits if not e.get("pad") for c in map(tuple, e["cells"])}
    R = M.to_3x3(); cell = lambda p: (int(p.x // 16), int(-p.y // 16)); q = R @ V3((0, -1, 0)); side = "E" if q.x > .5 else "W" if q.x < -.5 else "N" if q.y > .5 else "S"; o = R @ V3((0, 8, 0))
    def inner(end): t = M @ V3((n + 8 if end else -8, 0, 0)); return cell(t + o) in L and cell(t - o) in L      # the edge turns round an inner corner here: the ground goes on straight ahead and beside that
    at = lambda i: (*cell(M @ V3((16 * i + 8, 8, 0))), side); rim_drawn(P, M, n, z, lambda i: None if at(i) in door else at(i) in light, *(CURB if inner(k) else 0.0 for k in (0, 1)))
def rock_block(P, x0, y0, x1, y1, z0, z1, golden=False, sides="NESW", top=True):
    """block of the small stones: walls with the picture of round stones, single stones along the upper edge"""
    s = block_mat(P); C = {"S": ((x0, -y1), (x1, -y1)), "E": ((x1, -y1), (x1, -y0)), "N": ((x1, -y0), (x0, -y0)), "W": ((x0, -y0), (x0, -y1))}
    for k in sides:
        a, b = V3((*C[k][0], 0)), V3((*C[k][1], 0)); L = (b - a).length; o = {"S": x0, "E": -y1, "N": -x1, "W": y0}[k]; d = (b - a) / L; nn = V3((d.y, -d.x, 0))
        stone_face(P, Matrix(((d.x, -nn.x, 0, a.x), (d.y, -nn.y, 0, a.y), (0, 0, 1, 0), (0, 0, 0, 1))), L, z0, z1, o % 1024); rim(P, a, b, z1, golden=golden)
    if top: sheet(P, [(x0 + .5, y0 + .5, x1 - .5, y1 - .5)], z1 + .05)
def steps(P, x0, y0, n, width=32.0, rise=16.0, run=16.0, z0=0.0, up="W"):
    """stairs of blocks: each step a block from the floor up; up = side they climb to (x)"""
    for k in range(n): a = x0 + run * k if up == "E" else x0 + run * (n - 1 - k); rock_block(P, a, y0, a + run, y0 + width, z0, z0 + rise * (k + 1), sides="NSEW"[0:2] + ("W" if up == "E" else "E") + (("E" if up == "E" else "W") if k == n - 1 else ""))
def candle(P, x, z, M=I):
    """yellow candle in its own melted wax, on the ledge of the wall (candle_ledge); returns the place of the flame"""
    w = plain(P, "candle_wax", (250, 214, 92), .5, 0, .05, 421, ((255, 190, 60), .8)); T = M @ Matrix.Translation((x, -5.6, z))
    P.lathe((0, 0, 0), [(3.0, -.25), (2.9, .15), (2.3, .5), (1.8, .75), (1.62, 1.6), (1.45, 5.6), (1.6, 6.4), (1.2, 6.9), (.7, 6.5), (.02, 6.4)], w, 16, M=T, wob=lambda a, q: .10 * math.sin(3 * a + q) + (.14 * math.sin(5 * a + 1) if q < .6 else 0)); P.tube([T @ V3((0, 0, 6.4)), T @ V3((.1, 0, 7.6))], .2, void(P), 5)
    for a, h in ((.7, 3.0), (2.6, 4.0), (4.4, 2.2)): P.blob(T @ V3((1.55 * math.cos(a), 1.55 * math.sin(a), h)), .55, w, (1, 1, 2.0), 7, 5)
    for a, r, l in ((4.1, 2.7, 2.1), (5.2, 2.8, 1.3)): P.blob(T @ V3((r * math.cos(a), r * math.sin(a), -.35)), .5, w, (1, 1, l), 7, 5)      # a few drops ran on over the stone
    return T @ V3((0, 0, 7.6))
def candle_ledge(P, x, z, M=I):
    """the stone under a wall candle: one of the boulders stands out further and is flat on top, the wall behind it is whole (user 2027-01-02: 'die sitzen noch nicht gut, und warum ist ein Loch dahinter?'; in the drawing it stands on the boulder below it)"""
    def make(): p = Paint(16, 16, (52, 104, 70), 14, .0, 404); t = tilenoise(p.x, p.y, 16); p.c *= (1 + .16 * t(5.3, 1) + .12 * t(1.6, 2))[..., None]; return material("cave_ledge", p.c, .9, normal=.5 * t(1.6, 2))
    s = own(P, "cave_ledge", make); g = np.random.default_rng(int(abs(x * 31 + z * 7 + M.translation.x + M.translation.y)) % 99991); ph = g.uniform(0, tau, 3); n = 22; k = g.uniform(.92, 1.10); rows, uv = [], []
    for r, h in ((.05, -13.5), (3.4, -12.6), (6.4, -10.2), (8.4, -6.6), (9.2, -3.2), (8.9, -1.2), (7.9, -.25), (5.4, 0.0), (.05, .12)):
        row, tu = [], []
        for j in range(n + 1):
            a = tau * j / n; q = r * k * (1 + .07 * math.sin(2 * a + ph[0]) + .05 * math.sin(3 * a + ph[1]) + .03 * math.sin(7 * a + ph[2])); px_, py_ = q * math.cos(a), -2.2 + q * .86 * math.sin(a); row.append(M @ V3((x + px_, py_, z - .1 + h + (.25 * math.sin(a * 2 + ph[1]) if h < -1 else 0)))); tu.append((a * 8 / 16, h / 16) if h < -.3 else (px_ / 16, py_ / 16))
        rows.append(row); uv.append(tu)
    P.grid(rows, uv, s)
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
