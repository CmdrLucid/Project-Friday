"""kazalt_rooms_data.py - the houses of KAZALT (740 .. 749), read on the ROM pictures with a measuring grid and on the height maps (2026-12-27).  Same form as destel_rooms_data.py, which takes them in: shells by recipes/destel_rooms.py
(ROOMS=Room740,..), furniture by tools/furnish_destel.py.  742 = 527 and 745 = 526, the same maps and pictures (compared tile by tile).  blocks = corners where the wall stands further into the room (743 746 749).
All of them open into the town 737, which is an inside map (area kazalt): "dun"."""
G, H, I, D, T = "gumi_things/", "massan_furniture/", "massan_inn_church/", "massan_deco/", "destel_things/"
def P(file, x, y, z=0, yaw=0, **k): return {"file": file + ".glb", "x": x, "y": y, **({"z": z} if z else {}), "yaw": yaw, **k}
def shells(at_map, old):
    q = lambda x0, y0, x1, y1, door, posts, **k: at_map(x0, y0, x1 - x0, y1 - y0, {"N": (4.2, x1 - x0 - 3.5), "W": (3.2, y1 - y0 - 3.5), "S": (4, x1 - x0 - 4), "E": (4, y1 - y0 - 4), **posts}, (), door=door, out=34, **k)
    r = {"Room740": q(48, 48, 160, 160, ("S", 48, 64), {"W": (3.2, 48, 108.5)}, stone="N"),
         "Room741": q(48, 48, 192, 160, ("E", 48, 64), {"W": (3.2, 66, 108.5), "N": (4.2, 82, 140.5)}),
         "Room743": q(48, 48, 160, 128, ("E", 32, 48), {"N": (35, 74, 108.5)}, blocks=[(48, 48, 80, 80)]),
         "Room744": q(48, 48, 192, 208, ("S", 64, 80), {"W": (3.2, 38, 132, 156.5), "N": (4.2, 50, 140.5)}),
         "Room746": q(48, 48, 320, 128, ("S", 32, 48), {"N": (51, 109, 131, 189, 211, 268.5)}, blocks=[(48, 48, 96, 80), (160, 48, 176, 80), (240, 48, 256, 80)]),
         "Room747": q(32, 32, 160, 144, ("E", 48, 64), {"W": (3.2, 58, 108.5), "N": (4.2, 98, 124.5)}, more=(("W", 80, 96),)),
         "Room748": q(32, 32, 160, 128, ("E", 64, 80), {"W": (3.2, 70, 92.5), "N": (4.2, 32, 100, 124.5)}),
         "Room749": q(64, 64, 208, 176, ("E", 48, 80), {"N": (20, 60, 140.5)}, blocks=[(64, 64, 80, 96), (64, 144, 80, 176)])}
    r["Room742"], r["Room745"] = old["Room527"], old["Room526"]; return r
