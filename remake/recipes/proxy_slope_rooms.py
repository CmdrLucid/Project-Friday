#!/usr/bin/env python3
"""LIGHT SHAPES: SLOPED ROCK FACES between two walkway levels (2026-11-28, user: 'in the towns a narrow band runs along the rock faces of the small cliffs').

Problem: the towns' small cliffs (Verla 711 / 712, Ryuma 610 / 611, Gumi 601..603, ...) are drawn as ONE sloped rock face that covers a whole cell row:
the drawn rock starts at the BACK edge of the row at the upper walkway's height Hb and the grass of the lower walkway starts at the FRONT edge of the
row at its height Hf (measured on the drawing: top -2 px, foot -1 px at every cell of Verla, 2026-11-28). The game's height map stores that row as
BLOCKED cells at a middle height (Verla 112 / 96 / 80, 80 / 64 / 48), so the light built a flat 1-cell LEDGE in the middle of the face: by day a lit
band, at night the sword glow ran along it as a bright stripe.

Recipe per room (the game's height map + the drawn room picture; prints the light ops, writes landstalker/data/proxies/slope_<room>_<k>.obj):
  * CANDIDATES: a blocked cell (height h > 0) with a higher cell behind (-x / -y, height Hb > h) and a lower WALKABLE cell in front (+x / +y, Hf < h).
  * VERIFIED on the drawing (3 picture columns through the cell's back edge, >= 2 must agree): rock starts at the back edge at Hb (-8..+2 px) and the
    lower ground resumes at the front edge at Hf (-4..+10 px; flowers at the foot reach a few px into the face).
  * MODEL: one closed wedge per run of verified cells (same row / column, same direction, Hb, Hf): the slope from the back edge at Hb to the front edge at Hf,
    bottom at Hf, a hidden vertical back face, triangular end faces. Mesh op 'surface' over the run's cells with floor Hf (the ground under the model).
Rooms that are one map (711 / 712, 610 / 611, 601..603) share the OBJs of the first room (ALSO).
Check: Blender clay preview (remake/tools/clay_preview.py) for the user's OK, then lightedges old / new (day + night sword) before keeping it.

Run (numpy + PIL, the ROM): ~/Project-Friday-Test/hdvenv/bin/python remake/recipes/proxy_slope_rooms.py ROM ROOM [--dry] [--context OUT.obj]
     -> JSON list of ops on stdout (for landstalker/data/light_proxies.json), the OBJs into landstalker/data/proxies/ (our own geometry)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "landstalker", "tools"))
import numpy as np, romrender, proxysurvey as PS

ALSO = {711: 712, 712: 711, 610: 611, 611: 610, 601: 602, 602: 601, 603: 601}   # same map: the OBJs are named after the lower room number

# MEASURED extra runs / beds the automatic test cannot see (the cell in front is a blocked flower bed, not the lower walkway):
#   'runs': (x0, y0, x1, y1, 'x' | 'y', Hb, Hf)   'beds': (x0, y0, x1, y1, z) = ground op (replace) at the drawn ground under a bed the game blocks as an obstacle
EXTRA = {610: dict(runs=[(33, 33, 37, 33, 'y', 48, 16), (54, 29, 54, 29, 'y', 48, 16)], beds=[(33, 34, 37, 36, 16)],
                   note="user mark 2026-11-28 (night sword sheet, Nigel at (40, 33)): left of the run (38..43, 32) the 48 walkway reaches one row further (row 32), its face is the same "
                        "slope over row 33 down to 16 (rock from the edge to ~48 px below = 16 + 32); in front a TULIP BED on the lower ground (feet at 16, rows 34..36) that the game "
                        "blocks at 32: the light made it a 32 plateau (lit like a floor, diagonal streaks on the face, a +x step face at x 38); (54, 29) = the last cell of the row-29 run (its picture "
                        "columns are hidden by the big rock on the right: a 32 cube stood at the foot = the user's 'vertical line' at Nigel (51, 30))")}
EXTRA[611] = EXTRA[610]
EXTRA[711] = dict(runs=[(48, 25, 49, 25, 'y', 112, 96)],
                 note="user mark 2026-12-05 (rec_20261205_2041 frame 10190, night sword): right of the house the rock face under the 112 ledge (row 24) falls over row 25 to the "
                      "flower bed (cells 48..49 / 26..28, game height 96); the game stores row 25 as a blocked 96 ledge and the bed in front is blocked too, so the automatic test "
                      "(walkable cell in front) missed it: the glow lit the ledge top = orange spots on the drawn rock face (found again by tools/rocksurvey.py --ledges)")
EXTRA[712] = EXTRA[711]

def picture(rom, room):
    g, r, pa, pb, getpal = romrender.rom_planes(rom, room)
    return np.frombuffer(bytes(romrender.compose(pa, pb, getpal, 0, 0, 2400, 1300, (0, 0, 0), g['tiles'])), np.uint8).reshape(1300, 2400, 3).astype(int)

def slope_cells(rom, room):
    """[(cell, 'x' | 'y', Hb, Hf)] verified on the drawing"""
    hm = PS.heights(rom, room); img = picture(rom, room)
    wk = lambda c: c in hm and not hm[c][1]
    def cls(u, v):
        if not (0 <= v < img.shape[0] and 0 <= u < img.shape[1]): return '?'
        r, g, b = img[v, u]
        return 'G' if (g > r + 20 and g > b) else 'r' if (r > g and r > b + 30) else '?'
    out = []
    for c, (h, b) in sorted(hm.items(), key=lambda t: (t[0][1], t[0][0])):
        if not b or h == 0: continue
        for d, (dx, dy) in (('x', (1, 0)), ('y', (0, 1))):
            bk, fr = (c[0] - dx, c[1] - dy), (c[0] + dx, c[1] + dy)
            if not (bk in hm and wk(fr) and hm[bk][0] > h > hm[fr][0]): continue
            hb, hf = 16 * hm[bk][0], 16 * hm[fr][0]; x, y = c; good = 0
            for t in (0.3, 0.5, 0.7):
                if d == 'y': ut, vt = 16 * (x + t - y) + 1184, 8 * (x + t + y) - hb
                else: ut, vt = 16 * (x - y - t) + 1184, 8 * (x + y + t) - hb
                vf = vt + 16 + (hb - hf); ut = int(ut)
                col = ''.join(cls(ut, v) for v in range(int(vt) - 12, int(vf) + 13))
                s = col.find('r', 6); e = col.rfind('r', 0, len(col) - 4)
                if s >= 0 and -8 <= s - 12 <= 2 and -4 <= e - (len(col) - 13) <= 10: good += 1
            if good >= 2: out.append((c, d, hb, hf))
    # the run goes on through blocked cells of the same height with the same higher walkway behind, also where the cell in FRONT is not the lower walkway
    # (Verla 712: a house / the dog house stands at the foot, or its picture column is hidden by a roof / the picture edge): they join with the run's Hf
    grow = True
    while grow:
        grow = False
        for c0, d, hb, hf in list(out):
            st = (1, 0) if d == 'y' else (0, 1); bkd = (-st[1], -st[0])
            for k in (-1, 1):
                c = (c0[0] + k * st[0], c0[1] + k * st[1]); bk = (c[0] + bkd[0], c[1] + bkd[1]); fr = (c[0] - bkd[0], c[1] - bkd[1])
                if any(o[0] == c and o[1] == d for o in out) or c not in hm or c0 not in hm: continue
                if hm[c][1] and hm[c][0] == hm[c0][0] and wk(bk) and 16 * hm[bk][0] == hb and (fr not in hm or hm[fr][1] or 16 * hm[fr][0] <= hf):
                    out.append((c, d, hb, hf)); grow = True
    return out

def runs(cells):
    """runs of cells in one row ('y': along x) / column ('x': along y) with the same Hb / Hf"""
    key = {}
    for c, d, hb, hf in cells: key[(c, d)] = (hb, hf)
    done, out = set(), []
    for (c, d), (hb, hf) in sorted(key.items(), key=lambda t: (t[0][1], t[0][0][1], t[0][0][0])):
        if (c, d) in done: continue
        step = (1, 0) if d == 'y' else (0, 1); a = c
        while ((a[0] + step[0], a[1] + step[1]), d) in key and key[((a[0] + step[0], a[1] + step[1]), d)] == (hb, hf): a = (a[0] + step[0], a[1] + step[1])
        n = c
        while True:
            done.add((n, d))
            if n == a: break
            n = (n[0] + step[0], n[1] + step[1])
        out.append((c, a, d, hb, hf))
    return out

def wedge(c0, c1, d, hb, hf):
    """closed wedge (vertices, quads / triangles, outward winding = counter-clockwise seen from outside) in GAME units"""
    if d == 'y':   # slope descends towards +y; s = x along the run, t = y across
        s0, s1, t0 = 16 * c0[0], 16 * (c1[0] + 1), 16 * c0[1]; P = lambda s, t, z: (s, t, z); flip = False
    else:          # slope descends towards +x; s = y along the run, t = x across (mirror x <-> y: winding reversed)
        s0, s1, t0 = 16 * c0[1], 16 * (c1[1] + 1), 16 * c0[0]; P = lambda s, t, z: (t, s, z); flip = True
    t1 = t0 + 16
    A, B, C, D = P(s0, t0, hb), P(s1, t0, hb), P(s1, t1, hf), P(s0, t1, hf); E, F = P(s0, t0, hf), P(s1, t0, hf)
    V = [A, B, C, D, E, F]; a, b, c, dd, e, f = range(6)
    faces = [(a, b, c, dd), (e, dd, c, f), (a, e, f, b), (a, dd, e), (b, f, c)]
    if flip: faces = [tuple(reversed(q)) for q in faces]
    return V, faces

def corner(c, hb, hf):
    """OUTER CORNER cell where a run sloping towards +x (the column above it) meets a run sloping towards +y (the row left of it): the surface falls from the
    cell's back corner (x0, y0) at hb to its front edges at hf, z = hb - (hb - hf) * max(fx, fy) = two triangles (one facing +x, one facing +y)"""
    x0, y0 = 16 * c[0], 16 * c[1]; x1, y1 = x0 + 16, y0 + 16
    V = [(x0, y0, hb), (x1, y0, hf), (x1, y1, hf), (x0, y1, hf), (x0, y0, hf)]
    F = [(0, 1, 2), (0, 2, 3), (4, 3, 2, 1), (0, 4, 1), (0, 3, 4)]   # +x slope, +y slope, bottom, back faces (-y, -x)
    return V, F

