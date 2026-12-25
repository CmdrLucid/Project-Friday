#!/usr/bin/env python3
"""landcheck.py [NAME] [ROOM ..]   -- the finished land of landscape.py against the MODELS that stand in it, by numbers (user 2026-12-25: 'Mercator: Felsen durch den Inn', 'Buesche in den Kisten', 'Gras auf Steinboden .. bitte prueft das generell').
Every model of the room files is laid over the land by its real triangles, none by its box.  Printed per room:
  rock      ground that stands higher inside a house, wall, tower than its foot (texels, highest)
  plants    pines, bushes, stones whose stem or leaves stand in a house, a crate, the well, on a floor of stone or in the water
  grass     blades that grow out of a floor of stone or out of a thing (texels)
Reads <assets>/landscape/NAME.*; writes nothing.  Needs numpy, scipy, pillow."""
import json, os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
import landscape as LS
import world as WO
def main(name, only):
    o = os.path.join(LS.ASSETS, "landscape", name); J = json.load(open(o + ".json")); S = (J["h"], J["w"]); h = np.fromfile(o + ".bin", "<f2").reshape(S).astype(np.float32); paint = np.asarray(Image.open(o + ".png")).astype(np.float32) / 255
    R = [int(n) for n in J["rooms"]]; P = {n: J["rooms"][str(n)] for n in R}; D = {n: WO.load(n) for n in R}; L = LS.Lay(D, P, J["x"], J["y"], S, R); bad = 0; own = np.zeros(S, np.int16)
    gy, gx = np.gradient(h, LS.RES); lawn = (paint[..., 0] < .36) & (paint[..., 1] < .28) & (paint[..., 2] < .7) & (np.hypot(gx, gy) < .6) & (h > L.foot - 3)
    for n in R:
        if only and n not in only: continue
        rows = []
        for i, w, m in L.each(n):      # the thing, its window in the land, its texels
            if not LS.house(i[0]): continue
            over = np.where(m, h[w] - i[3] - P[n][2], -99); k = int((over > 5).sum())
            if k > 3: rows.append("rock in %s at %d,%d: %d texels, up to %.0f" % (os.path.basename(i[0]), i[1], i[2], k, over.max()))
        a = [int((b - c) / LS.RES) for b, c in ((P[n][1] - 200, J["y"]), (P[n][1] + 1400, J["y"]), (P[n][0] - 200, J["x"]), (P[n][0] + 1400, J["x"]))]; w = (slice(max(0, a[0]), a[1]), slice(max(0, a[2]), a[3])); q = lawn[w] & (L.stone[w] | L.thing[w])
        if q.sum() > 3: y, x = np.argwhere(q)[len(np.argwhere(q)) // 2]; rows.append("grass on stone or in things: %d texels, stone %d, one at %d,%d" % (q.sum(), (lawn[w] & L.stone[w]).sum(), (x + w[1].start) * LS.RES + J["x"] - P[n][0], (y + w[0].start) * LS.RES + J["y"] - P[n][1]))
        bad += len(rows); print("== %d" % n, *rows, sep="\n   ") if rows else None
    near = {}
    for k in ("pine", "shrub", "rock"):
        for p in J["plants"][k]:
            why = L.stands_in(k, p[0], p[1], p[2], p[4]); why = L.stands_in(k, p[0], p[1], p[2], p[4], True) if why and why[1] in LS.GARDEN else why
            if why and (not only or why[1] in only): near.setdefault((why[1], k, why[0]), []).append((round(p[0] - P[why[1]][0]), round(p[1] - P[why[1]][1])))
    for q, v in sorted(near.items()): bad += len(v); print("plants of kind %s of room %d in %s: %d %s" % (q[1], q[0], q[2], len(v), v[:6]))
    print("landcheck: %s" % ("nothing wrong" if not bad else "%d faults" % bad))
if __name__ == "__main__": a = sys.argv[1:]; main(a[0] if a and not a[0].isdigit() else "insel", {int(x) for x in a if x.isdigit()})
