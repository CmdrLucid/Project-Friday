"""PIECES OF THE GREENMAZE after the drawing of room 567 (user 2026-12-27: 'wo ist der Durchgang, die zwei Durchgaenge links? .. gepflasterter Platz').   python3 remake/tools/build_asset.py greenmaze_things
Maze_Tunnel    rock with grass on it over the way of cells 18 .. 20 x 42 43 (drawn 96 high): 48 long (x), the passage 32 wide; origin = middle of the passage on the ground, it runs east west.
Maze_Mouth     a small dark hole in the cliff, one cell wide, a soft lip of the same rock round it: origin = middle of its threshold in the face of the rock, looks to -y (yaw 0 = south in the room, as Cave_Arch).
Maze_Hollow    the same as Maze_Mouth, but it leads nowhere (the two in the pit of room 560): its back is rock in the shade.
Maze_Plaza     9 x 9 cells (36 .. 44 x 35 .. 43): dark cobbles, a row of light carved slabs along the north and the west, four of them in the middle; origin = its north west corner.
Maze_Cave      the same two cells wide, 50 high (front of room 560, under its flat rock).
Maze_Fall      the great waterfall of room 568, 126 wide, 200 high: origin = middle of its foot on the water of the shaft, falls down the cliff behind it (y = 0), looks to -y; the pond it comes from lies behind its edge.
Maze_Shaft     the water at the bottom of the shaft before it (cells 11 .. 13 x 10 .. 18); origin = its north west corner on the water.
Maze_Swamp     the swamp under the platforms of room 566 (cells 22 .. 34 x 27 .. 39); origin = its north west corner on the water.
Maze_Stack     the stone shaft of room 560 beside Cutter (2026-12-31; measured for the light in proxy_chimney_560.py): shaft of grey bricks 16 x 16, cap of twelve yellow blocks 32 x 32 at 54 .. 62 with an open hole, rungs in it, four twisted vines as posts; origin = its middle on the ground.
Maze_Stool     the low table beside it (cell 9 35): four of the same blocks 16 x 16, top 16, on legs of vine; origin = middle on the ground.   ONLY=Maze_Stack,Maze_Stool builds these alone.
Maze_Well      the grey stone well in the wood of room 567 (cell 41 12, user 2026-12-31): ring of ten stones 22 wide, top 16, a bowl under it on four claws, rungs in the dark; its foot goes 18 further down to the floor of the wood, firs hide it; origin = middle, 16 above the floor.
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
def mouth(name="Maze_Mouth", w=19, h=39, blind=False):
    P = Piece(name, 811); O = arch(w, h, 13); m = len(O); mid = h - w / 2 - 13.5; rows = []
    for d, out in ((9.0, -.4), (2.0, -.2), (-3.2, .6), (-4.6, 2.4), (-3.6, 5.6), (.5, 9.5), (7.0, 13.0), (14.0, 15.0)):      # from inside the hole over the lip back into the cliff
        r = []
        for x, z in O:
            n = V3((x, 0, max(0, z - mid) if z > 2 else 0)); n = n.normalized() if n.length > .1 else V3((0, 0, 1)); p = V3((x, d, z)) + n * out * (1 + .22 * math.sin(.9 * x + .7 * z)); r.append(p + V3((0, lump(p, 1.3) if out > 0 else 0, 0)))
        rows.append(r)
    sh = plain(P, 'maze_deep', (44, 33, 22), .95, 0, .08, 803); skin(P, rows[:3], sh, True); skin(P, rows[:3], sh); skin(P, rows[2:], rock(P), True); skin(P, [[p + V3((0, .05, 0)) for p in r] for r in rows[2:]], rock(P)); a = rows[0]; a = [V3((p.x * .97, -3.4, p.z)) for p in rows[2]]
    if blind:      # leads nowhere: a hollow of the same rock in the shade, no black board (user 2026-12-31: 'schwarze Flaechen in Torboegen, die da nicht sein sollten')
        c = V3((0, 0, h * .46)); skin(P, [[c + (p - c) * k + V3((0, 4.6 * (1 - k * k) + (0 if k == 1 else lump(p * (.3 + k), .9)), 0)) for p in a] for k in (1, .82, .6, .36, .14, .01)], rock_mat(P, "maze_shade_rock", .60), True); return P
    P.face(a[::-1], [(.5, .5)] * m, dark(P))      # the dark hangs right behind the lip: the slope of the cliff comes out nearly as far
    return P
def tunnel():
    P = Piece("Maze_Tunnel", 812); s, dk = rock(P), rock_mat(P, "maze_shade_rock", .60); L, H, N, S = 25.0, 96.0, -44.0, 23.0      # y of the drawing grows to the south: here south = -y
    O = [(q[0], q[1]) for q in arch(33, 50, 17)]; m = len(O); XS = np.linspace(-L, L, 9)
    skin(P, [[V3((x, a, z)) + V3((0, 0, lump(V3((x, a, z)), .5) if z > 4 else 0)) for a, z in O] for x in XS], dk, True)      # the vault
    pn = [(15.0, z) for z in np.linspace(-1, 49, 6)]; skin(P, [[V3((x, a - 2.5 * (z > 40), z)) for a, z in pn] for x in np.linspace(-L + 3, L - 3, 5)], dk); skin(P, [[V3((x, a - 2.5 * (z > 40), z)) for a, z in pn] for x in np.linspace(-L + 3, L - 3, 5)], dk, True)      # before the foot of the cliff, which comes into the passage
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
def block_mat(P):      # yellow stone with moss in it
    def make():
        S = 32; p = Paint(S, S, (206, 164, 48), 12, .0, 851); t = tilenoise(p.x, p.y, S); p.c *= (1 + .10 * t(6, 1) + .09 * t(1.4, 2))[..., None]; m = np.clip(t(5, 5) * 1.5 + .15, 0, 1)[..., None] * .7; p.c = p.c * (1 - m) + np.array([122., 136., 38.]) * m; return G.material("maze_block", np.clip(p.c, 0, 255), .88, normal=.5 * t(1.4, 2) + .5 * t(4, 6))
    return own(P, "maze_block", make)
def grey(P, i): return own(P, "maze_brick_%d" % i, lambda: (lambda p, t: G.material("maze_brick_%d" % i, np.clip(p.c * (1 + .10 * t(4, 1) + .08 * t(1, 2))[..., None], 0, 255), .9, normal=.5 * t(1.2, 2)))(*(lambda p: (p, tilenoise(p.x, p.y, 16)))(Paint(16, 16, ((150, 150, 150), (128, 128, 130), (172, 172, 170))[i], 10, .0, 860 + i))))
def blocks(P, n, z0, z1, hole, r):
    s = block_mat(P)
    for i in range(n):
        for j in range(n):
            if hole and 0 < i < n - 1 and 0 < j < n - 1: continue
            x, y = (i - n / 2) * 8, (j - n / 2) * 8; q = r.uniform(-.25, .25, 3); P.box(x + .12, x + 7.88, y + .12, y + 7.88, z0 + q[0], z1 + q[1], .95, s, "xyz"[int(r.integers(2))], 32.0, off=(r.uniform(0, 1), r.uniform(0, 1)))
def twist(P, at, r, thick=1.25, turn=.16, leaves=True):      # two stems wound round each other along at(u), u 0 .. 1, their ends curl at the foot
    s = [plain(P, "maze_vine_%d" % i, c, .7, 0, .16, 870 + i, size=16) for i, c in enumerate(((52, 158, 54), (34, 118, 44)))]; lf = plain(P, "maze_leaf", (78, 178, 62), .8, 0, .16, 873, size=16)
    U = np.linspace(0, 1, 17); L = sum((at(b) - at(a)).length for a, b in zip(U, U[1:])); f = r.uniform(0, tau)
    for e in (0, 1): P.tube([at(u) + V3((math.cos(L * turn * u + f + e * math.pi), math.sin(L * turn * u + f + e * math.pi), 0)) * 1.15 * (1 - .3 * u) for u in U], [thick * (.92 if e else 1.1) * (1 + .12 * math.sin(9 * u + e)) for u in U], s[e], 8, vlen=16)
    for i in range(int(L / 9) if leaves else 0):
        c = at(r.uniform(.05, .9)); a = r.uniform(0, tau); d = V3((math.cos(a), math.sin(a), r.uniform(-.5, .3))); w = V3((-d.y, d.x, .4)) * 1.1; p = [c + d * 1.2, c + d * 2.3 - w * .8, c + d * 3.7 + V3((0, 0, -.8)), c + d * 2.3 + w * .8]; uv_ = [(0, .5), (.5, 0), (1, .5), (.5, 1)]; P.face(p, uv_, lf); P.face(p[::-1], uv_[::-1], lf)
def curl(P, c, a, r):      # the end of a stem rolled up on the ground
    s = plain(P, "maze_vine_0", (52, 158, 54), .7, 0, .16, 870, size=16); d, n = V3((math.cos(a), math.sin(a), 0)), V3((-math.sin(a), math.cos(a), 0)); P.tube([c + d * (1 + 3.6 * math.sin(t)) + n * (2.6 * (1 - math.cos(t)) - .6) + V3((0, 0, 1.0 + .35 * t)) for t in np.linspace(0, 4.2, 10)], [1.2 - .07 * i for i in range(10)], s, 8, vlen=16)
def stack():
    P = Piece("Maze_Stack", 818); r = np.random.default_rng(560); H, n = 54.0, 12; h = H / n; dk = plain(P, "maze_dark", (9, 8, 8), 1, 0, .04, 801)
    for k in range(n):      # running bond: every side starts with a header in every other row
        z0, z1 = k * h + .1, (k + 1) * h - .1
        for t in range(4):
            c, s = (1, 0, -1, 0)[t], (0, 1, 0, -1)[t]; cuts = (-8, -2.2, 5.0) if (k + t) % 2 else (-8, 1.2, 5.0)      # the last three units belong to the next side
            for a, b in zip(cuts, cuts[1:]):
                q = r.uniform(-.22, .22); A, B = (a + .1, -8 + q), (b - .1, -5 + q); X = sorted((A[0] * c - A[1] * s, B[0] * c - B[1] * s)); Y = sorted((A[0] * s + A[1] * c, B[0] * s + B[1] * c)); P.box(X[0], X[1], Y[0], Y[1], z0 - .1 * (k == 0), z1, .42, grey(P, int(r.choice(3, p=(.5, .3, .2)))), "x" if t % 2 == 0 else "y", 16.0, off=(r.uniform(0, 1), r.uniform(0, 1)))
    w = 5.4      # inside: black to the bottom
    for t in range(4): c, s = (1, 0, -1, 0)[t], (0, 1, 0, -1)[t]; g_ = lambda a, z: V3((a * c + w * s, a * s - w * c, z)); v = [g_(-w, 6), g_(w, 6), g_(w, H - .3), g_(-w, H - .3)]; P.face(v[::-1], [(0, 0)] * 4, dk); P.face([p * 1.0 for p in v], [(0, 0)] * 4, dk)
    P.face([V3((-w, -w, 14)), V3((w, -w, 14)), V3((w, w, 14)), V3((-w, w, 14))], [(0, 0)] * 4, dk)
    for t in range(4): c, s = (1, 0, -1, 0)[t], (0, 1, 0, -1)[t]; f_ = lambda a, b: V3((a * c - b * s, a * s + b * c, H + .5)); P.face([f_(-8, -8), f_(8, -8), f_(w, -w), f_(-w, -w)], [(0, 0)] * 4, dk)      # the rim of the bricks inside the cap lies in the dark
    for z in (30, 36, 42, 48, 54): P.tube([V3((-4.6, 4.4, z)), V3((-4.6, 2.6, z)), V3((4.6, 2.6, z)), V3((4.6, 4.4, z))], .55, grey(P, 1), 6)
    blocks(P, 4, H, 62.0, True, r)
    for i, (a, b) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))): f = r.uniform(0, 6); twist(P, lambda u: V3((a * 13.2 + .9 * math.sin(5 * u + f), b * 13.2 + .9 * math.cos(4 * u + f), H + 1.2 - (H + .4) * u)), r); curl(P, V3((a * 13.2, b * 13.2, 0)), math.atan2(b, a) + .5, r)
    return P
def stool():
    P = Piece("Maze_Stool", 819); r = np.random.default_rng(561); blocks(P, 2, 9.6, 16.0, False, r); s = grey(P, 1); P.box(-3.2, 3.2, -3.2, 3.2, -.5, 9.8, .8, s, "x", 16.0)
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)): twist(P, lambda u: V3((a * (6.6 - 2.6 * math.sin(math.pi * u * .5) + 2.4 * u * u), b * (6.6 - 2.6 * math.sin(math.pi * u * .5) + 2.4 * u * u), 10.4 - 9.8 * u)), r, .95, .3, False)
    return P
def well():
    P = Piece("Maze_Well", 820); r = np.random.default_rng(567); dk = plain(P, "maze_dark", (9, 8, 8), 1, 0, .04, 801); at = lambda q, a, z: V3((q * math.cos(a), q * math.sin(a), z))
    def ring(pro, n, s, turn=0.0, gap=.035, jit=.25):      # n stones round the middle; pro = their outline (radius, height), counter-clockwise seen along the ring
        c = V3((sum(p[0] for p in pro) / len(pro), sum(p[1] for p in pro) / len(pro), 0))
        for i in range(n):
            a0, a1 = tau * i / n + turn + gap, tau * (i + 1) / n + turn - gap; dz, dr = r.uniform(-jit, jit, 2); rows = []; uv = []; o = r.uniform(0, 1, 2)
            for j, (u, k) in enumerate(((0, .86), (.07, 1), (.36, 1), (.64, 1), (.93, 1), (1, .86))):
                a = a0 + (a1 - a0) * u; q = [at(c.x + (x - c.x) * k + dr, a, c.y + (z - c.y) * k + dz) for x, z in pro]; q.append(q[0].copy()); rows.append(q); uv.append([(o[0] + u * .5, o[1] + m * .16) for m in range(len(q))])
            m = s(i); P.grid(rows, uv, m); P.face(rows[0][:-1][::-1], uv[0][:-1][::-1], m); P.face(rows[-1][:-1], uv[-1][:-1], m)
    light = lambda i: grey(P, 2 if i % 3 else 0); mid = lambda i: grey(P, 0 if i % 2 else 1)
    ring([(7.2, 10.6), (8.0, 10.0), (10.2, 10.0), (11.0, 10.8), (11.0, 15.0), (10.2, 16.0), (8.0, 16.0), (7.2, 15.2)], 10, light, .2)
    ring([(5.0, 5.6), (6.4, 5.0), (8.2, 5.6), (9.6, 9.6), (8.8, 10.2), (6.4, 10.2)], 8, mid, 0.0)
    P.lathe((0, 0, 0), [(.02, -18), (6.4, -18), (5.2, -9), (4.8, 2), (5.8, 6), (.02, 6)], grey(P, 1), 16)
    for up in (True, False): P.grid([[at(q, tau * i / 20, z) for i in range(21)] for q, z in ((7.6, 15.2), (7.0, 6.4), (.05, 6.4))], [[(0, 0)] * 21] * 3, dk, up)
    for z in (9.0, 11.6, 14.0): P.tube([V3((-3.4, 6.6, z)), V3((-3.4, 4.8, z)), V3((3.4, 4.8, z)), V3((3.4, 6.6, z))], .5, grey(P, 1), 6)
    for i in range(4):      # claws along the axes of the room, as drawn two of them look to the lens: from under the ring in to the foot
        a = tau * i / 4; P.tube([at(q, a, z) for q, z in ((9.8, 10.2), (10.0, 8.4), (9.0, 5.4), (7.6, 2.8), (7.6, 1.2), (8.8, .2))], [1.2, 1.9, 2.0, 1.9, 1.8, .7], grey(P, 2), 10, vlen=16)
    return P
ONLY = [n for n in os.environ.get("ONLY", "").split(",") if n]; ALL = dict(Maze_Mouth=mouth, Maze_Hollow=lambda: mouth("Maze_Hollow", blind=True), Maze_Cave=lambda: mouth("Maze_Cave", 31, 50), Maze_Tunnel=tunnel, Maze_Plaza=plaza, Maze_Slabs=slabs, Maze_Fall=fall, Maze_Shaft=shaft, Maze_Swamp=swamp, Maze_Stack=stack, Maze_Stool=stool, Maze_Well=well)
for n_, f in ALL.items():
    if ONLY and n_ not in ONLY: continue
    P = f(); o = P.build(50); G.export(o, P.name); objs.append(o)
