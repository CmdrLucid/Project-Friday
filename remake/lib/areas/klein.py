"""Area 'klein' for the reader tools/dungeon_room.py: the small gaps of the early game (state, flags and facts: klein.md beside this file).
803 .. 807   the cave behind Massan (door 592): graphic of the waterfall shrine (tileset 37, palette 17), read as the lake shrine (see.py), only floors: a cave stands round them (tools/cavern.py, look "grotto")
532          the tunnel between the road 425 and the Greenmaze 569: graphic of the tunnels of the woods (tileset 4, palette 15), read as those (ost.py), a rolled up vine included
The other rooms of the area are houses: lib/klein_rooms_data.py (703 660 the wholesaler at the docks, 663 .. 666 the Casino Arthurlier below the well of Mercator)"""
import importlib
O = importlib.import_module("areas.ost"); T = O.T; STYLE = "nole"; BOX = {}; PROPS = {}; ACTORS = {663: [0]}; ALSO = [641, 642, 643, 644, 660, 661, 663, 664, 665, 666, 695, 696, 697, 698]; ROOMS = [532] + list(range(803, 808))
CAVE = set(range(803, 808))
# what one falls into and what the great blocks fill later (805): water of the cave, low; every other gap is the lake round the room
WET = {805: {(x, y): 10 for x, y in [(a, b) for a in (38, 39) for b in (20, 21, 22)] + [(a, b) for a in (31, 32) for b in (23, 24)] + [(a, b) for a in (24, 25) for b in (27, 28)]}}
# x, y of the plane of the rungs, lower and upper end, room above, room below: RoomClimbDestination $00A35A 803 -> 804, 805 -> 803, RoomFallDestination $00A1A8 804 -> 803 -> 805
LADDER = {803: [(360, 352, 32, 262, 804, -1), (360, 384, -90, 32, -1, 805)], 804: [(360, 288, 32, 208, -1, -1), (360, 336, -90, 32, -1, 803)], 805: [(360, 384, 32, 250, 803, -1)]}
def story(g):
    """for tools/story_rooms.py --area klein: versions of the rooms, the scene of the sailor (109) and the second line of the story: 20.0 the ship is in, 42.2 the Buyer Card, 42.4 everything ordered"""
    g["BASE"].update({661: 660, 696: 695, 697: 695}); g["ACTS"].add(109); g["room_talk"].SECOND.update({257: 160, 258: 338, 259: 340})
def ladder(x, y, low, top, up, down): return dict(x=x, y=y, dir=[0, -1], low=low, top=top, up=up, down=down, vine=False)
def read(n, out, R, D):
    C = R["cells"]; S = importlib.import_module("areas.see")
    if n == 532:
        for k in [k for k in C if k[1] < 11 or C[k]["blk"] or C[k]["ft"] == 0x0B]: del C[k]      # the pieces of the vine lie beside the map
        old = dict(O.ROLLED); O.ROLLED[n] = ((44, 14), 0x0B, "33.0")
        try: O.read(n, out, R, D)
        finally: O.ROLLED.clear(); O.ROLLED.update(old)
        return
    full = {k: dict(c) for k, c in C.items()}
    if n in LADDER:
        for k in C:
            if C[k]["ft"] == 0x0C: C[k]["ft"] = 7 if C[k]["h"] == 0 else 0
            if C[k]["ft"] == 0x0F: C[k]["ft"] = 0
    old = (O.WAY, T.DIR, T.water, T.GREEN); T.GREEN = T.GREEN | {n}; T.water = lambda *a: dict(WET.get(n, {}))
    try: O.read(n, out, R, D)
    finally: O.WAY, T.DIR, T.water, T.GREEN = old
    if n in LADDER: out["ladders"] = [ladder(*q) for q in LADDER[n]]
    for c in out["cells"]:
        if (c[0], c[1]) in WET.get(n, {}): c[3] = 0      # a block that has come down there carries him
    out.update(steps=[], candles=[], runs=[], carpets=S.carpets(full, S.picture(n, R, D)) if n == 806 else []); out["box"][4] = 16 * max(c[2] for c in out["cells"]) + 90
