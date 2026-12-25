"""THE ROOMS INSIDE MERCATOR CASTLE (2026-12-24).   python3 remake/tools/build_asset.py castle_rooms   (only one: ROOM=59)
Like recipes/town_rooms.py (same walls, rugs and textures: Madame Yard's house and the castle share them in the original), but for rooms of any outline with stairs and galleries: lib/castle_rooms_data.py.
castle_rooms/Room<N>_Floor (floor, steps, carpets, railings, wall faces below galleries) and _Run<k> (one per piece of wall, in the order of castle_rooms_data.walls)."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "lib"), HERE]
import town_rooms as TR
from town_rooms import G, HP, Piece, V3, Matrix, Side, wall_on, ground, rug, planks, own, plain, iron, brass, plaster, material
import castle_rooms_data as D
import numpy as np
ONE = int(os.environ.get("ROOM", "0")); DOOR = {"palace": 48.0, "keep": 42.0}
STONE = lambda P, st: plaster(P, "plaster_khaki_dark", (92, 90, 52), 85) if st == "palace" else TR.mortar(P, "keep")
TRIM = lambda P, st: plain(P, "mould_khaki", (166, 164, 122), .7, 0, .05, 83) if st == "palace" else plain(P, "keep_coping", (96, 98, 66), .9, 0, .1, 78)
GOLD = lambda P: plain(P, "carpet_gold", (222, 192, 84), .9, 0, .06, 97); RED = lambda P: own(P, "carpet_weave", lambda: material("carpet_weave", HP.weave_paint(32, 32, (208, 38, 40), (172, 24, 28), (208, 38, 40), 4, 4, 1.0, .5, .1).c, .96))

def place(side, line, a, b):                              # box of town_rooms.Side for a wall on this line
    p, u, v = 16.0 * line, 16.0 * a, 16.0 * b + 16; return Side(side, {"N": (u, p, v, p + 9), "S": (u, p - 9, v, p), "W": (p, u, p + 9, v), "E": (p - 9, u, p, v)}[side])
def arch(P, s, t0, t1, z, st):
    """corners of the opening cut off and the two pierced fields above it, as drawn"""
    x0, x1 = sorted((s.T(t0), s.T(t1))); m = TRIM(P, st)
    for x, k in ((x0, 1), (x1, -1)):
        for y in (.2, 5.5):
            F = [(x, y, z), (x + k * 9, y, z), (x + k * 4, y, z - 5), (x, y, z - 13)]; P.face([s.M @ V3(q) for q in (F if k > 0 else F[::-1])], [(q[0] / 32, q[2] / 32) for q in F], m)
        F = [(x + k * 9, .2, z), (x + k * 9, 5.5, z), (x + k * 4, 5.5, z - 5), (x + k * 4, .2, z - 5)]; P.face([s.M @ V3(q) for q in F], [(0, 0), (.1, 0), (.1, .1), (0, .1)], m); F = [(x + k * 4, .2, z - 5), (x + k * 4, 5.5, z - 5), (x, 5.5, z - 13), (x, .2, z - 13)]; P.face([s.M @ V3(q) for q in F], [(0, 0), (.1, 0), (.1, .1), (0, .1)], m)
    dk = plain(P, "mould_dark", (78, 74, 40), .7, 0, .08, 84)
    for a, b in ((x0 + 1, x0 + 14), (x1 - 14, x1 - 1)): P.box(a, b, .3, 2, z + 4.6, z + 15, .4, dk, "x", 16, M=s.M); P.box(a + 1.6, b - 1.6, -.1, 1, z + 6.2, z + 13.4, .8, STONE(P, st), "x", 16, M=s.M); P.tube([s.M @ V3((a + 2, -.2, z + 6.5)), s.M @ V3((b - 2, -.2, z + 13))], .5, m, 6); P.tube([s.M @ V3((a + 2, -.2, z + 13)), s.M @ V3((b - 2, -.2, z + 6.5))], .5, m, 6)

def walls(n, d):
    st = d["style"]; base = d["base"]
    for k, (side, line, a, b, low, top, ends) in enumerate(D.walls(d)):      # every piece of wall for itself: godot/room.gd fades it when the camera stands behind it
        P = Piece("Room%d_Run%02d" % (n, k), n * 10 + k); s = place(side, line, a, b); z = 16.0 * (low - base); tall = 16.0 * (top - low) + 80; hs = [(16 * p - .4, 16 * q + 16.4, 16.0 * (h - low), 16.0 * (h - low) + DOOR[st]) for sd, p, q, l, h, to in d["doors"] if sd == side and l == line and a <= p <= b]
        e = [5.0 if v else 0.0 for v in ends]; e = e if side in "NE" else e[::-1]; wall_on(P, st, s, tall, hs, z, tuple(e), marks=TR.hung(n, ("r%d" % k,))(side))
        if st == "palace": [arch(P, s, t0, t1, z + v, st) for t0, t1, u, v in hs]
        for t0, t1, u, v in hs:                           # the passage behind it: dark, a little of its floor is seen (floor())
            x0, x1 = sorted((s.T(t0), s.T(t1))); dk = plain(P, "passage_dark", (16, 15, 10), 1, 0, .02, 98); zz = z + u
            for q in ((x0 - 4, x0, 4, 26, zz, zz + v - u), (x1, x1 + 4, 4, 26, zz, zz + v - u), (x0 - 4, x1 + 4, 4, 26, zz + v - u, zz + v - u + 3), (x0 - 4, x1 + 4, 26, 27, zz, zz + v - u)): P.box(*q, .1, dk, "x", 32, M=s.M)
        TR.out_(P.build(46), "Room%d_Run%02d" % (n, k))

def carpet(P, c, base, x0, y0, x1, y1):
    """red runner with golden borders over floor and steps, runs north to south"""
    red, au = RED(P), GOLD(P); mid = int((x0 + x1) / 32); ys = [y0] + [16.0 * k for k in range(int(y0 // 16) + 1, int(math.ceil(y1 / 16)))] + [y1]; lv = [16.0 * (c.get((mid, int((p + q) / 32)), base) - base) for p, q in zip(ys, ys[1:])]; seg = []
    for (p, q), z in zip(zip(ys, ys[1:]), lv):
        if seg and seg[-1][2] == z: seg[-1][1] = q
        else: seg.append([p, q, z])
    lines = ((x0 + .8, x0 + 3.0), (x0 + 4.2, x0 + 5.2), (x1 - 5.2, x1 - 4.2), (x1 - 3.0, x1 - .8))
    for i, (p, q, z) in enumerate(seg):
        up = seg[i - 1][2] < z if i else False; dn = seg[i + 1][2] < z if i + 1 < len(seg) else False; a, b = p - (1.0 if up else 0), q + (1.0 if dn else 0); ny = max(1, round((b - a) / 16)); X = [x0, x1]
        P.box(x0, x1, -b, -a, z - .3, z + .7, .25, red, "x", 32)
        for u, v in lines: P.box(u, v, -b + .02, -a - .02, z, z + .95, .15, au, "y", 32)
        for y, on in ((p + .8, i == 0), (q - 3.0, i == len(seg) - 1)):
            if on: P.box(x0 + .8, x1 - .8, -y - 2.2, -y, z, z + .95, .15, au, "x", 32)
        for y, zz, on, k in ((p, seg[i - 1][2] if i else 0, up, 1), (q, seg[i + 1][2] if i + 1 < len(seg) else 0, dn, -1)):      # over the front of the step
            if on:
                ya, yb = sorted((-y, -y + k * 1.0)); P.box(x0, x1, ya, yb, zz, z + .5, .2, plain(P, "carpet_deep", (128, 14, 18), .95, 0, .08, 96), "x", 32)
                for u, v in lines: P.box(u, v, ya - .15, yb + .15, zz, z + .8, .1, au, "z", 32)

def rail(P, c, base, pts):
    """iron balustrade; its foot follows the steps, the hand rail runs straight"""
    m = iron(P); st = TRIM(P, "palace"); Q = [V3((16 * x, -16 * y, 16.0 * (h - base))) for x, y, h in pts]
    def foot(p): h = c.get((int(p.x // 16), int(-p.y // 16))); return 16.0 * (h - base) if h is not None else p.z
    def newel(p): z = p.z; P.lathe((p.x, p.y, z - 1), [(.02, 0), (2.3, 0), (2.3, 2), (1.5, 2.8), (1.8, 6), (1.2, 10), (1.9, 17), (2.3, 18.4), (1.5, 19), (2.3, 21.4), (1.7, 23.2), (.02, 24)], m, 12)
    for a, b in zip(Q, Q[1:]):
        n = max(1, round((b - a).length / 6.2)); fl = math.hypot(b.x - a.x, b.y - a.y); d = V3((b.x - a.x, b.y - a.y, 0)).normalized()
        for k in range(1, n):
            p = a.lerp(b, k / n); z = min(foot(p), p.z) if a.z != b.z else p.z; h = p.z + 17 - z; P.lathe((p.x, p.y, z), [(.02, 0), (1.25, 0), (.7, 1.2), (1.15, h * .35), (.6, h * .6), (1.0, h - 1), (.02, h)], m, 8)
            if n > 14 and k % 13 == 0 and a.z == b.z: newel(p)
        P.tube([a + V3((0, 0, 17.6)), b + V3((0, 0, 17.6))], 1.15, m, 8)
        if a.z == b.z: M = Matrix(((d.x, -d.y, 0, a.x), (d.y, d.x, 0, a.y), (0, 0, 1, a.z), (0, 0, 0, 1))); P.box(-2, fl + 2, -2.8, 2.8, -.2, 1.6, .6, st, "x", 32, M=M)
    for p in Q: newel(p)

def floor(n, d):
    P = Piece("Room%d_Floor" % n, n); st = d["style"]; base = d["base"]; c = D.cells(d); top = ground(P, "khaki" if st == "palace" else "slate"); sc = 64.0 if st == "palace" else 32.0; side = STONE(P, st); trim = TRIM(P, st); wood = d.get("wood"); step = {k for k, h in c.items() if wood and h > base}
    pool = d.get("pool"); wet = {(x, y) for x in range(pool[0], pool[2] + 1) for y in range(pool[1], pool[3] + 1)} if pool else set()
    for (x, y), h in c.items():
        if (x, y) in wet or (x, y) in step: continue
        z = 16.0 * (h - base); a, b = 16 * x - (3 if (x - 1, y) not in c else 0), 16 * x + 16 + (3 if (x + 1, y) not in c else 0); p, q = 16 * y - (3 if (x, y - 1) not in c else 0), 16 * y + 16 + (3 if (x, y + 1) not in c else 0)
        P.face([V3((a, -q, z)), V3((b, -q, z)), V3((b, -p, z)), V3((a, -p, z))], [(u / sc, v / sc) for u, v in ((a, -q), (b, -q), (b, -p), (a, -p))], top)
    for s, line, a, b, low, high in D.risers(d):
        if wood and high > base: continue
        z0, z1 = 16.0 * (low - base), 16.0 * (high - base); S = place(s, line, a, b); L = S.L
        hs = [(16 * p - .4, 16 * q + 16.4, 16.0 * (h - low), 16.0 * (h - low) + DOOR[st]) for sd, p, q, l, h, to in d["doors"] if sd == s and l == line and a <= p <= b]
        if z1 - z0 >= 72 and b - a > 4:                   # below the gallery: a wall like the others; its top just under the floor above, in one plane the two flickered (59, 2026-12-25)
            wall_on(P, st, S, z1 - z0 - .3, hs, z0, (0, 0)); [arch(P, S, t0, t1, z0 + v, st) for t0, t1, u, v in hs]
            for t0, t1, u, v in hs:
                x0, x1 = sorted((S.T(t0), S.T(t1))); dk = plain(P, "passage_dark", (16, 15, 10), 1, 0, .02, 98); [P.box(*q, .1, dk, "x", 32, M=S.M) for q in ((x0 - 4, x0, 4, 26, z0, z0 + v), (x1, x1 + 4, 4, 26, z0, z0 + v), (x0 - 4, x1 + 4, 4, 26, z0 + v, z0 + v + 2), (x0 - 4, x1 + 4, 26, 27, z0, z0 + v))]
            continue
        P.box(0, L, 0, 2.4, z0 - .5, z1 - .4, .05, side, "x", 32, M=S.M); P.box(-.2, L + .2, -.9, 1.6, z1 - 2.8, z1 + .15, .6, trim if st == "palace" else side, "x", 32, M=S.M)
        if z1 - z0 > 30: P.box(0, L, -.7, 1, z0, z0 + 6, .5, trim, "x", 32, M=S.M)
    for s, line, a, b, low, high, ends in D.walls(d):       # the floor has a body: seen when a wall in front is faded
        at = lambda t: (t, line - (s == "S")) if s in "NS" else (line - (s == "E"), t)
        t = a
        while t <= b:                                     # one plate for every stretch of the same height
            e = t
            while e < b and c[at(e + 1)] == c[at(t)]: e += 1
            S = place(s, line, t, e); P.box(-.05 if t > a else -3, S.L + (.05 if e < b else 3), 2.6, 3.4, 16.0 * (low - base) - 26, 16.0 * (c[at(t)] - base) - .1, .02, side, "x", 32, M=S.M); t = e + 1
    for sd, p, q, l, h, to in d["doors"]:
        z = 16.0 * (h - base); u, v, w = 16 * p - .5, 16 * q + 16.5, 16.0 * l; r = {"N": (u, w - 26, v, w - 3), "S": (u, w + 3, v, w + 26), "W": (w - 26, u, w - 3, v), "E": (w + 3, u, w + 26, v)}[sd]; P.face([V3((r[0], -r[3], z - .02)), V3((r[2], -r[3], z - .02)), V3((r[2], -r[1], z - .02)), V3((r[0], -r[1], z - .02))], [(x / sc, y / sc) for x, y in ((r[0], -r[3]), (r[2], -r[3]), (r[2], -r[1]), (r[0], -r[1]))], top); P.box(r[0], r[2], -r[3], -r[1], z - 10, z - .3, .1, side)
    if wood:                                              # wooden stairs of the soldiers' wing
        for h in sorted({c[k] for k in step}):
            q = [k for k in step if c[k] == h]; x0, x1, y0, y1 = min(k[0] for k in q), max(k[0] for k in q), min(k[1] for k in q), max(k[1] for k in q); TR.step(P, 16 * x0, 16 * y0, 16 * x1 + 16, 16 * y1 + 16, 16.0 * (h - base))
    for q in d.get("rugs", []): rug(P, *q)
    for q in d.get("carpets", []): carpet(P, c, base, *q)
    for x0, y0, x1, y1, h in d.get("bands", []):            # the long runner of the gallery, crosswise
        z = 16.0 * (h - base); P.box(x0 - 6, x1 + 6, -y1, -y0, z - .3, z + .7, .25, RED(P), "x", 32); [P.box(x0 + (4 if v > (y0 + y1) / 2 else -6), x1 + (-4 if v > (y0 + y1) / 2 else 6), -v - w, -v, z, z + .95, .15, GOLD(P), "x", 32) for v, w in ((y0 + .8, 2.2), (y0 + 4.2, 1.0), (y1 - 5.2, 1.0), (y1 - 3.0, 2.2))]
    for q in d.get("rails", []): rail(P, c, base, q)
    TR.out_(P.build(46), "Room%d_Floor" % n)
for n, d in sorted(D.R.items()):
    if ONE and n != ONE: continue
    floor(n, d); walls(n, d); print("PROP room", n)
