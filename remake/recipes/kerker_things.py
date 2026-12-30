"""THINGS OF THE CRYPT AND THE DUNGEON OF MERCATOR (2026-12-24).   python3 remake/tools/build_asset.py kerker_things   ->  kerker_things/Bowl_Fire, Bowl_Cold .glb
Read on the ROM pictures of rooms 652 (bowls beside the altar, burning and out)."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import gameprop as G
G.start(); G.SMALL = True
import kerkerkit as K
from homeprops import Piece
ONLY = os.environ.get("ONLY", "").split(",") if os.environ.get("ONLY") else None
def out(P, marks=()): o = P.build(40); G.export(o, P.name, marks); print("PROP", P.name, len(o.data.polygons))
for name, lit in (("Bowl_Fire", True), ("Bowl_Cold", False)):
    if ONLY and name not in ONLY: continue
    P = Piece(name, 3); f = K.bowl(P, lit); out(P, [("Fire", f, 15.0)] if lit else ())
import math
from mathutils import Matrix, Vector as V3
from joinery import gold, plain, own
want = lambda n: not ONLY or n in ONLY
if want("Armlet"):       # golden arm ring of eight curved plates with a green stone, stands up (item picture 31)
    P = Piece("Armlet", 5); g = gold(P); d = plain(P, "arm_dark", (122, 72, 16), .4, .3, .08, 751); R, N = 6.4, 8
    for k in range(N):
        a0, a1 = 2 * math.pi * k / N + .06, 2 * math.pi * (k + 1) / N - .06; rows = []; n = 9; m = 8
        for i in range(n + 1):
            t = i / n; a = a0 + (a1 - a0) * t; e = math.sin(math.pi * min(1, .12 + t * .88)) ** .5; w = 2.6 + 1.5 * t; c = V3((R * math.cos(a), 0, R * math.sin(a))); o = V3((math.cos(a), 0, math.sin(a))); rows.append([c + o * (.5 + 1.6 * e * math.cos(b)) + V3((0, w * e * math.sin(b), 0)) for b in [-1.75 + 3.5 * j / m for j in range(m + 1)]])
        P.grid(rows, [[(j / m, i / n) for j in range(m + 1)] for i in range(n + 1)], g)
    P.rings([(V3((0, 0, 0)), 1, None)], g, 4) if False else None
    for y in (-2.2, 0, 2.2): P.tube([V3((R * .97 * math.cos(2 * math.pi * k / 32), y, R * .97 * math.sin(2 * math.pi * k / 32))) for k in range(33)], .8, d, 7)
    a = -math.pi / 2 + .0; c = V3((0, -4.6, -R + 1.2)); P.blob(V3((0, -3.4, -R - .6)), 2.9, g, (1, .7, 1), 16, 10); P.blob(V3((0, -4.9, -R - .6)), 2.0, plain(P, "arm_green", (16, 176, 64), .08, 0, .03, 752, ((20, 150, 60), .25)), (1, .75, 1.15), 14, 10); P.v = [(x, y, z + 9.4) for x, y, z in P.v]; out(P)
if want("Fireball"):     # the small fire of the bowls that flies by itself (type 135)
    P = Piece("Fireball", 6); P.blob((0, 0, 0), 4.2, plain(P, "fire_core", (255, 190, 80), .6, 0, .12, 753, ((255, 150, 30), 2.2)), (1, 1, 1), 16, 10, .16); P.blob((0, 0, 0), 2.6, plain(P, "fire_dark", (96, 26, 8), .9, 0, .1, 754), (1.3, 1.0, 1.35), 12, 8, .25); out(P, [("Fire", V3((0, 0, -3.5)), 14.0)])
for name in ("Hatch_Shut", "Hatch_Open"):      # the trap door in the floor of the old man's house (667): planks over the stairs into the crypt, open after the night in the castle (flag 20.0)
    if not want(name): continue
    P = Piece(name, 8); r = P.rng
    def lid(M):
        for k in range(4): a, b = -16 + 8 * k, -8 + 8 * k; P.board(-16.5, 16.5, a + .15, b - .15, .2, 2.2 + r.uniform(-.1, .1), "orange", "x", .4, M=M)
        for x in (-11, 11): P.board(x - 1.6, x + 1.6, -15.4, 15.4, -1.0, .3, "dark", "y", .3, M=M)
        P.tube([M @ V3(q) for q in ((9.6, -2.4, 2.2), (9.6, -2.0, 3.6), (9.6, 2.0, 3.6), (9.6, 2.4, 2.2))], .45, K.iron(P), 6)
    if name == "Hatch_Shut": lid(Matrix.Translation((0, 0, 1.0)))
    else:
        P.box(-15, 15, -15, 15, .05, .3, .05, K.void(P), "x", 32)
        for a, b, c, d in ((-17, 17, 14.6, 17), (-17, 17, -17, -14.6), (-17, -14.6, -14.6, 14.6), (14.6, 17, -14.6, 14.6)): P.board(a, b, c, d, 0, 3.4, "dark", "x" if b - a > d - c else "y", .4)
        for k in range(3): P.board(-14.4, 14.4, 14.4 - 8.4 * (k + 1), 14.4 - 8.4 * k - .4, .3, 2.9 - 1.1 * k, "orange", "x", .3)      # the first steps go down
        lid(Matrix.Translation((-17.5, 0, 15.5)) @ Matrix.Rotation(math.radians(-97), 4, "Y"))
    out(P)
if want("Far_Pine"):     # a pine for the forest far below the tower (35, 34): hundreds of them, so only four skirts
    P = Piece("Far_Pine", 9); a = plain(P, "far_pine_dark", (22, 84, 52), .95, 0, .16, 756, size=16); b = plain(P, "far_pine", (44, 128, 66), .95, 0, .16, 757, size=16); n = 9
    P.lathe((0, 0, 0), [(3, 0), (2.4, 12)], P.m("dark"), 6)
    for z, r, h in ((9, 22, 26), (25, 17, 22), (40, 12, 19), (53, 7.5, 16)): P.lathe((0, 0, z), [(r, 0), (r * .55, h * .45), (.05, h)], b, n, wob=lambda q, w: .10 * math.cos(3 * q + z)); P.lathe((0, 0, z), [(.05, 3), (r, 0)], a, n)
    out(P)
if want("Ladder_Tower"):     # 93 / 106: the ladder that comes down when the armour is struck: orange rails, grey rungs 5 apart, hooks and a grey plank at the top; stands 216 high, face of the wall = y 0, rungs before it
    P = Piece("Ladder_Tower", 10); r = plain(P, "ladder_rail", (178, 92, 30), .55, .2, .10, 758, size=16); g = plain(P, "ladder_rung", (150, 154, 162), .5, .4, .10, 759, size=16); H = 216
    for e in (-1, 1):
        P.box(e * 6.8 - .9, e * 6.8 + .9, -3.3, -1.5, 0, H + 3, .3, r, "z", 32)
        for z in range(20, H, 48): P.tube([V3((e * 6.8, -2.0, z)), V3((e * 6.8, .6, z))], .6, g, 6)
        P.tube([V3((e * 6.8, -2.4, H + 2)), V3((e * 6.8, -.6, H + 4.4)), V3((e * 6.8, 3.4, H + 4.0)), V3((e * 6.8, 5.4, H + .4))], .9, g, 8)
    for i in range(H // 5): P.tube([V3((-6.8, -2.4, 4 + 5 * i)), V3((6.8, -2.4, 4 + 5 * i))], .75, g, 7, vlen=16)
    out(P)
if want("Shackles"):     # 41 to 43: plank on the wall with two chains and irons; origin = face of the wall, middle of the plank
    P = Piece("Shackles", 11); P.board(-22, 22, -2.6, -.2, -2.4, 2.4, "orange", "x", .5); s = K.iron(P)
    for x in (-13, 13):
        P.tube([V3((x, -3.4, 0)), V3((x, -1.5, 0))], 1.1, s, 8)
        for k in range(5): z = -3 - 3.0 * k; a = k % 2; P.tube([V3((x + (1.1 * math.cos(t) if a else 0), -3.4 + (0 if a else 1.1 * math.cos(t)), z + 1.9 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 11)], .42, s, 6)
        P.tube([V3((x + 2.6 * math.cos(t), -3.4, -19.5 + 2.6 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 17)], .8, s, 7)
    out(P)
if want("Throne_Pit"):     # 53: the floor before the throne has opened: a dark hole of 64 x 64 with an edge of stone and its two flaps hanging down
    P = Piece("Throne_Pit", 12); P.box(-32, 32, -32, 32, .15, .35, .02, K.void(P), "x", 32); d = K.dressed(P)
    for a, b, c, e in ((-33.4, 33.4, 30.6, 33.4), (-33.4, 33.4, -33.4, -30.6), (-33.4, -30.6, -30.6, 30.6), (30.6, 33.4, -30.6, 30.6)): P.box(a, b, c, e, 0, 1.3, .4, d, "x" if b - a > e - c else "y", 32)
    for e in (-1, 1): P.box(min(e * 30.4, e * 24), max(e * 30.4, e * 24), -30, 30, .3, .8, .2, K.dkgrey(P), "y", 32)
    out(P)

if want("Gate_Crypt"):       # the gate of bars before every chamber of the crypt (647), as drawn there: shut; hinge at x 0, 14 wide, 39 high; godot/areas/kerker.gd swings it open before him (user 2026-12-27)
    P = Piece("Gate_Crypt", 8); K.bars(P, .3, 13.7, .6, 38.6, Matrix.Identity(4), 0, 4, 3); out(P)
if want("Gate_Locked"):      # 38 > 37: the gate that takes a key, as drawn: bars over the whole opening of three cells, three cross bars, two iron lock plates with a keyhole side by side (user 2026-12-30: 'im Original sieht man da deutlich ein Schloss'); middle of its foot = 0
    P = Piece("Gate_Locked", 8); I = Matrix.Identity(4); d = K.iron(P); K.bars(P, -23.2, 23.2, .4, 46.0, I, 0, 13, 0)
    for z in (1.6, 15.0, 31.0, 44.6): P.box(-23.4, 23.4, -1.1, 1.1, z - 1.1, z + 1.1, .4, d, "x", 16)
    s = plain(P, "lock_steel", (150, 156, 170), .38, .6, .10, 782, size=16); e = plain(P, "lock_edge", (74, 88, 122), .45, .6, .08, 783, size=16); k = plain(P, "lock_hole", (8, 8, 10), .95, 0, .04, 784)
    for sd in (1, -1):      # to be seen from both rooms
        for x in (-7.2, 7.2):
            f = lambda a, b: tuple(sorted((-sd * a, -sd * b)))
            P.box(x - 5.0, x + 5.0, *f(.6, 2.5), 17.6, 29.0, .8, e, "x", 16); P.box(x - 4.1, x + 4.1, *f(1.2, 3.1), 18.5, 28.1, .7, s, "x", 16)
            P.blob((x, -sd * 3.15, 24.6), 1.5, k, (1, .28, 1), 12, 8); P.box(x - .65, x + .65, *f(2.6, 3.3), 20.2, 24.4, .1, k)
            for a in (-3.1, 3.1):
                for z in (19.6, 27.0): P.blob((x + a, -sd * 3.1, z), .5, e, (1, .5, 1), 8, 6)
    out(P)
