#!/usr/bin/env python3
"""LIGHT SHAPE (user OK on the clay preview 2026-11-30): the small wooden DOCK of the Ryuma raft pier, room 183 (2026-11-30, user: 'in diesen Kacheln sieht man noch Wasser').

Before this shape the light had a solid 16 high box on the two dock cells (39,39) (39,40) and on the invisible barrier cell (40,39), where the picture shows open water.
Measured on the room picture (projection U = x - y + 1184, V = (x + y) / 2 - z, units; 16 = 1 cell):
  * FOUR round logs side by side along x (x 624..640), one every 8 units in y: the end discs lie at U 1172 / 1180 / 1188 / 1196 = y 652 / 644 / 636 / 628 on x 640;
  * TWO posts under the logs 2 and 4 (counted from the bank; centres U 1178 / 1194), 16 apart in y, 8 apart in V = the same height; nothing else is drawn under the deck;
  * height, log radius, length and the posts are FITTED on the dock's own 714 pixels (overlap IoU 0.986: 10 px only in the model, 0 only in the drawing).
The drawn post feet end below the light's water level (8): as drawn, the rest stands under the water surface.
Not drawn = not in the light variant: posts on the far side.  The water floor at 8 is part of the OBJ (a 'surface' mesh owns its cells, like bridge_737).
GAME coordinates x east, y south, z up.  Run: python3 remake/recipes/dock_183.py --out DIR  -> dock_183.obj (our own geometry)."""
import math, os, sys
YC = [628.0, 636.0, 644.0, 652.0]
P = dict(x0=625, x1=639.625, zc=14.5, ry=4.25, rz=3.5, px=637, py=-1, pr=1.4, foot=1.5)   # fitted on the drawn dock pixels
POSTY = [628.0, 644.0]
WATER = 8.0
CELLS = (624.0, 640.0, 624.0, 656.0)


def build(p, floor=True, n=20):
    V, F = [], []
    def v(q): V.append(q); return len(V)
    def tube(ring0, ring1):                         # closed tube between two rings (same order), end caps as fans
        m = len(ring0); a = [v(q) for q in ring0]; b = [v(q) for q in ring1]
        ca = v(tuple(sum(q[i] for q in ring0) / m for i in range(3))); cb = v(tuple(sum(q[i] for q in ring1) / m for i in range(3)))
        for i in range(m):
            j = (i + 1) % m
            F.append((a[i], a[j], b[j])); F.append((a[i], b[j], b[i])); F.append((ca, a[j], a[i])); F.append((cb, b[i], b[j]))
    for yc in YC:
        ring = [(math.cos(2 * math.pi * (i + .5) / n), math.sin(2 * math.pi * (i + .5) / n)) for i in range(n)]
        tube([(p["x0"], yc + p["ry"] * c, p["zc"] + p["rz"] * s) for c, s in ring], [(p["x1"], yc + p["ry"] * c, p["zc"] + p["rz"] * s) for c, s in ring])
    for yc in (y + p["py"] for y in POSTY):
        ring = [(math.cos(2 * math.pi * i / 12), math.sin(2 * math.pi * i / 12)) for i in range(12)]
        tube([(p["px"] + p["pr"] * c, yc + p["pr"] * s, p["foot"]) for c, s in ring], [(p["px"] + p["pr"] * c, yc + p["pr"] * s, p["zc"]) for c, s in ring])
    if floor:
        a, b, c, d = [v((x, y, WATER)) for x, y in ((CELLS[0], CELLS[2]), (CELLS[1], CELLS[2]), (CELLS[1], CELLS[3]), (CELLS[0], CELLS[3]))]
        F.append((a, b, c)); F.append((a, c, d))
    return V, F


def write(path, V, F):
    with open(path, "w") as f:
        f.write("# dock_183 (remake/recipes/dock_183.py)\n")
        for q in V: f.write("v %.4f %.4f %.4f\n" % q)
        for q in F: f.write("f %d %d %d\n" % q)
    print("%s: %d vertices, %d triangles" % (path, len(V), len(F)))


if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--out") + 1]
    os.makedirs(out, exist_ok=True)
    write(os.path.join(out, "dock_183.obj"), *build(P))
    if "--nofloor" in sys.argv: write(os.path.join(out, "dock_183_only.obj"), *build(P, floor=False))
