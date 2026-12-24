"""nolekit.py - building kit of KING NOLE'S CAVE (rooms 144..173, tileset 4; the start of the game walks 148..163), read on the ROM pictures 2026-12-24.
Drawn: walls WITHOUT single stones (that is the waterfall shrine): rough red brown earth and rock with dark hollows, clumps of moss where the light falls; floor calm grey stone with a hint of green and a few pebbles; blocks of
pale grey green rock, their dark sides red brown; the lower ways are trodden red brown earth.  User 2026-12-24: 'Gerade die Wand braucht ... schon eine eigene Textur'.
The relief of a wall is ONE height field, 128 x 128 units, that joins itself on all sides: the mesh is really pushed out by it, the picture and the fine relief come from the same field, so light, moss and form always agree.
Wall space as in cavekit.py: face y = 0 looks to -y, x along, z up."""
import math, os
import numpy as np
from mathutils import Vector as V3, Matrix
import gameprop as G
from joinery import own
from groundkit import tilenoise
from crags import cells2
S, PX = 128, 8; N = S * PX
EARTH = np.array((96., 68, 54)); OCHRE = np.array((110., 86, 60)); RED = np.array((86., 54, 48)); HOLLOW = np.array((34., 28, 22)); STONE = np.array((112., 104, 90))
MOSS = np.array((58., 72, 34)); LEAF = np.array((86., 104, 46)); LIGHT = np.array((146., 158, 88))
_F = {}; _B = {}
def smooth(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def grid(): q = (np.arange(N) + .5) / PX; X, Y = np.meshgrid(q, q); return X, Y, tilenoise(X, Y, S)
def blur(h, r):              # r units, joins itself on all sides
    f = np.fft.fftfreq(N) * PX; return np.real(np.fft.ifft2(np.fft.fft2(h) * np.exp(-2 * (np.pi * r) ** 2 * (f[None] ** 2 + f[:, None] ** 2))))
def cushions(seed, sizes):
    """round pads of many sizes, thrown over each other (joins itself on all sides): height 0..1 and a number per pad; no cells side by side, those look like scales"""
    g = np.random.default_rng(seed); H = np.zeros((N, N)); W = np.zeros((N, N))
    for r0, r1, n in sizes:
        for _ in range(n):
            r = g.uniform(r0, r1) * PX; x, y = g.uniform(0, N, 2); e = g.uniform(.75, 1.25); q = g.random(); top = (r / PX / sizes[0][1]) ** .6 * g.uniform(.75, 1.0); R = int(r * 1.3) + 1; ix, iy = np.arange(int(x) - R, int(x) + R + 1), np.arange(int(y) - R, int(y) + R + 1)
            dx, dy = np.meshgrid((ix - x) / r * e, (iy - y) / r / e); h = top * np.sqrt(np.clip(1 - dx ** 2 - dy ** 2, 0, 1)); I = np.ix_(iy % N, ix % N); old = H[I]; W[I] = np.where(h > old, q, W[I]); H[I] = np.maximum(old, h)
    return H, W
def dome(X, Y, s, k, soft=.9): a, w = cells2(X % S, Y % S, S, s, k); return np.sqrt(np.clip(1 - (1 - np.clip(a / soft, 0, 1)) ** 2, 0, 1)), w

def field():
    """the wall (user 2026-12-24: 'A ist am besten ... geht das noch besser?'): height for the mesh, relief for the picture, share of moss, its cushions, hollows, bare stones"""
    if _F: return _F
    X, Y, t = grid(); wx, wy = X + 5 * t(18, 31) + 1.8 * t(6, 33), Y + 5 * t(18, 32) + 1.8 * t(6, 34); a, wa = dome(wx, wy, 26, 41, 1.0); ridge = lambda s, k: np.clip(1 - np.abs(t(s, k)) * 1.5, 0, 1) ** 1.3
    big = 4.2 * a * (.35 + .95 * wa) + 2.8 * ridge(16, 47) + 1.7 * ridge(8, 48) * (.4 + .6 * a) + 1.6 * t(32, 43); lo, hi = np.percentile(big, (3, 97)); h = np.clip((big - lo) / (hi - lo), 0, 1)
    big = blur(7.6 * h - 2.2 * (1 - smooth(h, 0, .30)), .7)                                                  # a few places go deep
    b, wb = dome(wx + 9, wy + 4, 5.2, 44, .6); stone = smooth(b, .15, .95) * smooth(wb, .84, .90) * smooth(h, .25, .5)            # single stones stick in the earth
    up = -np.gradient(blur(big, 1.4), axis=0) * PX; want = .55 * up + .55 * t(21, 75) + .60 * t(9, 76) + .24 * t(3, 79) + .40 * h; moss = smooth(want, .54, 1.02) * smooth(h, .22, .46)
    cushion, wc = cushions(61, ((2.6, 4.4, 430), (1.6, 2.5, 1100), (.8, 1.3, 2200))); moss = smooth(moss + .55 * (cushion - .5) * smooth(moss, 0, .25), .22, .55)              # moss: round pads, single ones at the edge
    fur = .6 * t(.9, 77) + .5 * t(.45, 78)
    crumbs, wq = dome(X, Y, 2.9, 63, .8); earth = .50 * (1 - np.abs(t(3.2, 49))) + .34 * t(1.8, 45) + .16 * t(.8, 46) + .40 * crumbs * smooth(wq, .55, .7); mesh = big + .8 * stone + 1.0 * blur(moss, 1.0)
    _F.update(mesh=mesh, fine=earth * (1 - moss) + .7 * stone + moss * (2.6 * cushion + .26 * fur), moss=moss, cushion=cushion, pad=wc, fur=fur, h=h, up=up, stone=stone); return _F

def wall_mat(P):
    def make():
        F = field(); X, Y, t = grid(); h, moss, cu = F["h"], F["moss"], F["cushion"]; H = F["mesh"] + F["fine"] * .6; dark = np.clip((blur(H, 1.2) - H) * .12 + (blur(H, 4.5) - H) * .10, -.16, .60)      # what lies lower than round about gets less light
        lay = lambda c, m, col: c * (1 - np.clip(m, 0, 1)[..., None]) + col * np.clip(m, 0, 1)[..., None]
        c = np.ones((N, N, 3)) * EARTH; c = lay(c, .75 * smooth(t(26, 74) + .4 * t(6, 73), .05, .7), OCHRE); c = lay(c, .75 * smooth(-t(26, 74) + .5 * t(9, 72), .1, .8), RED); c = c * (1 + .13 * t(7, 71) + .10 * t(1.8, 70) + .07 * t(.6, 69))[..., None]
        c = lay(c, .38 * blur(F["stone"], .5), STONE * (1 + .14 * t(3, 68))[..., None]); c = lay(c, .30 * smooth(t(12, 67) + .4 * h, .3, .9) * (1 - moss), MOSS)              # a green film round the cushions
        g = MOSS * (.50 + .72 * cu + .30 * (F["pad"] - .5))[..., None]; g = lay(g, .85 * smooth(cu + .10 * F["fur"], .40, .92), LEAF * (1 + .12 * F["fur"])[..., None]); g = lay(g, .75 * smooth(cu + .18 * F["fur"] + .14 * np.clip(F["up"], -1, 1.5) + .16 * t(16, 66), .70, 1.10), LIGHT); c = lay(c, smooth(moss, .05, .55), g)
        c = lay(c * (1 - dark)[..., None], .80 * (1 - smooth(h, .02, .30)) * (1 - moss), HOLLOW); mid = blur(F["mesh"], .5) - blur(F["mesh"], 2.2)
        return G.material("nole_wall", c, .95, normal=(F["fine"] + mid * .5) * 2.5)
    return own(P, "nole_wall", make)

def wall(P, L, z0, z1, M=Matrix.Identity(4), u0=0.0, step=2.1, close=(), holes=(), grooves=()):
    """a wall from x 0 to L; close = ('a', 'b') ends that run back to the face (corners); holes = [(middle, floor)] round cave mouths 30 wide, 42 high"""
    P2 = []; H = field()["mesh"]; s = wall_mat(P); n, m = max(2, round(L / step)), max(2, round((z1 - z0) / step)); rows = []; uv = []
    at = lambda u, v: float(H[int(v % S * PX) % N, int(u % S * PX) % N])
    for j in range(m + 1):
        zj = z0 + (z1 - z0) * j / m; row = []; q = []; P2.append([])
        for i in range(n + 1):
            x = L * i / n; z = zj; k = 1.0
            if holes:                                    # points near an opening go onto its edge
                d, ex, ez = way_out(x, z, holes)
                if d < step * .8: x, z = ex, max(ez, z0)
            P2[-1].append((x, z)); u = u0 + x
            k = 1 - .65 * float(smooth(np.array(z - z1), -9.0, 0.0))                  # the upper edge is calm, no spikes against the dark
            for gm, gw in grooves: k *= .06 + .94 * float(smooth(np.array(abs(x - gm)), gw, gw + 9))      # the bed a waterfall has washed out
            if "a" in close: k = min(k, x / 5)
            if "b" in close: k = min(k, (L - x) / 5)
            row.append(M @ V3((x, -at(u, z) * min(1, k), z))); q.append((u / S, z / S))
        rows.append(row); uv.append(q)
    for j in range(len(rows) - 1):
        for i in range(n):
            if holes and all(way_out(px, pz, holes)[0] < .05 for px, pz in (P2[j][i], P2[j][i + 1], P2[j + 1][i + 1], P2[j + 1][i])): continue
            P.face([rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]], [uv[j][i], uv[j][i + 1], uv[j + 1][i + 1], uv[j + 1][i]], s)
