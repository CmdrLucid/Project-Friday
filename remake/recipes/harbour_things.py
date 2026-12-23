"""THINGS OF THE MERCATOR HARBOUR (rooms 641 to 644 docks, 493 to 496 pier).   python3 remake/tools/build_asset.py harbour_things [ONLY=Name WIDE=200 TURN=180]
Measured in the light recipes pavilion_641 / crate_shed_641 / pier_496 (footprints, eaves, stacks = collision map); front to -y, +x = east.
Dock_Hut: log hut on stilts, 63.5 x 63.5, origin = middle of the floor (game 751, 559, 17.5; the water lies 9.5 lower, the stilts go on to -20).  Two sides open (south, east), log walls north and west.
Dock_Crate: 16 x 16 x 16, origin on the ground.   Crate_Shed: the wall of crates under the thatched roof, origin = game (864, 336, 16); only faces that can be seen are built.
Pier_Straight: 32 wide, 64 long (along y), one pair of posts in the middle; Pier_Short: 32 long without posts; Pier_End: the platform 48 x 32 with four square board frames (joins at its +y side).
  Deck top z 0, posts down to -24; pieces lie edge to edge every 64 / 32."""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import gameprop as G, homeprops as HP
from gameprop import Paint, material, smooth_path
from homeprops import Piece, tau
from joinery import plain, own, iron
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; objs = []; V3 = Vector; ONLY = os.environ.get("ONLY", "")

