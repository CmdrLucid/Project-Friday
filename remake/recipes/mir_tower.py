"""MIR'S TOWER from outside (room 475).   python3 remake/tools/build_asset.py mir_tower   -> mir_tower/Mir_Tower.glb (LOCAL)
Measures from the drawing (recipes/mir_tower_475/tower.py, MODELS.md): 345 wide, 192 deep, door 256 from its west corner, belt of stones 80 above the ground, stone scales 16 x 16, two lanterns 45 / 37 beside the
door, griffin head over it (our own sculpt, recipes/mir_tower_475/griffin.py).  The drawing runs out of the picture: the crown of merlons is ours.  Origin = middle of the door at the foot of the front wall, front to -y."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "lib")]
import numpy as np
import gameprop as G
from homeprops import Piece
from joinery import own, plain, gold
from mathutils import Matrix, Vector
G.start(); G.SMALL = True
import mirkit as K
from gameprop import Paint, material
V3 = Vector; X0, X1, D, H, BELT = -256.0, 89.5, 192.0, 288.0, 80.0; P = Piece("Mir_Tower", 475); T_ = Matrix.Translation; R = lambda a: Matrix.Rotation(a, 4, "Z")
def scales():
    """stone scales, 16 x 16, round below, each row half a scale on; repeats every 64"""
    S = 64; p = Paint(S, S, (34, 92, 118), 12, .0, 901); r = np.floor(p.y / 16).astype(int); x = (p.x + 8 * (r % 2)) % S; q = np.floor(x / 16).astype(int); u, v = x % 16 - 8, p.y % 16; g = np.random.default_rng(902); tone = g.uniform(.80, 1.18, (4, 4))[r % 4, q % 4]
    low = np.where(np.abs(u) > 3.5, 5.0 - np.sqrt(np.clip(25 - (np.abs(u) - 3.0) ** 2, 0, 25)), 0.0); d = v - low; e = np.minimum(d, 8 - np.abs(u)); n = .6 * p.noise(2.4) + .3 * p.noise(.8); h = np.clip(d / 1.2, 0, 1) * (1.6 - .07 * v) + .1 * n
    p.c *= (tone * (1 + .16 * n) * (.80 + .30 * np.clip(1 - v / 16, 0, 1)))[..., None]; lit = (np.clip(1 - np.abs(e - 1.0) / .8, 0, 1) * (d > 0))[..., None] * .35; p.c = p.c * (1 - lit) + np.array((96, 170, 190.)) * lit
    j = (1 - np.clip(e / .7, 0, 1))[..., None]; p.c = p.c * (1 - j) + np.array((8, 24, 36.)) * j; return material("mir_scales", p.c, .66, normal=h * 5)
s = own(P, "mir_scales", scales); k = K.framestone(P); au = gold(P)
def wall(M, L, holes=()):
    for a, b, c, d in K.minus((0, L, 0, H), holes): K.quad(P, a, b, c, d, 0, s, M, 64.0)
    P.box(-2.5, L + 2.5, -3.0, 1, BELT - 3, BELT + 4, 1.2, k, "x", 32, M=M); P.box(-3.5, L + 3.5, -4.5, 1, H - 7, H, 1.5, k, "x", 32, M=M); P.box(-2.0, L + 2.0, -2.5, 1, 0, 5, 1.2, k, "x", 32, M=M)
    n = round(L / 32); w = L / n
    for i in range(n): P.box(w * i + w * .22, w * i + w * .78, -4.0, 8.0, H - .5, H + 20, 1.6, k, "x", 32, off=(i * .37 % 1, 0), M=M)
door = (240.0, 272.0)
F = T_((X0, 0, 0)); LX = [256 - 44.5, 256 + 37.5]
wall(F, X1 - X0, [K.door_hole(256, 16.0)] + [(x - 7, x + 7, 18, 78) for x in LX]); wall(T_((X1, 0, 0)) @ R(math.pi / 2), D); wall(T_((X1, D, 0)) @ R(math.pi), X1 - X0); wall(T_((X0, D, 0)) @ R(-math.pi / 2), D)
P.face([V3((X0, 0, H - 2)), V3((X1, 0, H - 2)), V3((X1, D, H - 2)), V3((X0, D, H - 2))], [(0, 0), (8, 0), (8, 4), (0, 4)], K.small_mat(P, 1))
K.doorway(P, 256, 16.0, F, 5); P.box(-17, 17, -18.5, 1, 0, 13.6, 2.2, k, "x", 32); P.box(-15.4, 15.4, -16.8, 1, 13, 16, 1.4, k, "x", 32, off=(.4, .3))
glass = plain(P, "mir_lamp", (255, 232, 170), .25, 0, .05, 905, ((255, 214, 130), 1.6))
for x in LX:                                                 # lanterns in niches: knob, glass, holder
    M = F @ T_((x, 0, 0)); [P.face([M @ V3(q) for q in f], [(0, 0), (.4, 0), (.4, 1), (0, 1)], K.dark(P)) for f in (((-7, 6, 18), (7, 6, 18), (7, 6, 78), (-7, 6, 78)), ((-7, 0, 18), (-7, 6, 18), (-7, 6, 78), (-7, 0, 78)), ((7, 6, 18), (7, 0, 18), (7, 0, 78), (7, 6, 78)), ((-7, 0, 18), (7, 0, 18), (7, 6, 18), (-7, 6, 18)))]
    P.lathe((0, 0, 0), [(.5, 18), (3.4, 20), (6.0, 25), (6.5, 30), (5.4, 36), (2.4, 40)], au, 18, M=M @ T_((0, 2.5, 0))); P.lathe((0, 0, 0), [(3.4, 39.5), (4.6, 43), (4.6, 54), (3.6, 57)], glass, 16, M=M @ T_((0, 2.5, 0))); P.lathe((0, 0, 0), [(5.8, 56), (6.4, 58), (5.6, 66), (3.0, 72), (1.2, 77), (.02, 79)], au, 18, M=M @ T_((0, 2.5, 0)))
    for i in range(4): a = math.pi * i / 2 + math.pi / 4; P.tube([M @ V3((5.0 * math.cos(a), 2.5 + 5.0 * math.sin(a), z)) for z in (38, 58)], .6, au, 6)
g_ = os.path.expanduser("~/.landstalker_remake/assets/griffin_475/griffin_head_light.obj"); V, Q = [], []      # x right, y out of the wall, z up; here out of the wall = -y
for l in open(g_):
    if l[:2] == "v ": a, b, c = map(float, l.split()[1:4]); V.append(V3((a * 1.5, -b * .95, 78 + c * .95)))
    elif l[:2] == "f ": Q.append([int(t.split("/")[0]) - 1 for t in l.split()[1:]])
br = plain(P, "griffin_gold", (168, 126, 58), .42, .25, .16, 906, size=16)
for f in Q: q = [V[i] for i in reversed(f)]; P.face(q, [(v.x / 16, v.z / 16) for v in q], br)      # mirrored, so the corners go round the other way
G.export(P.build(38), "Mir_Tower", [("Lamp_L", (X0 + LX[0], -6, 50), 40.0), ("Lamp_R", (X0 + LX[1], -6, 50), 40.0)])
