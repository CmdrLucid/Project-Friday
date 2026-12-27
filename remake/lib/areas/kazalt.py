"""Area 'kazalt' for the reader tools/dungeon_room.py: KAZALT (737) and the grove before it (739) (facts: kazalt.md beside this file).  Tilesets 17 / 12, palette 33: towns of the open air, but the place lies deep under the earth: a cave stands round it
(tools/cavern.py, look "kazalt").  read() writes: kinds s paving, g grass, m earth, b water; rails [[x, y, z] ..] = lines of posts with a rope, props = pines."""
import importlib
O = importlib.import_module("areas.ost"); T = O.T; STYLE = "nole"; BOX = {}; PROPS = {}; ACTORS = {}; ROOMS = [737, 739]
GRASS, PAVE = {(0, 72, 72), (0, 144, 72), (0, 36, 36)}, {(72, 72, 72), (108, 144, 108)}
WATER = {737: (.55, [(16, 14, 27, 28), (36, 14, 50, 38)])}      # level in steps, the hollows of the court and of the lower square
def read(n, out, R, D):
    C = R["cells"]; at = importlib.import_module("areas.see").picture(n, R, D); kind = {}; rail = set(); hedge = set(); full = {k: dict(c) for k, c in C.items()}
    for (x, y), c in C.items():
        U, V = 16 * (x - y) + 1184, 8 * (x + y + 24) - 16 * c["h"]; q = [at(U + du, V + dv) for dv in range(2, 15, 2) for du in range(-8, 9, 2) if abs(du) / 16 + abs(dv - 8) / 8 < .95]; kind[(x, y)] = "g" if sum(p in GRASS for p in q) > len(q) * .5 else "s" if sum(p in PAVE for p in q) > len(q) * .4 else "m"
    if n == 737:
        for (x, y), c in C.items():
            if not c["blk"]: continue
            if c["h"] in (8, 9) or y == 38 or (x, c["h"]) in ((16, 7), (16, 6), (16, 5)) and y < 17: rail.add((x, y))      # rope railings: blocked strips two steps above the way
            else: hedge.add((x, y))
        for k in rail:
            near = [C[q]["h"] for q in ((k[0] + a, k[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)) if q in C and not C[q]["blk"]]; low = max([h for h in near if h <= C[k]["h"]] + [C[k]["h"] - 2]); C[k] = dict(C[k], h=min(low, C[k]["h"] - 1)); kind[k] = "m"
        for k in hedge: C[k] = dict(C[k], h=5 if C[k]["h"] >= 5 else C[k]["h"]); kind[k] = "g"
    elif n == 362:                            # the clearing of the labyrinth (labyrinth.py calls this): pines all round, a pond with an island
        for k in [k for k in C if C[k]["blk"]]:
            if C[k]["h"] >= 3 and not (k[0] > 21 and k[1] == 8): hedge.add(k); C[k] = dict(C[k], h=3 if k[1] < 16 else 2); kind[k] = "g"
            else: del C[k]
        pond = {(x, y) for x in range(18, 27) for y in range(8, 19)} | {(x, y) for x in range(16, 18) for y in range(14, 19)}
    else:
        for k, c in C.items():
            if c["blk"]: hedge.add(k); C[k] = dict(c, h=0); kind[k] = "g"
            elif c["h"] == 1: C[k] = dict(c, h=0); hedge.add(k); kind[k] = "g"      # low bushes one can step on in the map: grass with bushes
        for k in ((11, 3), (6, 3)): (k in hedge) and hedge.discard(k)
    shut = {k for k in C if C[k]["blk"]}; [C.__setitem__(k, dict(C[k], blk=0)) for k in shut]
    wet = {}
    if n in WATER:
        z, boxes = WATER[n]
        for x0, y0, x1, y1 in boxes:
            for x in range(x0, x1):
                for y in range(y0, y1):
                    if (x, y) not in C: wet[(x, y)] = z * 16
    if n == 362: wet = {k: 8 for k in pond if k not in C}
    old = (O.WAY, T.DIR, T.water, T.GREEN); T.GREEN = T.GREEN | {n}; T.water = lambda *a: dict(wet)
    try: O.read(n, out, R, D)
    finally: O.WAY, T.DIR, T.water, T.GREEN = old
    for c in out["cells"]:
        k = (c[0], c[1])
        if k in wet: c[5] = "b"; c[2] = 0; c[3] = 1
        elif c[5] == "s": c[5] = kind.get(k, "m")
        if k in shut: c[3] = 1
    out["steps"] = []; out["candles"] = []; out["carpets"] = []; out["runs"] = []; H = [c[2] for c in out["cells"]]; out["box"][4] = 16 * max(H) + 90; K = {(c[0], c[1]): c for c in out["cells"]}; rng = importlib.import_module("random").Random(n)
    P = []
    for x, y in sorted(hedge):
        if (x, y) not in K: continue
        z = 16 * K[(x, y)][2]; low = n == 739 and full[(x, y)]["h"] <= 1
        if low: P.append(["massan_square/Shrub.glb", 16 * x + 8 + rng.uniform(-2, 2), 16 * y + 8 + rng.uniform(-2, 2), z, rng.randrange(360), rng.uniform(.5, .75)])
        elif (x + y) % 2 == 0 or n == 737 and rng.random() < .3: P.append(["massan_square/Pine.glb", 16 * x + 8 + rng.uniform(-2.5, 2.5), 16 * y + 8 + rng.uniform(-2.5, 2.5), z, rng.randrange(360), round(rng.uniform(.62, .86), 2)])
    out["props"] = P; out["rails"] = [[x, y, K[(x, y)][2]] for x, y in sorted(rail) if (x, y) in K]; out["wet"] = WATER.get(n, (0,))[0] * 16
