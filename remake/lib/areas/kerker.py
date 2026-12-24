"""Area 'kerker' for the reader tools/dungeon_room.py (lib/areas/__init__.py): the dungeon under the castle of Mercator, its tower and the crypt.   State and facts: kerker.md.
Drawn walls look east (type W) and south (type N); so do the faces of terraces inside a room.  What hangs on them is found by comparing the room picture with pieces of a few rooms (PIECES) and put back onto its wall.
  kit     crypt (tileset 6: rough bricks, cobbles) | keep (15) | hall (1) | cellar (2) | straw (45) | tower (13, 14)
  runs    outer walls [side, line, first cell, last cell + 1, [top per cell], [foot per cell]]            decor  [kind, type N / W, line, place along it, z, number of the run or -1 = a face inside]
  items   what lies on the floor [kind, x, y, z]                                                             kinds of floor (cells): c cobbles, r tops of brick, b water, k pit, w wood"""
import math, os, sys
STYLE = "kerker"
KIT = {6: "crypt", 15: "keep", 1: "hall", 2: "cellar", 45: "straw", 13: "tower", 14: "tower"}
# corner cell, cells east / south, top; what belongs to the outer wall inside this frame: OUT
CH = (4, 4, 13, 9, 96)
BOX = {n: CH for n in (652, 654, 655, 656, 657, 658, 659)}
BOX.update({653: (4, 5, 13, 9, 96), 648: (13, 10, 13, 9, 96), 650: (4, 4, 13, 9, 96), 651: (4, 3, 12, 14, 96), 649: (2, 15, 11, 9, 80), 647: (7, 7, 26, 44, 176), 646: (5, 5, 7, 7, 80),
    36: (3, 5, 8, 11, 80), 37: (6, 4, 7, 19, 96), 93: (21, 18, 6, 6, 176), 104: (12, 12, 10, 9, 176), 105: (15, 12, 7, 9, 144), 106: (19, 16, 10, 10, 64), 107: (4, 5, 8, 8, 80), 108: (1, 3, 8, 6, 80), 109: (3, 4, 10, 9, 64), 110: (10, 5, 3, 9, 96), 640: (8, 8, 6, 9, 128), 84: (3, 4, 14, 13, 112), 79: (5, 5, 13, 13, 96), 64: (7, 7, 14, 14, 128), 35: (19, 15, 13, 11, 240), 34: (18, 15, 15, 12, 240)})
BOX.update({38: (10, 7, 17, 25, 176), 39: (6, 5, 27, 20, 160), 40: (10, 8, 14, 13, 208), 41: (0, 0, 5, 7, 80), 42: (0, 0, 5, 7, 80), 43: (0, 0, 5, 7, 80), 44: (1, 1, 5, 7, 80), 45: (3, 3, 9, 9, 80), 46: (1, 1, 13, 11, 128), 47: (4, 4, 27, 15, 128), 48: (7, 7, 14, 14, 80), 50: (7, 7, 14, 14, 80),
    49: (12, 11, 9, 9, 96), 72: (6, 6, 10, 9, 128), 76: (6, 2, 2, 10, 96), 80: (14, 12, 9, 8, 96), 81: (11, 11, 18, 9, 96), 82: (12, 11, 9, 9, 80), 90: (12, 12, 10, 9, 176), 91: (5, 9, 18, 14, 80), 92: (11, 11, 9, 9, 80)})
