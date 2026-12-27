"""THINGS OF KING NOLE'S LABYRINTH (355 .. 423), folder labyrinth_things/.   python3 remake/tools/build_asset.py labyrinth_things
Pad_Labyrinth  the warp plate (as in Mir Tower).  Arch_Labyrinth  the way out as a free standing arch of lumps of the blue rock (godot/marks.gd): opening 32 wide, 47 high, origin = middle of the threshold, both faces alike (as recipes/door_arches.py)."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import numpy as np
import gameprop as G
from homeprops import Piece
from mathutils import Matrix, Vector as V3
G.start(); G.SMALL = True
import labyrinthkit as L
import cavekit as C
def arch(name="Arch_Labyrinth"):      # lumps of the blue rock, as recipes/door_arches.py cave()
    P = Piece(name, 11); g = np.random.default_rng(11); W, FOOT = 19.0, 29.0; k = 6; A = [(math.pi * (i + .5) / k) for i in range(k)]; Q = [(-W - .6, 4.6, 6.4), (-W, 13.8, 5.8), (-W + .2, 22.6, 5.6)] + [(-W * math.cos(a), FOOT + W * math.sin(a), 5.6) for a in A] + [(W - .2, 22.6, 5.7), (W, 13.8, 5.9), (W + .6, 4.6, 6.3)]
    for i, (x, z, r) in enumerate(Q):
        q = r * g.uniform(.94, 1.12); s = L.edge(P, i) if i in (1, 5, 9) else L.rock(P); P.blob(V3((x, g.uniform(-.7, .7), z)), 1.0, s, (q, q * .92, q * g.uniform(.95, 1.15)), 13, 8, .20)
    for sx in (-1, 1): [P.blob(V3((sx * (W + g.uniform(1, 8)), g.uniform(-7, 7), 1.0)), 1.0, L.rock(P), (r, r, r * .8), 10, 6, .24) for r in (3.6, 2.8, 2.1)]
    return P
o = arch().build(44); G.export(o, "Arch_Labyrinth"); L.hot = 2; k_ = arch("Arch_Kazalt").build(44); G.export(k_, "Arch_Kazalt"); L.hot = 1; h_ = arch("Arch_Labyrinth_Hot").build(44); G.export(h_, "Arch_Labyrinth_Hot"); L.hot = 0
import mirkit as K; q_ = Piece("Pad_Labyrinth", 3); K.pad(q_, 0, 0, 0); G.export(q_.build(44), "Pad_Labyrinth")      # the warp plate, as in Mir Tower: laid down by areas/labyrinth.gd, some only appear when a boss is beaten
L.hot = 1; L.rock(Piece("x", 1)); L.hot = 2; L.rock(Piece("y", 1)); L.hot = 0      # the hot rock too: its picture is laid on the cave round 399 .. 404 (tools/cavern.py crag); G.group_sheet([o], "tore", 230, (900, 760), ((-24, 20),), 24, 8, (.12, .12, .13))
