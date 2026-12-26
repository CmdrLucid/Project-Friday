"""town_rooms_data.py - the rooms behind the doors of Ryuma and Mercator (2026-12-23), read on the ROM pictures and height maps; used by recipes/town_rooms.py (walls, floors, stairs, counters) and tools/furnish.py (rooms/room<N>.json).
All numbers in CELLS of the height map unless said otherwise (x east, y south; 16 units), z / h in steps of 16 units above the room's own floor.
  style   brick / green / moss / violet (houses, colour of the bricks), teal / grey (shop, round stones), castle, church, tower
  inner   first and last cell of the floor        base = height of the floor in the game's map (upper floors)
  out     the door to the town: (side, first cell, last cell)      ways = doors and stairs to other rooms: dict(room, at = place where he comes back, z, dir = into the room, zone = x0, y0, x1, y1 in units, zz = z range, door = (side, a, b))
  rugs    (kind, x0, y0, x1, y1) in UNITS        steps = (x0, y0, x1, y1, h): wooden steps up to h        stage = (x0, y0, x1, y1, h, look)
  tops    counters: (list of cell rectangles, height in units, look)        hole = cells without floor
  F       furniture: "Model x0,y0 x1,y1 front" (front S E N W) with optional =sx,sy,sz sizes   (footprint in cells, last cell included)
  shelf   planks on the wall: (side, from, to in units, z)       X = single things: (file, x, y, z, yaw, size) in units"""
W, C, L, S, D, B = "wall_things/", "castle_furniture/", "lamps/", "small_things/", "massan_deco/", "room_things/"
R = {}
def room(n, **k): R[n] = k
OVEN = ["Glass_Cabinet 6,7 6,8 E", "Oven 6,9 6,11 E", "Table 10,10 12,11 S"]
# ---- Ryuma ---------------------------------------------------------------------------------------------------------------------------------------------------------
room(616, town=610, title="House in Ryuma", style="brick", inner=(4, 6, 9, 10), out=("E", 8, 8), F=["Bed 4,6 6,7 E", "Glass_Cabinet 4,8 4,9 E", "Bookcase 4,10 4,10 E"], shelf=[("N", 127, 159, 55)])
room(618, town=610, title="House in Ryuma", style="brick", inner=(4, 6, 9, 10), out=("E", 8, 8), F=["Bed 4,8 5,10 S", "Drawers 4,6 4,7 E", "Low_Box 8,6 9,7 S"])
room(620, town=610, title="House in Ryuma", style="brick", inner=(2, 3, 8, 10), out=("S", 6, 6), F=["Bed 2,3 3,5 S", "Drawers_Books 5,3 8,3 S", "Table 3,8 5,9 S"])
room(622, town=610, title="The mayor's house", style="brick", inner=(4, 7, 15, 14), out=("S", 12, 12), dist=18, F=["Bed 4,12 5,14 S", "Bookcase_Long 4,9 4,11 E", "Drawers 4,7 4,8 E =1,1,.8", "Hearth 7,7 9,7 S", "Glass_Cabinet 14,7 15,7 S", "Table_Long 11,11 14,12 S"],
     rugs=[("green", 130, 146, 254, 238)], shelf=[("N", 64, 159, 63)])
room(623, town=610, title="The inn of Ryuma", style="brick", inner=(11, 11, 20, 25), out=("E", 23, 23), dist=19, F=["Bed 11,11 13,12 E", "Bed 11,15 13,16 E", "Bed 11,20 13,21 E", "Bed 18,11 20,12 E", "Glass_Cabinet 11,24 11,25 E", "Drawers 11,22 11,23 E =1,1,.6", "Table 20,18 20,20 W =1,.5,1"],
     tops=[([(12, 22, 13, 22), (13, 22, 13, 25)], 14, "legs")], rugs=[("red", 257, 354, 335, 399)])
room(615, town=610, title="The shop of Ryuma", style="teal", inner=(3, 7, 14, 14), out=("E", 12, 12), dist=18, F=["Shop_Counter 10,9 14,10 S"], tops=[([(3, 8, 3, 13)], 16, "shop")],
     X=[("sculptures/Knight.glb", 58, 118, 0, 90, 1), ("sculptures/Knight.glb", 58, 232, 0, 90, 1)])
