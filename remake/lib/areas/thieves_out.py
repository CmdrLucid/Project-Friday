#!/usr/bin/env python3
"""thieves_out.py -> assets/rooms/out183.json and out226.json (LOCAL, from the user's ROM): the two places of the thieves' hideout under the open sky.   python3 remake/lib/areas/thieves_out.py
183 = the landing stage of Ryuma: shown by route.gd (godot/areas/thieves_out.gd).   226 = the headland over the hideout: thieves.gd shows this ground, cells and programs are dun226.json.
The reader of the outdoor rooms (tools/outdoor_room.py) gives the land of the map; sea, cliffs and what stands beyond the map are set here after the picture (grid of the height map drawn over it)."""
import json, os, sys, random, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "..", "tools"), os.path.join(HERE, "..")]
import outdoor_room as O
A = os.path.expanduser("~/.landstalker_remake/assets/rooms/")
PINE, FLOWER = "massan_square/Pine.glb", "town_things/Flower_Patch.glb"
def load(n): O.room(n); return json.load(open(A + "out%d.json" % n))
def store(n, o, G, inner):
    import rooms as _rooms
    if not _rooms.may_write(n): return
    o["ground"] = [[x, y, *v] for (x, y), v in sorted(G.items())]; o["inner"] = inner; json.dump(o, open(A + "out%d.json" % n, "w")); K = [v[0] for v in G.values()]; print("thieves_out %d: %s, %d things, exits %s" % (n, {k: K.count(k) for k in set(K)}, len(o["items"]), [(e["to"], e["at"]) for e in o["exits"]]))
def pier():
    O.EXTRA[183] = dict(gap="w"); o = load(183); G0 = {(c[0], c[1]): [c[2], c[3]] for c in o["ground"]}; C = O.rd.load(O.ROM, 183)["cells"]; G = {}; rnd = random.Random(183)
    dock = {(27, 27), (28, 27), (27, 28)}
    for x in range(-14, 58):
        for y in range(-12, 60):
            c = C.get((x, y)); wall = x < 12 and y < 21 and not (x >= 10 and y >= 18) or y < 6      # the high cliff in the west and north
            land = c and y < 33 and x < 29 and not (x in (27, 28) and y < 27) and (x, y) not in dock and c["h"] in (1, 2, 3, 4)
            if x in (27, 28) and 2 <= y < 6: G[(x, y)] = ["w", 1.2]      # the mouth of the cave: the raft sails in here (raft 3 waits at y 64); before, the cliff ran on through the arch (user 2026-12-25)
            elif x < 4 and 20 <= y <= 23: G[(x, y)] = ["d" if y in (21, 22) else "g", 2]
            elif land: v = G0.get((x, y), ["g", 2]); G[(x, y)] = ["d" if v[0] == "d" and not c["blk"] else "g", 2 if c["h"] > 1 else 1]
            elif wall: G[(x, y)] = ["r", 12 + (2 if x < 6 or y < -2 else 0) + (3 if x < -3 or y < -7 else 0)]
            elif x < 4 and y < 26: G[(x, y)] = ["g", 2] if y > 23 and x < 2 else ["r", 12] if y < 20 else ["w", 1.2]
            else: G[(x, y)] = ["w", 1.2]
    green = {(4, 21), (5, 21), (6, 21), (7, 21), (4, 22), (5, 22), (6, 22), (7, 22), (8, 22)}
    for k in green: G[k] = ["d", 2]                         # the lawn of the picture there is where he comes from: the path goes on
    items = [[PINE, x - 192, y - 192, z, (x * 7 + y) % 360, 1] for x, y, z in ((407, 455, 32), (439, 455, 32), (407, 487, 32), (439, 487, 32), (397, 573, 32))] if False else [i for i in o["items"] if i[0] == PINE and 160 < i[1] < 270 and 180 < i[2] < 400 and i[3] in (0, 32)]
    for i in items: i[3] = 32
    items += [[FLOWER, 16 * x + 8, 16 * y + 8, z, w, 1] for x, y, z, w in ((14, 20.6, 32, 0), (15, 20.6, 32, 70), (18, 19.2, 32, 20), (18.6, 20, 32, 120), (17.4, 21, 32, 200), (16.2, 27.6, 32, 40), (17.6, 28.4, 32, 90), (18.4, 27.7, 32, 160))]
    for (x, y), v in G.items():                              # wood on the cliff
        if v[0] == "r" and (x + y) % 2 == 0 and all(G.get((x + a, y + b)) == v for a in (-1, 0, 1) for b in (-1, 0, 1)) and rnd.random() < .6: items.append([PINE, 16 * x + 8 + rnd.uniform(-4, 4), 16 * y + 8 + rnd.uniform(-4, 4), 16 * v[1], rnd.randrange(360), round(rnd.uniform(.9, 1.3), 2)])
    items += [["swamp_things/Cave_Arch_Ochre.glb", 448, 97, 0, 0, 1.5], ["thieves_things/Dark_Mouth.glb", 448, 101, 0, 180, 1.3], ["thieves_things/Raft_Dock.glb", 440, 448, 16, 0, 1]]
    ex = [e for e in o["exits"] if e["to"] == 610]; ex[0].update(at=[-20, 352], dir=[1, 0], zone=[-90, 326, 60, 52], z=32)
    o.update(items=items, exits=ex, way=[[x, y, 2] for x in range(-8, 5) for y in (21, 22)] , houses=[], people=[], foes=[], extra_cells=[[27, 27, 1], [27, 28, 1]], bridge=[])
    store(183, o, G, [4, 31, 2, 41])
