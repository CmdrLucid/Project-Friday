"""kerkerkit.py - building kit of the CRYPT of Mercator and of the dungeon under the castle (tileset 6 and 15), read on the ROM pictures 2026-12-24.
Drawn: rough olive bricks 16 x 8 in half bond, broken places here and there, the crest worn; dark cobbles with yellow rubble; flames in grey stone cups; frames of dressed stone, slotted drains at the foot of the wall, iron bars,
boards with four nails, dark tablets, golden tridents; ropes between posts with pale heads.  The dungeon (15) has the same bricks as the soldiers' wing of the castle (recipes/town_rooms.py, "keep"), candles and dark slabs.
Wall space: x along the wall, y into it (the face is y = 0, the room is at -y), z up; M puts it into the room."""
import math
import numpy as np
from mathutils import Vector as V3, Matrix
import gameprop as G
from gameprop import Paint, material
from homeprops import Piece, tau
from joinery import own, plain, iron, steel, gold
from groundkit import tilenoise
from stonemaps import field_stones, brickwork
I = Matrix.Identity(4)
BRICK = {"crypt": (100, 100, 62), "keep": (104, 106, 74), "cellar": (132, 130, 62), "straw": (124, 126, 106)}
def tones(P, st, n=6):
    """shades of one brick; some are mossy"""
    def one(k):
        c = np.array(BRICK[st], float) * (.74 + .09 * k); p = Paint(16, 16, c, 12, .05, 700 + k); t = tilenoise(p.x, p.y, 16); p.c *= (1 + .13 * t(4, 1 + k) + .09 * t(1.6, 9 + k) + .06 * t(.6, 19 + k))[..., None]
        m = np.clip(t(4.5, 31 + k) + .4 * t(1.4, 32) - (.45 if k % 3 else .15), 0, 1)[..., None] * .75; p.c = p.c * (1 - m) + np.array((64., 82, 40)) * (1 + .2 * t(.8, 33))[..., None] * m; return material("%s_brick_%d" % (st, k), p.c, .93, normal=(t(1.6, 9 + k) * 1.1 + .6 * t(.6, 19 + k)) * .9)
    return [own(P, "%s_brick_%d" % (st, k), lambda k=k: one(k)) for k in range(n)]
def joint(P, st="crypt"): return plain(P, st + "_joint", tuple(v * .24 for v in BRICK[st]), .98, 0, .08, 720)
def body(P): return plain(P, "crypt_body", (30, 30, 26), .98, 0, .10, 719, size=16)
def dressed(P): return plain(P, "crypt_dressed", (140, 140, 98), .85, 0, .12, 721, size=16)      # pale edge stones: frames, jambs, copings
def cobbles(P):
    """worn round cobbles, half a cell wide, close together, neutral grey with a little blue, dark joints with grit"""
    def make():
        import cavekit as C
        S, px = 64, 12; X, Y, t, E, W, g = C._plates(S, px, 8, 741, .9); n = W.max() + 1; tone = g.uniform(.80, 1.14, n)[W]; cool = g.uniform(-3, 3, n)[W]; e = np.clip(E / 2.9, 0, 1); H = np.sqrt(1 - (1 - e) ** 2) * 1.7 * (.85 + .3 * g.random(n)[W]) + .10 * t(3, 1) * e + .05 * t(.9, 2); chip = np.clip((t(5, 5) - .62) * 3, 0, 1); H = H * (1 - .35 * chip)
        c = np.stack([84 + 0 * cool, 84 + 0 * cool, 90 + cool], 2) * (tone * (.40 + .70 * e ** .7) * (1 + .10 * t(9, 3) + .09 * t(2.2, 4) + .06 * t(.6, 6)))[..., None]; j = np.clip(1 - E / .55, 0, 1)[..., None]; c = c * (1 - j) + np.array((17., 17, 18)) * (1 + .4 * t(.7, 7))[..., None] * j; return C._bake("crypt_cobbles", c, H, px, .84, 1.0)
    return own(P, "crypt_cobbles", make)
def moss(P):
    """the same cobbles under a cover of moss (91)"""
    def make():
        import cavekit as C
        S, px = 64, 12; X, Y, t, E, W, g = C._plates(S, px, 8, 741, .9); n = W.max() + 1; tone = g.uniform(.80, 1.14, n)[W]; cool = g.uniform(-3, 3, n)[W]; e = np.clip(E / 2.9, 0, 1); H = np.sqrt(1 - (1 - e) ** 2) * 1.7 * (.85 + .3 * g.random(n)[W]) + .10 * t(3, 1) * e + .05 * t(.9, 2); chip = np.clip((t(5, 5) - .62) * 3, 0, 1); H = H * (1 - .35 * chip)
        c = np.stack([52 + 0 * cool, 78 + cool, 30 + 0 * cool], 2) * (tone * (.40 + .70 * e ** .7) * (1 + .10 * t(9, 3) + .09 * t(2.2, 4) + .06 * t(.6, 6)))[..., None]; j = np.clip(1 - E / .55, 0, 1)[..., None]; c = c * (1 - j) + np.array((24., 40, 14)) * (1 + .4 * t(.7, 7))[..., None] * j; return C._bake("crypt_moss", c, H, px, .84, 1.0)
    return own(P, "crypt_moss", make)
def straw_floor(P): return own(P, "straw_floor", lambda: field_stones("straw_floor", (120, 120, 98), (34, 36, 26), 7.0, 28, 512, .24, .8))
def toptiles(P): return own(P, "crypt_tops", lambda: brickwork("crypt_tops", (98, 98, 58), (34, 34, 20), 8.0, 4.0, 5))
def void(P): return plain(P, "crypt_void", (9, 9, 8), 1, 0, .02, 722)
def grey(P): return plain(P, "crypt_grey", (126, 128, 134), .8, 0, .10, 723, size=16)
def dkgrey(P): return plain(P, "crypt_slate", (70, 72, 78), .7, 0, .10, 724, size=16)
def bone(P): return plain(P, "crypt_bone", (214, 210, 194), .6, 0, .06, 725)
def board(P): return own(P, "crypt_board", lambda: G.wood("crypt_board", (170, 96, 38), 3, 726, 256, .72, .9))
def post(P): return own(P, "crypt_post", lambda: G.wood("crypt_post", (134, 74, 30), 2, 727, 256, .78, .9))
def rope(P): return plain(P, "crypt_rope", (150, 104, 50), .9, 0, .12, 728)
def cut(a, b, gaps):
    out = [(a, b)]
    for p, q in gaps: out = [n for u, v in out for n in (((u, min(v, p)), (max(u, q), v)) if p < v and q > u else ((u, v),)) if n[1] - n[0] > .5]
    return out

