#!/usr/bin/env python3
"""LIGHT SHAPE + remake base: the long wooden PIER of the Mercator harbour, rooms 493 / 494 / 495 (ship at the pier) and 496 (after the ship left)
(2026-12-04, user: 'der Steg muss jeweils ... noch die 3D-Form vom Steg hin'; HANDOFF NEXT -362).

Drawn in plane A of room 496 (remake/tools/rom_picture.py ROM 496 1220 520 360 220 DIR): a boardwalk two cells wide (cells x 45..46, y 23..40, the game's
walkable height 0) of planks lying ACROSS it (along x), every ~8 units, with dark gaps; round posts with knob tops every 64 units along the near (+x, camera)
edge and the far edge (only their knobs show above the deck); at the south end (y 624..656) a square platform one cell wider (x from 704) whose planks run
diagonally in four squares, on four corner posts.  The posts stand in the sea (the light's water at -22; drawn they end at the water line).
Projection: U = x - y + 1184, V = (x + y) / 2 - z (units; 16 = one cell).  Fitted on the pier's own plane A pixels (fit.py style: --fit prints the IoU).
GAME coordinates x east, y south, z up.  Run: python3 remake/recipes/pier_496.py --out DIR [--fit DIR_WITH_layerA.png]  -> pier_496.obj (our own geometry)."""
import json, math, os, sys

P = dict(xf=720.0, xn=752.0, top=1.0, th=2.0, pw=8.0, gap=1.2, y0=368.0, yp=624.0, y1=656.0,   # deck: far / near edge, top, plank thickness, plank pitch, gap, north end, platform start, south end
         sb=3.0, sh=3.0,                                            # stringers (beams under the planks along both edges): width, height
         pr=2.2, knob=2.4, kr=2.5, pxn=748.0, pxf=724.0, py0=379.0, pdy=64.0, pn=4,   # posts: radius, knob height above the deck, knob radius, x near / far, first y, spacing, count
         cb=1.6, cbh=3.0,                                            # cross beams: half width, height below the stringers
         fx0=704.0, cin=3.5,                                        # platform: west edge, corner post inset
         sea=-22.0)

def clip(poly, a, b, c):   # keep the part of a convex polygon with a x + b y <= c (Sutherland-Hodgman, one half plane)
    out = []
    for i in range(len(poly)):
        p0, p1 = poly[i], poly[(i + 1) % len(poly)]; d0 = a * p0[0] + b * p0[1] - c; d1 = a * p1[0] + b * p1[1] - c
        if d0 <= 0: out.append(p0)
        if (d0 < 0) != (d1 < 0) and d0 != d1:
            t = d0 / (d0 - d1); out.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t))
    return out

