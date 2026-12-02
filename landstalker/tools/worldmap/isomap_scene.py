"""The map's scene: rooms.json -> layout.scene.txt (for isomap_render.c, map_parts.py, map_editor.py), every room at its hand-set place.

usage: isomap_scene.py rooms.json layout.scene.txt [--root ROOM]

No automatic layout any more (rooms are moved by hand in the map editor; only the lines are still automatic): the layout engine
(isomap_layout.py / .c, isomap_engine3.c, isomap_layout_solver.py) is gone; its history is in docs/map_layout.md and git.
- A room's place: data/map_overworld.json (map_parts.load_hand, src/map/map_editor.py); a room without one (a new room) goes in a row
  under the map, to be moved in the editor.
- A floor line (a door, stairs): straight where its two doors line up along its axis, else bent half way between them; the lines
  set by hand, a wide exit's other cells and the rest: map_parts.hand_scene / route (hand.scene.txt, the scene the game's map is made from).
- A drop or a ladder: a stair line; a warp: a warp's arc; a drop between two warp areas (warp_parts): drawn as a warp.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))

DOOR_WALK = {1: (0, -1), 2: (1, 0), 3: (0, 1), 4: (-1, 0)}   # floor types 01 door NE, 02 SE, 03 SW, 04 NW: the way one walks through


def door_cells(data):
    """A door's end drawn on its doorway, not on the ROM record's tile (I338, Massan: 592 - 597, on the 592 side the exit is
    one N further, and on the 597 side one more N too; 424 - 592 one N at 424, at 592 the cell before the room's last row):
    the record sits on a door floor tile (01 - 04: the doorway is one step the way one walks through it; Project-Friday FORMATS.md:
    houses have "a door cell in the wall and a door floor type (01..04) in front"; also 794's door to 792 on the ground, (19,22) ->
    (18,22), I340) or on a type 06 tile ("a door without a way", the row past the doorway: one step back into the room).
    Stairs, warps, drops, ladders: as the ROM has them. The step is along the way the door faces, so the line stays straight; it is
    kept per end ("da", "db") and applied when the scene is written, only onto a tile of the same height (else the drawn end would
    move sideways)."""
    ty = {(r["id"], t[0], t[1]): t[3] for r in data["rooms"] for t in r["tiles"]}
    conns = []
    for c in data["conns"]:
        c = dict(c)
        if c["kind"] == "door":
            for e, se in (("a", "sa"), ("b", "sb")):
                room, x, y = c[e][0], c[e][1], c[e][2]
                t, sd = ty.get((room, x, y), 0), c.get(se)
                d = None
                if t in DOOR_WALK:
                    d = DOOR_WALK[t]
                elif t == 6 and sd is not None and sd >= 0:
                    d = (-(1, -1, 0, 0)[sd], -(0, 0, 1, -1)[sd])
                if d and (room, x + d[0], y + d[1]) in ty:
                    c["d" + e] = d
        conns.append(c)
    return dict(data, conns=conns)


def merge_twins(data):
    """Two connections of one kind between the same two rooms, on the same sides, side by side (their ends at both rooms the same
    1 - 2 tiles apart, along one axis) are one wide way (I335: 86 - 94, 2 doors in the tiles right next to each other, going
    to the same place, count as one door): one connection, halfway between the two. From the ROM only: 36 - 74,
    73 - 88, 86 - 94, 414 - 415, 793 - 788, 794 - 789, 795 - 790, 796 - 791 (stairs)."""
    conns, gone = data["conns"], set()
    for i, a in enumerate(conns):
        if i in gone or a["a"][0] == a["b"][0]:
            continue
        for j in range(i + 1, len(conns)):
            b = conns[j]
            if j in gone or b["kind"] != a["kind"]:
                continue
            if (b["a"][0], b["b"][0]) == (a["b"][0], a["a"][0]):
                b = dict(b, a=b["b"], b=b["a"], sa=b.get("sb"), sb=b.get("sa"))
            if (b["a"][0], b["b"][0]) != (a["a"][0], a["b"][0]) or b.get("sa") != a.get("sa") or b.get("sb") != a.get("sb"):
                continue
            da = (b["a"][1] - a["a"][1], b["a"][2] - a["a"][2]); db = (b["b"][1] - a["b"][1], b["b"][2] - a["b"][2])
            if da != db or 0 in (abs(da[0]) + abs(da[1]),) or min(abs(da[0]), abs(da[1])) != 0 or abs(da[0]) + abs(da[1]) > 2:
                continue
            for e in ("a", "b"):   # (halfway: the wide way's middle)
                conns[i][e] = [conns[i][e][0], (a[e][1] + b[e][1]) // 2, (a[e][2] + b[e][2]) // 2] + list(conns[i][e][3:])
            gone.add(j)
            break
    return dict(data, conns=[c for k, c in enumerate(conns) if k not in gone]) if gone else data


def root_room(data, argv):
    """--root ROOM, else the centre of the connections: the room reaching the most rooms, then with the fewest steps to its farthest
    room, to every room, then by id"""
    if "--root" in argv:
        return int(argv[argv.index("--root") + 1])
    ids = {r["id"] for r in data["rooms"]}
    adj = {i: set() for i in ids}
    for c in data["conns"]:
        a, b = c["a"][0], c["b"][0]
        if a in adj and b in adj and a != b:
            adj[a].add(b); adj[b].add(a)
    best = None
    for s in sorted(ids):
        d, q = {s: 0}, [s]
        for u in q:
            for v in adj[u]:
                if v not in d:
                    d[v] = d[u] + 1; q.append(v)
        k = (-len(d), max(d.values()), sum(d.values()), s)
        if best is None or k < best:
            best = k
    return best[3]


def warp_mazes(data):
    """rooms joined to each other by warps on their sides (a warp maze: each room with 2+ such warps to the others, 4 - 9 rooms;
    Mir Tower 764, 766 - 772, 777) -> [[rooms], ...]"""
    ids = {r["id"] for r in data["rooms"]}
    nb = {}
    for c in data["conns"]:
        a, b = c["a"][0], c["b"][0]
        if c["kind"] == "warp" and c.get("sa") is not None and c.get("sb") is not None and c["sa"] >= 0 and c["sb"] >= 0 and a != b and a in ids and b in ids:
            nb.setdefault(a, set()).add(b); nb.setdefault(b, set()).add(a)
    keep = {r for r in nb if len(nb[r]) >= 2}
    ch = True
    while ch:
        ch = False
        for r in list(keep):
            if len(nb[r] & keep) < 2:
                keep.discard(r); ch = True
    out, seen = [], set()
    for r0 in sorted(keep):
        if r0 in seen:
            continue
        comp, st = [], [r0]; seen.add(r0)
        while st:
            u = st.pop(); comp.append(u)
            for v in nb[u] & keep:
                if v not in seen:
                    seen.add(v); st.append(v)
        if 4 <= len(comp) <= 9:
            out.append(sorted(comp))
    return out


def warp_drops(data, root):
    """the drops drawn as a warp (King Nole's Cave is entered only by warps, its raft 498 drops out into 426: the raft
    drop is treated as a warp, found from the ROM, not by room): the map split into the root's part and the areas whose only ways in are
    warps, breadth first from the root's part, the warps in room order, each area by the first warp that reaches it. A part: rooms
    joined both ways (doors, stairs, ladders), with what it drops into that no part has yet. A drop between two parts -> its index."""
    ids = [r["id"] for r in data["rooms"]]
    area = {i: i for i in ids}

    def find(i):
        while area[i] != i:
            area[i] = area[area[i]]; i = area[i]
        return i
    for c in data["conns"]:
        if c["kind"] not in ("warp", "drop") and c["a"][0] in area and c["b"][0] in area:
            area[find(c["a"][0])] = find(c["b"][0])
    for comp in warp_mazes(data):   # (a warp maze is one area, as rooms joined by doors)
        for r in comp[1:]:
            area[find(r)] = find(comp[0])
    if root not in area:
        return set()
    owner = {}

    def close(p):   # (p and the two-way parts its rooms drop into, no part owning them yet)
        owner[p] = p; q = [p]
        while q:
            q.pop()
            for c in data["conns"]:
                if c["kind"] == "drop" and c["a"][0] in area and c["b"][0] in area:
                    a, b = find(c["a"][0]), find(c["b"][0])
                    if owner.get(a) == p and b not in owner:
                        owner[b] = p; q.append(b)
    close(find(root))
    warps = sorted((k for k, c in enumerate(data["conns"]) if c["kind"] == "warp" and c["a"][0] in area and c["b"][0] in area),
                   key=lambda k: (min(data["conns"][k]["a"][0], data["conns"][k]["b"][0]), max(data["conns"][k]["a"][0], data["conns"][k]["b"][0])))
    q = [find(root)]
    while q:
        nxt = []
        for k in warps:
            c = data["conns"][k]
            for x, y in ((c["a"][0], c["b"][0]), (c["b"][0], c["a"][0])):
                u, v = find(x), find(y)
                if owner.get(u) in q and v not in owner:
                    close(v); nxt.append(v)
        q = nxt
    part = {i: owner.get(find(i), find(root)) for i in ids}
    return {k for k, c in enumerate(data["conns"]) if c["kind"] == "drop" and c["a"][0] in part and c["b"][0] in part
            and part[c["a"][0]] != part[c["b"][0]]}


def places(data):
    """room -> [x, y] in world tiles: the hand-set place, or (none yet) a row under the map"""
    sys.path.insert(0, HERE)
    import map_parts
    hand = map_parts.load_hand()
    pos = {r["id"]: list(hand[r["id"]]) for r in data["rooms"] if r["id"] in hand}
    new = [r for r in data["rooms"] if r["id"] not in pos]
    if new:
        x = min((p[0] for p in pos.values()), default=0)
        y = max((p[1] for p in pos.values()), default=0) + 64
        for r in new:
            xs = [t[0] for t in r["tiles"]]
            pos[r["id"]] = [x - min(xs), y]
            x += max(xs) - min(xs) + 8
        print("isomap_scene: %d rooms without a place, put in a row under the map: %s" % (len(new), " ".join(str(r["id"]) for r in new)))
    return pos


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    data = json.load(open(argv[1]))
    tidx, n, soff, so = {}, 0, {}, 0   # (each room's first tile in tiles.bin, each tile's side pictures in sides.bin: rooms.json order)
    for r in data["rooms"]:
        tidx[r["id"]] = n; n += len(r["tiles"])
        for t in r["tiles"]:
            soff[(r["id"], t[0], t[1])] = so; so += 16 * 16 * (t[5] + t[6]) * 3
    data = merge_twins(door_cells(data))
    for k in warp_drops(data, root_room(data, argv)):   # (a drop between two parts: drawn as a warp)
        c = data["conns"][k]
        data["conns"][k] = dict(c, kind="warp")
    pos = places(data)
    th = {(r["id"], t[0], t[1]): t[2] // 2 for r in data["rooms"] for t in r["tiles"]}

    def drawn(c, e):   # (an end's tile as drawn: its doorway, door_cells)
        room, x, y = c[e][0], c[e][1], c[e][2]
        d = c.get("d" + e)
        if d and (room, x + d[0], y + d[1]) in th and th[(room, x + d[0], y + d[1])] == th.get((room, x, y), 0):
            return room, x + d[0], y + d[1]
        return room, x, y
    KIND = {"door": 0, "stairs": 1, "drop": 2, "ladder": 3, "warp": 4}
    with open(argv[2], "w") as f:
        f.write("S %d %d\n" % (len(data["rooms"]), len(data["conns"])))
        for r in data["rooms"]:
            i, T = r["id"], r["tiles"]
            xs, ys = [t[0] for t in T], [t[1] for t in T]
            f.write("R %d %d %d %d %d %d %d %d %d %d %d %d %d %d\n" % (i, r["floor"], pos[i][0], pos[i][1], i, i, min(xs), min(ys), max(xs) + 1,
                                                                        max(ys) + 1, len(T), tidx[i], i, r.get("ramp", 0)))
            for t in T:
                f.write("T %d %d %d %d %d %d %d %d %d\n" % (t[0], t[1], t[2], t[4], t[5], t[6], t[7], t[8], soff[(i, t[0], t[1])]))
        for c in data["conns"]:
            (ra, ax, ay), (rb, bx, by) = drawn(c, "a"), drawn(c, "b")
            sa = -1 if c.get("sa") is None else c["sa"]
            sb = -1 if c.get("sb") is None else c["sb"]
            if c["kind"] == "warp":
                mode, axis, mid = 3, sa, 0
            elif c["kind"] in ("drop", "ladder"):
                mode, axis, mid = 2, sa, 0
            else:   # (a floor line: its axis the way its door a faces (else door b's, else the longer way between them); straight when the
                # two doors line up along it, else bent half way; map_parts.route draws it with the hand-set changes)
                xa, ya = pos[ra][0] + ax, pos[ra][1] + ay
                xb, yb = pos[rb][0] + bx, pos[rb][1] + by
                axis = sa if sa >= 0 else sb ^ 1 if sb >= 0 else (0 if xb >= xa else 1) if abs(xb - xa) >= abs(yb - ya) else (2 if yb >= ya else 3)
                along_x = axis < 2
                if (ya == yb) if along_x else (xa == xb):
                    mode, mid = 0, 0
                else:
                    mode, mid = 1, (xa + xb) // 2 if along_x else (ya + yb) // 2
            f.write("C %d %d %d %d %d %d %d %d %d %d %d\n" % (KIND[c["kind"]], mode, axis, ra, ax, ay, rb, bx, by,
                    1 if c["kind"] == "drop" and not c.get("twoway") or c.get("oneway") else 0, mid))   # (oneway: a scripted warp, isomap_export)
        for z in data.get("zfix", []):   # (a cell's height by hand: isomap_export.py, data/ap_locks.json exit_marks [x, y, z])
            f.write("Z %d %d %d %d\n" % tuple(z))
    print("isomap_scene: %d rooms, %d lines -> %s" % (len(data["rooms"]), len(data["conns"]), argv[2]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