room(613, town=610, title="The church of Ryuma", style="church", inner=(12, 12, 23, 19), out=("E", 15, 16), dist=18, church=True)
room(612, town=610, title="The lighthouse", style="tower", inner=(11, 12, 18, 19), out=("E", 16, 16), dist=20, tall=176, still=.35, slits=((216, 268), 50, 124),
     X=[("town_furniture/Bookcase_Long.glb", 198, 206, 0, 0, (.7, 1, 2)), ("town_furniture/Table_Small.glb", 189, 238, 0, 0, 1), ("town_furniture/Drawers.glb", 263, 206, 0, 0, (1, 1, 1.8)), ("town_furniture/Bookcase.glb", 293, 237, 0, 90, (2, .66, 1)), (B + "Jar_Olive.glb", 232, 230, 0, 0, 1), (B + "Jar_Olive.glb", 276, 246, 0, 90, 1), (B + "Jar_Olive.glb", 210, 200, 48.1, 40, 1), (D + "Flower_Vase.glb", 189, 240, 14.1, 0, 1), (D + "Flower_Vase.glb", 278, 206, 32.1, 60, 1)],
     ways=[dict(room=625, at=(288, 216), z=144, dir=(0, -1), zone=(272, 226, 304, 256), zz=(130, 160))])
room(625, town=610, title="The lighthouse", fall=612, style="tower", inner=(11, 12, 18, 19), base=1, dist=20, tall=208, still=.35, floor="planks", hole=(13, 14, 16, 17), wells=True, slits=((216, 268), 44, 124),
     ways=[dict(room=612, at=(288, 248), z=0, dir=(0, 1), zone=(272, 204, 304, 236), zz=(-6, 6)), dict(room=626, at=(240, 208), z=160, dir=(-1, 0), zone=(262, 192, 290, 224), zz=(150, 170))])
room(626, town=610, title="The lighthouse", fall=625, style="tower", inner=(11, 12, 18, 19), base=1, dist=20, tall=144, still=.35, floor="planks", hole=(13, 14, 16, 17), wells=True, slits=((216, 268), 44),
     ways=[dict(room=625, at=(280, 208), z=0, dir=(1, 0), zone=(240, 192, 266, 224), zz=(-6, 6)), dict(room=627, at=(216, 304), z=48, dir=(1, 0), zone=(180, 288, 202, 320), zz=(40, 80))])
room(627, town=610, title="The lantern of the lighthouse", view=dict(out=610, at=(72, 728, 150.9), size=141 / 39, middle=(216, 216), trunk="big_things/Lighthouse_Trunk.glb", instead="Lighthouse"), style="open", inner=(9, 9, 17, 17), base=1, dist=22, still=.35, X=[("sun_lantern/Lantern_Room.glb", 216, 216, 0, 0, 1)],
     ways=[dict(room=626, at=(168, 272), z=0, dir=(-1, 0), zone=(176, 256, 194, 290), zz=(-60, -6))])
# ---- on the way from Gumi to Ryuma ---------------------------------------------------------------------------------------------------------------------------------
# Helga's hut in the swamp (441): the bed of straw, the bench with crystal ball and skulls, the shelf of flasks, the cauldron over its red rug; the hatch in the south west corner stays shut until she has cast her spell (479 below: not built)
room(480, town=441, title="Helga's hut", style="violet", base=2, inner=(5, 4, 12, 10), out=("E", 7, 7), dist=16, F=["Bed 5,4 6,6 S", "Table_Long 7,4 10,4 S =1,1,1.1", "Bookcase 11,4 12,4 S"], rugs=[("red", 116, 104, 184, 168)],
     X=[("lamps/Cauldron", 152, 136, 0, 0, 1), ("town_furniture/Vase_Green", 88, 120, 0, 0, 1), (S + "Crystal_Ball", 142, 72, 16, 0, 1), (S + "Skull", 124, 72, 16, 200, 1), (S + "Skull", 164, 72, 16, 160, 1), (S + "Skull", 190, 158, 0, 120, 1), (S + "Bones", 120, 160, 0, 40, 1), (S + "Bones", 184, 112, 0, 100, 1)],
     when=[("when", "39.6", "kerker_things/Hatch_Open.glb", 96, 168, 0, 0)], ways=[dict(dun=479, flag="39.6", at=(96, 168), z=0, dir=(0, -1), zone=(81, 158, 111, 175), zz=(-6, 8))])      # the hatch into her cellar (TileSwap 1, 39.6; area tibor)
