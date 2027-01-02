"""ROOMS OF THE SWAMP SHRINE (0..30) AND THE WATERFALL SHRINE (174..182) FROM INSIDE.   ROOM=5 python3 remake/tools/build_asset.py dungeon_rooms   (before: python3 remake/tools/dungeon_room.py 5)
Reads assets/rooms/dun<ROOM>.json, writes dungeon_rooms/Dun<ROOM>_Floor / _WallN / W / S / E.glb: LOCAL ONLY, made from the map of the user's ROM.  Built with lib/shrinekit.py and lib/cavekit.py.
Origin = height map (0, 0), x east, y = minus south, z = the game's height (16 per step).  South and east walls are ours (the original shows only two); godot/dungeon.gd fades the ones before the camera."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import numpy as np
import gameprop as G
from homeprops import Piece, tau
from mathutils import Matrix, Vector
G.start(); G.SMALL = True
import shrinekit as S, cavekit as C
C.RES[:] = [9, 4]
import nolekit as K
from joinery import plain, own
V3 = Vector; ROOM = int(os.environ.get("ROOM", "0")); A = os.path.join(os.environ["R_OUT"], ".."); D = json.load(open(os.path.join(A, "rooms", "dun%d.json" % ROOM)))
# "later" of an exit (177): a stair down the story opens first.  SHUT=1 builds the floor of the time before, whole, as Dun<N>_FloorShut.glb (godot/dungeon.gd shut)
SHUT = os.environ.get("SHUT") == "1"
if SHUT:
    for e in [e for e in D["exits"] if e.get("later")]: D["cells"] = [[*c[:2], c[2] + 1, c[3], 0, *c[5:]] if c[:2] in e["cells"] else c for c in D["cells"]]; D["exits"].remove(e)
X0, Y0, NX, NY, TOP = D["box"]; X1, Y1 = X0 + NX, Y0 + NY; DEEP = -56.0
if ROOM == 15:               # the same hall as room 5, one storey higher: its floor and lower doors are seen from the walkway
    D5 = json.load(open(os.path.join(A, "rooms", "dun5.json"))); D["cells"] = D5["cells"]; D["exits"] += D5["exits"]
if ROOM == 22: D["cells"] = [c for c in D["cells"] if c[0] > 15 and c[1] > 15]      # the outer cells are the wall itself
# steps nobody sees (653, the riddle of Jack Skywalker): he walks on them (the walk map keeps their heights), but the stone is drawn at the height of the floor around them (they stood there as masonry, user 2026-12-27)
UNSEEN = {653: {(x, y): 0 for x, y in [(12, 5), (13, 5), (14, 5), (15, 5), (16, 5), (16, 6), (16, 7), (16, 8)]}}.get(ROOM, {})
plain_ = next((c for c in D["cells"] if ROOM == 653 and c[:2] == [13, 7]), None)      # and as the floor there, not as the top of a stone
D["cells"] = [[*c[:2], UNSEEN[(c[0], c[1])], *plain_[3:]] if (c[0], c[1]) in UNSEEN else c for c in D["cells"]]
if UNSEEN:
    for r in D["runs"]: r[5] = [0 if ((r[2] + i, r[1]) if r[0] == "N" else (r[1] - 1, r[2] + i)) in UNSEEN else q for i, q in enumerate(r[5])] if r[0] in "NE" else r[5]
if D["style"] == "nole" and not D.get("area"): D["exits"] = [e for e in D["exits"] if not e.get("pad")]      # a warp plate lies in the floor: no door and no ledge for it (172 had arches over them)
H = {(c[0], c[1]): c[2] for c in D["cells"]}; KIND = {(c[0], c[1]): c[5] for c in D["cells"]}; FT = {(c[0], c[1]): c[4] for c in D["cells"]}; SW = D["style"] == "swamp"; rng = np.random.default_rng(ROOM + 11)
# one more row of floor before the back walls, for the eye only: the rock bulges at its foot and lay over the warp plates and the red tiles (172, 171, user 2027-01-01)
BACK = {171: "W", 172: "NW"}.get(ROOM, "")
if BACK:
    for sd in BACK:
        line = min(c[1 if sd == "N" else 0] for c in H)
        for c in [c for c in H if c[1 if sd == "N" else 0] == line]: q = (c[0], c[1] - 1) if sd == "N" else (c[0] - 1, c[1]); H[q], KIND[q], FT[q] = H[c], KIND[c], 0
        for r in D["runs"]:
            if r[0] == sd: r[1] -= 1
            elif r[0] in ("WE" if sd == "N" else "NS"): r[2] -= 1
I = Matrix.Identity(4); Rz = lambda a: Matrix.Rotation(a, 4, "Z")
SIDE = {"N": (Matrix.Translation((16 * X0, -16 * Y0, 0)), lambda t: t), "W": (Matrix.Translation((16 * X0, -16 * Y1, 0)) @ Rz(math.pi / 2), lambda t: 16 * NY - t), "S": (Matrix.Translation((16 * X1, -16 * Y1, 0)) @ Rz(math.pi), lambda t: 16 * NX - t), "E": (Matrix.Translation((16 * X1, -16 * Y0, 0)) @ Rz(-math.pi / 2), lambda t: t)}
def save(P, marks=()):
    if SHUT:
        if not P.name.endswith("_Floor"): return
        P.name += "Shut"
    if P.f: o = P.build(46); G.export(o, P.name, marks)
def beside(side, c):         # height of the floor before column c of a wall, None = a pit
    for k in range(3):
        q = {"N": (X0 + c, Y0 + k), "W": (X0 + k, Y0 + c), "S": (X0 + c, Y1 - 1 - k), "E": (X1 - 1 - k, Y0 + c)}[side]
        if q in H: return 16 * H[q] if k < 1 else 16 * H[q] if side in "NW" and k < 2 else None
    return None
def doors(side):
    """[(middle along the wall, height, exit)] of the ways through this wall"""
    o = []
    for e in D["exits"]:
        if e["side"] != side or e["stairs"]: continue
        q = [c[0] if side in "NS" else c[1] for c in e["cells"]]; m = 8 * (min(q) + max(q)) + 8; o.append((m - 16 * (X0 if side in "NS" else Y0), e["z"], e))
    return o

# ---- walls of the swamp shrine --------------------------------------------------------------------------------------------------------------------------------------
def minus(a, b, gaps):       # [a, b] without the gaps
    out = [(a, b)]
    for p, q in gaps: out = [n for u, v in out for n in (((u, min(v, p)), (max(u, q), v)) if p < v and q > u else ((u, v),)) if n[1] - n[0] > .3]
    return out
def drawn(side):
    P = Piece("Dun%d_Wall%s" % (ROOM, side), ROOM + ord(side)); M, T = SIDE[side]; L = 16 * (NX if side == "N" else NY); marks = []; W = D["walls"].get(side, []); gates = [(m - 16, m + 16, z, z + 64) for m, z, e in doors(side)] + [(16 * p[1], 16 * p[1] + 32, p[2], p[2] + 64) for p in W if p[0] == "arch"]; seen = []
    for g in gates:
        if not any(abs(g[0] - q[0]) < 9 and abs(g[2] - q[2]) < 24 for q in seen): seen.append(g)
    gates = [(g[0], g[1], min((z for m, z, e in doors(side) if abs(m - 16 - g[0]) < 9 and abs(z - g[2]) < 24), default=g[2]),) for g in seen]; gates = [g + (g[2] + 64,) for g in gates]
    base = [beside(side, c) for c in range(L // 16)]; low = [DEEP if b is None else b for b in base]; niche = NICHE.get(ROOM) if side == "N" else None
    def spans(t0, t1, z0, z1): gaps = [(a, b) for a, b, u, v in gates + ([niche] if niche else []) if u < z1 - 1 and v > z0 + 1]; return [tuple(sorted((T(a), T(b)))) for a, b in minus(t0, t1, gaps)]
    for p in W:
        k = p[0]
        if k == "post":
            c = p[1]; t = 16 * c + 8
            if any(a < t < b for a, b, u, v in gates) or niche and niche[0] < t < niche[1]: continue
            z = TOP; b = low[c]
            for f in sorted([q for q in p[3] if q >= b - 4], reverse=True) + [None]:
                z0 = b if f is None else f
                if z - z0 > 6: heads = [q for q in p[2] if z0 <= q <= z - 15]; S.post(P, T(t), z0, z, M, head=z - 16 in heads, foot=f is not None, mid=[q for q in heads if q != z - 16])
                z = z0
        elif k in ("beam", "field", "slats"):
            c0, c1, z0, z1 = p[1:]; b = min(low[c0:c1])
            if z1 <= b + 2: continue
            if k == "beam": [S.beam(P, u, v, z0, M, c0) for u, v in spans(16 * c0, 16 * c1, z0, z1)]
            else:
                z0 = max(z0, b)
                for u, v in spans(16 * c0, 16 * c1, z0, z1):
                    if k == "slats": S.slats(P, u, v, z0, z1, M)
                    else: S.field(P, u, v, z0, z1, M, [(T(16 * q[1] + 8), q[2]) for q in W if q[0] == "window" and z0 <= q[2] and q[2] + 19 <= z1 + 1 and u + 5 < T(16 * q[1] + 8) < v - 5])
        elif k == "torch":
            t = 16 * p[1] + 8
            if any(a < t < b for a, b, u, v in gates): continue
            marks.append(("Fire", S.torch(P, T(t), p[2] + 1, M), 6.5))
        elif k == "red":
            a, b, z, pr = p[1:5]
            if z < min(low[int(a // 16):int(math.ceil(b / 16))]) + 12: continue
            u, v = sorted((T(a), T(b))); pr = pr if T(b) > T(a) else pr[::-1]; S.rags(P, u, v, z + .6, [((i + .5) / len(pr), q + 1) for i, q in enumerate(pr)], M, a + ROOM)
    for a, b, z0, z1 in gates:
        m = T((a + b) / 2); S.arch(P, m, z0, M); c = int(a // 16)
        if not any(p[0] == "beam" and p[1] <= c < p[2] and abs(p[3] - z0 - 64) < 9 for p in W): S.beam(P, m - 16, m + 16, z0 + 64, M)
        for q in (c - 1, int(b // 16)):                  # a gate stands between posts
            if 0 <= q < L // 16 and not any(p[0] == "post" and p[1] == q for p in W): S.post(P, T(16 * q + 8), z0, z0 + 80, M)
    for c in range(L // 16):                             # below everything that is drawn: down into the dark
        if low[c] == DEEP:
            q = min([p[3] for p in W if p[0] in ("beam", "field", "slats") and p[1] <= c < p[2]] + [TOP])
            if q > DEEP and not any(p[0] == "post" and p[1] == c for p in W): u, v = sorted((T(16 * c), T(16 * c + 16))); S.slats(P, u, v, DEEP, q, M)
    back = S.deep(P); S.quad(P, [(L, 7.5, DEEP), (0, 7.5, DEEP), (0, 7.5, TOP), (L, 7.5, TOP)], back, 64, M); save(P, marks)
NICHE = {2: (48, 176, 64, 128), 28: (144, 224, 64, 160)}      # room: the demon stands in this hole of the north wall: t from, to, z from, to
def ours(side):
    """south and east wall: the same lattice, calm, one storey"""
    P = Piece("Dun%d_Wall%s" % (ROOM, side), ROOM + ord(side)); M, T = SIDE[side]; n = NX if side == "S" else NY; L = 16 * n; D_ = doors(side); hs = [beside(side, c) for c in range(n)]; z = max([q for q in hs if q is not None] + [e[1] for e in D_] + [0]); z = D_[0][1] if len(D_) == 1 else z; marks = []
    low = min([q for q in hs if q is not None] + [z]); gates = [(m - 16, m + 16, q) for m, q, e in D_]; cols = {0, n - 1} | {int(g[0] // 16) - 1 for g in gates} | {int(-(-g[1] // 16)) for g in gates}; c = 0      # a door three cells wide sits half a cell off: the posts stand outside it (5 and 11: a shut wall stood before the exit until 2026-12-24)
    while c < n - 6:                                     # posts not more than six columns apart
        nx = min(q for q in cols if q > c)
        if nx - c > 7: cols.add(c + 5)
        c = min(q for q in cols if q > c)
    cols = sorted(q for q in cols if 0 <= q < n and not any(g[0] < 16 * q + 8 < g[1] for g in gates)); top = max([z] + [g[2] for g in gates]) + 80
    for c in cols: S.post(P, T(16 * c + 8), low if hs[c] is not None else DEEP, top, M, mid=[z] if low < z else ())
    for a, b in zip(cols, cols[1:]):
        t0, t1 = 16 * a + 16, 16 * b; g = next((g for g in gates if t0 <= g[0] + 1 and g[1] <= t1 + 1), None); u, v = sorted((T(t0), T(t1)))
        if t1 - t0 < 8: continue
        pit = any(q is None for q in hs[a + 1:b]); zb = DEEP if pit else min(q for q in hs[a + 1:b])
        if g is None or g[1] - g[0] < t1 - t0 - 2:
            parts = [(u, v)] if g is None else [tuple(sorted((T(p), T(q)))) for p, q in minus(t0, t1, [(g[0], g[1])])]
            for p, q in parts: S.beam(P, p, q, top - 16, M, a); S.beam(P, p, q, top - 80, M, a + 1); S.field(P, p, q, top - 64, top - 16, M); zb < top - 81 and S.slats(P, p, q, zb, top - 80, M)
        if g is not None:
            m = T((g[0] + g[1]) / 2); S.arch(P, m, g[2], M); g[2] + 64 < top - 16 and S.field(P, m - 16, m + 16, g[2] + 64, top - 16, M); S.beam(P, m - 16, m + 16, top - 16, M)
    save(P, marks)

# ---- floor ------------------------------------------------------------------------------------------------------------------------------------------------------------
def rects(cells):
    """cells -> few rectangles [x0, y0, x1, y1) in cells"""
    R = set(cells); o = []
    while R:
        x, y = min(R, key=lambda c: (c[1], c[0])); a = x
        while (a + 1, y) in R: a += 1
        b = y
        while all((q, b + 1) in R for q in range(x, a + 1)): b += 1
        o.append((x, y, a + 1, b + 1)); R -= {(q, r) for q in range(x, a + 1) for r in range(y, b + 1)}
    return o
def edges(cells, falls):
    """runs of cell sides where falls(cell, neighbour) gives the height of the ground beyond: [(origin, angle, length, z below)]"""
    o = {}
    for (x, y) in cells:
        for side, q in (("S", (x, y + 1)), ("E", (x + 1, y)), ("N", (x, y - 1)), ("W", (x - 1, y))):
            z = falls((x, y), q)
            if z is not None: o.setdefault((side, y if side in "NS" else x, z), []).append(x if side in "NS" else y)
    out = []
    for (side, line, z), L in o.items():
        L = sorted(L); i = 0
        while i < len(L):
            j = i
            while j + 1 < len(L) and L[j + 1] == L[j] + 1: j += 1
            a, b = 16 * L[i], 16 * L[j] + 16; k = 16 * line; out.append(({"S": (a, -k - 16), "E": (k + 16, -b), "N": (b, -k), "W": (k, -a)}[side], {"S": 0, "E": math.pi / 2, "N": math.pi, "W": -math.pi / 2}[side], b - a, z)); i = j + 1
    return out
WALLED = lambda q: q[1] == Y0 - 1 and X0 <= q[0] < X1 or q[0] == X0 - 1 and Y0 <= q[1] < Y1 or q[1] == Y1 and X0 <= q[0] < X1 or q[0] == X1 and Y0 <= q[1] < Y1
STAIRS = {3: (7, 7), 9: (7, 7), 27: (7, 7), 18: (17, 17)}; HEAD = {16: (7, 7), 20: (7, 7), 30: (7, 7), 21: (2, 5)}      # stairs up in the corner, head of the stairs down
DECK = {7, 12, 29}; WAY = {13, 22, 28}
def falls_from(cells):
    def f(c, q):
        # Only the back walls remain in the classic view. The two near sides
        # need the same courses of stone as the interior drops.
        if FT.get(q) == 7: return DEEP      # the shaft has no floor at the cell height
        if q in cells and H[q] == H[c]: return None
        if WALLED(q) and q not in H and (q[0] < X0 or q[1] < Y0): return None
        if c[0] >= X1 or c[1] >= Y1: return DEEP if q not in H else None
        if c[0] < X0 or c[1] < Y0: return 16.0 * H[c] - 14 if q not in H else None
        return DEEP if q not in H else 16.0 * H[q] if H[q] < H[c] else None
    return f
def swamp_floor():
    P = Piece("Dun%d_Floor" % ROOM, ROOM); st = set(STAIRS.get(ROOM, ())) and {(STAIRS[ROOM][0] + i, STAIRS[ROOM][1] + j) for i in range(5) for j in range(2)}; low = {c for c in H if FT[c] == 0x10 or KIND[c] == "k" and H[c] == 0 and ROOM == 6 or FT[c] == 7}
    solid = {c for c in H if c not in low and not (st and c in st)}; wood = {c for c in solid if KIND[c] == "w"}; rug = {c for c in solid if KIND[c] == "p"}
    if ROOM == 2: wood = {c for c in solid if H[c] == 2}; rug = {c for c in solid if 11 <= c[0] <= 16 and c[1] <= 25}
    if ROOM == 28: rug = {c for c in solid if 15 <= c[0] <= 19 and c[1] <= 34}; wood = {c for c in solid if H[c] == 2 and c not in rug or H[c] == 4 and c[1] in (7, 8, 9)}
    if ROOM in DECK: wood = {c for c in solid if X0 <= c[0] < X1 and Y0 <= c[1] < Y1}
    if ROOM in (0, 4, 8, 10, 11, 14, 17, 19, 24, 25, 26): wood = set()
    if ROOM in (5, 15, 23, 16, 20, 21, 30, 3, 9, 27, 18): wood = set()
    if ROOM == 13: wood = {c for c in solid if X0 <= c[0] < X1 and Y0 <= c[1] < Y1}
    if ROOM == 22: wood = {c for c in wood if sum((c[0] + a, c[1] + b) in wood for a in (-1, 0, 1) for b in (-1, 0, 1)) > 3}
    if ROOM in (1, 6): wood = {c for c in wood if H[c] > 2} | {c for c in solid if H[c] in (3, 4) and KIND[c] in "ws"}
    stone = solid - wood - rug; statue = {tuple(q[:2]) for q in PROPS.get(ROOM, {}).get("on", [])}; flat = {tuple(q) for q in PROPS.get(ROOM, {}).get("low", [])}
    if ROOM in (14, 26, 29):
        # The shaft pictures show broken ledges outside the falling route.
        # The lone high cell at the west wall is part of the wall itself.
        stone.discard((7, 20))
        S.block(P, 112, 112, 176 if ROOM != 29 else 144, 160, DEEP, 16)
        S.block(P, 112, 288, 128, 336, DEEP, 16)
    for h in sorted({H[c] for c in stone}):
        L = {c for c in stone if H[c] == h}
        if ROOM in (5, 15, 2, 28): L = {c for c in L if c not in statue and c not in flat}
        S.slabs(P, [(16 * a, 16 * b, 16 * c, 16 * d) for a, b, c, d in rects(L)], 16.0 * h)
        for o, a, n, z in edges(L, falls_from(solid | low)): S.drop(P, n, z, 16.0 * h, Matrix.Translation((o[0], o[1], 0)) @ Rz(a), int(o[0] + o[1]))
    # Carry the edges under the wooden dais, the grates, spikes and carpet.
    # Plank bridges over the shafts stay open underneath.
    bases = {1: (wood, 32), 6: (low, 0), 21: (low, 14), 28: (rug, 0)}
    if ROOM in bases:
        base, top = bases[ROOM]
        def outside(c, q):
            if q[0] == X1 and c[0] < X1 or q[1] == Y1 and c[1] < Y1: return DEEP
        for o, a, n, z in edges(base, outside):
            S.drop(P, n, z, top, Matrix.Translation((o[0], o[1], 0)) @ Rz(a), int(o[0] + o[1]), cap=False)
    for x, y in statue: S.slabs(P, [(16 * x, 16 * y, 16 * x + 16, 16 * y + 16)], 16.0 * STAT[ROOM])      # floor under a statue
    for x, y in flat: S.slabs(P, [(16 * x, 16 * y, 16 * x + 16, 16 * y + 16)], 0.0)
    for e in D["exits"]:                                 # floor of the gateways in the drawn walls
        if e["side"] in "NW" and not e["stairs"]:
            q = e["cells"]; a, b, c, d = 16 * q[0][0], 16 * q[0][1], 16 * q[-1][0] + 16, 16 * q[-1][1] + 16; S.slabs(P, [(a, b - 28, c, b) if e["side"] == "N" else (a - 28, b, a, d)], float(e["z"]))
    pit = {c for c in H if FT[c] == 0x10}
    for a, b, c, d in rects(pit): S.spikes(P, 16 * a, 16 * b, 16 * c, 16 * d, 14.0)
    if ROOM == 6: S.slabs(P, [(16 * a, 16 * b, 16 * c, 16 * d) for a, b, c, d in rects({c for c in low if FT[c] != 7})], 0.0)
    if ROOM in STAIRS: x, y = STAIRS[ROOM]; S.stairs(P, 16 * x, 16 * y, 5, 16, 32, 32.0, "E"); S.slabs(P, [(16 * x, 16 * y, 16 * x + 80, 16 * y + 32)], 32.0)
    if ROOM in HEAD:
        # Keep the landing level. Descend inside the two lowered exit cells,
        # towards the camera, with the same bound logs as the stairs up.
        x, y = HEAD[ROOM]
        left, back = 16 * (x + 1), 16 * y
        z = 16.0 * H[(x + 1, y)]
        for k in range(4):
            line = -back - 4 - 8 * k
            mid = z + 10 - 4 * k
            S.log(P, (left, line, mid), (left + 16, line, mid), 3.9)
            for off in (2, 14): S.strap(P, (left + off, line, mid), (1, 0, 0), 3.9)
    if ROOM in (5, 15): S.channels(P, [(232, 232, 376, 488), (264, 264, 344, 456), (296, 296, 312, 424)], 32.0 if ROOM == 5 else 16.0 * H[(16, 20)]); balcony(P)
    for h in sorted({H[c] for c in wood}):
        L = {c for c in wood if H[c] == h}; z = 16.0 * h
        if ROOM in DECK:
            S.deck(P, L, z, "x" if (h + ROOM) % 2 else "y", ROOM + h, 5.0, 8.0); q = rects(L)
            for a, b, c, d in q[:9]: y = -8 * (b + d); S.log(P, (16 * a - 4, y, z - 5), (16 * c + 4, y, z - 5), 2.4, S.logdark(P), 10); P.tube([V3((8 * (a + c), y, z - 6)), V3((8 * (a + c) + rng.uniform(-30, 30), y + rng.uniform(-30, 30), DEEP))], 1.5, S.logdark(P), 7, vlen=32)
        elif ROOM in WAY:
            for q in rects(L): way(P, q, z)
        else:
            for a, b, c, d in rects(L): zf = 16.0 * min([H[q] for x in range(a - 1, c + 1) for y in range(b - 1, d + 1) for q in [(x, y)] if q in H and H[q] < h] + [h - 1 if h else 0]); zf = 32.0 if ROOM in (1, 6) else 16.0 if ROOM == 2 else zf; S.platform(P, 16 * a, 16 * b, 16 * c, 16 * d, zf, z, "x" if c - a >= d - b else "y")
    if ROOM == 12: x = 9 * 16 + 8; S.log(P, (x - 7, -11 * 16, 17), (x - 7, -9 * 16 - 8, 49), 1.6, S.logdark(P), 9); S.log(P, (x + 7, -11 * 16, 17), (x + 7, -9 * 16 - 8, 49), 1.6, S.logdark(P), 9); [S.log(P, (x - 7, -176 + 7 * k, 21 + 7 * k), (x + 7, -176 + 7 * k, 21 + 7 * k), 1.2, S.logwood(P), 8) for k in range(4)]
    if ROOM == 2:
        for a, b, c, d, z0, z1 in ((10, 18, 17, 21, 64, 96), (10, 21, 17, 24, 64, 80)): S.platform(P, 16 * a, 16 * b, 16 * c, 16 * d, z0, z1, "x")
        S.carpet(P, 180, 268, [(18 * 16 + 1, 96), (336.6, 96), (336.6, 80), (384.6, 80), (384.6, 64), (424, 64)], [(202, 310, 6), (240, 318, 5.5), (196, 358, 5), (224, 366, 6), (252, 352, 5), (210, 404, 6)])
    if ROOM == 28:                                        # two piers beside the demon stand a cell before the wall
        for x in (9, 24): M = Matrix.Translation((0, -128, 0)); [S.post(P, 16 * x + d, 48, 128, M, mid=(64, 96)) for d in (8, 24)]; P.box(16 * x + 1, 16 * x + 31, 112.5 - 239, -111.5, 48, 127, .5, S.deep(P), "z", 32) if False else P.box(16 * x + 1, 16 * x + 31, -126, -111.5, 48, 127, .5, S.logdark(P), "z", 32)
        way(P, (15, 11, 20, 30), 31.0); S.slabs(P, [(240, 480, 320, 560)], 0.0); S.platform(P, 240, 480, 320, 496, 0, 15.5, "x"); S.platform(P, 240, 160, 320, 176, 32, 47.5, "x")
        S.carpet(P, 246, 314, [(113, 64), (160.6, 64), (160.6, 48), (176.6, 48), (176.6, 32), (480.6, 32), (480.6, 16), (496.6, 16), (496.6, 0), (559, 0)], [(262, 130, 6), (290, 142, 5.5), (300, 122, 5), (264, 210, 6), (296, 236, 5), (270, 262, 5.5), (300, 300, 6), (262, 330, 5), (286, 372, 6), (268, 420, 5.5), (300, 446, 5), (262, 520, 6), (288, 534, 5)])
    decor(P, stone); save(P)
def way(P, q, z):
    """footbridge over cells q: planks across the short side, nailed edge beams along the long one"""
    a, b, c, d = [16 * v for v in q]; W, L = c - a, d - b
    if W >= L: S.walkway(P, a, b, c, d, z, brace=22.0 if ROOM == 13 else 0)
    else:
        Q = Piece("w", int(a + b)); Q.names, Q.mats = P.names, P.mats; S.walkway(Q, 0, 0, L, W, z, brace=22.0 if ROOM == 13 else 0); M = Matrix.Translation((a, -b, 0)) @ Rz(-math.pi / 2); o = len(P.v); P.v += [tuple(M @ V3(v) + V3((W, 0, 0))) for v in Q.v]; P.f += [tuple(i + o for i in f) for f in Q.f]; P.uv += Q.uv; P.s += Q.s
def balcony(P):              # upper walkway of the great hall (5 / 15), only seen from below
    z = 128.0; way(P, (12, 12, 14, 32), z); way(P, (14, 12, 34, 14), z)
def decor(P, stone):
    """cracks and splinters as drawn: dark broken places in the slabs, now and then a splinter of wood"""
    dk = S.joint(P); L = sorted(c for c in stone if X0 < c[0] < X1 - 1 and Y0 < c[1] < Y1 - 1)
    for k in range(len(L) // 24):
        x, y = L[int(rng.integers(len(L)))]; z = 16.0 * H[(x, y)] + .12; cx, cy = 16 * x + rng.uniform(3, 13), -16 * y - rng.uniform(3, 13)
        for _ in range(5): a = rng.uniform(0, tau); r = rng.uniform(1.5, 4.5); w = rng.uniform(.35, .9); d = V3((math.cos(a), math.sin(a), 0)); n = V3((-d.y, d.x, 0)); c = V3((cx, cy, z)) + d * rng.uniform(-1, 1); P.face([c - n * w, c + d * r, c + n * w, c - d * r * .6], [(0, 0), (.2, 0), (.2, .2), (0, .2)], dk)
    if ROOM in (3, 4, 6, 8, 9, 10, 16, 17, 18, 20, 25, 27, 30):
        for k in range(max(2, len(L) // 34)): x, y = L[int(rng.integers(len(L)))]; z = 16.0 * H[(x, y)] + .6; a = rng.uniform(0, tau); c = V3((16 * x + 8, -16 * y - 8, z)); d = V3((math.cos(a), math.sin(a), .1)) * rng.uniform(3, 4.5); P.tube([c - d, c + V3((0, 0, .3)), c + d], [.35, .75, .2], S.logwood(P), 6, vlen=32)
STAT = {5: 2, 15: 2, 2: 4, 28: 3}; PROPS = {5: {"on": [(12, 14), (12, 19), (12, 24), (12, 29)]}, 15: {"on": [(12, 14), (12, 19), (12, 24), (12, 29)]}, 2: {"on": [(7, 18), (20, 18)]}, 28: {"on": [(8, 7), (9, 7), (10, 7), (11, 7), (23, 7), (24, 7), (25, 7), (26, 7), (14, 10), (20, 10)], "low": [(8, 21), (26, 21), (8, 30), (26, 30)]}}

# ---- waterfall shrine ---------------------------------------------------------------------------------------------------------------------------------------------------
# room 175 is bent: two more walls (W2, N2), and the first two are shorter: name -> side, first cell of the wall (x, y), cells
BENT = {175: {"W": ("W", 4, 28, 15), "N": ("N", 4, 28, 11), "W2": ("W", 15, 6, 22), "N2": ("N", 15, 6, 10)}}.get(ROOM, {})
def cave_wall(name):
    side = name[0]; P = Piece("Dun%d_Wall%s" % (ROOM, name), ROOM + ord(side) + len(name)); M, T = SIDE[side]; n = NX if side in "NS" else NY
    if name in BENT:
        _, x, y, n = BENT[name]; M, T = (Matrix.Translation((16 * x, -16 * y, 0)), lambda t: t) if side == "N" else (Matrix.Translation((16 * x, -16 * (y + n), 0)) @ Rz(math.pi / 2), lambda t: 16 * n - t)
    L = 16 * n; marks = []; holes = []; z0 = min(16 * h for h in H.values()) - 8; top = TOP if side in "NW" else min(TOP, max(16 * h for h in H.values()) + 72); D_ = [] if len(name) > 1 or ROOM == 180 and side == "W" else doors(side)
    if ROOM == 180 and side == "W": D_ = [q for q in doors(side) if q[2]["to"] == 179]
    if ROOM == 175 and name == "W": D_ = [(m - 16 * 22, z, e) for m, z, e in doors(side)]
    for m, z, e in D_: holes.append((T(m) - 17, T(m) + 17, z - 40 if z - 40 < z0 + 8 else z - 2, z + 45))
    lights = [(t, z) for s, t, z in CANDLES.get(ROOM, []) if s == name]
    for t, z in lights: holes.append((T(t) - 6, T(t) + 6, z - 3, z + 13))
    C.boulders(P, 0, L, z0, top, M, ROOM * 5 + ord(side), holes)
    for m, z, e in D_: C.mouth(P, T(m), z, M=M, seed=int(m) % 7 + 1)
    for t, z in lights: P.face([M @ V3(p) for p in ((T(t) - 7, 1.5, z - 4), (T(t) + 7, 1.5, z - 4), (T(t) + 7, 1.5, z + 14), (T(t) - 7, 1.5, z + 14))], [(0, 0), (1, 0), (1, 1), (0, 1)], C.void(P)); marks.append(("Candle", C.candle(P, T(t), z, M), 3.4))
    save(P, marks)
CANDLES = {175: [("W2", 16 * t + 8, 58) for t in (13, 21)], 177: [("W", 32, 74)] + [("N", 48 * k + 40, 74) for k in range(8)], 178: [("W", 184, 62)], 182: [("N", 60, 128), ("N", 120, 128), ("W", 60, 128), ("W", 120, 128)]}
if ROOM == 177: H.update({(x, 1): 1 for x in range(1, 29)}); KIND.update({(x, 1): "s" for x in range(1, 29)}); FT.update({(x, 1): 0 for x in range(1, 29)})      # the row of the statues before the wall
# Prospero's pools extend to the two descending side paths. The blocked
# cells between them and the island also include the parts hidden by the steps.
if ROOM == 180:
    for x, y, h, blocked, tile, kind in D["cells"]:
        if blocked and h == 0: KIND[x, y] = "b"
GOLD = {tuple(q) for q in D.get("gold", [])}; WET = {174: 0, 175: 0, 180: 0}       # edges with the bright line of the drawing (key gold, measured): [x, y, side]; here a paler kerb
LAKE = {(x, y) for x in range(X0, X1) for y in range(28 if ROOM == 175 else Y0, Y1) if (x, y) not in H and not (ROOM == 175 and y == 28 and x < 9)} if ROOM in (174, 175) else set()      # water that is no cell of the map
if ROOM == 175: [H.pop((x, 5), None) for x in range(12, 26)]      # the shut row behind the north wall lay there as a loose strip
BRIDGES = {174: [(10, 24, 12, 26)], 175: [(12, 39, 15, 41), (19, 24, 21, 28)]}      # the wooden footbridges of the drawing: in the map they are floor like any other
for a_, b_, c_, d_ in BRIDGES.get(ROOM, []): KIND.update({(x, y): "w" for x in range(a_, c_) for y in range(b_, d_)})
PILLARS = {181: [(24, 24, 8, 8), (72, 24, 8, 8), (128, 24, 16, 8), (184, 24, 8, 8), (232, 24, 8, 8), (24, 72, 8, 8), (24, 128, 8, 16), (24, 184, 8, 8), (24, 232, 8, 8), (72, 232, 8, 8), (128, 232, 16, 8), (184, 232, 8, 8), (232, 232, 8, 8)]}      # read on the original: middle, half sizes; tops at 32, feet in the dark
def gold_edge(M, i):      # field i of an edge: which cell lies behind it, and to which side it drops
    p = M @ V3((16 * i + 8, 8, 0)); q = M.to_3x3() @ V3((0, -1, 0)); return (int(p.x // 16), int(-p.y // 16), "E" if q.x > .5 else "W" if q.x < -.5 else "N" if q.y > .5 else "S") in GOLD
def inner(M, n, end, L):      # does the edge turn round an inner corner at this end: the ground goes on both straight ahead and beside that
    R = M.to_3x3(); t = M @ V3((n + 8 if end else -8, 0, 0)); o = R @ V3((0, 8, 0)); cell = lambda p: (int(p.x // 16), int(-p.y // 16)); return cell(t + o) in L and cell(t - o) in L
def cave_floor():
    P = Piece("Dun%d_Floor" % ROOM, ROOM); wet = {c for c in H if KIND[c] == "b" and H[c] == WET.get(ROOM, -1)}; pit = {c for c in H if FT[c] == 7}; solid = set(H) - wet - pit; bridge = {c for c in solid if KIND[c] == "w"}; solid -= bridge
    for h in sorted({H[c] for c in solid}):
        L = {c for c in solid if H[c] == h}; C.sheet(P, [(16 * a, 16 * b, 16 * c, 16 * d) for a, b, c, d in rects(L)], 16.0 * h)
        def f(c, q):
            if q in solid and H[q] == h or WALLED(q) and q not in H: return None
            if ROOM == 180 and q in ((25, 17), (25, 18)) and c[0] == 24: return None            # the way into the block
            if q in wet or q in LAKE: return -26.0
            if q in bridge: return 16.0 * h - 22
            if not (X0 <= c[0] < X1 and Y0 <= c[1] < Y1): return None
            return DEEP if q in pit or q not in H else 16.0 * H[q] if H[q] < h else None
        for o, a, n, z in edges(L, f):
            M = Matrix.Translation((o[0], o[1], 0)) @ Rz(a)
            C.stone_face(P, M, n, max(z, 16 * min(H.values()) - 30.0), 16.0 * h, C.along(o, a)); C.rim_drawn(P, M, n, 16.0 * h, lambda i: gold_edge(M, i), *(C.CURB if inner(M, n, k_, L) else 0.0 for k_ in (0, 1)))
    if wet or ROOM in WET:
        s = own(P, "flow_cave", lambda: G.material("flow_cave", G.Paint(4, 4, (10, 40, 90), 16, .06, 99).c, .1)); W = wet | {q for c in bridge for q in [c]}
        W |= {(x, y) for x in range(X0, X1) for y in range(Y0, Y1) if (x, y) not in H and any((x + a, y + b) in wet for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2))}
        W |= LAKE | {q for q in ((x, y) for x in (15, 16, 17, 18) for y in (24, 25, 26, 27)) if ROOM == 175 and q not in H}
        for x, y in W: a, b = 16 * x, -16 * y - 16; P.face([V3((a, b, -11)), V3((a + 16, b, -11)), V3((a + 16, b + 16, -11)), V3((a, b + 16, -11))], [(0, 0), (1, 0), (1, 1), (0, 1)], s)
    if ROOM == 180: M = Matrix.Translation((416, -304, 0)) @ Rz(math.pi / 2); C.mouth(P, 16, 0, M=M, seed=3); P.face([M @ V3(q) for q in ((0, 1.5, 40), (32, 1.5, 40), (32, 1.5, 64), (0, 1.5, 64))], [(0, 0), (.5, 0), (.5, .4), (0, .4)], C.block_mat(P)); C.sheet(P, [(400, 272, 416, 304)], 64.0)
    for a, b, c, d in rects(bridge): C.plank_bridge(P, 16 * a, 16 * b, 16 * c, 16 * d, 16.0 * H[(a, b)], "x" if any((a - 1, y) in solid for y in range(b, d)) and any((c, y) in solid for y in range(b, d)) else "y")
    for e in D["exits"]:
        q = e["cells"]; z = float(e["z"]); a, b, c, d = 16 * q[0][0], 16 * q[0][1], 16 * q[-1][0] + 16, 16 * q[-1][1] + 16
        if not e["stairs"]: C.sheet(P, [{"N": (a, b - 28, c, b), "W": (a - 28, b, a, d), "E": (16 * X1, b, 16 * X1 + 40, d), "S": (a, 16 * Y1, c, 16 * Y1 + 40)}[e["side"]]], z)
    for k, (x, y, w, h) in enumerate(PILLARS.get(ROOM, [])):
        for sd, (ax, ay), n, an in (("S", (x - w, -y - h), 2 * w, 0), ("E", (x + w, -y - h), 2 * h, math.pi / 2), ("N", (x + w, -y + h), 2 * w, math.pi), ("W", (x - w, -y + h), 2 * h, -math.pi / 2)):
            M = Matrix.Translation((ax, ay, 0)) @ Rz(an); C.stone_face(P, M, n, -120.0, 32.0, (k * 137 + "SENW".index(sd) * 53) % 997); C.rim_drawn(P, M, n, 32.0, lambda i: False)
        C.sheet(P, [(x - w, y - h, x + w, y + h)], 32.0)
    L = sorted(c for c in solid if X0 < c[0] < X1 - 1 and Y0 < c[1] < Y1 - 1)
    for k in range(len(L) // 26):
        x, y = L[int(rng.integers(len(L)))]; Q = Piece("s", k); Q.names, Q.mats = P.names, P.mats; C.scree(Q, int(rng.integers(5, 12)), rng.uniform(4, 8), k + ROOM); o = len(P.v); P.v += [(v[0] + 16 * x + 8, v[1] - 16 * y - 8, v[2] + 16 * H[(x, y)]) for v in Q.v]; P.f += [tuple(i + o for i in f) for f in Q.f]; P.uv += Q.uv; P.s += Q.s
    save(P)

# ---- King Nole's cave (144 .. 163) ---------------------------------------------------------------------------------------------------------------------------------------
GROOVE = {(163, "W"): [632], (159, "W"): [624]}
RIVER_IN = {165: [("S", 13, 14)], 167: [("S", 10, 11)]}                                       # where the river comes in; ways out are in the map
RIVER = {163: ((18, 22), (0, -1)), 165: ((13, 12), (0, -1)), 167: ((25, 9), (1, 0)), 168: ((25, 9), (1, 0)), 169: ((25, 9), (1, 0)), 159: ((12, 38), (0, 1))}
RED = {171: [(5, 15, 7, 20), (5, 11, 7, 15), (3, 7, 5, 9), (5, 5, 7, 7), (5, 9, 7, 11), (7, 7, 9, 9)]}
def red_tile(P, ring):
    def make():
        n = 64; Y, X = np.mgrid[0:n, 0:n] / (n - 1.0); e = np.minimum(np.minimum(X, 1 - X), np.minimum(Y, 1 - Y)); r = np.hypot(X - .5, Y - .5); q = np.maximum(np.abs(X - .5), np.abs(Y - .5)); c = np.zeros((n, n, 3)); c[:] = (168, 10, 30) if ring else (112, 8, 16)
        lay_ = lambda w, col: c.__setitem__(slice(None), c * (1 - w[..., None]) + np.array(col) * w[..., None]); soft = lambda d, w: np.clip(.5 + d / w, 0, 1)
        if ring: lay_(soft(.20 - r, .03), (96, 4, 14)); lay_(soft(.055 - np.abs(r - .25), .03), (246, 206, 212))
        else: lay_(soft(.035 - np.abs(q - .27), .03), (64, 12, 8)); lay_(soft(.09 - q, .03), (64, 12, 8))
        lay_(soft(.045 - e, .03), (222, 22, 70)); return G.material("nole_red_ring" if ring else "nole_red", c[::-1], .85)
    return own(P, "nole_red_ring" if ring else "nole_red", make)
CARPET = {163: [(12, 14.4, 15, 21.8, 64), (12, 22.1, 15, 22.9, 48), (12, 23.1, 15, 23.9, 32), (12, 24.1, 15, 26.9, 16)], 165: [(7, 5.4, 10, 10.6, 64), (7, 17.4, 10, 21.6, 64)]}
def falling(P, x, y, z, W, H, turn, seed=3):         # a waterfall of the shrine kit, set into this piece
    Q = Piece("w", seed); Q.names, Q.mats = P.names, P.mats; C.waterfall(Q, W, H, seed); M = Matrix.Translation((x, -y, z)) @ Rz(math.radians(turn)); o = len(P.v); P.v += [tuple(M @ V3(v)) for v in Q.v]; P.f += [tuple(i + o for i in f) for f in Q.f]; P.uv += Q.uv; P.s += Q.s
def nole_wall(k, name):
    side, line, a, b, top, c0, c1 = D["runs"][k]; P = Piece("Dun%d_Wall%s" % (ROOM, name), ROOM + ord(side) + k); L = 16 * (b - a); g = np.random.default_rng(ROOM * 7 + ord(side) + 31 * k); X, Y = 16 * line, -16 * line
    M, T = {"N": (Matrix.Translation((16 * a, Y, 0)), lambda t: t), "S": (Matrix.Translation((16 * b, Y, 0)) @ Rz(math.pi), lambda t: L - t), "W": (Matrix.Translation((X, -16 * b, 0)) @ Rz(math.pi / 2), lambda t: L - t), "E": (Matrix.Translation((X, -16 * a, 0)) @ Rz(-math.pi / 2), lambda t: t)}[side]
    ends = [n for n, v in zip("ab" if side in "NE" else "ba", (c0, c1)) if v]; cell = lambda t: (int(a + t // 16), line - (side == "S")) if side in "NS" else (line - (side == "E"), int(a + t // 16)); feet = [H.get(cell(16 * i + 8)) for i in range(b - a)]; low = 16 * min(h for h in H.values()); z0 = min([16 * h for h in feet if h is not None] + [top]) - (70 if ROOM == 172 else 6); D_ = []
    for e in D["exits"]:
        q = [c for c in e["cells"] if any(cell(16 * i + 8) == tuple(c) for i in range(b - a))]
        if e["side"] == side and q: u = [c[0] if side in "NS" else c[1] for c in q]; D_.append((T(8 * (min(u) + max(u)) + 8 - 16 * a), e["z"]) + ((1.42,) if KIND[tuple(q[0])] == "b" else ()))
    D_ += [(T(8 * (p + q) + 8 - 16 * a), 0, 1.42) for sd, p, q in RIVER_IN.get(ROOM, []) if sd == side and a <= p < b]
    K.wall(P, L, z0, top, M, u0={"N": 0, "W": 41, "S": 77, "E": 19}[side] + ROOM * 13 + 16 * a, holes=D_, close=ends, grooves=[(T(y - 16 * a), 17) for y in GROOVE.get((ROOM, side), []) if 16 * a <= y < 16 * b]); [K.mouth(P, d[0], d[1], M, g, size=(d + (1.0,))[2]) for d in D_]
    if ROOM == 149 and side == "W" and a <= 13 < b: K.tablet(P, M, T(16 * 13.5 - 16 * a), 90)
    for i, h in enumerate(feet):                         # lumps and moss at the foot, on the height of the floor there
        if h is None or FT.get(cell(16 * i + 8)) == 7 or KIND.get(cell(16 * i + 8)) == "b": continue
        for _ in range(int(g.integers(1, 4))):
            x = T(16 * i + g.uniform(1, 15))
            if all(abs(x - q[0]) > 19 for q in D_): r = g.uniform(1.0, 4.2); p = M @ V3((x, -g.uniform(6.0, 9.5) + r * .3, 16 * h)); K.rubble(P, p.x, p.y, p.z, r, g, g.random() < .42)
    save(P)
def nole_walls():
    seen = {}
    for k, r in sorted(enumerate(D["runs"]), key=lambda q: q[1][2] - q[1][3]): seen[r[0]] = seen.get(r[0], 0) + 1; nole_wall(k, r[0] + (str(seen[r[0]]) if seen[r[0]] > 1 else ""))
def nole_floor():
    BODY = 16.0 * min(H.values()) - 190.0
    P = Piece("Dun%d_Floor" % ROOM, ROOM); pit = {c for c in H if FT[c] == 7}; wet = {c for c in H if KIND[c] == "b"}; solid = set(H) - pit - wet; TOPS = {"s": K.floor_mat, "e": K.earth_mat, "p": K.pave_mat}
    for h in sorted({H[c] for c in solid}):
        for kd in "sep":
            L = {c for c in solid if H[c] == h and KIND[c] == kd}
            if not L: continue
            if kd == "p": K.bank_floor(P, L, 16.0 * h)
            else: C.sheet(P, [(16 * a, 16 * b, 16 * c, 16 * d) for a, b, c, d in rects(L)], 16.0 * h, TOPS[kd](P), 128.0)
            def f(c, q):
                if q not in H: return BODY                                        # outside there is a wall, but it fades before the camera: the floor has a body of rock that goes down into the dark (user 2026-12-24: 'muesste seitlich schon geschlossen sein, der Boden sieht sonst komisch aus')
                if q in solid and H[q] == h: return None
                if q in wet: return -26.0
                return DEEP if q in pit else 16.0 * H[q] if H[q] < h else None
            for o, a, n, z in edges(L, f):
                M = Matrix.Translation((o[0], o[1], 0)) @ Rz(a); C.block_mat = K.wall_mat if kd == "e" or math.sin(a) > .5 or math.cos(a) < -.5 else K.block_mat      # towards the light pale rock, the other sides red brown like the walls
                C.stone_face(P, M, n, max(z, 16 * min(H.values()) - 30.0) if z not in (DEEP, BODY) else z, 16.0 * h, C.along(o, a)); K.lip(P, M @ V3((0, 0, 0)), M @ V3((n, 0, 0)), 16.0 * h, rng, TOPS[kd](P) if kd != "p" else K.pave_mat(P, True))
    for e in D["exits"]:
        q = e["cells"]; z = float(e["z"]); a, b, c, d = 16 * q[0][0], 16 * q[0][1], 16 * q[-1][0] + 16, 16 * q[-1][1] + 16; kd = KIND[tuple(q[0])]
        if e["stairs"]: continue
        r = {"N": (a, b - 30, c, b), "W": (a - 30, b, a, d), "E": (c, b, c + 30, d), "S": (a, d, c, d + 30)}[e["side"]]
        if kd == "b": r = (r[0] - 6, r[1], r[2] + 6, r[3]) if e["side"] in "NS" else (r[0], r[1] - 6, r[2], r[3] + 6)
        C.sheet(P, [r], z - .04 if kd != "b" else 2.2, TOPS[kd](P) if kd != "b" else own(P, "nole_dark", lambda: G.material("nole_dark", np.full((8, 8, 3), (7., 6, 6)), 1.0)), 128.0)
        if kd != "b":                                    # the ledge before the door is rock too
            C.block_mat = K.wall_mat
            for (xa, ya), (xb, yb) in (((r[0], r[3]), (r[2], r[3])), ((r[2], r[3]), (r[2], r[1])), ((r[2], r[1]), (r[0], r[1])), ((r[0], r[1]), (r[0], r[3]))): C.stone_face(P, Matrix.Translation((xa, -ya, 0)) @ Rz(math.atan2(-(yb - ya), xb - xa)), math.hypot(xb - xa, yb - ya), BODY, z - .1, 0)
    if wet: K.river(P, wet, 2.0, RIVER[ROOM])
    if ROOM == 159: K.river(P, pit, -34.0, RIVER[159]); falling(P, 203, 624, -34, 28, 188, 90)
    if ROOM == 163: falling(P, 171, 632, 2, 28, 122, 90)
    for x0_, y0_, x1_, y1_ in RED.get(ROOM, []):      # red carpet of single tiles, pale rings on every second one (171, as drawn; user 2027-01-01)
        for x in range(x0_, x1_):
            for y in range(y0_, y1_): P.face([V3((16 * x + i, -16 * y - j, 16.0 * H[(x, y)] + .7)) for i, j in ((0, 16), (16, 16), (16, 0), (0, 0))], [(0, 0), (1, 0), (1, 1), (0, 1)], red_tile(P, (x + y) % 2 == (1 if y > 10 else 0 if x < 5 or x > 6 or y > 8 else 1)))
    for r in CARPET.get(ROOM, []): K.carpet(P, 16 * r[0] + 2, 16 * r[1], 16 * r[2] - 2, 16 * r[3], r[4])
    L = sorted(c for c in solid if X0 < c[0] < X1 - 1 and Y0 < c[1] < Y1 - 1 and not any(r[0] <= c[0] < r[2] and r[1] - 1 < c[1] < r[3] for r in CARPET.get(ROOM, [])))
    wide = [c for c in L if KIND[c] == "p" and all((c[0] + a, c[1] + b) in H and KIND[(c[0] + a, c[1] + b)] == "p" for a in (-1, 0, 1) for b in (-1, 0, 1))]; done = []
    for c in [wide[i] for i in rng.permutation(len(wide))]:       # pale stones on the bank, as drawn
        if all(math.hypot(c[0] - q[0], c[1] - q[1]) > 2.6 for q in done): done.append(c); K.pale_stones(P, 16 * c[0] + 8, -16 * c[1] - 8, 16 * H[c], rng, len(done) % 3 == 1)
    L = [c for c in L if KIND[c] != "p"]
    for k in range(len(L) // (22 if ROOM not in NOLE_WET else 9)): x, y = L[int(rng.integers(len(L)))]; [K.rubble(P, 16 * x + rng.uniform(2, 14), -16 * y - rng.uniform(2, 14), 16 * H[(x, y)], rng.uniform(.7, 2.0 if ROOM not in NOLE_WET else 3.4), rng, rng.random() < .2) for _ in range(int(rng.integers(1, 4)))]      # the pebbles of the drawing
    if ROOM == 165: S.spikes(P, 80, 176, 192, 272, 48.1)
    save(P)
NOLE_WET = (163, 165, 167, 168, 169)

if D.get("area"):            # an area with files of its own (lib/areas/__init__.py)
    import importlib.util; q_ = importlib.util.spec_from_file_location("area_" + D["area"], os.path.join(HERE, "areas", D["area"] + ".py")); m_ = importlib.util.module_from_spec(q_); q_.loader.exec_module(m_); m_.build(globals())
elif SW and os.environ.get("ONLY") == "Floor": swamp_floor()
elif SW:
    swamp_floor()
    if D["walls"]: drawn("N"); drawn("W")
    elif ROOM == 11: [cave_wall(s) for s in "NWSE"]
    if ROOM != 11: ours("S"); ours("E")
elif D["style"] == "nole":      # King Nole's cave: own walls (lib/nolekit.py), the rest of the kit in its stone
    C.floor_mat = K.floor_mat; C.edge_mat = K.edge_mat; C.boulder_mat = K.edge_mat; nole_floor(); nole_walls()
else: cave_floor(); [cave_wall(s) for s in list("NWSE") + [q for q in BENT if len(q) > 1]]