def outline(a, m):           # the opening of a way out: angle from its middle -> radius; never round, never the same twice
    c, s_ = math.cos(a), math.sin(a); r = 15.2 / max(abs(c), .42) if s_ < 0 else 1 / math.sqrt((c / 15.2) ** 2 + (s_ / 17.5) ** 2); return min(r, 30.0) * (1 + .045 * math.sin(3 * a + m) + .035 * math.sin(7 * a + 2 * m))
def way_out(x, z, holes):
    """(distance to the nearest opening, < 0 inside; the point of its edge that is nearest)"""
    best = (99.0, x, z)
    for m, f, *k in holes:
        k = k[0] if k else 1.0; dx, dz = x - m, z - f - 24 * k; r = math.hypot(dx, dz) or .01; R_ = outline(math.atan2(dz, dx), m) * k; d = r - R_
        if d < best[0]: best = (d, m + dx / r * R_, f + 24 * k + dz / r * R_)
    return best
def mouth(P, x, z, M, g, depth=30.0, size=1.0):
    """the way out of a room: the wall itself bends into a dark passage; at its feet a few fallen lumps"""
    v = own(P, "nole_dark", lambda: G.material("nole_dark", np.full((8, 8, 3), (7., 6, 6)), 1.0)); e = wall_mat(P); n = 40; A = [-math.pi / 2 + 2 * math.pi * i / n for i in range(n + 1)]; u = g.random()
    def ring(y, q): return [M @ V3((x + math.cos(a) * outline(a, x) * q * size, y + .8 * math.sin(5 * a + x), z + max(-1.5, 24 * size + math.sin(a) * outline(a, x) * q * size))) for a in A]
    R = [ring(y, q) for y, q in ((-5.2, 1.03), (-1.0, .97), (5, .93), (12, .90), (depth, .88))]
    for k in range(4):
        for i in range(n): P.face([R[k][i + 1], R[k][i], R[k + 1][i], R[k + 1][i + 1]], [(u + (i + a) * .021, .3 + (k + b) * .045) for a, b in ((1, 0), (0, 0), (0, 1), (1, 1))], e if k < 3 else v)
    P.face([p for p in R[4][:-1]][::-1], [(0, 0)] * n, v); P.face([p for p in R[4][:-1]], [(0, 0)] * n, v)
    for a, b, r in () if size > 1 else ((-17.5, 2, 5.0), (-21, 1, 3.4), (18.5, 1.5, 4.2), (17, 0, 2.6), (-14.5, 0, 2.2)): ball(P, M @ V3((x + a + g.uniform(-1, 1), -6.0 - g.uniform(0, 2), z + b)), r * g.uniform(.85, 1.15), g, g.random() < .35)
