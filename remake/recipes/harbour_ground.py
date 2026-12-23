"""GROUND OF THE MERCATOR HARBOUR (rooms 641 to 644): wet cobbles, quay wall, sand, sea.   python3 remake/tools/build_asset.py harbour_ground [ONLY=Name]
READ on the drawing 641: stones lie in a chequered lattice (16, 0) / (8, 8) = 128 square units each, rows run level across the picture; colours olive brown, dark green, blue, a pale blue wet edge, black joints.
Quay top z 0 (game 16), wall drawn 18.5 high to the foam (sea = game -2.5), here it goes on to -36.  A kerb of long stones, below it blocks with wet streaks, weed at the foot.
All pieces on the cell grid of 16, water side to -y, wall face at y 0:  Cobble_64 / Cobble_16 (middle = origin), Quay_64 / Quay_16 (floor y 0 .. 16 behind the wall), Quay_Corner (cell x -16 .. 0, y 0 .. 16, water to -y and +x;
an inner corner needs no piece, two straight ones meet there), Sand_Small / Sand_Big (bare earth between the cobbles), Sea_128 (material flow_sea: godot/flow.gd moves it, foam at everything that stands in it; tiles join without a seam)."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import bpy
import gameprop as G
from gameprop import Paint, material
from homeprops import Piece, tau
from joinery import own, plain
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; V3 = Vector; ONLY = os.environ.get("ONLY", ""); objs = []

HEIGHT = {}
def cobble(P):
    def make(n=1024):
        r = np.random.default_rng(81); y, x = (np.mgrid[0:n, 0:n] + .5) / n * 64; best = np.full((n, n), 99.); sec = best.copy(); who = np.zeros((n, n), int); S = [((i * 16 + 8 * (j % 2) + r.uniform(-1.3, 1.3)) % 64, (j * 8 + 4 + r.uniform(-1.1, 1.1)) % 64, r.uniform(-.5, .5), r.uniform(.90, 1.12), r.uniform(.88, 1.14)) for j in range(8) for i in range(4)]
        for k, (px, py, t, big, long_) in enumerate(S):
            dx = (x - px + 32) % 64 - 32; dy = (y - py + 32) % 64 - 32; a = math.pi / 4 + t; u, v = np.abs(dx * math.cos(a) + dy * math.sin(a)), np.abs(dy * math.cos(a) - dx * math.sin(a)); wob = 1 + .035 * np.sin(3 * np.arctan2(dy, dx) + 5 * t) + .025 * np.sin(5 * np.arctan2(dy, dx) + 9 * t); d = ((u * long_) ** 2.7 + (v / long_) ** 2.7) ** (1 / 2.7) / big * wob; new = d < best; sec = np.where(new, best, np.minimum(sec, d)); who = np.where(new, k, who); best = np.where(new, d, best)
        R = 6.5; own_ = np.clip((R - best) / 2.6, 0, 1); near = np.clip((sec - best - .35) / 1.7, 0, 1); e = own_ * near; dome = np.sqrt(np.clip(1 - (best / (R + .3)) ** 2.6, 0, 1)) * np.sqrt(1 - (1 - near) ** 2)      # every stone a round head of its own
        kinds = np.array([(98, 92, 66), (76, 90, 66), (72, 94, 100), (88, 94, 80), (66, 84, 84)], float); c = kinds[r.integers(0, 5, 32)] * r.uniform(.84, 1.08, (32, 1)); c = c[who]
        q = Paint(64, 64, (255, 255, 255), n // 64, .05, 82)
        def tile(s, seed):                                      # noise that repeats after 64
            g = np.random.default_rng(seed).uniform(-1, 1, (int(64 / s),) * 2); m = g.shape[0]; X, Y = x / s, y / s; i, j = X.astype(int), Y.astype(int); f = lambda t: t * t * (3 - 2 * t); a, b = f(X - i), f(Y - j); return (g[j % m, i % m] * (1 - a) + g[j % m, (i + 1) % m] * a) * (1 - b) + (g[(j + 1) % m, i % m] * (1 - a) + g[(j + 1) % m, (i + 1) % m] * a) * b
        N = tile(4, 1) * .5 + tile(1.6, 2) * .35 + tile(.5, 3) * .25; c = c * (1 + .16 * N)[..., None] * (.55 + .55 * dome)[..., None]
        wet = np.clip(np.exp(-((best - 4.9) / .85) ** 2) * near * (.42 + .8 * tile(8, 4)), 0, 1)[..., None] * .55; c = c * (1 - wet) + np.array((138, 186, 204), float) * wet                       # pale wet edge
        j = np.clip(1 - e * 2.6, 0, 1)[..., None]; c = c * (1 - j) + np.array((30, 32, 26), float) * (1 + .5 * N)[..., None] * j; moss = np.clip(1 - e * 1.5, 0, 1) * np.clip(.5 + tile(5, 5), 0, 1); c = c * (1 - .6 * moss[..., None]) + np.array((52, 74, 34), float) * .6 * moss[..., None]
        HEIGHT["h"] = np.clip(dome * np.clip(e * 3, 0, 1), 0, 1)[::2, ::2]
        return material("harbour_cobble", c, 0.42, normal=(dome * 1.0 + .045 * N) * 26.0)
    return own(P, "harbour_cobble", make)
def floor(P, x0, x1, y0, y1): P.face([V3((x0, y0, 0)), V3((x1, y0, 0)), V3((x1, y1, 0)), V3((x0, y1, 0))], [(a / 64, b / 64) for a, b in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], cobble(P))
def wallmap(P):
    def make():
        """64 wide (repeats), 40 high: v 0 = 38 below the quay.  Stone colour by height: olive and blue-grey above, a pale salt line at the water, weed below"""
        p = Paint(64, 40, (104, 102, 82), 12, .16, 83); z = p.y - 38; r = np.random.default_rng(12); X = p.x / 64 * tau; n1 = np.sin(3 * X + 2 * np.sin(z * .4)) * np.sin(2 * X + z * .5 + 1); n2 = np.sin(9 * X + 1.7 * np.sin(z * .9)) * np.sin(z * 1.1 + 4 * np.sin(2 * X))
        def mix(m, col): m = np.clip(m, 0, 1)[..., None]; p.c = p.c * (1 - m) + np.array(col, float) * m
        mix(.45 * n1, (82, 104, 116)); mix(.35 * n2, (124, 108, 74))
        for k in range(34):                                     # wet streaks running down from the kerb
            x, L, w = r.uniform(0, 64), r.uniform(5, 15), r.uniform(.25, .8); d = np.abs((p.x - x - .35 * np.sin(z * .8 + k) + 32) % 64 - 32); mix(np.exp(-(d / w) ** 2) * np.clip((z + 2 + L) / L, 0, 1) * np.clip(-z / 2, 0, 1) * r.uniform(.35, .75), (112, 172, 196) if k % 3 else (54, 74, 66))
        edge = -11.5 + 1.6 * n1 + 1.1 * n2; mix((edge - z) / 2.2 * .85, (46, 84, 46)); mix(np.clip((edge - z) / 2, 0, 1) * (.35 + .5 * n2), (84, 112, 44)); mix(np.exp(-((z + 17.2 + .5 * n1) / .7) ** 2) * .55, (176, 196, 188)); mix((-19 - z) / 9, (18, 44, 48)); return material("quay_wall", p.c, .5)
    return own(P, "quay_wall", make)
KERB = (120, 126, 118)
def kerb_mat(P): 
    def make():
        p = Paint(16, 16, KERB, 20, .13, 84); p.c *= (1 + .12 * p.noise(1.1))[..., None]; m = np.clip(p.noise(3.0) * .9, 0, 1)[..., None] * .5; p.c = p.c * (1 - m) + np.array((98, 138, 152), float) * m; m = np.clip(p.noise(2.2) - .35, 0, 1)[..., None] * .9; p.c = p.c * (1 - m) + np.array((74, 94, 50), float) * m; return material("quay_kerb", p.c, .42)
    return own(P, "quay_kerb", make)
def blocks(P, x0, x1, M, seed, ends=(0, 0), phase=0.0, back=(1.25, 1.25)):
    """wall of blocks in the plane y 0 between x0 and x1, seams match at every 16; ends = how far the last block runs on round a corner"""
    g = np.random.default_rng(seed); s = wallmap(P); z = -3.0; rows = (6.4, 5.6, 6.2, 5.2, 6.0, 6.6)
    for j, h in enumerate(rows):
        cuts = [x0]; x = x0
        while x < x1 - .1:                                       # two blocks for every 16, their joint wanders
            cuts += [x + 8 + (3.0 if j % 2 else -3.0) + g.uniform(-1.2, 1.2), x + 16]; x += 16
        if j % 2 == 0 and len(cuts) > 3: cuts = [c for i, c in enumerate(cuts) if not (i and i % 2 == 0 and i < len(cuts) - 1 and g.random() < .35)]
        for a, b in zip(cuts, cuts[1:]):
            a_ = a - ends[0] * (a == x0); b_ = b + ends[1] * (b == x1); o = g.uniform(0, .75); P.box(a_ + .13, b_ - .13, -o, 2.6, z - h + .13, z - .13, .55, s, "z", 64, off=(phase, 0), M=M)
        z -= h
    P.face([M @ V3(q) for q in ((x0 - back[0], 1.2, -39), (x1 + back[1], 1.2, -39), (x1 + back[1], 1.2, -1), (x0 - back[0], 1.2, -1))], [(0, 0), (1, 0), (1, .05), (0, .05)], s)
def kerb(P, x0, x1, M, seed, cut=(0, 0)):
    g = np.random.default_rng(seed); s = kerb_mat(P); n = max(1, round((x1 - x0) / 16)); w = (x1 - x0) / n
    for k in range(n):
        a, b = x0 + w * k, x0 + w * (k + 1); a += cut[0] * (k == 0); b -= cut[1] * (k == n - 1); P.box(a + .15, b - .15, -1.25 - g.uniform(0, .25), 5.2 + g.uniform(-.3, .3), -3.3, .55 + g.uniform(-.12, .16), .8, s, "x", 16, off=(g.uniform(0, 1), g.uniform(0, 1)), M=M)
def quay(L):
    P = Piece("Quay_%d" % L, 11); I = Matrix.Identity(4); floor(P, -L / 2, L / 2, 0, 16); blocks(P, -L / 2, L / 2, I, 20 + L); kerb(P, -L / 2, L / 2, I, 30 + L); return P
def corner():
    P = Piece("Quay_Corner", 13); I = Matrix.Identity(4); E = Matrix.Rotation(math.pi / 2, 4, "Z"); floor(P, -16, 0, 0, 16); blocks(P, -16, 0, I, 41, back=(1.25, 0)); blocks(P, 0, 16, E, 42, back=(0, 1.25)); kerb(P, -16, 0, I, 43, (0, 6.0)); kerb(P, 0, 16, E, 44, (6.0, 0))
    P.box(-6.2, 1.5, -1.5, 6.2, -3.4, .85, 1.0, kerb_mat(P), "x", 16, off=(.3, .6)); s = wallmap(P)
    for j, (z, h) in enumerate(((-3, 9.2), (-12.2, 8.4), (-20.6, 9.0), (-29.6, 7.0))): k = 5.4 if j % 2 else 3.6; P.box(-9 + k, .95, -.95, 9 - k, z - h + .13, z - .13, .8, s, "z", 64, off=(.13 * j, 0))       # corner stones, long and short in turn
    return P
def cob(L): P = Piece("Cobble_%d" % L, 3); floor(P, -L / 2, L / 2, -L / 2, L / 2); return P

def sand(name, W, D, seed):
    """bare earth where cobbles are missing (drawn in 641: two or three stones gone, the big one before the crates).  A flat sheet; its uv is no picture place: u = how high the earth stands (0 = not at all, 1 = over the
    heads of the stones).  godot/flow.gd compares that with the height of the cobbles below (second picture, emission): joints fill first, at the edge the stones look out."""
    P = Piece(name, seed); g = np.random.default_rng(seed); f = g.uniform(0, tau, 6)
    def make():
        p = Paint(32, 32, (134, 92, 56), 14, .20, 85); r = np.random.default_rng(4)
        for k in range(420): p.fill(p.disc(*r.uniform(.3, 31.7, 2), r.uniform(.12, .34)), ((174, 134, 88), (78, 54, 34), (150, 104, 62))[k % 3], .12, .85)
        m = material("harbour_earth", p.c, 1.0); h = HEIGHT["h"]; n = h.shape[0]; im = bpy.data.images.new("harbour_height", n, n, alpha=False); im.colorspace_settings.name = "Non-Color"; px = np.ones((n, n, 4), np.float32); px[:, :, :3] = h[..., None]; im.pixels.foreach_set(px.ravel()); im.pack()
        t = m.node_tree; x = t.nodes.new("ShaderNodeTexImage"); x.image = im; b = t.nodes["Principled BSDF"]; t.links.new(x.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.0; return m
    cobble(Piece("only for the height", 1)); s = own(P, "harbour_earth", make); n, m = 48, 8; edge = lambda a: 1 + .16 * math.sin(2 * a + f[0]) + .11 * math.sin(3 * a + f[1]) + .07 * math.sin(5 * a + f[2]); rows = []; uv = []
    for i in range(m + 1):
        t = i / m; k = 1 - t; rows.append([V3((W / 2 * k * edge(a) * math.cos(a), D / 2 * k * edge(a) * math.sin(a), .10)) for a in [tau * (j % n) / n for j in range(n + 1)]]); uv.append([(1.12 * min(1, t * min(W, D) / 2 / 8.0), .5)] * (n + 1))      # full height 8 units inside the edge
    P.grid(rows, uv, s); return P
def sea():
    P = Piece("Sea_128", 5)
    def make():      # still picture for Blender only, Godot puts its own moving sea on the name flow_sea
        n = 256; v, u = np.mgrid[0:n, 0:n] / n; k = .5 + .5 * np.sin(tau * (3 * (u - v) + .4 * np.sin(tau * 2 * (u + v)))) * np.sin(tau * (9 * (u + v) + .5 * np.sin(tau * 3 * (u - v)))); return material("flow_sea", np.array([0., 74., 112.]) * (1 - k)[..., None] + np.array([40., 116., 158.]) * k[..., None], .12)
    s = own(P, "flow_sea", make); n = 24; q = lambda i: -64 + 128 * i / n; P.grid([[V3((q(i), q(j), 0)) for i in range(n + 1)] for j in range(n + 1)], [[(i / n, j / n) for i in range(n + 1)] for j in range(n + 1)], s); return P

L = {"Cobble_64": lambda: cob(64), "Cobble_16": lambda: cob(16), "Quay_64": lambda: quay(64), "Quay_16": lambda: quay(16), "Quay_Corner": corner, "Sand_Small": lambda: sand("Sand_Small", 36, 26, 3), "Sand_Big": lambda: sand("Sand_Big", 112, 40, 7), "Sea_128": sea}
for n, f in L.items():
    if ONLY and n not in ONLY.split(","): continue
    P = f(); w = P.names.index("quay_wall") if "quay_wall" in P.names else -1; k = 0
    for F, s in zip(P.f, P.s):                                    # the wall picture is 64 wide and 40 high: v from the height itself
        if s == w: P.uv[k:k + len(F)] = [(u, (P.v[i][2] + 38.5) / 40) for (u, _), i in zip(P.uv[k:k + len(F)], F)]
        k += len(F)
    o = P.build(40); G.export(o, P.name); objs.append(o)
G.group_sheet([o for o in objs if o.name[:3] != "Sea"], "boden", 330, (1900, 900), ((0, 30),), samples=20, gap=10)
