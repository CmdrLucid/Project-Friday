#!/usr/bin/env python3
"""outdoor_room.py ROOM ... -> ~/.landstalker_remake/assets/rooms/out<ROOM>.json (LOCAL, read from the user's ROM; never in git): what an outdoor room is made of.
Read by recipes/outdoor_ground.py (Blender: the ground) and godot/route.gd (plants, exits, things).   All cells = height map cells (game cell - 12), 16 units.
  ground  [x, y, kind, height] kind g lawn, d path, w water, r rock (height = its top), ring cells outside the map included (RING wide: nearest edge cell carries on, so nobody looks into the void)
  items   [file, x, y, z, yaw, scale] in units; plants from landstalker/data/plants.json, trees of the ring are ours;   exits {to, at, dir, zone, z};   world = place on the world map (tools/worldmap/map_overworld.json)
Missing cells inside the map: water if the picture is blue there, else rock (the drawing shows a cliff face there while both sides have the same floor height; ours: a ridge of rock)."""
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LS = os.path.join(HERE, "..", "..", "landstalker"); sys.path[:0] = [os.path.join(HERE, "..", "lib"), os.path.join(LS, "tools")]
import roomdata as rd, roomgraph, romrender
RING = 9; ROM = os.path.expanduser(os.environ.get("R_ROM", "~/Documents/NonSteamGames/landstalker/landstalker.md")); N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
# things the map cannot tell: room -> extra items (file, x, y, z, yaw, scale) in units, bridge = cells of water that can be walked on
EXTRA = {425: dict(ridge=.55),      # a high cliff is drawn between the upper path and the meadow, but both have the same height in the map: a low edge of rock, else it hides Nigel
         424: dict(gap="w", bridge=[(x, y) for x in (21, 22) for y in (16, 17, 18)], items=[("town_things/Flower_Row.glb", 366, 196, 0, 0, 1), ("town_things/Flower_Patch.glb", 398, 206, 0, 40, 1)])}
SAME = {434: 427, 435: 427, 437: 428, 452: 453, 448: 450, 456: 446}      # one map, one ground

