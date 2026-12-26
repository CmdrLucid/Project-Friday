"""Area 'tibor' for the reader tools/dungeon_room.py (state and facts: tibor.md beside this file), three parts:
  TREES   533 the clearing of Tibor and 510 .. 513, 534 .. 539 those of his sons: one map ten times, only the ways out differ.  The trunk opens by TileSwap 1: doorway at cell (20, 17), behind it the way in to 815 (533) or the warp plate (19, 17).
  INSIDE  808 .. 815 inside Tibor: boards over the dark, walls of bark, stairs along the walls (floor type 5), lifts (type 76) down through the pits (floor type 7) and up above g_RoomMaxHeight (floor type $0F) into the room above.
  HELGA   479 her cellar and 785 .. 802 the tunnels below it, built like the green rooms of the thieves' hideout (areas/thieves.py): the same graphic."""
import importlib
STYLE = "nole"; BOX = {}; PROPS = {479: [["town_furniture/Bookcase_Long.glb", 192, 169, 48, 0], ["town_furniture/Bookcase.glb", 232, 169, 48, 0, 1.0], ["small_things/Crystal_Ball.glb", 172, 169, 96, 0, .8], ["small_things/Skull.glb", 192, 169, 96, 200, .8], ["massan_deco/Metal_Plate.glb", 212, 165, 98, 0], ["town_furniture/Vase_Green.glb", 249, 172, 48, 0], ["small_things/Skull.glb", 150, 248, 48, 200, .8], ["small_things/Skull.glb", 214, 196, 48, 40, .8], ["small_things/Skull.glb", 146, 312, 48, 150, .8], ["small_things/Skull.glb", 196, 316, 48, 210, .8], ["small_things/Skull.glb", 136, 356, 0, 30, .8], ["small_things/Skull.glb", 148, 374, 0, 80, .8], ["small_things/Skull.glb", 272, 360, 0, 200, .8], ["small_things/Skull.glb", 360, 350, 0, 120, .8], ["small_things/Bones.glb", 172, 272, 48, 20, .7], ["small_things/Bones.glb", 236, 212, 48, 70, .7], ["small_things/Bones.glb", 208, 250, 48, 110, .7], ["small_things/Bones.glb", 192, 376, 0, 20, .7], ["small_things/Bones.glb", 300, 346, 0, 70, .7], ["small_things/Bones.glb", 346, 374, 0, 10, .7], ["massan_deco/Rope_Garland.glb", 131, 232, 146, 90], ["massan_deco/Rope_Garland.glb", 131, 264, 146, 90], ["massan_deco/Rope_Garland.glb", 131, 328, 146, 90], ["massan_deco/Rope_Garland.glb", 131, 372, 146, 90], ["massan_deco/Rope_Garland.glb", 176, 163, 146, 0], ["massan_deco/Rope_Garland.glb", 208, 163, 146, 0], ["massan_deco/Rope_Garland.glb", 236, 163, 146, 0], ["massan_deco/Paper_Note.glb", 131, 244, 108, 90], ["massan_deco/Paper_Note.glb", 131, 348, 92, 90], ["massan_deco/Paper_Note.glb", 131, 364, 76, 90], ["massan_deco/Metal_Plate.glb", 131, 256, 76, 90], ["massan_deco/Rope_Garland.glb", 232, 339, 26, 0], ["massan_deco/Rope_Garland.glb", 264, 339, 26, 0], ["massan_deco/Rope_Garland.glb", 296, 339, 26, 0], ["massan_deco/Rope_Garland.glb", 344, 339, 26, 0]]};
ACTORS = {}
SONS = [510, 511, 512, 513, 534, 535, 536, 537, 538, 539]; TREES = [533] + SONS; INSIDE = list(range(808, 816)); HELGA = [479] + list(range(785, 803)); ROOMS = TREES + INSIDE + HELGA
FOUND = {510: "35.0", 511: "35.1", 512: "35.2", 534: "35.3", 537: "35.4", 539: "35.5", 513: "35.6", 536: "35.7", 535: "37.0", 538: "37.1"}      # set as soon as he stands before the tree (behaviours 460 .. 469)
STEP = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}
CLIMB = {808: 809, 810: 808, 811: 810, 814: 813, 815: 814}      # RoomClimbDestination $00A35A (pairs of words: room, room above)
def way(c, a): b = 3 - a; return c["x%d" % a] - 12, c["y%d" % a] - 12, c["r%d" % b], c["x%d" % b] - 12, c["y%d" % b] - 12
def ways(n, conns): return [way(c, a) for c in conns for a in (1, 2) if c["r%d" % a] == n]
def read(n, out, R, D):
    conns = D.roomgraph.read(D.rom)["conns"]
    if n in TREES: trees(n, out, R["cells"], conns)
    elif n in INSIDE: inside(n, out, R["cells"], conns)
    else: importlib.import_module("areas.helga").read(n, out, R, D)
