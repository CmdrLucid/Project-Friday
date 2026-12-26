"""HELGA in Blender (called by areas/tibor.py): 785 .. 802 with the walls and floors of the thieves' green rooms (areas/thieves.py: boulders, slabs of rock, moss), a row of golden stones along every free edge as drawn, stairs up through
the wall and down under the floor; 479 her cellar: walls of violet logs with posts and a thick beam on top, stairs of round logs, the dark red floor, the shelf wall, the table of boards (picture of 479, tileset 8)."""
import importlib.util, math, os
import numpy as np
from mathutils import Matrix, Vector as V3
import cavekit as C, gameprop as G
from homeprops import Piece
from joinery import own, plain
HERE = os.path.dirname(os.path.abspath(__file__)); Q = importlib.util.spec_from_file_location("area_thieves", os.path.join(HERE, "thieves.py")); T = importlib.util.module_from_spec(Q); Q.loader.exec_module(T); Rz = lambda a: Matrix.Rotation(a, 4, "Z")
def build(g): (cellar if g["ROOM"] == 479 else tunnels)(g)
def tunnels(g):
    D, H, ROOM = g["D"], g["H"], g["ROOM"]; rim = C.rim; C.rim = lambda P, a, b, z, seed=0, golden=False: rim(P, a, b, z, seed, True); T.falling = lambda *a, **k: None; T.RIVER[801] = ((8, 6), (0, 1)); ways = T.ways; all_ = D["exits"]
    def level(P, G_, BODY): D["exits"] = [e for e in all_ if not e["stairs"]]; ways(P, G_, BODY); D["exits"] = all_
    T.ways = level; T.decor = lambda *a, **k: None; low = min(16.0 * h for c, h in H.items() if g["KIND"][c] == "s"); T.body = lambda G_, h: low - 120.0; real = g["save"]
    def save(P, marks=()):
        if P.name.endswith("_Floor"): down(P, D)
        real(P, marks)
    T.build(dict(g, save=save))
def down(P, D):              # where the stairs go on under the floor: a dark mouth in the face behind the last step
    for e in D["exits"]:
        if e["stairs"] >= 0: continue
        c = e["cells"]; x0, y0, x1, y1 = 16 * c[0][0], 16 * c[0][1], 16 * c[-1][0] + 16, 16 * c[-1][1] + 16; v = C.void(P); z = float(e["z"])
        q = {"S": [(x0, y1), (x1, y1)], "N": [(x1, y0), (x0, y0)], "E": [(x1, y1), (x1, y0)], "W": [(x0, y0), (x0, y1)]}[e["side"]]; d = {"S": (0, -.6), "N": (0, .6), "E": (-.6, 0), "W": (.6, 0)}[e["side"]]
        p = [V3((q[0][0] + d[0], -(q[0][1] + d[1]), z)), V3((q[1][0] + d[0], -(q[1][1] + d[1]), z)), V3((q[1][0] + d[0], -(q[1][1] + d[1]), z + 27)), V3((q[0][0] + d[0], -(q[0][1] + d[1]), z + 27))]; P.face(p, [(0, 0), (1, 0), (1, 1), (0, 1)], v); P.face(p[::-1], [(0, 0), (1, 0), (1, 1), (0, 1)], v)

# ---- 479 -------------------------------------------------------------------------------------------------------------------------------------------------------------
def logwood(P, k=0): c = ((124, 60, 94), (102, 46, 76), (142, 76, 110), (76, 32, 56))[k]; return own(P, "hg_log_%d" % k, lambda: G.wood("hg_log_%d" % k, c, 3, 51 + k, 256, .75, 1.3))
def cut(P):
    def make(): n = 64; y, x = np.mgrid[0:n, 0:n] / n - .5; r = np.hypot(x, y) * 2; return G.material("hg_ends", np.array((178., 92, 136)) * (1 - .24 * (np.sin(r * 16) > .1) - .45 * (r > .86))[..., None], .85)
    return own(P, "hg_ends", make)
def red(P):
    def make():
        n = 256; r = np.random.default_rng(3); y, x = np.mgrid[0:n, 0:n] / n * math.tau; t = sum(.3 * np.sin(a * x + b * y + r.uniform(0, 6)) for a, b in ((3, 1), (-2, 4), (5, -3), (7, 6), (-9, 5))); s = r.normal(0, 1, (n, n)); s = (s + np.roll(s, 1, 0) + np.roll(s, 1, 1)) / 1.7
        return G.material("hg_floor", np.array((104., 24, 26)) * (1 + .10 * t + .13 * s)[..., None] + np.array((60., 26, 4)) * np.clip(s - .9, 0, 1)[..., None], .97, normal=s * .8)
    return own(P, "hg_floor", make)
