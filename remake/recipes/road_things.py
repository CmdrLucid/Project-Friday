"""THINGS ON THE ROADS OF THE ISLAND (2026-12-24).   python3 remake/tools/build_asset.py road_things   (ONLY=Name)
Landslide_Rock  room 449, sprite type 98: four of them lie in the gap of the road to Ryuma, a fifth on top bars the way until two women of Gumi push it in.  32 x 32 on the map, 32 high (= its box in the game: Nigel walks
                over the tops).  Drawn as a mound of ochre rock with ribs running down from a flat crown: the same stone as our cliffs (crags.py), painted by the place in space.
Origin = middle of its foot, z 0 = floor."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G, crags
from homeprops import Piece, tau
from mathutils import Vector as V3, noise
G.start()

def shape():
    """the rock as a function: point(angle, t), t 0..1 up the side, 1..2 over the crown to the middle"""
    H, B = 32.0, 16.4; ribs = [(k * tau / 11 + .23 * math.sin(k * 2.7), .8 + .35 * math.sin(k * 1.9)) for k in range(11)]
    def side(a, t):
        c, q = abs(math.cos(a)), abs(math.sin(a)); sq = 1 / (c ** 3.4 + q ** 3.4) ** (1 / 3.4); f = (1 - max(0, (t - .30) / .70) ** 3.0 * .36) * (1 - .10 * max(0, (.18 - t) / .18) ** 2)
        rib = sum(w * math.exp(-(math.atan2(math.sin(a - k), math.cos(a - k)) / .17) ** 2) for k, w in ribs); r = B * sq * f * (.935 + .075 * rib * (1 - .4 * t)); z = H * t
        k = noise.noise(V3((r * math.cos(a) * .09, r * math.sin(a) * .09, z * .07 + 3.1))) * 1.5; return V3(((r + k) * math.cos(a), (r + k) * math.sin(a), z))
    def at(a, t):
        if t <= 1: return side(a, t)
        e = side(a, 1); q = 2 - t; x, y = e.x * q, e.y * q; return V3((x, y, H + 1.0 * (1 - q) + .55 * (1 - q) * noise.noise(V3((x * .2, y * .2, 7.0)))))
    return at

def paint(at, N=768, U=128, V=96):
    """colours and relief from the place in space, so they run round every edge; lower half of the picture = the side, upper half = the crown from above (40 units wide)"""
    G_ = np.array([[tuple(at(tau * i / U, j / V)) for i in range(U + 1)] for j in range(V + 1)]); h = N // 2; Q = np.zeros((N, N, 3)); u, v = np.meshgrid((np.arange(N) + .5) / N * U, (np.arange(h) + .5) / h * V); i, j = u.astype(int), v.astype(int); fu, fv = (u - i)[..., None], (v - j)[..., None]
    Q[:h] = (G_[j, i] * (1 - fu) + G_[j, i + 1] * fu) * (1 - fv) + (G_[j + 1, i] * (1 - fu) + G_[j + 1, i + 1] * fu) * fv; x, y = np.meshgrid((np.arange(N) + .5) / N * 80 - 40, (np.arange(h) + .5) / h * 40 - 20); Q[h:, :, 0], Q[h:, :, 1], Q[h:, :, 2] = x, y, 32.4
    q = Q.reshape(-1, 3); sh = lambda k: k.reshape(N, N); wave = lambda s_, o: sum(np.sin((q @ np.array(d)) / s_ + o * f) for d, f in (((1, .4, .2), 1.3), ((-.3, 1, .5), 2.1), ((.5, -.6, 1), 3.7), ((.9, .8, -.7), 5.1))) / 4
    a, wa = crags.stones(q + 1.2 * np.stack([wave(3, 1), wave(3, 2), wave(3, 3)], 1), (6.4, 6.4, 6.4), 3.0, .34); b, wb = crags.stones(q, (3.1, 3.1, 3.1), 8.0, .36); f = .80 + .26 * wa + .12 * wb + .12 * wave(9, 4); c = np.array((184, 134, 66), float)[None] * f[:, None]
    def lay(c, m, col): m = np.clip(m, 0, 1)[:, None]; return c * (1 - m) + np.array(col, float) * m
    c = lay(c, (a - .5) * 1.2 * np.clip(wa * 1.6 - .5 + .4 * wave(4, 5), 0, 1), (226, 188, 118)); c = lay(c, .55 * np.clip(wave(7, 6) * 1.5 - .1, 0, 1) * (1.1 - a * .5), (104, 112, 44)); c = lay(c, .30 * (1 - b) ** 2, (124, 92, 42)); c = lay(c, .55 * (1 - a) ** 2, (92, 74, 34))
    return np.stack([sh(c[:, k]) for k in range(3)], 2), sh(a * 1.5 + b * .45)

def rock():
    P = Piece("Landslide_Rock", 98); at = shape(); c, rel = paint(at); s = P.custom(G.material("landslide_rock", c, .96, normal=rel * 2.2)); n, m = 96, 40
    T = [i / 30 for i in range(31)] + [1 + k for k in (.10, .24, .40, .58, .78)]; F = np.array([[tuple(at(tau * j / n, t)) for j in range(n)] for t in T]); lump = crags.stones(F.reshape(-1, 3), (6.4, 6.4, 6.4), 3.0, .34)[0].reshape(len(T), n)
    rows = [[V3(F[i, j]) + V3((math.cos(tau * j / n), math.sin(tau * j / n), 0)) * (float(lump[i, j]) - .6) * (.9 if T[i] <= 1 else 0) for j in range(n)] for i in range(len(T))]; low = lambda i, j: (j / n, T[i] / 2); up = lambda q: ((q.x + 40) / 80, (q.y + 20) / 80 + .5)
    for i in range(len(T) - 1):
        for j in range(n): k = (j + 1) % n; q = [rows[i][j], rows[i][k], rows[i + 1][k], rows[i + 1][j]]; P.face(q, [low(i, j), low(i, j + 1), low(i + 1, j + 1), low(i + 1, j)] if T[i + 1] <= 1 else [up(e) for e in q], s)
    top = V3((0, 0, 33.2))
    for j in range(n): q = [rows[-1][j], rows[-1][(j + 1) % n], top]; P.face(q, [up(e) for e in q], s)
    return P

ONLY = os.environ.get("ONLY", ""); objs = []
for name, f in {"Landslide_Rock": rock}.items():
    if ONLY and name not in ONLY.split(","): continue
    P = f(); o = P.build(60); G.export(o, P.name); objs.append(o)
G.group_sheet(objs, "strasse", 60, (1100, 900), ((35, 30),), samples=16, gap=6, rows=1)
