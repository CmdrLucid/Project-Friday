"""HELGA (part of area 'tibor', called by areas/tibor.py): 479 the cellar under her hut (480), 785 .. 802 the tunnels.  Same stone as the green rooms of the thieves' hideout.
Holes of the map (word $4000: blocked at every height) are shafts one looks down but cannot fall into: kind o, blocked; pits that lead down on a lift: kind o, floor type 7.  In 801 water stands there."""
STEP = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}; DOOR = {1: "N", 2: "E", 3: "S", 4: "W"}
CLIMB = {785: 786, 787: 785, 792: 787, 797: 792}      # RoomClimbDestination $00A35A
BOX = {785: (4, 4, 16, 16), 786: (4, 4, 16, 16), 787: (4, 4, 16, 16), 792: (4, 4, 16, 16), 797: (8, 6, 12, 12), 801: (5, 5, 10, 18), 802: (7, 7, 14, 14), 479: (8, 10, 16, 14)}
TOP = {793: 176, 794: 176, 795: 176, 796: 176, 786: 136, 798: 144, 799: 144, 800: 144, 801: 144, 797: 88, 479: 176}
def read(n, out, R, D):
    C = {k: dict(c) for k, c in R["cells"].items()}; conns = [c for c in D.roomgraph.read(D.rom)["conns"] if n in (c["r1"], c["r2"])]; full = C
    if n in BOX: x0, y0, nx, ny = BOX[n]
    else:                                                    # without the cells behind the doors
        beyond = {(x + STEP[DOOR[c["ft"]]][0] * k, y + STEP[DOOR[c["ft"]]][1] * k) for (x, y), c in C.items() if c["ft"] in DOOR for k in (1, 2, 3)}; q = [k for k in C if k not in beyond]; x0, y0 = min(k[0] for k in q), min(k[1] for k in q); nx, ny = max(k[0] for k in q) - x0 + 1, max(k[1] for k in q) - y0 + 1
    inside = lambda k: x0 <= k[0] < x0 + nx and y0 <= k[1] < y0 + ny; reg = {k: c for k, c in C.items() if inside(k)}; kinds = {}; level = {}
    for x in range(x0, x0 + nx):
        for y in range(y0, y0 + ny):
            k = (x, y); c = reg.get(k)
            if c is None:
                kinds[k] = "o"; reg[k] = dict(h=0, blk=1, ft=0)
                if n == 801: kinds[k] = "b"; level["%d,%d" % k] = 5
                if n == 479: del reg[k], kinds[k]
            else: kinds[k] = "o" if c["ft"] == 7 else "s"
    E = []
    for c in conns:
        for a in (1, 2):
            if c["r%d" % a] != n: continue
            b = 3 - a; x, y, to, there = c["x%d" % a] - 12, c["y%d" % a] - 12, c["r%d" % b], [c["x%d" % b] - 12, c["y%d" % b] - 12]; me = full.get((x, y)) or {}
            if me.get("ft") == 5:                            # stairs: up through the wall or down under the floor
                h = me["h"]; q = [(x, y)]; st = [(x, y)]
                for p in st: [(q.append(r), st.append(r)) for r in ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)) if r in full and full[r]["ft"] == 5 and r not in q]
                side = next(s for s, (i, j) in STEP.items() if all((p[0] - i, p[1] - j) in full and abs(full[(p[0] - i, p[1] - j)]["h"] - h) == 1 for p in q)); e = dict(to=to, side=side, cells=[list(p) for p in sorted(q)], z=16 * h, stairs=1 if h >= 5 else -1)
            else:
                g = min((k for k, q in full.items() if q["ft"] in DOOR), key=lambda k: abs(k[0] - x) + abs(k[1] - y)); s = DOOR[full[g]["ft"]]; u = (abs(STEP[s][1]), abs(STEP[s][0])); q = [g]
                q += [p for i in (1, -1) for p in [(g[0] + u[0] * i, g[1] + u[1] * i)] if full.get(p, {}).get("ft") == full[g]["ft"]]
                while not all((p[0] + STEP[s][0], p[1] + STEP[s][1]) not in reg for p in q) and all(inside((p[0] + STEP[s][0], p[1] + STEP[s][1])) for p in q): q = [(p[0] + STEP[s][0], p[1] + STEP[s][1]) for p in q]
                e = dict(to=to, side=s, cells=[list(p) for p in sorted(q)], z=16 * full[g]["h"], stairs=0)
            e.update(key=False, start=0, pad=False, there=there)
            if not any(o["to"] == to and o["cells"] == e["cells"] for o in E): E.append(e)
    top = TOP.get(n, 120); runs = [[s, l, a, b, top, 0, 0, "B", s] for s, l, a, b in (("N", y0, x0, x0 + nx), ("W", x0, y0, y0 + ny), ("S", y0 + ny, x0, x0 + nx), ("E", x0 + nx, y0, y0 + ny))]
    candles = [("N", 4, x + .5, 100, "N") for x in (5, 9, 13, 17)] + [("W", 4, y + .5, 100, "W") for y in (5, 9, 13, 17)] if n == 786 else []
    if n == 479: runs = [["N", 10, 8, 16, 176, 0, 0, "L", "N"], ["W", 8, 10, 24, 176, 0, 0, "L", "W"], ["S", 24, 8, 24, 72, 0, 0, "L", "S"], ["E", 16, 10, 21, 128, 0, 0, "L", "E"], ["E", 24, 21, 24, 72, 0, 0, "L", "E2"]]; kinds = {k: "s" for k in kinds}
    out.update(box=[x0, y0, nx, ny, {479: 128, 786: 64, 797: 80}.get(n, 112)], cells=[[x, y, c["h"], int(bool(c["blk"])), c["ft"], kinds[(x, y)]] for (x, y), c in sorted(reg.items())], exits=E, runs=runs, ladders=[], pads=[], decor=[], level=level, candles=candles, green=True, climb=CLIMB.get(n, -1), unlock=[], helga=True)
    out["style"] = "cave"                                      # the arches in the doorways: green rock (godot/marks.gd)
