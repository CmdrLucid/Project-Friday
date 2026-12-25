#!/usr/bin/env python3
"""outdoor_room.py ROOM ... -> ~/.landstalker_remake/assets/rooms/out<ROOM>.json (LOCAL, read from the user's ROM; never in git): what an outdoor room is made of.
Read by recipes/outdoor_ground.py (Blender: the ground) and godot/route.gd (plants, exits, things).   All cells = height map cells (game cell - 12), 16 units.
  ground  [x, y, kind, height] kind g lawn, d path, w water, r rock (height = its top), ring cells outside the map included (RING wide: nearest edge cell carries on, so nobody looks into the void)
  items   [file, x, y, z, yaw, scale] in units; plants from landstalker/data/plants.json, trees of the ring are ours;   exits {to, at, dir, zone, z};   world = place on the world map (tools/worldmap/map_overworld.json)
Missing cells inside the map: water if the picture is blue there, else rock (the drawing shows a cliff face there while both sides have the same floor height; ours: a ridge of rock)."""
import json, math, os, random, sys
if os.environ.get("PYTHONHASHSEED") != "0": os.environ["PYTHONHASHSEED"] = "0"; os.execv(sys.executable, [sys.executable] + sys.argv)      # same result on every machine: the order of sets of text depends on this seed (found 2026-12-25: one cell of 636 changed from run to run)
HERE = os.path.dirname(os.path.abspath(__file__)); LS = os.path.join(HERE, "..", "..", "landstalker"); sys.path[:0] = [os.path.join(HERE, "..", "lib"), os.path.join(LS, "tools")]
import roomdata as rd, room_talk, roomgraph, romrender, wet_rooms as wet
RING = 9; ROM = os.path.expanduser(os.environ.get("R_ROM", "~/Documents/NonSteamGames/landstalker/landstalker.md")); N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
# things the map cannot tell: room -> extra items (file, x, y, z, yaw, scale) in units, bridge = cells of water that can be walked on
EXTRA = {425: dict(ridge=.55, bridge=[(x, y) for x in (29, 30) for y in (40, 41, 42)]),      # broken in the original until the bears have mended it: whole here, else nobody comes to Gumi;      # a high cliff is drawn between the upper path and the meadow, but both have the same height in the map: a low edge of rock, else it hides Nigel
         424: dict(gap="w", bridge=[(x, y) for x in (21, 22) for y in (16, 17, 18)], items=[("town_things/Flower_Row.glb", 366, 196, 0, 0, 1), ("town_things/Flower_Patch.glb", 398, 206, 0, 40, 1)])}
EXTRA[601] = dict(fence=True, sea=0, items=[("game/near/massan_homes/Massan_M.glb", 244, 328, 96, -90, 1), ("game/near/massan_homes/Massan_M.glb", 340, 328, 96, -90, 1), ("game/near/massan_homes/Massan_G.glb", 472, 320, 96, 0, 1),
    ("game/near/massan_homes/Massan_B.glb", 504, 536, 96, 0, 1), ("game/near/massan_homes/Massan_A.glb", 248, 616, 96, 0, 1)])      # Gumi: the houses of Massan (same tileset), places measured in recipes/proxy_houses_603.py; Massan_M = Massan_D mirrored (tools/mirror_glb.py): the two in the north have the door in the left half (user 2026-12-24: 'die Eingaenge liegen neben dem sichtbaren Eingang')
# ---- towns: boxes of the buildings (file, x0, y0, x1, y1 in units of the height map, z, yaw); the ground under them is level
def _game(L): return [(f, a - 192, b - 192, c - 192, d - 192, z, w) for f, a, b, c, d, z, w in L]
H_ = "town_houses/House_%s.glb"; E_ = "mercator_east/House_East_%s.glb"; W_ = "city_wall/City_%s.glb"
EXTRA[610] = dict(town=True, sea=1, gap="w", water=[(x, y) for x in range(-6, 14) for y in range(49, 57)] + [(x, y) for x in range(-6, 0) for y in range(20, 49)], bridge=[(x, y) for x in (18, 19, 20) for y in (18, 19)], bridge_z=48, bridge_yaw=90, boxes=_game([(H_ % "Ryuma_Right", 640, 384, 752, 464, 48, 0), (H_ % "Ryuma_Hill", 288, 336, 384, 464, 112, 0), (H_ % "Ryuma_Left", 320, 784, 400, 864, 32, 0),
    (H_ % "Ryuma_Fr", 688, 624, 768, 720, 16, 0), (H_ % "Ryuma_Pb", 544, 608, 608, 672, 16, 0), (H_ % "Ryuma_Pf", 544, 704, 608, 768, 16, 0), ("town_things/Church.glb", 248, 519, 414, 653, 48, 0), ("big_things/Lighthouse.glb", 238, 894, 290, 946, 32, 0)]),
    items=[("town_things/Church_Path.glb", 238, 396, 49, 0, 1), ("town_things/Flower_Row.glb", 262, 330, 48, 90, 1), ("town_things/Flower_Patch.glb", 214, 478, 48, 20, 1), ("town_things/Flower_Patch.glb", 112, 480, 48, 70, 1)])
_M = [(H_ % ("Mercator_%d" % n), a, b, c, d, 16, 0) for n, (a, b, c, d) in {1: (480, 384, 576, 464), 2: (704, 384, 800, 464), 3: (240, 464, 336, 672), 4: (480, 464, 560, 544), 5: (704, 480, 848, 608), 6: (720, 736, 864, 816), 7: (512, 768, 592, 928), 8: (720, 832, 816, 928), 9: (240, 928, 320, 992)}.items()]
_t = lambda f, x, y, w=0, z=17: ("town_things/%s.glb" % f if f not in ("Tulip_Row", "Granite_Block", "Well_Square", "Dog_House") else "outdoor_things/%s.glb" % f, x - 192, y - 192, z, w, 1); _w = lambda f, x: (W_ % f, x - 192, 32, 16, 0, 1)
EXTRA[630] = dict(town=True, level=1, sea=1, water=[(x, y) for x in range(2, 46) for y in range(4, 8)] + [(x, y) for x in (19, 20, 21) for y in (24, 25, 26)] + [(x, y) for x in range(3, 8) for y in (15, 16)], bridge=[(x, y) for x in range(25, 29) for y in range(4, 8)], bridge_z=None,
    boxes=_game(_M + [("town_things/Church.glb", 232, 791, 398, 925, 16, 0)]),
    items=[_w("Gate", 624), _w("Wall_Holes", 744), _w("Wall_Holes", 504), _w("Tower", 840), _w("Tower", 408)] + [_w("Wall_16", x) for x in (680, 808, 568, 440, 248, 232)] + [_w("Wall_64", x) for x in (896, 960, 352, 288, 192)]
    + [_t("Drawbridge", 624, 288, 0, 16), ("city_wall/Bridge_Apron.glb", 432, 48, 16, 0, 1), _t("Well_Square", 272, 352, 0, 16), _t("Granite_Block", 568, 472, 0, 16), _t("Church_Path", 674, 608), _t("Church_Path", 406, 860)]
    + [_t("Tulip_Bed", x, 760) for x in (264, 312, 360)] + [_t("Tulip_Bed", x, 346) for x in (688, 736, 784)] + [_t("Tulip_Row", 262, 396), _t("Tulip_Row", 433, 592, 90), _t("Tulip_Row", 846, 712)]
    + [_t("Flower_Patch", x, y, w) for x, y, w in ((429, 654, 10), (463, 654, 50), (495, 655, 80), (527, 655, 120), (558, 654, 200), (817, 608, 30), (832, 594, 90))] + [_t("Flower_Row", 472, 600, 90), _t("Flower_Row", 567, 599, 90), _t("Flower_Row", 407, 791, 90), _t("Flower_Row", 728, 940), _t("Flower_Row", 776, 940)])
