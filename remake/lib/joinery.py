"""joinery.py - parts of the furniture in houses and castle (remake/recipes/town_furniture.py, castle_furniture.py): cases, doors, drawers, books, tables, cloths that hang over, pads, things on a table.
As everywhere: origin = middle of the footprint on the floor, FRONT to -y, W along x, D along y.  Reading a drawn box: W + D = its width in pixels, H = its height - (W + D) / 2.
Every function takes the Piece P; `wood` etc. = names of HP.mat or slots."""
import math
import numpy as np
from mathutils import Vector, Matrix
import gameprop as G, homeprops as HP
from gameprop import Paint, material, wood as wood_map
V3 = Vector; tau = math.tau; _m = {}
def plain(P, name, c, rough=0.5, metal=0.0, grain=0.08, seed=1, glow=None, size=4):
    if name not in _m:
        _m[name] = m = material(name, Paint(size, size, c, 32, grain, seed).c, rough, metal)
        if glow: b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = tuple(q / 255 for q in glow[0]) + (1,); b.inputs["Emission Strength"].default_value = glow[1]
    return use(P, name)
def use(P, name): return P.names.index(name) if name in P.names else P.custom(_m[name])
def own(P, name, make):               # any material by name, made once
    if name not in _m: _m[name] = make()
    return use(P, name)
def olive(P): return own(P, "olive_wood", lambda: wood_map("olive_wood", (78, 76, 36), 4, 9, 512, 0.6, 0.7))
def olive_dark(P): return own(P, "olive_dark", lambda: wood_map("olive_dark", (50, 48, 24), 4, 19, 256, 0.7, 0.7))
def redwood(P): return own(P, "red_wood", lambda: wood_map("red_wood", (116, 32, 20), 4, 15, 512, 0.55, 0.6))
def brass(P): return plain(P, "brass", (190, 170, 72), 0.34, 0.35, 0.08, 16)
def gold(P): return plain(P, "gold2", (226, 178, 58), 0.32, 0.35, 0.06, 6)
def iron(P): return plain(P, "iron2", (72, 74, 80), 0.42, 0.35, 0.10, 4)
def steel(P): return plain(P, "steel2", (188, 192, 198), 0.28, 0.4, 0.05, 7)
def leg_wood(P): return plain(P, "leg_wood", (134, 126, 84), 0.65, 0, 0.12, 6)
def linen(P): return plain(P, "linen", (226, 226, 222), 0.95, 0, 0.04, 21)
def grey_cloth(P): return plain(P, "grey_cloth", (146, 148, 154), 0.95, 0, 0.06, 22)

# ---- cases -----------------------------------------------------------------------------------------------------------
def case(P, W, D, H, side="dark", front="orange", top="orange", back="dark", t=1.5, over=0.45, foot=0.0, cx=0.0, open_front=True, topslot=None):
    """sides, back, floor and a top board; open to the front.  -> inner box (x0, x1, y0, y1, z0, z1)"""
    x0, x1, y0, y1 = cx - W / 2 + 0.3, cx + W / 2 - 0.3, -D / 2 + 0.4, D / 2 - 0.2; zt = H - 1.7
    for a in (x0, x1 - t):
        for k in range(2): m = (y0 + y1) / 2; P.board(a, a + t, (y0, m + 0.03)[k], (m - 0.03, y1)[k], foot, zt, side, "z", 0.22)
    n = max(1, round(W / 12))
    for i in range(n): P.board(x0 + t + (x1 - x0 - 2 * t) * i / n, x0 + t + (x1 - x0 - 2 * t) * (i + 1) / n, y1 - 0.9, y1, foot, zt, back, "z", 0.12)
    P.board(x0 + t, x1 - t, y0 + 0.4, y1 - 0.8, foot + 0.2, foot + 1.6, front, "x", 0.2)
    for a in (x0 - 0.12, x1 - t - 0.1): P.board(a, a + t + 0.22, y0 - 0.45, y0 + 0.6, foot, zt, front, "z", 0.25)          # face frame
    P.boards("y", y0 - over - 0.45, y1 + 0.1, 2, (x0 - over, x1 + over), zt, H, top, gap=0.05, jit=0.0, r=0.45, lift=0.0) if topslot is None else P.box(x0 - over, x1 + over, y0 - over - 0.45, y1 + 0.1, zt, H, 0.45, topslot)
    return x0 + t, x1 - t, y0, y1 - 0.9, foot + 1.6, zt
