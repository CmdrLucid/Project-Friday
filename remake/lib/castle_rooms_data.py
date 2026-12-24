"""castle_rooms_data.py - the rooms inside Mercator castle (2026-12-24), read on the ROM pictures and height maps; used by recipes/castle_rooms.py (walls, floors, stairs, carpets, railings) and tools/furnish.py (rooms/room<N>.json).
Cells of the height map as in town_rooms_data.py; other than there a room may have any outline and several heights:
  area     rectangles (x0, y0, x1, y1) of floor, last cell included      base = height of its main floor in the game's map (z 0 of the remake)
  levels   (x0, y0, x1, y1, h) with another height (h as in the game's map); walls stand wherever the area ends, high steps get a wall face
  doors    (side, a, b, line, h, room): opening in the wall on `line` between the cells a..b, h = height of its floor, room = where it leads (None = nowhere yet, shut)
  ways     stairs to other rooms, as in town_rooms_data.py      carpets (x0, y0, x1, y1) in units, running over steps      rails ((x, y, h) ..) in cells      rugs flat ones in units
  F, X     furniture, single things as in town_rooms_data.py ("@16" = 16 above the main floor)"""
C, L, W, B, T = "castle_furniture/", "lamps/", "wall_things/", "room_things/", "town_furniture/"
R = {}
LATER = {51: [("32.5", 54), ("23.7", 53), ("18.1", 52)], 55: [("32.5", 58), ("23.7", 57), ("18.1", 56)], 59: [("32.5", 62), ("23.7", 61), ("18.1", 60)]}      # the first flag that is set decides: 18.1 the duke has greeted them, 23.7 back from Mir, 32.5 thrown into the dungeon
def room(n, **k): k.setdefault("style", "palace"); k.setdefault("shell", "castle_rooms"); k.setdefault("town", 630); k.setdefault("base", 0); R[n] = k
def braz(*at): return [(L + "Brazier_Tall.glb", x, y, z, 0, 1) for x, y, z in at]

room(55, title="Mercator Castle", town=31, base=1, dist=19, still=.3, area=[(10, 5, 37, 8), (10, 3, 12, 4), (35, 3, 37, 4), (17, 9, 30, 12)], levels=[(17, 11, 30, 12, 0)],
     doors=[("S", 23, 24, 13, 0, "out"), ("N", 23, 24, 5, 1, 59), ("W", 5, 6, 10, 1, 71), ("E", 5, 6, 38, 1, 78)], carpets=[(320, 96, 448, 208)],
     X=braz((280, 200, -16), (488, 200, -16), (600, 56, 0), (168, 56, 0)))
room(59, title="The great hall", base=1, dist=20, still=.25, area=[(9, 12, 30, 23), (6, 21, 33, 22), (11, 24, 28, 25), (6, 7, 33, 11), (6, 12, 8, 20), (31, 12, 33, 20)],
     levels=[(6, 7, 33, 11, 6), (13, 19, 26, 25, 0)] + [(a, r, a + 2, r2, h) for a in (6, 31) for r, r2, h in ((12, 12, 6), (13, 14, 5), (15, 16, 4), (17, 18, 3), (19, 20, 2))],
     doors=[("N", 19, 20, 12, 1, 51), ("S", 19, 20, 26, 0, 55), ("N", 8, 9, 7, 6, 86), ("N", 30, 31, 7, 6, 86.5)],
     carpets=[(97, 114, 133, 352), (507, 114, 543, 352), (240, 232, 400, 400)], bands=[(133, 118, 507, 158, 6)],
     rails=[((8.6, 21, 1), (8.6, 12.4, 6), (8.6, 10.6, 6), (31.4, 10.6, 6), (31.4, 12.4, 6), (31.4, 21, 1))],
     F=["Sideboard_Low 9,12 9,14 E", "Armchair 9,15 9,16 E"], X=braz((280, 264, 0), (360, 264, 0), (106, 122, 80), (534, 122, 80)))