def ball(P, c, r, g, moss=False):
    """whole lump of the wall's own stuff, for edges and mouths"""
    s = wall_mat(P); F = field(); K = [(V3(g.normal(size=3)), g.uniform(0, 6.28)) for _ in range(4)]; best = None
    for _ in range(40):
        i, j = g.integers(0, N, 2); q = F["moss"][j, i] if moss else -F["moss"][j, i] - (F["h"][j, i] < .4)
        if best is None or q > best[0]: best = (q, i / N, j / N)
    _, u, v = best; n, m = 10, 7; rows = []; uv = []
    for i in range(m + 1):
        t = math.pi * i / m; row = []; q = []
        for j in range(n + 1): a = 2 * math.pi * (j % n) / n; d = V3((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), -math.cos(t))); k = 1 + .09 * sum(math.sin(1.9 * d.dot(w) + f) for w, f in K); row.append(c + d * r * k); q.append((u + (d.x + d.y) * r / S * .7, v + d.z * r / S))
        rows.append(row); uv.append(q)
    P.grid(rows, uv, s)

def lip(P, a, b, z, g, slot=None):
    """edge of a step: one worn stone edge that runs on, with a joint and a chipped place now and then; a -> b with the drop on the right"""
    a, b = V3(a), V3(b); d = (b - a).normalized(); n = V3((d.y, -d.x, 0)); L = (b - a).length; x = 0.0
    while x < L - .2:
        w = g.uniform(18, 40); w = L - x if L - x - w < 12 else w; m = max(3, round(w / 2.6)); K = g.uniform(0, 6.28, 4); drop = g.uniform(-.35, .1); rows = []; uv = []
        for i in range(m + 1):
            t = i / m; q = x + w * t; e = min(1, .35 + 6 * t, .35 + 6 * (1 - t)); c = .45 * math.sin(q * .31 + K[0]) + .3 * math.sin(q * .83 + K[1]) + .2 * math.sin(q * 1.9 + K[2]); o = (1.5 + c) * (.5 + .5 * e); rows.append([a + d * q + n * y + V3((0, 0, z + v)) for y, v in ((-5.5, .06), (-2.6, .34 + drop + .15 * c), (o - .9, .30 + drop + .1 * c), (o, -.5 + drop), (o + .1, -2.2 + .5 * c), (o - .7, -4.2 + .8 * c), (-.5, -5.4 + .8 * c))]); uv.append([((a.x + d.x * q + (n.x * y if abs(n.x) > .5 else 0)) / S + (y + 20) / S * abs(n.y), (a.y + d.y * q) / S * abs(d.y) + (y + 9) / S * abs(d.x)) for y in (-5.5, -2.6, .5, 1.9, 3.6, 5.6, 7.0)])
        P.grid(rows, uv, floor_mat(P) if slot is None else slot); x += w

