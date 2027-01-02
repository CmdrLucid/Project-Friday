"""Area 'thieves' in Blender: build(g) is called by recipes/dungeon_rooms.py, g = its names (ROOM, D, H, KIND, edges, rects, save ..).  See lib/areas/__init__.py; the kit: lib/thieveskit.py.
Floor = tops by kind (lib/areas/thieves.py), faces where it drops, a body of rock down into the dark outside; walls = the runs of the outline; what the picture shows besides: DECOR below."""
import math
import numpy as np
from mathutils import Matrix, Vector as V3
import cavekit as C, nolekit as K, shrinekit as S, thieveskit as T, gameprop as G
from homeprops import Piece
from joinery import own
BAY = 26.0
# the plates sit where the balls come out: middle = z of the ball + 8 (197 measured on the picture of the original, was 7 too high, user 2026-12-25)
OURS = lambda: 184 <= ROOM <= 225 or 270 <= ROOM <= 354 or 803 <= ROOM <= 807      # rooms compared with the original point by point (2027-01-02): dark sides to east and west, cones for spikes, a bed below the water
HANG = {}                                                # room: so thick are its floors, they hang free as drawn (the well, areas/brunnen.py); else a body of rock down into the dark
NICHE = {}                                               # room: [height of the floor, half width, [cell along the wall ..]]: alcoves open at the top, where the knights of the well wait
GEMS = {197: [("N", 3, x, z) for x, z in ((7.5, 40), (10.5, 56), (13.5, 56), (16.5, 40))], 216: [("W", 13, 17.5, 192), ("W", 13, 14.5, 176), ("N", 12, 15.5, 160), ("N", 12, 18.5, 128)]}
HEAPS = {190: [(2.9, 3.2), (3.6, 2.8), (4.5, 2.5), (6.4, 2.8), (3.4, 4.8), (9.3, 2.8), (10.2, 2.8), (7.9, 6.1), (8.2, 5.7), (4.3, 11.8), (4.5, 10.9), (6.9, 12.1), (7.2, 11.9), (10.2, 11.8)], 191: [(2.3, 6.8), (3.3, 8.8), (7.2, 5.6), (8.3, 2.7), (8.7, 2.4)]}      # read on the ROM picture 2027-01-02
SCREE = {348: [(8.0, 11.8), (7.0, 16.0), (14.0, 15.0), (7.2, 13.5), (7.2, 9.8), (10.3, 11.1), (14.3, 10.7), (15.0, 8.2), (15.0, 6.9), (10.8, 16.2), (12.3, 15.5), (15.1, 13.6), (15.5, 10.2)], 189: [(8.0, 11.8), (7.0, 16.0), (14.0, 15.0), (7.2, 13.5), (7.2, 9.8), (10.3, 11.1), (14.3, 10.7), (15.0, 8.2), (15.0, 6.9), (10.8, 16.2), (12.3, 15.5), (15.1, 13.6), (15.5, 10.2)], 221: [(18.6, 3.0), (20.4, 5.2), (22.6, 4.6), (24.4, 3.0), (19.6, 8.6), (21.4, 9.6), (23.4, 10.6), (20.8, 12.6), (18.8, 13.6), (22.8, 13.2), (24.6, 12.2)]}