def write_obj(path, head, V, F):
    with open(path, "w") as f:
        f.write(head)
        for v in V: f.write("v %g %g %g\n" % v)
        for q in F: f.write("f " + " ".join(str(i + 1) for i in q) + "\n")

def build(rom, room, dry=False, context=None):
    cells = slope_cells(rom, room); base = min(room, ALSO.get(room, room)); ops = []; allV, allF = [], []
    ex = EXTRA.get(room, {}); have = {c[0] for c in cells}
    for x0, y0, x1, y1, d, hb, hf in ex.get("runs", []):
        cells += [((x, y), d, hb, hf) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) if (x, y) not in have]
    for k, (c0, c1, d, hb, hf) in enumerate(runs(cells)):
        V, F = wedge(c0, c1, d, hb, hf); name = "slope_%d_%d.obj" % (base, k)
        n = len(allV); allV += V; allF += [tuple(i + n for i in q) for q in F]
        if not dry:
            write_obj(os.path.join(ROOT, "landstalker", "data", "proxies", name),
                      "# room %d SLOPED ROCK FACE piece %d: cells %d..%d x %d..%d, slope towards +%s from %d (back edge) down to %d (front edge) "
                      "(remake/recipes/proxy_slope_rooms.py). GAME coordinates x east, y south, z up.\n" % (base, k, c0[0], c1[0], c0[1], c1[1], d, hb, hf), V, F)
        ops.append({"op": "mesh", "cells": [c0[0], c0[1], c1[0], c1[1]], "file": "proxies/" + name, "surface": True, "floor": hf,
                    "why": "room %d SLOPED ROCK FACE (2026-11-28, user: narrow band along the town cliffs): the drawn face runs from the back edge at %d down to the "
                           "front edge at %d over the whole cell row (measured); the game's blocked row at the middle height was a flat ledge in the light = a lit band "
                           "(sword glow stripe at night); remake/recipes/proxy_slope_rooms.py" % (room, hb, hf)})
    hm = PS.heights(rom, room); key = {(c, d): (hb, hf) for c, d, hb, hf in cells}; nc = 0
    for (c, d), (hb, hf) in sorted(key.items()):   # outer corners: a blocked cell with a +y run cell on its left (-x) and a +x run cell above it (-y), same heights
        if d != 'y': continue
        k = (c[0] + 1, c[1])
        if k in hm and hm[k][1] and (k, 'y') not in key and (k, 'x') not in key and key.get(((k[0], k[1] - 1), 'x')) == (hb, hf):
            V, F = corner(k, hb, hf); name = "slope_%d_c%d.obj" % (base, nc); nc += 1
            if not dry:
                write_obj(os.path.join(ROOT, "landstalker", "data", "proxies", name), "# room %d SLOPED ROCK FACE outer corner (%d, %d): from the back corner at %d down to %d "
                          "(remake/recipes/proxy_slope_rooms.py). GAME coordinates x east, y south, z up.\n" % (base, k[0], k[1], hb, hf), V, F)
            ops.append({"op": "mesh", "cells": [k[0], k[1], k[0], k[1]], "file": "proxies/" + name, "surface": True, "floor": hf,
                        "why": "room %d SLOPED ROCK FACE outer CORNER where the +x and +y slopes meet (2026-11-28, user mark: a cube at the foot = hard light lines); "
                               "remake/recipes/proxy_slope_rooms.py" % room})
    for x0, y0, x1, y1, z in ex.get("beds", []):
        ops.append({"op": "ground", "cells": [x0, y0, x1, y1, z], "replace": True,
                    "why": "room %d SLOPED ROCK FACE: flower BED at the foot = drawn ground %d (the game blocks it as an obstacle higher up: a plateau in the light); %s; "
                           "remake/recipes/proxy_slope_rooms.py" % (room, z, ex.get("note", ""))})
    if context:   # clay preview aid: the wedges + the walkable cells around them as blocks (local only)
        hm = PS.heights(rom, room); xs = [c[0][0] for c in cells]; ys = [c[0][1] for c in cells]
        for x in range(min(xs) - 3, max(xs) + 4):
            for y in range(min(ys) - 3, max(ys) + 4):
                if (x, y) not in hm or any(c[0] == (x, y) for c in cells): continue
                h, b = hm[(x, y)]; z = 16 * h
                if b and h == 0: continue
                x0, y0, x1, y1 = 16 * x, 16 * y, 16 * x + 16, 16 * y + 16; n = len(allV)
                allV += [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0), (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
                allF += [tuple(n + i for i in q) for q in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]]
        write_obj(context, "# clay preview context room %d\n" % room, allV, allF)
    print("proxy_slope_rooms %d: %d verified slope cells, %d pieces" % (room, len(cells), len(ops)), file=sys.stderr)
    return ops

if __name__ == "__main__":
    a = sys.argv[1:]; rom = open(a[0], "rb").read(); room = int(a[1])
    print(json.dumps(build(rom, room, "--dry" in a, a[a.index("--context") + 1] if "--context" in a else None)))