def edge_mat(P, k=0):
    k %= 4
    def make():
        q = (np.arange(256) + .5) / 8; X, Y = np.meshgrid(q, q); t = tilenoise(X, Y, 32); c = np.array((126., 126, 116)) * (.98, .90, 1.06, .94)[k] * (1 + .10 * t(8, 1 + 9 * k) + .08 * t(3.2, 2 + 9 * k) + .05 * t(.8, 3))[..., None]; m = np.clip(t(8, 4 + 9 * k) + .5 * t(3.2, 5) - .35, 0, 1)[..., None] * .7; c = c * (1 - m) + np.array((86., 104, 52)) * m
        return G.material("nole_edge_%d" % k, c, .92, normal=(t(3.2, 2 + 9 * k) + .6 * t(.8, 3)) * 1.2)
    return own(P, "nole_edge_%d" % k, make)
def earth_mat(P):
    """trodden red brown earth of the lower ways"""
    def make():
        X, Y, t = grid(); c = np.array((104., 74, 60)) * (1 + .12 * t(16, 101) + .09 * t(5, 102) + .07 * t(1.2, 103) + .04 * t(.5, 104))[..., None]; b, w = dome(X, Y, 3.2, 105, .7); k = (b * smooth(w, .82, .88))[..., None]; c = c * (1 - .5 * k) + np.array((134., 118, 100)) * .5 * k; m = smooth(t(16, 106) + .6 * t(4, 107), .45, 1.1)[..., None] * .55
        return G.material("nole_earth", c * (1 - m) + MOSS * 1.15 * m, .96, normal=(.5 * t(5, 102) + .35 * t(1.2, 103) + 1.0 * k[..., 0]) * 1.4)
    return own(P, "nole_earth", make)

