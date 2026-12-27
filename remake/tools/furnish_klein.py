#!/usr/bin/env python3
"""furnish_klein.py [ROOM ..]  -- furnishes the built rooms of area klein (lib/klein_rooms_data.py): 703 660 the wholesaler at the docks of Mercator, 663 .. 666 the Casino Arthurlier, and adds the goods of the new shop to 695 / 698.
Writes godot/rooms/room<N>.json (places of our own models, message numbers; no pictures or texts of the game); lamps and pictures are found in the ROM pictures by tools/furnish.py, wares, prices and lines read from the ROM.
LANDSTALKER_SEED=1 writes over a file that is there."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "lib")]
import furnish as F, castle_rooms_data as castle, klein_rooms_data as KD, roomgraph, furnish_log as L
castle.R.update(KD.R); F.ROOMS.update(KD.R); K = "klein_things/"
WARE = {213: ("mind_repair", "brunnen_things/Mind_Repair", .8), 220: ("anti_paralyze", K + "Anti_Paralyze", .9), 237: ("dahl", "room_things/Dahl", .75), 238: ("restoration", "destel_things/Restoration", .8),
        228: ("spell_book", K + "Pink_Book", .8), 246: ("short_cake", K + "Bunny_Suit", .75), 240: ("oracle_stone", K + "Bunny_Chan", .8), 236: ("death_statue", K + "Death_Statue", .8)}
MEDICINE = (213, 220, 237, 238)      # 42.3 set (he said drugstore), else the odd goods: CustomRoomActions1 $019B62 for room $0295
P = lambda f, x, y, z=0, yaw=0, **k: dict({"file": f + ".glb", "x": x, "y": y, "yaw": yaw}, **({"z": z} if z else {}), **k)
def goods(n, when, until, deal, price):
    out = []
    for e in roomgraph.read(F.ROMB)["entities"][n]:
        if e["type"] not in WARE or price and e["type"] == 220: continue      # Anti Paralyze is not sold as long as the remake knows no paralysis (user 2026-12-27)
        t = e["type"]; name, f, s = WARE[t]; med = t in MEDICINE; x, y = 16 * (e["x"] - 12) + 8 + 8 * bool(e["half_x"]), 16 * (e["y"] - 12) + 8 + 8 * bool(e["half_y"])
        out.append(dict(item=name, file=f + ".glb", x=x, y=y, z=round(16 * F.pic(n)[3][(e["x"] - 12, e["y"] - 12)]["h"] + .1, 1), yaw=0, size=s, deal=deal, price=F.w16(0x29304 + 4 * (t - 192) + 2) if price else 0, when=when + (["42.3"] if med else []), until=until + ([] if med else ["42.3"])))
    return out
SEED = bool(os.environ.get("LANDSTALKER_SEED"))
def save(n, J): os.environ["LANDSTALKER_SEED"] = "1"; L.write(n, J)
def load(n): return json.load(open(os.path.join(F.OUT, "room%d.json" % n)))
def furnish(n):
    if os.path.exists(os.path.join(F.OUT, "room%d.json" % n)) and not SEED: print("furnish_klein: room%d.json is a room file of ours: not overwritten (LANDSTALKER_SEED=1 to make it again)" % n); return
    os.environ["LANDSTALKER_SEED"] = "1"; F.furnish(n); J = load(n); d = KD.R[n]; J["note"] = "seeded by tools/furnish_klein.py from lib/klein_rooms_data.py"; J["solid"] = J.get("solid", []) + [list(q) for q in d.get("solid", [])]
    if d.get("town") is None: J.pop("town", None)
    if n == 660:                                           # empty until the night at the castle is over (20.0) and again once the lighthouse burns (38.1): variants 660 / 661 of the table $00A3D8
        man = {"file": F.PEOPLE[121][0], "x": 328, "y": 400, "z": 0, "face": 90, "mode": "stand", "tall": 32, "speed": 0, "talk": 0}; J["people"] = []; J["talk"] = {}
        J["later"] = [{"flag": "38.1", "room": 660, "people": [], "talk": {}}, {"flag": "20.0", "room": 661, "people": [man], "talk": {"0": {"lines": ["03EE"]}}}]
        J["shop"] = {"hello": ["079A"], "bye": ["079B"], "bye_when": ["42.4", ["079C"]], "thief": ["07A1"], "counter": [336, 384, 16, 64], "rooms": True, "wares": goods(661, ["20.0"], ["38.1", "42.4"], "order", False), "deals": {"order": {"show": ["079D"], "ask": ["079E"], "yes": ["079F"], "poor": ["079F"], "no": ["07A0"]}}}
    if n == 663:
        J["ladder"] = {"x": 66, "y": 152, "dir": [-1, 0], "low": 0, "top": 190, "vine": True}; J["out"] = {"rect": [64, 136, 32, 32], "z": [96, 400], "dir": [-1, 0], "scene": "res://route.tscn", "at": [104, 152, 0.0]}; J["in"] = {"at": [80, 176], "dir": [0, 1], "passes": 0}; J["rope"] = [92, 148]
        J["signs"] = [[4, 22, 1], [4, 31, 2], [4, 40, 3]]
        J["talk"] = {"0": {"lines": ["081D"]}, "1": {"lines": ["0145"]}, "2": {"lines": ["0146"]}, "3": {"lines": ["0147"]}}
    woman = lambda x, y, z=0: {"file": F.PEOPLE[107][0], "x": x, "y": y, "z": z, "face": 0, "mode": "stand", "tall": 32, "speed": 0, "talk": 0}
    if n == 664: J["people"] = [woman(288, 72)]; J["pieces"].append(P("room_things/Ball", 104, 136, .1)); J["talk"] = {"0": {"lines": ["0809", "080A", "080B"]}}; J["game"] = "roulette"      # what it is and what it brings; the question (080C) belongs to the game
    if n == 665:
        J["people"] = [woman(768, 72)] + [{"file": "monsters/%s.glb" % f, "x": 680, "y": y, "z": 8, "face": -90, "mode": "stand", "tall": h, "speed": 0, "talk": -1} for f, y, h in (("Skeleton_White", 72, 32), ("Knight_Teal", 104, 36), ("Golem_Green", 136, 36), ("Mummy_White", 168, 34))]
        J["talk"] = {"0": {"lines": ["0819", "081A", "081B"]}}; J["game"] = "race"
    if n == 666: J["people"] = [woman(768, 648)]; J["talk"] = {"0": {"lines": ["0813", "0814", "0815", "0816"]}}; J["game"] = "toss"; J["chests"] = [{"item": "dahl", "x": 492, "y": 504, "z": -32, "yaw": 90}]; J["solid"] = [[37, 27, 96]]; J["behind"] = 640; J["pieces"].append(P("klein_things/Hen_Passage", 592, 640, 0)); J["ladder"] = {"x": 504, "y": 656, "dir": [0, -1], "low": -32, "top": 16}
    if not J.get("solid"): J.pop("solid", None)
    save(n, J); print("room %d %-34s %3d pieces, %d people" % (n, J["title"], len(J["pieces"]), len(J["people"])))
def closed():
    """695 the closed shop: once everything has been ordered at the docks (42.4) its keeper is well and sells it; 698: his bed is empty then"""
    J = load(695)
    if "shop" in J and not SEED: print("furnish_klein: room695.json has its shop already"); return
    keep = {"file": F.PEOPLE[80][0], "x": 216, "y": 264, "z": 0, "face": 90, "mode": "stand", "tall": 32, "speed": 0, "talk": 0}
    J["later"] = [{"flag": "42.4", "room": 697, "people": [keep], "talk": {"0": {"lines": ["02E8"]}}}]; J["shop"] = {"needs": "42.4", "hello": ["00B7", "00B8"], "bye": ["00B9"], "thief": ["00C0"], "counter": [240, 240, 16, 96], "wares": goods(696, ["42.4"], [], "sale", True) + goods(697, ["42.4"], [], "sale", True), "deals": {"sale": {"show": ["00BA"], "ask": ["00BC"], "yes": ["00BD"], "poor": ["00BE"], "no": ["00BF"]}}}
    save(695, J); J = load(698); boy = [p for p in J["people"] if not p.get("lie")]; J["later"] = [{"flag": "42.4", "room": 698, "people": boy, "talk": J["talk"]}]; save(698, J); print("rooms 695 698: the new shop, %d wares" % 8)
if __name__ == "__main__":
    for n in [int(a) for a in sys.argv[1:] if a.isdigit()] or [*KD.R, 695]: closed() if n == 695 else furnish(n)