room(51, title="The throne room", base=6, dist=19, still=.3, area=[(11, 12, 24, 23), (11, 11, 13, 11), (22, 11, 24, 11), (14, 24, 21, 36)], levels=[(11, 11, 24, 18, 7)],
     doors=[("S", 17, 18, 37, 6, 59)], carpets=[(256, 200, 320, 560)], F=["Sideboard_Low 12,11 13,11 S @16", "Sideboard_Low 22,11 23,11 S @16"], throne=(288, 206, 16),
     X=[(L + "Brazier.glb", 204, 184, 32, 0, 1), (L + "Brazier.glb", 372, 184, 32, 0, 1)] + braz((248, 520, 0), (328, 520, 0)) + [(W + "Painting.glb", 288, 192.4, 34, 0, (1.5, 1.1, 1))])
room(86, title="Upstairs in the castle", dist=19, still=.3, area=[(1, 16, 26, 21), (12, 7, 15, 15)], levels=[(8, 16, 19, 17, 1), (12, 14, 15, 15, 1), (12, 12, 15, 13, 2), (12, 10, 15, 11, 3), (12, 8, 15, 9, 4), (12, 7, 15, 7, 5)],
     doors=[("N", 3, 4, 16, 0, 85), ("N", 23, 24, 16, 0, 88), ("S", 3, 4, 22, 0, 59), ("S", 23, 24, 22, 0, 59.5)], carpets=[(194, 114, 254, 336)], rugs=[("royal", 336, 288, 432, 336)],
     ways=[dict(room=94, at=(224, 152), z=64, dir=(0, 1), zone=(192, 96, 256, 132), zz=(64, 100))], F=["Table_Gold_Side 1,19 1,21 E"], X=braz((24, 264, 0), (184, 264, 16), (264, 264, 16), (424, 264, 0)))
room(85, title="The banquet hall", dist=19, still=.35, area=[(1, 2, 19, 15), (1, 1, 6, 1), (9, 1, 10, 1), (13, 1, 19, 1)], doors=[("S", 9, 10, 16, 0, 86), ("W", 4, 5, 1, 0, 70)], rugs=[("royal", 80, 48, 304, 224)],
     F=["Banquet_Laid 8,8 15,10 S", "Fireplace_Clock 9,1 10,1 S", "Sofa_Castle 15,1 18,1 S", "Grand_Piano 2,10 4,12 E"], X=braz((312, 26, 0), (26, 248, 0)))
room(94, title="The guests' floor", base=2, dist=18, still=.3, area=[(3, 2, 10, 30)], levels=[(3, 7, 6, 8, 1), (3, 9, 6, 10, 0), (3, 11, 6, 12, -1), (3, 13, 6, 14, -2)],
     doors=[("E", 8, 9, 11, 2, 103), ("E", 21, 22, 11, 2, 96), ("W", 16, 17, 3, 2, 98), ("W", 25, 26, 3, 2, 97)], carpets=[(50, 66, 110, 240)], rails=[((7.5, 7.2, 2), (7.5, 15.5, 2), (3.1, 15.5, 2))],
     ways=[dict(room=86, at=(80, 88), z=0, dir=(0, -1), zone=(48, 116, 112, 150), zz=(-40, -8))], F=["Armchair 3,22 3,23 E"], X=braz((58, 42, 0)))
