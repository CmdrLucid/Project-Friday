"""homeprops.py - materials and builders for the furniture of the log houses (Massan 593..600, tileset 8), on gameprop.py.
Rule for all pieces: origin = centre of the footprint on the floor, the FRONT looks to -y (game south); the room placement turns them.  Sizes read on the ROM pictures (cells of 16)."""
import math, os, sys
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gameprop as G
from gameprop import Prop, Paint, material
tau = math.tau
_mats = {}
def mat(name):
    """materials are made on demand, once per recipe run"""
    if name in _mats: return _mats[name]
    W = G.wood
    def plain(c, rough=0.8, seed=1, grain=0.06, metal=0.0, size=8): return material(name, Paint(size, size, c, 32, grain, seed).c, rough, metal)
    def straw():
        n = 512; r = np.random.default_rng(5); a = np.ones((n, n, 3)) * np.array([124., 88., 28.]); y, x = np.mgrid[0:n, 0:n]
        for k in range(1500):
            px, py = r.uniform(0, n, 2); an = r.normal(0.0, 0.55) + math.pi / 2 * 0; L = r.uniform(30, 90); w = r.uniform(1.3, 2.6); t = np.linspace(-L / 2, L / 2, int(L)); b = r.uniform(0.75, 1.3); c = np.array([214., 172., 66.]) * b if r.random() > 0.25 else np.array([172., 132., 44.]) * b
            for q in np.arange(-w, w, 0.7):
                ix = (px + t * math.cos(an) - q * math.sin(an)).astype(int) % n; iy = (py + t * math.sin(an) + q * math.cos(an) + 3 * np.sin(t / 30)).astype(int) % n; a[iy, ix] = c * (1 - 0.35 * (q / w) ** 2 - (0.25 if q > w * 0.5 else 0))
        return material(name, a, 0.85)
    def blanket():
        n = 512; v, u = np.mgrid[0:n, 0:n] / n; p = Paint(16, 16, (96, 63, 38), 32, 0.10, 4); s = 1 + 0.10 * np.sign(np.sin(u * tau * 48) * np.sin(v * tau * 48)) * np.abs(np.sin(u * tau * 48) * np.sin(v * tau * 48)) ** 0.5; return material(name, p.c * s[..., None], 0.95)
    T = {"orange": lambda: W(name, (184, 98, 32), 4, 3, rough=0.7), "dark": lambda: W(name, (104, 58, 25), 4, 7, rough=0.78), "log": lambda: W(name, (122, 82, 47), 4, 13, rough=0.82, contrast=1.25), "tan": lambda: W(name, (170, 126, 80), 4, 11, rough=0.76, contrast=0.8), "endgrain": lambda: plain((140, 96, 54), 0.85, 6, 0.10),
         "shade": lambda: plain((38, 24, 15), 0.95, 2), "straw": straw, "straw1": lambda: plain((226, 188, 78), 0.8, 21, 0.10), "straw2": lambda: plain((190, 146, 50), 0.85, 22, 0.10), "blanket": blanket, "stone": lambda: plain((122, 120, 116), 0.9, 3, 0.16), "darkstone": lambda: plain((70, 68, 68), 0.9, 8, 0.16), "iron": lambda: plain((70, 72, 78), 0.45, 4, 0.10, 0.35),
         "silver": lambda: plain((186, 190, 196), 0.3, 4, 0.05, 0.35), "red": lambda: plain((186, 24, 18), 0.8, 5, 0.09), "blue": lambda: plain((62, 72, 216), 0.18, 6, 0.05), "white": lambda: plain((232, 230, 222), 0.5, 7, 0.04), "yellow": lambda: plain((192, 176, 62), 0.6, 8, 0.07),
         "sack": lambda: plain((150, 146, 138), 0.93, 9, 0.12), "rope": lambda: plain((170, 126, 74), 0.9, 10, 0.10), "ropeorange": lambda: plain((220, 112, 34), 0.88, 10, 0.12), "ash": lambda: plain((52, 44, 40), 0.98, 11, 0.22), "ember": lambda: plain((214, 92, 26), 0.8, 12, 0.25), "soup": lambda: plain((126, 78, 34), 0.35, 13, 0.12), "green": lambda: plain((28, 118, 34), 0.65, 14, 0.12), "gold": lambda: plain((236, 176, 48), 0.34, 15, 0.06, 0.2)}
    _mats[name] = T[name](); return _mats[name]