jars = lambda *q: [P(H + "Jar", x, y, yaw=k * 120 + 20) for k, (x, y) in enumerate(q)]
def rooms(old):
    r = {
 740: dict(title="Empty house in Kazalt", inner=(48, 48, 160, 160), door=("S", 96, 112), windows=[],
      F=[P(H + "Straw_Bed", 64, 72.5), P(H + "Shelf", 143.5, 56.2), P(H + "Jar", 150, 56.5, 34.1, 40, stretch=[.95, .95, .95]), P(D + "Bowl", 132, 56, 34.1), P(H + "Sack", 119, 57, yaw=-20), P("massan_stone/Boulder", 58, 151, stretch=[.8, .8, .8]), P(I + "Mat_48", 120, 120)],
      rope=dict(W=(56, 90, 106, 152), N=(135, 151)), W=[("Painted_Cloth", 73, 30), ("Spear_Short", 113, 0), ("Spear_Short", 129, 0), ("Mask", 139, 30)], N=[("Fringe_Hanging", 63, 41), ("Wall_Candles", 72, 26), ("Hanging_Fern", 90, 4), ("Paper_Note", 107, 18), ("Mask", 105, 36), ("Mask", 121, 36)]),
 741: dict(title="House in Kazalt", inner=(48, 48, 192, 160), door=("E", 96, 112), windows=[],
      F=[P(H + "Straw_Bed", 72.5, 144, yaw=90), P(H + "Shelf", 56.2, 79, yaw=90), P(D + "Glass_Ball", 57, 86, 34.1, size=2.2), P(D + "Flower_Vase", 57, 72, 34.1), P(H + "Sack", 73, 57, yaw=20), P("massan_stone/Boulder", 58, 56, stretch=[.6, .6, .6]), P(H + "Shelf", 97, 56.2), P(D + "Stone_Idol", 91, 56, 34.1), P(D + "Flask_Blue", 105, 56, 34.1), P(H + "Low_Table", 144, 112)] + jars((165, 57), (182, 58)),
      rope=dict(W=(82, 132, 150), N=(56, 104, 120, 183)), W=[("Fringe_Hanging", 62, 41), ("Painted_Cloth", 138, 30)], N=[("Paper_Note", 52, 28), ("Spear_Short", 138, 0), ("Mask", 152, 32), ("Mask", 168, 32)]),
 743: dict(title="House in Kazalt", inner=(48, 48, 160, 128), door=("E", 80, 96), windows=[],
      F=[P(H + "Straw_Bed", 64, 104.5), P(H + "Shelf", 88.2, 64, yaw=90), P(D + "Flower_Vase", 89, 72, 34.1), P(D + "Stone_Idol", 89, 57, 34.1), P(T + "Straw_Seat", 100, 111, .2, 20)] + jars((135, 57), (151, 58)),
      rope=dict(W=(88,), N=(122, 153)), W=[("Fringe_Hanging", 112, 41)], N=[("Fringe_Hanging", 97, 41), ("Hanging_Fern", 120, 8), ("Mask", 136, 33), ("Paper_Note", 147, 17)], solid=[[3, 3, 80], [4, 3, 80], [3, 4, 80], [4, 4, 80]]),
 744: dict(title="House in Kazalt", inner=(48, 48, 192, 208), door=("S", 112, 128), windows=[], fire=[144, 10, 160],
      F=[P(H + "Straw_Bed", 72.5, 64, yaw=90), P(I + "Plank_Box_1", 56.6, 88, yaw=90), P(D + "Flower_Vase", 56, 88, 16.1), P(H + "Straw_Bed", 72.5, 112, yaw=90), P(H + "Shelf", 56.2, 144, yaw=90), P(D + "Stone_Idol", 57, 137, 34.1), P(D + "Flower_Vase", 57, 150, 34.1)] + jars((57, 168), (57, 185)) +
        [P(I + "Mat_64", 144, 160), P(H + "Fire_Pit", 144, 160, .5), P("massan_stone/Boulder", 183, 199, stretch=[.8, .8, .8]), P(G + "Shelf_48", 167, 56.2), P(D + "Glass_Ball", 152, 57, 34.1, size=2.2), P(D + "Bowl", 168, 57, 34.1), P(D + "Flask_Blue", 180, 56, 34.1)],
      rope=dict(W=(58, 104, 120, 152, 200), N=(72, 88, 120, 168, 184)), W=[("Fringe_Hanging", 80, 41), ("Painted_Cloth", 104, 30), ("Mask", 170, 32), ("Mask", 186, 32), ("Hanging_Fern", 201, 5)], N=[("Wall_Candles", 72, 30), ("Paper_Note", 90, 24), ("Spear_Short", 104, 0), ("Spear_Short", 120, 0), ("Painted_Cloth", 120, 30), ("Mask", 136, 34), ("Paper_Note", 163, 24)]),
 746: dict(title="The inn of Kazalt, the beds", inner=(48, 48, 320, 128), door=("S", 80, 96), windows=[], town=None,
      F=[P(H + "Straw_Bed", 120.5, 64, yaw=90), P(H + "Straw_Bed", 200.5, 64, yaw=90), P(H + "Straw_Bed", 280.5, 64, yaw=90), P(G + "Mat_32x48", 120, 112, yaw=90), P(G + "Mat_32x48", 200, 112, yaw=90), P(G + "Mat_32x48", 280, 112, yaw=90), P(G + "Shelf_48", 56.2, 104, yaw=90), P(H + "Sack", 57, 118, 34.1, 30, stretch=[.9, .9, .9]), P(D + "Stone_Idol", 57, 98, 34.1),
         P(H + "Sack", 74, 89, yaw=60), P("massan_stone/Boulder", 88, 89, stretch=[.6, .6, .6])],
      rope=dict(W=(86, 122), N=(104, 134, 214, 310)), W=[], N=[("Hanging_Fern", 112, 26), ("Hanging_Fern", 204, 14), ("Hanging_Fern", 284, 14), ("Wall_Candles", 300, 26)], solid=[[x, y, 80] for x in (3, 4, 5, 10, 15) for y in (3, 4)], to=[dict(room=745, side="S", a=80, b=96)]),
 747: dict(title="The shop of Kazalt", inner=(32, 32, 160, 144), door=("E", 80, 96), windows=[],
      F=[P(I + "Plank_Bench_4", 40.8, 64, yaw=90), P(I + "Plank_Bench_4", 80, 40.8), P(I + "Plank_Bench_4", 104.5, 120, yaw=90, stretch=[.74, 1, 1]), P(H + "Low_Table", 136, 112, stretch=[1.45, 1, 1]), P(G + "Mat_32x48", 136, 112, 16.7, 90, stretch=[.86, .9, 1])],
      rope=dict(W=(80, 100, 116, 136), N=(52, 100, 116)), W=[("Paper_Note", 48, 20), ("Metal_Plate", 66, 28), ("Hanging_Fern", 96, 12)], N=[("Shield_Planks", 56, 36), ("Paper_Note", 68, 22), ("Shield_Round", 88, 32), ("Shield_Round", 104, 32), ("Spear_Short", 113, 0), ("Spear_Short", 121, 0), ("Axe", 134, 6), ("Fringe_Hanging", 144, 41), ("Spear_Short", 151, 0)], to=[dict(room=748, side="W", a=112, b=128)]),
 748: dict(title="Behind the shop", inner=(32, 32, 160, 128), door=("E", 96, 112), windows=[], town=None,
      F=[P(H + "Straw_Bed", 48, 56.5), P(H + "Shelf", 40.2, 111, yaw=90), P(D + "Flower_Vase", 41, 119, 34.1), P(D + "Stone_Idol", 41, 106, 34.1), P(H + "Sack", 41, 88, yaw=40), P(H + "Sack", 71, 41, yaw=10), P("massan_stone/Boulder", 88, 41, stretch=[.6, .6, .6]), P(H + "Shelf", 112, 40.2), P(D + "Glass_Ball", 105, 41, 34.1, size=2.2), P(D + "Flower_Vase", 117, 41, 34.1),
         P(I + "Book_Bench_2", 144, 40.6, stretch=[1, 1, 2]), P(D + "Stone_Idol", 139, 41, 32.1), P(D + "Wooden_Figure", 152, 41, 32.1), P(H + "Low_Table", 112, 112)],
      rope=dict(W=(72, 122), N=(40, 56, 104, 136)), W=[("Fringe_Hanging", 48, 41), ("Wall_Candles", 58, 28), ("Mask", 88, 34)], N=[("Hanging_Fern", 40, 26), ("Mask", 72, 36), ("Painted_Cloth", 88, 32)], to=[dict(room=747, side="E", a=96, b=112)]),
 749: dict(title="The church of Kazalt", inner=(64, 64, 208, 176), door=("E", 112, 144), windows=[],
      F=[P("massan_household/Angel_Stage", 72.4, 120, yaw=90), P("massan_angel/Angel_Statue", 73, 120, 16.1, 90, stretch=[.86, .86, 1]), P(I + "Carpet_Church", 128, 120, stretch=[1.25, 1.08, 1]), P(I + "Lectern", 104, 120, yaw=90), P(I + "Book_Bench_3", 104.4, 72.8), P(I + "Book_Bench_3", 152, 72.8)],
      rope=dict(W=(104, 136), N=(88, 104, 160)), W=[("Church_Window", 82, 26), ("Church_Window", 160, 26)], N=[("Paper_Note", 100, 26), ("Hanging_Fern", 128, 16), ("Paper_Note", 146, 24), ("Hanging_Fern", 168, 12), ("Fringe_Hanging", 189, 41), ("Spear_Short", 184, 0), ("Hanging_Fern", 200, 8)], solid=[[4, 4, 80], [4, 5, 80], [4, 9, 80], [4, 10, 80]])}
    r[742] = dict(old[527], title="House in Kazalt", town=0); r[742].pop("to", None); r[745] = dict(old[526], title="The inn of Kazalt", to=[dict(room=746, side="N", a=112, b=128)]); return r