# ---- materials: the wood of the harbour is golden with green weathered streaks, the thatch orange gold with pale and rusty stalks ---------------------------------
def dock_map(name, col, green, amount, planks=4, seed=1, n=512, pale=(230, 200, 136)):
    """tileable, grain along v, `planks` boards side by side; green = weathered streaks that lie towards one edge of every board (as drawn)"""
    r = np.random.default_rng(seed); v, u = np.mgrid[0:n, 0:n] / n; b = (u * planks).astype(int); t = u * planks % 1; ph = r.uniform(0, tau, planks)[b]; g = t * 2.1 + 0.10 * np.sin(tau * v + ph) + 0.03 * np.sin(2 * tau * v + 3 * ph)
    s = 1 + 0.07 * np.cos(2 * ph) + 0.06 * np.sin(tau * 1.7 * g + ph) + 0.05 * np.sin(tau * 5 * g + 2 * ph) + 0.03 * np.sin(tau * 12 * g) + 0.035 * np.repeat(r.normal(0, 1, (8, n)), n // 8, 0) + r.normal(0, 0.016, u.shape)
    w = 0.72 + 0.16 * np.sin(tau * v + 2 * ph) + 0.12 * np.sin(tau * 2 * v + 5 * ph); fr = np.repeat(r.normal(0, 1, (4, n)), n // 4, 0) * 0.16
    k = np.clip((np.exp(-((t - 0.30 - 0.03 * np.sin(tau * v + ph)) / 0.16) ** 2) * w + fr * np.exp(-((t - 0.34) / 0.26) ** 2)) * amount, 0, 1)[..., None]
    p = np.clip(np.exp(-((t - 0.72 - 0.03 * np.sin(tau * v + 2 * ph)) / 0.10) ** 2) * w, 0, 1)[..., None] * 0.55
    c = np.array(col, float) * (1 - k) + np.array(green, float) * k; c = c * (1 - p) + np.array(pale, float) * p; return material(name, c * s[..., None], 0.78)
deck = lambda P: own(P, "dock_deck", lambda: dock_map("dock_deck", (190, 140, 66), (104, 122, 50), 0.80, 4, 31))
logw = lambda P: own(P, "dock_log", lambda: dock_map("dock_log", (176, 134, 62), (80, 106, 48), 0.95, 2, 33))
postw = lambda P: own(P, "dock_post", lambda: dock_map("dock_post", (184, 122, 58), (122, 84, 40), 0.6, 2, 35, pale=(222, 182, 122)))
def ends(P):          # sawn end with rings, picture 0..1
    def make():
        p = Paint(8, 8, (206, 158, 82), 24, 0.10, 36); d = np.hypot(p.x - 4.2, p.y - 3.9); p.c *= (1 + 0.10 * np.sin(d * 7 + 0.8 * p.noise(2.0)))[..., None]; p.fill(-(d - 3.5), (120, 80, 36), 0.35, 0.9); return material("dock_end", p.c, 0.9)
    return own(P, "dock_end", make)
def reed(P, k):       # the two straw tones of the Massan roofs (massan_homes.py pigment 'straw'), a little more orange as drawn here
    def make(n=256):
        r = np.random.default_rng(59 + k); v, u = np.mgrid[0:n, 0:n] / n
        def noise(h, w, x=u, y=v):
            g = r.normal(size=(h, w)); i, j = np.floor(y * h).astype(int), np.floor(x * w).astype(int); a, b = y * h - i, x * w - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); return sum(g[(i + p) % h, (j + q) % w] * abs(1 - p - a) * abs(1 - q - b) for p in (0, 1) for q in (0, 1))
        w = (u + .003 * noise(4, 9) + .008 * np.sin(tau * (2 * v + u))) % 1; f = noise(4, 54, w); q = noise(6, 5) * .032 + noise(n, n) * .012 + f * .115 + noise(8, 124, w) * .055 + noise(2, 13, w) * .062; q -= .11 * (np.sin(tau * (w * 57 + noise(3, 13) * .32)) > .86)
        c = np.array(((226, 148, 40), (242, 176, 66), (140, 78, 28))[k], float) * (1 + q)[..., None]; p = np.clip((noise(3, 40, w) - 1.0) * 1.3, 0, 1)[..., None] * 0.55; return material("reed_%d" % k, c * (1 - p) + np.array([246., 224., 164.]) * p, 0.86)
    return own(P, "reed_%d" % k, make)

# ---- parts --------------------------------------------------------------------------------------------------------------------------------------------------------
def log(P, a, b, r, slot, seg=10, r2=None, cap=0.35, vlen=32.0, turn=0.0):
    """round log with sawn ends: rounded rim, rings on the cut"""
    a, b = V3(a), V3(b); d = (b - a).normalized(); r2 = r if r2 is None else r2; u = d.orthogonal().normalized(); w = d.cross(u); E = ends(P); q = P.rng.uniform(0, 1); L = (b - a).length
    ring = lambda c, k: [c + (u * math.cos(tau * i / seg + turn) + w * math.sin(tau * i / seg + turn)) * k for i in range(seg + 1)]
    R = [ring(a, r - cap), ring(a + d * cap, r), ring(b - d * cap, r2), ring(b, r2 - cap)]; P.grid(R, [[(i / seg * 0.5 + (q > 0.5) * 0.5, q + z / vlen) for i in range(seg + 1)] for z in (0, cap, L - cap, L)], slot)
    uv = [(0.5 + 0.46 * math.cos(tau * i / seg), 0.5 + 0.46 * math.sin(tau * i / seg)) for i in range(seg)]; P.face(R[0][:seg][::-1], uv[::-1], E); P.face(R[3][:seg], uv, E)
def log_ring(P, hx, hy, z, h, out, slot, cx=0.0, cy=0.0, seg=6, sides=(0, 1, 2, 3)):
    """one course of half round logs round a rectangle, mitred at the corners (the drawn chevrons): h = height, out = how far the round stands before the rectangle"""
    C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; prof = [(out * math.cos(t), h / 2 * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, seg + 1)]
    for k in sides:
        (ax, ay), (bx, by) = C[k], C[(k + 1) % 4]; q = P.rng.uniform(0, 1); s = P.rng.integers(0, 2) / 2; L = 2 * (hx if k % 2 == 0 else hy); rows = []; uv = []
        for i, (o, dz) in enumerate(prof): rows.append([V3((cx + ax * (hx + o), cy + ay * (hy + o), z + h / 2 + dz)), V3((cx + bx * (hx + o), cy + by * (hy + o), z + h / 2 + dz))]); uv.append([(s + 0.5 * i / seg, q - o / 32), (s + 0.5 * i / seg, q + (L + o) / 32)])
        P.grid(rows, uv, slot)
def thatched(P, half, ext, z0, z1, layers=4, seed=0.0, cx=0.0, cy=0.0, thick=4.0, power=1.25, over=0.0):
    """thatched roof as approved on the Massan houses (massan_homes.py roof): thick overlapping layers that curl under at the eave, scalloped edges, rounded hips.
    half = half depth (y), ext = how much longer it is along x on each side; z0 = where the straw rests, z1 = top; over = the layers stop at this distance from the middle"""
    size = [(1.0, 60), (0.785, 48), (0.55, 34), (0.31, 22)] if layers == 4 else [(1.0, 60), (0.70, 44), (0.38, 26)]; lim = [half * q for q, _ in size] + [1.2]; cos, sin = math.cos, math.sin; H = lambda r: z1 - (z1 - z0 - thick) * (min(half, r) / half) ** power
    for L, (_, n) in enumerate(size):
        o, i = lim[L], lim[L + 1]; fall = H(o); roll = thick if L == 0 else 1.65; lip = fall - roll; ph = L * 0.93 + seed; m = [n, max(4, round(n * (1 + ext / half)))]; prev = None
        rows = [(o - 4, lip + .46), (o - 1.55, lip), (o, lip + 1.23), (o + .14, fall + .17), (o - 1, fall + 1.52), (o - 3.1, H(o - 3.1) + .52), (i - 1.1, H(i) - .3)]
        for k, (r, h) in enumerate(rows):
            pts = []; us = []; U = 0.0
            for q in range(4):
                nor = (V3((1, 0, 0)), V3((0, 1, 0)), V3((-1, 0, 0)), V3((0, -1, 0)))[q]; t = V3((0, 0, 1)).cross(nor); c = m[q % 2]; wide = 1 + (ext / half if q % 2 else 0)
                for j in range(c + (q == 3)):
                    f = j / c; a = tau * (f * wide + q * 1.0); sc = cos(18 * a + ph) + .47 * cos(13.5 * a + ph); rp = sin(a * 1.75) + .61 * sin(a * 3.25 + ph) + .27 * sin(a * 5); st = min(1, r / 10) * (.24 if k == 6 else 1); ease = min(1, 6 * f, 6 * (1 - f)) if c > 6 else 1; sc *= ease; rp *= ease
                    d = r + st * (.37 * sc + .26 * rp); b = f * 2 - 1; bev = .085 * abs(b) ** 8; w = nor * (1 - bev) + t * (b * (1 - bev)); p = w * d; p.x += ext * (nor.x + t.x * b); pts.append(V3((cx + p.x, cy + p.y, h + st * (.36 * sc + .4 * rp)))); us.append(U + f * wide)
                U += wide
            v = (h - lip) / 23; s = reed(P, 2) if k == 1 else reed(P, L % 2); sc_ = max(1, round(o / 17)); pts[-1] = pts[0].copy(); row = (pts, [(u * sc_ + .21 * L, v) for u in us])
            if prev is None: P.face(pts[:-1][::-1], [(0.3 + 0.01 * (e % 7), 0.2) for e in range(len(pts) - 1)], reed(P, 2))
            else: P.grid([prev[0], pts], [prev[1], row[1]], s)
            prev = row
        P.face(prev[0][:-1], [(0.3 + 0.01 * (e % 7), 0.2) for e in range(len(pts) - 1)], reed(P, 0))
def rope_tie(P, c, d, r):
    d = V3(d).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); s = P.m("rope")
    for i in (-1, 0, 1): P.tube([V3(c) + d * .56 * i + (u * math.cos(tau * j / 10) + w * math.sin(tau * j / 10)) * r for j in range(10)], .31, s, 5, closed=True)