def quoin_wide(row, L, first):
    """how far the corner stone of this course reaches along a wall of the length L; first = the wall (N, S) whose stone is long in the even courses"""
    return min(13.0 if (row % 2 == 0) == first else 7.0, L / 2 - .2)
def quoins(P, st, X, Y, sx, sy, lx, ly, z0, z1):
    """the corner of a wall that stands out into the room (user 2026-12-30: 'vertikale Ecken .. sind so auch nicht im Original'; both walls ran past the corner and left dark slits): one stone a course goes round it,
    in turn long on the one and on the other side.  (X, Y) = the corner, sx, sy = where the stone lies seen from there, lx, ly = lengths of the two walls"""
    g = P.rng; T = tones(P, st)
    for row in range(int(math.floor(z0 / 8)), int(math.ceil(z1 / 8))):
        a, b = max(8.0 * row, z0), min(8.0 * row + 8, z1)
        if b - a < 1.5: continue
        u, v = quoin_wide(row, lx, True), quoin_wide(row, ly, False); o = g.uniform(.0, .35); x = sorted((X - sx * o, X + sx * (u - .15))); y = sorted((Y - sy * o, Y + sy * (v - .15)))
        P.box(x[0], x[1], y[0], y[1], a + g.uniform(.15, .3), b - g.uniform(.1, .3), .7, T[int(g.choice(6, p=(.07, .16, .27, .27, .15, .08)))], "x", 16, off=(g.random(), g.random()))
def courses(P, st, L, foot, crest, M, holes=(), ends=(4.0, 4.0), worn=True, back=True, broken=.05, corner=(None, None), first=True):
    """bricks from x 0 to L; foot(x), crest(x) = heights of the wall there; holes = [(x0, x1, z0, z1)]; corner = (z0, z1) at an end where corner stones (quoins) take the place of the bricks"""
    g = P.rng; T = tones(P, st); W = (.07, .16, .27, .27, .15, .08); lo = min(foot(x) for x in np.linspace(.5, L - .5, 24)); hi = max(crest(x) for x in np.linspace(.5, L - .5, 24)); bh, bw = 8.0, 16.0; e0, e1 = ends; j = joint(P, st)
    for row in range(int(math.floor(lo / 8)), int(math.ceil(hi / 8))):
        z = 8.0 * row; sh = bw / 2 if row % 2 else 0; q0, q1 = [quoin_wide(row, L, first) if c and c[0] - 1 < z + 4 < c[1] + 1 else 0.0 for c in corner]; b0, b1 = (q0 if q0 else -e0), (L - q1 if q1 else L + e1); xs = [b0] + [x for x in np.arange(sh - bw, L + bw, bw) if b0 + 2 < x < b1 - 2] + [b1]
        if b1 - b0 < 1.4: continue
        for a, b in zip(xs, xs[1:]):
            m = min(max((a + b) / 2, .5), L - .5)
            if z + 4 > crest(m) or z + 6 < foot(m): continue
            for p, q in cut(a, b, [h[:2] for h in holes if h[2] < z + bh - .5 and h[3] > z + .5]):
                if q - p < 1.4: continue
                r = g.random(); o = g.uniform(-.55, .45); t0, t1 = z + g.uniform(.15, .45), z + bh - g.uniform(.15, .5); s = T[int(g.choice(6, p=W))]; u0, u1 = p + g.uniform(.15, .5), q - g.uniform(.15, .5); top = z + bh > crest(m) - 1
                if r < broken and q - p > 9 and not top:                         # a broken place: half a brick is left, crumbs lie in the hole
                    k = g.uniform(.35, .6); P.box(u0, u0 + (u1 - u0) * k, o + .8, 3.4, t0, t1 - 2.2, .9, s, "x", 16, off=(g.random(), g.random()), M=M); [P.blob(M @ V3((u0 + (u1 - u0) * g.uniform(k, 1), .6 + g.uniform(0, 1), t0 + 1)), g.uniform(.8, 1.5), s, (1, .8, .7), 7, 5, .2) for _ in range(3)]; continue
                if top and worn and g.random() < .35: t1 -= g.uniform(.8, 2.6)
                P.box(u0, u1, o, 3.4, t0, t1, g.uniform(.6, 1.1), s, "x", 16, off=(g.random(), g.random()), M=M)
    if back:                                                                       # mortar behind it, in columns of a cell
        n = max(1, round(L / 16))
        for i in range(n):
            a, b = L * i / n - ((e0 if not corner[0] else -1.2) if i == 0 else 0), L * (i + 1) / n + ((e1 if not corner[1] else -1.2) if i == n - 1 else 0); m = min(max((a + b) / 2, .5), L - .5); hs = [h for h in holes if h[0] < b - .5 and h[1] > a + .5]
            for p, q in cut(a, b, [h[:2] for h in hs]): P.box(p, q, 1.5, 5.0, foot(m) - 6, crest(m) - 1.5, .1, j, "z", 32, M=M)
            for h in hs: p, q = max(a, h[0]), min(b, h[1]); h[3] < crest(m) - 2 and P.box(p, q, 1.5, 5.0, h[3], crest(m) - 1.5, .1, j, "z", 32, M=M); h[2] > foot(m) + 1 and P.box(p, q, 1.5, 5.0, foot(m) - 6, h[2], .1, j, "z", 32, M=M)

