"""AREA KLEIN, its things (2026-12-26).   python3 remake/tools/build_asset.py klein_things [ONLY=Short_Cake]
The wares of the wholesaler at the docks (661) and of the shop he fills (695), and what opens doors; every form and colour read on the item picture of the menu (graphic $23, frame = number of the item, palette InvItemPal $007896; lktest/aussen/klein/skripte/gegenstand.py):
Buyer_Card (25) a gold medal on a red ribbon, Anti_Paralyze (28) brown pot with a cloth over its lid and a label, Spell_Book (36) black book with violet signs, Death_Statue (44) golden idol with two bent arms, Oracle_Stone (48) dark violet egg with a light in it,
Short_Cake (54) a slice with cream, layers and a strawberry, Casino_Ticket (22) brown card with a pearl and two red marks.   Origin = middle of the foot on the ground, front = -y."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import gameprop as G
from homeprops import Piece, tau
from joinery import plain
from mathutils import Vector as V3, Matrix
G.start(); G.SMALL = True; objs = []; ONLY = os.environ.get("ONLY", ""); Rx = lambda a: Matrix.Rotation(math.radians(a), 4, "X"); Rz = lambda a: Matrix.Rotation(math.radians(a), 4, "Z")
def slab(P, pts, z0, z1, s, M=None, top=None):
    """a plate of any outline (counter clockwise), standing between z0 and z1"""
    M = M or Matrix.Identity(4); a = [M @ V3((x, y, z0)) for x, y in pts]; b = [M @ V3((x, y, z1)) for x, y in pts]; n = len(pts); uv = [(x / 16, y / 16) for x, y in pts]
    P.face(b, uv, top or s); P.face(a[::-1], uv[::-1], s); L = 0.0
    for i in range(n): j = (i + 1) % n; d = math.dist(pts[i], pts[j]); P.face([a[i], a[j], b[j], b[i]], [(L / 16, z0 / 16), ((L + d) / 16, z0 / 16), ((L + d) / 16, z1 / 16), (L / 16, z1 / 16)], s); L += d
def medal():
    P = Piece("Buyer_Card", 25); go = plain(P, "medal_gold", (222, 160, 26), .30, .55, .03, 801); br = plain(P, "medal_bronze", (156, 92, 22), .42, .45, .04, 802); lt = plain(P, "medal_light", (250, 214, 92), .28, .5, .02, 803); rd = plain(P, "medal_red", (206, 34, 26), .82, 0, .10, 804); dr = plain(P, "medal_red_dark", (128, 22, 26), .85, 0, .10, 805)
    M = Matrix.Translation((0, 0, 12.2)) @ Rx(90)      # the disc stands upright, its face to the front
    P.rings([(M @ V3((0, 0, z)), r, (M @ V3((0, 0, 1)) - M.translation).normalized()) for r, z in ((.05, -1.0), (5.6, -1.0), (6.2, -.7), (6.35, 0), (6.2, .7), (5.7, 1.1), (5.2, 1.1), (4.9, .6), (.05, .6))], br, 40) if False else None
    ring = lambda r, z: [M @ V3((r * math.cos(tau * i / 48), r * math.sin(tau * i / 48), z)) for i in range(49)]; prof = [(.05, -1.1), (5.4, -1.1), (6.1, -.8), (6.4, 0), (6.1, .8), (5.5, 1.15), (4.95, 1.05), (4.7, .45), (.05, .45)]
    P.grid([ring(r, z) for r, z in prof], [[(i / 48, k / len(prof)) for i in range(49)] for k in range(len(prof))], br); P.tube(ring(5.5, 1.05), .42, lt, 10); P.tube(ring(5.95, .55), .35, go, 8)
    P.grid([ring(r, z) for r, z in ((4.5, .45), (4.3, .95), (3.6, 1.35), (2.2, 1.6), (.05, 1.7))], [[(i / 48, k / 5) for i in range(49)] for k in range(5)], go)
    for a, r in ((205, 1.9), (25, 1.75)): c = M @ V3((1.6 * math.cos(math.radians(a)), 1.6 * math.sin(math.radians(a)), 1.55)); P.blob(c, r, lt, (1, .32, 1), 18, 12)      # the head struck on it, two soft forms
    for sg, c, y in ((-1, rd, .4), (1, dr, .9)):         # ribbon: two tails, cut in at the end, a fold where they cross
        for k in range(6):
            pass
        w = 2.3; pts = [(0, 8.2), (-w * .4 * sg, 7.6), (sg * 1.8, 4.2), (sg * 3.6, 1.0)]; n = 9; g = []
        for i in range(n + 1):
            t = i / n; x = sg * (0.8 + 4.6 * t ** 1.15); z = 8.0 - 7.4 * t; b = .5 * math.sin(t * 7); g.append([V3((x - w * (1 - .1 * t), y + b, z + .9 * t)), V3((x, y + b + .25, z + (1.3 * t if i == n else 0))), V3((x + w * (1 - .1 * t), y + b, z - .5 * t))])
        uv = [[(k / 2, i / n) for k in range(3)] for i in range(n + 1)]; P.grid(g, uv, c); P.grid([[q + V3((0, .35, 0)) for q in r][::-1] for r in g], uv, c)
    P.blob((0, .2, 7.0), 1.0, dr, (2.6, 1.0, 1.3), 18, 12); return P
def pot():
    P = Piece("Anti_Paralyze", 28); cl = plain(P, "pot_clay", (158, 100, 34), .5, 0, .10, 811); gl = plain(P, "pot_glow", (216, 160, 44), .32, 0, .05, 812); li = plain(P, "pot_linen", (186, 206, 200), .9, 0, .08, 813); ed = plain(P, "pot_linen_edge", (92, 142, 132), .9, 0, .08, 814); st = plain(P, "pot_string", (112, 78, 30), .85, 0, .1, 815); pa = plain(P, "pot_paper", (206, 210, 202), .9, 0, .05, 816); ink = plain(P, "pot_ink", (52, 82, 82), .8, 0, .05, 817)
    P.lathe((0, 0, 0), [(.05, 0), (4.4, 0), (5.4, .5), (6.9, 2.4), (7.5, 4.8), (7.1, 7.0), (5.6, 8.6), (4.8, 9.4), (4.8, 10.4), (.05, 10.4)], cl, 44); P.blob((4.9, -4.3, 5.2), 1.3, gl, (.9, .55, 1.5), 16, 12)
    n = 72; skirt = lambda r, z, w: [V3(((r + w * math.cos(9 * tau * i / n)) * math.cos(tau * i / n), (r + w * math.cos(9 * tau * i / n)) * math.sin(tau * i / n), z + .5 * w * math.sin(9 * tau * i / n + 1))) for i in range(n + 1)]
    rows = [skirt(*q) for q in ((7.2, 9.6, .85), (6.4, 10.2, .6), (5.0, 11.1, .15), (5.1, 11.7, 0), (5.7, 12.4, 0), (5.9, 13.6, 0), (5.5, 14.8, 0), (4.0, 15.5, 0), (1.6, 15.8, 0), (.05, 15.85, 0))]; P.grid(rows, [[(i / 24, k / 6) for i in range(n + 1)] for k in range(len(rows))], li); P.tube(rows[0], .32, ed, 8)
    P.tube([V3((5.15 * math.cos(tau * i / 40), 5.15 * math.sin(tau * i / 40), 11.3)) for i in range(41)], .5, st, 10); [P.tube([V3((sg * .4, -5.2, 11.3)), V3((sg * 1.6, -5.9, 12.0)), V3((sg * 2.4, -5.8, 11.0)), V3((sg * .5, -5.3, 11.1))], .28, st, 8) for sg in (-1, 1)]
    lab = lambda x, z, k=.1: V3((math.sin(x / 7.4) * (np.interp(z, (2.4, 4.8, 7.0), (6.9, 7.5, 7.1)) + k), -math.cos(x / 7.4) * (np.interp(z, (2.4, 4.8, 7.0), (6.9, 7.5, 7.1)) + k), z))
    X = np.linspace(-6, 2.6, 11); P.grid([[lab(x, z, .14) for x in X] for z in (3.1, 4.0, 4.9, 5.8, 6.7)], [[(x / 9, z / 9) for x in X] for z in (3.1, 4.0, 4.9, 5.8, 6.7)], pa)
    for z, a, b in ((5.9, -5, -.6), (5.9, .2, 1.8), (4.9, -5, -3), (4.9, -2.3, 1.6), (3.9, -5, .4)): P.tube([lab(x, z, .22) for x in np.linspace(a, b, 6)], .22, ink, 6)
    return P
def book():
    P = Piece("Spell_Book", 36); bk = plain(P, "spell_cover", (34, 28, 40), .55, 0, .10, 821); ed = plain(P, "spell_edge", (150, 96, 34), .45, .35, .06, 822); pg = plain(P, "spell_pages", (196, 210, 204), .92, 0, .06, 823); gr = plain(P, "spell_page_line", (120, 150, 146), .95, 0, .05, 824); vi = plain(P, "spell_sign", (112, 62, 190), .35, .1, .03, 825, ((120, 70, 230), .5)); lt = plain(P, "spell_light", (206, 190, 240), .35, 0, .03, 826)
    T = Matrix.Translation((0, 0, 0)) @ Rz(-14); W, D, H = 7.0, 9.0, 5.2
    P.box(-W + .7, W - .5, -D + .6, D - .6, .7, H - .7, .15, pg, "x", 16, M=T); [P.box(W - .52, W - .42, -D + .7, D - .7, z, z + .16, .02, gr, "x", 16, M=T) for z in (1.4, 2.1, 2.8, 3.5)]; [P.box(-W + .9, W - .6, -D + .52, -D + .62, z, z + .16, .02, gr, "x", 16, M=T) for z in (1.4, 2.1, 2.8, 3.5)]
    for z in (0, H - .9): P.box(-W, W, -D, D, z, z + .9, .35, bk, "x", 16, M=T)
    P.box(-W - .5, -W + .7, -D, D, 0, H, .55, bk, "y", 16, M=T); [P.box(-W - .75, -W + .6, y - .5, y + .5, -.02, H + .15, .3, ed, "y", 16, M=T) for y in (-6, -2, 2, 6)]
    for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)): slab(P, [(sx * W + sx * .12, sy * D + sy * .12), (sx * (W - 2.6), sy * D + sy * .12), (sx * W + sx * .12, sy * (D - 2.6))][::1 if sx * sy > 0 else -1], H - .95, H + .18, ed, T)
    z = H + .1; ring = lambda r, n=40, a=0, c=(0, -1.2): [T @ V3((c[0] + r * math.cos(tau * i / n + a), c[1] + r * math.sin(tau * i / n + a), z)) for i in range(n + 1)]
    P.tube(ring(3.7), .3, vi, 8); star = [T @ V3((3.5 * math.sin(tau * 2 * i / 5), -1.2 + 3.5 * math.cos(tau * 2 * i / 5), z)) for i in range(6)]; P.tube(star, .24, vi, 8); P.blob(T @ V3((0, -1.2, z)), .8, lt, (1, 1, .4), 14, 8)
    for y, a, b in ((5.6, -3.6, 3.6), (4.3, -2.2, 2.2)): P.tube([T @ V3((a + (b - a) * i / 8, y + .25 * math.sin(i * 2.4), z)) for i in range(9)], .26, vi, 8)
    return P
def idol():
    P = Piece("Death_Statue", 44); go = plain(P, "idol_gold", (214, 146, 28), .30, .55, .05, 831); lt = plain(P, "idol_light", (248, 206, 84), .28, .5, .03, 832); dk = plain(P, "idol_dark", (46, 26, 12), .8, 0, .05, 833); br = plain(P, "idol_brown", (132, 78, 20), .42, .4, .05, 834)
    P.lathe((0, 0, 0), [(.05, 0), (6.4, 0), (6.9, .7), (6.8, 1.7), (5.6, 2.8), (4.4, 4.2), (3.7, 6.4), (3.5, 9.0), (3.7, 12.0), (4.2, 14.6), (4.3, 16.6), (3.6, 18.4), (2.0, 19.4), (.05, 19.6)], go, 40); P.tube([V3((6.75 * math.cos(tau * i / 40), 6.75 * math.sin(tau * i / 40), 1.1)) for i in range(41)], .45, lt, 8)
    for x in (-1.5, 1.5): P.blob((x, -3.75, 14.6), 1.0, dk, (.85, .55, 1.35), 16, 12); P.tube([V3((x + 1.35 * math.cos(tau * i / 24), -4.0 - .05 * abs(math.sin(tau * i / 24)), 14.6 + 1.9 * math.sin(tau * i / 24))) for i in range(25)], .3, lt, 8)
    P.blob((0, -3.65, 10.4), 1.0, dk, (1.15, .55, 1.9), 16, 12); P.tube([V3((1.6 * math.cos(tau * i / 24), -3.95, 10.4 + 2.35 * math.sin(tau * i / 24))) for i in range(25)], .3, lt, 8); P.blob((0, -4.2, 12.9), .7, go, (.8, .9, 1), 12, 8)
    for sg in (-1, 1):                                    # the arms: out of the shoulder, up, over and down beside the head, thick at the hand
        Q = [V3((sg * 3.2, 0, 8.6)), V3((sg * 5.6, -.3, 9.4)), V3((sg * 7.4, -.4, 11.6)), V3((sg * 8.1, -.4, 14.6)), V3((sg * 7.4, -.4, 17.2)), V3((sg * 5.6, -.3, 18.4)), V3((sg * 4.4, -.2, 18.0))]; q = [Q[0]]
        for a, b, c, d in zip([Q[0]] + Q, Q, Q[1:], Q[2:] + [Q[-1]]): q += [.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in (.25, .5, .75, 1)]
        P.tube(q, [1.75 - .55 * math.sin(math.pi * i / (len(q) - 1)) for i in range(len(q))], go, 14); P.blob(q[-1], 1.9, lt, (1, 1, .9), 16, 12)
    for z in (4.6, 5.8): P.tube([V3((np.interp(z, (4.2, 6.4), (4.45, 3.75)) * math.cos(tau * i / 40), np.interp(z, (4.2, 6.4), (4.45, 3.75)) * math.sin(tau * i / 40), z)) for i in range(41)], .3, br, 8)
    return P
def egg():
    P = Piece("Oracle_Stone", 48); s = plain(P, "oracle_stone", (44, 22, 92), .10, .1, .02, 841); b = plain(P, "oracle_light", (118, 122, 246), .12, 0, 0, 842, ((110, 120, 255), 1.1)); w = plain(P, "oracle_core", (232, 238, 250), .12, 0, 0, 843, ((226, 234, 255), 1.6)); d = plain(P, "oracle_foot", (30, 24, 44), .55, .2, .05, 844); t = plain(P, "oracle_rim", (92, 138, 148), .35, .5, .04, 845)
    n = 44; prof = [(6.6 * math.sin(math.pi * k / 26) * (1 - .20 * (k / 26 - .5)), 9.4 - 8.6 * math.cos(math.pi * k / 26)) for k in range(27)]; P.lathe((0, 0, .4), [(max(r, .02), z) for r, z in prof], s, n)
    at = lambda u, v: (lambda q: V3((q[0], q[1], q[2] + .4)))((lambda r, z, a: (r * math.sin(a), -r * math.cos(a), z))(*[np.interp(v, [q[1] for q in prof], [q[0] for q in prof]) + .06, v, u]))
    eye = lambda r: [at(.38 + r * math.cos(tau * i / 32) / 5.8, 13.0 + r * math.sin(tau * i / 32)) for i in range(33)]
    P.grid([eye(r) for r in (2.9, 2.2, 1.5)], [[(i / 32, k / 3) for i in range(33)] for k in range(3)], b); P.grid([eye(r) for r in (1.5, .8, .02)], [[(i / 32, k / 3) for i in range(33)] for k in range(3)], w); P.tube(eye(2.95), .22, t, 8)
    P.lathe((0, 0, 0), [(.05, 0), (4.9, 0), (5.3, .6), (4.6, 1.5), (4.3, 2.4), (3.4, 2.6), (.05, 2.0)], d, 36); P.tube([V3((4.35 * math.cos(tau * i / 40), 4.35 * math.sin(tau * i / 40), 2.4)) for i in range(41)], .35, t, 8); return P
def cake():
    P = Piece("Short_Cake", 54); sp = plain(P, "cake_sponge", (222, 158, 48), .92, 0, .16, 851); cr = plain(P, "cake_cream", (244, 240, 230), .55, 0, .03, 852); rd = plain(P, "cake_berry", (228, 40, 26), .30, 0, .05, 853); sd = plain(P, "cake_seed", (246, 208, 96), .5, 0, 0, 854); gn = plain(P, "cake_leaf", (44, 158, 32), .6, 0, .08, 855); cb = plain(P, "cake_brown", (170, 104, 34), .9, 0, .14, 856)
    R = 17.0; a0, a1 = math.radians(66), math.radians(114); tip = (0.0, -8.6); arc = [(R * math.cos(a0 + (a1 - a0) * i / 14), tip[1] + R * math.sin(a0 + (a1 - a0) * i / 14)) for i in range(15)]
    def out(k):                                          # outline of the slice, k outwards
        c = (0, 1.5); return [(c[0] + (x - c[0]) * (1 + k / 8), c[1] + (y - c[1]) * (1 + k / 8)) for x, y in [tip] + arc]
    slab(P, out(0), 0, 1.0, cb); slab(P, out(0), 1.0, 4.4, sp); slab(P, out(.12), 4.4, 5.9, cr); slab(P, out(0), 5.9, 9.0, sp); slab(P, out(.2), 9.0, 10.9, cr)
    q = out(.22); L = q + [q[0]]
    for a, b in zip(L, L[1:]):                           # soft rounded edge of the cream, drops that hang down
        P.tube([V3((a[0], a[1], 10.5)), V3((b[0], b[1], 10.5))], .75, cr, 10); P.blob((*b, 10.5), .76, cr, (1, 1, 1), 10, 8)
    for s in (0, 1):                                     # cut berries between the layers, seen on both faces of the cut
        A, B = (V3((*tip, 5.1)), V3((*arc[0 if s == 0 else -1], 5.1)))
        for t in (.22, .48, .74): p = A.lerp(B, t); P.blob(p, 1.15, rd, (1, 1, .62), 14, 10)
    for i in range(1, 15, 2): P.blob((arc[i][0] * .93, arc[i][1] * .93, 11.3), 1.35, cr, (1, 1, .85), 14, 10); P.blob((arc[i][0] * .93, arc[i][1] * .93, 12.4), .75, cr, (1, 1, 1), 10, 8)
    P.blob((0.4, .6, 11.0), 2.6, cr, (1, 1, .5), 18, 12); P.lathe((0.4, .6, 11.4), [(.05, 0), (1.7, .2), (2.5, 1.3), (2.45, 2.4), (1.7, 3.9), (.8, 4.9), (.05, 5.2)], rd, 28)
    for k in range(16): t = k * 2.4; z = .9 + 3.2 * (k / 16); r = np.interp(z, (.2, 1.3, 2.4, 3.9, 4.9), (1.75, 2.52, 2.47, 1.72, .82)); P.blob((.4 + r * math.cos(t), .6 + r * math.sin(t), 11.4 + z), .22, sd, (1, 1, 1.4), 6, 5)
    for a in (150, 205):                                 # two leaves of mint beside it
        M = Matrix.Translation((-1.6, .9, 11.6)) @ Rz(a) @ Matrix.Rotation(math.radians(-28), 4, "Y"); g = []
        for i in range(8): t = i / 7; w = 1.5 * math.sin(math.pi * min(1, t * .92 + .06)); x = 5.2 * t; z = 1.0 * math.sin(math.pi * t); g.append([M @ V3((x, -w, z + .5 * (w > .1))), M @ V3((x, 0, z)), M @ V3((x, w, z + .5 * (w > .1)))])
        uv = [[(k / 2, i / 7) for k in range(3)] for i in range(8)]; P.grid(g, uv, gn); P.grid([r[::-1] for r in g], uv, gn)
    return P
def pawn():
    """Fahl's pawn ticket (41), silver slip on ochre stock with a knotted red cord."""
    P = Piece("Pawn_Ticket", 41)
    paper = plain(P, "pawn_paper", (189, 202, 190), .78, .02, .10, 391)
    rim = plain(P, "pawn_hem", (90, 119, 122), .6, .1, .05, 392)
    ochre = plain(P, "pawn_back", (203, 141, 41), .46, .22, .09, 393)
    ink = plain(P, "pawn_ink", (41, 52, 65), .7, .02, .04, 394)
    cord = plain(P, "pawn_silk", (211, 31, 17), .32, .03, .04, 395)
    foil = plain(P, "pawn_gold", (250, 181, 47), .29, .45, .05, 396)
    T = Matrix.Translation((0, 0, 8.5)) @ Rx(68) @ Rz(-22)
    def at(x, y, z): return T @ V3((x, y, z))
    def stroke(points, width, colour):
        P.tube([at(*p) for p in points], width, colour, 10)
    def plate(x, y, w, h, z, depth, colour):
        bevel = min(.38, h * .24)
        slab(P, [(x + a, y + b) for a, b in [(-w, -h + bevel), (-w + bevel, -h),
            (w - bevel, -h), (w, -h + bevel), (w, h - bevel), (w - bevel, h),
            (-w + bevel, h), (-w, h - bevel)]], z, z + depth, colour, T)
    plate(.48, .42, 5.2, 6.5, -.49, .6, ochre)
    stroke([(x, y, -.50) for x, y in [(-4, -5.3), (4.95, -5.3), (4.95, 6.15),
            (-4, 6.15), (-4, -5.3)]], .13, foil)
    for x, y in ((-1.0, 1.26), (1.92, 1.26), (.46, -1.24)):
        stroke([(x + 1.2*math.cos(tau*i/28), y + 1.2*math.sin(tau*i/28), -.52)
                for i in range(29)], .18, foil)
    plate(0, 0, 5.2, 6.5, .08, .24, rim)
    plate(-.15, -.13, 5.0, 6.25, .31, .14, paper)
    # Punched eyelet, knot and two free ends.
    stroke([(-3.85 + .59*math.cos(tau*i/24), 4.94 + .59*math.sin(tau*i/24), .49)
            for i in range(25)], .19, foil)
    P.blob(at(-3.85, 4.94, .68), .55, cord)
    for length, lift in ((5.1, 1.35), (3.4, .45)):
        stroke([(-3.85 - length*t, 5 + lift*math.sin(t*math.pi) - 2*t*t,
                 .75 + .55*math.sin(t*math.pi)) for t in np.linspace(0, 1, 18)], .31, cord)
    for x in (-2.4, 0, 2.4):
        stroke([(x - .6, 3.45, .48), (x, 2.15, .48), (x + .55, 3.45, .48)], .23, ink)
    for y, w in ((.8, 3.3), (-.12, 2.5), (-.98, 3)):
        stroke([(-w, y, .46), (w, y, .46)], .12, rim)
    plate(.12, -3.72, 3.58, 1.41, .42, .16, ink)
    for x in (-1.88, 0, 1.88):
        stroke([(x + .78*math.cos(tau*i/20), -3.72 + .82*math.sin(tau*i/20), .61)
                for i in range(21)], .22, foil)
    return P