def poles(P, at, scale=1.0, r=1.56):         # two crossed pairs set into the straw, the bare wood tied
    for u in (V3((1, 0, 0)), V3((0, 1, 0))):
        for sd in (-1, 1): d = u * sd * 6.6 * scale; c = V3(at) + V3((0, 0, 1)).cross(u) * sd * 1.51 * scale; a, b = c - d - V3((0, 0, 5.6 * scale)), c + d + V3((0, 0, 5.6 * scale)); log(P, a, b, r * scale, postw(P), 12, cap=0.3); rope_tie(P, c + (b - c) * .47, b - a, r * scale)
def stick(P, a, b, r=1.1): log(P, a, b, r, postw(P), 8, cap=0.3)

# ---- the log hut on stilts ---------------------------------------------------------------------------------------------------------------------------------------
def hut():
    P = Piece("Dock_Hut", 7); A = 31.76; W = 15.0; s = logw(P); H = 52.8; n = 8; h = H / n; c = A - W / 2; bulge = 1.9
    for sx in (-1, 1):
        for sy in (-1, 1):
            for k in range(n): log_ring(P, W / 2 - bulge, W / 2 - bulge, k * h, h, bulge, s, sx * c, sy * c, sides=[q for q in range(4) if not (q == 2 and sy > 0) and not (q == 3 and sx < 0)])
            log(P, (sx * c, sy * c, -20), (sx * c, sy * c, -4.6), 3.5, postw(P), 14); P.board(sx * c - 6.4, sx * c + 6.4, sy * c - 6.4, sy * c + 6.4, -4.9, 0.0, "dark", "x", 0.5)
    for k in range(n):                 # closed walls north and west: whole logs from corner to corner, round on the inside too
        log_ring(P, A - bulge, A - bulge, k * h, h, bulge, s, sides=(2, 3)); z = (k + 0.5) * h; q = A - 5.2; log(P, (-A + W - 2.5, q, z), (A - W + 2.5, q, z), h / 2 + 0.05, s, 10, cap=0.1); log(P, (-q, A - W + 2.5, z), (-q, -A + W - 2.5, z), h / 2 + 0.05, s, 10, cap=0.1)
    log_ring(P, A - 1.7, A - 1.7, H, 5.92, 1.9, s, seg=8); i = A - 5.5                                       # the beam all round under the eave, inside it a ceiling
    P.boards("x", -i - 2, i + 2, 9, (-i - 2, i + 2), H + 0.6, H + 5.0, "tan", gap=0.5, jit=0, r=0.4)
    m = 12                              # floor: thick boards along y, their ends are the drawn row of short upright strokes under the opening
    for k in range(m): a = -A + 2 * A * k / m; P.box(a + 0.18, a + 2 * A / m - 0.18, -A + 0.5, A - 0.5, -4.9, 0.0 + P.rng.uniform(-0.12, 0.05), 0.45, deck(P), "y", 32, off=(k * 0.25 + 0.01, 0.13 * k), end=P.m("endgrain"))
    for y in (-A + 9, A - 9): log(P, (-A + 3, y, -6.6), (A - 3, y, -6.6), 1.9, postw(P), 10)
    for x, y in ((-A + W - .2, -A + 2.0), (A - W + .2, -A + 2.0), (A - 2.0, -A + W - .2), (A - 2.0, A - W + .2)): P.board(x - 1.7, x + 1.7, y - 1.9, y + 1.9, 0, H + 0.4, "dark", "z", 0.45)      # door posts at the openings
    thatched(P, A + 2.2, 0, H + 3.4, 84.6, 4, thick=4.2, power=1.2); poles(P, (0, 0, 85.2), 0.95); return P

