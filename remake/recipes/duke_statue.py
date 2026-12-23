"""THE STATUE OF THE DUKE (castle court of Mercator, room 31).   python3 remake/tools/build_asset.py duke_statue      (first recipes/duke.py)
Cast from the Duke's own figure: his mesh melted into one skin (hair, coat, rapier stay readable), thinned, bronze gone blue green, on the carved plinth with the golden plate."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import bpy
import gameprop as G, homeprops as HP
from gameprop import Paint, material
from homeprops import Piece, tau
from joinery import plain, own, gold
from sculptkit import Clay, shade_uv, ramp_map
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; V3 = Vector
src = os.path.expanduser("~/.landstalker_remake/assets/duke/Duke.glb"); bpy.ops.import_scene.gltf(filepath=src); vs, fs = [], []
for o in list(bpy.data.objects):
    if o.type == "MESH":
        k = len(vs); vs += [tuple(o.matrix_world @ v.co) for v in o.data.vertices]; fs += [tuple(i + k for i in p.vertices) for p in o.data.polygons]
    bpy.data.objects.remove(o)
P = Piece("Duke_Statue", 9); S = 34.0 / max(v[2] for v in vs)
base = (122, 124, 128); lt = (214, 216, 216); dk = (40, 40, 44)
def side():
    p = Paint(16, 8, base, 20, 0.10, 41)
    for y in (0.5, 7.5): p.fill(np.abs(p.y - y) - 0.45, lt, 0.10, 0.85)
    for y0 in (2.3, 5.2):
        for i in range(12): p.fill(p.rect(0.35 + i * 1.333, y0 - 0.85, 0.97 + i * 1.333, y0 + 0.85, 0.2), dk, 0.10)
    return material("slab_side", p.c, 0.9)
def top(): p = Paint(16, 16, base, 16, 0.12, 42); m = np.clip((p.noise(2.0) - 0.1) * 2, 0, 1)[..., None] * (p.rect(3.4, 3.4, 12.6, 12.6) < 0)[..., None]; p.c = p.c * (1 - m * 0.6) + np.array((66., 110., 52.)) * m * 0.6; p.fill(np.abs(p.rect(1.6, 1.6, 14.4, 14.4)) - 0.4, lt, 0.10); return material("slab_top", p.c, 0.92)
s, t, b = own(P, "slab_side", side), own(P, "slab_top", top), plain(P, "slab_body", base, 0.9, 0, 0.12, 43, size=8)
for w, z0, z1 in ((16, 0, 8), (15.7, 8, 16), (8.4, 16, 24)):
    P.box(-w, w, -w, w, z0 + 0.03, z1 - 0.03, 0.55, b, "x", 16)
    for k in range(4): M = Matrix.Rotation(math.pi / 2 * k, 4, "Z"); P.face([M @ V3(q) for q in ((-w + .6, -w - .02, z0 + .6), (w - .6, -w - .02, z0 + .6), (w - .6, -w - .02, z1 - .6), (-w + .6, -w - .02, z1 - .6))], [(0, 0), (w / 8, 0), (w / 8, 1), (0, 1)], s)
for i in (0, 1):
    for j in (0, 1): a, c = -15.0 + 15 * i, -15.0 + 15 * j; P.face([V3((a, c, 16.0)), V3((a + 15, c, 16.0)), V3((a + 15, c + 15, 16.0)), V3((a, c + 15, 16.0))], [(0, 0), (1, 0), (1, 1), (0, 1)], t)
P.face([V3((-7.8, -7.8, 24.0)), V3((7.8, -7.8, 24.0)), V3((7.8, 7.8, 24.0)), V3((-7.8, 7.8, 24.0))], [(0, 0), (1, 0), (1, 1), (0, 1)], t); g = gold(P); P.box(-4.6, 4.6, -16.9, -15.6, 4.6, 11.8, 0.4, g, "x")
for z in (6.4, 8.2, 10.0): P.box(-3.6, 3.6, -17.05, -16.8, z - 0.25, z + 0.25, 0.1, P.m("dark"))
c = Clay(); c.P.v = [(x * S, y * S, 24.0 + z * S) for x, y, z in vs]; c.P.f = fs; mid = sum(v[1] for v in c.P.v) / len(c.P.v); c.P.v = [(x, y - mid * 0.6, z) for x, y, z in c.P.v]
br = own(P, "blue_bronze", lambda: ramp_map("blue_bronze", ((6, 40, 58), (16, 78, 104), (40, 126, 158), (120, 204, 226)), 0.34, 44, 0.12, 0.45)); c.into(P, br, 0.16, 2, 9000, shade_uv(lambda p, n: 0.40 + 0.30 * n.z + 0.12 * max(0, -n.y)), factor=0.4)
o = P.build(60); G.export(o, P.name); G.group_sheet([o], "statue", 62, (900, 1100), ((0, 24), (180, 24)), samples=20)