def guest(n, title, door, F, X, rug, area, **k): room(n, title=title, dist=16.5, area=[area], doors=[door], F=F, X=X, rugs=[rug], **k)
BEDS = ["Bookcase_Castle 1,1 3,1 S =.75,1,1", "Bookcase_Castle 1,2 1,3 E =1,1,1", "Wardrobe_Castle 4,1 5,1 S", "Bed_Castle 6,1 7,3 S", "Dressing_Table 8,1 9,1 S", "Bed_Castle 10,1 11,3 S", "Sideboard_Low 1,4 1,5 E", "Table_Gold 8,9 10,11 S"]
guest(97, "Your room in the castle", ("E", 6, 7, 13, 0, 94), BEDS, braz((200, 26, 0)), ("royal", 48, 32, 190, 206), (1, 1, 12, 13))
guest(96, "Zak's room", ("W", 7, 8, 1, 0, 94), BEDS, braz((200, 26, 0)), ("royal", 48, 32, 190, 206), (1, 1, 12, 13))
guest(103, "Dexter's room", ("W", 7, 8, 1, 0, 94), BEDS, braz((200, 26, 0)), ("royal", 48, 32, 190, 206), (1, 1, 12, 13))
_mess = [(B + "Plates.glb", 154, 160, 16.1, 20, 1), (B + "Plates.glb", 178, 178, 16.1, 80, 1), ("massan_deco/Flask_Blue.glb", 184, 156, 16.1, 0, 1), ("massan_deco/Bowl.glb", 150, 182, 16.1, 0, 1), (B + "Bottle_Tall.glb", 208, 46, 0, 0, 1), (B + "Bottle_Tall.glb", 216, 58, 0, 40, 1), (B + "Bottle_Tall.glb", 128, 196, 0, 0, 1), ("small_things/Bones.glb", 170, 214, 0, 30, .7), ("small_things/Bones.glb", 122, 178, 0, 200, .6), (B + "Plates.glb", 206, 176, 0, 0, 1), (B + "Plates.glb", 118, 158, 0, 0, 1), ("massan_deco/Bowl.glb", 196, 204, 0, 0, 1)]
room(98, title="Kayla's room", dist=17, area=[(1, 1, 14, 14)], doors=[("E", 12, 13, 15, 0, 94), ("N", 12, 13, 1, 0, 100)], rugs=[("royal", 48, 32, 222, 222)],
     F=["Bookcase_Castle 1,1 4,1 S", "Bookcase_Castle 1,2 1,4 E =1,1,1", "Wardrobe_Castle 1,5 1,6 E", "Bed_Castle 5,1 6,3 S", "Dressing_Table 7,1 8,1 S", "Bed_Castle 9,1 10,3 S", "Sideboard_Low 1,11 1,13 E", "Table_Gold 9,9 11,11 S"], X=braz((26, 232, 0)) + _mess)
room(100, title="Kayla's dressing room", dist=13, area=[(2, 2, 5, 7)], doors=[("S", 3, 4, 8, 0, 98), ("W", 5, 6, 2, 0, 101)], F=["Sideboard 2,2 3,2 S", "Dressing_Table 4,2 5,2 S"], X=braz((42, 72, 0)))
room(101, title="The bathroom", dist=14, area=[(1, 1, 10, 6)], levels=[(1, 1, 1, 6, 3), (2, 1, 2, 6, 2), (3, 1, 6, 6, 1), (10, 1, 10, 6, 1), (4, 5, 6, 6, 0)], pool=(3, 1, 6, 4), doors=[("E", 4, 5, 11, 1, 100)], X=[(C + "Pool.glb", 80, 48, 0, 0, 1)])
room(88, title="The study", base=1, dist=18, still=.35, area=[(3, 2, 15, 14), (2, 3, 2, 7), (2, 10, 2, 11), (2, 14, 2, 14), (16, 3, 19, 6), (15, 2, 19, 2), (16, 7, 19, 14)], levels=[(17, 7, 19, 8, 0), (17, 9, 19, 10, -1), (17, 11, 19, 12, -2), (17, 13, 19, 14, -3), (16, 7, 16, 14, 1)],
     doors=[("S", 8, 9, 15, 1, 86)], rugs=[("royal", 64, 32, 224, 206)], carpets=[(274, 98, 318, 240)], rails=[((16.5, 7.2, 1), (16.5, 14.9, 1))], ways=[dict(room=73, at=(296, 88), z=0, dir=(0, -1), zone=(270, 114, 322, 150), zz=(-40, -8))],
     F=["Bookcase_Castle 2,3 2,5 E", "Fireplace_Clock 2,6 2,7 E", "Dressing_Table 2,10 2,11 E", "Bed_Grand 9,2 11,5 S", "Table_Gold_Side 12,2 13,3 S =.68,1,1", "Table_Gold_Side 5,10 7,11 S", "Wardrobe_Grand 15,2 19,2 S"], X=braz((58, 42, 0)))
