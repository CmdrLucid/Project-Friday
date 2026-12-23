"""WINDOWS, DOORS, HOLES IN WALLS from the room editor's wall pictures.   python3 remake/tools/build_asset.py wall_openings [ONLY=Name WIDE=80]
They hang in front of the wall like every wall piece (plane y = 0, z 0 = lowest point), so they fit any wall without a hole in it: a raised frame, the glass or the dark set back in it."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G, homeprops as HP
from gameprop import Paint, material, wood as wood_map
from homeprops import Piece, tau
from joinery import plain, own, use, iron, gold, brass, steel, olive, olive_dark
from wallkit import sweep, arch_path, fill, slab, disc
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; objs = []; V3 = Vector; ONLY = os.environ.get("ONLY", "")
def done(P, sharp=42): o = P.build(sharp); G.export(o, P.name); objs.append(o)
def shine(m, c, k): b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = tuple(q / 255 for q in c) + (1,); b.inputs["Emission Strength"].default_value = k; return m
def glass(P, name, c, light=(236, 244, 250), k=0.22, stripes=((0.55, 0.07), (0.78, 0.03), (1.25, 0.09), (1.5, 0.03))):
    def make():
        n = 128; v, u = np.mgrid[0:n, 0:n] / n; col = np.array(c, float) * (0.86 + 0.28 * v)[..., None]; d = u + v
        for a, w in stripes: m = np.clip((w - np.abs(d - a)) * 40, 0, 1)[..., None] * 0.62; col = col * (1 - m) + np.array(light, float) * m
        return shine(material(name, col, 0.08), c, k)
    return own(P, name, make)
def stone(P, name="frame_stone", c=(150, 150, 118)): return plain(P, name, c, 0.85, 0, 0.12, 5, size=8)
def black(P): return plain(P, "hole_dark", (16, 15, 17), 0.98, 0, 0.1, 6)
def cottage(name, sur, seed):          # two by two panes in a wooden cross, deep surround with a sill
    P = Piece(name, seed); w, h = 30, 31; s = sur(P); sweep(P, [(-w / 2 + 2.6, 3.4), (-w / 2 + 2.6, h - 2.4), (w / 2 - 2.6, h - 2.4), (w / 2 - 2.6, 3.4)][::-1], [(-2.4, 0), (2.4, 0), (2.4, 1.6), (1.9, 2.4), (-1.6, 2.6), (-2.4, 1.0)][::-1], s, True); P.box(-w / 2 - 1.0, w / 2 + 1.0, -4.6, 0, 0, 2.6, 0.7, s, "x", 32); g = glass(P, "pane_green", (22, 142, 52))
    x0, x1, z0, z1 = -w / 2 + 4.6, w / 2 - 4.6, 5.0, h - 4.4; m = (z0 + z1) / 2
    for a, b in ((x0, 0), (0, x1)):
        for c, d in ((z0, m), (m, z1)): fill(P, [(a, c), (a, d), (b, d), (b, c)], 0.5, g)
    for x in (x0, 0, x1): P.board(x - 0.95, x + 0.95, -1.7, -0.2, z0 - 0.8, z1 + 0.8, "orange", "z", 0.35)
    for z in (z0, m, z1): P.board(x0, x1, -1.6, -0.2, z - 0.95, z + 0.95, "orange", "x", 0.35)
    return P
OLW = lambda P: own(P, "olive_frame", lambda: wood_map("olive_frame", (104, 92, 34), 4, 9, 256, 0.75, 0.9)); TEAL = lambda P: plain(P, "teal_frame", (78, 122, 120), 0.8, 0, 0.12, 7, size=8)
PRO = [(-1.9, 0), (1.9, 0), (1.9, 1.5), (1.2, 2.4), (-0.9, 2.4), (-1.9, 1.0)][::-1]
def hall():
    P = Piece("Window_Arched", 5); p = arch_path(11, 2.6, 30, 5.4)[::-1]; s = stone(P); sweep(P, p, PRO, s, False); P.box(-8.2, 8.2, -3.6, 0, 0, 2.8, 0.6, s, "x"); fill(P, arch_path(9.4, 2.6, 30, 4.6), 0.4, glass(P, "pane_sky", (112, 146, 224), k=0.3)); i = iron(P)
    for z in (8, 14.5, 21, 27.5): P.tube([V3((-5, -1.0, z)), V3((5, -1.0, z))], 0.55, i, 8)
    P.tube([V3((0, -0.9, 2.6)), V3((0, -0.9, 34.6))], 0.42, i, 8); return P
def small():
    P = Piece("Window_Slit", 7); q = [(-5.4, 2.4), (-5.4, 15.4), (-1.6, 20.4), (5.4, 20.4), (5.4, 2.4)]; s = stone(P, "frame_olive", (112, 108, 70)); sweep(P, q[::-1], PRO, s, True); fill(P, q, 0.4, glass(P, "pane_deep", (36, 108, 186), k=0.3)); return P
def stained():
    P = Piece("Window_Stained", 9); s = stone(P, "frame_pale", (176, 174, 148)); p = arch_path(12, 3.0, 32, 6.4); sweep(P, p[::-1], PRO, s, False); P.box(-8.0, 8.0, -3.8, 0, 0, 3.2, 0.7, s, "x")
    def make():
        W, H = 10.6, 35; q = Paint(W, H, (46, 46, 54), 18, 0.03, 8); C = ((206, 34, 22), (34, 160, 72), (40, 70, 206), (240, 196, 56)); k = 0
        for j in range(5):
            y = 3.8 + 6.9 * j; q.fill(q.poly([(W / 2, y - 3.0), (W / 2 + 2.4, y - 1.4), (W / 2 + 2.4, y + 1.4), (W / 2, y + 3.0), (W / 2 - 2.4, y + 1.4), (W / 2 - 2.4, y - 1.4)]), C[j % 2], 0.06)
            for sx in (-1, 1): x = W / 2 + sx * 3.05; o = W / 2 + sx * (W / 2 - 0.35); q.fill(q.poly([(x, y - 1.6), (o, y - 2.6), (o, y + 2.6), (x, y + 1.6)]), C[2 + (j + (sx > 0)) % 2], 0.06); q.fill(q.poly([(W / 2 + sx * 0.8, y + 3.1), (W / 2 + sx * 2.9, y + 1.9), (o, y + 3.0), (o, y + 3.9), (W / 2 + sx * 2.9, y + 5.0), (W / 2 + sx * 0.8, y + 3.8)]), C[(j + 1 + (sx > 0)) % 4], 0.06)
        m = material("stained", q.c, 0.12); t = m.node_tree; b = t.nodes["Principled BSDF"]; im = next(z for z in t.nodes if z.type == "TEX_IMAGE"); t.links.new(im.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.45; return m
    fill(P, arch_path(10.6, 3.0, 32, 5.6), 0.5, own(P, "stained", make)); return P
def scrolls(P, w, z, rise, g, n=9):     # gilded carved head over castle doors and windows
    o = arch_path(w + 3, z, z + 2.0, rise, 20); sweep(P, o[::-1], [(-2.6, 0), (2.6, 0), (2.8, 1.6), (1.6, 3.2), (-1.2, 3.2), (-2.6, 1.6)][::-1], g)
    for k in range(n): t = (k + 0.5) / n; a = math.pi * t; x, y = -(w + 3) / 2 * math.cos(a), z + 2.0 + rise * math.sin(a); P.blob((x, -3.2, y), 1.7, g, (1, 0.7, 1), 12, 8); P.tube([V3((x + 1.25 * r * math.cos(q + a), -3.6, y + 1.25 * r * math.sin(q + a))) for q, r in ((u * 1.0, 1.25 - u * 0.17) for u in np.linspace(0, 5.6, 14))], 0.3, brass(P), 6)
    for sg in (-1, 1): P.blob((sg * (w / 2 + 1.5), -2.4, z - 0.6), 2.9, g, (1, 0.75, 1), 14, 9); P.tube([V3((sg * (w / 2 + 1.5) + 1.6 * r * math.cos(q), -4.4, z - 0.6 + 1.6 * r * math.sin(q))) for q, r in ((u, 1.1 - u * 0.15) for u in np.linspace(0, 6.0, 14))], 0.32, brass(P), 6)
def castle():
    P = Piece("Window_Castle", 11); g = gold(P); olive(P); w = 21; zs = 33; p = arch_path(w - 2, 2.6, zs, 6.5); sweep(P, p[::-1], [(-1.4, 0), (1.4, 0), (1.4, 2.0), (-1.4, 2.0)][::-1], olive(P)); wh = plain(P, "castle_white", (214, 214, 206), 0.6, 0, 0.05, 12)
    for sg in (-1, 1): P.box(sg * 12.2 - 1.1, sg * 12.2 + 1.1, -2.0, 0, 2.4, zs + 1, 0.5, wh, "z"); P.box(sg * 13.6 - 0.7, sg * 13.6 + 0.7, -2.4, 0, 2.4, zs + 1, 0.4, g, "z")
    fill(P, arch_path(w - 4, 2.6, zs, 5.4), 0.4, glass(P, "pane_castle", (34, 118, 172), (130, 222, 250), 0.35)); P.box(-15.4, 15.4, -4.2, 0, 0, 2.8, 0.8, g, "x"); P.box(-14.6, 14.6, -4.6, -3.8, 0.9, 1.9, 0.3, P.m("green"), "x")
    for z in (9.6, 17.0, 24.4, 31.8): P.board(-w / 2 + 1, w / 2 - 1, -1.5, -0.2, z - 0.6, z + 0.6, "olive_wood", "x", 0.3)
    P.board(-0.8, 0.8, -1.7, -0.2, 2.6, 38.2, "olive_wood", "z", 0.3); scrolls(P, w + 4, zs, 7.4, g); return P
def bars():
    P = Piece("Window_Bars", 13); s = own(P, "gaol_stone", lambda: material("gaol_stone", (lambda p: p.c * (1 + 0.2 * p.noise(1.6))[..., None])(Paint(16, 16, (112, 110, 78), 16, 0.16, 14)), 0.95)); g = np.random.default_rng(3)
    for sg in (-1, 1):
        for k in range(5): a, b = sorted((sg * 7.4, sg * (15 - 0.8 * (k % 2)))); P.box(a, b, -3.2 - 0.4 * g.random(), 0, 3.6 + 7.2 * k + 0.1, 3.6 + 7.2 * (k + 1) - 0.1, 0.8, s, "x", 16, off=(g.random(), g.random()))
    for k in range(7): a = math.pi * (k + 0.5) / 7; M = Matrix.Translation((10.9 * math.cos(a), 0, 39.6 + 8.6 * math.sin(a))) @ Matrix.Rotation(math.pi / 2 - a, 4, "Y"); P.box(-2.75, 2.75, -3.4 - 0.3 * g.random(), 0, -3.2, 3.2, 0.8, s, "x", 16, off=(g.random(), g.random()), M=M)
    for a, b in ((-15, -5.2), (-5.0, 5.0), (5.2, 15)): P.box(a, b, -4.2, 0, 0, 3.6, 0.9, s, "x", 16, off=(a * 0.1, 0.3))
    fill(P, arch_path(15.4, 3.2, 39.6, 6.6), 0.3, black(P)); i = iron(P)
    for x in (-5.2, -1.75, 1.75, 5.2): P.tube([V3((x, -1.6, 3.2)), V3((x, -1.6, 39.6 + 6.0 * math.sqrt(max(0, 1 - (x / 7.6) ** 2))))], 0.62, i, 8)
    for k in range(9): z = 7 + 4.2 * k; P.tube([V3((-7.4, -1.1, z)), V3((7.4, -1.1, z))], 0.34, i, 6)
    return P
def slit():
    P = Piece("Slit_Stone", 15); s = stone(P, "gaol_pale", (142, 140, 106)); q = [(-4.6, 3.2), (-4.6, 11.8), (4.6, 11.8), (4.6, 3.2)]; sweep(P, q[::-1], [(-2.0, 0), (2.8, 0), (2.8, 1.4), (1.8, 2.6), (-0.8, 2.2), (-2.0, 0.6)][::-1], s, True); fill(P, q, 0.25, black(P)); return P
def shrine():
    P = Piece("Slit_Shrine", 17); s = stone(P, "shrine_frame", (120, 122, 84)); p = arch_path(9.0, 2.8, 9.6, 4.6, 10); q = [(-4.5, 2.8)] + p[1:]; sweep(P, p[::-1], [(-1.5, 0), (2.6, 0), (2.4, 1.6), (1.2, 2.6), (-0.8, 2.2), (-1.5, 0.6)][::-1], s, True)
    for k in range(9): a = math.pi * k / 8; P.box(-0.13, 0.13, -2.5, -1.0, 0.0, 1.5, 0.05, black(P), "z", M=Matrix.Translation((4.7 * math.cos(a), 0, 9.6 + 4.6 * math.sin(a))) @ Matrix.Rotation(math.pi / 2 - a, 4, "Y"))
    fill(P, p, 0.25, black(P)); return P
def drain():
    P = Piece("Drain_Grate", 19); fill(P, [(-7.6, 0.4), (-7.6, 14.6), (7.6, 14.6), (7.6, 0.4)], 0.25, black(P)); i = iron(P)
    for z in (0.7, 14.3): P.box(-8, 8, -1.9, 0, z - 0.7, z + 0.7, 0.3, i, "x")
    for x in (-7.3, 7.3): P.box(x - 0.7, x + 0.7, -1.9, 0, 0, 15, 0.3, i, "z")
    for x in (-4.4, -1.5, 1.5, 4.4): P.tube([V3((x, -1.0, 0.6)), V3((x, -1.0, 14.4))], 0.85, i, 9)
    return P
def breach():
    P = Piece("Wall_Breach", 21); g = np.random.default_rng(5); n = 15; R = [(6.4 + g.uniform(-0.8, 0.8), 5.6 + g.uniform(-0.7, 0.7)) for _ in range(n)]; q = [(a * math.cos(tau * k / n), 7.4 + b * math.sin(tau * k / n)) for k, (a, b) in enumerate(R)][::-1]; fill(P, q, 0.22, black(P)); s = plain(P, "rubble", (150, 150, 152), 0.95, 0, 0.14, 15, size=8)
    for k, (x, z) in enumerate(q): P.blob((x * 1.06, -0.7, 7.4 + (z - 7.4) * 1.06), g.uniform(1.1, 1.9), s, (1.1, 0.75, 0.95), 9, 6, 0.16)
    for x, y, r in ((-4.5, -2.6, 1.9), (-1.0, -3.6, 1.5), (2.6, -2.4, 2.1), (5.4, -3.4, 1.2), (0.8, -1.6, 1.6), (-6.4, -4.2, 1.0)): P.blob((x, y, r * 0.55), r, s, (1.2, 1, 0.8), 9, 6, 0.18)
    return P
def leaf(P, x0, x1, z0, zt, rise, w):     # one wing of the castle door: olive, two long green panels in gilded mouldings
    olive_dark(P); g = gold(P); m = (x0 + x1) / 2; top = lambda x: zt + rise * math.sqrt(max(0, 1 - (x / (w / 2)) ** 2)); o = [(x0, z0)] + [(x, top(x)) for x in np.linspace(x0, x1, 9)] + [(x1, z0)]; slab(P, o[::-1], 1.6, 1.6, olive(P), -0.9, centre=(m, (z0 + zt) / 2)); a, b = x0 + 2.2, x1 - 2.2; t = lambda x: top(x) - 3.0; q = [(a, z0 + 6.0)] + [(x, t(x)) for x in np.linspace(a, b, 7)] + [(b, z0 + 6.0)]; sweep(P, q[::-1], [(-0.7, 1.4), (0.7, 1.4), (0.7, 2.4), (-0.7, 2.4)][::-1], g, True); c = plain(P, "door_green", (18, 84, 52), 0.55, 0, 0.08, 16); fill(P, q, 1.75, c)
    for k in (1, 2): x = a + (b - a) * k / 3; P.board(x - 0.3, x + 0.3, -2.1, -1.6, z0 + 6.6, t(x) - 0.4, "olive_wood", "z", 0.15)
    P.box(x0 + 0.8, x1 - 0.8, -2.6, -1.4, z0 + 1.4, z0 + 4.4, 0.4, g, "x")
def door(name, w, h, rise, head):
    P = Piece(name, 23); zt = h - rise - (6 if head else 1.6); p = arch_path(w - 2.6, 0, zt, rise, 18); r = plain(P, "door_red", (168, 40, 34), 0.5, 0, 0.08, 17); sweep(P, p[::-1], [(-0.2, 0), (2.2, 0), (2.2, 2.6), (1.4, 3.2), (-0.2, 2.6)][::-1], olive(P)); sweep(P, arch_path(w - 3.2, 0, zt, rise - 0.4, 18)[::-1], [(-0.6, 2.2), (0.4, 2.2), (0.4, 2.9), (-0.6, 2.9)][::-1], r); leaf(P, -w / 2 + 1.7, -0.25, 0.3, zt, rise - 0.6, w - 3); leaf(P, 0.25, w / 2 - 1.7, 0.3, zt, rise - 0.6, w - 3)
    for sg in (-1, 1): P.blob((sg * 1.4, -2.6, h * 0.42), 0.95, gold(P), n=12, m=8); P.tube([V3((sg * 1.4 + 0.95 * math.cos(a), -3.0, h * 0.42 - 1.5 + 1.2 * math.sin(a))) for a in np.linspace(0, tau, 15)[:-1]], 0.25, gold(P), 6, closed=True)
    if head: scrolls(P, w - 1, zt, rise + 2.4, gold(P), 11); disc(P, 0, zt + rise + 4.4, [(4.0, 2.4), (3.8, 4.4), (3.0, 5.0), (2.7, 4.6)], gold(P), 22); disc(P, 0, zt + rise + 4.4, [(2.9, 4.0), (2.4, 5.2), (1.3, 6.0), (0.02, 6.3)], plain(P, "ruby2", (206, 22, 18), 0.12, 0, 0.08, 12), 14)
    return P
L = {"Window_House": lambda: cottage("Window_House", OLW, 3), "Window_Shop": lambda: cottage("Window_Shop", TEAL, 4), "Window_Arched": hall, "Window_Slit": small, "Window_Stained": stained, "Window_Castle": castle, "Window_Bars": bars, "Slit_Stone": slit, "Slit_Shrine": shrine, "Drain_Grate": drain, "Wall_Breach": breach, "Gate_Castle": lambda: door("Gate_Castle", 31, 60, 8, True), "Door_Castle": lambda: door("Door_Castle", 28, 49, 8, False)}
for n, f in L.items():
    if ONLY and n not in ONLY.split(","): continue
    done(f())
if objs: G.group_sheet(objs, "fenster" if not ONLY else "probe", float(os.environ.get("WIDE", "215")), (2200, 1300), ((20, 12),), samples=16, gap=8, rows=2 if not ONLY else 1)
