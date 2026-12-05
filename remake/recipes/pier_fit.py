#!/usr/bin/env python3
"""pier_fit.py ROOMDIR [params.json] [-m] : projection check of pier_496.py against the pier's plane A pixels of a room picture (rom_picture.py output DIR:
layerA.png + window.txt), the largest connected part = the pier (the void edge at the window border is left out).  Prints IoU / outside / missed (+ map)."""
import json, os, sys, math
from collections import deque
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pier_496 as PI
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "landstalker", "tools"))
import lightspot as L
D = sys.argv[1]; U0, V0 = [float(t) for t in open(os.path.join(D, "window.txt")).read().split()[:2]]
w, h, ch, px = L.png_read(os.path.join(D, "layerA.png"))
on = {(x, y) for y in range(h) for x in range(w) if px[(y * w + x) * ch + 3] > 0}
seen = set(); best = set()
for s in on:
    if s in seen: continue
    comp = {s}; q = deque([s]); seen.add(s)
    while q:
        x, y = q.popleft()
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if n in on and n not in seen: seen.add(n); comp.add(n); q.append(n)
    if len(comp) > len(best): best = comp
mask = {(int(U0) + x, int(V0) + y) for x, y in best}
def cover(V, F):
    out = set()
    for f in F:
        P = [(V[i - 1][0] - V[i - 1][1] + 1184, (V[i - 1][0] + V[i - 1][1]) / 2 - V[i - 1][2]) for i in f]
        A, B, C = P; e = lambda P1, P2, x, y: (P2[0] - P1[0]) * (y - P1[1]) - (P2[1] - P1[1]) * (x - P1[0]); ar = e(A, B, C[0], C[1])
        if abs(ar) < 1e-9: continue
        for vv in range(int(min(A[1], B[1], C[1])), int(max(A[1], B[1], C[1])) + 1):
            for uu in range(int(min(A[0], B[0], C[0])), int(max(A[0], B[0], C[0])) + 1):
                x, y = uu + .5, vv + .5
                if e(B, C, x, y) / ar >= -1e-6 and e(C, A, x, y) / ar >= -1e-6 and e(A, B, x, y) / ar >= -1e-6: out.add((uu, vv))
    return out
def score(p):
    V, F = PI.build(p); c = cover(V, F); 
    return len(c & mask) / len(c | mask), c
if __name__ == "__main__":
    p = dict(PI.P)
    if len(sys.argv) > 2 and sys.argv[2].endswith(".json"): p.update(json.load(open(sys.argv[2])))
    iou, c = score(p); print("pier px %d model %d outside %d missed %d IoU %.3f" % (len(mask), len(c), len(c - mask), len(mask - c), iou))
    if "-m" in sys.argv:
        us = [q[0] for q in mask]; vs = [q[1] for q in mask]
        for v in range(min(vs) - 2, max(vs) + 3, 1):
            print(v, "".join(("#" if (u, v) in c else "-") if (u, v) in mask else ("o" if (u, v) in c else ".") for u in range(min(us) - 2, max(us) + 3, 2)))
