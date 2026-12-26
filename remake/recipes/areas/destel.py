"""Area 'destel' in Blender: build(g) is called by recipes/dungeon_rooms.py, g = its names (ROOM, D, H, KIND, save ..).  See lib/areas/__init__.py and lib/areas/destel.py.
Read on the pictures of 522 and 546 .. 555: grey stone floor in steps, walls of brown boulders with yellow green moss (553: grey hewn rock); 522 the same in red, bricks round the statue, a pool of lava with three springs in its north bank.
Ground = one soft sheet per height, faces where it drops; walls = the outline, uneven rock, a dark hole with an arch of stones at every way out."""
import math
import numpy as np
from mathutils import Vector as V3
from homeprops import Piece
from joinery import own, plain
from stonemaps import field_stones, brickwork
from gameprop import material
tau = math.tau; TALL = 88.0
def noise(x, y, z, s=0.0): return math.sin(x * .071 + s) * math.sin(y * .083 + 1.7 * s + 1) * math.sin(z * .091 + 2.3) + .6 * math.sin(x * .19 + y * .17 + z * .13 + s) + .3 * math.sin(x * .43 - z * .39 + 2 * s) * math.cos(y * .41)
def build(g):
    ROOM, D, H, KIND, save = (g[k] for k in ("ROOM", "D", "H", "KIND", "save")); red = ROOM == 522; hewn = ROOM == 553
    def wall_m(P): return own(P, "cave_red" if red else "cave_hewn" if hewn else "cave_moss", lambda: field_stones("cave_red", (142, 58, 52), (44, 12, 18), 9.0, 201, spread=.32, flat=.95, moss=(212, 88, 142)) if red else field_stones("cave_hewn", (112, 118, 100), (34, 34, 28), 7.0, 202, spread=.2, flat=.9) if hewn else field_stones("cave_moss", (104, 74, 48), (28, 18, 12), 9.0, 203, spread=.34, flat=.95, moss=(140, 158, 58)))
    def floor_m(P): return own(P, "ground_red" if red else "ground_grey", lambda: field_stones("ground_red", (176, 88, 60), (128, 54, 40), 4.0, 204, spread=.16, flat=1.0) if red else field_stones("ground_grey", (112, 118, 106), (74, 80, 72), 4.0, 205, spread=.16, flat=1.0))
    def side_m(P): return own(P, "bank_red" if red else "bank_grey", lambda: field_stones("bank_red", (128, 62, 48), (46, 16, 16), 7.0, 206, spread=.28, flat=.8) if red else field_stones("bank_grey", (94, 84, 66), (30, 26, 20), 7.0, 207, spread=.28, flat=.8))
    def brick_m(P): return own(P, "altar_brick", lambda: brickwork("altar_brick", (142, 48, 52), (52, 14, 20), 16.0, 8.0, 208))
    def lava_m(P): return own(P, "flow_lava", lambda: material("flow_lava", np.ones((8, 8, 3)) * np.array([238., 86., 20.]), .6))
    def void(P): return plain(P, "cave_dark", (10, 8, 9), 1.0, 0, .05, 209)
    # ---- ground
    P = Piece("Dun%d_Floor" % ROOM, ROOM); N = 4; tops = {}
    def z(i, j, h, soft):                                   # shared points of one height; the rim of a height stays level with the walk map
        return h + (.55 * noise(i * 4., j * 4., h, 3.0) - .35 if soft else 0)
    for (x, y), h in sorted(H.items()):
        k = KIND[(x, y)]; h16 = 16.0 * h - (5.0 if k == "l" else 0); m = lava_m(P) if k == "l" else brick_m(P) if k == "b" else floor_m(P)
        for a in range(N):
            for b in range(N):
                i, j = x * N + a, y * N + b; q = [(i, j + 1), (i + 1, j + 1), (i + 1, j), (i, j)]; u = 64.0 if k == "l" else 32.0
                P.face([V3((4 * p, -4 * r, z(p, r, h16, k == "s"))) for p, r in q], [(4 * p / u, -4 * r / u) for p, r in q], m)
        for dx, dy, e0, e1 in ((1, 0, (1, 1), (1, 0)), (-1, 0, (0, 0), (0, 1)), (0, 1, (0, 1), (1, 1)), (0, -1, (1, 0), (0, 0))):
            o = H.get((x + dx, y + dy)); lo = 16.0 * o - (5.0 if KIND[(x + dx, y + dy)] == "l" else 0) if o is not None else h16 - 30 if h > 0 or k != "l" else h16
            if o is None or lo >= h16 - 1: continue
            m2 = brick_m(P) if k == "b" else side_m(P); up = [h16 + (lo - 1.5 - h16) * t for t in np.linspace(1, 0, max(2, int((h16 - lo) / 6) + 1))]; rows = []; U = []
            for t, zz in enumerate(up):
                row = []; uv = []
                for s in range(N + 1):
                    f = s / N; X = (x + e0[0] + (e1[0] - e0[0]) * f) * 16; Y = (y + e0[1] + (e1[1] - e0[1]) * f) * 16; b = 0 if t in (0, len(up) - 1) or k == "b" else .9 * noise(X, Y, zz, 5.0); zt = z(round(X / 4), round(Y / 4), h16, k == "s") if t == len(up) - 1 else zz
                    row.append(V3((X + dx * b, -Y - dy * b, zt))); uv.append(((X + Y) / 32, zz / 32))
                rows.append(row); U.append(uv)
            P.grid(rows, U, m2)
    if red:                                                  # the three springs: a dark hole under the edge, lava runs out of it
        for x0, x1 in ((22, 23), (25, 28), (30, 31)):
            a, b = 16 * x0 + 1, 16 * x1 - 1; Y = -22 * 16; rows = []; U = []
            P.box(a - 1, b + 1, Y - .5, Y + 6, 52, 70, .3, void(P)); T = np.linspace(0, 1, 13)
            for t in T:
                bow = 3.0 + 7.0 * (1 - math.exp(-(1 - t) * 3.0)); rows.append([V3((x, Y - bow - 1.2 * math.sin(math.pi * (x - a) / (b - a)), -5 + 67 * t)) for x in np.linspace(a, b, 7)]); U.append([((x - a) / 32, t) for x in np.linspace(a, b, 7)])
            P.grid(rows, U, lava_m(P)); P.grid([[V3((x, Y - 3, 62)) for x in np.linspace(a, b, 7)], [V3((x, Y + 4, 62.5)) for x in np.linspace(a, b, 7)]], [[(0, 0)] * 7, [(0, .1)] * 7], lava_m(P))
    if ROOM == 553:                                          # nothing of its own yet: tub and bench stand as things (godot/areas/destel.gd PROPS)
        pass
    ways = [(e["side"], [tuple(c) for c in e["cells"]], e["z"]) for e in D["exits"]]
    for side, q, h in ways:                                  # two cells of ground beyond every way out
        d = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}[side]; xs = [c[0] + d[0] * k for c in q for k in (1, 2)]; ys = [c[1] + d[1] * k for c in q for k in (1, 2)]; x0, x1, y0, y1 = 16 * min(xs), 16 * max(xs) + 16, 16 * min(ys), 16 * max(ys) + 16
        P.box(x0, x1, -y1, -y0, h - 8, h - .3, .2, floor_m(P), "z", 32)
    save(P)
    # ---- walls
    files = {}
    for r in D["runs"]: files.setdefault(r[5], []).append(r)
    for name, R in files.items():
        P = Piece("Dun%d_Wall%s" % (ROOM, name), ROOM + ord(name[0])); m = wall_m(P)
        for side, line, a, b, top, _ in R:
            cell = lambda t: {"N": (t, line), "S": (t, line - 1), "W": (line, t), "E": (line - 1, t)}[side]; L0, L1 = 16 * a, 16 * b; out = {"N": (0, 1), "S": (0, -1), "W": (-1, 0), "E": (1, 0)}[side]; n = 4 * (b - a)
            at = lambda t, dep, zz: V3((t, -16 * line - out[1] * -dep, zz)) if side in "NS" else V3((16 * line + out[0] * dep, -t, zz))      # dep > 0 = away from the room
            foot = [16.0 * H[cell(min(b - 1, max(a, a + int((i - .001) // 4 if i else 0))))] for i in range(n + 1)]
            for i in range(1, n): foot[i] = min(foot[i], 16.0 * H[cell(min(b - 1, a + i // 4))])
            low = [f - 6 - (10 if KIND[cell(min(b - 1, a + i // 4))] == "l" else 0) for i, f in enumerate(foot)]; hi = [f + TALL for f in foot]
            for _ in range(5): hi = [(hi[max(0, i - 1)] + hi[i] * 2 + hi[min(n, i + 1)]) / 4 for i in range(n + 1)]
            gaps = [(16 * min(c[0] if side in "NS" else c[1] for c in q), 16 * max(c[0] if side in "NS" else c[1] for c in q) + 16, h) for s, q, h in ways if s == side and q[0] in {cell(t) for t in range(a, b)}]
            M_ = 15; rows = []; U = []
            for r_ in range(M_ + 1):
                row = []; uv = []
                for i in range(n + 1):
                    t = L0 + (L1 - L0) * i / n; zz = low[i] + (hi[i] - low[i]) * r_ / M_; edge = i in (0, n); bump = (2.4 * noise(t, line * 16, zz, 7.0) + 1.2) * (0 if r_ == 0 and False else 1); dep = max(-.6, 1.8 + bump) if not edge else 1.2
                    for g0, g1, gz in gaps:                     # the mouth: points inside it are drawn to its rim
                        c0 = (g0 + g1) / 2; w = (g1 - g0) / 2; u = abs(t - c0) / w; v = (zz - gz) / 40.0
                        if u < 1 and v < 1 and (v < .62 or (v - .62) / .38 < math.sqrt(max(0, 1 - u * u))): dep = 26.0
                    row.append(at(t, dep, zz)); uv.append(((t + 7 * line) / 32, zz / 32))
                rows.append(row); U.append(uv)
            dark = void(P); Q = rows; flip = side in "SE" if False else False
            for r_ in range(M_):
                for i in range(n):
                    p = [Q[r_][i], Q[r_][i + 1], Q[r_ + 1][i + 1], Q[r_ + 1][i]]; w = [U[r_][i], U[r_][i + 1], U[r_ + 1][i + 1], U[r_ + 1][i]]
                    if side in "SW": p = p[::-1]; w = w[::-1]
                    deep = sum(1 for v in p if abs((v.y + 16 * line) if side in "NS" else (v.x - 16 * line)) > 20); P.face(p, w, dark if deep >= 3 else m)
            q = [[at(L0 + (L1 - L0) * i / n, 1.8, hi[i]) for i in range(n + 1)], [at(L0 + (L1 - L0) * i / n, 14, hi[i]) for i in range(n + 1)]]; P.grid(q if side in "NE" else [q[1], q[0]], [[(0, 0)] * (n + 1)] * 2, dark)
            for g0, g1, gz in gaps:                            # stones round the mouth
                c0 = (g0 + g1) / 2; w = (g1 - g0) / 2; rr = np.random.default_rng(int(g0) + ROOM)
                for k in range(15):
                    f = k / 14; an = math.pi * f; X = c0 + (w + 2.5) * (math.cos(an) if .22 < f < .78 else (1 if f < .5 else -1)); Z = gz + (25 + 17 * math.sin(math.pi * (f - .22) / .56) if .22 < f < .78 else (25 * f / .22 if f <= .22 else 25 * (1 - f) / .22)); P.blob(at(X, .5, Z + 2), rr.uniform(4.2, 6.0), side_m(P), (1, 1, .85), 10, 7, lump=.05)
            for t in np.arange(L0 + 6, L1 - 4, 11):             # rubble at the foot
                rr = np.random.default_rng(int(t) * 7 + line); i = min(n, int((t - L0) / 4)); k = KIND[cell(min(b - 1, int(t // 16)))]
                if k == "l" or any(g0 - 6 < t < g1 + 6 for g0, g1, _ in gaps) or rr.random() < .35: continue
                s = rr.uniform(2.0, 5.0); P.blob(at(t + rr.uniform(-3, 3), -s * .1, foot[i] + s * .3), s, side_m(P) if rr.random() < .6 else m, (1, 1, .8), 9, 6, lump=.08)
        save(P)