# ---- what hangs on the walls ------------------------------------------------------------------------------------------------------------------------------------------
def cup(P, x, z, M):
    """flame in a grey stone cup; z = middle of the bowl; returns the place of the flame"""
    s = grey(P); T = M @ Matrix.Translation((x, -4.6, z)); P.box(x - 1.6, x + 1.6, -2.6, .5, z - 3.4, z - .6, .5, dkgrey(P), "x", 16, M=M)
    P.lathe((0, 0, 0), [(.02, -4.4), (1.5, -4.2), (1.9, -3.2), (3.3, -2.0), (4.1, .2), (4.2, 1.6), (3.6, 1.7), (3.1, .8), (.02, .5)], s, 16, M=T, wob=lambda a, q: .02 * math.sin(3 * a + q)); P.lathe((0, 0, 0), [(3.2, .75), (.02, 1.3)], P.m("ember"), 10, M=T); return T @ V3((0, 0, 1.2))
def torch(P, x, z, M):
    """long torch in an iron holder beside the great gate; returns the place of the flame"""
    d = iron(P); P.box(x - 1.6, x + 1.6, -1.4, .6, z - 13, z - 3, .5, d, "z", 16, M=M); P.tube([M @ V3((x, -1.2, z - 10)), M @ V3((x, -4.0, z - 9.4))], .7, d, 7); P.tube([M @ V3((x, -2.4, z - 13.5)), M @ V3((x, -6.4, z - 1))], [.9, 1.5], post(P), 9); P.lathe((0, 0, 0), [(1.6, -2), (2.3, -.6), (2.5, 1.0), (1.8, 1.8), (.02, 2.2)], d, 12, M=M @ Matrix.Translation((x, -6.6, z))); return M @ V3((x, -6.8, z + 1.6))
def frame(P, x, z, M):
    """dressed square of stone with a dark hollow"""
    s = dressed(P); w, h = 6.6, 7.6; P.box(x - w + 1.5, x + w - 1.5, .9, 1.5, z - h + 1.5, z + h - 1.5, .1, void(P), "x", 16, M=M)
    for a in (-1, 1): P.box(x + a * (w - 1.1) - 1.1, x + a * (w - 1.1) + 1.1, -.9, 1.6, z - h, z + h, .5, s, "z", 16, M=M); P.box(x - w, x + w, -.95, 1.6, z + a * (h - 1.1) - 1.1, z + a * (h - 1.1) + 1.1, .5, s, "x", 16, M=M)
def grate(P, x, z, M):
    """slots of a drain, one cell wide, z = middle"""
    s = dressed(P); P.box(x - 7.8, x + 7.8, 1.2, 1.6, z - 8, z + 7.4, .1, void(P), "x", 16, M=M)
    for k in range(4): u = x - 6 + 4 * k; P.box(u - .95, u + .95, -.35, 1.6, z - 8, z + 7.6, .4, s, "z", 16, off=(k * .23, 0), M=M)
    P.box(x - 8, x + 8, -.5, 1.6, z + 6.8, z + 8.4, .4, s, "x", 16, M=M)
def sign(P, x, z, M, w=6.6, h=7.4):
    s = board(P); g = P.rng; q = [z - h, z - h + 2 * h * .36, z - h + 2 * h * .7, z + h]
    for a, b in zip(q, q[1:]): P.box(x - w + g.uniform(-.3, .3), x + w + g.uniform(-.3, .3), -1.5, .2, a + .12, b - .12, .45, s, "x", 16, off=(g.random(), g.random()), M=M)
    for a in (-1, 1):
        for b in (-1, 1): P.blob(M @ V3((x + a * (w - 1.5), -1.7, z + b * (h - 1.5))), .62, steel(P), (1, .7, 1), 8, 6)
    for k in range(3):                                                              # carved words
        zz = z + 3.4 - 3.2 * k; u = x - w + 2.6
        while u < x + w - 3: L = g.uniform(1.0, 2.4); P.box(u, u + L, -1.62, -1.3, zz - .35, zz + .35, .1, plain(P, "crypt_carved", (72, 38, 14), .95, 0, .05, 730), "x", 16, M=M); u += L + .7
def tablet(P, x, z, M, w=14.0, h=9.0):
    """dark tablet with a riddle, framed"""
    s = dkgrey(P); f = dressed(P); g = P.rng; P.box(x - w, x + w, -1.2, .6, z - h, z + h, .7, s, "x", 16, M=M)
    for a in (-1, 1): P.box(x + a * (w + .8) - 1.1, x + a * (w + .8) + 1.1, -2.0, .8, z - h - 1.8, z + h + 1.8, .6, f, "z", 16, M=M); P.box(x - w - 1.8, x + w + 1.8, -2.1, .8, z + a * (h + .8) - 1.1, z + a * (h + .8) + 1.1, .6, f, "x", 16, M=M)
    m = plain(P, "crypt_runes", (176, 180, 186), .8, 0, .06, 731)
    for k in range(5):
        zz = z + h - 3.2 - 3.0 * k; u = x - w + 2.5
        while u < x + w - 4: L = g.uniform(1.0, 2.8); P.box(u, u + L, -1.42, -1.1, zz - .42, zz + .42, .12, m, "x", 16, M=M); u += L + .9
def trident(P, x, z, M):
    """golden ornament beside the altar: a staff with a ruby, two horns that bend up, two that bend down"""
    g = gold(P); y = -1.6; at = lambda a, b, d=0.0: M @ V3((x + a, y + d, z + b)); P.tube([at(0, -10.6), at(0, -8), at(0, 0, -.5), at(0, 8), at(0, 11)], [.25, .8, 1.15, .8, .2], g, 9)
    for s in (-1, 1):
        P.tube([at(0, 1.5, -.3), at(s * 3.4, .6), at(s * 6.2, 2.6), at(s * 6.6, 5.6), at(s * 5.4, 8.0)], [.8, .85, .8, .6, .15], g, 8); P.tube([at(0, -1.5, -.3), at(s * 2.6, -2.8), at(s * 4.6, -5.4), at(s * 4.4, -8.6)], [.7, .7, .55, .15], g, 8); P.blob(at(s * 6.4, 2.8), 1.0, g, (1, .8, 1), 9, 6)
    P.blob(at(0, .2, -1.0), 1.75, g, (1, .6, 1), 12, 8); P.blob(at(0, .2, -1.6), 1.1, plain(P, "crypt_ruby", (196, 18, 26), .15, 0, .03, 732), (1, .7, 1), 10, 7); P.box(x - 1.2, x + 1.2, y, .8, z - 3, z + 3, .3, plain(P, "gold_old", (150, 88, 26), .45, .3, .08, 230), "z", 16, M=M)