# ---- crates ------------------------------------------------------------------------------------------------------------------------------------------------------
def crate_mat(P):
    def make():
        """2 x 2 pictures: three sides (frame, three boards, middle band, nails) and the lid of three boards along x"""
        p = Paint(32, 32, (150, 98, 40), 16, 0.10, 51); r = np.random.default_rng(6)
        def board(x0, y0, x1, y1, c, along):
            p.fill(p.rect(x0 + 0.1, y0 + 0.1, x1 - 0.1, y1 - 0.1, 0.25), c, 0.08); m = np.clip(0.5 - p.rect(x0, y0, x1, y1) / 0.2, 0, 1); a, b = (p.x, p.y) if along == "x" else (p.y, p.x); f = r.uniform(0, 6.28); p.c *= (1 + m * (0.09 * np.sin(b * 5 + 0.7 * np.sin(a * 0.5 + f) + f) + 0.05 * np.sin(b * 13 + np.sin(a * 0.9 + f) * 0.8)))[..., None]
        for q, (ox, oy) in enumerate(((0, 0), (16, 0), (0, 16), (16, 16))):
            m = np.clip(0.5 - p.rect(ox, oy, ox + 16, oy + 16) / 0.02, 0, 1); p.c = p.c * (1 - m[..., None]) + np.array([52., 34., 14.]) * m[..., None]
            if q < 3:
                for k in range(3): c = (np.array((186, 118, 48)) * r.uniform(0.86, 1.10)); board(ox + 1.6, oy + 2.0 + 4.0 * k, ox + 14.4, oy + 6.0 + 4.0 * k, c, "x")
                fr = np.array((158, 104, 46)); board(ox + 2.2, oy + 7.0, ox + 13.8, oy + 9.0, fr * 1.05, "x")
                for y in (0, 13.9): board(ox, oy + y, ox + 16, oy + y + 2.1, fr * r.uniform(0.92, 1.08), "x")
                for x in (0, 13.9): board(ox + x, oy, ox + x + 2.1, oy + 16, fr * r.uniform(0.90, 1.06), "z")
                for x in (1.05, 14.95):
                    for y in (1.05, 8.0, 14.95): p.fill(p.disc(ox + x, oy + y, 0.24), (62, 50, 40), 0.06)
            else:
                for k in range(3):
                    y = oy + 0.25 + k * 5.17; board(ox + 0.1, y, ox + 15.9, y + 5.05, np.array((210, 166, 54)) * r.uniform(0.94, 1.05), "x"); p.fill(p.rect(ox + 0.5, y + 0.4, ox + 15.5, y + 1.7, 0.5), (106, 132, 42), 0.55, 0.62); p.fill(p.rect(ox + 1.0, y + 3.3, ox + 15.0, y + 3.9, 0.3), (238, 218, 140), 0.40, 0.55)
                    for x in (1.1, 14.9): p.fill(p.disc(ox + x, y + 2.6, 0.24), (70, 56, 40), 0.06)
        return material("crate", p.c, 0.82)
    return own(P, "crate", make)
