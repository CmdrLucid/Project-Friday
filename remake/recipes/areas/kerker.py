"""Area 'kerker' in Blender: build(g) is called by recipes/dungeon_rooms.py, g = its names.  Kit lib/kerkerkit.py, what is where: rooms/dun<N>.json (lib/areas/kerker.py read: runs, decor, items) and the hand made parts below.
Dun<N>_Wall<side><k> = one piece per run (godot/dungeon.gd fades those the camera looks at from behind), Dun<N>_Floor = floor, terraces and what stands on them."""
import math
import numpy as np
import kerkerkit as K
from homeprops import Piece
from mathutils import Matrix, Vector as V3
Rz = lambda a: Matrix.Rotation(a, 4, "Z"); DEEP = -90.0
def place(side, line, a, b):
    """wall space of a run, and t (units along the map) -> x in it"""
    X, Y = 16 * line, -16 * line; L = 16 * (b - a)
    return {"N": (Matrix.Translation((16 * a, Y, 0)), lambda t: t - 16 * a), "S": (Matrix.Translation((16 * b, Y, 0)) @ Rz(math.pi), lambda t: 16 * b - t), "W": (Matrix.Translation((X, -16 * b, 0)) @ Rz(math.pi / 2), lambda t: 16 * b - t), "E": (Matrix.Translation((X, -16 * a, 0)) @ Rz(-math.pi / 2), lambda t: t - 16 * a)}[side] + (L,)

