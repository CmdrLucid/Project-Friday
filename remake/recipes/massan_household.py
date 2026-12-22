"""THINGS THAT WERE STILL MISSING IN THE HOUSES OF MASSAN (rooms 594 595 599).   python3 remake/tools/build_asset.py massan_household
Chest + Chest_Lid (entity type 18, sprite graphic $24): read on the sprite: front 15 wide with the lock, 12 deep, box 11 high, arched lid to 18; orange brown boards in grey iron edges.  Two files
in the same space, the lid turns about the back edge (0, 6, 11) (Blender axes), so that it can be opened later.   Vase (type 17, graphic $59): squat ochre pot, r 7.8, 16 high, wide dark mouth,
dashed line round the belly, grey foot with a ragged edge.   Spear_Single (wall of 594 / 599 and 595): 49 high, white blade, two red tufts like a bow, dark shaft with a light edge; stands on the
floor in front of the plane y = 0 like all wall pieces."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G, homeprops as HP
from gameprop import Paint, material
from homeprops import Piece, tau
from mathutils import Vector, Matrix
G.start(); V3 = Vector; objs = []
W, D, HB, RISE = 15.0, 12.0, 11.0, 6.6; hx, hy = W / 2, D / 2

def edge(P, a, b, r=0.62, m="silver"):   # iron strip with round edges
    a, b = V3(a), V3(b); P.tube([a, (a + b) / 2, b], r, P.m(m), 8, vlen=8)
def rivets(P, pts, n):
    for p in pts: P.blob(p, 0.42, "iron", tuple(0.55 if abs(q) > 0.5 else 1 for q in n), 8, 6)

def chest():
    P = Piece("Chest", 5); t = 1.1; dk = P.m("shade")
    for i in range(3):                    # boards
        a, b = 0.3 + (HB - 0.6) * i / 3 + 0.05, 0.3 + (HB - 0.6) * (i + 1) / 3 - 0.05
        for y in (-hy + 0.25, hy - 0.25 - t): P.board(-hx + 0.4, hx - 0.4, y, y + t, a, b, "orange", "x", 0.28)
        for x in (-hx + 0.25, hx - 0.25 - t): P.board(x, x + t, -hy + 0.5, hy - 0.5, a, b, "orange", "y", 0.28)
    P.box(-hx + 1.2, hx - 1.2, -hy + 1.2, hy - 1.2, 0.3, 1.0, 0.1, dk)
    for y in (-hy, hy):                   # iron: foot, rim, corner posts
        for z in (0.55, HB - 0.45): edge(P, (-hx, y, z), (hx, y, z))
        for x in (-hx, hx): edge(P, (x, y, 0.2), (x, y, HB), 0.78)
    for x in (-hx, hx):
        for z in (0.55, HB - 0.45): edge(P, (x, -hy, z), (x, hy, z))
        for y in (-hy, hy): P.blob((x, y, 0.62), 1.05, "silver", n=12, m=8)
    for x in (-3.6, 3.6): P.box(x - 0.75, x + 0.75, -hy - 0.12, -hy + 0.4, 0.4, HB - 0.4, 0.15, P.m("iron"), "z", 8); rivets(P, [(x, -hy - 0.15, z) for z in (2.6, 5.4, 8.2)], (0, 1, 0))
    P.box(-1.9, 1.9, -hy - 0.75, -hy + 0.3, HB - 4.9, HB - 0.5, 0.45, P.m("silver"), "z", 8)      # lock
    P.blob((0, -hy - 0.78, HB - 2.35), 0.62, "shade", (1, 0.35, 1), 12, 8); P.box(-0.3, 0.3, -hy - 0.95, -hy - 0.6, HB - 4.0, HB - 2.4, 0.08, dk, "z", 8)
    return P.done(sharp=45)
objs.append(chest())

def lid():
    P = Piece("Chest_Lid", 6); n = 6; arc = lambda a, r=0.0: (-(hy + r) * math.cos(a), HB + 0.15 + (RISE + r) * math.sin(a))   # a 0 (front) .. pi (back)
    g = P.rng
    for k in range(n):                    # arched boards, each with its own piece of wood
        a0, a1 = math.pi * k / n + 0.018, math.pi * (k + 1) / n - 0.018; o = g.uniform(0, 1); q = g.integers(0, 4) / 4; A = np.linspace(a0, a1, 5); s = P.m("orange"); X = hx - 0.35
        out = [arc(a, 0.12 - 0.14 * (abs(i - 2) == 2)) for i, a in enumerate(A)]; inn = [arc(a, -1.0) for a in A]
        P.grid([[V3((x, y, z)) for x in (-X, X)] for y, z in out], [[(q + 0.05 * i, o + x / 32) for x in (-X, X)] for i in range(5)], s); P.grid([[V3((x, y, z)) for x in (-X, X)] for y, z in inn], [[(q + 0.05 * i, o + x / 32) for x in (-X, X)] for i in range(5)], P.m("dark"), True)
        for i, fl in ((0, False), (4, True)): P.grid([[V3((x, *inn[i])) for x in (-X, X)], [V3((x, *out[i])) for x in (-X, X)]], [[(q, o), (q, o + W / 32)], [(q + .03, o), (q + .03, o + W / 32)]], s, fl)
    for sx in (-1, 1):                    # end boards under the arch, iron bands over them
        x = sx * (hx - 0.5); A = np.linspace(0, math.pi, 17); r1 = [arc(a, -0.3) for a in A]; m = P.m("orange")
        for d, f in ((0.0, sx > 0), (-sx * 0.9, sx < 0)):
            for i in range(16):
                p = [V3((x + d, 0, HB + 0.2)), V3((x + d, *r1[i])), V3((x + d, *r1[i + 1]))]; uv = [(0.1, 0.1)] + [(0.1 + c[0] / 32, 0.1 + (c[1] - HB) / 32) for c in (r1[i], r1[i + 1])]; P.face(p if (sx < 0) == (d == 0) else p[::-1], uv if (sx < 0) == (d == 0) else uv[::-1], m)
        P.tube([V3((sx * hx, *arc(a, 0.1))) for a in A], 0.80, P.m("silver"), 8, vlen=8); P.tube([V3((sx * hx, y, HB + 0.35)) for y in np.linspace(-hy, hy, 4)], 0.6, P.m("silver"), 8)
    for x in (-3.6, 3.6):
        P.grid([[V3((x + q, *arc(a, 0.38))) for q in (-0.75, 0.75)] for a in np.linspace(0, math.pi, 17)], [[(q, i / 8) for q in (0, .2)] for i in range(17)], P.m("iron"))
        for q, f in ((-0.75, True), (0.75, False)): P.grid([[V3((x + q, *arc(a, r))) for a in np.linspace(0, math.pi, 17)] for r in (0.0, 0.38)], [[(i / 8, r) for i in range(17)] for r in (0, .05)], P.m("iron"), f)
        rivets(P, [(x, *arc(a, 0.42)) for a in (0.35, 1.1, 1.9)], (0, 0.6, 0.6))
    for y in (-hy, hy): edge(P, (-hx, y, HB + 0.35), (hx, y, HB + 0.35))
    P.box(-1.3, 1.3, -hy - 0.95, -hy - 0.2, HB - 1.7, HB + 1.5, 0.35, P.m("silver"), "z", 8)      # hasp over the lock
    return P.done(sharp=50)
objs.append(lid())

def vase():
    out = [(4.6, 0.0), (5.6, 0.35), (6.7, 1.5), (7.5, 3.4), (7.8, 5.6), (7.5, 7.7), (6.6, 9.6), (5.2, 11.2), (4.25, 12.2), (4.05, 12.9), (4.5, 13.8), (5.1, 14.7), (5.35, 15.4)]
    lip = [(5.32, 15.9), (4.95, 16.1), (4.55, 15.9), (4.3, 15.2)]; ins = [(3.7, 13.6), (3.4, 12.8), (4.4, 10.6), (5.4, 8.5), (3.0, 6.0), (0.05, 5.8)]
    n = 512; v, u = np.mgrid[0:n, 0:n] / n; z = v * 16.5; p = Paint(16, 16, (206, 136, 58), 32, 0.06, 9); c = p.c[:n, :n]; a = tau * u; soft = lambda d, w=0.22: np.clip(0.5 - d / w, 0, 1)[..., None]
    base = np.array([206., 136., 58.]); sh = c / base
    def put(m, col): nonlocal_[0] = nonlocal_[0] * (1 - m) + np.array(col, float) * sh * m
    nonlocal_ = [c.copy()]; rag = 3.7 + 0.7 * np.abs((u * 16 % 1) * 2 - 1) + 0.35 * np.sin(5 * a) + 0.2 * np.sin(23 * a)
    put(soft(z - rag), (128, 124, 120)); put(soft(z - rag + 2.2), (84, 82, 84)); put(soft(np.abs(z - 9.3 - 0.15 * np.sin(4 * a)) - 0.55) * 0.55, (232, 172, 84))
    dash = np.where((u * 13 % 1) < 0.72, 0.0, 9.0) + np.abs(z - 6.9 - 0.45 * np.sign(np.sin(13 * tau * u * 0.5)) - 0.12 * np.sin(7 * a)) - 0.27; put(soft(dash, 0.18), (46, 26, 16))
    put(soft(np.abs(z - 11.3) - 0.35) * 0.7, (120, 66, 26)); put(soft(15.0 - z, 0.5) * 0.6, (236, 182, 96)); nonlocal_[0] *= (1 + 0.03 * np.sin(z * 10 + 0.6 * np.sin(3 * a)))[..., None]
    P = Piece("Vase", 4); s = P.custom(material("Vase_clay", nonlocal_[0], 0.5)); pr = [(0, 0)] + out + lip; P.lathe((0, 0, 0), pr, s, 48, [0.0] + [q[1] / 16.5 for q in out] + [0.965, 0.975, 0.985, 0.995]); P.lathe((0, 0, 0), [lip[-1]] + ins, P.m("shade"), 48); return P.done(sharp=60)
objs.append(vase())

def spear():
    P = Piece("Spear_Single", 12); H = 49.0; y = -1.7
    P.tube([V3((0.12 * math.sin(z / 7), y, z)) for z in np.linspace(0.1, H - 9.6, 10)], 0.68, P.m("dark"), 10, vlen=32); P.tube([V3((0.12 * math.sin(z / 7) - 0.42, y - 0.36, z)) for z in np.linspace(0.4, H - 10, 10)], 0.30, P.m("tan"), 7, vlen=32)
    P.lathe((0, y, H - 11.2), [(0.75, 0), (1.15, 0.3), (1.15, 2.2), (0.7, 2.8)], P.m("iron"), 14); rows = []; zt = H - 8.6
    for z, w, t in ((0, 0.6, 0.5), (1.0, 1.55, 0.46), (2.6, 1.85, 0.46), (4.8, 1.35, 0.38), (7.0, 0.62, 0.24), (8.6, 0.05, 0.04)): rows.append([V3((w * a, y + t * b, zt + z)) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1), (1, 0))])
    P.grid(rows, [[(j / 4, i / 6) for j in range(5)] for i in range(6)], P.m("silver"))
    for sx in (-1, 1):                    # the two tufts of red hair, like a bow under the blade
        for k in range(16):
            q = (k + 0.5) / 16; f = 0.8 * math.sin(k * 2.4); e = V3((sx * (1.9 + 1.0 * q), y - 0.4 + f, H - 10.4 - 3.6 * (1 - q) - 0.6)); P.tube([V3((sx * 0.5, y - 0.2, H - 10.0)), V3((sx * (1.4 + 0.7 * q), y - 0.3 + f * 0.7, H - 9.5 - 0.8 * (1 - q))), e], [0.42, 0.46, 0.12], P.m("red"), 6)
    P.tube([V3((1.0 * math.cos(a), y + 1.0 * math.sin(a), H - 9.9)) for a in np.linspace(0, tau, 15)[:-1]], 0.35, P.m("rope"), 6, closed=True); return P.done(sharp=40)
objs.append(spear())
def bar():      # shop: the board with two loops that holds the crossed spears against the wall
    P = Piece("Spear_Bar", 21); P.board(-8.0, 8.0, -3.0, -1.9, 0.0, 2.2, "orange", "x", 0.35)
    for x in (-4.0, 4.0): P.tube([V3((x + 1.5 * math.cos(a), -2.2 + 1.9 * math.sin(a), 1.1 + 0.25 * math.cos(2 * a))) for a in np.linspace(0, tau, 19)[:-1]], 0.36, P.m("rope"), 7, closed=True)
    for x in (-7.0, 7.0): P.tube([V3((x, 0, 1.1)), V3((x, -3.3, 1.1))], 0.55, P.m("iron"), 8)
    return P.done(sharp=45)
objs.append(bar())
def short():    # inn upstairs: one spear of the kind of the pair (massan_deco.py), light shaft, orange red tuft
    P = Piece("Spear_Short", 22); H = 35.0; y = -1.4; P.tube([V3((0, y, z)) for z in np.linspace(0.1, H - 9, 7)], 0.62, P.m("tan"), 10, vlen=32); zt = H - 9.2
    P.lathe((0, y, zt - 0.6), [(0.6, 0), (0.95, 0.2), (0.95, 1.6), (0.7, 2.0)], P.m("iron"), 12)
    rows = [[V3((w * a, y + t * b, zt + 1.2 + z)) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1), (1, 0))] for z, w, t in ((0, 0.55, 0.45), (0.8, 1.35, 0.42), (2.2, 1.7, 0.42), (4.6, 1.25, 0.36), (7.0, 0.6, 0.24), (8.0, 0.05, 0.04))]; P.grid(rows, [[(j / 4, i / 6) for j in range(5)] for i in range(6)], P.m("silver"))
    for k in range(16):
        a = tau * k / 16; r = 1.0 + 0.5 * P.rng.random(); l = P.rng.uniform(3.2, 5.0); P.tube([V3((0.75 * math.cos(a), y + 0.75 * math.sin(a), zt - 0.3)), V3((r * math.cos(a), y + min(1.2, r * math.sin(a)), zt - 1.6)), V3((r * 0.9 * math.cos(a), y + min(1.2, r * 0.9 * math.sin(a)), zt - l))], [0.36, 0.42, 0.12], P.m("red" if k % 3 else "ropeorange"), 6)
    return P.done(sharp=35)
objs.append(short())
objs.append(HP.plank_block("Angel_Stage", 48, 16, 16, "x", 6, 2, seed=64, over=0.0).done())      # church: raised boards in the recess under the angel
# picture: the lid sits on its box
bx = objs[0]; import bpy
bpy.ops.object.select_all(action="DESELECT"); objs[1].select_set(True); bx.select_set(True); bpy.context.view_layer.objects.active = bx; bpy.ops.object.join()
G.group_sheet([bx] + objs[2:], "gruppe", 90, (1500, 800), ((0, 30), (60, 22)), gap=8)
