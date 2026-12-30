"""THE DOORS OF THE HOUSES OF KAZALT (737 > 740 .. 747), folder kazalt_door/.   python3 remake/tools/build_asset.py kazalt_door
After the drawing (13 px wide, 45 high): a battered plate of grey green metal with a round top, its outer edge rubbed bright, an oval spy hole with a thick lip, a seam under it, a small ring as a handle on one side, a darker
scratched kick plate at the foot.  User 2026-12-30: 'im Original eine abgeschrammte Metalltuer'.  Origin = middle of the threshold, FRONT to -y.  Door_Kazalt_N has its handle on the right, Door_Kazalt_W on the left, as drawn."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import bpy
import numpy as np
from mathutils import Vector as V3
from mathutils.geometry import tessellate_polygon
import gameprop as G
from gameprop import Paint, Prop, material
G.start(); G.SMALL = True
W, H = 6.7, 45.0; HOLE = (0.0, 34.2, 1.55, 2.7); SEAM = 28.6; KICK = 8.2
def arch(d=0.0, n=18):      # outline, d further in, against the clock from the lower right
    w = W - d; foot = H - W * 1.12; return [(w, d * .6)] + [(w, d * .6 + (foot - d * .6) * k / 6) for k in range(1, 6)] + [(w * math.cos(math.pi * k / n), foot + (W * 1.12 - d) * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(-w, d * .6 + (foot - d * .6) * k / 6) for k in range(5, 0, -1)] + [(-w, d * .6)]
def oval(k=1.0, add=0.0, n=28): return [(HOLE[0] + (HOLE[2] * k + add) * math.cos(math.tau * i / n), HOLE[1] + (HOLE[3] * k + add) * math.sin(math.tau * i / n)) for i in range(n)]
def picture(name, side):      # side = +1: handle and bright edge on the right
    w, h = 16.0, 48.0; P = Paint(w, h, (140, 160, 150), 24, .09, 5); r = np.random.default_rng(12); X = lambda x: x * side + w / 2; Z = lambda z: z + 1.5
    for s, k in ((5.0, .20), (2.2, .16), (.9, .10)):      # stains and patina
        P.c *= (1 + k * P.noise(s))[..., None]
    t = np.clip((P.noise(3.4) + .7 * P.noise(1.3) - .35) * 1.6, 0, 1)[..., None]; P.c = P.c * (1 - .55 * t) + np.array((70, 82, 82)) * .55 * t
    t = np.clip((P.noise(4.2) + .5 * P.noise(1.1) - .55) * 1.8, 0, 1)[..., None]; P.c = P.c * (1 - .5 * t) + np.array((118, 160, 134)) * .5 * t
    P.H += .55 * P.noise(5.0) + .22 * P.noise(1.8)      # dents
    out = P.poly([(X(x), Z(z)) for x, z in arch()]); edge = -out + .30 * P.noise(1.1) + .22 * P.noise(.45)      # the rubbed edge: strong on the outer side and over the round top
    lit = np.clip(((P.x - w / 2) * side + 3.0) / 7.0, .12, 1); m = np.clip((.62 * lit + .06 - edge) / .40, 0, 1)[..., None] * .92; P.c = P.c * (1 - m) + np.array((222, 226, 222)) * m
    # the seam under the spy hole: a dark gap, the edge of the lower plate bright
    P.fill(P.line([(X(-W), Z(SEAM)), (X(-1.6), Z(SEAM - .15)), (X(1.0), Z(SEAM + .1)), (X(W), Z(SEAM))], .34), (24, 30, 30), .10, .95, -1.2); P.fill(P.line([(X(1.2), Z(SEAM - .55)), (X(W - .8), Z(SEAM - .5))], .30), (206, 212, 206), .16, .8, .3); P.fill(P.line([(X(-W + 1), Z(SEAM - .55)), (X(-2.8), Z(SEAM - .5))], .22), (176, 186, 176), .16, .6, .2)
    # the kick plate: darker, its upper edge in two low humps
    top = [(-W - 1, 6.2), (-4.4, 7.7), (-2.2, 8.0), (-.2, 7.0), (1.6, 6.7), (3.6, 8.2), (5.2, 7.9), (W + 1, 6.4)]; top = [(p.x, p.y) for p in G.smooth_path([(x, z, 0) for x, z in top], 4)]; kick = P.poly([(X(x), Z(z)) for x, z in top] + [(X(W + 1), -1), (X(-W - 1), -1)])
    m = (np.clip(.5 - kick / .3, 0, 1) * .62)[..., None]; P.c = P.c * (1 - m) + np.array((70, 76, 74)) * (1 + .25 * P.noise(1.0))[..., None] * m; P.H += np.clip(.5 - kick / .3, 0, 1) * .8
    P.fill(P.line([(X(x), Z(z + .35)) for x, z in top], .30), (22, 26, 26), .12, .85, -.8); P.fill(P.line([(X(x), Z(z - .12)) for x, z in top[4:13]], .26), (220, 226, 222), .12, .8, .3); P.fill(P.line([(X(x), Z(z - .12)) for x, z in top[17:25]], .22), (196, 204, 198), .12, .75, .3)
    # scratches: long shallow ones across, short deep ones low down where feet and carts hit it, a few scuffs
    def scratch(x, z, l, a, c, op, wd):
        n = 5; q = [(X(x + l * (i / n - .5) * math.cos(a) + r.normal(0, .06)), Z(z + l * (i / n - .5) * math.sin(a) + r.normal(0, .06))) for i in range(n + 1)]; P.fill(P.line(q, wd), c, .05, op, -.5); P.fill(P.line([(u + .07 * side, v - .09) for u, v in q], wd * .7), (40, 46, 44), .05, op * .6)
    for i in range(70):
        low = r.random() < .6; z = r.uniform(1, 13) if low else r.uniform(13, 42); a = r.normal(.25 if low else -1.1, .5); scratch(r.uniform(-5.6, 5.6), z, r.uniform(1.0, 5.5 if low else 7.0), a, (236, 242, 238), r.uniform(.6, 1.0), r.uniform(.10, .24))
    for x, z, l in ((.6, 11.2, 3.2), (-1.4, 11.8, 1.8), (2.6, 17.0, 2.2), (-3.2, 24.6, 1.6)): P.fill(P.line([(X(x - l / 2), Z(z)), (X(x + l / 2), Z(z + .25))], .18), (212, 218, 214), .22, .5, -.2)
    for i in range(60): P.fill(P.disc(X(r.uniform(-6, 6)), Z(r.uniform(.5, 43)), r.uniform(.07, .26)), (44, 50, 48) if i % 3 else (206, 212, 206), .06, .8, -.6)      # pits
    # soot round spy hole and handle
    d = np.hypot((P.x - X(0)) / 2.6, (P.y - Z(HOLE[1])) / 3.9); P.c *= (1 - .45 * np.clip(1.25 - d, 0, 1))[..., None]; d = np.hypot(P.x - X(3.3), (P.y - Z(22.0)) / 1.3); P.c *= (1 - .35 * np.clip(1 - d / 2.8, 0, 1))[..., None]
    P.c *= (1 - .30 * np.clip(1 - (P.y - 1.5) / 5, 0, 1))[..., None]
    return material(name, np.clip(P.c, 0, 255), .33, .50, P.H * 2.2), (w, h)
def door(name, side):
    mat, (w, h) = picture(name.lower(), side); steel = material(name.lower() + "_steel", Paint(4, 4, (88, 98, 96), 32, .14, 8).c, .30, .6); dark = material(name.lower() + "_dark", Paint(1, 1, (9, 11, 12), 16, .02, 9).c, .9, 0)
    P = Prop(name, [mat, steel, dark]); uv = lambda p: ((p[0] + w / 2) / w, (p[1] + 1.5) / h)
    rings = [(0.0, .9), (0.0, -1.5), (.22, -1.95), (.62, -2.12), (1.15, -2.05), (1.5, -1.72)]; R = [[V3((x, y, z)) for x, z in arch(d)] for d, y in rings]      # edge: a rolled rim round the sunken plate
    P.grid([r[::-1] for r in R], [[uv((p.x, p.z)) for p in r[::-1]] for r in R], 0, True); flat = R[-1]; ring = [V3((x, -1.72, z)) for x, z in oval(1, .72)]
    loop = [flat, ring]; pts = flat + ring
    for t in tessellate_polygon(loop):
        q = [pts[i] for i in t]; n = (q[1] - q[0]).cross(q[2] - q[0]); q = q if n.y < 0 else q[::-1]; P.face(q, [uv((p.x, p.z)) for p in q], 0)
    lip = [(.72, -1.72), (.66, -2.15), (.4, -2.4), (.12, -2.35), (0, -1.9), (0, -.6)]; L = [[V3((x, y, z)) for x, z in oval(1, a) + [oval(1, a)[0]]] for a, y in lip]; P.grid(L, [[(i / 7, k / 3) for i in range(len(l))] for k, l in enumerate(L)], 1, False)      # thick lip of the spy hole
    c = [V3((x, -.6, z)) for x, z in oval()]; P.face(c, [(.5, .5)] * len(c), 2)
    hx = 3.3 * side      # the ring: a boss, a staple, the ring hanging a little askew
    def blob(o, r, sq=.6): rows = [[V3((o[0] + r * math.sin(b) * math.cos(a), o[1] - r * sq * math.cos(b), o[2] + r * math.sin(b) * math.sin(a))) for a in [math.tau * i / 12 for i in range(13)]] for b in [math.pi / 2 * k / 4 for k in range(4, -1, -1)]]; P.grid(rows, [[(i / 6, k / 4) for i in range(13)] for k in range(5)], 1)
    blob((hx, -1.72, 24.0), 1.05, .8); P.tube([(hx + 1.75 * math.sin(a), -2.75 - .25 * math.cos(a) , 22.55 + 1.75 * math.cos(a)) for a in [math.tau * i / 20 for i in range(20)]], .36, 1, 8, True)
    for x in (-5.0, 5.0): blob((x, -1.72, 30.6), .48); blob((x, -1.72, 26.6), .48); blob((x, -1.72, 3.2), .55)
    o = P.build(50); G.export(o, name); return o
a = door("Door_Kazalt_N", 1); b = door("Door_Kazalt_W", -1)
G.group_sheet([a, b], "tueren", 46, (900, 1200), ((0, 8), (-35, 24)), 32, 6, (.16, .13, .06))
