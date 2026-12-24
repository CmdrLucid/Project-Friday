"""BIG THINGS of the room editor's cut-outs.   python3 remake/tools/build_asset.py big_things [ONLY=Name WIDE=200]
Water_Fall 48 x 175 and Lava_Fall 32 x 149 (before a wall, plane y = 0; material names flow_* are moved by godot/flow.gd, lava gives light), Fire_Demon (relief on a dark wall; the drawing is cut off at the room's
edge on the right, completed by symmetry), Great_Rug (Mir), Lighthouse (610, sizes as measured for lighthouse_611: body 118, parapet 127, eave 160, tip 182 over the ground; windows on -y, door on +x as drawn),
Rampart_Tower (castle garden: windowless brick tower with a ring of merlons, gate on +x), Big_Tree / Tree_House (512: trunk r 21 as measured; the drawn crown is an iso cheat, here a round one), door on -y."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G, homeprops as HP
from gameprop import Paint, material, smooth_path
from homeprops import Piece, tau
from joinery import plain, own, use, iron, gold, brass
from sculptkit import Clay, box_uv, shade_uv, ramp_map
from wallkit import sweep, arch_path, fill, disc
from stonemaps import field_stones, brickwork
from townkit import part, lamp, sun_stone, glow
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; objs = []; V3 = Vector; ONLY = os.environ.get("ONLY", "")
def done(P, marks=(), sharp=45): o = P.build(sharp); G.export(o, P.name, marks); objs.append(o)

def fall(name, W, H, lava):
    P = Piece(name, 3); C = ((255, 120, 16), (206, 26, 4), (255, 214, 90)) if lava else ((40, 92, 236), (16, 40, 170), (232, 244, 255)); r = np.random.default_rng(5 if lava else 6)
    def make():
        n = 256; v, u = np.mgrid[0:n, 0:n] / n; k = 0.5 + 0.5 * np.sin(tau * (u * 5 + 0.35 * np.sin(tau * v) + 0.2 * np.sin(tau * (2 * v + u)))) * np.cos(tau * (u * 3 + v)); f = np.clip(np.sin(tau * (u * 9 + 0.3 * np.sin(tau * v * 2))) * np.sin(tau * (v * 3 + u * 2)) - 0.35, 0, 1)[..., None]; c = np.array(C[1], float) * (1 - k)[..., None] + np.array(C[0], float) * k[..., None]; c = c * (1 - f) + np.array(C[2], float) * f; m = material("flow_lava" if lava else "flow_water", c, 0.5 if lava else 0.12)
        b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = ((1, .22, .02, 1) if lava else (.02, .08, .35, 1)); b.inputs["Emission Strength"].default_value = 0.8 if lava else 0.15; return m
    s = own(P, "flow_lava" if lava else "flow_water", make); nx, ny = 26, 30; d = lambda x, t: 1.8 + 1.2 * math.sin(x * 0.55 + 0.7 * math.sin(t * 5)) + 0.6 * math.sin(x * 1.3 + 2) + 5.0 * max(0, 1 - t * 6) ** 2 + 2.2 * max(0, (t - 0.94) / 0.06)
    P.grid([[V3((-W / 2 + W * i / nx + 0.5 * math.sin(j * 0.9) * (i in (0, nx)), -d(-W / 2 + W * i / nx, j / ny) * (1 if 0 < i < nx else 0.12), H * j / ny)) for i in range(nx + 1)] for j in range(ny + 1)], [[(W / 32 * i / nx, H / 64 * j / ny) for i in range(nx + 1)] for j in range(ny + 1)], s)
    P.grid([[V3((-W / 2 + W * i / nx, -d(-W / 2 + W * i / nx, 1) * (1 if 0 < i < nx else 0.12), H)) for i in range(nx + 1)], [V3((-W / 2 + W * i / nx, 0, H + 0.8)) for i in range(nx + 1)]], [[(W / 32 * i / nx, H / 64 + 0.03 * k) for i in range(nx + 1)] for k in (0, 1)], s)
    f = plain(P, "foam_lava" if lava else "foam_water", (255, 176, 60) if lava else (226, 240, 252), 0.6, 0, 0.06, 8, ((255, 120, 20), 0.9) if lava else ((150, 190, 255), 0.12))
    for k in range(24): x = -W / 2 + 1.5 + (W - 3) * (k + r.uniform(0, 1)) / 24; q = r.uniform(1.3, 2.9); P.blob((x, -6.0 - r.uniform(-1.5, 2.0), q * 0.3), q, f, (1.2, 1, 0.7), 9, 6, 0.08)
    return P, [("Lava", (0, -14, 24), 14.0)] if lava else []

def demon():
    P = Piece("Fire_Demon", 5); W, H = 84, 91
    def wall():
        p = Paint(W, H, (17, 15, 22), 7, 0.25, 9); r = np.random.default_rng(4)
        for k in range(46): a = tau * k / 46 + r.uniform(-0.05, 0.05); p.fill(p.line([(42 + 20 * math.cos(a), 46 + 18 * math.sin(a)), (42 + (30 + 14 * r.random()) * math.cos(a), 46 + (30 + 14 * r.random()) * math.sin(a))], 0.5), (46, 44, 56), 0.4, 0.7)
        return material("demon_wall", p.c, 0.9)
    w = own(P, "demon_wall", wall); P.box(-W / 2, W / 2, -1.6, 0, 0, H, 0.4, P.m("shade"), "x", special={"-y": w}); st = plain(P, "star_glow", (255, 214, 130), 0.4, 0, 0.02, 10, ((255, 180, 70), 1.6))
    for x, z in ((-37, 62), (-25, 82), (25, 82), (37, 62), (-37, 16), (-22, 7), (22, 7), (37, 16)):
        for q in ((2.3, 0.32), (0.32, 2.3)): P.blob((x, -1.8, z), 1.0, st, (q[0], 0.35, q[1]), 8, 5)
        P.blob((x, -1.9, z), 0.8, st, (1, 0.5, 1), 8, 5)
    c = Clay(); Q = lambda x, z, y=0.0: V3((x, -1.0 - y, z)); bl, tb = c.blob, c.tube
    bl(Q(0, 62, 3), 11.5, (1.0, 0.85, 1.05)); bl(Q(0, 53, 5), 8.5, (1.05, 0.9, 0.8)); bl(Q(0, 46.5, 6), 5.4, (1.2, 0.9, 0.7)); bl(Q(0, 34, 1.5), 15, (1.15, 0.6, 1.0)); bl(Q(0, 58.6, 12.4), 2.7, (1.15, 1, 0.85))
    for s in (-1, 1):
        bl(Q(s * 5.0, 66.4, 9.6), 3.6, (1.5, 0.9, 0.62), Matrix.Rotation(s * 0.42, 3, "Y")); bl(Q(s * 7.4, 55.4, 8.0), 4.2); bl(Q(s * 1.6, 58.0, 13.4), 1.2); tb([Q(s * 6.4, 69, 5), Q(s * 13.5, 75, 5), Q(s * 21, 73.5, 6), Q(s * 24, 66, 8), Q(s * 20.5, 60.5, 10), Q(s * 16.6, 63.0, 12)], [4.6, 4.3, 3.7, 3.0, 2.2, 0.9], 12, 5)      # ram's horns
        tb([Q(s * 3.4, 71, 6), Q(s * 5.0, 78, 5), Q(s * 4.4, 84.5, 4)], [2.4, 1.7, 0.5], 10, 3); tb([Q(s * 9.5, 60, 4), Q(s * 14.5, 57.5, 5), Q(s * 17.2, 53.5, 4)], [2.5, 1.6, 0.4], 10, 3)      # brow spike, ear
        bl(Q(s * 17, 42, 2.5), 8.6, (1, 0.8, 0.95)); tb([Q(s * 18, 41, 3), Q(s * 29, 37.5, 5.5), Q(s * 32, 30.5, 7.5), Q(s * 24.5, 27.5, 9.5), Q(s * 20, 29.0, 10.5)], [6.4, 5.2, 4.4, 3.8, 3.4], 12, 4); bl(Q(s * 19.5, 29.5, 11), 4.4, (1.1, 1, 0.7))
        for k in range(4): x = s * (15.4 + 3.0 * k); tb([Q(x, 29.5, 12), Q(x + s * 0.2, 32.6, 14.6), Q(x, 36.2, 13.6)], [1.5, 1.2, 0.3], 8, 2)      # claws round the flame
        for k in range(3): tb([Q(s * (3 + 5.2 * k), 40 - 2.2 * k, 9.6 - 1.2 * k), Q(s * (4.5 + 5.4 * k), 33 - 2 * k, 10.0 - 1.4 * k), Q(s * (2.5 + 4.6 * k), 26 - k, 8.6 - 1.4 * k)], [1.7, 1.6, 0.8], 8, 3)      # ribs
        for k in range(5): a = 0.5 + 0.42 * k; tb([Q(s * 13 * math.cos(a), 63 + 12 * math.sin(a), 1), Q(s * 22 * math.cos(a), 63 + 21 * math.sin(a), 1.5), Q(s * 27 * math.cos(a + 0.1), 62 + 26 * math.sin(a + 0.1), 1.0)], [2.3, 1.5, 0.3], 8, 2)      # mane
    tb([Q(x, 50.0 - 0.02 * x * x, 13.2 - 0.045 * x * x) for x in np.linspace(-7.4, 7.4, 9)], 1.25, 8); tb([Q(x, 45.4 + 0.035 * x * x, 12.4 - 0.05 * x * x) for x in np.linspace(-6.4, 6.4, 9)], 1.25, 8)
    dk = own(P, "demon_skin", lambda: ramp_map("demon_skin", ((20, 18, 26), (44, 42, 54), (92, 90, 110), (178, 176, 206)), 0.4, 11, 0.10)); c.into(P, dk, 0.62, 2, 7600, shade_uv(lambda p, n: 0.22 + 0.34 * max(0, n.z) + 0.22 * max(0, -n.y)))
    P.blob(Q(0, 47.7, 9.8), 1.0, P.m("shade"), (6.0, 2.4, 1.5), 16, 9); bn = plain(P, "demon_tooth", (226, 220, 200), 0.4, 0, 0.05, 12)
    for k in range(6): x = -5.0 + 2 * k; P.tube([Q(x, 49.6, 12.9 - 0.05 * x * x), Q(x, 46.8 - 0.9 * (k in (0, 5)), 13.3 - 0.05 * x * x)], [0.75, 0.08], bn, 7)
    e = plain(P, "demon_eye", (255, 150, 30), 0.2, 0, 0.03, 13, ((255, 96, 10), 2.2))
    for s in (-1, 1): P.blob(Q(s * 4.7, 62.6, 10.6), 1.9, e, (1.2, 0.8, 0.62), 14, 8)
    return P, [("Fire", tuple(Q(-19.6, 31.0, 11.4)), 15.0), ("Fire", tuple(Q(19.6, 31.0, 11.4)), 15.0), ("Light", (0, -26, 40), 1.0)]

def rug():
    P = Piece("Great_Rug", 7); W = 158
    def make():
        p = Paint(W, W, (122, 14, 12), 5, 0.06, 14); c = W / 2; Y = (196, 162, 34); D = (40, 12, 8); p.c *= (1 + 0.10 * np.sign(np.sin(p.x * tau / 1.6) * np.sin(p.y * tau / 1.6)))[..., None]; m = np.maximum(np.abs(p.x - c), np.abs(p.y - c)); dd = np.hypot(p.x - c, p.y - c); a = np.arctan2(p.y - c, p.x - c); s = np.where(np.abs(p.x - c) > np.abs(p.y - c), p.y, p.x)
        def band(d0, w, along, step):
            p.fill(np.abs(d0) - w / 2, D, 0.1); p.fill(np.abs(np.abs(d0) - w / 2) - 0.45, Y, 0.1); q = (along / step) % 1; p.fill(np.hypot((q - .5) * step, d0) - w * 0.24, Y, 0.12); p.fill(np.abs(np.abs(q - .5) * step - step * 0.42 + np.abs(d0) * 0.5) - 0.35 + 9 * (np.abs(d0) > w / 2 - 0.4), Y, 0.1)
        band(m - 74.5, 7, s, 6.58); band(m - 55, 6, s, 6.1); band(dd - 24, 7, a * 24, tau * 24 / 24); di = np.abs(p.x - c) + np.abs(p.y - c); p.fill(np.abs(di - 19) - 0.7 + 9 * (dd > 20), Y, 0.1); p.fill(np.abs(di - 16.4) - 0.4 + 9 * (dd > 20), Y, 0.1); band(dd - 7.0, 3.4, a * 7, tau * 7 / 10); p.fill(dd - 3.0, Y, 0.1); p.fill(dd - 1.7, D, 0.1)
        for k in range(4):
            b = k * math.pi / 2; x, y = c + 31 * math.cos(b), c + 31 * math.sin(b); p.fill(np.abs(np.abs(p.x - x) + np.abs(p.y - y) - 3.4) - 0.6, Y, 0.1); b += math.pi / 4; x, y = c + 64.6 * math.sqrt(2) * math.cos(b), c + 64.6 * math.sqrt(2) * math.sin(b); p.fill(np.abs(np.maximum(np.abs(p.x - x), np.abs(p.y - y)) - 5.0) - 0.6, Y, 0.1); p.fill(np.maximum(np.abs(p.x - x), np.abs(p.y - y)) - 2.6, (70, 8, 8), 0.1)
        return material("great_rug", p.c, 0.95)
    HP.cloth_patch(P, own(P, "great_rug", make), -79, 79, -79, 79, 0, 0.45, 0.07, 40, 40); return P

def roof(P, w, z0, z1, slot, n=12):     # four sided roof in courses of tiles, each a step
    for k in range(n):
        a, b = w * (1 - k / n) + 0.25, w * (1 - (k + 1) / n) + 0.25; h0, h1 = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
        for t in range(4):
            M = Matrix.Rotation(math.pi / 2 * t, 4, "Z"); u = a / 16; P.face([M @ V3(q) for q in ((-a, -a, h0), (a, -a, h0), (a, -a, h0 + 0.7), (-a, -a, h0 + 0.7))], [(-u, 0), (u, 0), (u, .04), (-u, .04)], slot); P.face([M @ V3(q) for q in ((-a, -a, h0 + 0.7), (a, -a, h0 + 0.7), (b, -b, h1 + 0.1), (-b, -b, h1 + 0.1))], [(-u, 0), (u, 0), (b / 16, .25), (-b / 16, .25)], slot)
    P.face([V3((-w, -w, z0)), V3((-w, w, z0)), V3((w, w, z0)), V3((w, -w, z0))], [(0, 0), (0, 3), (3, 3), (3, 0)], P.m("dark"))
def door_dark(P, x, yc, w, z0, zs, rise, st, side="+x"):
    M = Matrix.Translation((x, yc, z0)) @ Matrix.Rotation(math.pi / 2 if side == "+x" else 0, 4, "Z"); i = len(P.v); q = arch_path(w, 0, zs, rise, 12); fill(P, q, 0.25, plain(P, "hole_dark", (16, 15, 17), 0.98, 0, 0.1, 6)); sweep(P, q[::-1], [(-0.6, 0), (2.6, 0), (2.4, 1.4), (1.4, 2.2), (-0.6, 1.6)][::-1], st); P.v[i:] = [tuple(M @ V3(v)) for v in P.v[i:]]
def lighthouse_head(P, dark, p2):
    for t in range(4): M = Matrix.Rotation(math.pi / 2 * t, 4, "Z"); P.box(-24, 24 - 3, -24, -21, 118, 127, 0.7, p2, "x", 32, M=M)
    f = own(P, "light_floor", lambda: field_stones("light_floor", (120, 122, 86), (70, 76, 48), 6.5, 5, n=256, moss=(60, 112, 62))); P.box(-21.2, 21.2, -21.2, 21.2, 117, 119.2, 0.2, f, "x", 32)
    for x in (-21.6, 21.6):
        for y in (-21.6, 21.6): P.box(x - 2.2, x + 2.2, y - 2.2, y + 2.2, 118, 161, 0.7, p2, "z", 32)
    for t in range(4):
        M = Matrix.Rotation(math.pi / 2 * t, 4, "Z"); i = len(P.v); P.box(-20, 20, -23.6, -19.8, 155.5, 160.5, 0.5, p2, "x", 32)
        for sg in (-1, 1):
            q = [(sg * 19.6, 155.8), (sg * 19.6, 143)] + [(sg * (8 + 11.6 * math.cos(a) ** 0.9 if math.cos(a) > 0 else 8), 143 + 12.8 * math.sin(a)) for a in np.linspace(0.12, math.pi / 2, 8)]; F = [V3((a, -23.0, b)) for a, b in q]; B = [V3((a, -20.4, b)) for a, b in q]; F, B = (F, B) if sg > 0 else (F[::-1], B[::-1]); U = [(v.x / 32, v.z / 32) for v in F]
            c0 = V3((sg * 19.6, -23.0, 155.8)); C1 = V3((sg * 19.6, -20.4, 155.8)); g = q[1:]
            for a, b in zip(g, g[1:]):
                a3, b3 = V3((a[0], -23.0, a[1])), V3((b[0], -23.0, b[1])); a4, b4 = a3 + V3((0, 2.6, 0)), b3 + V3((0, 2.6, 0)); T = [c0, b3, a3] if sg > 0 else [c0, a3, b3]; P.face(T, [(v.x / 32, v.z / 32) for v in T], p2); T = [C1, a4, b4] if sg > 0 else [C1, b4, a4]; P.face(T, [(v.x / 32, v.z / 32) for v in T], p2); T = [a3, b3, b4, a4] if sg > 0 else [b3, a3, a4, b4]; P.face(T, [(0, 0), (.1, 0), (.1, .1), (0, .1)], p2)
        P.v[i:] = [tuple(M @ V3(v)) for v in P.v[i:]]
    def tiles(): p = Paint(16, 16, (134, 136, 128), 24, 0.10, 16); r = np.random.default_rng(2); j = (p.y / 4).astype(int); xs = (p.x + (j % 2) * 2) % 16; i = (xs / 4).astype(int); T = r.uniform(0.78, 1.18, (4, 4))[j % 4, i]; u = xs % 4 - 2; v = p.y % 4; e = v - (0.5 + 0.5 * (np.abs(u) / 2) ** 2.5 * 1.6); p.c *= (T * (0.82 + 0.10 * v))[..., None]; p.fill(np.minimum(np.abs(e), 9) - 0.22, (46, 48, 40), 0.12); p.fill(np.abs(np.abs(u) - 2) - 0.10 + 9 * (v < 1.4), (60, 62, 52), 0.1); return material("roof_tiles", p.c, 0.85)
    roof(P, 25, 160.4, 182, own(P, "roof_tiles", tiles)); P.blob((0, 0, 182.6), 1.5, p2, n=12, m=8)
    k = 39.0 / 141.0                   # the lantern of rooms 627 / 628 at the size of the town map (user 2026-12-23: the Sun Stone in its glass, no fire); while it is stolen: broken glass, no stone
    with part(P, Matrix.Translation((0, 0, 118.9)) @ Matrix.Scale(k, 4)):
        lamp(P, dark, 32)
        if not dark:
            with part(P, Matrix.Translation((0, 0, 25.2)) @ Matrix.Scale(1.5, 4)): sun_stone(P)
            glow(P)
def lighthouse_trunk():
    """the tower below the lantern room, for the view from up there (room 627): the head is Lantern_Room"""
    P, m = lighthouse(True, True); P.name = "Lighthouse_Trunk"; return P, []
def lighthouse(dark=False, trunk=False):
    P = Piece("Lighthouse_Dark" if dark else "Lighthouse", 9); s = own(P, "light_stone", lambda: field_stones("light_stone", (196, 196, 186), (112, 112, 88), 5.2, 3)); p2 = plain(P, "light_plaster", (208, 208, 198), 0.9, 0, 0.12, 15, size=16); w = 23.4
    P.box(-24, 24, -24, 24, 0, 5, 0.9, s, "z", 32); P.box(-w, w, -w, w, 4.8, 116, 1.4, s, "z", 32)
    if not trunk: P.box(-24, 24, -24, 24, 115.4, 118.4, 0.8, p2, "x", 32); lighthouse_head(P, dark, p2)
    w = 23.4
    sky = plain(P, "tower_glass", (62, 150, 240), 0.08, 0, 0.05, 17, ((60, 150, 255), 0.35))
    for z in (28, 76):       # the two niches with a blue pane
        q = arch_path(9.0, z, z + 9, 4.4, 12); i = len(P.v); fill(P, q, 0.4, sky); sweep(P, q[::-1], [(-0.8, 0), (2.4, 0), (2.2, 1.4), (1.2, 2.0), (-0.8, 1.4)][::-1], p2); P.box(-6.6, 6.6, -3.0, 0, z - 2.6, z, 0.6, p2, "x"); P.board(-0.4, 0.4, -0.9, 0, z, z + 13, "dark", "z", 0.15); P.board(-4.4, 4.4, -0.9, 0, z + 6.0, z + 6.8, "dark", "x", 0.15); P.v[i:] = [(x, y - w, h) for x, y, h in P.v[i:]]
    door_dark(P, w, 0, 15, 0, 22, 7, p2); return P, [] if dark else [("Sun", (0, 0, 131), 20.0)]

def rampart():
    P = Piece("Rampart_Tower", 11); b = own(P, "keep_brick", lambda: brickwork("keep_brick", (128, 128, 130), (34, 36, 38), 8, 4, 5, moss=(44, 84, 56))); s = plain(P, "keep_stone", (146, 146, 148), 0.9, 0, 0.13, 18, size=16); X, Y = 24, 32; P.box(-X, X, -Y, Y, 0, 222, 0.8, b, "z", 32); P.box(-X - 0.4, X + 0.4, -Y - 0.4, Y + 0.4, 0, 3.4, 0.7, s, "x", 32)
    P.box(0, 14, -Y - 1.0, -Y + 1, 0, 226, 0.7, s, "z", 32); P.box(-X - 0.6, X + 0.6, -Y - 0.6, Y + 0.6, 219, 223, 0.7, s, "x", 32); P.box(-X + 14, X - 14, -Y + 14, Y - 14, 222, 224, 0.2, s, "x", 32)
    def top(): p = Paint(16, 16, (150, 150, 152), 16, 0.12, 19); p.fill(np.abs(p.rect(2.0, 2.0, 14, 14)) - 0.7, (212, 214, 214), 0.12); p.fill(np.abs(p.rect(5.2, 5.2, 10.8, 10.8)) - 0.6, (212, 214, 214), 0.12); p.fill(p.rect(6.6, 6.6, 9.4, 9.4), (92, 92, 96), 0.12); return material("merlon_top", p.c, 0.92)
    t = own(P, "merlon_top", top)
    for i in range(3):
        for j in range(4):
            if i == 1 and j in (1, 2): continue
            x, y = -16 + 16 * i, -24 + 16 * j; h = 238 + 0.25 * ((i * 7 + j * 3) % 3); P.box(x - 7.75, x + 7.75, y - 7.75, y + 7.75, 222.5, h, 0.8, s, "z", 32, off=(i * .3, j * .2)); P.face([V3((x - 6.9, y - 6.9, h + 0.02)), V3((x + 6.9, y - 6.9, h + 0.02)), V3((x + 6.9, y + 6.9, h + 0.02)), V3((x - 6.9, y + 6.9, h + 0.02))], [(0, 0), (1, 0), (1, 1), (0, 1)], t)
    ir = plain(P, "iron2", (72, 74, 80), 0.42, 0.35, 0.10, 4); dk = plain(P, "hole_dark", (16, 15, 17), 0.98, 0, 0.1, 6); y0, y1 = -7, 7      # the gate towards +x
    P.box(X - 0.5, X + 1.4, y0 - 2.4, y0, 0, 33, 0.5, s, "z", 32); P.box(X - 0.5, X + 1.4, y1, y1 + 2.4, 0, 33, 0.5, s, "z", 32); P.box(X - 0.5, X + 1.8, y0 - 3, y1 + 3, 32, 36, 0.6, s, "y", 32); P.box(X - 0.4, X + 0.3, y0, y1, 0, 32.4, 0.05, dk); P.box(X - 0.5, X + 1.0, y0, y1, 52, 66, 0.7, s, "y", 32)
    for k in range(7): y = y0 + 1 + 2 * k; P.tube([V3((X + 0.9, y, 0.3)), V3((X + 0.9, y, 32.4))], 0.62, ir, 8)
    for z in (5, 14, 23, 31): P.box(X + 0.5, X + 1.5, y0, y1, z - 0.6, z + 0.6, 0.2, ir, "y")
    def flag(): p = Paint(14, 15, (198, 26, 26), 20, 0.06, 8); Yl = (240, 196, 62); p.fill(np.abs(p.rect(0.7, 0.7, 13.3, 14.3)) - 0.25, (250, 146, 132), 0.06); [p.fill(p.poly([(7 + q * x, y) for x, y in ((0.7, 9.6), (2.0, 11.6), (4.6, 12.6), (5.3, 11.4), (5.1, 7.6), (4.4, 5.0), (3.9, 6.4), (3.2, 4.0), (2.7, 5.8), (1.9, 3.6), (1.5, 5.8), (0.7, 6.2))]), Yl) for q in (-1, 1)]; p.fill(p.poly([(7, 12.6), (7.9, 11.4), (7.7, 9.6), (8.2, 7.4), (7, 3.0), (5.8, 7.4), (6.3, 9.6), (6.1, 11.4)]), (246, 236, 214)); return material("Banner_Crest_cloth", p.c, 0.9)
    fl = own(P, "Banner_Crest_cloth", flag); n = 12; P.grid([[V3((X + 1.7 + 0.45 * (1 + math.sin(tau * 1.5 * i / n)) * (1 - j / 8), -7 + 14 * i / n, 37 + 15 * j / 8)) for i in range(n + 1)] for j in range(9)], [[(i / n, j / 8) for i in range(n + 1)] for j in range(9)], fl); P.tube([V3((X + 2.0, -8.4, 52.4)), V3((X + 2.0, 8.4, 52.4))], 0.65, ir, 9); return P

def tree(name, house):
    P = Piece(name, 13); r = np.random.default_rng(8); c = Clay(); c.lathe((0, 0, 0), [(0.02, 0), (28, 0), (25.5, 4), (22.5, 12), (21, 26), (20.4, 48), (21.5, 66), (24.5, 82), (18, 92), (0.02, 93)], 48, lambda a, z: 0.035 * math.sin(9 * a + 0.05 * z) + 0.025 * math.sin(17 * a - 0.04 * z + 1) + 0.02 * math.sin(5 * a + 0.09 * z))
    roots = (-2.35, -1.05, -0.35, 0.55, 1.5, 2.5) if house else (-1.75, -0.95, -0.2, 0.7, 1.6, 2.6)
    for k, a in enumerate(roots): L = 50 + 10 * math.sin(k * 2.3); d = V3((math.cos(a), math.sin(a), 0)); e = V3((math.cos(a + 0.30 * (-1) ** k), math.sin(a + 0.30 * (-1) ** k), 0)); c.tube([d * 15 + V3((0, 0, 20)), d * 25 + V3((0, 0, 9)), d * 35 + V3((0, 0, 4.0)), e * L * 0.92 + V3((0, 0, 2.0)), e * (L + 9) + V3((0, 0, 0.4))], [9, 7.6, 5.6, 3.6, 1.0], 12, 4)
    for k in range(6): a = tau * k / 6 + 0.4; d = V3((math.cos(a), math.sin(a), 0)); c.tube([d * 11 + V3((0, 0, 74)), d * 34 + V3((0, 0, 96)), d * 66 + V3((0, 0, 108 + 6 * math.sin(k)))], [10, 6.5, 3.0], 10, 3)
    def bark(): return ramp_map("tree_bark", ((40, 22, 10), (88, 52, 20), (140, 90, 34), (190, 138, 60)), 0.92, 21, 0.16)
    bk = own(P, "tree_bark", bark); st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(max(0, min(1, (x - a) / (b - a)))); inside = lambda x, z: st(1.0, -0.6, max(abs(x) - 8.6, 0) if z < 26 else math.hypot(x, z - 26) - 8.6) if z < 40 else 0
    def push(p, n): 
        a = math.atan2(p.y, p.x); g = 0.9 * math.sin(26 * a + 1.8 * math.sin(p.z * 0.11) + 0.02 * p.z) * (1 if 4 < p.z < 90 else 0.3); q = p + n * g
        if house and p.y < -8: k = inside(p.x, p.z); q.y += 11.5 * k; q -= n * g * k
        return q
    c.into(P, bk, 1.05, 2, 5200, shade_uv(lambda p, n: 0.42 + 0.24 * math.sin(26 * math.atan2(p.y, p.x) + 1.8 * math.sin(p.z * 0.11) + 0.02 * p.z) + 0.12 * n.z, 1 / 48), push=push)
    if house: q = arch_path(18.6, 0.3, 26, 9.0, 12); i = len(P.v); fill(P, q, 0, plain(P, "hole_dark", (16, 15, 17), 0.98, 0, 0.1, 6)); P.v[i:] = [(x, y - 14.0, z) for x, y, z in P.v[i:]]; P.tube(smooth_path([V3((x * 1.12, -21.6 - 0.8 * math.sin(z * 0.2), z + (1.4 if z > 26 else 0))) for x, z in q], 2), 2.1, bk, 9)
    def leaves():       # overlapping leaves, dark between, light at the tips
        n = 384; rr = np.random.default_rng(3); y, x = np.mgrid[0:n, 0:n] / n; col = np.ones((n, n, 3)) * np.array([10., 44., 24.])
        for k in range(230):
            px, py = rr.uniform(0, 1, 2); a = -math.pi / 2 + rr.normal(0, 0.5); L = rr.uniform(0.10, 0.15); dx = (x - px + 0.5) % 1 - 0.5; dy = (y - py + 0.5) % 1 - 0.5; u = (dx * math.cos(a) + dy * math.sin(a)) / L; v = (-dx * math.sin(a) + dy * math.cos(a)) / L; w = 0.40 * np.sin(math.pi * np.clip(u, 0, 1) ** 0.7); m = (u > 0) & (u < 1) & (np.abs(v) < w); e = np.clip((w - np.abs(v)) / 0.07, 0, 1); t = rr.uniform(0.8, 1.15); f = np.array([24., 104., 46.]) * (1 - u)[..., None] + np.array([84., 196., 84.]) * u[..., None]; f = f * (t * (0.35 + 0.65 * e) * (1 - 0.25 * np.exp(-(v / 0.05) ** 2)))[..., None]; col = np.where(m[..., None], f, col)
        return material("tree_leaves", col, 0.7)
    lf = own(P, "tree_leaves", leaves); lm = plain(P, "leaf_light", (74, 178, 76), 0.65, 0, 0.12, 22); ld = plain(P, "leaf_mid", (34, 122, 54), 0.7, 0, 0.12, 23); clumps = []
    def clump(q, R, n=13, m=8):
        i = len(P.v); K = [(r.normal(size=3) * 2.4, r.uniform(0, 6.28)) for _ in range(4)]; rows = []; uv = []; o = r.random(2)
        for a in range(m + 1):
            t = math.pi * a / m; row = []; u = []
            for b in range(n + 1): f = tau * (b % n) / n; d = V3((math.sin(t) * math.cos(f), math.sin(t) * math.sin(f), -math.cos(t))); k = 1 + 0.13 * sum(math.sin(d.x * g[0] + d.y * g[1] + d.z * g[2] + h) for g, h in K) / 1.6; row.append(q + V3((d.x, d.y, d.z * 0.74)) * R * k); u.append((o[0] + b / n * R * 0.13, o[1] + a / m * R * 0.065))
            rows.append(row); uv.append(u)
        P.grid(rows, uv, lf)
        for b in range(9):      # single leaves break the outline
            f = r.uniform(0, tau); e = r.uniform(-0.5, 0.75); d = V3((math.cos(f) * math.cos(e), math.sin(f) * math.cos(e), math.sin(e))); p0 = q + V3((d.x, d.y, d.z * 0.74)) * R * 0.95; ax = (d + V3((0, 0, -0.75))).normalized(); s = ax.cross(d).normalized(); L = r.uniform(7, 10); A = [p0, p0 + ax * L * 0.45 + s * L * 0.27 + d * 1.0, p0 + ax * L + d * 0.4, p0 + ax * L * 0.45 - s * L * 0.27 + d * 1.0]; w = lm if d.z > 0.1 or b % 2 else ld; P.face(A, [(.1, 0), (.4, .5), (.1, 1), (0, .5)], w); P.face(A[::-1], [(.1, 0), (.4, .5), (.1, 1), (0, .5)][::-1], w)
        clumps.append((q, R))
    clump(V3((0, 0, 122)), 46, 18, 10)
    for ring, (rad, z, R, n) in enumerate(((58, 134, 34, 7), (86, 112, 31, 11), (52, 104, 28, 7), (112, 118, 22, 13), (30, 156, 28, 4))):
        for k in range(n): a = tau * (k + 0.5 * (ring % 2)) / n + r.uniform(-0.12, 0.12); clump(V3(((rad + r.uniform(-6, 6)) * math.cos(a), (rad + r.uniform(-6, 6)) * math.sin(a), z + r.uniform(-7, 7))), R * r.uniform(0.88, 1.12))
    ap = plain(P, "apple", (196, 24, 16), 0.2, 0, 0.12, 24)
    for a, rad, z in ((-1.9, 96, 92), (-1.2, 78, 84), (-0.4, 104, 96), (0.5, 88, 86), (1.5, 98, 92), (2.4, 82, 84), (3.2, 104, 95), (-2.7, 70, 80)): q = V3((rad * math.cos(a), rad * math.sin(a), z)); P.blob(q, 4.6, ap, (1, 1, 0.92), 14, 9); P.tube([q + V3((0, 0, 3.8)), q + V3((0.6, 0, 7.5)), q + V3((0.2, 0, 13))], 0.5, P.m("dark"), 6)
    return P
L = {"Water_Fall": lambda: fall("Water_Fall", 48, 175, False), "Lava_Fall": lambda: fall("Lava_Fall", 32, 149, True), "Fire_Demon": demon, "Great_Rug": rug, "Lighthouse_Trunk": lighthouse_trunk, "Lighthouse": lighthouse, "Lighthouse_Dark": lambda: lighthouse(True), "Rampart_Tower": rampart, "Big_Tree": lambda: tree("Big_Tree", False), "Tree_House": lambda: tree("Tree_House", True)}
for n, f in L.items():
    if ONLY and n not in ONLY.split(","): continue
    P = f(); P, m = P if isinstance(P, tuple) else (P, ()); done(P, m)
if objs: G.group_sheet(objs, "gross" if not ONLY else "probe", float(os.environ.get("WIDE", "1150")), (2200, 1500), ((0, 20),), samples=16, gap=24, rows=2 if not ONLY else 1)
