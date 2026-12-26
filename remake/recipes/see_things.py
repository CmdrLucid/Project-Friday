"""THE LAKE SHRINE, its own things (2026-12-26).   python3 remake/tools/build_asset.py see_things
Ice_Sword (item 2, lies on the island of 344 / 345): after the item picture in the colours of the menu (InvItemPal $007896): a broad white blade with a fuller, golden guard that curls up, a violet stone in it, brown grip.
The mist round it in the picture is no part (a light of its own does it: godot/areas/see.gd).   It stands on its point like the other swords; origin = the point."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import gameprop as G
from homeprops import Piece, tau
from joinery import plain
from mathutils import Vector as V3
G.start(); G.SMALL = True
def ice():
    P = Piece("Ice_Sword", 2); g = plain(P, "ice_gold", (222, 172, 34), .3, .4, 0, 401); br = plain(P, "ice_grip", (110, 66, 22), .7, 0, 0, 402); wh = plain(P, "ice_blade", (232, 240, 244), .16, .2, 0, 403); fu = plain(P, "ice_fuller", (132, 168, 178), .22, .2, 0, 404); vi = plain(P, "ice_stone", (70, 24, 120), .12, 0, 0, 405); H = 20.0
    R = ((.05, .05), (2.2, 1.7), (4.6, 2.15), (H - .5, 2.35))                                  # height, half width: a broad blade that comes to a point late
    for sy in (-1, 1):
        for a, b, t0, t1, s in ((-1, -.72, .04, .42, wh), (-.72, -.24, .42, .52, wh), (-.24, .24, .30, .30, fu), (.24, .72, .52, .42, wh), (.72, 1, .42, .04, wh)):
            rows = [[V3((w * u, sy * t * min(1, w / 1.7), z)) for u, t in (((a, t0), (b, t1)) if sy < 0 else ((b, t1), (a, t0)))] for z, w in R]; P.grid(rows, [[(k * .3, j * .25) for k in (0, 1)] for j in range(4)], s)
    P.tube([V3((x, 0, H + 1.9 * (abs(x) / 4.6) ** 2.2)) for x in (-4.9, -3.8, -2.2, 0, 2.2, 3.8, 4.9)], [.5, .8, 1.05, 1.35, 1.05, .8, .5], g, 14)
    for x in (-5.0, 5.0): P.blob((x, 0, H + 2.3), .95, g, n=16, m=10)
    P.tube([V3((0, 0, H + .8)), V3((0, 0, H + 6.4))], .82, br, 14)
    for k in range(4): P.tube([V3((.86 * math.cos(a), .86 * math.sin(a), H + 2.0 + k * 1.15)) for a in np.linspace(0, tau, 17)[:-1]], .18, g, 6, closed=True)
    P.blob((0, 0, H + 7.3), 1.35, g, n=18, m=12)
    for sy in (-1, 1): P.blob((0, sy * 1.1, H + .3), .95, vi, (1, .7, 1.1), 16, 10)
    return P
P = ice(); o = P.build(42); G.export(o, P.name)
G.group_sheet([o], "see", 34, (900, 1000), ((0, 24),), samples=16, gap=6, rows=1)