def bars(P, x0, x1, z0, z1, M, y=2.0, n=None, across=2):
    """iron bars in an opening"""
    d = iron(P); n = n or max(3, round((x1 - x0) / 4.4)); 
    for k in range(n): u = x0 + (x1 - x0) * (k + .5) / n; P.tube([M @ V3((u, y, z0)), M @ V3((u, y, z1))], .72, d, 7)
    for k in range(across): zz = z0 + (z1 - z0) * (k + .5) / across; P.box(x0, x1, y - .8, y + .8, zz - .9, zz + .9, .3, d, "x", 16, M=M)
def window(P, x, z, M, w=9.5, h=34.0):
    """arched opening with bars and a sill; z = foot of the opening.  Its hole: (x - w, x + w, z, z + h)"""
    s = dressed(P); v = void(P); n = 7; r = w; arc = [(x - r * math.cos(a), z + h - r + r * math.sin(a)) for a in np.linspace(0, math.pi, n + 1)]
    P.face([M @ V3((p[0], 5.5, p[1])) for p in [(x - w, z), (x + w, z)] + arc[::-1]], [(0, 0)] * (n + 3), v)
    for (a, b), (c, d) in zip(arc, arc[1:]): P.face([M @ V3(q) for q in ((a, 0, b), (c, 0, d), (c, 5.5, d), (a, 5.5, b))], [(0, 0), (.3, 0), (.3, .3), (0, .3)], joint(P))
    for k in range(n):                                                              # stones of the arch
        a0, a1 = math.pi * k / n + .04, math.pi * (k + 1) / n - .04; F = [(x - q * math.cos(a), z + h - r + q * math.sin(a)) for q, a in ((r - .4, a0), (r - .4, a1), (r + 3.8, a1), (r + 3.8, a0))]; P.face([M @ V3((p[0], -1.6, p[1])) for p in F], [(p[0] / 16, p[1] / 16) for p in F], s)
        for i in range(4): p, q = F[i], F[(i + 1) % 4]; P.face([M @ V3((q[0], -1.6, q[1])), M @ V3((p[0], -1.6, p[1])), M @ V3((p[0], 1.5, p[1])), M @ V3((q[0], 1.5, q[1]))], [(0, 0), (.3, 0), (.3, .2), (0, .2)], s)
        # corners between arch and brick
    for sd in (-1, 1):
        k = 0; zz = z
        while zz < z + h - r - 1: t = min(6.5, z + h - r - zz); P.box(x + sd * (w + 1.7) - 2.1, x + sd * (w + 1.7) + 2.1, -1.4, 3, zz + .2, zz + t - .2, .6, s, "z", 16, off=(k * .37, 0), M=M); zz += t; k += 1
        F = [(x + sd * (r + 3.2), z + h - r), (x + sd * (r + 3.2), z + h + 3.4), (x, z + h + 3.4)] + [(x + sd * (r + 3.2) * math.cos(a), z + h - r + (r + 3.2) * math.sin(a)) for a in (1.4, 1.0, .6, .2)]; F = F if sd > 0 else F[::-1]; P.face([M @ V3((p[0], .7, p[1])) for p in F], [(p[0] / 16, p[1] / 16) for p in F], tones(P, "crypt")[2])
    P.box(x - w - 3, x + w + 3, -2.4, 3, z - 3, z + .2, .7, s, "x", 16, M=M); bars(P, x - w, x + w, z, z + h - 2, M, 2.4, 4, 3)
def portal(P, x, z, M, w=15.0, h=44.0, depth=26.0):
    """way through the wall under a round arch: arch stones, jambs, the passage goes dark"""
    s = dressed(P); v = void(P); n = 9; r = w; zs = z + h - r; T = tones(P, "crypt")
    for k in range(n):
        a0, a1 = math.pi * k / n + .03, math.pi * (k + 1) / n - .03; F = [(x - q * math.cos(a), zs + q * math.sin(a)) for q, a in ((r - .3, a0), (r - .3, a1), (r + 4.6, a1), (r + 4.6, a0))]; P.face([M @ V3((p[0], -1.8, p[1])) for p in F], [(p[0] / 16, p[1] / 16) for p in F], s)
        for i in range(4): p, q = F[i], F[(i + 1) % 4]; P.face([M @ V3((q[0], -1.8, q[1])), M @ V3((p[0], -1.8, p[1])), M @ V3((p[0], 5, p[1])), M @ V3((q[0], 5, q[1]))], [(0, 0), (.3, 0), (.3, .4), (0, .4)], s)
    for sd in (-1, 1):
        k = 0; zz = z
        while zz < zs - 1: t = min(8.0, zs - zz); P.box(x + sd * (w + 2.2) - 2.5, x + sd * (w + 2.2) + 2.5, -1.7, 5, zz + .2, zz + t - .2, .7, s, "z", 16, off=(k * .37, 0), M=M); zz += t; k += 1
        F = [(x + sd * (r + 4.6), zs), (x + sd * (r + 4.6), z + h + 4.6), (x, z + h + 4.6)] + [(x + sd * (r + 4.4) * math.cos(a), zs + (r + 4.4) * math.sin(a)) for a in (1.45, 1.1, .8, .5, .2)]; F = F if sd > 0 else F[::-1]; P.face([M @ V3((p[0], .8, p[1])) for p in F], [(p[0] / 16, p[1] / 16) for p in F], T[2])
    A = [(x - w, z), (x - w, zs)] + [(x - r * math.cos(a), zs + r * math.sin(a)) for a in np.linspace(0, math.pi, 9)[1:-1]] + [(x + w, zs), (x + w, z)]
    for (a, b), (c, d) in zip(A, A[1:]):
        for y0, y1, m in ((4, 13, T[1]), (13, depth, v)): P.face([M @ V3((a, y0, b)), M @ V3((c, y0, d)), M @ V3((c, y1, d)), M @ V3((a, y1, b))], [(y0 / 16, b / 16), (y0 / 16, d / 16 + .3), (y1 / 16, d / 16 + .3), (y1 / 16, b / 16)], m)
    P.face([M @ V3((a, depth, b)) for a, b in A], [(0, 0)] * len(A), v)
