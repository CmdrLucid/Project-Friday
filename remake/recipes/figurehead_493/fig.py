#!/usr/bin/env python3
"""fig.py WORKDIR : the ship figurehead of rooms 493..497 as a real 3D figure (2026-12-04, user: 'eine gefluegelte Frauenfigur, Kopf nach vorne zum Meer,
beide Arme angewinkelt und nach oben, nebeneinander, ein Schwert in den Haenden, ein Fluegel nach hinten zum Boot, das Gewand fliesst nach hinten unten').
Replaces the plain cylinder of proxy_ship_493.py (r 7, z 22..64: its thin shape let the light past below the statue foot, HANDOFF 0a625).

Pipeline (all local in WORKDIR, recipe only in git):
  1. mask.py WORKDIR           -> WORKDIR/mask.json (the statue's own pixels, from the user's ROM)
  2. fig.py WORKDIR            -> WORKDIR/parts.json (metaball parts) -> Blender (../church_angel_sculpt/mb_blender.py) -> WORKDIR/raw.obj
                                  -> kept inside the drawn outline (smooth mask, like church_angel_sculpt/post.py) -> WORKDIR/fig.obj + projection check
  3. copy WORKDIR/fig.obj to landstalker/data/proxies/ship_493_fig.obj (op mesh + air in data/light_proxies.json, rooms 493..497)

Placement: the figure's symmetry plane is x = X0 (just starboard of the stem, like the old cylinder at x 648), she faces +y (the sea, picture lower left).
Every part is given by its PICTURE point (U, V) on that plane + an offset across it (dx): x = X0 + dx, y = X0 - U + 1184 (+ dx), z = (x + y) / 2 - V,
so the drawing decides where things are and only the depth across the plane is chosen.  Sizes in units (a ball of radius R covers ~2.8 R picture px wide)."""
import json, math, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
W = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/Project-Friday-Test/lktest/fig493")
X0 = 646.0

def P(U, V, dx=0.0, side=0.0):   # picture point on the plane x = X0, moved by dx ALONG THE VIEW RAY (1, 1, 1: same picture point, nearer the camera)
    # and by `side` across the figure (+x, her left; the picture moves by side, side / 2): world (x, y, z)
    x = X0 + dx; y = X0 - U + 1184 + dx; z = (x + y) / 2 - V
    return [x + side, y, z]

def ball(U, V, r, dx=0.0, side=0.0, **k):
    e = {"type": "BALL", "co": P(U, V, dx, side), "radius": r / 0.575}; e.update(k); return e
def ell(U, V, r, sx, sy, sz, dx=0.0):   # ellipsoid: surface radii r * (sx, sy, sz) along x, y, z
    return {"type": "ELLIPSOID", "co": P(U, V, dx), "radius": r / 0.575, "size": [sx, sy, sz]}
def chain(pts, dx=0.0, side=0.0):   # [(U, V, r), ...] -> balls every ~1 unit along the polyline (a smooth limb / robe stream)
    out = []
    for (u0, v0, r0), (u1, v1, r1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(u1 - u0, v1 - v0) / max(0.25, 0.35 * min(r0, r1))))   # dense: no beads
        for i in range(n):
            t = i / n; out.append(ball(u0 + (u1 - u0) * t, v0 + (v1 - v0) * t, r0 + (r1 - r0) * t, dx, side))
    u, v, r = pts[-1]; out.append(ball(u, v, r, dx, side)); return out

def parts():
    body = []
    body += [ell(990.5, 678.5, 3.2, 1.0, 1.0, 1.15), ball(988, 679.5, 1.5), ball(988.6, 682, 1.3)]   # head (V 674..684), face (nose / chin) forward
    body += [ball(994.5, 679, 2.2), ball(994.5, 682.5, 1.8), ball(995.5, 676.8, 1.7)]     # hair put up, a knot at the back of the head (user's picture 2026-12-04)
    body += chain([(991.5, 684, 2.2), (993, 686, 2.0)])                               # neck
    body += chain([(994, 688, 4.6), (996, 694, 5.0), (998, 699, 5.0)])                # torso, leaning forward
    for sd in (-1.0, 1.0):                                                            # both arms bent, the hands together before the chest holding the spear
        body += chain([(994 - sd, 687 - sd / 2, 1.8), (995 - sd, 692 - sd / 2, 1.6), (990.5 - sd, 690 - sd / 2, 1.4)], side=sd)
    body += [ball(989.5, 689.5, 1.6)]                                                 # the hands round the shaft
    body += chain([(999.5, 702, 4.8), (1004.5, 706, 4.6), (1010, 709, 4.2), (1014.5, 710, 3.4), (1017.5, 707.5, 2.3)])   # robe flowing back and down to the hull
    body += chain([(1002, 709.5, 3.6), (1008, 714, 3.0), (1011.5, 716, 2.1)], dx=1.5)                         # lower robe fold
    body += [ball(1005, 690, 3.0), ball(1009, 701.5, 3.3), ball(1015.5, 704, 2.7)]   # back of the robe under the wing
    wing = []                                                                          # one wing behind the head, back towards the boat (thin across x)
    mask = {(u, v) for u, v, k in json.load(open(os.path.join(W, "mask.json")))}
    for v in range(674, 690, 2):   # the wing = the drawn region right of the neck, filled with thin overlapping plates (a smooth sheet, not lumps)
        for u in range(999, 1018, 2):
            if (u, v) in mask and (u + 1, v + 1) in mask: wing.append(ell(u + 0.5, v + 0.8, 1.7, 0.5, 1.0, 1.0, dx=-1.0))
    far = [dict(e, type="ELLIPSOID", size=[0.55, 1.0, 1.0]) for e in chain([(993, 681, 1.7), (990.2, 673, 1.7), (988.8, 666, 1.6), (988.5, 663, 1.25)], dx=-2.0, side=-2.0)]
    # the OTHER wing (user 2026-12-04): rises behind the head on her far side, seen edge-on = the thin upright piece of the drawing (picture points + 2, + 1 for side -2)
    spear = [dict(e, stiffness=1.0) for e in chain([(997, 696, 0.7), (989, 689.5, 0.75), (981, 683.5, 0.7), (979.5, 682, 0.95), (977.5, 680.3, 0.45)], dx=0.0)]   # the gold spear
    # (user's picture: held with both hands before the chest, the head forward and down, the butt inside the robe)
    return {"groups": [{"name": "body", "elements": body}, {"name": "wing", "elements": wing}, {"name": "farwing", "elements": far}, {"name": "spear", "elements": spear}]}

