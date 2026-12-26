"""THE TOWN HOUSES of Mercator (room 632), Ryuma (610) and Verla (711) as models to be seen.   python3 remake/tools/build_asset.py town_houses [ONLY=House_Mercator_4 WIDE=200 TURN=180]
Same measured numbers as their light shapes (HOUSES in proxy_houses_632 / _610 / _711.py, house 3: proxy_house_632_3.py; remake/MODELS.md 'Town house'): walls on the cell lines, one storey 48, two 96, tiled hip roof with a
flat grey slab in a white rim; the tiles of the drawing: window 13 x 16 with two panes and an orange sill, door 12 x 40 with a white coiled knocker, sign boards jug = inn, crossed swords = weapons, flask = goods.
Origin = middle of the footprint on the ground; Blender x = game x, y = minus game y.  The two sides the drawing never shows get windows of the same kind (ours)."""
import math, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import gameprop as G
from gameprop import Paint, material
from homeprops import Piece, tau
from joinery import plain, own, steel
from stonemaps import field_stones
from townkit import part, courses, tile_map, frame_of, wall, _outline
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; objs = []; V3 = Vector; ONLY = os.environ.get("ONLY", ""); WIN, DOOR, SIGN = "window", "door", "sign"
def measured(name):            # only the table of the light recipe, without building it
    s = open(os.path.join(HERE, name + ".py")).read(); s = s[s.index("ONE = " if "ONE = " in s else "HOUSES = "):s.index("\nfor n, (")]; d = {"WIN": WIN, "DOOR": DOOR, "th": type("t", (), {"WIN": WIN, "DOOR": DOOR})}; exec(s, d); return d["HOUSES"], d.get("SMALL", {})
def walls(P): return own(P, "town_wall", lambda: field_stones("town_wall", (224, 172, 72), (146, 96, 36), 6.4, 101, spread=0.26, flat=0.36, rough=0.9))
def plinth(P): return own(P, "town_plinth", lambda: field_stones("town_plinth", (164, 164, 156), (66, 66, 58), 4.6, 102, flat=0.8))
def tiles(P): return own(P, "town_tiles", lambda: tile_map("town_tiles", (206, 66, 24), (62, 10, 6), 103, cols=4, rows=4, light=(255, 150, 62)))
def ridge(P): return plain(P, "town_ridge", (196, 62, 26), 0.8, 0, 0.14, 104)
def white(P): return plain(P, "town_white", (222, 220, 210), 0.85, 0, 0.07, 105)
def slab(P): return own(P, "town_slab", lambda: field_stones("town_slab", (150, 150, 148), (98, 98, 94), 6.5, 106, spread=0.10, flat=0.9, n=256))
def shade(P): return plain(P, "town_dark", (30, 22, 16), 0.98, 0, 0.1, 107)
def pane(P):
    def make():
        n = 128; v, u = np.mgrid[0:n, 0:n] / n; c = np.ones((n, n, 3)) * np.array([92., 116., 134.]) * (0.75 + 0.4 * v)[..., None]; d = (u * 0.8 + v) % 0.72; w = np.clip(1 - np.abs(d - 0.30) / 0.12, 0, 1) + 0.7 * np.clip(1 - np.abs(d - 0.52) / 0.05, 0, 1); w = np.clip(w * 1.4, 0, 1)[..., None] * 0.62
        return material("town_pane", c * (1 - w) + np.array([232., 236., 236.]) * w, 0.12)
    return own(P, "town_pane", make)