room(73, title="The small library", dist=18, still=.35, area=[(5, 14, 17, 19), (15, 5, 17, 13)], levels=[(15, 12, 17, 13, 1), (15, 10, 17, 11, 2), (15, 8, 17, 9, 3), (15, 6, 17, 7, 4), (15, 5, 17, 5, 5)], doors=[("N", 12, 13, 14, 0, 74)], carpets=[(242, 82, 286, 252)],
     ways=[dict(room=88, at=(264, 120), z=64, dir=(0, 1), zone=(240, 64, 288, 98), zz=(64, 100))], F=["Bookcase_Castle 5,15 5,19 E", "Bookcase_Castle 6,14 10,14 S", "Library_Shelf 8,17 11,17 N", "Library_Shelf 8,18 11,18 S", "Stool_Castle 14,14 14,14 S"], X=braz((200, 280, 0)))
room(74, title="The great library", base=1, dist=18, still=.35, area=[(7, 7, 20, 20)], levels=[(18, 14, 20, 15, 0), (18, 16, 20, 17, -1), (18, 18, 20, 20, -2)], doors=[("S", 13, 14, 21, 1, 73)], carpets=[(290, 150, 334, 336)], rails=[((17.5, 14.2, 1), (17.5, 20.9, 1))], ways=[dict(dun=36, at=(312, 216), z=0, dir=(0, -1), zone=(290, 227, 334, 258), zz=(-40, -8))],
     F=["Bookcase_Castle 7,8 7,11 E", "Bookcase_Castle 7,12 7,15 E", "Bookcase_Castle 7,16 7,20 E", "Bookcase_Castle 8,7 11,7 S", "Armchair 12,7 13,7 S", "Library_Shelf 11,15 15,15 N", "Library_Shelf 11,17 15,17 S", "Stool_Castle 16,18 16,18 S"], X=braz((328, 154, 0)))
# ---- the soldiers' and servants' wing: grey green masonry, dark slabs
CAND = L + "Wall_Candles.glb"
room(71, title="The castle, a store room", style="keep", base=1, dist=15, area=[(2, 3, 9, 8)], doors=[("E", 5, 6, 10, 1, 55), ("N", 6, 6, 3, 1, 65)], X=[("small_things/Barrel.glb", x, y, 0, r, 1) for x, y, r in ((40, 56, 0), (152, 56, 30), (40, 120, 70), (40, 138, 10))])
room(65, title="The servants' hallway", style="keep", dist=18, still=.2, area=[(3, 1, 6, 14), (3, 15, 10, 28), (2, 19, 2, 28)], doors=[("W", 5, 5, 3, 0, 77), ("W", 14, 14, 3, 0, 67), ("N", 4, 5, 1, 0, 68), ("S", 6, 6, 29, 0, 71)],
     F=["Drawers 3,9 3,11 E", "Wardrobe 2,19 2,20 E", "Wardrobe 2,21 2,22 E", "Table_Long 7,22 8,25 E", "Bench 2,27 2,28 E"], X=[("small_things/Barrel.glb", x, y, 0, r, 1) for x, y, r in ((40, 376, 0), (168, 248, 30), (168, 266, 70))])
