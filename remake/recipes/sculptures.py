"""SCULPTURES of the room editor's cut-outs.   python3 remake/tools/build_asset.py sculptures [ONLY=Name WIDE=60]
Dragon_Fire (swamp shrine 5): dark stone, two steps, folded wings upright, bends over a bowl of fire it holds in its arms.  Dragon_Orb (labyrinth 373): the same pose alive in blue and teal, green beak,
yellow eye, violet tail wound round the rock, a blue orb between the claws.  Knight (Mercator 695) and Armour_Stand (castle 79): the shapes the user approved 2026-11-11 (recipes/knight), with materials.
Hero_Statue (castle court 31): bronze gone blue on a carved plinth with a gold plate.  Eye_Hand (labyrinth 418): a huge hand of flesh, an eye in the palm, five fingers with glowing claws.
All look to -y."""
import json, math, os, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import bpy
import gameprop as G, homeprops as HP
from gameprop import Paint, material, smooth_path
from homeprops import Piece, tau
from joinery import plain, own, use, iron, gold, brass, steel
from sculptkit import Clay, box_uv, shade_uv, ramp_map
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; objs = []; V3 = Vector; ONLY = os.environ.get("ONLY", "")
def done(P, marks=(), sharp=60): o = P.build(sharp); G.export(o, P.name, marks); objs.append(o)

def claws(P, c, d, slot, k=1.0, spread=0.75, n=3, down=0.5):       # n claws at the end of a hand / foot looking along d
    d = V3(d).normalized(); s = d.cross(V3((0, 0, 1))).normalized()
    for i in range(n): q = V3(c) + s * (i - (n - 1) / 2) * spread * 1.5 * k; P.tube([q, q + d * 1.1 * k + V3((0, 0, 0.25 * k)), q + d * 2.0 * k - V3((0, 0, down * k)), q + d * 2.5 * k - V3((0, 0, (down + 0.7) * k))], [0.62 * k, 0.56 * k, 0.36 * k, 0.06], slot, 7)
