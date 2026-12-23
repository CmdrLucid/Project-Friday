"""townkit.py - shared parts of the towns Mercator / Verla / Ryuma and of the lighthouse (remake/recipes/sun_lantern.py, town_houses.py, big_things.py).
part(P, M): everything built inside the block is moved by the matrix M.   lamp(P, broken): the lantern of the lighthouse in the scale of room 627.   sun_stone(P)."""
import math
import numpy as np
import bpy
from contextlib import contextmanager
from mathutils import Vector, Matrix
from gameprop import Paint, smooth_path
from joinery import plain, own, gold
V3 = Vector; tau = math.tau

@contextmanager
def part(P, M):
    i = len(P.v); yield
    P.v[i:] = [tuple(M @ V3(v)) for v in P.v[i:]]

def alpha_material(name, rgb, a, rough=0.08, glow=None):
    """picture with transparency (h x w x 3 in 0..255 and h x w in 0..1), seen from both sides"""
    h, w = a.shape; img = bpy.data.images.new(name, w, h, alpha=True); px = np.ones((h, w, 4), np.float32); px[:, :, :3] = np.clip(rgb / 255.0, 0, 1); px[:, :, 3] = a; img.pixels.foreach_set(px.ravel()); img.pack()
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_backface_culling = False; t = m.node_tree; b = t.nodes["Principled BSDF"]; x = t.nodes.new("ShaderNodeTexImage"); x.image = img
    t.links.new(x.outputs[0], b.inputs["Base Color"]); t.links.new(x.outputs[1], b.inputs["Alpha"]); b.inputs["Roughness"].default_value = rough
    if glow: b.inputs["Emission Color"].default_value = tuple(q / 255 for q in glow[0]) + (1,); b.inputs["Emission Strength"].default_value = glow[1]
    return m

# ---- the Sun Stone (item $1E): a cluster of amber crystals, white where the light falls on a face ------------------------------------------------------
def _crystal(P, base, d, r, h, slots, seed, sides=6, tip=0.34):
    """a six sided crystal: shaft that widens a little, then a skew point; its faces take the light and the dark slot in turn"""
    g = np.random.default_rng(seed); d = V3(d).normalized(); a = d.orthogonal().normalized(); b = d.cross(a); base = V3(base); o = g.uniform(0, tau); rad = [r * g.uniform(0.86, 1.10) for _ in range(sides)]
    ring = lambda q, k: [base + d * q + (a * math.cos(o + tau * i / sides) + b * math.sin(o + tau * i / sides)) * rad[i] * k for i in range(sides)]
    A = ring(0, 0.62); B = ring(h * (1 - tip), 1.0); B = [p + d * g.uniform(-0.06, 0.06) * h for p in B]; T = base + d * h + (a * g.uniform(-0.2, 0.2) + b * g.uniform(-0.2, 0.2)) * r
    for i in range(sides):
        j = (i + 1) % sides; s = slots[(i * 2 + seed) % 3 if i % 2 else 0]
        P.face([A[i], A[j], B[j], B[i]], [(i / 6, 0), ((i + 1) / 6, 0), ((i + 1) / 6, .7), (i / 6, .7)], s); s = slots[(i + seed) % 3]; P.face([B[i], B[j], T], [(i / 6, .7), ((i + 1) / 6, .7), ((i + .5) / 6, 1)], s)
        e = (B[i] - T) * 0.0; P.tube([B[i] + e, T], [0.075, 0.03], slots[2], 4, caps=False)
def sun_stone(P):
    """20 high, 19 wide as on the sprite (27 x 27 pixels): three tall points, round them a crown of short ones leaning outwards"""
    c = [plain(P, "sun_amber", (214, 104, 20), 0.12, 0, 0.12, 71, ((255, 84, 4), 0.22)), plain(P, "sun_gold", (240, 150, 60), 0.10, 0, 0.10, 72, ((255, 120, 16), 0.25)), plain(P, "sun_white", (255, 226, 176), 0.08, 0, 0.04, 73, ((255, 180, 80), 0.28))]
    P.blob((0, 0, 4.2), 5.6, c[0], (1.1, 1.1, 0.72), 12, 8, 0.10)
    for k, (x, y, h, r, lx, ly) in enumerate(((0.4, 0.3, 17.0, 3.7, 0.02, 0.0), (-3.4, -1.0, 14.0, 3.1, -0.26, -0.06), (3.6, 0.6, 12.8, 2.8, 0.26, 0.04), (0.2, 3.6, 13.0, 2.9, 0.0, 0.28), (0.6, -3.4, 11.5, 2.8, 0.05, -0.34))): _crystal(P, (x, y, 3.0), (lx, ly, 1), r, h, c, k)
    for k in range(9): a = tau * k / 9 + 0.2; d = V3((math.cos(a), math.sin(a), 0.42 + 0.34 * (k % 2))); _crystal(P, (3.2 * d.x, 3.2 * d.y, 2.9 + 0.5 * (k % 3)), d, 1.9 + 0.35 * (k % 3), 6.8 + 1.0 * ((k * 2) % 3), c, 11 + k)
    for k in range(6): a = tau * k / 6 + 0.5; d = V3((math.cos(a), math.sin(a), -0.30)); _crystal(P, (2.6 * d.x, 2.6 * d.y, 3.4), d, 1.7, 5.6 + (k % 2), c, 31 + k)