_bedroom = dict(style="keep", dist=14.5, area=[(3, 1, 10, 8)], rugs=[("green", 82, 66, 146, 130)], F=["Bed_Guard 3,1 5,2 E", "Nightstand 3,3 3,3 E", "Bookcase_Long 3,4 3,6 E =1,1,.7", "Wardrobe 3,7 3,8 E", "Table 7,5 8,6 S", "Bench 8,1 10,1 S"], X=[("massan_deco/Flower_Vase.glb", 56, 88, 33.6, 0, 1), ("massan_deco/Bowl.glb", 56, 108, 33.6, 0, 1)])
room(67, title="A maid's room", doors=[("E", 5, 5, 11, 0, 65)], **_bedroom); room(77, title="A maid's room", doors=[("E", 5, 5, 11, 0, 65)], **_bedroom)
room(68, title="The castle kitchen", style="keep", dist=17, still=.35, area=[(1, 1, 14, 14)], doors=[("W", 11, 12, 1, 0, 70), ("S", 2, 3, 15, 0, 65)],
     F=["Plate_Cupboard 1,5 1,6 E", "Plate_Cupboard 1,7 1,9 E", "Hotplate 1,1 2,2 S", "Kitchen_Counter 3,1 6,1 S", "Grill 7,1 9,1 S", "Stove 10,1 12,2 S", "Plate_Cupboard 13,1 14,1 S", "Table_Laid 7,6 10,9 S"], X=[("small_things/Barrel.glb", x, 232, 0, r, 1) for x, r in ((200, 0), (216, 50), (232, 20))])
room(70, title="Behind the kitchen", town=32, style="keep", dist=17, still=.35, area=[(1, 14, 12, 18), (10, 5, 12, 13)], levels=[(10, 12, 12, 13, 1), (10, 11, 12, 11, 2), (10, 10, 12, 10, 3), (10, 9, 12, 9, 4), (10, 5, 12, 8, 5)], doors=[("E", 6, 7, 13, 5, 85), ("E", 16, 17, 13, 0, 68), ("S", 3, 4, 19, 0, "out")],
     F=["Drawers 5,14 8,15 S =1,2,.5"], X=[(T + "Pot_Big.glb", 100, 240, 16, 0, 1), ("massan_deco/Flower_Vase.glb", 134, 236, 16, 0, 1), (B + "Jar_Olive.glb", 122, 246, 16, 0, 1)])
_kn = lambda *q: [("sculptures/Knight.glb", x, y, z, yw, 1) for x, y, z, yw in q]
room(78, title="The guard room", style="keep", dist=18, still=.35, area=[(5, 5, 17, 17)], levels=[(5, 5, 6, 5, 5), (5, 6, 6, 6, 4), (5, 7, 6, 7, 3), (5, 8, 6, 8, 2), (5, 9, 6, 9, 1)], doors=[("W", 12, 13, 5, 0, 55), ("N", 11, 12, 5, 0, 63)], wood=True,
     ways=[dict(room=83, at=(96, 120), z=48, dir=(0, 1), zone=(80, 74, 112, 97), zz=(64, 100))], F=["Bench 7,5 7,7 E", "Plank_Crate 15,13 16,15 S", "Spear_Rack_Long 5,15 5,17 E"], X=_kn((232, 88, 0, 0), (280, 88, 0, 0)) + [("small_things/Barrel.glb", 184, 264, 0, 0, 1), ("small_things/Barrel.glb", 184, 282, 0, 40, 1)])
room(83, title="The soldiers' training room", style="keep", base=1, dist=18, still=.35, area=[(3, 4, 16, 16)], levels=[(3, 5, 4, 5, 0)] + [(15, 15 - k, 16, 15 - k, 1 + k) for k in range(1, 6)], wood=True, doors=[],
     ways=[dict(room=78, at=(88, 104), z=0, dir=(1, 0), zone=(46, 78, 80, 98), zz=(-30, -8)), dict(dun=93, at=(256, 200), z=48, dir=(0, 1), zone=(240, 154, 272, 178), zz=(64, 100))], F=["Spear_Rack_Long 8,4 10,4 S", "Spear_Rack_Long 11,4 13,4 S"], X=_kn((58, 152, 0, 90), (58, 200, 0, 90), (58, 248, 0, 90)))