def ticket():
    P = Piece("Casino_Ticket", 22); br = plain(P, "ticket_brown", (113, 71, 20), .85, 0, .12, 861); dk = plain(P, "ticket_dark", (92, 58, 16), .85, 0, .10, 862); pe = plain(P, "ticket_pearl", (158, 190, 184), .22, .2, 0, 863); vi = plain(P, "ticket_violet", (56, 26, 96), .5, 0, .03, 864); rd = plain(P, "ticket_red", (232, 42, 22), .5, 0, .04, 865)
    T = Matrix.Translation((0, 1.0, 8.0)) @ Rx(67) @ Rz(-26); W, H = 7.7, 5.65
    pts = [(-W, -H + 1), (-W + 1, -H), (W - 1, -H), (W, -H + 1), (W, -1.3), (W - 1.3, 0), (W, 1.3), (W, H - 1), (W - 1, H), (-W + 1, H), (-W, H - 1), (-W, 1.3), (-W + 1.3, 0), (-W, -1.3)]; slab(P, pts, -.45, .45, br, T)
    q = [(x * .86, y * .78) for x, y in ((-W, -H), (W, -H), (W, H), (-W, H), (-W, -H))]; P.tube([T @ V3((x, y, .45)) for x, y in q], .22, dk, 6)
    P.tube([T @ V3((x, y, -.46)) for x, y in q], .15, dk, 8)
    for x in (-2.2, 2.2):
        P.tube([T @ V3((x+a, b, -.5)) for a, b in ((0, 2.4), (1.75, 0), (0, -2.4), (-1.75, 0))], .18, dk, 8, closed=True)
    # A domed pearl with a closed bezel. The base sits inside the card.
    def profile(r, z, mat):
        P.tube([T @ V3((-3.25, .48, h)) for h in z], r, mat, 36)
    profile([2.92, 2.98, 2.66], [.38, .68, 1.00], vi)
    profile([2.45, 2.34, 1.94, 1.46, .85, .3], [.95, 1.46, 1.94, 2.25, 2.48, 2.56], pe)
    for x in (1.0, 3.35):
        slab(P, [(x - 1.15, -3.75), (x - 1.15, -1.15), (x + 1.15, -1.15), (x + 1.15, -2.1),
                 (x - .2, -2.1), (x - .2, -3.75)][::-1], .42, .8, rd, T)
    for y in (1.4, 2.6): P.tube([T @ V3((.7, y, .5)), T @ V3((5.5, y, .5))], .22, dk, 6)
    return P
