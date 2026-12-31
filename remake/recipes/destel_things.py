"""DESTEL, the village of the dwarves (room 726, 2026-12-26): log houses, flower beds, the sealed well, posts of the stairs.   python3 remake/tools/build_asset.py destel_things [ONLY=House_Destel_B WIDE=160]
Measured numbers = the light shapes of the same houses (recipes/proxy_houses_726.py): footprints, doors, arched windows, posts, roof windows, eave 50, top 77 .. 84.  Style of the drawing: mossy green logs, thick golden corner posts,
orange thatch without sticks, door frames of stacked stubs, a row of short stones at the foot.  Origin = middle of the footprint on the ground; Blender x = game x, y = minus game y.  The two sides the drawing never shows get windows of the same kind (ours)."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import gameprop as G
from gameprop import Paint, material
from homeprops import Piece, tau
from joinery import plain, own
from groundkit import tilenoise
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; objs = []; V3 = Vector; ONLY = os.environ.get("ONLY", "")
def logs(P): return own(P, "destel_log", lambda: G.wood("destel_log", (112, 130, 62), 4, 71, 512, 0.85, 1.5))
def gold(P): return own(P, "destel_post", lambda: G.wood("destel_post", (206, 146, 50), 4, 72, 256, 0.8, 1.3))
def stub(P): return own(P, "destel_stub", lambda: G.wood("destel_stub", (190, 126, 44), 4, 73, 256, 0.82, 1.1))
def dark(P): return plain(P, "destel_dark", (16, 12, 9), 0.98, 0, 0.05, 74)
def foot(P): return plain(P, "destel_foot", (176, 124, 52), 0.9, 0, 0.16, 75)
def thatch(P):
    def make():
        n = 512; r = np.random.default_rng(76); a = np.ones((n, n, 3)) * np.array([150., 66., 22.]); y0 = np.arange(n)
        for k in range(2600):          # strands run down the roof (v)
            px, py = r.uniform(0, n, 2); L = r.uniform(60, 200); w = r.uniform(1.0, 2.4); lean = r.normal(0, .09); t = np.arange(-L / 2, L / 2); c = np.array([[222., 116., 44.], [198., 92., 32.], [236., 160., 96.], [176., 78., 28.]][r.integers(0, 4)]) * r.uniform(.85, 1.12)
            for q in np.arange(-w, w, .7): ix = (px + t * lean + q).astype(int) % n; iy = (py + t).astype(int) % n; a[iy, ix] = c * (1 - .30 * (q / w) ** 2 - (.22 if q > w * .4 else 0))
        return material("destel_thatch", a, 0.92)
    return own(P, "destel_thatch", make)
WIN = (15.0, 42.0)
class House:
    """one house of the table; pos(side, a, out, z): a = along the wall (game x for N / S, y for E / W), out = in front of it"""
    def __init__(s, name, h):
        s.P = Piece(name, 5); s.h = h; x0, x1, y0, y1 = h["planes"]; s.c = ((x0 + x1) / 2, (y0 + y1) / 2); s.r = (x0, x1, y0, y1)
    def pos(s, side, a, out, z):
        x0, x1, y0, y1 = s.r; x, y = {"S": (a, y1 + out), "N": (a, y0 - out), "E": (x1 + out, a), "W": (x0 - out, a)}[side]; return V3((x - s.c[0], s.c[1] - y, z))
    def span(s, side): x0, x1, y0, y1 = s.r; return (x0, x1) if side in "NS" else (y0, y1)
    def box(s, side, a0, a1, o0, o1, z0, z1, slot, r=0.5, grain="z"):
        p, q = s.pos(side, a0, o0, z0), s.pos(side, a1, o1, z1); s.P.box(min(p.x, q.x), max(p.x, q.x), min(p.y, q.y), max(p.y, q.y), z0, z1, r, slot, grain, 32, off=(a0 * .07 % 1, z0 * .03))
    def walls(s, ze=50):
        P = s.P; g = logs(P); gp = gold(P); st = stub(P); dk = dark(P); ft = foot(P); doors = s.h.get("doors", []); opens = [(d, a, b, 0.0, t) for d, a, b, t in doors] + [(d, a, b, WIN[0], WIN[1]) for d, a, b in s.h.get("wins", [])] + [(d, a, b, z0, z1) for d, a, b, z0, z1 in s.h.get("shutters", [])]
        for side in "NESW":
            a0, a1 = s.span(side); mine = [o for o in opens if o[0] == side]
            for k in range(7):
                z = 3.6 + 7.4 * k; cut = sorted((a, b) for _, a, b, z0, z1 in mine if z0 - 3 < z < z1 + 1); at = a0 + 3; pieces = []
                for a, b in cut:
                    if a > at + 1: pieces.append((at, a))
                    at = max(at, b)
                if at < a1 - 3: pieces.append((at, a1 - 3))
                for a, b in pieces: P.tube([s.pos(side, a, -3.9, z), s.pos(side, (a + b) / 2, -3.9 + .25 * math.sin(k * 2.1), z), s.pos(side, b, -3.9, z)], 4.0, g, 10, vlen=40, caps=False)
            inner = [s.pos(side, a0, -6.5, 0), s.pos(side, a1, -6.5, 0), s.pos(side, a1, -6.5, ze), s.pos(side, a0, -6.5, ze)]
            P.face(inner if side in "SE" and side == "S" or side == "W" else inner[::-1], [(0, 0), (1, 0), (1, 1), (0, 1)], dk); P.face(inner[::-1] if side == "S" or side == "W" else inner, [(0, 0), (1, 0), (1, 1), (0, 1)], dk)      # dark behind every opening, seen from both sides
            a = a0 + 6                          # the row of short stubs at the foot
            i = 0
            while a < a1 - 6:
                w = 4.4 + 1.1 * math.sin(i * 2.3 + a0); 
                if not any(d == side and a + w > p - 7 and a < q + 7 for d, p, q, _ in doors): s.box(side, a, a + w - .5, -1.0, 1.6, -.5, 4.6 + .7 * math.sin(i * 1.7), ft, .9)
                a += w; i += 1
        x0, x1, y0, y1 = s.r
        for x in (x0 + 3.6, x1 - 3.6):
            for y in (y0 + 3.6, y1 - 3.6): c = (x - s.c[0], s.c[1] - y); P.lathe((c[0], c[1], 0), [(5.4, -1), (5.2, 6), (4.9, 26), (4.8, ze + 1)], gp, 16)
        for side, L in s.h.get("posts", {}).items():
            for a in L: q = s.pos(side, a, -1.4, 0); P.lathe((q.x, q.y, 0), [(3.1, -1), (2.9, 20), (2.8, ze + 1)], gp, 12)
        for side, a, b, t in doors:              # jambs and lintel of stacked stubs, a worn sill
            for q in (a - 3.6, b + 3.6):
                z = -.4
                for k in range(6): hh = t / 6 + .15; w = 3.6 + .5 * math.sin(k * 2.7 + q); s.box(side, q - w, q + w, -5, 1.3 + .3 * math.sin(k * 1.9), z, z + hh - .35, st, 1.0, "x" if side in "NS" else "y"); z += hh
            s.box(side, a - 7.4, b + 7.4, -5, 1.9, t + .2, t + 5.6, gp, 1.3, "x" if side in "NS" else "y"); s.box(side, a, b, -4, 2.6, -1.2, .6, ft, .5)
        for side, a, b in s.h.get("wins", []): s.window(side, a, b, st, gp, dk)
        for side, a, b, z0, z1 in s.h.get("shutters", []):      # a flap of planks, propped open
            n = 4; w = (b - a) / n
            for k in range(n):
                p = [s.pos(side, a + w * (k + d) + (.15 if d == 0 else -.15), o, z) for d, o, z in ((0, 9.5, z0 + 3), (1, 9.5, z0 + 3), (1, 1.2, z1 + 2), (0, 1.2, z1 + 2))]; q = [v + V3((0, 0, 1.1)) for v in p]; uv = [(k * .25, 0), (k * .25 + .22, 0), (k * .25 + .22, .7), (k * .25, .7)]; f = side in "SE" 
                P.face(q, uv, st); P.face(q[::-1], uv, st); P.face(p[::-1], uv, st); P.face(p, uv, st); P.face([p[0], p[1], q[1], q[0]], uv, gp); P.face([p[0], p[1], q[1], q[0]][::-1], uv, gp)
            s.box(side, a - 2.2, a, -4, 1.0, z0 - 1, z1 + 2, st, .4); s.box(side, b, b + 2.2, -4, 1.0, z0 - 1, z1 + 2, st, .4); s.box(side, a - 2.8, b + 2.8, -4, 1.6, z0 - 3.4, z0 - .8, st, .6, "x"); P.tube([s.pos(side, b - 1.5, 0, z0), s.pos(side, b - 1.5, 8.6, z0 + 4)], .6, gp, 6)
        for side, a, b, z0, z1, kind in s.h.get("signs", []): s.sign(side, a, b, z0, z1, kind)
    def window(s, side, a, b, st, gp, dk):
        P = s.P; m = (a + b) / 2; r = (b - a) / 2; zc = WIN[1] - r; n = 6
        for k in range(n):                       # round head of short stubs
            t0, t1 = math.pi * (k + .06) / n, math.pi * (k + .94) / n; F = [s.pos(side, m - rr * math.cos(t), o, zc + rr * math.sin(t)) for o in (2.4, -4) for rr, t in ((r - .4, t0), (r + 3.0, t0), (r + 3.0, t1), (r - .4, t1))]
            uv = [(0, 0), (.2, 0), (.2, .2), (0, .2)]
            for q in ((0, 1, 2, 3), (1, 5, 6, 2), (0, 4, 5, 1), (3, 2, 6, 7), (0, 3, 7, 4)): P.face([F[i] for i in q], uv, gp); P.face([F[i] for i in q[::-1]], uv, gp)
        for q in (a - 1.3, b + 1.3): s.box(side, q - 1.4, q + 1.4, -4, 1.6, WIN[0] + 5, zc, st, .5)
        c = s.pos(side, m, .4, WIN[0] + 4.6); o = V3((1, 0, 0)) if side in "NS" else V3((0, 1, 0)); sq = (1.15, .55, .85) if side in "NS" else (.55, 1.15, .85); P.blob(c, r + .6, st, sq, 14, 9)      # the full belly of the sill
        s.box(side, a - 2.6, b + 2.6, -4, 2.8, WIN[0] + 8.0, WIN[0] + 10.4, gp, .7, "x" if side in "NS" else "y")
    def sign(s, side, a, b, z0, z1, kind):
        P = s.P; w, h = b - a, z1 - z0
        def art():
            p = Paint(w, h, (226, 220, 200), 24, .05, 78); K = (58, 44, 34)
            if kind == "bottle": p.fill(p.disc(w * .5, h * .36, w * .24), (120, 170, 90), .1); p.fill(p.rect(w * .42, h * .5, w * .58, h * .84, .3), (120, 170, 90), .1); p.fill(p.ring(w * .5, h * .36, w * .24, .7), K, .08)
            elif kind == "ankh": p.fill(p.line([(w * .5, h * .14), (w * .5, h * .56)], 1.4), K, .08); p.fill(p.line([(w * .26, h * .5), (w * .74, h * .5)], 1.4), K, .08); p.fill(p.ring(w * .5, h * .7, w * .15, 1.2), K, .08)
            elif kind == "jug": p.fill(p.poly([(w * .3, h * .18), (w * .64, h * .18), (w * .6, h * .5), (w * .66, h * .78), (w * .28, h * .78)]), (90, 100, 150), .1); p.fill(p.ring(w * .70, h * .5, w * .13, .9), (90, 100, 150), .1)
            else: p.fill(p.line([(w * .2, h * .22), (w * .78, h * .8)], 1.4), K, .08); p.fill(p.line([(w * .8, h * .22), (w * .22, h * .8)], 1.4), K, .08); p.fill(p.disc(w * .5, h * .5, 1.6), (190, 60, 40), .1)
            return material("destel_sign_" + kind, p.c, .7)
        k = own(P, "destel_sign_" + kind, art); q = [s.pos(side, a, 1.7, z0), s.pos(side, b, 1.7, z0), s.pos(side, b, 1.7, z1), s.pos(side, a, 1.7, z1)]; uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        if side == "E": q = [s.pos(side, b, 1.7, z0), s.pos(side, a, 1.7, z0), s.pos(side, a, 1.7, z1), s.pos(side, b, 1.7, z1)]
        P.face(q, uv, k); st = stub(P)
        for x in (a - 1.2, b): s.box(side, x, x + 1.2, -.5, 2.6, z0 - 1.2, z1 + 1.2, st, .3)
        for z in (z0 - 1.2, z1): s.box(side, a, b, -.5, 2.6, z, z + 1.2, st, .3, "x")
    def roof(s, ze, zt):
        """thatch in five thick layers, soft round corners, the eave hangs 4 over the wall"""
        P = s.P; t_ = thatch(P); dk = dark(P); x0, x1, y0, y1 = s.r; W, D = (x1 - x0) / 2 + 4.2, (y1 - y0) / 2 + 4.2; hs = min(W, D); N = 5; n = 84
        def loop(inset, rc):
            w, d = max(W - inset, .05), max(D - inset, .05); rc = min(rc, w, d); pts = []; L = [(w - rc, d - rc, 0), (-(w - rc), d - rc, 1), (-(w - rc), -(d - rc), 2), (w - rc, -(d - rc), 3)]
            full = []
            for cx, cy, q in L: full += [(cx + rc * math.cos(math.pi / 2 * (q + k / 6)), cy + rc * math.sin(math.pi / 2 * (q + k / 6))) for k in range(7)]
            full.append(full[0]); ds = [0]
            for p, q in zip(full, full[1:]): ds.append(ds[-1] + math.dist(p, q))
            return [(float(np.interp(ds[-1] * k / n, ds, [p[0] for p in full])), float(np.interp(ds[-1] * k / n, ds, [p[1] for p in full]))) for k in range(n + 1)], ds[-1]
        z = lambda i: ze - 1.5 + (zt - ze + 1.5) * (1 - (1 - min(i / hs, 1)) ** 1.18)
        rows = []; uvs = []; way = 0; prev = None; base = loop(0, 7)[1]
        for k in range(N):
            for f, up in ((0.0, -1.9 if k else -2.6), (0.10, .25), (.55, .5), (1.0, .1)):
                i = hs * (k + f) / N; pts, L = loop(i, 7 * (1 - i / hs) + 1); row = []
                for j, (x, y) in enumerate(pts): wob = (.55 * math.sin(j * 2.9 + k) + .45 * math.sin(j * 5.3 + k * 2)) * (1 if f < .1 else .35); row.append(V3((x, y, z(i) + up + (wob if f < .1 else wob * .4) * (0 if j == n and False else 1))))
                row[-1] = row[0].copy(); way = i * 1.25 if prev is None else way + (hs / N * (.1 if f == .1 else .45) * 1.2 if f else .4); prev = True; rows.append(row); uvs.append([(j / n * round(base / 20), way / 20) for j in range(n + 1)])
        P.grid(rows, uvs, t_)
        rim, _ = loop(0, 7); a = [V3((x, y, z(0) - 2.4)) for x, y in rim]; b = [V3((x * (1 - 9 / W), y * (1 - 9 / D), z(0) + 1)) for x, y in rim]; P.grid([a, b], [[(j / 8, 0) for j in range(n + 1)], [(j / 8, .4) for j in range(n + 1)]], t_, True)
        if abs(W - D) > 4:                       # the ridge: bound bundles
            q = (W - hs, 0) if W > D else (0, D - hs); m = max(2, int(max(q) * 2 / 9))
            P.tube([V3((-q[0], -q[1], zt + .2)), V3((0, 0, zt + .7)), V3((q[0], q[1], zt + .2))], 1.9, t_, 10, vlen=20)
            for k in range(m + 1): u = 2 * k / m - 1; c = V3((q[0] * u, q[1] * u, zt + .2 + .5 * (1 - u * u))); d = V3((1, 0, 0)) if W > D else V3((0, 1, 0)); e = d.cross(V3((0, 0, 1))); P.tube([c + (e * math.cos(t) + V3((0, 0, 1)) * math.sin(t)) * 2.3 for t in np.linspace(0, tau, 11)[:-1]], .5, gold(P), 6, closed=True)
        for vx, vy in s.h.get("vents", []):       # little roofs over a smoke hole
            x, y = vx - s.c[0], s.c[1] - vy; i = min(W - abs(x), D - abs(y)); zz = z(i); P.blob((x, y, zz + .5), 5.0, dk, (1.0, 1.25, .8), 12, 7); P.blob((x + .6, y, zz + 4.4), 7.0, t_, (1.0, 1.35, .42), 18, 9)
    def build(s): s.walls(s.h.get("ze", 50)); s.roof(s.h.get("ze", 50), s.h["zt"]); return s.P
E_ = lambda side, *spans: [(side, a, b) for a, b in spans]
HOUSES = {
    "A": dict(planes=(355, 429, 499, 653), zt=84, doors=[("S", 383, 399, 35), ("E", 525, 542, 35)], wins=E_("E", (558, 571.5), (574, 589), (605, 619), (621, 636.5)) + E_("W", (530, 543), (566, 579), (602, 615)) + E_("N", (386, 399)), posts={"E": [592]}, vents=[(415.5, 614.5), (415.9, 567.4), (415.5, 534.5)]),
    "B": dict(planes=(483, 557, 579, 653), zt=77, doors=[("E", 605, 622, 35)], shutters=[("S", 503, 520, 20, 38)], wins=E_("N", (513, 526)) + E_("W", (610, 623))),
    "C": dict(planes=(691, 765, 707, 781), zt=77, doors=[("E", 733, 750, 35)], wins=E_("W", (738, 751)) + E_("N", (721, 734))),
    "C2": dict(planes=(691, 765, 787, 845), zt=77, doors=[("E", 797, 813, 35)], wins=E_("S", (702, 713.5), (733.5, 746)) + E_("W", (810, 823))),
    "D": dict(planes=(387, 461, 851, 925), zt=79, wins=E_("S", (398, 409.5), (429.5, 441)) + E_("W", (882, 895)) + E_("N", (418, 431))),
    "D2": dict(planes=(467, 541, 851, 925), zt=79, doors=[("E", 877, 894, 35)], wins=E_("S", (494.5, 506)) + E_("N", (498, 511)), signs=[("E", 853.5, 867, 16, 32, "bottle"), ("E", 901, 916, 16, 32, "jug")]),
    "E": dict(planes=(867, 941, 547, 685), zt=84, doors=[("S", 893, 910, 35)], wins=E_("E", (558, 569.5), (589.5, 601), (605.5, 617), (637, 648), (653, 664.5)) + E_("W", (580, 593), (610, 623), (640, 653)) + E_("N", (898, 911)), posts={"E": [575.5, 624.5]}, vents=[(927.1, 644.8), (927.7, 580.5)]),
}
def front():
    """the inn: only its south wall stands in the cliff (cells 44 .. 49 of the map): logs, stubs beside the door, a sign with crossed keys, a beam and a narrow eave of thatch above.  Origin = middle of the wall on the ground, wall plane y = 0"""
    h = dict(planes=(704, 785, 340, 400), zt=60, doors=[("S", 738, 755, 37)], signs=[("S", 712.5, 726, 16, 34.5, "bed")]); s = House("Inn_Destel", h); P = s.P; s.c = (744.5, 400); g = logs(P); gp = gold(P); st = stub(P); dk = dark(P)
    for k in range(7):
        z = 3.6 + 7.4 * k
        for a, b in ([(707, 735), (758, 782)] if z < 41 else [(707, 782)]): P.tube([s.pos("S", a, -3, z), s.pos("S", b, -3, z)], 4.0, g, 10, vlen=40)
    for a in (706.5, 782.5): q = s.pos("S", a, -1.5, 0); P.lathe((q.x, q.y, 0), [(4.6, -1), (4.4, 24), (4.2, 53)], gp, 14)
    s.box("S", 704, 785, -7, -6, 0, 52, dk, .05)
    for q in (734.4, 758.6):
        for k in range(6): w = 3.6 + .4 * math.sin(k * 2.7 + q); s.box("S", q - w, q + w, -5, 1.4, 6.2 * k - .3, 6.2 * k + 5.6, st, 1.0, "x")
    s.box("S", 730.6, 762.4, -5, 2.0, 37.4, 43, gp, 1.3, "x"); s.sign("S", 712.5, 726, 16, 34.5, "bed"); q = [s.pos("S", a, 1.2, 53.5) for a in (701, 744, 788)]; P.tube(q, 3.0, gp, 12, vlen=32)
    t_ = thatch(P); rows = []
    for o, z in ((8.5, 51.4), (8.8, 53.2), (4, 57.5), (-3, 61.5), (-8, 63)): rows.append([s.pos("S", 698 + 93 * j / 30, o, z + .5 * math.sin(j * 2.3 + o)) for j in range(31)])
    P.grid(rows, [[(j / 30 * 4.6, i * .25) for j in range(31)] for i in range(5)], t_); P.grid([[s.pos("S", 698 + 93 * j / 30, o, z) for j in range(31)] for o, z in ((8.4, 51.6), (-6, 52.5))], [[(j / 6, i * .4) for j in range(31)] for i in (0, 1)], t_, True); return P
def bed(name, w, d):
    """a field of low flowers in a border of pale leaves, w x d units"""
    P = Piece(name, 9); r = np.random.default_rng(int(w * 7 + d)); e = plain(P, "bed_earth", (92, 62, 34), 1.0, 0, .16, 81); leaf = [plain(P, "bed_leaf_%d" % i, c, .8, 0, .10, 82 + i) for i, c in enumerate(((70, 168, 96), (52, 140, 74), (116, 196, 130)))]; B = [plain(P, "bloom_%s" % n, c, .7, 0, .06, 86 + i) for i, (n, c) in enumerate((("orange", (236, 138, 40)), ("white", (238, 226, 206)), ("blue", (62, 112, 214))))]; H = plain(P, "heart_yellow", (246, 206, 74), .7, 0, .05, 90)
    P.face([V3((-w / 2 + 3, -d / 2 + 3, .5)), V3((w / 2 - 3, -d / 2 + 3, .5)), V3((w / 2 - 3, d / 2 - 3, .5)), V3((-w / 2 + 3, d / 2 - 3, .5))], [(0, 0), (w / 16, 0), (w / 16, d / 16), (0, d / 16)], e)
    def leafy(x, y, k, R, up):
        for j in range(k): a = tau * j / k + r.uniform(-.3, .3); L = R * r.uniform(.8, 1.2); c, q = math.cos(a), math.sin(a); wv = V3((-q, c, 0)) * L * .28; o = V3((x, y, .4)); m = o + V3((c * L * .5, q * L * .5, up * r.uniform(.8, 1.2))); t = o + V3((c * L, q * L, up * .55)); s = leaf[r.integers(0, 3)]; P.face([o, m - wv, t, m + wv], [(0, 0), (.4, 0), (.5, .5), (0, .4)], s); P.face([m + wv, t, m - wv, o], [(0, 0), (.4, 0), (.5, .5), (0, .4)], s)
    for a in np.arange(-w / 2 + 3, w / 2 - 2, 5.2): leafy(a, -d / 2 + 3, 8, 5.0, 5.2); leafy(a, d / 2 - 3, 8, 5.0, 5.2)
    for a in np.arange(-d / 2 + 8, d / 2 - 7, 5.2): leafy(-w / 2 + 3, a, 8, 5.0, 5.2); leafy(w / 2 - 3, a, 8, 5.0, 5.2)
    for x in np.arange(-w / 2 + 9, w / 2 - 7, 5.6):
        for y in np.arange(-d / 2 + 9, d / 2 - 7, 5.6):
            X, Y = x + r.uniform(-1.8, 1.8), y + r.uniform(-1.8, 1.8)
            if r.random() < .5: leafy(X, Y, 4, 3.6, 2.4)
            z = r.uniform(3.6, 5.6); R = r.uniform(1.7, 2.3); s = B[r.choice(3, p=(.5, .2, .3))]; tilt = V3((r.uniform(-.25, .25), r.uniform(-.25, .25), 1)).normalized(); u = tilt.orthogonal().normalized(); v = tilt.cross(u); c = V3((X, Y, z)); k = 5
            for j in range(k): a = tau * j / k; b = .52; p = [c, c + (u * math.cos(a - b) + v * math.sin(a - b)) * R * .8, c + (u * math.cos(a) + v * math.sin(a)) * R * 1.15 + tilt * .5, c + (u * math.cos(a + b) + v * math.sin(a + b)) * R * .8]; P.face(p, [(0, 0), (.4, 0), (.5, .4), (0, .4)], s); P.face(p[::-1], [(0, 0), (.4, 0), (.5, .4), (0, .4)], s)
            q = [c + tilt * .35 + (u * math.cos(a) + v * math.sin(a)) * .62 for a in np.linspace(0, tau, 7)[:-1]]; P.face(q, [(.2, .2)] * 6, H); P.face([V3((X - .18, Y, .4)), V3((X + .18, Y, .4)), c], [(0, 0), (.1, 0), (0, .3)], leaf[1]); P.face([c, V3((X + .18, Y, .4)), V3((X - .18, Y, .4))], [(0, 0), (.1, 0), (0, .3)], leaf[1])
    return P
def well():
    """the well above the old cave (cells 41 .. 43, 44 .. 46): beams laid crosswise round a dark shaft"""
    P = Piece("Well_Destel", 11); gp = gold(P); st = stub(P); dk = dark(P); P.box(-22, 22, -22, 22, .3, .6, .05, dk)
    for a in (-15.5, 15.5):
        for z, ax in ((3.0, 0), (7.6, 1)):
            q = [V3((-25, a, z)), V3((25, a, z))] if ax == 0 else [V3((a, -25, z)), V3((a, 25, z))]; P.tube(q, 3.0, gp, 12, vlen=32)
    for k in range(4):                           # the seal: broken boards
        M = Matrix.Rotation(math.pi / 2 * k + .2, 4, "Z"); P.box(9, 15, -3.2, 3.2, 8.2, 9.6, .3, st, "x", 32, off=(k * .25, 0), M=M)
    for x, y in ((-22, -22), (22, -22), (-22, 22), (22, 22)): P.lathe((x, y, 0), [(2.4, -1), (2.3, 8), (2.1, 13), (.02, 13.6)], gp, 12)
    return P
def posts():
    """two posts that hold a step of the stairs in the village, 32 apart along x, a brace between post and step"""
    P = Piece("Stair_Posts", 13); gp = gold(P); st = stub(P)
    for s in (-1, 1): P.lathe((16 * s, 0, 0), [(2.2, -14), (2.1, 0), (2.0, 15), (1.7, 16.4), (.02, 16.6)], gp, 12); P.tube([V3((16 * s, -.4, 11)), V3((16 * s, -8, -1))], .9, st, 8)
    P.box(-15, 15, -1.6, .6, -3.6, -.4, .8, st, "x", 32); return P
# ---- the lake shrine (rooms 523 / 524 / 525) and the bridge of lava to it --------------------------------------------------------------------------------------
from stonemaps import brickwork, field_stones
def pale(P): return own(P, "shrine_brick", lambda: brickwork("shrine_brick", (168, 172, 170), (66, 88, 70), 16.0, 8.0, 101, moss=(92, 124, 84)))
def slab(P): return own(P, "shrine_slab", lambda: field_stones("shrine_slab", (158, 158, 154), (104, 106, 100), 8.0, 102, spread=.12, flat=.95, moss=(96, 122, 82)))
def smooth_(P): return plain(P, "shrine_stone", (196, 198, 194), .8, 0, .08, 103)
def shrine():
    """measured numbers of recipes/proxy_shrine_524.py (room 524 minus the 12 cells of the map): body 240..464 x 400..576 up to 240, porch 80 high in front of it, slab roof on two fluted columns, egg knobs all round (user 2026-11-27),
    a stair of three steps between low carved posts, two lamps; round it the terrace 32 high with one step more to the lake.  Origin = (352, 552, 0) of the room"""
    P = Piece("Lake_Shrine", 21); b, f, w = pale(P), slab(P), smooth_(P); CX, CY = 352, 552
    def box(x0, x1, y0, y1, z0, z1, s, r=.6, top=None): P.box(x0 - CX, x1 - CX, CY - y1, CY - y0, z0, z1, r, s, "z", 32, off=(x0 * .013 % 1, z0 * .021), special={"+z": top} if top is not None else None)
    box(240, 464, 400, 572, -40, 226, b, .8); box(240, 334, 571, 576, 80, 226, b); box(369, 464, 571, 576, 80, 226, b); box(334, 369, 571, 576, 136, 226, b)
    box(240, 464, 572, 608, -40, 78, b, .8); box(239.5, 464.5, 576, 608.5, 76, 80, f, .6)                                     # porch
    box(236, 468, 396, 612, 226, 239.6, w, 1.6); box(242, 462, 402, 606, 238, 240.4, f, .3); box(238, 466, 398, 610, 221, 226.5, w, .8)      # roof slab with a moulding
    box(334, 369, 571.6, 573.4, 80, 136, w, .3); box(335.5, 351, 573, 574.6, 82, 134, f, .5); box(352, 367.5, 573, 574.6, 82, 134, f, .5)      # door of two leaves
    for x in (328, 369): box(x, x + 6, 574, 579, 80, 148, w, .8)
    box(327, 376, 574, 580, 136, 149, w, 1.2)
    for x in (333, 343, 353, 363): P.blob((x + 3 - CX, CY - 580, 152), 4.6, w, (1, .8, 1.1), 12, 8)
    P.tube([V3((346 - CX + 2.4 * math.cos(a), CY - 577.0, 106 + 2.4 * math.sin(a))) for a in np.linspace(0, tau, 17)[:-1]], .7, plain(P, "shrine_gold", (226, 170, 60), .35, .3, .06, 104), 8, closed=True)
    for x in (305, 397): P.blob((x - CX, CY - 578, 120), 6.2, w, (1, .5, 1), 14, 9, .12); P.blob((x - CX, CY - 581, 119), 2.6, w, (1, .7, 1), 10, 7)
    flute = lambda r: (lambda a: r * (1 - .055 * abs(math.cos(a * 8)) ** .6))
    def column(x, y, z0, z1, r, base=True):
        c = lambda z: (x - CX, CY - y, z)
        P.box(x - CX - r * 1.15, x - CX + r * 1.15, CY - y - r * 1.15, CY - y + r * 1.15, z0, z0 + 4, .8, w, "x", 32); P.lathe(c(0), [(r * 1.12, z0 + 4), (r * 1.18, z0 + 5.5), (r * 1.05, z0 + 7.5), (r, z0 + 8)], w, 32)
        P.rings([(c(z), flute(r * k), None) for z, k in ((z0 + 8, 1), (z0 + (z1 - z0) * .5, .98), (z1 - 7, .95))], w, 64); P.lathe(c(0), [(r * .95, z1 - 7), (r * 1.12, z1 - 6), (r * 1.12, z1 - 4), (r * .9, z1 - 4)], w, 32); P.box(x - CX - r * 1.1, x - CX + r * 1.1, CY - y - r * 1.1, CY - y + r * 1.1, z1 - 4, z1, .8, w, "x", 32)
    for x in (248, 456): column(x, 600, 80, 226, 8.4)
    knob = lambda x, y: (P.box(x - CX - 4.5, x - CX + 4.5, CY - y - 4.5, CY - y + 4.5, 227, 240.6, .7, w, "x", 32), P.blob((x - CX, CY - y, 244.2), 5.0, w, (1, 1, 1.22), 12, 8))
    for k in range(14): knob(248 + 16 * k, 608.5); knob(248 + 16 * k, 399.5)
    for k in range(12): knob(464.5, 414 + 16.3 * k); knob(239.5, 414 + 16.3 * k)
    # terrace: every cell of the map that is grey in the drawing; steps of the stair
    box(192, 496, 608, 656, -40, 32, f, .9); box(464, 512, 512, 609, -40, 32, f, .9); box(495, 512, 608, 656, -40, 32, f, .9); box(224, 480, 655, 672, -40, 32, f, .9); box(224, 464, 671, 688, -40, 32, f, .9); box(223, 465, 687, 704, -40, 16, f, .9);
    for k, z in ((0, 80), (1, 64), (2, 48)): box(304, 400, 607, 624 + 16 * k, 31, z, f, .8)
    for x in (300, 404):
        for k, z in ((0, 80), (1, 64), (2, 48)):
            y = 617 + 16 * k; P.box(x - CX - 5.5, x - CX + 5.5, CY - y - 5.5, CY - y + 5.5, 31, z + 9, .9, w, "x", 32); P.blob((x - CX, CY - y - .5, z + 13), 5.6, w, (1, 1.05, .95), 14, 9, .10); P.blob((x - CX, CY - y - 5.2, z + 11.6), 2.7, w, (1.1, .9, .8), 10, 7)
    for x in (280, 424): column(x, 680, 32, 76, 9.6); P.blob((x - CX, CY - 680, 78), 8.4, w, (1, 1, .5), 16, 8)
    return P
def lava_bridge():
    """the lava that ran into the lake and froze (room 524, there from flag 39.2 on): one crust with ragged edges from the heights of the cells in rooms/out523.json "late".  Origin = zero of the room"""
    import json
    D = json.load(open(os.path.join(HERE, "..", "rooms", "out523.json"))); C = {(x, y): h * 16.0 for x, y, h in D["late"]}; P = Piece("Lava_Bridge", 23); r = np.random.default_rng(5)
    def crust():
        n = 512; y, x = np.mgrid[0:n, 0:n] / n; m = 11; q = np.random.default_rng(105); pts = [((i + q.uniform(.1, .9)) / m, (j + q.uniform(.1, .9)) / m) for i in range(m) for j in range(m)]; best = np.full((n, n), 9.); sec = np.full((n, n), 9.); tone = np.zeros((n, n))
        for px, py in pts:
            dx = np.abs(x - px); dx = np.minimum(dx, 1 - dx); dy = np.abs(y - py); dy = np.minimum(dy, 1 - dy); d = np.hypot(dx, dy) * m; new = d < best; sec = np.where(new, best, np.minimum(sec, d)); best = np.where(new, d, best); tone = np.where(new, q.uniform(.7, 1.3), tone)
        e = np.clip((sec - best) / .16, 0, 1); return x, y, e, tone
    X, Y, e, tone = crust(); grain = np.random.default_rng(106).normal(0, 1, e.shape); warm = np.clip(np.sin(X * 6.283 + 2 * np.sin(Y * 6.283)) * np.sin(Y * 12.566 + 1), 0, 1) * (1 - e)
    rgb = np.array([44., 40., 40.])[None, None] * (tone[..., None] * (.55 + .45 * e[..., None]) + grain[..., None] * .06); rgb = rgb * (1 - warm[..., None]) + np.array([255., 104., 22.]) * warm[..., None]
    top = own(P, "lava_crust", lambda: material("lava_crust", rgb, .95, normal=e * 5.0)); hot = plain(P, "lava_glow", (214, 66, 10), .8, 0, .45, 107, glow=((235, 62, 6), .55)); side = plain(P, "lava_side", (34, 28, 27), .95, 0, .2, 108)
    n = 4; s = 16.0 / n; H = {}
    def at(i, j):                             # corner of the fine net: mean height of the cells that touch it, ragged; edges between two levels stay steep
        x, y = i / n, j / n; return x, y
    jit = {}
    def pt(i, j):
        if (i, j) not in jit: a = r.uniform(-1.3, 1.3, 2); jit[(i, j)] = (i * s + a[0], j * s + a[1])
        return jit[(i, j)]
    top_z = {}
    def z(i, j, h): k = (i, j, h); top_z.setdefault(k, h + 1.1 * math.sin(i * .9 + j * .5) * .6 + r.uniform(-.5, .5) - .4); return top_z[k]
    for (cx, cy), h in C.items():
        for a in range(n):
            for b_ in range(n):
                i, j = cx * n + a, cy * n + b_; q = [(i, j + 1), (i + 1, j + 1), (i + 1, j), (i, j)]; p = [V3((pt(*k)[0], -pt(*k)[1], z(*k, h))) for k in q]; P.face(p, [(v.x / 48, v.y / 48) for v in p], top)
        for dx, dy, e0, e1 in ((1, 0, (1, 1), (1, 0)), (-1, 0, (0, 0), (0, 1)), (0, 1, (0, 1), (1, 1)), (0, -1, (1, 0), (0, 0))):
            o = C.get((cx + dx, cy + dy), -40.0)
            if o >= h - 1: continue
            for k in range(n):
                f0, f1 = k / n, (k + 1) / n; A = [round((cx + e0[0] + (e1[0] - e0[0]) * f) * n) for f in (f0, f1)]; B = [round((cy + e0[1] + (e1[1] - e0[1]) * f) * n) for f in (f0, f1)]; a0, a1 = pt(A[0], B[0]), pt(A[1], B[1]); z0, z1 = z(A[0], B[0], h), z(A[1], B[1], h); low = max(o, -40.0) - 1.5
                lick = min(h - low, 5 + 5 * abs(math.sin(A[0] * 1.7 + B[0] * 2.3))); m0, m1 = z0 - 1.6, z1 - 1.6; g0, g1 = z0 - 1.6 - lick * .8, z1 - 1.6 - lick; sh = 1.4
                for (t0, t1, u0, u1, mt, out0, out1) in ((z0, z1, m0, m1, top, 0, sh), (m0, m1, g0, g1, hot if o > -39 or h > 16 else side, sh, sh * .6), (g0, g1, low, low, side, sh * .6, sh * 1.6)):
                    q = [V3((a0[0] + dx * out1, -a0[1] - dy * out1, u0)), V3((a1[0] + dx * out1, -a1[1] - dy * out1, u1)), V3((a1[0] + dx * out0, -a1[1] - dy * out0, t1)), V3((a0[0] + dx * out0, -a0[1] - dy * out0, t0))]; P.face(q, [(k * .1, 0), (k * .1 + .1, 0), (k * .1 + .1, .2), (k * .1, .2)], mt)
    return P
L = {"House_Destel_" + k: (lambda k=k, h=h: House("House_Destel_" + k, h).build()) for k, h in HOUSES.items()}
L.update(Inn_Destel=front, Well_Destel=well, Stair_Posts=posts, Lake_Shrine=shrine);
if os.path.exists(os.path.join(HERE, "..", "rooms", "out523.json")): L["Lava_Bridge"] = lava_bridge
L.update({"Bed_%dx%d" % q: (lambda q=q: bed("Bed_%dx%d" % q, *q)) for q in ((80, 80), (80, 112), (64, 96), (48, 128), (176, 64), (96, 64), (32, 144))})
def ledge():
    """517, the shop behind the water fall: the rock he comes in on (64 above the floor), the wall behind it and the ladder down.  Origin = corner of the room's map (0, 0), Blender x = game x, y = minus game y"""
    P = Piece("Ledge_517", 41); r = own(P, "destel_rock", lambda: field_stones("destel_rock", (128, 106, 88), (40, 32, 28), 8.0, 121, spread=.3, flat=.85)); e = plain(P, "destel_ledge", (92, 62, 34), .95, 0, .3, 122); d = dark(P); ir = plain(P, "ladder_iron", (150, 152, 156), .45, .6, .08, 123)
    P.box(82, 160, -128, -88, -4, 62.5, 1.2, r, "z", 48); P.box(82, 160, -127.6, -96, 62, 64, .8, e, "z", 48)                    # the block and the trodden ground on it
    P.box(82, 164, -96, -87, 62, 136, 1.0, r, "z", 48); P.box(100, 111.5, -134, -128, 62, 84, 1.0, r, "z", 48); P.box(82, 112, -136, -127.8, -4, 136, 1.0, r, "z", 48) ; P.box(82, 112, -128, -96, 118, 136, 1.0, r, "z", 48)      # the passage in the rock
    P.box(80, 83, -128, -96, 63, 119, .2, d, "z", 48)
    for x in (112.6, 127.4): P.tube([V3((x, -129.2, 0)), V3((x, -129.2, 74)), V3((x, -127.6, 78)), V3((x, -125.4, 79))], 1.0, ir, 10)
    for k in range(1, 13): P.tube([V3((112.6, -129.2, 5.0 * k)), V3((127.4, -129.2, 5.0 * k))], .75, ir, 8)
    return P