# ---- openings: local wall frame, x along the wall, front to -y ------------------------------------------------------------------------------------------------
def window(P, x0, z0, w=13.0, h=16.0, sill=True):
    d = 1.7; g = pane(P); P.face([V3((x0, d, z0)), V3((x0 + w, d, z0)), V3((x0 + w, d, z0 + h)), V3((x0, d, z0 + h))], [(0, 0), (1, 0), (1, 1), (0, 1)], g); f = 1.35 if w > 8 else 0.9
    for a in (x0, x0 + w - f): P.board(a, a + f, -0.35, d + 0.1, z0, z0 + h, "orange", "z", 0.25)
    for a in (z0, z0 + h - f): P.board(x0 + f * .8, x0 + w - f * .8, -0.3, d + 0.1, a, a + f, "orange", "x", 0.25)
    P.board(x0 + w / 2 - 0.55, x0 + w / 2 + 0.55, 0.3, d + 0.1, z0 + f * .7, z0 + h - f * .7, "dark", "z", 0.2)
    if sill:
        P.board(x0 - 1.7, x0 + w + 1.7, -1.9, 0.5, z0 - 3.2, z0 - 0.2, "orange", "x", 0.55); P.board(x0 - 0.9, x0 + w + 0.9, -1.0, 0.4, z0 - 5.0, z0 - 3.0, "dark", "x", 0.35); P.board(x0 - 1.4, x0 + w + 1.4, -1.0, 0.4, z0 + h - 0.2, z0 + h + 1.7, "dark", "x", 0.4)
def door(P, x0, z0, w=13.6, h=40.0):
    """framed door after the drawing (633 / 630, user 2026-12-24: 'die Tueren bei Mercator sind noch nicht gut': it had read as a board with a G and a black hole): warm wood, planks above, a sunk panel in a
    moulding below, round silver plate with a gold boss and a hanging ring, silver lever on the right, pale stone step and a lintel"""
    d = 2.6; s = white(P); f = 1.9; st = steel(P); wd = own(P, "door_wood", lambda: G.wood("door_wood", (206, 136, 62), 5, 131, 256, .62, .9)); dk = own(P, "door_panel", lambda: G.wood("door_panel", (132, 78, 32), 4, 132, 256, .72, .9)); a0, a1 = x0 + f, x0 + w - f; m = (a0 + a1) / 2
    P.box(x0 - 1.6, x0 + w + 1.6, -4.2, d + .4, z0 - 3.0, z0 - .2, .7, s, "x", 32)                                                                       # step
    P.box(a0 - .2, a1 + .2, d - .5, d + .3, z0 - .2, z0 + h - f + .2, .05, dk, "z", 32)                                                                       # leaf, seen in the grooves
    n = 4; z1 = z0 + 18.6
    for k in range(n): u, v = a0 + (a1 - a0) * k / n + .10, a0 + (a1 - a0) * (k + 1) / n - .10; P.box(u, v, d - 1.25, d - .3, z1, z0 + h - f - .15, .28, wd, "z", 32, off=(k * .23, k * .17))
    for u, v in ((a0 + .05, a0 + 2.0), (a1 - 2.0, a1 - .05)): P.box(u, v, d - 1.55, d - .3, z0 + .2, z1 + .4, .30, wd, "z", 32, off=(u * .11, .3))                 # frame of the lower half
    for u, v in ((z0 + .2, z0 + 3.0), (z1 - 2.4, z1 + .6)): P.box(a0 + .05, a1 - .05, d - 1.6, d - .3, u, v, .32, wd, "x", 32, off=(.4, u * .13))
    p0, p1, q0, q1 = a0 + 2.0, a1 - 2.0, z0 + 3.0, z1 - 2.4                                                                                                 # the panel: moulding falls in, a raised field in its middle
    O = [(p0, q0), (p1, q0), (p1, q1), (p0, q1)]; I_ = [(p0 + .9, q0 + .9), (p1 - .9, q0 + .9), (p1 - .9, q1 - .9), (p0 + .9, q1 - .9)]
    for k in range(4): a, b, c, e = O[k], O[(k + 1) % 4], I_[(k + 1) % 4], I_[k]; P.face([V3((a[0], d - 1.3, a[1])), V3((b[0], d - 1.3, b[1])), V3((c[0], d - .55, c[1])), V3((e[0], d - .55, e[1]))], [(a[0] / 32, a[1] / 32), (b[0] / 32, b[1] / 32), (c[0] / 32, c[1] / 32), (e[0] / 32, e[1] / 32)], wd)
    P.box(p0 + 1.5, p1 - 1.5, d - 1.15, d - .4, q0 + 1.6, q1 - 1.6, .45, dk, "z", 32, off=(.2, .6))
    for u in (x0, x0 + w - f): P.box(u, u + f, -.9, d + .3, z0 - .2, z0 + h, .38, wd, "z", 32, off=(u * .07, .5))                                                    # jambs, lintel
    P.box(x0 - .9, x0 + w + .9, -1.4, d + .3, z0 + h - f, z0 + h + 1.4, .45, wd, "x", 32, off=(.1, .2))
    R90 = Matrix.Rotation(math.pi / 2, 4, "X"); c = V3((m, d - 1.25, z0 + 28.2)); P.lathe((0, 0, 0), [(2.75, 0), (2.7, .45), (2.2, .75), (1.7, .55), (1.5, .55), (.02, .6)], st, 22, M=Matrix.Translation(c) @ R90); P.blob(c + V3((0, -.75, 0)), .85, G_(P), n=12, m=8)
    P.tube([c + V3((2.15 * math.sin(a), -1.05 - .25 * (1 - math.cos(a)) / 2, -1.6 - 2.15 * (1 - math.cos(a)) / 2 * 1.35 + .9)) for a in np.linspace(0, tau, 21)], .36, st, 8)       # the ring hangs from the boss
    q = a1 - 1.0; P.box(q - .55, q + .55, d - 1.75, d - 1.1, z0 + 18.4, z0 + 23.4, .25, st, "z", 16); P.tube([V3((q, d - 1.5, z0 + 22.0)), V3((q, d - 2.9, z0 + 22.0)), V3((q - 1.2, d - 3.05, z0 + 21.9)), V3((q - 3.2, d - 2.9, z0 + 21.4))], [.42, .45, .45, .32], st, 8)