def rail(P, x0, x1, z, y, wood="orange", h=1.5, d=1.6): P.board(x0, x1, y - 0.42, y + d, z - h / 2, z + h / 2, wood, "x", 0.25)
def shelf(P, B, z, wood="orange", h=1.3): P.board(B[0] - 0.1, B[1] + 0.1, B[2] - 0.35, B[3], z - h, z, wood, "x", 0.22)
def knob(P, x, y, z, r=0.62, slot=None): P.lathe((0, 0, 0), [(r * 0.45, 0), (r * 0.5, 0.5), (r, 0.8), (r * 0.85, 1.35), (0.02, 1.5)], steel(P) if slot is None else slot, 10, M=Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
def drawer(P, x0, x1, z0, z1, y, wood="orange", slot=None, knobs=1, g=0.22):
    P.box(x0 + 0.02, x1 - 0.02, y + 0.7, y + 1.2, z0, z1, 0.05, P.m("shade")); P.board(x0 + g, x1 - g, y - 0.3, y + 0.9, z0 + g, z1 - g, wood, "x", 0.32)
    for k in range(knobs): knob(P, x0 + (x1 - x0) * (k + 0.5) / knobs, y - 0.25, (z0 + z1) / 2, 0.55, slot)
def door(P, x0, x1, z0, z1, y, wood="orange", panel="orange", hand=1, slot=None, handle=True):
    """framed door, a raised panel in it; hand = side of the handle"""
    f = min(1.7, (x1 - x0) * 0.2); P.board(x0 + 0.15, x1 - 0.15, y + 0.2, y + 0.95, z0 + 0.15, z1 - 0.15, panel, "z", 0.1)
    for a in (x0 + 0.12, x1 - 0.12 - f): P.board(a, a + f, y - 0.35, y + 0.8, z0 + 0.12, z1 - 0.12, wood, "z", 0.25)
    for a in (z0 + 0.12, z1 - 0.12 - f): P.board(x0 + 0.1 + f, x1 - 0.1 - f, y - 0.32, y + 0.8, a, a + f, wood, "x", 0.25)
    P.board(x0 + f + 0.9, x1 - f - 0.9, y - 0.1, y + 0.8, z0 + f + 0.9, z1 - f - 0.9, panel, "z", 0.35)
    if handle: x = x1 - f * 0.55 if hand > 0 else x0 + f * 0.55; z = z0 + (z1 - z0) * 0.48; P.tube([V3((x, y - 0.3, z - 1.3)), V3((x, y - 1.0, z - 0.9)), V3((x, y - 1.0, z + 0.9)), V3((x, y - 0.3, z + 1.3))], 0.32, steel(P) if slot is None else slot, 7)
def glass_door(P, x0, x1, z0, z1, y, wood="orange"):
    f = 1.2
    for a in (x0 + 0.1, x1 - 0.1 - f): P.board(a, a + f, y - 0.35, y + 0.6, z0 + 0.1, z1 - 0.1, wood, "z", 0.22)
    for a in (z0 + 0.1, z1 - 0.1 - f): P.board(x0 + f, x1 - f, y - 0.32, y + 0.6, a, a + f, wood, "x", 0.22)
    def pane():
        n = 128; v, u = np.mgrid[0:n, 0:n] / n; c = np.ones((n, n, 3)) * np.array([84., 104., 116.]) * (0.8 + 0.35 * v)[..., None]; d = u * 0.9 + v; w = np.clip(1 - np.abs(d - 0.78) / 0.10, 0, 1) + np.clip(1 - np.abs(d - 1.06) / 0.045, 0, 1); w = np.clip(w * 1.6, 0, 1)[..., None]; return material("glass_pane", c * (1 - w * 0.5) + np.array([206., 222., 232.]) * w * 0.5, 0.12)
    P.box(x0 + f, x1 - f, y + 0.1, y + 0.35, z0 + f, z1 - f, 0.02, own(P, "glass_pane", pane), special={"-y": own(P, "glass_pane", pane)})
BOOKS = {"red": (168, 28, 24), "green": (34, 122, 48), "blue": (40, 58, 196), "tan": (176, 132, 74), "white": (208, 204, 190), "violet": (92, 52, 120), "olive": (128, 122, 44), "sky": (110, 146, 204)}
def books(P, x0, x1, y, z, h, depth=6.0, cols=("green", "white", "blue", "tan", "red"), fill=0.9, seed=0, group=0):
    """a row of books, backs to the front at y; now and then one leans or a gap stays"""
    r = np.random.default_rng(seed + 100); x = x0 + 0.2; pc = plain(P, "book_paper", (216, 206, 178), 0.9, 0, 0.05, 31); k = 0
    while x < x1 - 1.6:
        w = r.uniform(1.25, 2.1); c = cols[int(r.integers(len(cols)))] if not group else cols[(k // group) % len(cols)]; k += 1
        if x + w > x1: break
        if r.random() > fill: x += r.uniform(1.4, 3.0); continue
        hh = h * r.uniform(0.76, 0.96); s = plain(P, "book_" + c, BOOKS[c], 0.7, 0, 0.07, 32); lean = r.uniform(0.10, 0.2) if r.random() < 0.10 and x + w + 1.6 < x1 else 0.0
        M = Matrix.Translation((x, 0, z)) @ Matrix.Rotation(lean, 4, "Y") if lean else Matrix.Translation((x, 0, z)); d0 = y + r.uniform(0, 0.5)
        o = [(0.04, d0 + depth), (0.04, d0 + 0.45), (w * 0.28, d0), (w * 0.72, d0), (w - 0.04, d0 + 0.45), (w - 0.04, d0 + depth)]; T = lambda u, v, t: M @ V3((u, v, t))      # only what can be seen: rounded back, covers, top (22 triangles, a box had 132)
        P.grid([[T(u, v, 0) for u, v in o], [T(u, v, hh) for u, v in o]], [[(0.1 * i, 0) for i in range(6)], [(0.1 * i, hh / 32) for i in range(6)]], s); P.face([T(u, v, hh) for u, v in o[::-1]][::-1], [(u / 16, v / 16) for u, v in o], s)
        P.face([T(u, v, hh + 0.03) for u, v in ((0.3, d0 + 0.8), (w - 0.3, d0 + 0.8), (w - 0.3, d0 + depth), (0.3, d0 + depth))], [(0, 0), (.1, 0), (.1, .3), (0, .3)], pc)
        if r.random() < 0.6: P.grid([[T(u, v - 0.05, hh * t) for u, v in o[1:5]] for t in (0.68, 0.78)], [[(0.1 * i, t) for i in range(4)] for t in (0, 0.1)], gold(P))
        x += w + (1.5 if lean else 0.0)
def plates(P, x, y, z, r, n=4):       # stack of plates: one turned part, a rim per plate
    pr = [(0.02, 0), (r * 0.6, 0)]
    for k in range(n): pr += [(r, k * 0.55 + 0.42), (r * 0.97, k * 0.55 + 0.58), (r * 0.8, k * 0.55 + 0.55)]
    P.lathe((x, y, z), pr[:-1] + [(r * 0.6, n * 0.55 - 0.3), (0.02, n * 0.55 - 0.32)], steel(P), 16)
def jug(P, x, y, z, k=1.0, slot=None): P.lathe((x, y, z), [(0.02, 0), (1.0 * k, 0), (1.35 * k, 0.5 * k), (1.4 * k, 1.8 * k), (0.8 * k, 3.2 * k), (0.7 * k, 4.0 * k), (1.0 * k, 4.5 * k), (0.7 * k, 4.6 * k), (0.02, 4.2 * k)], steel(P) if slot is None else slot, 11)

# ---- cloth -----------------------------------------------------------------------------------------------------------
def drape(P, slot, x0, x1, y0, y1, z, drop, r=1.4, ripple=0.7, wave=5.2, hem=0.5, n=(34, 34), seed=1, puff=0.0):
    """a cloth over a block: drop = (left, right, front, back) hanging lengths; soft edge of radius r, folds that open towards the hem.  uv 0..1 over the cloth as it lies flat"""
    g = np.random.default_rng(seed); f = g.uniform(0, 6.28, 6); L, R, F, B = drop
    def axis(a, b, da, db, m):
        inner = max(4, int(m * (b - a) / (b - a + da + db))); q = []
        if da: q += list(np.linspace(a - da, a, max(5, int(m * da / (b - a + da + db)) + 4), endpoint=False))
        q += list(np.linspace(a, b, inner + 1))
        if db: q += list(np.linspace(b, b + db, max(5, int(m * db / (b - a + da + db)) + 4) + 1))[1:]
        return q
    X = axis(x0, x1, L, R, n[0]); Y = axis(y0, y1, F, B, n[1]); X0, X1, Y0, Y1 = X[0], X[-1], Y[0], Y[-1]
    def fall(e): a = min(e / r, math.pi / 2); return r * math.sin(a), r * (1 - math.cos(a)) + max(0, e - r * math.pi / 2)
    rows = []; uv = []
    for y in Y:
        row = []; u = []
        for x in X:
            ex = max(x0 - x, x - x1, 0); ey = max(y0 - y, y - y1, 0); sx = -1 if x < x0 else 1; sy = -1 if y < y0 else 1; ox, dx = fall(ex); oy, dy = fall(ey); px = min(max(x, x0), x1); py = min(max(y, y0), y1); d = max(dx, dy)
            lim = L if x < x0 else R if x > x1 else F if y < y0 else B; k = min(1, d / 7.0); fold = math.sin(tau * (py if dx > dy else px) / wave + f[0] + 0.8 * math.sin((px + py) / 7 + f[1])) + 0.4 * math.sin(tau * (py if dx > dy else px) / (wave * 0.53) + f[2])
            out = ripple * k * (1.0 + fold); zz = z - d + (hem * 0.5 * fold * k if d > 1.5 else 0) + puff * max(0, 1 - (2 * (px - x0) / (x1 - x0) - 1) ** 4) * max(0, 1 - (2 * (py - y0) / (y1 - y0) - 1) ** 4) * (d == 0) + (0.12 * math.sin(px * 0.9 + f[3]) * math.sin(py * 0.7 + f[4]) if d == 0 else 0)
            row.append(V3((px + (sx * (ox + out) if ex else 0), py + (sy * (oy + out) if ey else 0), max(zz, 0.15)))); u.append(((x - X0) / (X1 - X0), (y - Y0) / (Y1 - Y0)))
        rows.append(row); uv.append(u)
    P.grid(rows, uv, slot); return X0, X1, Y0, Y1
def pad(P, slot, x0, x1, y0, y1, z0, z1, dome=0.9, n=10, m=6, side=None):
    """upholstered seat / mattress / pillow: straight sides with a round edge, domed top; uv 0..1 over the top"""
    k = lambda t: max(0.0, 1 - abs(2 * t - 1) ** 5); top = [[V3((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / m, z1 - 0.5 + (0.5 + dome) * (k(i / n) * k(j / m)) ** 0.4)) for i in range(n + 1)] for j in range(m + 1)]; P.grid(top, [[(i / n, j / m) for i in range(n + 1)] for j in range(m + 1)], slot)
    E = [(0, i) for i in range(n)] + [(j, n) for j in range(m)] + [(m, i) for i in range(n, 0, -1)] + [(j, 0) for j in range(m, 0, -1)]; E.append(E[0]); hi = [top[j][i] for j, i in E]; c = V3(((x0 + x1) / 2, (y0 + y1) / 2, 0)); bulge = [V3((p.x + 0.25 * np.sign(p.x - c.x), p.y + 0.25 * np.sign(p.y - c.y), (z0 + z1 - 0.5) / 2)) for p in hi]; lo = [V3((p.x, p.y, z0)) for p in hi]; U = [[(q / len(E) * 4, v) for q in range(len(E))] for v in (0.0, 0.06, 0.12)]; P.grid([lo, bulge, hi], U, slot if side is None else side)
def pillow(P, slot, c, size, turn=0.0, tilt=0.0):
    M = Matrix.Translation(c) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(tilt, 4, "X"); n, m = 20, 12; rows = []
    for i in range(m + 1):
        t = math.pi * i / m - math.pi / 2; row = []
        for j in range(n + 1): a = tau * (j % n) / n; s = lambda v, e: math.copysign(abs(v) ** e, v); row.append(M @ V3((size[0] / 2 * s(math.cos(a), 0.55) * math.cos(t) ** 0.55 if abs(math.cos(t)) > 1e-6 else 0, size[1] / 2 * s(math.sin(a), 0.55) * max(0, math.cos(t)) ** 0.55, size[2] / 2 * s(math.sin(t), 0.9))))
        rows.append(row)
    P.grid(rows, [[(j / n, i / m) for j in range(n + 1)] for i in range(m + 1)], slot)
def runner_map(name, w, h, base=(198, 34, 16), alt=(146, 18, 10), line=(242, 198, 66), px=12): return material(name, HP.weave_paint(w, h, base, alt, line, px, 6, 1.0, 0.8, 0.5).c, 0.92)

# ---- tables ----------------------------------------------------------------------------------------------------------
def table_wood(P, W, D, H=14.0, rim="orange", top="dark", legs=None, slim=False):
    hx, hy = W / 2, D / 2; l = leg_wood(P) if legs is None else legs; q = 1.9 if not slim else 1.5
    for x in (-hx + 2.3, hx - 2.3):
        for y in (-hy + 2.3, hy - 2.3): P.lathe((x, y, 0), [(0.02, 0), (q * 0.7, 0), (q * 0.85, 0.5), (q * 0.7, 1.3), (q * 0.82, 4.5), (q, H - 4.2), (q * 0.8, H - 3.6), (q, H - 3.0), (q, H - 2.2)], l, 12)
    for y in (-hy + 1.5, hy - 2.5): P.board(-hx + 3, hx - 3, y, y + 1.0, H - 4.6, H - 2.0, "dark", "x", 0.2)
    for x in (-hx + 1.5, hx - 2.5): P.board(x, x + 1.0, -hy + 3, hy - 3, H - 4.6, H - 2.0, "dark", "y", 0.2)
    n = max(2, round(D / 8)); P.boards("y", -hy + 1.4, hy - 1.4, n, (-hx + 1.4, hx - 1.4), H - 2.1, H - 0.45, top, gap=0.06, jit=0.0, r=0.15, lift=0.0)
    for y in (-hy + 0.2, hy - 1.9): P.board(-hx + 0.2, hx - 0.2, y, y + 1.7, H - 2.2, H, rim, "x", 0.5)
    for x in (-hx + 0.2, hx - 1.9): P.board(x, x + 1.7, -hy + 1.7, hy - 1.7, H - 2.2, H - 0.02, rim, "y", 0.5)
def claw_leg(P, x, y, z, k=1.0, slot=None):       # short bent leg of the castle furniture, out at the knee, a rolled foot; (x, y) = corner it stands under
    d = V3((math.copysign(1, x), math.copysign(1, y), 0)).normalized(); s = brass(P) if slot is None else slot; q = lambda o, h: V3((x, y, 0)) + d * o + V3((0, 0, h))
    P.tube([q(-1.2, z), q(0.0, z - 1.6 * k), q(0.35, z * 0.62), q(-0.6, z * 0.36), q(-0.5, 1.5), q(0.5, 0.75)], [1.7 * k, 1.75 * k, 1.35 * k, 0.95 * k, 0.9 * k, 0.75 * k], s, 10); P.blob(q(0.75, 0.85), 0.95 * k, s, (1, 1, 0.85), 10, 7)
def table_gold(P, W, D, H=16.0, name="gold_top"):
    hx, hy = W / 2, D / 2; g = brass(P); o = olive(P)
    for x in (-hx + 2.2, hx - 2.2):
        for y in (-hy + 2.2, hy - 2.2): claw_leg(P, x, y, H - 5.2)
    P.box(-hx + 1.4, hx - 1.4, -hy + 1.4, hy - 1.4, H - 5.8, H - 1.8, 0.5, o, "x"); P.box(-hx + 0.9, hx - 0.9, -hy + 0.9, hy - 0.9, H - 4.3, H - 3.5, 0.3, g, "x")
    for y in (-hy + 0.2, hy - 3.0): P.box(-hx + 0.2, hx - 0.2, y, y + 2.8, H - 2.2, H, 0.7, g, "x")
    for x in (-hx + 0.2, hx - 3.0): P.box(x, x + 2.8, -hy + 2.6, hy - 2.6, H - 2.2, H - 0.02, 0.7, g, "y")
    s = own(P, name, lambda: material(name, HP.weave_paint(min(48, W - 5.6), min(48, D - 5.6), (112, 22, 14), (84, 14, 10), (52, 10, 6), 8, 6, 1.0, 0.5, 0.2).c, 0.9)); P.box(-hx + 2.6, hx - 2.6, -hy + 2.6, hy - 2.6, H - 2.0, H - 0.35, 0.1, P.m("dark"), special={"+z": s})

# ---- things on it ----------------------------------------------------------------------------------------------------
def pot(P, x, y, z, r=4.6, h=7.0, lid=True):
    s = steel(P); P.lathe((x, y, z), [(0.02, 0), (r * 0.9, 0), (r, 0.5), (r, h), (r * 1.06, h + 0.25), (r * 1.0, h + 0.5), (r * 0.9, h + 0.2)], s, 26); i = iron(P); P.tube([V3((x + r * 1.01 * math.cos(a), y + r * 1.01 * math.sin(a), z + h * 0.74)) for a in np.linspace(0, tau, 27)[:-1]], 0.2, i, 5, closed=True)
    if lid: P.lathe((x, y, z + h + 0.3), [(r * 1.0, 0), (r * 0.92, 0.5), (r * 0.5, 1.2), (0.8, 1.45), (0.6, 2.0), (1.1, 2.3), (1.0, 2.8), (0.02, 3.0)], s, 26)
    else: P.lathe((x, y, z), [(r * 0.95, h + 0.1), (r * 0.92, h - 1.0), (0.02, h - 0.9)], P.m("soup"), 22)
    for sg in (-1, 1): P.tube([V3((x + sg * r, y - 1.0, z + h * 0.8)), V3((x + sg * (r + 1.2), y - 0.7, z + h * 0.84)), V3((x + sg * (r + 1.2), y + 0.7, z + h * 0.84)), V3((x + sg * r, y + 1.0, z + h * 0.8))], 0.32, i, 6)
def soup(P, x, y, z, k=1.0): P.lathe((x, y, z), [(0.02, 0), (1.6 * k, 0), (2.7 * k, 1.0 * k), (3.1 * k, 2.2 * k), (2.85 * k, 2.35 * k), (2.6 * k, 1.8 * k)], steel(P), 20); P.lathe((x, y, z), [(2.65 * k, 1.75 * k), (0.02, 1.8 * k)], P.m("soup"), 18)
def cup(P, x, y, z, k=1.0): P.lathe((x, y, z), [(0.02, 0), (0.95 * k, 0), (1.15 * k, 2.3 * k), (1.0 * k, 2.35 * k), (0.95 * k, 1.9 * k)], linen(P), 14); P.lathe((x, y, z), [(0.97 * k, 1.85 * k), (0.02, 1.9 * k)], P.m("blue"), 12)
def dish(P, x, y, z, r=4.4, turn=0.0, meat=True):
    P.lathe((x, y, z), [(0.02, 0), (r * 0.6, 0), (r, 0.6), (r * 0.98, 0.8), (r * 0.65, 0.35), (0.02, 0.3)], linen(P), 28); a = lambda q, d: (x + d * math.cos(turn + q), y + d * math.sin(turn + q))
    b = plain(P, "roast", (196, 112, 36), 0.6, 0, 0.16, 41); g = P.m("green"); c = a(0.4, r * 0.30); P.blob((c[0], c[1], z + 1.0), r * 0.36, b if meat else P.m("red"), (1.35, 0.85, 0.75), 14, 9, 0.06)
    for q, d, s in ((2.2, 0.45, g), (2.8, 0.52, g), (3.5, 0.40, g), (4.4, 0.48, P.m("red")), (5.1, 0.44, P.m("yellow"))): c = a(q, r * d); P.blob((c[0], c[1], z + 0.85), r * 0.17, s, (1, 1, 0.8), 9, 6, 0.12)
def bottle_flask(P, x, y, z, k=1.0): P.lathe((x, y, z), [(0.02, 0), (1.6 * k, 0), (2.4 * k, 0.9 * k), (2.3 * k, 2.4 * k), (1.0 * k, 3.8 * k), (0.8 * k, 5.0 * k), (1.1 * k, 5.3 * k), (0.7 * k, 5.4 * k), (0.02, 5.2 * k)], P.m("blue"), 16); P.blob((x, y, z + 5.9 * k), 0.8 * k, linen(P), n=9, m=6)
def bricks(P, x0, x1, z0, z1, y, slot, rows, across, deep=2.4, hole=None, side=None, g=0.1, seed=2):
    """wall of single stones, front at y (looks to -y); hole(x, z) = True where none stands; side = Matrix to turn the wall"""
    r = np.random.default_rng(seed); h = (z1 - z0) / rows
    for i in range(rows):
        n = across; w = (x1 - x0) / n; cuts = [x0] + [x0 + w * (j + 0.5) for j in range(n)] + [x1] if i % 2 else [x0 + w * j for j in range(n + 1)]
        for a, b in zip(cuts, cuts[1:]):
            if hole and hole((a + b) / 2, z0 + h * (i + 0.5)): continue
            d = r.uniform(-0.22, 0.22); P.box(a + g, b - g, y + d, y + deep, z0 + h * i + g, z0 + h * (i + 1) - g, 0.45, slot, "x", 12, off=(r.random(), r.random()), M=side)

# ---- whole pieces both recipes use ------------------------------------------------------------------------------------
def low_doors(P, B, n, z0, z1, y):    # row of small flap doors with a knob, as under every shelf of these houses
    for k in range(n): a = B[0] + (B[1] - B[0]) * k / n; b = B[0] + (B[1] - B[0]) * (k + 1) / n; drawer(P, a, b, z0, z1, y)
def spear_rack(name, W, count, H=48):
    P = HP.Piece(name, 29)
    for x in (-W / 2 + 0.3, W / 2 - 1.8):
        for k in range(6): P.board(x, x + 1.5, -7.4, 7.4, 7.7 * k + 0.05, 7.7 * (k + 1) - 0.05, "orange", "y", 0.3)
    P.boards("x", -W / 2 + 1.8, W / 2 - 1.8, W // 8, (6.2, 7.3), 0, 46, "dark", jit=0, lift=0); P.boards("x", -W / 2, W / 2, W // 6, (-7.9, 7.7), 46.2, 48, "orange", jit=0.1); P.board(-W / 2 + 1.8, W / 2 - 1.8, -7.2, 6.4, 0, 1.6, "orange", "x", 0.3)
    for z in (17, 32): P.board(-W / 2 + 1.8, W / 2 - 1.8, 3.0, 4.6, z, z + 2.0, "orange", "x", 0.3)
    for k in range(count):
        x = 7.2 * (k - (count - 1) / 2); P.tube([V3((x, -3.0 + 4.6 * z / 44, 1.6 + z)) for z in np.linspace(0, 34, 5)], 0.6, leg_wood(P), 9); rows = [[V3((x + w * a, 0.6 + 0.1 * z + t * b, 35.2 + z)) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1), (1, 0))] for z, w, t in ((0, 0.6, 0.5), (1, 1.5, 0.5), (2.6, 1.75, 0.5), (5.0, 1.2, 0.4), (7.6, 0.05, 0.04))]; P.grid(rows, [[(j / 4, i / 5) for j in range(5)] for i in range(5)], steel(P))
        for y in (-5.5, 0, 5.5): P.blob((x, y, 48.0), 0.42, steel(P), (1, 1, 0.6), 8, 5)
    return P