def dragon(P, z, body, wing, horn, claw, eye, beak=None, rim=None, uv=box_uv, wuv=box_uv, curl=False, tris=(3300, 1500)):
    """crouching dragon, soles at height z, y 0 = middle of the base; holds something round at (0, -6, z + 10)"""
    c = Clay(); T = lambda x, y, h: V3((x, y + 2.6, z + h)); st = smooth_path
    c.tube([T(0, 2.6, 3.2), T(0, 2.2, 8), T(0, 0.8, 13.5), T(0, -0.6, 18), T(0, -2.4, 21.6), T(0, -4.4, 23.6)], [4.2, 5.0, 4.9, 3.7, 2.7, 2.6], 16, 4)
    for s in (-1, 1):
        c.blob(T(s * 4.4, 1.0, 5.2), 3.9, (0.85, 1.25, 1.05)); c.tube([T(s * 4.7, -1.4, 5.6), T(s * 5.0, -3.6, 3.2), T(s * 4.9, -5.6, 1.2)], [2.6, 1.9, 1.45], 12, 3); c.blob(T(s * 4.9, -6.4, 0.95), 1.5, (1.15, 1.2, 0.65))
        c.tube([T(s * 4.2, -0.2, 16.6), T(s * 6.9, -2.2, 13.0), T(s * 6.7, -5.4, 10.6), T(s * 5.2, -7.6, 10.2)], [2.5, 1.9, 1.6, 1.35], 12, 4); c.blob(T(s * 4.7, -0.4, 17.0), 2.5)
        c.blob(T(s * 1.75, -6.3, 26.0), 1.15, (1, 1.5, 0.75)); c.blob(T(s * 1.7, -5.0, 23.4), 1.4)       # brows, cheeks
        c.blob(T(s * 2.3, -0.9, 14.4), 2.3, (1.0, 0.8, 1.05))                                             # chest
    c.blob(T(0, -5.0, 24.7), 2.95, (0.95, 1.2, 0.92))
    if beak is None: c.tube([T(0, -6.4, 24.6), T(0, -8.6, 23.6), T(0, -10.4, 22.2), T(0, -11.0, 21.2)], [2.2, 1.75, 1.35, 0.75], 12, 3); c.blob(T(0.75, -10.2, 23.1), 0.55); c.blob(T(-0.75, -10.2, 23.1), 0.55)
    c.tube([T(0, -4.8, 22.6), T(0, -7.6, 20.9), T(0, -9.0, 20.0)], [1.7, 1.15, 0.65], 10, 3)
    for k in range(7): t = k / 6; q = T(0, 7.0 - 5.4 * t + 0.6 * math.sin(t * 3), 5 + 17.5 * t); c.tube([q, q + V3((0, 1.7, 1.7))], [1.1, 0.25], 8)      # spines down the back
    for k in range(5): h = 6.2 + 2.2 * k; w = 2.9 - 0.12 * abs(k - 2); c.tube([T(x, -2.75 + 0.09 * x * x - 0.42 * (h - 8) * 0.10 - 0.30 * k, h) for x in np.linspace(-w, w, 7)], 0.62, 8)    # belly plates
    if not curl: c.tube([T(1.0, 5.6, 2.4), T(5.6, 6.2, 1.3), T(7.6, 2.0, 1.0), T(8.0, -2.4, 0.9)], [2.0, 1.5, 1.0, 0.35], 10, 4)
    c.into(P, body, 0.34, 5, tris[0], uv)
    w = Clay()
    for s in (-1, 1):
        S = T(s * 3.0, 2.6, 17.0); W = T(s * (7.4 if not curl else 8.0), 4.0 if not curl else 2.4, 31.5 if not curl else 29.6); ends = [T(s * 2.2, 5.4, 9.0), T(s * 5.4, 6.6, 4.6), T(s * 8.8, 5.4, 4.0), T(s * 10.0, 2.6, 8.4)]; m, n = 14, 12; rows = []
        for j in range(n + 1):
            v = j / n; row = []
            for i in range(m + 1):
                u = i / m * 3; a = min(2, int(u)); f = u - a; e = ends[a].lerp(ends[a + 1], f); sc = 1 - 0.20 * math.sin(math.pi * f); top = S.lerp(W, min(1, 0.25 + 1.4 * i / m)) if i < m * 0.55 else W; row.append(top.lerp(e, v * sc) + V3((s * 1.5, 1.0, 0)) * math.sin(math.pi * v) * (0.4 + 0.6 * i / m) - V3((0, 0.7, 0)) * math.sin(math.pi * f) * math.sin(math.pi * v))
            rows.append(row)
        w.sheet(rows, 0.75)
        for a in range(4): e = ends[a]; w.tube([W.lerp(e, t) + V3((s * 1.5, 1.0, 0)) * math.sin(math.pi * t) * (0.4 + 0.2 * a) for t in np.linspace(0, 1, 7)], [0.85, 0.8, 0.75, 0.7, 0.6, 0.5, 0.35], 8)
        w.tube([S + V3((0, 0.4, 0)), S.lerp(W, 0.5) + V3((s * 1.2, 0.8, 0)), W], [1.7, 1.25, 1.0], 10, 3)
        tip = [W, W + V3((s * -0.4, -1.4, 1.9)), W + V3((s * -1.6, -4.0, 2.5))] if curl else [W, W + V3((s * 0.1, -0.5, 1.8)), W + V3((s * -0.3, -1.3, 3.2))]; P.tube(st(tip, 4), [0.95 - 0.85 * k / 8 for k in range(9)], horn if rim is None else rim, 9)
        if rim is not None: P.tube(st([S.lerp(W, 0.35) + V3((s * 1.5, 0.2, 0.4)), S.lerp(W, 0.75) + V3((s * 1.2, -0.1, 0.5)), W + V3((0, -0.1, 0.1)), W.lerp(ends[3], 0.3) + V3((s * 1.5, 0.4, 0)), W.lerp(ends[3], 0.75) + V3((s * 1.3, 0.4, 0)), ends[3]], 4), [0.55 + 0.35 * math.sin(math.pi * k / 20) for k in range(21)], rim, 9)
    w.into(P, wing, 0.36, 2, tris[1], wuv)
    for s in (-1, 1):
        P.tube(st([T(s * 1.7, -3.6, 26.4), T(s * 2.7, -1.6, 28.4), T(s * 3.0, 0.6, 30.0), T(s * 2.4, 2.4, 31.2)], 4), [1.05 - 0.95 * k / 12 for k in range(13)], horn, 10); P.tube([T(s * 2.5, -4.2, 24.0), T(s * 4.0, -3.0, 24.8), T(s * 5.0, -1.8, 25.4)], [0.8, 0.5, 0.08], horn, 8)
        P.blob(T(s * 2.18, -6.6, 25.0), 0.78, eye, (0.75, 1, 0.9), 12, 8); claws(P, T(s * 4.9, -7.4, 0.8), (0, -1, 0), claw, 0.95, 0.8, 3, 0.2); claws(P, T(s * 4.4, -8.2, 10.4), (-s * 0.75, -0.55, 0.1), claw, 0.9, 0.6, 3, -0.1)
    if beak is not None: P.lathe((0, 0, 0), [(2.35, 0), (2.25, 1.6), (1.85, 3.2), (1.15, 4.8), (0.45, 5.9), (0.02, 6.2)], beak, 18, M=Matrix.Translation(T(0, -6.4, 24.4)) @ Matrix.Rotation(math.radians(108), 4, "X") @ Matrix.Diagonal((0.9, 1.1, 1, 1)))
    return T
