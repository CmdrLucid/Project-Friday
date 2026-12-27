"""TWINKLE, the home of the fairies (room 462), 2026-12-27, user: 'ja mach so' (niches as doors of their homes, own colours for the sisters).   python3 remake/tools/build_asset.py twinkle_things [ONLY=Fairy_House_Rose]
Fairy_House_<Rose|Sky|Gold|Leaf>: the original only draws four dark openings 20 wide and about 40 high in the wall over the ledge; the little doors, lamps and plants in them are OUR idea.
A hollow in mossy rock with a ring of stones; at its end a round topped wooden door as high as a fairy with a lit round window, a bell flower as a lamp in the colour of the one who lives there, ivy from above, small mushrooms.
Origin = middle of the opening on the ledge, on the plane of the wall; front = -y; the rock behind is lowered there by tools/cavern.py NICHES."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import gameprop as G, crags, cavekit as C
from homeprops import Piece, tau
from joinery import plain, own
from mathutils import Vector as V3
G.start(); G.SMALL = True; ONLY = os.environ.get("ONLY", ""); objs = []
LAMP = dict(Rose=(255, 120, 170), Sky=(110, 190, 255), Gold=(255, 200, 90), Leaf=(150, 240, 120)); DOOR = dict(Rose=(150, 62, 74), Sky=(58, 92, 140), Gold=(160, 104, 42), Leaf=(74, 112, 52))
R, ZC, DEEP, WIDE, HIGH = 10.0, 27.0, 17.0, 21.0, 66.0
def house(kind, seed):
    P = Piece("Fairy_House_" + kind, seed); g = np.random.default_rng(seed); s = crags.rock_mat(P, "tw_rock", np.array((.36, .58, 1.02))); moss = plain(P, "tw_moss", (70, 112, 44), .95, 0, .16, 701); inner = plain(P, "tw_inner", (44, 52, 40), .95, 0, .14, 702)
    ring = [plain(P, "tw_ring%d" % k, c, .9, 0, .13, 703 + k) for k, c in enumerate(((104, 124, 116), (84, 106, 92), (124, 140, 124)))]; wood = plain(P, "tw_door_" + kind, DOOR[kind], .7, 0, .16, 710); frame = plain(P, "tw_frame", (96, 66, 38), .8, 0, .16, 711)
    lit = plain(P, "tw_window", (255, 214, 140), .5, 0, 0, 712, glow=((255, 170, 70), .9)); lamp = plain(P, "tw_lamp_" + kind, LAMP[kind], .45, 0, 0, 713, glow=(LAMP[kind], .38)); stem = plain(P, "tw_stem", (66, 104, 48), .8, 0, .1, 714)
    leaf = [plain(P, "tw_leaf%d" % k, c, .75, 0, .12, 715 + k) for k, c in enumerate(((62, 116, 46), (88, 142, 58), (48, 92, 44)))]; brass = plain(P, "tw_brass", (206, 170, 84), .35, .3, 0, 718)
    # the piece of rock with the opening: runs back into the wall at its sides and at the top
    inside = lambda x, z: np.where(z < ZC, R - np.abs(x), R - np.hypot(x, z - ZC)); X = np.unique(np.round(np.concatenate([np.linspace(-WIDE, -13, 7), np.linspace(-13, 13, 19), np.linspace(13, WIDE, 7)]), 3)); Z = np.concatenate([np.linspace(0, 40, 24), np.linspace(43, HIGH, 6)])
    x, z = np.meshgrid(X, Z); N3 = np.stack([x + 200 * seed, x * 0, z], -1).reshape(-1, 3); a, _ = crags.stones(N3, (9, 9, 7)); b, _ = crags.stones(N3, (4.6, 4.6, 3.8), 7.0); a, b = a.reshape(x.shape), b.reshape(x.shape); q = inside(x, z)
    y = 1.0 + 2.2 * a + .7 * b + 7.0 * np.clip((np.abs(x) - 14) / (WIDE - 14), 0, 1) ** 2 + 12.0 * np.clip((z - 46) / (HIGH - 46), 0, 1) ** 2 - 4.5 * np.exp(-((q + 5) / 5.0) ** 2)
    for r in range(len(Z) - 1):
        for i in range(len(X) - 1):
            if q[r:r + 2, i:i + 2].mean() > .2: continue
            F = [(r, i), (r, i + 1), (r + 1, i + 1), (r + 1, i)]; P.face([V3((X[n], y[l, n], Z[l])) for l, n in F], [(X[n] / 128, Z[l] / 128) for l, n in F], s)
    # the hollow behind it
    def rim(t, k=1.0):                                  # t 0..1 from the left foot over the top to the right foot
        w = (R + .9) * k; L = ZC * 2 + math.pi * w; u = t * L
        if u < ZC: return (-w, u)
        if u > L - ZC: return (w, L - u)
        e = (u - ZC) / w; return (-w * math.cos(e), ZC + w * math.sin(e))
    T = np.linspace(0, 1, 33); D = [(-2.0, 1.0), (4.0, .99), (9.0, .96), (13.0, .88), (DEEP, .70)]
    P.grid([[V3((rim(t, k)[0], d, rim(t, k)[1] * (1 if k > .9 else (.94 + .06 * k)))) for t in T] for d, k in D], [[(t * 2, d / 30) for t in T] for d, k in D], inner, True)
    P.grid([[V3((rim(t, .74)[0] * f, DEEP - .4, rim(t, .74)[1] * (.9 * f + .06 if f else .5))) for t in T] for f in (0, .5, 1.0)], [[(t, f) for t in T] for f in (0, .5, 1.0)], inner); P.box(-R - .5, R + .5, -5.5, DEEP, -1.0, .25, .3, inner)
    # stones round the opening
    pts = [(-R - 2.8, 3.0, 4.2), (-R - 2.7, 10.4, 3.7), (-R - 2.9, 17.6, 3.9), (-R - 2.6, 24.4, 3.6)]; pts += [(-(R + 2.7) * math.cos(e), ZC + 1.5 + (R + 2.7) * math.sin(e), 3.5 + .5 * math.sin(3 * e + seed)) for e in np.linspace(.32, math.pi - .32, 6)] + [(R + 2.7, 24.2, 3.8), (R + 2.9, 17.0, 3.6), (R + 2.6, 10.0, 3.9), (R + 3.0, 2.8, 4.4)]
    for n, (x_, z_, r) in enumerate(pts):
        P.blob((x_ + g.uniform(-.3, .3), -4.2 + g.uniform(-.5, .5), z_), r, ring[n % 3], (1.04, .9, 1.0), 13, 8, .09)
        if z_ > ZC or g.random() < .35: P.blob((x_, -4.4, z_ + r * .55), r * .72, moss, (1.15, 1.0, .5), 9, 5, .16)
    # the door at the end of the hollow, a step before it
    dy = DEEP - 3.2; w, zc = 5.0, 9.6; arc = [(-w, 0)] + [(-w * math.cos(e), zc + w * math.sin(e)) for e in np.linspace(0, math.pi, 15)] + [(w, 0)]
    P.grid([[V3((x_, dy, z_)) for x_, z_ in arc], [V3((x_ * .985, dy - 1.0, z_ * .99)) for x_, z_ in arc]], [[(i / 16, 0) for i in range(17)], [(i / 16, .1) for i in range(17)]], wood, True)
    for k in range(5):                                 # boards
        x0, x1 = -w + 2 * w * k / 5 + .08, -w + 2 * w * (k + 1) / 5 - .08; h = lambda v: zc + math.sqrt(max(0, w * w - v * v)); P.face([V3((x0, dy - 1.0, 0)), V3((x1, dy - 1.0, 0)), V3((x1, dy - 1.0, h(x1))), V3(((x0 + x1) / 2, dy - 1.0, h((x0 + x1) / 2))), V3((x0, dy - 1.0, h(x0)))], [(x0 / 8, 0), (x1 / 8, 0), (x1 / 8, 1), (0, 1), (x0 / 8, 1)], wood)
        if k: P.tube([V3((x0 - .08, dy - .95, .1)), V3((x0 - .08, dy - .95, h(x0) - .2))], .14, inner, 5)
    P.tube([V3((x_ * 1.09, dy - .6, z_ * 1.03 if z_ > 1 else z_)) for x_, z_ in arc], .85, frame, 9)
    P.blob((0, dy - 1.05, 9.4), 1.0, lit, (2.1, .35, 2.1), 22, 10); P.tube([V3((2.35 * math.cos(e), dy - 1.25, 9.4 + 2.35 * math.sin(e))) for e in np.linspace(0, tau, 25)[:-1]], .36, frame, 7, closed=True)
    for e in (0, math.pi / 2): P.tube([V3((2.2 * math.cos(e) * q_, dy - 1.4, 9.4 + 2.2 * math.sin(e) * q_)) for q_ in (-1, 1)], .16, frame, 5)
    P.blob((3.3, dy - 1.5, 5.4), .55, brass, (1, 1, 1), 12, 8); P.blob((0, dy - 3.2, .3), 1.0, ring[2], (4.6, 2.4, .8), 18, 8, .06)
    # bell flower as a lamp under the top of the arch
    bx, by, bz = 3.6 * (1 if seed % 2 else -1), -2.6, ZC + 1.2; P.tube([V3((bx * .4, -3.4, ZC + R + 1)), V3((bx * .7, -4.2, ZC + 6.4)), V3((bx * 1.02, by, ZC + 5.4)), V3((bx, by, bz + 2.6))], .34, stem, 7)
    P.lathe((bx, by, bz - 3.2), [(2.9, 0), (2.45, .7), (2.05, 1.9), (1.85, 3.4), (1.45, 4.9), (.75, 5.9), (.05, 6.2)], lamp, 20); P.blob((bx, by, bz - 2.3), .9, lit, (1, 1, 1.3), 12, 8)
    for e in np.linspace(0, tau, 6)[:-1]: P.blob((bx + 1.0 * math.cos(e), by + 1.0 * math.sin(e), bz + 2.5), .9, leaf[1], (1.0, 1.0, .5), 8, 6)
    # ivy that falls from the top at both sides
    for n in range(7):
        side = -1 if n % 2 else 1; x0 = side * g.uniform(8.0, 17.0); z0 = ZC + math.sqrt(max(4, 17.0 ** 2 - x0 * x0)) + g.uniform(-1, 5); L = g.uniform(9, 24); m = int(L / 1.7); path = [V3((x0 + side * .8 * math.sin(.9 * k + n), -7.2 - .5 * math.sin(1.3 * k), z0 - L * k / m)) for k in range(m + 1)]; P.tube(path, .20, stem, 4)
        for k, p in enumerate(path[1:]):
            for q_ in (-1, 1): P.blob((p.x + q_ * 1.15, p.y - .35 + g.uniform(-.3, .3), p.z + g.uniform(-.5, .5)), 1.25 * (1 - .4 * k / m), leaf[int(g.integers(3))], (1.0, .28, .9), 6, 3)
    # mushrooms at the foot
    for x_, y_, h_ in ((-14.6, -8.6, 4.6), (-17.6, -7.2, 3.0), (15.4, -8.4, 3.6), (18.0, -9.2, 5.2)):
        P.tube([V3((x_, y_, -.4)), V3((x_ + .3, y_ - .2, h_ * .6)), V3((x_, y_, h_))], [.75, .55, .5], ring[2], 9); P.lathe((x_, y_, h_ - .5), [(.4, .1), (2.0, 0), (2.2, .4), (1.8, 1.4), (1.0, 2.1), (.05, 2.3)], lamp, 16)
    return P
def hole(seed=31):
    """Twinkle_Hole: the way down to the village in the wood above it (461, user 2026-12-27: 'es ist kein Eingang zu sehen'; the original shows none, this is OURS): a round shaft with a ring of mossy stones, the ends of the ladder of
    462, two arched stems with the bell flowers of the sisters (rose and sky) over it, mushrooms that glow.  Origin = middle of the shaft on the ground round it; the ladder stands at the back (+y = north)."""
    P = Piece("Twinkle_Hole", seed); g = np.random.default_rng(seed); r0 = 10.4; moss = plain(P, "tw_moss", (70, 112, 44), .95, 0, .16, 701); ring = [plain(P, "tw_ring%d" % k, c, .9, 0, .13, 703 + k) for k, c in enumerate(((124, 144, 134), (102, 126, 110), (146, 162, 144)))]
    inner = plain(P, "tw_shaft", (58, 66, 54), .95, 0, .16, 720); dark = plain(P, "tw_dark", (7, 9, 12), 1.0, 0, 0, 721); wood = plain(P, "tw_ladder", (206, 134, 62), .75, 0, .14, 722); stem = plain(P, "tw_stem", (66, 104, 48), .8, 0, .1, 714); lit = plain(P, "tw_window", (255, 214, 140), .5, 0, 0, 712, glow=((255, 170, 70), .9)); leaf = [plain(P, "tw_leaf%d" % k, c, .75, 0, .12, 715 + k) for k, c in enumerate(((62, 116, 46), (88, 142, 58), (48, 92, 44)))]
    E = np.linspace(0, tau, 33); P.grid([[V3((r0 * k * math.cos(e), r0 * k * math.sin(e), z)) for e in E[::-1]] for z, k in ((1.0, 1.0), (-6, .98), (-13.4, .95))], [[(4 * e / tau, z / 16) for e in E] for z in (0, -.4, -.85)], inner, True)
    P.face([V3((r0 * math.cos(e), r0 * math.sin(e), -12.6)) for e in E[:-1]], [(0, 0)] * 32, dark)
    n = 13
    for k in range(n):                                  # the ring of stones; lower where he steps in (north, where the ladder is)
        e = tau * (k + .5) / n + math.pi / 2; low = .62 if abs((k + .5) - 0) < 1.2 or abs((k + .5) - n) < 1.2 else 1.0; r = g.uniform(2.7, 3.4); P.blob(((r0 + 2.0) * math.cos(e), (r0 + 2.0) * math.sin(e), .9 * low), r, ring[k % 3], (1.02, 1.02, .92 * low), 13, 8, .09)
        if low == 1.0 and g.random() < .7: P.blob(((r0 + 2.1) * math.cos(e), (r0 + 2.1) * math.sin(e), 2.7), r * .72, moss, (1.15, 1.1, .5), 9, 5, .16)
    for x_ in (-4.6, 4.6): P.tube([V3((x_, r0 - 1.9, -12.5)), V3((x_, r0 - 1.7, 0)), V3((x_, r0 - 1.5, 15.5))], 1.05, wood, 9); P.blob((x_, r0 - 1.5, 15.7), 1.25, wood, (1, 1, .8), 9, 6)
    for z in (-11.0, -6.6, -2.2, 2.2, 6.6, 11.0): P.tube([V3((-4.6, r0 - 1.7, z)), V3((4.6, r0 - 1.7, z))], .8, wood, 8)
    for side, kind, high, back in ((-1, "Rose", 29.0, 1.0), (1, "Sky", 25.0, 13.0)):      # bell flowers beside the shaft, one for each sister; behind it as the lens stands (south east), so that hole and ladder are seen
        lamp = plain(P, "tw_lamp_" + kind, LAMP[kind], .45, 0, 0, 713, glow=(LAMP[kind], .55)); x0 = side * (r0 + (5.0 if side < 0 else 1.0)); T = np.linspace(0, 1, 13); path = [V3((x0 - side * (1.6 * math.sin(math.pi * t) * -1 + 5.5 * t ** 2.4), back - 1.5 * t, high * math.sin(t * math.pi * .56))) for t in T]; P.tube(path, [1.15 - .7 * t for t in T], stem, 8)
        bx, by, bz = path[-1].x, path[-1].y, path[-1].z - 1.6; P.lathe((bx, by, bz - 7.6), [(4.3, 0), (3.6, 1.0), (3.0, 2.8), (2.7, 5.0), (2.1, 6.9), (1.1, 8.2), (.05, 8.6)], lamp, 22); P.blob((bx, by, bz - 6.4), 1.35, lit, (1, 1, 1.3), 12, 8)
        for e in np.linspace(0, tau, 6)[:-1]: P.blob((bx + 1.5 * math.cos(e), by + 1.5 * math.sin(e), bz + .5), 1.3, leaf[1], (1.0, 1.0, .5), 8, 6)
        for k, t in enumerate((.12, .28, .46)): q = path[int(t * 12)]; P.blob((q.x + side * (2.2 - 4.4 * (k % 2)), q.y, q.z + .6), 2.3, leaf[k], (1.25, .55, .32), 9, 5)
    cap = [plain(P, "tw_lamp_" + k, LAMP[k], .45, 0, 0, 713, glow=(LAMP[k], .55)) for k in ("Gold", "Leaf")]; pale = plain(P, "tw_ring2", (146, 162, 144), .9, 0, .13, 705)
    for k, (x_, y_, h_) in enumerate(((-13.6, -9.8, 5.4), (-16.6, -7.2, 3.4), (-9.0, -14.6, 3.6), (16.2, 8.0, 4.4), (18.4, 5.0, 3.0), (-15.8, 10.6, 3.8), (-12.6, 14.0, 5.0))):
        P.tube([V3((x_, y_, -.6)), V3((x_ + .3, y_ - .2, h_ * .6)), V3((x_, y_, h_))], [.95, .7, .6], pale, 9); P.lathe((x_, y_, h_ - .5), [(.4, .1), (2.4, 0), (2.7, .5), (2.2, 1.7), (1.2, 2.5), (.05, 2.8)], cap[k % 2], 16)
    return P
if not ONLY or "Twinkle_Hole" in ONLY.split(","): P = hole(); o = P.build(44); G.export(o, P.name); objs.append(o)
for n, k in enumerate(("Rose", "Sky", "Gold", "Leaf")):
    if ONLY and "Fairy_House_" + k not in ONLY.split(","): continue
    P = house(k, 11 + n); o = P.build(44); G.export(o, P.name); objs.append(o)
G.group_sheet(objs, "twinkle", float(os.environ.get("WIDE", "150" if not ONLY else "70")), (1500, 720), ((0, 18),), samples=16, gap=6, rows=1)