def bank_field():
    """wet bed rock beside the river (163 167 168 169; user 2026-12-24: 'definitiv einen eigenen Boden'): one piece without joints, thin layers worn into low ledges that run in waves across, hollows where water stands"""
    if _B: return _B["bank"]
    X, Y, t = grid(); n = 16; w = (Y + 4.2 * t(32, 201) + 3.2 * t(12, 202) + 1.6 * t(5, 203)) / S * n; f = w - np.floor(w); row = np.floor(w).astype(int) % n; R = np.random.default_rng(21).uniform(.45, 1.1, n)[row]; ledge = smooth(f, 0, .16) * (1 - .85 * smooth(f, .16, 1.0)); w2 = (Y + 1.5 * t(16, 204) + .9 * t(4, 205)) / S * 47; f2 = w2 - np.floor(w2)
    big = .95 * ledge * R * np.clip(.55 + .8 * t(18, 206), .1, 1.2) + .75 * t(26, 207) + .30 * t(9, 208); fine = .30 * smooth(f2, 0, .3) * (1 - smooth(f2, .3, 1)) * np.clip(.5 + t(7, 209), 0, 1) + .22 * t(2.4, 210) + .14 * t(.9, 211); big = big - big.max(); _B["bank"] = (big, fine, ledge * R); return _B["bank"]
def pave_mat(P, bank=False):
    name = "nole_bank" if bank else "nole_wet_rock"
    def make():
        X, Y, t = grid(); big, fine, edge = bank_field(); H = big + fine; dark = np.clip((blur(H, 1.0) - H) * .55 + (blur(H, 4.0) - H) * .22, -.25, .5); lay = lambda c, m, col: c * (1 - np.clip(m, 0, 1)[..., None]) + np.array(col, float) * np.clip(m, 0, 1)[..., None]
        c = np.ones((N, N, 3)) * np.array((54., 69, 71)) * (1 + .12 * t(20, 212) + .10 * t(5, 213) + .07 * t(1.2, 214) + .05 * t(.5, 215))[..., None]; c = lay(c, .46 * smooth(edge, .45, 1.0) * np.clip(.35 + 1.5 * t(9, 216), 0, 1), (112, 124, 120)); c = lay(c, .7 * smooth(-big - 1.6, 0, 1.1), (30, 48, 52)); c = c * (1 - dark)[..., None]
        r = np.random.default_rng(6); chips = np.zeros((N, N))                                    # light chips of stone, longer than wide, along the layers
        for _ in range(1300): x, y = r.integers(0, N, 2); l = int(r.uniform(3, 8)); h = int(r.uniform(2, 4)); chips[np.ix_((np.arange(h) + y) % N, (np.arange(l) + x) % N)] = r.uniform(.5, 1)
        c = lay(c, .75 * blur(chips, .05), (206, 212, 204)); m = smooth(t(15, 217) + .6 * t(4, 218) + (.95 if bank else 0), .55, 1.25); c = lay(c, m * .8, MOSS * 1.12); c = lay(c, m * smooth(t(1.6, 219), .1, .8) * .7, LIGHT)
        return G.material(name, c, .46 if not bank else .8, normal=(fine * 2.6 + (big - blur(big, 2.5)) * 1.0 + chips * .25 + m * .3 * t(.9, 220)) * 1.5)
    return own(P, name, make)
def bank_floor(P, cells, z):
    """the bed rock as a real surface: its ledges stand up to half a unit out of the level he walks on, the hollows go down"""
    H = bank_field()[0]; s = pave_mat(P); up = .5
    def at(x, y): e = min(1.0, min(min(d) for d in [(8.0,)])); return V3((x, y, z + up * e + .85 * float(H[int(y % S * PX) % N, int(x % S * PX) % N])))
    n = 6
    for cx, cy in cells:
        q = [[at(16 * cx + 16 * i / n, -16 * cy - 16 + 16 * j / n) for i in range(n + 1)] for j in range(n + 1)]
        for j in range(n):
            for i in range(n): f = [q[j][i], q[j][i + 1], q[j + 1][i + 1], q[j + 1][i]]; P.face(f, [(v.x / S, v.y / S) for v in f], s)
