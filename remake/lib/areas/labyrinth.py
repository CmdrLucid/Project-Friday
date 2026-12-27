"""Area 'labyrinth' for the reader tools/dungeon_room.py: KING NOLE'S LABYRINTH, rooms 355 .. 423 without the clearing 362 (outdoor graphic) (facts: labyrinth.md beside this file).
Tilesets 16 / 48, palette 39 (blue rock, green moss), 40 (dark until the Lantern is lit), 41 (hot shaft 399 .. 404).  Only floors, as the mines (mine.py): a cave stands round them (tools/cavern.py, looks "labyrinth" / "ember")."""
import importlib
O = importlib.import_module("areas.ost"); T = O.T; STYLE = "nole"; BOX = {}; PROPS = {}; ACTORS = {}; ROOMS = [n for n in range(355, 424)] + [738]      # 738 = the passage from Kazalt, the same rock
HOT = set(range(399, 405))
DARK = {368: "62.0", 381: "62.1", 383: "62.2", 376: "62.3", 389: "62.4", 397: "62.5", 398: "62.6", 391: "62.7", 416: "63.0", 417: "63.1", 374: "63.2", 379: "63.3"}
RIVER = {406: lambda x, y, h: x in (34, 35) and y >= 34 and h <= 6, 407: lambda x, y, h: True, 408: lambda x, y, h: h < 2 or h > 9, 409: lambda x, y, h: h < 4}
FALL = {361: 363, 362: 361, 367: 368, 370: 381, 371: 406, 373: 374, 399: 400, 400: 401, 401: 402, 402: 403, 406: 407, 407: 408, 409: 410, 418: 419, 419: 420, 420: 418}
STRAY = {404: lambda x, y: x > 23, 410: lambda x, y: x > 40, 417: lambda x, y: x > 20, 358: lambda x, y: y > 15}      # the store of pictures beside the map
ICY = {(72, 144, 216), (144, 216, 252), (108, 180, 252), (216, 216, 216), (252, 252, 252), (72, 180, 252)}
def icy(n, C, R, D):
    """cells whose top is ice in the picture (371 388 390); only some of them slide in the original (floor types $2A .. $2D)"""
    if n not in (371, 388, 390, 370): return set()
    at = importlib.import_module("areas.see").picture(n, R, D); o = {k for k, c in C.items() if 0x2A <= c["ft"] <= 0x2D}
    for (x, y), c in C.items():
        U, V = 16 * (x - y) + 1184, 8 * (x + y + 24) - 16 * c["h"]; q = [at(U + du, V + dv) for dv in (4, 6, 8, 10, 12) for du in (-6, -3, 0, 3, 6)]
        if sum(p in ICY for p in q) >= 11: o.add((x, y))
    return o
def read(n, out, R, D):
    C = R["cells"]; LATE = []
    for c in D.roomgraph.read(D.rom)["conns"]:
        for a in (1, 2):
            k = (c["x%d" % a] - 12, c["y%d" % a] - 12)
            if c["r%d" % a] != n or k not in C: continue
            if C[k]["ft"] == 5: C[k]["blk"] = 0                       # 358 360: the head of a stair is shut in the map
            elif C[k]["ft"] == 0: C[k] = dict(C[k], ft=8, blk=0); LATE.append(k)      # a warp plate that only shows later (the bosses 404 410, 359, 406): its tiles are swapped in by a program
    for k in [k for k in C if n != 362 and (C[k]["blk"] or STRAY.get(n, lambda x, y: False)(*k))]: del C[k]
    full = {k: dict(c) for k, c in C.items()}; old = (O.WAY, T.DIR, T.water, T.GREEN)
    O.WAY = dict(O.WAY); T.DIR = dict(T.DIR); T.GREEN = T.GREEN | {n}; T.water = lambda *a: {}; O.WAY[0x26] = T.DIR[0x26] = "E"; O.WAY[0x27] = T.DIR[0x27] = "S"
    try: (importlib.import_module("areas.kazalt") if n == 362 else O).read(n, out, R, D)      # 362: a clearing with pines and a pond, built as the grove of Kazalt
    finally: O.WAY, T.DIR, T.water, T.GREEN = old
    out["steps"] = []; ex = []; ice = icy(n, full, R, D)
    for e in out["exits"]:
        k = tuple(e["cells"][0]); near = [q for q in ((k[0] + a, k[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)) if full.get(q, {}).get("ft") == 5]
        if near and not e["pad"] and full.get(k, {}).get("ft") not in O.WAY:      # a stair up through the wall, or a hatch in the floor
            q = sorted(near); h = full[q[0]]["h"]; row = len({c[1] for c in q}) == 1; low = all(full.get((c[0] + a, c[1] + b), full[c])["h"] >= h for c in q for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1)))
            e.update(side="N" if row else "W", cells=[list(c) for c in q], z=16 * h, stairs=-1 if low else 0, pad=False)
            if low: out["steps"].append([q[0][0], q[0][1], q[-1][0] + 1, q[-1][1] + 1, 16 * h, e["side"]])
        if not any(o["to"] == e["to"] and o["cells"] == e["cells"] for o in ex): ex.append(e)
    out["exits"] = ex
    for c in out["cells"]:
        if c[4] == 0x0F: c[4] = 0
        if n in RIVER and RIVER[n](c[0], c[1], c[2]): c[5] = "b"; c[3] = 1; c[4] = 0      # b = water: no floor there, the lake of the cave (tools/cavern.py); the game opens a cell under the raft (areas/labyrinth.gd)
        if (c[0], c[1]) in ice and c[5] == "s": c[5] = "g"      # g = ice here (recipes/areas/labyrinth.py)
    if n in FALL: out["fall"] = FALL[n]
    out["late_pads"] = [list(k) for k in LATE]; out["hot"] = int(n in HOT); out["dark"] = DARK.get(n, ""); out["runs"] = []; H = [c[2] for c in out["cells"]]; out["box"][4] = 16 * max(H) + 90; out["candles"] = []; out["carpets"] = []
