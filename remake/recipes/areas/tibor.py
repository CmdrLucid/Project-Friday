"""Area 'tibor' in Blender: build(g) is called by recipes/dungeon_rooms.py (through tibor_rooms.py), rooms as in lib/areas/tibor.py.
  trees   the round clearing of brown earth under the tree (the tree itself is a model of its own, tibor_things/, set by godot/areas/tibor.gd: shut / open)
  inside  808 .. 815: boards on beams over the dark, read on the pictures (tileset 9, palette 30): boards across the narrow ways, short logs along every edge, between two levels a palisade with round log ends, steps on
          four legs, sticks that prop everything against the trunk; walls of bark from inside: the flowing strips of the tree outside, dark red brown as drawn
  helga   as the green rooms of the thieves' hideout (recipes/areas/helga.py)"""
import importlib.util, math, os
import numpy as np
from mathutils import Matrix, Vector as V3
import gameprop as G, groundkit as GK
from homeprops import Piece
from joinery import own, plain
HERE = os.path.dirname(os.path.abspath(__file__)); Rz = lambda a: Matrix.Rotation(a, 4, "Z"); tau = math.tau
def build(g):
    D = g["D"]
    if "tree" in D: clearing(g)
    elif not D.get("helga"): inside(g)
    else:
        q = importlib.util.spec_from_file_location("area_helga", os.path.join(HERE, "helga.py")); m = importlib.util.module_from_spec(q); q.loader.exec_module(m); m.build(g)