SPINE = [(996.0, 694.0), (998.5, 702.0), (1002.5, 709.0), (1008.0, 712.5), (1013.5, 711.0), (1017.5, 707.5), (1019.5, 706.0)]   # dress spine (picture), hip -> trailing end
def dress_stations(mask, n=24):   # along the spine: the drawn width across it (both sides to the mask edge) -> centre shifted to the middle + radius in units
    pts = []
    L = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(SPINE, SPINE[1:])]; tot = sum(L)
    for i in range(n + 1):
        d = tot * i / n; j = 0
        while j < len(L) - 1 and d > L[j]: d -= L[j]; j += 1
        a, b = SPINE[j], SPINE[j + 1]; t = d / L[j]; cu, cv = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        tu, tv = (b[0] - a[0]) / L[j], (b[1] - a[1]) / L[j]; nu, nv = -tv, tu
        def edge(sg):
            k = 0.0
            while k < 14 and (int(math.floor(cu + sg * nu * (k + 0.5))), int(math.floor(cv + sg * nv * (k + 0.5)))) in mask: k += 0.5
            return k
        dp, dm = edge(1), edge(-1); m = (dp - dm) / 2.0
        pts.append([cu + nu * m, cv + nv * m, max(1.2, (dp + dm) / 2.0 / 1.25)])
    return pts

def load(fn):
    V, F = [], []
    for l in open(fn):
        if l.startswith("v "): V.append(tuple(map(float, l.split()[1:4])))
        elif l.startswith("f "): F.append([int(t) - 1 for t in l.split()[1:]])
    return V, F
def proj(p): return (p[0] - p[1] + 1184, (p[0] + p[1]) / 2 - p[2])
def cover(V, F):
    out = set()
    for f in F:
        A, B, C = [proj(V[i]) for i in f[:3]]
        e = lambda P1, P2, x, y: (P2[0] - P1[0]) * (y - P1[1]) - (P2[1] - P1[1]) * (x - P1[0]); ar = e(A, B, C[0], C[1])
        if abs(ar) < 1e-9: continue
        for vv in range(int(min(A[1], B[1], C[1])), int(max(A[1], B[1], C[1])) + 1):
            for uu in range(int(min(A[0], B[0], C[0])), int(max(A[0], B[0], C[0])) + 1):
                x, y = uu + .5, vv + .5
                if e(B, C, x, y) / ar >= -1e-6 and e(C, A, x, y) / ar >= -1e-6 and e(A, B, x, y) / ar >= -1e-6: out.add((uu, vv))
    return out

