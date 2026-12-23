"""PIECES OF THE WATERFALL SHRINE (rooms 174..182).   python3 remake/tools/build_asset.py cave_kit   (ONLY=Name[,Name])     built by lib/cavekit.py; wall face y = 0, floors with their middle at the origin"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import numpy as np
import gameprop as G
from homeprops import Piece, tau
from joinery import plain, own
from mathutils import Matrix, Vector
G.start(); G.SMALL = True
import cavekit as C
V3 = Vector; ONLY = [n for n in os.environ.get("ONLY", "").split(",") if n]; marks = {}
def wall(): P = Piece("Cave_Wall_96", 1); C.boulders(P, -48, 48, 0, 96, seed=4, wrap=True); return P
def wall_candle(): P = Piece("Cave_Wall_Candle", 2); C.boulders(P, -24, 24, 0, 96, seed=5, holes=[(-6, 6, 46, 62)], wrap=True); q = C.candle(P, 0, 49); P.face([V3(p) for p in ((-6, 1.5, 46), (6, 1.5, 46), (6, 1.5, 62), (-6, 1.5, 62))], [(0, 0), (1, 0), (1, 1), (0, 1)], C.void(P)); marks[P.name] = [("Candle", q, 3.4)]; return P
def wall_mouth(): P = Piece("Cave_Mouth", 3); C.boulders(P, -40, 40, 0, 96, seed=6, holes=[(-17, 17, -30, 45)], wrap=True); C.mouth(P, 0, 0, seed=2); return P
def floor(): P = Piece("Cave_Floor_64", 4); C.sheet(P, [(-32, -32, 32, 32)], 0); return P
def block(): P = Piece("Cave_Block_48", 5); C.rock_block(P, -24, -16, 24, 16, 0, 32); return P
def block_gold(): P = Piece("Cave_Block_Gold", 6); C.rock_block(P, -24, -16, 24, 16, 0, 16, True); return P
def pillar(): P = Piece("Cave_Pillar_16", 7); C.rock_block(P, -8, -8, 8, 8, 0, 48); return P
def stairs(): P = Piece("Cave_Stairs", 8); C.steps(P, -40, -16, 5); return P
def bridge(): P = Piece("Cave_Bridge", 9); C.plank_bridge(P, -16, -16, 16, 16, 0); return P
def fall(name, W, H, seed=1): P = Piece(name, 10); C.waterfall(P, W, H, seed); return P
def scree(k): P = Piece("Cave_Scree_%d" % k, 11 + k); C.scree(P, (12, 6)[k - 1], (9, 5)[k - 1], k); return P
L = {"Cave_Wall_96": wall, "Cave_Wall_Candle": wall_candle, "Cave_Mouth": wall_mouth, "Cave_Floor_64": floor, "Cave_Block_48": block, "Cave_Block_Gold": block_gold, "Cave_Pillar_16": pillar, "Cave_Stairs": stairs, "Cave_Bridge": bridge, "Cave_Fall": lambda: fall("Cave_Fall", 32, 96), "Cave_Fall_Small": lambda: fall("Cave_Fall_Small", 16, 40, 2), "Cave_Fall_High": lambda: fall("Cave_Fall_High", 32, 338, 3), "Cave_Scree_1": lambda: scree(1), "Cave_Scree_2": lambda: scree(2)}
objs = {}
for n, f in L.items():
    if ONLY and n not in ONLY: continue
    P = f(); o = P.build(50); G.export(o, n, marks.get(n, ())); objs[n] = o
for o in objs.values(): z = min(v.co.z for v in o.data.vertices); o.data.transform(Matrix.Translation((0, 0, max(0, -z))))
def sheet(names, name, width, px=(1700, 900), views=((-20, 22),)):
    A = [objs[n] for n in names if n in objs]
    for o in objs.values(): o.hide_render = o not in A
    if A: G.group_sheet(A, name, width, px, views, 24, 10, (.10, .11, .11))
sheet(["Cave_Wall_96", "Cave_Mouth", "Cave_Wall_Candle", "Cave_Fall", "Cave_Fall_Small"], "wand", 380); sheet(["Cave_Floor_64", "Cave_Block_48", "Cave_Block_Gold", "Cave_Pillar_16", "Cave_Stairs", "Cave_Bridge", "Cave_Scree_1", "Cave_Scree_2"], "stein", 460)