def disc(P, M, c, r, s, n=12): q = [M @ (V3(c) + V3((r * math.cos(math.tau * i / n), 0, r * math.sin(math.tau * i / n)))) for i in range(n)]; P.face(q, [(.5 + .5 * math.cos(math.tau * i / n), .5 + .5 * math.sin(math.tau * i / n)) for i in range(n)], s)
def pole(P, a, b, r, s, seg=10, caps=True):
    P.tube([a, b], r, s, seg, vlen=48)
def logs(P, M, L, z0, z1, g, holes=()):      # a wall: logs one on the other, posts, the beam on top
    n = max(1, round((z1 - 7 - z0) / 8.0)); h = (z1 - 7 - z0) / n
    for i in range(n):
        z = z0 + h * (i + .5); X = [(0.0, L)]
        for m, w, a, b in holes:
            if a < z + h / 2 - .5 and b > z - h / 2 + .5: X = [q for u, v in X for q in ((u, min(v, m - w)), (max(u, m + w), v)) if q[1] - q[0] > 1]
        for u, v in X: pole(P, M @ V3((u, 1.2, z)), M @ V3((v, 1.2, z)), h * .53, logwood(P, int(g.integers(3))), 10)
    P.face([M @ V3(q) for q in ((0, 4.0, z0), (L, 4.0, z0), (L, 4.0, z1), (0, 4.0, z1))], [(0, 0), (1, 0), (1, 1), (0, 1)], logwood(P, 3))
    T_ = [2.0] + [t for t in np.arange(48, L - 24, 48)] + [L - 2]
    for t in T_:
        if not any(abs(t - m) < w for m, w, a, b in holes): pole(P, M @ V3((t, -1.6, z0)), M @ V3((t, -1.6, z1 - 5)), 2.7, logwood(P, 1), 10)
    for m, w, a, b in holes:
        for t in (m - w, m + w): pole(P, M @ V3((t, -1.8, a)), M @ V3((t, -1.8, b)), 2.8, logwood(P, 2), 10)
        pole(P, M @ V3((m - w - 3, -1.8, b)), M @ V3((m + w + 3, -1.8, b)), 2.8, logwood(P, 2), 10); P.face([M @ V3(q) for q in ((m - w, 1.0, a), (m + w, 1.0, a), (m + w, 1.0, b), (m - w, 1.0, b))], [(0, 0), (1, 0), (1, 1), (0, 1)], C.void(P))
    s = logwood(P, 1); pole(P, M @ V3((-2, -.6, z1 - 3.6)), M @ V3((L + 2, -.6, z1 - 3.6)), 5.0, s, 12); [disc(P, M @ Matrix.Translation((x, -.6, z1 - 3.6)) @ Rz(a), (0, 0, 0), 4.8, cut(P)) for x, a in ((-2.05, -math.pi / 2), (L + 2.05, math.pi / 2))]
