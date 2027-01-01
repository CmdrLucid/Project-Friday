#!/usr/bin/env python3
"""find_unseen.py [--bushes] [ROOM ..]: shut cells of the outdoor rooms where nothing is DRAWN that could stop him (user 2026-12-27: 'kann man nicht vorbeigehen, sieht dort aber nichts').  For every shut cell beside one he can stand on, not more than
MOST above it, it lays the real forms (triangles of all houses, walls, things, plants of the island + the height of the land, insel.bin) from above on a grid of 2 units and asks in how many of the 8 lanes from the neighbour into the cell something rises at least RISE (or the ground falls away).
Prints the places by room, writes OUT (R_OUT, default ~/Project-Friday-Test/lktest/unseen.json): [room, x, y, top of the cell, height he stands on, share that is drawn].  Needs numpy; about 2 minutes for the island."""
import collections, functools, glob, json, math, os, re, struct, sys
import numpy as np
A = os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets"); RES = 2.0; RISE = 6.0; MOST = 200.0
SKIP = ("Rock_Shelf.glb", "Pine.glb", "Shrub.glb", "Church_Path.glb", "Sea_128.glb")      # route.gd GROUND_OF_ROOM: the land brings its own
@functools.lru_cache(None)
def points(rel):
    """points on all triangles of a model, one a square unit or so: x, y (south), z of the game"""
    f = next((p for p in (os.path.join(A, "game/near", rel), os.path.join(A, rel)) if os.path.exists(p)), None)
    if not f: return np.zeros((0, 3), np.float32)
    b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]; out = []
    def acc(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); t = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]; c = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; w = np.dtype(t).itemsize * c; s = v.get("byteStride", w)
        r = np.frombuffer(B, np.uint8, count=s * (a["count"] - 1) + w, offset=o); q = np.lib.stride_tricks.as_strided(r, (a["count"], w), (s, 1)).copy().view(t).reshape(a["count"], c).astype(np.float64); return q / {"i2": 32767.0, "u2": 65535.0, "i1": 127.0, "u1": 255.0}.get(t[-2:], 1.0) if a.get("normalized") else q
    def go(i, M):
        nd = j["nodes"][i]; m = np.array(nd["matrix"], float).reshape(4, 4).T if "matrix" in nd else np.eye(4)
        if "matrix" not in nd:
            x, y, z, w = nd.get("rotation", (0, 0, 0, 1)); R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
            m[:3, :3] = R * np.array(nd.get("scale", (1, 1, 1))); m[:3, 3] = nd.get("translation", (0, 0, 0))
        M = M @ m
        if "mesh" in nd:
            for p in j["meshes"][nd["mesh"]]["primitives"]:
                if p.get("mode", 4) != 4: continue
                v = acc(p["attributes"]["POSITION"]) @ M[:3, :3].T + M[:3, 3]; t = acc(p["indices"]).astype(int).reshape(-1, 3) if "indices" in p else np.arange(len(v)).reshape(-1, 3); a, b_, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
                ar = np.linalg.norm(np.cross(b_ - a, c - a), axis=1) / 2; k = np.clip(np.ceil(ar * .8), 1, 4000).astype(int); i_ = np.repeat(np.arange(len(t)), k); r = np.random.default_rng(1).random((len(i_), 2)); f_ = r.sum(1) > 1; r[f_] = 1 - r[f_]; out.append(a[i_] + r[:, :1] * (b_ - a)[i_] + r[:, 1:] * (c - a)[i_]); out.append(v)
        for q in nd.get("children", []): go(q, M)
    for i in j["scenes"][j.get("scene", 0)]["nodes"]: go(i, np.eye(4))
    P = np.concatenate(out) if out else np.zeros((0, 3)); return P[:, [0, 2, 1]].astype(np.float32)
