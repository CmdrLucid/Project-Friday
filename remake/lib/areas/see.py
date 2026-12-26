"""Area 'see' for the reader tools/dungeon_room.py: THE LAKE SHRINE from inside, rooms 291 .. 354 (see lib/areas/__init__.py; state and facts: see.md beside this file).
Graphic of the waterfall shrine (tilesets 5 / 37, palette 17): green boulders, small grey stones, golden bars along the edges of the deep, candles in the walls, olive carpets.  Outline, ways and ladders are found by the
reader of the tunnels (ost.py).  Nearly every room is 14 x 14 cells with its doors in the middle: they lie door to door (tools/cavern.py GROUPS).
read() writes: kinds s stone, ^ spikes, o pit, b water; level; candles [side, line, along, foot, wall] and carpets [x0, y0, x1, y1, z] read on the picture; steps = hatches with a stair down; gold = 1: every edge has its bars."""
import importlib
O = importlib.import_module("areas.ost"); T = O.T; STYLE = "cave"; BOX = {}; PROPS = {}; ACTORS = {}; ROOMS = list(range(291, 355))
SWAP = {330: ((7, 13), "9.2", 3), 341: ((13, 7), "9.3", 0)}      # key doors of the table $0050B8
GOLD = {293, 301, 315, 319, 321, 322, 327, 329, 332, 333, 338, 343, 344, 345, 349, 350, 351}
SQUARE = {293: (6, 6, 14, 14), 302: (7, 7, 14, 28), 312: (7, 7, 14, 28), 316: (7, 7, 14, 28), 315: (5, 5, 14, 14), 350: (5, 5, 14, 14), 335: (7, 21, 14, 14), 348: (6, 5, 10, 12), 296: (12, 7, 4, 14), 297: (7, 12, 14, 4), 314: (7, 6, 14, 14)}
def square(n, C):
    """the passages behind the doors lie as high as their door (some are drawn lower, or higher), nothing else lies outside the room"""
    x0, y0, w, h = SQUARE.get(n, (7, 7, 14, 14)); inn = lambda x, y: x0 <= x < x0 + w and y0 <= y < y0 + h
    for x, y in [k for k in C if not inn(*k)]:
        q = (min(max(x, x0), x0 + w - 1), min(max(y, y0), y0 + h - 1)); c = C.get(q)
        if c and (q[0] == x or q[1] == y) and c["ft"] in (1, 2, 3, 4, 0x1A, 0x27): C[(x, y)] = dict(C[(x, y)], h=c["h"], blk=0)
        else: del C[(x, y)]
def wet(n, C):
    if n == 338: return {(x, y): 8 for x in range(9, 18) for y in range(9, 21) if (x, y) not in C and not (y > 18 and 11 < x < 16)}
    return {k: 40 for k, c in C.items() if c["blk"]} if n == 342 else {}
