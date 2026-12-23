"""MOVING AND WORKING THINGS OF THE DUNGEONS (entities of the game, first needed in the swamp and waterfall shrines).   python3 remake/tools/build_asset.py shrine_movers   (ONLY=Name[,Name])
Read on the sprites of the user's ROM (entity type in brackets, a square of side a is 2 a pixels wide, a ball as wide as drawn):
  Iron_Gate (103 / 104) 32 wide, 48 high, spears in an arch, rises out of the floor / sinks; Door_Locked (108) and Door_Shrine (drawn in the walls of rooms 1 and 19); Crate_Iron (22) 16; Ball_Small / _Large (19, 20) r 15 / 27 px -> 7.5 / 13.5;
  Spike_Ball_Small / _Large (73, 74); Block_Great (83) 32 x 32 x 32 with the tablet; Switch_Round (85) and Switch_Square (84), _On = pressed; Platform_Drip (21, colour from the room: yellow), Platform_Wood (76) 32 x 32 x 8, Platform_Earth (89), Platform_Stone (90),
  Platform_Stone_Large (93), Raft (53).   Origin = middle of the footprint, platforms: the TOP is z 0 (that is where Nigel stands), all others stand on z 0."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import numpy as np
import gameprop as G
from gameprop import Paint, material
from homeprops import Piece, tau
from joinery import plain, own, iron, steel, gold
from mathutils import Matrix, Vector
G.start(); G.SMALL = True
import shrinekit as S
from groundkit import tilenoise
V3 = Vector; ONLY = [n for n in os.environ.get("ONLY", "").split(",") if n]; I = Matrix.Identity(4)
def Rz(a): return Matrix.Rotation(a, 4, "Z")
def dark(P): return plain(P, "gate_iron", (84, 86, 92), .42, .45, .10, 301, size=8)
def cast(P): return plain(P, "ball_iron", (74, 76, 82), .38, .45, .10, 302, size=8)
def stone(P, name, c, seed, wear=(60, 60, 56)):
    def make():
        p = Paint(32, 32, c, 12, .0, seed); t = tilenoise(p.x, p.y, 32); p.c *= (1 + .10 * t(8, 1) + .10 * t(2, 2) + .09 * t(.67, 3))[..., None]; w = np.clip(t(1.6, 4) - .5, 0, 1)[..., None]; p.c = p.c * (1 - w) + np.array(wear, float) * w; return material(name, p.c, .92, normal=(t(2, 2) + t(.67, 3) * .8) * 1.1)
    return own(P, name, make)

def gate():
    P = Piece("Iron_Gate", 1); s = dark(P); n = 6; H = (34, 41.5, 45, 45, 41.5, 34)
    for i in range(n):
        x = -13.5 + 5.4 * i; h = H[i]; P.tube([V3((x, 0, z)) for z in (0, h * .5, h - 8)], 1.05, s, 8); P.lathe((x, 0, h - 8), [(1.05, -.4), (1.6, 0), (1.6, .9), (1.1, 1.3), (2.05, 3.0), (1.55, 5.4), (.02, 9.2)], s, 8, wob=lambda a, z: .12 * math.cos(2 * a) * (z > 1.5))
    for z, h in ((1.0, 2.4), (15.2, 2.6)): P.box(-16, 16, -1.7, 1.7, z, z + h, .6, s, "x", 16)
    for i in range(n): x = -13.5 + 5.4 * i; [S.stud(P, x, y, 16.5, .8, s, I if y < 0 else Rz(math.pi) @ Matrix.Translation((-2 * x, 0, 0)), .7, 7, 2) for y in (-1.7,)]
    return P
def door_locked():
    """round topped door of boards in an iron frame, lock plate in the middle; 32 wide, 44 high (type 108)"""
    P = Piece("Door_Locked", 2); t, f = S.logdark(P), dark(P); top = lambda x: 29 + 13.5 * math.sqrt(max(0, 1 - (x / 15.2) ** 2)); n = 6
    for i in range(n):
        a, b = -14.4 + 4.8 * i + .12, -14.4 + 4.8 * (i + 1) - .12; za, zb = top(a), top(b); u = i * .25 % 1; F = [V3((a, -1.6, .4)), V3((b, -1.6, .4)), V3((b, -1.6, zb)), V3((a, -1.6, za))]; uv = [(p.x / 32 + u, p.z / 32) for p in F]; P.face(F, uv, t); P.face([V3((p.x, 1.6, p.z)) for p in F[::-1]], uv[::-1], t); P.face([F[1], V3((b, -.9, .4)), V3((b, -.9, zb)), F[2]], [(0, 0), (.02, 0), (.02, 1), (0, 1)], S.deep(P)); P.face([V3((a, -.9, .4)), F[0], F[3], V3((a, -.9, za))], [(0, 0), (.02, 0), (.02, 1), (0, 1)], S.deep(P))
    A = [V3((-15.2, 0, 0)), V3((-15.2, 0, 14)), V3((-15.2, 0, 28))] + [V3((-15.2 * math.cos(a), 0, 29 + 13.8 * math.sin(a))) for a in np.linspace(0, math.pi, 17)] + [V3((15.2, 0, 28)), V3((15.2, 0, 14)), V3((15.2, 0, 0))]; rows = []
    for dx, y in ((1.7, -1.7), (1.7, -2.6), (-.8, -2.6), (-.8, 2.6), (1.7, 2.6), (1.7, 1.7)):
        r = []
        for i, p in enumerate(A): c = V3((0, 0, 29)) if p.z >= 28.5 else V3((0, 0, p.z)); d = (c - p).normalized(); r.append(V3((p.x, y, p.z)) + d * dx)
        rows.append(r)
    P.grid(rows, [[(i / 6, k / 6) for i in range(len(A))] for k in range(6)], f, True)
    for z in (12, 27): P.box(-14, 14, -2.5, 2.5, z, z + 2.8, .5, f, "x", 16); [S.stud(P, x, -2.5, z + 1.4, .7, steel(P), I, .8, 7, 2) for x in (-10, 10)]
    P.box(-3.6, 3.6, -3.4, 3.4, 15.4, 26, .8, steel(P), "z", 16); [P.box(-.8, .8, y, y + .3, 17.6, 21.4, .1, S.deep(P)) for y in (-3.6, 3.3)]; [P.lathe((0, 0, 0), [(1.45, 0), (1.3, .25), (.02, .3)], S.deep(P), 10, M=Matrix.Translation((0, sg * 3.4, 21.8)) @ Matrix.Rotation(sg * -math.pi / 2, 4, "X") @ Matrix.Rotation(math.pi if sg < 0 else 0, 4, "X")) for sg in (1,)]; return P
def door_shrine():
    """flat door standing in the arch of the shrine wall: pale steel frame, two bands, nine wooden fields, key plate (rooms 1, 19); 27 wide, 46 high"""
    P = Piece("Door_Shrine", 3); t, f, s = S.logwood(P), dark(P), steel(P); P.box(-13.4, 13.4, -.9, 1.4, .5, 45.6, .3, S.deep(P), "z", 32)
    for i in range(3):
        for a, b in ((4, 13.2), (16.8, 28.4), (32, 42.5)): x = (-9.6, -3.2, 5.2)[i]; w = (5.2, 7.2, 5.2)[i]; P.box(x, x + w, -1.7, 1, a, b, .5, t, "z", 32, off=(i * .25, a * .03)) if not (i == 1 and a > 10 and a < 20) else None
    for z in (13.4, 28.8): P.box(-11, 12, -2.5, 1, z, z + 2.9, .6, f, "x", 16); [S.stud(P, x, -2.5, z + 1.45, .7, s, I, .8, 7, 2) for x in (-9, 10)]
    P.box(-13.6, -10.6, -2.9, 1.6, .2, 46, .7, s, "z", 16); P.box(11.0, 13.6, -2.9, 1.6, .2, 46, .7, f, "z", 16); P.box(-10.7, 11.1, -2.7, 1.6, .2, 3.4, .7, f, "x", 16); P.box(-10.7, 11.1, -2.7, 1.6, 42.8, 46, .7, f, "x", 16); P.box(-3.6, 4.0, -2.9, 1, 17, 28, .8, s, "z", 16)
    P.lathe((0, 0, 0), [(1.6, 0), (1.5, .25), (.02, .3)], S.deep(P), 12, M=Matrix.Translation((.2, -2.9, 23.6)) @ Matrix.Rotation(math.pi / 2, 4, "X")); P.box(-.7, 1.1, -3.2, -2.8, 18.8, 23, .1, S.deep(P)); return P
def crate():
    P = Piece("Crate_Iron", 4); t, f = S.logdark(P), steel(P); a = 7.9
    for k in range(4):
        M = Rz(k * math.pi / 2)
        for i in range(3): P.box(-a + 1.4, a - 1.4, -a + .5, -a + 2, 1.5 + 4.4 * i, 5.7 + 4.4 * i, .35, t, "x", 32, off=(k * .25, i * .3), M=M)
        for z in (0, 14.0): P.box(-a + 1.9, a - 1.9, -a + .1, -a + 1.8, z, z + 2.0, .5, f, "x", 16, M=M)
        P.box(-a, -a + 2, -a, -a + 2, 0, 16, .5, f, "z", 16, M=M); [S.stud(P, x, -a, z, .5, dark(P), M, .7, 6, 2) for x in (-a + 3.4, a - 3.4) for z in (1.0, 15.0)]
    for i in range(3): P.box(-a + 1.4, a - 1.4, -a + 1.7 + 4.2 * i, -a + 5.7 + 4.2 * i, 13.5, 15.4, .35, t, "x", 32, off=(.5, i * .3))
    P.box(-a + 1, a - 1, -a + 1, a - 1, .1, .9, .1, t); return P
def ball(name, r):
    P = Piece(name, 5); g = P.rng; m, n = 20, 32; K = [(V3(g.normal(size=3)).normalized(), g.uniform(.10, .26)) for _ in range(16)]; rows = []      # cast iron with a few dents
    for i in range(m + 1):
        t = math.pi * i / m; row = []
        for j in range(n + 1): a = tau * (j % n) / n; d = V3((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), -math.cos(t))); k = 1 - sum(.030 * math.exp(-((d - q).length / w) ** 2) for q, w in K); row.append(d * r * k + V3((0, 0, r)))
        rows.append(row)
    P.grid(rows, [[(j / n * 4, i / m * 2) for j in range(n + 1)] for i in range(m + 1)], cast(P)); return P
def spike_ball(name, r, L, n):
    P = Piece(name, 6); s = cast(P); P.blob((0, 0, 0), r, s, n=22, m=14); ga = math.pi * (3 - math.sqrt(5)); st = own(P, "shrine_spike", S._spike)
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; q = math.sqrt(1 - z * z); d = V3((q * math.cos(ga * i), q * math.sin(ga * i), z)); M = d.to_track_quat("Z", "Y").to_matrix().to_4x4(); b = L * .42
        P.lathe((0, 0, 0), [(b * 1.35, r * .95), (b * 1.3, r * 1.03), (b, r * 1.07)], s, 8, M=M); P.lathe((0, 0, 0), [(b, r * 1.06), (b * .45, r + L * .55), (.02, r + L)], st, 8, M=M)
    P.v = [(x, y, z + r + L * .8) for x, y, z in P.v]; return P
def great_block():
    P = Piece("Block_Great", 7); s = stone(P, "great_block", (128, 128, 132), 311, (92, 92, 90)); d = stone(P, "great_block_dark", (84, 84, 90), 312); h = 15.6
    for k in range(4):
        z0, z1 = 6.2 * k + .2, 6.2 * (k + 1) - .5; e = (0, .2, .0, .25)[k]; P.box(-h + e, h - e, -h + e, h - e, z0, z1, 1.0, s if k % 2 else d, "x", 32, off=(k * .3, k * .2)); P.box(-h + 1.2, h - 1.2, -h + 1.2, h - 1.2, z1 - .4, z1 + 1, .1, S.joint(P))
    P.box(-h - .3, h + .3, -h - .3, h + .3, 24.8, 31.0, 1.5, s, "x", 32); a = 10.6
    for i in range(4): M = Rz(i * math.pi / 2); P.box(-a, a - 2.5, -a, -a + 2.4, 30.6, 32, .6, s, "x", 32, off=(i * .2, 0), M=M)
    for i in range(3): P.box(-a + 3, a - 3, -6 + 4.4 * i, -2.6 + 4.4 * i, 30.6, 31.6, .5, d, "x", 32, off=(0, i * .3))
    M = I                                                # the tablet with the writing, front side
    P.box(-5.4, 5.4, -h - 1.6, -h + 1, 4, 23.6, .9, s, "z", 32, M=M)
    def tablet(): p = Paint(8.4, 17, (118, 118, 122), 24, .06, 313); [p.glyphs(.9, 7.6, 1.6 + 2.1 * i, 1.35, (62, 62, 66), .26, 5 + i) for i in range(5)]; p.fill(p.curve([(1.6, 13.6), (3.4, 14.6), (5.0, 13.4), (6.8, 14.8)], .7), (214, 40, 24), .1); p.fill(p.curve([(2.2, 12.6), (4.6, 13.0), (6.4, 12.6)], .4), (190, 34, 20), .1); return material("tablet", p.c, .9)
    P.box(-4.2, 4.2, -h - 2.0, -h, 5.3, 22.3, .3, s, "z", 32, special={"-y": own(P, "tablet", tablet)}, M=M); return P
def switch_round(on):
    P = Piece("Switch_Round_On" if on else "Switch_Round", 8); f = dark(P); s = steel(P); P.lathe((0, 0, 0), [(8.6, 0), (8.6, 1.2), (7.6, 2.2), (6.7, 2.6), (6.2, 2.2), (.02, 2.0)], f, 28)
    for k in range(8): a = tau * k / 8; P.blob((7.7 * math.cos(a), 7.7 * math.sin(a), 2.3), 2.0, s if k % 2 else f, (1, 1, .9), 10, 6)
    P.lathe((0, 0, 0), [(6.1, 1.6), (6.0, 3.2), (4.9, 5.0), (2.8, 6.2), (.02, 6.6)] if not on else [(6.1, 1.2), (6.0, 2.0), (4.9, 3.0), (2.8, 3.6), (.02, 3.8)], plain(P, "button_brown", (158, 104, 66), .35, 0, .06, 315) if not on else plain(P, "button_red", (214, 26, 14), .25, 0, .04, 316, ((200, 14, 6), .8)), 24); return P
def switch_square(on):
    P = Piece("Switch_Square_On" if on else "Switch_Square", 9); s = stone(P, "switch_stone", (176, 176, 182), 317, (120, 120, 122)); d = dark(P); c = plain(P, "copper_line", (196, 108, 40), .35, .3, .06, 318); a = 7.9
    P.box(-a, a, -a, a, 0, 6.6, .7, s, "x", 32); P.box(-a + .3, a - .3, -a + .3, a - .3, 6.4, 8.0, .1, c); P.box(-a, a, -a, a, 7.6, 14.6, .7, s, "x", 32, off=(.4, .2))
    for i in range(4): M = Rz(i * math.pi / 2); P.box(-a, a - 2.7, -a - .1, -a + 2.6, 13.6, 16, .7, d, "x", 16, M=M); [P.box(sg * (a - .7) - .7, sg * (a - .7) + .7, -a - .3, -a + 1, .4, 13.8, .4, d, "z", 16, M=M) for sg in (-1, 1)]
    z = 14.9; t = plain(P, "plate_off", (96, 52, 24), .5, 0, .08, 319) if not on else plain(P, "plate_on", (255, 226, 150), .3, 0, .04, 320, ((255, 190, 80), 3.0)); P.box(-5.2, 5.2, -5.2, 5.2, z - 2, z, .5, t); return P
def drip():
    """small platform hung with dripping stone (type 21, yellow in both shrines)"""
    P = Piece("Platform_Drip", 10); s = stone(P, "drip_stone", (206, 160, 62), 321, (134, 92, 34)); g = P.rng; P.box(-7.9, 7.9, -7.9, 7.9, -3.4, 0, 1.0, s, "x", 32); P.box(-5.6, 5.6, -5.6, 5.6, -.6, .3, .25, stone(P, "drip_top", (232, 192, 96), 322, (180, 130, 56)), "x", 32)
    for i in range(5):
        for j in range(5): x, y = -6.4 + 3.2 * i, -6.4 + 3.2 * j; q = max(abs(x), abs(y)) / 6.4; L = (12.5 - 6.5 * q) * g.uniform(.75, 1.15); r = 2.0; P.lathe((x, y, 0), [(.02, -3 - L), (r * .35, -3 - L * .62), (r * .75, -3 - L * .25), (r, -2.6)], s, 7)
    return P
def wood_platform():
    P = Piece("Platform_Wood", 11); t, d = S.logwood(P), S.logdark(P); a = 15.8
    for k in range(4):
        M = Rz(k * math.pi / 2); P.box(-a, a - 3, -a, -a + 3, -8, .1, .7, t, "x", 32, off=(k * .25, k * .3), M=M)
        for i in range(6): x = -12.6 + 5.0 * i; P.box(x - .9, x + .9, -a - .5, -a + .5, -7.4, -.8, .3, d, "z", 32, off=(i * .2, 0), M=M)
        S.stud(P, -a + 1.5, -a, -2.2, .7, steel(P), M, .8, 7, 2)
    for i in range(6): x = -a + 3.2 + 4.24 * i; P.box(x, x + 4.05, -a + 3.1, a - 3.1, -3, -.25 + .15 * (i % 2), .5, t, "y", 32, off=(i * .25, i * .37))
    P.box(-a + 2, a - 2, -a + 2, a - 2, -7, -3, .3, d, "x", 32); return P
def thin(name, a, h, top, side, bits=None, frame=False):
    P = Piece(name, 12); g = P.rng; s, q = stone(P, name.lower() + "_top", *top), stone(P, name.lower() + "_side", *side); n = 6 if a < 10 else 10; P.box(-a, a, -a, a, -h * .45, 0, .7, s, "x", 32)
    for k in range(4):                                   # broken underside
        M = Rz(k * math.pi / 2)
        for i in range(n): x = -a + 2 * a * (i + .5) / n; w = a / n; L = h * g.uniform(.35, .62); P.box(x - w + .1, x + w - .1, -a + .25, -a + a * .7, -h * .42 - L, -h * .4, .6, q, "x", 32, off=(g.random(), g.random()), M=M)
        if bits: [P.blob(M @ V3((g.uniform(-a + 1, a - 1), -a + .1, -h * g.uniform(.2, .7))), .75, plain(P, "moss_bit", (52, 142, 84), .9, 0, .1, 325), (1.2, .5, .9), 7, 4) for _ in range(5)]
    P.box(-a * .6, a * .6, -a * .6, a * .6, -h * 1.15, -h * .5, .8, q, "x", 32)
    if frame:
        i = a * .56; [P.box(-i, i, -i - .5, -i + .7, -.4, .35, .25, q, "x", 32, M=Rz(k * math.pi / 2)) for k in range(4)]; P.box(-i * .72, i * .72, -i * .72, i * .72, -.4, .25, .25, stone(P, "marble_plate", (226, 226, 232), 327, (170, 172, 180)), "x", 32)
    return P
def raft():
    P = Piece("Raft", 13); r = 3.6; z = -r
    for i in range(4): y = -11.4 + 7.6 * i; j = P.rng.uniform(-.7, .7, 2); S.log(P, (-15.2 + j[0], y, z), (15.2 + j[1], y, z), r, None, 14)
    for x in (-10.8, 10.8):
        S.log(P, (x, -15, -.4), (x, 15, -.4), 1.35, S.logdark(P), 9)
        for i in range(4): y = -11.4 + 7.6 * i; P.tube([V3((x + 1.9 * math.cos(a), y + 2.3 * math.sin(a) * .35 + (a - math.pi) * .22, -.7 + 2.1 * math.sin(a))) for a in np.linspace(-.3, math.pi + .3, 9)], .5, P.m("rope"), 6); P.tube([V3((x - 1.9 * math.cos(a), y + (a - math.pi) * .3, -.7 + 2.15 * math.sin(a))) for a in np.linspace(-.3, math.pi + .3, 9)], .45, P.m("rope"), 6)
    return P
L = {"Iron_Gate": gate, "Door_Locked": door_locked, "Door_Shrine": door_shrine, "Crate_Iron": crate, "Ball_Small": lambda: ball("Ball_Small", 7.5), "Ball_Large": lambda: ball("Ball_Large", 13.5), "Spike_Ball_Small": lambda: spike_ball("Spike_Ball_Small", 5.4, 2.6, 26), "Spike_Ball_Large": lambda: spike_ball("Spike_Ball_Large", 7.6, 4.2, 26),
     "Block_Great": great_block, "Switch_Round": lambda: switch_round(0), "Switch_Round_On": lambda: switch_round(1), "Switch_Square": lambda: switch_square(0), "Switch_Square_On": lambda: switch_square(1), "Platform_Drip": drip, "Platform_Wood": wood_platform,
     "Platform_Earth": lambda: thin("Platform_Earth", 7.9, 6.5, ((226, 166, 70), 331, (178, 112, 40)), ((150, 88, 34), 332, (96, 58, 26)), True), "Platform_Stone": lambda: thin("Platform_Stone", 7.9, 5.5, ((178, 178, 182), 333, (130, 130, 132)), ((122, 122, 128), 334, (84, 84, 88)), None, True), "Platform_Stone_Large": lambda: thin("Platform_Stone_Large", 15.8, 8, ((178, 178, 182), 335, (130, 130, 132)), ((122, 122, 128), 336, (84, 84, 88)), None, True), "Raft": raft}
objs = {}
for n, f in L.items():
    if ONLY and n not in ONLY: continue
    P = f(); o = P.build(44); G.export(o, n); objs[n] = o
for o in objs.values(): z = min(v.co.z for v in o.data.vertices); o.data.transform(Matrix.Translation((0, 0, max(0, -z))))      # for the pictures only
def sheet(names, name, width, px=(1700, 760), views=((-20, 24),)):
    A = [objs[n] for n in names if n in objs]
    for o in objs.values(): o.hide_render = o not in A
    if A: G.group_sheet(A, name, width, px, views, 24, 8, (.12, .12, .13))
sheet(["Iron_Gate", "Door_Locked", "Door_Shrine", "Block_Great", "Ball_Large", "Spike_Ball_Large", "Crate_Iron"], "gross", 260); sheet(["Ball_Small", "Spike_Ball_Small", "Switch_Round", "Switch_Round_On", "Switch_Square", "Switch_Square_On", "Platform_Drip", "Platform_Earth", "Platform_Stone", "Platform_Stone_Large", "Platform_Wood", "Raft"], "klein", 350)
