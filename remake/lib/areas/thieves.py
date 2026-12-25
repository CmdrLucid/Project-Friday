"""Area 'thieves' for the reader tools/dungeon_room.py: THE THIEVES' HIDEOUT, rooms 184..226 (see lib/areas/__init__.py; state and facts: thieves.md beside this file).
Two graphics: GREEN = tileset 5 with palette 17 = the very graphic of the waterfall shrine (cavekit.py: boulders, slabs, small stones), the others = tileset 4 with palette 13 = King Nole's cave in other colours
(thieveskit.py: dark rock with gold moss, violet stone, green ground).   read() writes besides what the shrines have:
  runs     walls along the outline [side, line, from, to, top, corner a, corner b, kind]    kind: B boulders, M mossy rock, F fitted stone / hewn rock (with square doors), I barred by iron
  kinds    s stone, g green ground, b water, ^ spikes, o hole, r bricks, w footbridge, d stone dam, m rocky slope        levels {"x,y": water surface}
  ladders  [x, y, way, low, top, room above or -1, room below or -1, vine]"""
STYLE = "nole"      # walls fade by their own place, dark below the edges of the floor (dungeon.gd)
GREEN = {184, 187, 188, 189, 194, 195, 198, 199, 201, 202, 203, 204, 205, 206, 209, 210, 211, 212, 213, 214, 215, 216, 217, 218, 221, 222}
BASE = {186: 185, 193: 192, 208: 207, 220: 219, 225: 224}                       # the versions by story flag; DRY: the same room once the water is gone
DRY = {185: 186, 192: 193, 207: 208, 219: 220}
KIND = {**{n: "F" for n in (188, 189, 190, 191, 197, 202, 204, 221, 223)}}      # walls where they are not B (green) / M (rock)
SPECIAL = {(195, "W"): "B", (196, "N"): "M", (201, "W"): "F", (219, "W"): "F", (220, "W"): "F"}
NOWALL = {207: "E", 208: "E", 219: "E", 220: "E"}                               # the ground breaks off there: no wall of ours
CANDLES = {184: [("N", 5, 4.0, 44), ("N", 5, 10.0, 44), ("N", 5, 18.0, 76), ("N", 5, 24.0, 76)], 198: [("W", 11, 18.1, 61)], 205: [("W", 12, 19.0, 61), ("W", 12, 15.1, 61), ("N", 12, 15.0, 61), ("N", 12, 19.0, 61)], 221: [("W", 16, 7.6, 65)]}
CANDLES[187] = CANDLES[184]      # side, line, along the wall (cells), foot of the candle: read on the picture
DIR = {1: "N", 2: "E", 3: "S", 4: "W", 0x1A: "W", 0x27: "S"}; STEP = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}
UP7 = lambda x, y, h: (x - 7, y - 7, h - 7)      # room 196: the ledge is drawn above the lower way but lies 7 cells south of it on the map; moved along the line of sight it is where the picture shows it
BOX = {}; PROPS = {}; ACTORS = {183: range(8), 610: [1, 2], 622: [5]}; ALSO = [183, 610, 613, 615, 616, 618, 620, 622, 623, 627]      # Ryuma, where the story of the hideout begins and ends
def cut(n, x, y, c):         # cells that are the wall itself or only a store for pictures
    return (n in (185, 186) and x == 26 or n == 189 and y == 5 or n == 188 and x == 3 or n == 190 and (x <= 2 or y > 12) or n == 192 and x == 10 and y in (19, 20, 21) and c["h"] > 9 or n == 197 and (x == 2 or y > 9) or n == 203 and x > 15
            or n == 201 and x == 4 and c["blk"] or n == 204 and c["blk"] and c["h"] == 11 or n == 217 and (x == 5 or y > 10 or c["blk"]) or n == 221 and x == 16 and c["h"] == 7 or n in (219, 220) and c["blk"] and c["h"] >= 12 or n == 220 and x > 42
            or n == 196 and c["blk"] or n == 204 and (x, y) == (17, 6) or n == 226 and y > 30 or n == 207 and x > 30 or n == 223 and y == 9)
