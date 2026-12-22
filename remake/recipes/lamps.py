"""THINGS THAT BURN: standing fires, wall lamps, candles.   python3 remake/tools/build_asset.py lamps   (user 2026-12-22: small objects still missing in 3D, cut out for the room editor already;
torches must give light wherever they are placed -> every model carries its flames as marks, gameprop.export / remake/godot/lamp.gd).
Read on the cut-out sprites (roomkit/elements.json, castle.json pictures ...): a round thing drawn w pixels wide has the radius w / 2.83, a wall piece is as wide as drawn.
Brazier (room 51, measured outline furniture.BRAZIER_*, claws as approved 2026-11-10), Brazier_Tall (59), Fire_Chalice (656), Fire_Cup (28), Cauldron (28);
wall, in front of the plane y = 0, z 0 = lowest point: Lamp_Jewel (59), Wall_Candles, Wall_Lantern, Candelabra;  Candle_Dish = the candle of the falls, stands anywhere."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G, homeprops as HP, furniture as F
from gameprop import Paint, material
from homeprops import Piece, tau
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; V3 = Vector; objs = []; _m = {}
def plain(P, name, c, rough=0.5, metal=0.0, grain=0.08, seed=1, glow=None):
    if name not in _m:
        _m[name] = m = material(name, Paint(4, 4, c, 32, grain, seed).c, rough, metal)
        if glow: b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = tuple(q / 255 for q in glow[0]) + (1,); b.inputs["Emission Strength"].default_value = glow[1]
    return P.names.index(name) if name in P.names else P.custom(_m[name])
iron = lambda P: plain(P, "lamp_iron", (84, 86, 92), 0.42, 0.35, 0.10, 4)
dark = lambda P: plain(P, "lamp_dark", (44, 44, 50), 0.5, 0.3, 0.10, 5)
gold = lambda P: plain(P, "lamp_gold", (206, 160, 58), 0.34, 0.35, 0.07, 6)
brass = lambda P: plain(P, "lamp_brass", (198, 184, 78), 0.34, 0.35, 0.08, 16)      # the stands and the jewel lamp of the castle are a paler, greener gold than the candlesticks
silver = lambda P: plain(P, "lamp_silver", (184, 186, 210), 0.28, 0.35, 0.05, 7)
olive = lambda P: plain(P, "lamp_olive", (104, 106, 52), 0.5, 0.3, 0.12, 8)
wax = lambda P: plain(P, "lamp_wax", (240, 234, 218), 0.55, 0, 0.03, 9)
soot = lambda P: plain(P, "lamp_soot", (30, 24, 24), 0.95, 0, 0.2, 10)
coal = lambda P: plain(P, "lamp_coal", (120, 34, 12), 0.95, 0, 0.45, 11, ((255, 52, 6), 0.55))
def finish(P, marks, sharp=40): o = P.build(sharp); G.export(o, P.name, marks); objs.append(o)
def bowl_in(P, z, r, deep, rim=0.5):      # sooty inside of a fire bowl with glowing coals
    P.lathe((0, 0, 0), [(r, z), (r * 0.93, z - deep * 0.45), (r * 0.72, z - deep * 0.85), (0.02, z - deep)], soot(P), 28)
    for i in range(9):
        a = tau * i / 9 + 0.3 * math.sin(i * 5); q = r * (0.42 if i % 3 else 0.12); P.blob((q * math.cos(a), q * math.sin(a), z - deep * 0.78), r * 0.24, coal(P), (1, 1, 0.75), 8, 5, 0.15)
def candle(P, x, y, z, h, r=0.75):
    P.lathe((x, y, z), [(r * 1.02, 0), (r, h * 0.5), (r * 0.97, h - 0.35), (r * 0.80, h), (r * 0.4, h - 0.25), (0.02, h - 0.3)], wax(P), 14, wob=lambda a, q: 0.05 * math.sin(3 * a + q)); P.tube([V3((x, y, z + h - 0.35)), V3((x + 0.05, y, z + h + 0.55))], 0.11, soot(P), 6)
    P.tube([V3((x + r * 0.85, y - r * 0.4, z + h - 0.4)), V3((x + r * 1.0, y - r * 0.5, z + h - 1.3)), V3((x + r * 0.95, y - r * 0.45, z + h - 2.0))], [0.16, 0.24, 0.2], wax(P), 6)
    return ("Candle", (x, y, z + h + 0.35), 2.9)

def brazier(name, stem):
    P = Piece(name, 3); Z = 10.0 + stem
    P.lathe((0, 0, 0), [(8.6, 0), (9.2, 0.35), (9.2, 1.1), (8.7, 1.5)], brass(P), 40); P.lathe((0, 0, 0), [(8.7, 1.5), (7.3, 3.0), (6.5, 4.2), (6.1, 5.2)], iron(P), 40)
    P.lathe((0, 0, 0), [(6.1, 5.2), (6.35, 5.6), (6.1, 6.1), (4.6, 7.4), (3.5, 8.7), (2.7, 10.0), (2.4, 11.0), (2.4, Z - 0.6), (3.1, Z), (3.6, Z + 0.6), (3.4, Z + 1.3), (3.0, Z + 1.7), (4.3, Z + 2.8), (5.6, Z + 4.4), (5.95, Z + 6.0), (5.6, Z + 7.6), (4.5, Z + 9.0), (3.9, Z + 9.9), (4.3, Z + 10.6), (4.1, Z + 11.4)], brass(P), 36)
    if stem > 8:                          # rings on the long stem
        for z in np.linspace(Z - stem + 6, Z - 5, 3): P.lathe((0, 0, z), [(2.4, -0.9), (3.0, -0.4), (3.0, 0.4), (2.4, 0.9)], brass(P), 28)
    P.lathe((0, 0, 0), [(4.1, Z + 11.4), (4.3, Z + 13.5), (5.0, Z + 15.2), (5.9, Z + 16.9), (6.4, Z + 18.0), (6.1, Z + 18.4), (5.5, Z + 18.2)], iron(P), 36); rim = Z + 18.2; bowl_in(P, rim, 5.5, 2.8)
    for k in range(4):                    # the crown: four equal claws, nearly straight, only the end hooks outwards
        a = tau * k / 4; out = V3((math.cos(a), math.sin(a), 0)); pts = [out * 5.0 + V3((0, 0, rim - 3.0)), out * 5.65 + V3((0, 0, rim - 1.6)), out * 6.05 + V3((0, 0, rim - 0.4))]; p = pts[-1]; n = 11; L = 8.6
        for i in range(1, n + 1):
            t = i / n; lean = math.radians(20 + 72 * max(0, (t - 0.55) / 0.45) ** 1.1); p = p + (out * math.sin(lean) + V3((0, 0, math.cos(lean)))) * L / n; pts.append(p)
        P.tube(pts, [0.9, 1.25, 1.35] + [1.32 * (1 - max(0, (i / n - 0.45) / 0.55) ** 2.2 * 0.88) for i in range(1, n + 1)], iron(P), 9)
    finish(P, [("Fire", (0, 0, rim - 0.8), 11.0)])

def chalice():
    P = Piece("Fire_Chalice", 5); w = P.m("dark"); o = P.m("orange")
    P.lathe((0, 0, 0), [(10.2, 0), (10.65, 0.4), (10.65, 1.3), (10.2, 1.7)], o, 40); P.lathe((0, 0, 0), [(10.2, 5.2), (10.45, 5.5), (10.3, 6.3), (9.7, 6.6)], o, 40)
    for z0, z1, r0, r1, n, sh in ((1.6, 5.3, 10.1, 9.9, 18, 0.0), (6.5, 10.2, 9.55, 9.1, 18, 0.5)):      # two tiers of short boards
        for k in range(n):
            a = tau * (k + sh) / n; d = tau / n * 0.46; rows = [[V3((r * math.cos(a + d * q), r * math.sin(a + d * q), z)) for q, r in ((-1, R - 0.35), (-0.7, R), (0, R + 0.08), (0.7, R), (1, R - 0.35))] for z, R in ((z0, r0), ((z0 + z1) / 2, (r0 + r1) / 2 + 0.12), (z1, r1))]
            P.grid(rows, [[(k * 0.13 % 0.8 + 0.04 * j, z / 16) for j in range(5)] for z in (z0, (z0 + z1) / 2, z1)], w)
        P.lathe((0, 0, 0), [(r0 - 0.35, z0), (r1 - 0.35, z1)], P.m("shade"), 36)
    P.lathe((0, 0, 0), [(9.0, 10.0), (9.3, 10.4), (9.3, 11.0), (8.6, 11.4), (7.6, 11.5)], silver(P), 40)
    z = np.linspace(11.3, 21.0, 9); R = [8.0 - 3.9 * math.sin((q - 11.3) / 9.7 * math.pi / 2) ** 0.8 for q in z]
    for k in range(12):                   # the staves of the waist
        a = tau * k / 12; d = tau / 12 * 0.47; rows = [[V3(((r - c) * math.cos(a + d * q), (r - c) * math.sin(a + d * q), h)) for q, c in ((-1, 0.45), (-0.72, 0.05), (0, -0.08), (0.72, 0.05), (1, 0.45))] for h, r in zip(z, R)]
        P.grid(rows, [[(k * 0.21 % 0.8 + 0.04 * j, h / 16) for j in range(5)] for h in z], w if k % 2 else o)
    P.lathe((0, 0, 0), [(r - 0.4, h) for h, r in zip(z, R)], P.m("shade"), 36)
    P.lathe((0, 0, 0), [(3.6, 20.6), (4.7, 20.9), (4.95, 21.5), (4.6, 22.2), (3.9, 22.5), (4.3, 23.0), (4.6, 23.6), (4.2, 24.2)], silver(P), 36)
    P.lathe((0, 0, 0), [(3.9, 24.0), (5.4, 25.2), (7.4, 26.9), (9.0, 28.9), (9.75, 30.6), (9.75, 31.2), (9.3, 31.5), (8.9, 31.2)], dark(P), 40); bowl_in(P, 31.2, 8.9, 4.6); finish(P, [("Fire", (0, 0, 27.6), 15.0)])

def cup():
    P = Piece("Fire_Cup", 7); s = silver(P)
    P.lathe((0, 0, 0), [(5.8, 0), (6.25, 0.35), (6.2, 1.2), (5.4, 1.8), (3.4, 2.5), (2.0, 3.4), (1.6, 4.6), (2.0, 5.4), (2.5, 5.8), (2.2, 6.4), (2.9, 7.1), (4.2, 8.6), (4.9, 10.6), (5.0, 12.6), (4.75, 14.4), (5.1, 15.4), (5.4, 15.9), (5.1, 16.2), (4.6, 15.9)], s, 36); bowl_in(P, 15.9, 4.6, 3.0)
    for z in (11.0, 13.2): P.lathe((0, 0, z), [(4.8, -0.4), (5.3, 0), (4.8, 0.4)], dark(P), 36)
    for k in range(6):                    # ribs like the staves of a cage round the cup
        a = tau * (k + 0.5) / 6; o = V3((math.cos(a), math.sin(a), 0)); P.tube([o * r + V3((0, 0, z)) for r, z in ((2.2, 6.2), (4.2, 6.9), (5.9, 8.6), (6.8, 11.0), (6.9, 13.4), (6.3, 15.4), (5.5, 16.3), (5.7, 17.4))], [0.5, 0.62, 0.7, 0.72, 0.7, 0.62, 0.5, 0.2], s, 8)
    finish(P, [("Fire", (0, 0, 14.4), 9.5)])

def cauldron():
    P = Piece("Cauldron", 9); o = olive(P)
    P.lathe((0, 0, 0), [(0.02, 1.4), (4.0, 1.6), (6.6, 3.0), (8.2, 5.4), (8.6, 7.8), (8.0, 10.2), (6.9, 11.8), (6.4, 12.6), (7.0, 13.4), (7.7, 14.0), (7.6, 14.6), (6.9, 14.8), (6.2, 14.3)], o, 40, wob=lambda a, z: 0.012 * math.sin(4 * a + z)); bowl_in(P, 14.3, 6.2, 3.6)
    for z, r in ((5.0, 8.05), (9.6, 8.35)): P.lathe((0, 0, z), [(r, -0.35), (r + 0.4, 0), (r, 0.35)], o, 40)
    for k in range(4):                    # four feet: a horn that swings out and down, with a spur pointing up
        a = tau * (k + 0.5) / 4; q = V3((math.cos(a), math.sin(a), 0)); pt = lambda r, z: q * r + V3((0, 0, z))
        P.tube([pt(6.8, 7.4), pt(8.6, 7.0), pt(10.0, 5.6), pt(10.5, 3.6), pt(10.7, 1.6), pt(11.7, 0.32)], [1.9, 1.8, 1.45, 1.1, 0.8, 0.28], o, 10); P.tube([pt(9.2, 6.2), pt(10.6, 7.0), pt(11.0, 8.6), pt(10.7, 9.8)], [1.2, 0.95, 0.6, 0.12], o, 9)
    finish(P, [("Fire", (0, 0, 12.2), 13.0)])

def lamp_jewel():
    P = Piece("Lamp_Jewel", 11); g = brass(P); tilt = Matrix.Rotation(math.radians(90), 3, "X"); C = V3((0, -0.2, 12.0)); T = lambda v: C + tilt @ V3(v)
    P.lathe((0, 0, 0), [(0.02, 0.0), (5.0, 0.1), (5.3, 0.6), (4.9, 1.2), (4.2, 1.5)], g, 32, M=Matrix.Translation(C) @ tilt.to_4x4())
    for k in range(10):                   # petals round the rim
        a = tau * (k + 0.5) / 10; P.blob(T((5.0 * math.cos(a), 5.0 * math.sin(a), 0.8)), 1.15, g, (1, 0.75, 1), 10, 7)
    P.lathe((0, 0, 0), [(4.2, 1.5), (4.0, 2.1), (3.5, 2.3), (3.2, 1.9)], g, 32, M=Matrix.Translation(C) @ tilt.to_4x4())
    j = plain(P, "lamp_jewel", (196, 22, 26), 0.12, 0, 0.12, 12, ((255, 30, 24), 1.3)); P.lathe((0, 0, 0), [(3.3, 1.7), (3.1, 2.6), (2.4, 3.6), (1.3, 4.2), (0.02, 4.4)], j, 12, M=Matrix.Translation(C) @ tilt.to_4x4())
    P.tube([V3((0, -0.9, 7.6)), V3((0, -1.3, 5.0)), V3((0, -1.0, 2.2)), V3((0, -0.8, 0.5))], [1.5, 1.15, 0.95, 0.35], g, 12); P.blob((0, -1.15, 3.9), 1.35, g, (1, 0.9, 0.5), 12, 8); finish(P, [("Jewel", (0, -5.0, 12.0), 5.0)], 55)

def wall_candles():
    P = Piece("Wall_Candles", 13); g = gold(P); d = dark(P); marks = []
    P.box(-1.3, 1.3, -0.7, 0, 0.0, 8.0, 0.35, d); P.tube([V3((0, -0.5, 1.4)), V3((0, -2.4, 1.6)), V3((0, -3.6, 3.0)), V3((0, -3.8, 4.8))], [0.7, 0.62, 0.6, 0.6], d, 9)
    P.tube([V3((x, -3.8, 5.0 + 0.045 * x * x)) for x in np.linspace(-4.2, 4.2, 9)], 0.52, g, 9)
    for x, h in ((-4.2, 5.4), (4.2, 6.4)): P.lathe((x, -3.8, 5.5), [(0.4, 0), (1.5, 0.35), (1.75, 0.8), (1.45, 0.85), (0.02, 0.6)], g, 18); marks.append(candle(P, x, -3.8, 6.1, h))
    finish(P, marks)

def lantern():
    P = Piece("Wall_Lantern", 15); i = iron(P); d = dark(P); y = -5.6; hexa = lambda r, z, off=0.0: [V3((r * math.cos(tau * (k + off) / 6), y + r * math.sin(tau * (k + off) / 6), z)) for k in range(7)]
    uv = lambda n: [[(k / 6, j / max(1, n - 1)) for k in range(7)] for j in range(n)]
    rows = [hexa(*q) for q in ((0.4, 0), (1.0, 0.5), (0.9, 1.0), (3.4, 1.9), (4.1, 2.3), (4.1, 3.1), (3.7, 3.3))]; P.grid(rows, uv(7), i)
    glass = plain(P, "lamp_glass", (255, 214, 96), 0.25, 0, 0.05, 14, ((255, 176, 62), 2.4)); P.grid([hexa(3.15, 3.2), hexa(3.15, 11.4)], uv(2), glass)
    for k in range(6): a = tau * k / 6; p = V3((3.55 * math.cos(a), y + 3.55 * math.sin(a), 0)); P.tube([p + V3((0, 0, 3.0)), p + V3((0, 0, 11.6))], 0.36, i, 7)
    for z in (5.4, 9.3): P.tube(hexa(3.42, z)[:6], 0.2, i, 6, closed=True)
    P.grid([hexa(*q) for q in ((3.6, 11.3), (4.9, 11.5), (4.9, 12.1), (3.5, 13.6), (1.5, 14.9), (1.1, 15.3), (1.2, 15.9), (0.1, 16.3))], uv(8), i)
    P.tube([V3((0, y + 1.0 * math.sin(a), 17.0 + 1.0 * math.cos(a))) for a in np.linspace(0, tau, 13)[:-1]], 0.24, d, 6, closed=True)
    P.box(-1.0, 1.0, -0.6, 0, 12.6, 20.0, 0.3, d); P.tube([V3((0, -0.4, 14.0)), V3((0, -2.4, 17.2)), V3((0, -4.4, 18.5)), V3((0, y - 0.2, 18.2)), V3((0, y - 0.7, 17.6))], [0.5, 0.5, 0.46, 0.4, 0.25], d, 8); finish(P, [("Lantern", (0, y, 7.4), 7.0)], 30)

def candelabra():
    P = Piece("Candelabra", 17); g = gold(P); marks = []; y = -4.6
    P.lathe((0, 0, 0), [(0.02, 0), (1.9, 0.15), (2.3, 0.7), (1.8, 1.2)], g, 24, M=Matrix.Translation((0, 0, 7.4)) @ Matrix.Rotation(math.radians(90), 4, "X"))
    P.tube([V3((0, -1.0, 7.4)), V3((0, -2.8, 6.8)), V3((0, y, 7.2))], [0.85, 0.7, 0.8], g, 9)
    P.lathe((0, y, 0), [(0.02, 0.3), (0.7, 0.8), (0.55, 1.6), (1.3, 2.4), (1.0, 3.2), (2.6, 4.4), (3.6, 5.8), (3.8, 6.9), (3.3, 7.3), (1.4, 7.5), (0.9, 8.6), (1.2, 9.4)], g, 28)
    for sx in (-1, 1): P.tube([V3((sx * a, y, b)) for a, b in ((0.3, 9.0), (2.0, 8.5), (3.8, 8.7), (5.0, 9.7), (5.2, 10.8))], [0.75, 0.62, 0.58, 0.55, 0.6], g, 9); P.blob((sx * 3.0, y, 9.3), 0.6, g, n=10, m=7)
    for x, z in ((-5.2, 10.8), (0, 10.0), (5.2, 10.8)):
        P.lathe((x, y, z - 0.6), [(0.6, 0), (1.5, 0.5), (1.8, 1.1), (1.5, 1.15), (0.02, 0.9)], g, 18); marks.append(candle(P, x, y, z + 0.2, 9.6 if x else 11.4, 0.8))
    finish(P, marks)

def dish():
    P = Piece("Candle_Dish", 19); n = 128; v, u = np.mgrid[0:n, 0:n] / n; c = Paint(4, 4, (78, 176, 104), 32, 0.05, 3).c[:n, :n]; w = np.clip(0.5 + 3 * (np.sin(v * tau * 3 + 0.7 * np.sin(u * tau * 7)) - 0.35), 0, 1)[..., None]; c = c * (1 - w * 0.8) + np.array([232., 240., 226.]) * w * 0.8
    s = P.custom(material("lamp_glaze", c, 0.18)); P.lathe((0, 0, 0), [(0.02, 0), (3.2, 0.0), (3.9, 0.4), (4.9, 1.7), (5.2, 2.5), (4.9, 2.8), (4.4, 2.3), (3.4, 1.1), (1.9, 0.9), (0.02, 0.9)], s, 32)
    P.tube([V3((6.5 + 1.75 * math.cos(a), 0, 2.3 + 1.5 * math.sin(a))) for a in np.linspace(0, tau, 17)[:-1]], 0.5, s, 9, closed=True)
    y = plain(P, "lamp_wax_yellow", (250, 220, 96), 0.5, 0, 0.03, 15, ((255, 190, 60), 0.25)); P.lathe((0, 0, 0.8), [(2.3, 0), (1.9, 0.5), (1.55, 1.0), (1.5, 6.0), (1.45, 8.6), (1.15, 9.2), (0.6, 8.9), (0.02, 8.8)], y, 18, wob=lambda a, z: 0.05 * math.sin(3 * a + z)); P.tube([V3((0, 0, 9.5)), V3((0.06, 0, 10.6))], 0.13, soot(P), 6); finish(P, [("Candle", (0, 0, 10.3), 3.4)])

brazier("Brazier", 4.0); brazier("Brazier_Tall", 28.0); chalice(); cup(); cauldron(); lamp_jewel(); wall_candles(); lantern(); candelabra(); dish()
G.group_sheet(objs, "leuchten", 210, (1800, 1000), ((0, 30), (60, 24)), samples=16, gap=9, rows=2)
