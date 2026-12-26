"""Area 'verla' for the reader tools/dungeon_room.py: the two caves in the mountains (and the house 722 with the golden knight) behind Mir's tower (see lib/areas/__init__.py; state and facts: verla.md beside this file).
466 = the tunnel from 459 (Mercator's side) to 463 (Verla), 462 = the hidden cave of the fairies below 461 (a ladder leads in and out).  Green rock of the waterfall shrine (cavekit.py), read and built like the green
rooms of the thieves' hideout (thieves.py).  The map holds the drawn wall as blocked cells of its height: they are no floor here."""
from areas import thieves as T
T.GREEN |= {462, 466}
STYLE = T.STYLE
BOX = {}; PROPS = {}; ACTORS = {462: [0, 1, 2]}
LADDER = dict(x=344, y=192, dx=0, dy=-1, low=0, top=144, up=461, down=-1, vine=False)      # 462, floor type $0C of cell 21, 12
class _Graph:                # 462: its way out is the ladder, no door in a wall
    def read(self, rom): return dict(conns=[])
class _Reader:
    def __init__(self, D): self._d = D; self.roomgraph = _Graph()
    def __getattr__(self, k): return getattr(self._d, k)
def house(n, out, D):
    """722 while the golden knight holds it (until 38.4): walls and floor of the house itself (town_rooms/Room722*, rooms/room722.json), but played with an enemy; its furniture is put there by verla.gd"""
    import json, os, shutil
    A = os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets"); J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "godot", "rooms", "room%d.json" % n)))
    x0, y0, x1, y1 = [v // 16 for v in J["inner"]]
    for q in ("WallN", "WallW", "WallS", "WallE", "Floor"):
        f, t = (os.path.join(A, d, k % (n, q)) for d, k in (("town_rooms", "Room%d_%s.glb"), ("dungeon_rooms", "Dun%d_%s.glb")))
        if os.path.exists(f): shutil.copy(f, t)
        else: print("  verla %d: %s is missing (ROOM=%d build_asset.py town_rooms, then this again)" % (n, f, n))
    out["cells"] = [[c[0], c[1], c[2], c[3], c[4], "s"] for c in out["cells"] if y0 <= c[1] <= y1]
    out["exits"] = [dict(to=711, side="S", cells=[[9, 15]], z=0, stairs=0, key=False, start=0)]
    out.update(box=[x0, y0, x1 - x0, y1 - y0, 80], runs=[["N", y0, x0, x1, 80, 0, 0, "B", "N"], ["S", y1, x0, x1, 80, 0, 0, "B", "S"], ["W", x0, y0, y1, 80, 0, 0, "B", "W"], ["E", x1, y0, y1, 80, 0, 0, "B", "E"]], props=[], ladders=[], candles=[], green=False, unlock=[], level={}, base=n, variants=[], house=1)
def read(n, out, R, D):
    if n == 722: return house(n, out, D)
    C = R["cells"]
    if n == 466:
        for k in [k for k, c in C.items() if c["blk"] and c["h"] == 4]: del C[k]
        for y in (2, 3, 4): C[(37, y)] = dict(C[(37, y)], blk=0)      # shut in the map as long as the boulder lies there (40.0): the boulder itself does that here
    else:
        for k in [k for k, c in C.items() if c["blk"] and c["h"] == 7 or k[1] < 12 or k[0] < 6]: del C[k]
    for t in out["things"]:
        if n == 466 and t["type"] == 98: t["x"] = 570      # the boulder before the opening, where he can see it (there it lies behind it, in the dark)
    T.read(n, out, R, _Reader(D) if n == 462 else D)
    if n == 462: out["ladders"] = [LADDER]; out["exits"] = []
