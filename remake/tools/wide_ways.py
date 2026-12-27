#!/usr/bin/env python3
"""wide_ways.py ROOM .. [--write]: raised ways of earth between firs become two cells wide (user 2026-12-27: 'die Wege sind viel zu schmal, das sieht nicht nach Weg aus', first done by hand in 461).
In the map of the original such a way is one cell wide, as wide as Nigel, and the firs beside it are as high as the way (their TOP is what the map knows), so the drawn wood stood level with it.
Here: (1) every cell of earth (kind d) that is one cell wide between shut cells gets the fir cell east / south (else west / north) of it, as high as itself; never where that would open a way between two places that are more
than NEAR steps apart (the maze stays a maze); (2) the ground of the firs up to three cells beside a raised way goes down two steps, but not below the lowest ground near it.
Changes remake/rooms/out<N>.json and room<N>_cells.json; then list the room under "dam" in land_<area>.json (landscape.py: flat top, clear edge) and build the land.  Without --write only the numbers.  --grass = the raised ways whose top is grass (two steps and more above the wood), they become earth as well (563 571).  Run it ONCE per room."""
import json, os, sys
from collections import deque
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import rooms
R = os.path.join(HERE, "..", "rooms"); N4 = ((1, 0), (-1, 0), (0, 1), (0, -1)); N8 = N4 + ((1, 1), (-1, -1), (1, -1), (-1, 1)); NEAR = 3
def run(n, write, grass=False):
    po, pc = (os.path.join(R, f % n) for f in ("out%d.json", "room%d_cells.json")); d, c = json.load(open(po)), json.load(open(pc)); C = {(q[0], q[1]): q for q in c["cells"]}; g = {(q[0], q[1]): q for q in d["ground"]}
    is_fir = lambda i: i[0].endswith(("Pine.glb", "Shrub.glb")); at = lambda i: (int(i[1] // 16), int(i[2] // 16)); firs = {at(i) for i in d["items"] if i[0].endswith("Pine.glb")}; other = {at(i) for i in d["items"] if not is_fir(i)}
    free = lambda k: k in C and not C[k][3]; wood = lambda k: k in C and C[k][3] and k not in other and k in g and g[k][2] != "r" and (k in firs or any((k[0] + a, k[1] + b) in firs for a, b in N4))
    way = {k for k in C if free(k) and k in g and g[k][2] in ("g" if grass else "d") and any(not free((k[0] + a, k[1] + b)) and not free((k[0] - a, k[1] - b)) for a, b in ((1, 0), (0, 1))) and any(wood((k[0] + a, k[1] + b)) for a, b in N8)}
    lowest = lambda k, r: min([g[q][3] for q in ((k[0] + a, k[1] + b) for a in range(-r, r + 1) for b in range(-r, r + 1)) if q in g and (free(q) or q in firs)] or [0]); way = {k for k in way if C[k][2] - lowest(k, 5) >= (2 if grass else 1)}
    if grass:
        for k in way: g[k][2] = "d"
    def steps(a):                       # so far can he walk from here in NEAR steps
        S = {a: 0}; Q = deque([a])
        while Q:
            k = Q.popleft()
            if S[k] == NEAR: continue
            for u, v in N8:
                q = (k[0] + u, k[1] + v)
                if q not in S and free(q): S[q] = S[k] + 1; Q.append(q)
        return S
    added = {}; whose = {}
    for k in sorted(way):
        S = steps(k)
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if free((k[0] + a, k[1] + b)) or free((k[0] - a, k[1] - b)): continue            # only across the way
            if (a < 0 or b < 0) and (k[0] - a, k[1] - b) in added: continue                       # the other side is done
            q = (k[0] + a, k[1] + b)
            if q in added or not wood(q): continue
            if any(free(w) and whose.get(w, w) not in S for w in ((q[0] + u, q[1] + v) for u, v in N8)): continue
            added[q] = C[k][2]; whose[q] = k; break
        for q in [q for q in added if C[q][3]]: C[q][2], C[q][3] = added[q], 0; g[q][2], g[q][3] = "d", added[q]
    for k in list(way):                 # the corner between two pieces
        for a, b in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
            q = (k[0] + a, k[1] + b)
            if wood(q) and not free(q) and free((k[0] + a, k[1])) and free((k[0], k[1] + b)) and all(not free(w) or whose.get(w, w) in steps(k) for w in ((q[0] + u, q[1] + v) for u, v in N8)) and C[(k[0] + a, k[1])][2] == C[(k[0], k[1] + b)][2] == C[k][2]: added[q] = C[k][2]; C[q][2], C[q][3] = C[k][2], 0; g[q][2], g[q][3] = "d", C[k][2]
    d["items"] = [i for i in d["items"] if not (is_fir(i) and at(i) in added)]; low = 0
    for k in {(x + a, y + b) for x, y in way | set(added) for a in range(-3, 4) for b in range(-3, 4)}:
        if not wood(k) or k in added: continue
        top = max([C[q][2] for q in way | set(added) if abs(q[0] - k[0]) <= 3 and abs(q[1] - k[1]) <= 3]); to = max(min(top - 2, g[k][3]), lowest(k, 6))
        if g[k][3] > to and g[k][3] <= top: g[k][3] = to; low += 1
    print("wide_ways: %d: %d narrow cells of raised ways, %d made beside them, ground of %d firs lowered, still narrow %d" % (n, len(way), len(added), low, sum(1 for k in way if any(not free((k[0] + a, k[1] + b)) and not free((k[0] - a, k[1] - b)) for a, b in ((1, 0), (0, 1))))))
    if write and (added or grass): open(po, "w").write(rooms.dump(d)); open(pc, "w").write(rooms.dump(c))
    return len(added)
if __name__ == "__main__":
    for a in sys.argv[1:]:
        if a.isdigit(): run(int(a), "--write" in sys.argv, "--grass" in sys.argv)
