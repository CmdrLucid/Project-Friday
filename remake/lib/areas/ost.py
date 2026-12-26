"""Area 'ost' for the reader tools/dungeon_room.py: THE CAVES OF THE WOODS: 645 the tunnel from the fountain of Mercator (638) to the wood (460), 574 .. 591 the tunnels under the Greenmaze (state and facts: ost.md beside this file; the rooms outdoors
are no part of this list: rooms/land_ost.json).  One graphic (tileset 36, palette 12 = grey floor / dark red rock with moss, 15 = brown floor / green rock): walls and floor as in the thieves' hideout (areas/thieves.py: mossy rock along the outline)."""
import importlib
T = importlib.import_module("areas.thieves"); STYLE = "nole"; BOX = {}; PROPS = {}; ACTORS = {}; ROOMS = [645] + list(range(574, 592))
def read(n, out, R, D):
    T.read(n, out, R, D); C = R["cells"]; L = []
    for (x, y), c in sorted(C.items()):      # ladders and vines: floor type $0B towards the west, $0C towards the north; the floor above is the cell behind the wall
        if c["ft"] not in (0x0B, 0x0C) or c["blk"]: continue
        dx, dy = (-1, 0) if c["ft"] == 0x0B else (0, -1); up = C.get((x + dx, y + dy)); L.append(dict(x=16 * x if dx else 16 * x + 8, y=16 * y + 8 if dx else 16 * y, dx=dx, dy=dy, low=16 * c["h"], top=16 * up["h"] if up and up["h"] > c["h"] else 16 * c["h"] + 150, up=-1, down=-1, vine=not (up and up["h"] > c["h"])))
    out["ladders"] = L