class Piece(Prop):
    """Prop with named materials and wooden boards"""
    def __init__(self, name, seed=1): Prop.__init__(self, name, []); self.names = []; self.rng = np.random.default_rng(seed)
    def m(self, n):
        if n not in self.names: self.names.append(n); self.mats.append(mat(n))
        return self.names.index(n)
    def custom(self, m): self.names.append(m.name); self.mats.append(m); return len(self.names) - 1
    def board(self, x0, x1, y0, y1, z0, z1, wood="dark", grain="x", r=0.35, jit=0.0, special=None, M=None):
        g = self.rng; k = "xyz".index(grain); d = g.uniform(-jit, jit, 6); q = [x0, x1, y0, y1, z0, z1]
        for i in range(6):
            if i // 2 == k: q[i] += d[i]
        self.box(*q, r=r, slot=self.m(wood), grain=grain, scale=32.0, off=(g.integers(0, 4) / 4 + g.uniform(-0.01, 0.01), g.uniform(0, 1)), special=special, end=self.m("endgrain"), M=M)
    def boards(self, axis, a0, a1, n, other, z0, z1, wood, gap=0.12, jit=0.12, r=0.4, lift=0.06):
        """n boards side by side along `axis` ('x' / 'y') between a0 and a1, running over other = (from, to) on the second axis"""
        w = (a1 - a0) / n
        for i in range(n):
            a, b = a0 + i * w + gap / 2, a0 + (i + 1) * w - gap / 2; dz = self.rng.uniform(-lift, lift)
            if axis == "x": self.board(a, b, other[0], other[1], z0, z1 + dz, wood, "y", r, jit)
            else: self.board(other[0], other[1], a, b, z0, z1 + dz, wood, "x", r, jit)
    def blob(self, c, r, slot, sq=(1, 1, 1), n=16, m=10, lump=0.0, flat=False):
        """stone / ball / fruit; lump = uneven surface; flat = stands flat on its lowest point's height"""
        c = Vector(c); s = self.m(slot) if isinstance(slot, str) else slot; g = self.rng; K = [(g.normal(size=3), g.uniform(0, 6.28)) for _ in range(6)]; rows = []
        for i in range(m + 1):
            row = []
            for j in range(n + 1):
                a = tau * (j % n) / n; t = math.pi * i / m; d = Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), -math.cos(t))); k = 1 + lump * sum(math.sin(2.1 * (d.x * q[0] + d.y * q[1] + d.z * q[2]) + f) for q, f in K) / 2.2
                p = Vector((d.x * sq[0], d.y * sq[1], d.z * sq[2])) * r * k
                if flat: p.z = max(p.z, -r * sq[2] * 0.72)
                row.append(c + p)
            rows.append(row)
        self.grid(rows, [[(j / n, i / m) for j in range(n + 1)] for i in range(m + 1)], s)
    def rings(self, items, slot, n=40, vs=None, inside=False):
        """loft: items = [(centre, radius function of the angle or number, tilt matrix or None)]"""
        s = self.m(slot) if isinstance(slot, str) else slot; rows = []
        for c, r, t in items:
            row = []
            for j in range(n + 1):
                a = tau * (j % n) / n; k = r(a) if callable(r) else r; p = Vector((k * math.cos(a), k * math.sin(a), 0)); row.append(Vector(c) + (t @ p if t is not None else p))
            rows.append(row)
        N = len(rows) - 1; self.grid(rows, [[(j / n * 2, (vs[i] if vs else i / N)) for j in range(n + 1)] for i in range(N + 1)], s); return rows
    def done(self, name=None, sharp=42): o = self.build(sharp); G.export(o, name or self.name); return o

# ---------- things standing in / on the shelves ----------
def flask(P, x, y, z, k=1.0):    # blue drop flask, grey collar + stopper ring (drawn 6 wide, 12 high)
    c = (x, y, z); P.lathe(c, [(0, 0), (1.6 * k, 0), (2.7 * k, 0.9 * k), (3.15 * k, 2.6 * k), (2.9 * k, 4.3 * k), (1.9 * k, 6.0 * k), (1.1 * k, 7.2 * k), (0.95 * k, 7.9 * k)], P.m("blue"), 20)
    P.lathe(c, [(0.95 * k, 7.6 * k), (1.5 * k, 7.7 * k), (1.55 * k, 8.3 * k), (1.0 * k, 8.6 * k), (0.9 * k, 9.3 * k), (1.7 * k, 9.7 * k), (1.75 * k, 10.2 * k), (1.2 * k, 10.5 * k), (0, 10.6 * k)], P.m("silver"), 16)