def spandrels(P, st, x, z, a, b, top, M, w=15.0, h=44.0):
    """bricks between a round arch and the square gap it stands in: there it was black (user 2026-12-30)"""
    g = P.rng; T = tones(P, st); r = w + 4.2; zs = z + h - w; u = 8.0 * math.floor(zs / 8)
    while u < top - .5:
        p, q = max(u, zs - 8), min(u + 8, top); u += 8
        if q - p < 1: continue
        f = lambda v: math.sqrt(max(0.0, r * r - max(0.0, v - zs) ** 2)); e = f(q)      # the arch as wide as at the top of the course: the brick runs in behind it
        for lo, hi in (((a, x - e),) + ((x + e, b),) if e > 1.5 else ((a, x), (x, b))):
            if hi - lo > .8: P.box(lo, hi, g.uniform(-.3, .3), 3.4, p + .2, q - .2, .6, T[int(g.choice(6, p=(.07, .16, .27, .27, .15, .08)))], "x", 16, off=(g.random(), g.random()), M=M)
def doorway(P, x0, x1, z, h, M, shut=False, depth=26.0, st="crypt"):
    """square way through the wall between jambs of dressed stone, the passage goes dark; an open door of bars leans back into it"""
    s = dressed(P); v = void(P); T = tones(P, st); d = iron(P)
    for sd, x in ((-1, x0), (1, x1)):
        zz = z; k = 0
        while zz < z + h - 1: t = min(8.0, z + h - zz); e = 1.0 if k % 2 else 0.0; P.box(min(x, x + sd * (4.2 + e)), max(x, x + sd * (4.2 + e)), -1.5, 5, zz + .2, zz + t - .2, .6, s, "z", 16, off=(k * .37, 0), M=M); zz += t; k += 1
    P.box(x0 - 5, x1 + 5, -1.7, 5, z + h, z + h + 5, .8, s, "x", 16, M=M)
    for a, b in ((x0, 0), (x1, 1)): P.face([M @ V3(q) for q in ((a, 4.5, z), (a, 14, z), (a, 14, z + h), (a, 4.5, z + h))][::1 if b == 0 else -1], [(0, 0), (.6, 0), (.6, h / 16), (0, h / 16)], T[1]); P.face([M @ V3(q) for q in ((a, 14, z), (a, depth, z), (a, depth, z + h), (a, 14, z + h))][::1 if b == 0 else -1], [(0, 0)] * 4, v)
    P.face([M @ V3(q) for q in ((x0, 4.5, z + h), (x0, depth, z + h), (x1, depth, z + h), (x1, 4.5, z + h))], [(0, 0)] * 4, v); P.face([M @ V3(q) for q in ((x0, depth, z), (x1, depth, z), (x1, depth, z + h), (x0, depth, z + h))], [(0, 0)] * 4, v)
    if shut: bars(P, x0, x1, z, z + h, M, 2.0, None, 3)
    elif st != "crypt":                                                             # leaf of bars, opened into the passage (the crypt has its own gates since 2026-12-27: kerker_things/Gate_Crypt, godot/areas/kerker.gd)
        w = x1 - x0; N = M @ Matrix.Translation((x0 + .9, 4.5, 0)) @ Matrix.Rotation(math.radians(80), 4, "Z"); bars(P, 0, min(w, 17.0), z + 1, z + h - 2, N, 0, None, 3)

# ---- things on the floor ------------------------------------------------------------------------------------------------------------------------------------------------
def rubble(P, x, y, z, g, k=1.0):
    """yellow lumps of brick and grey pebbles, as drawn"""
    T = [plain(P, "crypt_lump", (150, 148, 96), .9, 0, .14, 733, size=16), cob(P), plain(P, "crypt_lump2", (112, 108, 62), .9, 0, .14, 734, size=16)]
    for i in range(int(g.integers(5, 9))): r = g.uniform(.7, 2.0 if i < 2 else 1.3) * k; a = g.uniform(0, tau); q = g.uniform(0, 5.5) * k; P.blob((x + q * math.cos(a), y + q * math.sin(a), z + r * .42), r, T[0 if i < 2 else int(g.integers(3))], (1, g.uniform(.7, 1), .7), 8, 5, .3, True)
def cob(P): return plain(P, "crypt_pebble", (96, 97, 104), .85, 0, .12, 735, size=16)
def bones(P, x, y, z, g):
    b = bone(P)
    for i in range(4):
        a = g.uniform(0, math.pi); L = g.uniform(2.6, 4.4); c = V3((x + g.uniform(-3, 3), y + g.uniform(-3, 3), z + .7 + .3 * i)); d = V3((math.cos(a), math.sin(a), g.uniform(-.06, .06))) * L; P.tube([c - d, c, c + d], [.62, .42, .62], b, 7); [P.blob(c + d * s + V3((-d.y, d.x, 0)).normalized() * q, .66, b, (1, 1, .9), 7, 5) for s in (-1, 1) for q in (-.45, .45)]
def fence(P, pts, z, M=I, gap=16.0):
    """pairs of posts with pale heads, two ropes from pair to pair, pts = corners (x, y) in room units"""
    s, r, h = post(P), rope(P), plain(P, "crypt_head", (222, 222, 226), .5, 0, .05, 736); g = P.rng
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay); n = max(1, round(L / gap)); at = lambda d, zz: V3((ax + (bx - ax) * d / L, -(ay + (by - ay) * d / L), z + zz)); ps = [q for i in range(n) for q in (L * (i + .5) / n - 2.2, L * (i + .5) / n + 2.2)]
        for d in ps: p = at(d, 0); k = g.uniform(-.5, .5); P.box(p.x - 1.05, p.x + 1.05, p.y - 1.05, p.y + 1.05, z - .5, z + 13.4 + k, .35, s, "z", 16, off=(d * .19, 0)); P.box(p.x - 1.2, p.x + 1.2, p.y - 1.2, p.y + 1.2, z + 13.3 + k, z + 15.3 + k, .5, h)
        for zz in (5.0, 10.5):
            for a, b in zip([0.0] + ps, ps + [L]): b - a > 3 and P.tube([at(a, zz), at((a + b) / 2, zz - (.8 if b - a > 6 else .1)), at(b, zz)], .5, r, 6)
