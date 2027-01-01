#!/usr/bin/env python3
"""furnish.py [ROOM ...]  -- furnishes the houses of Ryuma and Mercator: writes remake/godot/rooms/room<N>.json (places of our own models, message numbers; no pictures or texts of the game).
  furniture, counters, doors, stairs   lib/town_rooms_data.py (read by hand on the height maps)
  wall pieces and what stands on the furniture   found in the pictures of the user's ROM: a picture cut out once (T) is searched in the colour NUMBERS of every room (so it is found under other palettes too),
                    its place follows from the projection: U = x - y + 1184, V = (x + y) / 2 + 192 - z; on a wall x or y is known, on furniture z
  people, what they say, wares, prices, chests   room table, tools/room_talk.py, ShopScript $024D34, ItemProperties $029304, ChestContents $09EABE
Also prints the doors of the towns (house list for rooms/doors.json)."""
import json, math, os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LS = os.path.join(HERE, "..", "..", "landstalker"); sys.path[:0] = [os.path.join(HERE, "..", "lib"), os.path.join(LS, "tools"), HERE]
import numpy as np
import roomdata as rd, romrender, roomgraph, room_talk, outdoor_room
from town_rooms_data import R as ROOMS
import castle_rooms_data as castle      # Mercator castle: rooms of any outline, several floors
ROOMS = {**ROOMS, **castle.R}
ROM = os.environ.get("R_ROM") or os.path.expanduser("~/Documents/NonSteamGames/landstalker/landstalker.md"); ROMB = open(ROM, "rb").read(); w16 = lambda a: ROMB[a] << 8 | ROMB[a + 1]; OUT = os.path.join(HERE, "..", "godot", "rooms"); _c = {}
LATER = {**castle.LATER, **{n: [("40.0", n + 1)] for n in (713, 715, 717, 719, 722, 724)}}      # Verla: the freed town (table $00A3D8)
T = {  # name: (room, x0, y0, x1, y1 in the picture, model, how)   how: W / N = on that wall, T = stands on something, F = on the floor
 "note_N": (616, 144, 67, 152, 78, "massan_deco/Paper_Note", "N"), "note_W": (616, 56, 67, 64, 78, "massan_deco/Paper_Note", "W"), "big_N": (668, 281, 121, 295, 142, "room_things/Note_Framed", "N"), "big_W": (668, 153, 146, 167, 166, "room_things/Note_Framed", "W"),
 "red_W": (695, 73, 82, 87, 102, "room_things/Note_Framed_Red", "W"), "red_N": (615, 184, 82, 199, 102, "room_things/Note_Framed_Red", "N"), "vent_W": (616, 72, 50, 88, 64, "room_things/Vent_Strip", "W"), "vent_N": (616, 104, 41, 120, 56, "room_things/Vent_Strip", "N"),
 "grid_W": (704, 168, 41, 182, 62, "room_things/Vent_Grid", "W"), "grid_N": (668, 249, 82, 264, 102, "room_things/Vent_Grid", "N"), "grid2_W": (673, 74, 89, 88, 109, "room_things/Vent_Grid", "W"),
 "win_N": (616, 130, 78, 151, 110, "wall_openings/Window_House", "N"), "win_W": (675, 136, 55, 157, 86, "wall_openings/Window_House", "W"), "win3_W": (620, 56, 70, 94, 112, "room_things/Window_Three", "W"), "win3_N": (623, 324, 63, 360, 102, "room_things/Window_Three", "N"),
 "slit_W": (677, 40, 111, 61, 125, "room_things/Window_Low", "W"), "slit_N": (675, 211, 22, 232, 37, "room_things/Window_Low", "N"), "land_N": (704, 233, 25, 262, 61, "wall_things/Landscape", "N"), "land_W": (618, 42, 75, 70, 110, "wall_things/Landscape", "W"),
 "swords_W": (477, 30, 78, 51, 116, "kado/Sword_Rack", "W"), "gem_W": (477, 54, 65, 69, 86, "kado/Shield_Gem", "W"),
 "tap_W": (668, 105, 162, 135, 197, "room_things/Tapestry", "W"), "tap_N": (623, 281, 26, 312, 62, "room_things/Tapestry", "N"), "lan_N": (695, 203, 41, 214, 61, "lamps/Wall_Lantern", "N"), "lan_W": (615, 122, 42, 134, 61, "lamps/Wall_Lantern", "W"),
 "swin_N": (615, 211, 62, 232, 94, "wall_openings/Window_Shop", "N"), "swin_W": (615, 71, 62, 92, 94, "wall_openings/Window_Shop", "W"), "axes_N": (615, 251, 91, 293, 130, "wall_things/Axes_Crossed", "N"), "axes_W": (678, 154, 26, 197, 66, "wall_things/Axes_Crossed", "W"),
 "spears_W": (695, 92, 61, 131, 139, "wall_things/Spear_Rack_Wall", "W"), "board_N": (695, 209, 72, 223, 95, "room_things/Nail_Board", "N"), "board_W": (678, 88, 80, 104, 102, "room_things/Nail_Board", "W"), "sun_W": (685, 41, 106, 71, 150, "room_things/Sun_Cloth", "W"),
 "glass_N": (613, 154, 17, 168, 60, "wall_openings/Window_Stained", "N"), "cand_N": (613, 175, 32, 191, 64, "lamps/Candelabra", "N"),
 "plates": (616, 169, 97, 183, 111, "room_things/Plates", "T"), "blue": (616, 186, 96, 191, 110, "room_things/Bottle_Tall", "T"), "flower": (616, 32, 81, 40, 104, "massan_deco/Flower_Vase", "T"), "flask": (616, 48, 84, 56, 97, "massan_deco/Flask_Blue", "T"),
 "frame": (616, 58, 82, 69, 95, "town_furniture/Jewel_Frame", "T"), "box": (622, 90, 116, 103, 127, "town_furniture/Wood_Box", "T"), "jar": (616, 159, 129, 177, 159, "room_things/Jar_Olive", "F")}
