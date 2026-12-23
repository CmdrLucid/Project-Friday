"""THE SHIP of rooms 493 to 497 (Mercator harbour, crossing to Verla) as a whole model.   python3 remake/tools/build_asset.py ship [WIDE=420 TURN=150 ONLY=Ship]
Origin = game (640, 690, 0): middle of the ship, z 0 = the deck of the pier and of the waist; water at z -22, the hull goes on to -40.  BOW to -y, x across (64 to each side).
Measured on the drawing 493 (a point of the picture is fixed only along (1, 1, 1); the sizes below fit all marks at once and make both sides equal):
  decks: stern 32 (y 98 .. 162), waist 0 (y 18 .. 98), the STEP y 2 .. 18 = a row of eight barrels 16 high, main deck 32 to the stem at y -139
  side beams 16 x 16 with a sunk field on top and a rolled nose with a red snail: long one z 27 (y -88 .. stern), second z 42 (nose y 88), third z 58 (nose y 119) round the stern on curved brackets
  bow: lower beam z 28 and upper beam z 52 (ends in a roll, y -107) on small brackets; mast r 7.5 up to 272, head to 288; sail 97 wide between the yards z 252 and 57, three bows
OURS (hidden in the drawing): port side, stern wall, inside of the bow, the mast stands in the middle (drawn 16 further to port).  Figurehead = recipes/figurehead_493 (approved drawing study), thinned."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import bpy
import gameprop as G, homeprops as HP
from gameprop import Paint, material, smooth_path
from homeprops import Piece, tau
from joinery import plain, own, iron, steel
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; V3 = Vector; objs = []

# ---- materials -----------------------------------------------------------------------------------------------------------------------------------------------------
def planks_map(name, col, seam, n_=4, seed=1, n=512, gloss=0.75, green=None, butt=True):
    """tileable planking 32 x 32 units: n_ planks side by side over u, grain along v, dark seams with relief, a joint and nails here and there"""
    r = np.random.default_rng(seed); v, u = (np.mgrid[0:n, 0:n] + 0.5) / n; b = (u * n_).astype(int); t = u * n_ % 1; ph = r.uniform(0, tau, n_)[b]; tone = r.uniform(0.84, 1.12, n_)[b]; cut = r.uniform(0.1, 0.9, n_)[b]; w = 32 / n_
    if butt: tone = np.where(v > cut, tone, tone * r.uniform(0.9, 1.1, n_)[b])
    g = t * 2.3 + 0.10 * np.sin(tau * v + ph) + 0.03 * np.sin(tau * 2 * v + 3 * ph); s = tone * (1 + 0.07 * np.sin(tau * 1.6 * g + ph) + 0.055 * np.sin(tau * 5 * g) + 0.03 * np.sin(tau * 13 * g + ph) + 0.04 * np.repeat(r.normal(0, 1, (8, n)), n // 8, 0) + r.normal(0, 0.018, u.shape))
    d = np.minimum(t, 1 - t) * w; dj = np.abs(v - cut) * 32 if butt else np.full(u.shape, 9.0); e = np.clip(np.minimum(d, dj) / 0.45, 0, 1); k = np.clip(1 - np.minimum(d, dj) / 0.24, 0, 1)[..., None]
    c = np.array(col, float) * (s * (0.80 + 0.20 * e))[..., None]
    if green is not None: q = np.clip(np.sin(tau * (3 * v + 0.6 * np.sin(tau * v + ph)) + ph) * np.sin(tau * 2 * v + ph) - 0.1 + 0.4 * (t < 0.4), 0, 1)[..., None] * 0.34; c = c * (1 - q) + np.array(green, float) * q
    nail = np.hypot(dj - 1.3, np.abs(t - 0.5) * w - w * 0.28) < 0.2; c[nail] = c[nail] * 0.55; c = c * (1 - k) + np.array(seam, float) * k; return material(name, c, gloss, normal=np.sqrt(1 - (1 - e) ** 2) * 4.0)
deckw = lambda P: own(P, "ship_deck", lambda: planks_map("ship_deck", (132, 90, 42), (40, 24, 10), 4, 61))
hullw = lambda P: own(P, "ship_hull", lambda: planks_map("ship_hull", (128, 92, 44), (30, 24, 12), 5, 62, green=(62, 82, 40)))
goldw = lambda P: own(P, "ship_beam", lambda: G.wood("ship_beam", (208, 124, 42), 9, 63, 512, 0.5, 0.42))
darkw = lambda P: own(P, "ship_dark", lambda: G.wood("ship_dark", (92, 58, 28), 4, 64, 256, 0.8, 1.0))
red = lambda P: plain(P, "ship_red", (188, 28, 14), 0.42, 0, 0.07, 65)
yel = lambda P: plain(P, "ship_gilt", (236, 176, 62), 0.38, 0.15, 0.06, 66)
white = lambda P: plain(P, "ship_stone", (212, 212, 206), 0.7, 0, 0.08, 67)
black = lambda P: plain(P, "ship_black", (34, 34, 38), 0.4, 0.2, 0.08, 68)
def sailcloth(P):
    def make():
        p = Paint(32, 64, (238, 235, 224), 12, 0.03, 69); r = np.random.default_rng(3)
        for x in (0, 10.67, 21.33, 32): p.fill(np.abs(p.x - x) - 0.10, (164, 160, 150), 0.10, 0.85); p.fill(np.abs(np.abs(p.x - x) - 0.7) - 0.05, (186, 182, 170), 0.06, 0.6)
        for k in range(26): x, y = r.uniform(1, 31), r.uniform(3, 61); p.fill(p.line([(x, y), (x + r.uniform(-1.6, 1.6), y + r.uniform(4, 10))], 0.25), (190, 187, 178), 0.5, 0.5)
        return material("sail", p.c, 0.95)
    return own(P, "sail", make)

# ---- parts ----------------------------------------------------------------------------------------------------------------------------------------------------------
def grid_out(P, rows, uv, slot, away):       # grid whose faces look away from the point `away(first quad middle)`
    a, b, c = rows[0][0], rows[0][1], rows[1][0]; i = len(rows) // 2; j = len(rows[0]) // 2; a, b, c = rows[i - 1][j - 1], rows[i - 1][j], rows[i][j - 1]; n = (b - a).cross(c - a); P.grid(rows, uv, slot, flip=n.dot((a + b + c) / 3 - V3(away)) < 0)
BEAM = [(-8, -5), (-8, 5), (-7.3, 7.2), (-5.6, 8), (-4.6, 8), (-4.1, 6.4), (4.1, 6.4), (4.6, 8), (5.6, 8), (7.3, 7.2), (8, 5), (8, -5), (7.3, -7.2), (5.4, -8), (-5.4, -8), (-7.3, -7.2)]
LOG = [(5 * math.cos(tau * i / 14), 5 * math.sin(tau * i / 14)) for i in range(14)][::-1]
def beam(P, path, prof=BEAM, slot=None, k=1.0, caps=True):
    """moulding along a line in space, mitred; prof = (to the right, up)"""
    s = goldw(P) if slot is None else slot; p = [V3(q) for q in path]; n = len(p); T = []; L = 0.0
    for i in range(n):
        d1 = (p[i] - p[i - 1]) if i else (p[1] - p[0]); d2 = (p[i + 1] - p[i]) if i < n - 1 else d1; f = lambda d: V3((d.y, -d.x, 0)).normalized(); m = (f(d1) + f(d2)).normalized(); L += (p[i] - p[i - 1]).length if i else 0; T.append((p[i], m / max(0.4, m.dot(f(d1))), L))
    N = len(prof); per = [0.0]
    for a, b in zip(prof, prof[1:] + prof[:1]): per.append(per[-1] + math.hypot(a[0] - b[0], a[1] - b[1]))
    rows = [[q + m * prof[j % N][0] * k + V3((0, 0, prof[j % N][1] * k)) for q, m, _ in T] for j in range(N + 1)]; uv = [[(per[j] / per[-1], l / 40) for _, _, l in T] for j in range(N + 1)]; q, m, _ = T[0]; mid = (p[0] + p[1]) / 2; a, b, c = rows[0][0], rows[0][1], rows[1][0]; nn = (b - a).cross(c - a); flip = nn.dot((rows[0][0] + rows[1][1]) / 2 - mid) < 0; P.grid(rows, uv, s, flip)
    if caps:
        for e in (0, -1): F = [rows[j][e] for j in range(N)]; d = (p[0] - p[1]) if e == 0 else (p[-1] - p[-2]); nn = sum(((F[i] - F[0]).cross(F[i + 1] - F[0]) for i in range(1, N - 1)), V3((0, 0, 0))); F = F if nn.dot(d) > 0 else F[::-1]; P.face(F, [(0.1, 0.1)] * N, s)
def nose(P, x, y, z, r=8.0, w=16.0, k=1.0, turn=0.0, sides=(-1, 1)):
    """the rolled end of a beam: a drum across it, on its outer sides a rim, the red snail and a gilt drop"""
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Z"); D = M @ Matrix.Rotation(math.pi / 2, 4, "Y"); h = w / 2
    P.lathe((0, 0, 0), [(0.02, -h), (r - 1.9, -h), (r - 0.7, -h + 0.7), (r, -h + 2.2), (r, h - 2.2), (r - 0.7, h - 0.7), (r - 1.9, h), (0.02, h)], goldw(P), 26, M=D)
    for sg in sides:
        q = lambda a, R, o=0.0: M @ V3((sg * (h + o), -R * math.cos(a), R * math.sin(a))); P.tube([q(tau * i / 20, r - 2.1) for i in range(20)], 0.6 * k, yel(P), 5, closed=True)
        A = np.linspace(math.radians(-50), math.radians(175), 13); P.tube([q(a, (r - 4.0) - 0.9 * i / 12, 0.1) for i, a in enumerate(A)], [0.35 + 1.0 * math.sin(math.pi * min(1, (i + 1.0) / 13)) * k for i in range(13)], red(P), 8); P.tube([q(math.radians(200), 2.6, 0.1), q(math.radians(240), 1.6, 0.2), q(math.radians(330), 0.9, 0.3), q(math.radians(60), 1.0, 0.2)], [0.35, 0.8, 1.1, 0.5], yel(P), 8)
def redline(P, path): beam(P, path, [(-0.55, -0.6), (-0.55, 0.6), (0.55, 0.6), (0.55, -0.6)], red(P))
def bracket(P, at, d, h, r=2.0):              # curved support: stands on the deck, bends out under the beam
    a = V3(at); d = V3(d); up = V3((0, 0, 1)); P.tube(smooth_path([a, a + up * h * 0.35 - d * 0.8, a + up * h * 0.75 + d * 0.4, a + up * h + d * 3.6], 4), [r * q for q in (1.25, 1.15, 1.05, 1.0, .98, .96, .96, .96, .98, 1.0, 1.1, 1.2, 1.3)], goldw(P), 10); P.tube([a + up * 0.1, a + up * 1.4], [r * 1.7, r * 1.5], goldw(P), 12)

# ---- hull -----------------------------------------------------------------------------------------------------------------------------------------------------------
WL = [(-54, 64), (-71, 58), (-81, 49.5), (-91, 38.5), (-101, 27), (-110, 14), (-114, 0)]                     # bow at the water (y, half width), measured
DK = [(-94, 64), (-103, 54.5), (-111, 44.5), (-119, 33.5), (-127, 21), (-134, 9), (-139, 0)]            # the same at the main deck
def bow(z):
    w = max(0.0, min(1.0, (z - 2) / 28)) ** 1.35; s = 1.0 if z > -22 else 1 - 0.16 * ((-22 - z) / 18) ** 1.5; return [((1 - w) * a[0] + w * b[0], ((1 - w) * a[1] + w * b[1]) * s) for a, b in zip(WL, DK)]
stern = lambda z: 129 if z <= 12 else 129 + 33 * min(1, (z - 12) / 20) ** 0.8
def side(z):                   # half outline from the stern corner to the stem
    s = 1.0 if z > -22 else 1 - 0.16 * ((-22 - z) / 18) ** 1.5; y1 = stern(z); b = bow(z); return [(y, 64 * s) for y in np.linspace(y1, b[0][0], 9)[:-1]] + [(y, w) for y, w in b]
def hull(P):
    Z = [-40, -31, -22, -12, -4, 2, 8, 14, 20, 26, 31]; H = hullw(P)
    for sg in (-1, 1):
        rows = [[V3((sg * w, y, z)) for y, w in side(z)] for z in Z]; uv = []
        for z, row in zip(Z, rows):
            L = [0.0]
            for a, b in zip(rows[5], rows[5][1:]): L.append(L[-1] + (b - a).length)
            uv.append([(z / 32, l / 32 + (0.4 if sg < 0 else 0)) for l in L])
        grid_out(P, rows, uv, H, (0, 0, 0))
    grid_out(P, [[V3((x * side(z)[0][1], stern(z), z)) for x in np.linspace(-1, 1, 5)] for z in Z], [[(z / 32, x * 2) for x in np.linspace(-1, 1, 5)] for z in Z], H, (0, 0, 0))
    b = side(-40); F = [V3((w, y, -40)) for y, w in b] + [V3((-w, y, -40)) for y, w in b[:-1][::-1]]; n = (F[8] - F[0]).cross(F[-1] - F[0]); P.face(F if n.z < 0 else F[::-1], [(p.x / 32, p.y / 32) for p in (F if n.z < 0 else F[::-1])], H)
    for sg in (-1, 1):                    # two wales round the hull
        for z, k in ((-3.6, 0.20), (-17.0, 0.17)): beam(P, [(sg * w, y, z) for y, w in side(z)][:-1], BEAM, darkw(P), k)
    zs = np.linspace(29, -40, 24); ys = [bow(z)[-1][0] for z in zs]; pt = [V3((0, y, z)) for y, z in zip(ys, zs)]; rows = []; g = goldw(P)                       # stem post: a strong timber that follows the bow
    for i, q in enumerate(pt):
        t = (pt[min(i + 1, 23)] - pt[max(i - 1, 0)]).normalized(); f = V3((0, t.z, -t.y)); f = f if f.y < 0 else -f; w = 3.4; rows.append([q - f * 5 + V3((-w, 0, 0)), q + f * 2.2 + V3((-w, 0, 0)), q + f * 3.4 + V3((-w + 1.3, 0, 0)), q + f * 3.4 + V3((w - 1.3, 0, 0)), q + f * 2.2 + V3((w, 0, 0)), q - f * 5 + V3((w, 0, 0))])
    grid_out(P, rows, [[(0.06 * k, i / 14) for k in range(6)] for i in range(24)], g, (0, 0, 0))
    for sg in (-1, 1):                    # shutters in the side, 12 x 12
        for y in (87, 55, 23, -9):
            x = 64 * sg; e = 0.9 * sg; q = lambda a0, a1, z0, z1, o, s: P.box(min(x, x + o * sg), max(x, x + o * sg), y + a0, y + a1, z0, z1, 0.3, s, "y")
            q(-5.6, 5.6, 1.4, 12.6, 0.5, darkw(P)); q(-6.8, -5.0, 0.2, 13.8, 1.2, goldw(P)); q(5.0, 6.8, 0.2, 13.8, 1.2, goldw(P)); q(-5.2, 5.2, 0.2, 2.0, 1.2, goldw(P)); q(-5.2, 5.2, 12.0, 13.8, 1.2, goldw(P)); P.lathe((0, 0, 0), [(1.5, 0), (1.4, 0.6), (0.9, 0.7)], iron(P), 12, M=Matrix.Translation((x + 0.5 * sg, y, 6)) @ Matrix.Rotation(sg * math.pi / 2, 4, "Y"))
    for x in (-30, 0, 30):                # cabin windows in the stern wall (ours)
        y = 129; P.box(x - 6, x + 6, y - 0.2, y + 0.5, -6, 8, 0.2, black(P)); g = plain(P, "ship_pane", (112, 150, 160), 0.12, 0, 0.12, 70); P.box(x - 5, x + 5, y, y + 0.7, -5, 7, 0.1, g)
        for a in (-6.6, -0.6, 5.4): P.box(x + a, x + a + 1.2, y, y + 1.6, -6.6, 8.6, 0.3, goldw(P), "z")
        for a in (-6.6, 0.4, 7.4): P.box(x - 6.6, x + 6.6, y, y + 1.5, a, a + 1.2, 0.3, goldw(P), "x")

# ---- decks ----------------------------------------------------------------------------------------------------------------------------------------------------------
def flat(P, poly, z, slot, across=True):
    F = [V3((x, y, z)) for x, y in poly]; n = (F[1] - F[0]).cross(F[2] - F[0]); F = F if n.z > 0 else F[::-1]; P.face(F, [((p.y / 32, p.x / 32 + 0.3) if across else (p.x / 32, p.y / 32)) for p in F], slot)
def decks(P):
    d = deckw(P); e = [(y, w) for y, w in bow(31)]
    for (ya, wa), (yb, wb) in zip([(2, 64)] + e, e): flat(P, [(-wa, ya), (wa, ya), (wb, yb), (-wb, yb)] if wb > 0 else [(-wa, ya), (wa, ya), (0, yb)], 32, d)
    flat(P, [(-64, 98), (64, 98), (64, 161.5), (-64, 161.5)], 32, d); flat(P, [(-64, 2), (64, 2), (64, 118), (-64, 118)], 0, d, False)
    P.box(-57, 57, 1.0, 3.2, 28.6, 32.5, 0.9, goldw(P), "x"); P.box(-57, 57, 96.6, 99.0, 27.0, 32.6, 0.9, goldw(P), "x")         # edges of both high decks
    def wall_(y, face, holes=()):                                      # cross walls between the decks
        n = 16
        for k in range(n):
            a, b = -56 + 7 * k, -49 + 7 * k; m = (a + b) / 2; top = max([z for c, w, z in holes if abs(m - c) < w / 2] + [0]); P.box(a + 0.12, b - 0.12, y - 0.8, y + 0.8, top, 28.8, 0.3, darkw(P), "z", 32, off=(k * 0.25, 0.07 * k))
    wall_(2.4, 1); doors = [(-24.5, 21, 22), (24.5, 21, 22)]; wall_(98.6, -1, doors)
    for c, w, z in doors:                                             # two arched ways into the hold
        for x0, x1, y0, y1, z0, z1 in ((c - 12, c + 12, 117, 118, 0, 28), (c - 12.6, c - 10.6, 99, 118, 0, 28), (c + 10.6, c + 12.6, 99, 118, 0, 28), (c - 12, c + 12, 99, 118, 24, 28)): P.box(x0, x1, y0, y1, z0, z1, 0.1, P.m("shade"))
        pth = [V3((c - 10.4, 97.4, 0)), V3((c - 10.4, 97.4, 11))] + [V3((c - 10.4 * math.cos(t), 97.4, 11 + 10.4 * math.sin(t))) for t in np.linspace(0, math.pi, 13)[1:-1]] + [V3((c + 10.4, 97.4, 11)), V3((c + 10.4, 97.4, 0))]; P.tube(pth, 1.5, goldw(P), 10, vlen=40)
        for sg in (-1, 1):                                            # the corners above the arch
            for t0, t1 in zip(np.linspace(0, math.pi / 2, 7), np.linspace(0, math.pi / 2, 7)[1:]): F = [V3((c - sg * 10.4 * math.cos(t0), 98, 11 + 10.4 * math.sin(t0))), V3((c - sg * 10.4 * math.cos(t1), 98, 11 + 10.4 * math.sin(t1))), V3((c - sg * 10.4 * math.cos(t1), 98, 24)), V3((c - sg * 10.4 * math.cos(t0), 98, 24))]; P.face(F if (F[1] - F[0]).cross(F[2] - F[0]).y < 0 else F[::-1], [(p.x / 32, p.z / 32) for p in F], darkw(P))
    for sg in (-1, 1):                                                 # waist: side boards and the bench along them
        for k in range(3): P.box(min(sg * 57, sg * 59), max(sg * 57, sg * 59), 2, 98, 0.2 + 7 * k, 6.9 + 7 * k, 0.5, darkw(P), "y", 32, off=(0.25 * k, 0.1 * k))
        P.box(min(sg * 44.5, sg * 57), max(sg * 44.5, sg * 57), 18.4, 97, 13.4, 16, 0.7, d, "y"); P.box(min(sg * 46, sg * 48), max(sg * 46, sg * 48), 18.6, 97, 0, 13.6, 0.3, darkw(P), "y")
        P.box(min(sg * 44.0, sg * 46.0), max(sg * 44.0, sg * 46.0), 18.2, 97, 13.2, 16.3, 0.7, goldw(P), "y")
    for i in range(8):                                                 # the step: eight barrels, staves and silver hoops
        c = (-56 + 16 * i, 10, 0); P.lathe(c, [(6.6, 0), (7.5, 4), (7.8, 8), (7.5, 12), (6.7, 15.4), (6.0, 16), (5.7, 15.2)], darkw(P) if i % 2 else P.m("tan"), 18); P.lathe(c, [(5.8, 15.3), (0.02, 15.4)], P.m("tan"), 18)
        for z, r in ((2.6, 7.35), (12.6, 7.5), (15.2, 6.95)): P.lathe(c, [(r - 0.3, z - 0.8), (r + 0.25, z - 0.7), (r + 0.25, z + 0.7), (r - 0.4, z + 0.8)], steel(P), 18)
    for x, y in ((-17, -69), (0, -51), (17, -69)):                     # gratings
        P.box(x - 8, x + 8, y - 6.5, y + 6.5, 31.9, 32.25, 0.05, P.m("shade"))
        for a in (-8, 6.6): P.box(x + a, x + a + 1.4, y - 6.5, y + 6.5, 31.9, 33.0, 0.3, goldw(P), "y")
        for a in (-6.5, -0.6, 5.3): P.box(x - 7, x + 7, y + a, y + a + 1.2, 31.9, 32.9, 0.3, goldw(P), "x")
        for a in (-4.4, -1.6, 1.2, 4.0): P.box(x + a, x + a + 0.8, y - 6, y + 6, 31.9, 32.7, 0.2, darkw(P), "y")

# ---- beams with noses ----------------------------------------------------------------------------------------------------------------------------------------------
def rails(P):
    X = 60.0; front = -88.0
    for sg in (-1, 1):
        nose(P, sg * X, front, 27, 8.4, 17); nose(P, sg * X, front + 17, 28.5, 7.0, 17.4, 0.85); redline(P, [(sg * (X + 8.1), 155, 20.6), (sg * (X + 8.1), front + 9, 20.6)])
        beam(P, [(sg * X, 160, 42.5), (sg * X, 88, 42.5)]); nose(P, sg * X, 88, 42.5, 8.4, 17); redline(P, [(sg * (X + 8.1), 160, 35.6), (sg * (X + 8.1), 97, 35.6)])
        redline(P, [(sg * (X + 8.1), 161, 50.6), (sg * (X + 8.1), 128, 50.6)]); nose(P, sg * X, 119, 58, 8.4, 17)
    beam(P, [(-X, 119, 58), (-X, 157, 58), (X, 157, 58), (X, 119, 58)]); beam(P, [(-X, front, 27), (-X, 157, 27), (X, 157, 27), (X, front, 27)]); redline(P, [(-X, 166.2, 20.6), (X, 166.2, 20.6)]); redline(P, [(-X - 8, 165.2, 51), (X + 8, 165.2, 51)])
    for x in (-48, -24, 0, 24, 48): bracket(P, (x, 153, 32), (0, 1, 0), 18.5, 2.5)
    P.box(-60, 60, 156, 160, 30, 35, 0.8, goldw(P), "x")
    for sg in (-1, 1):                    # bow: lower beam on the deck edge, upper one on brackets, its end rolls down
        A = V3((sg * 60.5, -93, 0)); B = V3((0, -139, 0)); n = V3((sg * 46, -60.5, 0)).normalized(); at = lambda t, z, o=0.0: A.lerp(B, t) + n * o + V3((0, 0, z)); curve = [at(t, 28.5, 1.6 * math.sin(math.pi * t)) for t in np.linspace(0.0, 1.0, 8)]
        beam(P, curve, BEAM, None, 0.72); redline(P, [q + n * 5.9 + V3((0, 0, -4.8)) for q in curve[:-1]])
        up = [at(t, 52, 1.6 * math.sin(math.pi * t)) for t in np.linspace(0.27, 0.99, 8)]; end = [at(0.12, 45.0), at(0.15, 48.2), at(0.20, 51.0)]; P.tube(end + up, [4.6] * 11, goldw(P), 14, vlen=40); redline(P, [q + n * 4.4 + V3((0, 0, -2.9)) for q in up])
        c = at(0.085, 45.2); t = (B - A).normalized(); P.tube([c + t * (4.2 * math.cos(a)) * 1.0 + V3((0, 0, 4.2 * math.sin(a))) for a in np.linspace(0.1, -math.pi * 1.25, 14)], [4.4 - 0.21 * i for i in range(14)], goldw(P), 12, vlen=40); P.blob(c + V3((0, 0, 0.4)), 2.0, red(P), n=12, m=8)
        for k in range(6): q = at(0.27 + 0.13 * k, 33.4, 1.2); bracket(P, q, n * 0.3, 14.5, 1.45)

# ---- mast, yards, sail ---------------------------------------------------------------------------------------------------------------------------------------------
MY = -14.0
def rig(P):
    P.lathe((0, MY, 0), [(8.4, 32), (8.0, 60), (7.6, 150), (7.4, 270)], own(P, "ship_mast", lambda: G.wood("ship_mast", (188, 114, 44), 9, 71, 512, 0.6, 0.5)), 20, vs=[0, .7, 3, 6]); s = steel(P)
    P.lathe((0, MY, 0), [(9.4, 32), (10.8, 33.4), (10.6, 37), (9.6, 38.6), (8.3, 38.8)], s, 24); P.lathe((0, MY, 0), [(7.4, 267), (9.8, 269.5), (11.0, 272), (11.0, 275), (9.4, 277.2), (6.6, 277.6), (4.2, 282.4), (1.6, 287.6), (0.5, 289.4), (0.02, 289.8)], s, 28)
    for z in (120, 200): P.lathe((0, MY, 0), [(7.5, z - 2), (8.5, z - 1.6), (8.5, z + 1.6), (7.5, z + 2)], black(P), 20)
    yy = MY - 11.5; cl = sailcloth(P); T = [-48.5, -16.2, 16.2, 48.5]
    for z in (252.0, 57.0):
        P.tube([V3((-56, yy, z)), V3((-20, yy, z)), V3((20, yy, z)), V3((56, yy, z))], [2.7, 3.3, 3.3, 2.7], goldw(P), 14, vlen=40)
        for sg in (-1, 1): P.lathe((0, 0, 0), [(2.8, -3), (3.6, -2.4), (3.6, -0.4), (4.4, 0), (5.0, 1.6), (4.4, 3.6), (2.6, 4.9), (0.02, 5.4)], black(P), 16, M=Matrix.Translation((sg * 57, yy, z)) @ Matrix.Rotation(sg * math.pi / 2, 4, "Y"))
        for x in T: [P.tube([V3((x + 0.7 * k, yy + 3.9 * math.cos(a), z + 3.9 * math.sin(a))) for a in np.linspace(0, tau, 13)[:-1]], 0.42, P.m("rope"), 6, closed=True) for k in (-1, 0, 1)]
        P.tube([V3((3, yy + 2, z - 1)), V3((8.8, MY, z)), V3((0, MY + 8.8, z + 0.5)), V3((-8.8, MY, z)), V3((-3, yy + 2, z - 1))], 0.8, P.m("rope"), 7)
    nx, nz = 30, 26; rows = []; uv = []
    for j in range(nz + 1):
        t = j / nz; row = []; u = []
        for i in range(nx + 1):
            s_ = i / nx; b = s_ * 3 % 1 if i < nx else 0.0; sc = math.sin(math.pi * b); x = (-1 + 2 * s_) * (48.5 + 4.6 * math.sin(math.pi * t) ** 0.8); z0 = 59.5 + 7.5 * sc; z1 = 251.0 - 6.0 * sc; z = z0 + (z1 - z0) * t
            tie = math.exp(-((1 - t) / 0.20) ** 2) + math.exp(-(t / 0.16) ** 2); belly = 25 * math.sin(math.pi * min(1, max(0, t * 0.96 + 0.02))) ** 0.85 * (1 - 0.42 * (2 * s_ - 1) ** 2); fold = 2.2 * tie * (0.5 - 0.5 * math.cos(tau * s_ * 3)) + 0.9 * math.sin(tau * (s_ * 3.1 + 0.25 * math.sin(t * 7))) * math.sin(math.pi * t) + 0.5 * math.sin(tau * (s_ * 6 + t * 1.7)) * tie
            row.append(V3((x, yy - 3.2 - belly - fold, z))); u.append((x / 32 + 0.5, z / 64))
        rows.append(row); uv.append(u)
    N = [[None] * (nx + 1) for _ in rows]
    P.grid(rows, uv, cl); back = [[q + V3((0, 0.7, 0)) for q in row] for row in rows]; P.grid(back, uv, cl, True)
    E = rows[0] + [r[-1] for r in rows[1:]] + rows[-1][:-1][::-1] + [r[0] for r in rows[1:-1]][::-1]; P.tube([q + V3((0, 0.35, 0)) for q in E], 0.62, P.m("rope"), 6, closed=True)      # bolt rope round the cloth

# ---- figurehead ----------------------------------------------------------------------------------------------------------------------------------------------------
def figurehead(P):
    V = []; F = {}; c = None; s = white(P); g = yel(P)
    for l in open(os.path.join(HERE, "..", "..", "landstalker", "data", "proxies", "ship_493_fig.obj")):
        if l.startswith("v "): V.append(tuple(float(q) for q in l.split()[1:4]))
        elif l[:2] in ("g ", "o "): c = l[2:].strip()
        elif l.startswith("f "): F.setdefault(c, []).append([int(q.split("/")[0]) - 1 for q in l.split()[1:]])
    for name, fs in F.items():
        ids = sorted({i for f in fs for i in f}); m = {i: k for k, i in enumerate(ids)}; me = bpy.data.meshes.new(name); me.from_pydata([(V[i][0] - 646, 690 - V[i][1], V[i][2]) for i in ids], [], [tuple(m[i] for i in f)[::-1] for f in fs]); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=0.004); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")
        d = o.modifiers.new("D", "DECIMATE"); d.ratio = {"spear": 0.4, "head": 0.42, "body": 0.32, "dress": 0.26}.get(name, 0.24); bpy.ops.object.modifier_apply(modifier="D"); q = Matrix.Translation((0, -2.5, -1.0))
        for p in o.data.polygons: pts = [q @ o.data.vertices[i].co for i in p.vertices]; P.face(pts, [(v.y / 16, v.z / 16) for v in pts], g if name == "spear" else s)
        bpy.data.objects.remove(o)

def ship():
    P = Piece("Ship", 9); hull(P); decks(P); rails(P); rig(P); figurehead(P); return P
P = ship(); o = P.build(44); G.export(o, "Ship"); print("PROP slots", {n: P.s.count(i) for i, n in enumerate(P.names)})
o.data.transform(Matrix.Translation((0, 0, 22))); objs.append(o)          # picture: cut at the water line
t = os.environ.get("TURN"); w = float(os.environ.get("WIDE", "420")); G.group_sheet(objs, "schiff", w, (1500, 1500), ((90, 30),) if not t else tuple((int(q), 30) for q in t.split("+")), samples=20)