def coping(P, pts, z):
    """smooth grey beam that ends the wall towards the water"""
    s = grey(P); L = [V3((q[0], -q[1], q[2] if len(q) > 2 else z)) for q in pts]
    for a, b in zip(L, L[1:]):
        if abs(b.x - a.x) + abs(b.y - a.y) < .1: P.box(a.x - 4.2, a.x + 4.2, a.y - 4.2, a.y + 4.2, min(a.z, b.z) - 3, max(a.z, b.z) + 4.2, 1.2, s, "z", 32); continue
        d = (b - a).normalized(); n = max(1, round((b - a).length / 30)); M = Matrix(((d.x, -d.y, 0, a.x), (d.y, d.x, 0, a.y), (0, 0, 1, a.z), (0, 0, 0, 1))); l = (b - a).length
        for i in range(n): P.box(l * i / n + .12 - (2.5 if i == 0 else 0), l * (i + 1) / n - .12 + (2.5 if i == n - 1 else 0), -4.2, 4.2, -3.0, 4.2, 1.2, s, "x", 32, off=(i * .29, 0), M=M)
def pier(P, x0, y0, x1, y1, z, low):
    """landing stage of planks"""
    s = board(P); g = P.rng; n = max(3, round((x1 - x0) / 5))
    for i in range(n): a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; P.box(a + .15, b - .15, -y1 + g.uniform(-.8, .8), -y0 + g.uniform(-.8, .8), z - 2.0, z + g.uniform(-.15, .15), .4, s, "y", 16, off=(g.random(), g.random()))
    for x in (x0 + 2, x1 - 2):
        P.box(x - 1.4, x + 1.4, -y1 + 1, -y0 - 1, z - 4.6, z - 2.0, .4, post(P), "y", 16)
        for y in (-y1 + 2, -y0 - 2): P.tube([V3((x, y, low)), V3((x, y, z - 2))], 1.5, post(P), 9)
def bowl(P, lit=True):
    """the great bowl of an altar: fluted wooden foot with bronze rings, stone bowl; origin = middle of the foot; returns the place of the fire"""
    w = own(P, "crypt_foot", lambda: G.wood("crypt_foot", (140, 78, 32), 4, 737, 256, .6, .9)); r = plain(P, "crypt_ring", (178, 180, 186), .35, .3, .06, 738); s = dkgrey(P); B = lambda p, m, n=36, wob=None: P.lathe((0, 0, 0), p, m, n, wob=wob)
    B([(.02, 0), (13.6, 0), (14.0, 1.2), (14.0, 3.6), (12.8, 4.6)], w); B([(12.6, 4.4), (12.4, 8.0), (11.4, 9.0), (9.8, 9.2)], w, 48, lambda a, z: .028 * math.cos(16 * a)); B([(9.9, 9.0), (10.4, 9.8), (10.4, 11.0), (9.4, 11.6)], r); B([(8.8, 11.2), (6.9, 15.5), (6.5, 21.0), (7.4, 25.5)], w, 48, lambda a, z: .055 * math.cos(12 * a)); B([(7.2, 25.2), (8.2, 25.8), (8.4, 27.4), (7.4, 28.2)], r)
    B([(6.4, 28.0), (9.0, 28.8), (12.2, 31.0), (13.6, 33.6), (13.8, 35.4), (12.6, 35.6), (11.0, 33.8), (.02, 32.6)], s); 
    if lit: P.lathe((0, 0, 0), [(10.9, 33.9), (.02, 35.4)], P.m("ember"), 20)
    else: P.lathe((0, 0, 0), [(10.9, 33.9), (6, 34.4), (.02, 34.8)], plain(P, "crypt_ash", (58, 56, 58), .98, 0, .16, 739), 20)
    return V3((0, 0, 35.2))

# ---- wooden galleries and hanging stairs of the dungeon (tileset 15: 104, 105) -----------------------------------------------------------------------------------------
def _front(P, a, b, z, M, high):
    """panelled front under the edge of a gallery: posts and boards with nails (14), iron band, upright planks, iron band"""
    n = max(1, round((b - a) / 16)); d = iron(P); g = P.rng
    P.board(a, b, -1.0, .6, z - 4.6, z - 2.2, "orange", "x", .3, M=M); P.board(a, b, -.8, .6, z - 15.6, z - 13.4, "orange", "x", .3, M=M); P.board(a, b, .2, 1.0, z - 13.6, z - 4.4, "dark", "x", .1, M=M)
    for i in range(n + 1): x = a + (b - a) * i / n; x = min(max(x, a + 1.5), b - 1.5); P.board(x - 1.5, x + 1.5, -1.1, .6, z - 15.6, z - 2.2, "orange", "z", .3, M=M); [P.blob(M @ V3((x, -1.3, z - q)), .45, steel(P), (1, .7, 1), 6, 5) for q in (4, 14)]
    if high > 20:
        P.box(a, b, -.9, .9, z - 18.6, z - 15.8, .3, d, "x", 16, M=M); m = max(1, round((b - a) / 5.3)); [P.board(a + (b - a) * i / m + .12, a + (b - a) * (i + 1) / m - .12, -.4, .6, z - high + 2.6, z - 18.4, "dark", "z", .25, M=M) for i in range(m)]; P.box(a, b, -.9, .9, z - high, z - high + 2.8, .3, d, "x", 16, M=M)
def gallery(P, x0, y0, x1, y1, z, TR, high=30.0, sides="NESW"):
    TR.planks(P, x0, y0, x1, y1, z, "y" if x1 - x0 >= y1 - y0 else "x", "orange", 2.0, 8); Rz = lambda a: Matrix.Rotation(a, 4, "Z")
    for sd, M, L in (("S", Matrix.Translation((x0, -y1, 0)), x1 - x0), ("E", Matrix.Translation((x1, -y1, 0)) @ Rz(math.pi / 2), y1 - y0), ("N", Matrix.Translation((x1, -y0, 0)) @ Rz(math.pi), x1 - x0), ("W", Matrix.Translation((x0, -y0, 0)) @ Rz(-math.pi / 2), y1 - y0)):
        if sd in sides: _front(P, 0, L, z, M @ Matrix.Translation((0, 1.2, 0)), high)
    P.box(x0 + 2, x1 - 2, -y1 + 2, -y0 - 2, z - 3, z - 2, .1, P.m("dark"), "x", 32)