OUT = {39: [(6, 5, 26, 6), (10, 19, 12, 20)], 38: [(22, 19, 30, 31), (19, 9, 19, 11)], 72: [(6, 13, 6, 14)], 90: [(16, 19, 22, 21)], 649: [(2, 15, 8, 21)], 36: [(3, 5, 4, 13), (6, 5, 7, 13), (5, 5, 5, 11)], 107: [(6, 7, 11, 12)], 109: [(4, 5, 12, 12)], 110: [(10, 5, 11, 12)], 37: [(9, 9, 12, 22)]}      # cells x0, y0, x1, y1 that are no room
RT, LP = "room_things/", "lamps/"
CF, TF = "castle_furniture/", "town_furniture/"
PROPS = {35: [], 34: [], 108: [[CF + "Bed_Guard.glb", 40, 64, 0, 90, 1], [CF + "Nightstand.glb", 24, 88, 0, 90, 1], [TF + "Wardrobe.glb", 80, 56, 0, 0, 1]], 93: [["sculptures/Knight.glb", 346, 298, 16, 45, 1]],
    104: [[TF + "Drawers.glb", 236, 236, -64, 0, 1]] + [["small_things/Barrel.glb", x, y, -64, 0, 1] for x, y in ((206, 240), (268, 234), (286, 240), (276, 254))], 646: [[RT + "Jar_Olive.glb", x, 88, 0, 0, 1] for x in (150, 168, 186)] + [[RT + "Shelf_Plank.glb", 168, 80.5, 40, 0, 1.3]] + [["small_things/Skull.glb", x, 86, 41.6, a, 1] for x, a in ((158, 12), (176, -10))] + [[RT + "Vent_Strip.glb", x, 80.4, 66, 0, 1] for x in (140, 166)] + [[RT + "Vent_Grid.glb", 133, 80.4, 2, 0, 1], ["small_things/Bones.glb", 150, 150, 0, 40, 1], ["small_things/Bones.glb", 110, 176, 0, 120, 1], [LP + "Candle_Dish.glb", 86, 166, 0, 0, 1]]}
BAR = "small_things/Barrel.glb"
PROPS.update({45: [["castle_furniture/Bookcase_Castle.glb", 57, 64, 0, 90, .8]], 44: [["small_things/Skull.glb", 40, 90, 4, 30, 1], ["small_things/Bones.glb", 52, 100, 0, 60, .8]],
    72: [[TF + "Wardrobe.glb", 224, 112, 16, 0, 1], [TF + "Table_Small.glb", 136, 114, 16, 0, 1], [TF + "Drawers.glb", 110, 138, 16, 90, .8]] + [[BAR, x, 106, 16, r, 1] for x, r in ((166, 0), (182, 30), (198, 70))],
    90: [[BAR, x, y, 16, 20 * x, 1] for x, y in ((236, 232), (270, 234), (288, 234), (306, 234), (326, 282), (342, 282))] + [[TF + "Drawers.glb", 252, 232, 16, 0, .7], [TF + "Bookcase_Long.glb", 312, 262, 16, 0, .8]],
    **{n: [["kerker_things/Shackles.glb", 40, .2, 44, 0, 1]] for n in (41, 43)}, 42: [["kerker_things/Shackles.glb", 40, .2, 44, 0, 1], ["small_things/Skull.glb", 14, 72, 4, 40, 1], ["small_things/Bones.glb", 24, 58, 0, 10, .8], ["small_things/Bones.glb", 66, 62, 0, 100, .7]], 41: [["kerker_things/Shackles.glb", 40, .2, 44, 0, 1], ["small_things/Bones.glb", 40, 14, 0, 20, .8]]})
