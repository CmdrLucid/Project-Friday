"""klein_rooms_data.py - built rooms of area klein (2026-12-26), read on the ROM pictures and height maps, in the form of castle_rooms_data.py (cells of the map; walls of any outline); recipes/klein_shells.py builds them, tools/furnish_klein.py furnishes them.
660 (661) the wholesaler below the storehouse at the docks of Mercator, 703 the landing above it;  663 .. 666 the Casino Arthurlier below the town well.   New here:
  look    "casino" = the plaster walls of the castle in grey, floor of flag stones        planks (x0, y0, x1, y1, h) wooden steps below the main floor
  blocks  (list of cell rectangles, low, high) grey stone with an olive top                 pools (x0, y0, x1, y1) in cells, blue        plates (x, y, kind) one cell: red / olive      bands (x0, y0, x1, y1) in units, yellow"""
import castle_rooms_data as C
R = {}; L, T, S = "lamps/", "town_furniture/", "small_things/"
def room(n, **k): k.setdefault("style", "keep"); k.setdefault("shell", "klein_rooms"); k.setdefault("base", 0); k.setdefault("town", None); R[n] = k
room(703, title="The storehouse at the docks", town=641, base=2, dist=14, still=.4, area=[(6, 2, 7, 11)], levels=[(6, 10, 7, 10, 1), (6, 11, 7, 11, 0)], planks=[(6, 10, 7, 10, 1), (6, 11, 7, 11, 0)], doors=[("E", 3, 3, 8, 2, "out")],
     ways=[dict(room=660, at=(112, 148), z=0, dir=(0, -1), zone=(96, 178, 128, 214), zz=(-44, -20))])
room(660, title="The wholesaler at the docks", town=641, dist=17, still=.4, area=[(19, 24, 29, 29), (22, 19, 29, 23)], levels=[(22, 19 + k, 23, 19 + k, 5 - k) for k in range(5)], wood=True, doors=[],
     ways=[dict(room=703, at=(368, 344), z=48, dir=(0, 1), zone=(352, 296, 384, 320), zz=(64, 100))], F=["Bookcase_Long 19,24 19,27 E", "Drawers 24,19 24,19 S =.92,.9,1"],
     tops=[([(21, 24, 21, 27)], 16, "legs")], X=[(S + "Barrel.glb", 393, 330, 0, 20, 1), (S + "Barrel.glb", 393, 347, 0, 80, 1)] + [("shrine_movers/Crate_Iron.glb", 472, y, 0, 0, 1) for y in (312, 328, 344)], solid=[(24, 19, 32), (24, 20, 20), (24, 21, 20), (29, 19, 16), (29, 20, 16), (29, 21, 16)])
room(663, title="Below the well", town=630, dist=16, still=.12, area=[(4, 9, 5, 47)], doors=[("W", 23, 24, 4, 0, 664), ("W", 32, 33, 4, 0, 665), ("W", 41, 42, 4, 0, 666)], X=[("room_things/Note_Framed.glb", 64.4, y, 17, 90, 1) for y in (360, 504, 648)])
CAS = dict(look="casino", style="palace", town=None, still=.3)
room(664, title="The Casino Arthurlier: roulette", base=1, dist=17, area=[(2, 4, 18, 12)], levels=[(3, 5, 4, 11, .55), (8, 5, 9, 11, .55), (5, 5, 7, 6, .55), (5, 9, 5, 11, .55), (7, 9, 7, 11, .55)], pools=[(3, 5, 9, 6), (3, 7, 4, 8), (8, 7, 9, 8), (3, 9, 5, 11), (7, 9, 9, 11)],
     blocks=[([(5, 7, 7, 7), (5, 8, 5, 8), (7, 8, 7, 8)], 0, 32)], plates=[(x, y, "red" if x in (2, 6, 10) and y in (4, 8, 12) else "olive") for x in range(2, 11) for y in (4, 12)] + [(x, y, "red" if y == 8 else "olive") for x in (2, 10) for y in range(5, 12)], bands=[(207, 64, 223, 208)],
     tops=[([(16, 4, 16, 5), (17, 5, 18, 5)], 16, "gold")], rugs=[("royal", 240, 98, 303, 205)], X=[(L + "Brazier_Tall.glb", 184, 73, 0, 0, 1)], doors=[("E", 7, 8, 19, 1, 663)], **CAS)
room(665, title="The Casino Arthurlier: the race", base=1, dist=18, area=[(1, 4, 48, 11)], bands=[(53, 64, 69, 192), (659, 64, 675, 192), (691, 64, 707, 192)], tops=[([(47, 4, 47, 5), (48, 5, 48, 5)], 16, "gold")], rugs=[("royal", 722, 96, 766, 190)], doors=[("E", 7, 8, 49, 1, 663)], **CAS)
room(666, title="The Casino Arthurlier: chicken toss", base=2, dist=18, area=[(30, 40, 48, 51)], levels=[(30, 40, 33, 43, 3), (31, 41, 32, 42, 0)], blocks=[([(42, 40, 42, 40)], 0, 32)], plates=[(42, 40, "red", 32)], tops=[([(42, 41, 42, 51)], 16, "gold"), ([(46, 40, 46, 41), (47, 41, 48, 41)], 16, "gold")],
     rugs=[("royal", 737, 673, 784, 735)], doors=[("E", 43, 44, 49, 2, 663), ("N", 37, 37, 40, 4, None)], pen=(30, 40, 33, 43), **CAS)
for d in R.values():                                      # doors -> ways, as at the end of castle_rooms_data.py
    c = C.cells(d); xs, ys = [k[0] for k in c], [k[1] for k in c]; d["inner"] = (min(xs), min(ys), max(xs), max(ys)); d.setdefault("ways", [])
    for s, a, b, line, h, to in d["doors"]:
        z = 16 * (h - d["base"]); m = 8 * (a + b) + 8; p = 16 * line; u, v = 16 * a, 16 * b + 16
        if to is None: continue
        zone = {"N": (u, p - 30, v, p - 5), "S": (u, p + 5, v, p + 30), "W": (p - 30, u, p - 5, v), "E": (p + 5, u, p + 30, v)}[s]; at = {"N": (m, p + 24), "S": (m, p - 24), "W": (p + 24, m), "E": (p - 24, m)}[s]; dr = {"N": (0, 1), "S": (0, -1), "W": (1, 0), "E": (-1, 0)}[s]
        if to == "out": d["gate"] = dict(zone=zone, at=at, dir=dr, z=z, side=s, line=p, mid=m)
        else: d["ways"] = d["ways"] + [dict(room=to, at=at, z=z, dir=dr, zone=zone, zz=(z - 8, z + 12), twin=False)]
