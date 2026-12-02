#!/usr/bin/env python3
"""LIGHT SHAPE: the upper right cliff of room 465 (under the walkway x 34..35, y 18..29), 2026-11-30 (GitHub #21 water survey, user marked the strip of water that
the light took for a rock face).  STATUS: in the game data since 2026-11-30 (user OK on the previews and on the
pictures of test programs: water only = variant A, with the v2 foot = C, with the v3 foot = this one).  Replaces cliffedge_465_0 / _1 of proxy_cliff_rooms.py (do not run that one for 465 again).

Problem: the river is ONE plane at -32 (shore measured at -31..-33 in almost all lower rows).  cliffedge_465_0 (proxy_cliff_rooms.py) is a vertical block x 35..36 down to -32,
but the drawn shore on that plane lies at x = 34 (rows 21..30) and x = 35 (rows 18..21), exactly on cell lines (columns U 1216..1456, +- 0.06 cells): the block's lowest
part covers a 32 / 16 unit wide strip of drawn water.  The rule of 2026-11-27 stays: the face follows the WALKWAY edge, nothing stands in front of it.

Measured on the drawing (romrender picture, U = 16 (x - y) + 1184, V = 8 (x + y) - z; scratch ~/Project-Friday-Test/lktest/fels465):
  * CREASE between the bright +y face (plane y = 30) and the dark +x face (best bright | dark split, 20 px each side): upright under the walkway corner down to z 74
    (U 1286..1287, the corner itself is 1280), then x 35.44 at z 26, 34.44 at z 10 / 2, 34.50 at z -6, 34.38 at z -15, foot x 34 at -32.  Not used: V 466 (weak step,
    x 37.4) and V 474 / 482 / 490 (another bright | dark step further left, x 33.6..33.9).
    -> front x(z) = 36 - D (1 - smoothstep((z + 32) / 92)), D = 2: upright from z 60 up, steepest 0.52 cells per 16 units (below 1 = the whole face stays visible).
    Between the crease and the right end only the foot line is measured; the same profile is ASSUMED there.
  * FOOT STEP at y = 21 (foot x 34 for y >= 21, 35 below): v3 = spread over 1.4 cells (y 20.45 .. 21.85), next to it a straight undercut of 0.8 cells per 16 units that
    becomes the s curve above over y 23 .. 30; the v2 shoulder faced the sun in the shadow of the rock above = a dark patch (see front()).
  * RIGHT END (the last drawn rock pixel per row, SIL): the rock ends at y = 21.0 under the walkway and at y = 18 at the foot; the walkway goes on to y = 18 as a thin
    plate (drawn with black below it; 4 units thick here).
One closed shell without inner faces (a joint inside a wall plane drew a bright line, 505).  cliffedge_465_1 loses its cell (34, 29) to this model: rectangle (31..33, 29).
Run: python3 remake/recipes/proxy_cliff_465.py --out DIR [--context]   -> DIR/cliff_465_lean.obj, DIR/cliffedge_465_1b.obj (and with --context a wider scene old / new for
the clay preview).  Only our own geometry.  Checks printed: closed shell, volume, outline against the measured points."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); PROX = os.path.join(HERE, "..", "..", "landstalker", "data", "proxies")
L = -32.0; TOPZ = 60.0; DECK = 80.0; PLATE = 76.0; HIGH = 96.0; XB = 34.0; XF = 36.0; Y0 = 18.0; Y1 = 30.0; YS = 21.0; YH = 25.0
SIL = [(376, 1424), (380, 1428), (384, 1430), (388, 1431), (392, 1435), (396, 1436), (400, 1439), (404, 1439), (408, 1439), (412, 1439), (416, 1440), (420, 1444),
       (424, 1446), (428, 1447), (432, 1451), (436, 1452), (440, 1455), (444, 1455), (448, 1455), (452, 1455)]   # (V, U) of the last rock pixel


def ss(t): t = min(max(t, 0.0), 1.0); return t * t * (3 - 2 * t)
def lean(z): return 1.0 - ss((z - L) / (TOPZ - L))   # 1 at the foot, 0 from TOPZ up


SLOPE, WIDTH, SHIFT, SOFT = 0.8, 1.4, 0.15, 0.5   # v3: undercut slope (cells per 16 units), length of the foot step along y, its shift off y = 21, rounding
YA, YB = 23.0, 30.0                               # the profile near the step changes to the measured crease profile of y = 30 over these rows


def ramp(u, r=0.2):
    """0..1, straight middle, rounded ends"""
    u = min(max(u, 0.0), 1.0); k = 1 / (1 - r)
    return k * u * u / (2 * r) if u < r else (1 - k * (1 - u) ** 2 / (2 * r) if u > 1 - r else k * (u - r / 2))


def smin(a, b, t):
    """rounded minimum"""
    d = a - b
    return min(a, b) if abs(d) >= t else (a + b) / 2 - (d * d + t * t) / (4 * t)


def front(y, z):
    """the +x face: x in cells.  v3 (2026-11-30): near the foot step (35 -> 34 at y = 21) a straight undercut of SLOPE instead of the s curve: the step's surface then also
    looks down, away from the sun.  v2's upright shoulder was the only part of the wall that faced the sun at 11..15 h, in the shadow of the rock above = a dark patch
    with a straight edge at U 1408 (proved pixel by pixel)."""
    p = smin(XF, 35.0 - ramp((y - (YS + SHIFT - WIDTH / 2)) / WIDTH) + SLOPE * (z - L) / 16, SOFT); t = ss((y - YA) / (YB - YA))
    return max(p * (1 - t) + (XF - 2 * lean(z)) * t, XB + 0.02)


def _end_points():
    """the right end on the front face (D = 1 there): [(z, y)] from the silhouette points"""
    out = []
    for V, U in SIL:
        d = (U + 1 - 1184) / 16.0; lo, hi = L, DECK   # + 1: the right border of the pixel
        g = lambda z: 8 * (2 * front(Y0, z) - d) - V - z
        for _ in range(60):
            mid = (lo + hi) / 2
            if g(lo) * g(mid) <= 0: hi = mid
            else: lo = mid
        z = (lo + hi) / 2; out.append((z, front(Y0, z) - d))
    out.sort(); pts = [(L, Y0)]   # the foot corner (35, 18)
    for z, y in out:
        if z > L + 4: pts.append((z, y))
    pts.append((DECK, YS)); out = []
    for z, y in sorted(pts): out.append((z, min(max(y, Y0, out[-1][1] if out else Y0), YS)))   # never leans forward again
    return out
END = _end_points()


def yend(z):
    for (a, ya), (b, yb) in zip(END, END[1:]):
        if z <= b: return ya + (yb - ya) * (z - a) / (b - a) if b > a else yb
    return YS


class Shell:
    def __init__(self): self.V, self.F, self.ix = [], [], {}
    def v(self, x, y, z):
        k = (round(16 * x, 3), round(16 * y, 3), round(z, 3))
        if k not in self.ix: self.ix[k] = len(self.V); self.V.append(k)
        return self.ix[k]
    def tri(self, a, b, c):
        if len({a, b, c}) == 3: self.F.append((a, b, c))
    def quad(self, a, b, c, d): self.tri(a, b, c); self.tri(a, c, d)
    def grid(self, G, flip=False):
        """G[i][j] = vertex ids; faces (i, j) (i, j+1) (i+1, j+1) (i+1, j)"""
        for p, q in zip(G, G[1:]):
            for j in range(len(p) - 1):
                (self.quad(p[j], q[j], q[j + 1], p[j + 1]) if flip else self.quad(p[j], p[j + 1], q[j + 1], q[j]))


def build():
    s = Shell(); zl = [L + 2.0 * i for i in range(41)] + [L + 80 + 4.0 * i for i in range(1, 8)]   # -32 .. 48 in steps of 2, then 4, .. 76
    na, yb = 20, [YS + 0.1 * i for i in range(20)] + [23 + 0.25 * i for i in range(29)]   # 21 .. 22.9, 23 .. 30 (25 = YH)
    def ys(z, plate=False):
        e = Y0 if plate else yend(z)
        return [e + (YS - e) * i / na for i in range(na)] + yb
    nx = 2
    def row(y, z): x1 = front(y, z); return [s.v(XB + (x1 - XB) * k / nx, y, z) for k in range(nx + 1)]   # back -> front at one y, z
    R = [[row(y, z) for y in ys(z)] for z in zl]                    # R[level][y][x]
    P = [[row(y, z) for y in ys(z, True)] for z in (PLATE, DECK)]   # the plate's two levels (the body part y >= 21 shares R's top vertices)
    nb = len(yb); body = lambda lv: lv[-nb:]
    for a, b in zip(R, R[1:]):
        for j in range(len(a) - 1):
            s.quad(a[j][nx], a[j + 1][nx], b[j + 1][nx], b[j][nx])       # front +x
            s.quad(a[j + 1][0], a[j][0], b[j][0], b[j + 1][0])           # back -x
        for k in range(nx):
            s.quad(a[0][k], a[0][k + 1], b[0][k + 1], b[0][k])           # the right end -y
            s.quad(a[-1][k + 1], a[-1][k], b[-1][k], b[-1][k + 1])       # +y face at y = 30
    for j in range(len(R[0]) - 1):                                       # bottom -z
        for k in range(nx): s.quad(R[0][j][k], R[0][j + 1][k], R[0][j + 1][k + 1], R[0][j][k + 1])
    # level 76: the body's top row changes from yend(76) to y = 18: the plate's under side between y = 18 and the rock end
    t, p0, p1 = R[-1], P[0], P[1]; u = yend(PLATE); e0 = row(Y0, PLATE)
    cut = t[:na + 1]   # yend(76) .. 21
    for k in range(nx): s.quad(e0[k], cut[0][k], cut[0][k + 1], e0[k + 1])   # under side (-z)
    # plate + body walls 76 .. 80: front / back rows use 18, then the body's own y values at 76 and only those at 80
    low = [e0] + t; yy = [Y0] + [u + (YS - u) * i / na for i in range(na)] + yb; top = [row(y, DECK) for y in yy]
    for j in range(len(low) - 1):
        s.quad(low[j][nx], low[j + 1][nx], top[j + 1][nx], top[j][nx]); s.quad(low[j + 1][0], low[j][0], top[j][0], top[j + 1][0])
    for k in range(nx):
        s.quad(low[0][k], low[0][k + 1], top[0][k + 1], top[0][k]); s.quad(low[-1][k + 1], low[-1][k], top[-1][k], top[-1][k + 1])
    jh = next(i for i, y in enumerate(yy) if abs(y - YH) < 1e-6)
    for j in range(jh):                                                  # walkway at 80
        for k in range(nx): s.quad(top[j][k], top[j][k + 1], top[j + 1][k + 1], top[j + 1][k])
    hi = [row(y, HIGH) for y in yy[jh:]]; lo = top[jh:]                  # walkway at 96 (y >= 25)
    for j in range(len(hi) - 1):
        s.quad(lo[j][nx], lo[j + 1][nx], hi[j + 1][nx], hi[j][nx]); s.quad(lo[j + 1][0], lo[j][0], hi[j][0], hi[j + 1][0])
        for k in range(nx): s.quad(hi[j][k], hi[j][k + 1], hi[j + 1][k + 1], hi[j + 1][k])
    for k in range(nx):
        s.quad(lo[0][k], lo[0][k + 1], hi[0][k + 1], hi[0][k]); s.quad(lo[-1][k + 1], lo[-1][k], hi[-1][k], hi[-1][k + 1])
    used = sorted({i for f in s.F for i in f}); m = {o: n for n, o in enumerate(used)}
    return [s.V[i] for i in used], [tuple(m[i] for i in f) for f in s.F]


def box(x0, y0, x1, y1, z0, z1):
    V = [(16 * x, 16 * y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    F = [(0, 3, 2), (0, 2, 1), (4, 5, 6), (4, 6, 7)]
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)): F += [(a, b, b + 4), (a, b + 4, a + 4)]
    return V, F


def write(path, V, F, note):
    with open(path, "w") as f:
        f.write("# %s GAME coordinates x east, y south, z up.\n" % note)
        for v in V: f.write("v %g %g %g\n" % v)
        for t in F: f.write("f " + " ".join(str(i + 1) for i in t) + "\n")


def read(path):
    V, F = [], []
    for l in open(path):
        if l.startswith("v "): V.append(tuple(map(float, l.split()[1:4])))
        elif l.startswith("f "):
            q = [int(t.split("/")[0]) - 1 for t in l.split()[1:]]
            for i in range(1, len(q) - 1): F.append((q[0], q[i], q[i + 1]))
    return V, F


def join(parts):
    V, F = [], []
    for v, f in parts: n = len(V); V += v; F += [tuple(i + n for i in t) for t in f]
    return V, F


def check(V, F):
    from collections import Counter
    E = Counter((t[i], t[(i + 1) % 3]) for t in F for i in range(3)); bad = [e for e, n in E.items() if n != 1 or E.get((e[1], e[0]), 0) != 1]
    vol = sum(a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0]) for a, b, c in ((V[t[0]], V[t[1]], V[t[2]]) for t in F)) / 6
    print("cliff_465_lean: %d vertices, %d triangles, open / doubled edges %d (0 = closed), volume %.0f (> 0 = faces point outwards)" % (len(V), len(F), len(bad), vol))
    print("crease on y = 30, model x against the drawing: " + ", ".join("z %d: %.2f / %.2f (%+.0f px)" % (z, front(Y1, z), x, 16 * (front(Y1, z) - x)) for z, x in ((74, 36.0), (26, 35.44), (10, 34.44), (2, 34.44), (-6, 34.50), (-15, 34.38), (-32, 34.0))))
    print("right end y(z): " + ", ".join("%d: %.2f" % (z, yend(z)) for z in (80, 60, 40, 20, 0, -16, -32)))
    return not bad and vol > 0


def main():
    a = sys.argv[1:]
    if "--out" not in a: sys.exit(__doc__)
    out = a[a.index("--out") + 1]; os.makedirs(out, exist_ok=True); V, F = build(); ok = check(V, F)
    write(os.path.join(out, "cliff_465_lean.obj"), V, F, "room 465 cliff under the walkway x 34..35, y 18..29, foot drawn back to the shore at -32 (remake/recipes/proxy_cliff_465.py).")
    e1 = join([box(31, 29, 34, 30, L, HIGH)]); write(os.path.join(out, "cliffedge_465_1b.obj"), e1[0], e1[1], "room 465 CLASS B cliff EDGE piece 1 without the cell (34, 29) (remake/recipes/proxy_cliff_465.py).")
    if "--context" in a:   # neighbours for the preview: the next walkway blocks, the rest of the path (game cells) and the water plane
        water = box(30, 16.5, 40, 37, L - 3, L); back = join([box(30, 28, 34, 29, L, HIGH), box(30, 30, 31, 37, L, HIGH)])
        n2 = read(os.path.join(PROX, "cliffedge_465_2.obj")); old = [box(35, 20, 36, 25, L, DECK), box(35, 25, 36, 30, L, HIGH), box(31, 29, 35, 30, L, HIGH)]   # the former pieces 0 and 1
        oldpath = join([box(34, 18, 35, 25, L, DECK), box(34, 25, 35, 29, L, HIGH), box(35, 18, 36, 20, L, DECK)])
        W, G = join([water, back, n2, oldpath] + old); write(os.path.join(out, "ctx_old.obj"), W, G, "preview: today")
        W, G = join([water, back, n2, e1, (V, F)]); write(os.path.join(out, "ctx_new.obj"), W, G, "preview: proposal")
    sys.exit(0 if ok else 1)


if __name__ == "__main__": main()