def bowl(P, x, y, z, k=1.0):
    c = (x, y, z); P.lathe(c, [(0, 0), (1.7 * k, 0), (1.8 * k, 0.6 * k), (3.0 * k, 1.5 * k), (3.8 * k, 3.2 * k), (4.0 * k, 4.6 * k), (3.8 * k, 4.8 * k), (3.6 * k, 4.6 * k)], P.m("white"), 24)
    P.lathe(c, [(3.6 * k, 4.6 * k), (3.3 * k, 3.2 * k), (2.4 * k, 1.8 * k), (0, 1.3 * k)], P.m("blue"), 24)
def bottle(P, x, y, z, col, h=5.0, r=1.2):
    P.lathe((x, y, z), [(0, 0), (r * .9, 0), (r, 0.3), (r, h * 0.55), (r * 0.45, h * 0.75), (r * 0.42, h * 0.95), (r * 0.6, h), (0, h)], P.m(col), 14)
def upper_things(P, W, z, y):    # as drawn: bowl left, a small red bottle, a yellow jar right
    bowl(P, -W * 0.20, y, z, 1.0); bottle(P, W * 0.08, y - 1.0, z, "red", 5.0, 1.0)
    P.lathe((W * 0.30, y, z), [(0, 0), (1.9, 0), (2.1, 0.5), (2.1, 5.4), (1.7, 6.0), (1.7, 6.6), (2.0, 6.8), (2.0, 7.4), (0, 7.5)], P.m("yellow"), 16)
def lower_things(P, W, z, y):    # dark stone, light stone, red bundle
    P.blob((-W * 0.22, y, z + 1.9), 3.6, "darkstone", (1.25, 0.95, 0.72), lump=0.12, flat=True); P.blob((W * 0.04, y - 1.0, z + 1.8), 3.0, "stone", (1.0, 0.9, 0.85), lump=0.14, flat=True)
    P.blob((W * 0.29, y, z + 1.5), 2.9, "red", (1.1, 0.95, 0.72), lump=0.16, flat=True); P.tube([(W * 0.29 + 2.0 * math.cos(a), y + 1.6 * math.sin(a), z + 2.9) for a in np.linspace(0, tau, 13)[:-1]], 0.28, P.m("rope"), 6, closed=True)

def log_shelf(name, W, H, shelves, D=16.0, contents=(), seed=1, back=True):
    """shelf of the log houses: four light posts, dark side and back boards, light boards; shelves = heights of the shelf tops"""
    P = Piece(name, seed); x0, x1, y0, y1 = -W / 2, W / 2, -D / 2, D / 2; p = 2.0; ht = H - 1.8
    for x in (x0, x1 - p):
        for y in (y0, y1 - p): P.board(x, x + p, y, y + p, 0, ht, "tan", "z", 0.4)
    n = max(1, round(ht / 8))
    for i in range(n):
        a, b = 0.6 + (ht - 0.6) * i / n + 0.06, 0.6 + (ht - 0.6) * (i + 1) / n - 0.06
        for s in (0, 1): X = x0 + 0.5 if s == 0 else x1 - 1.5; P.board(X, X + 1.0, y0 + p - 0.3, y1 - p + 0.3, a, b, "dark", "y", 0.2)
        if back: P.board(x0 + p - 0.3, x1 - p + 0.3, y1 - 1.5, y1 - 0.5, a, b, "dark", "x", 0.2)
    for z in shelves: P.boards("y", y0 + 0.5, y1 - 1.4, 3, (x0 + 1.0, x1 - 1.0), z - 1.4, z, "tan", r=0.3, jit=0.0)
    P.boards("y", y0 - 0.8, y1, 5, (x0 - 0.9, x1 + 0.9), ht, H, "tan", jit=0.35)
    for z, f in contents: f(P, W - 4, z, 0.0)
    return P.done()