CASTLE = {  # the castle's own pictures, places in the whole picture (rulers of rom_picture.py); looked for only there
 "jewel_W": (59, 981, 259, 995, 275, "lamps/Lamp_Jewel", "W"), "jewel_N": (59, 1184, 306, 1198, 322, "lamps/Lamp_Jewel", "N"), "paint_W": (59, 960, 265, 1008, 326, "wall_things/Painting", "W"), "paint_N": (59, 1168, 312, 1216, 374, "wall_things/Painting", "N"), "paint_s": (51, 1072, 248, 1105, 303, "wall_things/Painting", "W"),
 "arch_W": (98, 1058, 210, 1071, 255, "wall_openings/Window_Arched", "W"), "arch_N": (88, 1216, 169, 1232, 216, "wall_openings/Window_Arched", "N"), "wcand_W": (78, 1028, 295, 1040, 312, "lamps/Wall_Candles", "W"), "wcand_N": (78, 1248, 256, 1259, 272, "lamps/Wall_Candles", "N"), "tail_W": (78, 1089, 248, 1104, 277, "wall_things/Banner_Tail", "W"), "tail_N": (78, 1232, 233, 1247, 262, "wall_things/Banner_Tail", "N"),
 "kwin_N": (68, 1200, 152, 1215, 180, "wall_openings/Window_Slit", "N"), "kwin_W": (67, 1152, 193, 1167, 219, "wall_openings/Window_Slit", "W"), "spic_N": (67, 1264, 201, 1278, 221, "wall_things/Picture_Small", "N"), "pan_W": (68, 1155, 175, 1164, 201, "wall_things/Pan", "W"), "pan_N": (68, 1187, 168, 1198, 191, "wall_things/Pan", "N")}
HIGH = {"Paper_Note": 8, "Note_Framed": 17, "Note_Framed_Red": 17, "Vent_Strip": 9, "Vent_Grid": 19, "Window_House": 31, "Window_Three": 29, "Window_Low": 14, "Landscape": 22, "Tapestry": 30, "Wall_Lantern": 20, "Window_Shop": 31, "Axes_Crossed": 35, "Spear_Rack_Wall": 57, "Nail_Board": 20, "Sun_Cloth": 32, "Window_Stained": 40, "Candelabra": 22, "Plates": 3, "Bottle_Tall": 13, "Flower_Vase": 16, "Flask_Blue": 11, "Jewel_Frame": 10, "Wood_Box": 7, "Jar_Olive": 21, "Lamp_Jewel": 18, "Painting": 40, "Window_Arched": 37, "Wall_Candles": 13, "Banner_Tail": 24, "Window_Slit": 22, "Picture_Small": 16, "Pan": 25}
KEEP = {"plates": .55, "jar": .55, "glass_N": .6, "cand_N": .6, "sun_W": .8}; SIZE = {"Landscape": 1.15, "Tapestry": 1.0}
HALL = {"Glass_Cabinet": ("town_furniture", 48), "Bookcase": ("town_furniture", 48), "Drawers": ("town_furniture", 32), "Low_Box": ("town_furniture", 16), "Drawers_Books": ("town_furniture", 48), "Table": ("town_furniture", 14), "Bookcase_Long": ("town_furniture", 48), "Bookcase_Tall": ("town_furniture", 64), "Hearth": ("town_furniture", 32), "Oven": ("town_furniture", 32),
        "Table_Long": ("town_furniture", 14), "Table_Small": ("town_furniture", 14), "Bench": ("town_furniture", 14), "Bed": ("town_furniture", 13), "Shop_Counter": ("town_furniture", 16), "Table_Cloth": ("town_furniture", 15), "Stool": ("small_things", 14), "Sideboard": ("castle_furniture", 32), "Bookcase_Castle": ("castle_furniture", 80), "Table_Gold": ("castle_furniture", 16), "Dressing_Table": ("castle_furniture", 20)}