# ---- the lantern of the lighthouse (rooms 627 / 628): ONE big glass cylinder r 29.5 on a blue bowl with four golden scroll feet; the drawing of 627 hides its middle behind the front post ---------------
R_GLASS, Z_TOP = 29.5, 141.0
def glass(P):
    def make():          # clear glass with upright white reflections, a rusty red line at both edges of each reflection (as drawn)
        n = 256; v, u = np.mgrid[0:n, 0:n] / n; c = np.ones((n, n, 3)) * np.array([206., 226., 232.]); a = np.full((n, n), 0.13)
        for x, w, s in ((0.10, 0.045, 0.62), (0.19, 0.014, 0.50), (0.43, 0.030, 0.50), (0.60, 0.050, 0.66), (0.70, 0.012, 0.45), (0.90, 0.028, 0.50)): k = np.clip(1 - np.abs(u - x) / w, 0, 1) ** 0.6 * s; a = np.maximum(a, k); c = c * (1 - k[..., None]) + np.array([250., 252., 252.]) * k[..., None]
        return alpha_material("lantern_glass", c, a, 0.05)
    return own(P, "lantern_glass", make)
def lamp(P, broken=False, seg=48, free=None):
    g = glass(P); au = gold(P); bl = plain(P, "lamp_blue", (34, 92, 156), 0.12, 0.1, 0.06, 74); dk = plain(P, "lamp_lens", (18, 44, 84), 0.05, 0, 0.05, 75); wt = plain(P, "lamp_white", (236, 240, 240), 0.10, 0, 0.03, 76); rs = plain(P, "lamp_rust", (150, 52, 18), 0.4, 0.2, 0.12, 77); gr = plain(P, "lamp_green", (30, 128, 66), 0.35, 0.1, 0.1, 78)
    # bowl: blue porcelain with a white rim, golden ring; inside the lens that carries the stone
    P.lathe((0, 0, 0), [(6.5, 5.0), (13, 6.2), (21, 9.6), (27, 14.0), (30.2, 19.0)], bl, seg); P.lathe((0, 0, 0), [(30.2, 18.6), (31.4, 19.2), (31.4, 21.0), (30.4, 21.6), (28.6, 21.4), (28.2, 20.0)], wt, seg); P.lathe((0, 0, 0), [(28.4, 20.6), (22, 17.4), (15.6, 16.4)], bl, seg)
    P.lathe((0, 0, 0), [(16.4, 15.8), (17.4, 17.0), (16.6, 18.4), (15.0, 18.6)], rs, 40); P.lathe((0, 0, 0), [(15.4, 17.6), (13.4, 21.2), (9.6, 23.8), (5.0, 25.2), (0.02, 25.6)], dk, 36); P.lathe((0, 0, 0), [(6.6, 0.4), (8.4, 1.4), (8.0, 3.6), (5.6, 5.2)], au, 28)
    for k in range(4):   # scroll feet in the corners, a green tendril between them
        M = Matrix.Rotation(tau * k / 4 + math.pi / 4, 4, "Z")
        with part(P, M):
            P.tube(smooth_path([V3((17, 0, 9.5)), V3((25, 0, 8.6)), V3((31, 0, 11.8)), V3((36, 0, 11.0)), V3((38.6, 0, 6.0)), V3((40.6, 0, 1.9)), V3((44.4, 0, 1.7)), V3((45.6, 0, 5.0)), V3((43.4, 0, 7.0)), V3((41.6, 0, 5.4))], 4), [2.0 + 0.9 * math.sin(math.pi * min(1, i / 22)) if i < 23 else 2.0 - 0.06 * (i - 22) for i in range(37)], au, 10)
            P.blob((41.7, 0, 5.2), 1.7, au, n=12, m=8)
        with part(P, M @ Matrix.Rotation(tau / 8, 4, "Z")): P.tube(smooth_path([V3((28.0, -13.5, 9.0)), V3((27.8, -7, 6.6)), V3((28.6, 0, 7.8)), V3((27.8, 7, 6.6)), V3((28.0, 13.5, 9.0))], 5), 0.85, gr, 7)
    ring = lambda z, k=1.0: [V3((R_GLASS * k * math.cos(tau * i / seg), R_GLASS * k * math.sin(tau * i / seg), z)) for i in range(seg + 1)]
    P.lathe((0, 0, 0), [(28.2, Z_TOP + 0.5), (28.2, Z_TOP - 3.6), (31.0, Z_TOP - 4.0), (31.6, Z_TOP - 2.0), (31.2, Z_TOP + 0.5)], au, seg)      # the ring that holds the glass under the roof
    if not broken:
        zs = [20.5, 50, 80, 110, Z_TOP - 3]; P.grid([ring(z) for z in zs], [[(3 * i / seg, k / 4) for i in range(seg + 1)] for k in range(5)], g); return
    r = np.random.default_rng(628)       # rests: long splinters round the bowl, shorter ones hanging from the ring; every splinter one upright piece
    def splinters(z0, up, lo, hi, n, seed):
        q = np.random.default_rng(seed); cut = np.sort(np.concatenate([(np.arange(n) + q.uniform(-0.28, 0.28, n)) / n])); cut = np.append(cut, cut[0] + 1)
        for a, b in zip(cut, cut[1:]):
            h = q.uniform(lo, hi) * (1 if q.random() > 0.22 else 0.45); m = 4; tip = q.uniform(0.2, 0.8); f = lambda t: h * (0.34 + 0.66 * (t / tip if t < tip else (1 - t) / (1 - tip))) ; A = []; B = []; E = []
            for i in range(m + 1): t = i / m; w = tau * (a + (b - a) * t); A.append(V3((R_GLASS * math.cos(w), R_GLASS * math.sin(w), z0)))
            ts = sorted(set([i / m for i in range(m + 1)] + [tip])); lo_ = [V3((R_GLASS * math.cos(tau * (a + (b - a) * t)), R_GLASS * math.sin(tau * (a + (b - a) * t)), z0)) for t in ts]; hi_ = [p + V3((0, 0, up * f(t))) for p, t in zip(lo_, ts)]
            u = [3 * (a + (b - a) * t) for t in ts]; P.grid([lo_, hi_] if up > 0 else [hi_, lo_], [[(x, 0) for x in u], [(x, f(t) / 60) for x, t in zip(u, ts)]], g); P.tube(hi_, 0.32, wt, 5)      # the broken edge shines
    splinters(20.5, 1, 14, 34, 17, 5); splinters(Z_TOP - 3.4, -1, 8, 24, 15, 9)
    for k in range(16):      # splinters in the bowl and on the floor
        a = r.uniform(0, tau); d = r.uniform(18, 27) if k < 6 else r.uniform(46, 66); z = 20.4 if k < 6 else 0.35; q = V3((d * math.cos(a), d * math.sin(a), z)); s = r.uniform(1.6, 3.6)
        if free and not free(q.x, q.y): continue
        w = r.uniform(0, tau); T = [q + V3((s * math.cos(w + t), s * math.sin(w + t) * 0.6, 0.25 * i)) for i, t in enumerate((0, 2.3, 4.2))]; P.face(T, [(.1, 0), (.12, .1), (.08, .1)], wt)
