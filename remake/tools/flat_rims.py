#!/usr/bin/env python3
"""flat_rims.py [ROOM ..] [--write] --orig DIR: raised cells at the rim of a room's map where the original draws NOTHING (user 2027-01-01: 'diese sehr duennen Waende koennen so nicht stimmen', 488).
The heights of a map go on past its drawn edge: one or two rows a little higher, a barrier nobody ever saw.  We built them as thin walls of rock beside the way.  Here they get the height of the nearest ground he can walk on.
Second: rock WE filled in where a room has no cells (outdoor_room.py: two steps higher than what lies beside it).  One to three cells wide it is a thin wall with a strip of grass on top that no drawing has (461, 484, user 2027-01-01: 'so duenne Klippen will ich nicht sehen').
It gets the height of the ground beside it; only where the ground is as high on both sides and it is two or three cells wide a low bank of one step stays, as drawn.  Wide rock stays as it is.
DIR = pictures of the original rooms (o<N>/full.png, stay on the Deck, never in git)."""
import json, os, sys, glob, re
import numpy as np, scipy.ndimage as ND
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import rooms
O = os.path.expanduser(sys.argv[sys.argv.index("--orig") + 1]) if "--orig" in sys.argv else os.path.expanduser("~/Project-Friday-Test/lktest/pflanzen31/orig")
FAR, MOST = 3, 4.0      # cells to look for lower ground; a rise of more than four steps is a cliff and stays
def room(n):
    f, p = HERE + "/../rooms/out%d.json" % n, "%s/o%d/full.png" % (O, n); q = HERE + "/../rooms/room%d_cells.json" % n
    if not all(map(os.path.exists, (f, p, q))): return None, []
    d = json.load(open(f)); c = {(a[0], a[1]): a[3] for a in json.load(open(q))["cells"]}; g = {(x, y): (k, h) for x, y, k, h in d["ground"]}
    black = np.pad(np.array(Image.open(p).convert("RGB")).max(2) < 20, 200, constant_values=True); lab, _ = ND.label(ND.binary_opening(black, np.ones((9, 9)))); outer = lab == lab[0, 0]      # the black round the map, not the mouth of a cave
    def bare(x, y, h):      # share of the top of the cell that lies outside the drawing
        u, v = 16 * (x - y) + 1184 + 200, int(8 * (x + y + 24) - 16 * h) + 200; w = outer[max(0, v + 2):max(0, v + 14), max(0, u - 8):max(0, u + 9)]; return float(w.mean()) if w.size else 1.0
    way = {(x, y) for x, y, *_ in d.get("way", [])}; open_ = {p: h for p, (k, h) in g.items() if k in "dgs" and (c.get(p) == 0 or p in way)}; todo = []
    if not open_: return d, []
    P = np.array(list(open_)); Z = np.array(list(open_.values()))
    for (x, y), (k, h) in g.items():
        if c.get((x, y)) != 1 or k not in "gdr" or (x, y) in way: continue
        low = [g[x + i, y + j][1] for i in range(-FAR, FAR + 1) for j in range(-FAR, FAR + 1) if g.get((x + i, y + j), ("w",))[0] in "dgs"]; t = np.abs(P - (x, y)).max(1); m = int(t.argmin())
        if t[m] > 7 or abs(h - Z[m]) < .1 or not -1 <= h - Z[m] <= MOST or not low: continue
        if bare(x, y, h) > .7 and bare(x, y, float(Z[m])) > .7: todo.append((x, y, h, float(Z[m])))
    return d, todo
def thin_fill(d, c):
    g = {(x, y): (k, h) for x, y, k, h in d["ground"]}; fill = {p for p, (k, h) in g.items() if k == "r" and p not in c}; new = {}
    for p in fill:
        h = g[p][1]; best = None
        for a, b in ((1, 0), (0, 1)):
            w, ends = 1, []
            for s in (-1, 1):
                t = 1
                while t < 9 and g.get((p[0] + s * t * a, p[1] + s * t * b), (0, -99))[1] >= h - .6: t += 1; w += 1
                ends.append((p[0] + s * t * a, p[1] + s * t * b))
            if all(e in g for e in ends) and w <= 3 and (best is None or w < best[0]): best = (w, [g[e] for e in ends])
        if best: new[p] = best
    out = []
    for p, (w, e) in new.items():
        near = [(g[q][1], g[q][0]) for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2) for q in [(p[0] + a, p[1] + b)] if q in g and q not in new and g[q][0] in "gds" and g[q][1] < g[p][1]]
        top, kind = max(near) if near else max((h, k) for k, h in e)
        if w > 1 and abs(e[0][1] - e[1][1]) < .5 and all(k in "gds" for k, _ in e) and top <= e[0][1] + .5: out.append((p[0], p[1], "r", top + 1))
        else: out.append((p[0], p[1], "g" if kind in "gd" else kind, top))
    return out
def main():
    a = [int(q) for q in sys.argv[1:] if q.isdigit()] or sorted(int(re.findall(r"\d+", f)[-1]) for f in glob.glob(HERE + "/../rooms/out*.json")); total = {}
    for n in a:
        d, todo = room(n)
        if d is None: continue
        thin = thin_fill(d, {(q[0], q[1]) for q in json.load(open(HERE + "/../rooms/room%d_cells.json" % n))["cells"]})
        if not todo and not thin: continue
        total[n] = (len(todo), len(thin))
        if len(a) < 4: print(n, todo)
        if "--write" in sys.argv:
            z = {(x, y): h for x, y, _, h in todo}
            for q in d["ground"]:
                if (q[0], q[1]) in z: q[3] = z[q[0], q[1]]
            z = {(x, y): (k, h) for x, y, k, h in thin}
            for q in d["ground"]:
                if (q[0], q[1]) in z: q[2], q[3] = z[q[0], q[1]]
            open(HERE + "/../rooms/out%d.json" % n, "w").write(rooms.dump(d))
    print("flat_rims: %d rims nobody saw, %d cells of thin filled rock in %d rooms %s" % (sum(a for a, _ in total.values()), sum(b for _, b in total.values()), len(total), total))
main()