def restoration():
    """item 46, icon read enlarged: a dark round pod in four pale pointed husks, brown at the tips, a green eye with an orange middle on its front"""
    P = Piece("Restoration", 46); hk = plain(P, "resto_husk", (214, 178, 134), .75, 0, .16, 131); tip = plain(P, "resto_tip", (126, 72, 34), .75, 0, .14, 132); pod = plain(P, "resto_pod", (44, 48, 42), .45, 0, .12, 133); eye = plain(P, "resto_eye", (24, 168, 128), .3, 0, .05, 134); mid = plain(P, "resto_mid", (206, 104, 30), .4, 0, .05, 135)
    P.blob((0, 0, 6.2), 5.4, pod, (1, 1, .92), 20, 14)
    for k, (an, L, up) in enumerate(((.6, 8.6, 9.5), (2.0, 8.2, 11.5), (3.5, 8.8, 8.5), (5.1, 8.0, 10.5))):
        d = V3((math.cos(an), math.sin(an), 0)); t = V3((-d.y, d.x, 0)); rows = []; N = 8
        for i in range(N + 1):
            u = i / N; r = 5.7 * math.sin(.35 + 1.25 * min(1, u * 1.35)) if u < .74 else 5.7 + (L - 5.7) * (u - .74) / .26; z = 1.0 + up * u ** 1.1; w = 4.3 * math.sin(math.pi * min(1, .18 + u * .82)) + .05
            rows.append([d * (r - .9 * (v * v) * (1 - u)) + t * w * v + V3((0, 0, z)) for v in (-1, -.5, 0, .5, 1)])
        for a, b, m in ((0, 6, hk), (6, N, tip)):
            R = rows[a:b + 1]; U = [[(j / 4, i / N) for j in range(5)] for i in range(len(R))]
            P.grid(R, U, m); P.grid([[q - d * .5 for q in r_] for r_ in R], U, m, True)

    P.blob((0, -4.9, 7.4), 2.3, eye, (1.15, .45, .75), 16, 10); P.blob((0, -5.75, 7.4), 1.0, mid, (1.1, .4, .9), 12, 8)
    return P
