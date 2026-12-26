"""Area 'verla' for the reader tools/dungeon_room.py: the two caves in the mountains behind Mir's tower (see lib/areas/__init__.py; state and facts: verla.md beside this file).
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
def read(n, out, R, D):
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
