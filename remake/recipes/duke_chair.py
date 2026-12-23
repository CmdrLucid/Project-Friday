"""THE DUKE'S CHAIR (part of his sitting sprite, graphic $0D, type 158).   python3 remake/tools/build_asset.py duke_chair
Read on the sprite: a wide armchair of golden brown wood with bent legs on pale feet, slanting arms with a light edge, a high back whose corners roll outwards.  Made to fit the clip Sit of recipes/duke_moves.py
(same origin, he looks to -y): seat 9.0 high, arms where his elbows rest (x 8, z 14.3), back where his back leans, a gap between arm and back on his left for the scabbard.  The upholstery is ours (hidden behind him)."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G
from gameprop import Paint, material, smooth_path
from homeprops import Piece, tau
from joinery import plain, own, gold
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; V3 = Vector
P = Piece("Duke_Chair", 41)
wd = own(P, "chair_wood", lambda: G.wood("chair_wood", (158, 88, 30), 4, 43, 512, 0.45, 0.8)); lt = plain(P, "chair_edge", (236, 180, 96), 0.4, 0, 0.08, 42); iv = plain(P, "chair_foot", (240, 220, 186), 0.45, 0, 0.05, 44); au = gold(P)
def cloth():         # dark red leather, quilted in rhombs
    p = Paint(12, 12, (112, 30, 26), 32, 0.08, 45); a, b = (p.x + p.y) % 6 - 3, (p.x - p.y) % 6 - 3; d = np.minimum(3 - np.abs(a), 3 - np.abs(b)) / 1.41; h = np.clip(d / 1.6, 0, 1); p.c *= (0.62 + 0.45 * np.sqrt(h))[..., None]; return material("chair_leather", p.c, 0.42, normal=np.sqrt(h) * 6)
cl = own(P, "chair_leather", cloth)
S = lambda pts, n=5: smooth_path([V3(q) for q in pts], n)
def taper(n, prof): return [float(np.interp(i / (n - 1), [q[0] for q in prof], [q[1] for q in prof])) for i in range(n)]
# seat: frame with a wavy front rail, thick cushion
P.box(-6.9, 6.9, -4.4, 5.6, 5.4, 7.9, 0.6, wd, "x", 32); P.tube(S([(-7.1, -4.6, 7.6), (-3.6, -4.9, 6.6), (0, -5.1, 5.6), (3.6, -4.9, 6.6), (7.1, -4.6, 7.6)]), 0.55, lt, 8)
for sg in (-1, 1): P.tube(S([(sg * 7.1, -4.6, 7.6), (sg * 7.3, 0.5, 6.6), (sg * 7.0, 5.6, 7.6)]), 0.5, lt, 8)
n, m = 22, 14; f = lambda u, v: V3((-6.6 + 13.2 * u, -4.5 + 9.7 * v, 7.7 + 1.45 * (max(0, 1 - abs(2 * u - 1) ** 7) * max(0, 1 - abs(2 * v - 1) ** 7)) ** 0.5 - 0.25 * math.sin(math.pi * u) * math.sin(math.pi * v)))
P.grid([[f(i / n, j / m) for i in range(n + 1)] for j in range(m + 1)], [[(1.1 * i / n, 0.8 * j / m) for i in range(n + 1)] for j in range(m + 1)], cl)
# bent legs: out at the knee, in at the ankle, a rolled pale foot
for x, y, dx, dy in ((-6.2, -3.8, -1, -1), (6.2, -3.8, 1, -1), (-6.0, 5.0, -1, 1), (6.0, 5.0, 1, 1)):
    q = S([(x, y, 7.4), (x + 0.9 * dx, y + 0.9 * dy, 5.6), (x + 0.7 * dx, y + 0.7 * dy, 3.4), (x + 0.3 * dx, y + 0.3 * dy, 1.8), (x + 0.9 * dx, y + 0.9 * dy, 0.95)]); P.tube(q, taper(len(q), [(0, 1.5), (.3, 1.35), (.65, .78), (.85, .62), (1, .8)]), wd, 10); P.blob((x + 1.0 * dx, y + 1.0 * dy, 0.85), 1.05, iv, (1.15, 1.15, 0.81), 12, 8)
# arms: flat, light on top, rolled over at the front, on a bent post
for sg in (-1, 1):
    L = S([(sg * 5.7, 6.5, 16.0), (sg * 7.0, 5.6, 15.3), (sg * 7.8, 3.4, 14.6), (sg * 8.1, -0.6, 13.5), (sg * 8.2, -3.8, 13.1), (sg * 8.25, -5.6, 12.6), (sg * 8.25, -6.1, 11.6), (sg * 8.25, -5.4, 11.1)]); k = len(L); R = taper(k, [(0, .95), (.5, 1.1), (.75, 1.15), (1, .7)]); i = len(P.v); P.tube(L, R, wd, 12)
    P.v[i:] = [(sg * 8 + (x - sg * 8) * 1.25, y, z) for x, y, z in P.v[i:]]
    P.tube([p + V3((0, 0, r * 0.82)) if j < k * 0.72 else p + V3((0, -r * 0.8, r * 0.25)) for j, (p, r) in enumerate(zip(L[:int(k * .86)], R))], 0.42, lt, 8)
    q = S([(sg * 6.6, -3.8, 7.0), (sg * 7.6, -4.5, 9.0), (sg * 7.4, -4.2, 11.0), (sg * 8.1, -4.4, 12.9)]); P.tube(q, taper(len(q), [(0, 1.1), (.5, .75), (1, 1.0)]), wd, 10)
# back: leaning, wider at the top, frame + padded panel, corners rolled outwards
Y = lambda z: 5.0 + 0.105 * (z - 8.5); W = lambda z: 5.0 + 1.5 * max(0, (z - 9) / 17.5) ** 1.3
for sg in (-1, 1):
    q = S([(sg * W(z), Y(z) + 0.9, z) for z in (6.0, 10, 14, 18, 22, 25)] + [(sg * 7.9, Y(26.5) + 1.0, 26.6), (sg * 9.0, Y(26.5) + 0.8, 26.0), (sg * 8.9, Y(26) + 0.6, 24.9), (sg * 8.1, Y(26) + 0.6, 25.0)], 4); P.tube(q, taper(len(q), [(0, 1.0), (.6, 1.0), (.78, 1.1), (1, .55)]), wd, 10); P.blob((sg * 8.35, Y(26) + 0.55, 25.6), 0.75, au, n=10, m=7)
    P.tube([p + V3((0, -0.85, 0)) for p in q[3:-9]], 0.32, lt, 7)
T = S([(-7.3, Y(26) + 0.9, 26.4), (-4.4, Y(27) + 0.9, 26.9), (-2.0, Y(28) + 0.9, 28.2), (0, Y(29) + 0.9, 29.0), (2.0, Y(28) + 0.9, 28.2), (4.4, Y(27) + 0.9, 26.9), (7.3, Y(26) + 0.9, 26.4)]); P.tube(T, 1.05, wd, 10); P.tube([p + V3((0, -0.95, 0.1)) for p in T], 0.36, lt, 7); P.blob((0, Y(29) - 0.1, 28.7), 1.2, au, (1.3, .6, 1), 14, 9)
n, m = 16, 20; top = lambda u: 26.3 + 2.3 * math.sin(math.pi * u) ** 2
def pan(u, v, d): z = 9.4 + (top(u) - 9.4) * v; w = W(z) - 0.6; return V3((-w + 2 * w * u, Y(z) + 0.9 - d * (max(0, 1 - abs(2 * u - 1) ** 6) * max(0, 1 - abs(2 * v - 1) ** 8)) ** 0.5, z))
P.grid([[pan(i / n, j / m, 1.3) for i in range(n + 1)] for j in range(m + 1)], [[(1.0 * i / n, 1.5 * j / m) for i in range(n + 1)] for j in range(m + 1)], cl); P.grid([[pan(i / n, j / m, -0.7) for i in range(n + 1)] for j in range(m + 1)], [[(0.4 * i / n, 0.6 * j / m) for i in range(n + 1)] for j in range(m + 1)], wd, True)
P.box(-5.4, 5.4, Y(9) + 0.2, Y(9) + 1.7, 7.6, 10.2, 0.5, wd, "x", 32)
o = P.build(42); G.export(o, P.name); G.group_sheet([o], "stuhl", 46, (900, 900), ((0, 20), (180, 20)), samples=16)