def plank_bed():
    """the beds of Destel (727 728 730 732 734 735): a box of dark planks, a grey sheet that hangs over its edge in waves, a pillow at the head.  Footprint and head end as Straw_Bed"""
    P = Piece("Plank_Bed", 51); r = np.random.default_rng(51); b = own(P, "bed_plank", lambda: G.wood("bed_plank", (112, 92, 66), 4, 141, 256, .85, 1.1)); hd = stub(P); sh = plain(P, "bed_sheet", (150, 152, 156), .9, 0, .07, 142, size=32); pl = plain(P, "bed_pillow", (172, 174, 178), .9, 0, .06, 143, size=16)
    P.box(-14.9, 14.9, -23.2, 23.8, 0, 6.4, .4, b, "y", 24); P.box(-14.7, 14.7, -23.0, 23.6, 6.6, 12.4, .5, b, "y", 24, off=(.3, .4)); P.box(-14.9, 14.9, 12.5, 23.8, 12.4, 13.4, .3, hd, "x", 24)
    n, m = 34, 30; rows = []; U = []
    for i in range(m + 1):
        row = []; u = []; y = -24.6 + i / m * 38.0; e = min(1, max(0, (y + 24.6) / 1.4)); hang = 1.6 + 1.0 * math.sin(i * .9)
        for j in range(n + 1):
            x = -17.2 + 34.4 * j / n; d = max(abs(x) - 15.9, -23.7 - y, 0); z = 14.9 + .35 * math.sin(x * .5 + y * .2) + .3 * math.sin(y * .7 - x * .15) - (d > 0) * (3.4 + 1.2 * math.sin(x * .55 + y * .5)) - .8 * max(0, abs(x) - 13.4) / 2.5
            if i == m: z = 13.6
            row.append(V3((x + .25 * math.sin(y * .8), y + (.9 * math.sin(x * .6) if i > m - 3 else 0), z))); u.append((x / 32, y / 32))
        rows.append(row); U.append(u)
    P.grid(rows, U, sh); P.grid([[q - V3((0, 0, .5)) for q in w] for w in rows], U, sh, True)
    q = [[None] * 21 for _ in range(13)]
    for up in (1, -1):
        g = [[V3((9.6 * (2 * j / 20 - 1), 18.4 + 4.6 * (2 * i / 12 - 1), 16.0 + up * 2.5 * ((1 - (2 * j / 20 - 1) ** 4) * (1 - (2 * i / 12 - 1) ** 4)) ** .5)) for j in range(21)] for i in range(13)]; P.grid(g, [[(j / 20, i / 12) for j in range(21)] for i in range(13)], pl, up < 0)
    return P
