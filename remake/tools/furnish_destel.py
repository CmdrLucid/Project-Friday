#!/usr/bin/env python3
"""furnish_destel.py [ROOM ..]  -- furnishes the houses of Destel (727 .. 736), the boatman's house (491), the shop behind the water fall (516 517) and the hermits (526 527): writes godot/rooms/room<N>.json
(places of our own models, message numbers; no pictures or texts of the game).  Furniture and walls: lib/destel_rooms_data.py; people, wares, prices, chests, lines: the user's ROM, as tools/furnish.py; what is said at
which stage of the story and who has left: tools/story_rooms.py.  736 = the church of Massan (597) again: same map, same picture.   LANDSTALKER_SEED=1 writes over a file that is there."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "lib")]
import furnish as F, furnish_log as L, destel_rooms_data as DD
STAGE = 27                                  # the way to the lake: the duke has not landed yet
D = "massan_deco/"

def side_way(inner, side, a, b):
    """behind an opening of the wall: [rect that leads away, its direction, where he comes in again, its direction, passes]"""
    X0, Y0, X1, Y1 = inner; m = (a + b) / 2
    return {"S": ([a - 2, Y1 + 10, b - a + 4, 30], [0, 1], [m, Y1 + 24], [0, -1], 24), "E": ([X1 + 10, a - 2, 30, b - a + 4], [1, 0], [X1 + 24, m], [-1, 0], 24),
            "N": ([a - 2, Y0 - 26, b - a + 4, 22], [0, -1], [m, Y0 - 7], [0, 1], 18), "W": ([X0 - 26, a - 2, 22, b - a + 4], [-1, 0], [X0 - 7, m], [1, 0], 18)}[side]

def own(n):
    d = DD.ROOMS[n]; X0, Y0, X1, Y1 = d["inner"]; J = {"note": "seeded by tools/furnish_destel.py from lib/destel_rooms_data.py", "title": d["title"], "shell": "destel_rooms/Room%d" % n, "inner": list(d["inner"]), "dist": d.get("dist", 17), "windows": d["windows"]}
    if d.get("town", 0) is not None:
        J["town"] = d.get("town") or DD.TOWN.get(n, 726); r, dr, at, di, p = side_way(d["inner"], *d["door"]); J["out"] = d.get("out") or {"rect": r, "dir": dr, "scene": "res://route.tscn"}; J["in"] = d.get("enter") or {"at": at, "dir": di, "passes": p}
    J["ways"] = []; J["arrive"] = {}
    if n in DD.DUN:                          # Kazalt: the town is a room of dungeon.gd
        r, dr, at, di, p = side_way(d["inner"], *d["door"]); [J.pop(k, None) for k in ("town", "out", "in")]; J["ways"].append({"rect": r, "dir": dr, "room": 0, "dun": DD.DUN[n]}); J["arrive"]["dun%d" % DD.DUN[n]] = {"at": at, "dir": di, "passes": p}
    for w in d.get("to", []):
        r, dr, at, di, p = side_way(d["inner"], w["side"], w["a"], w["b"]); J["ways"].append({"rect": r, "dir": dr, "room": w["room"]}); J["arrive"]["room%d" % w["room"]] = {"at": at, "dir": di, "passes": p}
    J.setdefault("in", next(iter(J["arrive"].values()), None))
    for k in ("fire", "ladder"):
        if k in d: J[k] = d[k]
    pcs = list(d["F"]) + list(d.get("extra", []))
    for s in "WN":
        for name, t, z, *size in [("Rope_Garland", t, 51.3) for t in d["rope"][s]] + d[s]:
            o = 2.0 if name == "Spear_Short" else .4; f = ("lamps/" if name == "Wall_Candles" else "massan_household/" if name == "Spear_Short" else "destel_things/" if name == "Hide_Grey" else D) + name + ".glb"
            pcs.append({"file": f, "x": X0 + o if s == "W" else t, "y": t if s == "W" else Y0 + o, "z": z, "yaw": 90 if s == "W" else 0, "wall": s, **({"size": size[0]} if size else {})})
    J["pieces"] = pcs; return J, [list(q) for q in d.get("solid", [])]

def church():
    J = json.load(open(os.path.join(F.OUT, "room597.json"))); J.update(note="seeded by tools/furnish_destel.py: room 597 of Massan again (same map, same picture), people, wares and lines of Destel", title="The church of Destel", town=726); J["out"]["scene"] = "res://route.tscn"
    for k in ("talk", "lift", "chests"): J.pop(k, None)
    return J, []

def furnish(n):
    J, solid = church() if n == 736 else own(n); old = J.pop("shop", None); cells = F.pic(n)[3]; wares, chests, lifts = F.folk_in(n, J, cells, (), 0, STAGE)
    if wares:
        F.shop(n, J, wares, [k[:2] for k, v in cells.items() if v["ft"] == 0x0E], {}); S = J["shop"]
        for w in S["wares"]:
            q = next((v for v in old["wares"] if v["item"] == w["item"]), None) if old else None
            if q: w.update({k: q[k] for k in ("x", "y", "z", "yaw", "size") if k in q})
        if old: S["counter"] = old["counter"]
    if chests:
        first = F.ROMB[0x9E78E + n]; J["chests"] = [{"item": {0: "ekeeke", 62: "life_stock"}[F.ROMB[0x9EABE + first + i]], "x": q[0], "y": q[1], "z": q[2], "yaw": q[3]} for i, q in enumerate(chests)]; solid += [[int(q[0] // 16), int(q[1] // 16), 14 + q[2]] for q in chests]
    if n == 729: J["people"][0]["y"] = 280      # in the original he steps to this place now and then, only then one gets past him to the chest (over the counter); here he stands there
    if lifts: J["lift"] = lifts
    if solid: J["solid"] = solid
    L.write(n, J); print("room %d %-30s %3d pieces, %d people, %d lines, %d wares, %d chests" % (n, J["title"], len(J["pieces"]), len(J["people"]), len(J["talk"]), len(wares), len(chests)))

if __name__ == "__main__":
    for n in [int(a) for a in sys.argv[1:] if a.isdigit()] or [*DD.ROOMS, 736]: furnish(n)