# ---- the three wares that are other things in the Japanese version (user 2026-12-27: 'nimm die Items aus der japanischen Version'; landstalker/docs/TEXT_LAYER.md section 9).  The pictures there show a pin-up and a bunny girl: here a plain cover with a heart, a rabbit and an unworn satin suit
def pinkbook():
    P = Piece("Pink_Book", 36); pk = plain(P, "pink_cover", (238, 112, 150), .42, 0, .05, 871); dp = plain(P, "pink_deep", (206, 40, 84), .42, 0, .05, 872); pg = plain(P, "pink_pages", (236, 230, 216), .92, 0, .05, 873); ln = plain(P, "pink_page_line", (176, 168, 156), .95, 0, .04, 874); wh = plain(P, "pink_white", (250, 244, 240), .5, 0, .03, 875)
    T = Matrix.Translation((0, 0, .2)) @ Rz(-24) @ Rx(-7); W, D, H = 6.4, 2.6, 16.5
    P.box(-W + .3, W - .4, -D + .5, D - .5, .4, H - .4, .1, pg, "z", 16, M=T)
    [P.box(W - .42, W - .32, y, y + .14, .7, H - .7, .02, ln, "z", 16, M=T) for y in np.arange(-D + .8, D - .7, .55)]; [P.box(-W + .6, W - .7, y, y + .14, H - .42, H - .32, .02, ln, "x", 16, M=T) for y in np.arange(-D + .8, D - .7, .55)]
    for y in (-D, D - .5): P.box(-W, W, y, y + .5, 0, H, .2, pk, "z", 16, M=T)
    P.box(-W - .35, -W + .5, -D, D, 0, H, .35, dp, "z", 16, M=T); P.box(-W + .6, W - .25, -D - .1, -D + .1, H - 3.6, H - .8, .05, wh, "x", 16, M=T); [P.box(x, x + 1.1, -D - .2, -D, H - 2.9, H - 1.5, .05, dp, "x", 16, M=T) for x in (-4.6, -2.8, -1.0, .8, 2.6)]
    hp = [(3.55 * math.sin(t) ** 3, .222 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in [tau * i / 48 for i in range(48)]][::-1]
    M = T @ Matrix.Translation((.2, -D - .02, 6.6)) @ Rx(90); slab(P, hp, 0, .4, wh, M); slab(P, [(x * .8, y * .8) for x, y in hp], .4, .65, dp, M)
    return P
def rabbit():
    P = Piece("Bunny_Chan", 48); fu = plain(P, "bunny_fur", (244, 240, 232), .62, 0, .05, 881); pk = plain(P, "bunny_pink", (240, 160, 170), .6, 0, .04, 882); bk = plain(P, "bunny_black", (34, 32, 42), .35, 0, .05, 883); rd = plain(P, "bunny_red", (214, 36, 34), .35, 0, .04, 884); si = plain(P, "bunny_silver", (196, 202, 210), .22, .6, .02, 885); gd = plain(P, "bunny_gold", (222, 166, 48), .3, .5, .03, 886); gl = plain(P, "bunny_juice", (250, 150, 40), .12, 0, 0, 887)
    P.lathe((0, 0, 0), [(.05, 0), (5.2, 0), (5.5, .5), (5.2, 1.2), (4.4, 1.6), (.05, 1.6)], gd, 40); [P.blob((x, -1.0, 2.4), 1.5, fu, (.95, 1.6, .65), 18, 12) for x in (-1.6, 1.6)]
    P.lathe((0, 0, 1.9), [(.05, 0), (2.4, .1), (3.3, 1.5), (3.4, 3.2), (2.7, 5.4), (1.9, 7.0), (.05, 7.3)], fu, 32); P.lathe((0, 0, 1.9), [(3.42, 2.6), (3.52, 3.2), (2.86, 5.4), (2.08, 6.9)], bk, 32); [P.blob((0, -2.95 + .28 * i, 5.4 + 1.05 * i), .32, gd, (1, .7, 1), 10, 8) for i in range(3)]
    P.blob((0, 3.2, 4.0), 1.25, fu, (1, 1, 1), 14, 10); P.blob((0, -.2, 11.9), 3.5, fu, (1.05, .95, .95), 28, 20); [P.blob((x, -3.0, 11.0), 1.35, fu, (1, .8, .8), 16, 10) for x in (-.85, .85)]; P.blob((0, -4.0, 11.7), .5, pk, (1.2, .7, .8), 12, 8)
    for x in (-1.5, 1.5): P.blob((x, -3.15, 12.7), .62, bk, (.8, .5, 1.2), 14, 10); P.blob((x + .16, -3.45, 13.0), .18, fu, (1, .6, 1), 8, 6)
    for sg in (-1, 1):
        q = [V3((sg * (1.3 + .9 * t + .5 * t * t), .1 + .5 * t, 14.6 + 6.4 * t)) for t in np.linspace(0, 1, 9)]; r = [.95 * math.sin(math.pi * (.18 + .76 * i / 8)) + .22 for i in range(9)]; P.tube(q, r, fu, 14); P.blob(q[-1], r[-1], fu, (1, 1, 1), 12, 8); P.tube([a + V3((0, -.62, 0)) for a in q[1:-1]], [v * .55 for v in r[1:-1]], pk, 10)
        P.blob((sg * .95, -2.5, 8.6), .85, rd, (1.15, .55, .8), 14, 10)
    P.blob((0, -2.7, 8.6), .45, rd, (1, 1, 1), 10, 8); P.tube([V3((-2.0, -.3, 7.8)), V3((-3.8, -1.0, 7.6)), V3((-5.0, -1.8, 9.2)), V3((-5.3, -2.0, 10.6))], [.85, .8, .75, .8], fu, 12); P.tube([V3((2.0, -.3, 7.8)), V3((3.6, -.6, 6.4)), V3((3.4, -1.8, 5.2))], [.85, .8, .85], fu, 12)
    P.lathe((-5.3, -2.0, 11.2), [(.05, 0), (2.6, 0), (3.1, .45), (2.9, .5), (2.5, .2), (.05, .2)], si, 32); P.lathe((-5.3, -2.0, 11.4), [(.05, 0), (.9, 0), (.16, .2), (.16, 1.2), (.9, 1.9), (1.15, 3.2), (1.05, 3.2), (.8, 2.0)], si, 20); P.lathe((-5.3, -2.0, 13.3), [(.05, 0), (.8, 0), (.98, .9), (.05, .9)], gl, 20)
    return P
def bunnysuit():
    """Japanese item 54. An empty satin suit, with its ear band propped up on the left."""
    from math import sin, cos, pi
    P = Piece("Bunny_Suit", 54)
    # A painted satin sheen that holds up at icon size, even between the two menu lights.
    v, u = np.mgrid[0:1:192j, -pi:pi:256j]
    a = abs(u)
    def gleam(x, y, w, h, slope=0):
        return np.exp(-((a - x - slope * (v-y)) / w)**2 - ((v-y) / h)**2)
    light = (.48 * gleam(.88, .43, .22, .39, .55) + .62 * gleam(.60, .914, .36, .116, -.9)
             + .24 * gleam(1.42, .69, .21, .27) + .42 * gleam(2.27, .32, .39, .37, -.5))
    shine = gleam(.59, .93, .275, .07, -1.6) + .37 * gleam(.94, .46, .065, .24, .69)
    dye = [31, 16, 54] + light[:,:,None] * [73, 88, 106] + shine[:,:,None] * [115, 135, 117]
    silk = P.custom(G.material("suit_ink", dye, .31, .18, double=True))
    edge = plain(P, "suit_binding", (84, 66, 115), .32, .12, .03, 892)
    wh = plain(P, "suit_ivory", (246, 241, 238), .72, 0, .04, 893)
    pink = plain(P, "suit_lining", (209, 182, 191), .56, 0, .03, 894)
    T = Rz(-13)
    turn = Rz(-55)
    def pt(x, y, z):
        return V3((3.75, .28, 0)) + turn @ V3((x, y, z))
    # Front and back joined at the sides and by a narrow gusset. Twin scallops at the
    # neckline, a low back and sweeping open leg holes edged with rolled binding.
    n = 16
    panels = []
    for side in (-1, 1):
        front = side < 0
        rows = []
        for i in range(-n, n+1):
            t = i*pi/(2*n)
            x, d = sin(t), cos(t)
            q = i/n
            cup = max(0, sin(abs(t)*2))**.81
            profile = [
                (1.00*q, 0, .105), (1.10*q, .97, .33), (1.45*q, 1.60, 1.02),
                (2.18*q, 2.1, 2.12), (2.99*q, 2.49, 3.47), (3.89*q, 2.52, 4.93),
                (4.22*x, 2.39*d, 5.95), (3.98*x, 2.20*d, 6.75), (3.37*x, 1.94*d, 7.72),
                (3.24*x, 1.87*d, 8.82), (3.43*x, 1.99*d, 9.91), (3.73*x, 2.18*d, 10.83),
                (4.03*x, 2.24*d+.36*cup, 11.46), (4.21*x, 2.38*d+.92*cup, 12.22+.25*cup),
                (4.31*x, 2.34*d+1.16*cup, 12.78+.78*cup),
                (4.28*x, 2.21*d+.99*cup, 13.04+1.38*cup),
                (4.13*x, 2.07*d+.68*cup, 13.21+1.79*cup)]
            col = []
            for j, (xx, yy, z) in enumerate(profile):
                if 0 < j < 6:
                    # Rounded front and a wider seat. Lift the outer hem up to the hip.
                    k = j/6
                    f = k**2.5 if front else k
                    xx = xx*(1-f) + 4.22*x*f
                    yy *= 1 - k**1.56 * (1-d)
                    z += (5.95-z) * (.86 if front else .76) * k * x*x
                    if not front: yy *= 1+.08*sin(pi*k)
                if j >= 12 and not front:
                    f = (j-11)/5
                    yy = (2.18-.26*f)*d
                    z = 10.83 + f*(2.38-1.42*d)
                col.append(pt(xx, side*yy, z))
            rows.append(col)
        rows = [list(r) for r in zip(*rows)]
        for start in (0, n):
            uv = [[(.5+(i/n-1)*.25 if front else (.25 if start==0 else 1.25)-i/(4*n), j/16)
                   for i in range(start, start+n+1)] for j in range(17)]
            P.grid([r[start:start+n+1] for r in rows], uv, silk, flip=not front)
        panels.append(rows)
    F, B = panels
    P.tube(F[-1] + B[-1][-2:0:-1], .113, edge, 6, closed=True)
    for i in (0,-1):
        P.tube([r[i] for r in F[:7]] + [r[i] for r in B[5:0:-1]], .105, edge, 6, closed=True)
    for k in (-1, 1):
        P.tube([F[j][n+k*i] for j,i in ((1,12),(2,11),(3,10),(4,9),(5,8),(6,7),(7,7),(8,7),(9,7),(10,7),(11,7),(12,7))],
               [.015,.027,.039,.045,.045,.045,.045,.045,.045,.04,.03,.01], edge, 5)
    # Pom at the right hip.
    c = pt(2.84, 1.79, 6.97)
    P.blob(c, 1.58, wh, (1.02,1,1.04), 16, 11, .13)
    for i in range(9):
        t = i*tau/9
        P.blob(c + turn @ V3((1.22*sin(t), .61*cos(t*3), 1.22*cos(t))), .56, wh, n=6, m=4, lump=.15)
    # Ivory band with two bent fabric ears. Inner panels share the rim vertices.
    def band(t):
        return T @ V3((-3.65 + 2.15*sin(t), -1.98+.32*cos(t), .78+3.26*cos(t)))
    P.tube([band(t) for t in np.linspace(-1.73, 1.73, 21)], .26, wh, 9)
    for root, tilt, length in ((-.81, 1.53, 5.29), (.10, .60, 7.96)):
        base = band(root)
        rows = []
        for t, w in ((0,.22),(.12,.43),(.32,.68),(.52,.89),(.69,1),(.82,.94),(.92,.72),(.975,.43),(1,.11)):
            a = tilt + .34*t
            mid = base + T @ V3((-length*t*sin(tilt+.17*t), .77*sin(pi*t)-.46*t, length*t*cos(tilt+.17*t)))
            cross = []
            for i in range(13):
                h = (i%12)*pi/6
                x = w*cos(h)
                y = .37*w*sin(h)
                if i == 9: y += .22*w
                cross.append(mid + T @ V3((cos(a)*x, y, sin(a)*x)))
            rows.append(cross)
        for i in range(12):
            P.grid([r[i:i+2] for r in rows], [[(i/12,j/8),((i+1)/12,j/8)] for j in range(9)], pink if 8<=i<10 else wh)
        for r in (rows[0][-2::-1], rows[-1][:-1]):
            P.face(r, [(0,0)]*12, wh)
    return P

def passage():
    """the way behind the north wall of 666 (map: cells 37 x 28 .. 39 at height 4, the branch 30 .. 36 x 31 with a step down in each cell to the chest 191): floor, steps, walls seen only from inside, so no wall stands before him.  Origin = 592, 640 on the floor of the hall."""
    sys.path.insert(0, HERE); from town_rooms import ground, plaster
    P = Piece("Hen_Passage", 191); fl, wa, ed = ground(P, "slate"), plaster(P, "cas_plaster_low", (104, 104, 110), 192), plain(P, "cas_block_2", (150, 150, 152), .8, 0, .08, 903); T = 80.0
    def flat(x0, x1, y0, y1, z): P.face([V3((x0, -y1, z)), V3((x1, -y1, z)), V3((x1, -y0, z)), V3((x0, -y0, z))], [(x0 / 64, -y1 / 64), (x1 / 64, -y1 / 64), (x1 / 64, -y0 / 64), (x0 / 64, -y0 / 64)], fl)
    def wall(a, b, z0, z1, s=wa):      # a -> b with the inside on the left (y of the room, south)
        A, B = V3((a[0], -a[1], 0)), V3((b[0], -b[1], 0)); L = (B - A).length; n = max(1, round(L / 16)); q = [A.lerp(B, i / n) for i in range(n + 1)]
        P.grid([[p + V3((0, 0, z)) for p in q] for z in np.linspace(z0, z1, max(2, round((z1 - z0) / 16) + 1))], [[(L * i / n / 32, z / 32) for i in range(n + 1)] for z in np.linspace(z0, z1, max(2, round((z1 - z0) / 16) + 1))], s, True)
    for k in range(12): flat(0, 16, -16 * k - 16, -16 * k, 32)
    Z = [32, 16, 0, -16, -32, -32, -32]      # cells 36 .. 30
    for k, z in enumerate(Z):
        x = -16 * k; flat(x - 16, x, -144, -128, z); up = 32 if k == 0 else Z[k - 1]
        if up > z: P.box(x - 1.0, x + 1.2, 128.2, 143.8, z, up + .3, .35, ed, "y", 32)
        wall((x, -144), (x - 16, -144), z, T); wall((x - 16, -128), (x, -128), z, T)
    wall((-112, -144), (-112, -128), -32, T); wall((16, 0), (16, -192), 32, T); wall((16, -192), (0, -192), 32, T); wall((0, -192), (0, -144), 32, T); wall((0, -128), (0, 0), 32, 44); P.box(-1.6, .4, .2, 127.8, 43, 45, .4, ed, "y", 32)      # low: he is seen over it down at the chest
    wall((16, .4), (0, .4), -.2, 32); P.box(-.4, 16.4, -1.0, 1.2, 30.4, 32.3, .5, ed, "x", 32); return P      # below the sill was a black hole
L = dict(Hen_Passage=passage, Pink_Book=pinkbook, Bunny_Chan=rabbit, Bunny_Suit=bunnysuit, Buyer_Card=medal, Anti_Paralyze=pot, Spell_Book=book, Death_Statue=idol, Oracle_Stone=egg, Short_Cake=cake, Casino_Ticket=ticket, Pawn_Ticket=pawn)
for n, f in L.items():
    if ONLY and n not in ONLY.split(","): continue
    P = f()
    if n in ("Pawn_Ticket", "Casino_Ticket"):
        floor = min(v[2] for v in P.v)
        P.v = [(x, y, z - floor) for x, y, z in P.v]
    o = P.build(38); G.export(o, P.name); objs.append(o)
G.group_sheet(objs, "klein" if not ONLY else "probe", float(os.environ.get("WIDE", "150")), (1800, 700), ((0, 30),), samples=16, gap=6, rows=1)