def stringer(P, a, b, w=2.6):
    """iron beam that carries hanging stairs, from a to b"""
    a, b = V3((a[0], -a[1], a[2])), V3((b[0], -b[1], b[2])); d = (b - a).normalized(); s = V3((d.y, -d.x, 0)).normalized(); u = s.cross(d); M = Matrix(((d.x, s.x, u.x, a.x), (d.y, s.y, u.y, a.y), (d.z, s.z, u.z, a.z), (0, 0, 0, 1))); P.box(0, (b - a).length, -1.3, 1.3, -w, w, .4, iron(P), "x", 16, M=M)

# ---- crates under straw (640) --------------------------------------------------------------------------------------------------------------------------------------------
def crates(P, H):
    """stacks of crates 16 x 16 x 16, H = {cell: how many}; only the sides that can be seen"""
    g = P.rng; w = [own(P, "crate_ochre_%d" % k, lambda k=k: G.wood("crate_ochre_%d" % k, ((170, 122, 36), (150, 104, 30))[k], 3, 760 + k, 256, .8, .9)) for k in range(2)]; d = plain(P, "crate_dark", (44, 36, 14), .95, 0, .12, 763)
    top = [plain(P, "crate_top_%d" % k, c, .9, 0, .16, 764 + k, size=16) for k, c in enumerate(((206, 176, 44), (150, 158, 40), (112, 140, 36)))]; Rz = lambda a: Matrix.Rotation(a, 4, "Z")
    for (x, y), n in H.items():
        for sd, q, M in (("S", (x, y + 1), Matrix.Translation((16 * x, -16 * y - 16, 0))), ("E", (x + 1, y), Matrix.Translation((16 * x + 16, -16 * y - 16, 0)) @ Rz(math.pi / 2)), ("N", (x, y - 1), Matrix.Translation((16 * x + 16, -16 * y, 0)) @ Rz(math.pi)), ("W", (x - 1, y), Matrix.Translation((16 * x, -16 * y, 0)) @ Rz(-math.pi / 2))):
            for k in range(H.get(q, 0), n):
                z = 16.0 * k; s = w[int(g.integers(2))]; o = float(g.random()); P.box(1, 15, .9, 1.6, z + 1, z + 15, .1, d, "x", 16, M=M)
                for a in (.2, 12.8): P.box(a, a + 3, -.1, 1.4, z + .2, z + 15.8, .45, s, "z", 16, off=(o, o), M=M)
                for b in (.2, 12.8): P.box(3.0, 13.0, .05, 1.3, z + b, z + b + 3, .45, s, "x", 16, off=(o, .3), M=M)
                P.tube([M @ V3((3.2, .7, z + 3.4)), M @ V3((12.8, .7, z + 12.6))], 1.0, s, 5)
        for i in range(4): P.box(16 * x + 4 * i + .15, 16 * x + 4 * i + 3.85, -16 * y - 16.3, -16 * y + .3, 16 * n - 1.4, 16 * n + float(g.uniform(-.1, .5)), .5, top[int(g.choice(3, p=(.5, .28, .22)))], "y", 16, off=(float(g.random()), 0))