def build(p):
    V, F = [], []
    def v(q): V.append(tuple(q)); return len(V)
    def board(x0, x1, y0, y1, z0, z1, ch=0.45):   # a plank / beam with chamfered top edges (no sharp box: a soft light edge on the deck)
        c = min(ch, (x1 - x0) / 4, (y1 - y0) / 4)
        b = [v((x0, y0, z0)), v((x1, y0, z0)), v((x1, y1, z0)), v((x0, y1, z0))]
        m = [v((x0, y0, z1 - c)), v((x1, y0, z1 - c)), v((x1, y1, z1 - c)), v((x0, y1, z1 - c))]
        t = [v((x0 + c, y0 + c, z1)), v((x1 - c, y0 + c, z1)), v((x1 - c, y1 - c, z1)), v((x0 + c, y1 - c, z1))]
        F.extend([(b[0], b[2], b[1]), (b[0], b[3], b[2]), (t[0], t[1], t[2]), (t[0], t[2], t[3])])
        for i in range(4):
            j = (i + 1) % 4
            F.extend([(b[i], b[j], m[j]), (b[i], m[j], m[i]), (m[i], m[j], t[j]), (m[i], t[j], t[i])])
    def post(x, y, z0, z1, r, kr, kh, n=14):   # round post with a domed knob on top
        ring = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
        a = [v((x + r * c, y + r * s, z0)) for c, s in ring]; b = [v((x + r * c, y + r * s, z1)) for c, s in ring]
        ca = v((x, y, z0))
        for i in range(n):
            j = (i + 1) % n; F.extend([(a[i], a[j], b[j]), (a[i], b[j], b[i]), (ca, a[j], a[i])])
        rows = [(z1, kr * 0.85), (z1 + kh * 0.35, kr), (z1 + kh * 0.75, kr * 0.8), (z1 + kh, kr * 0.3)]
        prev = b
        for z, rr in rows:
            cur = [v((x + rr * c, y + rr * s, z)) for c, s in ring]
            for i in range(n):
                j = (i + 1) % n; F.extend([(prev[i], prev[j], cur[j]), (prev[i], cur[j], cur[i])])
            prev = cur
        tp = v((x, y, z1 + kh + 0.2))
        for i in range(n): F.append((prev[i], prev[(i + 1) % n], tp))
    top, th = p["top"], p["th"]; zb = top - th
    # planks across the boardwalk
    y = p["y0"]
    while y < p["yp"] - 0.5:
        y2 = min(y + p["pw"] - p["gap"], p["yp"]); board(p["xf"], p["xn"], y, y2, zb, top); y += p["pw"]
    # stringers under both edges, the whole length (the platform included)
    for x0 in (p["xf"], p["xn"] - p["sb"]):
        board(x0, x0 + p["sb"], p["y0"], p["y1"], zb - p["sh"], zb, ch=0.3)
    # platform (measured on the drawing): four 16 x 16 squares (x xs..xn, y yp..y1) of boards laid as CONCENTRIC SQUARE FRAMES, a little higher
    # towards the middle (the drawn diamonds with rings); west of them a strip (x fx0..xs) of planks across it with a round log along its west edge
    xs = p["xn"] - 32.0
    for qx in (xs, xs + 16.0):
        for qy in (p["yp"], p["yp"] + 16.0):
            for k, (i0, i1) in enumerate(((0.0, 2.6), (2.9, 5.3), (5.6, 8.0))):
                zt = top + 0.25 * k; o0, o1 = i0, i1   # one frame = 4 boards
                board(qx + o0, qx + 16 - o0, qy + o0, qy + o1, zb, zt); board(qx + o0, qx + 16 - o0, qy + 16 - o1, qy + 16 - o0, zb, zt)
                board(qx + o0, qx + o1, qy + o1, qy + 16 - o1, zb, zt); board(qx + 16 - o1, qx + 16 - o0, qy + o1, qy + 16 - o1, zb, zt)
    y = p["yp"]
    while y < p["y1"] - 0.5:
        board(p["fx0"] + 2.5, xs, y, min(y + p["pw"] - p["gap"], p["y1"]), zb, top); y += p["pw"]
    n = 14; ring = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]   # the log along the strip's west edge
    lr = 2.0; a = [v((p["fx0"] + lr + lr * c, p["yp"], top - lr + lr * s_)) for c, s_ in ring]; b = [v((p["fx0"] + lr + lr * c, p["y1"], top - lr + lr * s_)) for c, s_ in ring]
    ca = v((p["fx0"] + lr, p["yp"], top - lr)); cb = v((p["fx0"] + lr, p["y1"], top - lr))
    for i in range(n):
        j = (i + 1) % n; F.extend([(a[i], b[j], a[j]), (a[i], b[i], b[j]), (ca, a[j], a[i]), (cb, b[i], b[j])])
    # cross beams under the deck at every post line (drawn as the dark wedge left of each near post), the platform's two post lines too
    ys = [p["py0"] + i * p["pdy"] for i in range(int(p["pn"]))]
    for yy in ys: board(p["xf"] - 0.5, p["xn"] + 0.5, yy - p["cb"], yy + p["cb"], zb - p["sh"] - p["cbh"], zb - p["sh"], ch=0.3)
    for yy in (p["yp"], p["yp"] + 16.0): board(p["fx0"], p["xn"] + 0.5, yy - p["cb"], yy + p["cb"], zb - p["cbh"], zb, ch=0.3)   # under the platform's post lines
    for xx in (p["xn"] - 32.0, p["xn"] - 16.0): board(xx - p["cb"], xx + p["cb"], p["yp"], p["y1"], zb - p["cbh"], zb, ch=0.3)
    # posts: along both edges every pdy, the platform's four corners
    for i in range(int(p["pn"])):
        yy = p["py0"] + i * p["pdy"]
        post(p["pxn"], yy, p["sea"] - 2, top, p["pr"], p["kr"], p["knob"]); post(p["pxf"], yy, p["sea"] - 2, top, p["pr"], p["kr"], p["knob"])
    for x_, y_ in ((p["xn"] - 32.0, p["y1"]), (p["xn"] - 16.0, p["y1"]), (p["xn"], p["yp"] + 16.0), (p["xn"], p["yp"])):   # the platform's posts stand where the squares meet
        post(x_, y_, p["sea"] - 2, top, p["pr"], p["kr"], p["knob"])   # on its south and east edge (measured U 1262 / 1298 / 1245 / 1315 at the same V)
    return V, F

def write(path, V, F):
    with open(path, "w") as f:
        f.write("# pier_496 (remake/recipes/pier_496.py), game coordinates\n")
        for q in V: f.write("v %.4f %.4f %.4f\n" % q)
        for q in F: f.write("f %d %d %d\n" % q)
    print("%s: %d vertices, %d triangles" % (path, len(V), len(F)))

if __name__ == "__main__":
    P.update(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pier_496_params.json"))))   # the fitted values (pier_fit.py, IoU 0.941 on room 496)
    if "--params" in sys.argv: P.update(json.load(open(sys.argv[sys.argv.index("--params") + 1])))
    out = sys.argv[sys.argv.index("--out") + 1]; os.makedirs(out, exist_ok=True)
    write(os.path.join(out, "pier_496.obj"), *build(P))