def dragon_fire():
    P = Piece("Dragon_Fire", 3); s = own(P, "gargoyle", lambda: ramp_map("gargoyle", ((26, 26, 32), (52, 52, 60), (84, 84, 96), (138, 138, 156)), 0.62, 3, 0.10)); f = lambda p, n: 0.34 + 0.26 * n.z + 0.10 * max(0, -n.y) + 0.006 * (p.z - 18); u = shade_uv(f)
    lt = plain(P, "garg_horn", (150, 150, 164), 0.45, 0.05, 0.08, 4); ey = plain(P, "garg_eye", (238, 190, 60), 0.25, 0.1, 0.04, 5, ((255, 170, 40), 0.5)); st = plain(P, "garg_base", (74, 74, 84), 0.8, 0, 0.14, 6, size=8)
    P.box(-8, 8, -8, 8, 0, 3.0, 0.5, st, "x", 16); P.box(-7.2, 7.2, -7.2, 7.2, 2.9, 5.6, 0.5, st, "x", 16); T = dragon(P, 5.4, s, s, lt, lt, ey, uv=u, wuv=u)
    c = V3((0, -6.4, 15.6)); d = plain(P, "bowl_dark", (52, 52, 60), 0.4, 0.3, 0.1, 7); P.lathe(c, [(0.02, -1.6), (2.0, -1.4), (4.0, -0.2), (5.4, 1.8), (5.8, 3.0), (5.4, 3.3), (4.9, 2.9)], d, 32); g = brass(P); P.tube([c + V3((5.75 * math.cos(a), 5.75 * math.sin(a), 3.0)) for a in np.linspace(0, tau, 33)[:-1]], 0.42, g, 7, closed=True)
    so = plain(P, "soot", (34, 27, 24), 0.98, 0, 0.2, 62); P.lathe(c, [(4.95, 2.9), (4.0, 1.4), (0.02, 1.0)], so, 24); co = plain(P, "coal2", (120, 34, 12), 0.95, 0, 0.45, 11, ((255, 52, 6), 0.55))
    for k in range(9): a = tau * k / 9; q = 2.5 if k % 3 else 0.8; P.blob(c + V3((q * math.cos(a), q * math.sin(a), 1.9)), 1.2, co, (1, 1, 0.75), 8, 5, 0.15)
    return P, [("Fire", tuple(c + V3((0, 0, 2.2))), 10.5), ("Light", tuple(c + V3((0, -2.5, 9.0))), 1.0)]
def dragon_orb():
    P = Piece("Dragon_Orb", 5); b = own(P, "drake_skin", lambda: ramp_map("drake_skin", ((4, 34, 44), (8, 62, 72), (18, 98, 112), (60, 160, 176)), 0.45, 5, 0.10)); w = own(P, "drake_wing", lambda: ramp_map("drake_wing", ((6, 44, 74), (14, 84, 146), (36, 120, 200), (120, 180, 240)), 0.5, 6, 0.09)); f = lambda p, n: 0.36 + 0.30 * n.z + 0.12 * max(0, -n.y)
    vi = plain(P, "drake_violet", (158, 96, 232), 0.4, 0, 0.10, 8); wh = plain(P, "drake_claw", (236, 232, 240), 0.3, 0, 0.05, 9); ey = plain(P, "drake_eye", (255, 236, 30), 0.2, 0, 0.02, 10, ((255, 230, 20), 1.2)); gr = plain(P, "drake_beak", (34, 164, 74), 0.3, 0, 0.10, 11)
    r = Clay(); g = np.random.default_rng(4)
    for k in range(11): a = tau * k / 11; q = 4.0 + 0.8 * (k % 2); r.blob((q * math.cos(a), q * math.sin(a), 1.9), 2.6 + 0.4 * g.random(), (1, 1, 0.7 + 0.2 * g.random()))
    r.blob((0, 0, 2.0), 5.6, (1, 1, 0.6)); r.blob((0, -5.0, 1.7), 3.6, (1.5, 0.8, 0.7)); r.into(P, own(P, "drake_rock", lambda: ramp_map("drake_rock", ((10, 34, 46), (22, 58, 78), (54, 92, 128), (112, 120, 190)), 0.8, 7, 0.14)), 0.45, 1, 1000, shade_uv(lambda p, n: 0.3 + 0.35 * n.z))
    dragon(P, 4.2, b, w, wh, wh, ey, gr, vi, shade_uv(f), shade_uv(f), True)
    tail = [V3((0.5, 5.6, 8.0)), V3((-0.8, 8.4, 5.4))] + [V3(((9.0 - 0.10 * k) * math.cos(a), (9.0 - 0.10 * k) * math.sin(a), 2.9 - 0.12 * k + 0.45 * math.sin(4 * a))) for k, a in enumerate(np.linspace(math.pi * 0.66, math.pi * 2.3, 12))]; pts = smooth_path(tail, 4); n = len(pts); R = [2.15 * (1 - k / n) ** 0.7 + 0.25 for k in range(n)]; P.tube(pts, R, vi, 9)
    for k in range(3, n - 3, 4): d = (pts[k] - V3((0, 0, pts[k].z))).normalized(); P.tube([pts[k] + d * R[k] * 0.6 + V3((0, 0, R[k] * 0.6)), pts[k] + d * (R[k] + 0.9) + V3((0, 0, R[k] + 0.8))], [0.55, 0.06], b, 6)
    m = own(P, "orb_blue", lambda: (lambda n_, v, u: material("orb_blue", np.array([16., 84., 236.]) * (0.75 + 0.5 * v)[..., None] + (np.clip(np.sin(u * tau * 2 + 3 * np.sin(v * 8)), 0, 1) ** 2)[..., None] * np.array([40., 110., 20.]), 0.05))(192, *(np.mgrid[0:192, 0:192] / 192))); import joinery; q = joinery._m["orb_blue"].node_tree.nodes["Principled BSDF"]; q.inputs["Emission Color"].default_value = (0.01, 0.12, 0.9, 1); q.inputs["Emission Strength"].default_value = 0.6
    P.blob((0, -6.6, 15.2), 5.1, m, n=28, m=18); return P, [("Blue", (0, -12.5, 15.0), 5.0)]

