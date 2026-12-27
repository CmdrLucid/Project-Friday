"""Area 'palace' for the reader tools/dungeon_room.py: KING NOLE'S PALACE 115 .. 138 and the two halls of the teleporter 170 (King Nole's cave) and 173 (Kazalt), the same map (facts: kazalt.md, palace.md).  Tileset 10, palette 31.
read() writes: kinds s slate, g slate with golden diamonds, r red bosses, c blue crystal (170 173), o pit, ^ spikes; runs = built walls (they stay and fade before the camera)."""
import importlib
O = importlib.import_module("areas.ost"); T = O.T; STYLE = "nole"; BOX = {}; PROPS = {}; ACTORS = {170: [0, 1, 2, 3]}; ROOMS = list(range(115, 139)) + [170, 173]
RED, GOLD, BLUE = {(216, 72, 36), (144, 0, 0)}, {(180, 144, 36)}, {(36, 72, 180), (108, 144, 216)}
def read(n, out, R, D):
    C = R["cells"]; hi = max(c["h"] for c in C.values() if c["blk"]) if any(c["blk"] for c in C.values()) else 99; blue = set(); shut = set(); at = importlib.import_module("areas.see").picture(n, R, D); tone = {}
    for (x, y), c in C.items():
        U, V = 16 * (x - y) + 1184, 8 * (x + y + 24) - 16 * c["h"]; q = [at(U + du, V + dv) for dv in range(2, 15, 2) for du in range(-8, 9, 2) if abs(du) / 16 + abs(dv - 8) / 8 < .95]; tone[(x, y)] = "c" if sum(p in BLUE for p in q) > len(q) * .45 else "r" if sum(p in RED for p in q) > len(q) * .22 else "g" if sum(p in GOLD for p in q) > len(q) * .11 else "s"
        if n in (170, 173) and not c["blk"] and c["h"] >= 2 and (x == 10 or y == 10): tone[(x, y)] = "c"; c["blk"] = 1      # the six plinths
        elif tone[(x, y)] == "c": tone[(x, y)] = "s"
        if tone[(x, y)] == "c": blue.add((x, y))
        if c["blk"] and c["h"] < hi or tone[(x, y)] == "c": shut.add((x, y)); c["blk"] = 0      # drawn floor and blocks he may not walk on: the red bosses, plinths, ledges; only what is as high as the drawn wall is wall
    for c in D.roomgraph.read(D.rom)["conns"]:
        for a in (1, 2):
            k = (c["x%d" % a] - 12, c["y%d" % a] - 12)
            if c["r%d" % a] == n and k in C and C[k]["ft"] == 5: C[k]["blk"] = 0
            elif c["r%d" % a] == n and k in C and C[k]["ft"] == 0: C[k] = dict(C[k], ft=8, blk=0)
    for k in [k for k in C if C[k]["blk"]]: del C[k]
    left = set(C); parts = []                            # the store of pictures beside the map (118 .. 121, 128): only what hangs together with the largest part, or has a door, is the room
    while left:
        st = [left.pop()]; q = set(st)
        while st:
            x, y = st.pop()
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + a, y + b) in left: left.remove((x + a, y + b)); q.add((x + a, y + b)); st.append((x + a, y + b))
        parts.append(q)
    big = max(parts, key=len)
    for q in parts:
        if q is not big and len(q) < 26: [C.pop(k) for k in q]
    full = {k: dict(c) for k, c in C.items()}; old = (O.WAY, T.DIR, T.water, T.GREEN); O.WAY = dict(O.WAY); T.DIR = dict(T.DIR); T.GREEN = T.GREEN | {n}; T.water = lambda *a: {}; O.WAY[0x26] = T.DIR[0x26] = "E"; O.WAY[0x27] = T.DIR[0x27] = "S"; O.WAY[0x1A] = T.DIR[0x1A] = "W"
    try: O.read(n, out, R, D)
    finally: O.WAY, T.DIR, T.water, T.GREEN = old
    if n == 170: out["things"] = D.things(n)             # Moralis and Kayla wait outside the room until their turn: the reader of the tunnels leaves out what stands beside the map
    out["steps"] = []; out["candles"] = []; out["carpets"] = []
    for c in out["cells"]:
        if c[5] == "s": c[5] = tone.get((c[0], c[1]), "s")
        if (c[0], c[1]) in shut: c[3] = 1
        if c[4] == 0x0F: c[4] = 0
    K_ = {(c[0], c[1]): c for c in out["cells"]}
    for _ in range(3):                                   # the middle of a great diamond is dark in the picture: it belongs to it
        for k in [k for k, c in K_.items() if c[5] == "s" and sum(K_.get(q, [0] * 6)[5] == "g" and K_[q][2] == c[2] for q in ((k[0] + 1, k[1]), (k[0] - 1, k[1]), (k[0], k[1] + 1), (k[0], k[1] - 1))) >= 3]: K_[k][5] = "g"
    gold = {k for k, c in K_.items() if c[5] == "g"}      # the drawn pattern is the same on all four sides: what a ledge or a shadow of the picture hid is filled up
    if len(gold) > 8:
        x0, x1, y0, y1 = min(k[0] for k in gold), max(k[0] for k in gold), min(k[1] for k in gold), max(k[1] for k in gold)
        full_ = {q for x, y in gold for q in ((x, y), (x0 + x1 - x, y), (x, y0 + y1 - y), (x0 + x1 - x, y0 + y1 - y)) if q in K_ and K_[q][5] in "sg"}
        if len(full_) < 2.6 * len(gold): [K_[q].__setitem__(5, "g") for q in full_]
    def within(k):                                       # a gap in the middle of the room (what lies there is drawn over by a ledge): no wall round it
        rows, cols = [q[0] for q in K_ if q[1] == k[1]], [q[1] for q in K_ if q[0] == k[0]]; return sum((any(v < k[0] for v in rows), any(v > k[0] for v in rows), any(v < k[1] for v in cols), any(v > k[1] for v in cols))) >= 3
    keep = []
    for r in out["runs"]:
        r[7] = "P"; side, line, a, b = r[:4]; q = [((i, line - 1) if side == "N" else (i, line) if side == "S" else (line - 1, i) if side == "W" else (line, i)) for i in range(a, b)]
        if sum(map(within, q)) * 2 <= len(q): keep.append(r)
    seen = {}
    for r in sorted(keep, key=lambda r: r[2] - r[3]): seen[r[0]] = seen.get(r[0], 0) + 1; r[8] = r[0] + (str(seen[r[0]]) if seen[r[0]] > 1 else "")
    if keep:                                             # one height for all: the short walls of a niche do not stick out above the others (119)
        main = max((r for r in keep), key=lambda r: (r[3] - r[2]) if r[0] in "NW" else 0)[4]
        for r in keep:
            if r[3] - r[2] <= 4 and r[4] > main: r[4] = main
    out["runs"] = keep; out["box"][4] = max([r[4] for r in keep] + [96])
    if n == 115:                                         # the door to 118 lies high in the west wall (the demon with the wings in the drawing): only the lift gets there
        for e in out["exits"]:
            if e["to"] == 118: e["z"] = 56
        for t in out["things"]:
            for c in t["prog"]:
                if c[0] == "MoveRelative" and c[1] == 112: c[1] = 120      # up to the wall, so he can step across
    if n in (170, 173): out["pads"] = [[11, 11]]
