#!/usr/bin/env python3
"""room_cells.py ROOM [ROM]  -- writes the walk data of one room for the Godot front end (remake/godot/massan.gd):
~/.landstalker_remake/assets/rooms/room<ROOM>_cells.json (local only, derived from the user's ROM, never in git).

Content: 'cells' = [x, y, h, blocked, class] per height map cell (h in 16 unit steps, x / y = height map cell WITHOUT the
12 cell offset, see docs/FORMATS.md 'Height map = a real height field'), 'doors' = [x, y, label], 'statues' = [x, y],
'entities' = the room's sprite records (same cell coordinates).
class = the remake class from remake/lib/roomdata.py (house / tower / cave / cliff / bush / pine / fence / raised / ''), so the
front end can say what Nigel walks into. The walk rules themselves stay those of the original: blocked cells are walls,
a walkable cell is entered when its top is at most one step (16) above Nigel's feet while walking, higher only by jumping.
"""
import json, os, sys
if os.environ.get("PYTHONHASHSEED") != "0": os.environ["PYTHONHASHSEED"] = "0"; os.execv(sys.executable, [sys.executable] + sys.argv)      # same result on every machine: the order of sets of text depends on this seed (found 2026-12-25: one cell of 636 changed from run to run)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import roomdata as rd

def room_entities(rom, room):
    """the room's sprite records (RoomSpriteData $01B932 via landstalker/tools/roomgraph.py), positions as height map
    cells (the 12 cell offset removed): type (docs/ENTITIES.md), orient 0..3 = NE / SE / SW / NW, behaviour, speed ..."""
    sys.path.insert(0, rd.TOOLS)
    import roomgraph
    out = []
    for e in roomgraph.read(rom)["entities"].get(room, []):
        e = dict(e); e["x"] -= rd.OFF; e["y"] -= rd.OFF
        out.append(e)
    return out

def main():
    args = [a for a in sys.argv[1:] if a != "--seed"]
    room = int(args[0]) if args else 592
    rom = args[1] if len(args) > 1 else os.path.expanduser("~/Documents/NonSteamGames/landstalker/landstalker.md")
    print(f"room_cells: reading room {room} from {rom}")
    R = rd.classify(rd.load(rom, room))
    cls = {}
    for g in R["groups"]:
        for p in g["cells"]:
            cls[p] = g.get("obj", {}).get(p) or g["cls"]
    names = {}
    for g in R["groups"]:
        if g["cls"] in ("house", "tower", "cave"):
            for d in g["doors"]:
                names[d] = g["cls"]
    cells = [[x, y, c["h"], int(c["blk"]), cls.get((x, y), "")] for (x, y), c in sorted(R["cells"].items(), key=lambda k: (k[0][1], k[0][0]))]
    out = dict(room=room, offset=rd.OFF, cells=cells,
               doors=[[x, y, names.get((x, y), "exit")] for x, y in sorted(R["doors"])],
               statues=[list(p) for p in R["statues"]],
               entities=room_entities(R["rom"], room))
    path = os.path.join((os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets")), f"rooms/room{room}_cells.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    import rooms as _rooms
    if not _rooms.may_write(room, "room%d_cells.json"): return
    with open(path, "w") as f:
        json.dump(out, f)
    print(f"room_cells: {len(cells)} cells, {len(out['doors'])} doors -> {path}")

if __name__ == "__main__":
    main()