# ---- the great tower of the castle from outside (35, 34) ------------------------------------------------------------------------------------------------------------------
def great_tower(P, z0, z1, ledge, door):
    """walls x 288 .. 448, y 144 .. 304 with round towers r 23 at the two southern corners, crest z1; ledge = height of the blocks to stand on; door = (x0, x1, z)"""
    from citystone import brick, rbrick, block, topstone, shade
    g = np.random.default_rng(35); T = lambda x, y, z=0.0: Matrix.Translation((x, -y, z)); Rz = lambda a: Matrix.Rotation(a, 4, "Z"); X0, X1, Y0, Y1 = 286, 450, 142, 304
    def face(M, L, a, b, holes=(), mat=None):
        s = mat or brick(P); xs = sorted({0.0, float(L)} | {q for h in holes for q in h[:2]}); zs = sorted({float(a), float(b)} | {q for h in holes for q in h[2:4]})
        for u, v in zip(xs, xs[1:]):
            for p, q in zip(zs, zs[1:]):
                if not any(h[0] <= u and v <= h[1] and h[2] <= p and q <= h[3] for h in holes): P.face([M @ V3(c) for c in ((u, 0, p), (v, 0, p), (v, 0, q), (u, 0, q))], [(u / 64, p / 64), (v / 64, p / 64), (v / 64, q / 64), (u / 64, q / 64)], s)
    def merlons(M, L, z):
        n = max(1, round(L / 16)); w = L / n
        for k in range(n): h = 0 if k % 2 else 11; P.box(w * k + .3, w * (k + 1) - .3, -2.0, 9, z - 13, z + h, 1.1, block(P), "x", 32, off=(g.random(), g.random()), M=M)
    S = T(X0, Y1); E = T(X1, Y1) @ Rz(math.pi / 2); N = T(X1, Y0) @ Rz(math.pi); Wm = T(X0, Y0) @ Rz(-math.pi / 2); L = X1 - X0; D_ = Y1 - Y0; holes = []; slots = [(x, z) for z in range(int(z1) - 66, int(z0) + 40, -52) for x in ((52, 116) if (z // 52) % 2 else (84,))]
    dx0, dx1, dz = door; holes = [(dx0 - X0, dx1 - X0, dz, dz + 40)]; slots = [q for q in slots if not (dx0 - X0 - 16 < q[0] < dx1 - X0 + 16 and dz - 16 < q[1] < dz + 50)]; holes += [(x - 6, x + 6, z, z + 9) for x, z in slots]; face(S, L, z0, z1 - 6, holes)
    for M, l in ((E, D_), (N, L), (Wm, D_)): face(M, l, z0, z1 - 6)
    for M, l in ((S, L), (E, D_), (N, L), (Wm, D_)): merlons(M, l, z1)
    P.face([V3((X0 + 6, -Y1 + 6, z1 - 9)), V3((X1 - 6, -Y1 + 6, z1 - 9)), V3((X1 - 6, -Y0 - 6, z1 - 9)), V3((X0 + 6, -Y0 - 6, z1 - 9))], [(0, 0), (4.6, 0), (4.6, 4.6), (0, 4.6)], topstone(P))
    for x, z in slots:                                                              # loopholes with a worn sill
        a, b, d = x - 6, x + 6, 8.0; A = [(a, 0, z), (b, 0, z), (b, 0, z + 9), (a, 0, z + 9)]; B = [(a + 3, d, z + 3.5), (b - 3, d, z + 3.5), (b - 3, d, z + 8), (a + 3, d, z + 8)]
        for i in range(4): f = [A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]]; P.face([S @ V3(q) for q in f], [(q[0] / 32, q[2] / 32) for q in f], block(P))
        P.face([S @ V3(q) for q in B], [(.1, .1), (.2, .1), (.2, .2), (.1, .2)], shade(P)); P.box(a - 1.6, b + 1.6, -2.2, 1, z - 3.4, z + .2, .8, block(P), "x", 32, M=S)
    u, v = dx0 - X0, dx1 - X0; dk = void(P); [P.box(*q, .5, block(P), "z", 32, M=S) for q in ((u - 4, u, -1.6, 4, dz, dz + 40), (v, v + 4, -1.6, 4, dz, dz + 40), (u - 5, v + 5, -2, 4, dz + 40, dz + 46))]
    for q in ((u - .1, u, 0, 26, dz, dz + 40), (v, v + .1, 0, 26, dz, dz + 40), (u, v, 0, 26, dz + 40, dz + 40.2), (u, v, 26, 26.2, dz, dz + 40), (u, v, 0, 26, dz - .3, dz - .1)): P.box(*q, .02, dk, "x", 32, M=S)
    for z in np.arange(z1 - 24, z0 + 60, -120): P.box(L / 2 - 8, L / 2 + 8, -1.8, 2, z - 60, z, .9, block(P), "z", 32, M=S)      # pale strips in the middle, a gilded shield on the first
    c = S @ V3((L / 2, -2.6, z1 - 40)); P.blob(c, 7.5, gold(P), (1, .3, 1.15), 18, 10); P.blob(c + V3((0, -.9, 0)), 5.4, plain(P, "shield_red", (188, 28, 26), .4, 0, .05, 770), (1, .3, 1.15), 16, 9); P.blob(c + V3((0, -1.7, 0)), 2.6, gold(P), (1, .4, 1), 12, 8)
    for cx in (X0 + 2, X1 - 2):                                                     # round towers, roof on three posts
        r = 23.0; n = 40; ztop = z1 + 16; pt = lambda i, z, q=r: V3((cx + q * math.cos(tau * i / n), -Y1 + q * math.sin(tau * i / n), z)); per = 5 / n
        for i in range(n): P.face([pt(i, z0), pt(i + 1, z0), pt(i + 1, ztop - 8), pt(i, ztop - 8)], [(i * per, z0 / 32), ((i + 1) * per, z0 / 32), ((i + 1) * per, (ztop - 8) / 32), (i * per, (ztop - 8) / 32)], rbrick(P))
        m = 14
        for k in range(m): w = r * math.sin(math.pi / m) + .3; P.box(-w + .2, w - .2, -r - 1.8, -r + 5, ztop - 10, ztop + float(g.uniform(-.1, .3)), 1.0, block(P), "x", 32, off=(float(g.random()), float(g.random())), M=T(cx, Y1) @ Rz(tau * k / m))
        P.face([pt(i, ztop - 6, r - 3) for i in range(n)], [(.5 + .4 * math.cos(tau * i / n), .5 + .4 * math.sin(tau * i / n)) for i in range(n)], dk)
        for k in range(4): a = tau * (k + .5) / 4; P.tube([V3((cx + 17 * math.cos(a), -Y1 + 17 * math.sin(a), ztop - 6)), V3((cx + 17 * math.cos(a), -Y1 + 17 * math.sin(a), ztop + 13))], 1.5, own(P, "roof_post", lambda: G.wood("roof_post", (150, 92, 30), 2, 771, 256, .7, .8)), 8)
        red = own(P, "roof_red", lambda: G.wood("roof_red", (176, 34, 30), 5, 772, 256, .8, .5)); h = 26.0; apex = V3((cx, -Y1, ztop + 12 + 25)); K = [V3((cx + a * h, -Y1 + b * h, ztop + 13)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4): P.face([K[i], K[(i + 1) % 4], apex], [(0, 0), (1.6, 0), (.8, 1.2)], red); M = Matrix.Translation(K[i]) @ Rz(math.pi / 2 * i); P.box(-1, 2 * h + 1, -1.4, 1.0, -4.0, .8, .6, gold(P), "x", 16, M=M); [P.box(2 * h * j / 12 + .4, 2 * h * (j + 1) / 12 - .4, -1.0, .2, -7.0, -3.6, .5, plain(P, "fringe", (206, 150, 30), .8, 0, .1, 773), "z", 16, M=M) for j in range(12)]
        P.face(K[::-1], [(0, 0), (1, 0), (1, 1), (0, 1)], dk); P.blob(apex, 2.0, gold(P), (1, 1, 1.4), 10, 8)
        P.box(-6.5, 6.5, -r - 1.4, -r - .2, z1 - 62, z1 - 36, .3, plain(P, "banner_red", (182, 26, 28), .9, 0, .08, 774), "x", 32, M=T(cx, Y1) @ Rz(.35 if cx > 300 else -.35 + .7)); P.box(-3.4, 3.4, -r - 1.8, -r - 1.2, z1 - 56, z1 - 42, .3, gold(P), "x", 16, M=T(cx, Y1) @ Rz(.35))
    for a, b, z, t in ((X0 + 20, 336, ledge, 16), (X0 + 20, 320, ledge - 32, 18), (384, X1 - 18, ledge, 16), (400, X1 - 18, ledge - 34, 18)):      # the blocks that stand out of the wall
        k = max(1, round((b - a) / 16)); [P.box(a + (b - a) * i / k + .2, a + (b - a) * (i + 1) / k - .2, -321.0, -302, z - t, z, 1.1, block(P), "x", 32, off=(float(g.random()), float(g.random()))) for i in range(k)]
