"""WALL OF KING NOLE'S CAVE: a corner with floor and blocks to look at (user 2026-12-24 chose A of three, 'geht das noch besser?').   python3 remake/tools/build_asset.py nole_samples"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G, nolekit as K
from homeprops import Piece
from mathutils import Vector as V3, Matrix
G.start(); Rz = lambda a: Matrix.Rotation(a, 4, "Z"); T = Matrix.Translation
def flat(P, a, b, c, d, z, s): P.face([V3((a, -d, z)), V3((c, -d, z)), V3((c, -b, z)), V3((a, -b, z))], [(q[0] / 128, q[1] / 128) for q in ((a, -d), (c, -d), (c, -b), (a, -b))], s)
def block(P, a, b, c, d, z):
    flat(P, a, b, c, d, z, K.floor_mat(P)); s = K.block_mat(P); P.face([V3(q) for q in ((a, -d, 0), (c, -d, 0), (c, -d, z), (a, -d, z))], [(u / 128, v / 128) for u, v in ((a, 0), (c, 0), (c, z), (a, z))], s)
    K.wall(P, d - b, 0, z, T((c - 5.5, -d, 0)) @ Rz(math.pi / 2), u0=a + 30, step=2.0) if False else P.face([V3(q) for q in ((c, -d, 0), (c, -b, 0), (c, -b, z), (c, -d, z))], [(u / 128, v / 128 + .3) for u, v in ((d, 0), (b, 0), (b, z), (d, z))], K.wall_mat(P))
P = Piece("Nole_Wall", 5); L = 144; g = np.random.default_rng(8)
K.wall(P, L, -2, 96); K.wall(P, L, -2, 96, T((0, -L, 0)) @ Rz(math.pi / 2), u0=40)
flat(P, 0, 0, L, L, 0, K.floor_mat(P)); block(P, 0, 40, 48, 88, 32); block(P, 48, 40, 64, 88, 16); block(P, 96, 0, 144, 40, 24)
K.foot(P, 0, 0, 96, 0, 0, g); K.foot(P, 0, -40, 0, 0, 0, g); K.foot(P, 0, -L, 0, -88, 0, g)
o = P.build(60); G.export(o, P.name); G.group_sheet([o], "wand", 240, (1800, 1500), ((0, 32),), 32, 8, (.02, .02, .022))
