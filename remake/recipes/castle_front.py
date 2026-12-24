"""THE FRONT OF MERCATOR CASTLE (room 31, 2026-12-24).   python3 remake/tools/build_asset.py castle_front
Measured on the picture 31 (U = x - y + 1184, V = (x + y) / 2 + 192 - z): face at y 272 from x 160 to 800, cornice 168 to 176, green rolls of the roof up to 198, belt between the storeys 88 to 96; tower x 432 to 528, its face 32 in front, cornice 224 to 236.
Windows (blue panes, gilded crown) 100, 133, 181 (both storeys) and 260 (upper one) beside the middle; portal 26 x 52 above three steps of pale blocks; dressed grey stone with pale pilasters; back and roof ours.
Piece: front to -y, face at y 0, foot z 0, middle x 0 = (480, 272) of the map."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "lib")]
import gameprop as G
from gameprop import Paint, material
from homeprops import Piece, tau
from joinery import own, plain
from groundkit import tilenoise
from mathutils import Vector as V3, Matrix
G.start()
def stone(P):
    def make():
        p = Paint(64, 64, (122, 124, 122), 8, .0, 41); t = tilenoise(p.x, p.y, 64); p.c *= (1 + .09 * t(18, 1) + .07 * t(5, 2) + .05 * t(1.2, 3))[..., None]; m = np.clip(t(9, 5) - .55, 0, 1)[..., None] * .9; p.c = p.c * (1 - m) + np.array((84, 102, 78), float) * m; return material("palace_stone", p.c, .92, normal=(t(5, 2) + .6 * t(1.2, 3)) * .7)
    return own(P, "palace_stone", make)
def blocks(P):
    def make(): p = Paint(32, 32, (176, 176, 166), 16, .06, 42); t = tilenoise(p.x, p.y, 32); p.c *= (1 + .08 * t(6, 1) + .06 * t(1.4, 2))[..., None]; return material("palace_block", p.c, .9, normal=t(1.4, 2) * .6)
    return own(P, "palace_block", make)
pale = lambda P: plain(P, "palace_pale", (190, 190, 180), .75, 0, .06, 43); dark = lambda P: plain(P, "palace_dark", (78, 82, 74), .85, 0, .08, 44); olive = lambda P: plain(P, "palace_belt", (112, 98, 52), .7, 0, .08, 45); gilt = lambda P: plain(P, "palace_gilt", (206, 148, 48), .42, .55, .08, 46); green = lambda P: plain(P, "palace_sash", (46, 92, 50), .6, 0, .08, 47)
roll = lambda P: plain(P, "palace_tile", (22, 104, 62), .38, 0, .12, 48); seam = lambda P: plain(P, "palace_seam", (92, 168, 120), .5, 0, .08, 49); glass = lambda P: plain(P, "palace_glass", (58, 128, 176), .12, .2, .10, 50); lead = lambda P: plain(P, "palace_lead", (196, 176, 92), .5, .3, .06, 51)
I = Matrix.Identity(4)
def wall(P, a, b, z0, z1, y, holes=(), M=I):
    """plain face with openings (x0, x1, z0, z1)"""
    xs = sorted({a, b} | {q for h in holes for q in h[:2]}); zs = sorted({z0, z1} | {q for h in holes for q in h[2:]})
    for u, v in zip(xs, xs[1:]):
        for p, q in zip(zs, zs[1:]):
            if any(h[0] <= u and v <= h[1] and h[2] <= p and q <= h[3] for h in holes): continue
            P.face([M @ V3((u, y, p)), M @ V3((v, y, p)), M @ V3((v, y, q)), M @ V3((u, y, q))], [(u / 64, p / 64), (v / 64, p / 64), (v / 64, q / 64), (u / 64, q / 64)], stone(P))
def cornice(P, a, b, z, M=I, y=0.0):
    """belt: dark olive band with gilded brackets, pale edge above it; top at z"""
    P.box(a, b, y - 1.6, y + 1, z - 8, z - 2.6, .4, olive(P), "x", 32, M=M); P.box(a - .6, b + .6, y - 4.2, y + 1, z - 2.8, z, .8, pale(P), "x", 32, M=M); P.box(a, b, y - 2.4, y + 1, z - 9.4, z - 7.6, .5, dark(P), "x", 32, M=M); n = max(2, round((b - a) / 16))
    for k in range(n): x = a + (b - a) * (k + .5) / n; P.box(x - 1.3, x + 1.3, y - 3.4, y, z - 7.6, z - 2.6, .6, gilt(P), "z", 16, M=M)
def roof(P, a, b, z, M=I, y=0.0, deep=14.0):
    """thick green rolls, one beside the other, over the edge of the roof"""
    n = max(2, round((b - a) / 16)); w = (b - a) / n
    for k in range(n):
        x = a + w * k; rows = []
        for i in range(9):
            t = math.pi / 2 * i / 8; yy, zz = y + 1 - 4.4 * math.cos(t) + deep * (1 - math.cos(t)) * .55, z + 22 * math.sin(t); rows.append([M @ V3((x + w * j / 6, yy - .9 * math.sin(math.pi * j / 6), zz + 1.1 * math.sin(math.pi * j / 6) * (.3 + math.sin(t)))) for j in range(7)])
        P.grid(rows, [[(j / 6 * .5, i / 8) for j in range(7)] for i in range(9)], roll(P)); P.tube([r[0] + (M.to_3x3() @ V3((0, -.2, .2))) for r in rows], .55, seam(P), 6)
    P.box(a, b, y - 3.8, y - 1.6, z - .2, z + 1.6, .6, seam(P), "x", 32, M=M)
def window(P, x, z, w=20.0, h=42.0, M=I, y=0.0, crown=True, nx=4, nz=6):
    a, b = x - w / 2, x + w / 2; P.face([M @ V3(q) for q in ((a, y + 3, z), (b, y + 3, z), (b, y + 3, z + h), (a, y + 3, z + h))], [(0, 0), (w / 32, 0), (w / 32, h / 32), (0, h / 32)], glass(P))
    for q in ((a - 1.6, a + 1.2, z - 1.5, z + h), (b - 1.2, b + 1.6, z - 1.5, z + h)): P.box(q[0], q[1], y - 1.2, y + 3.2, q[2], q[3], .5, green(P), "z", 16, M=M)
    for q in ((a - .1, a + .9), (b - .9, b + .1)): P.box(q[0], q[1], y - 1.7, y, z, z + h, .3, gilt(P), "z", 16, M=M)
    P.box(a - 3, b + 3, y - 3, y + 3.2, z - 3.4, z - .6, .8, green(P), "x", 16, M=M); P.box(a - 1.6, b + 1.6, y - 2.4, y, z - .9, z + .6, .4, gilt(P), "x", 16, M=M)
    for k in range(1, nx): u = a + w * k / nx; r = .75 if k * 2 == nx else .4; P.box(u - r, u + r, y + 1.4, y + 3.1, z, z + h, .15, lead(P), "z", 16, M=M)
    for k in range(1, nz): v = z + h * k / nz; P.box(a, b, y + 1.6, y + 3.1, v - .4, v + .4, .15, lead(P), "x", 16, M=M)
    if not crown: P.box(a - 2, b + 2, y - 1.4, y + 3.2, z + h - .4, z + h + 2, .5, green(P), "x", 16, M=M); return
    crest(P, x, z + h, w, M, y)
def crest(P, x, z, w, M=I, y=0.0):
    """gilded crown: a swung gable with two volutes, a shell in the middle and drops at the sides"""
    s = gilt(P); pts = [V3((x + w / 2 * 1.18 * math.cos(t), y - 1.8, z + 1.5 + 8.5 * math.sin(t))) for t in [math.pi * k / 14 for k in range(15)]]; P.tube([M @ p for p in pts], 1.9, s, 10); P.tube([M @ (p + V3((0, .4, -3.0))) for p in pts[2:-2]], 1.2, s, 8)
    P.face([M @ V3((x + w / 2 * 1.1 * math.cos(t), y - .5, z + 8.2 * math.sin(t))) for t in [math.pi * k / 14 for k in range(15)]], [(.5 + .4 * math.cos(math.pi * k / 14), .4 * math.sin(math.pi * k / 14)) for k in range(15)], green(P))
    for q in (-1, 1):
        c = V3((x + q * w / 2 * 1.12, y - 2.2, z + .6)); P.tube([M @ (c + V3((q * (3.0 - .28 * k) * math.cos(.75 * k) * .8, -.05 * k, (3.0 - .28 * k) * math.sin(.75 * k) * .8))) for k in range(10)], .95, s, 8); P.blob(M @ (c + V3((q * .4, .2, -4.4))), 1.0, s, (1.3, 1.2, 2.6), 10, 8)
    P.blob(M @ V3((x, y - 2.6, z + 8.6)), 1.0, s, (3.4, 1.8, 3.6), 14, 10)
    for k in range(5): a = math.pi * (k + .5) / 5; P.tube([M @ V3((x, y - 3.6, z + 6.6)), M @ V3((x + 4.6 * math.cos(a), y - 3.0, z + 8.6 + 4.2 * math.sin(a)))], .7, s, 6)
def pilaster(P, x, z0, z1, w=5.0, M=I, y=0.0): P.box(x - w / 2, x + w / 2, y - 1.5, y + 1, z0, z1, .7, pale(P), "z", 32, M=M); P.box(x - w / 2 + 1.5, x + w / 2 - 1.5, y - 2.1, y, z0 + 3, z1 - 3, .4, pale(P), "z", 32, M=M); P.box(x - w / 2 - 1, x + w / 2 + 1, y - 2.4, y + 1, z0, z0 + 3, .7, pale(P), "x", 16, M=M)
def step_blocks(P, a, b, y0, y1, z0, z1, g, w=15.6):
    n = max(1, round((b - a) / w))
    for k in range(n): u, v = a + (b - a) * k / n, a + (b - a) * (k + 1) / n; P.box(u + .15, v - .15, y0 + g.uniform(-.25, .15), y1, z0, z1 + g.uniform(-.2, .1), 1.2, blocks(P), "x", 32, off=(g.random(), g.random()))
def front():
    P = Piece("Castle_Front", 31); g = np.random.default_rng(31); S = pale(P); W = [(s * o, z) for o in (100, 133, 181) for s in (-1, 1) for z in (28, 108)] + [(s * 260, 108) for s in (-1, 1)]
    for s in (-1, 1):
        a, b = (-320, -48) if s < 0 else (48, 320); H = [(x - 10, x + 10, z, z + 42) for x, z in W if a < x < b]; wall(P, a, b, 0, 168, 0, H); cornice(P, a, b, 176); roof(P, a, b, 176); m = (-226, -48) if s < 0 else (48, 226); cornice(P, *m, 96); P.box(a, b, -2.6, 1, 0, 7, .8, blocks(P), "x", 32)
        for o in (317, 288, 240, 208, 156): pilaster(P, s * o, 7, 166 if o > 226 else 87)
        for o in (208, 156): pilaster(P, s * o, 96, 166)
        x = 320 * s; F = [V3((x, 0, 0)), V3((x, 90, 0)), V3((x, 90, 168)), V3((x, 0, 168))]; P.face(F if s > 0 else F[::-1], [(q.y / 64, q.z / 64) for q in (F if s > 0 else F[::-1])], stone(P)); M = Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(math.pi / 2 * s, 4, "Z"); cornice(P, *((0, 90) if s > 0 else (-90, 0)), 176, M); roof(P, *((0, 90) if s > 0 else (-90, 0)), 176, M)
    for x, z in W: window(P, x, z)
    P.box(-320, 320, 12, 90, 176, 196, .5, plain(P, "palace_deck", (38, 86, 104), .8, 0, .1, 52), "x", 64)
    # the tower with the portal, 32 in front
    y = -32.0; wall(P, -48, 48, 0, 224, y, [(-13, 13, 48, 98), (-16, 16, 180, 214)]); cornice(P, -48, 48, 236, y=y); cornice(P, -48, 48, 176, y=y); roof(P, -48, 48, 236, y=y)
    for s in (-1, 1):
        M = Matrix.Translation((48 * s, y, 0)) @ Matrix.Rotation(math.pi / 2 * s, 4, "Z"); q = (0, 90) if s > 0 else (-90, 0); wall(P, *q, 0, 224, 0, (), M); cornice(P, *q, 236, M); cornice(P, *((0, 32) if s > 0 else (-32, 0)), 176, M); cornice(P, *((0, 32) if s > 0 else (-32, 0)), 96, M); roof(P, *q, 236, M)
        for o in (45, 24): pilaster(P, s * o, 0, 166, 5, y=y); pilaster(P, s * o, 176, 226, 5, y=y)
        P.box(24 if s > 0 else -30, 30 if s > 0 else -24, y - 2.4, y + 1, 0, 166, .8, S, "z", 32)
    P.box(-44, 44, y + 10, 56, 236, 257, .5, plain(P, "palace_deck", (38, 86, 104), .8, 0, .1, 52), "x", 64); window(P, 0, 180, 32, 34, y=y, crown=False, nx=6, nz=5); P.box(-20, 20, y - 3.4, y + 1, 117, 120, .7, S, "x", 32)
    dk = plain(P, "palace_portal", (74, 62, 24), .55, 0, .14, 53)                     # the door: two leaves with raised fields, gilded rims
    for s in (-1, 1):
        u, v = (0.3, 12.6) if s > 0 else (-12.6, -0.3); P.box(u, v, y + 1.6, y + 4, 48, 97.6, .4, dk, "z", 32)
        for z0, z1 in ((51, 66), (69, 94)): P.box(u + 2, v - 2, y + .5, y + 2.4, z0, z1, .8, plain(P, "palace_field", (150, 118, 40), .5, .1, .1, 54), "z", 16); P.tube([V3((u + 1.6, y + 1.2, z0 - .5)), V3((v - 1.6, y + 1.2, z0 - .5)), V3((v - 1.6, y + 1.2, z1 + .5)), V3((u + 1.6, y + 1.2, z1 + .5)), V3((u + 1.6, y + 1.2, z0 - .5))], .5, gilt(P), 6)
        P.box(*((13, 16) if s > 0 else (-16, -13)), y - 1.6, y + 4, 48, 98, .7, gilt(P), "z", 16); P.blob((s * 2.2, y - .2, 70), 1.0, gilt(P), (1, 1, 1), 12, 8)
    crest(P, 0, 98, 28, y=y); P.blob((0, y - 4.4, 107), 2.4, plain(P, "palace_ruby", (206, 26, 30), .15, .1, .05, 55), (1, .6, 1), 14, 10); wall(P, -13, 13, 97.5, 98.2, y + 2)
    for x0, x1, yy, z in ((-16, 16, y - 16, 48), (-48, 48, y - 32, 32), (-96, 96, y - 48, 16), (-16, 16, y - 64, 16)): step_blocks(P, x0, x1, yy, yy + 16.5 if z != 32 else y + .5, 0, z, g)      # steps of pale blocks as in the height map: 48 before the door, 32, 16
    return P, []
def bench():
    """low wall of pale blocks before the flower beds: 9 cells long, 32 high, two courses"""
    P = Piece("Block_Wall", 32); g = np.random.default_rng(5)
    for k in range(9):
        for z in (0, 16): P.box(-72 + 16 * k + .2, -56 + 16 * k - .2, -8 + (2.4 if z == 0 and k % 3 == 1 else 0), 8, z, z + 15.8, 1.3, blocks(P), "x", 32, off=(g.random(), g.random()))
    return P, []
def slab(): P = Piece("Pale_Slab", 33); P.box(-5.4, 5.4, -5.4, 5.4, -1, .55, .5, blocks(P), "x", 32); return P, []
ONLY = os.environ.get("ONLY", "").split(",") if os.environ.get("ONLY") else None
for f in (front, bench, slab):
    P, marks = f()
    if ONLY and P.name not in ONLY: continue
    o = P.build(46); G.export(o, P.name, marks)