def build(g):
    if g["ROOM"] == 226:                                  # the ground is an outdoor one (Out226): here only the vine in the hole, it winds on round the dead trunk above
        globals().update({k: g[k] for k in ("ROOM", "D", "H", "KIND", "FT", "save")}); P = Piece("Dun226_Floor", 226); T.vine(P, Matrix.Translation((272, -184, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z"), 0, -80, 92, 5); s = own(P, "th_stump", lambda: G.wood("th_stump", (150, 128, 96), 4, 9, 256, .9, 1.0)); P.tube([V3((264, -184, 58)), V3((267, -183, 76)), V3((270, -185, 94)), V3((275, -184, 101))], [3.0, 2.6, 2.2, 1.0], s, 12, vlen=32); P.tube([V3((269, -184, 88)), V3((267, -190, 96)), V3((262, -193, 97))], [1.6, 1.1, .5], s, 9, vlen=32); save(P); return
    globals().update({k: g[k] for k in ("ROOM", "D", "H", "KIND", "FT", "edges", "rects", "save", "tau", "SIDE")}); G_ = D["green"]; T.dress(); LEVEL = {tuple(int(v) for v in k.split(",")): z for k, z in D["level"].items()}; rng = np.random.default_rng(ROOM + 5)
    floor(G_, LEVEL, rng)
    D.setdefault("candles", []); seen = {}
    for r in sorted((r for r in D["runs"] if len(r) < 9), key=lambda r: r[2] - r[3]): seen[r[0]] = seen.get(r[0], 0) + 1; r.append(r[0] + (str(seen[r[0]]) if seen[r[0]] > 1 else ""))      # older room files have no names of the walls (184 189 194 ..): as lib/areas/thieves.py gives them
    for k, r in enumerate(D["runs"]): wall(k, r[8], G_)
    if ROOM == 203: lid(rng)

Rz = lambda a: Matrix.Rotation(a, 4, "Z")
def place(side, line, a, b):
    """matrix of a wall space, and the way from a coordinate along the wall (units from the start of the run) to x"""
    L = 16 * (b - a); X, Y = 16 * line, -16 * line
    return {"N": (Matrix.Translation((16 * a, Y, 0)), lambda t: t), "S": (Matrix.Translation((16 * b, Y, 0)) @ Rz(math.pi), lambda t: L - t), "W": (Matrix.Translation((X, -16 * b, 0)) @ Rz(math.pi / 2), lambda t: L - t), "E": (Matrix.Translation((X, -16 * a, 0)) @ Rz(-math.pi / 2), lambda t: t)}[side]
def stuff(P, G_, side, green=False):      # what the upright faces are made of; side: S and N look to the light (violet), E and W lie in the dark (drawn so in every room)
    if G_: return C.crag_mat(P)      # one stone for all sides: the darker ones of the drawing are its light (user 2027-01-02)
    if green: return K.wall_mat(P)
    return K.block_mat(P) if side in "NS" else T.dark(P)
def edge(G_): return C.edge_mat if G_ else K.edge_mat

# ---- walls --------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def wall(k, name, G_):
    side, line, a, b, top, c0, c1, kd, _ = D["runs"][k]; P = Piece("Dun%d_Wall%s" % (ROOM, name), ROOM + ord(side) + k); L = 16 * (b - a); M, Tx = place(side, line, a, b); r = np.random.default_rng(ROOM * 7 + ord(side) + 31 * k); marks = []
    cell = lambda t: (int(a + t // 16), line - (side == "S")) if side in "NS" else (line - (side == "E"), int(a + t // 16)); cs = [cell(16 * i + 8) for i in range(b - a)]; feet = [H.get(c, 0) for c in cs]; pit = any(KIND.get(c, "o") == "o" for c in cs)      # no cell: nothing before the wall but the deep (803 .. 807)
    z0 = 16 * min(h for h in feet) - (8 if not pit else 72); doors = []
    if any(KIND.get(c) == "b" for c in cs): z0 -= 26
    if any(KIND.get(c) == "^" for c in cs): z0 -= 14
    for e in D["exits"]:
        q = [tuple(c) for c in e["cells"] if tuple(c) in cs] if e["z"] < top - 20 else []      # a stair up over the edge of the wall is no door (272)
        if e["side"] == side and q: u = [c[0] if side in "NS" else c[1] for c in q]; doors.append((Tx(8 * (min(u) + max(u)) + 8 - 16 * a), e["z"], len(q), KIND[q[0]] == "b"))
    lights = [(Tx(16 * (t - a)), z) for s, l, t, z, _ in D["candles"] if s == side and l == line and a <= t < b]      # only the ledge; the candle is a thing of its own with its own light (thieves.gd)
    if OURS() and side in "SE" and kd in "BM": T.quad(P, M, 0, L, z0, top, 0, C.void(P)); save(P, marks); return      # ours, never shown: caves are built as in the original, nothing to the south and east
    if kd == "B":
        W = [(20.0 if n == 1 else 30.0 if n == 2 else 40.0, 40.0 if n == 1 else 42.0) for m, z, n, w in doors]; holes = [(m - w / 2 - 2, m + w / 2 + 2, z - 2 if z - 40 > z0 else z0 - 1, z + h + 3) for (m, z, n, _), (w, h) in zip(doors, W)]
        (T.rocks if OURS() else C.boulders)(P, 0, L, z0, top, M, ROOM * 5 + ord(side) + k, holes); [C.mouth(P, m, z, w, h, M=M, seed=int(m) % 7 + 1) for (m, z, n, _), (w, h) in zip(doors, W)]
        for t, z in lights: C.candle_ledge(P, t, z, M)
    elif kd == "M":
        holes = [(m, z) + ((1.42,) if w or ROOM == 186 else (.72,) if n == 1 else (1.25,) if n == 3 else ()) for m, z, n, w in doors]; ends = [n for n, v in zip("ab" if side in "NE" else "ba", (c0, c1)) if v]; groove = [(Tx(16 * (t - a)), w) for s, l, t, w in GROOVE.get(ROOM, []) if s == side and l == line and a <= t < b]
        K.wall(P, L, z0, top, M, u0={"N": 0, "W": 41, "S": 77, "E": 19}[side] + ROOM * 13 + 16 * a, holes=holes, close=ends, grooves=groove); [K.mouth(P, d[0], d[1], M, r, size=(d + (1.0,))[2]) for d in holes]
        for i, h in enumerate(feet):
            if KIND.get(cs[i]) in ("o", "b", "^"): continue
            for _ in range(int(r.integers(1, 4))):
                x = Tx(16 * i + r.uniform(1, 15))
                if all(abs(x - q[0]) > 19 for q in holes): w = r.uniform(1.0, 4.2); p = M @ V3((x, -r.uniform(6.0, 9.5) + w * .3, 16 * h)); K.rubble(P, p.x, p.y, p.z, w, r, r.random() < .42)
    else:
        holes = ([(Tx(408.0 - 16 * a), 96.0, 68.0, 98.0)] if ROOM == 806 and side == "N" else []) + [(m, z, 16.0 if n == 1 else 30.0 if n == 2 else 32.0 if (ROOM, side) in ((190, "W"), (197, "W")) else 40.0, 44.0 if n < 3 else 42.0) for m, z, n, w in doors]; niches(P, L, z0, top, M, G_, side, a, b, Tx, holes) if ROOM in NICHE and side in "NW" else T.hewn(P, L, z0, top, M, stuff(P, G_, side), edge(G_), 16 * a + ROOM * 13, holes); x = 0.0 if ROOM not in NICHE or side not in "NW" else L
        while x < L - .5:                                # worn stones on the upper edge
            w = min(L - x, r.uniform(10, 20)); w = L - x if L - x - w < 6 else w; P.box(x + .15, x + w - .15, -1.3 + r.uniform(-.3, .3), 6, top - 4.5, top + .3 + r.uniform(-.3, .3), 1.4, edge(G_)(P, int(r.integers(4))), "x", 32, off=(r.random(), r.random()), M=M); x += w
    for s, l, t, z in GEMS.get(ROOM, []): (s == side and l == line and a <= t < b) and T.gem_plate(P, M @ Matrix.Translation((0, -5.0 if kd == "B" else 0, 0)), Tx(16 * (t - a)), z, (40, 110, 255) if ROOM == 197 else (255, 200, 50), "th_gem_blue" if ROOM == 197 else "th_gem_gold")
    if (ROOM, name) in SLOPE:                            # its upper edge goes down with the stairs before it
        t = SLOPE[(ROOM, name)]; at = [16 * i + 8 for i in range(a, b)]; P.v = [(v[0], v[1], z0 + (v[2] - z0) * (float(np.interp(-v[1] if side in "WE" else v[0], at, t)) - z0) / (top - z0) if v[2] > z0 else v[2]) for v in P.v]
    decor_wall(P, side, line, a, b, M, Tx, kd); save(P, marks)
GROOVE = {}
SLOPE = {(271, "W"): [196, 196, 196, 180, 164, 148, 132, 116, 100, 86, 86]}      # upper edge of a wall cell by cell, read on the picture
def niches(P, L, z0, top, M, G_, side, a, b, Tx, holes):
    """hewn wall with alcoves one cell deep that go up to its edge; below them the wall is whole"""
    zf, w, at = NICHE[ROOM]; s = stuff(P, G_, side); u0 = 16 * a + ROOM * 13; m = sorted(Tx(16 * (t - a) + 8) for t in at if a <= t < b); T.hewn(P, L, z0, zf, M, s, edge(G_), u0, holes); r = P.rng; x = 0.0; q = lambda pts, k: P.face([M @ V3(p) for p in pts], [((p[0] + p[1]) / 128, p[2] / 128) for p in pts], k)
    lit = {True: stuff(P, G_, "E"), False: stuff(P, G_, "S")}[side == "N"]      # the cheeks of an alcove look the other way than the wall
    for c, d in zip([0.0] + [v + w for v in m], [v - w for v in m] + [L]):
        T.quad(P, M, c, d, zf, top, 0, s, u0); x = c
        while x < d - .5: e = min(d - x, r.uniform(10, 20)); e = d - x if d - x - e < 6 else e; P.box(x + .15, x + e - .15, -1.3, 6, top - 4.5, top + .3, 1.4, edge(G_)(P, int(r.integers(4))), "x", 32, off=(r.random(), r.random()), M=M); x += e
    for v in m:
        c, d = v - w, v + w; T.quad(P, M, c, d, zf, top, 16, s, u0); q([(c, 0, zf), (c, 16, zf), (c, 16, top), (c, 0, top)], lit); q([(d, 0, top), (d, 16, top), (d, 16, zf), (d, 0, zf)], lit)
        q([(c, 0, zf), (d, 0, zf), (d, 16, zf), (c, 16, zf)], plate_mat(P, G_, "s")); P.box(c - .6, d + .6, -1.6, 3, zf - 4, zf + .4, 1.2, edge(G_)(P, 0), "x", 32, M=M); P.box(c, d, 13, 19, top - 4.5, top + .3, 1.4, edge(G_)(P, 1), "x", 32, M=M)
def decor_wall(P, side, line, a, b, M, Tx, kd):
    if ROOM == 190 and side == "N" and b - a > 4: [T.chain(P, M, 16 * (t - a), 44, 5 + i % 2) for i, t in enumerate((4.2, 5.2, 7.2, 8.2, 10.2, 11.2))]
    if ROOM == 191 and side == "N": x = 16 * (6.4 - a); P.box(x - 14, x + 14, -.4, 2, 30, 60, .5, T.void(P), "x", 32, M=M); [P.tube([M @ V3((x - 14 + 5.6 * i, -1.0, 30)), M @ V3((x - 14 + 5.6 * i, -1.0, 60))], .8, T.iron(P), 8, vlen=16) for i in range(6)]; [P.box(x + u, x + v, -2.2, 2, p, q, .9, K.edge_mat(P, i), "x", 32, M=M) for i, (u, v, p, q) in enumerate(((-17, 17, 26, 30), (-17, 17, 60, 64), (-17.4, -13.6, 30, 60), (13.6, 17.4, 30, 60)))]
    if ROOM in (185, 186, 207, 208) and side == "W" and line == 27 and a < 22.5 < b: T.ladder(P, M, Tx(16 * (22.5 - a)), 128, D["runs"][0][4] and 232, y=-10.0 if ROOM in (185, 186) else -2.2)
    if ROOM in (219, 220) and side == "W":
        for t, z in ((16.6, 166), (10.6, 166)): (a <= t < b and line == 11) and T.horns(P, M, Tx(16 * (t - a)), z)
    if ROOM in (221, 223) and side == "W" and line == 17 and a <= 11.5 < b: T.vine(P, M, Tx(16 * (11.5 - a)), 16 if ROOM == 221 else -60, 140 if ROOM == 221 else 200)

# ---- floor --------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def falling(P, x, y, z, W, H_, turn, seed=3, pool=True):
    Q = Piece("w", seed); Q.names, Q.mats = P.names, P.mats; C.waterfall(Q, W, H_, seed, pool=pool); M = Matrix.Translation((x, -y, z)) @ Rz(math.radians(turn)); o = len(P.v); P.v += [tuple(M @ V3(v)) for v in Q.v]; P.f += [tuple(i + o for i in f) for f in Q.f]; P.uv += Q.uv; P.s += Q.s
def column(P, x, y, z, W, H_, seed=3):   # water that falls free from high above: four sheets round its middle, rings of foam once
    for t in (0, 90, 180, 270): d = V3((math.sin(math.radians(t)), math.cos(math.radians(t)))) * 0 if False else (math.sin(math.radians(t)) * (W / 2 - 5), math.cos(math.radians(t)) * (W / 2 - 5)); falling(P, x + d[0], y + d[1], z, W, H_, t, seed + t, t == 0)
def body(G_, h): return 16.0 * min(H.values()) - 190.0
def plate_mat(P, G_, kd):
    if G_: return C.floor_mat(P)
    return {"g": K.earth_mat, "s": K.floor_mat, "r": T.brick}[kd](P)
def floor(G_, LEVEL, rng):
    P = Piece("Dun%d_Floor" % ROOM, ROOM); BODY = body(G_, 0); REC = {207: 0.0, 208: 0.0, 278: 0.0, 284: 0.0, 286: 0.0}.get(ROOM, 7.0 if OURS() else 14.0); wet = {c for c in KIND if KIND[c] == "b"}; hole = {c for c in KIND if KIND[c] == "o"}; spike = {c for c in KIND if KIND[c] == "^"}; wood = {c for c in KIND if KIND[c] == "w"}; slope = {c for c in KIND if KIND[c] == "m"}; dam_ = {c for c in KIND if KIND[c] == "d"}; gone = LID if ROOM == 203 else set()
    solid = set(H) - wet - hole - wood - dam_ - gone; marks = []
    zt = lambda c: 16.0 * H[c] - (REC if c in spike else 0); under = {c: 16.0 * min([H[q] for q in ((c[0] + a, c[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)) if q in solid and H[q] < H[c]] + [H[c] - 1]) for c in wood}
    foot = {}                                            # where the floors hang: how deep the rock of each goes, 18 below it or below what it stands on
    if ROOM in HANG:
        left = set(solid)
        while left:
            st = [left.pop()]; part = set(st)
            while st:
                x, y = st.pop()
                for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if q in left and H[q] == H[(x, y)]: left.discard(q); part.add(q); st.append(q)
            z = min(zt(c) for c in part); by = [zt(q) for x, y in part for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if q in solid and 18 < z - zt(q) < 90]
            for c in part: foot[c] = min([z] + by) - HANG[ROOM]
    else: foot = {c: BODY for c in solid}
    for h in sorted({H[c] for c in solid}):
        for kd in "sgrm^":
            Lc = {c for c in solid if H[c] == h and KIND[c] == kd}
            if not Lc: continue
            z = 16.0 * h - (REC if kd == "^" else 0)
            if kd == "^" and OURS(): [cones(P, G_, 16 * a, 16 * b, 16 * c, 16 * d, z) for a, b, c, d in rects(Lc)]
            elif kd == "^": [S.spikes(P, 16 * a, 16 * b, 16 * c, 16 * d, z, h=17.0) for a, b, c, d in rects(Lc)]
            elif kd == "m": pass
            else: C.sheet(P, [(16 * a, 16 * b, 16 * c, 16 * d) for a, b, c, d in rects(Lc)], z, plate_mat(P, G_, kd), 128.0 if kd != "r" else 32.0)
            def f(c, q):
                if q in slope and c not in slope and H[q] == H[c]: return 16.0          # the rocky slope begins at the edge
                if c in slope: return None
                if q not in H or q in hole or q in gone: return max(BODY, foot.get(c, 9999.0))
                if q in wet: return LEVEL[q] - 26.0 if LEVEL[q] < z - 1 else None
                if q in wood and ROOM == 252: return BODY      # both abutments of the log bridge go down into the lava
                if q in wood and OURS() and z > 8 and any((q[0] + i, q[1] + j) in wet and LEVEL[(q[0] + i, q[1] + j)] < 8 for i in (-1, 0, 1) for j in (-1, 0, 1)): return -24.0 if q[1] == 20 else under[q] if under[q] < z else None      # the landing stage: the bank goes down into the river behind it (186)
                if q in wood: return under[q] if under[q] < z else None
                if q in dam_: return 16.0 * h - 40
                if ROOM in HANG and zt(c) - zt(q) >= 90: return foot[c]
                return zt(q) if zt(q) < z - .5 else None
            for o, a, n, zb in edges(Lc, f):
                side = {0: "S", 90: "E", 180: "N", 270: "W"}[round(math.degrees(a)) % 360]; M = Matrix.Translation((o[0], o[1], 0)) @ Rz(a); u = C.along(o, a)
                C.block_mat = (lambda P_: T.brick(P_)) if kd == "r" else (lambda P_: stuff(P_, G_, side, kd == "g")); big = not G_ and kd == "g" and z - max(zb, 0) > 30 and zb > BODY + 1
                if kd == "r" and ROOM in (219, 220) and z - zb > 20: T.quad(P, M, 0, n, z - 16, z, 0, T.brick(P), u, 32.0); C.block_mat = lambda P_: stuff(P_, G_, side); C.stone_face(P, M, n, zb, z - 16, u)      # two courses of bricks, below them the rock
                elif kd == "r": T.quad(P, M, 0, n, zb, z, 0, T.brick(P), u, 32.0)
                elif ROOM == 196 and side == "S" and h >= 3: K.wall(P, n, zb, z - 2, M, u0=u, close=("a", "b"))
                else: C.stone_face(P, M, n, zb, z, u)
                if kd == "^": continue
                if z - zb < 15 and not (z - zb > 12): continue
                A, B = M @ V3((0, 0, 0)), M @ V3((n, 0, 0))
                if G_ and not 270 <= ROOM <= 290: C.kerb(P, M, n, z, Lc, {tuple(q) for q in D.get("bright", [])}, D["exits"])      # green rooms, lake shrine, cave of Massan: the kerbs of the waterfall shrine (user 2027-01-02); the well of Destel has another ground
                elif G_: C.rim(P, A, B, z)
                elif kd == "r": bricks_edge(P, M, n, z, rng)
                else: K.lip(P, A, B, z, rng, plate_mat(P, G_, kd))
    bridges(P, wood, under, G_); water(P, wet, LEVEL, marks); ways(P, G_, BODY)
    if slope: hang(P, slope)
    if dam_: q = rects(dam_)[0]; T.dam(P, 16 * q[0], 16 * q[1], 16 * q[2], 16 * q[3], 40, 16.0 * H[(q[0], q[1])])
    decor(P, G_, solid, rng, marks); save(P, marks)
def cones(P, G_, x0, y0, x1, y1, z):
    """the spikes as drawn: short pale cones in rows, every second row half a step on; 207 / 208 broad ones on the violet floor, in the green rooms slim ones over a black bed"""
    if G_: s = own(P, "th_bed", lambda: G.material("th_bed", np.ones((8, 8, 3)) * np.array((9., 20, 19) if ROOM < 270 else (8., 34, 28)), 1.0)); C.sheet(P, [(x0, y0, x1, y1)], z, s, 64.0)
    else: C.sheet(P, [(x0, y0, x1, y1)], z, plate_mat(P, G_, "s"), 128.0)
    m = own(P, "th_spike", lambda: G.material("th_spike", np.linspace((96., 98, 112), (236., 236, 240), 64)[:, None] * np.ones((1, 8, 1)), .45, .25)); g = np.random.default_rng(int(x0 + 3 * y0 + 5) % 99991); r, h = (1.9, 13.0) if G_ else (2.9, 11.0)
    for j in range(int((y1 - y0) / 8)):
        for i in range(int((x1 - x0) / 8)):
            x, y = x0 + 8 * i + (2 if j % 2 else 6), -(y0 + 8 * j + 4); k = g.uniform(.92, 1.06); t = V3((x, y, z + h * k)); R = [V3((x + r * math.cos(math.tau * a / 7), y + r * math.sin(math.tau * a / 7), z)) for a in range(7)]
            for a in range(7): P.face([R[a], R[(a + 1) % 7], t], [(.2, .02), (.8, .02), (.5, .98)], m)
def spring(P, x, y, z, half, high):
    """dark round mouth in a face that looks east, out of it comes the brook (207 under the ledge, 219 under the altar)"""
    s = own(P, "th_hole", lambda: G.material("th_hole", np.ones((8, 8, 3)) * np.array((5., 8, 8)), 1.0)); foot = max(high - half, 0); O = [(-half, 0), (-half, foot)] + [(-half * math.cos(a), foot + min(half, high) * math.sin(a)) for a in np.linspace(0, math.pi, 11)[1:-1]] + [(half, foot), (half, 0)]
    P.face([V3((x + .35, -y - a, z + b)) for a, b in O], [(0, 0)] * len(O), s)
def bricks_edge(P, M, n, z, rng):
    x = 0.0
    while x < n - .5: w = min(n - x, 16.0); P.box(x + .2, x + w - .2, -.9, 7.6, z - 6.5, z + .35, .8, T.brick(P), "x", 32, off=(rng.random(), .25), M=M); x += w
def bridges(P, wood, under, G_):
    if wood: C_plank(P)
    for a, b, c, d in rects(wood):
        z = 16.0 * H[(a, b)]; along = "x" if c - a > d - b or any((a - 1, y) in H and KIND[(a - 1, y)] in "sg" and H[(a - 1, y)] == H[(a, b)] for y in range(b, d)) else "y"; C.plank_bridge(P, 16 * a, 16 * b, 16 * c, 16 * d, z, along)
        if ROOM in (186, 193, 220) and c - a < 4: C.sheet(P, [(16 * a, 16 * b, 16 * c, 16 * d)], under[(a, b)], plate_mat(P, G_, "s"), 128.0)      # the dry bed runs on below
        if ROOM in (186, 193, 220) and c - a < 4:          # its edge over the river: one looked under the bed
            for o, t, n, zb in edges({(x, y) for x in range(a, c) for y in range(b, d)}, lambda c_, q: D["level"]["%d,%d" % q] - 26.0 if D["level"].get("%d,%d" % q, 999) < under[c_] - 1 else None): C.block_mat = lambda P_: stuff(P_, G_, "E"); C.stone_face(P, Matrix.Translation((o[0], o[1], 0)) @ Rz(t), n, zb, under[(a, b)], C.along(o, t))
        if c - a > 3:                                    # the landing stage: posts down into the river
            for x in range(16 * a + 12, 16 * c, 28):
                for y in (16 * b + 3, 16 * d - 3): S.log(P, (x, -y, -34), (x, -y, z - 2.6), 2.1, C_plank(P), 10)
def C_plank(P): return own(P, "cave_plank", lambda: G.wood("th_plank", (128, 112, 62), 4, 431, 512, .8, 1.0))      # olive brown as drawn; the kit's own planks are yellower
RIVER = {185: ((41, 24), (0, 1)), 186: ((41, 24), (0, 1)), 192: ((20, 19), (1, 0)), 207: ((20, 15), (1, 0)), 219: ((30, 18), (1, 0)), 220: ((14, 12), (0, 1))}
def water(P, wet, LEVEL, marks):
    if OURS():                                           # the bed below the river at the edge of the room: one looked under the water (185 219, user 2027-01-02)
        for z in sorted({LEVEL[c] for c in wet}):
            for o, a, n, zb in edges({c for c in wet if LEVEL[c] == z}, lambda c, q: body(False, 0) if q not in H else None): side = {0: "S", 90: "E", 180: "N", 270: "W"}[round(math.degrees(a)) % 360]; C.block_mat = lambda P_: stuff(P_, D["green"], side); C.stone_face(P, Matrix.Translation((o[0], o[1], 0)) @ Rz(a), n, zb, z - .5, C.along(o, a))
    for z in sorted({LEVEL[c] for c in wet}):
        W = {c for c in wet if LEVEL[c] == z}; c = min(W, key=lambda q: abs(q[0] - RIVER[ROOM][0][0]) + abs(q[1] - RIVER[ROOM][0][1])); K.river(P, W | under_bridge(z, wet), float(z), (c, RIVER[ROOM][1]))
        def f(c, q): return LEVEL[q] if q in wet and LEVEL[q] < z - 4 else None
        for o, a, n, zb in edges(W, f): m = V3((o[0], o[1], 0)) + Rz(a) @ V3((n / 2, 0, 0)); d = Rz(a) @ V3((0, -4, 0)); falling(P, m.x + d.x, -(m.y + d.y), zb, n - 1, z - zb, math.degrees(a), int(m.x) % 91, zb > 0)
    if ROOM == 185: column(P, 480, 256, 22, 50, 250); falling(P, 39 * 16 + 4, 240, 2, 30, 20, 90)
    if ROOM == 192: column(P, 176, 320, 9, 40, 210); falling(P, 480 + 4, 320, -120, 31, 129, 90, pool=False)
    if ROOM == 207: falling(P, 27 * 16 + 4, 240, -180, 63, 188, 90, pool=False); spring(P, 144, 272, 40, 14, 15)
    if ROOM == 219: falling(P, 512, 25 * 16 + 4, -110, 127, 133, 0, pool=False); falling(P, 43 * 16 + 4, 296, -180, 47, 187, 90, pool=False)
    if ROOM in (219, 220): falling(P, 13 * 16 + 6, 228, 71, 25, 21, 90); spring(P, 208, 228, 71, 14, 38)
    if ROOM == 208: spring(P, 144, 272, 32, 14, 22)
def under_bridge(z, wet):
    """cells of the footbridge the water of height z runs on below: only where a neighbour has THAT height (219: the two upper basins laid a sheet over the bridge as well, user 2026-12-25)"""
    if ROOM == 219: wet = {c for c in wet if D["level"]["%d,%d" % c] == z}
    return {c for c in KIND if KIND[c] == "w" and ROOM in (185, 186, 192, 219) and any((c[0] + a, c[1] + b) in wet for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0))) and (z > 8 if ROOM not in (185, 186) else z > 10 and c[1] < 18 or z < 10 and c[1] == 20)}
def ways(P, G_, BODY):
    for e in D["exits"] if ROOM not in (305, 334) else [e for e in D["exits"] if not any(c[4] == 8 and [c[0], c[1]] in e["cells"] for c in D["cells"])]:      # a warp plate is no door: its tongue of floor stuck out behind the block
        q = e["cells"]; z = float(e["z"]); a, b, c, d = 16 * q[0][0], 16 * q[0][1], 16 * q[-1][0] + 16, 16 * q[-1][1] + 16; kd = KIND[tuple(q[0])]
        r = {"N": (a, b - BAY, c, b), "W": (a - BAY, b, a, d), "E": (c, b, c + BAY, d), "S": (a, d, c, d + BAY)}[e["side"]]
        if kd == "b": C.sheet(P, [r], 2.4, T.void(P)); continue
        C.sheet(P, [r], z - .04, plate_mat(P, G_, kd), 128.0 if kd != "r" else 32.0); C.block_mat = lambda P_: stuff(P_, G_, "E", False)
        for (xa, ya), (xb, yb) in (((r[0], r[3]), (r[2], r[3])), ((r[2], r[3]), (r[2], r[1])), ((r[2], r[1]), (r[0], r[1])), ((r[0], r[1]), (r[0], r[3]))): C.stone_face(P, Matrix.Translation((xa, -ya, 0)) @ Rz(math.atan2(-(yb - ya), xb - xa)), math.hypot(xb - xa, yb - ya), max(BODY, z - HANG.get(ROOM, 9999.0)), z - .1, 0)
def hang(P, slope):
    """192 / 193: between the high ledge and the ground lies no wall but a slope of rock, two cells deep; in it the cave behind the waterfall"""
    z0, z1 = 0.0 if ROOM == 193 else 0.0, 64.0; y0, y1 = 16, 25; L = 16 * (y1 - y0); M = Matrix(((0, -1, -32 / (z1 - z0), 160), (1, 0, 0, -16 * y1), (0, 0, 1, 0), (0, 0, 0, 1))); holes = [(L - (16 * 20 - 16 * y0), 0.0)] if ROOM == 193 else []
    K.wall(P, L, z0, z1 + 3, M, u0=333, holes=holes); r = np.random.default_rng(4); [K.mouth(P, h[0], h[1], Matrix(((0, -1, -.30, 160), (1, 0, 0, -16 * y1), (0, 0, 1, 0), (0, 0, 0, 1))), r, depth=24.0) for h in holes]
    s = K.wall_mat(P)
    for y, f in ((-16 * y1, 1), (-16 * y0, -1)): q = [V3((128, y, 64)), V3((128, y, 0)), V3((160, y, 0))][::f]; P.face(q, [(v.x / 128, v.z / 128) for v in q], s)

LID = {(x, y) for x in range(8, 14) for y in range(8, 15)}
def lid(rng):                # 203: the middle of the floor, it breaks away when the knight is beaten: pieces of their own, they fall one after the other
    for k, (a, b, c, d) in enumerate([(8, 8, 10, 11), (10, 8, 12, 10), (12, 8, 14, 11), (8, 11, 10, 13), (10, 10, 12, 13), (12, 11, 14, 13), (8, 13, 11, 15), (11, 13, 14, 15)]):
        P = Piece("Dun203_Lid%d" % k, 203 + k); z = 80.0; C.sheet(P, [(16 * a, 16 * b, 16 * c, 16 * d)], z, C.floor_mat(P), 128.0); C.block_mat = C.crag_mat
        for (xa, ya), (xb, yb) in (((a, d), (c, d)), ((c, d), (c, b)), ((c, b), (a, b)), ((a, b), (a, d))): C.stone_face(P, Matrix.Translation((16 * xa, -16 * ya, 0)) @ Rz(math.atan2(-(yb - ya), xb - xa)), 16 * math.hypot(xb - xa, yb - ya), z - 13, z, 0)
        save(P)

def decor(P, G_, solid, rng, marks):
    L = sorted(c for c in solid if KIND[c] in "sg" and all((c[0] + a, c[1] + b) in solid and H[(c[0] + a, c[1] + b)] == H[c] for a in (-1, 0, 1) for b in (-1, 0, 1))); near = lambda c: any(abs(c[0] - q[0]) + abs(c[1] - q[1]) < 3 for e in D["exits"] for q in e["cells"])
    L = [c for c in L if not near(c)]
    for x, y in HEAPS.get(ROOM, []): T.heap(P, 16 * x, 16 * y, 16.0 * H[(int(x), int(y))], rng)
    for i, (x, y) in enumerate(SCREE.get(ROOM, [])):
        Q = Piece("s", i); Q.names, Q.mats = P.names, P.mats; C.scree(Q, *((26, 15.0) if ROOM in (189, 348) and i < 3 else (int(rng.integers(5, 13)), rng.uniform(5, 9))), i + ROOM); o = len(P.v); P.v += [(v[0] + 16 * x, v[1] - 16 * y, v[2] + 16 * H[(int(x), int(y))]) for v in Q.v]; P.f += [tuple(j + o for j in f) for f in Q.f]; P.uv += Q.uv; P.s += Q.s
    if not G_:
        for k in range(len(L) // 24):
            c = L[int(rng.integers(len(L)))]; x, y, z = 16 * c[0] + rng.uniform(2, 14), 16 * c[1] + rng.uniform(2, 14), 16.0 * H[c]
            if KIND[c] == "g" and rng.random() < .6: T.tuft(P, x, y, z, rng)
            else: [K.rubble(P, x + rng.uniform(-6, 6), -y + rng.uniform(-6, 6), z, rng.uniform(.7, 1.9), rng, rng.random() < .2) for _ in range(int(rng.integers(1, 4)))]
    sign = {185: ("E", 28, 22.5, 56), 186: ("E", 28, 22.5, 56), 207: ("E", 8, 19.5, 96), 208: ("E", 8, 19.5, 96), 217: ("E", 8, 7.0, 48)}.get(ROOM)
    if sign: K.tablet(P, Matrix.Translation((16 * sign[1], -16 * sign[2], 0)) @ Rz(math.pi / 2), 0, sign[3])
    if ROOM == 186:
        P.box(431, 448, -272, -208, 88, 108, .9, T.brick(P), "y", 32); [P.box(431, 444, a, b, 16, 88, .9, T.brick(P), "y", 32) for a, b in ((-272, -257), (-223, -208))]
    if ROOM == 223: P.face([V3((272, -208, -150)), V3((304, -208, -150)), V3((304, -160, -150)), V3((272, -160, -150))], [(0, 0), (1, 0), (1, 1), (0, 1)], T.void(P))
    if ROOM == 191: T.bed(P, 16, 16, 80, 48, 16)
    if ROOM == 204: T.ladder(P, Matrix.Translation((272, -200, 0)) @ Rz(math.pi / 2), 0, 16, 96)
    if ROOM in (207, 208): T.ladder(P, Matrix.Translation((432, -360, 0)) @ Rz(math.pi / 2), 0, -190, 16)
    if ROOM in (219, 220):
        P.box(160.5, 191.5, -239.5, -192.5, 126, 144, .9, T.brick(P), "y", 32); T.altar_cloth(P, 160.6, 192, 208, 224, 144, 13); marks += [("Lamp%d" % i, T.lamp_bowl(P, 183, y, 144.3), 3.0) for i, y in enumerate((200, 232))]; T.star_plate(P, 200, 216, 128)
