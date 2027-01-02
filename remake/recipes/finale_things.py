"""THINGS OF THE WAY TO KING NOLE, folder finale_things/.   python3 remake/tools/build_asset.py finale_things
Stair_Step  one step of the endless stairway (421): 48 wide, 64 deep, 16 high, origin = middle of its front edge on the lower level, it goes up to the north (+y in Blender); curls of iron on both sides.  Stair_Gate  the gate of two leaves at its top (Leaf_L, Leaf_R).
Pillar_Glass / Pillar_Foot  the pillars of 114.  Gold_Heap_A / B / C  the treasure deep below the platform of 111."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G
from homeprops import Piece
from mathutils import Matrix, Vector as V3
G.start(); G.SMALL = True
import finalekit as K
import numpy as np
from joinery import own, plain
def rail(P, sx):      # wrought iron after the drawing of 421 (user 2026-12-27: the railing 'passt noch nicht'): no bar, one great curl after the other, two to a step; each rises out of a small one at its foot, runs under itself, up, over and in
    m = own(P, "fin_rail", lambda: G.material("fin_rail", np.ones((8, 8, 3)) * np.array((26, 92, 146), float), .30, .55)); x = sx * 24.3; T = np.linspace(0, 1, 74); a0 = math.radians(205)
    for y0 in (18.0, 50.0):
        z0 = 34.6; pt = lambda u: (a0 + u * math.radians(830), 15.0 * (1 - u) ** .8 + 1.9 * u + 5.2 * math.exp(-9 * u))
        W = [V3((x, y0 + r * math.cos(a), z0 + r * math.sin(a))) for a, r in map(pt, T)]; b = W[0]; d = (W[1] - W[0]).normalized(); c = b + V3((0, d.z, -d.y)) * -3.5      # the small curl turns the other way, off the beginning of the great one
        q = math.atan2(b.z - c.z, b.y - c.y); small = [V3((x, c.y + 3.5 * (1 - .72 * u) * math.cos(q + 7.4 * u), c.z + 3.5 * (1 - .72 * u) * math.sin(q + 7.4 * u))) for u in np.linspace(1, 0, 24)]
        P.tube(small[:-1] + W, [.42 + .5 * k / 23 for k in range(23)] + [.95 + .45 * math.sin(math.pi * min(1, u * 1.6)) - .5 * u for u in T], m, 9); P.blob(W[-1], 1.25, m, n=12, m=8); P.blob(small[0], .75, m, n=10, m=7)
        foot = min(W, key=lambda v: v.z); P.rings([((x, foot.y, z), r, None) for r, z in ((2.3, 16.6), (2.3, 17.5), (1.5, 18.1), (1.0, foot.z))], m, 14)      # held on the edge of the step
def step():
    P = Piece("Stair_Step", 5); P.box(-24, 24, 0, 65, 0, 16, .6, K.slate(P), "x", 64); P.box(-25.2, -23.4, -.6, 65, -8, 17.2, .5, K.teal(P), "y", 32); P.box(23.4, 25.2, -.6, 65, -8, 17.2, .5, K.teal(P), "y", 32); P.box(-24, 24, -1.0, 2.2, 14.2, 16.5, .5, K.teal(P), "x", 32); P.box(-24, 24, 0, 65, -10, .5, .4, K.teal(P), "x", 32)
    for sx in (-1, 1): rail(P, sx)
    return P
def gate():
    P = Piece("Stair_Gate", 6); s, d = K.slate(P), K.teal(P); g = K.gold(P)
    for sx in (-1, 1): P.box(sx * 24 - 5, sx * 24 + 5, -5, 5, 0, 74, 1.2, d, "z", 32); P.rings([((sx * 24, 0, z), r, None) for r, z in ((6.5, 74), (7.4, 76), (5, 80), (3.2, 86), (.2, 92))], K.iron(P), 20)
    P.box(-29, 29, -5, 5, 70, 78, 1.2, d, "x", 32); [P.box(-26, 26, sy * 5 - .6, sy * 5 + .6, 73, 75, .4, g, "x", 16) for sy in (-1, 1)]; return P
def leaf(name, sx):
    P = Piece(name, 7); s, g = K.light(P, "fin_leaf", (168, 186, 150), .10, .6), K.gold(P); P.box(min(0, sx * 19), max(0, sx * 19), -1.6, 1.6, 0, 70, .6, s, "z", 32)
    for z in (12, 35, 58): [P.box(min(sx * 2.5, sx * 16.5), max(sx * 2.5, sx * 16.5), sy * 1.9 - .5, sy * 1.9 + .5, z - 9, z + 9, .8, K.teal(P), "x", 16) for sy in (-1, 1)]; [P.blob(V3((sx * 9.5, sy * 2.6, z)), 3.0, g, (1, .4, 1), 16, 8) for sy in (-1, 1)]
    return P
# ---- parts of Gola that hold the platform (user 2026-12-27: 'haelt sich mit den Krallen fest und hat den Schwanz um die Plattform, was ueberhaupt erst seine Groesse darstellt'); the colours are those of game/near/monsters/Gola.glb
import numpy as np
from gameprop import Paint
from groundkit import tilenoise
from joinery import own, plain
def scales(P):       # rows of round scales, each lighter towards its edge
    def make():
        S, px = 32, 14; p = Paint(S, S, (30, 74, 178), px, .0, 951); X, Y = p.x, p.y; t = tilenoise(X, Y, S); d_ = np.full_like(X, 9.); lift = np.zeros_like(X)
        for r in range(9):                       # the row above lies over the one below
            y0 = r * 4.0; x = X + (r % 2) * 2.0; dx = (x % 4) - 2; dy = (Y - y0); d = np.hypot(dx / 2.15, np.minimum(dy, 0) / 3.4 + np.maximum(dy, 0) * 9); m = d < 1; lift = np.where(m, 1 - d ** 3, lift); d_ = np.where(m, d, d_)
        k = np.clip(d_, 0, 1); p.c = p.c * (1.12 - .42 * k ** 4 + .16 * t(9, 1) + .06 * t(1.5, 2))[..., None] + (np.clip(.75 - np.abs(k - .72) * 5, 0, 1) * .30)[..., None] * np.array((70., 96, 190)); return G.material("gola_scales", np.clip(p.c, 0, 255), .38, normal=lift * 1.1)
    return own(P, "gola_scales", make)
def belly(P):        # violet bands
    def make():
        S, px = 32, 10; p = Paint(S, S, (100, 66, 142), px, .0, 952); X, Y = p.x, p.y; t = tilenoise(X, Y, S); b = np.abs((Y % 8) - 4) / 4; p.c *= (1.08 - .40 * b ** 5 + .12 * t(7, 1))[..., None]; return G.material("gola_belly", np.clip(p.c, 0, 255), .45, normal=(1 - b ** 3) * .8)
    return own(P, "gola_belly", make)
horn = lambda P: plain(P, "gola_horn", (226, 206, 176), .35, 0, .10, 953)
def limb(P, path, R, up=V3((0, 0, 1)), seg=22, part=.30, fine=5):
    """a scaly limb along a path: back in blue scales, underside in violet bands; gives back its frames"""
    A = [V3(p) for p in path]; n = len(A); Q, W = [], []
    for i in range((n - 1) * fine + 1):          # Catmull-Rom
        s = i / fine; k = min(int(s), n - 2); u = s - k; a, b, c, d = A[max(k - 1, 0)], A[k], A[k + 1], A[min(k + 2, n - 1)]; Q.append(.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)); W.append(R[k] * (1 - u) + R[k + 1] * u)
    F = []; L = 0.0; rows = [[], []]; uv = [[], []]; cut = int(round(seg * part)); a0 = -math.pi / 2 - math.pi * part
    for i, q in enumerate(Q):
        t = (Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]).normalized(); s = t.cross(up).normalized(); w = s.cross(t); r = W[i]; L += (q - Q[i - 1]).length if i else 0; F.append((q, t, s, w, r)); pt = lambda k: q + (s * math.cos(a0 + math.tau * k / seg) + w * math.sin(a0 + math.tau * k / seg)) * r
        rows[0].append([pt(k) for k in range(cut + 1)]); uv[0].append([(k / 8, L / 32) for k in range(cut + 1)]); rows[1].append([pt(k) for k in range(cut, seg + 1)]); uv[1].append([(k * max(1, round(math.tau * W[0] / 40)) / seg, L / 40) for k in range(cut, seg + 1)])
    for q, m in ((0, belly(P)), (1, scales(P))): P.grid([r[::-1] for r in rows[q]], [r[::-1] for r in uv[q]], m)      # outside out: the game shows only the front of a face
    return F
def spikes(P, F, every, high):
    d = every * .5
    for (a, _, _, _, _), (q, t, s, w, r) in zip(F, F[1:]):
        d += (q - a).length
        if d >= every and r > 2.5: d = 0; h = high * min(1.0, r / 14 + .25); P.tube([q + w * (r - 1.0), q + w * (r + h * .55) - t * h * .15, q + w * (r + h) - t * h * .55], [h * .30, h * .19, .15], horn(P), 9)
def tail():          # as drawn: it comes round the east corner from behind and lies along the OUTSIDE of the wall just under its rim, the tip curls up before the south corner; origin = the north east corner on top (x east, y north in Blender)
    P = Piece("Gola_Tail", 41); F = limb(P, [(-96, 58, -150), (-44, 46, -84), (6, 34, -26), (30, 6, -9), (31, -34, -13), (24, -74, -21), (16, -110, -28), (10, -140, -26), (6, -162, -14), (2, -176, 4)], [31, 29, 25.5, 22, 19, 15.5, 11.5, 8, 5, 2.4], up=V3((.75, 0, .65))); spikes(P, F, 24, 15)
    q, t, s, w, r = F[-1]
    for a, l in ((0, 15), (.8, 11), (-.8, 11)): v = t * math.cos(a) + s * math.sin(a); P.tube([q - t * 3, q + v * l * .55, q + v * l], [2.8, 1.9, .15], horn(P), 9)
    P.blob(q - t * 2, 3.6, scales(P), n=14, m=9); return P
def claw():          # a hand that grips the north edge (the arm is laid by areas/finale.gd from his shoulder to the wrist at y 24, z 27): x along the edge, y = 0 the edge (outside = +y), z = 0 the top; the stone is cracked round it
    P = Piece("Gola_Claw", 42); limb(P, [(0, 34, 35), (0, 22, 24), (0, 8, 14)], [12, 12.5, 11]); P.blob(V3((0, 12, 13)), 1.0, scales(P), (24, 17, 11.5), 26, 16, .05)
    for x, w, l in ((-19, -.42, 27), (-6.5, -.12, 34), (6.5, .12, 34), (19, .42, 28)):
        at = lambda u, z: V3((x + w * u, 6 - u, z)); limb(P, [at(-6, 12), at(l * .35, 17.5), at(l * .75, 12), at(l, 4.6)], [7.4, 7.2, 6.0, 5.0], seg=14, fine=4); P.blob(at(l * .38, 17), 7.4, scales(P), n=14, m=9); e = at(l, 4.6); d = V3((w, -1, 0)).normalized()
        P.tube([e - d * 1.5 + V3((0, 0, 1)), e + d * 6 + V3((0, 0, 1.6)), e + d * 12 + V3((0, 0, -1.2)), e + d * 14.5 + V3((0, 0, -6))], [4.6, 3.9, 2.3, .2], horn(P), 11)
    limb(P, [(21, 20, 8), (35, 12, -4), (32, 6, -22)], [8.4, 7.2, 5.4], seg=14, fine=4); P.tube([V3((32, 6, -22)), V3((30, 2.4, -32)), V3((26, .8, -40))], [4.4, 3.0, .2], horn(P), 10)
    g = np.random.default_rng(9); k = K.light(P, "fin_crack", (22, 12, 8), 0, .9)
    for x0, w in ((-34, -.5), (-24, -.1), (-9, .05), (4, -.05), (16, .1), (28, .5), (38, .8)):
        p = V3((x0, -20 - g.uniform(0, 14), .25)); d = V3((w, -1, 0)).normalized(); wd = g.uniform(1.3, 2.2)
        for _ in range(int(g.integers(4, 7))):
            q = p + (d + V3((g.uniform(-.8, .8), g.uniform(-.1, .4), 0))).normalized() * g.uniform(6, 12); s = V3((0, 0, 1)).cross((q - p).normalized()); e = wd * .72; P.face([p - s * wd, q - s * e, q + s * e, p + s * wd], [(0, 0), (1, 0), (1, 1), (0, 1)], k); p, wd = q, e
    return P
O = [tail().build(50), claw().build(50), step().build(46), gate().build(46), leaf("Gate_Leaf_L", 1).build(46), leaf("Gate_Leaf_R", -1).build(46)]
p = Piece("Pillar_Glass", 8); K.pillar(p, -300, 420); O.append(p.build(46)); p = Piece("Pillar_Foot", 9); K.foot(p); O.append(p.build(46))
for n, s, w, h in (("A", 11, 58, 26), ("B", 12, 42, 19), ("C", 13, 74, 34)): p = Piece("Gold_Heap_%s" % n, s); K.heap(p, s, w, h); O.append(p.build(46))
for o in O: G.export(o, o.name)
G.group_sheet(O[:2], "blatt", 480, (1500, 900), ((-24, 24),), 24, 8, (.12, .12, .13))