def picture(n, R, D):
    g, r, pa, pb, pal = R["planes"]; tp = D.romrender.tile_cache(g["tiles"])
    def at(U, V):
        for pl in (pa, pb):
            t = pl.t.get((U // 8, V // 8)); i = tp(t[0], t[3], t[4])[V % 8][U % 8] if t else 0
            if i: return pal(t[1], i)
        return (0, 0, 0)
    return at
def carpets(C, at):
    """cells whose top is olive in the picture, as few rectangles"""
    L = {}
    for (x, y), c in C.items():
        U, V = 16 * (x - y) + 1184, 8 * (x + y + 24) - 16 * c["h"]; q = [at(U + du, V + dv) for dv in (5, 6, 8, 9, 11) for du in (-5, -2, 0, 3)]
        if sum(p == (144, 108, 36) for p in q) >= 5: L.setdefault(c["h"], set()).add((x, y))
    o = []
    for h, S in L.items():
        while S:
            x, y = min(S, key=lambda c: (c[1], c[0])); a = x; b = y
            while (a + 1, y) in S: a += 1
            while all((q, b + 1) in S for q in range(x, a + 1)): b += 1
            o.append([x, y, a + 1, b + 1, 16 * h]); S -= {(q, r) for q in range(x, a + 1) for r in range(y, b + 1)}
    return o
def candles(runs, at, C):
    """the burning candles of the two drawn walls: bright yellow spots; foot = lower end of the niche"""
    o = []
    for r in runs:
        side, line, a, b = r[:4]
        if side not in "NW" or b - a < 4: continue
        spot = []
        for t8 in range(16 * a, 16 * b):
            for z in range(40, 150):
                U = (t8 - 16 * line) + 1184 if side == "N" else (16 * line - t8) + 1184; V = (t8 + 16 * line) // 2 + 192 - z; p = at(U, V)
                if p[0] > 220 and p[1] > 220 and 60 < p[2] < 220: spot.append((t8, z))
        while spot:
            t0, z0 = spot[0]; near = [q for q in spot if abs(q[0] - t0) < 14 and abs(q[1] - z0) < 26]; spot = [q for q in spot if q not in near]
            if len(near) >= 5: o.append([side, line, round(sum(q[0] for q in near) / len(near) / 16, 2), min(q[1] for q in near) - 6, r[8]])
    keep = []      # a flame shows as two spots, the second .4 of a cell on and 4 lower: everything else is gold on an edge
    for q in o:
        if any(p[0] == q[0] and p[1] == q[1] and .3 < p[2] - q[2] < .5 and p[3] - q[3] == 4 for p in o): keep.append([q[0], q[1], round(q[2] + .2, 2), q[3], q[4]])
    return keep
def read(n, out, R, D):
    C = R["cells"]
    for k in [k for k in C if not any((k[0] + a, k[1] + b) in C for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]: del C[k]      # single cells beside the map
    square(n, C); full = {k: dict(c) for k, c in C.items()}; W = wet(n, C); old = (O.WAY, T.DIR, T.water, T.GREEN)
    O.WAY = dict(O.WAY); T.DIR = dict(T.DIR); T.GREEN = T.GREEN | {n}; T.water = lambda *a: dict(W); O.WAY[0x1A] = T.DIR[0x1A] = "N" if n == 341 else "W"; O.WAY[0x27] = T.DIR[0x27] = "S"
    real = D.roomgraph.read
    if n == 345: D.roomgraph.read = lambda rom: dict(real(rom), conns=[dict(c, **{k: 345 for k in ("r1", "r2") if c[k] == 344}) for c in real(rom)["conns"]])      # 344 with the bridge (16.7): the same way out
    try: O.read(n, out, R, D)
    finally: O.WAY, T.DIR, T.water, T.GREEN = old; D.roomgraph.read = real
    for e in out["exits"]: e["to"] = 523 if e["to"] == 524 else e["to"]      # out before the shrine, with or without the bridge of lava
    if n in (301, 332, 351): out["cells"] = [c for c in out["cells"] if not (c[0] in (13, 14) and c[1] in (13, 14))]      # the hole in the middle of the crossing: shut in the map, open in the picture
    out["steps"] = []; ex = []
    for e in out["exits"]:
        k = tuple(e["cells"][0]); near = [q for q in ((k[0] + a, k[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)) if full.get(q, {}).get("ft") == 5]
        if full.get(k, {}).get("ft") == 5 or near and not e["pad"] and full.get(k, {}).get("ft") not in O.WAY:      # a stair: up through the wall, or a hatch in the floor
            q = sorted(near); h = full[q[0]]["h"]; row = len({c[1] for c in q}) == 1; low = all(full.get((c[0] + a, c[1] + b), full[c])["h"] >= h for c in q for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1)))
            e.update(side="N" if row else "W", cells=[list(c) for c in q], z=16 * h, stairs=-1 if low else 0, pad=False)
            if low: out["steps"].append([q[0][0], q[0][1], q[-1][0] + 1, q[-1][1] + 1, 16 * h, e["side"]])
        if not any(o["to"] == e["to"] and o["cells"] == e["cells"] for o in ex): ex.append(e)
    out["exits"] = ex
    for e in ex:
        if n in SWAP and tuple(e["cells"][0]) == SWAP[n][0]:
            q = e["cells"]; f = [int(v) for v in SWAP[n][1].split(".")]; out["things"].append(T.thing(100, 108, 16 * q[0][0] - 16, 8 * (q[0][1] + q[-1][1]) + 8, e["z"], 3) if SWAP[n][2] else T.thing(100, 108, 8 * (q[0][0] + q[-1][0]) + 8, 16 * q[0][1] - 16, e["z"], 0)); out["hide"].append([100, [f + [1]], False])
    x0, y0, nx, ny, top = out["box"]; at = picture(n, R, D); out["candles"] = candles([["N", y0, x0, x0 + nx, 0, 0, 0, "B", "N"], ["W", x0, y0, y0 + ny, 0, 0, 0, "B", "W"]], at, full)
    out["runs"] = [r for r in out["runs"] if r[1] == {"N": y0, "S": y0 + ny, "W": x0, "E": x0 + nx}[r[0]]]      # only round the room: what stands in the middle of the deep is no wall, the cave shows there
    for r in out["runs"]:      # so high above the highest floor before it as in the closed rooms (the picture misleads over the deep)
        cs = [((i, r[1] - (r[0] == "S")) if r[0] in "NS" else (r[1] - (r[0] == "E"), i)) for i in range(r[2], r[3])]; r[4] = min(r[4], 16 * max([full[c]["h"] for c in cs if c in full] + [0]) + 80)
    out["box"][4] = max([r[4] for r in out["runs"]] + [80]); out["carpets"] = carpets(full, at); out["gold"] = int(n in GOLD)
