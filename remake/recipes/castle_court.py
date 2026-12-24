"""THE LEFT COURT OF MERCATOR CASTLE (room 32, 2026-12-24).   python3 remake/tools/build_asset.py castle_court   (ONLY=Name)
Measured on the picture 32 (px = x - y + 432, py = (x + y) / 2 + 88 - z) and the height map; one piece in the places of the map (origin 0, 0, y south = -y here):
  Castle_Court   west wall: face x 320, 16 thick, 192 high, y 352 .. 736; two towers x 288 .. 336, y 432 .. 496 and 608 .. 672, 240 high, a pale slab with a banner in the middle of each; ledges of dressed blocks 32 and 48 high before
                 the great tower; the great tower x 280 .. 444, y 140 .. 304, round columns r 18 at its corners, three rows of loopholes, a strip of pale stone with a gilded shield (z 268); its top is cut off in the drawing, ours at 430;
                 wing of the palace: face y 240 from x 444, golden door x 496 .. 526, z 16 .. 71, belt 170 and a second storey set back 16 with its belt at 206, green rolls on both
  Court_Seat     two pale blocks on each other, 16 x 16 x 32"""
import importlib.util, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "lib")]
ASK = os.environ.pop("ONLY", ""); os.environ["ONLY"] = "-"                 # only the functions of the two recipes, none of their pieces
def load(n): s = importlib.util.spec_from_file_location(n, os.path.join(HERE, n + ".py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
import gameprop as G
real = G.group_sheet; G.group_sheet = lambda *a, **k: None
F = load("castle_front"); G.start = lambda *a, **k: None; W = load("gate_wall")      # one clean start only, a second one takes the materials away
G.group_sheet = real
from homeprops import Piece, tau
from citystone import brick, rbrick, block, topstone, shade
from mathutils import Vector as V3, Matrix
T = lambda x, y, z=0.0: Matrix.Translation((x, -y, z)); Rz = lambda a: Matrix.Rotation(a, 4, "Z")
def side(s, line, a, b):
    """frame of a wall looking to s, from map place a to b: local x runs along it, front to -y; returns matrix, length, place -> local x"""
    return {"S": (T(a, line), lambda t: t - a), "N": (T(b, line) @ Rz(math.pi), lambda t: b - t), "E": (T(line, b) @ Rz(math.pi / 2), lambda t: b - t), "W": (T(line, a) @ Rz(-math.pi / 2), lambda t: t - a)}[s] + (b - a,)
def face(P, M, L, z0, z1, holes=(), mat=None):
    s = mat or brick(P); xs = sorted({0.0, L} | {q for h in holes for q in h[:2]}); zs = sorted({z0, z1} | {q for h in holes for q in h[2:4]})
    for u, v in zip(xs, xs[1:]):
        for p, q in zip(zs, zs[1:]):
            if not any(h[0] <= u and v <= h[1] and h[2] <= p and q <= h[3] for h in holes): P.face([M @ V3(c) for c in ((u, 0, p), (v, 0, p), (v, 0, q), (u, 0, q))], [(u / 64, p / 64), (v / 64, p / 64), (v / 64, q / 64), (u / 64, q / 64)], s)
def crown(P, M, L, z, deep=6.0, g=None, h=13.0):
    n = max(1, round(L / 16)); w = L / n
    for k in range(n): P.box(w * k + .28, w * (k + 1) - .28, -1.6 + g.uniform(-.2, .2), deep, z - h, z + g.uniform(-.1, .3), 1.0, block(P), "x", 32, off=(g.random(), g.random()), M=M)
def hole(P, M, x, z, w=12.0, h=9.0, g=None):
    """loophole that narrows inwards, worn sill before it"""
    a, b, d = x - w / 2, x + w / 2, 8.0; A = [(a, 0, z), (b, 0, z), (b, 0, z + h), (a, 0, z + h)]; B = [(a + 3, d, z + 3.5), (b - 3, d, z + 3.5), (b - 3, d, z + h - 1), (a + 3, d, z + h - 1)]; s = block(P)
    for i in range(4): f = [A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]]; P.face([M @ V3(q) for q in f], [(q[0] / 32 + q[1] / 32, q[2] / 32) for q in f], s)
    P.face([M @ V3(q) for q in B], [(.1, .1), (.2, .1), (.2, .2), (.1, .2)], shade(P)); P.box(a - 1.6, b + 1.6, -2.2, 1, z - 3.4, z + .2, .8, s, "x", 32, off=(x / 50 % 1, .3), M=M); P.box(a - .8, b + .8, -.7, 1, z + h - .2, z + h + 2.4, .7, s, "x", 32, off=(.4, x / 40 % 1), M=M)
def column(P, x, y, r, z0, z1, g):
    s = rbrick(P); n = 32; pt = lambda i, z, q=r: V3((x + q * math.cos(tau * i / n), -y + q * math.sin(tau * i / n), z)); per = round(tau * r / 32) / n
    for i in range(n): P.face([pt(i, z0), pt(i + 1, z0), pt(i + 1, z1 - 10), pt(i, z1 - 10)], [(i * per, z0 / 32), ((i + 1) * per, z0 / 32), ((i + 1) * per, (z1 - 10) / 32), (i * per, (z1 - 10) / 32)], s)
    m = 12
    for k in range(m): a = tau * k / m; w = r * math.sin(math.pi / m) + .3; P.box(-w + .2, w - .2, -r - 2.0, -r + 5, z1 - 12, z1 + g.uniform(-.1, .3), 1.0, block(P), "x", 32, off=(g.random(), g.random()), M=T(x, y) @ Rz(a))
    P.face([pt(i, z1 - .5, r - 2) for i in range(n)], [(.5 + .4 * math.cos(tau * i / n), .5 + .4 * math.sin(tau * i / n)) for i in range(n)], topstone(P))
def tower(P, x0, x1, y0, y1, z, g):
    """tower in the wall: both corners to the court rounded, slab and banner between them"""
    r = 14.0; M, t, L = side("E", x1, y0 + r, y1 - r); face(P, M, L, 0, z - 6)
    for s, line in (("S", y1), ("N", y0)): M2, _, L2 = side(s, line, x0, x1 - r); face(P, M2, L2, 0, z - 6); crown(P, M2, L2, z, g=g)
    M3, _, L3 = side("W", x0, y0, y1); face(P, M3, L3, 0, z - 6); crown(P, M3, L3, z, g=g); crown(P, M, L, z, g=g); s = rbrick(P); n = 8
    for cy, a0 in ((y1 - r, -math.pi / 2), (y0 + r, 0.0)):                 # quarter columns
        c = V3((x1 - r, -cy, 0)); A = [a0 + math.pi / 2 * i / n for i in range(n + 1)]; u = lambda a: (a - a0) * r / 32
        for a, b in zip(A, A[1:]): P.face([c + V3((r * math.cos(q), r * math.sin(q), h)) for q, h in ((a, 0), (b, 0), (b, z - 6), (a, z - 6))], [(u(q), h / 32) for q, h in ((a, 0), (b, 0), (b, z - 6), (a, z - 6))], s)
        for k in range(2): a = a0 + math.pi / 4 * (k + .5); w = r * math.tan(math.pi / 8); P.box(-w + .2, w + .4, -r - 1.7, -r + 6, z - 13, z + .1, 1.0, block(P), "x", 32, off=(g.random(), g.random()), M=T(x1 - r, cy) @ Rz(a + math.pi / 2))
    P.face([V3((x0 + 5, -y1 + 5, z - 12)), V3((x1 - 5, -y1 + 5, z - 12)), V3((x1 - 5, -y0 - 5, z - 12)), V3((x0 + 5, -y0 - 5, z - 12))], [(0, 0), (1.3, 0), (1.3, 1.8), (0, 1.8)], topstone(P))
    for s2, line, a, b in (("N", y1 - 5.8, x0 + 5, x1 - 5), ("S", y0 + 5.8, x0 + 5, x1 - 5), ("W", x1 - 5.8, y0 + 5, y1 - 5), ("E", x0 + 5.8, y0 + 5, y1 - 5)): M4, _, L4 = side(s2, line, a, b); face(P, M4, L4, z - 13, z - 1, mat=block(P))
    P.box(L / 2 - 7.6, L / 2 + 7.6, -1.5, 2, 0, 68, .8, F.pale(P), "z", 32, M=M); W.banner(P, (L / 2, -2.2, 50), 13, 19, M)
def court():
    P = Piece("Castle_Court", 32); g = np.random.default_rng(32)
    for a, b in ((352, 432), (496, 608), (672, 736)):                       # the wall between the towers
        for s, line in (("E", 320), ("W", 304)): M, _, L = side(s, line, a, b); face(P, M, L, 0, 186); crown(P, M, L, 192, 5, g)
        P.face([V3((308, -b, 191.6)), V3((316, -b, 191.6)), V3((316, -a, 191.6)), V3((308, -a, 191.6))], [(0, 0), (.25, 0), (.25, (b - a) / 32), (0, (b - a) / 32)], topstone(P))
    M, _, L = side("S", 736, 304, 320); face(P, M, L, 0, 186); crown(P, M, L, 192, 5, g)
    tower(P, 288, 336, 432, 496, 240, g); tower(P, 288, 336, 608, 672, 240, g)
    # ledges of dressed blocks before the great tower
    for x0, x1, y0, y1, z in ((304, 336, 336, 432, 32), (304, 352, 320, 336, 32), (304, 416, 304, 320, 48)):
        for s, line, a, b in (("S", y1, x0, x1), ("E", x1, y0, y1)): M, _, L = side(s, line, a, b); face(P, M, L, 0, z - 11)
        for i in range(int((x1 - x0) / 16)):
            for j in range(int((y1 - y0) / 16)): P.box(x0 + 16 * i + .3, x0 + 16 * i + 15.7, -y0 - 16 * j - 16.4 + (0 if j < (y1 - y0) / 16 - 1 else -.8), -y0 - 16 * j - .3, z - 12, z + g.uniform(-.15, .2), 1.1, block(P), "x", 32, off=(g.random(), g.random()))
    # the great tower
    x0, x1, y0, y1, H = 280.0, 444.0, 140.0, 304.0, 430.0; M, t, L = side("S", y1, x0, x1); S = [(x, z) for x, Z in ((327, (313, 216, 123)), (359, (349, 299, 203, 154, 106)), (392, (379, 283, 188, 91))) for z in Z]
    face(P, M, L, 0, H - 8, [(t(x) - 6, t(x) + 6, z - 4.5, z + 4.5) for x, z in S]); [hole(P, M, t(x), z - 4.5, g=g) for x, z in S]; crown(P, M, L, H, g=g)
    for a, b in ((49, 96), (112, 144), (164, 193), (213, 244), (252, 289), (309, 339)): P.box(t(359) - 7.4, t(359) + 7.4, -1.2, 2, a, b, .8, F.pale(P), "z", 32, M=M)
    c = M @ V3((t(359), -2.4, 268)); R = lambda r, k, q: V3((c.x + r * .78 * math.cos(q), c.y - k, c.z + r * math.sin(q)))      # oval shield, red and gold
    for r, k, w, sl in ((8.6, 0, 1.3, F.gilt(P)), (5.2, .5, .7, F.gilt(P))): ring = [R(r, k, tau * i / 28) for i in range(29)]; P.tube(ring, w, sl, 8)
    P.blob(c, 8.4, F.plain(P, "palace_ruby", (206, 26, 30), .15, .1, .05, 55), (.78, .16, 1), 24, 12); P.blob(c + V3((0, -1.2, 0)), 3.0, F.gilt(P), (.8, .5, 1.2), 16, 10)
    for s, line, a, b in (("E", x1, y0, y1), ("W", x0, y0, y1), ("N", y0, x0, x1)):
        M2, t2, L2 = side(s, line, a, b); Q = [(L2 * f, z) for f, Z in ((.3, (380, 285, 330 - 140)), (.55, (335, 240)), (.8, (380, 285))) for z in Z] if s != "E" else [(L2 * f, z) for f, Z in ((.35, (380, 300)), (.65, (340, 262))) for z in Z]
        face(P, M2, L2, 0, H - 8, [(x - 6, x + 6, z - 4.5, z + 4.5) for x, z in Q]); [hole(P, M2, x, z - 4.5, g=g) for x, z in Q]; crown(P, M2, L2, H, g=g)
    P.face([V3((x0, -y1, H - 12)), V3((x1, -y1, H - 12)), V3((x1, -y0, H - 12)), V3((x0, -y0, H - 12))], [(0, 0), (5, 0), (5, 5), (0, 5)], topstone(P)); [column(P, x, y, 18.0, 0, H + 16, g) for x in (x0, x1) for y in (y0, y1)]
    # the wing of the palace with the golden door
    a, b = 444.0, 656.0; M = T(0, 240); F.wall(P, a, b, 0, 162, 0, [(496, 526, 16, 71)] + [(x - 10, x + 10, 84, 126) for x in (576, 616)], M); F.cornice(P, a, b, 170, M); F.roof(P, a, b, 170, M); P.box(a, b, -2.4, 1, 0, 9, .8, F.blocks(P), "x", 32, M=M) if False else [P.box(p, q, -2.4, 1, 0, 9, .8, F.blocks(P), "x", 32, M=M) for p, q in ((a, 496), (526, b))]
    M2 = T(0, 224); F.wall(P, a, b, 168, 198, 0, (), M2); F.cornice(P, a, b, 206, M2); F.roof(P, a, b, 206, M2)
    for x in (463, 480, 545, 592, 640): F.pilaster(P, x, 9, 161, M=M) if x != 480 else None
    for x in (576, 616): F.window(P, x, 84, 20, 42, M)
    E = T(b, 240) @ Rz(math.pi / 2); F.wall(P, 0, 100, 0, 162, 0, (), E); F.cornice(P, 0, 100, 170, E); F.roof(P, 0, 100, 170, E); E2 = T(b, 224) @ Rz(math.pi / 2); F.wall(P, 0, 84, 168, 198, 0, (), E2); F.cornice(P, 0, 84, 206, E2); F.roof(P, 0, 84, 206, E2)
    P.box(a, b, -140, -212, 206, 226, .5, F.plain(P, "palace_deck", (38, 86, 104), .8, 0, .1, 52), "x", 64) if False else P.box(a, b - 12, -212, -140, 206, 226, .5, F.plain(P, "palace_deck", (38, 86, 104), .8, 0, .1, 52), "x", 64)
    dk = F.plain(P, "palace_portal", (74, 62, 24), .55, 0, .14, 53); fl = F.plain(P, "palace_field", (150, 118, 40), .5, .1, .1, 54); au = F.gilt(P); X = 511.0      # one leaf with two long fields under a flat arch, gilded frame
    P.box(496, 526, 1.8, 5, 16, 71, .4, dk, "z", 32, M=M)
    for q in (-1, 1): P.box(X + q * 7 - 5, X + q * 7 + 5, .6, 2.6, 21, 58, 1.0, fl, "z", 16, M=M); P.box(X + q * 13.4 - 1.6, X + q * 13.4 + 1.6, -1.8, 4, 16, 62, .7, au, "z", 16, M=M)
    P.box(X - 12, X + 12, .4, 2.4, 17, 20, .5, au, "x", 16, M=M); P.tube([M @ V3((X + 14 * math.cos(q), -.6, 60 + 10 * math.sin(q))) for q in [math.pi * i / 14 for i in range(15)]], 1.8, au, 10); P.blob(M @ V3((X + 2, -.4, 40)), 1.2, au, (1, 1, 1), 12, 8)
    for q in (-1, 1): N = [(X + q * 15, 71.2), (X + q * 15, 60)] + [(X + q * 14 * math.cos(w), 60 + 10 * math.sin(w)) for w in [math.pi / 2 * i / 6 for i in range(7)]] + [(X, 71.2)]; P.face([M @ V3((x, .3, z)) for x, z in (N if q < 0 else N[::-1])], [(x / 64, z / 64) for x, z in (N if q < 0 else N[::-1])], F.stone(P))
    for k in range(2): P.box(496 + 16 * k + .2, 512 + 16 * k - .2, .0, 16.4, 0, 16, 1.3, F.blocks(P), "x", 32, off=(g.random(), g.random()), M=T(0, 256))
    return P
def seat():
    P = Piece("Court_Seat", 33); g = np.random.default_rng(4)
    for z in (0, 16): P.box(-7.8, 7.8, -7.8, 7.8, z, z + 15.8, 1.3, F.blocks(P), "x", 32, off=(g.random(), g.random()))
    return P
for f in (court, seat):
    P = f()
    if ASK and P.name not in ASK.split(","): continue
    G.export(P.build(46), P.name, [])
