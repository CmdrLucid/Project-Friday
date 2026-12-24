#!/usr/bin/env python3
"""kayla_bath.py -> game/near/castle_folk/Kayla_Bath.glb: Kayla in her bath (room 101, entity 111; user 2026-12-24: 'natuerlich tasteful verdeckt vom Badeschaum').
Taken from her finished model: head, mane, neck, shoulders and upper arms; the body ends below the collarbones, there is nothing under the foam.  The foam lies highest before and behind her and lower at the arms (sprite of entity 111; user: 'nicht ganz so stark mit Bubbles covered, siehe Sprite').
Foot of the model = the rim of the basin (Pool.glb, 16 high, water 44 x 44).  Needs game/near/kayla/Kayla.glb with its Face (face_shapes.py); no Blender."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from face_shapes import Glb, islands, N
CUT = 21.9; DOWN = 21.0                                   # what is lower goes; how deep she sits
g = Glb(N + "kayla/Kayla.glb"); j = g.j; rng = np.random.default_rng(111)
for m in j["meshes"]:
    for p in list(m["primitives"]):
        P = g.get(p["attributes"]["POSITION"]); I = g.get(p["indices"]).ravel().astype(np.int64); T = I.reshape(-1, 3); keep = np.ones(len(T), bool)
        if m["name"] == "Kayla":                          # only skin, choker and hair stay: no clothes, no bands; the body ends at CUT, under the foam
            for q in islands(P, I):
                lo, hi = P[q].min(0), P[q].max(0); w = hi - lo; mk = np.zeros(len(P), bool); mk[q] = True; of = mk[T].any(1); arm = len(q) > 600 and hi[1] < 25 and w[1] > 9
                if arm: continue
                if hi[1] < 24.0 or hi[1] < 25.3 and (w[0] > 8 or lo[1] < 23 and w[0] < 1.4 and hi[1] < 25): keep &= ~of
                elif hi[1] < 25.5 and w[0] > 6: keep &= ~of | (P[T][:, :, 1] > CUT).all(1)
        T = T[keep]
        if not len(T): m["primitives"].remove(p); continue
        p["indices"] = g.add(T.astype(np.uint32 if len(P) > 65535 else np.uint16).reshape(-1, 1), "SCALAR", 34963)
names = [m["name"] for m in j["meshes"] if m["primitives"]]
bad = {i for i, m in enumerate(j["meshes"]) if not m["primitives"]}
for n in j["nodes"]:
    if n.get("mesh") in bad: n.pop("mesh"); n.pop("skin", None)
# ---- the foam
def ball(c, r, n=7, k=11):
    u = np.linspace(0, np.pi, n); v = np.linspace(0, 2 * np.pi, k + 1); U, W = np.meshgrid(u, v, indexing="ij"); q = np.stack([np.sin(U) * np.cos(W), np.cos(U), np.sin(U) * np.sin(W)], 2).reshape(-1, 3); f = []
    for a in range(n - 1):
        for b in range(k): i = a * (k + 1) + b; f += [i, i + 1, i + k + 1, i + 1, i + k + 2, i + k + 1]
    return q * r + np.array(c), q, np.array(f)
B = []
IN = 20.6                                                 # half the opening of the basin: the foam lies IN it, up to its walls and a little below its rim, only round her it is higher (user 2026-12-24: 'die Bubbles sind nicht im Bad')
for x0 in np.arange(-19.6, 19.7, 2.1):                    # a closed layer first, then loose ones on it
    for z0 in np.arange(-19.6, 19.7, 2.1): r = rng.uniform(1.6, 2.3); x, z = np.clip((x0 + rng.uniform(-.5, .5), z0 + rng.uniform(-.5, .5)), -IN + r, IN - r); B.append(((x, -3.4 - r + 3.4 * np.exp(-(np.hypot(x, z) / 10) ** 2) + rng.uniform(-.4, .5), z), r))
for i in range(170): r = rng.uniform(.7, 1.5); x, z = rng.uniform(-IN + r, IN - r, 2); B.append(((x, -3.2 - r * .4 + 3.4 * np.exp(-(np.hypot(x, z) / 10) ** 2) + rng.uniform(-.4, .3), z), r))
TOP = 23.05 - DOWN                                         # the foam before and behind her ends just under the collarbones
for ring, n, h in ((2.2, 14, 0), (3.6, 22, .1), (5.0, 28, .7), (6.6, 34, 1.7), (8.6, 38, 2.7)):
    for i in range(n):
        a = 2 * np.pi * (i + rng.uniform(-.3, .3)) / n; r = rng.uniform(.8, 1.35); side = abs(np.cos(a)) ** 3     # side = towards an arm
        B.append(((ring * 1.15 * np.cos(a), TOP - r - h - 1.5 * side + rng.uniform(-.25, .0), ring * .95 * np.sin(a)), r))
for i in range(26): r = rng.uniform(.9, 1.3); B.append(((rng.uniform(-2.6, 2.6), TOP - r - rng.uniform(0, .5), rng.uniform(-1.8, 2.6)), r))      # and over the end of the body
tint = [(.72, .78, .88), (.80, .76, .82), (.66, .76, .88)]; prims = []
for c in range(3):
    V, M, F, o = [], [], [], 0
    for k, (p, r) in enumerate(B):
        if k % 3 != c: continue
        v, q, f = ball(p, r); V.append(v); M.append(q); F.append(f + o); o += len(v)
    V, M, F = np.concatenate(V).astype(np.float32), np.concatenate(M).astype(np.float32), np.concatenate(F); j["materials"].append({"name": "Foam %d" % c, "pbrMetallicRoughness": {"baseColorFactor": list(tint[c]) + [1.0], "metallicFactor": 0, "roughnessFactor": .35}, "emissiveFactor": [.02, .02, .03]})
    prims.append({"attributes": {"POSITION": g.add(V, "VEC3", 34962, True), "NORMAL": g.add(M, "VEC3", 34962), "TEXCOORD_0": g.add((V[:, [0, 2]] / 32).astype(np.float32), "VEC2", 34962)}, "indices": g.add(F.astype(np.uint16 if len(V) < 65535 else np.uint32).reshape(-1, 1), "SCALAR", 34963), "material": len(j["materials"]) - 1})
j["meshes"].append({"name": "Foam", "primitives": prims}); s = j["scenes"][j.get("scene", 0)]; j["nodes"] += [{"name": "Sits", "children": list(s["nodes"]), "translation": [0, -DOWN, 0]}, {"name": "Foam", "mesh": len(j["meshes"]) - 1}]; s["nodes"] = [len(j["nodes"]) - 2, len(j["nodes"]) - 1]
j["animations"] = [a for a in j["animations"] if a["name"] == "Stand"]
# empty meshes out of the list
ok = [i for i in range(len(j["meshes"])) if i not in bad]; mp = {o: n for n, o in enumerate(ok)}; j["meshes"] = [j["meshes"][i] for i in ok]
for n in j["nodes"]:
    if "mesh" in n: n["mesh"] = mp[n["mesh"]]
out = N + "castle_folk/Kayla_Bath.glb"; g.save(out); print("kayla_bath: %s, %d KB" % (names, os.path.getsize(out) // 1024))
