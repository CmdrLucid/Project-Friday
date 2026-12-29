#!/usr/bin/env python3
"""way_check.py FOLDER [LANDSCAPE]   -- are ways broken outdoors?  (user 2026-12-29: 465, a piece of the way to Mir's tower was gone)
FOLDER holds cells_<room>.json, written by the game itself (robot job "cells").  Compares, for every outdoor room, where he gets on foot by our room file (steps of 16 units) and by what the game walks on with the land in it.
Per room: SHUT = cells he no longer reaches from the ways out, not even by jumping (28 high): a fault; LOST = only by jumping; CUT = steps between two cells of a way that became too high; OFF = way cells whose drawn ground lies more than 14 units beside the height he walks at (things on
the ground, bridges and mouths of caves give even numbers like -48 -240: no fault; uneven ones are)."""
import glob, json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, "..", "rooms"); A = sys.argv[2] if len(sys.argv) > 2 else os.path.expanduser("~/.landstalker_remake/assets/landscape")
I = json.load(open(os.path.join(A, "insel.json"))); W, H = I["w"], I["h"]; L = np.fromfile(os.path.join(A, "insel.bin"), np.float16)[:W * H].reshape(H, W).astype(float); D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
def reach(z, starts, up=17):
    seen = set(s for s in starts if s in z); todo = list(seen)
    while todo:
        x, y = todo.pop()
        for a, b in D4:
            q = (x + a, y + b)
            if q in z and q not in seen and z[q] <= z[(x, y)] + up: seen.add(q); todo.append(q)
    return seen
total = 0; done = 0
for f in sorted(glob.glob(os.path.join(sys.argv[1], "cells_*.json")), key=lambda f: int(re.findall(r"\d+", os.path.basename(f))[0])):
    n = int(re.findall(r"\d+", os.path.basename(f))[0]); o = os.path.join(R, "out%d.json" % n)
    if not os.path.exists(o) or str(n) not in I["rooms"]: continue
    T = I["rooms"][str(n)]; O = json.load(open(o)); g = {(q[0], q[1]): q[2] for q in O["ground"]}; raw = {(c[0], c[1]): 16.0 * c[2] for c in json.load(open(os.path.join(R, "room%d_cells.json" % n)))["cells"] if not c[3]}
    game = {(c[0], c[1]): c[2] for c in json.load(open(f)) if not c[3]}; done += 1
    S = [min(raw, key=lambda c: abs(c[0] * 16 + 8 - e["at"][0]) + abs(c[1] * 16 + 8 - e["at"][1])) for e in O["exits"]] if raw else []
    walk = reach(raw, S); lost = walk - reach(game, S); shut = walk - reach(game, S, 28); cut = [(p, q) for p in raw for a, b in D4 for q in [(p[0] + a, p[1] + b)] if q in raw and 0 <= raw[q] - raw[p] <= 16 and p in game and q in game and game[q] > game[p] + 17]
    ways = [c for c in cut if g.get(c[0]) in ("d", "k") and g.get(c[1]) in ("d", "k")]; off = []
    for (x, y), z in raw.items():
        if g.get((x, y)) not in ("d", "k"): continue
        i, j = int((x * 16 + T[0] - I["x"]) // 4), int((y * 16 + T[1] - I["y"]) // 4)
        if 0 <= i < W - 4 and 0 <= j < H - 4: v = float(np.median(L[j:j + 4, i:i + 4])) - game.get((x, y), z) - T[2]; off += [((x, y), v)] if abs(v) > 14 else []
    if lost or cut or off:
        total += 1; print("%d  SHUT %d  LOST %d  CUT %d (on ways %d)  OFF %d" % (n, len(shut), len(lost), len(cut), len(ways), len(off)) + ("  lost " + " ".join("%d,%d" % c for c in sorted(lost)[:8]) if lost else "") + ("  cut " + " ".join("%d,%d>%d,%d:%+.0f" % (*p, *q, game[q] - game[p]) for p, q in (ways or cut)[:5]) if cut else "") + ("  off " + " ".join("%d,%d:%+.0f" % (*c, v) for c, v in sorted(off, key=lambda c: -abs(c[1]))[:5]) if off else ""))
print("way_check: %d rooms, %d with something to look at" % (done, total))
