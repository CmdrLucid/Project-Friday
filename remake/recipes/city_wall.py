"""THE CASTLE / CITY WALL OF MERCATOR (rooms 632 to 635, 637 to 639) in pieces.   python3 remake/tools/build_asset.py city_wall [ONLY=Name]
Measured on 632: wall 16 thick, foot at game z 16, top 208 = 192 high; its crown is a row of dressed blocks 16 x 12 on the edge, behind them a top of field stones.  Bricks 8 x 4.  Gate: opening 64 x 96 in a frame of blocks
16 x 16, a passage that runs on into the dark.  Arrow holes and round bosses 41 above the ground, 32 apart (hole, boss, hole).  Towers r 16 on the wall face, 224 high, two arched windows 7 wide, sills 29 and 93.
All pieces: wall face at y 0, front to -y, foot at z 0, middle of the piece at x 0:  City_Wall_16, City_Wall_64, City_Wall_Holes (112 long), City_Tower (48), City_Gate (96), City_Wall_Corner (cell x -16 .. 0, y 0 .. 16, faces -y and +x),
Bridge_Apron (planks 64 x 32 between the drawbridge and the gate, two boulders).  Material city_brick is laid on by the place in the world (godot/flow.gd), so all joints run through.
632: gate x 624, holes 744 and 504, towers 840 and 408, wall face y 224."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G, homeprops as HP
from gameprop import Paint, material
from homeprops import Piece, tau
from joinery import own, plain, iron
from stonemaps import field_stones
from townkit import part
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; V3 = Vector; ONLY = os.environ.get("ONLY", ""); objs = []; H = 192.0; CROWN = 12.0

def brickmap(name, col, tones, seed, n=1024, size=64, w=8.0, h=4.0, dark=(58, 56, 42)):
    """size x size units, running bond, every brick its own tone, rounded edges, a worn corner now and then"""
    r = np.random.default_rng(seed); y, x = (np.mgrid[0:n, 0:n] + .5) / n * size; j = (y / h).astype(int); R, C = round(size / h), round(size / w); off = np.where(j % 2, w / 2, 0); i = ((x + off) / w).astype(int) % C
    def tile(s, k):
        g = np.random.default_rng(k).uniform(-1, 1, (int(size / s),) * 2); m = g.shape[0]; X, Y = x / s, y / s; a_, b_ = X.astype(int), Y.astype(int); f = lambda t: t * t * (3 - 2 * t); a, b = f(X - a_), f(Y - b_); return (g[b_ % m, a_ % m] * (1 - a) + g[b_ % m, (a_ + 1) % m] * a) * (1 - b) + (g[(b_ + 1) % m, a_ % m] * (1 - a) + g[(b_ + 1) % m, (a_ + 1) % m] * a) * b
    N = tile(2, 1) * .5 + tile(1, 2) * .3 + tile(.5, 3) * .2; u = (x + off) % w; v = y % h; wob = .16 * tile(1, 5); d = np.minimum(np.minimum(u, w - u), np.minimum(v, h - v)) + wob; cr = np.hypot(np.minimum(u, w - u), np.minimum(v, h - v)); d = np.minimum(d, cr * .75); e = np.clip((d - .22) / .75, 0, 1); dome = np.sqrt(1 - (1 - e) ** 2)
    T = r.uniform(.80, 1.13, (R, C)); K = r.integers(0, len(tones), (R, C)); base = np.array(tones, float)[K[j, i]]; mixk = r.uniform(0, .55, (R, C))[j, i][..., None]; c = np.array(col, float) * (1 - mixk) + base * mixk; c = c * (T[j, i] * (.74 + .30 * dome) * (1 + .13 * N))[..., None]
    lit = np.clip(np.exp(-((v - (h - .75)) / .35) ** 2) * e, 0, 1)[..., None] * .22; c = c * (1 - lit) + np.array((226, 226, 220), float) * lit; stain = np.clip(tile(16, 7) * .8 + tile(8, 8) * .4, 0, 1)[..., None] * .20; c = c * (1 - stain) + np.array((92, 94, 76), float) * stain
    k = np.clip(1 - e * 3.2, 0, 1)[..., None]; c = c * (1 - k) + np.array(dark, float) * (1 + .3 * N)[..., None] * k; return material(name, c, .92, normal=(dome + .10 * N) * 9.0)
brick = lambda P: own(P, "city_brick", lambda: brickmap("city_brick", (156, 156, 152), ((134, 132, 116), (176, 176, 172), (148, 142, 126), (140, 146, 150)), 91))
rbrick = lambda P: own(P, "city_brick_round", lambda: brickmap("city_brick_round", (166, 166, 162), ((140, 138, 122), (188, 188, 184), (154, 150, 134)), 92, 512, 32))
def block(P):
    def make():
        p = Paint(32, 32, (164, 164, 160), 16, .11, 93); p.c *= (1 + .10 * p.noise(1.3))[..., None]; m = np.clip(p.noise(5) * .9 - .1, 0, 1)[..., None] * .5; p.c = p.c * (1 - m) + np.array((122, 122, 102), float) * m; r = np.random.default_rng(3)
        for k in range(26): x, y = r.uniform(1, 31, 2); p.fill(p.line([(x, y), (x + r.uniform(-2, 2), y + r.uniform(-2, 2))], .12), (110, 108, 96), .1, .6)
        return material("city_block", p.c, .88)
    return own(P, "city_block", make)
topstone = lambda P: own(P, "city_top", lambda: field_stones("city_top", (168, 168, 164), (74, 72, 54), 6.4, 94, n=512, flat=0.95, spread=.26))
shade = lambda P: P.m("shade")
def quad(P, a, b, z0, z1, y, s=None):          # upright piece of wall looking to -y
    P.face([V3((a, y, z0)), V3((b, y, z0)), V3((b, y, z1)), V3((a, y, z1))], [(a / 64, z0 / 64), (b / 64, z0 / 64), (b / 64, z1 / 64), (a / 64, z1 / 64)], brick(P) if s is None else s)
def back(P, a, b, z0, z1, y): P.face([V3((b, y, z0)), V3((a, y, z0)), V3((a, y, z1)), V3((b, y, z1))], [(b / 64, z0 / 64), (a / 64, z0 / 64), (a / 64, z1 / 64), (b / 64, z1 / 64)], brick(P))
def crown(P, a, b, back_=True, seed=1):
    g = np.random.default_rng(seed); s = block(P); n = max(1, round((b - a) / 16)); w = (b - a) / n
    for k in range(n):
        x0, x1 = a + w * k, a + w * (k + 1); o = g.uniform(-.2, .2); P.box(x0 + .28, x1 - .28, -1.7 + o, 5.0, H - CROWN, H + .5 + g.uniform(-.2, .25), 1.0, s, "x", 32, off=(g.uniform(0, 1), g.uniform(0, 1)))
        if back_: P.box(x0 + .28, x1 - .28, 12.0, 17.2 + o, H - CROWN, H + .5 + g.uniform(-.2, .25), 1.0, s, "x", 32, off=(g.uniform(0, 1), g.uniform(0, 1)))
    P.face([V3((a, 4.6, H)), V3((b, 4.6, H)), V3((b, 12.4 if back_ else 16, H)), V3((a, 12.4 if back_ else 16, H))], [(a / 32, .15), (b / 32, .15), (b / 32, .4), (a / 32, .4)], topstone(P))
def straight(L, name): P = Piece(name, 3); quad(P, -L / 2, L / 2, 0, H - 6, 0); back(P, -L / 2, L / 2, 0, H - 6, 16); crown(P, -L / 2, L / 2, seed=L); return P

def holes():
    P = Piece("City_Wall_Holes", 5); L = 112; Q = [(-39.5, -24.5), (24.5, 39.5)]; z0, z1 = 35.0, 48.0; d = 9.0
    quad(P, -56, 56, 0, z0, 0); quad(P, -56, 56, z1, H - 6, 0); back(P, -56, 56, 0, H - 6, 16); X = [-56] + [q for a in Q for q in a] + [56]
    for a, b in zip(X[::2], X[1::2]): quad(P, a, b, z0, z1, 0)
    for a, b in Q:                          # a hole that narrows inwards, a worn sill in front
        A = [(a, 0, z0), (b, 0, z0), (b, 0, z1), (a, 0, z1)]; B = [(a + 3.5, d, z0 + 4.5), (b - 3.5, d, z0 + 4.5), (b - 3.5, d, z1 - 1), (a + 3.5, d, z1 - 1)]; s = block(P)
        for i in range(4): F = [A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]]; P.face([V3(q) for q in F], [(q[0] / 32 + q[1] / 32, q[2] / 32 + q[1] / 32) for q in F], s)
        P.face([V3(q) for q in B], [(.1, .1), (.2, .1), (.2, .2), (.1, .2)], shade(P)); P.box(a - 1.4, b + 1.4, -1.6, 1.0, z0 - 3.0, z0 + .3, .8, s, "x", 32, off=(a / 50, .3)); P.box(a - .6, b + .6, -.7, 1.0, z1 - .2, z1 + 2.6, .7, s, "x", 32, off=(a / 40, .7))
    M = Matrix.Translation((0, .3, 43)) @ Matrix.Rotation(math.pi / 2, 4, "X"); P.lathe((0, 0, 0), [(7.0, -.3), (7.0, .9), (6.4, 1.6), (5.4, 1.7), (5.0, 1.0), (4.6, .9), (4.2, 1.7), (3.0, 3.0), (1.4, 3.7), (.02, 3.9)], block(P), 28, M=M); crown(P, -56, 56, seed=9); return P

def arch(P, c, w, z0, zj, rise, y, M=None): return [(c - w / 2, z0), (c + w / 2, z0), (c + w / 2, zj)] + [(c + w / 2 * math.cos(t), zj + rise * math.sin(t)) for t in np.linspace(0, math.pi, 9)[1:-1]] + [(c - w / 2, zj)]
def tower():
    P = Piece("City_Tower", 7); R = 16.0; T = 224.0; s = rbrick(P); wn = 3.5; a0 = math.asin(wn / R); full = 48; U = lambda a: a / tau * 3.0        # 96 units = 12 bricks round
    quad(P, -24, -R + .02, 0, H - 6, 0); quad(P, R - .02, 24, 0, H - 6, 0); back(P, -24, 24, 0, H - 6, 16); crown(P, -24, 24, seed=11); pt = lambda a, z, r=R: V3((r * math.sin(a), -r * math.cos(a), z))      # a = 0 looks to -y
    AN = sorted(set([round(-math.pi + tau * i / full, 5) for i in range(full + 1) if abs(-math.pi + tau * i / full) > a0 + .06] + [-a0, a0, 0.0, -a0 / 2, a0 / 2])); W = ((29.0, 40.0, 3.0), (93.0, 104.0, 3.0)); ZS = [0, 29, 43, 93, 107, 206, T - 11]
    for a, b in zip(AN, AN[1:]):
        for z0, z1 in zip(ZS, ZS[1:]):
            behind = abs(a + b) / 2 > math.pi / 2; lo = H if behind else 0
            if z1 <= lo: continue
            z = max(z0, lo); win = -a0 - 1e-6 <= a and b <= a0 + 1e-6 and z0 in (29, 93)
            if not win: P.face([pt(a, z), pt(b, z), pt(b, z1), pt(a, z1)], [(U(a), z / 32), (U(b), z / 32), (U(b), z1 / 32), (U(a), z1 / 32)], s)
            else:                          # over the arch
                top = lambda q: z0 + 11 + 3.0 * math.sqrt(max(0, 1 - (R * math.sin(q) / wn) ** 2)); P.face([pt(a, top(a)), pt(b, top(b)), pt(b, z1), pt(a, z1)], [(U(a), top(a) / 32), (U(b), top(b) / 32), (U(b), z1 / 32), (U(a), z1 / 32)], s)
    for z0, zj, rise in W:
        q = arch(P, 0, 7, z0, zj, rise, 0); f = lambda x: -math.sqrt(R * R - x * x); n = len(q); b = block(P)
        for i in range(n): (xa, za), (xb, zb) = q[i], q[(i + 1) % n]; F = [V3((xa, f(xa), za)), V3((xb, f(xb), zb)), V3((xb, -9, zb)), V3((xa, -9, za))]; P.face(F, [(.1, za / 32), (.1, zb / 32), (.3, zb / 32), (.3, za / 32)], b)
        P.face([V3((x, -9, z)) for x, z in q], [(.1, .1)] * n, shade(P)); P.box(-5.2, 5.2, -R - 1.2, -R + 2.5, z0 - 2.8, z0 + .2, .8, b, "x", 32, off=(.3, z0 / 90))
        for i in range(7):                 # little stones of the arch
            t = math.pi * (i + .5) / 7; M = Matrix.Translation((3.5 * math.cos(t) * 1.28, -R + .55, zj + 3.0 * math.sin(t) * 1.32 + .2)) @ Matrix.Rotation(-(t - math.pi / 2), 4, "Y"); P.box(-.85, .85, -1.0, 1.2, -1.2, 1.2, .35, b, "x", 32, off=(i * .13, z0 / 70), M=M)
        for sg in (-1, 1): P.box(min(sg * 3.6, sg * 5.3), max(sg * 3.6, sg * 5.3), -R - .3, -R + 2.4, z0, zj + .4, .5, b, "z", 32, off=(.2 + .4 * sg, z0 / 60))
    n = 14
    for k in range(n):                      # crown of the tower: blocks round the edge, field stones inside (cut off in the drawing, ours)
        a = tau * k / n; M = Matrix.Rotation(a, 4, "Z"); w = R * math.sin(math.pi / n) + .2; P.box(-w + .2, w - .2, -R - 1.9, -R + 4.0, T - 12, T + .4 + .2 * math.sin(k * 2.3), 1.0, block(P), "x", 32, off=(k * .17, k * .31), M=M)
    F = [pt(tau * i / 24, T - .5, R - 2.5) for i in range(24)]; P.face(F, [(p.x / 32, p.y / 32) for p in F], topstone(P)); return P

def gate():
    P = Piece("City_Gate", 9); g = np.random.default_rng(6); s = block(P); quad(P, -48, 48, 111, H - 6, 0); D = 72.0; crown(P, -48, 48, seed=13); back(P, -48, 48, 113, H - 6, 16)
    def fr(x0, x1, z0, z1, deep=16.0): P.box(x0 + .25, x1 - .25, -1.6 + g.uniform(-.25, .2), deep, z0 + .25, z1 - .25, 1.2, s, "z", 32, off=(g.uniform(0, 1), g.uniform(0, 1)))
    for k in range(7): fr(-48, -32, 16 * k, 16 * k + 16); fr(32, 48, 16 * k, 16 * k + 16)
    for k in range(4): fr(-32 + 16 * k, -16 + 16 * k, 96, 112)
    b = brick(P); uv = lambda a, z: (a / 64, z / 64)      # passage: side walls, vault of planks of stone, floor, darkness at its end
    for sg in (-1, 1): F = [V3((sg * 32, 15, 0)), V3((sg * 32, D, 0)), V3((sg * 32, D, 97)), V3((sg * 32, 15, 97))]; P.face(F if sg < 0 else F[::-1], [uv(p.y, p.z) for p in (F if sg < 0 else F[::-1])], b)
    P.face([V3((-32, 15, 96)), V3((-32, D, 96)), V3((32, D, 96)), V3((32, 15, 96))], [(0, .23), (0, 1.12), (1, 1.12), (1, .23)], b); P.face([V3((-32, 15, 113)), V3((32, 15, 113)), V3((32, D, 97)), V3((-32, D, 97))], [(.1, .1)] * 4, shade(P)); P.face([V3((-32, D, 0)), V3((32, D, 0)), V3((32, D, 97)), V3((-32, D, 97))], [(.1, .1), (.2, .1), (.2, .2), (.1, .2)], shade(P))
    P.face([V3((-32, -1, .25)), V3((32, -1, .25)), V3((32, D, .25)), V3((-32, D, .25))], [(p[0] / 32, p[1] / 32) for p in ((-32, -1), (32, -1), (32, D), (-32, D))], topstone(P)); ir = iron(P)
    for i in range(7): x = -27 + 9 * i; P.box(x - .9, x + .9, 21, 22.8, 74, 98, .3, ir, "z"); P.lathe((x, 21.9, 0), [(.02, 68), (.5, 70), (1.2, 74.5)], ir, 4)      # the raised portcullis just shows (ours)
    for z in (80, 90): P.box(-32, 32, 21.2, 22.6, z - .8, z + .8, .3, ir, "x")
    return P
def corner():
    P = Piece("City_Wall_Corner", 11); quad(P, -16, 0, 0, H - 6, 0); i = len(P.v); j = len(P.uv); quad(P, 0, 16, 0, H - 6, 0); E = Matrix.Rotation(math.pi / 2, 4, "Z"); P.v[i:] = [tuple(E @ V3(v)) for v in P.v[i:]]; s = block(P)
    P.box(-16 + .28, -5.4, -1.7, 5.0, H - CROWN, H + .5, 1.0, s, "x", 32, off=(.2, .6)); P.box(-5.0, 1.7, -1.7, 5.0, H - CROWN, H + .7, 1.0, s, "x", 32, off=(.5, .1)); P.box(-5.0, 1.7, 5.4, 16 - .28, H - CROWN, H + .4, 1.0, s, "y", 32, off=(.7, .3))
    P.face([V3((-16, 4.6, H)), V3((-4.6, 4.6, H)), V3((-4.6, 16, H)), V3((-16, 16, H))], [(0, 0), (.36, 0), (.36, .36), (0, .36)], topstone(P)); return P
def apron():
    P = Piece("Bridge_Apron", 21); r = np.random.default_rng(18); n = 8; own(P, "bridge_wood", lambda: G.wood("bridge_wood", (142, 92, 44), 4, 125, 512, 0.85, 1.2)); HP._mats["bridge_wood"] = P.mats[P.names.index("bridge_wood")]
    for i in range(n): x0, x1 = -32 + 64 * i / n, -32 + 64 * (i + 1) / n; P.board(x0 + .12, x1 - .12, -16 + .1, 16 - .1, -3.0, r.uniform(-.15, .12), "bridge_wood", "y", .45)
    P.box(-32.8, 32.8, 12.8, 15.6, -.4, .55, .25, iron(P), "x"); s = block(P)
    for sg in (-1, 1): P.blob((sg * 38, 1.0, 1.6), 5.4, s, (1.15, .85, .72), 16, 10, .10); P.blob((sg * 44.5, 5.0, .6), 2.6, s, (1.1, .9, .7), 12, 8, .10)
    return P
L = {"City_Wall_16": lambda: straight(16, "City_Wall_16"), "City_Wall_64": lambda: straight(64, "City_Wall_64"), "City_Wall_Holes": holes, "City_Tower": tower, "City_Gate": gate, "City_Wall_Corner": corner, "Bridge_Apron": apron}
for n, f in L.items():
    if ONLY and n not in ONLY.split(","): continue
    P = f(); o = P.build(40); G.export(o, P.name); objs.append(o)
G.group_sheet(objs, "mauer", 520, (1900, 1100), ((0, 30),), samples=16, gap=14)