EXTRA[630]["clear"] = (400, -120, 464, 40); EXTRA[630]["exits"] = {31: dict(at=[432, 52], dir=[0, 1], zone=[400, 6, 64, 38], z=16)}      # through the gate over the drawbridge to the castle
_f = lambda x, y, w=0: ("town_things/Flower_Patch.glb", x, y, 0, w, 1)
_grove = lambda cx, cy, z=0: [("massan_square/Pine.glb", cx + 16 * (i - 1), cy + 15 * (j - 1.5), z, 0, .74) for i in range(3) for j in range(4)]      # clipped trees in straight rows, all alike (user 2026-12-24: 'wie im Original ordentlich gereiht, gepflegter Garten')
EXTRA[31] = dict(town=True, paved=True, beds=False, rows=24, level=0, sea=0, clear=(160, 180, 800, 280), items=[("castle_front/Castle_Front.glb", 480, 272, 0, 0, 1), ("castle_front/Block_Wall.glb", 232, 328, 0, 0, 1), ("castle_front/Block_Wall.glb", 728, 328, 0, 0, 1), ("duke_statue/Duke_Statue.glb", 480, 480, 0, 0, 1)]
    + _grove(408, 304) + _grove(552, 304) + [q for x in (216, 360, 600, 744) for q in _grove(x, 480)] + [_f(x + 30 * a, y, w) for x, y in ((176, 286), (260, 286), (344, 286), (620, 286), (704, 286), (784, 286)) for a, w in ((-1, 20), (0, 90))]
    + [_f(x + dx, y, w) for x in (216, 360, 600, 744) for dx, y, w in ((32, 452, 0), (32, 470, 90), (32, 488, 180), (32, 506, 270))])
_px = [(143, 256), (175, 272), (206, 287), (239, 303), (271, 320), (302, 335), (335, 352), (367, 368), (399, 384), (399, 400), (399, 415), (302, 432), (302, 448), (302, 464), (350, 487), (383, 487), (415, 487), (447, 439), (479, 439), (511, 439), (543, 455), (575, 471), (607, 487), (639, 503), (671, 519), (703, 535), (735, 551)]      # the pale slabs in the paving, read on the picture
EXTRA[31]["items"] += [("castle_front/Pale_Slab.glb", (a - 351) / 2 + b + 16, b + 16 - (a - 351) / 2, 0, 0, 1) for a, b in _px]
# the left court (32): beds as x0, y0, x1, y1 in cells, read cell by cell on the picture; everything else between the walls is paving
_beds32 = [(21, 19, 24, 46), (24, 19, 30, 22), (27, 15, 31, 20), (25, 27, 30, 30), (25, 34, 30, 38), (25, 39, 30, 46), (26, 24, 28, 26), (28, 22, 31, 26), (33, 15, 35, 18), (18, 14, 21, 46), (17, 10, 27, 19)]
EXTRA[32] = dict(town=True, moat=False, paved=True, beds=False, rows=24, level=0, sea=0, clear=(270, 60, 670, 250), lay=_beds32, items=[("castle_court/Castle_Court.glb", 0, 0, 0, 0, 1)]
    + [("castle_court/Court_Seat.glb", 16 * x + 8, 16 * y + 8, 0, 0, 1) for x, y in ((24, 24), (24, 25), (24, 26), (34, 22), (33, 23), (34, 23), (32, 33), (31, 34), (32, 34), (33, 44))]
    + [("massan_square/Shrub.glb", 329, 504 + 16 * k, 0, 90 * k, 1) for k in range(7)] + [("massan_square/Shrub.glb", 361, 328, 0, 0, 1.1)] + [("massan_square/Pine.glb", 330, 681 + 16 * k, 0, 70 * k, .85) for k in range(4)]
    + [("massan_square/Pine.glb", x, y, 0, x + y, .9) for x, y in ((456, 568), (456, 586), (456, 376), (456, 394), (440, 696), (456, 696), (440, 713), (456, 713), (440, 730), (456, 730), (462, 318))]
    + [_f(x, y, w) for x, y, w in ((372, 440, 0), (372, 470, 90), (372, 520, 180), (372, 552, 40), (372, 584, 270), (372, 626, 0), (372, 662, 90), (372, 696, 200), (430, 456, 20), (446, 456, 100), (416, 572, 0), (430, 572, 90), (416, 640, 10), (432, 652, 120), (470, 268, 90), (472, 288, 0), (548, 252, 0), (548, 268, 90), (350, 372, 90), (350, 400, 0))])
_v = lambda f, x: (W_ % f, x, 80, 16, 0, 1)
EXTRA[633] = dict(town=True, level=1, sea=1, water=[(x, y) for x in range(3, 26) for y in range(7, 11)] + [(x, y) for x in (25, 26) for y in range(3, 11)], boxes=_game([(E_ % "A", 288, 416, 368, 528, 16, 0), (E_ % "B", 288, 544, 368, 640, 16, 0), (E_ % "C", 288, 752, 368, 832, 16, 0), (E_ % "D", 288, 848, 368, 944, 16, 0),
    (E_ % "E", 496, 416, 576, 544, 16, 0), (E_ % "F", 496, 560, 576, 640, 16, 0), (E_ % "G", 496, 752, 576, 848, 16, 0)]),
    items=[_v("Tower", 200), _v("Wall_Holes", 104 + 8), _v("Wall_64", 256), _v("Wall_64", 320), _v("Wall_16", 168), _v("Wall_Corner", 368), ("city_wall/City_Wall_64.glb", 368, 32, 16, 90, 1)] + [_t("Tulip_Bed", 32 * 16 + 192 + 16 * a, y + 192, 90) for a in (-.5, 1.5) for y in (248, 296, 344, 392, 424, 584, 632, 680, 728, 760)]
    + [_t("Dog_House", 527, 911, 0, 16), _t("Church_Path", 470, 916), _t("Flower_Row", 500, 940), _t("Flower_Row", 540, 880), _t("Tulip_Row", 328, 744), _t("Tulip_Row", 328, 840), _t("Tulip_Row", 536, 552), _t("Flower_Row", 372, 372)])