def glow(P, z0=30.0, z1=136.0):
    """the light of the stone standing in the glass (the orange column of the drawing): soft, no hard edge"""
    def make():
        n = 64; v, u = np.mgrid[0:n, 0:n] / n; a = 0.30 * (1 - v) ** 0.9; return alpha_material("sun_glow", np.ones((n, n, 3)) * np.array([255., 120., 24.]), a, 1.0, ((255, 88, 6), 0.7))
    s = own(P, "sun_glow", make); P.lathe((0, 0, 0), [(8.0, z0), (10.5, z0 + 20), (11.5, z0 + 60), (12.0, z1)], s, 24)

# ---- tiled roofs --------------------------------------------------------------------------------------------------------------------------------------
def tile_map(name, col, joint, seed=1, n=512, cols=8, rows=4, light=None):
    """one picture = `cols` tiles side by side, `rows` courses; round lower edges, every tile its own tone, with relief.  16 units per picture"""
    r = np.random.default_rng(seed); y, x = (np.mgrid[0:n, 0:n] + 0.5) / n; v = y * rows; j = v.astype(int); v = v - j; u = (x * cols + (j % 2) * 0.5) % cols; i = u.astype(int); u = u - i - 0.5; tone = r.uniform(0.80, 1.16, (rows, cols))[j % rows, i % cols]
    low = 0.10 + 0.24 * (np.abs(u) * 2) ** 2.6; over = v < low; e = np.clip((v - low) / 0.10, 0, 1); side = np.clip((0.5 - np.abs(u)) / 0.07, 0, 1); lift = np.where(over, 0.12, (0.45 + 0.55 * (1 - v)) * np.minimum(1, side + 0.25)) * np.where(over, 1, np.minimum(1, e + 0.3))
    k = np.where(over, 0.0, np.minimum(e, side)); c = np.array(joint, float) * (1 - k[..., None]) + np.array(col, float) * (tone * (1.06 - 0.24 * v))[..., None] * k[..., None]
    hi = np.where(over, 0, np.exp(-((v - low - 0.13) / 0.05) ** 2)) * side * 0.30; c = c * (1 - hi[..., None]) + np.array(light or [min(255, q * 1.45 + 22) for q in col], float) * hi[..., None]; c *= (1 + r.normal(0, 0.022, c.shape[:2]))[..., None]
    from gameprop import material
    return material(name, c, 0.82, normal=lift * 7.0)