WOOD = {46: [(1, 10, 5, 11)], 72: [(7, 13, 11, 14)], 90: [(12, 12, 13, 20)], 646: [(5, 5, 6, 9)], 104: [(12, 12, 21, 20)], 105: [(14, 12, 21, 20)]}
OPEN_WAY = {(104, 90), (104, 105), (90, 104)}      # the room simply goes on: no door, no passage      # cells that are wooden steps and galleries
BOWLS = {648: [(16, 12, 2), (16, 16, 2)], 650: [(6, 6, 2), (6, 10, 2)], 653: [(7, 7, 2), (7, 11, 2)], 651: [(4, 3, 3), (15, 3, 3)]}; BOWLS.update({n: [(7, 6, 2), (7, 10, 2)] for n in (652, 654, 655, 656, 657, 658, 659)})      # the great bowls of fire: cell, height of the floor under them
BANDS = {107: [72], 104: [96], 105: [-16]}      # courses of coping along a wall that is more than one storey high
DEPTH = {104: -64, 105: -112, 106: -96}      # what lies below the pit
ON_WALL = {108: [["wall_things/Picture_Small.glb", "N", 42, 48.6, 34, 0, 1]]}      # more things on walls: [file, name of the wall, x, y, z, turn, size]
TOPS = {90: 176, 36: lambda sd, c: 160 if c[0] > 7 else 80, 651: 104, 649: 88, 646: 88, 104: lambda sd, c: 264 if sd == "N" or c[1] < 14 else 176, 105: 128, 93: 232, 108: 80, 110: 160}      # height of the drawn walls where the crest cannot be read on the picture
LOWER = {45: lambda x, y, h, b: 0, 72: lambda x, y, h, b: 1 if (x > 11 and y < 9 or x < 11 and y < 13) and h > 0 else h, 90: lambda x, y, h, b: 1 if x > 13 and y < 17 else h, 647: lambda x, y, h, b: 6 if x == 11 and y in (14, 21, 28) else 2 if h == 3 and (x == 14 or x == 28 or y == 10) else 6 if h == 8 and x < 14 else 7 if h == 8 else h, 646: lambda x, y, h, b: 0 if x >= 8 and y == 5 else h, 104: lambda x, y, h, b: 1 if x > 15 and y < 14 else h, 108: lambda x, y, h, b: 0}      # cells that are only shut in the map, height as drawn
RIDDLE = {656: "22.2", 655: "21.0", 654: "21.1", 653: "21.2", 659: "21.3", 658: "21.4", 657: "21.5", 652: "21.6", 648: "21.7", 650: "7.3"}      # the flag that puts them out (CSA_007B DoTileSwap 8, 16); 656: 22.2
MORE = {647: [["bigtorch", "N", 7, 184, 150, 3]]}      # what no piece finds
for n_, dx, y_ in [(n, 0, 4) for n in (652, 654, 655, 656, 657, 658, 659)] + [(653, 0, 5), (648, 144, 10)]: MORE[n_] = [["frame", "N", y_, 152 + dx + 16 * k, 72] for k in range(8)]
ACTORS = {53: range(11), 57: [2], 61: [0]}; ALSO = [53, 57, 61]      # the throne room where the duke drops him (godot/castle.gd)
ARCH = {38, 39, 40, 47, 48, 49, 50, 80, 82}      # their ways in the drawn walls are round arches
LADDER = {93: (336, 376, -1, 16, 232, 106, -1, "40.2"), 106: (336, 376, -1, -100, 64, -1, 93, "")}      # x, y, way, low, top, room above / below, flag: climb.gd (RoomClimb 93 -> 106, fall 106 -> 93)
DIR = {1: "N", 2: "E", 3: "S", 4: "W"}; WAY = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
# piece: room, tile column, tile row, tiles wide, high, share that has to agree, type of the wall; place of the middle inside the piece (px)
PIECES = {"frame": [(652, 158, 27, 2, 3, .5, "N"), (647, 72, 63, 2, 3, .5, "W")], "tablet": [(652, 141, 30, 4, 4, .7, "W")], "sign": [(652, 146, 28, 2, 3, .6, "W")], "gold": [(652, 137, 36, 2, 3, .6, "W"), (652, 151, 29, 2, 3, .6, "N")], "grate": [(647, 72, 69, 2, 2, .7, "W")],
    "bars": [(39, 114, 33, 3, 4, .7, "W"), (40, 157, 19, 2, 4, .7, "N")]}
HUNG = {"candle": [(107, 134, 31, 2, 4, .6, "W"), (107, 152, 20, 2, 3, .6, "N")], "slit": [(107, 132, 24, 2, 4, .55, "W"), (107, 148, 19, 2, 4, .55, "N")]}      # tileset 15: hung up as models of their own: file, how far below the middle of the piece its zero lies, off the wall
MODEL = {"candle": (LP + "Wall_Candles.glb", 9.0, .6), "slit": ("wall_openings/Window_Slit.glb", 15.0, .6)}
LYING = {"skull": [(647, 146, 24, 2, 2, .7)], "bones": [(647, 144, 27, 2, 2, .7)], "rubble": [(647, 74, 71, 2, 2, .7), (39, 126, 39, 2, 2, .7)]}

