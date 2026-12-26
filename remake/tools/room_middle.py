#!/usr/bin/env python3
"""room_middle.py ROOM ..   -- per outdoor room "ROOM x,y": a free cell near its middle, in cells, as room_walk.sh and LANDSTALKER_GODOT_START want it"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import world as WO
for n in map(int, sys.argv[1:]):
    c = WO.cells(n); near = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)]; free = [q for q, v in c.items() if not v[1] and all((q[0] + a, q[1] + b) in c and not c[(q[0] + a, q[1] + b)][1] and c[(q[0] + a, q[1] + b)][0] == v[0] for a, b in near)] or [q for q, v in c.items() if not v[1]]
    if not free: print("room %d has no walk map" % n, file=sys.stderr); continue
    x, y = [sum(q[i] for q in free) / len(free) for i in (0, 1)]; q = min(free, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2); print(n, "%d,%d" % q)
