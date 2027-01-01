#!/usr/bin/env python3
"""ways_as_drawn.py [ROOM ..] [--write] [--orig DIR]: earth or grass on every cell he can stand on, after the DRAWING (user 2027-01-01: 'da unterbricht ein Graspatch noch den Weg', 474 at 21, 9).
The top of a cell in plain sight is earth when more than half of it is brown, grass when more than half is green; a cell the file has differently is changed when it is clear (.62) or when the drawing is undecided (.45) and it
closes a gap in a way: earth on two opposite sides at no more than one step.  Not touched: garden, Greenmaze ("planted", done by hand), paved rooms, sand, water, cells under things.  Afterwards: rooms.py install, land.sh, terraces.py."""
import collections, glob, json, os, sys
import numpy as np
import plant_check as P
import rooms
from plants_as_drawn import rooms_done
def share(im, C, k):
    u, v = P.spot(k[0], k[1], 16 * C[k][0]); v += 8; Q = [im[v + b, u + a] for b in range(-6, 7) for a in range(-14, 15) if abs(a) / 16 + abs(b) / 8 < .85 and 0 <= v + b < im.shape[0] and 0 <= u + a < im.shape[1]]
    if not Q: return 0., 0.
    r, g, b = np.array(Q).T.astype(int); return float(((r > g * 1.12) & (r > 80) & (b < r * .75)).mean()), float(((g > r * 1.1) & (g > 30) & (g > b * 1.15)).mean())
def main():
    write = "--write" in sys.argv; skip = rooms_done(); want = [int(a) for a in sys.argv[1:] if a.isdigit()] or sorted(int(os.path.basename(f)[3:-5]) for f in glob.glob(os.path.join(P.GIT, "out*.json"))); T = collections.Counter()
    for n in want:
        f = os.path.join(P.GIT, "out%d.json" % n); c = os.path.join(P.GIT, "room%d_cells.json" % n); im = P.drawing(n)
        if n in skip or im is None or not os.path.exists(c): continue
        d = json.load(open(f))
        if d.get("paved") or d.get("swamp"): continue
        C = {(q[0], q[1]): (q[2], q[3], q[4] if len(q) > 4 else "") for q in json.load(open(c))["cells"]}; g = {(q[0], q[1]): q for q in d["ground"]}; under = {(int(i[1] // 16), int(i[2] // 16)) for i in d["items"]}; soft = {(q[0], q[1]) for q in d.get("soft", [])}
        K = [k for k in C if not C[k][1] and k in g and g[k][2] in "dg" and g[k][3] == C[k][0] and k not in under and k not in soft]; S = {k: share(im, C, k) for k in K if not P.look(im, C, k)[0]}; kind = {k: g[k][2] for k in K}; way = {(q[0], q[1]) for q in d.get("way", [])}; new = {}
        earth = lambda k, z: new.get(k, kind.get(k)) == "d" and abs(C[k][0] - z) <= 1 or k in way
        leaf = {k for k in S if (lambda l: l[1] >= .18 or .06 <= l[1] <= .125 and l[2] > .6)(P.look(im, C, k))}      # leaves of a bush or a fir, or tall grass: the ground itself is not seen
        plain = lambda k: k in S and k not in leaf and S[k][1] > .62
        for k, (br, gr) in S.items():
            if k in leaf and kind[k] == "d" and sum(plain((k[0] + a, k[1] + b)) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b) < 3: continue      # (user 2027-01-01: 'nicht immer treffsicher, auch nicht, wenn es Buesche sind') only where the lawn round it is plain to see
            to = "d" if br > .62 and gr < .30 else "g" if gr > .62 and br < .30 else None
            if to and to != kind[k]: new[k] = to
        for k, (br, gr) in S.items():
            if new.get(k, kind[k]) == "g" and br > .42 and any(earth((k[0] + a, k[1] + b), C[k][0]) and earth((k[0] - a, k[1] - b), C[k][0]) for a, b in ((1, 0), (0, 1))): new[k] = "d"
        # a single cell of grass right in a way two cells wide, whatever the drawing shows of it (a riser hides most of the tread)
        for k in K:
            if new.get(k, kind[k]) != "g" or S.get(k, (1, 0))[1] > .45: continue
            x, y = k; z = C[k][0]
            if any(all(earth((x + a * i + b * j, y + b * i + a * j), z + 9 * 0) for i, j in ((1, 0), (-1, 0), (0, s), (1, s), (-1, s))) for a, b in ((1, 0), (0, 1)) for s in (1, -1)): new[k] = "d"
        new = {k: v for k, v in new.items() if v != kind[k]}; e = [k for k, v in new.items() if v == "d"]; r = [k for k, v in new.items() if v == "g"]
        if new: print("%4d  to earth %3d %s  to grass %3d %s" % (n, len(e), e[:6], len(r), r[:6])); T.update(earth=len(e), grass=len(r), rooms=1)
        for k, v in new.items(): g[k][2] = v
        if write and new: open(f, "w").write(rooms.dump(d))
    print("ways_as_drawn:", dict(T), "written" if write else "(report only)")
if __name__ == "__main__": main()