def crate(P, x, y, z, faces="snewt", var=0, S=16.0, chamfer=0.45):
    """crate with real relief from few triangles: every shown side = raised frame + sunk boards + middle band.  (x, y) = its middle"""
    s = crate_mat(P); h = S / 2; fw = 2.1; fd = 0.75; c = chamfer; M0 = Matrix.Translation((x, y, z + h)); T = {"s": 0, "e": 1, "n": 2, "w": 3}
    for i, k in enumerate(faces):
        if k in T:
            M = M0 @ Matrix.Rotation(math.pi / 2 * T[k], 4, "Z"); o = ((0, 0), (0.5, 0), (0, 0.5))[(var + T[k]) % 3]; flip = (var + T[k]) % 2; uv = lambda a, b: (o[0] + 0.5 * ((1 - a / S - 0.5) if flip else (a / S + 0.5)), o[1] + 0.5 * (b / S + 0.5)); p = lambda a, b, d: M @ V3((a, -h + d, b)); e = h - c; q = h - fw
            ring = lambda r, d: [(-r, -r, d), (r, -r, d), (r, r, d), (-r, r, d)]
            def band(A, B):
                for t in range(4): F = [A[t], A[(t + 1) % 4], B[(t + 1) % 4], B[t]]; P.face([p(*f) for f in F], [uv(f[0], f[1]) for f in F], s)
            band(ring(e, 0), ring(q, 0)); band(ring(q, 0), ring(q - 0.3, fd)); g = q - 0.3
            for a, b in ((-g, -1.35), (1.35, g)): F = [(-g, a, fd), (g, a, fd), (g, b, fd), (-g, b, fd)]; P.face([p(*f) for f in F], [uv(f[0], f[1]) for f in F], s)
            for F in ([(-g, -1.35, fd), (g, -1.35, fd), (g, -1.0, 0.2), (-g, -1.0, 0.2)], [(-g, -1.0, 0.2), (g, -1.0, 0.2), (g, 1.0, 0.2), (-g, 1.0, 0.2)], [(-g, 1.0, 0.2), (g, 1.0, 0.2), (g, 1.35, fd), (-g, 1.35, fd)]): P.face([p(*f) for f in F], [uv(f[0], f[1]) for f in F], s)
            u = lambda a, b: uv(max(-h, min(h, a)), max(-h, min(h, b)))
            for F in ([(e, -e, 0), (h, -e, c), (h, e, c), (e, e, 0)], [(-e, e, 0), (e, e, 0), (e, h, c), (-e, h, c)], [(-h, -e, c), (-e, -e, 0), (-e, e, 0), (-h, e, c)], [(-e, -h, c), (e, -h, c), (e, -e, 0), (-e, -e, 0)], [(e, e, 0), (h, e, c), (e, h, c)], [(-e, e, 0), (-e, h, c), (-h, e, c)]): P.face([p(*f) for f in F], [u(f[0], f[1]) for f in F], s)
        else:
            turn = Matrix.Rotation(math.pi * (var % 2), 4, "Z"); e = h - c; uv = lambda a, b: (0.5 + 0.5 * (a / S + 0.5), 0.5 + 0.5 * (b / S + 0.5)); b0 = -h + 0.1
            for t in range(3):
                y0, y1 = -h + S * t / 3, -h + S * (t + 1) / 3; y0 = max(y0, -e); y1 = min(y1, e); g = 0.22; F = [(-e, y0 + (g if t else 0), h), (e, y0 + (g if t else 0), h), (e, y1 - (g if t < 2 else 0), h), (-e, y1 - (g if t < 2 else 0), h)]; P.face([M0 @ turn @ V3(f) for f in F], [uv(f[0], f[1]) for f in F], s)
                if t < 2: F = [(-e, y1 - g, h), (e, y1 - g, h), (e, y1, h - 0.45), (-e, y1, h - 0.45)]; P.face([M0 @ turn @ V3(f) for f in F], [uv(f[0], f[1]) for f in F], s); F = [(-e, y1, h - 0.45), (e, y1, h - 0.45), (e, y1 + g, h), (-e, y1 + g, h)]; P.face([M0 @ turn @ V3(f) for f in F], [uv(f[0], f[1]) for f in F], s)
