#!/usr/bin/env python3
"""LIGHT SHAPE: the big LEANING cliff of room 489 (behind the boatman's hut), 2026-11-30 (GitHub #21: straight vertical shadow edge on the sea at U 1200).
STATUS 2026-12-01: in the game data (landstalker/data/proxies/cliff_489_lean.obj, mesh cells 11..17 x 16..33, floor 0) with the sea at 0, user OK, not played (HANDOFF 0a578).
The filled water cells (15..17, 16) inside the rectangle need their own water op (one stayed as an 8 unit step in the test programs).

Problem: the light has a vertical box (collision x 16..17, y 17..32, 96 high) and behind it a flat plateau at 96 (void cells): most of the drawn rock is read as a FLOOR,
the box's corner (18, 17) stands in front of drawn sea (the drawn rock leans back there).
Measured (romrender picture, U = 16 (x - y) + 1184, V = 8 (x + y) - z; scratch ~/Project-Friday-Test/lktest/fels489):
  * ONE face only: its foot is the straight line x = 18 on the grass (z 16) up to (944, 390) = (18, 33), and the foam line x = 17.9 on the sea at z 0 up to (1200, 280) = (18, 17).
  * right outline 16 px across per 40 down, left outline 16 per 32 (exact tile periods).
  * The picture cannot tell a leaning face from an upright one with slanted ends.  Chosen: LEANING, because the steps on the same kind of rock in room 468 rise about 29 units
    per cell (rough), and one slope fits both outlines when the ends flare a little (24 and 32 units per cell with ends on fixed y, 29 lies between).
Model: x = 17.9 at the foot (the foam line), above z 4 x = 17.9 - K (z - 4) (rounded knee), ends y = 17 - MR (z - 4) and 33 + ML (z - 4), flat top TOP, vertical back.  The right end follows
the drawn steps where it borders the sea (a straight end left slivers of drawn water on the rock = a thin bright strip); the rest is straight.  K = 1 cell per 28 units (close to room 468); knee, MR, ML
fitted on the two outlines (rms about 1.5 / 2.2 px), TOP = median height of the drawn top edge (166..168).
Run: python3 remake/recipes/proxy_cliff_489.py --out DIR  -> cliff_489_lean.obj (our own geometry)."""
import os, sys
K, MR, ML, TOP = 1 / 28.0, 0.0024, 0.0024, 167.0      # cells per unit of height; top height
Z0, ZK, XF, YR, YL, BACK, R = -8.0, 4.0, 17.9, 17.0, 33.0, 1.0, 4.0     # bottom, knee height, foot plane, ends, thickness of the flat top (cells), rounding of the knee (units)


def up(z):
    """max(z - ZK, 0) with a rounded knee"""
    d = z - ZK
    return 0.0 if d <= -R else (d if d >= R else (d + R) ** 2 / (4 * R))


def front(z): return XF - K * up(z)
SIL = [(160, 1152), (162, 1152), (164, 1152), (166, 1152), (168, 1152), (170, 1156), (172, 1157), (174, 1158), (176, 1159), (178, 1159), (180, 1160), (182, 1161), (184, 1163), (186, 1165), (188, 1165), (190, 1165), (192, 1166), (194, 1168), (196, 1168), (198, 1168), (200, 1168), (202, 1168), (204, 1168), (206, 1168), (208, 1168), (210, 1172), (212, 1173), (214, 1174), (216, 1175), (218, 1175), (220, 1176), (222, 1177), (224, 1179), (226, 1181), (228, 1181), (230, 1181), (232, 1182), (234, 1183), (236, 1183), (238, 1184), (240, 1184), (242, 1184), (244, 1184), (246, 1184), (248, 1184), (250, 1188), (252, 1189), (254, 1190), (256, 1191), (258, 1191), (260, 1192), (262, 1193), (264, 1195), (266, 1197), (268, 1197), (270, 1197), (272, 1198), (274, 1200), (276, 1200), (278, 1200)]   # (V, U): the first drawn water pixel right of the rock (the innermost of 3 rows), every 2 rows
INSET = 0.75   # px: the shape ends this far BEHIND the drawn edge (user 2026-11-30: 'der Schatten kann einfach hinter der 3D-Form liegen'): water and its shadow run on under the
               # drawn rim; an edge exactly on the drawing leaves drawn water pixels on the bright rock = a light seam


