"""Area 'mir' (Mir Tower) in Blender: build(g) is called by recipes/dungeon_rooms.py, g = its names.  Reads runs, decor, litter, wood, basins .. of the room file (lib/areas/mir.py), kit: lib/mirkit.py.
Outer walls are pieces of their own (they fade before the camera), everything inside the room belongs to the floor."""
import math
import mirkit as K
from mathutils import Matrix
def build(g):
    D, ROOM, Piece, Rz, save, rects, V3 = (g[k] for k in ("D", "ROOM", "Piece", "Rz", "save", "rects", "V3")); X0, Y0, NX, NY = D["box"][:4]; X1, Y1 = X0 + NX, Y0 + NY; T_ = Matrix.Translation
    H = {(c[0], c[1]): 16.0 * c[2] for c in D["cells"] if c[5] not in "xv"}; KIND = {(c[0], c[1]): c[5] for c in D["cells"] if c[5] not in "xv"}; FT = {(c[0], c[1]): c[4] for c in D["cells"]}; [(H.__setitem__((x, y), 16.0 * h), KIND.__setitem__((x, y), k)) for x, y, h, k in D["draw"]]; low = min(H.values()); DEEP = low - 112.0
    INSIDE = lambda k: X0 <= k[0] < X1 and Y0 <= k[1] < Y1
    # where a wall stands there is no edge of the floor
    WALL = {}
    for side, line, a, b, lo, top, arched in D["runs"]:
        for c in range(a, b): WALL[(side, line, c)] = top
    BAS = {}
    for a, b, c, d in D["basins"]:
        cells = [(x, y) for x in range(a, c) for y in range(b, d) if (x, y) not in H]; near = [H[q] for x, y in cells for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if q in H and KIND[q] != "w"]
        for q in cells: BAS[q] = min(BAS.get(q, 1e9), min(near + [low + 16]) - 16.0)
    # wood: tables on the floor below them
    wood = {}; under = {}
    for a, b, c, d in D["wood"]:
        S = [(x, y) for x in range(a, c) for y in range(b, d) if (x, y) in H]
        if not S: continue
        ring = [H[q] for x, y in S for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if q in H and KIND[q] != "w" and H[q] < max(H[s] for s in S)]; void = [q for x, y in S for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if q not in H and q not in BAS and INSIDE(q)]
        base = min(ring) if ring else low
        if ROOM in (776, 763) and void: base = None
        for q in S: under[q] = base
        for h in sorted({H[q] for q in S}):
            L = [q for q in S if H[q] == h]; x, y = [q[0] for q in L], [q[1] for q in L]; wood[(min(x), min(y), max(x) + 1, max(y) + 1)] = (h, base if base is not None else DEEP + 60, "x" if c - a < d - b or (max(x) - min(x)) > (max(y) - min(y)) else "y")
    F = Piece("Dun%d_Floor" % ROOM, ROOM); K.DARK[0] = low - 34.0
    ground = {}                                                                  # height of what lies on the ground at a cell
    for q in H: ground[q] = under[q] if KIND[q] == "w" else H[q]
    ground = {q: h for q, h in ground.items() if h is not None}; ground.update(BAS); ways = {tuple(c): e for e in D["exits"] for c in e["cells"] if e["stairs"] < 0}
    for kd in ("s", "b", "g", "p", "B"):
        for h in sorted(set(ground.values())):
            L = {q for q, z in ground.items() if z == h and ({"w": "s"}.get(KIND.get(q), KIND.get(q)) if q not in BAS else "B") == kd and INSIDE(q) and not (kd == "p")}
            if not L: continue
            if kd == "s": K.floor(F, rects(L), h)
            else: [K.flat(F, 16 * a, 16 * b, 16 * c, 16 * d, h, K.small_mat(F, 1 if kd == "B" else 0) if kd != "b" or ROOM != 775 else K.cobble(F), 32.0) for a, b, c, d in rects(L)]
            if kd == "g":                                                        # grating over a shaft: bars
                for a, b, c, d in rects(L):
                    for i in range((c - a) * 4): F.box(16 * a + 4 * i + 1, 16 * a + 4 * i + 3, -16 * d, -16 * b, h - .5, h + 1.0, .3, K.ring_mat(F), "y", 16)
    def inner(o, line, a, b):                               # openings of what hangs on this face
        return [(K.window_hole if k == "win" else K.niche_hole if k == "niche" else K.vent_hole, t - a if o == "N" else b - t, z if k != "vent" else z - 7) for k, q, ln, t, z in D["decor"] if q == o and ln == line and a <= t <= b and k in ("win", "niche", "vent")]
    # sides of steps and blocks, with the kerb of the floor above
    runs = {}
    for (x, y), z in ground.items():
        if not INSIDE((x, y)): continue
        for side, q, ln, c in (("S", (x, y + 1), y + 1, x), ("E", (x + 1, y), x + 1, y), ("N", (x, y - 1), y, x), ("W", (x - 1, y), x, y)):
            if side in "NW" and WALL.get((side, ln, c), -1) > z: continue
            if side in "SE" and WALL.get((side.replace("S", "N").replace("E", "W"), ln, c)) and False: continue
            zb = ground.get(q) if INSIDE(q) else None
            if zb is None:
                if not INSIDE(q) and side in "SE" and True: zb = z - 14.0 if any(tuple(k) == q for e in D["exits"] for k in e["cells"]) else low - 8 if z > low else z - 8
                else: zb = DEEP
            if zb >= z - .1: continue
            top_kind = KIND.get((x, y), "B"); runs.setdefault((side, ln, z, zb, "b" if top_kind in "bg" else "s" if (x, y) not in BAS else "B", INSIDE(q)), []).append(c)
    for (side, ln, z, zb, kd, ins), L in sorted(runs.items()):
        L.sort(); i = 0
        while i < len(L):
            j = i
            while j + 1 < len(L) and L[j + 1] == L[j] + 1: j += 1
            a, b = 16 * L[i], 16 * L[j] + 16; k = 16 * ln; n = b - a; o, an, ph = {"S": ((a, -k), 0, a), "E": ((k, -b), math.pi / 2, -b), "N": ((b, -k), math.pi, -b), "W": ((k, -a), -math.pi / 2, a)}[side]; M = T_((o[0], o[1], 0)) @ Rz(an); dense = z - zb < 17 or kd == "b" and z - zb < 49 and ROOM != 783
            hole = side in ("N", "W") and any((c, ln - 1) in ways if side == "N" else (ln - 1, c) in ways for c in L[i:j + 1])
            gates = [(8 * (min(q) + max(q)) + 8, e) for e in D["exits"] if not e["stairs"] and e["side"] == {"S": "N", "E": "W"}.get(side) for q in [[c[0] if side == "S" else c[1] for c in e["cells"]]] if e["cells"][0][1 if side == "S" else 0] == ln and a <= 8 * (min(q) + max(q)) + 8 <= b and z > e["z"] + 40]; gates = [(t - a if side == "S" else b - t, e) for t, e in gates]
            K.drop(F, n, zb, z, M, ROOM, dense, ph, not (dense and kd == "s"), [K.door_hole(t, e.get("sill", e["z"])) for t, e in gates] + [f(t, h) for f, t, h in inner({"S": "N", "E": "W"}.get(side), ln, a, b)]); [K.doorway(F, t, float(e.get("sill", e["z"])), M, e["to"], posts=float(e.get("sill", e["z"]) - e["z"])) for t, e in gates]
            if not ins: K.quad(F, 0, n, DEEP, zb, .2, K.dark(F), M)      # nobody looks in under the floor
            if kd == "s" and ins and (z - zb > 24 or {"S": (L[i], ln), "E": (ln, L[i]), "N": (L[i], ln - 1), "W": (ln - 1, L[i])}[side] in BAS): K.kerb(F, n, z, M, L[i], 0 if side in "SN" else 0, 0)
            i = j + 1
    # ways down: a dark opening under the floor on the side he leaves by, a board in the hole
    for e in D["exits"]:
        c = e["cells"]; z = float(e["z"]); a, b, x1, y1 = 16 * c[0][0], 16 * c[0][1], 16 * c[-1][0] + 16, 16 * c[-1][1] + 16
        if e["stairs"] < 0:
            K.steps(F, a, b, x1, y1, z + .5, z - 12, "x" if x1 - a > y1 - b else "y")
            M = T_((a, -b, 0)) if e["side"] == "N" else T_((a, -y1, 0)) @ Rz(math.pi / 2) if e["side"] == "W" else T_((x1, -b, 0)) @ Rz(-math.pi / 2); n = x1 - a if e["side"] == "N" else y1 - b; K.quad(F, 1, n - 1, z + 1, z + 14.5, -.25, K.dark(F), M)
            for m, zz, u in ((T_((a, -b, 0)), z + 16, x1 - a), (T_((a, -y1, 0)) @ Rz(math.pi / 2), z + 16, y1 - b)): F.box(0, u, -.8, 1.4, zz - 1.4, zz + .6, .4, K.kerbstone(F), "x", 32, M=m)
        elif not e["stairs"] and not e.get("pad"):         # the floor of the way through the wall
            r = {"N": (a, b - 32, x1, b), "W": (a - 32, b, a, y1), "E": (16 * X1, b, 16 * X1 + 34, y1), "S": (a, 16 * Y1, x1, 16 * Y1 + 34)}[e["side"]]
            K.flat(F, *r, z - .05, K.cobble(F))
    for (a, b, c, d), (h, base, al) in wood.items(): K.steps(F, 16 * a, 16 * b, 16 * c, 16 * d, h, base, al)
    if D.get("bridge") and ROOM == 753:                    # seven planks over the pit
        a, b, c, d = D["bridge"]; n = (d - b) * 2; z = 16.0 * 3
        for i in range(n): y = -16 * b - 8 * i; F.box(16 * a - 2, 16 * c + 2, y - 7.7, y - .3, z - 2.6, z + .1, .5, K.board(F), "x", 32, off=(i % 4 / 4, i * .37 % 1)); [F.blob((x, y - 4, z + .1), .55, K.blade(F), (1, 1, .5), 6, 3) for x in (16 * a + 1, 16 * c - 1)]
        for x in (16 * a + 3, 16 * c - 3): F.box(x - 1.6, x + 1.6, -16 * d, -16 * b, z - 6, z - 2.7, .4, K.board_dark(F), "y", 32); [F.box(x - 1.5, x + 1.5, y - 1.5, y + 1.5, DEEP + 90, z - 5, .4, K.board_dark(F), "z", 32) for y in (-16 * d + 4,)]
    for l in D["ladders"]: dx, dy = l["dir"]; an = 0 if dy < 0 else math.pi / 2; K.ladder(F, T_((l["x"] - dx * .6, -l["y"] + dy * .6, 0)) @ Rz(an), l["low"], l["top"])
    for x, y in D["pads"]: K.pad(F, 16 * x + 8, -16 * y - 8, H[(x, y)])
    for i, (k, x, y, z) in enumerate(D["litter"]): (K.pebbles if k == "pebbles" else K.skull if k == "skull" else K.bones)(F, x, -y, z, ROOM * 40 + i)
    # what hangs on steps and blocks inside the room; what hangs on an outer wall belongs to that wall
    mine = {}
    for d in D["decor"]:
        k, o, line, t, z = d; r = next((i for i, w in enumerate(D["runs"]) if w[0] == o and w[1] == line and 16 * w[2] <= t <= 16 * w[3]), None); face = o + str(line)
        inner = r is None or any(o == "N" and (int(t // 16), line - 1) in ground and ground[(int(t // 16), line - 1)] >= z or o == "W" and (line - 1, int(t // 16)) in ground and ground[(line - 1, int(t // 16))] >= z for _ in (0,))
        
        mine.setdefault(None if inner else r, []).append(d)
    def hang(P, L, M, X, seed):
        for i, (k, o, line, t, z) in enumerate(L):
            x = X(t)
            if k == "win": K.window(P, x, z, M, seed + i)
            elif k == "niche": K.niche(P, x, z, M)
            elif k == "sign": K.sign(P, x, z, M, seed + i)
            elif k == "emblem": K.emblem(P, x, z, M)
            elif k == "vent": K.vent(P, x, z - 7, M)
    for d in mine.get(None, []):
        o, line = d[1], d[2]; M = T_((0, -16 * line, 0)) if o == "N" else T_((16 * line, 0, 0)) @ Rz(math.pi / 2); X = (lambda t: t) if o == "N" else (lambda t: -t)
        if d[0] == "cap": K.pilaster(F, X(d[3]), ground.get((int(d[3] // 16), line) if o == "N" else (line, int(d[3] // 16)), DEEP), d[4], M)
        else: hang(F, [d], M, X, int(d[3]))
    save(F)
    # outer walls as drawn
    names = {}
    def doors(side, line, a, b): return [(e, [c[0] if side in "NS" else c[1] for c in e["cells"]]) for e in D["exits"] if e["side"] == side and not e["stairs"] and all(a <= (c[0] if side in "NS" else c[1]) < b for c in e["cells"]) and (side in "SE" or e["cells"][0][1 if side == "N" else 0] == line)]
    for i, (side, line, a, b, lo, top, arched) in enumerate(D["runs"]):
        names[side] = names.get(side, 0) + 1; P = Piece("Dun%d_Wall%s%s" % (ROOM, side, names[side] if names[side] > 1 else ""), ROOM + ord(side) + i); L = 16 * (b - a); M, X, ph = (T_((16 * a, -16 * line, 0)), lambda t: t - 16 * a, 16 * a) if side == "N" else (T_((16 * line, -16 * b, 0)) @ Rz(math.pi / 2), lambda t: 16 * b - t, -16 * b)
        dec = mine.get(i, []); cell = lambda c: (c, line) if side == "N" else (line, c); foot = [ground.get(cell(c)) for c in range(a, b)]; caps = sorted((X(d[3]), d[4]) for d in dec if d[0] == "cap"); holes = []
        for d in dec:
            x, z = X(d[3]), d[4]
            if d[0] == "win": holes.append(K.window_hole(x, z))
            elif d[0] == "niche": holes.append(K.niche_hole(x, z))
            elif d[0] == "vent": holes.append(K.vent_hole(x, z - 7))
        D_ = doors(side, line, a, b)
        for e, q in D_: x = X(8 * (min(q) + max(q)) + 8); z = e.get("sill", e["z"]); holes.append(K.door_hole(x, z)); K.doorway(P, x, float(z), M, e["to"], posts=float(z - e["z"]))      # sill: a door high in the wall one only drops in from (775)
        c = 0
        while c < b - a:
            d = c
            while d + 1 < b - a and foot[d + 1] == foot[c]: d += 1
            z0 = foot[c] if foot[c] is not None else DEEP; xa, xb = sorted((X(16 * (a + c)), X(16 * (a + d) + 16))); K.bricks(P, xa, xb, z0, top, M, holes, ph, ROOM); c = d + 1
        for x, z in caps:
            t = x + 16 * a if side == "N" else 16 * b - x; f = foot[min(b - a - 1, int(t // 16) - a)]; zc = max(q[1] for q in caps); K.pilaster(P, x, f if f is not None else DEEP, zc, M)
        if arched and caps: zc = max(z for x, z in caps); K.arches(P, [x for x, z in caps], 0, L, zc, top + 1, M)
        else: K.coping(P, 0, L, top, M)
        hang(P, [d for d in dec if d[0] not in ("cap", "torch")], M, X, i); save(P)
    # south and east wall are ours: calm bricks, one storey above the floor
    hi = max([z for q, z in H.items() if KIND[q] != "b"] + [0])
    for side in "SE":
        P = Piece("Dun%d_Wall%s" % (ROOM, side), ROOM + ord(side)); n = NX if side == "S" else NY; L = 16 * n; M, X, ph = (T_((16 * X1, -16 * Y1, 0)) @ Rz(math.pi), lambda t: 16 * X1 - t, -16 * X1) if side == "S" else (T_((16 * X1, -16 * Y0, 0)) @ Rz(-math.pi / 2), lambda t: t - 16 * Y0, 16 * Y0)
        line = Y1 if side == "S" else X1; a = X0 if side == "S" else Y0; cell = lambda c: (c, Y1 - 1) if side == "S" else (X1 - 1, c); foot = [ground.get(cell(c)) for c in range(a, a + n)]; top = min(D["box"][4], max(hi, low) + 72); holes = []; D_ = doors(side, line, a, a + n)
        for e, q in D_: x = X(8 * (min(q) + max(q)) + 8); top = max(top, e["z"] + 64); holes.append(K.door_hole(x, e["z"])); K.doorway(P, x, float(e["z"]), M, e["to"])
        c = 0
        while c < n:
            d = c
            while d + 1 < n and foot[d + 1] == foot[c]: d += 1
            z0 = foot[c] if foot[c] is not None else low - 40; xa, xb = sorted((X(16 * (a + c)), X(16 * (a + d) + 16))); K.bricks(P, xa, xb, z0, top, M, holes, ph, ROOM); c = d + 1
        for k in range(0, n, 6):                           # pilasters every six cells, not before a door
            x = min(L - 8, 16 * k + 8); f = foot[min(n - 1, int((x + 16 * Y0 if side == "E" else 16 * X1 - x) // 16) - a)]
            if all(abs(x - (h[0] + h[1]) / 2) > 26 for h in holes): K.pilaster(P, x, f if f is not None else low - 40, top - 2, M)
        K.coping(P, 0, L, top, M); save(P)