room(477, town=442, title="Kado's hut", style="green", inner=(5, 4, 11, 11), out=("S", 6, 6), dist=16, F=["Bed 5,4 6,6 S", "Low_Box 5,7 5,7 E", "Glass_Cabinet 9,4 10,4 S", "Table 8,8 9,9 S"], shelf=[("N", 145, 190, 63)])
# ---- Mercator, east (633) ------------------------------------------------------------------------------------------------------------------------------------------
room(678, town=633, title="The shop of Mercator", style="teal", inner=(15, 14, 21, 24), out=("E", 22, 22), dist=17, F=["Shop_Counter 17,21 18,24 E"], tops=[([(15, 14, 15, 19)], 16, "shop")],
     X=[("sculptures/Knight.glb", 296, 233, 0, 0, 1), ("sculptures/Knight.glb", 344, 233, 0, 0, 1)])
room(683, town=633, title="Ludwig's house", style="brick", inner=(6, 8, 13, 15), out=("E", 13, 13), F=["Bed 6,8 8,9 E", "Glass_Cabinet 9,8 10,8 S", "Bookcase_Long 11,8 12,8 S =1,1,.8", "Drawers 6,10 6,10 E =1,1,.6", "Bookcase_Long 6,11 6,13 E =1,1,.62"],
     rugs=[("green", 145, 177, 206, 239)], X=[(B + "Cello.glb", 104, 234, 0, 60, 1)])
room(675, town=633, title="House in Mercator", style="brick", inner=(5, 1, 11, 11), out=("E", 9, 9), dist=17, F=["Bed 5,1 7,2 E", "Bed 5,5 7,6 E", "Low_Box 5,3 5,4 E", "Glass_Cabinet 10,1 11,1 S", "Low_Box 10,2 11,3 S", "Bookcase_Long 5,9 5,10 E =1,1,.66", "Drawers 5,11 5,11 E"],
     rugs=[("green", 130, 113, 175, 175)], shelf=[("W", 128, 190, 63)])
room(685, town=633, title="The fortune teller", style="moss", floor="teal", inner=(8, 7, 16, 14), out=("S", 14, 14), dist=17, F=["Bookcase_Tall 8,7 8,8 E", "Bookcase_Tall 8,9 8,10 E", "Drawers 15,7 16,7 S"], tops=[([(9, 7, 14, 8), (15, 8, 16, 8)], 16, "solid")],
     rugs=[("brown", 161, 161, 238, 223)], shelf=[("N", 138, 236, 63)],
     X=[(S + "Crystal_Ball.glb", 200, 200, 0, 0, 1)] + [(S + "Skull.glb", x, y, 16.1, a, 1.15) for x, y, a in ((160, 126, 20), (182, 124, -15), (214, 126, 10), (252, 134, 0), (266, 138, 25))] + [(S + "Bones.glb", x, y, z, a, .6) for x, y, z, a in ((196, 134, 16.1, 30), (150, 190, .2, 70), (246, 176, .2, 10), (176, 150, .2, 120), (226, 232, .2, 40))])