def _end():
    out = []
    for V, U in SIL:
        d = (U - INSET - 1184) / 16.0; lo, hi = 0.0, TOP
        g = lambda z: 8 * (2 * front(z) - d) - (V + 0.5) - z
        for _ in range(60):
            mid = (lo + hi) / 2
            if g(lo) * g(mid) <= 0: hi = mid
            else: lo = mid
        z = (lo + hi) / 2; out.append((z, front(z) - d))
    return sorted(out)
END = _end()


def yr(z):
    """right end: the drawn steps where the sea is behind it, else the fitted straight line (blended over 6 units)"""
    s = YR - MR * up(z)
    if z <= END[0][0]: return END[0][1] if z > END[0][0] - 1.0 else s
    if z >= END[-1][0] + 6.0: return s
    if z >= END[-1][0]: t = (z - END[-1][0]) / 6.0; return END[-1][1] * (1 - t) + s * t
    for (a, p), (b, q) in zip(END, END[1:]):
        if z <= b: return p + (q - p) * (z - a) / (b - a) if b > a else q
def yl(z): return YL + ML * up(z)


def build():
    zs = [Z0] + [ZK - R + 1.0 * i for i in range(9)] + [ZK + R + 10.0 * i for i in range(1, 15)]
    zs += [z for z, _ in END] + [END[-1][0] + 6.0]
    zs = sorted({round(z, 3) for z in zs if z < TOP}); zs = [z for i, z in enumerate(zs) if i == 0 or z - zs[i - 1] > 0.05] + [TOP]; xb = front(TOP) - BACK
    V, F = [], []; ny = 8
    def ring(z):
        a, b, x = yr(z), yl(z), front(z); r = [(x, a + (b - a) * i / ny) for i in range(ny + 1)] + [(xb, b - (b - a) * i / ny) for i in range(ny + 1)]
        n = len(V); V.extend((16 * p, 16 * q, z) for p, q in r); return list(range(n, n + len(r)))
    rings = [ring(z) for z in zs]; m = len(rings[0])
    for p, q in zip(rings, rings[1:]):
        for i in range(m): j = (i + 1) % m; F.append((p[i], p[j], q[j])); F.append((p[i], q[j], q[i]))
    for i in range(ny):      # bottom and top
        b, t = rings[0], rings[-1]; c, d = 2 * ny + 1 - i, 2 * ny - i
        F += [(b[i], b[c], b[d]), (b[i], b[d], b[i + 1]), (t[i], t[i + 1], t[d]), (t[i], t[d], t[c])]
    return V, F


def check(V, F):
    from collections import Counter
    E = Counter((t[i], t[(i + 1) % 3]) for t in F for i in range(3)); bad = sum(1 for e, n in E.items() if n != 1 or E.get((e[1], e[0]), 0) != 1)
    vol = sum(a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0]) for a, b, c in ((V[t[0]], V[t[1]], V[t[2]]) for t in F)) / 6
    print("cliff_489_lean: %d vertices, %d triangles, open / doubled edges %d (0 = closed), volume %.0f (> 0 = faces outwards), x %.2f..%.2f cells, y %.2f..%.2f, top %.0f" % (
        len(V), len(F), bad, vol, min(v[0] for v in V) / 16, max(v[0] for v in V) / 16, min(v[1] for v in V) / 16, max(v[1] for v in V) / 16, TOP))
    return not bad and vol > 0


if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--out") + 1]; os.makedirs(out, exist_ok=True); V, F = build(); ok = check(V, F)
    with open(os.path.join(out, "cliff_489_lean.obj"), "w") as f:
        f.write("# room 489 leaning cliff (remake/recipes/proxy_cliff_489.py), GAME coordinates x east, y south, z up\n")
        for v in V: f.write("v %.4f %.4f %.4f\n" % v)
        for t in F: f.write("f %d %d %d\n" % tuple(i + 1 for i in t))
    sys.exit(0 if ok else 1)
