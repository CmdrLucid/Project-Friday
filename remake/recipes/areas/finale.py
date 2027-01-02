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
        # the edge where Gola's claws lay (areas/finale.gd _gola_grip: 241 144 and 192 283): cracked in 112, broken out in 113
        bites = ((222, 143, 36, 17), (191, 276, 15, 25)) if ROOM == 113 else (); K.tower(P, 192, 144, 400, 352, 64, -190, 3, bites); P.top = 64
        if ROOM > 111: K.cracks(P, 222 if bites else 238, 158 if bites else 146, (0, 1), 9); K.cracks(P, 204 if bites else 194, 276 if bites else 283, (1, 0), 10, 6, 24, 6)
        K.tower(P, 272, 624, 320, 688, 64, -190, 5)
        # the slim pillars where the drawing has them (U = x - y, V = (x + y) / 2 - z); how far away each is, is ours: none in front of the platform
        for x, y, z, dark in ((-30, 498, 40, 0), (78, 510, 20, 0), (-58, 342, -20, 1), (75, 363, 50, 0), (-7, 201, 80, 0), (329, 537, 0, 0), (383, 431, -10, 0), (235, -53, -20, 1), (368, 0, 40, 0)) + (((448, 0, 40, 0),) if ROOM == 111 else ()): K.post(P, x, y, z, -190, int(x + y) % 97, bool(dark))
        P.face([V3((-900, -1500, -192)), V3((1500, -1500, -192)), V3((1500, 900, -192)), V3((-900, 900, -192))], [(-7, -11), (11, -11), (11, 7), (-7, 7)], K.deep_(P)); return save(P, [])
    if ROOM == 114:
        # the path as drawn: 5 fields wide (Nigel walks on the middle 3), every 6 fields a plate on both sides with a tile of its own; the front ones carry the pillars
        B = set(H); far = lambda c: min(max(abs(c[0] - x), abs(c[1] - y)) for x, y in B); R = [(x, y) for x in range(0, 50) for y in range(6, 54)]; F = {c: far(c) for c in R}
        mid = [(x, y) for x in range(2, 50, 6) for y in range(8, 54, 6) if F.get((x, y)) == 2]; S = B | {c for c in R if F[c] == 1 and c[1] > 7 and c[0] < 45} | {(x + i, y + j) for x, y in mid for i in (-1, 0, 1) for j in (-1, 0, 1) if 0 < F.get((x + i, y + j), 9) < 3}
        dark = K.light(P, "fin_ground", (8, 40, 44), .10, .25); edge, line = K.light(P, "fin_edge", (74, 62, 196), .28, .2), K.light(P, "fin_line", (176, 190, 236), .5, .2)
        T = [(9.2, K.blue(P)), (8.6, K.violet(P)), (7.7, K.light(P, "fin_green", (100, 180, 138), .36, .12)), (5.0, K.light(P, "fin_lime", (186, 216, 112), .45, .1)), (3.1, K.pale(P))]
        for (x, y) in S:
            P.box(16 * x, 16 * x + 16, -16 * y - 16, -16 * y, -5, 0, .05, dark, "x", 16)
            for a, b, q, t in ((1, 0, (16 * x + 15.4, 16 * x + 16.8, -16 * y - 16.8, -16 * y + .8), (16 * x + 15, 16 * x + 16, -16 * y - 16, -16 * y)), (-1, 0, (16 * x - .8, 16 * x + .6, -16 * y - 16.8, -16 * y + .8), (16 * x, 16 * x + 1, -16 * y - 16, -16 * y)), (0, 1, (16 * x - .8, 16 * x + 16.8, -16 * y - 16.8, -16 * y - 15.4), (16 * x, 16 * x + 16, -16 * y - 16, -16 * y - 15)), (0, -1, (16 * x - .8, 16 * x + 16.8, -16 * y - .6, -16 * y + .8), (16 * x, 16 * x + 16, -16 * y - 1, -16 * y))):
                if (x + a, y + b) not in S: P.box(*q, -6, .3, .3, edge, "x", 16); P.box(*t, .1, .6, .1, line, "x", 16)
            if (x, y) in mid or (x, y) in B and (x + y) % 2 == 0 and not (y < 9 and x < 7) and not x > 42:
                for i, (s, m) in enumerate(T): P.box(16 * x + 8 - s, 16 * x + 8 + s, -16 * y - 8 - s, -16 * y - 8 + s, -.6, .25 + .18 * i + .07 * (x % 2), .08, m, "x", 16)
        return save(P, [])
    # 421: only the landing at the foot of the first flight; the flights are laid step by step by areas/finale.gd (Stair_Step.glb)
    P.box(704, 752, -832, -736, -14, 0, .5, K.slate(P), "x", 64); [P.box(a, b, -832, -736, -15, 1.4, .5, K.teal(P), "y", 32) for a, b in ((702.6, 705), (751, 753.4))]; P.box(702.6, 753.4, -833.4, -831, -15, 1.4, .5, K.teal(P), "x", 32); save(P, [])
