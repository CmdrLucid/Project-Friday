"""Area 'finale' for the reader tools/dungeon_room.py: THE WAY TO KING NOLE (facts: finale.md): 114 the hall of glass and pillars, 421 the endless stairway, 111 / 112 / 113 the platform of gold.
read() = the reader of the labyrinth, then only what one walks on is kept: the path of the wooden platform (111, height 3), the ledge of the duke and the pillars are built by the recipe, not walked on."""
import importlib
ROOMS = [111, 112, 113, 114, 421]; STYLE = "nole"; BOX = {}; PROPS = {}; ACTORS = {}
ARENA = {(x, y) for x in range(12, 25) for y in range(9, 22)}; TOWER = {(x, y) for x in range(17, 20) for y in range(39, 43)}
def read(n, out, R, D):
    C = R["cells"]
    for k in [k for k in C if C[k]["blk"]]: del C[k]
    if n < 114:
        for k in [k for k in C if k not in (ARENA | TOWER if n == 111 else ARENA)]: del C[k]
        for k in ARENA: C.setdefault(k, dict(C[(18, 15)]))
    if n == 114:
        for k in C: C[k] = dict(C[k], h=0, ft=8 if k == (5, 7) else 2 if k in ((46, 46), (46, 47), (46, 48)) else 0)
    if n == 421:
        for k in C: C[k] = dict(C[k], ft=8 if k == (45, 50) else 0)      # floor type $28 = the endless part: areas/finale.gd
    importlib.import_module("areas.labyrinth").read(n, out, R, D); out["runs"] = []; out["steps"] = []; out["fall"] = -1; out["hot"] = 0; out["dark"] = ""; out["things"] = D.things(n)
    for c in out["cells"]: c[5] = "s"
    if n < 114: out["box"] = [12, 9, 13, 13, 200]; out["exits"] = []