def plank_block(name, W, D, H, top_axis, ntop, nside, seed=1, over=0.6, cloth=None):
    """closed box from boards: benches, chests, tables.  top_axis = axis the top boards lie side by side on; nside = boards one above the other"""
    P = Piece(name, seed); x0, x1, y0, y1 = -W / 2, W / 2, -D / 2, D / 2; th = 2.0; hb = H - th
    P.box(x0 + 0.8, x1 - 0.8, y0 + 0.8, y1 - 0.8, 0.2, hb, 0.2, P.m("shade"))
    for i in range(nside):
        a, b = hb * i / nside + 0.07, hb * (i + 1) / nside - 0.07
        for y in (y0, y1 - 1.0): P.board(x0 + 0.02, x1 - 0.02, y, y + 1.0, a, b, "dark", "x", 0.3)
        for x in (x0, x1 - 1.0): P.board(x, x + 1.0, y0 + 0.95, y1 - 0.95, a, b, "dark", "y", 0.3)
    for x in (x0 + 2.2, x1 - 2.2):                                    # nails
        for i in range(nside):
            for q in (0.28, 0.72): P.blob((x, y0 - 0.02, hb * (i + q) / nside), 0.34, "iron", (1, 0.5, 1), 8, 5)
    o = (y0 - over, y1 + over) if top_axis == "x" else (x0 - over, x1 + over); a = (x0 - over, x1 + over) if top_axis == "x" else (y0 - over, y1 + over)
    P.boards(top_axis, a[0], a[1], ntop, o, hb, H, "orange", jit=0.25)
    if cloth: cloth(P)
    return P

def cloth_patch(P, slot, x0, x1, y0, y1, z, th=0.35, wave=0.10, nx=24, ny=24, seed=3, uv=None):
    """flat cloth / mat with a slightly uneven edge and surface; uv 0..1 over the whole piece"""
    g = np.random.default_rng(seed); f = [g.uniform(0, 6.28) for _ in range(6)]
    def pt(i, j, dz):
        u, v = i / nx, j / ny; e = 0.18 * math.sin(7 * tau * v + f[0]) * (1 if i in (0, nx) else 0); h = 0.18 * math.sin(6 * tau * u + f[1]) * (1 if j in (0, ny) else 0)
        return (x0 + (x1 - x0) * u + e, y0 + (y1 - y0) * v + h, z + dz + (wave * (1 + math.sin(3 * tau * u + f[2]) * math.sin(2 * tau * v + f[3])) if dz else 0))
    T = [[pt(i, j, th) for i in range(nx + 1)] for j in range(ny + 1)]; U = [[(i / nx, j / ny) for i in range(nx + 1)] for j in range(ny + 1)]; P.grid(T, U, slot)
    E = [(0, i) for i in range(nx)] + [(j, nx) for j in range(ny)] + [(ny, i) for i in range(nx, 0, -1)] + [(j, 0) for j in range(ny, 0, -1)]; E.append(E[0])
    P.grid([[pt(i, j, 0) for j, i in E], [T[j][i] for j, i in E]], [[U[j][i] for j, i in E]] * 2, slot)
def weave_paint(w, h, base, alt, border, px=16, seed=2, check=2.0, bw=0.9, inset=0.5, border2=None):
    """woven mat: small squares in two colours, a coloured border line set in a little"""
    p = Paint(w, h, base, px, 0.05, seed); m = ((np.floor(p.x / check) + np.floor(p.y / check)) % 2 == 0); th = 0.10 * np.sin(p.x * tau / check * 2) * np.where(m, 1, 0) + 0.10 * np.sin(p.y * tau / check * 2) * np.where(m, 0, 1)
    p.c = np.where(m[..., None], p.c, p.c * np.array(alt, float) / np.array(base, float)) * (1 + th)[..., None]; d = np.abs(p.rect(inset + bw / 2, inset + bw / 2, w - inset - bw / 2, h - inset - bw / 2)) - bw / 2
    p.fill(d, border, 0.06); p.c *= (1 - 0.25 * np.clip(1 - np.abs(np.sin((p.x + p.y) * tau / 1.0)) * 2, 0, 1) * (d < 0))[..., None]
    if border2: p.fill(np.abs(p.rect(inset + bw * 2, inset + bw * 2, w - inset - bw * 2, h - inset - bw * 2)) - bw * 0.22, border2, 0.05)
    return p
