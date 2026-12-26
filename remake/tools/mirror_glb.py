#!/usr/bin/env python3
"""mirror_glb.py SRC.glb DST.glb [x] : the same model mirrored left to right (z -> -z in Godot axes; with x: x -> -x, for what looks along z: Fountain_Lady -> Fountain_Lady_Left of 636), with right normals, tangents and winding (a negative scale lights it from the wrong side).
Used for Massan_D -> Massan_M: the log house with its door in the left half, two houses of Gumi (tools/outdoor_room.py EXTRA[601]).  Without arguments: that one.  No Blender."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from face_shapes import Glb, N
AX = 0 if sys.argv[3:] == ["x"] else 2; src, dst = sys.argv[1:3] if len(sys.argv) > 2 else (N + "massan_homes/Massan_D.glb", N + "massan_homes/Massan_M.glb")
g = Glb(src); j = g.j; done = {}; flip = np.array([-1 if k == AX else 1 for k in range(3)], np.float32)
for n in j["nodes"]:
    assert "matrix" not in n and "skin" not in n
    if "translation" in n: n["translation"][AX] *= -1
    if "rotation" in n: x, y, z, w = n["rotation"]; n["rotation"] = [x, -y, -z, w] if AX == 0 else [-x, -y, z, w]
for m in j["meshes"]:
    for p in m["primitives"]:
        a = p["attributes"]
        for k in ("POSITION", "NORMAL", "TANGENT"):
            if k not in a: continue
            if a[k] not in done:
                v = np.array(g.get(a[k]), np.float32); v[:, :3] *= flip
                if k == "TANGENT": v[:, 3] *= -1
                done[a[k]] = g.add(v, "VEC4" if k == "TANGENT" else "VEC3", 34962, k == "POSITION")
            a[k] = done[a[k]]
        i = g.get(p["indices"]).ravel().reshape(-1, 3)[:, ::-1]; p["indices"] = g.add(i.astype(np.uint32 if i.max() > 65534 else np.uint16).reshape(-1, 1), "SCALAR", 34963)
g.save(dst); print("mirror_glb: %s, %d KB" % (dst, os.path.getsize(dst) // 1024))
