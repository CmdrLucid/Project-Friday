#!/usr/bin/env python3
"""LIGHT SHAPE: the RIG of the ship (sail, yard, mast with its head), rooms 493 / 494 / 495 / 497 (2026-12-04, user rec_20261204_1342 frame 3750: 'beim Segel' -
a vertical light / dark strip right of the sail).  Replaces the 2026-11-08 sail (8 flat 4 unit plates, x 576..688, z 56..232: 12 units too far right on the
screen, the left 10 px of the drawn cloth missing, top 20 units too low, no yard) and the mast of ship_493.obj (remake/recipes/proxy_ship_493.py).

Measured on the room picture (rooms 493..495 share it; cloth = colours 216,216,216 + 144,144,144, the biggest connected area, holes filled; projection
U = x - y + 1184, V = (x + y) / 2 - z, units; 16 = 1 cell) on the plane y = 708 (just in front of the mast):
  * the BOTTOM edge is level at z ~55 (53..57 along x; it only looks slanted in the picture), its LEFT corner rounds up (x 572: 64, 568: 78, 564: 92);
  * the TOP edge hangs from the yard at ~251 with the drawn folds between the ties: 248 .. 256, one fold every 32 units;
  * the LEFT edge bellies out (the wind): x 578 at the bottom, 564 from z 108 to 188, 578 at the top; the RIGHT edge is almost straight (667..675);
  * the YARD (gold, 4..5 px) lies along the top edge at z ~252, from x ~571 to ~686 (the dark end caps);
  * the MAST: body 22 px wide below the head (r 7.5, centre U 1105), head ring 28 px wide (r 10) at z 270..276, cone tip z 288.
CLOTH = upright PLATES, one per 2 unit strip along x, 4 deep (y 706..710), flat top / bottom faces (the construction the light handles well), each with the
z range of the measured outline at its strip; the plates step towards the camera ALONG THE VIEW RAY (1, 1, 1) by up to BULGE (a bellied sail, the same picture).
Each plate is a parallelogram in plan (front (x, 710), back (x - 6, 704)): its ends are seen edge-on, the stack's outline is exactly the measured cloth (INSET in).  The cloth stays inside the op cells x 35..42, y 44.
YARD + MAST after 'g nofield': real GPU surfaces / shadow casters without a 4 unit light field stamp (thin poles: in the field they darkened the cloth by the
room light's AO, which does not know that the mast stands BEHIND the cloth).
History 2026-12-04 (do not repeat): v1..v5 built the cloth as a thin double SHEET: (1) front / back 2 apart along the view ray fought in the GPU model buffer
(dark patch with a jagged edge); (2) 2 deep: the field samples sub column centres, the bulge pushed the sheet between centres (straight light edge); (3) a
bulge reaching the next row of sub columns made floating part slabs the AO darkened (band in front of the mast); (4) even flat, a sheet left half the cloth
AO-dark while the old plates were lit (test: old sail + new hull = all lit) -> plates.
Op: mesh + air (the light passes below the cloth).  GAME coordinates x east, y south, z up.
Run: python3 remake/recipes/sail_493.py --out DIR [--check]  -> DIR/ship_493_sail.obj (our own geometry); --check projects the triangles into the
room picture and counts pixels (needs the ROM, local only)."""
import math, os, sys

Y = 708.0                       # middle of the cloth plates (y 706..710; the tables were measured on this plane)
BULGE = 2.0                     # the plates step towards the camera along the view ray by up to BULGE in the middle (bellied sail, the same picture)
DEPTH = 6.0                     # plate depth (front y 710 + b, back 704 + b, b <= BULGE = 2): the plates always hold the sub column centres of BOTH rows y 706 / 710,
#   like the 2026-11-08 plates (a cloth in ONE row left half of it AO-dark, v10 / v11 / a 4 deep parallelogram with the bulge)
AHEAD = 4.0                     # all plates 4 units along the view ray (the same picture): front y 714 + b, back 708 + b = the light field rows y 708 / 712
#   (in rows 704 / 708 the room light's AO left the cloth's right part dark with a vertical edge, user 2026-12-04 'die Kanten sind noch nicht gut')
INSET = 0.75                    # (MODELING_LESSONS: at the water a light shape ends about 0.75 px behind the drawn edge)
# measured edge tables (see above): left / right edge x per z, bottom / top z per x
LEFT = [(52, 578), (60, 575), (68, 573), (76, 571), (84, 568), (92, 567), (100, 566), (108, 564), (188, 564), (196, 565), (204, 566), (212, 568),
        (220, 570), (228, 572), (236, 574), (244, 575), (252, 578)]