def approved(name, file, params, colour, tris, sharp=50):
    """runs the pure Python recipe of recipes/knight, sorts its faces into materials by the source line that made them, thins the mesh"""
    src = open(os.path.join(HERE, "knight", file)).read(); kn = open(os.path.join(HERE, "knight", "knight.py")).read(); src = src.replace('exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "knight.py")).read().split("# ---- the figure")[0])', kn.split("# ---- the figure")[0])
    head = "def add(vs, fs): o = len(V); V.extend(vs); F.extend([tuple(i + o for i in f) for f in fs])"; assert head in src
    src = src.replace(head, "def add(vs, fs):\n    fr = sys._getframe(1)\n    while fr.f_code.co_name != '<module>': fr = fr.f_back\n    MARK.append((len(F), len(V), len(vs), SRC[fr.f_lineno - 1]))\n    o = len(V); V.extend(vs); F.extend([tuple(i + o for i in f) for f in fs])").replace("    V.extend(vs); F.extend([tuple(x + len(V) - len(vs) for x in f) for f in fs])   # already placed", "    MARK.append((len(F), len(V), len(vs), 'feather')); V.extend(vs); F.extend([tuple(x + len(V) - len(vs) for x in f) for f in fs])   # already placed")
    t = tempfile.mkdtemp(); json.dump(params, open(t + "/p.json", "w")); argv = sys.argv; sys.argv = ["x", t + "/o.obj", t + "/p.json"]; env = {"__name__": "x", "MARK": [], "SRC": src.split("\n"), "__file__": os.path.join(HERE, "knight", file)}; exec(compile(src, file, "exec"), env); sys.argv = argv
    V, F, W = env["V"], env["F"], env["W"]; M = env["MARK"] + [(len(F), len(V), 0, "")]; co = [V3((lambda q: (q[0], -q[1], q[2]))(W(p))) for p in V]; P = Piece(name, 7); parts = {}
    for (a, va, vn, line), (b, *_r) in zip(M, M[1:]):
        for k in range(a, b): parts.setdefault(colour(P, line, k - a, b - a, [V[i] for i in F[k]], va, F[k]), []).append(F[k])
    total = sum(len(f) - 2 for l in parts.values() for f in l)
    for slot, l in parts.items():      # thin every colour by itself: the borders stay
        me = bpy.data.meshes.new("k"); used = sorted({i for f in l for i in f}); ix = {v: i for i, v in enumerate(used)}; me.from_pydata([co[i] for i in used], [], [[ix[i] for i in f[::-1]] for f in l]); o = bpy.data.objects.new("k", me); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new("d", "DECIMATE"); d.ratio = min(1, tris / total); d.use_collapse_triangulate = True; bpy.context.view_layer.update(); q = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); q.calc_loop_triangles()
        for tri in q.loop_triangles: pts = [q.vertices[i].co.copy() for i in tri.vertices]; P.face(pts, [box_uv(p, tri.normal) for p in pts], slot)
        bpy.data.objects.remove(o)
    return P