_g = lambda f, y, d=0: ("gate_wall/Guard_%s.glb" % f, 96 - d, y, 0, 90, 1)
# 637 the north gate of Mercator (way to Mir's tower), read on the picture with a cell raster: the gate in the west wall (face x 48) leads to 457; the gate and the low walls are the pieces of 454,
# two thick round towers without canopy (recipes/north_gate.py), north of them the tall city wall; paving on the plaza, a moat in the south and east, the river with a bridge of logs in the north
_n = lambda f, y, z=32, x=48: (f, x, y, z, 90, 1)
EXTRA[637] = dict(town=True, paved=True, beds=False, moat=True, sea=1, water=[(x, y) for x in range(-9, 20) for y in range(32, 42)] + [(x, y) for x in range(10, 20) for y in range(24, 32)],
    cells={**{(x, y): ("g", 2) for x in range(-9, 3) for y in range(-9, 32)}, **{(3, y): ("d", 2) for y in range(10, 18)}, **{(2, y): ("d", 2) for y in range(18, 32)}, (3, 30): ("d", 2), (3, 31): ("d", 2), **{(x, y): ("d", 2) for x in range(12, 16) for y in range(10, 24) if (x, y) not in ((12, 15), (12, 16), (12, 17), (15, 10))}}, bridge=[(x, y) for x in (9, 10, 11) for y in (7, 8)], bridge_z=32, bridge_yaw=90,
    items=[_n("gate_wall/Guard_Gate.glb", 392), _n("gate_wall/Guard_Wall_A.glb", 312), _n("gate_wall/Guard_Wall_B.glb", 472), ("north_gate/North_Tower_N.glb", 40, 248, 32, 0, 1), ("north_gate/North_Tower_S.glb", 36, 488, 16, 0, 1)]
    + [_n("city_wall/City_Wall_64.glb", y) for y in (216, 152, 88, 24, -40)])
EXTRA[637]["exits"] = {457: dict(at=[74, 392], dir=[1, 0], zone=[12, 356, 54, 72], z=32)}      # through the gate, as at 454
# 457 between the north gate and the wood: behind the path rises a bare mountain of rock (drawn up to about 144 above the path, highest on the left, falling away to the right), no trees on it
_PEAK = {x: p for x, p in zip(range(-9, 23), [7, 8, 9, 9, 10, 10, 11, 11, 11, 11, 12, 12, 12, 13, 13, 12, 11, 10, 10, 10, 11, 12, 12, 11, 10, 9, 8, 8, 7, 7, 6, 6])}      # ridge read on the drawing: high on the left, a saddle, a second hump, falling away to the right
_hill = lambda x, y: max(5, round((min(6 + 2 * (4 - y), _PEAK[x]) if y >= 1 else _PEAK[x] - 1.4 * (1 - y)) + ((x * 7 + y * 13) % 3 - 1) * .7))      # up to the ridge (row 1), down again behind it: bare rock, no flat terraces
EXTRA[457] = dict(bare=True, cells={**{(x, y): ("r", _hill(x, y)) for x in range(-9, 23) for y in range(-9, 5)}, **{(x, 16): ("g", 1) for x in range(5, 20)}})      # row 16 is the edge of the map, not a cliff
# 458 the wood before the way to Mir's tower: the sea lies beside the beach in the south east (the waves are drawn on the last row of sand, x 36)
EXTRA[458] = dict(sea=0, water=[(x, y) for x in range(37, 51) for y in range(13, 46)], cells={(x, y): ("d", 1) for x in (27, 28) for y in (22, 23)})      # the path south to 464 runs on past the bush (user 2026-12-25: 'hier fehlt ein Stueck Weg')
# 636 the rocky arch over the river north of Mercator (between 630 and 637; the drawing is the twin of 638): the city wall with three towers along the west (face x 48), the wall with
# embrasures along the north (face y 0), the river along both walls with two fountain ladies, five carved piers, the 'arch' = steps of turf over the river (earth sides, no rock)
def _fill(a, b):              # wall pieces of 64 and 16 from a to b along y (face x 48, looking east)
    out = []
    while b - a >= 64: out.append(("city_wall/City_Wall_64.glb", 48, a + 32, 16, 90, 1)); a += 64
    while b - a >= 16: out.append(("city_wall/City_Wall_16.glb", 48, a + 8, 16, 90, 1)); a += 16
    return out
_tw = (16, 200, 472, 712)      # round towers with the banner (recipes/north_gate.py Wall_Tower), read on the picture: the corner, cells 12.5, 29.5, 44.5
EXTRA[636] = dict(wall_x=48, ring_trees=.12, cells={**{(x, y): ("g", 1) for x in range(-9, 3) for y in range(-9, 59)}, **{(x, y): ("g", 1) for x in range(3, 28) for y in range(-9, 0)},
        **{(x, y): ("g", 1) for x in range(3, 19) for y in (0, 1)}, **{(x, y): ("g", 3) for x in (6, 7) for y in (26, 27, 28)}, **{(x, y): ("g", 3) for x in (11, 12, 13) for y in (26, 27)},
        (11, 25): ("g", 1), (12, 25): ("g", 1), **{(x, y): ("w", 1) for x in (8, 9, 10) for y in (27, 28)}, (8, 28): ("g", 4), (3, 3): ("g", 1), (3, 4): ("g", 1), (4, 3): ("g", 1), (5, 2): ("w", 1), (3, 31): ("g", 1), (7, 18): ("g", 1), (7, 26): ("g", 3),
        (11, 6): ("g", 1), (16, 32): ("g", 1), (17, 32): ("g", 1), (18, 32): ("g", 1)},
    items=[("north_gate/Wall_Tower.glb", 48, y, 16, 90, 1) for y in _tw] + _fill(32, 184) + _fill(216, 456) + _fill(488, 696) + _fill(728, 808) + [("north_gate/Rock_Bridge.glb", 144, 432, 0, 0, 1)]
    + [("city_wall/City_Wall_Holes.glb", 104, 0, 16, 0, 1), ("city_wall/City_Wall_Holes.glb", 216, 0, 16, 0, 1), ("city_wall/City_Wall_64.glb", 304, 0, 16, 0, 1), ("city_wall/City_Wall_64.glb", 368, 0, 16, 0, 1)]
    + [("outdoor_things/Carved_Pier.glb", 16 * x + 8, 16 * y + 8, 16, 0, 1.3) for x, y in ((3, 3), (11, 6), (7, 18), (3, 31), (16, 32))]
    + [("town_things/Fountain_Lady.glb", 100, 86, 0, 135, 1), ("town_things/Fountain_Lady.glb", 152, 636, 0, 135, 1)])      # fountain ladies: both look to the south west, the lower one in the middle of its pond (user 2026-12-25)
# the way to Mir's tower (area mir): 465 the sea lies at the foot of the cliff all along the south east; 475 the tower itself (recipes/mir_tower.py), its door leads to 751
EXTRA[465] = dict(sea=0, water=[(x, y) for y in range(-14, 74) for x in range(24 if y < 18 else 20 if y < 24 else 18 if y < 42 else 17 if y < 48 else 15, 40)])
EXTRA[475] = dict(sea=0, cells={(x, y): ("g", 1) for x in range(2, 16) for y in range(4, 14) if (x, y) not in ((9, 13), (10, 13))}, clear=(-110, 10, 266, 226), items=[("mir_tower/Mir_Tower.glb", 161, 221.5, 16, 0, 1)], exits={751: dict(at=[161, 226], dir=[0, 1], zone=[145, 196, 32, 28], z=32)})
EXTRA[454] = dict(level=0, items=[_g("Gate", 352), _g("Tower", 264), _g("Tower", 456), _g("Wall_A", 208), _g("Wall_B", 144), _g("Wall_A", 80), _g("Wall_B", 16), _g("Wall_B", 512), _g("Wall_A", 576), _g("Wall_B", 640), _g("Wall_A", 704), _g("Wall_B", 296, 1.5), _g("Wall_A", 416, 1.5)],
    exits={633: dict(at=[122, 352], dir=[1, 0], zone=[60, 316, 54, 72], z=0)})