room(701, town=633, title="The inn of Mercator", like=623)
room(681, town=633, title="The menagerie", style="violet", inner=(4, 4, 13, 15), out=("E", 13, 13), dist=19, menagerie=True, F=["Drawers 11,4 12,4 S =1,1,1 @32", "Low_Box 13,4 13,5 S =1,1,1 @32"])
room(680, town=633, title="Madame Yard's", style="castle", inner=(5, 5, 16, 13), out=("E", 10, 10), dist=18, tops=[([(11, 5, 11, 7), (8, 7, 11, 7)], 16, "gold")], rugs=[("royal", 160, 145, 255, 206)],
     F=["Bookcase_Castle 8,5 10,5 S =.75,1,1"], X=[(L + "Brazier_Tall.glb", 90, 214, 0, 0, 1)], steps_red=[(5, 6 + k, 6, 6 + k, 5 - k) for k in range(5)],
     ways=[dict(room=707, at=(96, 112), z=80, dir=(0, 1), zone=(80, 60, 112, 104), zz=(60, 100))])
room(707, town=633, title="Madame Yard's, upstairs", style="castle", inner=(5, 2, 6, 17), base=1, dist=17, rugs=[("royal", 81, 33, 111, 286)], X=[(L + "Brazier_Tall.glb", 90, 41, 0, 0, 1), (L + "Brazier_Tall.glb", 90, 137, 0, 0, 1)],
     ways=[dict(room=708, at=(104, 248), z=0, dir=(-1, 0), zone=(118, 240, 150, 256), door=("E", 15, 15)), dict(room=710, at=(104, 104), z=0, dir=(-1, 0), zone=(118, 96, 150, 112), door=("E", 6, 6)), dict(room=680, at=(96, 280), z=0, dir=(0, -1), zone=(80, 292, 112, 330), zz=(-60, 20), door=("S", 5, 6))])
for n in (708, 710): room(n, town=633, title="Madame Yard's", style="castle", inner=(4, 2, 12, 10), dist=17, F=["Dressing_Table 4,2 4,3 E", "Table_Gold 7,3 9,5 S"], rugs=[("royal", 65, 33, 207, 175)], X=[(L + "Brazier_Tall.glb", 198, 43, 0, 0, 1)],
     ways=[dict(room=707, at=(72, 104), z=0, dir=(1, 0), zone=(20, 96, 58, 112), door=("W", 6, 6))])
# ---- Mercator, middle (630) ----------------------------------------------------------------------------------------------------------------------------------------
room(668, town=630, title="The bar of Mercator", style="green", inner=(17, 14, 24, 26), out=("E", 25, 25), dist=18, F=["Glass_Cabinet 17,17 17,18 E", "Glass_Cabinet 17,15 17,16 E", "Drawers 17,14 18,14 S", "Table_Cloth 23,15 24,16 S"],
     tops=[([(19, 14, 19, 19), (17, 19, 19, 19)], 16, "solid")], rugs=[("bar", 273, 225, 398, 430)], steps=[(17 + k, 25, 17 + k, 26, 5 - k) for k in range(5)],
     ways=[dict(room=704, at=(296, 416), z=80, dir=(1, 0), zone=(268, 400, 286, 432), zz=(60, 100))])
room(704, town=630, title="The bar, upstairs", style="green", inner=(18, 13, 23, 25), base=2, dist=18, out=("E", 16, 16), F=["Bed 18,13 19,15 S", "Bed 22,13 23,15 S", "Drawers 20,13 20,13 S =1,1,.8"],
     tops=[([(18, 17, 19, 17), (19, 17, 19, 19), (18, 19, 19, 19), (18, 19, 18, 22)], 16, "solid")], rugs=[("bar", 290, 214, 383, 383)], floor="planks", hole=(19, 24, 19, 25), hole_steps=[(19, 24, 19, 25, -1)],
     ways=[dict(room=668, at=(296, 400), z=0, dir=(-1, 0), zone=(300, 384, 322, 416), zz=(-60, -10))])
room(670, town=630, title="House by the well", style="brick", inner=(6, 5, 14, 13), out=("E", 9, 9), dist=17, F=OVEN, rugs=[("green", 146, 114, 223, 223)], shelf=[("W", 128, 190, 63)], steps=[(6 + k, 5, 6 + k, 6, 5 - k) for k in range(5)],
     ways=[dict(room=705, at=(120, 96), z=80, dir=(1, 0), zone=(92, 80, 110, 112), zz=(60, 100))])
