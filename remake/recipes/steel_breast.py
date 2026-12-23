"""STEEL BREAST, the iron harness of the shop of Mercator (item 9).   python3 remake/tools/build_asset.py steel_breast
User 2026-12-23: 'das sollte ein Eisenharnisch sein, so wie Nigel jetzt schon den Lederharnisch traegt'; 'zu viele abstehende Nieten' -> no studs at all.  Two smooth plates, front with a soft ridge, back plain; rolled rims; two waist bands
below as on his leather one; leather straps over the shoulders.  Own shape (a copy of the leather mesh came out ragged); Nigel's model is not touched, worn it is only a change of metals in godot/place.gd _wear."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import numpy as np
import gameprop as G
from gameprop import smooth_path
from homeprops import Piece, tau
from joinery import plain
from mathutils import Vector as V3
G.start(); G.SMALL = True; P = Piece("Steel_Breast", 3); plate = plain(P, "plate_steel", (138, 147, 164), .26, .45, .04, 7, size=8); band = plain(P, "plate_dark", (80, 88, 106), .32, .4, .05, 8); edge = plain(P, "plate_edge", (188, 195, 208), .2, .45, .03, 9); strap = plain(P, "plate_strap", (112, 66, 32), .7, 0, .1, 10); inside = plain(P, "plate_inside", (58, 54, 56), .8, .1, .08, 11)
S = lambda t: max(0.0, min(1.0, t)) ** 2 * (3 - 2 * max(0.0, min(1.0, t)))
def size(z):                                            # half width and half depth of the body at height z
    K = ((0, 7.5, 5.7), (2.4, 7.1, 5.3), (4.6, 6.7, 4.9), (8, 7.5, 5.7), (11.5, 8.0, 6.1), (15, 7.2, 5.0), (19, 5.6, 3.2))
    for (a, u, v), (b, w, q) in zip(K, K[1:]):
        if z <= b: t = S((z - a) / (b - a)) * .5 + (z - a) / (b - a) * .5; return u + (w - u) * t, v + (q - v) * t
    return K[-1][1:]
def at(a, z, off=0.0): rx, ry = size(z); return V3(((rx + off) * math.sin(a), -(ry + off) * math.cos(a), z))      # a = 0 in front, positive to the right
def shell(front):
    nu, nv = 40, 22; sg = 0 if front else math.pi; side = lambda z: math.radians(86 - 43 * S((z - 8.2) / 7.5)); top = lambda u: (13.2 if front else 15.4) + (4.4 if front else 2.4) * abs(u) ** 2.2
    def p(u, v, off=0.0): z = 4.0 + (top(u) - 4.0) * v; q = at(sg + u * side(z), z, off + (.55 * math.exp(-(u / .16) ** 2) * math.sin(math.pi * min(1, v * 1.05)) if front else 0)); return q
    A = [[p(-1 + 2 * i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)]; B = [[p(-1 + 2 * i / nu, j / nv, -.45) for i in range(nu + 1)] for j in range(nv + 1)]; uv = [[(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)]; P.grid(A, uv, plate); P.grid(B, uv, inside, True)
    L = [A[j][nu] for j in range(2, nv + 1)] + [A[nv][i] for i in range(nu - 1, -1, -1)] + [A[j][0] for j in range(nv - 1, 1, -1)]; P.tube(L, .34, edge, 10)      # the lower edge hides in the waist band
    return p
f, b = shell(True), shell(False)
for z0, z1, o in ((2.2, 4.7, .35), (0.1, 2.6, .75)):     # waist bands, each a little wider than the one above
    n = 64; R = [(z1, o - .25), (z1 - .3, o), ((z0 + z1) / 2, o + .22), (z0 + .3, o + .1), (z0, o)]; rows = [[at(tau * i / n, z, q) for i in range(n + 1)] for z, q in R]; P.grid(rows, [[(i / 16, j / 4) for i in range(n + 1)] for j in range(5)], band, True); P.grid([[at(tau * i / n, z, q - .5) for i in range(n + 1)] for z, q in R], [[(i / 16, j / 4) for i in range(n + 1)] for j in range(5)], inside); P.tube([at(tau * i / n, z0, o) for i in range(n)], .34, edge, 9, closed=True)
for s in (-1, 1):                                        # straps: flat bands of leather, lying on
    a, c = f(s * .84, .97, .25), b(-s * .80, .97, .25); q = smooth_path([f(s * .84, .86, .34), a, (a + c) / 2 + V3((s * .3, 0, 2.0)), c, b(-s * .80, .88, .34)], 7); W = V3((1.25, 0, 0)); P.grid([[v - W, v + W] for v in q], [[(0, i / 8), (.3, i / 8)] for i in range(len(q))], strap); P.grid([[v - W, v + W] for v in q], [[(0, i / 8), (.3, i / 8)] for i in range(len(q))], strap, True)
r = P.build(50); G.export(r, "Steel_Breast"); G.group_sheet([r], "probe", 40.0, (1400, 900), ((20, 14), (200, 14)), samples=24)