def ex(to, side, cells, z, there, **k): return dict(dict(to=to, side=side, cells=[list(c) for c in cells], z=z, stairs=0, key=False, start=0, pad=False, there=list(there)), **k)
def trees(n, out, C, conns):
    reg = {k: C[k] for k in C if 15 <= k[0] <= 26 and 13 <= k[1] <= 24}; cells = []
    for (x, y), c in sorted(reg.items()):
        trunk = 17 <= x <= 19 and 15 <= y <= 18 or (x, y) in ((20, 15), (20, 16)); cells.append([x, y, 0, int(trunk), 0, "e"])
    W = ways(n, conns); E = []
    for x, y, to, tx, ty in W:                              # out into the open on two sides: below to the south, right to the east; both ends lie under the crown outside
        if (x, y) == (19, 24): E.append(ex(to, "S", [(19, 23), (20, 23)], 0, (tx, ty)))
        elif (x, y) == (26, 17): E.append(ex(to, "E", [(25, 17), (25, 18)], 0, (tx, ty)))
        elif (x, y) == (20, 17): E.append(ex(to, "W", [(20, 17)], 0, (tx, ty), stairs=1, trunk=True))
        elif to != n: E.append(ex(to, "W", [(20, 17)], 0, (tx, ty), stairs=1, trunk=True)) if not any(e["to"] == to for e in E) else None
    E.sort(key=lambda e: "SEWN".index(e["side"]))
    out.update(box=[15, 13, 11, 11, 96], cells=[c for c in cells if c[0] < 26 and c[1] < 24], exits=E, runs=[], ladders=[], pads=[], decor=[], level={}, candles=[], green=False, tree="Tibor" if n == 533 else "Warp", found=FOUND.get(n, ""), talk={})
def inside(n, out, C, conns):
    reg = {k: c for k, c in C.items() if 7 <= k[0] <= 24 and 7 <= k[1] <= 24 and not c["blk"]}; E = []
    for x, y, to, tx, ty in ways(n, conns):
        if n == 815: E.append(ex(to, "E", [(24, 15)], 32, (tx, ty))); continue
        h = C[(x, y)]["h"]; up = h == 7                     # over the last step up through the wall, or down through the floor
        side = next(s for s, (a, b) in STEP.items() if (x - a, y - b) in reg and abs(reg[(x - a, y - b)]["h"] - h) == 1); u = (0, 1) if side in "EW" else (1, 0)
        q = [p for p in ((x - u[0], y - u[1]), (x, y), (x + u[0], y + u[1])) if p in reg and reg[p]["ft"] == 5 and reg[p]["h"] == h]
        E.append(ex(to, side, sorted(q), 16 * h, (tx, ty), stairs=1 if up else -1))
    runs = [[s, l, 7, 25, 184, 0, 0, "K", s] for s, l in (("N", 7), ("W", 7), ("S", 25), ("E", 25))]
    out.update(box=[7, 7, 18, 18, 112], cells=[[x, y, c["h"], 0, c["ft"], "o" if c["ft"] == 7 else "w"] for (x, y), c in sorted(reg.items())], exits=E, runs=runs, ladders=[], pads=[], decor=[], level={}, candles=[], green=False, climb=CLIMB.get(n, -1))
    if n == 809: out["carpet"] = [[13, 13, 21, 21]]