room(705, town=630, title="House by the well, upstairs", style="brick", inner=(16, 15, 24, 23), base=1, dist=17, floor="planks", F=["Drawers 16,20 17,20 S", "Bed 16,21 17,23 S", "Bookcase_Long 21,15 24,15 S", "Stool 24,23 24,23 S"], hole=(17, 15, 17, 16), hole_steps=[(17, 15, 17, 16, -1)],
     ways=[dict(room=670, at=(264, 256), z=0, dir=(-1, 0), zone=(268, 240, 290, 272), zz=(-60, -10))])
room(694, town=630, title="House of the jars", like=670, other={705: 709}); room(709, town=630, title="House of the jars, upstairs", like=705, other={670: 694})
room(672, town=630, title="Greenpea's ball game", style="brick", inner=(3, 3, 11, 11), out=("E", 9, 9), dist=17, tops=[([(9, 3, 9, 11)], 32, "solid")], X=[(B + "Target.glb", 72, y, 0, 0, 1) for y in (104, 136, 168)])
room(673, town=630, title="House in Mercator", style="brick", inner=(1, 5, 11, 11), out=("E", 7, 7), dist=17, F=["Bed 1,5 2,7 S", "Drawers 3,5 4,5 S =1,1,.6", "Bed 5,5 6,7 S", "Glass_Cabinet 8,5 9,5 S =1,1,.7", "Bookcase_Long 10,5 11,5 S =1,1,.75", "Table_Small 1,10 2,11 S"], rugs=[("red", 129, 114, 174, 176)])
room(676, town=630, title="Fahl's hall", style="grey", inner=(5, 5, 18, 12), out=("E", 10, 10), dist=18, stage=[(5, 5, 8, 12, 1, "stage")], X=[("sculptures/Knight.glb", 90, 90, 16, 90, 1), ("sculptures/Knight.glb", 90, 200, 16, 90, 1), (B + "Disc.glb", 116, 132, 16.1, 0, 1)],
     ways=[dict(room=677, at=(120, 200), z=16, dir=(0, -1), zone=(112, 206, 128, 240), zz=(0, 40), door=("S", 7, 7, 16))])
room(677, town=630, title="House in Mercator", style="brick", inner=(5, 5, 11, 12), F=["Bed 5,10 6,12 S", "Drawers 5,8 5,8 E", "Bookcase_Long 5,6 5,7 E =1,1,.66", "Bookcase 11,5 11,5 S", "Table_Small 9,8 10,9 S"], shelf=[("W", 80, 142, 63)],
     ways=[dict(room=676, at=(120, 88), z=0, dir=(0, 1), zone=(112, 44, 128, 74), door=("N", 7, 7))])
room(687, town=630, title="House in Mercator", style="brick", inner=(1, 1, 7, 8), out=("E", 6, 6), F=["Glass_Cabinet 1,1 1,2 E =1,1,1.33", "Hearth 1,3 1,5 E", "Bookcase_Long 1,7 1,8 E =1,1,.7", "Bed 2,7 4,8 E", "Table_Small 5,3 6,4 S"])
room(689, town=630, title="House in Mercator", style="brick", inner=(1, 1, 7, 7), out=("E", 3, 3), F=["Bed 1,1 2,3 S", "Drawers 1,5 1,6 E", "Bookcase 1,7 1,7 E", "Glass_Cabinet 6,1 7,1 S =1,1,.7"], shelf=[("N", 80, 128, 55)])
room(691, town=630, title="House by the castle", style="brick", inner=(1, 0, 7, 7), out=("E", 5, 5), F=["Oven 1,0 1,2 E", "Stool 1,3 1,3 E =1.4,1.4,1", "Table_Small 4,4 5,5 S", "Glass_Cabinet 6,0 7,0 S =1,1,.7"], rugs=[("green", 49, 33, 111, 127)], shelf=[("W", 0, 62, 63), ("N", 80, 128, 55)],
     ways=[dict(room=693, at=(24, 104), z=0, dir=(1, 0), zone=(-30, 96, 10, 112), door=("W", 6, 6))])
