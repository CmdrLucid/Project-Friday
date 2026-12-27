#!/usr/bin/env python3
"""dungeon_joins.py [AREA ..]   -- which rooms of the dungeons really lie beside each other (user 2026-12-26: 'alle anderen Dungeons darauf pruefen, welche Raeume sich genauso verbinden lassen').
Reads remake/rooms/dun<N>.json.  Two rooms are neighbours when a level door of the one leads to a level door of the other on the opposite side; that fixes where the second lies (cells, units), as in
cavern.py GROUPS.  A pair is ok when their boxes and open cells do not cover each other there; a group grows as long as the new room covers none of the others and all doors between its rooms agree.
Prints every pair with the reason, then the groups in the form of cavern.py GROUPS."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from cavern import look_of
ROOMS = os.path.join(HERE, "..", "rooms"); STEP = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}; BACK = {"N": "S", "S": "N", "W": "E", "E": "W"}
R = {}
for n in list(range(785)) + list(range(803, 808)):
    f = os.path.join(ROOMS, "dun%d.json" % n)
    if os.path.exists(f): R[n] = json.load(open(f))
def area(n): return look_of(n) or ("falls" if 174 <= n <= 182 else "other")
def cells(n, by=(0, 0)):      # the room inside its box; the passages behind the doors are not the room
    x, y, w, h, _ = R[n]["box"]; return {(c[0] + by[0], c[1] + by[1]) for c in R[n]["cells"] if x <= c[0] < x + w and y <= c[1] < y + h}
def doors(a, b):              # every way b can lie beside a: (dx, dy, dz), found from each pair of doors; and the doors without a partner
    out, bad = [], []
    for e in R[a]["exits"]:
        if e["to"] != b: continue
        if int(e.get("stairs", 0)): bad.append("stairs"); continue
        got = False
        for f in R[b]["exits"]:
            if f["to"] != a or int(f.get("stairs", 0)) or f["side"] != BACK[e["side"]]: continue
            d = STEP[e["side"]]; p, q = min(map(tuple, e["cells"])), min(map(tuple, f["cells"])); out.append((p[0] + d[0] - q[0], p[1] + d[1] - q[1], e["z"] - f["z"])); got = True
        if not got: bad.append("no level door back on the other side (%s, back: %s)" % (e["side"], "/".join(f["side"] + ("*" if int(f.get("stairs", 0)) else "") for f in R[b]["exits"] if f["to"] == a) or "none"))
    return out, bad
def main():
    want = sys.argv[1:]; pairs = {}
    for a in sorted(R):
        for b in sorted({e["to"] for e in R[a]["exits"]}):
            if b <= a or b not in R or want and area(a) not in want: continue
            at, bad = doors(a, b); fine = []
            for by in sorted(set(at)):
                n = len(cells(a) & cells(b, by)); fine.append((n, by))
            if not fine: print("%-8s %d - %d  no: %s" % (area(a), a, b, ", ".join(sorted(set(bad))))); continue
            n, by = min(fine); ok = n == 0 and area(a) == area(b); print("%-8s %d - %d  %s  at %s%s" % (area(a), a, b, "OK" if ok else "no: %d cells over each other" % n if n else "no: other area", by, "" if len(fine) == 1 else "  doors disagree: %s" % fine))
            if ok: pairs[(a, b)] = by
    group = {}; every = []
    for (a, b), by in sorted(pairs.items()):
        if a not in group: group[a] = {a: (0, 0, 0)}; every.append(group[a])
        A = group[a]; o = A[a]; put = tuple(o[i] + by[i] for i in range(3))
        if b in A:
            if A[b] != put: print("!! %d - %d: the ring does not close: %s and %s" % (a, b, A[b], put))
            continue
        B = group.get(b, {b: (0, 0, 0)}); m = tuple(put[i] - B[b][i] for i in range(3)); new = {k: tuple(v[i] + m[i] for i in range(3)) for k, v in B.items()}
        hit = [(k, q, len(cells(k, v[:2]) & cells(q, w[:2]))) for k, v in new.items() for q, w in A.items()]; hit = [h for h in hit if h[2]]
        if hit: print("!! %d - %d: fits as a pair, but in the group they cover each other: %s" % (a, b, hit)); continue
        A.update(new)
        for k in new: group[k] = A
        every[:] = [g for g in every if g is not B]
    print()
    for g in every: print("%-8s %d rooms: %s" % (area(min(g)), len(g), {k: g[k] for k in sorted(g)}))
if __name__ == "__main__": main()
