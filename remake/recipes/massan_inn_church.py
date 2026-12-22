"""CHURCH 597 AND INN 598 / 600 OF MASSAN (tileset 8).   python3 remake/tools/build_asset.py massan_inn_church
Church: book bench along the wall (sections of 2 and 3 cells, 16 deep, 16 high: plank top, orange frame, one row of books), lectern (measured box furniture.LECTERN with the knee cove), red carpet; the angel = massan_angel.py.
Inn: counter 80 x 16 x 16 with the grey runner, plank bench 64, log stairs (5 steps of 16, two logs each, iron rings at the ends), mats, red rug.  Mats of the houses are here, too."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G, homeprops as HP, furniture as F
from gameprop import Paint, material
from homeprops import Piece, mat, tau
from mathutils import Vector, Matrix
G.start(); objs = []; add = objs.append
BK = [(178, 34, 26), (34, 104, 48), (206, 190, 150), (44, 52, 120), (186, 128, 38), (96, 40, 90), (70, 74, 78), (128, 66, 30), (24, 88, 96), (210, 92, 34)]
def spines():   # one texture with ten spines side by side: cloth, two gold bands, a label
    p = Paint(20, 10, (120, 120, 120), 32, 0.05, 4)
    for i, c in enumerate(BK):
        m = (p.x >= i * 2) & (p.x < i * 2 + 2); p.c[m] = p.c[m] / 120.0 * np.array(c, float); g = (222, 176, 74)
        for y in (1.2, 1.6, 8.4, 8.8): p.fill(np.maximum(np.abs(p.x - i * 2 - 1) - 1, np.abs(p.y - y) - 0.07), g, 0.04)
        if i % 3 != 1: p.fill(p.rect(i * 2 + 0.35, 5.4, i * 2 + 1.65, 7.4, 0.15), [v * 0.4 for v in c] if sum(c) > 330 else (226, 208, 160), 0.04); p.glyphs(i * 2 + 0.5, i * 2 + 1.7, 6.0, 0.8, g if sum(c) > 330 else (70, 40, 20), 0.12, i)
        p.c[m] *= (1 - 0.35 * np.abs(p.x[m] - i * 2 - 1) ** 3)[..., None]
    return material("Book_spines", p.c, 0.62)
SP = spines()
def book_bench(cells, seed):
    W = 16.0 * cells; P = Piece("Book_Bench_%d" % cells, seed); g = P.rng; x0, x1, y0, y1 = -W / 2, W / 2, -8.0, 8.0; hb = 14.0; sp = P.custom(SP)
    P.box(x0 + 0.4, x1 - 0.4, 1.0, y1 - 0.3, 0, hb, 0.2, P.m("shade"))
    for x in (x0, x1 - 2.6): P.board(x, x + 2.6, y0 + 0.1, y0 + 2.6, 0, hb, "orange", "z", 0.4)
    for a, b in ((0.05, 2.6), (hb - 1.5, hb)): P.board(x0 + 2.5, x1 - 2.5, y0 + 0.4, y0 + 2.2, a, b, "orange", "x", 0.35)
    P.board(x0 + 1, x1 - 1, y0 + 1.5, 1.4, 1.5, 2.6, "dark", "x", 0.2)
    for x in (x0 + 0.02, x1 - 1.02):
        for i in range(2): P.board(x, x + 1.0, y0 + 2.4, y1, hb * i / 2 + 0.05, hb * (i + 1) / 2 - 0.05, "dark", "y", 0.25)
    x = x0 + 2.9; k = int(g.integers(0, 10)); lean = 0
    while x < x1 - 4.4:
        w = g.uniform(1.7, 2.9); h = g.uniform(7.4, 9.5); d = g.uniform(6.0, 7.0); yf = y0 + 1.9 + g.uniform(0, 0.5); i = k % 10; k += int(g.integers(1, 9)); M = None
        if g.random() < 0.10 and x < x1 - 9: t = math.radians(-13); M = Matrix.Translation((x + w, 0, 2.6)) @ Matrix.Rotation(-t, 4, "Y") @ Matrix.Translation((-(x + w), 0, -2.6))
        n0 = len(P.uv); P.box(x, x + w - 0.08, yf, yf + d, 2.6, 2.6 + h, 0.35, sp, "z", 10, special={"-y": sp}, M=M)
        for q in range(n0, len(P.uv)): u, v = P.uv[q]; P.uv[q] = ((i + 0.06 + 0.88 * (u if 0 <= u <= 1 else u % 1)) / 10, min(0.99, max(0.01, v % 1.0001)))
        x += w + (1.9 if M is not None else 0)
    P.boards("x", x0 - 0.3, x1 + 0.3, max(2, round(W / 9.2)), (y0 - 0.7, y1 + 0.2), hb, 16.0, "orange", jit=0.2); return P.done()
add(book_bench(2, 51)); add(book_bench(3, 53))

# ---------- lectern: measured box, wooden boards painted by direction ----------
def lectern():
    P = Piece("Lectern", 6); ms = F.plated_mesh(0, 0, 0.0, F.LECTERN); cx = cy = 9.0
    for (V, FC), wd, gr in zip(ms, ("orange", "dark"), (2, 0)):
        s = P.m(wd)
        for f in FC:
            q = [Vector((V[i][0] - cx, -(V[i][1] - cy), V[i][2])) for i in f][::-1]; n = sum(((q[i] - q[0]).cross(q[i + 1] - q[0]) for i in range(1, len(q) - 1)), Vector()); a = max(range(3), key=lambda k: abs(n[k])); o = [k for k in range(3) if k != a]
            if gr in o: g = gr; u = [k for k in o if k != g][0]
            else: g, u = o[1], o[0]
            P.face(q, [(p[u] / 32 + 0.02, p[g] / 32 + 0.1 * a) for p in q], s)
    return P.done(sharp=35)
add(lectern())

def mat_piece(name, w, d, base, alt, border, check, bw, th=0.4, b2=None, fringe=None, seed=1):
    P = Piece(name, seed); s = P.custom(material(name + "_weave", HP.weave_paint(w, d, base, alt, border, 1024 / max(w, d) if max(w, d) > 64 else 16, seed, check, bw, 0.4, b2).c, 0.95)); HP.cloth_patch(P, s, -w / 2, w / 2, -d / 2, d / 2, 0.02, th, 0.08, max(8, int(w / 2)), max(8, int(d / 2)), seed)
    if fringe:
        for y in (-d / 2, d / 2):
            for x in np.arange(-w / 2 + 0.6, w / 2 - 0.3, 1.15): P.tube([(x, y * 0.995, 0.3), (x + P.rng.uniform(-.2, .2), y + math.copysign(1.0, y), 0.28), (x + P.rng.uniform(-.45, .45), y + math.copysign(2.1, y), 0.18)], [0.2, 0.22, 0.26], P.m(fringe), 5)
    return P.done()
ST = ((126, 92, 46), (112, 108, 30), (204, 196, 88)); RD = ((186, 14, 10), (128, 22, 10), (214, 186, 84))
add(mat_piece("Carpet_Church", 76, 44, *RD, 2.0, 1.5, 0.5, (240, 214, 120), seed=3)); add(mat_piece("Rug_Inn", 28, 44, *RD, 2.0, 1.3, 0.5, (240, 214, 120), "yellow", 4))
add(mat_piece("Mat_64", 62, 62, *ST, 2.4, 0.9, seed=5)); add(mat_piece("Mat_48", 46, 46, *ST, 2.4, 0.9, seed=6)); add(mat_piece("Mat_Counter", 30, 78, *ST, 2.4, 0.9, seed=7)); add(mat_piece("Mat_Bedroom", 157, 62, *ST, 2.4, 0.9, seed=8))

# ---------- counter ----------
def runner(P):
    p = HP.weave_paint(74, 11, (150, 154, 156), (112, 118, 124), (206, 190, 84), 16, 9, 1.2, 1.0, 0.25, (228, 222, 200)); HP.cloth_patch(P, P.custom(material("Runner", p.c, 0.92)), -37, 37, -5.5, 5.5, 16.02, 0.3, 0.06, 60, 10)
add(HP.plank_block("Counter", 80, 16, 16, "y", 2, 2, seed=61, over=0.8, cloth=runner).done()); add(HP.plank_block("Plank_Bench_4", 64, 16, 16, "x", 7, 2, seed=62).done()); add(HP.plank_block("Plank_Box_1", 16, 16, 16, "x", 2, 2, seed=63).done())

# ---------- log stairs: climb to +y, 32 wide, the origin in the middle of the foot line ----------
def stairs(n=5):
    P = Piece("Log_Stairs", 71); g = P.rng; W = 32.0; lg = P.m("log"); dk = P.m("dark"); en = P.m("endgrain"); ir = P.m("iron")
    def log(a, b, r, slot, ring=False, seg=14):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); L = (b - a).length; o = g.uniform(0, 1); i0 = len(P.uv); m = 6; f = [g.uniform(-0.03, 0.03) for _ in range(m + 1)]
        P.tube([a + d * L * i / m for i in range(m + 1)], [r * (1 + q) for q in f], slot, seg, vlen=32, caps=False)
        for q in range(i0, len(P.uv)): u, v = P.uv[q]; P.uv[q] = (u * 0.5 + o, v + o)
        up = d.orthogonal().normalized(); s = d.cross(up)
        for e, sg, k in ((a, -1, 1 + f[0]), (b, 1, 1 + f[-1])):
            c = [e + (up * math.cos(tau * j / seg) + s * math.sin(tau * j / seg)) * r * k for j in range(seg)]; c2 = [e + d * sg * 0.35 + (q - e) * 0.86 for q in c]; cc = c + [c[0]]; cd = c2 + [c2[0]]; P.grid([cc, cd], [[(j / seg * .3, 0) for j in range(seg + 1)], [(j / seg * .3, .05) for j in range(seg + 1)]], en, sg < 0); P.face(c2 if sg > 0 else c2[::-1], [(.5 + .4 * math.cos(tau * j / seg), .5 + .4 * math.sin(tau * j / seg)) for j in range(seg)], en)
            if ring: q = e - d * sg * 1.5; P.tube([q + (up * math.cos(tau * j / 20) + s * math.sin(tau * j / 20)) * (r + 0.10) for j in range(20)], [0.32] * 20, ir, 6, closed=True)
    r = 4.1
    for i in range(n):
        z = 16.0 * (i + 1); y = 16.0 * i
        for q in (4.0, 12.0): log((-W / 2 + 0.4, y + q, z - r), (W / 2 - 0.4, y + q, z - r), r, lg, True)
        for x in (-W / 2 + 3.4, W / 2 - 3.4):
            if i % 2 == 0: log((x, y + 4.0, 0.38), (x, y + 4.0, z - r), 1.9, lg)                                     # posts down to the floor
        for x in (-W / 2 + 3.4, W / 2 - 3.4) if i % 2 == 0 else ():
            for k in range(2): P.tube([Vector((x + 1.95 * math.cos(a) , y + 4.0 + 1.95 * math.sin(a), z - 2 * r - 0.4 - k * 0.65)) for a in np.linspace(0, tau, 15)[:-1]], 0.33, P.m("rope"), 6, closed=True)
    for x in (-W / 2 + 7.2, W / 2 - 7.2): log((x, 2.6, 3.0), (x, 16.0 * n - 2.5, 16.0 * n - 2.1), 2.5, dk)          # two stringers
    return P.done(sharp=50)
add(stairs())
small = [o for o in objs if not o.name.startswith(("Mat_", "Carpet", "Rug"))]; mats_ = [o for o in objs if o not in small]
for o in mats_: o.hide_render = True
G.group_sheet(small, "gruppe", 360, (1900, 800), ((0, 30), (180, 30)), rows=2, gap=9)
for o in small: o.hide_render = True
for o in mats_: o.hide_render = False
G.group_sheet(mats_, "matten", 420, (1900, 900), ((0, 30),), rows=2, gap=9)
