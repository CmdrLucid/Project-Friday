"""The blue ribbon that falls into the left court of the castle (room 32, item 24, scenes 111 112).   python3 remake/tools/build_asset.py blue_ribbon      -> blue_ribbon/Blue_Ribbon.glb
A bow of blue satin with a lighter edge: two loops, a knot, two tails with notched ends.  Origin = middle below, front = -y, about 15 wide."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import gameprop as G
from homeprops import Piece
from joinery import plain
from mathutils import Vector as V3
G.start(); G.SMALL = True
P = Piece("Blue_Ribbon", 24); satin = plain(P, "rib_satin", (48, 104, 214), .38, 0, .10, 801); light = plain(P, "rib_edge", (150, 196, 250), .36, 0, .06, 802); deep = plain(P, "rib_deep", (30, 66, 150), .5, 0, .08, 803)
def band(way, wide, out, mat, edge, n=26):
    """a strip along way(t) -> (x, z, bulge); wide(t); out = how it stands off to the front"""
    T = np.linspace(0, 1, n); row = []
    for t in T:
        x, y, z = way(t); a, b, c = way(min(1, t + .01)); d, e, f = way(max(0, t - .01)); u = V3((a - d, 0, c - f)).normalized(); s = V3((-u.z, 0, u.x)); w = wide(t)
        row.append([V3((x, y - out * (1 - k * k) * .55, z)) + s * (w * k) for k in (-1, -.72, -.3, .3, .72, 1)])
    for side in (0, .55):                                  # front and back, a little apart
        for i in range(n - 1):
            for k in range(5):
                q = [row[i][k], row[i][k + 1], row[i + 1][k + 1], row[i + 1][k]]; q = [v + V3((0, side, 0)) for v in q]
                if side: q.reverse()
                P.face(q, [(.1 * k, t) for t in (0, 1, 1, 0)], edge if k in (0, 4) else mat)
for e in (-1, 1):
    band(lambda t: (e * (1.0 + 6.6 * math.sin(math.pi * t) ** .8), -.9 - 1.5 * math.sin(math.pi * t) + 1.5 * (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (t - .30) / .4))) * math.sin(math.pi * t), 8.2 + 3.1 * math.sin(2 * math.pi * t) + 1.0 * math.sin(math.pi * t)), lambda t: 1.35 + .9 * math.sin(math.pi * t), 1.0, satin, light, 34)
    band(lambda t: (e * (.8 + 4.6 * t + .9 * math.sin(4.4 * t)), .2 - .7 * math.sin(5 * t), 7.6 - 7.1 * t), lambda t: 1.2 + .75 * t, .7, satin, light, 20)
P.blob((0, -1.6, 8.2), 1.75, deep, (1.05, .9, 1.15), 16, 10, .03); P.blob((0, -2.1, 8.6), 1.15, satin, (1.0, .8, 1.0), 14, 8, .02)
o = P.build(38); G.export(o, P.name); G.group_sheet([o], "ribbon", 26, (900, 520), ((0, 14),), samples=16, gap=6, rows=1)