WIDE = {"Glass_Cabinet": 32, "Bookcase": 16, "Drawers": 48, "Low_Box": 32, "Drawers_Books": 64, "Table": 48, "Bookcase_Long": 64, "Bookcase_Tall": 32, "Hearth": 48, "Oven": 48, "Table_Long": 64, "Table_Small": 32, "Bench": 48, "Bed": 32, "Shop_Counter": 96, "Table_Cloth": 32, "Stool": 16, "Sideboard": 32, "Bookcase_Castle": 64, "Table_Gold": 48, "Dressing_Table": 32}
for k, (w, deep) in {"Armchair": (32, 31), "Banquet_Laid": (128, 16), "Bed_Castle": (32, 14), "Bed_Grand": (48, 16), "Bed_Guard": (32, 14), "Dresser": (48, 32), "Fireplace_Clock": (32, 32), "Kitchen_Counter": (64, 16), "Library_Shelf": (80, 80), "Nightstand": (32, 17), "Plate_Cupboard": (32, 64), "Sideboard_Low": (32, 16), "Sofa_Castle": (64, 30), "Spear_Rack_Long": (48, 48),
                      "Table_Gold_Side": (48, 16), "Wardrobe_Castle": (32, 64), "Wardrobe_Grand": (80, 80), "Grill": (48, 22), "Stove": (48, 17), "Hotplate": (32, 17), "Plank_Crate": (48, 16), "Grand_Piano": (48, 30), "Stool_Castle": (16, 15)}.items(): WIDE[k] = w; HALL[k] = ("castle_furniture", deep)
WIDE.update(Table_Laid=64, Wardrobe=32); HALL.update(Table_Laid=("town_furniture", 14), Wardrobe=("town_furniture", 48))
SAYS = {672: {0: ["0352", "0353"]}, 676: {0: ["05AA"]}, 694: {0: ["05E0"]}}      # speakers whose script starts a small game (balls, training, tidying jars): the games are not built yet, they say what fits without one
YAW = {"S": 0, "E": 90, "N": 180, "W": 270}
WARE = {192: ("ekeeke", "massan_items/EkeEke", .85), 201: ("steel_breast", "steel_breast/Steel_Breast", 1), 209: ("awakening", "massan_items/Book_Awakening", 1), 210: ("detox_grass", "room_things/Detox_Grass", .85), 211: ("gaia_statue", "room_things/Gaia_Statue", .8), 212: ("golden_statue", "room_things/Golden_Statue", .75),
        225: ("detox", "massan_items/Book_Detox", 1), 226: ("anticurse", "massan_items/Book_AntiCurse", 1), 227: ("record", "massan_items/Book_Record", 1), 229: ("register", "massan_items/Hotel_Register", 1), 230: ("map", "massan_items/Island_Map", 1), 237: ("dahl", "room_things/Dahl", .75), 238: ("restoration", "destel_things/Restoration", .8), 254: ("life_stock", "massan_items/Life_Stock", .85)}
BOOK = {209: "awake", 225: "detox", 226: "curse", 227: "record"}
PEOPLE = dict(outdoor_room.PEOPLE); PEOPLE.update({122: ("game/near/pockets/Pockets.glb", 32), 16: ("priest/Priest.glb", 32), 51: ("castle_folk/Shopkeeper.glb", 33), 52: ("castle_folk/Dexter.glb", 34), 110: ("castle_folk/Arthur.glb", 34), 133: ("castle_folk/Zak.glb", 38), 112: ("duke/Duke.glb", 34), 109: ("townsfolk/Man_Brown.glb", 32), 41: ("monsters/Skeleton_White.glb", 32), 4: ("orc/Orc_yellow.glb", 31)})