RIGHT = [(52, 675), (60, 674), (68, 672), (76, 670), (84, 669), (100, 668), (108, 667), (180, 667), (188, 668), (204, 669), (220, 670), (228, 671), (236, 672),
         (244, 674), (252, 675)]
BOT = [(564, 92), (568, 78), (572, 64), (576, 56), (580, 54), (676, 55)]
ZTOP0, FOLD, FOLDP = 252.0, 3.5, 32.0   # top edge 248..256 = 252 +- 3.5 * cos, one fold every 32 units
YARD = dict(x0=571.0, x1=686.0, z=252.0, r=2.5)   # centre measured on the gold run: z 251 (U 1062), 252.5 (U 1110), 251.5 (U 1134); end caps U 1045 / 1166
MAST = dict(cx=623.5, cy=702.5, r=7.5, z0=32.0, z1=272.0, ring_r=10.0, ring_z=(270.0, 276.0), tip=288.0)


def interp(tab, v):
    if v <= tab[0][0]: return float(tab[0][1])
    for (a, fa), (b, fb) in zip(tab, tab[1:]):
        if v <= b: return fa + (fb - fa) * (v - a) / float(b - a)
    return float(tab[-1][1])


def ztop(x): return ZTOP0 + FOLD * math.cos(2 * math.pi * (x - 606.0) / FOLDP)
def zbot(x): return interp(BOT, x)


def cloth(n_t=48, n_s=56):
    """front grid P[t][s] = (x, y, z) of the cloth, BEFORE AHEAD (front y 710 + b).  Front x = the plane-708 x + 2 (the back, DEPTH along (-1, -1, 0), lies at the
    same U: its side edges are seen edge-on); front z: bottom = the drawn bottom + 2 (V of the front edge), top = the drawn top - (DEPTH - 2) (the back edge of the
    top face meets the drawn top); left / right edge per row from the measured edges (INSET in; the drawn last column u covers U .. u + 1)"""
    P = []
    for i in range(n_t + 1):
        t = i / float(n_t); zn = 55.0 + t * (252.0 - 55.0)
        xl, xr = interp(LEFT, zn) + 2.0 + INSET, interp(RIGHT, zn) + 1.0 + 2.0 - INSET
        row = []
        for j in range(n_s + 1):
            sx = j / float(n_s); x = xl + sx * (xr - xl); x7 = x - 2.0
            zb, zt = zbot(x7) + 2.0, ztop(x7) - (DEPTH - 2.0)
            z = zb + t * (zt - zb)
            b = BULGE * math.sin(math.pi * min(max((x7 - 564.0) / 112.0, 0.0), 1.0)) * math.sin(math.pi * t) ** 0.7
            row.append((x + b, Y + 2.0 + b, z + b))
        P.append(row)
    return P


NOFIELD_F0 = None


def build():
    global NOFIELD_F0
    V, F = [], []
    def v(q): V.append(q); return len(V)
    P = cloth(); nt, ns = len(P) - 1, len(P[0]) - 1   # ONE closed piece (v8: separate plates left cracks the light saw through = picket stripes)
    D = DEPTH; A = AHEAD
    front = [[v((q[0] + A, q[1] + A, q[2] + A)) for q in row] for row in P]
    back = [[v((q[0] + A - D, q[1] + A - D, q[2] + A)) for q in row] for row in P]
    for i in range(nt):
        for j in range(ns):
            a, b, c, d = front[i][j], front[i][j + 1], front[i + 1][j + 1], front[i + 1][j]
            F.extend([(a, c, b), (a, d, c)])            # outward +y
            a, b, c, d = back[i][j], back[i][j + 1], back[i + 1][j + 1], back[i + 1][j]
            F.extend([(a, b, c), (a, c, d)])            # outward -y
    edge = [(0, j) for j in range(ns + 1)] + [(i, ns) for i in range(1, nt + 1)] + [(nt, j) for j in range(ns - 1, -1, -1)] + [(i, 0) for i in range(nt - 1, 0, -1)]
    for k in range(len(edge)):
        (i0, j0), (i1, j1) = edge[k], edge[(k + 1) % len(edge)]
        F.extend([(front[i0][j0], front[i1][j1], back[i1][j1]), (front[i0][j0], back[i1][j1], back[i0][j0])])
    NOFIELD_F0 = len(F)
    def tube(cx, cy, r0, r1, z0, z1, n=20, axis="z"):
        def p(r, k, t):
            c, s = r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)
            return (cx + c, cy + s, t) if axis == "z" else (t, cy + c, cx + s)   # axis x: (x = t, y = cy + c, z = cx + s), cx = the tube's z
        r0s = [v(p(r0, k, z0)) for k in range(n)]; r1s = [v(p(max(r1, 0.01), k, z1)) for k in range(n)]
        c0 = v((cx, cy, z0) if axis == "z" else (z0, cy, cx)); c1 = v((cx, cy, z1) if axis == "z" else (z1, cy, cx))
        for k in range(n):
            m = (k + 1) % n
            F.extend([(r0s[k], r0s[m], r1s[m]), (r0s[k], r1s[m], r1s[k]), (c0, r0s[m], r0s[k]), (c1, r1s[k], r1s[m])])
    tube(YARD["z"], Y, YARD["r"], YARD["r"], YARD["x0"], YARD["x1"], n=16, axis="x")   # the yard along x
    m = MAST
    tube(m["cx"], m["cy"], m["r"], m["r"], m["z0"], m["z1"]); tube(m["cx"], m["cy"], m["ring_r"], m["ring_r"], m["ring_z"][0], m["ring_z"][1])
    tube(m["cx"], m["cy"], m["ring_r"], 0.0, m["ring_z"][1], m["tip"])
    return V, F