def main():
    D = json.load(open(A + "/landscape/insel.json")); W = json.load(open(A + "/landscape/insel.walk")); land = np.fromfile(A + "/landscape/insel.bin", np.float16).reshape(D["h"], D["w"]); want = {a for a in sys.argv[1:] if a.isdigit()} or set(D["rooms"]); G = collections.defaultdict(lambda: -1e9)
    def lies(x, y): u = np.clip(((x - D["x"]) / D["res"]).astype(int), 0, D["w"] - 1); v = np.clip(((y - D["y"]) / D["res"]).astype(int), 0, D["h"] - 1); return land[v, u].astype(float)
    grid = {}
    def put(rel, x, y, z, yaw, s):
        P = points(rel)
        if not len(P): return
        a = math.radians(yaw); c, s_ = math.cos(a) * s, math.sin(a) * s; X = P[:, 0] * c + P[:, 1] * s_ + x; Y = -P[:, 0] * s_ + P[:, 1] * c + y; Z = P[:, 2] * s + z; kx = np.floor(X / RES).astype(np.int64); ky = np.floor(Y / RES).astype(np.int64); cx, cy = kx // 8, ky // 8
        o = np.lexsort((cy, cx)); cx, cy, kx, ky, Z = cx[o], cy[o], kx[o], ky[o], Z[o]; e = np.flatnonzero(np.r_[True, (np.diff(cx) != 0) | (np.diff(cy) != 0)]); e = np.r_[e, len(cx)]
        for p, q in zip(e, e[1:]): g = grid.setdefault((int(cx[p]), int(cy[p])), np.full((8, 8), -1e9)); np.maximum.at(g, (ky[p:q] % 8, kx[p:q] % 8), Z[p:q])
    R = {n: r for n, r in D["rooms"].items()}
    shut_w = {(c[0] + R[n][0] // 16, c[1] + R[n][1] // 16) for n, q in W.items() if n in R for c in q["set"] if c[3]}
    for k, f in (("pine", "plants_land/Pine.glb"), ("shrub", "plants_land/Shrub.glb"), ("rock", "plants_land/Boulder.glb"), ("dead", "plants_land/Dead.glb")):
        for p in D["plants"].get(k, []):
            x, y = p[0], p[1]
            if k == "shrub":      # landscape.gd _bushes_on_their_cells
                c = (x // 16, y // 16)
                if c in shut_w: x, y = min(max(x, c[0] * 16 + 6), c[0] * 16 + 10), min(max(y, c[1] * 16 + 6), c[1] * 16 + 10)
            put(f, x, y, p[2], p[3], p[4])
    for n, r in R.items():
        f = A + "/rooms/out%s.json" % n
        if not os.path.exists(f): continue
        d = json.load(open(f))
        for i in d["items"] + [[b[0], b[1], b[2], b[3], b[4], 1.0] for b in d.get("baked", [])]:
            if not i[0].endswith(SKIP): put(i[0], i[1] + r[0], i[2] + r[1], i[3] + r[2], i[4], i[5])
    out = []
    for n in sorted(want, key=int):
        r = R[n]; f = A + "/rooms/room%s_cells.json" % n
        if not os.path.exists(f): continue
        d = json.load(open(A + "/rooms/out%s.json" % n)); C = {(c[0], c[1]): [c[2] * 16.0, bool(c[3])] for c in json.load(open(f))["cells"]}
        for k in ("extra_cells", "soft"): C.update({(c[0], c[1]): [c[2] * 16.0, False] for c in d.get(k, [])})
        for c in d.get("way", []): C.setdefault((c[0], c[1]), [c[2] * 16.0, False])
        w = W.get(n, {}); far = set()
        for c in w.get("set", []): C[(c[0], c[1])] = [float(c[2]), bool(c[3])]; far |= {(c[0], c[1])} if len(c) > 4 and int(c[4]) != int(n) else set()
        for c in w.get("set", []) * 3:      # route.gd _cells_of: the top of a bush as high as the ledge beside it
            if c[3] and C[(c[0], c[1])][1] and any(q and not q[1] and abs(q[0] - c[2]) < 3 for q in (C.get((c[0] + a, c[1] + b)) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))): C[(c[0], c[1])] = [float(c[2]), False]
        wet = {(c[0], c[1]) for c in d["ground"] if c[2] in "wb"}
        soft = {(w["x"] + x, w["y"] + y) for y, row in enumerate(w.get("soft", [])) for x, v in enumerate(row) if v == "1"}
        doors = {(h["cell"][0], h["cell"][1]) for h in d.get("houses", [])}
        for (x, y), c in C.items():
            if not c[1] or (x, y) in far or (x, y) in wet or any((x + a * k, y + b * k) in doors for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) for k in (1, 2)): continue      # water and house doors are seen
            def top_of(x, y):
                X = (x * 16 + np.arange(8) * 2 + 1 + r[0]).astype(float); Y = (y * 16 + np.arange(8) * 2 + 1 + r[1]).astype(float); L = lies(*np.meshgrid(X, Y)) - r[2]; g = grid.get((x + r[0] // 16, y + r[1] // 16)); return np.maximum(L, g - r[2]) if g is not None else L
            T = top_of(x, y)
            if float(lies(np.array([x * 16 + 8. + r[0]]), np.array([y * 16 + 8. + r[1]]))[0]) < D['sea'] + 6: continue
            best = None
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = C.get((x + a, y + b))
                if q is None or q[1] or (x + a, y + b) in far: continue
                h = float(lies(np.array([(x + a) * 16 + 8 + r[0]]), np.array([(y + b) * 16 + 8 + r[1]]))[0] - r[2]) if (x + a, y + b) in soft else q[0]
                if c[0] - h > MOST or c[0] < h - 4: continue
                N = top_of(x + a, y + b); Q = np.concatenate([N[:, 4:], T], 1) if a == -1 else np.concatenate([T, N[:, :4]], 1) if a == 1 else np.concatenate([N[4:], T]) if b == -1 else np.concatenate([T, N[:4]])
                on = (Q > h + RISE) | (Q < h - 14); s = float(on.any(1 if a else 0).mean()); best = (h, s) if best is None or s < best[1] else best      # share of the lanes in which something rises before him (a fence is thin) or the ground falls away
            if best and best[1] < .4: out.append([int(n), x, y, c[0], round(best[0], 1), round(best[1], 2)])
    if "--bushes" in sys.argv:      # since 2026-12-31 after the DRAWING (pictures: rom_picture.py, see plant_check.py).  In plain sight and no plant drawn: no bush of ours; where nothing at all rises the cell is open (godot/rooms/open_cells.json), else it stays shut, the wall beside it is the reason.  Hidden in the drawing: a bush as before (godot/rooms/bushes.json, landscape.gd more_bushes)
        import plant_check as PC
        from landscape import GATED
        B = {}; O = {}; kept = collections.Counter(); side = ((1, 0), (-1, 0), (0, 1), (0, -1)); planted = {int(v) for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rooms", "land_*.json")) for v in json.load(open(f)).get("planted", [])}; rooms = {}
        for n, x, y, top, h, s in out:
            if int(n) in planted: continue      # the Greenmaze: a missing fir goes into the room file, never a bush of ours
            d = json.load(open(A + "/rooms/out%d.json" % n)); kind = {(c[0], c[1]): c[2] for c in d["ground"]}; r = R[str(n)]; l = float(lies(np.array([x * 16 + 8. + r[0]]), np.array([y * 16 + 8. + r[1]]))[0] - r[2])
            if (x, y) in {(c[0], c[1]) for c in W.get(str(n), {}).get("set", [])} or kind.get((x, y), "g") != "g" or d.get("paved") or abs(l - h) > 7: continue
            if n not in rooms:
                C = {(c[0], c[1]): (c[2], c[3]) for c in json.load(open(A + "/rooms/room%d_cells.json" % n))["cells"]}; free = {k: c[0] * 16.0 for k, c in C.items() if not c[1]}
                for k in ("extra_cells", "soft", "way"): free.update({(c[0], c[1]): c[2] * 16.0 for c in d.get(k, [])})
                part = {}
                for k in free:      # what hangs together on foot: a cell that would join two parts stays shut (no short cuts the original does not have)
                    if k in part: continue
                    part[k] = k; todo = [k]
                    for c in todo:
                        for q in side:
                            q = (c[0] + q[0], c[1] + q[1])
                            if q in free and q not in part and abs(free[q] - free[c]) < 17: part[q] = k; todo.append(q)
                rooms[n] = (PC.drawing(n), C, part)
            im, C, part = rooms[n]; look = PC.look(im, C, (x, y)) if im is not None and (x, y) in C else (True,)
            if look[0] or look[3] > .6: B.setdefault(str(n), []).append([x, y, round(l, 1)]); kept["hidden: bush"] += 1; continue
            if look[1] >= .2: kept["fir drawn: belongs into the room file"] += 1; print("find_unseen: %d: %d,%d shows a fir" % (n, x, y)); continue
            if int(n) in GATED: kept["shut, a gated room"] += 1; continue
            if s > .15: kept["shut, the wall is seen"] += 1; continue
            if len({part[q] for q in ((x + a, y + b) for a, b in side) if q in part}) > 1: kept["shut, would be a short cut"] += 1; print("find_unseen: %d: %d,%d would join two parts, stays shut" % (n, x, y)); continue
            O.setdefault(str(n), []).append([x, y, round(l, 1)]); kept["open"] += 1
        for name, v in (("bushes", B), ("open_cells", O)): json.dump(v, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "godot", "rooms", name + ".json"), "w"), separators=(",", ":"))
        print("find_unseen:", dict(kept))
    o = os.environ.get("R_OUT") or os.path.expanduser("~/Project-Friday-Test/lktest/unseen.json"); json.dump(out, open(o, "w")); c = collections.Counter(q[0] for q in out); print("find_unseen: %d shut cells with nothing drawn, in %d rooms -> %s" % (len(out), len(c), o)); print(" ".join("%d:%d" % q for q in c.most_common()))
if __name__ == "__main__": main()
