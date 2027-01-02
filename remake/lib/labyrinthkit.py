"""labyrinthkit.py - the stone of KING NOLE'S LABYRINTH (355 .. 423): broken blue cave rock with real relief, violet clouds and veins IN the stone (straight pillars and crystals set on it were turned down), a bright edge, green moss on top (user 2026-12-27: 'die markanten Farben, Hoehlenaesthetik'; after the first picture: 'weniger dieser Kristalle, aber ja, geht in die richtige Richtung').
Colours measured on the pictures of the original (palette 39): blue 0 72 144, light blue 72 144 216, violet 144 72 252, dark teal 0 36 36, moss 0 72 36 / 0 144 36 / 72 72 36.  HOT = palette 41 (the shaft 399 .. 404): red rock, its floor olive and teal as drawn (36,36,0 / 0,72,72 / 36,72,108; brown until 2027-01-02, user: as in the original)."""
import math
import numpy as np
from mathutils import Matrix, Vector as V3
import gameprop as G
from gameprop import Paint
from groundkit import tilenoise
from joinery import own
TONE = {0: dict(rock=((22, 78, 142), (16, 60, 120), (30, 92, 152), (18, 70, 104)), edge=(84, 152, 214), gem=(146, 84, 250), moss=(24, 108, 42), leaf=(58, 160, 56), earth=(72, 78, 38), spike=((22, 70, 140), (206, 226, 250))),
        1: dict(rock=((142, 46, 26), (112, 34, 24), (164, 62, 30), (100, 40, 34)), edge=(232, 132, 62), gem=(255, 190, 70), moss=(36, 62, 44), leaf=(24, 96, 92), earth=(58, 56, 20), spike=((120, 40, 20), (255, 214, 160))),
        2: dict(rock=((112, 108, 50), (82, 80, 38), (134, 128, 64), (56, 72, 44)), edge=(168, 160, 92), gem=(150, 176, 104), moss=(14, 92, 74), leaf=(38, 150, 92), earth=(60, 74, 44), spike=((80, 80, 60), (220, 220, 200)))}      # 2 = Kazalt (palette 33): ochre rock, blue green grass