def cellar(g):
    D, H, save, rects, edges = (g[k] for k in ("D", "H", "save", "rects", "edges")); r = np.random.default_rng(479); P = Piece("Dun479_Floor", 479); s = red(P); furniture = {(x, 10) for x in range(10, 16)} | {(14, y) for y in (15, 16, 17)} | {(15, y) for y in (15, 16, 17)}
    step = {(x, y) for x in (8, 9) for y in range(10, 15)} | {(x, y) for x in range(10, 14) for y in (21, 22)}; F = {c: (3 if c in furniture and c[1] == 10 or c in furniture else H[c]) for c in H if c not in step and not (c[1] == 20 and c[0] > 15)}; F.update({c: 0 for c in step if c[1] > 20}); F.update({c: 3 for c in step if c[1] < 15})
    for h in sorted(set(F.values())): C.sheet(P, [(16 * a, 16 * b, 16 * c, 16 * d) for a, b, c, d in rects({c for c in F if F[c] == h})], 16.0 * h, s, 64.0)
    e = plain(P, "hg_dark", (30, 10, 18), .95, 0, .1, 52)
    for o, a, n, zb in edges({c for c in F if F[c] == 3}, lambda c, q: None if q in F and F[q] >= 3 or q in F and q[1] > 20 else -30.0): M = Matrix.Translation((o[0], o[1], 0)) @ Rz(a); P.face([M @ V3(q) for q in ((0, 0, zb), (n, 0, zb), (n, 0, 48), (0, 0, 48))], [(0, 0), (1, 0), (1, 1), (0, 1)], e)
    for o, a, n, zb in edges({c for c in F if F[c] == 0}, lambda c, q: None if q in F else -30.0): M = Matrix.Translation((o[0], o[1], 0)) @ Rz(a); P.face([M @ V3(q) for q in ((0, 0, zb), (n, 0, zb), (n, 0, 0), (0, 0, 0))], [(0, 0), (1, 0), (1, 1), (0, 1)], e)
    # the way behind the door
    C.sheet(P, [(102, 288, 128, 304)], 47.9, s, 64.0); P.box(102, 128, -304, -288, 20, 47.8, .3, e, "x", 32)
    def treads(cells, z, along, low):                    # three round logs side by side, their ends to be seen, four legs, slats below
        x0, y0, x1, y1 = cells; n = 3
        for i in range(n):
            if along == "x": y = -(y0 + (y1 - y0) * (i + .5) / n); a, b = V3((x0 + .3, y, z - 2.7)), V3((x1 - .3, y, z - 2.7)); f = ((a, -math.pi / 2), (b, math.pi / 2))
            else: x = x0 + (x1 - x0) * (i + .5) / n; a, b = V3((x, -y1 + .3, z - 2.7)), V3((x, -y0 - .3, z - 2.7)); f = ((a, 0), (b, math.pi))
            pole(P, a, b, 2.75, logwood(P, int(r.integers(3)))); [disc(P, Matrix.Translation(p) @ Rz(q) @ Matrix.Translation((0, -.06, 0)), (0, 0, 0), 2.6, cut(P)) for p, q in f]
        for x in (x0 + 2, x1 - 2):
            for y in (y0 + 2, y1 - 2): pole(P, V3((x, -y, low)), V3((x, -y, z - 3)), 1.7, logwood(P, 1), 8)
        for k in range(int((z - 6 - low) / 6)): zz = low + 3 + 6 * k; P.box(x0 + 2, x1 - 2, -y1 + 1.2, -y1 + 2.4, zz, zz + 3.2, .5, logwood(P, 3), "x", 32); P.box(x1 - 2.4, x1 - 1.2, -y1 + 2, -y0 - 2, zz, zz + 3.2, .5, logwood(P, 3), "y", 32)
    for i, h in enumerate((8, 7, 6, 5, 4)): treads((128, 160 + 16 * i, 160, 176 + 16 * i), 16.0 * h, "x", 48)
    for x, h in ((160, 2), (176, 2), (192, 1), (208, 1)): treads((x, 336, x + 16, 368), 16.0 * h, "y", 0)
    # table of boards (14 .. 15, 15 .. 17), 32 high
    tb = own(P, "hg_table", lambda: G.wood("hg_table", (188, 72, 26), 4, 57, 512, .6, 1.2)); P.box(225, 255, -287, -241, 48, 77, .6, logwood(P, 1), "x", 32); [P.box(224 + 8 * i + .2, 232 + 8 * i - .2, -288, -240, 77, 80, .6, tb, "y", 32, off=(i / 4, 0)) for i in range(4)]; [P.box(224.4, 255.6, -287.4, -240.6, 48 + 7 * k, 48 + 7 * k + .8, .2, C.void(P), "x", 32) for k in range(1, 4)]
    # retaining wall between the two floors, with its beam (as drawn it is the north wall of the lower way)
    logs(P, Matrix.Translation((128, -336, 0)), 256.0, 0.0, 50.0, r); save(P)
    W = [("N", Matrix.Translation((128, -160, 0)), 128.0, 48.0, [(16.0, 15.0, 128.0, 166.0)]), ("W", Matrix.Translation((128, -384, 0)) @ Rz(math.pi / 2), 224.0, 48.0, [(384 - 296.0, 9.5, 48.0, 90.0)])]
    for name, M, L, z0, holes in W:
        P = Piece("Dun479_Wall" + name, 480 + ord(name)); logs(P, M, L, z0 if name == "N" else 0.0, 176.0, np.random.default_rng(ord(name)), holes); save(P)
    for name, M, L, z0, z1 in (("S", Matrix.Translation((384, -384, 0)) @ Rz(math.pi), 256.0, 0.0, 72.0), ("E", Matrix.Translation((256, -160, 0)) @ Rz(-math.pi / 2), 176.0, 48.0, 128.0), ("E2", Matrix.Translation((384, -336, 0)) @ Rz(-math.pi / 2), 48.0, 0.0, 72.0)):
        P = Piece("Dun479_Wall" + name, 480 + ord(name[0]) + len(name)); logs(P, M, L, z0, z1, np.random.default_rng(len(name))); save(P)
