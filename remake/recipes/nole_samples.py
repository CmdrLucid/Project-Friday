"""WALLS FOR KING NOLE'S CAVE: a corner with floor and blocks in three designs, for the user's choice.   python3 remake/tools/build_asset.py nole_samples   (ONLY=A,B,C)"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G, nolekit as K
from homeprops import Piece
from mathutils import Vector as V3, Matrix
G.start(); objs = []; ONLY = os.environ.get("ONLY", "A,B,C").split(",")
def flat(P, a, b, c, d, z, s): P.face([V3((a, -d, z)), V3((c, -d, z)), V3((c, -b, z)), V3((a, -b, z))], [(q[0] / 128, q[1] / 128) for q in ((a, -d), (c, -d), (c, -b), (a, -b))], s)
def block(P, a, b, c, d, z):
    f, s = K.floor_mat(P), K.block_mat(P); flat(P, a, b, c, d, z, f)
    for M, L in ((Matrix.Translation((a, -d, 0)), c - a), (Matrix.Translation((c, -d, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z"), d - b)): P.face([M @ V3(q) for q in ((0, 0, 0), (L, 0, 0), (L, 0, z), (0, 0, z))], [(u / 128 + a / 77, v / 128) for u, v in ((0, 0), (L, 0), (L, z), (0, z))], s)
for k in "ABC":
    if k not in ONLY: continue
    P = Piece("Nole_Wall_" + k, 5); L = 144
    K.wall(P, L, -2, 96, k); K.wall(P, L, -2, 96, k, Matrix.Translation((0, -L, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z"), u0=40)
    flat(P, 0, 0, L, L, 0, K.floor_mat(P)); block(P, 0, 40, 48, 88, 32); block(P, 48, 40, 64, 88, 16); block(P, 96, 0, 144, 40, 24)
    o = P.build(60); G.export(o, P.name); objs.append(o)
G.group_sheet(objs, "waende", 215 * len(objs), (800 * len(objs), 780), ((float(os.environ.get('TURN', '0')), 32),), 24, 8, (.02, .02, .022))
