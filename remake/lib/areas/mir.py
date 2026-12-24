"""MIR TOWER (rooms 750..784) for the reader tools/dungeon_room.py: see lib/areas/__init__.py.  Facts, state of every room and open points: mir.md beside this file.
Everything is measured on the user's ROM: the walls below are lines on the cell map (found with the top edge of the drawing: every wall has ONE height), what hangs on them is found by its tiles (MOTIFS: a
place in one room of the tower where the thing is drawn, compared with every other room) and thrown back from the picture on to the nearest wall or step (`hit`).
The room file gets: runs [side, line, from, to, low, top, arched], decor [kind, side, line, along (units), z], litter [kind, x, y, z], wood / holes / ladders / basins / pads / shelves, cells with kinds:
s cobbles, b top of a block of bricks, w wooden step, v nothing (the pit is seen there), g grating."""
import math
STYLE = "mir"
DEEP = -999
R = lambda x0, y0, x1, y1: {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
GRID = dict(box=(6, 6, 12, 12), walls=[("N", 6, 6, 18), ("W", 6, 6, 18)], top=112, basins=[(8, 11, 10, 16), (8, 8, 13, 10), (14, 8, 16, 13), (11, 14, 16, 16)], pads=[(17, 6), (6, 17), (17, 17)])
# box: first cell, cells east / south; walls: side, line, from, to [, top]; void = cells of the map that are not drawn as floor (the edge of a pit that he cannot step over is shut in the map)
ROOMS = {
    750: dict(box=(5, 9, 14, 26), walls=[("N", 9, 5, 19), ("W", 5, 9, 35)], top=152, void=R(16, 21, 16, 23) | R(7, 32, 16, 32) | R(16, 27, 16, 31) | R(15, 18, 15, 21), wood=[(11, 9, 13, 14)]),
    751: dict(box=(8, 12, 37, 36), walls=[("N", 12, 8, 45), ("W", 8, 12, 48)], top=176, draw={(18, 13): (11, "b"), (19, 13): (11, "b"), (23, 34): (3, "b"), (14, 38): (7, "b"), (15, 38): (7, "b"), (21, 19): (11, "b"), (21, 20): (11, "b")}, wood=[(22, 12, 24, 17)]),
    752: dict(box=(5, 22, 14, 13), walls=[("N", 22, 5, 19), ("W", 5, 22, 35)], top=128, void=R(7, 22, 16, 30)),
    753: dict(box=(5, 22, 14, 13), walls=[("N", 22, 5, 19), ("W", 5, 22, 35)], top=128, void=R(7, 22, 16, 30), bridge=(11, 24, 13, 29)),
    754: dict(box=(6, 6, 14, 13), walls=[("N", 6, 6, 20), ("W", 6, 6, 19)], top=80, wood=[(6, 6, 8, 10)], oneway=[(751, "E", (19, 14), (19, 15))]),
    755: dict(box=(32, 12, 8, 25), walls=[("N", 12, 32, 40), ("W", 32, 12, 37)], top=176, lift=(35, 12, 37, 14), basins=[(34, 32, 38, 35), (34, 29, 35, 32)]),
    756: dict(box=(5, 22, 20, 13), walls=[("N", 22, 5, 25), ("W", 5, 22, 35)], top=112, wood=[(16, 22, 23, 24)], basins=[(17, 24, 19, 32)]),
    757: dict(box=(7, 6, 5, 12), walls=[("N", 6, 7, 12), ("W", 7, 6, 18)], top=176),
    758: dict(box=(2, 2, 12, 25), walls=[("N", 2, 2, 14), ("W", 2, 2, 27)], top=112),
    759: dict(wood=[(31, 17, 34, 19)], box=(15, 17, 37, 5), walls=[("N", 19, 15, 18, 144), ("W", 15, 19, 22, 144), ("W", 18, 17, 19, 144), ("N", 17, 18, 24, 144), ("N", 16, 24, 42, 144), ("N", 17, 31, 34, 144), ("N", 17, 42, 52, 96)], top=144, low=DEEP),
    760: dict(box=(10, 10, 11, 26), walls=[("N", 10, 10, 21), ("W", 10, 10, 36)], top=144, wood=[(10, 10, 12, 14), (10, 18, 12, 22), (10, 29, 12, 32)], draw={k: (4, "b") for k in ((13, 17), (14, 17), (16, 16), (17, 16))}),
    761: dict(box=(2, 2, 22, 21), walls=[("N", 2, 2, 24), ("W", 2, 2, 23)], top=112),
    762: dict(box=(6, 6, 11, 28), walls=[("N", 6, 6, 17), ("W", 6, 6, 34)], top=160),
    763: dict(box=(13, 7, 18, 14), walls=[("N", 10, 13, 23, 176), ("W", 13, 10, 21, 176), ("N", 7, 23, 31, 96), ("W", 23, 7, 10, 96)], top=176, wood=[(28, 7, 30, 11), (13, 19, 14, 21)]),
    764: dict(GRID, box=(18, 17, 12, 12), walls=[("N", 17, 18, 30), ("W", 18, 17, 29)], basins=[(20, 22, 22, 27), (22, 19, 25, 21), (20, 20, 22, 21), (26, 19, 28, 24), (23, 25, 28, 27)], pads=[(29, 17), (18, 28), (29, 28)]),
    765: dict(box=(6, 6, 15, 15), walls=[("N", 6, 6, 21), ("W", 6, 6, 21)], top=80, wood=[(6, 6, 8, 10)]),
    774: dict(box=(11, 11, 10, 12), walls=[("N", 11, 11, 21), ("W", 11, 11, 23)], top=224, basins=[(13, 13, 19, 21), (18, 10, 19, 13)]),
    775: dict(box=(8, 8, 15, 9), walls=[("N", 8, 8, 23), ("W", 8, 8, 17)], top=128, wood=[(20, 9, 21, 10)]),
    776: dict(box=(9, 9, 20, 25), walls=[("N", 9, 9, 29), ("W", 9, 9, 34)], top=144, wood=[(13, 18, 15, 21), (23, 16, 25, 18)], void=R(9, 24, 13, 24), basins=[(23, 18, 25, 30), (13, 28, 23, 30), (26, 17, 28, 33), (16, 31, 26, 33)], pads=[(10, 10)]),
    777: dict(GRID, top=80, wood=[(6, 6, 8, 9)]),
    778: dict(box=(6, 6, 15, 15), walls=[("N", 6, 6, 21), ("W", 6, 6, 21)], top=80, wood=[(6, 6, 8, 10)]),
    779: dict(box=(8, 8, 13, 15), walls=[("N", 8, 8, 21), ("W", 8, 8, 23)], top=176, grate=R(9, 13, 11, 13) | R(17, 10, 20, 10)),
    781: dict(void={(41, 9)}, box=(20, 8, 22, 15), walls=[("N", 8, 20, 42), ("W", 20, 8, 23)], top=176),
    783: dict(box=(5, 7, 23, 15), walls=[("N", 7, 5, 28), ("W", 5, 7, 22)], top=112, wood=[(14, 7, 16, 12)]),
    784: dict(box=(1, 2, 19, 18), walls=[("N", 2, 1, 20), ("W", 1, 2, 20)], top=112)}
for n_ in range(766, 773): ROOMS[n_] = dict(GRID)
SQUARE = dict(box=(7, 7, 16, 16), walls=[("N", 7, 7, 23), ("W", 7, 7, 23)], top=96, wood=[(7, 7, 9, 11)])
ROOMS.update({773: dict(SQUARE), 782: dict(SQUARE), 780: dict(SQUARE, wood=[(7, 7, 12, 9)])})
BOX = {n: tuple(r["box"]) + (r["top"],) for n, r in ROOMS.items()}
FT_SIDE = {1: "N", 2: "E", 3: "S", 4: "W", 9: "W", 0xD: "N", 0x1A: "N", 0x1B: "W"}
LADDER = {0xB: (-1, 0), 0xC: (0, -1)}

# kind: room, first tile of the drawing (column, row, counted from its upper left corner), tiles wide / high, point that is thrown on to the wall (pixels from there), share that has to agree
MOTIFS = {"torchW": (752, 3, 13, 2, 3, 4, 14, .85), "torchN": (752, 35, 11, 2, 3, 12, 14, .85), "winW": (752, 6, 11, 4, 5, 16, 20, .62), "winN": (751, 106, 20, 4, 5, 16, 20, .62), "nicheW": (752, 20, 20, 2, 3, 8, 11, .62), "nicheN": (752, 26, 2, 2, 3, 8, 11, .62),
    "signW": (752, 2, 17, 2, 3, 8, 12, .62), "signN": (751, 124, 28, 2, 3, 8, 12, .62), "ventW": (752, 12, 14, 2, 3, 8, 11, .70), "ventN": (758, 58, 13, 2, 3, 8, 11, .70), "emblemN": (751, 130, 29, 4, 6, 16, 23, .62), "emblemW": (766, 6, 11, 4, 6, 16, 23, .62),
    "capW": (758, 28, 13, 2, 2, 8, 8, .70), "capN": (758, 56, 6, 2, 2, 8, 8, .70), "bones1": (751, 113, 34, 2, 2, 8, 8, .90), "bones2": (751, 85, 31, 2, 2, 8, 8, .90), "bones3": (758, 36, 24, 2, 2, 8, 8, .90), "skull": (751, 104, 27, 2, 2, 8, 8, .90), "pebbles": (752, 24, 11, 2, 2, 8, 8, .62)}
_pic = {}
def picture(D, n):
    """the drawing of a room as an array of colours, and the picture coordinates of its corner"""
    import numpy as np
    if n not in _pic:
        g, r, pa, pb, pal = D.rd.load(D.ROM, n)["planes"]; tp = D.romrender.tile_cache(g["tiles"]); T = {k for p in (pa, pb) for k, t in p.t.items() if any(map(any, tp(t[0], t[3], t[4])))}; u0, v0 = min(k[0] for k in T), min(k[1] for k in T); a = np.zeros(((max(k[1] for k in T) - v0 + 1) * 8, (max(k[0] for k in T) - u0 + 1) * 8, 3), int)
        for p in (pb, pa):
            for (x, y), t in p.t.items():
                if (x, y) in T:
                    for j, row in enumerate(tp(t[0], t[3], t[4])):
                        for i, q in enumerate(row):
                            if q: a[(y - v0) * 8 + j, (x - u0) * 8 + i] = pal(t[1], q)
        _pic[n] = a, u0 * 8, v0 * 8
    return _pic[n]
def motifs(D, n):
    """[kind, U, V, share] of everything drawn in room n"""
    import numpy as np
    P, u0, v0 = picture(D, n); out = []
    for k, (r, x, y, w, h, ax, ay, need) in MOTIFS.items():
        t = picture(D, r)[0][y * 8:(y + h) * 8, x * 8:(x + w) * 8]; bone = k[:4] in ("bone", "skul"); m = t.min(2) > 130 if bone else (t[..., 0] > 170) & (t[..., 2] < 120) if k[:5] == "torch" else t.sum(2) > 60
        for ty in range(P.shape[0] // 8 - h + 1):
            for tx in range(P.shape[1] // 8 - w + 1):
                q = P[ty * 8:(ty + h) * 8, tx * 8:(tx + w) * 8]
                if bone and (q.min(2) > 130).sum() > m.sum() * 1.3: continue
                s = ((np.abs(q - t).sum(2) < 30) & m).sum() / m.sum()
                if s > need: out.append([k, u0 + tx * 8 + ax, v0 + ty * 8 + ay, float(s)])
    out.sort(key=lambda q: -q[3]); keep = []
    for q in out:
        if not any((p[0] == q[0] or p[0][:5] == q[0][:5] == "bones") and abs(p[1] - q[1]) < 12 and abs(p[2] - q[2]) < 12 for p in keep): keep.append(q)
    return keep
def read(n, out, RD, D):
    """fills in what is special in the tower"""
    S = ROOMS[n]; C = RD["cells"]; x0, y0, nx, ny = S["box"]; x1, y1 = x0 + nx, y0 + ny; H = {}; kind = {}
    for (x, y), c in C.items():
        if not (x0 <= x < x1 and y0 <= y < y1): continue
        H[(x, y)] = c["h"]; kind[(x, y)] = "v" if c["ft"] == 7 else "b" if c["blk"] else "s"
    for k in S.get("void", ()):
        if k in H and (n not in (752, 753) or C[k]["ft"] == 7 or C[k]["blk"] and C[k]["h"] == 0): kind[k] = "v"
    for k, (h, q) in S.get("draw", {}).items(): H[k] = h; kind[k] = q
    for a, b, c, d in S.get("wood", ()):
        for k in R(a, b, c - 1, d - 1):
            if k in H: kind[k] = "w"
    for k in S.get("grate", ()):
        if k in H: kind[k] = "g"
    if n in (752, 753):
        for k in list(H):
            if C[k]["blk"] and C[k]["h"] == 3: kind[k] = "v"
        for k in R(11, 24, 12, 28):
            if n == 753: kind[k] = "p"                     # the bridge that comes with flag 3.1
    for c in out["cells"]:                                 # drawn blue: the top of a block of bricks that he can walk on (758)
        if c[5] == "b" and kind.get((c[0], c[1])) == "s" and c[2] > 0 and n in (758,): kind[(c[0], c[1])] = "b"
    if n == 784 or n == 759:
        for k in list(H):
            if C[k]["blk"]: kind[k] = "v"                   # the shelves: props
    shown = {k for k in H if kind[k] != "v"}; floor = lambda k: 16 * H[k] if k in shown else DEEP
    walls = [[w[0], w[1], w[2], w[3], w[4] if len(w) > 4 else S["top"]] for w in S["walls"]]
    def hit(o, U, V):                                       # which wall or step is drawn there, seen from the south east; o = N looks south, W looks east
        best = None
        for L in range(x0 - 1 if o == "W" else y0 - 1, (x1 if o == "W" else y1) + 1):
            t = (U - 1184) / 16 + L if o == "N" else L - (U - 1184) / 16; z = 8 * (t + L + 24) - V; c = math.floor(t); front = (c, L) if o == "N" else (L, c); back = (c, L - 1) if o == "N" else (L - 1, c); lo = floor(front)
            top = next((w[4] for w in walls if w[0] == o and w[1] == L and w[2] <= t < w[3]), None)
            if top is None and back in shown and kind[back] != "w": top = floor(back)
            if top is not None and lo - .5 <= z <= top + 1: best = [L, round(16 * t, 1), round(z, 1)]
        return best
    def lies(U, V):
        best = None
        for (x, y) in shown:
            z = 16 * H[(x, y)]; s = (V + z) / 8 - 24; d = (U - 1184) / 16; a, b = (s + d) / 2, (s - d) / 2
            if math.floor(a) == x and math.floor(b) == y and (best is None or x + y > best[0]) and kind[(x, y)] in "sb": best = [x + y, round(16 * a, 1), round(16 * b, 1), z]
        return best and best[1:]
    decor, litter, lost = [], [], []
    for k, U, V, s in motifs(D, n):
        o = k[-1]
        if o in "WN" and k[:3] in ("tor", "win", "nic", "sig", "ven", "emb", "cap"): q = hit(o, U, V); decor.append([k[:-1], o] + q) if q else lost.append((k, U, V))
        else: q = lies(U, V); litter.append([k] + q) if q else lost.append((k, U, V))
    P, u0, v0 = picture(D, n); runs = []
    for side, line, a, b, top in walls:
        def edge(c):                                        # first painted point over the wall line
            x, y = (c + .5, line) if side == "N" else (line, c + .5); U, V = int(16 * (x - y) + 1184) - u0, 8 * (x + y + 24) - v0; q = [j for j in range(P.shape[0]) if 0 <= U < P.shape[1] and P[j, U].sum() > 20]; return V - q[0] if q else None
        E = [e for e in map(edge, range(a, b)) if e is not None and abs(e - top) < 14]; arched = sum(abs(e - top) in range(3, 10) for e in E) > len(E) * .15 and any(d[0] == "cap" and d[1] == side and d[2] == line for d in decor); runs.append([side, line, a, b, S.get("low", DEEP), top, int(arched)])
    # ways out
    ex = []
    for gx, gy, to, ea, eb, tx, ty in ALL(D, n):
        ft = C[(gx, gy)]["ft"] if (gx, gy) in C else -1
        if ft == 8: side = "S"
        elif ft == 5:
            side = "W" if (ea | eb) & 4 else "N"; o = C.get((gx + 1, gy) if side == "W" else (gx, gy + 1))
            if not ea and (o is None or o["blk"]): side = {"W": "E", "N": "S"}[side]      # the hole is entered from the other side (765)
        elif ft == 6: side = "E" if gx >= x1 else "S"
        else: side = FT_SIDE.get(ft)
        if side is None: continue                           # one way: he only arrives there
        if ft == 8: cells = [[gx, gy]]
        else:
            u = (0, 1) if side in "EW" else (1, 0); h = C[(gx, gy)]["h"]; run = [(gx, gy)]
            for sg in (1, -1):
                q = (gx + sg * u[0], gy + sg * u[1])
                while q in C and C[q]["ft"] == ft and C[q]["h"] == h and len(run) < 4: run.append(q); q = (q[0] + sg * u[0], q[1] + sg * u[1])
            cells = sorted(map(list, run))
        z = 16 * C[(gx, gy)]["h"]; st = 0 if ft != 5 else 1 if ea else -1
        if not any(q["to"] == to and q["cells"] == cells for q in ex): ex.append(dict(to=to, side=side, cells=cells, z=z, stairs=st, key=ft == 0x1B, start=ea, pad=ft == 8, there=[tx, ty]))
    for to, side, *cs in S.get("oneway", ()): ex.append(dict(to=to, side=side, cells=[list(c) for c in cs], z=16 * C[cs[0]]["h"], stairs=0, key=False, start=0, pad=False, oneway=True))
    out["exits"] = ex; full = {(c[0], c[1]): c for c in out["cells"]}
    for k, c in full.items(): c[5] = kind.get(k, "x")       # x = outside of the room (ways through the walls): walked on, not drawn
    out["cells"] = [c for c in out["cells"] if c[5] != "x" or any([c[0], c[1]] in e["cells"] or abs(c[0] - e["cells"][0][0]) + abs(c[1] - e["cells"][0][1]) < 4 for e in ex if not e["stairs"])]
    out.update(draw=[[x, y, h, q] for (x, y), (h, q) in S.get("draw", {}).items()], runs=runs, decor=decor, litter=litter, wood=S.get("wood", []), basins=S.get("basins", []), pads=S.get("pads", []), bridge=S.get("bridge"), lift=S.get("lift"), box=list(S["box"]) + [S["top"]],
        ladders=[dict(x=16 * x + 8 + 8 * d[0], y=16 * y + 8 + 8 * d[1], dir=list(d), low=16 * c["h"], top=16 * C[(x + d[0], y + d[1])]["h"]) for (x, y), c in C.items() if c["ft"] in LADDER for d in [LADDER[c["ft"]]] if (x + d[0], y + d[1]) in C])
    N = {}
    for d in decor + litter: N[d[0]] = N.get(d[0], 0) + 1
    print("  mir %d: %s%s; exits %s; ladders %s" % (n, N, " LOST %s" % lost if lost else "", [(e["to"], e["side"], e["cells"][0], e["z"], e["stairs"]) for e in ex], [(l["x"], l["y"], l["low"], l["top"]) for l in out["ladders"]]))
_all = {}
def ALL(D, n):
    """[x, y, to, bits here, bits there] of every connection of the room"""
    if n not in _all:
        base = 752 if n == 753 else n; _all[n] = [(c["x%d" % a] - 12, c["y%d" % a] - 12, c["r%d" % b], c["e%d" % a], c["e%d" % b], c["x%d" % b] - 12, c["y%d" % b] - 12) for c in D.roomgraph.read(D.rom)["conns"] for a, b in ((1, 2), (2, 1)) if c["r%d" % a] == base]
    return _all[n]
SH, S3, S2 = "castle_furniture/Library_Shelf.glb", "mir_things/Shelf_48.glb", "mir_things/Shelf_32.glb"
PROPS = {754: [["shrine_movers/Iron_Gate.glb", 321, 240, 16, 90]],
    759: [[SH, 424, 264, 64, 0], [S2, 480, 264, 64, 0], [S2, 560, 264, 64, 0], [S3, 600, 264, 48, 0], [S3, 648, 264, 16, 0], [SH, 712, 280, 0, 0], [SH, 792, 280, 0, 0]],
    775: [["mir_things/Holy_Sign.glb", 316, 128, 58, 0]],
    784: [[SH, 24, 92, 16, 90, 1.09], [SH, 24, 180, 16, 90, 1.09], [SH, 72, 40, 16, 0], [SH, 280, 40, 16, 0], ["mir_things/Curtain.glb", 176, 46, 16, 0], ["mir_things/Rug.glb", 170, 154, 16, 0]]}      # model, x, y, z, turn, size: read on the drawings
ACTORS = {}
