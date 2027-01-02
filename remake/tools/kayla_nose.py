#!/usr/bin/env python3
"""kayla_nose.py NEW.glb FILE.glb [FILE.glb ..]: puts the face with the melted nose (NEW from recipes/drawn/kayla_nose.py) into the game files of Kayla (standing, bath), in place, and takes the old nose (358 triangles) out.
Everything else of the files stays as it is (user 2027-01-02).  A file that has it already is left alone."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from face_shapes import Glb, islands
part = lambda g, n: next(m for m in g.j["meshes"] if m["name"] == n)["primitives"][0]
names = lambda g: [g.j["nodes"][i]["name"] for i in g.j["skins"][0]["joints"]]
new = Glb(sys.argv[1]); q = part(new, "Face"); A = {k: new.get(v) for k, v in q["attributes"].items()}; I = new.get(q["indices"])
for path in sys.argv[2:]:
    g = Glb(path); f, b = part(g, "Face"), part(g, "Kayla"); P = g.get(b["attributes"]["POSITION"]); T = g.get(b["indices"]).ravel().reshape(-1, 3); old = None
    for c in islands(P, T.ravel().astype(np.int64)):
        m = np.zeros(len(P), bool); m[c] = True; t = m[T].all(1); lo, hi = P[c].min(0), P[c].max(0)
        if t.sum() == 358 and hi[0]-lo[0] < 1 and abs(lo[0]+hi[0]) < .05: old = t
    if old is None: print(path, "has no nose of its own, left as it is"); continue
    was = g.get(f["attributes"]["POSITION"]); k = was[:, 1].max()/A["POSITION"][:, 1].max(); miss = np.median([np.linalg.norm(A["POSITION"]*k-p, axis=1).min() for p in was[::7]])
    if miss > .001: raise SystemExit("%s: another face (%.3f)" % (path, miss))
    at = [names(g).index(n) for n in names(new)]; J = np.array(at)[A["JOINTS_0"]].astype(A["JOINTS_0"].dtype)
    f["attributes"] = {"POSITION": g.add((A["POSITION"]*k).astype(np.float32), "VEC3", 34962, True), "NORMAL": g.add(A["NORMAL"], "VEC3", 34962), "TEXCOORD_0": g.add(A["TEXCOORD_0"], "VEC2", 34962), "JOINTS_0": g.add(J, "VEC4", 34962), "WEIGHTS_0": g.add(A["WEIGHTS_0"], "VEC4", 34962)}
    f["indices"] = g.add(I, "SCALAR", 34963); f["targets"] = [{a: g.add((new.get(v)*(k if a == "POSITION" else 1)).astype(np.float32), "VEC3", None, a == "POSITION") for a, v in t.items()} for t in q["targets"]]
    b["indices"] = g.add(T[~old].reshape(-1, 1), "SCALAR", 34963); g.save(path); print(path, os.path.getsize(path)//1024, "KB")
