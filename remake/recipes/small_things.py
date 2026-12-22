"""SMALL THINGS THAT STAND BY THEMSELVES beyond Massan: barrel, stool, crystal ball, crystal, skull, bones, bollard.   python3 remake/tools/build_asset.py small_things
Read on the pictures cut out for the room editor (roomkit/elements.json, dungeon.json).  Drawn width: a square of w x w cells units is 2 w pixels wide, a round thing 2.83 r.
Barrel = measured outline furniture.BARREL (room 71), stool 705, ball 685, crystal 354, bollard 641.  Origin = middle of the foot on the floor."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G, homeprops as HP, furniture as F
from gameprop import Paint, material
from homeprops import Piece, tau
from skull import skull, long_bone
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; V3 = Vector; objs = []; _m = {}
def plain(P, name, c, rough=0.5, metal=0.0, grain=0.08, seed=1, glow=0.0):
    if name not in _m:
        _m[name] = m = material(name, Paint(4, 4, c, 32, grain, seed).c, rough, metal)
        if glow: b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = tuple(q / 255 for q in c) + (1,); b.inputs["Emission Strength"].default_value = glow
    return P.names.index(name) if name in P.names else P.custom(_m[name])
iron = lambda P: plain(P, "s_iron", (74, 76, 82), 0.42, 0.35, 0.10, 4)
bone = lambda P: plain(P, "s_bone", (206, 202, 188), 0.7, 0, 0.08, 11)
def done(P, sharp=45): objs.append(P.done(sharp=sharp))
def barrel():
    P = Piece("Barrel", 3); pr = F.BARREL["prof"]; hoops = ((1.9, 0), (6.9, 1), (12.4, 1), (17.4, 0)); zs = np.linspace(0, 19, 9); R = lambda z: 7.9 + 1.75 * math.sin(math.pi * min(1, max(0, z / 19))) ** 0.9
    for k in range(16):       # staves
        a = tau * k / 16; d = tau / 16 * 0.485; rows = [[V3(((R(z) - c) * math.cos(a + d * q), (R(z) - c) * math.sin(a + d * q), z)) for q, c in ((-1, 0.4), (-0.75, 0.03), (0, -0.06), (0.75, 0.03), (1, 0.4))] for z in zs]
        P.grid(rows, [[(k * 0.23 % 0.8 + 0.035 * j, z / 22) for j in range(5)] for z in zs], P.m("orange" if k % 3 else "dark")); P.box(R(19) - 1.3, R(19) - 0.25, -1.42, 1.42, 17.6, 19.25, 0.2, P.m("orange"), "z", M=Matrix.Rotation(a, 4, "Z"))
    P.lathe((0, 0, 0), [(R(z) - 0.35, z) for z in zs], P.m("shade"), 32); P.lathe((0, 0, 0), [(6.9, 19.0), (7.1, 16.0)], P.m("shade"), 32)
    for i in range(5): y0 = -7.0 + 2.8 * i; h = math.sqrt(max(1, 7.05 ** 2 - max(abs(y0), abs(y0 + 2.8)) ** 2)); P.board(-h, h, y0 + 0.05, y0 + 2.75, 15.4, 16.4, "orange", "x", 0.2)
    P.lathe((0, 0, 0), [(0.02, 0.1), (R(0) - 0.4, 0.1)], P.m("shade"), 32, vs=[0, 1])
    for z, w in hoops: q = 0.75; P.lathe((0, 0, 0), [(R(z - q) + 0.0, z - q), (R(z - q) + 0.42, z - q + 0.1), (R(z + q) + 0.42, z + q - 0.1), (R(z + q) + 0.0, z + q)], iron(P), 36); P.blob(((R(z) + 0.42) * math.cos(-1.1), (R(z) + 0.42) * math.sin(-1.1), z), 0.42, iron(P), n=9, m=6)
    done(P, 40)
def stool():
    P = Piece("Stool", 5); o = plain(P, "s_leg", (120, 116, 60), 0.6, 0, 0.12, 6); t = 14.0
    for x in (-5.6, 5.6):
        for y in (-5.6, 5.6): P.lathe((x, y, 0), [(0.02, 0), (1.15, 0), (1.3, 0.5), (1.1, 1.2), (1.35, 5.0), (1.5, 9.4), (1.2, 10.2), (1.5, 11.0)], o, 14)
    P.board(-7.7, 7.7, -7.7, 7.7, 10.6, 12.8, "orange", "x", 0.7); p = HP.weave_paint(14, 14, (206, 34, 16), (150, 18, 10), (244, 200, 70), 20, 6, 1.0, 1.2, 0.3); s = P.custom(material("Stool_top", p.c, 0.9))
    n = 14; f = lambda i, j: V3((-6.9 + 13.8 * i / n, -6.9 + 13.8 * j / n, 12.6 + 1.7 * (max(0, 1 - abs(2 * i / n - 1) ** 4) * max(0, 1 - abs(2 * j / n - 1) ** 4)) ** 0.45)); P.grid([[f(i, j) for i in range(n + 1)] for j in range(n + 1)], [[(i / n, j / n) for i in range(n + 1)] for j in range(n + 1)], s); done(P, 50)
def ball():
    P = Piece("Crystal_Ball", 7); P.box(-6.9, 6.9, -6.9, 6.9, 0.2, 12.4, 0.2, P.m("shade"))
    for a in range(4):
        M = Matrix.Rotation(tau * a / 4, 4, "Z")
        for i in range(3): P.board(-7.0 + 4.67 * i + 0.05, -7.0 + 4.67 * (i + 1) - 0.05, -7.4, -6.5, 0, 12.4, "dark", "z", 0.25, M=M)
        P.board(-8.0, -6.5, -8.0, -6.5, 0, 12.6, "orange", "z", 0.35, M=M); P.board(-8.3, 5.86, -8.3, -5.9, 12.5, 15.2, "orange", "x", 0.5, M=M)
    P.box(-6.2, 6.2, -6.2, 6.2, 12.4, 14.5, 0.1, P.m("dark")); st = plain(P, "s_teal", (70, 100, 104), 0.4, 0.25, 0.08, 8); P.lathe((0, 0, 14.5), [(3.9, 0), (4.0, 0.5), (3.2, 1.1), (2.9, 1.8), (3.4, 2.4)], st, 26)
    n = 128; v, u = np.mgrid[0:n, 0:n] / n; c = np.ones((n, n, 3)) * np.array([26., 34., 190.]); w = np.clip(0.5 + 0.5 * np.sin(u * tau * 2 + 3 * np.sin(v * 9) + 2 * np.sin(u * tau + v * 5)), 0, 1) ** 3; c += w[..., None] * np.array([90., 100., 60.]); c *= (0.72 + 0.6 * v)[..., None]; m = material("s_ball", c, 0.06); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (0.02, 0.03, 0.55, 1); b.inputs["Emission Strength"].default_value = 0.35
    P.blob((0, 0, 21.2), 5.35, P.custom(m), n=32, m=22); done(P, 60)
def crystal():
    P = Piece("Crystal", 9); a_ = plain(P, "s_ice", (176, 212, 236), 0.12, 0, 0.05, 9, 0.12); b_ = plain(P, "s_ice_dark", (92, 140, 158), 0.15, 0, 0.08, 10, 0.05); g = np.random.default_rng(5)
    def one(x, y, r, h, lean, turn, tip=0.72):     # six sided needle with a slanted point
        M = Matrix.Translation((x, y, -0.3)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(lean, 4, "X"); w = [1 + 0.14 * math.sin(k * 2.4) for k in range(6)]; ring = lambda q, z, s=0.0: [M @ V3((q * w[k % 6] * math.cos(tau * k / 6), q * w[k % 6] * math.sin(tau * k / 6), z + s * math.cos(tau * k / 6))) for k in range(7)]
        rows = [ring(r * 0.72, 0), ring(r, h * 0.35), ring(r * 0.94, h * tip, h * 0.05)]; top = M @ V3((r * 0.15, 0, h))
        for k in range(6):
            for i in (0, 1): P.face([rows[i][k], rows[i][k + 1], rows[i + 1][k + 1], rows[i + 1][k]], [(0, 0), (1, 0), (1, 1), (0, 1)], a_ if k % 2 else b_)
            P.face([rows[2][k], rows[2][k + 1], top], [(0, 0), (1, 0), (.5, 1)], b_ if k % 2 else a_)
    one(0, 0, 4.3, 38, 0.05, 0.4)
    for k in range(6): t = tau * k / 6 + 0.3; one(4.2 * math.cos(t), 4.2 * math.sin(t), g.uniform(1.6, 2.4), g.uniform(7, 14), 0.42, t - math.pi / 2 + math.pi, 0.68)
    done(P, 5)
def skulls():
    P = Piece("Skull", 11); b = bone(P); skull(P, V3((0, -0.6, 5.1)), 1.0, b, P.m("shade"), Matrix.Rotation(-0.10, 3, "X") @ Matrix.Rotation(0.15, 3, "Z")); long_bone(P, (-6.0, 2.6, 0.9), (4.6, 5.4, 0.9), 0.85, b); long_bone(P, (5.6, -4.2, 0.8), (7.4, 3.0, 0.8), 0.75, b); P.tube([V3((-6.4 + 0.3 * k, -3.6 - 0.9 * math.sin(k * 0.5), 0.5 + 1.4 * math.sin(k * 0.52))) for k in range(7)], 0.42, b, 7); done(P, 60)
def bones():
    P = Piece("Bones", 13); b = bone(P)
    for a, c, r in (((-7, 3.5, 0.9), (1.5, 6.0, 0.9), 0.85), ((-3.5, -4.0, 0.8), (3.8, 0.6, 1.4), 0.8), ((4.6, -5.0, 0.75), (7.6, 1.8, 0.75), 0.7)): long_bone(P, a, c, r, b)
    for x, y, t in ((-6.0, -1.0, 0.3), (-4.6, -1.6, 0.5), (5.0, 5.4, 2.0)): M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(t, 4, "Z"); P.tube([M @ V3((3.4 * math.cos(q), 0.2 * q, 0.45 + 2.4 * math.sin(q))) for q in np.linspace(0, math.pi * 0.8, 9)], [0.5] * 8 + [0.25], b, 7)
    for x, y in ((0.4, -6.4), (-1.2, 2.0), (8.4, 5.0)): P.blob((x, y, 0.6), 0.75, b, (1.2, 0.9, 0.8), 9, 6)
    done(P, 60)
def bollard():
    P = Piece("Bollard", 15); n = 256; p = Paint(8, 8, (158, 154, 120), 32, 0.16, 6); moss = np.clip(p.noise(2.0) * 1.4 + p.noise(0.6) * 0.7 + 0.35 - p.y / 8 * 1.0, 0, 1)[..., None]; p.c = p.c * (1 - moss * 0.75) + np.array([54., 104., 62.]) * moss * 0.75; s = P.custom(material("Bollard_stone", p.c, 0.95)); w = lambda a, z: 0.02 * math.sin(3 * a + z) + 0.015 * math.sin(7 * a - z)
    P.lathe((0, 0, 0), [(0.02, 0), (8.3, 0), (8.6, 0.7), (8.0, 1.9), (6.6, 3.6), (6.1, 5.4), (6.6, 7.0), (8.4, 8.4), (9.3, 9.8), (9.4, 11.2), (8.8, 12.4), (6.8, 13.4), (3.5, 14.0), (0.02, 14.2)], s, 36, wob=w)
    for k in range(4): a = tau * (k + 0.5) / 4; q = V3((math.cos(a), math.sin(a), 0)); P.blob(q * 7.4 + V3((0, 0, 1.9)), 2.6, s, (1, 1, 0.72), 12, 8, 0.12)
    done(P, 50)
barrel(); stool(); ball(); crystal(); skulls(); bones(); bollard()
G.group_sheet(objs, "klein", 165, (1900, 620), ((0, 30),), samples=20, gap=9)
