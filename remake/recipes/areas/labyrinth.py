"""Area 'labyrinth' in Blender: build(g) is called by recipes/dungeon_rooms.py (through labyrinth_rooms.py): King Nole's labyrinth (lib/areas/labyrinth.py).  Only floors in the stone of lib/labyrinthkit.py: the cave stands round them (tools/cavern.py)."""
import importlib.util, math, os
from mathutils import Matrix, Vector as V3
from homeprops import Piece
import cavekit as C, shrinekit as S, thieveskit as TK, labyrinthkit as L
Q = importlib.util.spec_from_file_location("area_thieves", os.path.join(os.path.dirname(os.path.abspath(__file__)), "thieves.py")); T = importlib.util.module_from_spec(Q); Q.loader.exec_module(T)
Rz = lambda a: Matrix.Rotation(a, 4, "Z")
def build(g):
    D, H, ROOM = g["D"], g["H"], g["ROOM"]; L.hot = int(D["hot"]); L.ladders[:] = [(l["x"], l["y"], not l["dir"][0], l["low"], l["top"]) for l in D["ladders"]]; real = g["save"]
    C.stone_face = L.cliff; C.rim = L.rim; C.edge_mat = L.edge; C.floor_mat = L.moss; C.crag_mat = lambda P: L.pillar(P, 0); C.void = L.void; S.spikes = L.spikes
    T.plate_mat = lambda P, G_, kd: L.ice(P) if kd == "g" else L.moss(P); T.decor = lambda *a: None
    for x, y, h in D.get("statues", []): H[(x, y)] = h; g["KIND"][(x, y)] = "s"      # the dragon with the blue orb stands there (373, 374: props of the room file), no block of rock
    rocks = D.get("rocks", [])                               # the masses of rock nobody walks on, as drawn (2027-01-02, they were missing): [x, y, height, m mossy top | c broken points]
    for x, y, h, k in rocks: H[(x, y)] = h; g["KIND"][(x, y)] = "s"
    def save(P, marks=()):
        if P.name.endswith("_Floor"):
            for x, y, h, k in rocks:
                if k == "c": L.shards(P, 16 * x, 16 * y, 16.0 * h)
            for l in D["ladders"]:
                M = Matrix.Translation((l["x"], -l["y"], 0)) @ Rz(math.pi / 2 if l["dir"][0] else 0); TK.ladder(P, M, 0, l["low"], l["top"] + 14)
            for x0, y0, x1, y1, z, side in D["steps"]:       # hatches: steps down into the dark
                C.sheet(P, [(16 * x0, 16 * y0, 16 * x1, 16 * y1)], z + .3, L.void(P))
                for i in range(3):
                    if side == "W": P.box(16 * x1 - 5 * (i + 1), 16 * x1 - 5 * i, -16 * y1 + .4, -16 * y0 - .4, z - 4, z + 12.6 - 4.2 * i, .6, L.edge(P, i), "y", 16)
                    else: P.box(16 * x0 + .4, 16 * x1 - .4, -16 * y1 + 5 * i, -16 * y1 + 5 * (i + 1), z - 4, z + 12.6 - 4.2 * i, .6, L.edge(P, i), "x", 16)
        real(P, marks)
    if ROOM == 362:
        Q_ = importlib.util.spec_from_file_location("area_kazalt", os.path.join(os.path.dirname(os.path.abspath(__file__)), "kazalt.py")); K_ = importlib.util.module_from_spec(Q_); Q_.loader.exec_module(K_); L.hot = 2
        def last(P, marks=()): save(P, marks)
        pit = {(c[0], c[1]) for c in D["cells"] if c[4] == 7}; K_.build(dict(g, H={c: h for c, h in H.items() if c not in pit}, KIND={c: k for c, k in g["KIND"].items() if c not in pit}, D=dict(D, rails=[], wet=0), save=last)); return
    wet = {c for c in g["KIND"] if g["KIND"][c] == "b"}      # the river: no ground
    if wet: g = dict(g, H={c: h for c, h in H.items() if c not in wet}, KIND={c: k for c, k in g["KIND"].items() if c not in wet})
    if not g["H"]:                                            # 407 is nothing but the fall of water: a grain of stone far below, so there is a model
        P = Piece("Dun%d_Floor" % ROOM, ROOM); P.box(560, 562, -722, -720, -520, -518, .2, L.edge(P, 0), "x", 16); real(P, []); return
    T.build(dict(g, save=save))
