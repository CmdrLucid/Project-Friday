#!/usr/bin/env python3
"""thin_walls.py [ASSETS] [--orig DIR] [--json OUT]: thin walls and needles of rock beside the ways of the finished land (user 2027-01-01: 'diese sehr duennen Waende koennen so nicht stimmen').
A wall is thin when the ground falls again behind it within three cells on both sides.  In the original such a strip at the edge of a map is only a barrier nobody sees; drawn rock (yellow) is counted apart."""
import json, os, sys, collections, numpy as np
import scipy.ndimage as ND
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
opt = lambda k, e: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else e
A = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else os.path.expanduser("~/.landstalker_remake/assets"); O = opt("--orig", "")
def main():
    i = json.load(open(A + "/landscape/insel.json")); h = np.fromfile(A + "/landscape/insel.bin", "<f2").reshape(i["h"], i["w"]).astype(np.float32); H, W = h.shape[0] // 4, h.shape[1] // 4
    top = np.median(h.reshape(H, 4, W, 4).transpose(0, 2, 1, 3).reshape(H, W, 16), 2); walk = np.zeros((H, W), bool); own = {}
    for n, p in i["rooms"].items():
        c = json.load(open(HERE + "/../rooms/room%s_cells.json" % n))["cells"]; ox, oy = (int(p[0]) - i["x"]) // 16, (int(p[1]) - i["y"]) // 16
        g = {(a, b): (k, z) for a, b, k, z in json.load(open(HERE + "/../rooms/out%s.json" % n))["ground"]}
        for q in c:
            y, x = oy + q[1], ox + q[0]
            if not (0 <= y < H and 0 <= x < W): continue
            if not q[3]: walk[y, x] = True
            own.setdefault((y, x), []).append((int(n), q[0], q[1], q[2], q[3], g.get((q[0], q[1]))))
    near = ND.binary_dilation(walk, iterations=5) & ~walk; low = np.full((H, W), np.inf, np.float32); thin = np.zeros((H, W), np.float32)
    for ax in (0, 1):
        m = [np.min([np.roll(top, -s * t, ax) for t in (1, 2, 3)], 0) for s in (-1, 1)]; thin = np.maximum(thin, top - np.maximum(*m))      # how far it stands above the HIGHER of its two sides
    bad = near & (thin > 12); lab, k = ND.label(bad, np.ones((3, 3))); rows = []
    box = {n: p for n, p in i["rooms"].items()}; B = i["boxes"]
    for t, sl in enumerate(ND.find_objects(lab), 1):
        ys, xs = np.nonzero(lab[sl] == t); ys += sl[0].start; xs += sl[1].start
        if len(ys) < 3: continue
        o = [own[q][0] for q in zip(ys, xs) if q in own]; m = len(ys) // 2; y, x = int(ys[m]), int(xs[m]); wx, wy = x + i["x"] // 16, y + i["y"] // 16
        n = o[0][0] if o else min(B, key=lambda r: max(B[r][0] - wx, wx - B[r][1], 0) + max(B[r][2] - wy, wy - B[r][3], 0)); n = int(n); p = i["rooms"][str(n)]
        rows.append(dict(room=n, at=[wx - int(p[0]) // 16, wy - int(p[1]) // 16], cells=len(ys), inside=len(o), high=round(float(thin[ys, xs].max()))))
    rows.sort(key=lambda r: -r["cells"] * r["high"]); c = collections.Counter(); inn = sum(r["inside"] for r in rows)
    for r in rows: c[r["room"]] += r["cells"]
    print("thin_walls: %d walls, %d cells (%d of them cells of a room's map, %d our own land)" % (len(rows), sum(c.values()), inn, sum(c.values()) - inn)); print(dict(c.most_common(50)))
    for r in rows[:45]: print(r)
    if "--json" in sys.argv: json.dump(rows, open(opt("--json", ""), "w"))
main()