PEOPLE = {2: ("massan_contrast/massan_villager/Massan.glb", 32), 71: ("massan_contrast/massan_woman/ochre/Massan.glb", 32), 47: ("massan_contrast/massan_child/Massan_Kind.glb", 21), 14: ("massan_animals/Dog.glb", 16), 15: ("massan_animals/Chicken.glb", 12),
    64: ("massan_contrast/massan_villager/gumi/Gumi.glb", 32), 49: ("massan_contrast/massan_woman/Gumi.glb", 32), 65: ("massan_contrast/massan_child/gumi/Gumi_Kind.glb", 21), 1: ("old_man/OldMan.glb", 30), 50: ("castle_folk/Soldier.glb", 34)}
PEOPLE.update({t: ("townsfolk/%s.glb" % f, h) for t, f, h in ((3, "Boy", 22), (11, "Man_Red", 32), (12, "Woman_Red", 32), (13, "Girl", 22), (63, "Old_Woman", 28), (79, "Woman_Brown", 32), (80, "Man_Brown", 32), (107, "Woman_Blond", 32), (115, "Old_Man_Yellow", 30), (116, "Man_Blue", 32), (117, "Cook", 32), (121, "Sailor", 32))})
FOES = {4: "orc", 5: "orc", 6: "orc", 60: "slime", 61: "slime", 62: "slime", 7: "monsters/Worm_Green.glb", 8: "monsters/Worm_Red.glb", 54: "monsters/Mushroom_Green.glb", 57: "monsters/Giant_Violet.glb"}
FIGURES_OF = {601: 603, 449: 0}                # Gumi after the rescue; the scene at the boulder is over
SHOWN = {637, 457, 426, 431, 432, 433, 436, 424, 425, 427, 434, 435, 440, 428, 437, 601, 453, 452, 449, 445, 446, 451, 450, 448, 447, 455, 456, 454, 633, 630, 438, 439, 610, 31, 32, 638, 636, 641, 183, 464, 465, 475, 458}      # rooms under the open sky: no house doors
SAME = {434: 427, 435: 427, 438: 427, 439: 427, 437: 428, 452: 453, 448: 450, 456: 446}      # one map, one ground

def landing(G, items, E, rnd):
    """148, where the great bird sets Nigel down: a ledge 128 above a wooded valley, a cliff behind it with the way into King Nole's cave, the grey altar in the south.  The map only knows the ledge; the rest is ours (2026-12-24)"""
    G.clear(); items.clear(); E.clear(); ledge = {(x, y) for x in range(18, 22) for y in range(20, 35)} | {(x, y) for x in range(14, 18) for y in range(29, 35)} | {(17, 21), (17, 22)}; ledge -= {(21, 20), (21, 32), (21, 33)}
    for x in range(0, 44):
        for y in range(2, 54):
            if (x, y) in ledge: G[(x, y)] = ["d", 8]; continue
            t = 1.3 * math.sin(y * .7) + 1.1 * math.sin(y * .31 + 2); u = 1.2 * math.sin(x * .8 + 1)
            if y <= 34 and (x <= 17 and y <= 28 or x <= 13) or y <= 19 and x <= 22 + t: h = 12 if 14 <= x <= 17 and 19 <= y <= 25 else 21 if x < 12 + t else 17
            elif y > 34 and x < 9 + u: h = 16 if y < 40 + t else 7 if y < 45 + t else 0
            elif x <= 23 + t * .6 and y < 34: h = 4 if x > 21 else 0
            elif 34 < y < 37 + u * .5 and x < 21: h = 4
            else: h = 0
            G[(x, y)] = ["r", h] if h else ["g", 0]
    for (x, y), v in G.items():
        near = max(G.get((x + a, y + b), v)[1] for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2))
        if v[0] == "g" and (x + y) % 2 == 0 and near == 0 and rnd.random() < .62: items.append(["massan_square/Pine.glb", x * 16 + 8 + rnd.uniform(-4, 4), y * 16 + 8 + rnd.uniform(-4, 4), 0, rnd.randrange(360), round(rnd.uniform(.9, 1.35), 2)])
    items += [["swamp_things/Cave_Arch_Ochre.glb", 285, 352, 128, 90, 1], ["nole_things/Altar.glb", 264, 504, 128, 0, 1], ["massan_angel/Angel_Statue.glb", 264, 504, 160, 90, 1]]
    E.append(dict(to=149, at=[262, 352], dir=[1, 0], zone=[236, 330, 46, 44], z=128)); return [[x, y, 8] for x in range(13, 18) for y in (21, 22)]

