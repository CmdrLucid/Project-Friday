"""PIECES OF THE GREENMAZE after the drawing of room 567 (user 2026-12-27: 'wo ist der Durchgang, die zwei Durchgaenge links? .. gepflasterter Platz').   python3 remake/tools/build_asset.py greenmaze_things
Maze_Tunnel    rock with grass on it over the way of cells 18 .. 20 x 42 43 (drawn 96 high): 48 long (x), the passage 32 wide; origin = middle of the passage on the ground, it runs east west.
Maze_Mouth     a small dark hole in the cliff, one cell wide, a soft lip of the same rock round it: origin = middle of its threshold in the face of the rock, looks to -y (yaw 0 = south in the room, as Cave_Arch).
Maze_Plaza     9 x 9 cells (36 .. 44 x 35 .. 43): dark cobbles, a row of light carved slabs along the north and the west, four of them in the middle; origin = its north west corner.
Maze_Cave      the same two cells wide, 50 high (front of room 560, under its flat rock).
Maze_Fall      the great waterfall of room 568, 126 wide, 200 high: origin = middle of its foot on the water of the shaft, falls down the cliff behind it (y = 0), looks to -y; the pond it comes from lies behind its edge.
Maze_Shaft     the water at the bottom of the shaft before it (cells 11 .. 13 x 10 .. 18); origin = its north west corner on the water.
Maze_Swamp     the swamp under the platforms of room 566 (cells 22 .. 34 x 27 .. 39); origin = its north west corner on the water.
Maze_Slabs     3 x 3 light slabs (25 .. 27 x 15 .. 17), a low step all round; origin = its north west corner."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G
from gameprop import Paint
from homeprops import Piece, tau
from joinery import own, plain
from groundkit import tilenoise
from mathutils import Vector as V3
from crags import rock_mat
G.start(); G.SMALL = True; objs = []; g = np.random.default_rng(567)
rock = lambda P: rock_mat(P, "route_rock_land", .93)
dark = lambda P: plain(P, "maze_dark", (9, 8, 8), 1, 0, .04, 801)
def uv(p, n): return (p.x / 128 + p.y / 128, p.z / 128) if abs(n.z) < .7 else (p.x / 128, p.y / 128)      # as large as on the cliffs of the land
def skin(P, rows, s, flip=False):      # a surface with the picture laid on from the nearest side
    out = []
    for i, r in enumerate(rows):
        q = []
        for k, p in enumerate(r):
            a = rows[min(i + 1, len(rows) - 1)][k] - rows[max(i - 1, 0)][k]; b = r[min(k + 1, len(r) - 1)] - r[max(k - 1, 0)]; n = a.cross(b); n = n.normalized() if n.length > 1e-6 else V3((0, 0, 1)); q.append(uv(p, n))
        out.append(q)
    P.grid(rows, out, s, flip)
W = [(g.normal(size=3) * f, g.uniform(0, 6.28), a) for f, a in ((.045, 1.0), (.07, .8), (.13, .45), (.22, .25)) for _ in range(3)]
def lump(p, k=1.0): return k * sum(a * math.sin(p.x * q[0] + p.y * q[1] + p.z * q[2] + f) for q, f, a in W) / 2.2
def arch(w, h, n, foot=-1.0):      # outline of a hole: up on the left, over, down on the right
    s = h - w / 2; A = [(-w / 2, foot + (s - foot) * i / 6) for i in range(6)] + [(-w / 2 * math.cos(a), s + w / 2 * math.sin(a)) for a in np.linspace(0, math.pi, n)] + [(w / 2, s - (s - foot) * i / 6) for i in range(1, 7)]
    return [(x + .8 * math.sin(3.1 * i), z + .7 * math.sin(2.3 * i + 1)) for i, (x, z) in enumerate(A)]
def mouth(name="Maze_Mouth", w=19, h=39):
    P = Piece(name, 811); O = arch(w, h, 13); m = len(O); mid = h - w / 2 - 13.5; rows = []
    for d, out in ((9.0, -.4), (2.0, -.2), (-3.2, .6), (-4.6, 2.4), (-3.6, 5.6), (.5, 9.5), (7.0, 13.0), (14.0, 15.0)):      # from inside the hole over the lip back into the cliff
        r = []
        for x, z in O:
            n = V3((x, 0, max(0, z - mid) if z > 2 else 0)); n = n.normalized() if n.length > .1 else V3((0, 0, 1)); p = V3((x, d, z)) + n * out * (1 + .22 * math.sin(.9 * x + .7 * z)); r.append(p + V3((0, lump(p, 1.3) if out > 0 else 0, 0)))
        rows.append(r)
    sh = plain(P, 'maze_deep', (44, 33, 22), .95, 0, .08, 803); skin(P, rows[:3], sh, True); skin(P, rows[:3], sh); skin(P, rows[2:], rock(P), True); skin(P, [[p + V3((0, .05, 0)) for p in r] for r in rows[2:]], rock(P)); a = rows[0]; a = [V3((p.x * .97, -3.4, p.z)) for p in rows[2]]; P.face(a[::-1], [(.5, .5)] * m, dark(P))      # the dark hangs right behind the lip: the slope of the cliff comes out nearly as far
    return P
def tunnel():
    P = Piece("Maze_Tunnel", 812); s, dk = rock(P), plain(P, "maze_vault", (26, 20, 14), .95, 0, .08, 802); L, H, N, S = 25.0, 96.0, -44.0, 23.0      # y of the drawing grows to the south: here south = -y
    O = [(q[0], q[1]) for q in arch(33, 50, 17)]; m = len(O); XS = np.linspace(-L, L, 9)
    skin(P, [[V3((x, a, z)) + V3((0, 0, lump(V3((x, a, z)), .5) if z > 4 else 0)) for a, z in O] for x in XS], dk, True)      # the vault
    pn = [(15.0, z) for z in np.linspace(-1, 49, 6)]; skin(P, [[V3((x, a - 2.5 * (z > 40), z)) for a, z in pn] for x in np.linspace(-L + 3, L - 3, 5)], plain(P, 'maze_black', (17, 13, 10), 1, 0, .05, 804)); skin(P, [[V3((x, a - 2.5 * (z > 40), z)) for a, z in pn] for x in np.linspace(-L + 3, L - 3, 5)], plain(P, 'maze_black', (17, 13, 10), 1, 0, .05, 804), True)      # before the foot of the cliff, which comes into the passage
    C = {}      # the four samples nearest to the corners go exactly into them, else the block has slits
    def edge(a, z):      # the way from the hole straight out to the outline of the block
        dx, dz = a, z - 20.0; k = min((S / -dx if dx < 0 else N / -dx if dx > 0 else 1e9) if abs(dx) > 1e-6 else 1e9, ((H - 20) / dz if dz > 0 else 20.0 / -dz if dz < 0 else 1e9) if abs(dz) > 1e-6 else 1e9); return C.get((a, z), (dx * k, 20.0 + dz * k))
    E_ = {q: edge(*q) for q in O}
    for c in ((-S, -1.0), (-S, H), (-N, H), (-N, -1.0)): C[min(O, key=lambda q: math.hypot(E_[q][0] - c[0], E_[q][1] - c[1]))] = c
    for e in (-1, 1):
        rows = []
        for u in np.linspace(0, 1, 9):
            r = []
            for a, z in O: b, c = edge(a, z); p = V3((e * L, a + (b - a) * u, z + (c - z) * u)); bulge = 2.6 * math.sin(math.pi * min(1, u * 1.15)) ** .6 if u else 0; r.append(p + V3((e * (bulge + lump(p, 2.0) * min(1, 3 * u) * min(1, 6 * (1 - u))), 0, 0)))
            rows.append(r)
        skin(P, rows, s, e < 0); skin(P, [[p - V3((e * .06, 0, 0)) for p in r] for r in rows], s, e > 0)
    Z = np.linspace(-2, H, 15); X = np.linspace(-L, L, 9)      # its long side to the south, trees stand before it
    skin(P, [[V3((x, -S, z)) + V3((0, -2.2 * math.sin(math.pi * (z + 2) / (H + 2)) - lump(V3((x, -S, z)), 2.2) * (1 if 0 < z < H else 0), 0)) * 1.0 if abs(x) < L - .1 else V3((x, -S, z)) for x in X] for z in Z], s)
    gr = own(P, "maze_grass", lambda: grass()); Y = np.linspace(-S - 1.5, -N + 8, 9); X = np.linspace(-L - 2.5, L + 2.5, 11)
    top = [[V3((x, y, H + 1.2 + lump(V3((x, y, 0)), 1.1) - 2.6 * max(0, abs(x) - L + 1) / 3.5 - 2.0 * (y < -S))) for x in X] for y in Y]; P.grid(top, [[(p.x / 32, p.y / 32) for p in r] for r in top], gr)
    ring = [top[0], [p + V3((0, .8, -4.2 - 1.6 * math.sin(p.x * 1.7))) for p in top[0]]]; P.grid(ring[::-1], [[(p.x / 32, p.z / 32) for p in r] for r in ring[::-1]], gr)
    for i, f in ((0, True), (-1, False)): r = [q[i] for q in top]; low = [p + V3((-.8 * (1 if i else -1), 0, -4.2 - 1.6 * math.sin(p.y * 1.9))) for p in r]; P.grid([low, r], [[(p.y / 32, p.z / 32) for p in q] for q in (low, r)], gr, f)
    return P
def grass():
    S = 32; p = Paint(S, S, (58, 112, 26), 8, .0, 821); t = tilenoise(p.x, p.y, S); p.c *= (1 + .16 * t(7, 1) + .12 * t(2, 2) + .10 * t(.7, 3))[..., None]; return G.material("maze_grass", np.clip(p.c, 0, 255), .95, normal=t(1, 4) * .6)
def slab_mat(P):      # a light slab with an angular spiral cut into it, one picture = one cell
    def make():
        S = 16; px = 12; p = Paint(S, S, (178, 178, 176), px, .0, 831); t = tilenoise(p.x, p.y, S); p.c *= (1 + .07 * t(6, 1) + .06 * t(1.2, 2))[..., None]; e = np.minimum(np.minimum(p.x, S - p.x), np.minimum(p.y, S - p.y)); h = np.clip(e / .8, 0, 1)
        Q = [(3.2, 3.2), (12.8, 3.2), (12.8, 12.8), (5.6, 12.8), (5.6, 6.0), (10.2, 6.0), (10.2, 10.2), (8.0, 10.2)]; d = np.full(p.x.shape, 99.0)
        for (a, b), (c, f) in zip(Q, Q[1:]): u = np.clip(((p.x - a) * (c - a) + (p.y - b) * (f - b)) / ((c - a) ** 2 + (f - b) ** 2), 0, 1); d = np.minimum(d, np.hypot(p.x - a - u * (c - a), p.y - b - u * (f - b)))
        cut = np.clip(1.25 - d / .55, 0, 1); p.c *= (1 - .34 * cut)[..., None]; p.c = p.c * h[..., None] + np.array([84., 82., 80.]) * (1 - h[..., None]); return G.material("maze_slab", np.clip(p.c, 0, 255), .7, normal=h * 1.4 - cut * .8 + .1 * t(1, 4))
    return own(P, "maze_slab", make)
def cobble(P):
    from cavekit import cells2
    def make():
        S = 64; px = 9; p = Paint(S, S, (104, 104, 108), px, .0, 841); t = tilenoise(p.x, p.y, S); a, w = cells2(p.x + .7 * t(4, 5), p.y + .7 * t(4, 6), S, 6.2, 51); up = np.clip(a / .30, 0, 1) ** .55; p.c *= (.74 + .42 * w + .08 * t(9, 1) + .05 * t(1, 2))[..., None]; p.c = p.c * up[..., None] + np.array([40., 40., 44.]) * (1 - up[..., None]); return G.material("maze_cobble", np.clip(p.c, 0, 255), .62, normal=up * 2.2 + .1 * t(1, 3))
    return own(P, "maze_cobble", make)
def tiles(P, cells, s, z, side, dk):
    for x, y in cells: a, b, c, d = 16 * x + .25, 16 * x + 15.75, -16 * y - 15.75, -16 * y - .25; P.face([V3((a, c, z)), V3((b, c, z)), V3((b, d, z)), V3((a, d, z))], [(0, 0), (1, 0), (1, 1), (0, 1)], s); [P.face([V3((*p, z)), V3((*q, z)), V3((*q, side)), V3((*p, side))][::-1], [(.1, .1), (.9, .1), (.9, .2), (.1, .2)], dk) for p, q in (((a, c), (b, c)), ((b, c), (b, d)), ((b, d), (a, d)), ((a, d), (a, c)))]
def plaza():
    P = Piece("Maze_Plaza", 813); s, c = slab_mat(P), cobble(P); light = {(x, 0) for x in range(9)} | {(0, y) for y in range(9)} | {(x, y) for x in (4, 5) for y in (4, 5)}; tiles(P, sorted(light), s, 1.15, -.6, s)
    n = 18; rows = [[V3((144 * i / n, -144 + 144 * j / n, .75)) for i in range(n + 1)] for j in range(n + 1)]; P.grid(rows, [[(p.x / 64, p.y / 64) for p in r] for r in rows], c); return P
def slabs():
    P = Piece("Maze_Slabs", 814); s = slab_mat(P); tiles(P, [(x, y) for x in range(3) for y in range(3)], s, 1.3, -3.0, s); return P
def water(P, name, c): return own(P, name, lambda: G.material(name, G.Paint(4, 4, c, 16, .06, 99).c, .1))      # still colour for Blender only, godot/flow.gd puts the moving water on the name
def sheet(P, x0, x1, y0, y1, s, z=0.0, inside=lambda x, y: True, q=8.0):      # flat water in small squares, y grows to the south as in the room
    n, m = round((x1 - x0) / q), round((y1 - y0) / q)
    for j in range(m):
        for i in range(n):
            a, b = x0 + q * i, y0 + q * j
            if inside(a + q / 2, b + q / 2): P.face([V3((a, -b - q, z)), V3((a + q, -b - q, z)), V3((a + q, -b, z)), V3((a, -b, z))], [(a / 64, b / 64), ((a + q) / 64, b / 64), ((a + q) / 64, (b + q) / 64), (a / 64, (b + q) / 64)], s)
def fall():
    from cavekit import waterfall
    P = Piece("Maze_Fall", 815); waterfall(P, 126.0, 200.0, 5); s = water(P, "flow_brook", (40, 110, 160))
    sheet(P, -80, 80, -112, -8, s, 199.6, lambda x, y: abs(x) < 62 + 9 * math.sin(y * .07) and (x / 78) ** 2 + ((y + 8) / 100) ** 2 < 1, 4.0); return P
def shaft():
    P = Piece("Maze_Shaft", 816); sheet(P, -8, 56, -8, 152, water(P, "flow_moat", (30, 80, 150))); return P
def swamp():
    P = Piece("Maze_Swamp", 817); sheet(P, -8, 216, -8, 216, water(P, "flow_swamp", (24, 58, 46))); sheet(P, -8, 216, -8, 216, plain(P, "maze_mire", (24, 62, 40), .95, 0, .12, 805), -7.3, q=32.0); return P      # a dark green bottom, else the brown earth shines through
for f in (mouth, lambda: mouth("Maze_Cave", 31, 50), tunnel, plaza, slabs, fall, shaft, swamp): P = f(); o = P.build(50); G.export(o, P.name); objs.append(o)
