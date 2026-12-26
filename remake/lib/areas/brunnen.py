"""Area 'brunnen' for the reader tools/dungeon_room.py: THE WELL OF DESTEL, rooms 270 .. 290 (see lib/areas/__init__.py; state and facts: brunnen.md beside this file).
One graphic for all (tileset 36, palette 45): blue stone, walls of rock with green moss; the tunnels of the woods (ost.py) are the same graphic in other colours, so the outline, ways and ladders are found by the same reader.
In: 726 falls down the well into 271 (vine up again).  Out: vine of 290 up to 545.  Pits: 272 -> 270, 275 -> 272, 279 -> 275, 280 -> 278 (the way back into the room above).
read() writes: kinds s stone, ^ spikes, o pit, b water, w boards; level {"x,y": water surface}; ladders as ost.py; steps = hatch with a stair down (275)."""
import importlib
O = importlib.import_module("areas.ost"); T = O.T; STYLE = "nole"; BOX = {}; PROPS = {}; ACTORS = {}; ROOMS = list(range(270, 291))
HALL = {270, 284, 286}                # hewn walls with pillars, not rock
STAIR = {272: [((10, 10), 275)], 275: [((11, 10), 272)]}      # floor type 5
SWAP = {283: "8.4", 287: "8.7", 288: "8.6", 289: "8.5"}       # key doors (table $0050B8)
UP = {271: 726, 290: 545}
def wall(n, x, y, c):                 # cells of the map that are the drawn wall itself, or nothing one can see
    b, h = c["blk"], c["h"]
    if n == 270: return x == 9 and y != 48 or y == 9
    if n == 271: return h == 12 or y in (40, 41) and x > 12
    if n in (272, 275): return b or n == 275 and y == 8
    if n == 278: return b or y == 10
    if n == 279: return b
    if n == 280: return b or (x, y) in ((15, 10), (18, 21)) or x == 18
    if n == 281: return b and h == 15
    if n == 276: return b
    if n == 288: return b or x > 18 and y < 9      # a store of pictures beside the map
    if n == 273: return (x, y) == (27, 16)
    if n in (284, 286): return x == 13 or y == 13
    if n == 283: return y == 7 or x == 7 and not y in (21, 22)
    if n == 287: return b and h != 5 or (x, y) == (35, 8) or y in (9, 10) and x > 36
    if n == 289: return b and h == 13 or y < 11 and x > 17 and not x in (18, 19)
    if n == 290: return b and h == 15 or (x, y) == (36, 15)
    return False
def wet(n, C):                        # {cell: surface}
    W = {}
    if n == 283:                      # the lake: what the map leaves out between the banks
        W = {(x, y): 9 for x in range(9, 28) for y in range(8, 32) if (x, y) not in C and (x > 15 or y > 21)}
    if n in (287, 289): W = {k: 16 * c["h"] + 7 for k, c in C.items() if c["blk"] and c["h"] in (5, 7)}
    if n == 289: W.update({(x, y): 7 for x in (20, 21) for y in range(36, 40)})
    return W
def read(n, out, R, D):
    C = R["cells"]
    for k in [k for k in C if wall(n, *k, C[k])]: del C[k]
    if n == 281: C.update({(x, 14 + i): dict(C[(16, 14 + i)], blk=1) for x in (16,) for i in range(3)})
    if n == 283: C.update({(15, y): dict(C[(15, 16)]) for y in (14, 15)})      # the way to 285 is a hole in the rock face of the terrace
    W = wet(n, C); old = (O.WAY, T.DIR, T.water, T.GREEN, dict(O.UP))
    O.WAY = dict(O.WAY); T.DIR = dict(T.DIR); T.GREEN = T.GREEN | {n}; O.UP.update(UP); T.water = lambda *a: dict(W); O.WAY[0x1A] = T.DIR[0x1A] = "N"
    try: O.read(n, out, R, D)
    finally: O.WAY, T.DIR, T.water, T.GREEN = old[:4]; O.UP.clear(); O.UP.update(old[4])
    for e in out["exits"]:
        k = tuple(e["cells"][0])
        for at, to in STAIR.get(n, []):
            if e["to"] == to: e.update(side="W", cells=[list(at), [at[0], at[1] + 1]], stairs=-1 if n == 275 else 0)
    cells = {(c[0], c[1]): c for c in out["cells"]}
    if n == 281: [cells[(16, y)].__setitem__(5, "^") for y in (14, 15, 16)]
    if n == 283:
        for x in (20, 21, 25, 26, 27):       # boards over the water
            for c in out["cells"]:
                if c[0] == x and (x < 22 and c[1] in (12, 13) or x > 24 and c[1] in (17, 18)): c[5] = "w"
        out["runs"] = [r for r in out["runs"] if not (r[0] in "WE" and r[1] in (15, 16))]
    if n in (284, 286): out["runs"] = [r for r in out["runs"] if r[1] in (14, 28)]      # the stairs down hang free in the dark, as drawn
    out["hall"] = n in HALL; out["steps"] = [[11, 10, 12, 12]] if n == 275 else []
    if n in SWAP:                             # the locked door in the north wall
        e = next(e for e in out["exits"] if e["side"] == "N" and any(R["cells"].get(tuple(c), {}).get("ft") == 0x1A for c in e["cells"])); q = e["cells"]; f = [int(v) for v in SWAP[n].split(".")]
        out["things"].append(T.thing(100, 108, 8 * (q[0][0] + q[-1][0]) + 8, 16 * q[0][1] - 16, e["z"], 0)); out["hide"].append([100, [f + [1]], False])
    t = {q["i"]: q for q in out["things"]}
    if n == 270: out["things"] = [q for q in out["things"] if q["type"] != 145]      # the maker of the ghosts stands far outside: brunnen.gd sends them again
