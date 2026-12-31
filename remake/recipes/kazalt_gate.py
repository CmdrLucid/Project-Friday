"""THE GATE IN THE GROVE BEFORE KAZALT (739 > 173), folder kazalt_gate/.   python3 remake/tools/build_asset.py kazalt_gate
After the drawing: two weathered white columns (cells 7,3 and 12,3: square capital 13 wide with a sunken top, fluted shaft, rough foot of stone, 52 high) and lumps of the blue rock of the labyrinth round the opening in the wall:
three heavy ones stacked on the left, small ones over the top and down on the right.  Column: origin = middle of its foot.  Ring: origin = middle of the threshold in the plane of the wall, FRONT to -y; opening 32 wide, 42 high
(godot/holes.gd cuts it into the rock).  Drawn there and only there: elsewhere no arches (user 2026-12-30)."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import numpy as np
import gameprop as G
from gameprop import Paint, material
from homeprops import Piece
from mathutils import Vector as V3
G.start(); G.SMALL = True
import labyrinthkit as L
from joinery import own
def marble(name, seed, dark=1.0):      # pale stone gone green and brown with age: runs down the shaft, moss low down
    P = Paint(32, 32, (206 * dark, 212 * dark, 200 * dark), 16, .05, seed); n = P.noise(5.0) + .6 * P.noise(1.7); r = P.noise(2.2) * .5 + np.sin(P.x * 1.9 + P.noise(6) * 2) * .5
    m = np.clip((n - .25) * 1.3, 0, 1)[..., None] * .55; P.c = P.c * (1 - m) + np.array((112, 146, 116)) * m; m = np.clip((r - .45) * 1.5, 0, 1)[..., None] * .40; P.c = P.c * (1 - m) + np.array((112, 108, 58)) * m
    for i in range(16): g = P.rng; x, y = g.uniform(0, 32, 2); P.fill(P.line([(x, y), (x + g.normal(0, 1.5), y + g.uniform(1.5, 5))], .12), (74, 78, 72), .08, .7, -.6)
    P.H += .5 * P.noise(1.2) + .3 * P.noise(.5); return material(name, np.clip(P.c, 0, 255), .62, 0, P.H * 1.6)
def ring(r, z, n=48, flute=0.0, k=12): return [V3((( r - flute * (.5 + .5 * math.cos(k * t)) ** 2) * math.cos(t), (r - flute * (.5 + .5 * math.cos(k * t)) ** 2) * math.sin(t), z)) for t in [math.tau * i / n for i in range(n + 1)]]
def column():
    P = Piece("Column_Kazalt", 7); s = own(P, "kaz_marble", lambda: marble("kaz_marble", 21)); f = own(P, "kaz_foot", lambda: marble("kaz_foot", 22, .80)); g = np.random.default_rng(5)
    for a, r, h, w in ((.4, 3.6, 3.2, 6.2), (1.7, 4.4, 2.8, 5.6), (2.9, 3.8, 3.4, 6.0), (4.1, 4.2, 3.0, 5.8), (5.3, 4.0, 2.7, 5.9), (0, 0, 4.4, 6.6)):      # the rough foot
        P.blob(V3((r * math.cos(a), r * math.sin(a), h * .75)), 1.0, f, (w * .86, w * .86, h), 14, 9, .16)
    prof = [(5.6, 6.0, 0), (6.1, 6.6, 0), (6.1, 7.8, 0), (5.5, 8.6, 0), (5.0, 9.2, 0)] + [(4.95 - .35 * k / 10 - .12 * math.sin(math.pi * k / 10) * -1, 9.4 + 29.6 * k / 10, .55) for k in range(11)] + [(4.7, 39.4, 0), (5.4, 40.0, 0), (5.5, 40.9, 0), (4.8, 41.5, 0), (4.8, 42.4, 0)]
    R = [ring(r, z, 48, fl) for r, z, fl in prof]; P.grid(R, [[(i / 48 * 1.1, z / 32) for i in range(49)] for r, z, fl in prof], s)
    sq = lambda w, z: [V3((x * w, y * w, z)) for x, y in ((1, -1), (1, 1), (-1, 1), (-1, -1), (1, -1))]      # round shaft into the square capital, flaring
    def mid(k, w, z): return [ring(4.8, z)[i].lerp(V3((max(-1, min(1, 1.42 * math.cos(t))) * w, max(-1, min(1, 1.42 * math.sin(t))) * w, z)), k) for i, t in enumerate([math.tau * i / 48 for i in range(49)])]
    F = [(0, 4.8, 42.4), (.55, 5.2, 43.8), (.9, 5.9, 45.6), (1, 6.7, 47.4), (1, 6.9, 48.0), (1, 6.9, 50.6), (1, 6.6, 51.2), (1, 5.3, 51.2), (1, 4.9, 50.2)]; Q = [mid(*q) for q in F]; P.grid(Q, [[(i / 48 * 1.6, q[2] / 32) for i in range(49)] for q in F], s)
    P.face([V3((v.x, v.y, 50.2)) for v in Q[-1][:-1]], [(v.x / 32 + .5, v.y / 32 + .5) for v in Q[-1][:-1]], f); P.blob(V3((.4, .2, 50.1)), 1.0, f, (3.1, 2.7, 1.0), 12, 6, .18)      # sunken top, rubble in it
    return P
def blue():      # the blue of the drawing: deep and even, green teal where light falls, dark in the hollows
    P = Paint(24, 24, (16, 62, 140), 20, .07, 33); n = P.noise(6.0) + .5 * P.noise(2.0); m = np.clip((n - .2) * 1.2, 0, 1)[..., None] * .55; P.c = P.c * (1 - m) + np.array((14, 92, 92)) * m; m = np.clip((-n - .15) * 1.4, 0, 1)[..., None] * .6; P.c = P.c * (1 - m) + np.array((8, 28, 70)) * m
    P.c *= (1 + .16 * P.noise(1.1))[..., None]; P.H += 1.1 * P.noise(4.0) + .6 * P.noise(1.5) + .25 * P.noise(.6); return material("kaz_blue", np.clip(P.c, 0, 255), .5, 0, P.H * 1.8)
def lumps():
    P = Piece("Ring_Kazalt", 9); g = np.random.default_rng(14); s = own(P, "kaz_blue", blue)
    for x, z, w, h, d in ((-23.0, 9.4, 10.4, 11.0, 7.0), (-22.6, 23.6, 8.0, 6.4, 5.6), (-21.2, 33.6, 8.0, 5.6, 5.4), (-13.5, 40.6, 4.2, 5.0, 4.2), (-5.2, 45.6, 6.0, 5.0, 4.6), (4.6, 46.0, 5.2, 4.4, 4.2), (12.8, 42.0, 4.6, 4.8, 4.2), (18.4, 34.6, 4.4, 5.0, 4.0), (21.6, 26.0, 4.2, 5.2, 4.0), (23.0, 16.2, 4.8, 6.4, 4.4), (23.6, 5.6, 5.4, 6.6, 4.8)):
        P.blob(V3((x, g.uniform(-.6, .4), z)), 1.0, s, (w * .90, d * .9, h * .94), 22, 14, .24)
    return P
a = column().build(38); G.export(a, "Column_Kazalt"); b = lumps().build(48); G.export(b, "Ring_Kazalt"); G.group_sheet([b, a], "tor", 74, (1200, 1100), ((-24, 20),), 28, 8, (.16, .13, .06))