def keep_inside(V, mask, sig=0.7, S=4):   # church_angel_sculpt/post.py: a vertex outside the smoothed outline moves (U, V only, x + y kept) back onto it
    us = [p[0] for p in mask]; vs = [p[1] for p in mask]; gu0, gv0 = min(us) - 4, min(vs) - 4; GW, GH = (max(us) - gu0 + 9) * S, (max(vs) - gv0 + 9) * S
    base = [[1.0 if (gu0 + i // S, gv0 + j // S) in mask else 0.0 for i in range(GW)] for j in range(GH)]
    R = int(3 * sig * S) + 1; ker = [math.exp(-0.5 * (k / (sig * S)) ** 2) for k in range(-R, R + 1)]; ks = sum(ker); ker = [k / ks for k in ker]
    tmp = [[sum(ker[k + R] * row[min(GW - 1, max(0, i + k))] for k in range(-R, R + 1)) for i in range(GW)] for row in base]
    fld = [[sum(ker[k + R] * tmp[min(GH - 1, max(0, j + k))][i] for k in range(-R, R + 1)) for i in range(GW)] for j in range(GH)]
    def f(cu, cv):
        x = (cu - gu0) * S - 0.5; y = (cv - gv0) * S - 0.5; i = int(math.floor(x)); j = int(math.floor(y))
        if i < 0 or j < 0 or i >= GW - 1 or j >= GH - 1: return 0.0
        a = x - i; b = y - j; return (fld[j][i] * (1 - a) + fld[j][i + 1] * a) * (1 - b) + (fld[j + 1][i] * (1 - a) + fld[j + 1][i + 1] * a) * b
    out = []; moved = 0
    for (x, y, z) in V:
        U, Vv = proj((x, y, z)); cu, cv = U, Vv; it = 0
        while f(cu, cv) < 0.5 and it < 80:
            h = 0.1; gx = (f(cu + h, cv) - f(cu - h, cv)) / (2 * h); gy = (f(cu, cv + h) - f(cu, cv - h)) / (2 * h); gl = math.hypot(gx, gy)
            if gl < 1e-6: break
            st = min(0.25, (0.5 - f(cu, cv)) / gl + 0.02); cu += st * gx / gl; cv += st * gy / gl; it += 1
        if it: dU, dV = cu - U, cv - Vv; x += dU / 2; y -= dU / 2; z -= dV; moved += 1
        out.append((x, y, z))
    return out, moved

if __name__ == "__main__":
    if "--v2" in sys.argv:   # v2 (2026-12-04, rejected by the user: 'nicht mal nah dran'): metaballs fitted to the outline
        json.dump(parts(), open(os.path.join(W, "parts.json"), "w"))
        r = subprocess.run(["flatpak", "run", "--filesystem=home", "org.blender.Blender", "-b", "--python", os.path.join(HERE, "..", "church_angel_sculpt", "mb_blender.py")],
                           env=dict(os.environ, MB_IN=os.path.join(W, "parts.json"), MB_OUT=os.path.join(W, "raw.obj"), MB_RES=os.environ.get("RES", "0.3")), capture_output=True, text=True)
        if "mb done" not in r.stdout: sys.exit("Blender failed:\n" + (r.stdout + r.stderr)[-1500:])
    else:   # v3 sculpt (sculpt_blender.py, removed: rejected by the user); v5 is sculpt3.py via run3.sh; the dress stations measured on the drawing first
        mask0 = {(u, v) for u, v, k in json.load(open(os.path.join(W, "mask.json")))}
        json.dump(dress_stations(mask0), open(os.path.join(W, "dress.json"), "w"))
        json.dump([[u, v] for v in range(672, 690, 2) for u in range(999, 1018, 2) if (u, v) in mask0 and (u + 1, v + 1) in mask0], open(os.path.join(W, "wing.json"), "w"))
        r = subprocess.run(["flatpak", "run", "--filesystem=home", "org.blender.Blender", "-b", "--python", os.path.join(HERE, "sculpt_blender.py")],
                           env=dict(os.environ, FIG_OUT=os.path.join(W, "raw.obj"), FIG_DRESS=os.path.join(W, "dress.json"), FIG_WING=os.path.join(W, "wing.json")), capture_output=True, text=True)
        if "sculpt done" not in r.stdout: sys.exit("Blender failed:\n" + (r.stdout + r.stderr)[-2500:])
        print("".join(l + "\n" for l in r.stdout.splitlines() if l.startswith("part")), end="")
    mask = {(u, v) for u, v, k in json.load(open(os.path.join(W, "mask.json")))}
    V, F = load(os.path.join(W, "raw.obj")); c0 = cover(V, F)
    print("raw : drawn %d cov %d outside %d missed %d IoU %.3f" % (len(mask), len(c0), len(c0 - mask), len(mask - c0), len(c0 & mask) / len(c0 | mask)))
    V2, moved = keep_inside(V, mask); c = cover(V2, F)
    with open(os.path.join(W, "fig.obj"), "w") as fo:
        fo.write("# ship figurehead, rooms 493..497 (remake/recipes/figurehead_493/fig.py): game coordinates\n")
        if "--noclamp" in sys.argv: V2 = V
        for p in V2: fo.write("v %.3f %.3f %.3f\n" % p)
        for q in F: fo.write("f " + " ".join(str(i + 1) for i in q) + "\n")
    print("kept: moved %d of %d, drawn %d cov %d outside %d missed %d IoU %.3f" % (moved, len(V2), len(mask), len(c), len(c - mask), len(mask - c), len(c & mask) / len(c | mask)))
    zs = [p[2] for p in V2]; ys = [p[1] for p in V2]; xs = [p[0] for p in V2]
    print("box x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f" % (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
    if "-m" in sys.argv:
        us = [p[0] for p in mask]; vs = [p[1] for p in mask]
        for v in range(min(vs) - 2, max(vs) + 3):
            print("%d %s" % (v, "".join(("#" if (u, v) in c else "-") if (u, v) in mask else ("o" if (u, v) in c else ".") for u in range(min(us) - 3, max(us) + 4))))