L["Plank_Bed"] = plank_bed
def hide():
    """a grey hide on the wall (Destel): ragged lower edge with pale and yellow tassels, two pegs; 32 wide, 26 high; hangs on y = 0, its middle low at the origin (as Fringe_Hanging)"""
    P = Piece("Hide_Grey", 52); fur = own(P, "hide_fur", lambda: fur_map()); yl = plain(P, "hide_tassel", (196, 170, 62), .8, 0, .15, 145); wh = plain(P, "hide_pale", (206, 202, 190), .85, 0, .1, 146); n, m = 40, 12; low = lambda x: 5.5 + 1.7 * math.sin(x * .55) + 1.2 * math.sin(x * 1.3 + 1) + .7 * math.sin(x * 2.7); top = lambda x: 26 - 1.4 * (1 - (x / 16) ** 2)
    f = [[V3((x, -1.0 - .5 * math.sin(x * .45) - .35 * math.sin(z_ * 3 + x * .2), low(x) + (top(x) - low(x)) * z_)) for x in np.linspace(-16, 16, n + 1)] for z_ in np.linspace(0, 1, m + 1)]; U = [[(v.x / 32 + .5, v.z / 32) for v in w] for w in f]
    P.grid(f, U, fur); P.grid([[v + V3((0, .6, 0)) for v in w] for w in f], U, fur, True)
    for k in range(15):
        x = -15 + 30 * k / 14; z = low(x) + .6; P.tube([V3((x, -1.2, z)), V3((x + .2 * math.sin(k * 3), -1.6, z - 2.4)), V3((x + .3 * math.sin(k * 5), -1.3, z - 4.2 - .8 * math.sin(k * 2)))], .55, yl if k % 3 else wh, 7)
    for x in (-15, 15): P.tube([V3((x, .2, 26)), V3((x, -2.4, 26.4))], .7, dark(P), 8)
    return P