def head():
    O.EXTRA[226] = dict(gap="w"); o = load(226); G0 = {(c[0], c[1]): [c[2], c[3]] for c in o["ground"]}; C = O.rd.load(O.ROM, 226)["cells"]; G = {}; rnd = random.Random(226); HOLE = {(x, y) for x in (17, 18) for y in (10, 11, 12)}
    for x in range(-22, 46):
        for y in range(-22, 44):
            c = C.get((x, y)) if y < 25 else None; k = (x, y)
            if k in HOLE: G[k] = ["d", -5]
            elif c and c["h"] == 10: G[k] = ["r", 10]
            elif c and c["blk"]: G[k] = ["g", {6: 4, 4: 2 if x > 16 else 4}.get(c["h"], c["h"])]      # the pines at the rims stand on the lawn
            elif c: v = G0.get(k, ["g", 0])[0]; G[k] = ["d" if v == "d" else "g", c["h"]]
            elif x < 5 and y < 18: t = 1.4 * math.sin(y * .5) + 1.1 * math.sin(y * .23 + 1); G[k] = ["r", 10 if x > -6 + t else 14] if y < 17 + 1.2 * math.sin(x * .7) else ["w", -9]
            elif 5 <= x < 13 + 1.5 * math.sin(y * .8) and -9 + 1.2 * math.sin(x) < y < 4: G[k] = ["r", 5 if y > -4 else 8]
            else: G[k] = ["w", -9]
    items = [i for i in o["items"] if i[0] == PINE and (min(i[1], i[2]) > 0 or C.get((int(i[1] // 16), int(i[2] // 16)))) and i[3] in (32, 64) and 60 < i[1] + i[2] and i[1] < 350]
    items = [i for i in items if G.get((math.floor(i[1] / 16), math.floor(i[2] / 16)), "?")[0] in "g"]
    for i in items: i[3] = 16 * G[(math.floor(i[1] / 16), math.floor(i[2] / 16))][1]
    for (x, y), v in G.items():
        if v[0] == "r" and (x + y) % 2 == 0 and x != 4 and all(G.get((x + a, y + b), "?")[0] == "r" for a in (-1, 0, 1) for b in (-1, 0, 1)) and rnd.random() < .5: items.append([PINE, 16 * x + 8 + rnd.uniform(-4, 4), 16 * y + 8 + rnd.uniform(-4, 4), 16 * v[1], rnd.randrange(360), round(rnd.uniform(.9, 1.25), 2)])
    o.update(items=items, exits=[], way=[], houses=[], people=[], foes=[], extra_cells=[], bridge=[]); store(226, o, G, [0, 22, 4, 20])
if __name__ == "__main__": pier(); head()