room(693, town=630, title="House by the castle, bedroom", style="brick", inner=(1, 0, 6, 7), F=["Bed 1,6 3,7 E", "Bookcase_Long 2,0 5,0 S", "Stool 1,1 1,1 S"], rugs=[("red", 50, 34, 95, 87)], ways=[dict(room=691, at=(104, 104), z=0, dir=(-1, 0), zone=(118, 96, 150, 112), door=("E", 6, 6))])
room(695, town=630, title="The closed shop", style="teal", inner=(11, 11, 22, 20), out=("E", 18, 18), dist=18, F=["Shop_Counter 14,15 15,20 E"], tops=[([(15, 11, 20, 11)], 16, "shop")], X=[("sculptures/Knight.glb", 184, 185, 0, 0, 1), ("sculptures/Knight.glb", 360, 185, 0, 0, 1)],
     ways=[dict(room=698, at=(184, 208), z=0, dir=(1, 0), zone=(130, 192, 170, 224), door=("W", 12, 13))])
room(698, town=630, title="Behind the closed shop", style="brick", inner=(2, 2, 8, 11), dist=17, F=["Hearth 2,3 2,5 E", "Bed 2,10 4,11 E", "Table 5,5 7,6 S"], X=[(B + "Armour_Heap.glb", 41, 41, 0, 45, 1)], ways=[dict(room=695, at=(136, 64), z=0, dir=(-1, 0), zone=(150, 48, 182, 80), door=("E", 3, 4))])
room(699, town=630, title="The church of Mercator", like=613)
room(667, town=630, title="House at the wall", style="brick", inner=(1, 3, 7, 7), base=1, out=("E", 6, 6), F=["Drawers_Books 5,3 5,6 E =1,1,.66", "Low_Box 6,3 7,4 S", "Bookcase_Long 3,3 4,3 S"], shelf=[("N", 32, 62, 63)],
     when=[("until", "20.0", "kerker_things/Hatch_Shut.glb", 32, 112, 0, 0), ("when", "20.0", "kerker_things/Hatch_Open.glb", 32, 112, 0, 0)], ways=[dict(dun=646, flag="20.0", at=(32, 112), z=0, dir=(0, -1), zone=(17, 102, 47, 128), zz=(-6, 8))])
# ---- Verla (2026-12-26): the maps of the houses of Mercator and Ryuma again in the olive bricks of the bar; own: 717 behind the shop, 722 ---------------------------------------------------------------------
room(713, town=711, title="House in Verla", like=691, style="green", other={693: 715}); room(715, town=711, title="House in Verla, bedroom", like=693, style="green", other={691: 713})
room(719, town=711, title="The shop of Verla", like=695, other={698: 717})
room(717, town=711, title="Behind the shop of Verla", style="green", inner=(1, 0, 7, 9), dist=17, F=["Drawers 1,0 1,2 E", "Bookcase_Long 1,3 1,4 E =1,1,.8", "Bed 1,7 2,9 S", "Table_Small 6,4 7,5 S"], rugs=[("green", 66, 50, 126, 142)], X=[("sculptures/Knight.glb", 120, 9, 0, 0, 1)],
     ways=[dict(room=719, at=(112, 32), z=0, dir=(-1, 0), zone=(134, 16, 166, 48), door=("E", 1, 2))])
room(721, town=711, title="The church of Verla", like=613)
room(722, town=711, title="House in Verla", style="green", inner=(6, 4, 13, 15), out=("S", 9, 9), dist=18, F=["Hearth 6,4 8,4 S", "Drawers 6,6 6,7 E =1,1,1", "Glass_Cabinet 6,8 6,9 E", "Bookcase_Long 10,4 10,5 E =1,1,.7", "Bed 11,4 13,5 E", "Table_Long 8,11 11,13 S"], rugs=[("green", 114, 130, 207, 239)], shelf=[("N", 97, 159, 63)])
room(724, town=711, title="House in Verla", like=620, style="green")
for n, k in list(R.items()):
    if "like" in k:
        o = k.pop("other", {}); new = dict(R[k.pop("like")]); new.update(k); R[n] = new
        if "ways" in new: new["ways"] = [dict(w, room=o.get(w["room"], w["room"])) for w in new["ways"]]