def one_crate():
    P = Piece("Dock_Crate", 3); crate(P, 0, 0, 0); P.face([V3((-7.5, 7.5, 0.05)), V3((7.5, 7.5, 0.05)), V3((7.5, -7.5, 0.05)), V3((-7.5, -7.5, 0.05))], [(0.02, .1), (.2, .1), (.2, .2), (.02, .2)], crate_mat(P)); return P
def shed():
    P = Piece("Crate_Shed", 5); D = json.load(open(os.path.join(HERE, "crate_shed_641", "params.json"))); N = {(a, b): c for a, b, c in D["stacks"]}; H = lambda a, b: N.get((a, b), 0)
    for (a, b), n in N.items():
        for k in range(n):
            f = "".join(q for q, (da, db) in zip("snew", ((0, 1), (0, -1), (1, 0), (-1, 0))) if H(a + da, b + db) <= k) + ("t" if k == n - 1 else "")
            c = V3((16 * a + 8 - 864, 336 - (16 * b + 8), 16 * k)); w, e, so, no = (8 if H(a + da, b + db) > k else 6.9 for da, db in ((-1, 0), (1, 0), (0, 1), (0, -1))); Q = [(-w, -so), (e, -so), (e, no), (-w, no)]; zt = 16 if k < n - 1 else 14.9        # dark core: nothing shines through the joints
            for i in range(4): p, q = Q[i], Q[(i + 1) % 4]; P.face([c + V3(p + (0,)), c + V3(q + (0,)), c + V3(q + (zt,)), c + V3(p + (zt,))], [(.1, .1), (.2, .1), (.2, .2), (.1, .2)], P.m("shade"))
            if f: crate(P, 16 * a + 8 - 864, 336 - (16 * b + 8), 16 * k, f, (a * 3 + b * 5 + k * 7) % 6)
    x0, x1, y0, y1 = 49 * 16 - 864, 58 * 16 - 864, 336 - 21 * 16, 336 - 19 * 16; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; hx, hy = (x1 - x0) / 2 + 2.6, (y1 - y0) / 2 + 3.6      # the roof covers both rows, 144 long
    thatched(P, hy, hx - hy, 63.7, 79.0, 3, seed=1.3, cx=cx, cy=cy, thick=3.6, power=1.1); r = hx - hy + 1.0             # drawn flatter; ridge 15 above the crates, the same front slope
    log(P, (cx - r - 2, cy, 79.0), (cx + r + 2, cy, 79.0), 1.35, postw(P), 10)
    for k in range(7):
        x = cx - r + 2 * r * k / 6; e = 1.2 if k in (0, 6) else 0.9
        for sg in (-1, 1): a, b = V3((x + sg * 1.2, cy - sg * 5.6 * e, 79.4 - 4.6 * e)), V3((x + sg * 1.2, cy + sg * 5.0 * e, 79.4 + 4.4 * e)); log(P, a, b, 1.25 * e, postw(P), 10, cap=0.3); rope_tie(P, a.lerp(b, 0.66), b - a, 1.25 * e)
    return P

# ---- pier --------------------------------------------------------------------------------------------------------------------------------------------------------
def planks(P, x0, x1, y0, y1, pitch=8.0):
    n = round((y1 - y0) / pitch)
    for k in range(n): j = P.rng.uniform(-0.35, 0.35, 2); P.box(x0 + j[0], x1 + j[1], y0 + pitch * k + 0.35, y0 + pitch * (k + 1) - 0.35, -2.2, P.rng.uniform(-0.16, 0.0), 0.55, deck(P), "x", 32, off=(P.rng.integers(0, 4) / 4 + 0.012, P.rng.uniform(0, 1)), end=P.m("endgrain"))