def painted(D, R):
    """the picture of a room as tiles: (column, row) -> 64 colours"""
    g, r, pa, pb, pal = R["planes"]; tp = D.romrender.tile_cache(g["tiles"]); o = {}
    for k in set(pa.t) | set(pb.t):
        L = [None] * 64
        for pl in (pb, pa):
            t = pl.t.get(k)
            if t:
                q = tp(t[0], t[3], t[4])
                for i in range(64):
                    c = q[i // 8][i % 8]
                    if c: L[i] = tuple(pal(t[1], c))
        if any(c and sum(c) > 14 for c in L): o[k] = tuple(L)
    return o
_cut = {}
def cut(D, room, X, Y, w, h):
    if room not in _cut: _cut[room] = painted(D, D.rd.load(D.ROM, room))
    return {(i, j): _cut[room].get((X + i, Y + j)) for i in range(w) for j in range(h)}
def found(D, T, pieces):
    """places (U, V of the middle) where a piece of another room is painted here"""
    o = []
    for q in pieces:
        room, X, Y, w, h, share = q[:6]; C = cut(D, room, X, Y, w, h); first = {}
        for k, v in C.items():
            if v: first.setdefault(v, k)
        seen = set()
        for (x, y), v in T.items():
            if v not in first: continue
            a, b = x - first[v][0], y - first[v][1]
            if (a, b) in seen: continue
            seen.add((a, b)); n = sum(1 for (i, j), c in C.items() if c and T.get((a + i, b + j)) == c)
            if n >= share * sum(1 for c in C.values() if c): o.append((8 * a + 4 * w, 8 * b + 4 * h) + q[6:])
    return o
def flames(T):
    """small torches: heaps of bright yellow with red round them -> middle of the flame, size"""
    P = {(8 * X + i % 8, 8 * Y + i // 8): c for (X, Y), L in T.items() for i, c in enumerate(L) if c}; Y_ = {k for k, c in P.items() if c[0] > 200 and c[1] > 180 and c[2] < 120}; o = []
    while Y_:
        st = [Y_.pop()]; C = set(st)
        while st:
            x, y = st.pop()
            for q in ((x + a, y + b) for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2)):
                if q in Y_: Y_.remove(q); C.add(q); st.append(q)
        xs, ys = [k[0] for k in C], [k[1] for k in C]; red = sum(1 for x in range(min(xs) - 3, max(xs) + 4) for y in range(min(ys) - 4, max(ys) + 2) if (c := P.get((x, y))) and c[0] > 180 and c[1] < 60)
        if len(C) >= 10 and red >= 8: o.append(((min(xs) + max(xs) + 1) / 2, max(ys), max(xs) - min(xs) + 1))
    return o

SHELL = {84: 83, 79: 78, 64: 63}
def shell(n, out, D):
    """rooms of the castle once it is occupied (32.5): walls, floor and pieces as the house has them (castle_rooms/Room83*, rooms/room83.json), but played with enemies: its walls and pieces under the names of dungeon.gd; z of the castle rooms begins at their main floor -> `lift`"""
    import json, shutil
    J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "godot", "rooms", "room%d.json" % SHELL[n]))); A = os.path.expanduser("~/.landstalker_remake/assets/"); low = J.get("lower", 0); runs = []; names = {}
    for k, (side, line, a, b) in enumerate(J["runs"]): shutil.copy(A + "castle_rooms/Room%d_Run%02d.glb" % (SHELL[n], k), A + "dungeon_rooms/Dun%d_Wall%s.glb" % (n, side)); names["r%d" % k] = side; runs.append([side, line // 16, a // 16, b // 16, [112] * ((b - a) // 16), [low] * ((b - a) // 16)])
    shutil.copy(A + "castle_rooms/Room%d_Floor.glb" % SHELL[n], A + "dungeon_rooms/Dun%d_Floor.glb" % n)
    P = [[p["file"], p["x"], p["y"], p.get("z", 0) + low, p["yaw"], p.get("stretch", 1) if not isinstance(p.get("stretch", 1), list) else 1, p.get("wall")] for p in J["pieces"]]
    for e in out["exits"]:
        if (n, e["to"]) == (84, 78): e["side"] = "W"                    # the steps go down to the west
    out.update(kit="keep", runs=runs, props=[p[:6] for p in P if not p[6]], hung=[[p[0], names[p[6]], *p[1:6]] for p in P if p[6]], lift=low, decor=[], items=[], lower=[], bowls=[], riddle="", bands=[], wood=[], region=[[c[0], c[1]] for c in out["cells"] if not c[3]])

def read(n, out, R, D):
    if n in SHELL: return shell(n, out, D)
    if n == 90 and (19, 14) not in R["cells"]: R["cells"][(19, 14)] = dict(R["cells"][(18, 14)]); out["cells"].append([19, 14, 1, 0, 0, "c"])      # under the end of the gallery the map has no cell
    A = sys.modules[__name__]; planes = R["planes"]; out["kit"] = kit = KIT[planes[1]["tileset"]]; x0, y0, nx, ny, top = BOX[n]; C = R["cells"]; bad = OUT.get(n, []); T = painted(D, R)
    reg = {k for k in C if x0 <= k[0] < x0 + nx and y0 <= k[1] < y0 + ny and not any(a <= k[0] <= c and b <= k[1] <= d for a, b, c, d in bad)}; H = {k: C[k]["h"] for k in reg}
    if kit == "tower":                                       # the great tower from outside: only its ledges and the door are ground, the rest is the way down
        reg = {k for k in reg if not C[k]["blk"] and C[k]["ft"] != 7}; reg = {k for k in reg if C[k]["h"] == 12}
        for e in out["exits"]: e.update(side="N", cells=[[25, 19]], z=192)
        out.update(runs=[], decor=[], items=[], lower=[], bowls=[], riddle="", hung=[], bands=[], depth=-90, wood=[], region=sorted(map(list, reg)), box=[x0, y0, nx, ny, top]); return
    # ways out: the side is told by the floor type before it; N and W keep the cell before the wall, S and E the last cell of the passage
    for e in out["exits"]:
        q = e["cells"][0]; near = [(abs(k[0] - q[0]) + abs(k[1] - q[1]), DIR[C[k]["ft"]]) for k in C if C[k]["ft"] in DIR and abs(k[0] - q[0]) + abs(k[1] - q[1]) <= 3]
        if near and not e["stairs"]: e["side"] = min(near)[1]
        if e["stairs"]: e["side"] = {36: "N", 93: "N", 646: "N"}.get(n, e["side"])
        if e["side"] in "NW" and not e["stairs"]:          # the cell before the drawn wall
            w = WAY[e["side"]]; cs = []
            for c in e["cells"]:
                while tuple(c) not in reg and len(cs) < 9: c = [c[0] - w[0], c[1] - w[1]]
                cs.append(c)
            cs = [next(([c[0] + w[0] * k, c[1] + w[1] * k] for k in (2, 1) if (c[0] + w[0] * k, c[1] + w[1] * k) in reg and H[(c[0] + w[0] * k, c[1] + w[1] * k)] == H[tuple(c)] and (c[0] + w[0] * (k + 1), c[1] + w[1] * (k + 1)) not in reg), c) for c in cs]      # up to the wall
            e["cells"] = cs; e["z"] = 16 * H[tuple(cs[0])]
    for e in out["exits"]:
        e["side"] = {(72, 46): "E", (90, 72): "E", (76, 38): "S"}.get((n, e["to"]), e["side"])      # stairs down
        if (n, e["to"]) in OPEN_WAY: e["open"] = True
    # walls round the room
    tp = D.romrender.tile_cache(planes[0]["tiles"]); g, r, pa, pb, pal = planes
    def crest(x, y, side):
        a, b = (x + .5, y) if side == "N" else (x, y + .5); U = int(16 * (a - b) + 1184); V0 = int(8 * (a + b + 24))
        for V in range(max(0, V0 - 300), V0):
            t = T.get((U // 8, V // 8)); c = t[V % 8 * 8 + U % 8] if t else None
            if c and sum(c) > 40: return V0 - V
        return 0
    L = {}
    for (x, y) in sorted(reg):
        for side, q in (("N", (x, y - 1)), ("S", (x, y + 1)), ("W", (x - 1, y)), ("E", (x + 1, y))):
            if q not in reg: L.setdefault((side, y + (side == "S") if side in "NS" else x + (side == "E")), []).append((x, y))
    runs = []; H2 = {k: LOWER[n](*k, h, 0) if n in LOWER else h for k, h in H.items()}
    for (side, line), cs in sorted(L.items()):
        k = 0 if side in "NS" else 1; cs.sort(key=lambda c: c[k]); run = []; f = TOPS.get(n)
        for c in cs + [None]:
            q = None
            if c: h = 16 * H2[c]; z = ((f(side, c) if callable(f) else f) if f is not None else max(h + 40, 8 * round(crest(*c, side) / 8))) if side in "NW" else h + 72; q = (c[k], min(z, 256), h)
            if c and (not run or c[k] == run[-1][0] + 1) and len(run) < 15: run.append(q); continue
            if run: tops = [q[1] for q in run]; tops = [max(tops)] * len(tops) if max(tops) - min(tops) < 12 or side in "SE" else tops; runs.append([side, line, run[0][0], run[-1][0] + 1, tops, [q[2] for q in run]])
            run = [q] if c else []
    most = max([z for q in runs if q[0] in "NW" for z in q[4]])
    for q in runs: q[4] = q[4] if q[0] in "NW" else [min(z, max(most, max(q[5]) + 40)) for z in q[4]]
    out["runs"] = runs
    # faces that are drawn: (type, line, cell along it) -> from, to, run
    faces = {}
    for i, (side, line, a, b, tops, feet) in enumerate(runs):
        if side in "NW":
            for t in range(a, b): faces[(side, line, t)] = (feet[t - a], tops[t - a], i)
    for (x, y), h in H.items():
        for typ, q, line, t in (("N", (x, y + 1), y + 1, x), ("W", (x + 1, y), x + 1, y)):
            if q in H and H[q] < h: faces[(typ, line, t)] = (16 * H[q], 16 * h, -1)
    def on_wall(U, V, typ=None):
        best = None
        for (ty, line, t), (z0, z1, i) in faces.items():
            if typ and ty != typ: continue
            p = (U - 1184) / 16 + line if ty == "N" else line - (U - 1184) / 16      # N: x - y = d; W: x - y = d
            if not t <= p < t + 1: continue
            z = 8 * (p + line + 24) - V
            if z0 - 1 <= z <= z1 + 1 and (best is None or p + line > best[6]): best = [ty, line, 16 * p, z, i, z0, p + line]
        return best
    def on_floor(U, V):
        best = None
        for h in set(H.values()):
            d, s = (U - 1184) / 16, V / 8 - 24 + 2 * h; x, y = (s + d) / 2, (s - d) / 2
            if H.get((math.floor(x), math.floor(y))) == h and (best is None or h > best[2]): best = [x, y, h]
        return best
    decor = []; items = []
    if kit == "crypt":
        for U, V, wide in flames(T):
            if wide > 9: continue                       # the great bowls are things that stand in the room
            q = on_wall(U, V + 4)
            if q: decor.append(["torch", q[0], q[1], round(q[2], 1), round(q[3], 1), q[4]])
    if kit in ("crypt", "keep"):
        for kind, ps in (PIECES if kit == "crypt" else HUNG).items():
            for U, V, typ in found(D, T, ps):
                q = on_wall(U, V, typ)
                if q and not any(e[0] == kind and e[1:3] == q[:2] and abs(e[3] - q[2]) < 6 and abs(e[4] - q[3]) < 6 for e in decor): decor.append([kind, q[0], q[1], round(q[2], 1), round(q[3], 1), q[4]])
        for kind, ps in LYING.items():
            for U, V in found(D, T, ps):
                q = on_floor(U, V + 3)
                if q and not any(math.hypot(16 * q[0] - e[1], 16 * q[1] - e[2]) < 6 for e in items): items.append([kind, round(16 * q[0], 1), round(16 * q[1], 1), 16 * q[2]])
    decor = [q for q in decor if not any(e[0] == q[0] and e[1:3] == q[1:3] and abs(e[3] - q[3]) < 7 and abs(e[4] - q[4]) < 7 for e in MORE.get(n, []))]
    names = []; seen = {}
    for r_ in runs: seen[r_[0]] = seen.get(r_[0], 0) + 1; names.append(r_[0] + (str(seen[r_[0]]) if seen[r_[0]] > 1 else ""))
    hung = []
    for kind, ty, line, t, z, i in decor:                 # models on the wall, they fade with it
        if kind in MODEL: f, down, off = MODEL[kind]; hung.append([f, names[i] if i >= 0 else "", t if ty == "N" else 16 * line + off, 16 * line + off if ty == "N" else t, round(z - down, 1), 0 if ty == "N" else 90, 1])
    out["hung"] = hung + ON_WALL.get(n, []); decor = [q for q in decor if q[0] not in MODEL]
    for q in MORE.get(n, []): decor.append(q[:5] + [next((i for i, r in enumerate(runs) if r[0] == q[1] and r[1] == q[2] and 16 * r[2] <= q[3] < 16 * r[3]), -1)])
    out["decor"] = decor; out["items"] = items; out["lower"] = [list(q) for q in BOWLS.get(n, [])] + [[x, y, LOWER[n](x, y, h, 0)] for (x, y), h in H.items() if n in LOWER and LOWER[n](x, y, h, 0) != h]; out["bowls"] = [[16 * x + 8, 16 * y + 8, 16 * h] for x, y, h in BOWLS.get(n, [])]; out["riddle"] = RIDDLE.get(n, ""); out["bands"] = BANDS.get(n, []); out["depth"] = DEPTH.get(n, -90); out["wood"] = [[x, y] for a, b, c, d in WOOD.get(n, []) for x in range(a, c + 1) for y in range(b, d + 1) if (x, y) in reg]
    # kinds of floor
    def look(x, y, h):
        U, V = 16 * (x - y) + 1184, 8 * (x + y + 24) - 16 * h; n_ = [0, 0, 0]; k = 0
        for dv in range(4, 13):
            for du in range(-8, 9, 2):
                t = T.get(((U + du) // 8, (V + dv) // 8)); c = t[(V + dv) % 8 * 8 + (U + du) % 8] if t else None
                if c and sum(c) > 60: n_ = [a + b for a, b in zip(n_, c)]; k += 1
        if k < 12: return "k" if C[(x, y)]["ft"] == 7 else "c"
        a, b, c = [v / k for v in n_]; return "b" if c > a * 1.25 else "w" if a > b * 1.35 and a > c * 1.6 else "r" if b > c * 1.22 else "c"
    kind = {k: "k" if C[k]["ft"] == 7 else look(*k, H[k]) for k in reg}
    for k in reg:                                        # single cells follow their neighbours
        q = [kind[(k[0] + a, k[1] + b)] for a in (-1, 0, 1) for b in (-1, 0, 1) if (k[0] + a, k[1] + b) in reg and H[(k[0] + a, k[1] + b)] == H[k]]
        if q.count(kind[k]) < 3 and len(q) > 4 and C[k]["ft"] != 7: kind[k] = max(set(q), key=q.count)
    if n == 91: kind = {k: "m" if v == "r" and H[k] == 0 else "c" for k, v in kind.items()}      # moss, not brick
    elif n < 100 and kit == "crypt": kind = {k: "c" if v != "k" else v for k, v in kind.items()}
    if n in ARCH: out["arched"] = True
    if n == 646: kind = {k: "c" for k in kind}
    if n == 647: kind.update({k: "c" for k in kind if H[k] == 3 and (k[0] in (14, 28) or k[1] == 10)}); kind.update({(11, y): "r" for y in (14, 21, 28)})
    old = {(c[0], c[1]): c for c in out["cells"]}; out["cells"] = [old[k][:5] + [kind.get(k, "x")] for k in sorted(old)]; out["region"] = sorted(map(list, reg))
    out["box"] = [x0, y0, nx, ny, top]
    if n in LADDER: out["ladders"] = [dict(zip(("x", "y", "dx", "low", "top", "up", "down", "flag"), LADDER[n]))]
    # tablets and signs: which words belong to them (acts of the talk: what the riddle starts)
    import room_talk
    for d, q in room_talk.read(D.rom, n).items():
        if str(d) in out["talk"] or d in out["talk"]:
            if "act" in q: (out["talk"].get(d) or out["talk"][str(d)])["act"] = q["act"]