def pale_stones(P, x, y, z, g, big=True):
    """pale worn stones with moss at their foot, as they lie on the bank: one large with small ones round it, or two small ones"""
    def make():
        q = (np.arange(384) + .5) / 12; X, Y = np.meshgrid(q, q); t = tilenoise(X, Y, 32); c = np.array((186., 188, 172)) * (1 + .11 * t(8, 1) + .10 * t(2.6, 2) + .06 * t(.7, 3))[..., None]; m = smooth(t(8, 4) + .7 * t(2.6, 5), .15, .8)[..., None] * .85; c = c * (1 - m) + np.array((92., 112, 48)) * (1 + .2 * t(.7, 6))[..., None] * m; return G.material("nole_pale", c, .85, normal=(t(2.6, 2) + .5 * t(.7, 3)) * 1.2)
    s = own(P, "nole_pale", make); L = [(0, 0, g.uniform(4.2, 5.6))] if big else []
    for _ in range(int(g.integers(3, 6)) if big else int(g.integers(2, 4))): a, d = g.uniform(0, 6.28), g.uniform(5.0, 9.5) if big else g.uniform(1.5, 6); L.append((d * math.cos(a), d * math.sin(a), g.uniform(1.0, 2.3)))
    for dx, dy, r in L:
        K = [(V3(g.normal(size=3)), g.uniform(0, 6.28)) for _ in range(5)]; n, m = (18, 9) if r > 3 else (11, 6); rows = []; uv = []; u0, v0 = g.random(2); sx, sy = g.uniform(.9, 1.2, 2)
        for i in range(m + 1):
            t = math.pi / 2 * i / m; row = []; q = []
            for j in range(n + 1): a = 2 * math.pi * (j % n) / n; d = V3((math.cos(a) * math.cos(t) ** .8, math.sin(a) * math.cos(t) ** .8, math.sin(t))) if i < m else V3((0, 0, 1)); k = 1 + .07 * sum(math.sin(2.1 * d.dot(w) + f) for w, f in K) + .05 * math.sin(6 * a + K[0][1]) * math.cos(t); row.append(V3((x + dx + d.x * r * sx * k, y + dy + d.y * r * sy * k, z - .8 + d.z * r * .86 * k))); q.append((u0 + d.x * r / 32, v0 + (d.y + d.z) * r / 32))
            rows.append(row); uv.append(q)
        P.grid(rows, uv, s)
def carpet(P, x0, y0, x1, y1, z, ends="NS"):
    """deep red carpet with a field of small light points, a dark band and white rings in the corners (rooms 163, 165); game units, y south"""
    W, L = x1 - x0, y1 - y0; name = "nole_carpet_%d_%d" % (W, L)
    def make():
        k = 8; X, Y = np.meshgrid((np.arange(int(W * k)) + .5) / k, (np.arange(int(L * k)) + .5) / k); r = np.random.default_rng(int(W * 3 + L)); c = np.ones((*X.shape, 3)) * np.array((142., 16, 26)); lay = lambda c, m, col: c * (1 - np.clip(m, 0, 1)[..., None]) + np.array(col, float) * np.clip(m, 0, 1)[..., None]; e = np.minimum(np.minimum(X, W - X), np.minimum(Y, L - Y)); b = min(15.0, W / 2)
        band = smooth(b - e, -.3, .3); c = lay(c, band, (108, 10, 20)); c = lay(c, np.clip(1 - np.abs(e - 1.8) / .5, 0, 1) + np.clip(1 - np.abs(e - b) / .5, 0, 1) * (W > 32), (206, 160, 84))
        u, v = (X - W / 2) / 6 % 1 - .5, (Y - L / 2) / 6 % 1 - .5; c = lay(c, smooth(-np.hypot(u, v) * 6, -1.25, -.75) * (1 - band), (236, 170, 178)); u2, v2 = ((X - W / 2) / 6 + .5) % 1 - .5, ((Y - L / 2) / 6 + .5) % 1 - .5; c = lay(c, smooth(-np.hypot(u2, v2) * 6, -1.5, -1.0) * (1 - band), (84, 6, 16))
        nx, ny = 2, max(2, round(L / 48) + 1)
        for i in range(nx):
            for q in range(ny):
                cx = b / 2 + .9 if i == 0 else W - b / 2 - .9; cy = b / 2 + .9 + (L - b - 1.8) * q / (ny - 1); d = np.hypot((X - cx), (Y - cy) * 1.0); c = lay(c, np.clip(1.3 - np.abs(d - 3.7) / .55, 0, 1), (244, 226, 226)); c = lay(c, smooth(-d, -1.9, -1.3), (214, 40, 56))
        thr = .5 + .5 * np.sin(X * 12.6); rr = np.sin(Y * 12.6 + 3.1 * (np.floor(X * 2) % 2)); c = c * (1 + .06 * thr + .05 * rr + r.normal(0, .035, X.shape))[..., None]; c = c * (.88 + .12 * smooth(e, 0, 5))[..., None]
        return G.material(name, c[::-1], .96, normal=(.5 * thr + .4 * rr) * .8)
    s = own(P, name, make); nx, ny = max(3, int(W / 6)), max(3, int(L / 6)); rows = []; uv = []
    for j in range(ny + 1):
        y = y1 - L * j / ny; rows.append([V3((x0 + W * i / nx, -y, z + .55 + .16 * math.sin(i * 1.7 + j * .9) + .12 * math.sin(j * 2.3))) for i in range(nx + 1)]); uv.append([(i / nx, j / ny) for i in range(nx + 1)])
    P.grid(rows, uv, s); side = own(P, "nole_carpet_edge", lambda: G.material("nole_carpet_edge", np.ones((8, 8, 3)) * np.array((92., 10, 18)), 1.0))
    for A in (rows[0][::-1], rows[-1], [r_[0] for r_ in rows], [r_[-1] for r_ in rows][::-1]):
        for a, b in zip(A, A[1:]): P.face([b, a, V3((a.x, a.y, z - .1)), V3((b.x, b.y, z - .1))], [(0, 0), (1, 0), (1, 1), (0, 1)], side)
