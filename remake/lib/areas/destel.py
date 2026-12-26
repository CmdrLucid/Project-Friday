"""Area 'destel' for the reader tools/dungeon_room.py: the caves of the lake and the mountains, rooms 522 (the lava under the Lake Shrine) and 546 .. 555 (see lib/areas/__init__.py; state and facts: destel.md beside this file).
Built by recipes/areas/destel.py straight from the map: every cell a piece of ground at its height, walls along the outline.  read() writes besides what the shrines have:
  kinds    s grey stone, l lava, b bricks (altar of 522), h hewn rock (553)      runs   [side, line, from, to, top] = the outline, by the numbers of the wall files"""
STYLE = "nole"; BOX = {}; PROPS = {}; ACTORS = {}
LAVA = 0x29
def read(n, out, R, D):
    C = R["cells"]; cut = {k for k, c in C.items() if c["ft"] == 6 or n == 522 and c["blk"] and c["h"] == 13}      # 6 = the last cell of a way out, 13: the wall of the niche
    if n == 553: cut |= {k for k, c in C.items() if k[1] <= 6 or c["blk"] and k[0] > 11 and k[1] > 16}      # the wall in front of the hidden way
    keep = []
    for q in out["cells"]:
        k = (q[0], q[1])
        if k in cut: continue
        q[5] = "l" if q[4] == LAVA or n == 522 and q[3] and q[2] == 0 else "b" if n == 522 and k[0] <= 11 and 20 <= k[1] <= 24 else "s"
        if q[5] == "l": q[3] = 0; q[4] = LAVA
        keep.append(q)
    H = {(q[0], q[1]): q[2] for q in keep}; out["cells"] = keep
    ex = []
    for e in out["exits"]:                 # the cells of a way out are the last ones inside the room
        for r in range(4):                 # which way it leads says the kind of its floor (1 north, 2 east, 3 south, 4 west)
            t = [C[k]["ft"] for k in C if any(abs(k[0] - x) + abs(k[1] - y) <= r for x, y in e["cells"]) and C[k]["ft"] in (1, 2, 3, 4)]
            if t: e["side"] = "NESW"[t[0] - 1]; break
        d = {"N": (0, 1), "S": (0, -1), "W": (1, 0), "E": (-1, 0)}[e["side"]]; q = [next(([x + d[0] * k, y + d[1] * k] for k in range(5) if (x + d[0] * k, y + d[1] * k) in H), None) for x, y in e["cells"]]; q = [c for c in q if c]
        if q: e["cells"] = q; e["z"] = 16 * H[tuple(q[0])]; e["stairs"] = 0; ex.append(e)
    out["exits"] = ex; lines = {}
    for (x, y) in H:
        for s, a, b in (("N", 0, -1), ("S", 0, 1), ("W", -1, 0), ("E", 1, 0)):
            if (x + a, y + b) not in H: lines.setdefault((s, (y if s == "N" else y + 1) if s in "NS" else (x if s == "W" else x + 1)), []).append(x if s in "NS" else y)
    runs = []
    for (s, l), v in sorted(lines.items()):
        v.sort(); a = p = v[0]
        for t in v[1:] + [10 ** 6]:
            if t != p + 1: runs.append([s, l, a, p + 1, 0]); a = t
            p = t
    n_ = {}
    for r in sorted(runs, key=lambda r: r[2] - r[3]):                      # the longest first; at most eight files to a side, the short rest joins the nearest of them
        side = [q for q in n_.values() if q[0] == r[0]]
        if len(side) < 8: r += [r[0] + ("" if not side else str(len(side) + 1))]; n_[r[5]] = r
        else: r += [min(side, key=lambda q: abs(q[1] - r[1]))[5]]
    out["runs"] = runs