def pic(n):
    if n in _c: return _c[n]
    q = rd.load(ROM, n); g, r, pa, pb, pal = q["planes"]; tp = romrender.tile_cache(g["tiles"]); U0, V0, W, H = rd.window(q); W = (W + 7) // 8 * 8; H = (H + 7) // 8 * 8; im = np.zeros((H, W), np.uint8)
    for p in (pb, pa):
        for v in range(H // 8):
            for u in range(W // 8):
                t = p.t.get((u + U0 // 8, v + V0 // 8))
                if t: a = np.array(tp(t[0], t[3], t[4]), np.uint8); s = im[v * 8:v * 8 + 8, u * 8:u * 8 + 8]; s[a > 0] = a[a > 0]
    _c[n] = (im, U0, V0, q["cells"]); return _c[n]

def find(n):
    im, U0, V0, cells = pic(n); H, W = im.shape; F = []
    if n in castle.R and "jewel_W" not in T:
        for k, (r, x0, y0, x1, y1, m, how) in CASTLE.items(): _, u, v, _ = pic(r); T[k] = (r, x0 - u, y0 - v, x1 - u, y1 - v, m, how)
    for name, (r, x0, y0, x1, y1, m, how) in T.items():
        s = pic(r)[0][y0:y1, x0:x1]; h, w = s.shape; mk = s > 0
        for y in range(y0 % 8 - 8, H, 8):
            for x in range(x0 % 8 - 8, W, 8):
                a, b, c, d = max(0, y), min(H, y + h), max(0, x), min(W, x + w)
                if b - a < h * .6 or d - c < w * .6: continue
                k = (im[a:b, c:d] == s[a - y:b - y, c - x:d - x])[mk[a - y:b - y, c - x:d - x]].sum() / mk.sum()
                if k > KEEP.get(name, .72): F.append((float(k), name, x, y))
    big = lambda f: (T[f[1]][3] - T[f[1]][1]) * (T[f[1]][4] - T[f[1]][2]); F.sort(key=lambda f: (-(f[0] > .97), -big(f) if f[0] > .97 else 0, -f[0])); keep = []
    same = lambda a, b: a == b or {a, b} in ({"big_N", "red_N"}, {"big_W", "red_W"}, {"win_N", "win3_N"}, {"win_W", "win3_W"})
    for f in F:
        if not any(same(f[1], g[1]) and abs(f[2] - g[2]) < 26 and abs(f[3] - g[3]) < 20 if f[1][:3] == "win" or g[1][:3] == "win" else same(f[1], g[1]) and abs(f[2] - g[2]) < 8 and abs(f[3] - g[3]) < 8 for g in keep): keep.append(f)
    return keep, U0, V0

def folk_in(n, J, cells, beds=(), base=0, stage=None):
    """people, what they say, wares, chests and vases of a room (also for tools/furnish_log.py)"""
    X0, Y0, X1, Y1 = J["inner"]; beds = list(beds)
    # ---- people, texts, wares
    talk = room_talk.read(ROMB, n, stage); talk.update({k: {"lines": v} for k, v in SAYS.get(n, {}).items()}); ents = roomgraph.read(ROMB)["entities"].get(n, []); folk = []; wares = []; chests = []; lifts = []; says = {}; nr = 0;
    for e_ in ents:
        x = 16 * (e_["x"] - 12) + 8 + (8 if e_["half_x"] else 0); y = 16 * (e_["y"] - 12) + 8 + (8 if e_["half_y"] else 0); t = e_["type"]; cell = cells.get((e_["x"] - 12, e_["y"] - 12)); z = 16 * (cell["h"] if cell else e_["z"]) - 16 * base
        if t in WARE:
            # the books of a church stand before the north or the west wall and always show their cover to the room (613 699 were turned by hand, 721 749 came out with the back to the front again; user 2027-01-01)
            name, f, s = WARE[t]; wares.append((t, {"item": name, "file": f + ".glb", "x": x, "y": y, "z": round(z + .1, 1), "yaw": [0, 90, 0, 90][e_["orient"]] if t in BOOK else (20 if t == 229 else 0), "size": s}))
        elif t == 18: chests.append([x, y, z, [0, 270, 180, 90][e_["orient"]]])      # the lock looks into the room (user 2026-12-23), as in Massan
        elif t == 19: lifts.append({"item": "ball", "file": "room_things/Ball.glb", "x": x, "y": y, "z": z, "yaw": 0})
        elif t == 17: lifts.append({"item": "vase", "file": "massan_household/Vase.glb", "x": x, "y": y, "z": z, "yaw": (x * 7) % 360})
        elif t in PEOPLE and X0 - 1 < x < X1 + 1 and Y0 - 1 < y < Y1 + 1 and (n, t) not in ((710, 110), (707, 110)):
            f, h = PEOPLE[t]; mode = "stand" if t in (109, 41, 4) or e_["speed"] == 0 or e_["behaviour"] == 0 else "stroll" if e_["behaviour"] in (1, 121) else "stand"; dl = e_["dialogue"]
            o = {"file": f, "x": x, "y": y, "z": z, "face": [180, 90, 0, -90][e_["orient"]], "mode": mode, "tall": h, "speed": e_["speed"], "talk": dl}
            if t == 109: q = min(beds, key=lambda b: abs(b[0] - x) + abs(b[1] - y)); beds.remove(q); o.update(x=q[0], y=q[1], z=14.0, face=q[2], lie=True)
            folk.append(o)
            if dl in talk and talk[dl]["lines"]: says[str(dl)] = {k: v for k, v in talk[dl].items() if k in ("lines", "yes", "no") and v}
    J["people"] = folk; J["talk"] = says
    return wares, chests, lifts

def furnish(n):
    d = ROOMS[n]; a, b, c, e = d["inner"]; X0, Y0, X1, Y1 = 16 * a, 16 * b, 16 * c + 16, 16 * e + 16; base = d.get("base", 0); J = {"note": "made by tools/furnish.py from lib/town_rooms_data.py and the user's ROM; do not edit by hand", "title": d["title"], "shell": "%s/Room%d" % (d.get("shell", "town_rooms"), n), "inner": [X0, Y0, X1, Y1], "dist": d.get("dist", 15.5), "town": d["town"]}
    if base: J["lower"] = 16 * base
    pcs = []; boxes = []; solid = {}; beds = []
    for f in d.get("F", []):
        m, p, q, front, *more = f.split(); up = float(next((v[1:] for v in more if v[0] == "@"), 0)); more = [v for v in more if v[0] == "="]; x0, y0 = map(int, p.split(",")); x1, y1 = map(int, q.split(",")); size = [float(v) for v in more[0][1:].split(",")] if more else [1, 1, 1]; long = (x1 - x0 + 1) if front in "SN" else (y1 - y0 + 1); folder, h = HALL[m]; sx = 16.0 * long / WIDE[m] * (size[0] if m == "Stool" else 1)
        if m == "Bookcase_Castle": sx = .75
        o = {"file": "%s/%s.glb" % (folder, m), "x": 8.0 * (x0 + x1 + 1), "y": 8.0 * (y0 + y1 + 1), "yaw": YAW[front], **({"z": up} if up else {})}
        if abs(sx - 1) > .01 or size != [1, 1, 1]: o["stretch"] = [round(sx, 3), round(size[2], 3), round(size[1], 3)]
        pcs.append(o); boxes.append((16 * x0, 16 * y0, 16 * x1 + 16, 16 * y1 + 16, h * size[2] + up))
        if m == "Bed": beds.append((8 * (x0 + x1 + 1), 16 * y0 + 22, 0) if front == "S" else (16 * x0 + 22, 8 * (y0 + y1 + 1), 90))
    for rr, h, look in d.get("tops", []): boxes += [(16 * p, 16 * q, 16 * r + 16, 16 * s + 16, h) for p, q, r, s in rr]
    for side, f, t, z in d.get("shelf", []):
        L = t - f; o = {"file": "room_things/Shelf_Plank.glb", "x": (f + t) / 2 if side == "N" else X0 + .3, "y": Y0 + .3 if side == "N" else (f + t) / 2, "z": z - 20.5, "yaw": 0 if side == "N" else 90, "wall": side}
        if abs(L - 32) > 1: o["stretch"] = [round(L / 32, 3), 1, 1]
        pcs.append(o); boxes.append((f, Y0, t, Y0 + 14, z) if side == "N" else (X0, f, X0 + 14, t, z))
    keep, U0, V0 = find(n); lost = []
    for k, name, x, y in keep:
        r, x0, y0, x1, y1, m, how = T[name]; U = x + (x1 - x0) / 2 + U0 - 1184; mm = m.split("/")[1]; h = HIGH[mm]; size = SIZE.get(mm, 1)
        if how in "NW":
            V = y + (y1 - y0) / 2 + V0
            if "area" in d:                                  # castle: any wall that is seen there; the one in front counts
                best = None
                for run, (sd, ln, a_, b_, lo, hi, *_) in list(enumerate(castle.walls(d))) + [(-1, q) for q in castle.risers(d) if q[5] - q[4] > 4]:      # -1: below a gallery, that wall never fades
                    if sd != how: continue
                    gx, gy = (16 * ln, 16 * ln - U) if how == "W" else (U + 16 * ln, 16 * ln); t = gy if how == "W" else gx; z = (gx + gy) / 2 + 192 - V - 16 * base - h * size / 2; lo, hi = 16 * (lo - base), 16 * (hi - base) + 80
                    if 16 * a_ <= t <= 16 * b_ + 16 and lo + 4 < z and z + h * size < hi and (best is None or gx + gy > best[0]): best = (gx + gy, gx, gy, z, run)
                if best is None: lost.append(name); continue
                _, gx, gy, z, run = best; o = {"file": m + ".glb", "x": round(gx + (.6 if how == "W" else 0), 1), "y": round(gy + (.6 if how == "N" else 0), 1), "z": round(z, 1), "yaw": 90 if how == "W" else 0, **({"wall": "r%d" % run} if run >= 0 else {})}
                if name == "paint_s": o["stretch"] = [.68, 1, 1]
                if not any(max(p, gx - 6) < min(r_, gx + 6) and max(q, gy - 6) < min(s, gy + 6) and z + h * size < hh for p, q, r_, s, hh in boxes): pcs.append(o)
                continue
            gx, gy = (X0, X0 - U) if how == "W" else (U + Y0, Y0); z = (gx + gy) / 2 + 192 - V - 16 * base - h * size / 2
            if not (Y0 - 4 < gy < Y1 + 4 and X0 - 4 < gx < X1 + 4): lost.append(name); continue
            if any(max(p, gx - 6) < min(r_, gx + 6) and max(q, gy - 6) < min(s, gy + 6) and z + h * size < hh for p, q, r_, s, hh in boxes): continue      # hidden behind furniture: does not happen in the drawing
            o = {"file": m + ".glb", "x": round(gx + (.4 if how == "W" else 0), 1), "y": round(gy + (.4 if how == "N" else 0), 1), "z": round(max(0, min(z, 79 - h * size)), 1), "yaw": 90 if how == "W" else 0, "wall": how}
        else:                                                                       # the middle of its foot
            foot = {"plates": 3.4, "blue": 1.4, "flower": 1.5, "flask": 1.5, "frame": 2.0, "box": 3.2, "jar": 4.0}[name]; V = y + (y1 - y0) + V0 - foot; best = None
            for p, q, r_, s, hh in (boxes if how == "T" or name == "jar" and d["style"] == "moss" else []) + [(X0, Y0, X1, Y1, 0)]:
                t = V - 192 + hh + 16 * base; gx, gy = t + U / 2, t - U / 2
                out = max(p - gx, gx - r_, q - gy, gy - s, 0)
                if out < 4 and (best is None or (out > 1, -hh) < best[0]): best = ((out > 1, -hh), min(max(gx, p + 3), r_ - 3), min(max(gy, q + 3), s - 3), hh)
            if best is None: lost.append(name); continue
            o = {"file": m + ".glb", "x": round(best[1], 1), "y": round(best[2], 1), "z": round(best[3] + (.1 if best[3] else 0), 1), "yaw": {"frame": 45, "box": 0}.get(name, (len(pcs) * 47) % 360)}
            if name == "jar" and d["style"] == "moss": o["file"] = "room_things/Jar_Green.glb"
            if name == "jar" and not best[3]: o["z"] = 0.0; solid[(int(best[1] // 16), int(best[2] // 16))] = 18
            if name == "plates": pcs.append(dict(o, z=round(o["z"] + 2.6, 1), yaw=20)); pcs.append(dict(o, z=round(o["z"] + 5.2, 1), yaw=70))
        if size != 1: o["size"] = size
        pcs.append(o)
    pcs += [dict(file=f if f.endswith(".glb") else f + ".glb", x=x, y=y, z=z, yaw=yw, **({"stretch": list(s)} if isinstance(s, tuple) else {"size": s} if s != 1 else {})) for f, x, y, z, yw, s in d.get("X", [])]
    pcs += [{k: v, "file": f, "x": x, "y": y, "z": z, "yaw": yw} for k, v, f, x, y, z, yw in d.get("when", [])]      # things that are there from ("when") / up to ("until") a story flag
    if "slits" in d:                                                                # narrow windows of the lighthouse: places along the walls, heights
        for t in d["slits"][0]: pcs += [{"file": "wall_openings/Window_Slit.glb", "x": t if s == "N" else X0 + .4, "y": Y0 + .4 if s == "N" else t, "z": z, "yaw": 0 if s == "N" else 90, "wall": s} for z in d["slits"][1:] for s in "NW"]
    if d.get("wells") and "fall" not in d: solid.update({(x, y): 0 for x in range(d["hole"][0], d["hole"][2] + 1) for y in range(d["hole"][1], d["hole"][3] + 1)})      # the open shaft: nobody walks into it
    if d.get("church"):
        cx, cy = X0, Y0 + 64; pcs += [{"file": "massan_household/Angel_Stage.glb", "x": X0 + 8.2, "y": cy, "z": 16, "yaw": 90}, {"file": "massan_angel/Angel_Statue.glb", "x": X0 + 9.5, "y": cy, "z": 32.1, "yaw": 90}, {"file": "town_furniture/Altar.glb", "x": X0 + 40, "y": cy, "z": 16, "yaw": 90}, {"file": "town_furniture/Pew.glb", "x": X0 + 136, "y": Y0 + 8, "yaw": 0}]
        pcs += [{"file": "wall_things/Gold_Crest.glb", "x": X0 + .5, "y": cy + s * 44, "z": 34, "yaw": 90, "wall": "W"} for s in (-1, 1)] + [{"file": "lamps/Candle_Dish.glb", "x": X0 + 12, "y": cy + s * 22, "z": 16.1, "yaw": 90, "size": 1.3} for s in (-1, 1)]
    J["pieces"] = pcs
    hung = [o for o in pcs if o["file"] == "wall_things/Painting.glb" and "wall" in o]; half = lambda o: 24 * o.get("stretch", [1])[0]      # the narrow picture is found again inside the wide one: two in one plane flickered (51, 59, 103; user 2026-12-25)
    for o in hung:
        if half(o) < 24 and any(q is not o and half(q) == 24 and q["yaw"] == o["yaw"] and abs(q["z"] - o["z"]) < 20 and abs(q["x"] - o["x"]) + abs(q["y"] - o["y"]) < 24 + half(o) - 4 and min(abs(q["x"] - o["x"]), abs(q["y"] - o["y"])) < 3 for q in hung): pcs.remove(o)
    if "area" in d: J["runs"] = [[sd, 16 * ln, 16 * a_, 16 * b_ + 16] for sd, ln, a_, b_, *_ in castle.walls(d)]
    # ---- ways
    def rect(o, z0=0):
        s, p, q = o[:3]; u, v = 16 * p + 1, 16 * q + 15; return {"E": ([X1 + 10, u - 3, 30, v - u + 6], [1, 0], [X1 + 24, (u + v) / 2]), "W": ([X0 - 40, u - 3, 30, v - u + 6], [-1, 0], [X0 - 24, (u + v) / 2]), "S": ([u - 3, Y1 + 10, v - u + 6, 30], [0, 1], [(u + v) / 2, Y1 + 24]), "N": ([u - 3, Y0 - 40, v - u + 6, 30], [0, -1], [(u + v) / 2, Y0 - 24])}[s]
    if "out" in d:
        r_, dr, at = rect(d["out"]); J["out"] = {"rect": r_, "dir": dr, "scene": "res://route.tscn"}; J["in"] = {"at": at, "dir": [-dr[0], -dr[1]], "passes": 24}
    if "gate" in d:
        g = d["gate"]; q = g["zone"]; J["out"] = {"rect": [q[0], q[1], q[2] - q[0], q[3] - q[1]], "z": [g["z"] - 8, g["z"] + 12], "dir": [-g["dir"][0], -g["dir"][1]], "scene": "res://route.tscn", "run": next(k for k, r in enumerate(J["runs"]) if r[0] == g["side"] and r[1] == g["line"] and r[2] <= g["mid"] <= r[3])}; J["in"] = {"at": list(g["at"]), "z": g["z"], "dir": list(g["dir"]), "passes": 16}
    if d.get("ways"):
        J["ways"] = [{**({"twin": "b"} if w.get("twin") else {}), "rect": [w["zone"][0], w["zone"][1], w["zone"][2] - w["zone"][0], w["zone"][3] - w["zone"][1]], "z": list(w.get("zz", (-6, 6))), "dir": [-w["dir"][0], -w["dir"][1]], "room": w.get("room", 0), **{k: w[k] for k in ("dun", "flag") if k in w}} for w in d["ways"]]
        J["arrive"] = {("dun%d" % w["dun"] if "dun" in w else "room%d%s" % (w["room"], "b" if w.get("twin") else "")): {"at": [8 * int(w["at"][0] // 8), 8 * int(w["at"][1] // 8)], "z": w["z"], "dir": list(w["dir"]), "passes": 16} for w in d["ways"]}
        if "in" not in J: J["in"] = next(iter(J["arrive"].values()))
    cells = pic(n)[3]; wares, chests, lifts = folk_in(n, J, cells, beds, base)
    if n in LATER:                                    # who is there once the story has gone on
        J["later"] = []
        for flag, m in LATER[n]:
            K = {"inner": J["inner"]}; more = folk_in(m, K, cells, beds, base)[0]; wares += [(t, dict(o, when=flag)) for t, o in more if t not in [q[0] for q in wares]]; J["later"].append({"flag": flag, "room": m, "people": K["people"], "talk": {str(d_): {k: v for k, v in e_.items() if k in ("lines", "yes", "no") and v} for d_, e_ in room_talk.read(ROMB, n).items() if e_["lines"]}})      # the speakers are numbered through all versions of a room
    if "fall" in d: J["fall"] = d["fall"]; J["hole"] = d["hole"]                          # RoomFallDestination $00A1A8: 626 -> 625 -> 612, through the shaft of the lighthouse
    if "view" in d: J["view"] = dict(d["view"])
    if "still" in d or d.get("menagerie"): J["still"] = d.get("still", .5)
    if d["style"] == "open": J["shell"] = ""; J["open"] = True
    ce = [(k[0], k[1]) for k, v in cells.items() if v["ft"] == 0x0E]
    if wares: shop(n, J, wares, ce, d)
    if n == 719:             # the keeper of Verla is ill as long as the town is taken (every line of his asks for flag 40.0, code $025EA0 on), afterwards he is well and grateful
        sale = lambda q: {"sale": dict(zip(("show", "ask", "yes", "poor", "no"), q[0])), "map": {"show": q[1], "ask": q[2], "yes": [], "poor": [], "no": []}}
        J["shop"].update(hello=["00CC", "00CD", "00CE"], bye=["00CF"], thief=["00D6"], deals=sale(((["00D0"], ["00D1"], ["00D2"], ["00D3", "00D4"], ["00D5"]), ["00D7"], ["00D8"])))
        J["later"][0]["shop"] = dict(hello=["00D9"], bye=["00DA"], thief=["00E0"], deals=sale(((["00DB"], ["00DC"], ["00DD"], ["00DE"], ["00DF"]), ["00E1"], ["00E2"])))
    if chests:
        first = ROMB[0x9E78E + n]; J["chests"] = [{"item": {0: "ekeeke", 62: "life_stock"}.get(ROMB[0x9EABE + first + i], "ekeeke"), "x": q[0], "y": q[1], "z": q[2], "yaw": q[3]} for i, q in enumerate(chests)]; J.setdefault("solid", []); J["solid"] += [[int(q[0] // 16), int(q[1] // 16), 14 + q[2]] for q in chests]
    if lifts: J["lift"] = lifts
    if solid: J.setdefault("solid", []); J["solid"] += [[x, y, h] for (x, y), h in solid.items()]
    J["windows"] = []
    if os.path.exists(os.path.join(OUT, "room%d.json" % n)) and not (os.environ.get("LANDSTALKER_SEED") or "--seed" in sys.argv):      # a room file of ours (user 2026-12-25): edited in remake/godot/rooms, not made again from the ROM
        print("furnish: room%d.json is a room file of ours: not overwritten (LANDSTALKER_SEED=1 to make it again)" % n); return J
    with open(os.path.join(OUT, "room%d.json" % n), "w") as f:
        head = {k: v for k, v in J.items() if k != "pieces"}; s = json.dumps(head, ensure_ascii=False, indent=1); f.write(s[:-2] + ',\n "pieces": [\n' + ",\n".join("  " + json.dumps(p) for p in pcs) + "]\n}\n")
    print("room %d %-28s %3d pieces, %d people, %d texts, %d wares%s%s" % (n, d["title"], len(pcs), len(J["people"]), len(J["talk"]), len(wares), ", chest " + J["chests"][0]["item"] if chests else "", ", not placed: " + " ".join(lost) if lost else ""))

SHOPS = 0x24D34; SPECIAL = 0x24ACE
def script(b, v, n=4):
    """a word of the shop table (list starts at b): text -> [ids]; code -> the words behind its call"""
    t = room_talk.Talk(ROMB)
    if v & 1: return t.text(b + v - 1)["lines"]
    a = b + (v - 0x10000 if v & 0x8000 else v)
    if w16(a) != 0x6100: return []
    return [t.cmd(a + 4, w16(a + 4 + 2 * k)) for k in range(n)]
def shop(n, J, wares, ce, d):
    b = next((SHOPS + 14 * k for k in range(40) if w16(SHOPS + 14 * k) == n), None); w = [w16(b + 4 + 2 * k) for k in range(5)]; J["shop"] = S = {"hello": script(SHOPS, w[0]) or [], "bye": script(SHOPS, w[1]) or [], "thief": script(SHOPS, w[4]) or []}; fac, fac_life = ROMB[b + 2], ROMB[b + 3]
    xs, ys = [k[0] for k in ce], [k[1] for k in ce]; S["counter"] = [16 * min(xs), 16 * min(ys), 16 * (max(xs) - min(xs) + 1), 16 * (max(ys) - min(ys) + 1)] if ce else [0, 0, 0, 0]; S["wares"] = []; deals = {}
    code = script(SHOPS, w[3]); show = script(SHOPS, w[2], 1)
    if code and any(q["lines"] for q in code): deals["sale"] = {"show": show[0]["lines"], "ask": code[0]["lines"], "yes": code[1]["lines"], "poor": code[2]["lines"], "no": code[3]["lines"]}
    a = 0x24B80                                                                      # own scripts of registers and maps: item, length, room, words
    for a in range(0x24A98, SHOPS, 2):
        if ROMB[a] in (0x25, 0x26) and ROMB[a + 1] in (0x14, 0x0C) and w16(a + 2) == n:
            q = [script(a, w16(a + 4 + 2 * k)) for k in range(8 if ROMB[a + 1] == 0x14 else 4)]
            if ROMB[a] == 0x25: deals["night"] = {"show": q[0], "ask": q[3], "yes": q[4], "after": q[5], "poor": q[6], "no": q[7]}
            else: deals["map"] = {"show": q[0], "ask": q[3], "yes": [], "poor": [], "no": []}
    S["deals"] = {k: v for k, v in deals.items() if v["ask"]}
    for t, o in wares:
        i = t - 192; price = w16(0x29304 + 4 * i + 2); o["deal"] = BOOK.get(t, {229: "night", 230: "map"}.get(t, "sale")); o["price"] = 0 if t in BOOK or t == 230 else price * (fac_life if t == 254 else fac) // 16
        if t == 254 or t == 201: o["once"] = True
        S["wares"].append(o)

if __name__ == "__main__":
    for n in [int(a) for a in sys.argv[1:] if a != "--seed"] or sorted(ROOMS): furnish(n)