def fur_map():
    n = 256; r = np.random.default_rng(144); a = np.ones((n, n, 3)) * np.array([128., 130., 134.])
    for k in range(5200):
        x, y = r.uniform(0, n, 2); L_ = r.uniform(8, 20); c = np.array([[158., 160., 164.], [108., 110., 116.], [142., 142., 146.], [92., 94., 100.]][r.integers(0, 4)]); t = np.arange(L_); ix = (x + t * r.normal(0, .35)).astype(int) % n; iy = (y - t).astype(int) % n; a[iy, ix] = c
    return material("hide_fur", a, .95)
L["Hide_Grey"] = hide
def straw_seat():
    """a round seat of coiled straw on the floor (Destel): four rings, 18 across, 1.6 high"""
    P = Piece("Straw_Seat", 53); r = np.random.default_rng(53)
    for k, R in enumerate((8.2, 6.2, 4.2, 2.2)):
        m = plain(P, "straw_a" if k % 2 else "straw_b", (214, 170, 62) if k % 2 else (186, 140, 44), .85, 0, .2, 147 + k % 2); P.tube([V3((R * math.cos(tau * i / 40), R * math.sin(tau * i / 40), 1.0 + .1 * math.sin(i * 1.7))) for i in range(40)], 1.12, m, 8, closed=True)
        for i in range(int(R * 5)): w = tau * i / int(R * 5); P.tube([V3(((R + e) * math.cos(w + e * .05), (R + e) * math.sin(w + e * .05), 1.0 + 1.16 * math.cos(e * 1.2))) for e in (-.8, 0, .8)], .16, plain(P, "straw_c", (120, 84, 28), .9, 0, .1, 149), 5)
    P.blob((0, 0, .9), 1.2, plain(P, "straw_b", (186, 140, 44), .85, 0, .2, 148), (1, 1, .8), 12, 8); return P