def G_(P): return plain(P, "gold2", (226, 178, 58), 0.32, 0.35, 0.06, 6)
def sign(P, x0, z0, kind, w=13.0, h=12.5):
    """board in a white frame: jug / swords / flask"""
    def art():
        p = Paint(13, 12.5, (62, 64, 38), 28, 0.08, {"jug": 111, "swords": 112, "flask": 113}[kind]); W = (232, 232, 226); D = (140, 142, 138)
        if kind == "jug":
            p.fill(p.ring(4.0, 5.6, 2.1, 0.9), D, 0.08); p.fill(p.poly([(4.6, 2.2), (9.0, 2.2), (8.6, 6.4), (9.2, 9.4), (4.4, 9.4), (5.0, 6.4)]), W, 0.10); p.fill(p.poly([(8.9, 9.4), (10.6, 9.6), (8.8, 7.8)]), W, 0.08); p.fill(p.line([(5.4, 3.4), (5.6, 6.2), (5.2, 8.6)], 0.6), D, 0.1); p.fill(p.line([(4.7, 6.6), (8.7, 6.6)], 0.35), D, 0.06)
        elif kind == "swords":
            for s in (1, -1):
                X = lambda x: 6.5 + s * (x - 6.5); p.fill(p.line([(X(3.0), 2.6), (X(10.2), 10.4)], 0.95), W, 0.06); p.fill(p.line([(X(3.0), 2.6), (X(10.2), 10.4)], 0.22), D, 0.05); p.fill(p.line([(X(2.9), 5.0), (X(5.3), 2.9)], 0.8), (222, 172, 66), 0.06); p.fill(p.line([(X(3.6), 3.3), (X(2.0), 1.6)], 0.9), (120, 70, 30), 0.06)
        else:
            p.fill(p.disc(6.5, 4.7, 2.9), W, 0.10); p.fill(p.rect(5.5, 7.0, 7.5, 9.7, 0.3), W, 0.08); p.fill(p.rect(5.0, 9.2, 8.0, 10.2, 0.2), D, 0.06); p.fill(p.disc(6.5, 4.0, 2.2), (170, 52, 40), 0.25, 0.85); p.fill(p.disc(5.4, 5.4, 0.6), (255, 255, 255), 0.15)
        return material("sign_" + kind, p.c, 0.7)
    s = own(P, "sign_" + kind, art); P.box(x0 + 0.8, x0 + w - 0.8, -1.3, 0, z0 + 0.8, z0 + h - 0.8, 0.05, shade(P), special={"-y": s}); q = white(P)
    for a in (x0, x0 + w - 1.3): P.box(a, a + 1.3, -1.9, 0, z0, z0 + h, 0.35, q, "z", 32)
    for a in (z0, z0 + h - 1.3): P.box(x0 + 1, x0 + w - 1, -1.9, 0, a, a + 1.3, 0.35, q, "x", 32)