def post(P, x, y, top=1.9, r=2.15):
    s = postw(P); q = P.rng.uniform(0, 1); P.lathe((x, y, 0), [(r * 0.96, -24), (r, -8), (r * 0.94, top - 1.9), (r * 1.22, top - 1.3), (r * 1.26, top - 0.2), (r * 0.98, top + 0.75), (r * 0.45, top + 1.2), (0.02, top + 1.3)], s, 12, vs=[q, q + .5, q + .75, q + .77, q + .80, q + .84, q + .87, q + .9])
def beams(P, x0, x1, y0, y1):
    for x in (x0 + 2.2, x1 - 2.2): P.box(x - 1.5, x + 1.5, y0, y1, -5.4, -2.1, 0.3, postw(P), "y", 32, off=(0.1, 0.0))
def cross(P, x0, x1, y): log(P, (x0 - 1.4, y, -7.0), (x1 + 1.4, y, -7.0), 1.6, postw(P), 9)
def pier(L, posts):
    P = Piece("Pier_Straight" if posts else "Pier_Short", 9 if posts else 13); planks(P, -15.6, 15.6, -L / 2, L / 2); beams(P, -15.6, 15.6, -L / 2, L / 2)
    if posts: cross(P, -15.6, 15.6, 0); [post(P, x, 0) for x in (-14.2, 14.2)]
    return P
def pier_end():
    P = Piece("Pier_End", 11); d = deck(P)          # x -32 .. 16 (the boardwalk lies over x -16 .. 16), y -16 .. 16, joins at y 16
    for qx in (-15.6, 0.2):
        for qy in (-15.8, 0.2):
            for k, (a, b) in enumerate(((0.0, 2.55), (2.85, 5.2), (5.5, 7.7))):          # square frames of boards, a little higher towards the middle, mitred
                z = 0.28 * k; R = lambda q, h: [(qx + q, qy + q, h), (qx + 15.4 - q, qy + q, h), (qx + 15.4 - q, qy + 15.4 - q, h), (qx + q, qy + 15.4 - q, h)]; c = 0.35; lv = [R(a, -2.2), R(a, z - c), R(a + c, z), R(b - c, z), R(b, z - c)] if k < 2 else [R(a, -1), R(a, z - c), R(a + c, z), R(7.5, z)]
                for t in range(4):
                    off = P.rng.uniform(0, 1); u0 = P.rng.integers(0, 4) / 4
                    for i, (A, B) in enumerate(zip(lv, lv[1:])): F = [A[t], A[(t + 1) % 4], B[(t + 1) % 4], B[t]]; w = [i, i, i + 1, i + 1]; ax = t % 2; P.face([V3(f) for f in F], [(u0 + 0.01 + 0.055 * w[g], off + f[ax] / 32) for g, f in enumerate(F)], d)
    P.box(-15.0, 15.0, -15.2, 15.2, -2.4, -1.1, 0.2, postw(P), "x")
    planks(P, -29.5, -16.0, -16, 16); log(P, (-30.2, -16.2, -1.7), (-30.2, 16.2, -1.7), 1.9, postw(P), 12)
    for y in (-14, 14): P.box(-30, 15.4, y - 1.5, y + 1.5, -5.4, -2.3, 0.3, postw(P), "x", 32)
    for y in (0, 15.0): cross(P, -30.4, 15.6, y)
    for x, y in ((-15.7, -15.8), (0, -15.8), (15.6, 0), (15.6, 15.2), (-15.7, 15.2)): post(P, x, y)
    return P

L = {"Dock_Hut": hut, "Dock_Crate": one_crate, "Crate_Shed": shed, "Pier_Straight": lambda: pier(64, True), "Pier_Short": lambda: pier(32, False), "Pier_End": pier_end}
if __name__ == "__main__":
    for n, f in L.items():
        if ONLY and n not in ONLY.split(","): continue
        P = f(); o = P.build(40); G.export(o, P.name); objs.append(o); lo = min(v.co.z for v in o.data.vertices); o.data.transform(Matrix.Translation((0, 0, -lo)))
    t = os.environ.get("TURN"); G.group_sheet(objs, "hafen" if not ONLY else "probe", float(os.environ.get("WIDE", "480")), (2200, 1300) if not ONLY else (1500, 1000), ((0, 30),) if not t else ((0, 30), (int(t), 26)), samples=20, gap=14)