def tone(D, R, x, y, h):     # average colour of a cell top in the picture
    g, r, pa, pb, pal = R["planes"]; tp = D.romrender.tile_cache(g["tiles"]); U = 16 * (x - y) + 1184; V = 8 * (x + y + 24) - 16 * h; T = [0, 0, 0]; m = 0
    for dv in range(3, 13):
        k = min(dv, 16 - dv) * 2 - 2
        for du in range(-k + 1, k):
            for pl in (pa, pb):
                t = pl.t.get(((U + du) // 8, (V + dv) // 8)); i = tp(t[0], t[3], t[4])[(V + dv) % 8][(U + du) % 8] if t else 0
                if i: T = [a + b for a, b in zip(T, pal(t[1], i))]; m += 1; break
    return [v / m for v in T] if m else [0, 0, 0]
def wood(n, x, y): return n in (185, 186) and (x in (37, 38) and y in (14, 15) or y == 20 and x >= 37) or n in (192, 193) and x in (24, 25) and y in (19, 20) or n in (219, 220) and x in (23, 24) and y == 11
def bricks(n, x, y): return n == 197 and y < 6 or n in (219, 220) and x in (10, 11, 12) and 10 <= y <= 16
def water(n, C, DC):
    """{cell: surface} of the rooms with water"""
    W = {}
    if n in (185, 186): W.update({(x, y): 2 for x in range(37, 46) for y in range(7, 27) if (x, y) not in C or C[(x, y)]["h"] == 0})
    if n == 185: W.update({k: 22 for k, c in C.items() if c["blk"] and c["h"] == 1 and k[0] > 26})
    if n == 192: W.update({k: 9 for k, c in DC.items() if c["h"] == 0 and k[0] < 30 and k[0] > 9}); W.update({(x, y): 9 for x in (24, 25) for y in (19, 20)}); W = {k: v for k, v in W.items() if k not in C or C[k]["h"] != 1}
    if n == 207: W.update({k: 16 * c["h"] + 8 for k, c in DC.items() if k in C and C[k]["blk"] and k[0] < 26 or k not in C and k[0] < 26})
    if n in (219, 220): W.update({k: 71 for k, c in C.items() if c["blk"] and c["h"] == 4})
    if n == 219: W.update({k: 16 * c["h"] + 7 for k, c in C.items() if c["blk"] and c["h"] < 4}); W.update({(x, y): 7 for x in range(38, 43) for y in (17, 18, 19)})
    return W
def doors(n, C):             # groups of door cells of one kind
    D_ = {k: DIR[c["ft"]] for k, c in C.items() if c["ft"] in DIR and not (c["ft"] == 0x1A and n == 162)}; out = []
    while D_:
        k, s = D_.popitem(); g = [k]; st = [k]
        while st:
            x, y = st.pop()
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if D_.get(q) == s: del D_[q]; g.append(q); st.append(q)
        out.append((s, sorted(g)))
    return out
def read(n, out, R, D):
    C = {k: dict(c) for k, c in R["cells"].items()}; full = dict(C); base = BASE.get(n, n); DC = D.rd.load(D.ROM, DRY[n])["cells"] if n in DRY else C; W = water(n, C, DC); groups = doors(n, C); T = out["things"]
    if n == 196:
        for k in [k for k in C if k[1] > 11]:
            c = C.pop(k)
            if not c["blk"]: x, y, h = UP7(*k, c["h"]); C[(x, y)] = dict(c, h=h)
        groups = [(s, [UP7(*q, 0)[:2] for q in g] if g[0][1] > 11 else g) for s, g in groups]
        for t in T: t["x"] -= 112; t["y"] -= 112; t["z"] -= 112
    beyond = {(x + STEP[s][0] * k, y + STEP[s][1] * k) for s, g in groups for x, y in g for k in (1, 2, 3) if (x + STEP[s][0] * k, y + STEP[s][1] * k) in C and (C[(x + STEP[s][0] * k, y + STEP[s][1] * k)]["h"] == C[(x, y)]["h"] or C[(x + STEP[s][0] * k, y + STEP[s][1] * k)]["ft"] == 6)}
    reg = {k for k, c in C.items() if k not in beyond and not cut(n, *k, c)} | set(W)
    kinds = {}; level = {}
    for k in reg:
        c = C.get(k)
        if k in W and not (c and not c["blk"] and c["h"] * 16 > W[k]): kinds[k] = "b"; level["%d,%d" % k] = W[k]; C[k] = dict(h=max(0, int(W[k] // 16)), blk=1, ft=0); continue
        if c["ft"] == 0x10: kinds[k] = "^"
        elif c["ft"] == 7 or c["ft"] == 0x0B and n in (207, 208, 223, 226): kinds[k] = "o"
        elif wood(n, *k): kinds[k] = "w"
        elif bricks(n, *k): kinds[k] = "r"
        elif n == 220 and k[0] == 16 and k[1] in (13, 14, 15): kinds[k] = "d"
        elif n in (192, 193) and c["blk"] and c["h"] == 4: kinds[k] = "m"
        elif n in GREEN: kinds[k] = "s"
        else: a, b, d = tone(D, R, *k, c["h"]) if n != 196 or c["h"] < 2 else (1, 1, 2); kinds[k] = "g" if b > d * 1.12 else "s"
    if n not in GREEN:       # single cells follow their neighbours of the same height
        for k in [k for k in reg if kinds[k] in "gs"]:
            q = [kinds[p] for p in ((k[0] + a, k[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)) if p in reg and kinds[p] in "gs" and C[p]["h"] == C[k]["h"]]
            if q.count(kinds[k]) * 3 <= len(q) and len(q) > 2: kinds[k] = "gs"[kinds[k] == "g"]
    for k in reg if n in (185, 186, 190, 191, 200, 219, 220, 223, 224, 225) else (): kinds[k] = "s" if kinds[k] == "g" else kinds[k]
    for k in reg if n in (192, 193) else ():
        if kinds[k] in "gs": kinds[k] = "s" if C[k]["h"] == 0 else "g"
    if n == 193: reg |= {(9, 19), (9, 20)}; [(kinds.__setitem__(k, "m"), C.__setitem__(k, dict(h=4, blk=1, ft=0))) for k in ((9, 19), (9, 20))]
    if n in (204,): C[(17, 12)]["h"] = 1
    # ways out
    ex = []; conns = D.roomgraph.read(D.rom)["conns"]; names = {n, base} | {v for v, b in BASE.items() if b == base and n == base and v not in (186, 193)}
    for c in conns:
        for a, b in ((1, 2), (2, 1)):
            if c["r%d" % a] not in names: continue
            x, y, to = c["x%d" % a] - 12, c["y%d" % a] - 12, c["r%d" % b]
            if n == 196 and y > 11: x, y = x - 7, y - 7
            if x < 0 and n in (207, 208): continue
            g = min(groups, key=lambda g: min(abs(q[0] - x) + abs(q[1] - y) for q in g[1])); s = g[0]; d = STEP[s]; q = []
            if min(abs(p[0] - x) + abs(p[1] - y) for p in g[1]) > 3: print("  thieves %d: no door for the way to %d at %d,%d" % (n, to, x, y)); continue
            for p in g[1]:
                for k in range(5):
                    r = (p[0] - d[0] * k, p[1] - d[1] * k)
                    if r in reg: q.append(r); break
            q = sorted(set(q)); key = full.get(g[1][0], {}).get("ft") == 0x1A
            e = dict(to=to, side=s, cells=[list(p) for p in q], z=16 * C[q[0]]["h"] if kinds[q[0]] != "b" else 0, stairs=0, key=False, start=0)
            if not any(o["to"] == to and o["cells"] == e["cells"] for o in ex): ex.append(e)
    # walls along the outline
    runs = []
    for r in D.nole_runs(n, C, reg, R["planes"], D.romrender.tile_cache(R["planes"][0]["tiles"])):
        side, line, a, b = r[:4]; kd = SPECIAL.get((n, side), KIND.get(n, "B" if n in GREEN else "M")); kd = "F" if n == 201 and line == 28 or n == 196 and (side, line) in (("N", 7), ("W", 14), ("W", 8)) and line != 8 else kd
        if side in NOWALL.get(n, "") and line > 25 or n in (207, 208) and side in "NS" and a >= 26: continue
        cs = [((i, line - (side == "S")) if side in "NS" else (line - (side == "E"), i)) for i in range(a, b)]
        if n in (185, 186) and side == "W" and line == 37: continue      # the river goes on into the dark
        runs.append(r + [kd])
    seen = {}
    for r in sorted(runs, key=lambda r: r[2] - r[3]): seen[r[0]] = seen.get(r[0], 0) + 1; r.append(r[0] + (str(seen[r[0]]) if seen[r[0]] > 1 else ""))      # names of the wall models
    if n == 226: runs = []                                                    # outside: the ground of thieves_out.py
    tops = [r[4] for r in runs if r[0] in "NW"]; out["box"] = [min(k[0] for k in reg), min(k[1] for k in reg), max(k[0] for k in reg) - min(k[0] for k in reg) + 1, max(k[1] for k in reg) - min(k[1] for k in reg) + 1, max(tops + [r[4] for r in runs] + [96])]
    out.update(cells=[[*k, C[k]["h"], int(C[k]["blk"]) if kinds[k] != "b" or n not in (185, 186) or level["%d,%d" % k] > 8 else 1, C[k]["ft"], kinds[k]] for k in sorted(reg)], exits=ex, runs=runs, level=level, base=base, ladders=[], candles=[c + (next((r[8] for r in runs if r[0] == c[0] and r[1] == c[1] and r[2] <= c[2] < r[3]), ""),) for c in CANDLES.get(n, [])], green=n in GREEN, unlock=[])
    more(n, out, C)
def thing(i, t, x, y, z, d=0, half=16, tall=56, prog=(("Pause", 0),), **k): return dict(dict(i=i, type=t, x=x, y=y, z=z, dir=d, speed=0, half=half, tall=tall, foe=False, lift=False, talk=-1, fly=True, hidden=False, prog=[list(c) for c in prog], beh=0), **k)
LADDER = {185: (442, 360, -1, 128, 244, 207, -1, False), 207: (432, 360, -1, -200, 16, -1, 185, False), 204: (272, 200, -1, 16, 96, -1, -1, False), 221: (272, 184, -1, 16, 170, 223, -1, True), 223: (272, 184, -1, -60, 230, 226, 221, True)}
LADDER[226] = (272, 184, -1, -120, 64, -1, 223, True)
LADDER.update({186: LADDER[185], 208: LADDER[207]})
KEYDOOR = {197: (3, 120, 0, [6, 1]), 217: (6, 112, 64, [6, 2])}      # wall x, middle y, z, flag: opened with a key once and for all (table $0050B8)
def more(n, out, C):
    T = out["things"]; x0, y0, nx, ny, top = out["box"]; T[:] = [t for t in T if t["type"] == 81 or x0 - 2 <= t["x"] / 16 <= x0 + nx + 2 and y0 - 2 <= t["y"] / 16 <= y0 + ny + 2]      # records that lie outside the room (185, 186)
    if n in LADDER: out["ladders"] = [dict(zip(("x", "y", "dx", "low", "top", "up", "down", "vine"), LADDER[n]))]
    POSTS = {185: 236, 186: 236, 207: 20, 208: 20, 204: 100}      # where the posts of the model end (recipes/areas/thieves.py T.ladder: top + 4): his hands stay there only above the last rung (climb.gd _hold_posts; was low + 54: in 207, low -200, he held them all the way up, user 2026-12-25)
    if n in POSTS and n in LADDER: out["ladders"][0]["post"] = POSTS[n] - LADDER[n][3]
    if n in (185, 186): out["ladders"][0]["near"] = -6.0      # its rungs stand 10 before the mossy wall (the stones stand out up to 9.5): gripped from the narrow ledge (user 2026-12-25)
    for t in T:
        if n == 217 and t["type"] == 29: t["y"] += 32      # the guard of the key door: in the original he stands right before it and Nigel walks through him (tried there: no body, cannot be hit); here he stands beside it
    if n in KEYDOOR: w, y, z, f = KEYDOOR[n]; T.append(thing(100, 108, 16 * w - 16, y, z, 3)); out["hide"].append([100, [f + [1]], False])
    if n == 186: [t.update(bare=True) for t in T if t["type"] == 21]      # the walk over the door is of bricks here (recipe), the boards of 185 only carry him
    if n == 190: T.append(thing(50, 103, 48 - 16, 104, 0, 3, prog=(("ShowWhenClear",), ("WaitFlagSet", 11, 0), ("PlaySound", 88), ("HideSprite",))))      # the barred door to the cells opens when the knight is beaten (TileSwap 1, flag 11.0: then everything from entity 0 on stays away)
    if n in (208, 220): out["fall"] = {208: 185, 220: 192}[n]
    if n in (185, 186):      # the lane of the raft: water he can stand over
        for c in out["cells"]:
            if c[0] in (40, 41) and 21 <= c[1] <= 25: c[3] = int(c[1] == 23)
    out["exits"] = [e for e in out["exits"] if not (n in (185, 186) and e["to"] == 183)]      # that way goes the raft (thieves.gd)