def _outline(rects):
    """outline(s) of a union of axis parallel rectangles, counter-clockwise, corners only"""
    xs = sorted({r[k] for r in rects for k in (0, 2)}); ys = sorted({r[k] for r in rects for k in (1, 3)}); on = lambda x, y: any(r[0] < x < r[2] and r[1] < y < r[3] for r in rects); E = {}
    C = {(i, j): on((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2) for i in range(len(xs) - 1) for j in range(len(ys) - 1)}; g = lambda i, j: C.get((i, j), False)
    for (i, j), v in C.items():
        if not v: continue
        a, b, c, d = (xs[i], ys[j]), (xs[i + 1], ys[j]), (xs[i + 1], ys[j + 1]), (xs[i], ys[j + 1])
        if not g(i, j - 1): E.setdefault(a, []).append(b)
        if not g(i + 1, j): E.setdefault(b, []).append(c)
        if not g(i, j + 1): E.setdefault(c, []).append(d)
        if not g(i - 1, j): E.setdefault(d, []).append(a)
    L = []
    while E:
        s = next(iter(E)); p = s; loop = []
        while True:
            q = E[p].pop()
            if not E[p]: del E[p]
            loop.append(p); p = q
            if p == s: break
        L.append([loop[k] for k in range(len(loop)) if (loop[k][0] - loop[k - 1][0]) * (loop[(k + 1) % len(loop)][1] - loop[k][1]) - (loop[k][1] - loop[k - 1][1]) * (loop[(k + 1) % len(loop)][0] - loop[k][0])])
    return L
def courses(P, wings, z0, z1, inset, slot, n=8, cap=None, step=0.8, ridge=0.9, scale=16.0):
    """roof over the union of `wings` (x0, y0, x1, y1): n courses of tiles, each one a step; every course is the outline of all wings shrunken by the same amount, so L shapes and rows of houses get
    proper valleys.  inset = how far in the top lies.  cap = slot of the round ridge tiles on the hips.  -> the rectangles of the flat top"""
    S = lambda q: [w for w in ((a + q, b + q, c - q, d - q) for a, b, c, d in wings) if w[2] - w[0] > 1e-3 and w[3] - w[1] > 1e-3]; h = (z1 - z0) / n; d = inset / n; sl = math.hypot(h, d); hips = []
    for k in range(n):
        za, zb = z0 + h * k, z0 + h * (k + 1)
        for loop in _outline(S(d * k)) if S(d * k) else []:
            m = len(loop)
            nor = [(lambda e: V3((e.y, -e.x, 0)).normalized())(V3(loop[(i + 1) % m]).to_3d() - V3(loop[i]).to_3d()) for i in range(m)]
            mit = [nor[i - 1] + nor[i] for i in range(m)]                      # moving a corner by -t * mit shrinks both walls by t
            for i in range(m):
                a, b = V3(loop[i]).to_3d(), V3(loop[(i + 1) % m]).to_3d(); ma, mb = mit[i], mit[(i + 1) % m]; e = (b - a).normalized(); up = V3((0, 0, 1))
                o = step * 0.45; A0, B0 = a + ma * o + up * za, b + mb * o + up * za; A1, B1 = A0 + up * step, B0 + up * step; A2, B2 = a - ma * d + up * (zb + 0.02), b - mb * d + up * (zb + 0.02)
                if (B2 - A2).dot(e) < -1e-6: mid = (A2 + B2) / 2; A2 = B2 = mid
                t = lambda p: e.dot(p) / scale; v0 = k * 0.25; P.face([A0, B0, B1, A1], [(t(A0), v0), (t(B0), v0), (t(B1), v0 + .03), (t(A1), v0 + .03)], slot)
                Q = [A1, B1, B2, A2] if (A2 - B2).length > 1e-4 else [A1, B1, A2]; U = [(t(A1), v0 + .03), (t(B1), v0 + .03), (t(B2), v0 + .25), (t(A2), v0 + .25)]; P.face(Q, U if len(Q) == 4 else U[:3], slot)
                turn = nor[i - 1].cross(nor[i]).z
                if cap is not None and turn > 0: hips.append((A1, A2))
        if S(d * k): loops = _outline(S(d * k)); zf = za - 0.01
    if cap is not None:
        for a, b in hips: P.tube([a + (a - b) * 0.10 + V3((0, 0, 0.1)), b + V3((0, 0, 0.25))], [ridge * 1.15, ridge * 0.92], cap, 7)
    for a, b, c, e in wings: P.face([V3((a, b, z0)), V3((a, e, z0)), V3((c, e, z0)), V3((c, b, z0))], [(0, 0), (0, .3), (.3, .3), (.3, 0)], P.m("dark"))      # seen from below
    return S(inset)

# ---- walls with openings --------------------------------------------------------------------------------------------------------------------------------
def frame_of(a, b, z0):
    """wall from a to b (x, y; the outside is on the right hand): local x along it, y inwards, z up -> matrix"""
    e = (V3((b[0], b[1], 0)) - V3((a[0], a[1], 0))).normalized(); return Matrix(((e.x, -e.y, 0, a[0]), (e.y, e.x, 0, a[1]), (0, 0, 1, z0), (0, 0, 0, 1)))
def wall(P, L, H, slot, holes=(), deep=1.6, scale=32.0, off=0.0, side=None, zoff=0.0):
    """local wall 0..L, 0..H in the plane y = 0 with rectangular holes (x0, x1, z0, z1), their sides `deep` inwards"""
    xs = sorted({0, L} | {q for h in holes for q in h[:2]}); zs = sorted({0, H} | {q for h in holes for q in h[2:4]}); uv = lambda x, z: ((x + off) / scale, (z + zoff) / scale)
    for a, b in zip(xs, xs[1:]):
        run = None                                                  # as few pieces as possible: whole strips between the holes
        for c, d in zip(zs, zs[1:]):
            full = any(h[0] <= (a + b) / 2 <= h[1] and h[2] <= (c + d) / 2 <= h[3] for h in holes)
            if full:
                if run: P.face([V3((a, 0, run[0])), V3((b, 0, run[0])), V3((b, 0, run[1])), V3((a, 0, run[1]))], [uv(a, run[0]), uv(b, run[0]), uv(b, run[1]), uv(a, run[1])], slot)
                run = None
            else: run = (run[0], d) if run else (c, d)
        if run: P.face([V3((a, 0, run[0])), V3((b, 0, run[0])), V3((b, 0, run[1])), V3((a, 0, run[1]))], [uv(a, run[0]), uv(b, run[0]), uv(b, run[1]), uv(a, run[1])], slot)
    s = slot if side is None else side
    for h in holes:
        if len(h) > 4 and not h[4]: continue                       # a bare hole: the caller builds its sides
        x0, x1, z0, z1 = h[:4]; q = h[4] if len(h) > 4 else deep; C = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        for (a, c), (b, d) in zip(C, C[1:] + C[:1]): P.face([V3((a, 0, c)), V3((b, 0, d)), V3((b, q, d)), V3((a, q, c))], [(0, 0), (.4, 0), (.4, q / 32), (0, q / 32)], s)      # facing into the opening
