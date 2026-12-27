#!/usr/bin/env python3
"""duel_room.py -> assets/rooms/dun676.json: Fahl's hall (house 676) as a room with enemies for godot/areas/duel.gd.  Floor and walls are those of the house (town_rooms/Room676_*), what stands in it comes from godot/rooms/room676.json;
from the ROM only the fifty enemies he turns into (FahlEnemyList, scene 49) and their strength."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + "/../lib"]
import dungeon_room as D
A = os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets"); R = json.load(open(H + "/../godot/rooms/room676.json")); C = json.load(open(A + "/rooms/room676_cells.json"))["cells"]
THREE = lambda a, n: [a] * n[0] + [a + 1] * n[1] + [a + 2] * n[2]      # three strengths of one kind stand one after the other in the table of sprites
WHO = THREE(4, (2, 2, 3)) + THREE(23, (2, 3, 3)) + THREE(26, (2, 2, 3)) + THREE(57, (2, 3, 3)) + THREE(38, (2, 2, 3)) + THREE(29, (2, 2, 2)) + THREE(41, (2, 2, 3))
b = R["inner"]
J = dict(room=676, style="house", box=[b[0] // 16, b[1] // 16, (b[2] - b[0]) // 16, (b[3] - b[1]) // 16, 80], cells=[[x, y, h, int(bool(k)), 0, "s"] for x, y, h, k, _ in C], exits=[], things=[], hide=[], held=[], fall=-1, unlock=[], music=0, walls={}, talk={}, variants=[], runs=[],
         props=[[p["file"], p["x"], p["y"], p.get("z", 0), p.get("yaw", 0), p.get("size", 1), p.get("wall", "")] for p in R["pieces"]], duel=[[t] + list(D.STATS[t]) for t in WHO], home=[112, 144, 16], base=676)
assert len(WHO) == 50, len(WHO)
json.dump(J, open(A + "/rooms/dun676.json", "w"), separators=(",", ":")); print("duel_room: 676 with %d cells, %d pieces, %d enemies" % (len(J["cells"]), len(J["props"]), len(WHO)))