def plate_steel(P): return own(P, "plate_steel", lambda: ramp_map("plate_steel", ((148, 152, 162), (170, 174, 184), (186, 190, 200), (170, 174, 184)), 0.26, 31, 0.05, 0.55))
def dark_steel(P): return own(P, "dark_steel", lambda: ramp_map("dark_steel", ((92, 94, 104), (112, 114, 124), (128, 130, 140), (112, 114, 124)), 0.28, 32, 0.06, 0.55))
def knight_colour(base, trim=True):
    def f(P, line, k, n, pts, va, face):
        z = sum(p[2] for p in pts) / len(pts)
        if line == "feather": return gold(P)
        if line.startswith("visor("):       # the eye slit is dark
            w, h = 36, 40
            if k < 2 * w * h: j = (k // 2) // w; i = (k // 2) % w; return use(P, "slit") if "slit" in P.names and SLIT[0] * h <= j < SLIT[1] * h and 6 < i < 29 and k % 2 == 0 else base(P)
            return base(P)
        if not trim: return base(P)
        if "collar (yellow)" in line or "the collar" in line: return gold(P)
        if "shaft" in line and "capsule((ls" in line: return P.m("tan")
        if "tassel" in line and "ellipsoid((ls" in line: return P.m("red")
        if "plate((ss" in line or "plate((sg" in line:        # shield: raised rim in gold
            m = 22 if "ss" in line else 12; rows = 14 if "ss" in line else 10; return gold(P) if (k < rows * m and k // m >= rows * 0.84 - 1) or k >= 2 * rows * m else base(P)
        if "for dz, rr" in line: return P.m("red")
        if "ellipsoid(T((sx + sg * 0.7" in line: PART[line, P.name] = PART.get((line, P.name), 0) + (k == 0); return gold(P) if PART[line, P.name] in (1, 3) else base(P)      # the upper lame under each shoulder is the drawn yellow band
        return base(P)
    return f
SLIT = (0.69, 0.83); PART = {}
def knight():
    def col(P, *a):
        plain(P, "slit", (18, 18, 22), 0.9, 0, 0.05, 33) if "slit" not in P.names else None; return knight_colour(plate_steel)(P, *a)
    P = approved("Knight", "knight.py", dict(cx=0, cy=0, floor=0, yaw=0, body=[0, 0], ymin=-1e9), col, 9000); return P
def stand():
    def col(P, *a):
        plain(P, "slit", (18, 18, 22), 0.9, 0, 0.05, 33) if "slit" not in P.names else None; return knight_colour(dark_steel, False)(P, *a)
    return approved("Armour_Stand", "stand.py", dict(cx=0, cy=0, floor=0, yaw=0), col, 7000)

def hero():      # NOT built: the statue shows the Duke of Mercator (user 2026-12-23), it comes from his figure once that is approved; the plinth stays
    P = Piece("Hero_Statue", 9); import importlib.util
    base = (122, 124, 128); lt = (214, 216, 216); dk = (40, 40, 44)
    def side(): p = Paint(16, 8, base, 20, 0.10, 41); [p.fill(np.abs(p.y - y) - 0.45, lt, 0.10, 0.85) for y in (0.5, 7.5)]; [p.fill(p.rect(0.35 + i * 1.333, y0 - 0.85, 0.97 + i * 1.333, y0 + 0.85, 0.2), dk, 0.10) for y0 in (2.3, 5.2) for i in range(12)]; return material("slab_side", p.c, 0.9)
    def top(): p = Paint(16, 16, base, 16, 0.12, 42); m = np.clip((p.noise(2.0) - 0.1) * 2, 0, 1)[..., None] * (p.rect(3.4, 3.4, 12.6, 12.6) < 0)[..., None]; p.c = p.c * (1 - m * 0.6) + np.array((66., 110., 52.)) * m * 0.6; p.fill(np.abs(p.rect(1.6, 1.6, 14.4, 14.4)) - 0.4, lt, 0.10); return material("slab_top", p.c, 0.92)
    s, t, b = own(P, "slab_side", side), own(P, "slab_top", top), plain(P, "slab_body", base, 0.9, 0, 0.12, 43, size=8)
    for w, z0, z1 in ((16, 0, 8), (15.7, 8, 16), (8.4, 16, 24)):
        P.box(-w, w, -w, w, z0 + 0.03, z1 - 0.03, 0.55, b, "x", 16)
        for k in range(4): M = Matrix.Rotation(math.pi / 2 * k, 4, "Z"); P.face([M @ V3(q) for q in ((-w + .6, -w - .02, z0 + .6), (w - .6, -w - .02, z0 + .6), (w - .6, -w - .02, z1 - .6), (-w + .6, -w - .02, z1 - .6))], [(0, 0), (w / 8, 0), (w / 8, 1), (0, 1)], s)
    for i in (0, 1):
        for j in (0, 1): a, c = -15.0 + 15 * i, -15.0 + 15 * j; P.face([V3((a, c, 16.0)), V3((a + 15, c, 16.0)), V3((a + 15, c + 15, 16.0)), V3((a, c + 15, 16.0))], [(0, 0), (1, 0), (1, 1), (0, 1)], t)
    P.face([V3((-7.8, -7.8, 24.0)), V3((7.8, -7.8, 24.0)), V3((7.8, 7.8, 24.0)), V3((-7.8, 7.8, 24.0))], [(0, 0), (1, 0), (1, 1), (0, 1)], t); g = gold(P); P.box(-4.6, 4.6, -16.9, -15.6, 4.6, 11.8, 0.4, g, "x")
    for z in (6.4, 8.2, 10.0): P.box(-3.6, 3.6, -17.05, -16.8, z - 0.25, z + 0.25, 0.1, P.m("dark"))
    c = Clay(); Q = lambda x, y, z: V3((x, y, 24 + z)); FAT = 1.17; tb = lambda path, rr, *a: c.tube(path, [q * FAT for q in rr] if hasattr(rr, "__len__") else rr * FAT, *a); bl = lambda q, rr, *a: c.blob(q, rr * 1.12, *a)      # a warrior, 34 high: weight on his right leg, the left one set forward, left fist raised, right hand on the hip
    tb([Q(-2.0, 0.6, 17.2), Q(-2.7, 0.2, 13), Q(-2.7, 0.1, 9.4), Q(-2.7, 0.7, 6.0), Q(-2.7, 1.0, 1.6)], [2.35, 2.2, 1.6, 1.75, 1.05], 12, 3); bl(Q(-2.9, -0.7, 1.0), 1.35, (0.85, 1.9, 0.7)); bl(Q(-2.7, 1.5, 6.6), 1.35, (1, 0.9, 1.5))
    tb([Q(2.0, 0.2, 17.0), Q(3.2, -2.0, 13.2), Q(3.7, -3.2, 9.8), Q(3.8, -2.2, 6.2), Q(3.9, -1.8, 1.7)], [2.35, 2.2, 1.6, 1.7, 1.0], 12, 3); bl(Q(4.2, -3.6, 1.0), 1.35, (0.85, 1.9, 0.7)); bl(Q(3.8, -1.4, 6.8), 1.3, (1, 0.9, 1.5))
    tb([Q(-0.2, 0.4, 16.6), Q(-0.3, 0.2, 19.6), Q(0, 0, 23.4), Q(0.1, 0.1, 26.6)], [3.3, 2.75, 3.6, 3.1], 14, 3); [bl(Q(q * 1.9, -2.2, 24.7), 2.1, (1.12, 0.5, 0.72)) for q in (-1, 1)]; [bl(Q(q * 0.85 - 0.2, -2.35, z), 0.95, (1, 0.6, 0.85)) for q in (-1, 1) for z in (18.6, 20.3, 22.0)]; [bl(Q(q * 2.9, 0.9, 22.8), 1.9, (0.8, 0.9, 1.5)) for q in (-1, 1)]
    tb([Q(-4.2, 0.3, 26.0), Q(-8.0, 0.8, 22.6), Q(-7.9, -0.2, 20.4), Q(-3.8, -2.0, 17.8)], [2.05, 1.5, 1.35, 1.0], 12, 3); bl(Q(-5.0, 0.3, 26.3), 2.35); bl(Q(-3.4, -2.2, 17.6), 1.15)
    tb([Q(4.4, 0.3, 26.0), Q(8.2, -0.4, 24.2), Q(8.9, -1.4, 26.6), Q(8.0, -2.0, 30.6)], [2.05, 1.6, 1.4, 1.05], 12, 3); bl(Q(5.2, 0.3, 26.3), 2.35); bl(Q(7.9, -2.1, 31.6), 1.6)
    tb([Q(0.1, 0.0, 26.8), Q(0.1, -0.4, 29.6)], [1.65, 1.45]); bl(Q(0, -0.6, 31.4), 2.1, (0.88, 1.0, 1.15)); bl(Q(0, 0.2, 32.0), 2.35, (0.95, 1.05, 1.0)); bl(Q(0, -2.6, 31.0), 0.42, (0.8, 1, 1.4)); [bl(Q(q * 0.8, -2.2, 31.9), 0.55, (1.2, 0.6, 0.5)) for q in (-1, 1)]; bl(Q(0, -2.0, 29.7), 0.9, (1, 0.8, 0.7))
    tb([Q(0, -2.4, 33.2), Q(0, -0.6, 34.7), Q(0, 1.6, 34.3), Q(0, 3.0, 32.0), Q(0, 3.2, 29.4)], [0.65, 1.0, 1.0, 0.8, 0.35], 9, 4)      # crest of the helmet
    c.lathe(Q(-0.1, 0.2, 0), [(0.02, 12.4), (4.6, 12.6), (4.5, 13.4), (3.7, 16.2), (3.35, 18.2), (0.02, 18.4)], 28, wob=lambda a, z: 0.07 * math.cos(9 * a) * (z < 15)); tb([Q(3.4 * math.cos(a) - 0.1, 3.1 * math.sin(a) + 0.2, 17.8) for a in np.linspace(0, tau, 21)], 0.6, 8)       # skirt, belt
    tb([Q(4.0, 1.0, 17.8), Q(5.6, 3.6, 11.4), Q(6.4, 5.0, 7.6)], [0.75, 0.65, 0.4], 9); tb([Q(3.6, 0.2, 19.0), Q(3.2, -0.8, 21.4)], [0.5, 0.6], 8)      # scabbard, hilt
    br = own(P, "blue_bronze", lambda: ramp_map("blue_bronze", ((8, 48, 70), (22, 92, 120), (52, 146, 178), (140, 216, 236)), 0.28, 44, 0.12, 0.45)); c.into(P, br, 0.27, 3, 7200, shade_uv(lambda p, n: 0.42 + 0.30 * n.z + 0.10 * max(0, -n.y))); return P

def eye_hand():
    P = Piece("Eye_Hand", 11); sk = own(P, "eye_flesh", lambda: ramp_map("eye_flesh", ((4, 40, 44), (10, 74, 72), (30, 104, 84), (98, 132, 50), (168, 192, 44), (228, 236, 122)), 0.38, 51, 0.12)); c = Clay(); r = np.random.default_rng(6)
    c.lathe((0, 0, 0), [(0.02, 0), (8.5, 0.0), (9.6, 1.2), (9.0, 5), (11.0, 10), (18, 16), (24.5, 22), (27, 28), (25.5, 33), (20, 36.5), (10, 37.5), (0.02, 37.8)], 40, lambda a, z: 0.035 * math.sin(5 * a + z * 0.3) + 0.02 * math.sin(9 * a - z * 0.2)); knots = []; tips = []
    for deg, up, k in ((-78, 0, 1.0), (-134, 9, 1.05), (180, 15, 1.08), (134, 9, 1.05), (78, 0, 1.0)):       # fingers, 0 = front
        a = math.radians(deg - 90); d = V3((math.cos(a), math.sin(a), 0)); q = lambda o, z: d * o + V3((0, 0, z)); F = [q(17, 26), q(26, 33 + up * 0.5), q(30.5, 43 + up), q(28.0, 52.5 + up), q(21.0, 56.0 + up), q(14.5, 52.0 + up)]
        c.tube(F, [8.5 * k, 7.6 * k, 6.4 * k, 6.2 * k, 5.4 * k, 3.6 * k], 14, 4); s = d.cross(V3((0, 0, 1)))
        for i, (o, z, R) in enumerate(((31.2, 43.5, 6.6), (27.5, 54.0, 6.4), (20.0, 57.6, 5.2))): c.blob(q(o, z + up) , R * k, (1.05, 1.05, 0.95)); knots.append(q(o, z + up + 3)); knots.append(q(o + 3.5, z + up - 1.5)); knots += [q(o, z + up) + d.cross(V3((0, 0, 1))) * sg * 4.5 for sg in (-1, 1)]
        for sg in (-1, 1): c.blob(q(22, 31 + up * 0.3) + s * sg * 5, 5.0)
        c.tube([q(16.5, 34 + up * 0.4), q(23.5, 44 + up), q(21.5, 50 + up)], [2.2, 2.0, 1.4], 8, 3); tips.append((q(14.8, 52.2 + up), d))
    E = V3((0, -7.5, 38.5)); look = Matrix.Rotation(math.radians(-50), 3, "X")      # in the middle of the palm, between the fingers, looking up and forward (user 2026-12-23: it sat on the front like a snout)
    W = lambda x, y, z: E + look @ V3((x, y, z)); c.blob(E + look @ V3((0, 11.5, 0)), 15.0, (1.35, 0.9, 1.15))
    for R1, R2, th, y in ((12.0, 7.4, 2.1, -4.4), (15.4, 10.8, 1.7, -1.6), (18.6, 13.8, 1.5, 1.8)): c.tube([W(R1 * math.cos(a), y - 0.6 * math.cos(2 * a) + 0.022 * (R1 * math.cos(a)) ** 2, R2 * math.sin(a) * (0.86 if math.sin(a) > 0 else 1.0)) for a in np.linspace(0, tau, 33)], [th * (1 + 0.25 * math.sin(3 * a)) for a in np.linspace(0, tau, 33)], 9)      # lids, folds
    for k in range(34): a = r.uniform(0, tau); z = r.uniform(9, 30); R = np.interp(z, (9, 16, 22, 28, 33), (10, 18, 24.5, 27, 25.5)); c.blob((R * math.cos(a), R * math.sin(a), z), r.uniform(1.5, 3.2), (1.2, 1.2, 0.8)); knots.append(V3((R * math.cos(a), R * math.sin(a), z + 1.5)))
    for k in range(10): a = tau * k / 10 + 0.2; c.tube([V3((R * math.cos(a + 0.12 * math.sin(z * 0.4 + k)), R * math.sin(a + 0.12 * math.sin(z * 0.4 + k)), z)) for z, R in ((1.0, 9.4), (6, 9.8), (11, 12.4), (17, 19.4), (23, 25.6), (29, 27.4))], [2.2, 1.7, 1.5, 1.5, 1.3, 0.8], 8, 2)      # sinews
    kn = np.array([tuple(q) for q in knots])
    def light(p, n): d = np.min(np.linalg.norm(kn - np.array(tuple(p)), axis=1)); return 0.16 + 0.22 * max(0, n.z) + 0.50 * math.exp(-(d / 3.6) ** 2) * (0.55 + 0.45 * max(0, n.z)) + 0.16 * max(0, math.sin(p.x * 0.62 + 1.3 * math.sin(p.z * 0.31)) * math.sin(p.y * 0.55 + p.z * 0.48)) + 0.05 * math.sin(p.x * 1.3) * math.sin(p.z * 1.1)
    c.into(P, sk, 0.66, 2, 6800, shade_uv(light, 1 / 40))
    def iris():
        n = 320; v, u = np.mgrid[0:n, 0:n] / n; d = np.hypot(u - .5, v - .5); a = np.arctan2(v - .5, u - .5); col = np.ones((n, n, 3)) * np.array([232., 230., 218.]); vein = np.clip(np.sin(a * 13 + 5 * np.sin(d * 22)) - 0.86, 0, 1) * 7 * np.clip((d - .24) * 5, 0, 1); col = col * (1 - 0.5 * vein[..., None]) + np.array([190., 60., 50.]) * 0.5 * vein[..., None]
        def put(m, k): return col * (1 - m[..., None]) + np.array(k, float) * m[..., None]
        s = lambda r_: np.clip((r_ - d) * 160, 0, 1); col = put(s(.160), (16, 14, 90)); col = put(s(.144) * (0.55 + 0.45 * np.sin(a * 26)), (52, 92, 214)); col = put(s(.095) * (0.5 + 0.5 * np.sin(a * 19 + 1)), (138, 84, 226)); col = put(s(.066), (6, 5, 14)); q = np.hypot(u - .45, v - .56); col = put(np.clip((.034 - q) * 160, 0, 1), (255, 255, 255)); return material("big_eye", col, 0.05)
    ey = own(P, "big_eye", iris); n, m = 36, 20; rows = []; uv = []
    for i in range(m + 1): t = math.pi * 0.62 * i / m; rows.append([W(11.6 * math.sin(t) * math.cos(tau * j / n), 3.4 - 10.4 * math.cos(t), 8.6 * math.sin(t) * math.sin(tau * j / n)) for j in range(n + 1)]); uv.append([(.5 + .5 * (i / m) * math.cos(tau * j / n), .5 + .5 * (i / m) * math.sin(tau * j / n)) for j in range(n + 1)])
    P.grid(rows, uv, ey, True); cl = plain(P, "glow_claw", (236, 246, 220), 0.25, 0, 0.04, 53, ((170, 215, 255), 1.1)); cb = plain(P, "glow_claw_root", (40, 110, 230), 0.3, 0, 0.06, 54, ((30, 90, 255), 0.8))
    for q, d in tips: P.tube(smooth_path([q + d * 0.5, q - d * 2.2 - V3((0, 0, 3.4)), q - d * 2.6 - V3((0, 0, 8.0)), q - d * 1.0 - V3((0, 0, 12.6))], 4), [2.7, 2.6, 2.5, 2.3, 2.1, 1.9, 1.7, 1.4, 1.1, 0.8, 0.5, 0.25, 0.06], cl, 11); P.lathe((0, 0, 0), [(3.4, -0.6), (3.3, 0.8), (2.6, 2.2)], cb, 16, M=Matrix.Translation(q + d * 0.4) @ (-d * 0.62 - V3((0, 0, 1))).to_track_quat("Z", "Y").to_matrix().to_4x4())
    return P, [("Blue", (0, -10, 56), 9.0)]
L = {"Dragon_Fire": dragon_fire, "Dragon_Orb": dragon_orb, "Knight": knight, "Armour_Stand": stand, "Eye_Hand": eye_hand}
for n, f in L.items():
    if ONLY and n not in ONLY.split(","): continue
    P = f(); P, m = P if isinstance(P, tuple) else (P, ()); done(P, m)
if objs: G.group_sheet(objs, "skulpturen" if not ONLY else "probe", float(os.environ.get("WIDE", "250")), (2200, 1500) if not ONLY else (1500, 1000), ((0, 24), (70, 16)), samples=16, gap=8, rows=2 if not ONLY else 1)