def build(g):
    global ROOM_
    ROOM_ = g["ROOM"]
    D, ROOM, save, rects = g["D"], g["ROOM"], g["save"], g["rects"]; kit = D["kit"]; H = {(c[0], c[1]): c[2] for c in D["cells"]}; KIND = {(c[0], c[1]): c[5] for c in D["cells"]}; FT = {(c[0], c[1]): c[4] for c in D["cells"]}; REG = {tuple(c) for c in D["region"]}; rng = np.random.default_rng(ROOM)
    for x, y, h in D.get("lower", []): H[(x, y)] = h                       # cells under something that stands there
    X0, Y0, NX, NY, TOP = D["box"]; low = 16 * min([H[c] for c in REG] + ([0] if not REG else [])); pit = {c for c in REG if FT[c] == 7}; wet = {c for c in REG if KIND[c] == "b"}; solid = REG - pit - wet; hole_z = D.get("depth", DEEP); water = D.get("water", 14.0)
    st = kit if kit in K.BRICK else "crypt"
    def openings(side, line, a, b, terrace=False):
        """exits of this piece of wall: [(first, last unit along the map, height, exit)]"""
        o = []
        for e in D["exits"]:
            if e["side"] != side or e["stairs"] or e.get("open"): continue
            q = [c[0] if side in "NS" else c[1] for c in e["cells"]]; l = [c[1] if side in "NS" else c[0] for c in e["cells"]][0]
            if (l == line or (side in "NW" and l == line + 1 and (e["cells"][0][0] - (side == "W"), e["cells"][0][1] - (side == "N")) in REG) if side in "NW" else line <= l <= line + (0 if terrace else 3)) and a <= min(q) < b: o.append((16 * min(q), 16 * max(q) + 16, e["z"], e))
        return o
    FACE = {}                                                # every cell wide piece of wall: (side, line, place) -> (foot, crest), outer walls and terraces; for the corners that stand out
    def corner(side, line, a, b):
        """[at x 0, at x L] of a run: (foot, crest) of a corner that stands out there, else None"""
        o = []
        for t, at in ((a, a), (b - 1, b)):                    # its first and its last cell along the map; the wall of the corner stands on the line 'at'
            own = FACE.get((side, line, t)); sd = {("N", 0): "E", ("N", 1): "W", ("S", 0): "E", ("S", 1): "W", ("W", 0): "S", ("W", 1): "N", ("E", 0): "S", ("E", 1): "N"}[(side, int(at == b))]
            q = FACE.get((sd, at, line - 1 if side in "NW" else line)); z = (max(own[0], q[0]), min(own[1], q[1])) if own and q else (0, 0); o.append(z if z[1] - z[0] > 3 else None)
        return o if side in "NE" else o[::-1]
    def inner(side, line, a, b):
        """how far a terrace runs on into the corners that turn inwards: into the wall it meets there, else a black slit stayed (the pit of 81)"""
        t = line if side in "NW" else line - 1; k = {"N": "WE", "S": "WE", "W": "NS", "E": "NS"}[side]; OUTER = {(r[0], r[1]) for r in D["runs"] if r[0] in "SE"}; o = [3.0 if (k[0], a, t) in FACE and (k[0], a) not in OUTER else 0.0, 3.0 if (k[1], b, t) in FACE and (k[1], b) not in OUTER else 0.0]      # not at the open front of the room
        return tuple(o if side in "NE" else o[::-1])
    def stones(P, side, line, a, b):
        """the corner stones at the ends of a run; only the walls N and S set them, the others make room"""
        if side in "WE": return
        for k, z in enumerate(corner(side, line, a, b) if side == "N" else corner(side, line, a, b)[::-1]):
            if not z: continue
            X, sx, sd = (16 * a, 1, "E") if k == 0 else (16 * b, -1, "W"); at = a if k == 0 else b; t = line - 1 if side == "N" else line; n = 0
            step = -1 if side == "N" else 1
            while (sd, at, t + n * step) in FACE and n < 2: n += 1
            K.quoins(P, st, X, -16.0 * line, sx, 1 if side == "N" else -1, 16.0 * (b - a), 16.0 * n, *z)
    def dress(P, side, line, a, b, foots, tops, idx, ends):
        M, T, L = place(side, line, a, b); at = lambda V, x: V[max(0, min(b - a - 1, int((x if side in "NE" else L - x) // 16)))]; foot, crest = (lambda x: at(foots, x)), (lambda x: at(tops, x)); holes = []; marks = []; late = []; typ = side if side in "NW" else None
        for u, v, z, e in openings(side, line, a, b, idx < 0):      # the edge of a pit close before a door is no wall of that door: a second frame stood there (80, 40; user 2026-12-30)
            x0, x1 = sorted((T(u), T(v))); wide = x1 - x0 > 20; h = 46.0 if wide else 40.0; x0, x1 = x0 + 1, x1 - 1; holes.append((x0 - 4.5, x1 + 4.5, z, z + h + 5))
            if side in "NW" and e["cells"][0][side == "N"] != line: continue      # the way begins one cell before this wall (649 -> 650): its doorway stands there, in the front of the terrace; here only the hole
            arch = D.get("arched") and wide and side in "NW" and not e.get("key"); late.append((lambda x0=x0, x1=x1, z=z: (K.portal(P, (x0 + x1) / 2, z, M), K.spandrels(P, st, (x0 + x1) / 2, z, x0 - 4.5, x1 + 4.5, 8.0 * math.ceil((z + 50.5) / 8), M))) if arch else lambda x0=x0, x1=x1, z=z, h=h, e=e: K.doorway(P, x0, x1, z, h, M, e.get("shut", False), 26.0, st))
        for kind, ty, l, t, z, i in D["decor"]:
            if ty != typ or l != line or i != idx or not 16 * a <= t < 16 * b: continue
            x = T(t)
            if any(p - 3 < x < q + 3 and r - 6 < z < s + 4 for p, q, r, s in holes): continue
            if kind == "torch": late.append(lambda x=x, z=z: marks.append(("Fire", K.cup(P, x, z - 3, M), 8.5)))
            elif kind == "bigtorch": late.append(lambda x=x, z=z: marks.append(("Fire", K.torch(P, x, z, M), 11.0)))
            elif kind == "bars": holes.append((x - 13.5, x + 13.5, z - 23, z + 26)); late.append(lambda x=x, z=z: K.window(P, x, z - 20, M, 9.5, 42.0))
            elif kind == "arch": holes.append((x - 19, x + 19, foot(x), foot(x) + 50)); late.append(lambda x=x, z=foot(x): K.portal(P, x, z, M))
            else:
                f = {"frame": (6.6, 7.6, K.frame), "grate": (8, 8, K.grate), "tablet": (15, 10, K.tablet), "sign": (6.6, 7.4, K.sign), "gold": (0, 0, K.trident)}[kind]
                if kind in ("frame", "grate"): holes.append((x - f[0], x + f[0], z - f[1], z + f[1]))
                late.append(lambda x=x, z=z, f=f: f[2](P, x, z, M))
        qs = corner(side, line, a, b); K.courses(P, st, L, foot, crest, M, holes, tuple(0.0 if q else e for q, e in zip(qs, ends)), worn=idx >= 0, broken=.05 if side in "NW" else .02, corner=qs, first=side in "NS"); stones(P, side, line, a, b); [f() for f in late]; return marks
    if kit == "tower":                                       # 35 and 34 are one tower, 260 units further down in 34
        P = Piece("Dun%d_Floor" % ROOM, ROOM); up = 0.0 if ROOM == 35 else 260.0; K.great_tower(P, -190 + up, 272 + up, 192 + up, (400, 416, 192 + up)); g["save"](P); return
    TR = None; terrace = dress
    if kit in STYLES:
        import town_rooms as TR
    def dress2(P, side, line, a, b, foots, tops, idx, ends):
        """the same with the walls of the houses and of the castle (recipes/town_rooms.py wall_on)"""
        if ROOM in WELL: foots = [16.0 * LOFT[ROOM] - 8] * len(foots)
        elif D["depth"] > -90 or ROOM == 106: foots = [min(f, D["depth"]) for f in foots] if side in "NW" else foots
        M, T, L = place(side, line, a, b); marks = []; z0, z1 = float(min(foots)), float(max(tops)); hs = [(u + 1, v - 1, z - z0, z - z0 + DOORS[kit]) for u, v, z, e in openings(side, line, a, b)]; box = {"N": (16 * a, 16 * line, 16 * b, 16 * line + 9), "S": (16 * a, 16 * line - 9, 16 * b, 16 * line), "W": (16 * line, 16 * a, 16 * line + 9, 16 * b), "E": (16 * line - 9, 16 * a, 16 * line, 16 * b)}[side]; sd = TR.Side(side, box)
        TR.wall_on(P, STYLES[kit], sd, z1 - z0, hs, z0, tuple(0.0 if q else e for q, e in zip(corner(side, line, a, b), ends))); dk = K.void(P)
        for zb in D.get("bands", []):                         # a course of coping with little merlons, as drawn
            if z0 + 8 < zb < z1 - 8:
                m = K.plain(P, "keep_coping", (96, 98, 66), .9, 0, .1, 78)
                for p, q in K.cut(0, L, [(h[0], h[1]) for h in [tuple(sorted((T(u), T(v)))) + (z, z) for u, v, z, e in openings(side, line, a, b)] if h[2] - 4 < zb < h[2] + DOORS[kit]]): P.box(p, q, -1.7, .5, zb - 1.8, zb + 1.8, .6, m, "x", 32, M=M); [P.box(p + 8 * i + 1, p + 8 * i + 4, -1.2, .5, zb + 1.6, zb + 5.5, .5, m, "z", 16, M=M) for i in range(int((q - p) // 8)) if i % 2]
        for u, v, p, q in hs:                                 # the passage goes dark
            x0, x1 = sorted((T(u), T(v)))
            for r in ((x0 - 3, x0, 4, 26, z0 + p, z0 + q), (x1, x1 + 3, 4, 26, z0 + p, z0 + q), (x0 - 3, x1 + 3, 4, 26, z0 + q, z0 + q + 3), (x0 - 3, x1 + 3, 26, 27, z0 + p, z0 + q)): P.box(*r, .1, dk, "x", 32, M=M)
        return marks
    if TR: dress = dress2
    wood = {tuple(c) for c in D.get("wood", [])} - pit; solid = REG - pit - wet - wood; niches = []
    faces = {}                                               # terraces: the four sides a cell can drop to
    for c in solid:
        for typ, q, line, t in (("N", (c[0], c[1] + 1), c[1] + 1, c[0]), ("W", (c[0] + 1, c[1]), c[0] + 1, c[1]), ("S", (c[0], c[1] - 1), c[1], c[0]), ("E", (c[0] - 1, c[1]), c[0], c[1])):
            if q not in REG or q in wood: continue
            z = hole_z if q in pit else water - 12 if q in wet else 16.0 * H[q]
            if z < 16 * H[c] - .5: faces.setdefault((typ, line), {})[t] = (z, 16.0 * H[c])
    for e in D["exits"]:                                      # a way that is cut one cell deep into a terrace: the front goes on above it and gets the doorway (649 -> 650 was a dark gap without a door, user 2026-12-27)
        (x, y), s_ = e["cells"][0], e["side"]; back = (x - 1, y) if s_ == "W" else (x, y - 1); n_ = len(e["cells"]); x, y = min(k[0] for k in e["cells"]), min(k[1] for k in e["cells"]); backs = [(x - 1, y + k) if s_ == "W" else (x + k, y - 1) for k in range(n_)]; back = backs[0]; beside = [(back[0], y + k) for k in (-1, n_)] if s_ == "W" else [(x + k, back[1]) for k in (-1, n_)]; F = faces.get((s_, x if s_ == "W" else y), {})
        if s_ in "NW" and not e["stairs"] and all(k in REG for k in backs) and all(q in solid and H[q] > H[back] + 2 for q in beside):
            for k in e["cells"]: F[k[1] if s_ == "W" else k[0]] = (float(e["z"]), 16.0 * min(H[q] for q in beside))
            niches.append((s_, backs, 16.0 * min(H[q] for q in beside)))      # two cells wide too, and a cover over it: the arch under the bridge of 39 (to 44) was a dark gap without a door (user 2026-12-30)
    for side, line, a, b, tp, ft in D["runs"]:
        for i in range(b - a): FACE[(side, line, a + i)] = (float(ft[i]), float(tp[i]))
    for (typ, line), F in faces.items():
        for t, z in F.items(): FACE.setdefault((typ, line, t), z)
    solid = REG - pit - wet; FACE.update({}); print("PROP", ROOM, "niches", niches, "pit", len(pit))
    # outer walls
    seen = {}
    for i, (side, line, a, b, tops, foots) in enumerate(D["runs"]):
        seen[side] = seen.get(side, 0) + 1; P = Piece("Dun%d_Wall%s" % (ROOM, side + (str(seen[side]) if seen[side] > 1 else "")), ROOM * 31 + i)
        foots = [0] * len(foots) if kit == "straw" else foots
        joined = [any(r[0] == side and r[1] == line and (r[3] == a if k == 0 else r[2] == b) for r in D["runs"]) for k in (0, 1)]; ends = [0.0 if j else 4.0 for j in joined]; ends = ends if side in "NE" else ends[::-1]
        marks = dress(P, side, line, a, b, foots, tops, i, tuple(ends)); g["save"](P, marks)
    # floor
    P = Piece("Dun%d_Floor" % ROOM, ROOM); marks = []; wood = {tuple(c) for c in D.get("wood", [])} - pit; base = {"keep": lambda P: TR.ground(P, "slate"), "cellar": lambda P: TR.ground(P, "dark"), "hall": lambda P: TR.ground(P, "khaki"), "straw": K.straw_floor}.get(kit, K.cobbles); sc = 64.0 if kit in ("cellar", "hall") else 32.0; tops = {"c": base, "m": K.moss, "r": K.toptiles if kit == "crypt" else base, "w": base, "b": base}; solid -= wood; wet = wet if kit == "crypt" else set()
    if ROOM in LOFT: solid = REG - pit - wet - wood if ROOM == 90 else set(); wood = {c for c in wood if H[c] < 2} if ROOM == 90 else set()
    else: solid = REG - pit - wet - wood
    from cavekit import sheet
    if kit == "straw": stack = {c for c in solid if H[c] > 0}; K.crates(P, {c: H[c] for c in stack}); solid -= stack; sheet(P, [(16 * a, 16 * b, 16 * c, 16 * d) for a, b, c, d in rects(stack)], 0.0, base(P), sc)
    for h in sorted({H[c] for c in solid}):
        for kd, m in tops.items():
            L = {c for c in solid if H[c] == h and KIND[c] == kd}
            if L: sheet(P, [(16 * a, 16 * b, 16 * c, 16 * d) for a, b, c, d in rects(L)], 16.0 * h, m(P), sc)
    for h in sorted({H[c] for c in wood}):                    # wooden stairs and galleries
        for a, b, c, d in rects({q for q in wood if H[q] == h}):
            if ROOM in (104, 105):
                if (c - a) * (d - b) > 4 or c - a > 2 or d - b > 2 or h in (6, 11): K.gallery(P, 16 * a, 16 * b, 16 * c, 16 * d, 16.0 * h, TR)
                else: K.gallery(P, 16 * a, 16 * b, 16 * c, 16 * d, 16.0 * h, TR, 17.0)
                continue
            under = [16 * H[q] for x in range(a - 1, c + 1) for y in range(b - 1, d + 1) for q in [(x, y)] if q in REG and q not in wood]; TR.step(P, 16 * a, 16 * b, 16 * c, 16 * d, 16.0 * h, D.get("wood_low", min(under + [low]) if under else low))
    for (typ, line), F in sorted(faces.items()):
        ts = sorted(F); i = 0
        while i < len(ts):
            j = i
            while j + 1 < len(ts) and ts[j + 1] == ts[j] + 1 and not (corner(typ, line, ts[i], ts[j] + 1)[1 if typ in "NE" else 0] or corner(typ, line, ts[j + 1], ts[j + 1] + 1)[0 if typ in "NE" else 1]): j += 1      # a corner that stands out in the middle of a long face ends it there (38)
            a, b = ts[i], ts[j] + 1; marks += terrace(P, typ, line, a, b, [F[t][0] for t in range(a, b)], [F[t][1] for t in range(a, b)], -1, inner(typ, line, a, b)) or []; i = j + 1
    for side, line, a, b, tp, ft in D["runs"] if ROOM not in WELL else []:                # the floor has a body: seen when a wall in front is faded
        M, T, L = place(side, line, a, b); t = a
        while t < b:
            e = t
            while e + 1 < b and ft[e + 1 - a] == ft[t - a]: e += 1
            x = sorted((T(16 * t), T(16 * e + 16))); pit and P.box(x[0], x[1], .2, 1.2, hole_z - 8, low - 30, .02, K.void(P), "x", 32, M=M); P.box(x[0], x[1], .2, 1.2, low - 30, ft[t - a] - .1, .02, K.body(P), "x", 32, M=M); t = e + 1
    for e in D["exits"]:                                      # floor of the passages
        if e["stairs"] or e.get("open"): continue
        q = e["cells"]; a, b, c, d = 16 * min(k[0] for k in q), 16 * min(k[1] for k in q), 16 * max(k[0] for k in q) + 16, 16 * max(k[1] for k in q) + 16; X1, Y1 = 16 * (X0 + NX), 16 * (Y0 + NY)
        if e["side"] in "ES":                                 # begins where the room ends
            k = tuple(q[0]); n_ = 0
            while k not in REG and n_ < 5: k = (k[0] - (e["side"] == "E"), k[1] - (e["side"] == "S")); n_ += 1
            X1, Y1 = 16 * k[0] + 16, 16 * k[1] + 16
        r = {"N": (a, b - 27, c, b), "W": (a - 27, b, a, d), "E": (X1, b, X1 + 27, d), "S": (a, Y1, c, Y1 + 27)}[e["side"]]; sheet(P, [r], float(e["z"]) - .03, base(P), sc); P.box(r[0], r[2], -r[3], -r[1], e["z"] - 14, e["z"] - .2, .1, K.joint(P, st))
    if wet:
        s = K.own(P, "flow_crypt", lambda: K.material("flow_crypt", K.Paint(4, 4, (28, 52, 104), 16, .06, 99).c, .1)); W = wet | {(x, y) for x, y in REG if H[(x, y)] * 16 > water and any((x + a, y + b) in wet for a in (-1, 0, 1) for b in (-1, 0, 1))}
        for x, y in W: a, b = 16 * x, -16 * y - 16; P.face([V3((a, b, water)), V3((a + 16, b, water)), V3((a + 16, b + 16, water)), V3((a, b + 16, water))], [(0, 0), (1, 0), (1, 1), (0, 1)], s)
    if ROOM in LOFT: loft(P, D)
    if pit and ROOM not in WELL:                                                   # nothing to be seen down there
        for a, b, c, d in rects(pit): P.face([V3((16 * a, -16 * d, hole_z)), V3((16 * c, -16 * d, hole_z)), V3((16 * c, -16 * b, hole_z)), V3((16 * a, -16 * b, hole_z))], [(0, 0)] * 4, K.void(P) if ROOM not in (104, 105) else TR.ground(P, "slate"))
    for kind, x, y, z in D["items"]:
        if kind == "rubble": K.rubble(P, x, -y, z, rng)
        elif kind == "bones": K.bones(P, x, -y, z, rng)
        else: import skull; skull.skull(P, V3((x, -y, z + 4.2)), 1.0, K.bone(P), K.void(P), (Rz(rng.uniform(-.8, .9)) @ Matrix.Rotation(-.25, 4, "X")).to_3x3()) if False else skull_at(P, x, y, z, rng)
    for s_, backs, z in niches: sheet(P, [(16 * min(k[0] for k in backs), 16 * min(k[1] for k in backs), 16 * max(k[0] for k in backs) + 16, 16 * max(k[1] for k in backs) + 16)], z, base(P), sc)
    if ROOM in EXTRA: EXTRA[ROOM](P, D, marks)
    g["save"](P, marks)
def skull_at(P, x, y, z, rng):
    import skull
    o = len(P.v); skull.skull(P, V3((0, 0, 0)), 1.0, K.bone(P), K.void(P)); M = Matrix.Translation((x, -y, z + 4.6)) @ Rz(rng.uniform(-.2, 1.4)) @ Matrix.Rotation(-.2, 4, "X"); P.v[o:] = [tuple(M @ V3(v)) for v in P.v[o:]]
STYLES = {"cellar": "brick", "keep": "keep", "hall": "palace"}; DOORS = {"cellar": 40.0, "keep": 42.0, "hall": 48.0}
def hall(P, D, marks):
    """the great hall of the crypt (647): ropes along the walkways, the grey beam over the water, two landing stages, water that runs out of the wall"""
    K.fence(P, [(156, 134), (156, 560)], 112.0); K.fence(P, [(156, 134), (218, 134)], 112.0)
    K.coping(P, [(236, 114, 114), (236, 146, 114), (236, 146, 98), (236, 161, 98), (236, 161, 82), (236, 177, 82), (236, 177, 66), (236, 193, 66), (236, 193, 50), (236, 209, 50), (236, 209, 34), (236, 604, 34)], 34.0); K.fence(P, [(227, 212), (227, 604)], 32.0)
    K.coping(P, [(236, 640), (236, 814)], 34.0); K.fence(P, [(227, 640), (227, 814)], 32.0); K.coping(P, [(284, 171), (452, 171), (452, 752)], 34.0); K.fence(P, [(292, 114), (292, 164), (460, 164), (460, 752)], 32.0)
    K.pier(P, 226, 606, 266, 638, 32.0, 0.0); K.pier(P, 416, 800, 462, 816, 32.0, 0.0)
    for y in (184, 152): spout(P, 240, y, 20)
def spout(P, x, y, z):
    """water that runs out of a hole at the foot of the wall (type W)"""
    M = Matrix.Translation((x, -y, 0)) @ Rz(math.pi / 2); v = K.void(P); s = K.dressed(P); w = K.own(P, "crypt_foam", lambda: K.material("crypt_foam", K.Paint(4, 4, (170, 196, 224), 16, .10, 98).c, .3)); A = [(-6, z - 8)] + [(-6 * math.cos(a), z + 2 + 7 * math.sin(a)) for a in np.linspace(0, math.pi, 8)] + [(6, z - 8)]
    P.face([M @ V3((a, -.9, b)) for a, b in A[::-1]][::-1], [(0, 0)] * len(A), v)
    for (a, b), (c, d) in zip(A, A[1:]): P.tube([M @ V3((a, -.9, b)), M @ V3((c, -.9, d))], 1.3, s, 7)
    P.tube([M @ V3((0, -.4, z + 1)), M @ V3((0, -2.4, z - .5)), M @ V3((0, -5.0, z - 6.5))], [2.4, 3.0, 4.2], w, 10)
LOFT = {90: 1, 104: 1, 105: 2}; WELL = {104: (192, 224, 320, 304), 105: (240, 224, 320, 288)}      # height of the floor in steps; the hole in it (x0, y0, x1, y1)
def loft(P, D):
    import town_rooms as TR
    h0 = LOFT[ROOM_]; C = {(c[0], c[1]): c[2] for c in D["cells"] if [c[0], c[1]] in [list(q) for q in D["region"]]}; up = {}
    if ROOM_ == 90: up = {c: h for c, h in C.items() if c in {tuple(q) for q in D["wood"]} and h > 1}; up.update({(x, y): 6 for x in range(14, 22) for y in (12, 13)}); up.update({(x, y): 6 for x in (20, 21) for y in (14, 15)})
    else: up = {c: h for c, h in C.items() if h > h0}
    if ROOM_ == 104: up.update({(x, y): 11 for x in range(16, 22) for y in (12, 13)})
    o = len(P.v); TR.tower(P, ROOM_, {c: h - h0 + 1 for c, h in up.items()}); P.v[o:] = [(q[0], q[1], q[2] + 16.0 * h0) for q in P.v[o:]]      # built from the floor of the room up
    if ROOM_ == 90: return
    z = 16.0 * h0; W = WELL[ROOM_]; X0, Y0, X1, Y1 = 16.0 * D["box"][0], 16.0 * D["box"][1], 16.0 * (D["box"][0] + D["box"][2]), 16.0 * (D["box"][1] + D["box"][3]); dk = P.m("dark"); ib = K.iron(P)
    for r in ((X0, Y0, X1, W[1]), (W[2], W[1], X1, W[3]), (X0, W[3], X1, Y1)): TR.planks(P, *r, z, "x", "orange", 1.8, 8); P.box(r[0], r[2], -r[3], -r[1], z - 8, z - 1.9, .1, dk)
    for a, b, ax, at, sg in ((W[0], W[2], "x", W[1], 1), (W[0], W[2], "x", W[3], -1), (W[1], W[3], "y", W[2], -1)):      # the edge of the hole, as in the rooms 625 and 626 (recipes/town_rooms.py "wells")
        k = round((b - a) / 5.4); u, v = sorted((at - sg * 1.6, at + sg * .5)); lo, hi = sorted((at, at + sg * 1.5))
        for j in range(k): p, q = a + (b - a) * j / k + .1, a + (b - a) * (j + 1) / k - .1; P.board(p, q, -v, -u, z - 25, z - 2.0, "dark", "z", .3) if ax == "x" else P.board(u, v, -q, -p, z - 25, z - 2.0, "dark", "z", .3)
        for t in (-13.5, -25.5): P.box(a, b, -hi, -lo, z + t, z + t + 3.2, .5, ib, "x", 32) if ax == "x" else P.box(lo, hi, -b, -a, z + t, z + t + 3.2, .5, ib, "y", 32)
ROOM_ = 0
def tower_stairs(P, D, marks):
    """104: the upper gallery goes on over the lower one, iron beams carry the stairs"""
    import town_rooms as TR
    K.gallery(P, 256, 192, 352, 224, 176.0, TR); K.stringer(P, (225.5, 290, 76), (225.5, 222, 158)); K.stringer(P, (222, 337.5, 78), (306, 337.5, -4))
def bedroom(P, D, marks):
    import town_rooms as TR
    TR.rug(P, "green", 34, 66, 124, 126)
def hatch(P, D, marks):
    """93: wooden hood over the stairs that lead down into the training room, steps in the opening"""
    import town_rooms as TR
    x0, x1 = 400, 432; K.gallery(P, x0, 290, x1 + 1, 304, 33.0, TR, 16.0); [TR.step(P, x0, 304 + 5.2 * k, x1, 304 + 5.2 * k + 5.2, 12.0 - 5 * k, -6 + 0 * k) for k in range(3)] if False else None
    [P.board(x0 + .2, x1 - .2, -(304 + 4 * k + 4), -(304 + 4 * k), -4, 13 - 4.5 * (3 - k), "orange", "x", .4) for k in range(4)]
def red_stairs(P, D, marks):
    """36: the red stairs of the castle behind the library"""
    import castle_rooms as CR
    c = {(x[0], x[1]): x[2] for x in D["cells"]}; CR.carpet(P, c, 0, 129, 82, 175, 238)
def lake(P, D, marks, edge, z):
    """38, 39: the lake of the crypt goes on before the walkway: water, the grey beam along the wall that ends there"""
    s = K.own(P, "flow_crypt", lambda: K.material("flow_crypt", K.Paint(4, 4, (28, 52, 104), 16, .06, 99).c, .1)); K.coping(P, edge, z)
    C = {(x[0], x[1]) for x in D["cells"]}; reg = {tuple(c) for c in D["region"]}
    for x, y in LAKE[ROOM_NOW[0]]:
        if (x, y) in reg: continue
        a, b = 16 * x, -16 * y - 16; P.face([V3((a, b, z - 40)), V3((a + 16, b, z - 40)), V3((a + 16, b + 16, z - 40)), V3((a, b + 16, z - 40))], [(0, 0), (1, 0), (1, 1), (0, 1)], s)
ROOM_NOW = [0]
LAKE = {38: [(x, y) for x in range(16, 27) for y in range(19, 23)] + [(x, y) for x in range(16, 20) for y in range(23, 32)], 39: [(x, y) for x in range(24, 32) for y in range(9, 13)]}
def lake38(P, D, marks): ROOM_NOW[0] = 38; lake(P, D, marks, [(252, 508), (252, 308), (428, 308)], 52.0)
def lake39(P, D, marks): ROOM_NOW[0] = 39; lake(P, D, marks, [(388, 140), (508, 140)], 68.0)
def store(P, D, marks):
    """90: the gallery over the barrels, iron beams under the stairs"""
    import town_rooms as TR
    K.gallery(P, 223, 192, 352, 224, 96.0, TR); K.gallery(P, 320, 224, 352, 256, 96.0, TR); K.stringer(P, (225.5, 292, 14), (225.5, 226, 80))
EXTRA = {38: lake38, 39: lake39, 647: hall, 108: bedroom, 93: hatch, 36: red_stairs}
