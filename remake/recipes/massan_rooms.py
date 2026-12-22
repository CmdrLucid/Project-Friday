"""SHELL OF THE MASSAN LOG HOUSES FROM INSIDE (tileset 8): floor and four separate log walls.   python3 remake/tools/build_asset.py massan_rooms
One GLB per wall, because the camera of the remake turns freely: remake/godot/room.gd hides the walls that stand between the camera and the room.
Units and axes: game units, origin = corner (0, 0) of the room's height map, Blender x = game x, Blender y = MINUS game y, z 0 = floor.
Read on the ROM picture of room 593: logs 8 apart, the wall 80 high with two thick logs on top that stand out a little, upright posts (6 thick) in the corners and one in the
middle of the west wall, floor of trodden earth, brown with orange specks.  The original shows only the north and the west wall; south and east (with the door posts) are ours.
Window (user 2026-12-22; first misread as a hanging plant): a hole three logs high with the cut log ends in view, a shutter of boards hung at the top and pushed open to the
outside, leaves behind it.  A post given as (place, z) starts at that height: a shelf stands in front of its foot, as in the drawing.
SPEC: inner = x0, y0, x1, y1 of the floor (game axes), posts = places along the wall, door = (wall, from, to), height of the opening as in the original (35)."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G, homeprops as HP
from gameprop import Paint, material
from homeprops import Piece, tau
from mathutils import Vector
G.start(); V3 = Vector
SPECS = {"Room593": dict(inner=(32, 32, 144, 144), posts={"N": (36.2, (140, 34)), "W": (35.2, 84, 140.5), "S": (36, 88, 140), "E": ((36, 34), 140)}, door=("E", 80, 96), windows=(("W", 97, 111, 16, 40),), out=34),
         "Room594": dict(inner=(32, 32, 144, 128), posts={"N": (36.2, 140), "W": (35.2, 124.5), "S": (36, 88, 140), "E": (36, 124)}, door=("E", 64, 80), windows=(("W", 97, 111, 24, 48), ("W", 49, 63, 24, 48)), out=34),      # also 599
         "Room595": dict(inner=(32, 32, 144, 144), posts={"N": ((36.2, 32), (51.7, 32), 108.6, 140), "W": ((35.2, 32), 140.5), "S": (36, 88, 140), "E": (36, 140)}, door=("E", 80, 96), windows=(("W", 81, 95, 24, 48), ("N", 81, 95, 24, 48)), out=34)}
TOP, DOOR, PITCH = 80.0, 36.0, 8.0

def log(P, a, b, r, slot, seg=14, bend=0.35):
    """one trunk: slightly uneven, bark-less, with cut ends"""
    g = P.rng; a, b = V3(a), V3(b); L = (b - a).length; d = (b - a) / L; m = max(3, int(L / 9)); up = d.orthogonal().normalized(); s = d.cross(up); f1, f2 = g.uniform(0, tau, 2); o, o2 = g.uniform(0, 1, 2)
    pts = [a + d * L * i / m + (up * math.sin(f1 + i * 0.9) + s * math.sin(f2 + i * 0.7)) * bend * (0 if i in (0, m) else 1) for i in range(m + 1)]; R = [r * (1 + g.uniform(-0.035, 0.035)) for _ in pts]; i0 = len(P.uv)
    P.tube(pts, R, P.m(slot), seg, vlen=48, caps=False)
    for q in range(i0, len(P.uv)): u, v = P.uv[q]; P.uv[q] = (u * 0.75 + o, v + o2)
    en = P.m("endgrain")
    for e, sg, k in ((a, -1, R[0]), (b, 1, R[-1])):
        c = [e + (up * math.cos(tau * j / seg) + s * math.sin(tau * j / seg)) * k for j in range(seg)]; c2 = [e + d * sg * 0.4 + (q - e) * 0.88 for q in c]
        P.grid([c + [c[0]], c2 + [c2[0]]], [[(j / seg * .3, 0) for j in range(seg + 1)], [(j / seg * .3, .05) for j in range(seg + 1)]], en, sg < 0); P.face(c2 if sg > 0 else c2[::-1], [(.5 + .4 * math.cos(tau * j / seg), .5 + .4 * math.sin(tau * j / seg)) for j in range(seg)], en)

def wall(name, side, spec, seed):
    x0, y0, x1, y1 = spec["inner"]; P = Piece(name + "_Wall" + side, seed); g = P.rng; r = 4.25; over = 1.6      # hardly past the corner: with the next wall hidden a longer end looks like more room beside the furniture (user: the shelf stands right in the corner)
    # at(t, depth, z): t along the wall (game x or y), depth > 0 = into the room
    at = {"N": lambda t, d, z: (t, -(y0 + d), z), "S": lambda t, d, z: (t, -(y1 - d), z), "W": lambda t, d, z: (x0 + d, -t, z), "E": lambda t, d, z: (x1 - d, -t, z)}[side]
    a, b = (x0, x1) if side in "NS" else (y0, y1); door = spec["door"][1:] if spec["door"][0] == side else None
    cuts = ([(door[0] - 1.5, door[1] + 1.5, 0, DOOR)] if door else []) + [w[1:] for w in spec.get("windows", ()) if w[0] == side]
    for i in range(8):
        z = PITCH * (i + 0.5); parts = [(a - over, b + over)]
        for c0, c1, lo, hi in cuts:
            if lo < z < hi: parts = [q for p0, p1 in parts for q in (((p0, c0), (c1, p1)) if p0 < c0 < p1 else ((p0, p1),))]
        for p, q in parts: log(P, at(p + g.uniform(-.6, .6) * (p < a), 0.25 - r, z), at(q + g.uniform(-.6, .6) * (q > b), 0.25 - r, z), r * g.uniform(0.985, 1.02), "log")
    sh = P.m("shade")                                  # dark core, so that no light falls through the joints
    panels = [(a - 1, b + 1, 0.3, 74.0)]
    for c0, c1, lo, hi in cuts:
        panels = [n for p, q, l, h in panels for n in (((p, c0 - 0.5, l, h), (c1 + 0.5, q, l, h), (c0 - 0.5, c1 + 0.5, l, lo), (c0 - 0.5, c1 + 0.5, hi + 1.0 if lo == 0 else hi, h)) if p < c0 < q else ((p, q, l, h),)) if n[3] - n[2] > 0.5]
    for p, q, lo, hi in panels:
        u, v = at(p, -r - 0.7, lo), at(q, -r + 0.7, hi); P.box(min(u[0], v[0]), max(u[0], v[0]), min(u[1], v[1]), max(u[1], v[1]), lo, hi, 0.1, sh)
    log(P, at(a - over - 2, 0.9 - r, 68.4), at(b + over + 2, 0.9 - r, 68.4), 4.7, "log", 16); log(P, at(a - over - 3, 1.2 - r, 76.0), at(b + over + 3, 1.2 - r, 76.0), 4.9, "log", 16)
    for t in spec["posts"][side]:
        t, z = t if isinstance(t, tuple) else (t, 0.05); log(P, at(t, 0.2, z), at(t, 0.2, 66.0), 3.1, "tan" if side in "NW" else "log", 14, 0.2)
    for k, w in enumerate(spec.get("windows", ())):     # same order as "windows" in remake/godot/rooms/room<N>.json: the leaves carry the number of their window
        if w[0] == side: window(P, at, *w[1:], k)
    if door:                                            # posts and lintel, both sides of the wall
        for t in (door[0] - 2.6, door[1] + 2.6):
            for d in (0.4, -2 * r + 0.4): log(P, at(t, d, 0.05), at(t, d, DOOR + 5.5), 2.7, "tan", 14, 0.15)
        for d in (0.9, -2 * r - 0.1): log(P, at(door[0] - 9.5, d, DOOR + 3.2), at(door[1] + 9.5, d, DOOR + 3.2), 3.3, "tan", 14, 0.2)
        for t in (door[0] - 2.6, door[1] + 2.6):      # lashing, as on the houses outside
            for k in range(3): P.tube([V3(at(t + 3.0 * math.cos(q), 0.4 + 3.0 * math.sin(q), DOOR - 2.6 - k * 0.95)) for q in np.linspace(0, tau, 19)[:-1]], 0.5, P.m("rope"), 7, closed=True)
    return P.done(sharp=60)

def window(P, at, t0, t1, z0, z1, nr):
    """shutter of five boards on two battens, hung under the upper log, pushed out at the foot by a stick; leaves outside"""
    g = P.rng; ang = math.radians(33); H = z1 - z0 - 0.6; s = lambda t, d, l: V3(at(t, -3.0 - l * math.sin(ang) - d * math.cos(ang), z1 - 0.8 - l * math.cos(ang) + d * math.sin(ang)))
    def plank(ta, tb, la, lb, da, db, wood):            # a board lying in the shutter: t across, l down from the hinge, d thickness to the outside
        c = [[[s(t, d, l) for l in (la, lb)] for d in (da, db)] for t in (ta, tb)]; o = g.uniform(0, 1); m = P.m(wood); mid = (s(ta, da, la) + s(tb, db, lb)) / 2
        for q in ((c[0][0][0], c[1][0][0], c[1][0][1], c[0][0][1]), (c[0][1][0], c[1][1][0], c[1][1][1], c[0][1][1]), (c[0][0][0], c[0][1][0], c[0][1][1], c[0][0][1]), (c[1][0][0], c[1][1][0], c[1][1][1], c[1][0][1]), (c[0][0][0], c[1][0][0], c[1][1][0], c[0][1][0]), (c[0][0][1], c[1][0][1], c[1][1][1], c[0][1][1])):
            q = list(q); w = (q[1] - q[0]).length; h = (q[3] - q[0]).length; n = (q[1] - q[0]).cross(q[2] - q[0]); uv = [(o, 0), (o, w / 32), (o + h / 32, w / 32), (o + h / 32, 0)]
            if n.dot(sum(q, V3((0, 0, 0))) / 4 - mid) < 0: q = q[::-1]; uv = uv[::-1]
            P.face(q, uv, m)
    for k in range(5): plank(t0 + 0.5 + g.uniform(-.15, .15), t1 - 0.5 + g.uniform(-.15, .15), H * k / 5 + 0.12, H * (k + 1) / 5 - 0.12, 0.0, 1.0, "tan")
    for t in (t0 + 2.6, t1 - 2.6): plank(t - 0.8, t + 0.8, 0.4, H - 0.4, -0.7, 0.0, "dark")
    for t in (t0 + 2.6, t1 - 2.6): P.tube([s(t, -0.2, -0.2) + (s(t + math.cos(a) * 1.1, math.sin(a) * 1.1, 0) - s(t, 0, 0)) for a in np.linspace(0, tau, 13)[:-1]], 0.35, P.m("rope"), 6, closed=True)
    P.tube([V3(at(t1 - 2.2, -4.2, z0 + 0.1)), s(t1 - 2.2, -0.9, H - 1.5)], 0.55, P.m("tan"), 8)
    gr = [P.custom(material("Window%d_leaf_%d" % (nr, k), Paint(8, 8, c, 16, 0.08, 40 + k).c, 0.8, double=True)) for k, c in enumerate(((44, 122, 38), (64, 150, 48), (28, 88, 32)))]
    for k in range(560):                                # a bush close to the wall outside
        t = g.uniform(t0 - 20, t1 + 8); z = g.uniform(z0 - 5, z0 + 21); d = -max(12.5, 9.5 + (z1 - z) * math.tan(ang) * (z > z0 + 2)) - g.uniform(0, 5); c = V3(at(t, d, z)); L = g.uniform(3.0, 5.2)
        ax = (V3(at(t + g.normal(0, 1), d + abs(g.normal(0, 0.9)) + 0.3, z + g.uniform(-1.1, 0.5))) - c).normalized(); sd = ax.cross(V3((0, 0, 1))).normalized(); up = sd.cross(ax); w = L * 0.24
        p = [c, c + ax * L * 0.45 + sd * w, c + ax * L - up * L * 0.18, c + ax * L * 0.45 - sd * w, c + ax * L * 0.5 + up * L * 0.10]; m = gr[g.choice(3, p=(.45, .35, .2))]
        for i in range(4): P.face([p[i], p[(i + 1) % 4], p[4]], [(.5, 0), (1, .5), (.5, .5)], m)
    q = [V3(at(t, -30.0, z)) for t, z in ((t0 - 60, z0 - 8), (t1 + 10, z0 - 8), (t1 + 10, z0 + 18), (t0 - 60, z0 + 18))]; P.face(q, [(0, 0), (1, 0), (1, 1), (0, 1)], gr[2])

def floor(name, spec, seed):
    """trodden earth: uneven in height by less than a unit, soft patches, specks and a few straws; the way out through the door as in the drawing"""
    x0, y0, x1, y1 = spec["inner"]; M = 2.0; w, h = x1 - x0 + 2 * M + spec["out"], y1 - y0 + 2 * M; P = Piece(name + "_Floor", seed); g = P.rng; px = 9
    p = Paint(w, h, (92, 59, 36), px, 0.045, seed); n1, n2, n3 = p.noise(26.0), p.noise(9.0), p.noise(2.6)
    p.c *= (1 + 0.17 * n1 + 0.11 * n2 + 0.05 * n3)[..., None]; warm = np.clip(0.5 * n2 + 0.6 * n3 + 0.05, 0, 1) * 0.38; p.c = p.c * (1 - warm[..., None]) + np.array([134., 82., 44.]) * warm[..., None]
    for k in range(900):                               # specks: orange crumbs, dark crumbs, small stones
        x, y = g.uniform(0, w), g.uniform(0, h); q = g.random(); p_ = [(142, 86, 44), (62, 40, 26), (104, 88, 74)][0 if q < .5 else 1 if q < .85 else 2]; j0, j1, i0, i1 = [int(max(0, v)) for v in ((x - 2) * px, (x + 2) * px, (y - 2) * px, (y + 2) * px)]
        X, Y = p.x[i0:i1, j0:j1], p.y[i0:i1, j0:j1]; r = g.uniform(0.12, 0.42); an = g.uniform(0, 3.14); dx, dy = X - x, Y - y; d = np.hypot((dx * math.cos(an) + dy * math.sin(an)) / g.uniform(1.0, 1.7), -dx * math.sin(an) + dy * math.cos(an)) - r; m = np.clip(0.5 - d / 0.3, 0, 1)[..., None] * 0.7
        p.c[i0:i1, j0:j1] = p.c[i0:i1, j0:j1] * (1 - m) + np.array(p_, float) * m
    mt = P.custom(material(name + "_earth", p.c, 0.96, normal=(n2 * 1.6 + n3 * 0.8) * 1.0)); X0, Y0 = x0 - M, -(y1 + M)
    def tile(xa, xb, ya, yb, nx, ny):                 # Blender y
        z = lambda x, y: -0.05 + 0.22 * math.sin(x * 0.11 + 1) * math.sin(y * 0.13)
        xs, ys = np.linspace(xa, xb, nx + 1), np.linspace(ya, yb, ny + 1); P.grid([[V3((x, y, z(x, y) - 0.25)) for x in xs] for y in ys], [[((x - X0) / w, (y - Y0) / h) for x in xs] for y in ys], mt)
        rim = [(x, ya) for x in xs] + [(xb, y) for y in ys[1:]] + [(x, yb) for x in xs[::-1][1:]] + [(xa, y) for y in ys[::-1][1:]]; dk = P.m("shade")
        P.grid([[V3((x, y, -7.0)) for x, y in rim], [V3((x, y, z(x, y) - 0.25)) for x, y in rim]], [[(i / 9, 0) for i in range(len(rim))], [(i / 9, .3) for i in range(len(rim))]], dk)
    tile(x0 - M, x1 + M, -(y1 + M), -(y0 - M), 32, 32); d = spec["door"]; tile(x1 + M, x1 + M + spec["out"], -(d[2] + 1.0), -(d[1] - 1.0), 6, 4)
    return P.done(sharp=70)

for k, (name, spec) in enumerate(SPECS.items()):
    floor(name, spec, 90 + k)
    for j, s in enumerate("NWSE"): wall(name, s, spec, 100 + 10 * k + j)