def tablet(P, M, x, z):
    """stone tablet with writing in the wall (room 149)"""
    def make():
        k = 12; X, Y = np.meshgrid((np.arange(16 * k) + .5) / k, (np.arange(16 * k) + .5) / k); r = np.random.default_rng(4); c = np.ones((16 * k, 16 * k, 3)) * np.array((104., 112, 116)) * (1 + r.normal(0, .03, (16 * k, 16 * k)))[..., None]; ink = np.zeros(X.shape)
        for row in range(4):
            for col in range(7):
                cx, cy = 2.6 + col * 1.8, 12.6 - row * 2.9
                for _ in range(3): a = r.integers(0, 4) * math.pi / 4; px, py = cx + r.uniform(-.4, .4), cy + r.uniform(-.7, .7); u = (X - px) * math.cos(a) + (Y - py) * math.sin(a); v = -(X - px) * math.sin(a) + (Y - py) * math.cos(a); ink = np.maximum(ink, np.clip(1.4 - np.abs(v) / .17, 0, 1) * (np.abs(u) < .72))
        return G.material("nole_tablet", c * (1 - .72 * ink)[..., None], .85, normal=-ink * 2.4)
    s = own(P, "nole_tablet", make); e = edge_mat(P, 2); P.box(x - 9.4, x + 9.4, -9.2, -2, z - 9.4, z + 9.4, .9, e, "x", 32, M=M); P.face([M @ V3((x + a, -9.4, z + b)) for a, b in ((-8, -8), (8, -8), (8, 8), (-8, 8))], [(0, 0), (1, 0), (1, 1), (0, 1)], s)
def river(P, cells, z, way):
    """water that runs; way = (cell, (x, south)) where it goes there"""
    from groundkit import current
    F = current(cells); c, (dx, dy) = way; k = -1 if F[c][0] * dx + F[c][1] * dy < 0 else 1; F = {q: (k * v[0], k * v[1]) for q, v in F.items()}
    def uv(px, py): L = [F[q] for q in {(math.floor((px + a) / 16), math.floor((-py + b) / 16)) for a in (-.1, .1) for b in (-.1, .1)} if q in F] or [(0, 0)]; return (.5 + .5 * sum(q[0] for q in L) / len(L), .5 - .5 * sum(q[1] for q in L) / len(L))
    s = own(P, "flow_nole", lambda: G.material("flow_nole", np.ones((8, 8, 3)) * np.array((20., 90, 100)), .1))
    for x, y in cells:
        for i in range(2):
            for j in range(2): a, b, h = 16 * x + 8 * i, -16 * y - 16 + 8 * j, 8; P.face([V3((a, b, z)), V3((a + h, b, z)), V3((a + h, b + h, z)), V3((a, b + h, z))], [uv(a, b), uv(a + h, b), uv(a + h, b + h), uv(a, b + h)], s)