def room(n):
    R = rd.classify(rd.load(ROM, n)); C = R["cells"]; g, r, pa, pb, pal = R["planes"]; tp = romrender.tile_cache(g["tiles"]); rnd = random.Random(n); ex = EXTRA.get(n, {})
    wet_at = lambda x, y, h: rd.kind_of(rd.ground_colour(pb, tp, pal, x, y, h)) == "water"
    near8 = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
    P = {}                                                                    # plants stand a little south east of the middle of their cell
    for q in json.load(open(os.path.join(LS, "data", "plants.json")))["rooms"].get(str(n), []): P[(math.floor(q[1] / 16 - .3) - 12, math.floor(q[2] / 16 - .3) - 12)] = (q[0], q[3])
    ex_cells = {(d[0], d[1]) for d in R["doors"]}; xs = [k[0] for k in C if k not in ex_cells]; ys = [k[1] for k in C if k not in ex_cells]
    import collections
    cx, cy = collections.Counter(xs), collections.Counter(ys); X = [x for x in sorted(cx) if cx[x] > 5]; Y = [y for y in sorted(cy) if cy[y] > 5]; x0, x1, y0, y1 = X[0], X[-1], Y[0], Y[-1]; G = {}
    cls = {p: q.get("obj", {}).get(p) or q["cls"] for q in R["groups"] for p in q["cells"]}
    for k, c in C.items():
        kind = {"grass": "g", "dirt": "d", "water": "w"}[c["kind"]]
        if k in P: G[k] = ["g", P[k][1] / 16]
        elif c["blk"] and cls.get(k) in ("pine", "bush"): G[k] = ["g", 0]; P[k] = ("wood", 0)          # forest without a listed plant
        elif c["blk"]: G[k] = ["w", 0] if any(wet_at(*k, h) for h in (0, 1)) else ["r", c["h"]]
        else: G[k] = ["d" if kind == "w" else kind, c["h"]]
    # hedge tops and the crown of the big tree can be walked on in the original: their cells are ground with a plant on it
    for _ in range(12):
        new = {}
        for k, v in G.items():
            if k in P or v[0] == "r": continue
            q = [P[(k[0] + a, k[1] + b)] for a, b in near8 if (k[0] + a, k[1] + b) in P and P[(k[0] + a, k[1] + b)][1] < 16 * v[1]]
            if q and (C[k]["h"] - q[0][1] / 16) in (1, 2, 3): new[k] = ("crown" if q[0][0] in ("bigtree", "crown") else "bush", q[0][1])
        if not new: break
        for k, v in new.items(): P[k] = v; G[k] = [G[k][0], v[1] / 16]
    todo = {k for k in P if k in G}; done = {k for k in G if k not in P and G[k][0] != "r"}      # the ground under a wood goes on level from the open ground beside it
    while todo and done:
        new = {k: min(G[(k[0] + a, k[1] + b)][1] for a, b in N4 if (k[0] + a, k[1] + b) in done) for k in todo if any((k[0] + a, k[1] + b) in done for a, b in N4)}
        if not new: break
        for k, h in new.items(): G[k][1] = h; P[k] = (P[k][0], 16 * h)
        todo -= set(new); done |= set(new)
    for k in ex.get("bridge", []): G[k] = ["w", G.get(k, [0, 0])[1]]
    gap = {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)} - set(G)
    while gap:                                                                # a gap = one piece of water or rock
        st = [gap.pop()]; comp = set(st)
        while st:
            x, y = st.pop()
            for a, b in N4:
                q = (x + a, y + b)
                if q in gap: gap.remove(q); comp.add(q); st.append(q)
        near = [G[(x + a, y + b)] for x, y in comp for a, b in N4 if (x + a, y + b) in G]; h = [v[1] for v in near if v[0] != "r"] or [v[1] for v in near] or [0]
        lo = int(min(h)); blue = {q: wet_at(*q, lo) for q in comp}; n_blue = sum(blue.values())
        if ex.get("gap") == "w" or n_blue > .85 * len(comp): blue = dict.fromkeys(comp, True)
        elif n_blue < .06 * len(comp): blue = dict.fromkeys(comp, False)
        else:                                                                 # river and cliff in one gap: every cell by its picture, single cells follow their neighbours; a bank painted brown at the river belongs to the water
            for _ in range(4): blue = {q: (sum(blue.get((q[0] + a, q[1] + b), blue[q]) for a, b in near8) + blue[q]) >= 4 for q in blue}
            blue = {q: blue[q] or any(blue.get((q[0] + a, q[1] + b), False) for a, b in near8) for q in blue}      # the painted bank is water too
        for q in comp: G[q] = ["w", lo] if blue[q] else ["r", max(h) + ex.get("ridge", 2.0)]
    # exits: the record's cell is the first of the passage; it leaves the map on the nearest side
    E = []; conns = [c for c in roomgraph.read(R["rom"])["conns"] if n in (c["r1"], c["r2"])]
    for c in conns:
        x, y, to, tx, ty = (c["x1"], c["y1"], c["r2"], c["x2"], c["y2"]) if c["r1"] == n else (c["x2"], c["y2"], c["r1"], c["x1"], c["y1"]); x -= 12; y -= 12
        d = {(1, 0): x1 - x, (-1, 0): x - x0, (0, 1): y1 - y, (0, -1): y - y0}; s = min(d, key=d.get)
        if d[s] > 3: continue                                                 # a cave or a tree in the middle of the room: later
        run = [(x, y)]; u = (abs(s[1]), abs(s[0]))
        for sg in (1, -1):
            q = (x + sg * u[0], y + sg * u[1])
            while q in ex_cells and len(run) < 6: run.append(q); q = (q[0] + sg * u[0], q[1] + sg * u[1])
        mx = sum(q[0] for q in run) / len(run) * 16 + 8; my = sum(q[1] for q in run) / len(run) * 16 + 8; edge = {(1, 0): x1 * 16 + 16, (-1, 0): x0 * 16, (0, 1): y1 * 16 + 16, (0, -1): y0 * 16}[s]; w = len(run) * 8 + 6
        z = 16 * next((G[(q[0] - s[0] * k, q[1] - s[1] * k)][1] for k in range(1, 6) for q in run if (q[0] - s[0] * k, q[1] - s[1] * k) in G and G[(q[0] - s[0] * k, q[1] - s[1] * k)][0] == "d"), 0)
        at = [edge - s[0] * 6 if s[0] else mx, edge - s[1] * 6 if s[1] else my]; zone = [min(edge, edge + s[0] * 60) if s[0] else mx - w, min(edge, edge + s[1] * 60) if s[1] else my - w, 60 if s[0] else 2 * w, 60 if s[1] else 2 * w]
        zone[0] += 14 * s[0]; zone[1] += 14 * s[1]; E.append(dict(to=to, at=at, dir=[-s[0], -s[1]], zone=zone, z=z))
        for q in run:                                                         # the path runs on through the ring
            for k in range(-2, RING + 3): p = (q[0] + s[0] * k, q[1] + s[1] * k); G[p] = ["d", z / 16] if not (x0 <= p[0] <= x1 and y0 <= p[1] <= y1 and p in G and G[p][0] != "g") else G[p]
    inner = {k for k in G if x0 <= k[0] <= x1 and y0 <= k[1] <= y1}; path = {k for k, v in G.items() if v[0] == "d"}; items = []
    for x in range(x0 - RING, x1 + RING + 1):
        for y in range(y0 - RING, y1 + RING + 1):
            if (x, y) in G: continue
            v = G[(min(x1, max(x0, x)), min(y1, max(y0, y)))]; v = ["w", 0] if any(wet_at(x, y, h) for h in (0, 1)) else v; G[(x, y)] = ["g" if v[0] == "d" else v[0], v[1]]
            far = max(x0 - x, x - x1, y0 - y, y - y1)
            if G[(x, y)][0] == "g" and not any((x + a, y + b) in path for a in range(-1, 2) for b in range(-1, 2)) and (x + y) % 2 == 0 and rnd.random() < (.75 if far > 1 else .25): items.append(["massan_square/Pine.glb", x * 16 + 8 + rnd.uniform(-3, 3), y * 16 + 8 + rnd.uniform(-3, 3), 16 * v[1], rnd.randrange(360), round(rnd.uniform(.9, 1.15), 2)])
    for k, (kind, z) in P.items():
        x, y = k[0] * 16 + 8, k[1] * 16 + 8
        if kind == "pine": items.append(["massan_square/Pine.glb", x, y, z, (k[0] * 53 + k[1] * 97) % 360, 1])
        elif kind == "bush": items.append(["massan_square/Shrub.glb", x, y, z, 90 * ((k[0] + 2 * k[1]) % 4), 1])
        elif kind == "bigtree": items.append(["big_things/Big_Tree.glb", x - 4, y - 4, z, 0, .44])
    items += [list(i) for i in ex.get("items", [])]; b = sorted(ex.get("bridge", []))
    if b: items.append(["outdoor_things2/Log_Bridge.glb", 8 * (b[0][0] + b[-1][0] + 1), 8 * (b[0][1] + b[-1][1] + 1), 0, 0, 1])
    wm = json.load(open(os.path.join(LS, "tools", "worldmap", "map_overworld.json")))["rooms"].get(str(n)); tuft = {}
    out = dict(room=n, ground_of=SAME.get(n, n), inner=[x0, x1, y0, y1], ground=[[x, y, v[0], v[1]] for (x, y), v in sorted(G.items())], items=items, exits=E, world=wm, music=r["music"] & 0x7F, bridge=ex.get("bridge", []))
    p = os.path.expanduser("~/.landstalker_remake/assets/rooms/out%d.json" % n); json.dump(out, open(p, "w")); K = [v[0] for v in G.values()]
    print("outdoor_room %d: lawn %d path %d water %d rock %d, %d things, exits %s, place %s" % (n, K.count("g"), K.count("d"), K.count("w"), K.count("r"), len(items), [(e["to"], e["at"], e["dir"], e["z"]) for e in E], wm)); return out, G, (x0, x1, y0, y1)
if __name__ == "__main__":
    for a in sys.argv[1:] or ["424"]:
        if a == "-v": continue
        o, G, (x0, x1, y0, y1) = room(int(a))
        if "-v" in sys.argv:
            for y in range(y0 - 3, y1 + 4): print("%3d " % y + "".join("%s%d" % (G[(x, y)][0], G[(x, y)][1]) if (x, y) in G else "  " for x in range(x0 - 3, x1 + 4)))
