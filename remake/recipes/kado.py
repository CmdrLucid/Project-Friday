"""THE WEAPONS ON KADO'S WALL (room 477, 2026-12-26).   python3 remake/tools/build_asset.py kado
Sword_Rack = four slim swords lying across two leather straps, golden hilts to the left; Shield_Gem = brown shield with a grey steel rim, its foot drawn out to the point, a blue stone in the middle.
Read on the ROM picture of the room (17 x 26 and 13 x 19 units on the wall).  Wall = plane y = 0, piece in front (-y), z 0 = lowest point, as in wall_things.py."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G
from gameprop import Paint, material
from homeprops import Piece, tau
from wallkit import disc, slab
from mathutils import Vector as V3
G.start(); G.SMALL = True; objs = []; _m = {}
def plain(P, name, c, rough=0.5, metal=0.0, grain=0.08, seed=1):
    if name not in _m: _m[name] = material(name, Paint(4, 4, c, 32, grain, seed).c, rough, metal)
    return P.names.index(name) if name in P.names else P.custom(_m[name])
gold = lambda P: plain(P, "w_gold", (224, 176, 58), 0.32, 0.35, 0.06, 6)
steel = lambda P: plain(P, "w_steel", (196, 200, 206), 0.28, 0.4, 0.05, 7)
iron = lambda P: plain(P, "w_iron", (70, 72, 78), 0.45, 0.35, 0.10, 4)
def swords():
    P = Piece("Sword_Rack", 31); g, s = gold(P), steel(P)
    for x in (-6.2, 6.6): P.board(x - 0.9, x + 0.9, -0.7, 0, 0.0, 28.0, "orange", "z", 0.4)
    for k in range(4):
        z = 3.4 + 7.0 * k; y = -1.6
        rows = [[V3((x, y + b * t, z + a * w)) for a, b in ((1, 0), (0, -1), (-1, 0), (0, 1), (1, 0))] for x, w, t in ((-4.6, 1.0, 0.34), (5.5, 0.95, 0.32), (8.6, 0.72, 0.26), (10.6, 0.03, 0.03))]
        P.grid(rows, [[(i * .3, j * .25) for i in range(5)] for j in range(4)], s)
        P.tube([V3((-5.0, y - 0.1, z - 2.3)), V3((-4.7, y - 0.25, z)), V3((-5.0, y - 0.1, z + 2.3))], [0.42, 0.62, 0.42], g, 9)
        P.tube([V3((-9.2, y, z)), V3((-5.0, y, z))], 0.52, P.m("dark"), 9); P.blob((-9.6, y, z), 0.85, g, n=11, m=8)
        for x in (-6.2, 6.6): P.tube([V3((x, y + 1.0, z - 1.5)), V3((x, y - 0.75, z - 1.25)), V3((x, y - 0.75, z + 0.2))], 0.32, iron(P), 7)
    objs.append(P.done(sharp=40))
def shield():
    P = Piece("Shield_Gem", 33); wood = P.custom(material("shield_brown", G.wood_paint(12, 18, (150, 82, 30)).c if hasattr(G, "wood_paint") else Paint(12, 18, (148, 80, 30), 16, 0.14, 5).c, 0.7))
    edge = [(-6.0, 17.6), (-6.3, 9.5), (-4.4, 4.0), (0, 0.0), (4.4, 4.0), (6.3, 9.5), (6.0, 17.6), (2.6, 18.4), (0, 19.2), (-2.6, 18.4)]
    slab(P, edge[::-1], 1.4, 1.2, wood, -0.6, centre=(0, 10.5))
    ring = [V3((x, -1.7, z)) for x, z in edge]; loop = []
    for a, b in zip(ring, ring[1:] + ring[:1]): loop += [a.lerp(b, t) for t in (0, .5)]
    P.tube(loop, 0.95, steel(P), 9, closed=True); disc(P, 0, 10.4, [(2.7, 1.8), (2.6, 2.9), (1.9, 3.3), (1.7, 3.0)], steel(P), 20); disc(P, 0, 10.4, [(1.8, 2.6), (1.5, 3.5), (0.9, 4.0), (0.02, 4.15)], plain(P, "w_sapphire", (24, 58, 214), 0.12, 0, 0.06, 12), 14)
    for x, z in ((-4.6, 15.8), (4.6, 15.8), (0, 2.6)): P.blob((x, -2.0, z), 0.55, iron(P), n=8, m=6)
    objs.append(P.done(sharp=40))
def spears():          # two of them in brackets, the rest of the rack is cut off in the drawing
    P = Piece("Spear_Pair", 35); s = steel(P); P.board(-9.0, 9.0, -1.9, 0, 21.0, 25.6, "orange", "x", 0.7); P.board(-9.0, 9.0, -1.9, 0, 7.0, 10.4, "orange", "x", 0.6)
    for x in (-4.3, 4.3):
        P.tube([V3((x, -3.0, z)) for z in np.linspace(0.2, 47, 6)], 0.85, P.m("orange"), 10, vlen=32)
        for z in (23.3, 8.7): P.tube([V3((x + 1.55 * math.cos(a), -2.6 + 1.5 * math.sin(a), z)) for a in np.linspace(0, tau, 13)[:-1]], 0.42, P.m("rope"), 7, closed=True)
        P.lathe((x, -3.0, 45.8), [(0.9, 0), (1.25, 0.3), (1.2, 1.8), (0.8, 2.4)], iron(P), 12)
        P.grid([[V3((x + w * a, -3.0 + t * b, 47.6 + z)) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1), (1, 0))] for z, w, t in ((0, 0.7, 0.6), (1.2, 1.9, 0.6), (3.0, 2.15, 0.6), (5.6, 1.6, 0.5), (8.0, 0.8, 0.3), (9.8, 0.05, 0.04))][::-1], [[(i * .3, j * .2) for i in range(5)] for j in range(6)], s)
    objs.append(P.done(sharp=35))
def magic():           # the Magic Sword as he holds it up: standing on its point, red blade with a bright edge (SwordPalSwaps of the original), golden guard, red stone
    P = Piece("Magic_Sword", 37); g = gold(P); red = plain(P, "blade_red", (190, 24, 18), 0.25, 0.3, 0.06, 21); edge = plain(P, "blade_edge", (244, 116, 70), 0.22, 0.25, 0.05, 22); H = 21.0
    R = ((0.05, 0.03, 0.02), (2.6, 1.15, 0.30), (6.0, 1.45, 0.40), (H - 0.6, 1.75, 0.50))      # height, half width, half thickness
    for sg in (-1, 1):
        for sx in (-1, 1):
            for name, u0, u1 in ((red, 0.0, 0.62), (edge, 0.62, 1.0)):
                rows = [[V3((sx * w * u, sg * t * (1 - u), z)) for u in ((u0, u1) if sx * sg < 0 else (u1, u0))] for z, w, t in R]; P.grid(rows, [[(k * .3, j * .25) for k in (0, 1)] for j in range(4)], name)
    P.tube([V3((x, 0, H + 0.9 * (abs(x) / 5.2) ** 2 * 1.6)) for x in (-5.2, -3.4, 0, 3.4, 5.2)], [0.62, 0.72, 1.05, 0.72, 0.62], g, 11)
    for x in (-5.4, 5.4): P.blob((x, 0, H + 1.7), 0.95, g, n=12, m=8)
    P.tube([V3((0, 0, H + 0.6)), V3((0, 0, H + 6.6))], 0.72, P.m("dark"), 11)
    for k in range(5): P.tube([V3((0.80 * math.cos(a), 0.80 * math.sin(a), H + 1.6 + k * 1.05 + 0.10 * a / tau)) for a in np.linspace(0, tau, 13)[:-1]], 0.17, g, 6, closed=True)
    P.blob((0, 0, H + 7.5), 1.25, g, n=14, m=9)
    for sg in (-1, 1): P.blob((0, sg * 0.95, H + 0.2), 0.75, plain(P, "w_ruby", (206, 22, 18), 0.12, 0, 0.08, 12), n=12, m=8)
    objs.append(P.done(sharp=40))
def step_stone():      # flat grey stone let into the ground before the hut (442), 15 wide, top 1.6 above the lawn
    P = Piece("Step_Stone", 39); g = P.custom(material("step_grey", Paint(16, 16, (150, 150, 146), 16, 0.16, 8).c, 0.92)); r = np.random.default_rng(5); n = 22; ring = lambda k, z, w: [V3(((k + w[i]) * math.cos(tau * i / n) * (1 / max(abs(math.cos(tau * i / n)), abs(math.sin(tau * i / n)))) ** 0.72, (k + w[i]) * math.sin(tau * i / n) * (1 / max(abs(math.cos(tau * i / n)), abs(math.sin(tau * i / n)))) ** 0.72, z)) for i in range(n)]
    w = r.uniform(-0.28, 0.28, n); rows = [ring(7.3, -2.0, w), ring(7.2, 0.7, w), ring(6.6, 1.45, w), ring(5.2, 1.65, w * .5), ring(0.05, 1.6, w * 0)]; P.grid([q + [q[0]] for q in rows], [[(i / n * 3, j * .4) for i in range(n + 1)] for j in range(5)], g); objs.append(P.done(sharp=50))
swords(); shield(); spears(); magic(); step_stone()
for o in objs: G.export(o, o.name)
G.group_sheet(objs, "kado", 60, (1500, 900), ((0, 12),), samples=20, gap=8)