def floor_mat(P):
    """calm grey stone: large worn plates that hardly stand out, a breath of moss in the joints"""
    def make():
        X, Y, t = grid(); a, w = cells2((X + 2 * t(11, 81)) % S, (Y + 2 * t(11, 82)) % S, S, 21, 83); j = 1 - smooth(a, .02, .10); c = np.array((112., 112, 106)) * ((.90 + .18 * w) * (1 + .07 * t(16, 84) + .06 * t(4, 85) + .05 * t(1.0, 86) + .03 * t(.5, 87)))[..., None]
        lay = lambda c, m, col: c * (1 - np.clip(m, 0, 1)[..., None]) + np.array(col, float) * np.clip(m, 0, 1)[..., None]; c = lay(c, .42 * j, (74, 74, 64)); c = lay(c, .55 * smooth(t(13, 88) + .5 * t(4, 89) + .7 * j, .55, 1.3), (98, 112, 62))
        return G.material("nole_floor", c, .92, normal=(smooth(a, 0, .16) * 1.6 + .5 * t(4, 85) + .25 * t(1.0, 86)) * 1.3)
    return own(P, "nole_floor", make)

def block_mat(P):
    """faces of the blocks towards the light: pale grey green rock, broken upright"""
    def make():
        X, Y, t = grid(); a, w = cells2((X + 1.5 * t(8, 91)) % S, (Y * .5 + 1.5 * t(8, 92)) % S, S, 8, 93); h = np.sqrt(np.clip(1 - (1 - np.clip(a / .7, 0, 1)) ** 2, 0, 1)); c = np.array((112., 118, 98)) * ((.62 + .46 * h + .16 * (w - .5)) * (1 + .08 * t(5, 94) + .05 * t(1, 95)))[..., None]
        m = np.clip(t(9, 96) * 1.3 + .1, 0, 1)[..., None] * .5; c = c * (1 - m) + np.array((92., 106, 66)) * m; return G.material("nole_block", c, .92, normal=(h * 2.6 + .3 * t(1, 95)) * 1.2)
    return own(P, "nole_block", make)

def rubble(P, x, y, z, r, g, moss=False):
    """a lump of the wall that has come down; moss = a cushion instead"""
    s = wall_mat(P); K = [(V3(g.normal(size=3)), g.uniform(0, 6.28)) for _ in range(4)]; F = field(); n, m = 10, 5; best = None
    for _ in range(40):                                  # a place of the picture that is bare / mossy
        i, j = g.integers(0, N, 2); q = F["moss"][j, i] if moss else -F["moss"][j, i] - (F["h"][j, i] < .4)
        if best is None or q > best[0]: best = (q, i / N, j / N)
    _, u0, v0 = best; rows = []; uv = []; sx, sy, sz = r * g.uniform(.9, 1.25), r * g.uniform(.8, 1.1), r * (.55 if moss else g.uniform(.6, .85))
    for i in range(m + 1):
        t = math.pi / 2 * i / m; row = []; q = []
        for j in range(n + 1):
            a = 2 * math.pi * (j % n) / n; d = V3((math.cos(a) * math.cos(t), math.sin(a) * math.cos(t), math.sin(t))) if i < m else V3((0, 0, 1)); k = 1 + .10 * sum(math.sin(1.9 * d.dot(w) + f) for w, f in K); row.append(V3((x + d.x * sx * k, y + d.y * sy * k, z - .3 * r * .4 + d.z * sz * k))); q.append((u0 + d.x * sx / S, v0 + d.y * sy / S))
        rows.append(row); uv.append(q)
    P.grid(rows, uv, s)
def foot(P, x0, y0, x1, y1, z, g, dense=1.0):
    """lumps and moss along the foot of a wall from (x0, y0) to (x1, y1), so wall and floor grow together; the room lies to the right of the way (y north)"""
    d = V3((x1 - x0, y1 - y0, 0)); L = d.length; d /= L; n = V3((d.y, -d.x, 0)); t = 0.0
    while t < L:
        r = g.uniform(1.2, 4.4) if g.random() < .75 else g.uniform(4.2, 6.4); p = V3((x0, y0, 0)) + d * t + n * (7.5 + g.uniform(-1.5, 4.0) - r * .3); rubble(P, p.x, p.y, z, r, g, g.random() < .42); t += r * g.uniform(1.0, 2.4) / dense