# ---- a house ------------------------------------------------------------------------------------------------------------------------------------------------
class House:
    def __init__(self, name, wings, z0):
        self.P = Piece(name, 9); self.z0 = z0; xs = [w[k] for w in wings for k in (0, 2)]; ys = [w[k] for w in wings for k in (1, 3)]; self.c = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2); self.n = 0
    def rect(self, w): cx, cy = self.c; return (w[0] - cx, cy - w[3], w[2] - cx, cy - w[1])
    def shell(self, wings, height, openings=(), small=(), skip=lambda a, b, n: False, hidden=True, storeys=1):
        """walls round the union of wings (game rectangles) from the ground to `height`; openings [(wall 'x' / 'y', slot, storey, kind)] of the drawing"""
        P = self.P; R = [self.rect(w) for w in wings]; used = []
        for loop in _outline(R):
            for i, a in enumerate(loop):
                b = loop[(i + 1) % len(loop)]; e = (V3(b).to_3d() - V3(a).to_3d()); L = e.length; e.normalize(); nor = V3((e.y, -e.x, 0)); M = frame_of(a, b, 0); O = []
                def local(x, y): return (V3((x, y, 0)) - V3((a[0], a[1], 0))).dot(e)
                for wk, wl, s0, st, kind in openings:
                    w = R[wk]; face = nor.x > .5 if wl == "x" else nor.y < -.5; plane = abs(a[0] - w[2]) < .1 if wl == "x" else abs(a[1] - w[1]) < .1
                    if not (face and plane): continue
                    f = (lambda s: local(a[0], self.c[1] - s)) if wl == "x" else (lambda s: local(s - self.c[0], a[1])); u = sorted((f(s0), f(s0 + 16)))
                    if u[0] < -0.5 or u[1] > L + 0.5: continue
                    q = (f(s0 + (2.4 if kind == DOOR else 3)), f(s0 + 16)); O.append((min(q), max(q), st, kind)); used.append((wk, wl, s0, st))
                H = []; todo = []
                for x0, x1, st, kind in O:
                    fz = 48 * st
                    if kind == WIN: H.append((x0, x1, fz + 22, fz + 38, 1.7)); todo.append((window, (x0, fz + 22, x1 - x0, 16.0)))
                    elif kind == DOOR: H.append((x0, x1, fz + 3, fz + 43, 2.4)); todo.append((door, (x0, fz + 3, x1 - x0, 40.0)))
                    elif kind == "open": H.append((x0, x1, fz, fz + 40, 14.0)); todo.append((opened, (x0, fz, x1 - x0, 40.0)))
                    else: todo.append((sign, (x0 + 0.2, fz + 20, kind)))
                for wk, wl, s0, s1, za, zb in small:
                    if wl == "y" and nor.y < -.5: x0 = local(s0 - self.c[0], a[1]); H.append((x0 - 0.8, x0 + 5.8, za - self.z0 - 0.8, zb - self.z0 + 0.8, 1.7)); todo.append((window, (x0 - 0.8, za - self.z0 - 0.8, 6.6, 14.6, False)))
                if hidden and (nor.x < -.5 or nor.y > .5) and L >= 44 and not skip(a, b, nor):      # our own windows on the two sides away from the viewer
                    k = max(1, int((L - 12) // 38))
                    for st in range(storeys):
                        for j in range(k): x = L * (j + 0.5) / k - 6.5; H.append((x, x + 13, 48 * st + 22, 48 * st + 38, 1.7)); todo.append((window, (x, 48 * st + 22, 13.0, 16.0)))
                with part(P, M):
                    wall(P, L, height, walls(P), H, off=self.n * 7.3)
                    for f, q in todo: f(P, *q)
                    if True:                                              # plinth, open at the doors
                        cut = sorted((x0 - 0.9, x1 + 0.9) for x0, x1, st, kind in O if kind == DOOR and st == 0); x = -0.7
                        for c0, c1 in cut + [(L + 0.7, 0)]:
                            if c0 - x > 0.6: P.box(x, c0, -0.75, 0.4, 0, 6.2, 0.35, plinth(P), "x", 32, off=(self.n * .21, 0))
                            x = c1
                    if not skip(a, b, nor): P.board(-1.3, L + 1.3, -1.5, 0.3, height - 2.4, height - 0.2, "dark", "x", 0.4)      # board under the eave
                self.n += 1
        lost = [o for o in openings if (o[0], o[1], o[2], o[3]) not in used]
        if lost: print("PROP WARNING", P.name, "openings without a wall:", lost)
    def roof(self, wings, ze, zt, inset):
        P = self.P; o = 1.8; k = o * (zt - ze) / inset; R = [self.rect(w) for w in wings]; big = [(a - o, b - o, c + o, d + o) for a, b, c, d in R]; n = max(3, round(math.hypot(zt - ze + k, inset + o) / 4.1))
        T = courses(P, big, ze - k + 0.1, zt, inset + o, tiles(P), n, ridge(P), step=0.75, ridge=0.95); T = [t for t in T if t[2] - t[0] > 6 and t[3] - t[1] > 6]
        if not T:
            w = R[0]; P.box(w[0] + inset - 1.2, w[2] - inset + 1.2, w[1] + inset - 1.2, w[3] - inset + 1.2, zt - 0.5, zt + 0.7, 0.5, ridge(P), "y", 32); return
        for a, b, c, d in tops(T): P.face([V3((a, b, zt + 0.3)), V3((c, b, zt + 0.3)), V3((c, d, zt + 0.3)), V3((a, d, zt + 0.3))], [(x / 32, y / 32) for x, y in ((a, b), (c, b), (c, d), (a, d))], slab(P))
        for loop in _outline(T):
            for i, a in enumerate(loop):
                b = loop[(i + 1) % len(loop)]; L = (V3(a) - V3(b)).length
                with part(P, frame_of(a, b, zt)): P.box(1.55, L + 0.8, -0.8, 1.5, -0.6, 1.5, 0.4, white(P), "x", 32)
def tops(T):                          # overlapping rectangles -> pieces side by side
    xs = sorted({t[k] for t in T for k in (0, 2)}); ys = sorted({t[k] for t in T for k in (1, 3)})
    return [(a, c, b, d) for a, b in zip(xs, xs[1:]) for c, d in zip(ys, ys[1:]) if any(t[0] <= (a + b) / 2 <= t[2] and t[1] <= (c + d) / 2 <= t[3] for t in T)]
def opened(P, x0, z0, w, h):          # dark doorway one cell deep
    P.box(x0 - 0.4, x0 + w + 0.4, 13.6, 14.4, z0, z0 + h, 0.05, shade(P)); P.box(x0 - 1.2, x0 + w + 1.2, -1.2, 1.0, z0 - 0.4, z0 + 0.7, 0.3, white(P), "x", 32)
    for a in (x0 - 1.3, x0 + w - 0.1): P.board(a, a + 1.4, -0.8, 1.2, z0, z0 + h, "dark", "z", 0.35)
    P.board(x0 - 1.7, x0 + w + 1.7, -1.0, 1.2, z0 + h - 0.2, z0 + h + 1.8, "dark", "x", 0.4)
SIGNS = {("632", 5): ("swords", 544), ("632", 6): ("flask", 800), ("610", "left"): ("swords", 848), ("610", "hill"): ("jug", 416), ("711", "e"): ("flask", 688)}
def common(key, n, wings, heights, openings, z0, small):
    h = House("House_%s_%s" % ({"632": "Mercator", "610": "Ryuma", "711": "Verla"}[key], str(n).capitalize()), wings, z0); ze, zt, inset = heights; s = SIGNS.get((key, n))
    if s: openings = [o for o in openings if not (o[1] == "x" and o[2] == s[1])] + [(0, "x", s[1], 0, s[0])]
    st = 2 if ze - z0 > 60 else 1; h.shell(wings, ze - z0, openings, small, storeys=st); groups = [wings] if n == 5 else [[w] for w in wings]
    for g in groups: h.roof(g, ze - z0, zt - z0, inset)
    return h.P
def house3():
    RIGHT, LEFT, ANNEX, LOW = (240, 464, 320, 544), (240, 544, 304, 672), (304, 544, 336, 624), (304, 624, 336, 672); h = House("House_Mercator_3", [RIGHT, LEFT, ANNEX, LOW], 16); P = h.P
    h.shell([RIGHT, LEFT], 96, [(0, "x", 480, 1, WIN), (0, "x", 512, 1, WIN), (0, "x", 496, 0, DOOR), (1, "y", 256, 0, WIN), (1, "y", 256, 1, WIN), (1, "x", 640, 1, WIN), (1, "x", 576, 1, "open")], storeys=2)
    h.shell([ANNEX, LOW], 48, [(0, "x", 544, 0, WIN), (0, "x", 576, 0, WIN), (0, "x", 608, 0, WIN), (1, "x", 640, 0, DOOR), (1, "x", 624, 0, "jug")], hidden=False, skip=lambda a, b, n: n.x < -.5 or n.y > .5)
    h.roof([RIGHT], 96, 118.5, 26); h.roof([LEFT], 96, 118.5, 26)
    a, b, c, d = h.rect(LOW); h.roof([LOW], 48, 68, 15)
    a, b, c, d = h.rect(ANNEX); P.face([V3((a - 0.5, b, 48.1)), V3((c, b, 48.1)), V3((c, d, 48.1)), V3((a - 0.5, d, 48.1))], [(x / 32, y / 32) for x, y in ((a, b), (c, b), (c, d), (a, d))], slab(P))     # terrace with its parapet of big stones
    st = plinth(P); P.box(c - 11, c + 0.8, b - 0.0, d, 46.5, 64, 1.6, st, "y", 32); P.box(a, c - 10, b, b + 11.5, 46.5, 64, 1.6, st, "x", 32); P.box(a, c - 10, d - 11.5, d, 46.5, 64, 1.6, st, "x", 32); return P
L = {}
for key in ("632", "610", "711"):
    T, small = measured("proxy_houses_" + key)
    for n, q in T.items(): z0 = q[3] if len(q) > 3 else 16; L["House_%s_%s" % ({"632": "Mercator", "610": "Ryuma", "711": "Verla"}[key], str(n).capitalize())] = lambda key=key, n=n, q=q, z0=z0, s=small.get(n, ()): common(key, n, q[0], q[1], q[2], z0, s)
L["House_Mercator_3"] = house3
L["House_Ryuma_Kado"] = lambda: common("610", "Kado", [(272, 272, 352, 352)], (96, 120, 24.5), [(0, "y", 288, 0, DOOR), (0, "x", 288, 0, WIN), (0, "x", 320, 0, WIN)], 48, ())      # room 442, the hut of Kado who gives the Magic Sword (proxy_houses_442.py)
for n, f in L.items():
    if ONLY and n not in ONLY.split(","): continue
    P = f(); o = P.build(35); G.export(o, P.name); objs.append(o)
t = os.environ.get("TURN"); G.group_sheet(objs, "haeuser" if not ONLY else "probe", float(os.environ.get("WIDE", "900")), (2200, 1500) if not ONLY else (1700, 1000), ((0, 30),) if not t else ((0, 30), (int(t), 26)), samples=16, gap=22, rows=1 if ONLY else 4)
