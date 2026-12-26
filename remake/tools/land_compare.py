#!/usr/bin/env python3
"""land_compare.py A B NAME   -- how far two lands differ: folders with NAME.bin .png .json .walk (heights, paint, plants, walk map).  0.000 % and "the same" everywhere = byte for byte the same land"""
import sys, json, numpy as np; from PIL import Image; Image.MAX_IMAGE_PIXELS = None
A, B, n = sys.argv[1:4]; a, b = [json.load(open("%s/%s.json" % (q, n))) for q in (A, B)]; S = (a["h"], a["w"]); h, g = [np.fromfile("%s/%s.bin" % (q, n), "<f2").reshape(S).astype(float) for q in (A, B)]; d = np.abs(h - g)
print("heights: differ on %.3f %% of the map, most %.2f, more than 1 unit: %d texels, more than 5: %d" % (100 * (d > 0).mean(), d.max(), (d > 1).sum(), (d > 5).sum()))
if (d > 1).any(): y, x = np.where(d > 1); print("   where (cells of the map): rows %d .. %d, columns %d .. %d" % (y.min() // 4, y.max() // 4, x.min() // 4, x.max() // 4))
p, q = [np.array(Image.open("%s/%s.png" % (v, n))).astype(int) for v in (A, B)]; e = np.abs(p - q).max(2); print("paint: more than 2 of 255 on %d texels, most %d" % ((e > 2).sum(), e.max()))
for k in a["plants"]: s, t = [{tuple(v) for v in c["plants"][k]} for c in (a, b)]; print("%-6s %d / %d, the same %d" % (k, len(s), len(t), len(s & t)))
print("keys:", {k: a[k] == b[k] for k in a if k in b and k != "plants"}, "new keys:", [k for k in b if k not in a])
u, v = [json.load(open("%s/%s.walk" % (c, n))) for c in (A, B)]
print("walk: rooms %d / %d, frame other %s" % (len(u), len(v), [r for r in u if r not in v or (u[r]["x"], u[r]["y"], len(u[r]["soft"]), len(u[r]["soft"][0]) if u[r]["soft"] else 0) != (v[r]["x"], v[r]["y"], len(v[r]["soft"]), len(v[r]["soft"][0]) if v[r]["soft"] else 0)]), "soft cells other %d of %d, set %d / %d, the same %d" % (sum(c != f for r in u if r in v for i, j in zip(u[r]["soft"], v[r]["soft"]) for c, f in zip(i, j)), sum(i.count("1") for r in u for i in u[r]["soft"]), sum(len(u[r]["set"]) for r in u), sum(len(v[r]["set"]) for r in v), sum(len({tuple(c) for c in u[r]["set"]} & {tuple(c) for c in v[r]["set"]}) for r in u if r in v)))
