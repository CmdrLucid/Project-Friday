"""Area 'finale' in Blender: build(g) is called by recipes/dungeon_rooms.py (through finale_rooms.py): the platform of gold (111 112 113), the glass hall (114), the landing of the endless stairway (421); pieces: lib/finalekit.py, recipes/finale_things.py."""
import math
import numpy as np
from mathutils import Matrix, Vector as V3
import gameprop as G
from homeprops import Piece
import finalekit as K
def build(g):
    D, H, ROOM, save = g["D"], g["H"], g["ROOM"], g["save"]; P = Piece("Dun%d_Floor" % ROOM, ROOM)
    if ROOM < 114:
        K.tower(P, 192, 144, 400, 352, 64, -190, 3)
        if ROOM == 111: K.tower(P, 272, 624, 320, 688, 64, -170, 5)
        for x0, y0, w, z in ((92, 420, 22, 30), (40, 250, 20, 58), (128, 40, 20, 40), (470, 60, 20, 66), (560, 250, 22, 52), (500, 470, 22, 20), (404, 560, 20, -8), (180, 560, 20, 14), (330, 30, 18, 84), (30, 90, 22, 20), (610, 400, 20, 74), (90, 600, 24, 44)): K.tower(P, x0, y0, x0 + w, y0 + w, z, -190, x0)
        P.face([V3((-900, -1500, -192)), V3((1500, -1500, -192)), V3((1500, 900, -192)), V3((-900, 900, -192))], [(-7, -11), (11, -11), (11, 7), (-7, 7)], K.blocks(P, 2)); return save(P, [])
    if ROOM == 114:
        dark, edge = K.teal(P), K.light(P, "fin_edge", (92, 132, 200), .25, .3); T = [K.light(P, "fin_glass%d" % i, c, k, .08) for i, (c, k) in enumerate((((96, 168, 150), .35), ((150, 214, 170), .6), ((228, 246, 160), 1.5)))]
        for (x, y) in H:
            P.box(16 * x, 16 * x + 16, -16 * y - 16, -16 * y, -5, 0, .25, dark, "x", 16)
            for a, b, q in ((1, 0, (16 * x + 15.2, 16 * x + 17, -16 * y - 16, -16 * y)), (-1, 0, (16 * x - 1, 16 * x + .8, -16 * y - 16, -16 * y)), (0, 1, (16 * x, 16 * x + 16, -16 * y - 17, -16 * y - 15.2)), (0, -1, (16 * x, 16 * x + 16, -16 * y - .8, -16 * y + 1))):
                if (x + a, y + b) not in H: P.box(*q, -7, 1.2, .4, edge, "x", 16)
            if (x + y) % 2 == 0 and not (y < 9 and x < 7) and not x > 44:
                for i, s in enumerate((6.6, 4.8, 2.7)): P.box(16 * x + 8 - s, 16 * x + 8 + s, -16 * y - 8 - s, -16 * y - 8 + s, -.6, .5 + .3 * i, .2, T[i], "x", 16)
        return save(P, [])
    # 421: only the landing at the foot of the first flight; the flights are laid step by step by areas/finale.gd (Stair_Step.glb)
    P.box(704, 752, -832, -736, -14, 0, .5, K.slate(P), "x", 64); [P.box(a, b, -832, -736, -15, 1.4, .5, K.teal(P), "y", 32) for a, b in ((702.6, 705), (751, 753.4))]; P.box(702.6, 753.4, -833.4, -831, -15, 1.4, .5, K.teal(P), "x", 32); save(P, [])