hot = 0
def _n(s): return "lab_%s%s" % (s, ("", "_hot", "_kaz")[hot])
S = 128; PX = 8; N = S * PX; _F = {}
def _blur(h, r): f = np.fft.fftfreq(N) * PX; return np.real(np.fft.ifft2(np.fft.fft2(h) * np.exp(-2 * (np.pi * r) ** 2 * (f[None] ** 2 + f[:, None] ** 2))))
def _smooth(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def _broken(X, Y, size, seed, high=1.7, tilt=.5):
    """rock broken along clefts: pieces higher than wide, every one with a face that leans its own way (joins itself on all sides) -> height, distance to the next cleft, number of the piece"""
    g = np.random.default_rng(seed); nx, ny = max(2, round(S / size)), max(2, round(S / size / high)); cw, ch = S / nx, S / ny; jx, jy, base = g.uniform(.04, .96, (ny, nx)), g.uniform(.04, .96, (ny, nx)), g.random((ny, nx)); gx, gy = g.normal(0, tilt, (ny, nx)), g.normal(0, tilt * .55, (ny, nx))
    x, y = X / cw, Y / ch; i, j = np.floor(x).astype(int), np.floor(y).astype(int); d1 = np.full(X.shape, 1e9); d2 = d1.copy(); ht = np.zeros(X.shape); no = np.zeros(X.shape)
    for b in (-1, 0, 1):
        for a in (-1, 0, 1):
            I, J = (i + a) % nx, (j + b) % ny; dx, dy = (x - i - a - jx[J, I]) * cw, (y - j - b - jy[J, I]) * ch; d = np.hypot(dx, dy / high); near = d < d1; d2 = np.where(near, d1, np.minimum(d2, d)); d1 = np.where(near, d, d1); ht = np.where(near, base[J, I] * size * .22 + dx * gx[J, I] * .5 + dy * gy[J, I] * .5, ht); no = np.where(near, base[J, I], no)
    return ht, d2 - d1, no
def field():
    """the rock: height in units for the mesh, fine relief for the picture"""
    if _F: return _F
    q = (np.arange(N) + .5) / PX; X, Y = np.meshgrid(q, q); t = tilenoise(X, Y, S); wx, wy = X + 3.2 * t(17, 21) + 1.1 * t(5, 22), Y + 4.0 * t(19, 23) + 1.2 * t(6, 24)
    a, ea, wa = _broken(wx % S, wy % S, 21, 5, 1.8, .34); b, eb, wb = _broken((wx + 1.5 * t(4, 25)) % S, wy % S, 8.0, 6, 1.6, .5); c, ec, wc = _broken(wx % S, (wy + .8 * t(3, 26)) % S, 3.0, 7, 1.4, .55)
    big = 1.0 * a + .62 * b - 2.4 * (1 - _smooth(ea, 0, 2.2)) - .9 * (1 - _smooth(eb, 0, 1.0)) + 1.8 * t(34, 27); big = _blur(big, .45); lo, hi = np.percentile(big, (2, 98)); big = np.clip((big - lo) / (hi - lo), -.1, 1.1) * 7.0
    _F.update(X=X, Y=Y, t=t, mesh=_blur(big, .9), H=big + .42 * c - .35 * (1 - _smooth(ec, 0, .5)) + .18 * t(1.1, 28) + .1 * t(.5, 29), ea=ea, eb=eb, wa=wa, wb=wb, wc=wc); return _F
def rock(P):
    h = hot
    def make():
        F = field(); t, H = F["t"], F["H"]; T_ = TONE[h]; lay = lambda c, m, q: c * (1 - np.clip(m, 0, 1)[..., None]) + np.array(q, float) * np.clip(m, 0, 1)[..., None]
        c = np.ones((N, N, 3)) * np.array(T_["rock"][0], float); c = lay(c, .8 * _smooth(F["wa"] + .5 * t(14, 41), .35, .9), T_["rock"][1]); c = lay(c, .7 * _smooth(F["wb"] + .4 * t(9, 42), .55, 1.0), T_["rock"][2]); c = lay(c, .75 * _smooth(t(30, 43) + .35 * t(8, 44), .10, .7), T_["rock"][3])
        m = _smooth(.95 * t(24, 45) + .55 * t(9, 46) + .35 * F["wb"], .36, .86); c = lay(c, .74 * m, np.array(T_["gem"], float) * .62)                       # violet clouds IN the stone, whole pieces of it
        vein = np.clip(1 - np.abs(t(11, 47) + .35 * t(4, 48)) * 9, 0, 1) * _smooth(t(26, 49), -.1, .5); c = lay(c, .55 * vein, np.array(T_["gem"], float) * .9)
        c *= (1 + .12 * t(6, 50) + .09 * t(1.6, 51) + .06 * t(.5, 52) + .12 * (F["wc"] - .5))[..., None]; dark = np.clip((_blur(H, 1.0) - H) * .22 + (_blur(H, 5) - H) * .13, -.42, .72); up = np.clip(np.gradient(_blur(H, .35), axis=0) * PX * -1, -1, 1)
        c = c * (1 - dark)[..., None]; c = lay(c, .46 * _smooth(up, .25, .95) * (1 - _smooth(dark, 0, .3)), T_["edge"]); c = lay(c, .85 * (1 - _smooth(np.minimum(F["ea"] * .8, F["eb"] * 1.8), .1, 1.0)), np.array(T_["rock"][3], float) * .16)
        return G.material(_n("rock"), np.clip(c, 0, 255), .72, normal=H * 1.5)
    return own(P, _n("rock"), make)
def pillar(P, k): return rock(P)
def edge(P, k=0):
    k %= 2; h = hot
    def make(): p = Paint(16, 16, np.array(TONE[h]["edge"], float) * (1.0, .84)[k], 10, .0, 720 + k); t = tilenoise(p.x, p.y, 16); p.c *= (1 + .12 * t(4, 1) + .08 * t(1, 2))[..., None]; return G.material(_n("edge%d" % k), p.c, .5, normal=t(3, 3) * .5 + t(.9, 4) * .2)
    return own(P, _n("edge%d" % k), make)
def gem(P):
    h = hot
    def make():
        n = 48; v = np.mgrid[0:n, 0:n][0] / n; c = np.array(TONE[h]["gem"], float) * (.62 + .62 * v)[..., None]; m = G.material(_n("gem"), np.clip(c, 0, 255), .18); b = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
        if b: b.inputs["Emission Color"].default_value = (*[(q / 255) ** 2.2 for q in TONE[h]["gem"]], 1); b.inputs["Emission Strength"].default_value = .9
        return m
    return own(P, _n("gem"), make)
def moss(P):
    h = hot
    def make():      # low cushions, brown earth between them, bright tips
        S = 128; p = Paint(S, S, TONE[h]["moss"], 8, .0, 740); t = tilenoise(p.x, p.y, S); hgt = .5 * t(9, 1) + .35 * t(3.6, 2) + .25 * t(1.3, 3); lay = lambda c, m, q: c * (1 - m[..., None]) + np.array(q, float) * m[..., None]
        p.c = lay(p.c, .8 * np.clip(t(15, 4) * 1.5 + .5 * t(4, 5) - .25, 0, 1), TONE[h]["earth"]); p.c = lay(p.c, .85 * np.clip(hgt * 1.7 - .12, 0, 1), TONE[h]["leaf"]); p.c *= (1 + .10 * t(26, 6) + .10 * t(.8, 7) + .10 * hgt)[..., None]
        return G.material(_n("moss"), np.clip(p.c, 0, 255), .97, normal=hgt * 1.9 + t(.7, 8) * .3)
    return own(P, _n("moss"), make)
def ice(P):
    def make():      # smooth, deep blue below, white cracks and frost
        p = Paint(S, S, (112, 176, 232), PX, .0, 760); t = tilenoise(p.x, p.y, S); crack = np.clip(1 - np.abs(t(19, 1) + .3 * t(5, 2)) * 26, 0, 1); frost = np.clip(t(24, 3) * 1.4 + .4 * t(5, 4), 0, 1); lay = lambda c, m, q: c * (1 - m[..., None]) + np.array(q, float) * m[..., None]
        p.c = lay(p.c, .6 * np.clip(.4 - t(30, 5) * 1.5, 0, 1), (56, 118, 196)); p.c = lay(p.c, .55 * frost, (196, 226, 246)); p.c = lay(p.c, .7 * crack, (236, 246, 255)); return G.material("lab_ice", np.clip(p.c, 0, 255), .12, normal=t(26, 6) * .25 - crack * .3)
    return own(P, "lab_ice", make)
def void(P): return own(P, _n("void"), lambda: G.material(_n("void"), np.full((8, 8, 3), (3., 8, 14)), 1.0))
def spike():
    n = 64; v = np.mgrid[0:n, 0:n][0] / n; a, b = TONE[hot]["spike"]; r = np.random.default_rng(3); c = np.array(a, float) * (1 - v)[..., None] + np.array(b, float) * v[..., None]; return G.material(_n("spike"), c * (1 + r.normal(0, .04, (n, n)))[..., None], .35)

ladders = []      # (x, y, along x?, low, top) in the room, set by the builder: behind a ladder the rock is flat, else it stood out over the rungs (user 2026-12-27: 'die Leitern verschwinden teilweise in der Wand')
def _bare(w):      # how much of its relief the rock keeps at this place: 0 behind a ladder
    k = 1.0
    for x, y, ns, low, top in ladders:
        along, off = (w.x - x, w.y + y) if ns else (w.y + y, w.x - x)
        if abs(off) < 5 and low - 6 < w.z < top + 20: k = min(k, min(1.0, max(0.0, (abs(along) - 9.5) / 6.0)))
    return k
def cliff(P, M, L, z0, z1, u=0.0):
    """an upright face L long, front y = 0 of M: broken rock with real relief, finer near the top, coarse down in the dark; its ends run back to the corner"""
    F = field()["mesh"]; s = rock(P); at = lambda a, b: float(F[int(b % S * PX) % N, int(a % S * PX) % N]); n = max(1, round(L / 3.4)); Z = [z1]
    while Z[-1] > z0 + .01: d = 3.4 if z1 - Z[-1] < 88 else 9.0; Z.append(z0 if Z[-1] - d < z0 + d * .5 else Z[-1] - d)
    rows = []
    for z in Z:
        k = min(1.0, .25 + (z1 - z) / 7.0); row = []
        for i in range(n + 1): x = L * i / n; e = min(1.0, .12 + min(x, L - x) / 4.5); row.append((M @ V3((x, -(at(u + x, z) - .9) * k * e * _bare(M @ V3((x, 0, z))), z)), ((u + x) / S, z / S)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i in range(n): P.face([b[i][0], b[i + 1][0], a[i + 1][0], a[i][0]], [b[i][1], b[i + 1][1], a[i + 1][1], a[i][1]], s)
def rim(P, a, b, z, seed=0, golden=False):
    """the bright edge: broken lumps of rock, no two alike, half sunk into the moss"""
    a, b = V3(a), V3(b); d = (b - a).normalized(); L = (b - a).length; g = np.random.default_rng(int(abs(a.x * 7 + a.y * 13 + z * 3 + seed)) % 99991); M = Matrix(((d.x, -d.y, 0, a.x), (d.y, d.x, 0, a.y), (0, 0, 1, z), (0, 0, 0, 1))); x = 0.0
    while x < L - .4:
        w = min(L - x, g.uniform(3.2, 10.5)); w = L - x if L - x - w < 2.6 else w; r = g.uniform(1.5, 2.5); P.blob(M @ V3((x + w / 2, .4 + g.uniform(-.7, .5), -1.5 + g.uniform(-.5, .35))), 1.0, edge(P, int(g.integers(2))), (abs(d.x) * w * .56 + abs(d.y) * r * 1.35, abs(d.y) * w * .56 + abs(d.x) * r * 1.35, r), 9, 5, .24); x += w

def spikes(P, x0, y0, x1, y1, z=0.0, step=8.0, h=8.0):
    """a field of blue crystals with pale points, no two alike"""
    P.face([V3((x0, -y1, z)), V3((x1, -y1, z)), V3((x1, -y0, z)), V3((x0, -y0, z))], [(0, 0), (1, 0), (1, 1), (0, 1)], void(P)); s = own(P, _n("spike"), spike); g = np.random.default_rng(int(x0 + 3 * y0 + 5) % 99991)
    for j in range(int((y1 - y0) / step * 2)):
        for i in range(int((x1 - x0) / step)):
            x, y = x0 + step * (i + .25 + .5 * (j % 2)) + g.uniform(-.7, .7), -y0 - step / 2 * (j + .5) + g.uniform(-.7, .7); q = h * g.uniform(.72, 1.06); r = g.uniform(1.9, 3.0); t = V3((x + g.uniform(-1.4, 1.4), y + g.uniform(-1.4, 1.4), z + q)); ph = g.uniform(0, 1); n = 5
            R = [V3((x + r * math.cos(math.tau * (k + ph) / n), y + r * math.sin(math.tau * (k + ph) / n), z)) for k in range(n)]
            for k in range(n): P.face([R[k], R[(k + 1) % n], t], [(k / n, .02), ((k + 1) / n, .02), ((k + .5) / n, .98)], s)

def shards(P, x0, y0, z):
    """broken points of the blue rock on one cell, as drawn on the hedges of stone (355 364 367 373 387): five blunt pillars that lean, no two alike, their heads paler"""
    g = np.random.default_rng((x0 * 31 + y0 * 17) % 99991); s, e = rock(P), edge(P, 1)
    for cx, cy in ((4, 4), (12, 4.5), (8, 8.5), (3.5, 12), (12, 12.5)):
        x, y = x0 + cx + g.uniform(-1.3, 1.3), -(y0 + cy + g.uniform(-1.3, 1.3)); r, q = g.uniform(3.2, 4.8), g.uniform(7, 15); lx, ly = g.uniform(-1.8, 1.8, 2); ph = g.uniform(0, 1); n = 6; w = g.uniform(.82, 1.18, n); rows = []
        for t, k in ((-.12, 1.08), (.45, .86), (.80, .52), (1.0, .14)): rows.append([V3((x + lx * t + r * k * w[i % n] * math.cos(math.tau * (i + ph) / n), y + ly * t + r * k * w[i % n] * math.sin(math.tau * (i + ph) / n), z + q * t)) for i in range(n + 1)])
        u = g.random(); P.grid(rows[:3], [[(u + i * r / S, v.z / S) for i, v in enumerate(l)] for l in rows[:3]], s); P.grid(rows[2:], [[(i / n, k) for i in range(n + 1)] for k in range(2)], e); P.face(rows[3][:n], [(.5, .5)] * n, e)