def write(path, V, F):
    with open(path, "w") as f:
        f.write("# light shape: ship rooms 493..497, the rig: sail plates + yard + mast (op mesh + air) (remake/recipes/sail_493.py). GAME coordinates x east, y south, z up, world units.\n")
        f.write("# our own geometry measured on the original picture; read by landstalker/tools/patch_lights.py via data/light_proxies.json (op 'mesh').\n")
        for q in V: f.write("v %.3f %.3f %.3f\n" % q)
        for i, q in enumerate(F):
            if i == NOFIELD_F0: f.write("g nofield\n")   # yard + mast: GPU surfaces / shadow casters only (no 4 unit light field stamp)
            f.write("f %d %d %d\n" % q)
    xs, ys, zs = [q[0] for q in V], [q[1] for q in V], [q[2] for q in V]
    print("%s: %d vertices, %d triangles, %d cloth rows, x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f" % (path, len(V), len(F), len(cloth()), min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))


def check(V, F):
    """project the triangles (pixel = its upper left corner, MODELING_LESSONS) and compare with the drawn cloth; the yard / mast are gold (don't care)"""
    import numpy as np
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "landstalker", "tools")); sys.argv = sys.argv[:1]
    import waterray as wr, phantomcheck
    from scipy import ndimage
    rgb, mask = phantomcheck.picture(wr.ROM, 495); a = rgb.astype(int)
    cloth = ((a[..., 0] == 216) & (a[..., 1] == 216) & (a[..., 2] == 216)) | ((a[..., 0] == 144) & (a[..., 1] == 144) & (a[..., 2] == 144))
    sub = np.zeros_like(cloth); sub[364:684, 1016:1196] = cloth[364:684, 1016:1196]
    lab, n = ndimage.label(sub); S = lab == 1 + int(np.argmax(ndimage.sum(sub, lab, range(1, n + 1)))); S = ndimage.binary_fill_holes(S)
    sea = ((a[..., 0] == 0) & (a[..., 1] == 72) & (a[..., 2] == 108)) | ((a[..., 0] == 36) & (a[..., 1] == 108) & (a[..., 2] == 144)) | ((a[..., 0] == 72) & (a[..., 1] == 216) & (a[..., 2] == 252))
    M = np.zeros(S.shape, bool); vv, uu = np.mgrid[340:700, 1016:1196]
    for t in F:
        P = [(V[k - 1][0] - V[k - 1][1] + 1184.0, (V[k - 1][0] + V[k - 1][1]) / 2.0 - V[k - 1][2]) for k in t]
        (x1, y1), (x2, y2), (x3, y3) = P
        d = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
        if abs(d) < 1e-9: continue
        l1 = ((y2 - y3) * (uu - x3) + (x3 - x2) * (vv - y3)) / d; l2 = ((y3 - y1) * (uu - x3) + (x1 - x3) * (vv - y3)) / d
        M[340:700, 1016:1196] |= (l1 >= 0) & (l2 >= 0) & (1 - l1 - l2 >= 0)
    inter = int((M & S).sum())
    print("check: cloth %d px, rig %d px, cloth covered %d (missed %d), rig over the drawn SEA %d px" % (int(S.sum()), int(M.sum()), inter, int((~M & S).sum()), int((M & sea).sum())))
    return M, S


if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--out") + 1]; os.makedirs(out, exist_ok=True)
    V, F = build(); write(os.path.join(out, "ship_493_sail.obj"), V, F)
    if "--check" in sys.argv: check(V, F)