L["Straw_Seat"] = straw_seat
def mars_stone(name="Mars_Stone", col=(188, 32, 14), shine=(230, 40, 10), key="ring_stone"):
    """item 13, lies on the terrace of 483 (icon read enlarged): a heavy golden ring that stands upright, four claws, a round stone, red as fire"""
    P = Piece(name, 13); au = plain(P, "ring_gold", (222, 158, 44), .28, .8, .07, 161); st = plain(P, key, col, .12, 0, .16, 162, glow=(shine, .5)); hi = plain(P, "ring_teal", (24, 150, 120), .3, 0, .08, 163)
    P.tube([V3((4.9 * math.cos(a), 0, 5.6 + 4.9 * math.sin(a))) for a in np.linspace(0, tau, 41)[:-1]], 1.0, au, 12, closed=True)
    P.lathe((0, 0, 9.8), [(.02, 0), (2.4, .1), (3.1, .7), (3.3, 1.5), (3.0, 2.0), (.02, 2.0)], au, 24); P.blob((0, 0, 12.3), 2.8, st, (1, 1, .8), 22, 14)
    for k in range(4): w = tau * (k + .5) / 4; P.tube([V3((3.0 * math.cos(w), 3.0 * math.sin(w), 10.6)), V3((3.1 * math.cos(w), 3.1 * math.sin(w), 12.4)), V3((2.2 * math.cos(w), 2.2 * math.sin(w), 14.0))], .42, au, 8)
    for q in (-1, 1): P.blob((q * 3.6, 0, 9.6), .95, hi, n=12, m=8)
    return P
