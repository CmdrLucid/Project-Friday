"""THINGS OF THE THIEVES' HIDEOUT (2026-12-24).   python3 remake/tools/build_asset.py thieves_things   (ONLY=Name)
Lithograph (item $27: stone plate with the picture of Gola), Platform_Plank (entity $71 small wood platform, 16 x 16, 8 high), Body (entity $4E, the dead treasure hunter who sits at the wall of 192 / 210 / 221).
Origin as in the other kits: middle of the foot, x east, y towards the south = the front, z up."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import numpy as np
import gameprop as G
from homeprops import Piece
from joinery import own, plain, iron
from mathutils import Matrix, Vector as V3
G.start(); G.SMALL = True; ONLY = os.environ.get("ONLY", ""); objs = []; tau = math.tau
from groundkit import tilenoise
def lithograph():
    P = Piece("Lithograph", 39)
    def pic():
        k = 16; W, H = 16, 22; X, Y = np.meshgrid((np.arange(W * k) + .5) / k, (np.arange(H * k) + .5) / k); t = tilenoise(X, Y, 32); c = np.array((168., 158, 132)) * (1 + .10 * t(9, 1) + .07 * t(3, 2) + .05 * t(.8, 3))[..., None]; ink = np.zeros(X.shape)
        def blob(cx, cy, rx, ry, w=.22): d = np.hypot((X - cx) / rx, (Y - cy) / ry); return np.clip(1.4 - np.abs(d - 1) * min(rx, ry) / w, 0, 1)
        for q in ((8, 11.5, 4.2, 5.2), (8, 17.2, 2.6, 2.2), (4.2, 6.2, 1.5, 2.6), (11.8, 6.2, 1.5, 2.6), (3.0, 12.4, 1.3, 3.4), (13.0, 12.4, 1.3, 3.4)): ink = np.maximum(ink, blob(*q))      # Gola: a squat god with horns, five stones in his body
        for sg in (-1, 1): u = X - 8 - sg * (2.2 + (Y - 18.4) * .8); ink = np.maximum(ink, np.clip(1.4 - np.abs(u) / .28, 0, 1) * (Y > 18.6) * (Y < 20.6)); ink = np.maximum(ink, np.clip(1.3 - np.hypot(X - 8 - sg * 1.0, Y - 17.8) / .42, 0, 1))
        ink = np.maximum(ink, np.clip(1.4 - np.abs(np.abs(X - 8) + np.abs(Y - 16.1) * 3 - 1.4) / .3, 0, 1)); stones = np.zeros((*X.shape, 3)); m = np.zeros(X.shape)
        for i, (a, b, col) in enumerate(((8, 14.2, (196, 40, 36)), (5.7, 12.0, (60, 90, 200)), (10.3, 12.0, (60, 150, 74)), (6.6, 9.0, (214, 180, 60)), (9.4, 9.0, (140, 70, 170)))): d = np.hypot(X - a, Y - b); q = np.clip(1.2 - d / .62, 0, 1); stones += q[..., None] * np.array(col, float); m = np.maximum(m, q); ink = np.maximum(ink, np.clip(1.4 - np.abs(d - .95) / .2, 0, 1))
        r = np.random.default_rng(4)
        for i in range(26): a, b = 1.6 + (i % 13) * 1.02, 2.4 - (i // 13) * 1.1; ink = np.maximum(ink, np.clip(1.3 - np.abs((X - a) * math.cos(i) + (Y - b) * math.sin(i)) / .16, 0, 1) * (np.hypot(X - a, Y - b) < .42))
        c = c * (1 - .70 * ink)[..., None]; c = c * (1 - m[..., None]) + stones * m[..., None]; return G.material("litho_front", c, .8, normal=-ink * 2.0 + .5 * t(3, 2))
    s = own(P, "litho_front", pic); e = plain(P, "litho_side", (140, 130, 106), .9, 0, .14, 5, size=16); P.box(-8.6, 8.6, -1.3, 1.3, .2, 23.4, .9, e, "z", 32); P.face([V3((-7.8, -1.34, .8)), V3((7.8, -1.34, .8)), V3((7.8, -1.34, 22.6)), V3((-7.8, -1.34, 22.6))], [(0, 0), (1, 0), (1, 1), (0, 1)], s); return P
def plank_platform():
    P = Piece("Platform_Plank", 113); w = own(P, "plank_wood", lambda: G.wood("plank_wood", (186, 126, 58), 4, 113, 512, .7, 1.0)); d = own(P, "plank_dark", lambda: G.wood("plank_dark", (116, 70, 30), 4, 114, 256, .8, .9)); g = P.rng
    for x in (-5.6, 5.6): P.box(x - 1.5, x + 1.5, -7.6, 7.6, -8.0, -2.6, .5, d, "y", 32, off=(g.random(), g.random()))
    for y in (-7.0, 7.0): P.box(-7.7, 7.7, y - .8, y + .8, -7.2, -2.9, .4, d, "x", 32, off=(g.random(), g.random()))
    for i in range(4): y = -8 + 4 * i; P.box(-8 + g.uniform(0, .25), 8 - g.uniform(0, .25), y + .12, y + 3.88, -2.7 + g.uniform(-.1, .1), g.uniform(-.12, .02), .4, w, "x", 32, off=(int(g.integers(4)) / 4, g.random())); [P.blob((x, y + 2, .0), .38, iron(P), (1, 1, .5), 8, 5) for x in (-5.6, 5.6)]
    return P
def body():
    """sits against the wall, head on his breast, long brown hair, white shirt under a brown coat (sprite), the coat in rags round him; nobody left to answer"""
    P = Piece("Body", 78); g = np.random.default_rng(8); coat = plain(P, "body_coat", (150, 88, 44), .95, 0, .16, 21, size=32); rag = plain(P, "body_rag", (206, 200, 186), .95, 0, .18, 22, size=32); trousers = plain(P, "body_trousers", (112, 74, 46), .95, 0, .14, 23, size=16); hair = plain(P, "body_hair", (112, 58, 34), .8, 0, .16, 24, size=16); bone = plain(P, "body_bone", (212, 204, 182), .75, 0, .1, 25, size=16); boot = plain(P, "body_boot", (84, 56, 36), .7, 0, .14, 26, size=16); pit = plain(P, "body_dark", (16, 14, 14), 1, 0, .1, 27)
    def limb(pts, r, s): P.tube([V3(p) for p in pts], r, s, 12, vlen=16)
    # coat: hangs from the shoulders, spreads over the ground in folds
    n, m = 30, 12; rows = []
    for j in range(m + 1):
        q = j / m; z = 17.5 * (1 - q) ** 1.15; row = []
        for i in range(n + 1): a = tau * (i % n) / n; r = 4.4 + 5.2 * q ** 1.8 + (.35 + 1.5 * q ** 2) * math.sin(5 * a + .8) * q + .5 * q * math.sin(9 * a + 2); row.append(V3((r * 1.10 * math.cos(a), 1.8 + (r * (.86 if math.sin(a) < 0 else .52)) * math.sin(a), max(.15, z + .5 * q * math.sin(4 * a)))))
        rows.append(row)
    P.grid(rows[::-1], [[(i / n * 2, j / m) for i in range(n + 1)] for j in range(m + 1)], coat); P.blob((0, 1.9, 16.6), 4.9, coat, (1.18, .82, .62), 18, 10, .03)
    for sg in (-1, 1):
        limb(((sg * 2.6, -1.0, 4.0), (sg * 4.6, -7.0, 7.4 - sg * 1.4), (sg * 5.2, -11.0, 1.6)), [2.5, 2.2, 1.8], trousers) if sg > 0 else limb(((-2.6, -1.0, 3.4), (-4.4, -7.6, 3.0), (-5.8, -13.0, 1.9)), [2.5, 2.1, 1.7], trousers)
        x, y = (5.4, -12.4) if sg > 0 else (-6.3, -14.8); P.blob((x, y, 1.7), 1.9, boot, (.9, 1.5, .85), 12, 8); P.blob((x, y - 1.6, 2.4 if sg < 0 else 1.5), 1.5, boot, (.85, 1.0, 1.1), 10, 7)
        limb(((sg * 5.4, 1.4, 15.6), (sg * 7.6, -1.6, 9.6), (sg * 6.6, -5.6, 4.4 + sg)), [2.1, 1.8, 1.5], rag)
        for k in range(4): a = -1.2 + .5 * k; P.tube([V3((sg * 6.6, -5.8, 4.2 + sg)), V3((sg * 6.6 + 1.5 * math.sin(a), -7.4 - .4 * math.cos(a), 3.0 + sg)), V3((sg * 6.6 + 2.0 * math.sin(a), -8.6, 1.9 + sg))], .34, bone, 6)
    P.blob((.3, -1.9, 20.6), 3.7, bone, (.92, 1.0, 1.05), 18, 12, .02); P.blob((.4, -4.4, 18.4), 2.2, bone, (.95, .8, .75), 12, 8)            # head sunk to the breast
    for sg in (-1, 1): P.blob((.35 + sg * 1.35, -5.0, 20.2), .85, pit, (1, .6, 1.05), 10, 6)
    P.blob((.4, -5.6, 19.0), .4, pit, (.8, .5, 1.3), 8, 5)
    for i in range(34):                                  # hair: strands that fall over face and shoulders
        a = tau * i / 34 + g.uniform(-.06, .06); front = math.cos(a - tau * .75); r = 3.75; L = g.uniform(8, 12) if front < .55 else g.uniform(4.0, 6.5); x, y = .3 + r * .93 * math.cos(a), -1.9 + r * math.sin(a)
        P.tube([V3((.3 + 1.2 * math.cos(a), -1.9 + 1.2 * math.sin(a), 24.6)), V3((.3 + 3.1 * math.cos(a), -1.9 + 3.3 * math.sin(a), 23.0)), V3((x * 1.05, y - .1, 20.4)), V3((x * 1.12 + g.uniform(-.4, .4), y - .3 * front, 24.0 - L * .75)), V3((x * 1.1 + g.uniform(-.7, .7), y - .2, 24.4 - L))], [.8, 1.05, .95, .65, .15], hair, 7, vlen=12)
    P.blob((.3, -1.6, 22.6), 3.6, hair, (1.0, 1.02, .72), 16, 10, .05)
    return P
def wall_candle():
    """the yellow candle of the green rooms on its shell of drip stone (cavekit.candle), one light each; origin: wall face, foot of the candle, it looks towards the front"""
    import cavekit as C; P = Piece("Wall_Candle", 7); P.marks = [("Candle", C.candle(P, 0, 0), 3.4)]; return P
def raft_dock():
    """landing stage of the raft, 183: four round logs side by side towards the water, two pairs of posts (measured for the light shape, recipes/dock_183.py); origin: middle of the deck, z 0 = where he stands"""
    P = Piece("Raft_Dock", 183); w = own(P, "dock_bark", lambda: G.wood("dock_bark", (150, 104, 56), 4, 183, 512, .8, 1.1)); d = own(P, "dock_dark", lambda: G.wood("dock_dark", (104, 68, 36), 4, 184, 256, .85, .9)); e = plain(P, "dock_end", (206, 168, 108), .8, 0, .16, 31, size=16); g = P.rng
    for k, y in enumerate((-12, -4, 4, 12)):
        a, b = -9.5 + g.uniform(-1, 1), 10.5 + g.uniform(-1.4, .8); n = 14; r = 4.1 + g.uniform(-.15, .15); rows = []
        for i in range(7): x = a + (b - a) * i / 6; rows.append([V3((x, y + r * (1 + .03 * math.sin(3 * t + i)) * math.cos(t), -r + r * (1 + .03 * math.sin(2 * t + i * 1.7)) * math.sin(t))) for t in [tau * j / n for j in range(n + 1)]])
        P.grid(rows, [[(i * .11 + .2 * k, j / n) for j in range(n + 1)] for i in range(7)], w)
        for q, sg in ((rows[0], -1), (rows[-1], 1)): f = q[:-1][::-1] if sg > 0 else q[:-1]; P.face(f, [(.5 + .4 * math.cos(tau * j / n), .5 + .4 * math.sin(tau * j / n)) for j in range(n)], e); P.face(f[::-1], [(.5, .5)] * n, e)
    for x in (-6.5, 7.0): P.tube([V3((x, -15.4, -9.6)), V3((x, 15.4, -9.6))], 2.0, d, 10, vlen=32)
    for y in (-11, 11): P.tube([V3((7.0, y, -34)), V3((7.0, y, -7.5))], 2.3, d, 10, vlen=32)
    return P
def treasure_gate(slab=False):
    """door of the treasure room (226): an arch of blue grey stones in the ochre rock, 48 wide, 52 high; its slab of the same stones with a golden ball in a ring of iron.  origin: middle of the threshold, it looks towards the front"""
    from stonemaps import brickwork; P = Piece("Treasure_Gate_Slab" if slab else "Treasure_Gate", 226); s = own(P, "tgate_stone", lambda: brickwork("tgate_stone", (134, 146, 164), (62, 68, 78), 8.0, 5.33, 9, moss=(96, 112, 84))); k = plain(P, "tgate_dark", (12, 13, 15), 1, 0, .1, 41); r0, h0 = 21.0, 30.0
    O = [(-r0, 0)] + [(-r0 * math.cos(a), h0 + r0 * math.sin(a)) for a in np.linspace(0, math.pi, 19)] + [(r0, 0)]
    if slab:
        P.face([V3((x, -1.0, z)) for x, z in O], [(x / 32, z / 32) for x, z in O], s); P.face([V3((x, 3.0, z)) for x, z in O[::-1]], [(x / 32, z / 32) for x, z in O[::-1]], s); au = plain(P, "tgate_gold", (240, 196, 70), .25, .4, .05, 42, ((230, 170, 40), .35)); ir = iron(P)
        P.blob((0, -2.6, 27), 5.2, au, (1, .7, 1), 22, 14); P.tube([V3((7.4 * math.cos(a), -1.6, 27 + 7.4 * math.sin(a))) for a in np.linspace(0, tau, 25)[:-1]], 1.15, ir, 9, closed=True)
        for a in (math.pi / 4 + math.pi / 2 * i for i in range(4)): P.tube([V3((7 * math.cos(a), -1.4, 27 + 7 * math.sin(a))), V3((13 * math.cos(a), -1.2, 27 + 13 * math.sin(a)))], .9, ir, 8); P.blob((13 * math.cos(a), -1.6, 27 + 13 * math.sin(a)), 1.7, ir, (1, .6, 1), 10, 7)
        return P
    g = P.rng; P.face([V3((x * .98, -.5, z)) for x, z in O], [(x / 64, z / 64) for x, z in O], k)
    for (a, b), (c, d) in zip(O, O[1:]): P.face([V3((a, -1, b)), V3((c, -1, d)), V3((c, 22, d)), V3((a, 22, b))], [(0, 0), (.3, 0), (.3, .7), (0, .7)], s); P.face([V3((a, -1, b)), V3((a, 22, b)), V3((c, 22, d)), V3((c, -1, d))], [(0, 0), (0, .7), (.3, .7), (.3, 0)], s)
    P.face([V3((-r0, -1, .1)), V3((r0, -1, .1)), V3((r0, 22, .1)), V3((-r0, 22, .1))], [(0, 0), (1.3, 0), (1.3, .7), (0, .7)], s)
    e = [plain(P, "tgate_edge_%d" % i, c, .8, 0, .16, 43 + i, size=16) for i, c in enumerate(((150, 160, 176), (128, 138, 156), (164, 172, 184)))]
    for sg in (-1, 1):
        for j in range(3): P.box(min(sg * r0, sg * (r0 + 6.4)), max(sg * r0, sg * (r0 + 6.4)), -4.2 + g.uniform(-.4, .3), 6, 10 * j + .2, 10 * j + 9.8, 1.4, e[int(g.integers(3))], "x", 32, off=(g.random(), g.random()))
    for j in range(11): a0, a1 = math.pi * j / 11 + .02, math.pi * (j + 1) / 11 - .02; a = (a0 + a1) / 2; w = (a1 - a0) * (r0 + 3.2) / 2; M = Matrix.Translation((-math.cos(a) * (r0 + 3.2), 0, h0 + math.sin(a) * (r0 + 3.2))) @ Matrix.Rotation(-(math.pi / 2 - a), 4, "Y") ; P.box(-w, w, -4.4 + g.uniform(-.5, .4), 6, -3.3, 3.3 + (1.2 if j == 5 else 0), 1.3, e[int(g.integers(3))], "x", 32, off=(g.random(), g.random()), M=M)
    return P
def dark_mouth():
    """the black of the river cave behind the ochre arch (183): the raft goes into it"""
    P = Piece("Dark_Mouth", 184); k = plain(P, "mouth_dark", (7, 9, 12), 1, 0, .05, 50); O = [(-25, -20), (-25, 26)] + [(-25 * math.cos(a), 26 + 25 * math.sin(a)) for a in np.linspace(.1, math.pi - .1, 13)] + [(25, 26), (25, -20)]; P.face([V3((x, -5.0, z)) for x, z in O], [(.5, .5)] * len(O), k); P.face([V3((x, -5.0, z)) for x, z in O[::-1]], [(.5, .5)] * len(O), k); return P
L_ = {"Dark_Mouth": dark_mouth, "Raft_Dock": raft_dock, "Treasure_Gate": treasure_gate, "Treasure_Gate_Slab": lambda: treasure_gate(True), "Wall_Candle": wall_candle, "Lithograph": lithograph, "Platform_Plank": plank_platform, "Body": body}
for n, f in L_.items():
    if ONLY and n not in ONLY.split(","): continue
    P = f(); o = P.build(40); objs.append(o); G.export(o, n, getattr(P, "marks", ()))
G.group_sheet(objs, "dinge" if len(objs) > 1 else objs[0].name.lower(), 90, (1500, 900), ((float(os.environ.get("TURN", "25")), 26),), samples=24, gap=8, floor=(.16, .18, .17))
