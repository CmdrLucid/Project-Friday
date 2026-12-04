#!/usr/bin/env python3
"""check_proxies.py [-v]  -- RULE (user, 3 times, last 2026-11-13; CLAUDE.md + LESSONS top): every light shape OBJ in data/proxies/ must be a real
near-final 3D model, never boxes.  This check flags an OBJ whose every face is an axis-aligned rectangle (= only boxes / slabs / 4 x 4 posts), and (2026-12-04,
user: 'Zylinderpruefung') an OBJ whose every part is such a box or a PLAIN CYLINDER / CONE (two heights, round rings; the ship figurehead was one cylinder).
Cylinders as PARTS of a real model (posts, chimneys, masts) stay allowed.
Old box proxies that are still to be replaced are listed in LEGACY with the reason; do not add new names there - build the real model instead.
Run by the pre-commit hook; exit 1 = a box-only OBJ that is not in LEGACY."""
import glob, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); PROX = os.path.join(HERE, "..", "data", "proxies")
LEGACY = {   # box proxies made before the rule was enforced: TO BE REPLACED by real models (HANDOFF NEXT)
    # empty since 2026-11-18: wall_638 and arcade_486 were replaced by real models
    # 2026-12-04: found by the stricter cylinder check (only boxes + plain cylinders / cones); user decision on the replacement open (HANDOFF NEXT)
    "ship_493_fig.obj": "figurehead = one plain cylinder (r 7, z 22..64): its thin shape let light past below the statue foot (bright wedge, HANDOFF 0a625); real model in progress",
    "castle_32_keep.obj": "keep of room 32: 3 boxes + 2 plain cylinders (stricter check 2026-12-04)",
    "chimney_560.obj": "chimneys of room 560: 9 boxes + 3 plain cylinders (stricter check 2026-12-04)",
    "gate_637.obj": "gate of room 637: 10 boxes + 1 plain cylinder (stricter check 2026-12-04)",
    "slope_610_c0.obj": "one 5 corner wedge (stricter check 2026-12-04)",
}
RECTILINEAR = {   # objects DRAWN as straight boxes whose model is made of axis-aligned parts on purpose (grooves / boards >= 1 unit): name -> why.
    # Only with the user's OK; rounding below 1 unit gave dotted light lines (HANDOFF 0a413).
    "counter_island.obj": "shop counter: plank top + boards with 1 x 1 grooves + cloth 1 thick (user OK 2026-11-13: 'das passt')",
    "counter_wall.obj": "shop wall counter: as the island (user OK 2026-11-13: 'das passt')",
}
RECTILINEAR_PREFIX = {   # whole families of such OBJs (same rule: user OK only)
    "cliffedge_": "CLASS B cliff edge blocks (remake/recipes/proxy_cliff_rooms.py): the walkway cells along a cliff from the river level up to their height = the game's own "
                  "cells; the drawn cliff lies exactly on their edges, the faces follow the walkway edge (user rule); a model only to avoid the height field's corner seams "
                  "(user OK 2026-11-27: 'Aufnahme in die Pruefung eintragen, ja')",
}
def boxy(path):
    V = []; faces = 0
    for line in open(path):
        t = line.split()
        if not t: continue
        if t[0] == "v": V.append(tuple(float(a) for a in t[1:4]))
        elif t[0] == "f":
            idx = [int(a.split("/")[0]) - 1 for a in t[1:]]; faces += 1
            if len(idx) != 4: return False
            P = [V[i] for i in idx]
            if not any(len({round(p[k], 3) for p in P}) == 1 for k in range(3)): return False   # not in an axis plane
    return faces > 0
import math
def parts(path):   # vertex groups of the faces (connected parts)
    V, F = [], []
    for line in open(path):
        t = line.split()
        if not t: continue
        if t[0] == "v": V.append(tuple(float(a) for a in t[1:4]))
        elif t[0] == "f": F.append([int(a.split("/")[0]) - 1 for a in t[1:]])
    par = list(range(len(V)))
    def f(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for fc in F:
        for i in fc[1:]: par[f(i)] = f(fc[0])
    g = {}
    for i in range(len(V)): g.setdefault(f(i), []).append(V[i])
    return list(g.values())
def plain(c):   # a box or a plain cylinder / cone / frustum: at most 2 heights, each a ring around one centre (or 4 axis corners = a box)
    zs = {}
    for p in c: zs.setdefault(round(p[2], 3), []).append(p)
    if len(zs) > 2: return False
    def ring(pts):
        if len(pts) <= 1: return True
        cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts); r = [math.hypot(p[0] - cx, p[1] - cy) for p in pts]
        return len(pts) >= 4 and max(r) - min(r) <= 0.02 * max(max(r), 1e-6)
    return all(ring(v) for v in zs.values())
def primitive(path):
    ps = parts(path); return bool(ps) and all(plain(c) for c in ps)
bad = []; legacy = []
for p in sorted(glob.glob(os.path.join(PROX, "*.obj"))):
    n = os.path.basename(p)
    if (boxy(p) or primitive(p)) and n not in RECTILINEAR and not any(n.startswith(k) for k in RECTILINEAR_PREFIX): (legacy if n in LEGACY else bad).append(n)
if "-v" in sys.argv: print("check_proxies: legacy box proxies still to replace: %s" % (", ".join(legacy) or "none"))
if bad:
    print("check_proxies: BOX / PLAIN-CYLINDER-ONLY light shape(s): %s\n  -> build a real near-final 3D model (CLAUDE.md 'LIGHT SHAPES = REAL 3D MODELS', LESSONS top)" % ", ".join(bad)); sys.exit(1)
print("check_proxies: ok (%d legacy box proxies to replace)" % len(legacy))