def vine_shaft():
    """545: the hole one climbs out of from the old cave under Destel (room 290): darkness on its ground, a thick green vine with leaves up its corner, tied over the edge with pale rope.  Origin = middle of the hole, 32 above it the edge"""
    P = Piece("Vine_Shaft", 54); r = np.random.default_rng(54); P.box(-15.6, 15.6, -15.6, 15.6, .3, .6, .05, dark(P)); v = plain(P, "vine_stem", (46, 118, 48), .7, 0, .2, 171); lf = [plain(P, "vine_leaf_%d" % k, c, .75, 0, .16, 172 + k) for k, c in enumerate(((58, 148, 58), (34, 108, 44)))]; ro = plain(P, "vine_rope", (214, 196, 160), .9, 0, .16, 175)
    line = [V3((-9.5 + 1.2 * math.sin(z * .35), 9.5 + 1.2 * math.cos(z * .28), z)) for z in np.linspace(0, 30, 21)] + [V3((-11.5, 11.5, 34)), V3((-15.5, 15.0, 36.0)), V3((-20, 19, 34.6)), V3((-24, 23, 32.6))]
    P.tube(line, 1.7, v, 10); P.tube([q + V3((1.5 * math.cos(i * 1.1), 1.5 * math.sin(i * 1.1), 0)) for i, q in enumerate(line[:21])], .8, lf[1], 8)
    for k in range(44):
        q = line[int(r.integers(1, 22))]; a = r.uniform(0, tau); d = V3((math.cos(a), math.sin(a), r.uniform(-.5, .3))); L_ = r.uniform(3.2, 5.0); sd = d.cross(V3((0, 0, 1))).normalized(); m = lf[k % 2]; b = q + d * 1.4; t = b + d * L_; c = b + d * L_ * .5
        P.face([b, c + sd * L_ * .34, t, c - sd * L_ * .34], [(.5, 0), (1, .5), (.5, 1), (0, .5)], m); P.face([c - sd * L_ * .34, t, c + sd * L_ * .34, b], [(0, .5), (.5, 1), (1, .5), (.5, 0)], m)
    for k in range(3): P.tube([line[22] + V3((2.6 * math.cos(w) * .7, 2.6 * math.cos(w) * .7, 2.6 * math.sin(w))) + V3((-1.2 * k, 1.1 * k, 0)) for w in np.linspace(0, tau, 17)[:-1]], .75, ro, 8, closed=True)
    return P
# ---- the court before King Nole's cave (486): the old bridge of three piers, the wall with the pattern, the stage with the sign ------------------------------------------------------------
def old(P): return own(P, "nole_brick", lambda: brickwork("nole_brick", (150, 130, 78), (66, 58, 34), 16.0, 8.0, 181, moss=(112, 124, 52)))
def grey(P): return own(P, "nole_course", lambda: brickwork("nole_course", (116, 142, 142), (52, 58, 58), 16 / 3, 2.0, 182, moss=(92, 132, 44)))      # thin courses as drawn, the same on the wall, the stage and the four stones
def arcade():
    """the measured light shape landstalker/data/proxies/arcade_486.obj (12 cells further north west in the numbers of the map) as a wall one can walk under and over; earth on top between two rows of pale stones, as drawn.
    The map counts y to the south, the model to the north: the faces are turned round with it (until 2026-12-31 they were not, the whole bridge was inside out and had no top; user: 'fehlt der bruecke der boden?')"""
    P = Piece("Nole_Arcade", 55); m, t = old(P), own(P, "nole_slab", lambda: field_stones("nole_slab", (172, 152, 96), (92, 80, 46), 8.0, 183, spread=.14, flat=.95)); V = []; R = []
    def soil(): p = Paint(64, 64, (170, 122, 62), 8, .0, 188); t = tilenoise(p.x, p.y, 64); p.c *= (1 + .10 * t(9, 1) + .09 * t(3, 2) + .10 * t(.9, 3))[..., None]; return material("nole_earth", np.clip(p.c, 0, 255), .97, normal=t(2, 4) * .5)
    e_ = own(P, "nole_earth", soil)
    for l in open(os.path.join(HERE, "..", "..", "landstalker", "data", "proxies", "arcade_486.obj")):
        q = l.split()
        if q[:1] == ["v"]: V.append((float(q[1]) - 192, -(float(q[2]) - 192), float(q[3])))
        elif q[:1] == ["f"]:
            k = [V[int(a.split("/")[0]) - 1] for a in q[1:]][::-1]; n = (V3(k[1]) - V3(k[0])).cross(V3(k[2]) - V3(k[1]))
            if n.length < 1e-6: continue
            ax = max(range(3), key=lambda i: abs(n[i])); uv = [((p[1] / 32, p[2] / 32) if ax == 0 else (p[0] / 32, p[2] / 32) if ax == 1 else (p[0] / 32, p[1] / 32)) for p in k]; P.face([V3(p) for p in k], uv, e_ if ax == 2 and n.z > 0 else m)
    for a, b in ((288, 400), (448, 640), (688, 800)):
        for x in (496.2, 527.8): P.box(x - 1.6, x + 1.6, -b, -a, 232, 239.4, .5, t, "y", 32)
    P.box(496, 528, -304, -286, 0, 240, .4, m, "z", 32)
    return P