def room(n):
    R = rd.classify(rd.load(ROM, n)); C = R["cells"]; wet.first(n, C); g, r, pa, pb, pal = R["planes"]; tp = romrender.tile_cache(g["tiles"]); rnd = random.Random(n); ex = EXTRA.get(n, {})
    wet_at = lambda x, y, h: rd.kind_of(rd.ground_colour(pb, tp, pal, x, y, h)) == "water"
    near8 = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
    P = {}                                                                    # plants stand a little south east of the middle of their cell
    for q in json.load(open(os.path.join(LS, "data", "plants.json")))["rooms"].get(str(n), []): P[(math.floor(q[1] / 16 - .3) - 12, math.floor(q[2] / 16 - .3) - 12)] = (q[0], q[3])
    ex_cells = {(d[0], d[1]) for d in R["doors"]}; xs = [k[0] for k in C if k not in ex_cells]; ys = [k[1] for k in C if k not in ex_cells]
    import collections
    cx, cy = collections.Counter(xs), collections.Counter(ys); X = [x for x in sorted(cx) if cx[x] > 5]; Y = [y for y in sorted(cy) if cy[y] > 5]; x0, x1, y0, y1 = X[0], X[-1], Y[0], Y[-1]; G = {}
    cls = {p: q.get("obj", {}).get(p) or q["cls"] for q in R["groups"] for p in q["cells"]}
    fence = []; door_h = {p: min([C[d]['h'] for d in q['doors'] if d in C] or [0]) for q in R['groups'] if q['cls'] in ('house', 'tower') for p in q['cells']}
    sandy = lambda q: not ex.get("town") and n != 601 and q is not None and q[0] - q[1] < 23 and q[2] > 58 and q[0] > 140
    void = set(); boxes = ex.get("boxes", []); beds = []; under = {}
    for f, a, b, c, d, z, w in boxes:
        for x in range(math.floor(a / 16 + .01), math.ceil(c / 16 - .01)):
            for y in range(math.floor(b / 16 + .01), math.ceil(d / 16 - .01)): under[(x, y)] = z / 16
    for k, c in C.items():
        kind = {"grass": "g", "dirt": "d", "water": "w"}[c["kind"]]
        near_ = [C[(k[0] + a, k[1] + b)]["h"] for a, b in near8 if (k[0] + a, k[1] + b) in C and not C[(k[0] + a, k[1] + b)]["blk"]]
        if k in under and c["blk"]: G[k] = ["g", under[k]]
        elif c["blk"] and "level" in ex and k not in P: G[k] = ["g", ex["level"]]; beds += [k] if c["h"] == ex["level"] + 1 and ex.get("town") else []
        elif c["blk"] and ex.get("town") and k not in P and cls.get(k) != "cliff" and near_ and 0 < c["h"] - min(near_) <= 1: G[k] = ["g", min(near_)]; beds.append(k)
        elif k in P: G[k] = ["g", P[k][1] / 16]
        elif c["blk"] and c["h"] >= 15: void.add(k)                              # an invisible barrier at the edge of the room, nothing is drawn there
        elif c["blk"]:
            low = [C[(k[0] + a, k[1] + b)]["h"] for a, b in near8 if (k[0] + a, k[1] + b) in C and not C[(k[0] + a, k[1] + b)]["blk"]]; what = cls.get(k)
            if what in ("house", "tower"): G[k] = ["d", door_h.get(k, min(low) if low else c["h"])]
            elif what in ("pine", "bush", "fence", "mixed") and any((k[0] + a, k[1] + b) in P for a, b in near8) and c["h"] - (min(low) if low else c["h"] - 2) <= 2.5: G[k] = ["g", 0]; P[k] = ("wood", 16 * max(0, c["h"] - 2))      # forest without a listed plant
            elif ex.get("fence") and what == "fence" and low and c["h"] - min(low) == 2: G[k] = ["g", min(low)]; fence.append(k)
            elif low and c["h"] <= min(low): G[k] = [kind if kind != "w" else "g", c["h"]]          # closed to walkers, but level ground
            else: G[k] = ["w", 0] if any(wet_at(*k, h) for h in (0, 1)) else ["r", c["h"]]
        else: G[k] = ["d" if kind == "w" else "s" if kind == "d" and sandy(c["col"]) else kind, c["h"]]
    # hedge tops and the crown of the big tree can be walked on in the original: their cells are ground with a plant on it
    listed = dict(P)
    for turn in range(3):
        new = {}
        for k, v in G.items():
            if k in P or v[0] != "g": continue
            q = [P[(k[0] + a, k[1] + b)] for a, b in near8 if (k[0] + a, k[1] + b) in P and P[(k[0] + a, k[1] + b)][0] in ("bush", "bigtree", "crown") and P[(k[0] + a, k[1] + b)][1] < 16 * v[1]]
            q = [w for w in q if w[0] != "bush" or turn < 2 and v[1] - w[1] / 16 == 1]; q.sort(key=lambda w: w[0] == "bush")
            if q and (C[k]["h"] - q[0][1] / 16) in (1, 2, 3): new[k] = ("crown" if q[0][0] in ("bigtree", "crown") else "bush", q[0][1])
        if not new: break
        for k, v in new.items(): P[k] = v; G[k] = [G[k][0], v[1] / 16]
    todo = {k for k in P if k in G}; done = {k for k in G if k not in P and G[k][0] != "r"}      # the ground under a wood goes on level from the open ground beside it
    while todo and done:
        new = {k: min(G[(k[0] + a, k[1] + b)][1] for a, b in N4 if (k[0] + a, k[1] + b) in done) for k in todo if any((k[0] + a, k[1] + b) in done for a, b in N4)}
        if not new: break
        for k, h in new.items(): G[k][1] = h; P[k] = (P[k][0], 16 * h)
        todo -= set(new); done |= set(new)
    for _ in range(4):                                                        # beach: foam at the water reads as lawn, stones as path
        for k in [k for k, v in G.items() if v[0] in "gd" and k not in P]:
            q = [G.get((k[0] + a, k[1] + b), "?") for a, b in near8]; n_s = sum(v[0] == "s" and v[1] == G[k][1] for v in q)
            if n_s >= (3 if G[k][0] == "g" or k in ex_cells else 5): G[k][0] = "s"
    beach = sum(v[0] == "s" and v[1] == 0 for v in G.values()) > 20
    if beach:                                                                 # a beach room: open ground at sea level is sand, closed ground there the sea; one step up is lawn wherever the lawn hides what the back picture shows
        for k, v in G.items():
            if k in P or k not in C: continue
            if v[1] == 0: v[0] = "w" if C[k]["blk"] else "s"
            elif v[0] == "s" or v[0] == "d" and (rd.kind_of(rd.ground_colour(pa, tp, pal, *k, v[1])) == "grass" or C[k]["kind"] == "water" or sandy(C[k]["col"])): v[0] = "g"
    if "level" in ex:
        for k in G: G[k][1] = ex["level"] if G[k][0] in "gd" else G[k][1]
    for k in ex.get("water", []): G[k] = ["w", ex.get("sea", 0)]
    for k, v in ex.get("cells", {}).items(): G[k] = list(v)                    # cells by hand: [kind, height]
    for k in ex.get("bridge", []): G[k] = ["w", ex.get("sea", G.get(k, [0, 0])[1])]
    gap = {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)} - set(G)
    while gap:                                                                # a gap = one piece of water or rock
        st = [gap.pop()]; comp = set(st)
        while st:
            x, y = st.pop()
            for a, b in N4:
                q = (x + a, y + b)
                if q in gap: gap.remove(q); comp.add(q); st.append(q)
        near = [G[(x + a, y + b)] for x, y in comp for a, b in N4 if (x + a, y + b) in G]; h = [v[1] for v in near if v[0] != "r"] or [v[1] for v in near] or [0]
        lo = ex.get("sea", int(min(h))); blue = {q: wet_at(*q, lo) for q in comp}; n_blue = sum(blue.values())
        if ex.get("gap") == "w" or n_blue > .85 * len(comp): blue = dict.fromkeys(comp, True)
        elif n_blue < .06 * len(comp): blue = dict.fromkeys(comp, False)
        else:                                                                 # river and cliff in one gap: every cell by its picture, single cells follow their neighbours; a bank painted brown at the river belongs to the water
            for _ in range(4): blue = {q: (sum(blue.get((q[0] + a, q[1] + b), blue[q]) for a, b in near8) + blue[q]) >= 4 for q in blue}
            blue = {q: blue[q] or any(blue.get((q[0] + a, q[1] + b), False) for a, b in near8) for q in blue}      # the painted bank is water too
        sands = [v for v in near if v[0] == "s"]; seen = {q: any(rd.ground_colour(pb, tp, pal, *q, k) is not None for k in (lo, lo + 1)) for q in comp}
        for q in comp: G[q] = ["w", lo] if blue[q] else ["r", max(h) + ex.get("ridge", 2.0)] if seen[q] and q not in void and "level" not in ex and not beach else ["?", 0]
    reeds = wet.ground(n, C, G, P)
    if beach:                                                                 # nothing drawn beside sand or sea: whichever of them is nearer goes on
        low_ = [k for k, v in G.items() if v[0] in "sw" and v[1] == 0]; land_ = [k for k, v in G.items() if v[0] in "gd"]; dd = lambda k, L: min(((k[0] - a) ** 2 + (k[1] - b) ** 2, G[(a, b)][0] == "s") for a, b in L)
        for k in [k for k, v in G.items() if v[0] == "?"]:
            q = dd(k, low_)
            if q[0] <= dd(k, land_)[0]: G[k] = ["s" if q[1] else "w", 0]
    todo = [k for k, v in G.items() if v[0] == "?"]                          # nothing drawn: goes on like the land beside it
    while todo:
        new = {}
        for k in todo:
            q = [G[(k[0] + a, k[1] + b)] for a, b in N4 if (k[0] + a, k[1] + b) in G and G[(k[0] + a, k[1] + b)][0] in "gds"]
            if q: w = max(q, key=lambda v: (v[0] == "s", v[1])); new[k] = ["s" if w[0] == "s" else "g", w[1]]
        if not new:
            for k in todo: G[k] = ["g", 0]
            break
        for k, v in new.items(): G[k] = v
        todo = [k for k in todo if k not in new]
    reeds = wet.ground(n, C, G, P)
    # exits: the record's cell is the first of the passage; it leaves the map on the nearest side
    way = []; E = []; conns = [c for c in roomgraph.read(R["rom"])["conns"] if n in (c["r1"], c["r2"])]
    for c in conns:
        x, y, to, tx, ty = (c["x1"], c["y1"], c["r2"], c["x2"], c["y2"]) if c["r1"] == n else (c["x2"], c["y2"], c["r1"], c["x1"], c["y1"]); x -= 12; y -= 12
        d = {(1, 0): x1 - x, (-1, 0): x - x0, (0, 1): y1 - y, (0, -1): y - y0}; s = min(d, key=d.get)
        by_hand = {**ex.get("exits", {}), **wet.EXITS.get(n, {})}
        if to in by_hand and n in wet.WALK and to in wet.WALK:                # along the boards to their end
            r0, my, parts = wet.WALK[n]; e = dict(by_hand[to], to=to); west = e["dir"][0] > 0; end = min(p[0] for p in parts) if west else max(p[1] for p in parts); e["zone"] = [end + 14 - 60 if west else end - 14, my - 24, 60, 48]; e["at"] = [end + 12 if west else end - 12, my]; E.append(e)
            way += [[cx, cy, 1] for cx in (range(end // 16, 1) if west else range(29, end // 16)) for cy in (my // 16 - 1, my // 16)]; continue
        if to in by_hand: E.append(dict(by_hand[to], to=to)); continue
        if d[s] > 3 or ex.get("town") and to not in (454, 630, 633, 636, 638, 641, 439, 183, 31, 32): continue                                                 # a cave or a tree in the middle of the room: later
        run = [(x, y)]; u = (abs(s[1]), abs(s[0]))
        for sg in (1, -1):
            q = (x + sg * u[0], y + sg * u[1])
            while q in ex_cells and len(run) < 6: run.append(q); q = (q[0] + sg * u[0], q[1] + sg * u[1])
        mx = sum(q[0] for q in run) / len(run) * 16 + 8; my = sum(q[1] for q in run) / len(run) * 16 + 8; edge = {(1, 0): x1 * 16 + 16, (-1, 0): x0 * 16, (0, 1): y1 * 16 + 16, (0, -1): y0 * 16}[s]; w = len(run) * 8 + 6
        z = 16 * next((G[(q[0] - s[0] * k, q[1] - s[1] * k)][1] for k in range(1, 6) for q in run if (q[0] - s[0] * k, q[1] - s[1] * k) in G and G[(q[0] - s[0] * k, q[1] - s[1] * k)][0] in "dsg"), 0)
        at = [edge - s[0] * 6 if s[0] else mx, edge - s[1] * 6 if s[1] else my]; zone = [min(edge, edge + s[0] * 60) if s[0] else mx - w, min(edge, edge + s[1] * 60) if s[1] else my - w, 60 if s[0] else 2 * w, 60 if s[1] else 2 * w]
        zone[0] += 14 * s[0]; zone[1] += 14 * s[1]; q = run[0]
        while (q[0] + s[0], q[1] + s[1]) in C: q = (q[0] + s[0], q[1] + s[1])
        i = 0 if s[0] else 1; last = 16 * q[i] + (16 if s[i] > 0 else 0); back = ((zone[i] if s[i] > 0 else zone[i] + 60) - last) * s[i] + 8       # the passage may end before the edge of the map: the zone starts 8 before its end
        if back > 0: zone[i] -= s[i] * back; at[i] = min(at[i] * s[i], last * s[i] - 28) * s[i]
        E.append(dict(to=to, at=at, dir=[-s[0], -s[1]], zone=zone, z=z))
        wide = list(run)
        for sg in (1, -1):                                                    # as wide as the path inside
            q = (run[0][0] + sg * u[0], run[0][1] + sg * u[1])
            while len(wide) < 5 and (q in wide or all(G.get((q[0] - s[0] * k, q[1] - s[1] * k), "?")[0] == "d" and G[(q[0] - s[0] * k, q[1] - s[1] * k)][1] * 16 == z for k in (1, 2, 3))): wide += [q] if q not in wide else []; q = (q[0] + sg * u[0], q[1] + sg * u[1])
        for q in wide:                                                        # the path runs on through the ring
            for k in range(-2, RING + 3): p = (q[0] + s[0] * k, q[1] + s[1] * k); G[p] = ["s" if G.get((q[0] - 3 * s[0], q[1] - 3 * s[1]), "d")[0] == "s" else "d", z / 16] if not (x0 <= p[0] <= x1 and y0 <= p[1] <= y1 and p in G and G[p][0] != "g") else G[p]
        if E[-1]["to"] == to and to not in by_hand:                           # user 2026-12-24: 'erst bei dem kleinen Ueberstand': he walks the whole way, the change comes where the path leaves the lawn
            i = 0 if s[0] else 1; lawn = 16 * ((x1 + RING + 1) if s == (1, 0) else (x0 - RING) if s == (-1, 0) else (y1 + RING + 1) if s == (0, 1) else (y0 - RING)); e = E[-1]; m = [sum(q[j] for q in wide) / len(wide) * 16 + 8 for j in (0, 1)]; hw = len(wide) * 8 + 4
            e["zone"][i] = lawn + 6 if s[i] > 0 else lawn - 6 - 60; e["zone"][i + 2] = 60; e["zone"][1 - i] = m[1 - i] - hw; e["zone"][3 - i] = 2 * hw; e["at"][i] = lawn + s[i] * 14; e["at"][1 - i] = m[1 - i]
            way += [[q[0] + s[0] * k, q[1] + s[1] * k, z / 16] for q in wide for k in range(-3, RING + 7)]
    inner = {k for k in G if x0 <= k[0] <= x1 and y0 <= k[1] <= y1}; path = {k for k, v in G.items() if v[0] in "ds"}; items = []
    for x in range(x0 - RING, x1 + RING + 1):
        for y in range(y0 - RING, y1 + RING + 1):
            if (x, y) in G: continue
            v = G[(min(x1, max(x0, x)), min(y1, max(y0, y)))]; v = ["w", 0] if any(wet_at(x, y, h) for h in (0, 1)) and n not in (426, 433) else v; v = wet.ring(n, x, y, (x0, x1, y0, y1)) or v; G[(x, y)] = ["g" if v[0] == "d" else v[0], v[1]]
            far = max(x0 - x, x - x1, y0 - y, y - y1)
            if G[(x, y)][0] == "g" and not any((x + a, y + b) in path for a in range(-1, 2) for b in range(-1, 2)) and (x + y) % 2 == 0 and rnd.random() < (.75 if far > 1 else .25) * ex.get("ring_trees", 1): items.append(["massan_square/Pine.glb", x * 16 + 8 + rnd.uniform(-3, 3), y * 16 + 8 + rnd.uniform(-3, 3), 16 * v[1], rnd.randrange(360), round(rnd.uniform(.9, 1.15), 2)])
    for (tx, ty), (kind, tz) in P.items():                                    # the foot of a big tree is a block of 48 in the map: no rock under it (user 2026-12-24)
        if kind == "bigtree":
            if any(G.get((tx + a, ty + b), "g")[0] == "d" for a in range(-4, 5) for b in range(-4, 5)):      # trodden earth under it, as drawn, where a path leads to it
                for x in range(tx - 2, tx + 2):
                    for y in range(ty - 2, ty + 2):
                        if G.get((x, y), "w")[0] in "gr" and abs(G[(x, y)][1] * 16 - tz) <= 64: G[(x, y)] = ["d", tz / 16]
            for x in range(tx - 3, tx + 4):
                for y in range(ty - 3, ty + 4):
                    if (x, y) in G and 0 < G[(x, y)][1] * 16 - tz <= 64 and G[(x, y)][0] != "w": G[(x, y)] = ["d" if any(G.get((x + a, y + b), "g")[0] == "d" for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2)) else "g", tz / 16]
    for _ in range(3 if beach else 0):                                        # single wet cells and narrow notches in the sand
        for k in [k for k, v in G.items() if v[0] == "w" and any(all(any(G.get((k[0] + sg * a * i, k[1] + sg * b * i), "?")[0] == "s" for i in (1, 2, 3)) for sg in (1, -1)) for a, b in ((1, 0), (0, 1)))]: G[k] = ["s", 0]
    for k, (kind, z) in P.items():
        x, y = k[0] * 16 + 8, k[1] * 16 + 8
        if kind == "pine": items.append(["massan_square/Pine.glb", x, y, z, (k[0] * 53 + k[1] * 97) % 360, 1])
        elif kind == "bush": items.append(["massan_square/Shrub.glb", x, y, z, 90 * ((k[0] + 2 * k[1]) % 4), 1])
        elif kind == "bigtree": items.append(["big_things/Big_Tree.glb", x - 4, y - 4, z, 0, .44])
    wet.things(n, G, items, reeds, (x0, x1, y0, y1))
    if beach or "sea" in ex:                                                  # one sea level (steps in it stood out as walls)
        for v in G.values():
            if v[0] == "w": v[1] = ex.get("sea", 0)
    for _ in range(6):                                                        # narrow steps in a rock (up to 3 cells) go up into the wall behind them: no straight ledges
        up = {}
        for k, v in G.items():
            if v[0] != "r": continue
            for a, b in N4:
                hi = next((G[(k[0] + a * i, k[1] + b * i)] for i in (1, 2, 3) if G.get((k[0] + a * i, k[1] + b * i), v)[1] != v[1]), None); lo_ = next((G[(k[0] - a * i, k[1] - b * i)] for i in (1, 2, 3) if G.get((k[0] - a * i, k[1] - b * i), v)[1] != v[1]), None)
                if hi and lo_ and hi[0] == "r" and v[1] < hi[1] <= v[1] + 4 and lo_[1] < v[1]: up[k] = max(up.get(k, 0), hi[1])
        if not up: break
        for k, h in up.items(): G[k] = ["r", h]
    for k, v in G.items():                                                    # wood on the flat back of the rocks
        if v[0] == "r" and not ex.get("bare") and sum(k) % 2 == 0 and all(G.get((k[0] + a, k[1] + b), "?") == v for a in (-1, 0, 1) for b in (-1, 0, 1)) and rnd.random() < .5: items.append(["massan_square/Pine.glb", k[0] * 16 + 8 + rnd.uniform(-3, 3), k[1] * 16 + 8 + rnd.uniform(-3, 3), 16 * v[1], rnd.randrange(360), round(rnd.uniform(.85, 1.15), 2)])
    if n == 148: way = landing(G, items, E, rnd)
    line = set(fence)
    for k in fence:
        along = (k[0] + 1, k[1]) in line or (k[0] - 1, k[1]) in line; items.append(["massan_square/%s.glb" % ("FenceB" if sum(k) % 2 else "Fence"), k[0] * 16 + 8, k[1] * 16 + 8, 16 * G[k][1], 180 if along else 90, 1])
    for e in roomgraph.read(R["rom"])["entities"].get(n, []):
        if e["type"] == 102: x, y = e["x"] - 12, e["y"] - 12; items.append(["outdoor_things2/Signpost.glb", x * 16 + 8, y * 16 + 8, 16 * G.get((x, y), [0, 0])[1], 0, 1])
    if "clear" in ex: a, c, b, d = ex["clear"]; items = [i for i in items if not (i[0].endswith("Pine.glb") and a - 10 < i[1] < b + 10 and c < i[2] < d)]      # no wood inside a building
    if "lay" in ex:                                          # lawn only where the picture has beds, paving in the rest of the court
        for k in G:
            if x0 <= k[0] <= x1 and y0 <= k[1] <= y1 or k in C: G[k] = ["g" if any(a <= k[0] < c and b <= k[1] < d for a, b, c, d in ex["lay"]) else "d", 0]
    if ex.get("beds") is False: beds.clear()                 # 31: the raised blocks there are steps and the monument, no tulips (user 2026-12-24)
    if ex.get("rows"):                                       # the park round the castle: no wild wood, straight rows with the same distance
        items = [i for i in items if not i[0].endswith("Pine.glb")]; st = ex["rows"]; a, c, b, d = ex.get("clear", (0, 0, 0, 0))
        for i in range(math.ceil(16 * (x0 - RING) / st), math.floor(16 * (x1 + RING + 1) / st) + 1):
            for j in range(math.ceil(16 * (y0 - RING) / st), math.floor(16 * (y1 + RING + 1) / st) + 1):
                x, y = i * st + 4, j * st + 4; k = (int(x // 16), int(y // 16))
                if (k[0] < x0 or k[0] > x1 or k[1] < y0 or k[1] > y1) and all(G.get((k[0] + u, k[1] + v), ["g", 0])[0] == "g" for u in (-1, 0, 1) for v in (-1, 0, 1)) and k in G and not (a - 14 < x < b + 14 and c < y < d + 8): items.append(["massan_square/Pine.glb", x, y, 16 * G[k][1], 0, .95])
    if "wall_x" in ex:                                       # trees drawn at the foot of a wall stood inside it: they move in front of its face, or go where the river runs there
        wx = ex["wall_x"]; items = [i if not (i[0].endswith("Pine.glb") and i[1] < wx + 6) else [i[0], wx + 9, *i[2:]] for i in items if not (i[0].endswith("Pine.glb") and i[1] < wx + 6 and G.get((int((wx + 9) // 16), int(i[2] // 16)), ["w"])[0] == "w")]
    items += [list(i) for i in ex.get("items", [])]; b = sorted(ex.get("bridge", []))
    if b and ex.get("bridge_z", 0) is not None: items.append(["outdoor_things2/Log_Bridge.glb", 8 * (b[0][0] + b[-1][0] + 1), 8 * (b[0][1] + b[-1][1] + 1), ex.get("bridge_z", 0), ex.get("bridge_yaw", 0), 1])
    for f, a, b_, c, d, z, w in boxes: items.append([f, (a + c) / 2, (b_ + d) / 2, z, w, 1])
    for x, y in beds:                                                          # flower beds the walker cannot enter: a row of tulips on every third cell
        run = x
        while (run - 1, y) in beds: run -= 1
        if (x - run) % 3 == 1 and not any(abs(i[1] - x * 16 - 8) < 30 and abs(i[2] - y * 16 - 8) < 20 and "Tulip" in i[0] for i in items): items.append(["outdoor_things/Tulip_Row.glb", x * 16 + 8, y * 16 + 8, 16 * G[(x, y)][1] + 1, 0, 1])
    rom = R["rom"]; stats = {}; q = 0x1B6F0
    while rom[q] != 0xFF: stats[rom[q]] = [rom[q + 1], rom[q + 4] & 0x7F, rom[q + 3]]; q += 6      # health, attack, gold
    people = []; foes = []; from_ = FIGURES_OF.get(n, n)
    for e in roomgraph.read(rom)["entities"].get(from_, []) if from_ else []:
        x, y, t = (e["x"] - 12) * 16 + 8 + 8 * e["half_x"], (e["y"] - 12) * 16 + 8 + 8 * e["half_y"], e["type"]; k = (int(x // 16), int(y // 16)); z = 16 * C[k]["h"] if k in C else 16 * e["z"]; face = [math.pi, math.pi / 2, 0, -math.pi / 2][e["orient"]]
        if t in FOES: foes.append([FOES[t], t, x, y, z, face] + stats.get(t, [2, 1, 1]))
        elif t in PEOPLE and k in C: people.append([PEOPLE[t][0], x, y, z, face, "roam" if t in (14, 15) and e["behaviour"] in (1, 4) else "stroll" if e["behaviour"] in (1, 4, 121, 46) else "stand", PEOPLE[t][1], .45 + .25 * e["speed"], e["orient"], e["dialogue"]])
    wm = json.load(open(os.path.join(LS, "tools", "worldmap", "map_overworld.json")))["rooms"].get(str(n)); tuft = {}
    says = {d: {k: v for k, v in q.items() if k in ("lines", "yes", "no") and v} for d, q in room_talk.read(rom, n, 5 if from_ != n else None).items() if q["lines"]} if from_ and people else {}      # what they say at the first visit (message numbers, tools/room_talk.py)
    houses = []                                                               # doors of houses: floor type 4 = the house lies west of its door cell, 1 = north of it
    for c in conns:
        x, y, to = (c["x1"], c["y1"], c["r2"]) if c["r1"] == n else (c["x2"], c["y2"], c["r1"]); k = (x - 12, y - 12); ft = C.get(k, {}).get("ft")
        if to not in SHOWN and to not in ex.get("exits", {}) and ft in (1, 4): houses.append(dict(room=to, cell=list(k), dir=[1, 0] if ft == 4 else [0, 1], z=16 * C[k]["h"]))
    if n == 601:                                                              # the way up behind the tavern and the look-out (user 2026-12-24): steps and ledge at their heights, free of plants, the two stone figures
        way_ = {(x, 10) for x in range(28, 32)} | {(11, y) for y in range(28, 35)} | {(10, y) for y in range(28, 35)} | {(12, 28), (12, 29)}
        for k in way_:
            if k in C and not C[k]["blk"]: G[k] = ["d" if k[0] != 10 else "g", C[k]["h"]]
        near = lambda i: any(abs(i[1] / 16 - x - .5) < (1.05 if x > 20 else .75) and abs(i[2] / 16 - y - .5) < (1.05 if x > 20 else .75) for x, y in way_)
        items = [i for i in items if not (i[0].startswith("massan_square/") and near(i))]
        items = [i for i in items if not (i[0].startswith("massan_square/") and abs(i[1] / 16 - 13.5) < .8 and min(abs(i[2] / 16 - 25.3), abs(i[2] / 16 - 29.3)) < .8)] + [["gumi_things/Stone_Totem.glb", 13.5 * 16, y * 16, 96, 90, 1] for y in (25.3, 29.3)]
    if n == 426: items = [i for i in items if not (i[3] == 320 and i[1] < 262 and abs(i[2] - 400 - 13 * math.sin((244 - i[1]) / 8 * .42)) < 36)]      # room for the brook on the cliff (godot/plunge.gd)
    if n not in (426, 433):                                                   # a plant whose cell was levelled later must not hang in the air (454, user 2026-12-24)
        for i in items:
            q = G.get((math.floor(i[1] / 16), math.floor(i[2] / 16)))
            if i[0].startswith("massan_square/") and q and q[0] != "w" and 3 < i[3] - 16 * q[1] < 40: i[3] = 16 * q[1]
    soft = []                                                                 # beds of tulips: blocked in the map (one step high), here he walks through them (user 2026-12-24)
    for f, x, y, z, yaw, size in [i[:6] for i in items if "Tulip" in i[0]]:
        a, b = (24, 16) if "Bed" in f else (24, 7); a, b = (b, a) if round(yaw) % 180 == 90 else (a, b)
        for cx in range(math.floor((x - a + 5) / 16), math.floor((x + a - 5) / 16) + 1):
            for cy in range(math.floor((y - b + 3) / 16), math.floor((y + b - 3) / 16) + 1):
                q = C.get((cx, cy))
                if q and q["blk"] and abs(16 * q["h"] - 16 - (z - 1)) < 2: soft.append([cx, cy, q["h"] - 1])
    out = dict(**({"paved": True} if ex.get("paved") else {}), **({"bare": True} if ex.get("bare") else {}), soft=soft, way=way, swamp=n in wet.WALK, skip=wet.SKIP.get(n, []), talk=says, houses=houses, room=n, ground_of=SAME.get(n, n), inner=[x0, x1, y0, y1], ground=[[x, y, v[0], v[1]] for (x, y), v in sorted(G.items())], items=items, exits=E, people=people, foes=foes, town=bool(ex.get("town")), moat="level" in ex and bool(ex.get("town")) and ex.get("moat", True), world=wm, music=r["music"] & 0x7F, bridge=ex.get("bridge", []), extra_cells=[[x, y, int(ex.get("bridge_z") or 0) // 16] for x, y in ex.get("bridge", []) if (x, y) not in C])
    p = os.path.join(os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets"), "rooms/out%d.json" % n); json.dump(out, open(p, "w")); import find_barred; op = find_barred.fix(n); print("  ground that looked free: %d cells opened, %d bushes at the rim" % op if any(op) else "", end="\n" if any(op) else ""); K = [v[0] for v in G.values()]
    print("outdoor_room %d: lawn %d path %d sand %d water %d rock %d, %d things, %d people, %d enemies, exits %s, place %s" % (n, K.count("g"), K.count("d"), K.count("s"), K.count("w"), K.count("r"), len(items), len(people), len(foes), [(e["to"], e["at"], e["dir"], e["z"]) for e in E], wm)); return out, G, (x0, x1, y0, y1)
if __name__ == "__main__":
    for a in sys.argv[1:] or ["424"]:
        if a == "-v": continue
        o, G, (x0, x1, y0, y1) = room(int(a))
        if "-v" in sys.argv:
            for y in range(y0 - 3, y1 + 4): print("%3d " % y + "".join("%s%d" % (G[(x, y)][0], G[(x, y)][1]) if (x, y) in G else "  " for x in range(x0 - 3, x1 + 4)))