room(63, title="The guards' dormitory", style="keep", base=2, dist=18, still=.35, area=[(7, 7, 20, 20)], doors=[("S", 13, 14, 21, 2, 78)],
     F=["Spear_Rack_Long 7,8 7,10 E", "Spear_Rack_Long 7,11 7,12 E =1,1,1", "Spear_Rack_Long 8,7 10,7 S", "Bookcase_Castle 13,7 13,12 W =1,1,.7", "Bookcase_Castle 14,7 14,12 E =1,1,.7", "Bed_Guard 16,7 18,8 E", "Nightstand 16,9 16,10 E", "Bed_Guard 16,11 18,12 E", "Table 17,18 19,19 S"], X=_kn((120, 216, 0, 90), (120, 264, 0, 90), (120, 312, 0, 90)))

def cells(d):
    """{(x, y): height as in the game's map}"""
    o = {(x, y): d["base"] for a, b, c, e in d["area"] for x in range(a, c + 1) for y in range(b, e + 1)}
    for a, b, c, e, h in d.get("levels", []): o.update({(x, y): h for x in range(a, c + 1) for y in range(b, e + 1) if (x, y) in o})
    return o
def merged(S):
    """{(key, line): places} -> [(key, line, a, b)] of places without a gap"""
    for (k, line), q in sorted(S.items(), key=str):
        q = sorted(q); i = 0
        while i < len(q):
            j = i
            while j + 1 < len(q) and q[j + 1] == q[j] + 1: j += 1
            yield k, line, q[i], q[j]; i = j + 1
NEXT = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}
def edge(side, x, y): return (y + (side == "S"), x) if side in "NS" else (x + (side == "E"), y)      # line, place along it
def walls(d):
    """[side, line, a, b, lowest and highest floor before it, (corner at a runs on, at b)]"""
    c = cells(d); S = {}; out = []
    for (x, y) in c:
        for s, (u, v) in NEXT.items():
            if (x + u, y + v) not in c: line, t = edge(s, x, y); S.setdefault((s, line), []).append(t)
    for s, line, a, b in merged(S):
        at = lambda t: (t, line - (s == "S")) if s in "NS" else (line - (s == "E"), t); h = [c[at(t)] for t in range(a, b + 1)]; out.append((s, line, a, b, min(h), max(h), (at(a - 1) not in c, at(b + 1) not in c)))
    return out
def risers(d):
    """[side the wall face looks like, line, a, b, low, high]: a step down to the south looks like a north wall of the lower floor"""
    c = cells(d); S = {}
    for (x, y), h in c.items():
        for s, (u, v) in NEXT.items():
            q = c.get((x + u, y + v))
            if q is not None and q < h: line, t = edge(s, x, y); S.setdefault((({"S": "N", "N": "S", "E": "W", "W": "E"}[s], q, h), line), []).append(t)
    return [(k[0], line, a, b, k[1], k[2]) for k, line, a, b in merged(S)]
for d in R.values():                                      # what furnish.py wants to know
    c = cells(d); xs, ys = [k[0] for k in c], [k[1] for k in c]; d["inner"] = (min(xs), min(ys), max(xs), max(ys)); d.setdefault("ways", [])
    for s, a, b, line, h, to in d["doors"]:
        z = 16 * (h - d["base"]); m = 8 * (a + b) + 8; p = 16 * line; u, v = 16 * a, 16 * b + 16
        if to is None: continue
        zone = {"N": (u, p - 30, v, p - 5), "S": (u, p + 5, v, p + 30), "W": (p - 30, u, p - 5, v), "E": (p + 5, u, p + 30, v)}[s]; at = {"N": (m, p + 24), "S": (m, p - 24), "W": (p + 24, m), "E": (p - 24, m)}[s]; dr = {"N": (0, 1), "S": (0, -1), "W": (1, 0), "E": (-1, 0)}[s]
        if to == "out": d["gate"] = dict(zone=zone, at=at, dir=dr, z=z, side=s, line=p, mid=m)
        else: d["ways"] = d["ways"] + [dict(room=int(to), at=at, z=z, dir=dr, zone=zone, zz=(z - 8, z + 12), twin=to != int(to))]