# ---- the clearing ---------------------------------------------------------------------------------------------------------------------------------------------------
MID, R = (320.0, 288.0), 95.0          # read on the picture of 533: 267 x 105 points wide = a circle of 94 round this place
def noise(x, y, s): return math.sin(x / s + 1.7 * math.sin(y / s * .83 + s)) * math.cos(y / s * 1.21 + 1.3 * math.sin(x / s * .71)) 
def earth(P, light=False):
    def make():
        n = 512; y, x = np.mgrid[0:n, 0:n] / n; r = np.random.default_rng(12 + light); t = np.zeros((n, n))
        for f, a in ((2, .5), (5, .35), (11, .28), (23, .22), (47, .18)):
            for _ in range(3): i, j = r.integers(-f, f + 1, 2); t += a * np.sin(tau * (i * x + j * y) + r.uniform(0, tau) + 1.3 * np.sin(tau * (j * x - i * y) / max(1, f // 3) * max(1, f // 3) + r.uniform(0, tau)))
        c = np.array((150., 92, 34)) * (1 + .10 * t)[..., None]; w = np.clip(t * .7 - .15, 0, 1)[..., None]; c = c * (1 - w) + np.array((190., 118, 50)) * w; c *= (1 + r.normal(0, .035, (n, n)))[..., None]
        return G.material("tb_earth", c, .95, normal=t * .9)
    return own(P, "tb_earth", make)
def clearing(g):
    P = Piece("Dun%d_Floor" % g["ROOM"], 533); s = earth(P); N, M = 120, 14; e = plain(P, "tb_earth_edge", (92, 54, 22), .95, 0, .15, 81); rng = np.random.default_rng(5)
    rim = [R + 3.5 * noise(math.cos(a) * 50, math.sin(a) * 50, 9) + 2.5 * math.sin(5 * a + 1) + sum(26 * math.exp(-((a - b + math.pi) % tau - math.pi) ** 4 / .0045) for b in (0, math.pi / 2)) for a in (tau * i / N for i in range(N))]      # the two ways out, east and south, run on a little into the dark
    def at(i, k):
        a = tau * (i % N) / N; q = k / M; r = rim[i % N] * q; x, y = MID[0] + r * math.cos(a), MID[1] + r * math.sin(a)
        z = .55 * noise(x, y, 17) * min(1, (1 - q) * 5) + (-1.6 if k == M else 0); return V3((x, -y, z))
    rows = [[at(-i, k) for i in range(N + 1)] for k in range(M + 1)]; uv = [[(p.x / 96, p.y / 96) for p in r] for r in rows]; P.grid(rows[1:], uv[1:], s, flip=True)
    for i in range(N): P.face([rows[0][0], rows[1][i], rows[1][i + 1]], [(p.x / 96, p.y / 96) for p in (rows[0][0], rows[1][i], rows[1][i + 1])], s)
    skirt = [rows[-1], [V3((p.x + (p.x - MID[0]) * .02, p.y + (p.y + MID[1]) * .02, -9 - 3 * abs(noise(p.x, p.y, 7)))) for p in rows[-1]]]; P.grid(skirt, [[(i / 6, 0) for i in range(N + 1)], [(i / 6, .3) for i in range(N + 1)]], e)
    leaf = [plain(P, "tb_grass_%d" % i, c, .9, 0, .12, 82 + i) for i, c in enumerate(((52, 118, 36), (84, 158, 46), (34, 86, 34)))]; white = plain(P, "tb_petal", (236, 232, 226), .8, 0, .05, 86); red = plain(P, "tb_petal_red", (206, 40, 34), .8, 0, .05, 87); gold = plain(P, "tb_heart", (240, 196, 60), .7, 0, .05, 88)
    def tuft(x, y, n, h):
        for _ in range(n):
            a = rng.uniform(0, tau); r = rng.uniform(0, 4.5); b = V3((x + r * math.cos(a), -y + r * math.sin(a), -.3)); d = V3((math.cos(a), math.sin(a), 0)) * rng.uniform(1.0, 4.0); w = V3((-math.sin(a), math.cos(a), 0)) * rng.uniform(.5, .8); q = h * rng.uniform(.6, 1.1); m = leaf[int(rng.integers(3))]
            p = [b - w, b + w, b + d * .5 + w * .8 + V3((0, 0, q * .7)), b + d * .5 - w * .8 + V3((0, 0, q * .7))]; t = b + d * 1.15 + V3((0, 0, q)); P.face(p, [(0, 0), (1, 0), (1, .6), (0, .6)], m); P.face(p[::-1], [(0, 0), (1, 0), (1, .6), (0, .6)], m); P.face([p[3], p[2], t], [(0, 0), (1, 0), (.5, 1)], m); P.face([t, p[2], p[3]], [(0, 0), (1, 0), (.5, 1)], m)
    def flower(x, y, h, c):
        z = V3((x, -y, h)); P.tube([V3((x, -y, -.3)), z], .22, leaf[0], 5)
        for i in range(5): a = tau * i / 5 + x; P.blob(z + V3((1.05 * math.cos(a), 1.05 * math.sin(a), .1)), .85, c, (1, 1, .45), 8, 5)
        P.blob(z + V3((0, 0, .45)), .55, gold, (1, 1, .7), 8, 5)
    # beds as drawn: at the two ends of the circle and round the roots
    for x, y in ((252, 344), (378, 224)):
        for _ in range(9): tuft(x + rng.uniform(-10, 10), y + rng.uniform(-10, 10), 6, 7.0)
        for i in range(9): flower(x + rng.uniform(-10, 10), y + rng.uniform(-10, 10), rng.uniform(5, 8), white if i % 3 else red)
    for x, y in ((262, 296), (274, 318), (326, 246), (338, 262), (308, 316), (290, 244), (346, 304)):
        for _ in range(4): tuft(x + rng.uniform(-6, 6), y + rng.uniform(-6, 6), 6, 6.5)
    for a in np.linspace(0, tau, 46)[:-1]:                # thin grass on the edge
        if rng.random() < .55: tuft(MID[0] + (R - 3) * math.cos(a), MID[1] + (R - 3) * math.sin(a), 4, 4.5)
    g["save"](P)

# ---- inside the trunk ------------------------------------------------------------------------------------------------------------------------------------------------
BARK = [(14, 5, 6), (40, 15, 13), (78, 32, 25), (118, 54, 42), (156, 86, 66)]
def bark_mat(P, name="tb_bark"):
    def make():
        n = 512; y, x = np.mgrid[0:n, 0:n] / n; a, h = tau * x, tau * y; s = a * 9 + 1.6 * np.sin(h + .54 * np.sin(3 * a)) + .8 * np.sin(4 * a + 2 * h) + .25 * np.sin(3 * h + 5 * a); rings = .35 * np.sin(s * 2 + h) + .27 * np.cos(s * 4 - h) + .18 * np.sin(s * 6 + 5 * h)
        b = .50 + .20 * np.sin(s) + .10 * np.cos(2 * s - .54) + .12 * rings - .34 * np.exp(-(np.sin(.5 * s + .5 * h + .45 * np.sin(3 * s)) ** 2) / .05) + np.random.default_rng(126).normal(0, .03, x.shape); t = np.clip(b, 0, 1)
        return G.material(name, np.stack([np.interp(t, np.linspace(0, 1, 5), c) for c in zip(*BARK)], 2), .9, normal=b * 5)
    return own(P, name, make)
def board(P): return own(P, "tb_board", lambda: G.wood("tb_board", (196, 128, 36), 4, 41, 512, .75, 1.5))
def log_(P): return own(P, "tb_log", lambda: G.wood("tb_log", (206, 144, 50), 4, 43, 256, .7, 1.4))
def under(P): return own(P, "tb_under", lambda: G.wood("tb_under", (34, 19, 8), 4, 45, 256, .9, 1.2))
def ends(P):
    def make():
        n = 64; y, x = np.mgrid[0:n, 0:n] / n - .5; r = np.hypot(x, y) * 2; c = np.array((214., 158, 74)) * (1 - .22 * (np.sin(r * 17) > .2) - .5 * (r > .86))[..., None]; return G.material("tb_ends", c, .85)
    return own(P, "tb_ends", make)
def hollow(P): return plain(P, "tb_hollow", (5, 3, 3), 1.0, 0, 0, 91)
def disc(P, M, c, r, s, n=12):
    q = [M @ (V3(c) + V3((r * math.cos(tau * i / n), 0, r * math.sin(tau * i / n)))) for i in range(n)]; P.face(q, [(.5 + .5 * math.cos(tau * i / n), .5 + .5 * math.sin(tau * i / n)) for i in range(n)], s)
def inside(g):
    D, H, KIND, edges, rects, save, ROOM = (g[k] for k in ("D", "H", "KIND", "edges", "rects", "save", "ROOM")); rng = np.random.default_rng(ROOM); P = Piece("Dun%d_Floor" % ROOM, ROOM); W = {c for c in H if KIND[c] == "w"}; b, l, u, en = board(P), log_(P), under(P), ends(P)
    def run(c, d):
        n = 1
        for sg in (1, -1):
            q = (c[0] + d[0] * sg, c[1] + d[1] * sg)
            while q in W and H[q] == H[c] and n < 9: n += 1; q = (q[0] + d[0] * sg, q[1] + d[1] * sg)
        return n
    def lay(c):                                          # along which way the boards of a cell run
        nx, ny = run(c, (1, 0)), run(c, (0, 1))
        if nx <= 2 and ny <= 2: return "y" if nx < ny else "x" if ny < nx else "y"
        return "x" if nx <= 2 else "y" if ny <= 2 else "Y"
    way = {c: lay(c) for c in W}
    for _ in range(2):                                   # single cells follow their neighbours
        for c in W:
            q = [way[k] for k in ((c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], c[1] + 1), (c[0], c[1] - 1)) if k in W and H[k] == H[c]]
            if q and way[c] not in q: way[c] = max(set(q), key=q.count)
    if ROOM == 809:                                      # the round floor: every quarter turned against the next, as drawn
        for c in W:
            if H[c] == 0: way[c] = "x" if (c[0] < 17) == (c[1] < 18) else "Y"
    for h in sorted({H[c] for c in W}):
        z = 16.0 * h
        for w in "xyY":
            for a, c, d, e in rects({k for k in W if H[k] == h and way[k] == w}):
                P.face([V3((16 * a, -16 * e, z - 2.8)), V3((16 * d, -16 * e, z - 2.8)), V3((16 * d, -16 * c, z - 2.8)), V3((16 * a, -16 * c, z - 2.8))], [(0, 0), (1, 0), (1, 1), (0, 1)], u)
                A, B = (16 * c, 16 * e) if w == "x" else (16 * a, 16 * d); C0, C1 = (16 * a, 16 * d) if w == "x" else (16 * c, 16 * e); n = round((B - A) / 5.34)
                for i in range(n):
                    p, q = A + (B - A) * i / n + .45, A + (B - A) * (i + 1) / n - .45; cut = [C0] + ([C0 + 16 * k for k in range(3 + i % 2 * 2, (C1 - C0) // 16 - 1, 5)] if w == "Y" else []) + [C1]
                    for s, t in zip(cut, cut[1:]):
                        o = (int(rng.integers(4)) / 4, rng.random()); k = z + rng.uniform(-.25, .1)
                        if w == "x": P.box(s + .1, t - .1, -q, -p, k - 3, k, 1.1, b, "x", 32, off=o)
                        else: P.box(p, q, -t + .1, -s - .1, k - 3, k, 1.1, b, "y", 32, off=o)
        L = {c for c in W if H[c] == h}
        def f(c, q): return None if q in W and H[q] >= h else 16.0 * H[q] if q in W else -999.0      # palisade down to the next level, or free edge
        for o, a, n, zb in edges(L, f):
            M = Matrix.Translation((o[0], o[1], 0)) @ Rz(a); free = zb < -900; step = h - zb / 16 == 1 or n <= 32 and free and any(H.get((c[0] + i, c[1] + j), h) == h + 1 for c in L for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if abs(16 * c[0] + 8 - (M @ V3((n / 2, 0, 0))).x) < 24 and abs(-16 * c[1] - 8 - (M @ V3((n / 2, 0, 0))).y) < 24)
            x = 0.0
            while x < n - .5: w = min(16.0, n - x); P.tube([M @ V3((x + .5, .4, z - 1.2)), M @ V3((x + w - .5, .4, z - 1.2))], 1.9 + rng.uniform(-.15, .15), l, 9, vlen=24); [disc(P, M @ Matrix.Translation((x + (.45 if e < 0 else w - .45), .4, z - 1.2)) @ Rz(-math.pi / 2 if e < 0 else math.pi / 2), (0, 0, 0), 1.7, en, 9) for e in (-1, 1)]; x += w
            if free:
                P.box(.3, n - .3, -.4, 2.6, z - 8.5, z - 2.4, .8, u, "x", 32, M=M)                                                                                       # the beam below the edge, and what holds it
                if step: [P.tube([M @ V3((t, 1.2, z - 2)), M @ V3((t, 1.2, z - 17))], 1.5, l, 8, vlen=24) for t in (2.2, n - 2.2)]
                else:
                    for t in np.arange(12 + rng.uniform(0, 14), n - 6, 74): k = rng.uniform(-9, 9); P.tube([M @ V3((t, 1.6, z - 6)), M @ V3((t + k, -20 - rng.uniform(0, 6), z - 26 - rng.uniform(0, 10)))], 1.5, under(P), 7, vlen=24)
            elif step: [P.tube([M @ V3((t, .6, z - 2)), M @ V3((t, .6, zb))], 1.5, l, 8, vlen=24) for t in (2.2, n - 2.2)]; P.face([M @ V3(q) for q in ((0, 2.4, zb - 3), (n, 2.4, zb - 3), (n, 2.4, z - 2), (0, 2.4, z - 2))], [(0, 0), (1, 0), (1, .5), (0, .5)], hollow(P))
            else:                                                                                                                                                                    # palisade: posts, panels between them, round ends on top
                P.box(0, n, .6, 3, zb - 1, z - 2.5, .3, u, "z", 32, M=M); k = 0
                for t in np.arange(0, n - .1, 8.0):
                    P.box(t + .3, t + 1.9, -.7, 1.5, zb, z - 5, .5, l, "z", 32, M=M, off=(rng.random(), 0)); P.box(t + 2.6, t + 7.5, .1, 1.4, zb + 1.2, z - 7, .4, b, "z", 32, M=M, off=(rng.random(), rng.random())); P.tube([M @ V3((t + 5, -2.4, z - 4.4)), M @ V3((t + 5, 3, z - 4.4))], 2.7, l, 10, vlen=16); disc(P, M, (t + 5, -2.42, z - 4.4), 2.5, en); k += 1
                P.box(.2, n - .2, -.5, 1.2, zb + 9, zb + 11, .5, l, "x", 32, M=M)
    for e in D["exits"]:                                 # stairs that go on down out of sight
        if e["stairs"] >= 0: continue
        c = e["cells"]; d = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}[e["side"]]
        for k in (1, 2):
            x0, y0, x1, y1 = 16 * (c[0][0] + d[0] * k), 16 * (c[0][1] + d[1] * k), 16 * (c[-1][0] + d[0] * k) + 16, 16 * (c[-1][1] + d[1] * k) + 16; z = e["z"] - 16.0 * k; al = "x" if d[1] else "y"
            for i in range(3):
                if al == "x": P.box(x0, x1, -y0 - 16 * (i + 1) / 3 + .3, -y0 - 16 * i / 3 - .3, z - 3, z, .7, b, "x", 32)
                else: P.box(x0 + 16 * i / 3 + .3, x0 + 16 * (i + 1) / 3 - .3, -y1, -y0, z - 3, z, .7, b, "y", 32)
            for x in (x0 + 2, x1 - 2):
                for y in (y0 + 2, y1 - 2): P.tube([V3((x, -y, z - 2)), V3((x, -y, z - 17))], 1.4, l, 8, vlen=24)
    if D.get("carpet"): carpet(P, W, H)
    save(P); [wall(g, k, r) for k, r in enumerate(D["runs"])]
GREEN = [(14, 20), (13, 20), (12, 21), (12, 21), (12, 21), (12, 21), (13, 20), (14, 20)]
def carpet(P, W, H):
    """809: the green carpet of the arena with its border of red and gold"""
    gr = own(P, "tb_carpet", lambda: G.material("tb_carpet", np.array((44., 112, 26)) * (1 + .10 * np.sin(np.mgrid[0:128, 0:128][0] * tau / 4) * np.sin(np.mgrid[0:128, 0:128][1] * tau / 4) + np.random.default_rng(3).normal(0, .09, (128, 128)))[..., None], .97)); red = plain(P, "tb_carpet_red", (150, 40, 20), .95, 0, .08, 92); au = plain(P, "tb_carpet_gold", (216, 150, 52), .9, 0, .08, 93)
    C = {(x, y) for x in range(13, 21) for y in range(14, 22)} - {(13, 14), (13, 21), (20, 14), (20, 21)} - {(13, 15), (14, 14), (19, 14), (20, 15), (13, 20), (14, 21), (19, 21), (20, 20)}
    C = {c for c in C if W and H.get(c) == 0}
    for x, y in C: P.face([V3((16 * x, -16 * y - 16, .5)), V3((16 * x + 16, -16 * y - 16, .5)), V3((16 * x + 16, -16 * y, .5)), V3((16 * x, -16 * y, .5))], [(x / 4, -y / 4), (x / 4 + .25, -y / 4), (x / 4 + .25, -y / 4 + .25), (x / 4, -y / 4 + .25)], gr)
    def frame(C):
        for x, y in C:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + dx, y + dy) in C: continue
                for a, b, s, z in ((-1.5, 4.6, red, .75), (.8, 2.4, au, .95)):
                    lo, hi = sorted((8 - a, 8 - b)); r = (16 * x + 8 + (min(dx * lo, dx * hi) if dx else -8 - 1.5 * (s == red)), 16 * y + 8 + (min(dy * lo, dy * hi) if dy else -8 - 1.5 * (s == red)), 16 * x + 8 + (max(dx * lo, dx * hi) if dx else 8 + 1.5 * (s == red)), 16 * y + 8 + (max(dy * lo, dy * hi) if dy else 8 + 1.5 * (s == red)))
                    P.face([V3((r[0], -r[3], z)), V3((r[2], -r[3], z)), V3((r[2], -r[1], z)), V3((r[0], -r[1], z))], [(0, 0), (1, 0), (1, 1), (0, 1)], s)
    frame(C); frame({(16, 17), (17, 17), (16, 18), (17, 18)})
def wall(g, k, r):
    D, ROOM = g["D"], g["ROOM"]; side, line, a, b, top = r[:5]; P = Piece("Dun%d_Wall%s" % (ROOM, r[8]), ROOM * 9 + k); L = 16.0 * (b - a); s = bark_mat(P); X, Y = 16 * line, -16 * line; u0 = {"N": 0, "E": 288, "S": 576, "W": 864}[side] + 37 * ROOM
    M, Tx = {"N": (Matrix.Translation((16 * a, Y, 0)), lambda t: t), "S": (Matrix.Translation((16 * b, Y, 0)) @ Rz(math.pi), lambda t: L - t), "W": (Matrix.Translation((X, -16 * b, 0)) @ Rz(math.pi / 2), lambda t: L - t), "E": (Matrix.Translation((X, -16 * a, 0)) @ Rz(-math.pi / 2), lambda t: t)}[side]
    doors = [(Tx(8.0 * ((c := [q[0] if side in "NS" else q[1] for q in e["cells"]])[0] + c[-1] + 1) - 16 * a), e["z"], 15.0 if len(c) > 1 else 11.0, e["to"]) for e in D["exits"] if e["side"] == side and e["stairs"] >= 0]
    low = min(16.0 * h for c, h in g["H"].items() if g["KIND"][c] == "w"); z0 = low - 74
    def out(x, z):                                       # how far the bark stands out of the wall
        q = (x + u0) / 288 * tau * 3; v = z / 110; w = 5.2 * abs(math.sin(q * 2.5 + 1.1 * math.sin(v * 2.1 + q * .7))) ** 1.6 + 2.2 * math.sin(q * 5 + 1.7 * math.sin(v * 3.3 + q)) + 1.2 * math.sin(q * 11 + 5 * v + 1.3 * math.sin(v * 7)); w = max(-1.0, w - 1.5); e = min(1, min(x, L - x) / 14); w = w * (.35 + .65 * e)
        for m, z_, hw, _ in doors:
            d = math.hypot(max(0, abs(x - m) - hw + 2) / 1.0, max(0, z - z_ - 32, z_ - z - 3)); w = w * min(1, d / 14) + (2.6 * math.exp(-((d - 5) / 3.2) ** 2) if d > 0 else 0)
        return min(w, 7.5)
    n = int(L / 4); m_ = int((top - z0) / 7); rag = lambda x: top + 7 * noise(x + u0, 0, 11) + 5 * noise(x + u0, 40, 4); rows = [[V3((L * i / n, -out(L * i / n, zz), zz)) for i in range(n + 1) for zz in (z0 + (rag(L * i / n) - z0) * j / m_,)] for j in range(m_ + 1)]
    P.grid([[M @ p for p in q] for q in rows], [[((p.x + u0) / 96, p.z / 128) for p in q] for q in rows], s)
    lip, h_, day = bark_mat(P, "th_edge_bark"), plain(P, "th_edge_hollow", (5, 3, 3), 1.0, 0, 0, 91), plain(P, "th_edge_day", (226, 214, 160), 1.0, 0, 0, 94, ((226, 214, 160), .8))
    for m, z, hw, to in doors:                           # a knot hole grown open: a dark arch, a lip of bark round it
        A = [(m + hw * math.cos(t), z + 24 + (12 if hw < 13 else 15) * math.sin(t)) for t in np.linspace(0, math.pi, 13)]; q = [(m - hw, z - .5), (m + hw, z - .5)] + A; P.face([M @ V3((x, -3.4, zz)) for x, zz in q], [(0, 0)] * len(q), day if to == 533 else h_)
        P.tube([M @ V3((x + 1.2 * noise(x, zz, 3), -4.0, zz)) for x, zz in [(m + hw + 1.0, z - 8), (m + hw + .6, z + 10)] + [(x + (x - m) * .06, zz + .6) for x, zz in A] + [(m - hw - .6, z + 10), (m - hw - 1.0, z - 8)]], [3.4, 2.8] + [2.4 + .5 * math.sin(i * 2.1) for i in range(13)] + [2.8, 3.4], lip, 10, vlen=48)      # th_edge: marks.gd leaves these parts standing when the wall fades before the lens
    save = g["save"]; save(P)