def wall_486():
    """the high wall with the cut pattern (cells 36 .. 45, 18 19; 160 high) under the two caves"""
    P = Piece("Nole_Wall", 56); m = grey(P); dk = own(P, "nole_niche", lambda: brickwork("nole_niche", (50, 56, 52), (22, 26, 24), 16 / 3, 2.0, 184, moss=(38, 54, 26)))
    # niches one cell wide in the south face, measured on the drawing (2026-12-31; before: bars and crosses by chance, user: 'das sieht auch noch nicht richtig aus'): row from the top -> columns of ten
    X0, Y0, YB, H, D = 576.0, -320.0, -288.0, 160.0, 6.0; N = {120: (2, 4, 6, 8), 104: (5, 9), 88: (2, 4, 6, 8), 72: (3, 7), 56: (2, 4, 6, 8), 40: (5, 9), 24: (2, 4, 6, 8)}; A = 1.0
    q = lambda pts, uv, s: P.face([V3(p) for p in pts], uv, s); F = lambda x0, x1, z0, z1, y=Y0, s=None: q([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(x0 / 32, z0 / 32), (x1 / 32, z0 / 32), (x1 / 32, z1 / 32), (x0 / 32, z1 / 32)], s or m)
    zs = [-8.0] + sorted(z for r in N for z in (r, r + 16)); zs = sorted(set(zs)) + [H]
    for z0, z1 in zip(zs, zs[1:]):
        cut = N.get(int(z0), ())
        for c in range(10):
            x0, x1 = X0 + 16 * c, X0 + 16 * c + 16
            if c not in cut: F(x0, x1, z0, z1); continue
            a, b, u, v = x0 + A, x1 - A, z0 + A, z1 - A; F(x0, a, z0, z1); F(b, x1, z0, z1); F(a, b, z0, u); F(a, b, v, z1); e = Y0 + D; F(a, b, u, v, e, dk); U = D / 32
            q([(a, Y0, u), (a, e, u), (a, e, v), (a, Y0, v)], [(0, u / 32), (U, u / 32), (U, v / 32), (0, v / 32)], dk); q([(b, e, u), (b, Y0, u), (b, Y0, v), (b, e, v)], [(0, u / 32), (U, u / 32), (U, v / 32), (0, v / 32)], m)
            q([(a, Y0, u), (b, Y0, u), (b, e, u), (a, e, u)], [(a / 32, 0), (b / 32, 0), (b / 32, U), (a / 32, U)], m); q([(a, e, v), (b, e, v), (b, Y0, v), (a, Y0, v)], [(a / 32, 0), (b / 32, 0), (b / 32, U), (a / 32, U)], dk)
    X1 = X0 + 160; W_ = (YB - Y0) / 32
    q([(X1, Y0, -8), (X1, YB, -8), (X1, YB, H), (X1, Y0, H)], [(0, -.25), (W_, -.25), (W_, 5), (0, 5)], m); q([(X0, YB, -8), (X0, Y0, -8), (X0, Y0, H), (X0, YB, H)], [(0, -.25), (W_, -.25), (W_, 5), (0, 5)], m)
    q([(X1, YB, -8), (X0, YB, -8), (X0, YB, H), (X1, YB, H)], [(0, 0), (5, 0), (5, 5), (0, 5)], m); q([(X0, YB, -8), (X1, YB, -8), (X1, Y0, -8), (X0, Y0, -8)], [(0, 0), (5, 0), (5, 1), (0, 1)], m)      # back and foot: the land takes it for a solid thing and stays flat under it
    q([(X0, Y0, H), (X1, Y0, H), (X1, YB, H), (X0, YB, H)], [(X0 / 32, 0), (X1 / 32, 0), (X1 / 32, W_), (X0 / 32, W_)], m)
    return P
def stage():
    """cells 39 .. 45, 31 .. 35: the block with the sign of King Nole, the steps before it, the round slab (his cave lies below, room 148), and the four stones round the lawn"""
    P = Piece("Nole_Stage", 57); m = grey(P); f = own(P, "nole_floor", lambda: field_stones("nole_floor", (138, 150, 144), (72, 84, 82), 8.0, 185, spread=.14, flat=.95)); g_ = plain(P, "nole_gold", (232, 208, 96), .4, .4, .08, 186, glow=((220, 190, 70), .35)); b = plain(P, "nole_blue", (46, 96, 190), .3, 0, .1, 187, glow=((30, 80, 200), .5))
    for x0, x1, h in ((624, 672, 80), (672, 720, 32), (720, 736, 16)): P.box(x0, x1, -576, -496, -8, h - 2.2, .8, m, "z", 32); P.box(x0 - .8, x1 + .8, -576.8, -495.2, h - 3, h, .7, f, "z", 32)
    for i in range(3):
        for j in range(5): P.box(626 + 15.3 * i, 640 + 15.3 * i, -574.4 + 15.8 * j, -560 + 15.8 * j, 79.6, 80.7, .4, f, "z", 32)
    c = V3((696, -536, 32)); P.lathe((c.x, c.y, 0), [(20.5, 32), (20, 33), (18.5, 33.2), (18, 32.4), (.02, 32.4)], f, 40)
    for rr, k in ((16, g_), (10.5, b)): P.tube([V3((c.x + rr * math.cos(w), c.y + rr * math.sin(w), 32.6)) for w in np.linspace(0, tau, 49)[:-1]], .8, k, 8, closed=True)
    e = lambda y, z: V3((672.8, -536 + y, 56 + z))            # the sign on the front of the high block: a crowned N in one line
    P.tube([e(-9, -10), e(-9, 8), e(-7, 11), e(7, -9), e(9, -6), e(9, 11)], 1.3, g_, 8); P.tube([e(-11, 14), e(-5, 19), e(0, 14.5), e(5, 19), e(11, 14)], 1.0, g_, 8); P.blob(e(0, 21), 1.5, g_, n=10, m=7)
    for x, y in ((600, 376), (728, 376), (600, 696), (728, 696)): P.box(x - 7.8, x + 7.8, -y - 7.8, -y + 7.8, -4, 16, 1.0, m, "z", 32); P.box(x - 5, x + 5, -y - 5, -y + 5, 15.8, 16.6, .4, f)
    return P
L.update(Nole_Arcade=arcade, Nole_Wall=wall_486, Nole_Stage=stage)
def ladder_96():
    """549: the iron ladder to the ledge 96 above, rungs 5 apart (climb.gd); origin = middle of the plane of its rungs on the floor, the wall behind it is north"""
    P = Piece("Ladder_96", 58); ir = plain(P, "ladder_iron", (150, 152, 156), .45, .6, .08, 123)
    for x in (-7.4, 7.4): P.tube([V3((x, 0, 0)), V3((x, 0, 106)), V3((x, 1.6, 110)), V3((x, 3.8, 111))], 1.0, ir, 10)
    for k in range(1, 20): P.tube([V3((-7.4, 0, 5.0 * k)), V3((7.4, 0, 5.0 * k))], .75, ir, 8)
    return P
L["Ladder_96"] = ladder_96
L["Vine_Shaft"] = vine_shaft
L["Mars_Stone"] = mars_stone
L["Moon_Stone"] = lambda: mars_stone("Moon_Stone", (176, 206, 236), (120, 170, 240), "ring_moon")      # item 14, lies in the cave 553
L["Restoration"] = restoration
L["Ledge_517"] = ledge
for n, f in L.items():
    if ONLY and n not in ONLY.split(","): continue
    P = f(); o = P.build(38); G.export(o, P.name); objs.append(o)
G.group_sheet(objs, "destel" if not ONLY else "probe", float(os.environ.get("WIDE", "900")), (2000, 1400), ((0, 30),) if not os.environ.get("TURN") else ((0, 30), (int(os.environ["TURN"]), 26)), samples=16, gap=22, rows=1 if ONLY else 4)
