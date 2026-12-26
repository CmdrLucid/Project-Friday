#!/usr/bin/env python3
"""furnish_log.py [ROOM ...]  -- furnishes the log houses of Gumi (604 .. 609): writes godot/rooms/room<N>.json (places of our own models, message numbers; no pictures or texts of the game).
  607 608 609      the same maps and pictures as Massan's church 597, inn 598 and bedrooms 600 (compared pixel by pixel): their pieces are taken over, people, wares and texts are Gumi's own
  604 605 606      furniture read by hand (F); what hangs on the walls is FOUND: every wall piece of Massan's rooms (its place is known) is cut out of the picture there and searched in the palette NUMBERS of the new room;
                   the way from there to here follows from the projection: U = x - y + 1184, V = (x + y) / 2 + 192 - z
  people, texts, chests, wares, prices   as tools/furnish.py (room table, tools/room_talk.py at the story stage of the happy village, ShopScript, ChestContents)"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
import furnish as F, room_talk, roomgraph
STAGE = 5                                   # Gumi after the rescue, as route.gd shows it outside (603)
SAME = {607: 597, 608: 598, 609: 600}; ASSETS = os.path.expanduser("~/.landstalker_remake/assets/"); MASSAN = (593, 594, 595, 596, 597, 598, 599, 600)
G, H, I, D = "gumi_things/", "massan_furniture/", "massan_inn_church/", "massan_deco/"
def P(file, x, y, z=0, yaw=0, **k): return {"file": file + ".glb", "x": x, "y": y, **({"z": z} if z else {}), "yaw": yaw, **k}
ROOMS = {
 604: dict(title="The house with the bunk bed", inner=(208, 208, 320, 320), door=("S", 256, 272), windows=[["W", 257, 271, 24, 48, .6], ["N", 257, 271, 24, 48, .4], ["N", 289, 303, 24, 48, .4]],
      F=[P(G + "Bunk_Bed", 232, 224, yaw=90), P(G + "Bunk_Ladder", 232, 242.3), P(I + "Plank_Box_1", 215.6, 248.6, stretch=[.86, 1, 1]), P(I + "Plank_Box_1", 248.4, 248.6, stretch=[.86, 1, 1]),
         P(H + "Shelf", 216.4, 304, yaw=90), P(D + "Stone_Idol", 215.5, 310.5, 34.1, 60), P(D + "Flower_Vase", 219, 299, 34.1, 30), P(H + "Jar", 264.5, 217.5, yaw=20), P(H + "Jar", 280.5, 217.5, yaw=140), P(H + "Jar", 296.5, 217.5, yaw=260), P(G + "Mat_64x48", 272, 280)],
      rope=dict(W=(216, 248, 312), N=(216, 232, 296)), W=[("Paper_Note", 283.4, 40.5), ("Shield_Round", 248, 16), ("Spear_Short", 267.7, 0)], N=[("Painted_Cloth", 263.8, 49), ("Paper_Note", 276.6, 20.5), ("Paper_Note", 316, 32.6), ("Mask", 311.5, .5)],
      ladder=dict(x=232, y=242.3, dir=[0, -1], top=48)),
 605: dict(title="The house with the idol", inner=(32, 32, 144, 144), door=("E", 80, 96), windows=[["W", 113, 127, 24, 48, .6], ["N", 97, 111, 24, 48, .4]], fire=[96, 10, 96],
      F=[P(H + "Straw_Bed", 48.5, 120), P(G + "Shelf_48", 56, 40.4), P(H + "Sack", 88.5, 42.3, yaw=20), P("massan_stone/Boulder", 105, 42), P(I + "Mat_64", 97, 97), P(H + "Fire_Pit", 96, 96, .5), P(D + "Flask_Blue", 72.5, 37.6, 34.1), P(D + "Glass_Ball", 64.5, 45, 34.1), P(D + "Glass_Ball", 69.5, 43.4, 34.1)],
      rope=dict(W=(56, 88, 136), N=(40, 104, 136)), W=[("Paper_Note", 59.4, 40.5), ("Paper_Note", 132, 20.5), ("Mask", 71.5, 29.7), ("Mask", 87.5, 29.7), ("Shield_Round", 72.5, .6), ("Fringe_Hanging", 111.6, 39), ("Spear_Short", 51, 0)],
      N=[("Painted_Cloth", 55.8, 34.2), ("Paper_Note", 76, 48.6), ("Shield_Round", 88, 32), ("Paper_Note", 92, 16.6), ("Fringe_Hanging", 124.3, 41, .88), ("Spear_Short", 114.5, 0), ("Spear_Short", 122.5, 0), ("Spear_Short", 130.5, 0)],
      take=[dict(item="idol_stone", file=G + "Idol_Stone.glb", x=40, y=40.5, z=34.1, yaw=20)]),
 606: dict(title="House in Gumi", inner=(32, 32, 144, 144), door=("S", 80, 96), windows=[["W", 49, 63, 24, 48, .6], ["N", 65, 79, 24, 48, .4], ["N", 113, 127, 24, 48, .4]],
      F=[P(H + "Straw_Bed", 48.5, 56), P(H + "Shelf", 40.4, 96, yaw=90), P(H + "Jar", 41, 121, yaw=20), P(G + "Low_Shelf_2", 80, 40.4), P(H + "Sack", 105, 42, yaw=-150), P(G + "Mat_32x48", 96, 88.5),
         P(D + "Flask_Blue", 69.5, 37, 16.1), P(D + "Glass_Ball", 76.5, 44, 16.1), P(D + "Wooden_Figure", 82, 40.5, 16.1, 25), P(D + "Flower_Vase", 89, 38, 16.1, 70)],
      rope=dict(W=(40, 56, 120), N=(72, 120, 136)), W=[("Paper_Note", 68.6, 28.2), ("Spear_Short", 101, 34.1, .7), ("Shield_Round", 90, 34.1), ("Mask", 119.5, 29.7), ("Spear_Short", 133, 0)],
      N=[("Fringe_Hanging", 53, 39), ("Paper_Note", 85.5, 44.6), ("Painted_Cloth", 103.8, 32), ("Paper_Note", 140, 24.5), ("Mask", 117, .5)]),
 499: dict(title="The fisherman's hut", town=468, stage=None, inner=(48, 48, 160, 160), door=("S", 112, 128), windows=[], fire=[128, 10, 112],
      F=[P(H + "Straw_Bed", 64.5, 72), P(H + "Shelf_Tall", 104, 56.4), P(H + "Jar", 137, 58, yaw=20), P(H + "Fire_Pit", 128, 112, .5), P(D + "Bowl", 128, 112, 9.5), P(D + "Flask_Blue", 98, 55, 48.1), P(D + "Flask_Blue", 118, 57, 48.1)],
      rope=dict(W=(56, 72, 88), N=(64, 88, 152)), W=[("Hanging_Fern", 64, 30), ("Hanging_Fern", 82, 28), ("Spear_Short", 127, 14), ("Spear_Short", 134, 14)], N=[("Spear_Short", 151, 14), ("Spear_Short", 157, 14)]),
}
TITLE = {607: "The church of Gumi", 608: "The inn of Gumi", 609: "The inn of Gumi, upstairs"}

def write(n, J):
    J = {k: v for k, v in J.items() if k != "pieces"} | {"pieces": J["pieces"]}; head = {k: v for k, v in J.items() if k != "pieces"}; s = json.dumps(head, ensure_ascii=False, indent=1)
    if os.path.exists(os.path.join(F.OUT, "room%d.json" % n)) and not (os.environ.get("LANDSTALKER_SEED") or "--seed" in sys.argv):      # a room file of ours (user 2026-12-25)
        print("furnish_log: room%d.json is a room file of ours: not overwritten (LANDSTALKER_SEED=1 to make it again)" % n); return
    open(os.path.join(F.OUT, "room%d.json" % n), "w").write(s[:-2] + ',\n "pieces": [\n' + ",\n".join("  " + json.dumps(p) for p in J["pieces"]) + "]\n}\n")
def own(n):
    d = ROOMS[n]; X0, Y0, X1, Y1 = d["inner"]; s, a, b = d["door"]; m = (a + b) / 2
    J = {"note": "made by tools/furnish_log.py and the user's ROM; do not edit by hand", "title": d["title"], "shell": "massan_rooms/Room%d" % n, "inner": list(d["inner"]), "town": d.get("town", 601), "windows": d["windows"],
         "out": {"rect": [X1 + 10, a - 2, 30, b - a + 4] if s == "E" else [a - 2, Y1 + 10, b - a + 4, 30], "dir": [1, 0] if s == "E" else [0, 1], "scene": "res://route.tscn"},
         "in": {"at": [X1 + 24, m] if s == "E" else [m, Y1 + 24], "dir": [-1, 0] if s == "E" else [0, -1], "passes": 24}}
    for k in ("fire", "ladder", "take"):
        if k in d: J[k] = d[k]
    pcs = list(d["F"])
    for side in "WN":
        for name, t, z, *size in [("Rope_Garland", t, 51.3) for t in d["rope"][side]] + d[side]:
            o = 2.0 if name == "Spear_Short" else .4; f = ("massan_household/" if name == "Spear_Short" else D) + name + ".glb"
            pcs.append({"file": f, "x": X0 + o if side == "W" else t, "y": t if side == "W" else Y0 + o, "z": z, "yaw": 90 if side == "W" else 0, "wall": side, **({"size": size[0]} if size else {})})
    J["pieces"] = pcs; return J
def inn_church(n):
    J = json.load(open(os.path.join(F.OUT, "room%d.json" % SAME[n])))
    J.update(note="made by tools/furnish_log.py: room %d of Massan again (same map, same picture), people, wares and texts of Gumi; do not edit by hand" % SAME[n], title=TITLE[n], town=601)
    if "out" in J: J["out"]["scene"] = "res://route.tscn"
    swap = {597: 607, 598: 608, 600: 609}
    for w in J.get("ways", []): w["room"] = swap.get(w["room"], w["room"])
    J["arrive"] = {"room%d" % swap.get(int(k[4:]), int(k[4:])): v for k, v in J.get("arrive", {}).items()}
    for k in ("talk", "lift", "chests"): J.pop(k, None)
    return J
def furnish(n):
    J = own(n) if n in ROOMS else inn_church(n); old = J.pop("shop", None); cells = F.pic(n)[3]; base = int(J.get("lower", 0)) // 16
    wares, chests, lifts = F.folk_in(n, J, cells, (), base, ROOMS.get(n, {}).get("stage", STAGE)); solid = [list(q) for q in J.get("solid", [])] if n in ROOMS else []
    if wares:
        ce = [(k[0], k[1]) for k, v in cells.items() if v["ft"] == 0x0E]; F.shop(n, J, wares, ce, {}); S = J["shop"]
        if old:                          # the places on the benches as set by hand in Massan
            S["counter"] = old["counter"]
            for w in S["wares"]:
                q = next((v for v in old["wares"] if v["item"] == w["item"]), None)
                if q: w.update({k: q[k] for k in ("x", "y", "z", "yaw", "size") if k in q})
    if chests:
        first = F.ROMB[0x9E78E + n]; J["chests"] = [{"item": {0: "ekeeke", 62: "life_stock"}[F.ROMB[0x9EABE + first + i]], "x": q[0], "y": q[1], "z": q[2], "yaw": q[3]} for i, q in enumerate(chests)]; solid += [[int(q[0] // 16), int(q[1] // 16), 14 + q[2]] for q in chests]
    if lifts: J["lift"] = lifts
    if solid: J["solid"] = solid
    write(n, J); print("room %d %-28s %3d pieces, %d people, %d texts, %d wares, %d chests, %d vases" % (n, J["title"], len(J["pieces"]), len(J["people"]), len(J["talk"]), len(wares), len(chests), len(lifts)))

def bounds(file, _c={}):
    if file not in _c:
        import struct
        b = open(ASSETS + file, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); a = [j["accessors"][q["attributes"]["POSITION"]] for m in j["meshes"] for q in m["primitives"]]
        _c[file] = np.min([q["min"] for q in a], 0), np.max([q["max"] for q in a], 0)
    return _c[file]
def uv(x, y, z): return x - y + 1184, (x + y) / 2 + 192 - z
def rect(p):
    """what the piece covers in the picture"""
    lo, hi = bounds(p["file"]); s = p.get("size", 1); Q = []
    for a in (lo[0], hi[0]):
        for z in (lo[1], hi[1]): x, y = (a * s, 0) if p["wall"] == "N" else (0, -a * s); Q.append(uv(p["x"] + x, p["y"] + y, p.get("z", 0) + z * s))
    Q = np.array(Q); return [int(round(v)) for v in (*Q.min(0), *Q.max(0))]
def walls(n, d, lower=0):
    """pieces on the walls of room n"""
    im, U0, V0, cells = F.pic(n); Hh, W = im.shape; X0, Y0 = d["inner"][:2]; hits = []; seen = set()
    for r in MASSAN:
        src, su, sv, _ = F.pic(r); J = json.load(open(os.path.join(F.OUT, "room%d.json" % r))); low = J.get("lower", 0)
        for p in J["pieces"]:
            if "wall" not in p: continue
            q = dict(p, z=p.get("z", 0) + low); a, b, c, e = rect(q); a, b, c, e = max(0, a - su), max(0, b - sv), min(src.shape[1], c - su), min(src.shape[0], e - sv)
            if c - a < 5 or e - b < 5: continue
            s = src[b:e, a:c]; key = (p["file"], p["wall"], s.tobytes())
            if key in seen: continue
            seen.add(key); h, w = s.shape
            for y in range(b % 8 - 8, Hh, 8):
                for x in range(a % 8 - 8, W, 8):
                    t0, t1, l0, l1 = max(0, y), min(Hh, y + h), max(0, x), min(W, x + w)
                    if (t1 - t0) * (l1 - l0) < .75 * h * w: continue
                    k = float((im[t0:t1, l0:l1] == s[t0 - y:t1 - y, l0 - x:l1 - x]).mean())
                    if k < .80: continue
                    dU, dV = (x + U0) - (a + su), (y + V0) - (b + sv); o = {k_: v for k_, v in p.items() if k_ not in ("x", "y", "z")}
                    if p["wall"] == "N": gy = Y0 + (p["y"] - J["inner"][1]); U = p["x"] - p["y"] + dU; gx = U + gy; 
                    else: gx = X0 + (p["x"] - J["inner"][0]); U = p["x"] - p["y"] + dU; gy = gx - U
                    V = (p["x"] + p["y"]) / 2 - p.get("z", 0) - low + dV; z = (gx + gy) / 2 - V - lower
                    hits.append((k, h * w, dict(o, x=round(gx, 1), y=round(gy, 1), z=round(z, 1))))
    hits.sort(key=lambda q: -q[0]); keep = []
    for k, a, p in hits:
        if not (X0 - 2 < p["x"] < d["inner"][2] and Y0 - 2 < p["y"] < d["inner"][3] and -1 <= p["z"] < 66): continue
        if any(p["wall"] == g["wall"] and p["file"] == g["file"] and abs(p["x"] - g["x"]) + abs(p["y"] - g["y"]) < 9 and abs(p["z"] - g["z"]) < 9 for _, g in keep): continue
        keep.append((k, p))
    return keep

if __name__ == "__main__":
    if "--walls" in sys.argv:            # what the comparison of the pictures finds (the lists W / N above come from it; ropes: the orange pixels, every 8)
        for n in ROOMS:
            print("---", n)
            for k, p in sorted(walls(n, ROOMS[n]), key=lambda q: (q[1]["wall"], q[1]["x"] + q[1]["y"])): print("  %.2f %s %-34s x %6.1f y %6.1f z %5.1f" % (k, p["wall"], p["file"], p["x"], p["y"], p["z"]))
    else:
        for n in [int(a) for a in sys.argv[1:]] or [*ROOMS, *SAME]: furnish(n)
